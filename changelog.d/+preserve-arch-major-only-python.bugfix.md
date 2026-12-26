Preserve resolvable architecture and machine constraints in uv Python specs for major-only and versionless `base_python`
requests (such as `python3-32`, `python3-arm64`, and `python-64`) without pinning unspecified Linux libc to `gnu`, while
keeping explicit minor/micro `0` versions (such as `python3.0` and `python3.0.4`) distinct in both specs and environment
reuse caches.
