Pass `config_settings_build_wheel` to `uv pip install` when installing a `package = sdist` build, as tox does with pip,
so the wheel built from the sdist gets the same build backend settings.
