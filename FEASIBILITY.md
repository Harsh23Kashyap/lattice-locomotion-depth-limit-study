# Feasibility

Checked 2026-12-02 on this laptop (Apple M4 Pro, macOS 26.7.3, CPU only).

## Tools

| Tool | Version | Source |
|---|---|---|
| CPython | 3.13.14 | uv-managed interpreter |
| uv | 0.11.31 | Homebrew |
| numpy | 2.5.5 | PyPI wheel, pinned in environment/pyproject.toml and environment/uv.lock |
| pytest | 9.2.0 | PyPI wheel, same lock (pulls iniconfig, packaging, pluggy, pygments) |

## Install commands used

```
cd environment
uv lock
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen
```

## Lockfiles and pinned inputs

- environment/uv.lock, sha256 71021a41eecb6738b285d3dc5fb5d0a9ee2e7bcacf0f8ee339ab902c2eed5003.
- Paper: author copy of Fitch and Butler, ICRA 2007, sha256 37c8d6ee94db2bd769448f5ec3f0d44dcac206bfd5cd1732b99aff9d3eb1dd43 (kept in private/papers/, not redistributed).
- No code, data or model is downloaded: the simulator is a fresh reimplementation (src/srloco/sim.py) and the experiment is synthetic.

## Preflight results

- `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`: 15 passed in 2.69 seconds (last run before the seal).
- Baseline development slice: 6 runs, 6 completed, about 37 seconds in total (side 5 runs 2.7 to 2.9 seconds each, side 10 run 23.4 seconds).
- Disk: the environment and results together are well under the 3 GB package cap (no large files).

## Cost of the sealed extension (estimated, not measured)

26 runs at side 5 at about 3 seconds each, plus 10 runs at side 7. Side 7 was not timed; by the side 5 and side 10 timings it should take 5 to 15 seconds per run. Estimated total: under 5 minutes of CPU time.
