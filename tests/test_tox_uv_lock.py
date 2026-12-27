from __future__ import annotations

import shutil
import sys
from typing import TYPE_CHECKING

import pytest
from tox.config.sets import CoreConfigSet

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture
    from tox.pytest import ToxProjectCreator


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_lock_with_setupdir(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.ini": """\
[testenv]
runner = uv-venv-lock-runner
package_root = src
""",
    })
    (project.path / "src").mkdir()
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest", "-vv").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"
    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "-v",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--directory",
                str(project.path / "src"),
                "--locked",
                "--python-preference",
                "system",
                "-v",
                "-p",
                sys.executable,
            ],
        ),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_lock_inherits_core_package_root(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.ini": """\
[tox]
package_root = src
[testenv]
runner = uv-venv-lock-runner
[testenv:override]
package_root = .
""",
    })
    (project.path / "src").mkdir()
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest", "-e", "py,override").assert_success()

    sync_cmds = {
        call[0][0].conf.name: call[0][3].cmd for call in execute_calls.call_args_list if call[0][3].run_id == "uv-sync"
    }
    assert sync_cmds["py"][:4] == [shutil.which("uv"), "sync", "--directory", str(project.path / "src")]
    assert "--directory" not in sync_cmds["override"]


def test_uv_lock_setupdir_before_tox_4_67_5(tox_project: ToxProjectCreator, mocker: MockerFixture) -> None:
    contains = CoreConfigSet.__contains__
    mocker.patch.object(
        CoreConfigSet,
        "__contains__",
        autospec=True,
        side_effect=lambda core, key: key != "package_root" and contains(core, key),
    )
    project = tox_project({"tox.ini": "[tox]\nsetupdir = sub\n[testenv]\nrunner = uv-venv-lock-runner"})
    result = project.run("c", "-e", "py", "-k", "package_root")
    result.assert_success()
    assert result.env_conf("py")["package_root"] == project.path / "sub"


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_lock_list_dependencies_command(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.ini": """
    [testenv]
    runner = uv-venv-lock-runner
    extras =
        type
        dev
    commands = python hello
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("--list-dependencies", "-vv").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"
    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "-v",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--extra",
                "dev",
                "--extra",
                "type",
                "-v",
                "-p",
                sys.executable,
            ],
        ),
        ("py", "freeze", [uv, "--color", "never", "pip", "freeze"]),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
@pytest.mark.parametrize(
    ("cli_args", "v_args"),
    [
        pytest.param([], [], id="default"),
        pytest.param(["-v"], [], id="v"),
        pytest.param(["-vv"], ["-v"], id="vv"),
        pytest.param(["-vvv"], ["-v"], id="vvv"),
    ],
)
def test_uv_lock_command(tox_project: ToxProjectCreator, cli_args: list[str], v_args: list[str]) -> None:
    project = tox_project({
        "tox.ini": """
    [testenv]
    runner = uv-venv-lock-runner
    extras =
        type
        dev
    commands = python hello
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run(*cli_args).assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"
    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                *v_args,
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--extra",
                "dev",
                "--extra",
                "type",
                *v_args,
                "-p",
                sys.executable,
            ],
        ),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected
    show_uv_output = execute_calls.call_args_list[1].args[4]
    assert show_uv_output is bool(cli_args)


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_lock_with_default_groups(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.ini": """
    [testenv]
    runner = uv-venv-lock-runner
    no_default_groups = False
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("-vv").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"
    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "-v",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        ("py", "uv-sync", [uv, "sync", "--locked", "--python-preference", "system", "-v", "-p", sys.executable]),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
@pytest.mark.parametrize(
    "name",
    [
        pytest.param("tox_uv-1.12.2-py3-none-any.whl", id="tox_uv-1.12.2-py3-none-any.whl"),
        pytest.param("tox_uv-1.12.2.tar.gz", id="tox_uv-1.12.2.tar.gz"),
    ],
)
def test_uv_lock_with_install_pkg(tox_project: ToxProjectCreator, name: str) -> None:
    project = tox_project({
        "tox.ini": """
    [testenv]
    runner = uv-venv-lock-runner
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    wheel = project.path / name
    wheel.write_text("")
    project.run("-vv", "run", "--installpkg", str(wheel)).assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"
    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "-v",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--no-install-project",
                "-v",
                "-p",
                sys.executable,
            ],
        ),
        (
            "py",
            "install_external",
            [uv, "pip", "install", "--reinstall", "--no-deps", f"tox-uv@{wheel.as_uri()}", "-v"],
        ),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
@pytest.mark.parametrize(
    ("uv_sync_locked", "locked_flags"),
    [
        pytest.param(True, ["--locked"], id="locked"),
        pytest.param(False, [], id="unlocked"),
    ],
)
def test_uv_sync_extra_flags(tox_project: ToxProjectCreator, *, uv_sync_locked: bool, locked_flags: list[str]) -> None:
    uv_sync_locked_str = str(uv_sync_locked).lower()
    project = tox_project({
        "tox.ini": f"""
    [testenv]
    runner = uv-venv-lock-runner
    no_default_groups = false
    uv_sync_flags = --no-editable, --inexact
    uv_sync_locked = {uv_sync_locked_str}
    commands = python hello
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run().assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                *locked_flags,
                "--python-preference",
                "system",
                "--no-editable",
                "--inexact",
                "-p",
                sys.executable,
            ],
        ),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_sync_extra_flags_toml(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.toml": """
    [env_run_base]
    runner = "uv-venv-lock-runner"
    no_default_groups = false
    uv_sync_flags = ["--no-editable", "--inexact"]
    commands = [["python", "hello"]]
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run().assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--no-editable",
                "--inexact",
                "-p",
                sys.executable,
            ],
        ),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
@pytest.mark.parametrize(
    ("env", "tox_ini_extra"),
    [
        pytest.param({"UV_FROZEN": "1"}, "", id="uv_frozen_env"),
        pytest.param({"UV_FROZEN": "1"}, "uv_sync_locked = false", id="frozen_env_with_locked_disabled"),
        pytest.param({}, "uv_sync_flags = --frozen", id="frozen_flag"),
    ],
)
def test_uv_sync_frozen_suppresses_locked(
    tox_project: ToxProjectCreator,
    monkeypatch: pytest.MonkeyPatch,
    env: dict[str, str],
    tox_ini_extra: str,
) -> None:
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    project = tox_project({
        "tox.ini": f"""
    [testenv]
    runner = uv-venv-lock-runner
    no_default_groups = false
    {tox_ini_extra}
    commands = python hello
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run().assert_success()

    uv_sync_cmd = next(i[0][3].cmd for i in execute_calls.call_args_list if i[0][3].run_id == "uv-sync")
    assert "--locked" not in uv_sync_cmd
    assert "--frozen" in uv_sync_cmd


@pytest.mark.usefixtures("clear_python_preference_env_var")
@pytest.mark.parametrize("value", ["0", "n", "F", "no", "off", "false"])
def test_uv_sync_false_uv_frozen_keeps_locked(
    tox_project: ToxProjectCreator, monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("UV_FROZEN", value)
    project = tox_project({
        "tox.ini": """
    [testenv]
    runner = uv-venv-lock-runner
    no_default_groups = false
    commands = python hello
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run().assert_success()

    uv_sync_cmd = next(i[0][3].cmd for i in execute_calls.call_args_list if i[0][3].run_id == "uv-sync")
    assert "--locked" in uv_sync_cmd
    assert "--frozen" not in uv_sync_cmd


@pytest.mark.parametrize(
    "frozen",
    [
        pytest.param(("1", "--no-frozen"), id="environment"),
        pytest.param(("0", "--frozen, --no-frozen"), id="flags"),
    ],
)
@pytest.mark.parametrize(
    ("locked_config", "exit_code"),
    [
        pytest.param("", 1, id="default-locked"),
        pytest.param("\nuv_sync_locked = false", 0, id="unlocked"),
    ],
)
def test_uv_sync_cancelled_frozen_preserves_locked(
    tox_project: ToxProjectCreator,
    monkeypatch: pytest.MonkeyPatch,
    frozen: tuple[str, str],
    locked_config: str,
    exit_code: int,
) -> None:
    frozen_env, flags = frozen
    monkeypatch.setenv("UV_OFFLINE", "1")
    monkeypatch.delenv("UV_LOCKED", raising=False)
    monkeypatch.delenv("UV_FROZEN", raising=False)
    project = tox_project({
        "tox.ini": "[testenv]\nrunner = uv-venv-lock-runner\npackage = skip\nuv_sync_locked = false",
        "pyproject.toml": '[project]\nname = "demo"\nversion = "0.0.1"\ndependencies = []',
    })
    project.run("run", "--notest").assert_success()
    lockfile = project.path / "uv.lock"
    original_lock = lockfile.read_bytes()

    pyproject = project.path / "pyproject.toml"
    pyproject.write_text(pyproject.read_text(encoding="utf-8").replace("0.0.1", "0.0.2"), encoding="utf-8")
    config = f"[testenv]\nrunner = uv-venv-lock-runner\npackage = skip\nuv_sync_flags = {flags}{locked_config}"
    (project.path / "tox.ini").write_text(config, encoding="utf-8")
    monkeypatch.setenv("UV_FROZEN", frozen_env)

    result = project.run("run", "--notest")
    assert result.code == exit_code
    assert ("needs to be updated" in result.err) == bool(exit_code)
    assert (lockfile.read_bytes() == original_lock) == bool(exit_code)


def test_uv_sync_explicit_locked_overrides_frozen_env(
    tox_project: ToxProjectCreator, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("UV_OFFLINE", "1")
    monkeypatch.delenv("UV_LOCKED", raising=False)
    monkeypatch.delenv("UV_FROZEN", raising=False)
    project = tox_project({
        "tox.ini": "[testenv]\nrunner = uv-venv-lock-runner\npackage = skip\nuv_sync_locked = false",
        "pyproject.toml": '[project]\nname = "demo"\nversion = "0.0.1"\ndependencies = []',
    })
    project.run("run", "--notest").assert_success()
    lockfile = project.path / "uv.lock"
    original_lock = lockfile.read_bytes()
    (project.path / "tox.ini").write_text(
        "[testenv]\nrunner = uv-venv-lock-runner\npackage = skip\nuv_sync_flags = --locked", encoding="utf-8"
    )
    monkeypatch.setenv("UV_FROZEN", "1")

    project.run("run", "--notest").assert_success()
    assert lockfile.read_bytes() == original_lock


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_sync_dependency_groups(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.toml": """
    [env_run_base]
    runner = "uv-venv-lock-runner"
    with_dev = true
    dependency_groups = ["test", "type"]
    commands = [["python", "hello"]]
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run().assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--no-default-groups",
                "--group",
                "test",
                "--group",
                "type",
                "-p",
                sys.executable,
            ],
        ),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected


@pytest.mark.parametrize(
    ("uv_python_preference", "injected"),
    [
        pytest.param("none", [], id="on"),
        pytest.param("system", ["--python-preference", "system"], id="off"),
    ],
)
def test_uv_sync_uv_python_preference(
    tox_project: ToxProjectCreator, uv_python_preference: str, injected: list[str]
) -> None:
    project = tox_project({
        "tox.toml": f"""
    [env_run_base]
    runner = "uv-venv-lock-runner"
    with_dev = true
    dependency_groups = ["test", "type"]
    commands = [["python", "hello"]]
    uv_python_preference = "{uv_python_preference}"
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run().assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                *injected,
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                *injected,
                "--no-default-groups",
                "--group",
                "test",
                "--group",
                "type",
                "-p",
                sys.executable,
            ],
        ),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected


@pytest.mark.parametrize("command", ["run", "run-parallel", "legacy"])
def test_skip_uv_sync(tox_project: ToxProjectCreator, monkeypatch: pytest.MonkeyPatch, command: str) -> None:
    monkeypatch.delenv("UV_PYTHON_PREFERENCE", raising=False)
    project = tox_project({
        "tox.toml": """
    [env_run_base]
    runner = "uv-venv-lock-runner"
    commands = [["python", "hello"]]
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run(command, "--skip-uv-sync").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
@pytest.mark.parametrize(
    "args",
    [
        pytest.param([], id="sync"),
        pytest.param(["--installpkg", "demo-1-py3-none-any.whl"], id="installpkg"),
    ],
)
def test_skip_env_install(tox_project: ToxProjectCreator, args: list[str]) -> None:
    project = tox_project({
        "tox.toml": """
    [env_run_base]
    runner = "uv-venv-lock-runner"
    commands = [["python", "--version"]]
    """,
        "demo-1-py3-none-any.whl": "",
    })
    result = project.run("run", "--skip-env-install", *args)
    result.assert_success()

    assert "Python " in result.out
    assert "skip installing dependencies and package" in result.out


@pytest.mark.parametrize("package", [pytest.param("wheel", id="wheel"), pytest.param("uv", id="uv")])
@pytest.mark.parametrize(
    ("files", "reinstall"),
    [
        pytest.param({"pyproject.toml": '[project]\nname = "demo"'}, ["--reinstall-package", "demo"], id="project"),
        pytest.param(
            {"pyproject.toml": '[tool.uv.workspace]\nmembers = ["packages/*"]'},
            [],
            id="missing-lock",
        ),
        pytest.param(
            {
                "pyproject.toml": '[tool.uv.workspace]\nmembers = ["packages/*"]',
                "uv.lock": '[manifest]\nmembers = ["first", "second"]',
            },
            ["--reinstall-package", "first", "--reinstall-package", "second"],
            id="locked-workspace",
        ),
    ],
)
@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_package_non_editable(
    tox_project: ToxProjectCreator, package: str, files: dict[str, str], reinstall: list[str]
) -> None:
    project = tox_project({
        "tox.toml": f"""
            [env_run_base]
            runner = "uv-venv-lock-runner"
            package = "{package}"
            uv_sync_flags = ["--all-packages"]
            """,
        **files,
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--no-editable",
                *reinstall,
                "--all-packages",
                "-p",
                sys.executable,
            ],
        ),
    ]
    assert calls == expected


@pytest.mark.parametrize("package", [pytest.param("wheel", id="wheel"), pytest.param("uv", id="uv")])
@pytest.mark.parametrize(
    "files",
    [
        pytest.param({}, id="missing"),
        pytest.param({"pyproject.toml": "[tool.uv]"}, id="no-workspace"),
        pytest.param({"pyproject.toml": "[project]\n[tool.uv.workspace]"}, id="unnamed-project"),
    ],
)
def test_uv_package_non_editable_missing_name(
    tox_project: ToxProjectCreator, package: str, files: dict[str, str]
) -> None:
    project = tox_project({
        "tox.toml": f"""
            [env_run_base]
            runner = "uv-venv-lock-runner"
            package = "{package}"
            """,
        **files,
    })
    result = project.run("run", "--notest")
    result.assert_failed()
    assert "Could not detect project name" in result.out


@pytest.mark.parametrize(
    ("config", "args", "lock", "expected"),
    [
        pytest.param(
            "set_env = UV_LOCKED=1",
            (),
            {"uv.lock": '[manifest]\nmembers = ["demo"]'},
            ["--reinstall-package", "demo"],
            id="locked-env",
        ),
        pytest.param("", (), {}, ["--reinstall"], id="unlocked"),
        pytest.param("uv_sync_flags = --reinstall", (), {}, ["--reinstall"], id="explicit"),
        pytest.param("", ("--recreate",), {}, ["--reinstall"], id="recreate"),
        pytest.param("uv_sync_flags = --force-reinstall", (), {}, ["--force-reinstall"], id="alias"),
        pytest.param("uv_sync_flags = --no-reinstall", (), {}, ["--no-reinstall"], id="no-reinstall"),
        pytest.param("uv_sync_flags = --locked, --no-locked", (), {}, ["--reinstall"], id="unlock"),
        pytest.param("uv_sync_flags = --frozen, --no-frozen", (), {}, ["--reinstall"], id="unfreeze"),
        pytest.param(
            "uv_sync_flags = --frozen",
            (),
            {"uv.lock": '[manifest]\nmembers = ["demo"]'},
            ["--reinstall-package", "demo"],
            id="frozen",
        ),
    ],
)
def test_workspace_reinstall(
    tox_project: ToxProjectCreator, config: str, args: tuple[str, ...], lock: dict[str, str], expected: list[str]
) -> None:
    project = tox_project({
        "tox.ini": f"""
            [testenv]
            runner = uv-venv-lock-runner
            package = wheel
            uv_sync_locked = false
            {config}
            """,
        "pyproject.toml": '[tool.uv.workspace]\nmembers = ["demo"]',
        **lock,
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest", *args).assert_success()
    (cmd,) = [call.args[3].cmd for call in execute_calls.call_args_list if call.args[3].run_id == "uv-sync"]
    assert [arg for arg in cmd if "reinstall" in arg or arg == "demo"] == expected


def test_uv_package_uv_editable(tox_project: ToxProjectCreator, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("UV_PYTHON_PREFERENCE", raising=False)
    project = tox_project({
        "tox.toml": """
            [env_run_base]
            runner = "uv-venv-lock-runner"
            package = "uv-editable"
            """,
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "-p",
                sys.executable,
            ],
        ),
    ]
    assert calls == expected


def test_skip_uv_package_skip(tox_project: ToxProjectCreator, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("UV_PYTHON_PREFERENCE", raising=False)
    project = tox_project({
        "tox.toml": """
    [env_run_base]
    runner = "uv-venv-lock-runner"
    package = "skip"
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"

    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--no-install-project",
                "-p",
                sys.executable,
            ],
        ),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_lock_ith_resolution(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.ini": """
    [testenv]
    runner = uv-venv-lock-runner
    uv_resolution = highest
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest").assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"
    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--resolution",
                "highest",
                "-p",
                sys.executable,
            ],
        ),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
def test_uv_sync_only_groups(tox_project: ToxProjectCreator) -> None:
    project = tox_project({
        "tox.toml": """\
[env_run_base]
runner = "uv-venv-lock-runner"
only_groups = ["ci"]
commands = [["python", "hello"]]
"""
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run().assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv = shutil.which("uv")
    prompt = f"{project.path.name}[py]"
    expected = [
        (
            "py",
            "venv",
            [
                uv,
                "venv",
                "-p",
                sys.executable,
                "--allow-existing",
                f"--prompt={prompt}",
                "--python-preference",
                "system",
                str(project.path / ".tox" / "py"),
            ],
        ),
        (
            "py",
            "uv-sync",
            [
                uv,
                "sync",
                "--locked",
                "--python-preference",
                "system",
                "--only-group",
                "ci",
                "-p",
                sys.executable,
            ],
        ),
        ("py", "commands[0]", ["python", "hello"]),
    ]
    assert calls == expected


@pytest.mark.usefixtures("clear_python_preference_env_var")
@pytest.mark.parametrize(
    ("extra_tox_ini", "run_args", "expected_count"),
    [
        pytest.param("", ("--recreate",), 1, id="recreate-adds-reinstall"),
        pytest.param("uv_sync_flags = --reinstall", ("--recreate",), 1, id="recreate-skips-when-user-set"),
        pytest.param("", (), 0, id="no-recreate-omits-reinstall"),
    ],
)
def test_uv_lock_recreate_reinstall(
    tox_project: ToxProjectCreator, extra_tox_ini: str, run_args: tuple[str, ...], expected_count: int
) -> None:
    project = tox_project({
        "tox.ini": f"""
    [testenv]
    runner = uv-venv-lock-runner
    {extra_tox_ini}
    """
    })
    execute_calls = project.patch_execute(lambda request: 0 if request.run_id != "venv" else None)
    project.run("run", "--notest", *run_args).assert_success()

    calls = [(i[0][0].conf.name, i[0][3].run_id, i[0][3].cmd) for i in execute_calls.call_args_list]
    uv_sync_call = next(c for c in calls if c[1] == "uv-sync")
    assert uv_sync_call[2].count("--reinstall") == expected_count


@pytest.mark.parametrize(
    ("core_skip", "env_skip", "expected_code", "expected_status"),
    [
        pytest.param("false", "true", 1, "SKIP", id="env-overrides-core-false"),
        pytest.param("true", "false", 2, "FAIL", id="env-overrides-core-true"),
    ],
)
def test_uv_lock_skip_missing_interpreters_per_env(
    tox_project: ToxProjectCreator,
    core_skip: str,
    env_skip: str,
    expected_code: int,
    expected_status: str,
) -> None:
    project = tox_project({
        "tox.ini": (
            f"[tox]\nskip_missing_interpreters = {core_skip}\n"
            f"[testenv]\nrunner = uv-venv-lock-runner\nbase_python = 1.0\nskip_missing_interpreters = {env_skip}\n"
        )
    })
    result = project.run("-vv")
    result.assert_failed(code=expected_code)
    assert f"py: {expected_status}" in result.out


@pytest.mark.parametrize(
    ("env_skip", "expected_message", "expected_status"),
    [
        pytest.param("false", "could not find python interpreter matching any of the specs", "FAIL code 1", id="fail"),
        pytest.param("true", "skipped because could not find python interpreter", "SKIP", id="skip"),
    ],
)
def test_uv_lock_missing_absolute_base_python(
    tox_project: ToxProjectCreator,
    tmp_path: Path,
    env_skip: str,
    expected_message: str,
    expected_status: str,
) -> None:
    missing = tmp_path / "missing-python"
    project = tox_project({
        "tox.ini": (
            "[testenv]\n"
            "runner = uv-venv-lock-runner\n"
            f"base_python = {missing}\n"
            f"skip_missing_interpreters = {env_skip}\n"
        )
    })
    result = project.run("-vv")
    result.assert_failed(code=1)
    assert expected_message in result.out
    assert f"py: {expected_status}" in result.out
    assert "internal error" not in result.out
