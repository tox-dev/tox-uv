from __future__ import annotations

from runpy import run_path
from shutil import copytree
from tarfile import open as open_tar
from textwrap import dedent
from typing import TYPE_CHECKING
from zipfile import ZipFile

import pytest
from tox.config.sets import CoreConfigSet

if TYPE_CHECKING:
    from pathlib import Path

    from tox.pytest import ToxProjectCreator


def test_uv_package_skip(tox_project: ToxProjectCreator) -> None:
    tox_project({"tox.ini": "[testenv]\npackage=skip"}).run("-vv").assert_success()


def test_uv_package_use_default_from_file(tox_project: ToxProjectCreator) -> None:
    tox_project({"tox.ini": "[testenv]\npackage=skip", "pyproject.toml": ""}).run("-vv").assert_success()


@pytest.mark.parametrize(
    "extra_ini",
    [
        pytest.param("\n[testenv:.pkg]\nset_env = WITH_DASH = 1", id="name_dash"),
        pytest.param("", id="name_underscore"),
    ],
)
@pytest.mark.parametrize(
    "package",
    [
        pytest.param("sdist", id="sdist"),
        pytest.param("wheel", id="wheel"),
        pytest.param("editable", id="editable"),
        pytest.param("uv", id="uv"),
        pytest.param("uv-editable", id="uv-editable"),
    ],
)
def test_uv_package_artifact(
    tox_project: ToxProjectCreator, package: str, demo_pkg_inline: Path, extra_ini: str
) -> None:
    tox_project({"tox.ini": f"[testenv]\npackage={package}{extra_ini}"}, base=demo_pkg_inline).run().assert_success()


@pytest.mark.parametrize(
    "workspace",
    [
        pytest.param("", id="standalone"),
        pytest.param(
            dedent("""
                [project]
                name = "demo-pkg-inline"
                version = "1.0.0"
                dependencies = ["demo-foo"]

                [tool.uv]
                workspace.members = ["member"]
                sources.demo-foo = { workspace = true }
            """),
            id="workspace",
        ),
    ],
)
def test_uv_package_sdist_config_settings(
    tox_project: ToxProjectCreator, demo_pkg_inline: Path, workspace: str
) -> None:
    backend = (demo_pkg_inline / "build.py").read_text(encoding="utf-8")
    root_backend = backend + dedent(
        """
        _build_wheel = build_wheel


        def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
            if (config_settings or {}).get("flavor") != "fast":
                raise RuntimeError(f"build_wheel got config_settings={config_settings!r}")
            return _build_wheel(wheel_directory, config_settings, metadata_directory)
        """
    )
    pyproject = (demo_pkg_inline / "pyproject.toml").read_text(encoding="utf-8")
    tox_project(
        {
            "tox.ini": "[testenv]\npackage = sdist\n[testenv:.pkg]\nconfig_settings_build_wheel = flavor = fast",
            "build.py": root_backend,
            "pyproject.toml": pyproject + workspace,
            "member": {
                "pyproject.toml": f'{pyproject}\n[project]\nname = "demo-foo"\nversion = "1.0.0"\n',
                "build.py": backend.replace("demo_pkg_inline", "demo_foo").replace("demo-pkg-inline", "demo-foo")
                + dedent("""
                    _build_wheel = build_wheel

                    def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
                        if config_settings:
                            raise RuntimeError(f"Unexpected config settings: {config_settings!r}")
                        return _build_wheel(wheel_directory, config_settings, metadata_directory)
                """),
            },
        },
        base=demo_pkg_inline,
    ).run().assert_success()


def test_uv_package_editable_legacy(tox_project: ToxProjectCreator, demo_pkg_setuptools: Path) -> None:
    ini = """
    [testenv]
    package=editable-legacy

    [testenv:.pkg]
    uv_seed = true
    """
    tox_project({"tox.ini": ini}, base=demo_pkg_setuptools).run().assert_success()


def test_uv_package_requirements(tox_project: ToxProjectCreator) -> None:
    result = tox_project({"tox.ini": "[testenv]\npackage=skip\ndeps=-r demo.txt", "demo.txt": "tomli"}).run("-vv")
    result.assert_success()


def test_uv_package_list_sources(tox_project: ToxProjectCreator, demo_pkg_inline: Path) -> None:
    ini = """
    [testenv]
    """
    project = tox_project({"tox.ini": ini}, base=demo_pkg_inline)
    pyproject = project.path / "pyproject.toml"
    pyproject.write_text(
        f"""{pyproject.read_text()}[tool.uv.sources]
some-dep = [
  {{index = "foo", marker = "sys_platform == 'linux'"}},
  {{index = "bar", marker = "sys_platform == 'darwin'"}},
]
"""
    )
    project.run().assert_success()


@pytest.mark.parametrize(
    ("ini", "workspace"),
    [
        pytest.param("[tox]\npackage_root = sub\n[testenv]\nextras = workspace", "sub", id="core"),
        pytest.param("[testenv:.pkg]\npackage_root = sub\n[testenv]\nextras = workspace", "sub", id="package-env"),
        pytest.param("[tox]\npackage_root = packages/demo_foo\n[testenv]", ".", id="member"),
    ],
)
def test_uv_package_workspace_root(
    tox_project: ToxProjectCreator, demo_pkg_workspace: Path, ini: str, workspace: str
) -> None:
    project = tox_project({"tox.ini": f'{ini}\npackage = wheel\ncommands = python -c "import demo_root, demo_foo"'})
    copytree(demo_pkg_workspace, project.path / workspace, dirs_exist_ok=True)
    project.run().assert_success()


@pytest.mark.parametrize("package", [pytest.param("wheel", id="wheel"), pytest.param("editable", id="editable")])
def test_uv_package_workspace_wheel_builder(
    tox_project: ToxProjectCreator, demo_pkg_workspace: Path, package: str
) -> None:
    ini = f"""
    [testenv]
    package = {package}
    wheel_build_env = .wheel
    extras = workspace
    commands = python -c "import demo_root, demo_foo"
    [testenv:.wheel]
    package_root = sub
    """
    project = tox_project({"tox.ini": dedent(ini)})
    copytree(demo_pkg_workspace, project.path / "sub")
    project.run().assert_success()


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("{ workspace = true }", id="table"),
        pytest.param("""[{ workspace = true, marker = "python_version >= '3.9'" }]""", id="list"),
    ],
)
def test_uv_package_workspace_extra(tox_project: ToxProjectCreator, demo_pkg_workspace: Path, source: str) -> None:
    pyproject = (demo_pkg_workspace / "pyproject.toml").read_text(encoding="utf-8")
    pyproject = pyproject.replace("sources.demo-foo = { workspace = true }", f"sources.demo-foo = {source}")
    ini = """
    [testenv]
    extras = workspace
    commands = python -c "import demo_foo; print(demo_foo.__name__)"

    [testenv:.pkg]
    uv_seed = true
    """
    result = tox_project({"tox.ini": ini, "pyproject.toml": pyproject}, base=demo_pkg_workspace).run()
    result.assert_success()
    assert "demo_foo" in result.out.splitlines()


@pytest.mark.parametrize(
    ("marker", "local"),
    [
        pytest.param("python_version < '3.11'", False, id="registry"),
        pytest.param("python_version >= '3.11'", True, id="workspace-cycle"),
    ],
)
def test_uv_package_workspace_wheel_without_editable(
    tox_project: ToxProjectCreator, demo_pkg_inline: Path, marker: str, *, local: bool
) -> None:
    backend = (demo_pkg_inline / "build.py").read_text(encoding="utf-8")
    pyproject = (demo_pkg_inline / "pyproject.toml").read_text(encoding="utf-8")
    project = tox_project({
        "tox.ini": dedent("""
            [testenv]
            package = wheel
            commands = python -c "from importlib.metadata import version; print(version('packaging') == '0')"
        """),
        "build.py": f"{backend}\ndel build_editable\n",
        "pyproject.toml": pyproject
        + dedent(f"""
            [project]
            name = "demo-pkg-inline"
            version = "1.0.0"
            dependencies = ["packaging"]

            [tool.uv]
            workspace.members = ["member"]
            sources.packaging = [{{ workspace = true, marker = "{marker}" }}]
            sources.demo-pkg-inline = {{ workspace = true }}
        """),
        "member": {
            "pyproject.toml": dedent("""
                [build-system]
                requires = ["uv-build>=0.8.9,<0.9"]
                build-backend = "uv_build"
                [project]
                name = "packaging"
                version = "0"
                dependencies = ["demo-pkg-inline"]
            """),
            "src": {"packaging": {"__init__.py": ""}},
        },
    })
    result = project.run()
    result.assert_success()
    assert str(local) in result.out.splitlines()


def test_demo_inline_backend_optional_settings(demo_pkg_inline: Path, tmp_path: Path) -> None:
    with ZipFile(tmp_path / run_path(str(demo_pkg_inline / "build.py"))["build_wheel"](str(tmp_path))) as archive:
        assert "demo_pkg_inline/__init__.py" in archive.namelist()


def test_demo_inline_backend_editable(demo_pkg_inline: Path, tmp_path: Path) -> None:
    with ZipFile(tmp_path / run_path(str(demo_pkg_inline / "build.py"))["build_editable"](str(tmp_path))) as archive:
        assert "demo_pkg_inline/__init__.py" in archive.namelist()


def test_demo_inline_backend_metadata_directory(demo_pkg_inline: Path, tmp_path: Path) -> None:
    metadata_dir = tmp_path / "prepared-metadata"
    metadata_dir.mkdir()
    (metadata_dir / "marker.txt").write_text("prepared metadata")
    wheel = run_path(str(demo_pkg_inline / "build.py"))["build_wheel"](
        str(tmp_path), metadata_directory=str(metadata_dir)
    )
    with ZipFile(tmp_path / wheel) as archive:
        assert any(archive.read(name) == b"prepared metadata" for name in archive.namelist())


def test_demo_inline_backend_sdist(demo_pkg_inline: Path, tmp_path: Path) -> None:
    archive_path = tmp_path / run_path(str(demo_pkg_inline / "build.py"))["build_sdist"](str(tmp_path))
    with open_tar(archive_path, "r:gz") as archive:
        assert {"build.py", "pyproject.toml"} <= set(archive.getnames())


@pytest.mark.skipif(not hasattr(CoreConfigSet, "package_root_for_discovery"), reason="requires tox 4.67.16")
def test_uv_package_default_from_package_root(tox_project: ToxProjectCreator, demo_pkg_inline: Path) -> None:
    ini = '[tox]\npackage_root = sub\n[testenv]\ncommands = python -c "import demo_pkg_inline"'
    project = tox_project({"tox.ini": ini})
    copytree(demo_pkg_inline, project.path / "sub")
    project.run().assert_success()


def test_uv_package_root_depends_on_package_env(tox_project: ToxProjectCreator) -> None:
    project = tox_project({"tox.ini": "[tox]\npackage_root = {package_env:sub}", "sub": {"setup.py": ""}})
    result = project.run("c", "-e", "py", "-k", "package")
    result.assert_success()
    assert result.env_conf("py")["package"] == "skip"


def test_uv_package_root_before_tox_4_67_16(tox_project: ToxProjectCreator, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delattr(CoreConfigSet, "package_root_for_discovery", raising=False)
    project = tox_project({"tox.ini": "[tox]\npackage_root = sub", "sub": {"setup.py": ""}})
    result = project.run("c", "-e", "py", "-k", "package")
    result.assert_success()
    assert result.env_conf("py")["package"] == "skip"


def test_uv_package_no_pyproject(tox_project: ToxProjectCreator, demo_pkg_no_pyproject: Path) -> None:
    # Tests ability to install uv workspace projects.
    ini = """
    [testenv]

    [testenv:.pkg]
    uv_seed = true
    """
    tox_project({"tox.ini": ini}, base=demo_pkg_no_pyproject).run().assert_success()


@pytest.mark.parametrize(
    ("package", "install_flag"),
    [pytest.param("uv", "--reinstall", id="uv"), pytest.param("uv-editable", "-e", id="uv-editable")],
)
def test_uv_package_uses_package_root(tox_project: ToxProjectCreator, package: str, install_flag: str) -> None:
    project = tox_project({
        "tox.ini": f"[tox]\npackage_root = sub\n[testenv]\npackage = {package}",
        "sub": {"pyproject.toml": '[project]\nname = "demo"\nversion = "0.1.0"'},
    })
    execute_calls = project.patch_execute(lambda request: 0 if "install" in request.run_id else None)

    project.run("-vv").assert_success()

    cmd = next(call[0][3].cmd for call in execute_calls.call_args_list if call[0][3].run_id == "install_package")
    assert cmd[-3:-1] == [install_flag, str(project.path / "sub")]
