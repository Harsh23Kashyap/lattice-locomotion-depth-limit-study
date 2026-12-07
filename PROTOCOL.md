# Protocol: does the depth-limited mobility test cost locomotion time?

## Status at registration

UNRUN; locally frozen by the seal in results/freeze.json (2026-12-02). The development slice (seeds 0 to 5 at cube sides 3, 4, 5 and 10) was used before the seal and is listed in results/exposure-ledger.md. No evaluation seed has run.

## Question

Fitch and Butler (ICRA 2007, Section IV) call their depth-limited connecting-cycle search a conservative mobility test that misses some mobile modules. On a dense cube moving over flat ground, does that limit cost time steps compared with an exact test that searches without a depth limit?

## Hypothesis

Mechanism: a module whose neighbours are joined only by a path longer than its current depth limit is refused although its move is safe, which delays it at least one round. Prediction if the mechanism matters: on the 125-module cube the bounded arm needs more time steps to fill the goal than the unbounded arm, every bounded run logs refusals that an unbounded search would have accepted, and the unbounded arm averages more actuations per round. The development slice leaned toward a tie (mean paired difference 0.4 steps over 5 seeds; results/power-check.json), and this was seen before the seal.

## Data

Synthetic. An n x n x n cube of SlidingCube modules starts at the origin on flat ground; the goal is the same box shifted n - 1 cells along x. No external data, code or model is used.

## Evaluation cohort

- Rule fixed now: cube side 5, seeds 100 to 112 (13 seeds), each seed run once per arm.
- Secondary cohort: cube side 7, seeds 100 to 104, descriptive only.
- The development slice (seeds 0 to 5) is excluded from every evaluation result.

## Methods

- Simulator: src/srloco/sim.py with the nine fixed choices in BASELINE_FIDELITY.md (Ours), the version that matched Table I within tolerance.
- The arms differ in one setting: control runs `--depth 4` (initial limit of 4 edges per path, doubled for a module after each refusal, reset when it moves); treatment runs `--depth 0` (no limit, equal to an articulation-point test over the modules that are not moving that round).
- Every run uses `--assert-connected`, so a round that disconnects the robot fails the run. Control runs also use `--check-global` to count safe depth refusals.
- Runner: `python3 scripts/run_extension.py` (through `prt heavy`). It checks the seal, refuses to overwrite results/extension/, runs control then treatment for each seed in seed order, keeps one gzip receipt per call, logs progress in JSONL, then runs scripts/analyze_extension.py and writes results/extension-run.json.

## Control

The bounded search with growth, the rule from Section IV as reimplemented here. It is the strongest equally informed control: it is the baseline that reproduced Table I within tolerance, and it shares the simulator, start shape, goal, seeds and every constant with the treatment.

## Primary endpoint

Mean paired difference in time steps to fill the goal at side 5, control minus treatment, over seeds where both arms completed, with a two-sided 95 percent paired t interval. Numerical target: a tie if the interval lies inside plus or minus 2.5 steps; the hypothesis is supported if the interval lies above 0, does not fall inside the tie region and the mechanism check passes.

## Analysis plan

- Independent unit: the seed. Each seed gives one pair; the two arms share the first round's random order and then diverge. No clustering beyond the pair.
- Sample size: the development SD of paired differences was 1.342 over 5 pairs. The planning SD is 2.0 (1.5 times that, rounded up). The precision floor is a 95 percent half-width of at most 1.25 steps, half the margin. The smallest cohort that clears it is 13 seeds (half-width 1.209; 12 seeds give 1.271). Minimum detectable effect at 80 percent power, two-sided 0.05: 1.69 steps.
- Discordant-pair floor: at least 6 complete pairs must differ in time steps.
- Equivalence margin for a tie: plus or minus 2.5 steps, about 5 percent of the 49-step baseline mean.
- Method: paired t interval with tabulated critical values (scripts/analyze_extension.py).
- Seeds: 100 to 112 at side 5; 100 to 104 at side 7.
- Verdict classes, checked in this order: inconclusive (fewer than 2 complete pairs, below the discordant floor, or half-width above 1.25); tie (interval inside the margin); supported (lower bound above 0 and mechanism check passes); "fewer steps without the predicted parallelism gain" (lower bound above 0, mechanism check fails); reversed (upper bound below 0); otherwise inconclusive (the interval crosses a margin boundary).
- Mechanism check: every complete control run logs at least one safe depth refusal, and the 95 percent interval of the paired gain in average parallel actuations (treatment minus control) lies above 0.

## Secondary measures

- Per arm: total actuations, average parallel actuations, average surface modules, lock refusals, depth refusals, safe depth refusals (control only), value-iteration sweeps.
- The paper's ordering in each arm: average parallel actuations below average surface modules.
- The side 7 cohort, analysed by the same code and reported descriptively; it does not enter the verdict.
- Wall seconds are recorded and never used as a claim.

## Costs

36 simulator calls: 26 at side 5 (about 3 seconds each, measured on the development slice) and 10 at side 7 (not timed; estimated 5 to 15 seconds each). Estimated total under 5 minutes of CPU, no network, results well under 10 MB.

## Rerun tolerance

The simulator is deterministic per seed: a test and a replay of 6 development runs gave identical counts. A clean rerun must match every integer field exactly (time steps, actuations, refusal counts, modules in the goal) and every average to a relative difference of 1e-9. Wall seconds and receipt timings are excluded.

## Failure handling

- A call that exits nonzero, times out (1800 seconds) or fails the connectivity assertion keeps its receipt, is listed in failed_runs in results/extension-run.json, and its seed becomes an incomplete pair.
- A run that stalls or reaches 100 n rounds without filling the goal is also an incomplete pair. Incomplete pairs are reported by seed and never rerun into the same directory.
- Any fix goes into AMENDMENT-1.md with a new run directory; the first results stay as written.

## Validation scope

A different agent writes a validator that does not import srloco or the scripts. From results/extension/runs.json it recomputes the paired differences, the interval, the discordant count, the mechanism check and the verdict, and checks per-run invariants (a completed run has every goal cell filled; average parallel actuations equal actuations over time steps). It does not re-simulate; the clean rerun covers that.

## Unrun

- The extension itself, run from the package folder as `PYTHONPATH=../../toolkit python3 -B -m prt heavy -- python3 scripts/run_extension.py`.
- Cube side 10 and larger in the extension, the 8000-module row of Table I, Table II and the rough-terrain runs.
- Candidates 2 to 4 in IDEAS.md (exclusive locks, flattened robot, goal-cell claims).
- A literature search for later work on mobility tests (quick depth).
