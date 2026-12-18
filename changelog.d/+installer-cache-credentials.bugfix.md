Keep credentials in index URLs out of the dependency install cache in `.tox-info.json`, so index tokens are not written
to disk and a rotated token no longer reinstalls dependencies.
