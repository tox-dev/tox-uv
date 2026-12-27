"""uv lockfile-backed tox runner."""

from __future__ import annotations

import logging
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING, Literal, cast

from tox.execute.request import StdinSource
from tox.report import HandledError
from tox.tox_env.python.package import SdistPackage, WheelPackage
from tox.tox_env.python.runner import (
    add_extras_to_env,
    add_skip_missing_interpreters_to_core,
    add_skip_missing_interpreters_to_env,
)
from tox.tox_env.runner import RunToxEnv

from ._venv import UvVenv

if TYPE_CHECKING:
    from tox.tox_env.package import Package


class UvVenvLockRunner(UvVenv, RunToxEnv):
    """Run tox environments from a uv lockfile."""

    @property
    def _package_tox_env_type(self) -> str:
        raise NotImplementedError

    @property
    def _external_pkg_tox_env_type(self) -> str:
        raise NotImplementedError

    @staticmethod
    def id() -> str:
        """
        Identify the uv lockfile runner to tox.

        :returns: tox's run environment identifier
        """
        return "uv-venv-lock-runner"

    def _register_package_conf(self) -> bool:  # ruff:ignore[unused-self] tox instance hook
        return False

    def _build_packages(self) -> list[Package]:
        raise NotImplementedError

    def register_config(self) -> None:
        """Register lockfile sync options with tox."""
        super().register_config()
        add_extras_to_env(self.conf)
        self.conf.add_config(
            keys=["dependency_groups"],
            of_type=set[str],
            default=set(),
            desc="dependency groups to install of the target package",
        )
        self.conf.add_config(
            keys=["only_groups"],
            of_type=set[str],
            default=set(),
            desc="install only these dependency groups (maps to uv sync --only-group)",
        )
        self.conf.add_config(
            keys=["no_default_groups"],
            of_type=bool,
            default=lambda _, __: bool(self.conf["dependency_groups"]),
            desc="Install default groups or not",
        )
        self.conf.add_config(
            keys=["uv_sync_flags"],
            of_type=list[str],
            default=[],
            desc="Additional flags to pass to uv sync (for flags not configurable via environment variables)",
        )
        self.conf.add_config(
            keys=["uv_sync_locked"],
            of_type=bool,
            default=True,
            desc="When set to 'false', it will remove `--locked` argument from 'uv sync' implicit arguments.",
        )
        self.conf.add_config(
            keys=["package"],
            of_type=cast("type[str]", Literal["editable", "wheel", "skip", "uv", "uv-editable"]),
            default="editable",
            desc="How should the package be installed",
        )
        tox_root = self.core.get("tox_root", Path)
        # Before tox 4.67.5 only packaging environments registered the core option.
        if "package_root" not in self.core:
            self.core.add_config(
                keys=["package_root", "setupdir"],
                of_type=Path,
                default=tox_root,
                desc="Directory containing pyproject.toml and uv.lock",
            )
        self.conf.add_config(
            keys=["package_root", "setupdir"],
            of_type=Path,
            default=lambda _, __: self.core.get("package_root", Path),
            post_process=tox_root.joinpath,
            desc="Directory containing pyproject.toml and uv.lock",
        )
        add_skip_missing_interpreters_to_core(self.core, self.options)
        add_skip_missing_interpreters_to_env(self.conf, self.core, self.options)

    def _setup_env(self) -> None:
        super()._setup_env()
        if getattr(self.options, "skip_env_install", False):
            logging.getLogger(__name__).warning("skip installing dependencies and package")
            return
        install_pkg = getattr(self.options, "install_pkg", None)
        if not getattr(self.options, "skip_uv_sync", False):
            outcome = self.execute(
                self._build_uv_sync_cmd(install_pkg),
                stdin=StdinSource.OFF,
                run_id="uv-sync",
                show=self.options.verbosity > 2,  # ruff:ignore[magic-value-comparison] tox -v
            )
            outcome.assert_success()
        if install_pkg is not None:
            path = Path(install_pkg)
            self._install(
                [(WheelPackage if path.suffix == ".whl" else SdistPackage)(path, deps=[])],
                "install-pkg",
                of_type="external",
            )

    def _build_uv_sync_cmd(self, install_pkg: str | None) -> list[str]:
        package_root: Path = self.conf["package_root"]
        cmd = [self.uv, "sync"]
        if package_root != self.core["tox_root"]:
            cmd.extend(("--directory", str(package_root)))
        self._add_lock_flags(cmd)
        if self.conf["uv_python_preference"] != "none":
            cmd.extend(("--python-preference", self.conf["uv_python_preference"]))
        if self.conf["uv_resolution"]:
            cmd.extend(("--resolution", self.conf["uv_resolution"]))
        for extra in cast("set[str]", sorted(self.conf["extras"])):
            cmd.extend(("--extra", extra))
        if self.conf["no_default_groups"]:
            cmd.append("--no-default-groups")
        package = self.conf["package"]
        if install_pkg is not None or package == "skip":
            cmd.append("--no-install-project")
        if self.conf["recreate"] and "--reinstall" not in self.conf["uv_sync_flags"]:
            cmd.append("--reinstall")
        if self.options.verbosity > 3:  # ruff:ignore[magic-value-comparison] tox -vv
            cmd.append("-v")
        if package in {"wheel", "uv"}:
            self._add_non_editable_args(cmd, package_root)
        self._add_group_args(cmd)
        cmd.extend(self.conf["uv_sync_flags"])
        cmd.extend(("-p", self.env_version_spec()))
        return cmd

    def _add_lock_flags(self, cmd: list[str]) -> None:
        locked_flag: bool | None = None
        frozen_flag: bool | None = None
        for flag in self.conf["uv_sync_flags"]:
            if flag in {"--locked", "--no-locked"}:
                locked_flag = flag == "--locked"
            elif flag in {"--frozen", "--no-frozen"}:
                frozen_flag = flag == "--frozen"
        # Explicit flags override the environment, and their last value wins.
        if locked_flag is True:
            return
        if (frozen := self._uv_enabled("UV_FROZEN") if frozen_flag is None else frozen_flag) and frozen_flag is None:
            cmd.append("--frozen")
        elif not frozen and locked_flag is None and self.conf["uv_sync_locked"]:
            cmd.append("--locked")

    def _uv_enabled(self, name: str) -> bool:
        return self.environment_variables.get(name, "").lower() not in {"", "0", "f", "false", "n", "no", "off"}

    @property
    def environment_variables(self) -> dict[str, str]:
        """Set the variables needed by uv's lockfile workflow."""
        env = super().environment_variables
        env["UV_PROJECT_ENVIRONMENT"] = str(self.venv_dir)
        return env

    def _add_non_editable_args(self, cmd: list[str], package_root: Path) -> None:
        cmd.append("--no-editable")
        if (project_file := package_root / "pyproject.toml").exists():
            with project_file.open("rb") as file_handler:
                pyproject = tomllib.load(file_handler)
            if (name := pyproject.get("project", {}).get("name")) is not None:
                cmd.extend(("--reinstall-package", name))
                return
            if "project" not in pyproject and "workspace" in pyproject.get("tool", {}).get("uv", {}):
                self._add_workspace_reinstall(cmd, package_root / "uv.lock")
                return
        msg = "Could not detect project name"
        raise HandledError(msg)

    def _add_workspace_reinstall(self, cmd: list[str], lock_file: Path) -> None:
        # uv can reuse stale wheels after source edits. Only a fixed lockfile tells us which members to refresh.
        flags = [*cmd, *self.conf["uv_sync_flags"]]
        if not {"--reinstall", "--force-reinstall", "--no-reinstall"}.isdisjoint(flags):
            return
        if not self._lock_is_fixed(flags):
            cmd.append("--reinstall")
        elif lock_file.exists():
            with lock_file.open("rb") as file_handler:
                members = tomllib.load(file_handler).get("manifest", {}).get("members", [])
            for member in members:
                cmd.extend(("--reinstall-package", member))

    def _lock_is_fixed(self, flags: list[str]) -> bool:
        locked = self._uv_enabled("UV_LOCKED")
        frozen = False
        for flag in flags:
            if flag in {"--locked", "--no-locked"}:
                locked = flag == "--locked"
            elif flag in {"--frozen", "--no-frozen"}:
                frozen = flag == "--frozen"
        return locked or frozen

    def _add_group_args(self, cmd: list[str]) -> None:
        for group in sorted(self.conf["dependency_groups"]):
            cmd.extend(("--group", group))
        for group in sorted(self.conf["only_groups"]):
            cmd.extend(("--only-group", group))


__all__ = [
    "UvVenvLockRunner",
]
