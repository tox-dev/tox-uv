"""uv-backed tox runner."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Final

from tox.tox_env.errors import Recreate
from tox.tox_env.python.dependency_groups import resolve as resolve_dependency_groups
from tox.tox_env.python.pip.req_file import PythonDeps
from tox.tox_env.python.runner import PythonRun

from ._package_types import UvEditablePackage, UvPackage
from ._venv import UvVenv

_LOGGER: Final[logging.Logger] = logging.getLogger(__name__)


class UvVenvRunner(UvVenv, PythonRun):
    """Run tox environments using uv for creation and installation."""

    @property
    def _package_tox_env_type(self) -> str:
        return "uv-venv-pep-517"

    @property
    def _external_pkg_tox_env_type(self) -> str:
        return "uv-venv-cmd-builder"

    @property
    def default_pkg_type(self) -> str:
        """Skip packaging when the project has no package metadata."""
        tox_root = self.core.get("tox_root", Path)
        if self._has_build_file(tox_root):
            return super().default_pkg_type
        if hasattr(self.core, "package_root_for_discovery"):  # added in tox 4.67.16
            package_root = self.core.package_root_for_discovery()
            if package_root is not None and package_root != tox_root and self._has_build_file(package_root):
                return super().default_pkg_type
        return "skip"

    @staticmethod
    def _has_build_file(root: Path) -> bool:
        return any((root / name).exists() for name in ("pyproject.toml", "setup.py", "setup.cfg"))

    @property
    def _package_types(self) -> tuple[str, ...]:
        return *super()._package_types, UvPackage.KEY, UvEditablePackage.KEY

    @staticmethod
    def id() -> str:
        """
        Identify the uv runner to tox.

        :returns: tox's run environment identifier
        """
        return "uv-venv-runner"

    def _install_deps(self) -> None:
        with self.cache.compare(None, PythonRun.__name__, "deps") as (_, old):
            if old is not None:
                msg = "dependency install cache format changed"
                raise Recreate(msg)
        requirements: PythonDeps = self.conf["deps"]
        groups: set[str] = self.conf["dependency_groups"]
        uv_resolution: str = self.conf["uv_resolution"]

        if uv_resolution and groups:
            try:
                root = self.core.get("package_root", Path)
            except KeyError:
                root = self.core.get("tox_root", Path)
            # Preserve tox's environment expansion when combining requirements.
            requirements += PythonDeps(list(resolve_dependency_groups(root, groups)), requirements.path.parent)

            _LOGGER.info(
                "combining deps and dependency groups for uv_resolution=%s to ensure correct resolution",
                uv_resolution,
            )
        # Both modes share a cache, separate from earlier releases' list-installer format.
        self._install(requirements, UvVenvRunner.__name__, "deps")

    def _install_dependency_groups(self) -> None:
        groups: set[str] = self.conf["dependency_groups"]
        uv_resolution: str = self.conf["uv_resolution"]

        if uv_resolution and groups:
            return
        super()._install_dependency_groups()


__all__ = [
    "UvVenvRunner",
]
