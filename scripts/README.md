# scripts

- `run_dev.py`: development runs made before the seal (`baseline`, `power`, `connectivity`).
- `run_extension.py`: the sealed extension, 36 simulator calls into results/extension/. It refuses to start if a sealed file changed and refuses to overwrite existing results.
- `analyze_extension.py`: the primary analysis, `python3 scripts/analyze_extension.py results/extension/runs.json <out.json>`.
- `common.py`: shared paths and the receipted simulator call.

The first extension results are kept as written. Do not rerun the extension into results/extension/.
