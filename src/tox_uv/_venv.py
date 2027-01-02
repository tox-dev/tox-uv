"""uv-backed Python environment support."""

from __future__ import annotations

import contextlib
import json
import logging
import os
import shutil
import subprocess  # ruff:ignore[suspicious-subprocess-import] only uv runs with fixed arguments
import sys
import typing
from abc import ABC
from functools import cached_property
from importlib.resources import as_file, files
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal, TypeAlias, cast

from python_discovery import PythonSpec
from tox.config.loader.str_convert import StrConvert
from tox.execute.local_sub_process import LocalSubProcessExecutor
from tox.execute.request import StdinSource
from tox.tox_env.errors import Skip
from tox.tox_env.python.api import (
    NoInterpreter,
    Python,
    PythonInfo,
    VersionInfo,
)
from virtualenv.app_data import make_app_data
from virtualenv.discovery.cached_py_info import from_exe
from virtualenv.discovery.py_info import PythonInfo as VirtualenvPythonInfo

from ._installer import UvInstaller

if TYPE_CHECKING:
    from tox.config.main import Config
    from tox.execute.api import Execute
    from tox.tox_env.api import ToxEnvCreateArgs
    from tox.util.json_types import JsonValue


PythonPreference: TypeAlias = Literal[
    "none",
    "only-managed",
    "managed",
    "system",
    "only-system",
]
_LOGGER: Final[logging.Logger] = logging.getLogger(__name__)


class UvVenv(Python, ABC):
    _OS_MAP: typing.ClassVar[typing.Mapping[str, str]] = {
        "darwin": "macos",
        "win32": "windows",
    }

    _LIBC_MAP: typing.ClassVar[typing.Mapping[str, typing.Mapping[str, str]]] = {
        "linux": {"glibc": "gnu", "musl": "musl", "": "gnu"}
    }

    _NOMACHINE_FALLBACK: typing.ClassVar[typing.Mapping[str, typing.Mapping[int, str]]] = {
        "windows": {32: "x86", 64: "x86_64"}
    }

    def __init__(self, create_args: ToxEnvCreateArgs) -> None:
        self._executor: Execute | None = None
        self._installer: UvInstaller | None = None
        self._displayed_uv_constraint_warning = False
        self._resolving_env_python = False
        super().__init__(create_args)

    @property
    def executor(self) -> Execute:
        """Run uv commands through tox's local subprocess executor."""
        if self._executor is None:
            self._executor = LocalSubProcessExecutor(self.options.is_colored)
        return self._executor

    @property
    def installer(self) -> UvInstaller:
        """Install dependencies and packages with uv."""
        if self._installer is None:
            self._installer = UvInstaller(self)
        return self._installer

    @property
    def runs_on_platform(self) -> str:
        """Report the host platform used by the uv environment."""
        return sys.platform

    @property
    def _allow_externals(self) -> list[str]:
        result = super()._allow_externals
        result.append(self.uv)
        return result

    @cached_property
    def uv(self) -> str:
        """
        Find the configured, bundled, or system uv executable.

        :raises RuntimeError: when the configured or system executable cannot be found
        """
        # Check for explicit override first
        if uv_env := os.environ.get("TOX_UV_PATH"):
            if not (uv_path := shutil.which(uv_env)):
                msg = f"TOX_UV_PATH={uv_env} not found in PATH"
                raise RuntimeError(msg)
            version = self._get_uv_version(uv_path)
            _LOGGER.warning("using uv from TOX_UV_PATH: %s (%s)", uv_path, version)
            return uv_path

        # Try bundled uv (when installed via tox-uv meta package)
        with contextlib.suppress(ImportError, FileNotFoundError):
            # uv is optional in the bare distribution.
            from uv import find_uv_bin  # ruff:ignore[import-outside-top-level]

            uv_bin = find_uv_bin()
            _LOGGER.debug("using bundled uv from: %s", uv_bin)
            return uv_bin

        # Fall back to system uv (when using tox-uv-bare)
        if not (uv_path := shutil.which("uv")):
            msg = (
                "uv not found. Either:\n"
                "  1. Install with bundled uv: pip install tox-uv\n"
                "  2. Install tox-uv-bare and ensure system uv is in PATH: which uv\n"
                "  3. Set TOX_UV_PATH environment variable to uv binary location"
            )
            raise RuntimeError(msg)

        version = self._get_uv_version(uv_path)
        _LOGGER.debug("using system uv from PATH: %s (%s)", uv_path, version)
        return uv_path

    @staticmethod
    def _get_uv_version(uv_path: str) -> str:
        try:
            result = subprocess.run(  # ruff:ignore[subprocess-without-shell-equals-true] no shell
                [uv_path, "--version"],
                capture_output=True,
                text=True,
                check=False,
                timeout=5,
            )
            return result.stdout.strip() if result.returncode == 0 else "unknown"
        except (subprocess.TimeoutExpired, OSError):
            return "unknown"

    def register_config(self) -> None:
        """Register uv environment settings with tox."""
        super().register_config()
        self.conf.add_config(
            keys=["uv_seed"],
            of_type=bool,
            default=False,
            desc="add seed packages to the created venv",
        )
        self.conf.add_config(
            keys=["system_site_packages", "sitepackages"],
            of_type=bool,
            # tox passes both callback arguments.
            default=lambda conf, name: StrConvert().to_bool(  # ruff:ignore[unused-lambda-parameter]
                self.environment_variables.get("VIRTUALENV_SYSTEM_SITE_PACKAGES", "False"),
            ),
            desc="create virtual environments that also have access to globally installed packages.",
        )

        # tox passes both callback arguments.
        def uv_python_preference_default(conf: Config, name: str | None) -> str:  # ruff: ignore[unused-function-parameter]
            return (
                "none"
                if {"UV_NO_MANAGED_PYTHON", "UV_MANAGED_PYTHON"} & set(os.environ)
                else os.environ.get("UV_PYTHON_PREFERENCE", "system")
            )

        def uv_python_preference_post_process(value: str | None) -> str:
            if value is not None:
                return value.lower()
            return "system"

        self.conf.add_config(
            keys=["uv_python_preference"],
            of_type=cast("type[PythonPreference | None]", PythonPreference | None),
            # use os.environ here instead of self.environment_variables as this value is needed to create the virtual
            # environment, if environment variables use env_site_packages_dir we would run into a chicken-egg problem.
            default=uv_python_preference_default,
            desc=(
                "Whether to prefer using Python installations that are already"
                " present on the system, or those that are downloaded and"
                " installed by uv [possible values: none, only-managed,"
                " managed, system, only-system]. Use none to use uv's"
                " default. Our default value is 'system', while uv's default"
                " value is 'managed' because we prefer using same python"
                " interpreters with all tox environments and avoid accidental"
                " downloading of other interpreters."
            ),
            post_process=uv_python_preference_post_process,
        )

    @property
    def environment_variables(self) -> dict[str, str]:
        """Pass uv settings and identify the active virtual environment."""
        env = super().environment_variables
        env.pop("UV_PYTHON", None)  # UV_PYTHON takes precedence over VIRTUAL_ENV
        env["VIRTUAL_ENV"] = str(self.venv_dir)
        if "UV_CONSTRAINT" not in env and not self._displayed_uv_constraint_warning:
            for pip_var in ("PIP_CONSTRAINT", "PIP_CONSTRAINTS"):
                if pip_var in env:
                    _LOGGER.warning(
                        "Found %s defined, you may want to also define UV_CONSTRAINT to match pip behavior.", pip_var
                    )
                    self._displayed_uv_constraint_warning = True
                    break
        return env

    @property
    def venv_dir(self) -> Path:
        """Resolve the virtual environment directory from tox's root."""
        return cast("Path", self.core["tox_root"]) / cast("Path", self.conf["env_dir"])

    def python_cache(self) -> dict[str, JsonValue]:
        """
        Include uv creation settings in tox's environment cache key.

        :returns: cache values for the selected Python and uv settings
        """
        result = super().python_cache()
        result["seed"] = self.conf["uv_seed"]
        result["debug"] = self.base_python.debug
        result["free_threaded"] = self.base_python.free_threaded
        # uv only applies this setting when creating the environment.
        result["system_site_packages"] = self.conf["system_site_packages"]
        if self.conf["uv_python_preference"] != "none":
            result["python_preference"] = self.conf["uv_python_preference"]
        # A version range has no version of its own, so changing it must still recreate the environment.
        if version_specifier := self.base_python.extra.get("version_specifier"):
            result["version_specifier"] = version_specifier
        env_dir = cast("Path", self.core["tox_root"]) / cast("Path", self.conf["env_dir"])
        result["venv"] = str(self.venv_dir.relative_to(env_dir))
        return result

    def _get_python(self, base_python: list[str]) -> PythonInfo | None:
        candidates = [info for base in base_python if (info := self._python_info_for_base(base)) is not None]
        if len(candidates) > 1:
            # With nothing installed locally the first entry wins, so uv can still download a managed interpreter.
            available = (info for info in candidates if self._find_uv_python(self._version_spec(info)))
            return next(available, candidates[0])
        return candidates[0] if candidates else None

    def _python_info_for_base(self, base: str) -> PythonInfo | None:
        base_path = Path(base)
        if base_path.is_absolute():  # pragma: win32 no cover
            if not self._base_python_explicitly_set and (factor := self._unambiguous_python_factor()) is not None:
                env_spec = PythonSpec.from_string_spec(self.name)
                spec = env_spec if env_spec.major is not None else PythonSpec.from_string_spec(factor)
            else:
                try:
                    info = self._get_virtualenv_py_info(base_path)
                except RuntimeError:
                    return None
                version_info = info.version_info
                return PythonInfo(
                    implementation=info.implementation,
                    version_info=VersionInfo(
                        major=int(version_info.major),
                        minor=int(version_info.minor),
                        micro=int(version_info.micro),
                        releaselevel=str(version_info.releaselevel),
                        serial=int(version_info.serial),
                    ),
                    version=info.version,
                    is_64=info.architecture == 64,  # ruff:ignore[magic-value-comparison] 64-bit width
                    platform=info.platform,
                    extra={"executable": str(base_path)},
                    free_threaded=bool(info.free_threaded),
                    debug=bool(info.debug_build),
                    machine=info.machine,
                )
        else:
            spec = PythonSpec.from_string_spec(base)
        return PythonInfo(
            implementation=spec.implementation or "CPython",
            version_info=VersionInfo(
                major=spec.major or 0,
                minor=spec.minor or 0,
                micro=spec.micro or 0,
                releaselevel="",
                serial=0,
            ),
            version=str(spec),
            is_64=spec.architecture == 64,  # ruff:ignore[magic-value-comparison] 64-bit width
            platform=sys.platform,
            extra={
                "architecture": spec.architecture,
                "requested_micro": spec.micro,
                "version_specifier": None if spec.version_specifier is None else str(spec.version_specifier),
            },
            free_threaded=bool(spec.free_threaded),
            debug=bool(spec.debug),
            machine=spec.machine,
        )

    def _unambiguous_python_factor(self) -> str | None:
        with contextlib.suppress(ValueError):
            return self.extract_base_python(self.name)
        return None

    @staticmethod
    def _get_virtualenv_py_info(path: Path) -> VirtualenvPythonInfo:  # pragma: win32 no cover
        result = from_exe(
            VirtualenvPythonInfo,
            make_app_data(None, read_only=False, env=os.environ),
            str(path),
        )
        if result is None:
            msg = f"failed to discover Python info for {path}"
            raise RuntimeError(msg)
        return result

    def _find_uv_python(
        self, version_spec: str, env: dict[str, str] | None = None, cwd: Path | None = None
    ) -> Path | None:
        # uv venv skips virtualenv interpreters, so the probe must skip them too.
        cmd = [self.uv, "python", "find", "--system", version_spec]
        if self.conf["uv_python_preference"] != "none":
            cmd.extend(["--python-preference", self.conf["uv_python_preference"]])
        # Before base_python is chosen, set_env can refer to {env_site_packages_dir} and trigger discovery again.
        try:
            result = subprocess.run(  # ruff:ignore[subprocess-without-shell-equals-true] no shell
                cmd,
                cwd=cwd,
                env=env,
                capture_output=True,
                check=False,
                timeout=30,
            )
        except (subprocess.TimeoutExpired, OSError):
            return None
        return Path(os.fsdecode(result.stdout).strip()) if result.returncode == 0 else None

    def _version_spec(self, base_python: PythonInfo) -> str:
        if executable := base_python.extra.get("executable"):
            return executable
        base = base_python.version_info
        architecture = base_python.extra.get("architecture")

        uv_imp = base_python.impl_lower
        variant = f"{'+freethreaded' if base_python.free_threaded else ''}{'+debug' if base_python.debug else ''}"
        version_specifier = base_python.extra.get("version_specifier")
        version = version_specifier or f"{base.major}.{base.minor}"
        if (micro := base_python.extra.get("requested_micro")) is not None:
            version = f"{version}.{micro}"
        if not base.major and not version_specifier:  # pragma: win32 no cover
            version_spec = f"{uv_imp}"
        elif not base.minor and not version_specifier:
            version_spec = f"{uv_imp}{base.major}{variant}"
        elif architecture or base_python.machine:
            raw_os = base_python.platform.lower()
            uv_os = self._OS_MAP.get(raw_os, raw_os)
            machine_map = {
                "arm64": "aarch64",
                "aarch64": "aarch64",
                "amd64": "x86_64",
                "x86_64": (
                    {"macos": {32: "i686"}}.get(uv_os, {}).get(architecture, "x86_64")
                    if isinstance(architecture, int)
                    else "x86_64"
                ),
                "x86": {"windows": "x86"}.get(uv_os, "i686"),
                "i386": "i686",
                "i686": "i686",
            }
            machine_fallback = (
                self._NOMACHINE_FALLBACK.get(uv_os, {}).get(architecture, "") if isinstance(architecture, int) else ""
            )
            uv_machine = machine_map.get((base_python.machine or "").lower(), machine_fallback)
            uv_libc = self._LIBC_MAP.get(uv_os, {}).get(base_python.extra.get("libc", "").lower(), "none")
            version_spec = f"{uv_imp}-{version}{variant}"
            if all([uv_machine, uv_os, uv_libc]):
                version_spec = f"{version_spec}-{uv_os}-{uv_machine}-{uv_libc}"
        else:
            version_spec = f"{uv_imp}{version}{variant}"
        return version_spec

    @classmethod
    def python_spec_for_path(cls, path: Path) -> PythonSpec:
        """
        Describe an interpreter path using virtualenv's Python specification.

        :param path: absolute path to the Python executable
        :returns: the executable's implementation, version, and architecture
        """
        # Get the spec for an absolute path to a Python executable.
        info = cls._get_virtualenv_py_info(path)  # pragma: win32 no cover
        return PythonSpec.from_string_spec(  # pragma: win32 no cover
            f"{info.implementation}{info.version_info.major}{info.version_info.minor}"
            f"{'t' if info.free_threaded else ''}{'d' if info.debug_build else ''}-{info.architecture}",
        )

    def _default_pass_env(self) -> list[str]:
        env = super()._default_pass_env()
        env.append("UV_*")  # accept uv env vars
        env.append("VIRTUALENV_SYSTEM_SITE_PACKAGES")  # read by the system_site_packages default
        if sys.platform == "darwin":  # pragma: darwin cover
            env.append("MACOSX_DEPLOYMENT_TARGET")  # needed for macOS binary builds
        env.append("PKG_CONFIG_PATH")  # needed for binary builds
        return env

    def env_site_package_dir(self) -> Path:  # pragma: win32 no cover
        """
        Locate the environment's site-packages directory.

        :returns: path to the installed packages
        """
        if sys.platform == "win32":  # pragma: win32 cover
            return self.venv_dir / "Lib" / "site-packages"
        python_info = self._py_info
        version = python_info.version_info
        implementation = "pypy" if python_info.implementation.lower() == "pypy" else "python"
        return (
            self.venv_dir
            / "lib"
            / f"{implementation}{version.major}.{version.minor}{'t' if python_info.free_threaded else ''}"
            / "site-packages"
        )

    @cached_property
    def _py_info(self) -> PythonInfo | VirtualenvPythonInfo:  # pragma: win32 no cover
        if not self._paths:
            # tox adds the environment to PATH after it has recorded ownership.
            if self.base_python.version_info.minor:
                return self.base_python
            # env_dir can contain {py_dot_ver}, so a nested lookup must bypass the environment directory.
            if not self._resolving_env_python:
                self._resolving_env_python = True
                try:
                    env_python = self.env_python()
                finally:
                    self._resolving_env_python = False
                if env_python.exists():
                    return self._get_virtualenv_py_info(env_python)
            env = super().environment_variables if self._resolving_env_python else self.environment_variables
            path = self._find_uv_python(self.env_version_spec(), env)
            if path is None:
                error = NoInterpreter(self.conf["base_python"])
                if self._skip_missing_interpreters:
                    raise Skip(str(error))
                raise error
            return self._get_virtualenv_py_info(path)
        with as_file(files("tox_uv") / "_venv_query.py") as filename:
            cmd = [str(self.env_python()), str(filename)]
            outcome = self.execute(cmd, stdin=StdinSource.OFF, run_id="venv-query", show=False)
        outcome.assert_success()
        res = json.loads(outcome.out)
        extras = {k: v for k, v in {"libc": next(iter(res["libc"]), None)}.items() if v}
        return PythonInfo(
            implementation=res["implementation"],
            version_info=VersionInfo(
                major=res["version_info"][0],
                minor=res["version_info"][1],
                micro=res["version_info"][2],
                releaselevel=res["version_info"][3],
                serial=res["version_info"][4],
            ),
            version=res["version"],
            is_64=res["is_64"],
            platform=sys.platform,
            extra=extras,
            free_threaded=res["free_threaded"],
        )

    def env_python(self) -> Path:
        """
        Locate the environment's Python executable.

        :returns: path to the executable
        """
        return self.env_bin_dir() / f"python{'.exe' if sys.platform == 'win32' else ''}"

    def env_bin_dir(self) -> Path:
        """
        Locate the environment's executable directory.

        :returns: path to the bin or Scripts directory
        """
        if sys.platform == "win32":  # pragma: win32 cover
            return self.venv_dir / "Scripts"
        return self.venv_dir / "bin"  # pragma: win32 no cover

    def env_version_spec(self) -> str:
        """
        Translate tox's interpreter request into a uv version selector.

        :returns: an executable path or uv interpreter selector
        """
        return self._version_spec(self.base_python)

    @property
    def _skip_missing_interpreters(self) -> bool:
        # tox before 4.67.5 omitted this option from packaging environments.
        config = self.conf if "skip_missing_interpreters" in self.conf else self.core
        return config.get("skip_missing_interpreters", bool)

    def py_dot_ver(self) -> str:
        """
        Give the environment's Python version when the interpreter request leaves the minor version open.

        :returns: major and minor version, such as ``3.15``
        """
        if self.base_python.version_info.minor:
            return super().py_dot_ver()
        try:
            version = self._py_info.version_info
        except Skip:
            # tox reads env_dir and description before it can skip the environment.
            return super().py_dot_ver()
        return f"{version.major}.{version.minor}"

    def prepend_env_var_path(self) -> list[Path]:
        """
        Make the environment and uv executables available on PATH.

        :returns: directories to prepend to PATH
        """
        return [self.env_bin_dir(), Path(self.uv).parent]

    def create_python_env(self) -> None:
        """
        Create the environment with uv venv.

        :raises Skip: when tox allows a missing interpreter and uv cannot find it
        """
        version_spec = self.env_version_spec()

        cmd: list[str] = [self.uv, "venv", "-p", version_spec, "--allow-existing"]
        cmd.append(f"--prompt={self.core['tox_root_name']}[{self.name}]")
        if self.options.verbosity > 3:  # ruff:ignore[magic-value-comparison] tox -vv threshold
            cmd.append("-v")
        if self.conf["uv_seed"]:
            cmd.append("--seed")
        if self.conf["system_site_packages"]:
            cmd.append("--system-site-packages")
        if self.conf["uv_python_preference"] != "none":
            cmd.extend(["--python-preference", self.conf["uv_python_preference"]])
        cmd.append(str(self.venv_dir))
        outcome = self.execute(cmd, stdin=StdinSource.OFF, run_id="venv", show=None)

        # uv also uses these exit codes when installing seed packages fails.
        if (
            outcome.exit_code in {1, 2}
            and self._skip_missing_interpreters
            and self._find_uv_python(version_spec, outcome.request.env, outcome.request.cwd) is None
        ):
            msg = f"could not find python interpreter with spec(s): {version_spec}"
            raise Skip(msg)

        outcome.assert_success()


__all__ = [
    "UvVenv",
]
