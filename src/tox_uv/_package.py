from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tox.tox_env.python.virtual_env.package.cmd_builder import VenvCmdBuilder
from tox.tox_env.python.virtual_env.package.pyproject import Pep517VenvPackager

from ._package_types import UvEditablePackage, UvPackage
from ._venv import UvVenv

if TYPE_CHECKING:
    from tox.config.sets import EnvConfigSet
    from tox.tox_env.package import Package


class UvVenvPep517Packager(Pep517VenvPackager, UvVenv):
    """Build packages for uv-backed tox environments."""

    @staticmethod
    def id() -> str:
        """
        Identify the uv PEP 517 package environment to tox.

        :returns: tox's package environment identifier
        """
        return "uv-venv-pep-517"

    def perform_packaging(self, for_env: EnvConfigSet) -> list[Package]:
        """
        Select uv package types and delegate other types to tox.

        :param for_env: environment requesting the package
        :returns: packages to install into that environment
        """
        of_type: str = for_env["package"]
        root: Path = self.core["tox_root"] / self.root  # tox before 4.67.5 leaves package_root relative
        if of_type == UvPackage.KEY:
            return [UvPackage(root, for_env["extras"])]
        if of_type == UvEditablePackage.KEY:
            return [UvEditablePackage(root, for_env["extras"])]
        return super().perform_packaging(for_env)

    def wheel_package_root(self, for_env: EnvConfigSet) -> Path:
        """
        Find the source directory used to build the wheel.

        :param for_env: environment requesting the wheel
        :returns: package root of the selected wheel builder
        """
        # tox omits editable wheel builders from child_pkg_envs.
        return self._wheel_build_envs[for_env["wheel_build_env"]].conf.get("package_root", Path)


class UvVenvCmdBuilder(VenvCmdBuilder, UvVenv):
    """Build external package commands in a uv-backed environment."""

    @staticmethod
    def id() -> str:
        """
        Identify the uv command builder to tox.

        :returns: tox's package environment identifier
        """
        return "uv-venv-cmd-builder"


__all__ = [
    "UvVenvCmdBuilder",
    "UvVenvPep517Packager",
]
