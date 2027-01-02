# tox-uv

[![PyPI version](https://badge.fury.io/py/tox-uv.svg)](https://badge.fury.io/py/tox-uv)
[![PyPI Supported Python Versions](https://img.shields.io/pypi/pyversions/tox-uv.svg)](https://pypi.python.org/pypi/tox-uv/)
[![check](https://github.com/tox-dev/tox-uv/actions/workflows/check.yaml/badge.svg)](https://github.com/tox-dev/tox-uv/actions/workflows/check.yaml)
[![Downloads](https://static.pepy.tech/badge/tox-uv/month)](https://pepy.tech/project/tox-uv)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/tox-dev/tox-uv/badge)](https://scorecard.dev/viewer/?uri=github.com/tox-dev/tox-uv)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/16256/badge)](https://www.bestpractices.dev/projects/16256)

**tox-uv** is a `tox` plugin, which replaces `virtualenv` and pip with `uv` in your `tox` environments. Note that you
will get both the benefits (performance) or downsides (bugs) of `uv`.

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

<!--ts-->

- [How to use](#how-to-use)
  - [Require it from the project](#require-it-from-the-project)
  - [Installation options](#installation-options)
  - [uv discovery](#uv-discovery)
- [tox environment types provided](#tox-environment-types-provided)
- [PEP 723 inline script metadata](#pep-723-inline-script-metadata)
- [uv.lock support](#uvlock-support)
  - [package](#package)
  - [extras](#extras)
  - [no_default_groups](#no_default_groups)
  - [dependency_groups](#dependency_groups)
  - [only_groups](#only_groups)
  - [uv_sync_flags](#uv_sync_flags)
  - [uv_sync_locked](#uv_sync_locked)
  - [External package support](#external-package-support)
- [Environment creation](#environment-creation)
  - [uv_seed](#uv_seed)
  - [uv_python_preference](#uv_python_preference)
- [Package installation](#package-installation)
- [uv_resolution](#uv_resolution)

<!--te-->

## How to use

Install `tox-uv` into the environment of your tox, and it will replace `virtualenv` and `pip` for all runs:

```bash
uv tool install tox --with tox-uv # use uv to install
tox --version # validate you are using the installed tox
tox r -e py312 # will use uv
tox --runner virtualenv r -e py312 # will use virtualenv+pip
```

If your `install_command` calls `pip`, remove the override to use the default `uv pip install`. By default, `uv` creates
environments without `pip`, so `python -m pip` can fail with `No module named pip`. If you need to keep the command, set
[`uv_seed = true`](#uv_seed) in that tox environment.

### Require it from the project

To make every contributor's tox use `uv` without asking them to install the plugin, list it in the
[`requires`](https://tox.wiki/en/latest/reference/config.html#requires) setting of your tox configuration:

```toml
# tox.toml
requires = ["tox>=4", "tox-uv>=1"]
```

```ini
# tox.ini
[tox]
requires =
    tox>=4
    tox-uv>=1
```

When the tox that runs lacks `tox-uv`, tox builds a
[provisioned environment](https://tox.wiki/en/latest/reference/config.html#provision_tox_env) with the listed packages
and reruns itself from there. That first step still uses `virtualenv` and `pip`, because the plugin is not loaded yet;
installing `tox-uv` next to tox, as shown above, skips it. If `uv` is already on the `PATH`, require `tox-uv-bare`
instead to avoid installing a second copy of `uv` into the provisioned environment.

### Installation options

`tox-uv` is distributed as two packages:

- **`tox-uv`** (recommended): Meta package that includes both the plugin and a bundled `uv` binary. This ensures `uv` is
  always available and provides the best out-of-box experience.

- **`tox-uv-bare`**: Plugin-only package without the bundled `uv` binary. Use this in containerized environments
  (Docker, Kubernetes) where `uv` is pre-installed in the system to avoid downloading duplicate binaries.

Example Docker usage with `tox-uv-bare`:

```dockerfile
FROM python:3.12
RUN pip install uv tox tox-uv-bare
# uv is already in the container, no need to bundle it again
```

### uv discovery

`tox-uv` discovers the `uv` binary in the following order:

1. **`TOX_UV_PATH` environment variable**: Explicitly specify the `uv` binary location. Useful for testing custom `uv`
   builds or when `uv` is installed in a non-standard location.

   ```bash
   export TOX_UV_PATH=/custom/path/to/uv
   tox r
   ```

1. **Bundled `uv`** (when using `tox-uv` meta package): Uses the `uv` binary included with the `tox-uv` package.

1. **System `uv`** (when using `tox-uv-bare` or if bundled `uv` not found): Searches for `uv` in your system `PATH`.

If `uv` cannot be found, `tox-uv` will raise an error with installation instructions.

## tox environment types provided

This package will provide the following new tox environments:

- `uv-venv-runner` is the ID for the tox environments [runner](https://tox.wiki/en/4.12.1/config.html#runner) for
  environments not using a lock file.
- `uv-venv-lock-runner` is the ID for the tox environments [runner](https://tox.wiki/en/4.12.1/config.html#runner) for
  environments using `uv.lock` (note we can’t detect the presence of the `uv.lock` file to enable this because that
  would break environments not using the lock file - such as your linter).
- `uv-venv-pep-723` is the ID for the [PEP 723](https://peps.python.org/pep-0723/) inline script metadata runner. See
  [how to select it](#pep-723-inline-script-metadata).
- `uv-venv-pep-517` is the ID for the PEP-517 packaging environment.
- `uv-venv-cmd-builder` is the ID for the external cmd builder.

## PEP 723 inline script metadata

[PEP 723](https://peps.python.org/pep-0723/) lets Python scripts declare their dependencies and required Python version
inline via comment blocks.

Given a script `tools/check.py`:

```python
# /// script
# requires-python = ">=3.12"
# dependencies = ["requests>=2.31", "rich"]
# ///

import requests
from rich import print

print(requests.get("https://httpbin.org/get").json())
```

Configure tox to run it:

```ini
[testenv:check]
runner = virtualenv-pep-723
script = tools/check.py
```

With the tox-uv plugin installed, `virtualenv-pep-723` uses uv by default. Set `TOX_UV_NO_PEP723=1` to use tox's
built-in virtualenv and pip implementation for this runner. A value tox does not read as a boolean, such as `y`, is
ignored with a warning.

Use `runner = uv-venv-pep-723` to select uv explicitly, even when `TOX_UV_NO_PEP723=1`. Install the plugin in tox's
environment with either `tox-uv` or `tox-uv-bare` (see [installation options](#installation-options)).

Run with `tox r -e check`. Positional arguments are forwarded: `tox r -e check -- --verbose`.

To override the default command (which runs the script), set `commands` as usual:

```ini
[testenv:check]
runner = virtualenv-pep-723
script = tools/check.py
commands = python -m pytest tests/
```

## uv.lock support

If you want for a tox environment to use `uv sync` with a `uv.lock` file you need to change for that tox environment the
`runner` to `uv-venv-lock-runner`. Furthermore, should in such environments you use the `extras` config to instruct `uv`
to install the specified extras, for example (this example is for the `tox.ini`, for other formats see the documentation
[here](https://tox.wiki/en/latest/config.html#discovery-and-file-types)):

```ini

[testenv:fix]
description = run code formatter and linter (auto-fix)
skip_install = true
deps =
    pre-commit-uv>=4.1.1
commands =
    pre-commit run --all-files --show-diff-on-failure

[testenv:type]
runner = uv-venv-lock-runner
description = run type checker via mypy
commands =
    mypy {posargs:src}

[testenv:dev]
runner = uv-venv-lock-runner
description = dev environment
extras =
    dev
    test
    type
commands =
    uv pip tree
```

In this example:

- `fix` will use the `uv-venv-runner` and use `uv pip install` to install dependencies to the environment.
- `type` will use the `uv-venv-lock-runner` and use `uv sync` to install dependencies to the environment without any
  extra group.
- `dev` will use the `uv-venv-lock-runner` and use `uv sync` to install dependencies to the environment with the `dev`,
  `test` and `type` extra groups.

Note that when using `uv-venv-lock-runner`, _all_ dependencies will come from the lock file, controlled by `extras`.
Therefore, options like `deps` are ignored (and all others
[enumerated here](https://tox.wiki/en/stable/config.html#python-run) as Python run flags).

If `pyproject.toml` and `uv.lock` live in a subdirectory, set `package_root = sub` (or `setupdir = sub`) in `[tox]`. The
lock runner runs `uv sync` in that directory. Relative paths start at `tox_root`. Set `package_root = .` in an
environment to use the lock file at the root instead.

Pass tox's `--skip-env-install` to reuse an existing environment without running `uv sync`.

### `package`

How to install the source tree package, must be one of:

- `skip` - do not install the project,
- `wheel` - install the project as a non-editable wheel,
- `sdist` - build a source distribution and install the project from it (`uv-venv-runner` only),
- `editable` - install the project in editable mode (default for `uv-venv-lock-runner`),
- `uv` - with `uv-venv-runner` uses uv directly to install the project (bypassing tox's PEP-517 packaging), with
  `uv-venv-lock-runner` behaves like `wheel`,
- `uv-editable` - with `uv-venv-runner` uses uv directly to install in editable mode (bypassing tox's PEP-517
  packaging), with `uv-venv-lock-runner` behaves like `editable`.

By default, `uv-venv-runner` uses `sdist` when it finds `pyproject.toml`, `setup.py`, or `setup.cfg` in the tox root.
With tox 4.67.16 or later, it also checks `package_root` when tox can resolve that path before environment setup. It
skips packaging when neither location contains a build file.

With `uv-venv-runner`, prefer `uv`/`uv-editable` when you need non-standard features of `uv`, such as `tool.uv.sources`.
With `uv-venv-lock-runner`, `uv sync` already handles installation natively so all modes work through it.

Running `tox --force-dep "tomli==1.2.3"` overrides a requirement such as `tomli>=2` in the project metadata when
`uv-venv-runner` installs dependencies separately for `wheel`, `sdist`, `editable` or `editable-legacy`. The override
does not apply to dependencies that `uv` resolves itself, including those installed via `uv`, `uv-editable` or
`uv sync`.

With `uv-venv-runner`, `uv` and `uv-editable` install from `package_root` (also named `setupdir`). Set
`package_root = sub` in `[tox]` when the project's build configuration is in a `sub` directory beside `tox.ini`. For
`wheel`, `sdist`, and `editable`, tox-uv checks for workspace dependencies in `pyproject.toml` under `package_root` and
beside the tox configuration. If a `tool.uv.sources` list contains a `workspace = true` entry, tox-uv lets `uv` select
the source using its environment markers. The build environment can override `package_root`, including a separate
`wheel_build_env`. If both directories contain project metadata, use
[tox 4.67.5 or later](https://github.com/tox-dev/tox/pull/4321) so tox reads dependencies from the build environment's
package root.

At the root of a [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/) without a `[project]` table,
use `uv-venv-lock-runner` with `package = wheel` or `package = uv` to install members as wheels. Set
`uv_sync_flags = --all-packages` in `tox.ini` to include every member. The runner asks `uv` to rebuild the selected
members listed in `uv.lock` so the next run picks up source edits. If you let `uv sync` update the lockfile with
`uv_sync_locked = false`, the member list can change, so the runner reinstalls all dependencies.

### `extras`

A list of string that selects, which extra groups you want to install with `uv sync`. By default, it is empty.

### `no_default_groups`

A boolean flag to toggle installation of the `uv`
[default development groups](https://docs.astral.sh/uv/concepts/projects/dependencies/#default-groups). By default, it
will be `true` if the `dependency_groups` is not empty and `false` otherwise.

### `dependency_groups`

Specify [PEP 735 – Dependency Groups](https://peps.python.org/pep-0735/) to install **in addition to** the project and
its dependencies (maps to `uv sync --group`). For example, `dependency_groups = ["test", "docs"]` installs the project,
its default dependencies, and the `test` and `docs` groups.

### `only_groups`

Install **only** these [PEP 735 – Dependency Groups](https://peps.python.org/pep-0735/), excluding the project and all
other dependencies (maps to `uv sync --only-group`). Use this when you need a dependency group in complete isolation,
such as CI tooling from a private index. For example, `only_groups = ["ci"]` installs only the `ci` group without the
project or any of its dependencies.

**Key difference**: `dependency_groups` adds groups to the standard install, while `only_groups` replaces the entire
install with just those groups.

### `uv_sync_flags`

A list of strings, containing additional flags to pass to uv sync (useful because some flags are not configurable via
environment variables). For example, if you want to install the package in non editable mode and keep extra packages
installed into the environment you can do:

```ini
uv_sync_flags = --no-editable, --inexact
```

If `--frozen` is included in `uv_sync_flags`, tox-uv will automatically suppress the implicit `--locked` argument since
the two flags are mutually exclusive in uv:

```ini
uv_sync_flags = --frozen
```

### `uv_sync_locked`

By default tox-uv will call `uv sync` with `--locked` argument, which is incompatible with other arguments like
`--prerelease` or `--upgrade ` that you might want to add to `uv_sync_flags` for some test scenarios. You can set this
to `false` to avoid such conflicts.

If the `UV_FROZEN` environment variable is set to a truthy value, tox-uv will automatically suppress `--locked` and pass
`--frozen` to `uv sync` instead. This is useful in CI environments where the lockfile was created on a different
platform and platform-specific metadata validation should be skipped:

```bash
UV_FROZEN=1 tox
```

### External package support

Should tox be invoked with the [`--installpkg`](https://tox.wiki/en/stable/cli_interface.html#tox-run---installpkg) flag
(the argument **must** be either a wheel or source distribution) the sync operation will run with `--no-install-project`
and `uv pip install` will be used afterward to install the provided package. With `--skip-env-install`, tox skips both
steps. Use `--skip-uv-sync` to skip only the sync and still install the package.

## Environment creation

We use `uv venv` to create virtual environments. This process can be configured with the following options:

Use `py313d` to request a debug CPython build or `py313td` to request a free-threaded debug build. A matching
interpreter must be available to [uv](https://docs.astral.sh/uv/concepts/python-versions/#requesting-a-version).

Set `base_python = ">=3.11,<3.12"` in `tox.toml` to request Python 3.11. Changing the range recreates the environment.

With several `base_python` entries, tox-uv uses the first one `uv` finds installed under the
[`uv_python_preference`](#uv_python_preference) setting. When none is installed, it picks the first entry, skipping
absolute paths that are not interpreters, and `uv` may download it as a managed interpreter. The check reads tox's own
environment variables, not the `set_env` and `pass_env` view `uv venv` gets, so an interpreter location such as
`UV_PYTHON_INSTALL_DIR` or `XDG_DATA_HOME` set differently in the two can change which entry is picked.

### `uv_seed`

This flag, set on a tox environment level, controls if the created virtual environment injects `pip`, `setuptools` and
`wheel` into the created virtual environment or not. By default, it is off. You will need to set this if you have a
project that uses the old legacy-editable mode, or your project doesn’t support the `pyproject.toml` powered isolated
build model.

### `uv_python_preference`

This flag, set on a tox environment level, controls how `uv` select the Python interpreter.

By default, `uv` will attempt to use Python versions found on the system and only download managed interpreters when
necessary. However, It is possible to adjust `uv`'s Python version selection preference with the
[python-preference](https://docs.astral.sh/uv/concepts/python-versions/#adjusting-python-version-preferences) option.

### `system_site_packages` (`sitepackages`)

Create virtual environments with access to globally installed packages. `VIRTUALENV_SYSTEM_SITE_PACKAGES` sets the
default. Changing the setting recreates the environment. See
[tox's `system_site_packages` option](https://tox.wiki/en/latest/config.html#system_site_packages).

## Package installation

tox-uv installs packages with `uv pip`.

In a custom `install_command`, `{opts}` marks where to insert options for `pip_pre` and `uv_resolution`. If you omit
`{opts}`, tox-uv appends the options. With [placeholder support in tox](https://github.com/tox-dev/tox/pull/4713),
`--cache-dir {env:CACHE} {opts}` keeps the cache directory even when `CACHE` is `{opts}`. Older versions of tox treat
the first `{opts}` argument as the placeholder.

### `uv_resolution`

This flag, set on a tox environment level, informs `uv` of the desired [resolution strategy]:

- `highest` - (default) selects the highest version of a package satisfying the constraints.
- `lowest` - install the **lowest** compatible versions for all dependencies, both **direct** and **transitive**.
- `lowest-direct` - opt for the **lowest** compatible versions for all **direct** dependencies, while using the
  **latest** compatible versions for all **transitive** dependencies.

This is an `uv` specific feature that may be used as an alternative to frozen constraints for test environments if the
intention is to validate the lower bounds of your dependencies during test executions. In environments that install with
`uv pip`, changing the strategy recreates the environment, as described in
[Cache invalidation for `UV_*` environment variables](#cache-invalidation-for-uv_-environment-variables).

**Note**: When using `uv_resolution` with `dependency_groups`, all dependencies from both `deps` and `dependency_groups`
are combined into a single install operation. This ensures the resolution strategy applies correctly across all
requirements, preventing sequential installations from resolving transitive dependencies before the strategy can apply
to overlapping direct dependencies.

`deps` can include requirements files (`-r`), constraints files (`-c`), installer options, and comments when combined
with `dependency_groups`.

### Cache invalidation for `UV_*` environment variables

tox-uv records a curated set of `UV_*` environment variables, `uv_resolution`, and `pip_pre` with the environment. When
any of them changes, via `set_env` or in the environment tox passes through, the environment is recreated so that uv
resolves with the new settings; `uv pip install` keeps installed versions that still satisfy the requirements. tox-uv
passes index URLs to uv unchanged but strips credentials before caching them in `.tox-info.json`. Rotating a token alone
does not reinstall dependencies or recreate the environment. The tracked variables are:

`UV_BUILD_CONSTRAINT`, `UV_CONFIG_FILE`, `UV_CONSTRAINT`, `UV_DEFAULT_INDEX`, `UV_EXCLUDE`, `UV_EXCLUDE_NEWER`,
`UV_EXTRA_INDEX_URL`, `UV_FIND_LINKS`, `UV_FORK_STRATEGY`, `UV_INDEX`, `UV_INDEX_STRATEGY`, `UV_INDEX_URL`,
`UV_KEYRING_PROVIDER`, `UV_NO_BINARY`, `UV_NO_BINARY_PACKAGE`, `UV_NO_BUILD`, `UV_NO_BUILD_PACKAGE`, `UV_NO_CONFIG`,
`UV_NO_EDITABLE`, `UV_NO_INDEX`, `UV_NO_SOURCES`, `UV_NO_SOURCES_PACKAGE`, `UV_NO_VERIFY_HASHES`, `UV_OFFLINE`,
`UV_OVERRIDE`, `UV_PRERELEASE`, `UV_REQUIRE_HASHES`, `UV_RESOLUTION`, `UV_TORCH_BACKEND`.

`UV_KEYRING_PROVIDER`, `UV_NO_VERIFY_HASHES`, `UV_OFFLINE` and `UV_REQUIRE_HASHES` only change how packages are fetched
or checked, so changing them does not recreate the environment, and going offline keeps a working one. Installing a
package with `--installpkg` under `uv-venv-lock-runner` does not recreate either, as `uv sync` installs from the lock
file.

Variables that do not affect resolution (e.g. `UV_CONCURRENT_DOWNLOADS`, `UV_NO_PROGRESS`, `UV_CACHE_DIR`) are not
tracked and changing them will not recreate the environment.

[resolution strategy]: https://github.com/astral-sh/uv/blob/0.1.20/README.md#resolution-strategy
