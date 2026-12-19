# Changelog

<!-- towncrier release notes start -->

<a name="release-1-40-1"></a>

## 1.40.1 (2026-12-18)

<a name="release-1-40-1-fixed"></a>

### Fixed

- Keep index URL credentials out of `.tox-info.json` so rotating a token no longer reinstalls dependencies
  ([#483](https://github.com/tox-dev/tox-uv/pull/483)) by [@DheerajPiduru52](https://github.com/DheerajPiduru52) and
  [@gaborbernat](https://github.com/gaborbernat).
- Use the `package_root` or `setupdir` from `[tox]` for `uv sync` unless the environment sets its own path
  ([#482](https://github.com/tox-dev/tox-uv/pull/482)) by [@arod19](https://github.com/arod19) and
  [@gaborbernat](https://github.com/gaborbernat).
- With `ignore_base_python_conflict = true`, tox-uv now uses the interpreter tox selects when an environment name
  contains two Python versions, as in `py312-django-3.2` ([#481](https://github.com/tox-dev/tox-uv/pull/481)) by
  [@arod19](https://github.com/arod19) and [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-40-0"></a>

## 1.40.0 (2026-12-17)

<a name="release-1-40-0-added"></a>

### Added

- Resolve workspace dependencies in `tool.uv.sources` lists with `uv` so it can apply each source’s environment marker
  ([#479](https://github.com/tox-dev/tox-uv/pull/479)) by [@baimocn](https://github.com/baimocn) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-39-3"></a>

## 1.39.3 (2026-12-15)

<a name="release-1-39-3-packaging"></a>

### Packaging

- Distribution packagers can set `PYTHON_SBOM_DISABLE=1` to build wheels without installing `python-sbom`
  ([#476](https://github.com/tox-dev/tox-uv/pull/476)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-39-2"></a>

## 1.39.2 (2026-12-14)

<a name="release-1-39-2-fixed"></a>

### Fixed

- Keep `tox config` from creating a virtual environment when it resolves `env_site_packages_dir`. This lets `tox run`
  set up the environment after a configuration check with tox 4.68.4 or later
  ([#474](https://github.com/tox-dev/tox-uv/pull/474)) by [@gaborbernat](https://github.com/gaborbernat). (#473)

<a name="release-1-39-1"></a>

## 1.39.1 (2026-12-14)

<a name="release-1-39-1-fixed"></a>

### Fixed

- With `--skip-env-install`, `uv-venv-lock-runner` now skips `uv sync` and any package supplied with `--installpkg`
  ([#471](https://github.com/tox-dev/tox-uv/pull/471)) by [@pacocartones](https://github.com/pacocartones) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-39-0"></a>

## 1.39.0 (2026-12-13)

<a name="release-1-39-0-added"></a>

### Added

- Install members of a virtual uv workspace as wheels with `uv-venv-lock-runner` and `package = wheel` or `package = uv`
  ([#469](https://github.com/tox-dev/tox-uv/pull/469)) by [@praffulomg](https://github.com/praffulomg) and
  [@gaborbernat](https://github.com/gaborbernat).
- Use `tox --force-dep` to override a dependency declared by the package under test when tox installs its dependencies
  separately with `uv pip install` ([#466](https://github.com/tox-dev/tox-uv/pull/466)) by
  [@vinilpolepalli](https://github.com/vinilpolepalli) and [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-39-0-fixed"></a>

### Fixed

- Honor `skip_missing_interpreters` for each environment, including `uv-venv-lock-runner`. Report setup failures when uv
  can find the requested Python ([#470](https://github.com/tox-dev/tox-uv/pull/470)) by
  [@cosmoh8sgrass](https://github.com/cosmoh8sgrass) and [@gaborbernat](https://github.com/gaborbernat).
- Keep a literal `{opts}` argument in `install_command` when tox distinguishes literal values from placeholders
  ([#467](https://github.com/tox-dev/tox-uv/pull/467)) by [@gaborbernat](https://github.com/gaborbernat).
- Resolve uv workspace dependencies from `package_root` when the packaged project lives below the tox configuration
  directory ([#468](https://github.com/tox-dev/tox-uv/pull/468)) by [@praffulomg](https://github.com/praffulomg) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-38-1"></a>

## 1.38.1 (2026-12-11)

<a name="release-1-38-1-fixed"></a>

### Fixed

- Build the project by default when its build files are in a separate `package_root` and tox is 4.67.16 or later
  ([#465](https://github.com/tox-dev/tox-uv/pull/465)) by [@levox00](https://github.com/levox00) and
  [@gaborbernat](https://github.com/gaborbernat).
- Resolve all uv workspace dependencies in a single editable install of the workspace root, with the extras selected by
  the tox environment ([#464](https://github.com/tox-dev/tox-uv/pull/464)) by [@levox00](https://github.com/levox00) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-38-0"></a>

## 1.38.0 (2026-12-09)

<a name="release-1-38-0-added"></a>

### Added

- Pass `config_settings_build_wheel` to `uv pip install` when installing a `package = sdist` build, as tox does with
  pip, so the wheel built from the sdist gets the same build backend settings
  ([#460](https://github.com/tox-dev/tox-uv/pull/460)) by [@vinilpolepalli](https://github.com/vinilpolepalli) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-12"></a>

## 1.37.12 (2026-12-06)

<a name="release-1-37-12-fixed"></a>

### Fixed

- Accept `--skip-uv-sync` in `tox -e <env>` (the legacy command) and `tox run-parallel` (`tox p`), not only in `tox run`
  and `tox exec` ([#459](https://github.com/tox-dev/tox-uv/pull/459)) by
  [@vinilpolepalli](https://github.com/vinilpolepalli) and [@gaborbernat](https://github.com/gaborbernat).
- Keep `--locked` for `uv sync` when `UV_FROZEN` is set to `n` or `f`, which uv reads as false
  ([#458](https://github.com/tox-dev/tox-uv/pull/458)) by [@vinilpolepalli](https://github.com/vinilpolepalli).

<a name="release-1-37-11"></a>

## 1.37.11 (2026-12-04)

<a name="release-1-37-11-fixed"></a>

### Fixed

- Ignore a `TOX_UV_NO_PEP723` value that is not a boolean, with a warning, as tox does for its own flags; before, a
  value such as `y` stopped every tox command with a `TypeError` traceback
  ([#457](https://github.com/tox-dev/tox-uv/pull/457)) by [@vinilpolepalli](https://github.com/vinilpolepalli) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-10"></a>

## 1.37.10 (2026-11-27)

<a name="release-1-37-10-fixed"></a>

### Fixed

- Recreate the environment when `uv_resolution`, `pip_pre`, or a resolution-affecting `UV_*` variable changes, as
  `uv pip install` kept the installed versions that still satisfied the requirements
  ([#451](https://github.com/tox-dev/tox-uv/pull/451)) by [@mansur-akhmadi](https://github.com/mansur-akhmadi) and
  [@gaborbernat](https://github.com/gaborbernat).
- tox-uv now tries each `base_python` entry in order and uses the first one uv finds installed, as tox's virtualenv
  runner does; before, it only ever used the first entry. When uv finds none of them, the first entry is used, so uv can
  still download a managed interpreter for it ([#453](https://github.com/tox-dev/tox-uv/pull/453)) by
  [@draarivpatel-ui](https://github.com/draarivpatel-ui) and [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-10-documentation"></a>

### Documentation

- Clarify that `uv-venv-pep-723` requires the tox-uv plugin and remains available when `TOX_UV_NO_PEP723=1`
  ([#445](https://github.com/tox-dev/tox-uv/pull/445)) by [@akzarma](https://github.com/akzarma) and
  [@gaborbernat](https://github.com/gaborbernat).
- Drop `installed` from the `uv_python_preference` values listed in the option description, as current uv rejects it
  ([#454](https://github.com/tox-dev/tox-uv/pull/454)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-9"></a>

## 1.37.9 (2026-11-18)

<a name="release-1-37-9-packaging"></a>

### Packaging

- Include a CycloneDX SBOM in the `tox-uv` wheel, alongside the existing SBOM in `tox-uv-bare`
  ([#442](https://github.com/tox-dev/tox-uv/pull/442)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-8"></a>

## 1.37.8 (2026-11-18)

<a name="release-1-37-8-fixed"></a>

### Fixed

- Install built wheels and source distributions from paths containing URI-special characters such as `#`
  ([#431](https://github.com/tox-dev/tox-uv/pull/431)) by [@subotac](https://github.com/subotac) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-8-packaging"></a>

### Packaging

- Every wheel now carries a [PEP 770](https://peps.python.org/pep-0770/) CycloneDX SBOM in its `.dist-info/sboms`
  directory, written at build time by [python-sbom](https://github.com/tox-dev/python-sbom)
  ([#428](https://github.com/tox-dev/tox-uv/pull/428)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-7"></a>

## 1.37.7 (2026-11-07)

<a name="release-1-37-7-fixed"></a>

### Fixed

- With `uv_resolution` and `dependency_groups` both set, `deps` lines are now kept as written when combined with the
  groups, so a `-r`/`-c` file, an option or a comment no longer crashes tox with an invalid requirement error.

  Environments with an older dependency cache are recreated once on upgrade
  ([#424](https://github.com/tox-dev/tox-uv/pull/424)) by [@qodelicious](https://github.com/qodelicious) and
  [@gaborbernat](https://github.com/gaborbernat).

- `package = uv` and `package = uv-editable` now install the project from `package_root` (`setupdir`) instead of the tox
  root ([#425](https://github.com/tox-dev/tox-uv/pull/425)) by [@qodelicious](https://github.com/qodelicious) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-6"></a>

## 1.37.6 (2026-11-06)

<a name="release-1-37-6-fixed"></a>

### Fixed

- A package dependency that names a uv workspace member is now matched against `tool.uv.sources` by its normalized name,
  so `Demo_Foo` and `demo-foo` count as the same member instead of being sent to the index
  ([#417](https://github.com/tox-dev/tox-uv/pull/417)) by [@qodelicious](https://github.com/qodelicious) and
  [@gaborbernat](https://github.com/gaborbernat).
- Point `{env_site_packages_dir}` at `lib/python3.13t/site-packages` for free-threaded environments, instead of a
  `lib/python3.13/site-packages` directory that does not exist ([#416](https://github.com/tox-dev/tox-uv/pull/416)) by
  [@qodelicious](https://github.com/qodelicious) and [@gaborbernat](https://github.com/gaborbernat).
- Preserve debug and free-threaded flags when selecting Python for a tox environment. Changing either flag recreates the
  environment, so `py313d` and `py313td` do not reuse an interpreter with different build options
  ([#420](https://github.com/tox-dev/tox-uv/pull/420)) by [@gaborbernat](https://github.com/gaborbernat).
- Recreate the environment when `system_site_packages` changes. `uv venv --system-site-packages` only applies while the
  environment is being created, so flipping the setting left the old `pyvenv.cfg` in place and the change had no effect
  ([#418](https://github.com/tox-dev/tox-uv/pull/418)) by [@abhishekcpp007](https://github.com/abhishekcpp007) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-5"></a>

## 1.37.5 (2026-11-04)

<a name="release-1-37-4"></a>

## 1.37.4 (2026-11-03)

<a name="release-1-37-4-fixed"></a>

### Fixed

- Honor an explicitly configured absolute `base_python` path in Python-versioned environments instead of selecting
  another matching interpreter ([#411](https://github.com/tox-dev/tox-uv/pull/411)) by
  [@mayankdhingra02](https://github.com/mayankdhingra02) and [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-3"></a>

## 1.37.3 (2026-10-31)

<a name="release-1-37-3-fixed"></a>

### Fixed

- Preserve explicitly requested Python patch versions in `base_python` when creating uv environments
  ([#404](https://github.com/tox-dev/tox-uv/pull/404)) by [@zombieli](https://github.com/zombieli) and
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-2"></a>

## 1.37.2 (2026-10-27)

<a name="release-1-37-2-documentation"></a>

### Documentation

- Document listing `tox-uv` in the tox `requires` setting ([#400](https://github.com/tox-dev/tox-uv/pull/400)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-2-security"></a>

### Security

- Require `uv` 0.13.4 or later in the `tox-uv` meta package, which ships updated root certificates for
  [GHSA-hq85-5cpj-mr62](https://github.com/astral-sh/uv/security/advisories/GHSA-hq85-5cpj-mr62)
  ([#399](https://github.com/tox-dev/tox-uv/pull/399)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-1"></a>

## 1.37.1 (2026-10-27)

<a name="release-1-37-1-fixed"></a>

### Fixed

- Fix repository links in the PyPI project description ([#391](https://github.com/tox-dev/tox-uv/pull/391)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-0"></a>

## 1.37.0 (2026-10-10)

<a name="release-1-37-0-added"></a>

### Added

- Require Python 3.11 ([#383](https://github.com/tox-dev/tox-uv/pull/383)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-37-0-changes"></a>

### Changes

- Use Python 3.15 by default ([#383](https://github.com/tox-dev/tox-uv/pull/383)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-36-1"></a>

## 1.36.1 (2026-09-29)

<a name="release-1-36-1-fixed"></a>

### Fixed

- Honor `VIRTUALENV_SYSTEM_SITE_PACKAGES` when choosing the default for `system_site_packages`
  ([#376](https://github.com/tox-dev/tox-uv/pull/376)) by [@glaziermag](https://github.com/glaziermag).
- Align the installer with tox 4.59 API changes ([#366](https://github.com/tox-dev/tox-uv/pull/366)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-36-0"></a>

## 1.36.0 (2026-07-21)

<a name="release-1-36-0-added"></a>

### Added

- Support Python 3.15 ([#358](https://github.com/tox-dev/tox-uv/pull/358)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-35-2"></a>

## 1.35.2 (2026-05-05)

<a name="release-1-35-2-fixed"></a>

### Fixed

- Apply constraints to all packages ([#332](https://github.com/tox-dev/tox-uv/pull/332)) by
  [@stephenfin](https://github.com/stephenfin).
- Honor `--recreate` in the lock runner ([#338](https://github.com/tox-dev/tox-uv/pull/338)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-35-1"></a>

## 1.35.1 (2026-04-10)

<a name="release-1-35-1-fixed"></a>

### Fixed

- Honor `UV_FROZEN` and `--frozen` in the lock runner ([#327](https://github.com/tox-dev/tox-uv/pull/327)) by
  [@alexholtz](https://github.com/alexholtz).

<a name="release-1-35-0"></a>

## 1.35.0 (2026-04-09)

<a name="release-1-35-0-added"></a>

### Added

- Handle machine and architecture in Python version specifications ([#321](https://github.com/tox-dev/tox-uv/pull/321))
  by [@griels](https://github.com/griels).

<a name="release-1-35-0-fixed"></a>

### Fixed

- Invalidate installer cache when `UV_*` environment variables change
  ([#325](https://github.com/tox-dev/tox-uv/pull/325)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-34-0"></a>

## 1.34.0 (2026-03-30)

<a name="release-1-34-0-added"></a>

### Added

- Support PEP 723 inline script metadata ([#319](https://github.com/tox-dev/tox-uv/pull/319)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-33-4"></a>

## 1.33.4 (2026-03-12)

<a name="release-1-33-4-fixed"></a>

### Fixed

- Remove the `tox_uv` namespace conflict from the meta distribution ([#314](https://github.com/tox-dev/tox-uv/pull/314))
  by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-33-3"></a>

## 1.33.3 (2026-03-12)

<a name="release-1-33-3-fixed"></a>

### Fixed

- Reject non-Python environment names as interpreter specifications ([#312](https://github.com/tox-dev/tox-uv/pull/312))
  by [@gaborbernat](https://github.com/gaborbernat).
- Resolve environment names ending in digits ([#313](https://github.com/tox-dev/tox-uv/pull/313)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-33-2"></a>

## 1.33.2 (2026-03-10)

<a name="release-1-33-2-fixed"></a>

### Fixed

- Resolve the Python specification when tox provides a fallback path
  ([#308](https://github.com/tox-dev/tox-uv/pull/308)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-33-1"></a>

## 1.33.1 (2026-03-02)

<a name="release-1-33-1-fixed"></a>

### Fixed

- Use `PythonInfo` from its new virtualenv location ([#303](https://github.com/tox-dev/tox-uv/pull/303)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-33-0"></a>

## 1.33.0 (2026-02-25)

<a name="release-1-33-0-fixed"></a>

### Fixed

- Set the virtualenv prompt to the project directory and environment name
  ([#298](https://github.com/tox-dev/tox-uv/pull/298)) by [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-32-1"></a>

## 1.32.1 (2026-02-24)

<a name="release-1-32-1-documentation"></a>

### Documentation

- Show the full README on the tox-uv PyPI page ([#297](https://github.com/tox-dev/tox-uv/pull/297)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-32-0"></a>

## 1.32.0 (2026-02-24)

<a name="release-1-32-0-added"></a>

### Added

- Publish separate `tox-uv` and `tox-uv-bare` distributions ([#296](https://github.com/tox-dev/tox-uv/pull/296)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-31-0"></a>

## 1.31.0 (2026-02-24)

<a name="release-1-31-0-fixed"></a>

### Fixed

- Combine dependencies and dependency groups when resolving with uv ([#294](https://github.com/tox-dev/tox-uv/pull/294))
  by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-30-0"></a>

## 1.30.0 (2026-02-23)

<a name="release-1-30-0-added"></a>

### Added

- Honor `uv_python_preference` ([#264](https://github.com/tox-dev/tox-uv/pull/264)) by
  [@sgaist](https://github.com/sgaist).
- Configure `only_groups` for uv sync ([#293](https://github.com/tox-dev/tox-uv/pull/293)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-30-0-fixed"></a>

### Fixed

- Accept `uv` and `uv-editable` package types in the lock runner ([#287](https://github.com/tox-dev/tox-uv/pull/287)) by
  [@gaborbernat](https://github.com/gaborbernat).
- Handle list-valued uv sources ([#289](https://github.com/tox-dev/tox-uv/pull/289)) by
  [@gaborbernat](https://github.com/gaborbernat).
- Honor `setupdir` when locating `pyproject.toml` ([#290](https://github.com/tox-dev/tox-uv/pull/290)) by
  [@gaborbernat](https://github.com/gaborbernat).
- Resolve a relative work directory with `changedir` ([#291](https://github.com/tox-dev/tox-uv/pull/291)) by
  [@gaborbernat](https://github.com/gaborbernat).
- Use the bundled uv binary for uv sync ([#292](https://github.com/tox-dev/tox-uv/pull/292)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-29-0"></a>

## 1.29.0 (2025-10-09)

<a name="release-1-29-0-added"></a>

### Added

- End support for Python 3.9 ([#255](https://github.com/tox-dev/tox-uv/pull/255)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-29-0-fixed"></a>

### Fixed

- Call the `tox_on_install()` hook in the lock runner ([#241](https://github.com/tox-dev/tox-uv/pull/241)) by
  [@Viicos](https://github.com/Viicos).

<a name="release-1-28-1"></a>

## 1.28.1 (2025-10-09)

<a name="release-1-28-1-fixed"></a>

### Fixed

- Avoid a managed-Python preference collision for issue #253 ([#254](https://github.com/tox-dev/tox-uv/pull/254)) by
  [@CharString](https://github.com/CharString).

<a name="release-1-28-0"></a>

## 1.28.0 (2025-08-14)

<a name="release-1-28-0-fixed"></a>

### Fixed

- Install sourced packages from uv workspaces ([#234](https://github.com/tox-dev/tox-uv/pull/234)) by
  [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-27-0"></a>

## 1.27.0 (2025-08-07)

<a name="release-1-27-0-added"></a>

### Added

- Allow uv sync without the `--locked` flag ([#231](https://github.com/tox-dev/tox-uv/pull/231)) by
  [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-26-2"></a>

## 1.26.2 (2025-07-21)

<a name="release-1-26-2-fixed"></a>

### Fixed

- Honor `skip_missing_interpreters` with uv 0.8 ([#223](https://github.com/tox-dev/tox-uv/pull/223)) by
  [@ziima](https://github.com/ziima).

<a name="release-1-26-1"></a>

## 1.26.1 (2025-06-23)

<a name="release-1-26-1-added"></a>

### Added

- Support Python 3.14 ([#211](https://github.com/tox-dev/tox-uv/pull/211)) by [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-26-1-fixed"></a>

### Fixed

- Recreate a virtualenv when its Python interpreter is missing ([#216](https://github.com/tox-dev/tox-uv/pull/216)) by
  [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-26-0"></a>

## 1.26.0 (2025-05-27)

<a name="release-1-26-0-added"></a>

### Added

- Honor `uv_resolution` in the lock runner ([#205](https://github.com/tox-dev/tox-uv/pull/205)) by
  [@effigies](https://github.com/effigies).
- Support free-threaded Python ([#203](https://github.com/tox-dev/tox-uv/pull/203)) by
  [@khneal](https://github.com/khneal).

<a name="release-1-26-0-fixed"></a>

### Fixed

- Accept both `pip_pre` and `uv_resolution` ([#204](https://github.com/tox-dev/tox-uv/pull/204)) by
  [@effigies](https://github.com/effigies).

<a name="release-1-25-0"></a>

## 1.25.0 (2025-02-21)

<a name="release-1-25-0-added"></a>

### Added

- Delegate packaging and dependency handling to uv ([#180](https://github.com/tox-dev/tox-uv/pull/180)) by
  [@paveldikov](https://github.com/paveldikov).

<a name="release-1-24-1"></a>

## 1.24.1 (2025-02-19)

<a name="release-1-24-0"></a>

## 1.24.0 (2025-02-19)

<a name="release-1-24-0-added"></a>

### Added

- Handle architecture in `base_python` on Windows ([#178](https://github.com/tox-dev/tox-uv/pull/178)) by
  [@schlamar](https://github.com/schlamar).

<a name="release-1-23-2"></a>

## 1.23.2 (2025-02-15)

<a name="release-1-23-2-changes"></a>

### Changes

- Use `--locked` instead of `--frozen` for uv sync ([#177](https://github.com/tox-dev/tox-uv/pull/177)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-23-1"></a>

## 1.23.1 (2025-02-13)

<a name="release-1-23-1-fixed"></a>

### Fixed

- Avoid a crash when an existing environment uses `env_site_packages_dir` in a replacement
  ([#175](https://github.com/tox-dev/tox-uv/pull/175)) by [@gaborbernat](https://github.com/gaborbernat).
- Reinstall wheel projects when using lock files ([#176](https://github.com/tox-dev/tox-uv/pull/176)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-23-0"></a>

## 1.23.0 (2025-02-07)

<a name="release-1-23-0-added"></a>

### Added

- Allow editable, wheel, and skipped package modes in the lock runner
  ([#173](https://github.com/tox-dev/tox-uv/pull/173)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-22-1"></a>

## 1.22.1 (2025-02-05)

<a name="release-1-22-1-fixed"></a>

### Fixed

- Exclude default dependency groups when another group is selected ([#169](https://github.com/tox-dev/tox-uv/pull/169))
  by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-22-0"></a>

## 1.22.0 (2025-02-04)

<a name="release-1-22-0-added"></a>

### Added

- Allow skipping uv sync for lock runner via CLI flag ([#168](https://github.com/tox-dev/tox-uv/pull/168)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-21-1"></a>

## 1.21.1 (2025-02-04)

<a name="release-1-21-1-documentation"></a>

### Documentation

- Fix the README table of contents ([#166](https://github.com/tox-dev/tox-uv/pull/166)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-21-0"></a>

## 1.21.0 (2025-02-04)

<a name="release-1-21-0-fixed"></a>

### Fixed

- Replace broken `with_dev` handling with `no_default_groups` ([#165](https://github.com/tox-dev/tox-uv/pull/165)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-20-2"></a>

## 1.20.2 (2025-01-28)

<a name="release-1-20-2-fixed"></a>

### Fixed

- Avoid false warnings when `UV_CONSTRAINT` is absent ([#162](https://github.com/tox-dev/tox-uv/pull/162)) by
  [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-20-1"></a>

## 1.20.1 (2025-01-22)

<a name="release-1-20-1-fixed"></a>

### Fixed

- Read `UV_PYTHON_PREFERENCE` when `set_env` uses `env_site_packages_dir`
  ([#160](https://github.com/tox-dev/tox-uv/pull/160)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-20-0"></a>

## 1.20.0 (2025-01-21)

<a name="release-1-20-0-added"></a>

### Added

- Honor the `UV_PYTHON_PREFERENCE` environment variable ([#159](https://github.com/tox-dev/tox-uv/pull/159)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-19-1"></a>

## 1.19.1 (2025-01-20)

<a name="release-1-19-1-fixed"></a>

### Fixed

- Select the Python version in the lock runner ([#158](https://github.com/tox-dev/tox-uv/pull/158)) by
  [@evan-lloyd](https://github.com/evan-lloyd).

<a name="release-1-19-0"></a>

## 1.19.0 (2025-01-16)

<a name="release-1-19-0-added"></a>

### Added

- Warn when pip constraints are set without matching uv constraints ([#154](https://github.com/tox-dev/tox-uv/pull/154))
  by [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-18-0"></a>

## 1.18.0 (2025-01-16)

<a name="release-1-18-0-changes"></a>

### Changes

- Prefer the system Python for uv sync ([#148](https://github.com/tox-dev/tox-uv/pull/148)) by
  [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-17-0"></a>

## 1.17.0 (2024-12-30)

<a name="release-1-17-0-added"></a>

### Added

- Support `system_site_packages` like tox ([#147](https://github.com/tox-dev/tox-uv/pull/147)) by
  [@ssbarnea](https://github.com/ssbarnea).

<a name="release-1-16-2"></a>

## 1.16.2 (2024-12-20)

<a name="release-1-16-2-fixed"></a>

### Fixed

- Pass the Python implementation to uv with `-p` ([#143](https://github.com/tox-dev/tox-uv/pull/143)) by
  [@kurtmckee](https://github.com/kurtmckee).

<a name="release-1-16-1"></a>

## 1.16.1 (2024-12-05)

<a name="release-1-16-1-fixed"></a>

### Fixed

- Resolve a PyPy interpreter when the major version is unspecified ([#136](https://github.com/tox-dev/tox-uv/pull/136))
  by [@kurtmckee](https://github.com/kurtmckee).

<a name="release-1-16-0"></a>

## 1.16.0 (2024-10-30)

<a name="release-1-16-0-added"></a>

### Added

- Support dependency groups ([#118](https://github.com/tox-dev/tox-uv/pull/118)) by
  [@gaborbernat](https://github.com/gaborbernat).
- Support `dependency_groups` in TOML configuration ([#119](https://github.com/tox-dev/tox-uv/pull/119)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-16-0-fixed"></a>

### Fixed

- Accept `uv_sync_flags` in TOML configuration ([#119](https://github.com/tox-dev/tox-uv/pull/119)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-16-0-documentation"></a>

### Documentation

- Explain how to temporarily disable tox-uv ([#112](https://github.com/tox-dev/tox-uv/pull/112)) by
  [@hroncok](https://github.com/hroncok).

<a name="release-1-15-0"></a>

## 1.15.0 (2024-10-11)

<a name="release-1-15-0-added"></a>

### Added

- Allow passing extra flags to uv sync ([#107](https://github.com/tox-dev/tox-uv/pull/107)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-14-2"></a>

## 1.14.2 (2024-10-11)

<a name="release-1-14-2-fixed"></a>

### Fixed

- Suppress uv output when tox is not verbose ([#106](https://github.com/tox-dev/tox-uv/pull/106)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-14-1"></a>

## 1.14.1 (2024-10-11)

<a name="release-1-14-1-fixed"></a>

### Fixed

- Pass uv verbosity only when requested by tox ([#105](https://github.com/tox-dev/tox-uv/pull/105)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-14-0"></a>

## 1.14.0 (2024-10-11)

<a name="release-1-14-0-added"></a>

### Added

- End support for Python 3.8 ([#104](https://github.com/tox-dev/tox-uv/pull/104)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-14-0-fixed"></a>

### Fixed

- Match pip verbosity when running uv sync ([#104](https://github.com/tox-dev/tox-uv/pull/104)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-13-1"></a>

## 1.13.1 (2024-10-11)

<a name="release-1-13-0"></a>

## 1.13.0 (2024-09-19)

<a name="release-1-13-0-added"></a>

### Added

- Install project packages with lock files ([#96](https://github.com/tox-dev/tox-uv/pull/96)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-12-1"></a>

## 1.12.1 (2024-09-19)

<a name="release-1-12-1-changes"></a>

### Changes

- Stop installing development dependencies by default ([#95](https://github.com/tox-dev/tox-uv/pull/95)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-12-1-documentation"></a>

### Documentation

- Document dependency handling in the lock runner ([#94](https://github.com/tox-dev/tox-uv/pull/94)) by
  [@hynek](https://github.com/hynek).

<a name="release-1-12-0"></a>

## 1.12.0 (2024-09-19)

<a name="release-1-12-0-added"></a>

### Added

- Support `uv.lock` files ([#91](https://github.com/tox-dev/tox-uv/pull/91)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-11-4"></a>

## 1.11.4 (2024-09-17)

<a name="release-1-11-3"></a>

## 1.11.3 (2024-09-07)

<a name="release-1-11-3-documentation"></a>

### Documentation

- Fix a README link ([#79](https://github.com/tox-dev/tox-uv/pull/79)) by
  [@pmbarrett314](https://github.com/pmbarrett314).
- Fix the discussion link ([#87](https://github.com/tox-dev/tox-uv/pull/87)) by
  [@RomainBrault](https://github.com/RomainBrault).

<a name="release-1-11-2"></a>

## 1.11.2 (2024-08-13)

<a name="release-1-11-2-fixed"></a>

### Fixed

- Resolve conflicting base Python settings ([#77](https://github.com/tox-dev/tox-uv/pull/77)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-11-1"></a>

## 1.11.1 (2024-08-02)

<a name="release-1-11-0"></a>

## 1.11.0 (2024-07-29)

<a name="release-1-11-0-added"></a>

### Added

- Support skipped missing interpreters ([#71](https://github.com/tox-dev/tox-uv/pull/71)) by
  [@RomainBrault](https://github.com/RomainBrault).
- Honor Python installation preferences ([#70](https://github.com/tox-dev/tox-uv/pull/70)) by
  [@RomainBrault](https://github.com/RomainBrault).

<a name="release-1-10-0"></a>

## 1.10.0 (2024-07-26)

<a name="release-1-10-0-added"></a>

### Added

- Accept an absolute path for `base_python` ([#69](https://github.com/tox-dev/tox-uv/pull/69)) by
  [@paveldikov](https://github.com/paveldikov).

<a name="release-1-9-1"></a>

## 1.9.1 (2024-06-27)

<a name="release-1-9-1-fixed"></a>

### Fixed

- Run inside an active uv virtualenv ([#66](https://github.com/tox-dev/tox-uv/pull/66)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-0"></a>

## 1.9.0 (2024-05-29)

<a name="release-1-9-0-added"></a>

### Added

- Create uv virtualenvs inside the tox directory and expose uv to them
  ([#59](https://github.com/tox-dev/tox-uv/pull/59)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-9-0-changes"></a>

### Changes

- Remove the `VIRTUAL_ENV=${Python_ROOT_DIR}` workaround ([#57](https://github.com/tox-dev/tox-uv/pull/57)) by
  [@zanieb](https://github.com/zanieb).

<a name="release-1-8-2"></a>

## 1.8.2 (2024-04-30)

<a name="release-1-8-2-fixed"></a>

### Fixed

- Select the requested interpreter ([#53](https://github.com/tox-dev/tox-uv/pull/53)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-8-1"></a>

## 1.8.1 (2024-04-30)

<a name="release-1-8-1-fixed"></a>

### Fixed

- Check whether an environment exists ([#52](https://github.com/tox-dev/tox-uv/pull/52)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-8-0"></a>

## 1.8.0 (2024-04-29)

<a name="release-1-8-0-added"></a>

### Added

- Add PyPy support ([#51](https://github.com/tox-dev/tox-uv/pull/51)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-7-0"></a>

## 1.7.0 (2024-03-16)

<a name="release-1-7-0-changes"></a>

### Changes

- Pass `sys.executable` to uv when its version matches ([#40](https://github.com/tox-dev/tox-uv/pull/40)) by
  [@ppentchev](https://github.com/ppentchev).

<a name="release-1-6-0"></a>

## 1.6.0 (2024-03-14)

<a name="release-1-6-0-added"></a>

### Added

- Configure `uv_resolution` for tox environments ([#39](https://github.com/tox-dev/tox-uv/pull/39)) by
  [@Stealthii](https://github.com/Stealthii).

<a name="release-1-6-0-fixed"></a>

### Fixed

- Suppress color in `uv pip freeze` output ([#37](https://github.com/tox-dev/tox-uv/pull/37)) by
  [@Stealthii](https://github.com/Stealthii).

<a name="release-1-5-1"></a>

## 1.5.1 (2024-03-07)

<a name="release-1-5-1-fixed"></a>

### Fixed

- Validate the package name before installing an sdist, wheel, or editable project
  ([#33](https://github.com/tox-dev/tox-uv/pull/33)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-5-0"></a>

## 1.5.0 (2024-03-06)

<a name="release-1-5-0-added"></a>

### Added

- Show the uv version in `tox --version` ([#29](https://github.com/tox-dev/tox-uv/pull/29)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-4-0"></a>

## 1.4.0 (2024-02-21)

<a name="release-1-4-0-added"></a>

### Added

- Pass commonly used environment variables to uv ([#26](https://github.com/tox-dev/tox-uv/pull/26)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-3-2"></a>

## 1.3.2 (2024-02-20)

<a name="release-1-3-2-added"></a>

### Added

- Support Windows ([#19](https://github.com/tox-dev/tox-uv/pull/19)) by [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-3-1"></a>

## 1.3.1 (2024-02-20)

<a name="release-1-3-1-fixed"></a>

### Fixed

- Use the public uv binary lookup API in uv 0.1.6 ([#25](https://github.com/tox-dev/tox-uv/pull/25)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-3-0"></a>

## 1.3.0 (2024-02-19)

<a name="release-1-3-0-added"></a>

### Added

- Support major-only Python environment names ([#20](https://github.com/tox-dev/tox-uv/pull/20)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-3-0-changes"></a>

### Changes

- Enable uv verbose output when tox uses `-vv` ([#20](https://github.com/tox-dev/tox-uv/pull/20)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-3-0-documentation"></a>

### Documentation

- Fix README grammar and typos ([#8](https://github.com/tox-dev/tox-uv/pull/8)) by
  [@edgarrmondragon](https://github.com/edgarrmondragon).
- Document tox as a dependency ([#12](https://github.com/tox-dev/tox-uv/pull/12)) by
  [@hugovk](https://github.com/hugovk).

<a name="release-1-2-0"></a>

## 1.2.0 (2024-02-17)

<a name="release-1-2-0-added"></a>

### Added

- Use uv for packaging environments ([#7](https://github.com/tox-dev/tox-uv/pull/7)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-1-0"></a>

## 1.1.0 (2024-02-16)

<a name="release-1-1-0-changes"></a>

### Changes

- Use uv instead of pip to freeze dependencies ([#5](https://github.com/tox-dev/tox-uv/pull/5)) by
  [@gaborbernat](https://github.com/gaborbernat).
- Stop adding seed packages by default ([#6](https://github.com/tox-dev/tox-uv/pull/6)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-0-2"></a>

## 1.0.2 (2024-02-16)

<a name="release-1-0-2-fixed"></a>

### Fixed

- Include the implementation when building the wheel ([#3](https://github.com/tox-dev/tox-uv/pull/3)) by
  [@gaborbernat](https://github.com/gaborbernat).

<a name="release-1-0-1"></a>

## 1.0.1 (2024-02-16)

<a name="release-1-0-0"></a>

## 1.0.0 (2024-02-16)
