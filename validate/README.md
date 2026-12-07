# validate

- `validate_extension.py`: a standard-library validator that imports no simulator or runner code. From the package folder, `python3 -B validate/validate_extension.py --dry` prints its checks and planted-corruption tests without writing; without `--dry` it writes results/extension-validation.json and refuses if that file exists.
- `clean_rerun.py`: re-runs all 36 extension calls into results/rerun/ with their original arguments, about 3 minutes. It refuses to start if results/rerun/ exists, so run it in a copy of the package with results/rerun/ and results/rerun.json removed.
