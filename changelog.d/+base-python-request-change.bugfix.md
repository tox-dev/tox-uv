Changing the implementation, architecture or interpreter path in `base_python` now recreates the environment. tox-uv
previously kept the old interpreter when the Python version stayed the same, as from `3.11` to `pypy3.11`.
