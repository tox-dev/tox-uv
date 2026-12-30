"""Install tox packages and dependencies with uv."""

from __future__ import annotations

import logging
import re
import tomllib
from collections import defaultdict
from collections.abc import Sequence
from functools import cached_property
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING, Final

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name, parse_sdist_filename, parse_wheel_filename
from tox.config.types import Command
from tox.tox_env.errors import Fail, Recreate
from tox.tox_env.python.package import EditableLegacyPackage, EditablePackage, SdistPackage, WheelPackage
from tox.tox_env.python.pip.pip_install import Pip
from tox.tox_env.python.pip.req_file import PythonDeps

from ._package_types import UvEditablePackage, UvPackage

if TYPE_CHECKING:
    from tox.config.main import Config
    from tox.tox_env.installer import InstallArguments
    from tox.tox_env.package import Package

    from ._venv import UvVenv


_LOGGER: Final[logging.Logger] = logging.getLogger(__name__)
# uv accepts an email address as a username, so match through the last @ in the authority.
_URL_CREDENTIALS: Final[re.Pattern[str]] = re.compile(r"(?<=://)[^/?#\s]*@")

_UV_RESOLUTION_ENV_VARS: Final[frozenset[str]] = (  # simplint: ignore[single-user-constant]  # reused across installs
    frozenset({
        "UV_BUILD_CONSTRAINT",
        "UV_CONFIG_FILE",
        "UV_CONSTRAINT",
        "UV_DEFAULT_INDEX",
        "UV_EXCLUDE",
        "UV_EXCLUDE_NEWER",
        "UV_EXTRA_INDEX_URL",
        "UV_FIND_LINKS",
        "UV_FORK_STRATEGY",
        "UV_INDEX",
        "UV_INDEX_STRATEGY",
        "UV_INDEX_URL",
        "UV_KEYRING_PROVIDER",
        "UV_NO_BINARY",
        "UV_NO_BINARY_PACKAGE",
        "UV_NO_BUILD",
        "UV_NO_BUILD_PACKAGE",
        "UV_NO_CONFIG",
        "UV_NO_EDITABLE",
        "UV_NO_INDEX",
        "UV_NO_SOURCES",
        "UV_NO_SOURCES_PACKAGE",
        "UV_NO_VERIFY_HASHES",
        "UV_OFFLINE",
        "UV_OVERRIDE",
        "UV_PRERELEASE",
        "UV_REQUIRE_HASHES",
        "UV_RESOLUTION",
        "UV_TORCH_BACKEND",
    })
)


class UvInstaller(Pip):
    # Pip is a python installer that can install packages as defined by PEP-508 and PEP-517.
    if TYPE_CHECKING:
        _env: UvVenv

    # Match Pip's positional constructor signature.
    def __init__(self, tox_env: UvVenv, with_list_deps: bool = True) -> None:  # ruff: ignore[boolean-annotated-positional-parameter, boolean-positional-parameter-default]
        self._with_list_deps = with_list_deps
        super().__init__(tox_env)

    def freeze_cmd(self) -> list[str]:
        return [self.uv, "--color", "never", "pip", "freeze"]

    @property
    def uv(self) -> str:
        return self._env.uv

    def _register_config(self) -> None:
        super()._register_config()

        def uv_resolution_post_process(value: str) -> str:
            valid_opts = {"highest", "lowest", "lowest-direct"}
            if value and value not in valid_opts:
                msg = f"Invalid value for uv_resolution: {value!r}. Valid options are: {', '.join(valid_opts)}."
                raise Fail(msg)
            return value

        self._env.conf.add_config(
            keys=["uv_resolution"],
            of_type=str,
            default="",
            desc="Define the resolution strategy for uv",
            post_process=uv_resolution_post_process,
        )

    # tox calls this override with both arguments.
    def default_install_command(self, conf: Config, env_name: str | None) -> Command:  # ruff: ignore[unused-method-parameter]
        cmd = [self.uv, "pip", "install", "{opts}", "{packages}"]
        if self._env.options.verbosity > 3:  # ruff:ignore[magic-value-comparison] tox -vv
            cmd.append("-v")
        return Command(cmd)

    def post_process_install_command(self, cmd: Command) -> Command:
        options: list[str] = []
        if self._env.conf.get("pip_pre", bool):
            options.extend(("--prerelease", "allow"))
        if resolution := self._env.conf.get("uv_resolution", str):
            options.extend(("--resolution", resolution))
        opts_at = getattr(self, "install_slot", self._legacy_install_slot)(cmd, "{opts}")
        cmd.args[opts_at : opts_at + 1] = options
        return cmd

    @staticmethod
    def _legacy_install_slot(command: Command, placeholder: str) -> int:
        try:
            return command.args.index(placeholder)
        except ValueError:
            return len(command.args)

    def install(self, arguments: InstallArguments, section: str, of_type: str) -> None:
        # can happen if the original python was upgraded to a newer version and
        # the symlinks become orphan.
        if not self._env.env_python().resolve().is_file():
            msg = "existing venv is broken"
            raise Recreate(msg)

        if isinstance(arguments, PythonDeps):
            self._recreate_if_resolution_changed()
            self._install_requirement_file(arguments, section, of_type)
        elif isinstance(arguments, Sequence):
            self._install_list_of_deps(arguments, section, of_type)
        else:
            _LOGGER.warning("uv cannot install %r", arguments)
            raise SystemExit(1)

    def _recreate_if_resolution_changed(self) -> None:
        # uv pip install keeps installed versions that still satisfy the requirements, so new settings need a new env.
        settings = {
            # Changing how uv fetches packages (e.g. going offline) must not discard a working environment.
            **{
                name: value
                for name, value in self._install_env_vars().items()
                if name not in {"UV_KEYRING_PROVIDER", "UV_NO_VERIFY_HASHES", "UV_OFFLINE", "UV_REQUIRE_HASHES"}
            },
            "pip_pre": self._env.conf["pip_pre"],
            "uv_resolution": self._env.conf["uv_resolution"],
        }
        with self._env.cache.compare(settings, "resolution") as (eq, old):
            if not eq and old is not None:
                changed = sorted(key for key in settings.keys() | old.keys() if settings.get(key) != old.get(key))
                msg = f"resolution settings changed: {', '.join(changed)}"
                raise Recreate(msg)

    def _install_env_vars(self) -> dict[str, str]:
        # Both caches persist these values on disk. Rotating an index token should leave both valid.
        return {
            name: _URL_CREDENTIALS.sub("", value)
            for name, value in self._env.environment_variables.items()
            if name in _UV_RESOLUTION_ENV_VARS
        }

    def _install_list_of_deps(
        self,
        arguments: Sequence[Requirement | Package],
        section: str,
        of_type: str,
    ) -> None:
        groups = self._group_uv_arguments(arguments)
        # A --no-deps package install resolves nothing, so it gives no reason to recreate.
        if any(groups[key] for key in ("req", "uv", "uv_editable")):
            self._recreate_if_resolution_changed()
        req_of_type = f"{of_type}_deps" if groups["pkg"] or groups["dev_pkg"] else of_type
        for value in groups.values():
            value.sort()
        constraint_args = self.constraints.as_root_args
        cache_value = {"req": groups["req"], "env": self._install_env_vars(), "constraints": constraint_args}
        with self._env.cache.compare(cache_value, section, req_of_type) as (eq, old):
            if not eq:  # pragma: no branch tox skips this installer call when the dependency cache matches
                old_req: list[str] = old["req"] if isinstance(old, dict) else (old or [])
                if miss := sorted(set(old_req) - set(groups["req"])):
                    # Recreate so removed requirements cannot leave transitive dependencies installed.
                    msg = f"dependencies removed: {', '.join(miss)}"
                    raise Recreate(msg)
                if new_deps := sorted(set(groups["req"]) - set(old_req)) or list(groups["req"]):
                    new_deps.extend(constraint_args)
                    self._execute_installer(new_deps, req_of_type)
        self._install_local_packages(groups, constraint_args, of_type)

    def _group_uv_arguments(self, arguments: Sequence[Requirement | Package]) -> dict[str, list[str]]:
        groups: dict[str, list[str]] = defaultdict(list)
        for arg in arguments:
            if isinstance(arg, Requirement):
                groups["req"].append(str(arg))
            elif isinstance(arg, (WheelPackage, SdistPackage, EditablePackage)):
                self._add_built_package(arg, groups)
            elif isinstance(arg, EditableLegacyPackage):
                groups["req"].extend(self._apply_force_deps(arg.deps))
                groups["dev_pkg"].append(str(arg.path))
            elif isinstance(arg, UvPackage):
                extras_suffix = f"[{','.join(arg.extras)}]" if arg.extras else ""
                groups["uv"].append(f"{arg.path}{extras_suffix}")
            elif isinstance(arg, UvEditablePackage):
                extras_suffix = f"[{','.join(arg.extras)}]" if arg.extras else ""
                groups["uv_editable"].append(f"{arg.path}{extras_suffix}")
            else:
                _LOGGER.warning("uv install %r", arg)
                raise SystemExit(1)
        return groups

    def _add_built_package(
        self, arg: WheelPackage | SdistPackage | EditablePackage, groups: dict[str, list[str]]
    ) -> None:
        name, *_ = (parse_sdist_filename if isinstance(arg, SdistPackage) else parse_wheel_filename)(arg.path.name)
        config_settings = arg.config_settings if isinstance(arg, SdistPackage) else None
        requirements: list[Requirement] = []
        for pkg in arg.deps:
            if workspace := self._workspace_sources.get(canonicalize_name(pkg.name)):
                targets = groups["uv_editable" if isinstance(arg, EditablePackage) else "uv"]
                if workspace not in targets:
                    targets.append(workspace)
                    if not isinstance(arg, EditablePackage):
                        # A member can require the root again, even when its backend only builds wheels.
                        targets.append(f"--no-editable-package={name}")
                        targets.extend(
                            f"--config-settings-package={name}:{key}={value}"
                            for key, value in (config_settings or {}).items()
                        )
                continue
            requirements.append(pkg)
        groups["req"].extend(self._apply_force_deps(requirements))
        if config_settings:
            groups["config_setting"].extend(f"--config-setting={key}={value}" for key, value in config_settings.items())
        groups["pkg"].append(f"{name}@{arg.path.absolute().as_uri()}")

    @cached_property
    def _workspace_sources(self) -> dict[str, str]:
        tox_root = self._env.core.get("tox_root", Path)
        package_env = getattr(self._env, "package_env", self._env)
        wheel_root = getattr(package_env, "wheel_package_root", None)
        if wheel_root is not None and self._env.conf["package"] in {"wheel", "editable"}:
            package_root = tox_root / wheel_root(self._env.conf)
        else:
            package_root = tox_root / package_env.conf.get("package_root", Path)
        config_root = self._env.core.get("config_file_path", Path).parent
        names: set[str] = set()
        for root in dict.fromkeys((package_root, config_root)):
            pyproject_file = root / "pyproject.toml"
            if not pyproject_file.exists():
                continue
            with pyproject_file.open("rb") as file_handler:
                sources = tomllib.load(file_handler).get("tool", {}).get("uv", {}).get("sources", {})
            for name, source in sources.items():
                entries = source if isinstance(source, list) else [source]
                if any(isinstance(entry, dict) and entry.get("workspace") for entry in entries):
                    names.add(canonicalize_name(name))
        root_arg = "." if package_root == tox_root else str(package_root)
        extras = ",".join(sorted(self._env.conf.get("extras", set[str])))
        return dict.fromkeys(names, f"{root_arg}[{extras}]" if extras else root_arg)

    def _install_local_packages(self, groups: dict[str, list[str]], constraint_args: list[str], of_type: str) -> None:
        install_args = ["--reinstall"]
        if groups["uv"]:
            self._execute_installer(install_args + groups["uv"] + constraint_args, of_type)
        if groups["uv_editable"]:
            requirements = list(chain.from_iterable(("-e", entry) for entry in groups["uv_editable"]))
            self._execute_installer(install_args + requirements + constraint_args, of_type)
        install_args.append("--no-deps")
        if groups["pkg"]:
            self._execute_installer(install_args + groups["config_setting"] + groups["pkg"], of_type)
        if groups["dev_pkg"]:
            for entry in groups["dev_pkg"]:
                install_args.extend(("-e", str(entry)))
            self._execute_installer(install_args, of_type)


__all__ = [
    "UvInstaller",
]
