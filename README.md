# Depth-limited mobility test in lattice robot locomotion: a rebuild and one measured extension

An independent study of Fitch and Butler, "Scalable Locomotion for Large Self-Reconfiguring Robots", ICRA 2007. The paper moves a robot built from cube modules across a lattice, with each module planning by value iteration and many modules moving per time step. A move is allowed only if a connecting-cycle search, limited in depth, shows the robot stays connected. The paper calls that test conservative.

## The question

Does the depth limit cost locomotion time against an exact test with no depth limit, for a dense cube moving over flat ground?

## The finding

Cube side 5 (125 modules), 13 of 13 seed pairs complete. The mean paired difference in time steps, depth-limited control minus unbounded treatment, was 0.0 steps (SD 3.37), 95 percent interval -2.03 to 2.03 (paired t, 3-decimal table value 2.179 at 12 degrees of freedom). Both arms averaged 49.08 steps.

Verdict under the sealed protocol: inconclusive, because the half-width of 2.03 steps is above the 1.25-step precision floor. The paired SD of 3.37 was larger than the planning SD of 2.0. The mechanism check also failed: the control refused 133 to 194 moves per run that a global check found safe, but the gain in average parallel actuations (17.34 control, 17.51 treatment) had an interval of -0.60 to 0.95, which includes 0.

At side 7 (5 pairs, descriptive only) the mean paired difference was -0.2 steps, interval -10.49 to 10.09. FINDINGS.md and claims.json hold the full numbers.

## What was reproduced, extended and built

- Reproduced: no code or data was released, so `src/srloco/` is a fresh Python reimplementation of Sections III and IV. Against Table I it came within the 25 percent tolerance written before it ran: side 5 (seeds 1 to 5) 868.4 actuations, 49.0 steps and 17.73 parallel actuations against 1012, 53 and 18.2; side 10 (seed 1) 18435, 187 and 98.58 against 23327, 243 and 96.0. Surface-module counts were not judged because the paper does not state its counting rule. See BASELINE_FIDELITY.md.
- Extended and measured: the paired depth-limit comparison above, 36 simulator calls, under PROTOCOL.md, sealed in results/freeze.json before any evaluation seed ran.
- Built: a static site (`website/`) that shows each seed pair, the two arms side by side and the limits, and exports a seed pair as JSON that `website/tools/check_export.py` checks against the saved runs.

## How to run

All commands run from this folder.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
python3 -B validate/validate_extension.py --dry
cd website && npm ci && npm run build && npm run check && npm run preview
```

The validator with `--dry` prints its checks without writing; without it, it refuses to overwrite results/extension-validation.json. The clean rerun (`python3 -B validate/clean_rerun.py`, about 3 minutes) refuses to start if results/rerun/ exists, so run it in a copy of this folder with results/rerun/ and results/rerun.json removed. The extension runner is `scripts/run_extension.py`; its first results are kept as written and should not be overwritten.

## Evidence labels

- actual local execution: the baseline and the extension (results/baseline/, results/extension/).
- locally frozen: PROTOCOL.md and the 10 sealed files (results/freeze.json).
- separately implemented local validation: results/extension-validation.json, 35 of 35 checks passed, 8 of 8 planted corruptions rejected.
- clean rerun: results/rerun.json, 36 of 36 calls re-ran with 0 differences over 23 compared fields per run (wall seconds excluded).
- locally QA checked: the site, 39 of 39 QA checks passed on 2026-12-05.
- unrun: a cohort large enough for the precision floor, side 10 and above in the extension, the other ideas in IDEAS.md, a rebuilt-environment rerun.
- awaiting deployment: the hosted site.

## Limits

- Every run is in our simulator, not the authors' SRSim. The paper leaves 9 details open, and each is a written choice here; a different choice could change the size of the difference.
- Our time step is one synchronous round with central value iteration. The paper's updates are distributed and asynchronous.
- The two arms share only the first round's random order, so each paired difference also carries the effect of different random orders after round 1.
- The side 10 baseline rests on one seed. Wall time is never compared with the paper's CPU times.

## Licenses and credits

Our code and text are under the MIT License (LICENSE). The paper is IEEE copyright and is cited, not redistributed. Build tools and the design checklist are credited in THIRD_PARTY_NOTICES.md; data and license details are in DATA_AND_LICENSES.md.

Built by Harsh Kashyap.

An independent study of "Scalable Locomotion for Large Self-Reconfiguring Robots"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
