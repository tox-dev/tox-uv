tox-uv now passes a version range in `base_python`, such as `>=3.11,<3.13`, to uv. It previously ignored the range and
used any available interpreter.
