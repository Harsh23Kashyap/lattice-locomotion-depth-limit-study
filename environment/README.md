# Environment

Python 3.13 with numpy and pytest, pinned by uv.

## Fresh machine

1. Install uv (https://docs.astral.sh/uv/) from a release binary or a package manager; it fetches Python 3.13 if none is present.
2. From this folder:

```
uv sync --frozen
```

If you want the environment in a specific place, set `UV_PROJECT_ENVIRONMENT=<path>` first; the runners expect `environment/.venv`.

3. From the package folder, check it:

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

## Files

- pyproject.toml: the two direct pins (numpy 2.5.5, pytest 9.2.0) and the Python range.
- uv.lock: the full resolved set with hashes. Do not edit by hand; `uv lock` regenerates it.
- .python-version: 3.13.

No credentials, network services or compiled toolchain are needed. The runners call the simulator with a minimal environment (PATH, PYTHONPATH and PYTHONHASHSEED only).
