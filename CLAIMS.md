# Claims

Every sentence and number meant for the site or the email, with its evidence label and evidence pointers. The same list is in claims.json.

## C1

Fitch and Butler (ICRA 2007) call their depth-limited connecting-cycle search a conservative mobility test; this study asks whether that limit costs locomotion time against an exact test with no depth limit.

- Label: locally frozen
- Evidence: PROTOCOL.md#question; SOURCES.md; results/freeze.json#/files
- Display values: 2007

## C2

On a 125-module cube (side 5, seeds 100 to 112), 13 of 13 pairs completed, and the depth-limited test took the same mean time as the unbounded test: mean paired difference 0.0 time steps (SD 3.37), 95 percent interval -2.03 to 2.03.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary_side/complete_pairs; results/extension/analysis.json#/primary_side/primary/mean; results/extension/analysis.json#/primary_side/primary/sd; results/extension/analysis.json#/primary_side/primary/lo; results/extension/analysis.json#/primary_side/primary/hi
- Display values: 125, 5, 100, 112, 13, 0.0, 3.37, 95, -2.03, 2.03

## C3

The sealed protocol rates this inconclusive, not a tie: the half-width of 2.03 steps is wider than the 1.25-step precision floor, because the paired SD of 3.37 was larger than the planning SD of 2.0.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary_side/verdict; results/extension/analysis.json#/primary_side/primary/half_width; results/extension/analysis.json#/primary_side/primary/precision_floor; results/power-check.json#/planning_sd; PROTOCOL.md#analysis-plan
- Display values: 2.03, 1.25, 3.37, 2.0

## C4

The interval uses the 3-decimal t table value 2.179 at 12 degrees of freedom, as the protocol states; the exact t value gives -2.034 to 2.034 and the same verdict.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/t_critical_df12_table; results/extension-validation.json#/recomputed/primary_ci95_exact_t; results/extension-validation.json#/recomputed/verdict
- Display values: 3, 2.179, 12, -2.034, 2.034

## C5

Both arms averaged 49.08 time steps; the depth-limited control averaged 17.34 parallel actuations per step and the unbounded arm 17.51.

- Label: actual local execution
- Evidence: results/extension/runs.json#/records
- Display values: 49.08, 17.34, 17.51

## C6

12 of 13 pairs differed in time steps: the control was slower in 7, faster in 5 and equal in 1.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary_side/primary/discordant_pairs; results/extension/runs.json#/records
- Display values: 12, 13, 7, 5, 1

## C7

The predicted mechanism did not show: all 13 control runs refused 133 to 194 moves that a global check found safe, but the paired gain in average parallel actuations was 0.17, with a 95 percent interval of -0.60 to 0.95 that includes 0.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary_side/mechanism/control_safe_depth_refusals; results/extension/analysis.json#/primary_side/mechanism/parallel_gain; results/extension/analysis.json#/primary_side/mechanism/ok
- Display values: 13, 133, 194, 0.17, 95, -0.60, 0.60, 0.95, 0

## C8

On a 343-module cube (side 7, seeds 100 to 104, 5 of 5 pairs, descriptive only), the mean paired difference was -0.2 steps with a 95 percent interval of -10.49 to 10.09; 5 discordant pairs is below the floor of 6, so it is inconclusive.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary_side/primary; results/extension/analysis.json#/secondary_side/verdict; results/extension/runs.json#/records
- Display values: 343, 7, 100, 104, 5, -0.2, 0.2, 95, -10.49, 10.49, 10.09, 6

## C9

In 36 of 36 runs, average parallel actuations stayed below average surface modules, the ordering the paper reports.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary_side/ordering_parallel_below_surface; results/extension/analysis.json#/secondary_side/ordering_parallel_below_surface; results/extension/runs.json#/records
- Display values: 36

## C10

No code or data was released, so a fresh Python reimplementation was written; it matched Table I within the 25 percent tolerance set before it ran, taking 868.4 actuations, 49.0 time steps and 17.73 parallel actuations per step at cube side 5 (mean of seeds 1 to 5) against the paper's 1012, 53 and 18.2.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict; results/baseline/runs.json#/records
- Display values: 25, 868.4, 49.0, 17.73, 5, 1, 1012, 53, 18.2

## C11

At cube side 10 (seed 1 only) it took 18435 actuations, 187 time steps and 98.58 parallel actuations per step against the paper's 23327, 243 and 96.0.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict; results/baseline/runs.json#/records
- Display values: 10, 1, 18435, 187, 98.58, 23327, 243, 96.0

## C12

Average surface modules were not judged: ours were 104.24 at side 5 against the paper's 46.0, and the paper does not state how it counts them.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict; results/baseline/runs.json#/records
- Display values: 104.24, 5, 46.0

## C13

A separately written validator that imports none of the simulator code recomputed every reported value from the run records: 35 of 35 checks passed and 8 of 8 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed; results/extension-validation.json#/checks; results/extension-validation.json#/corruption_tests
- Display values: 35, 8

## C14

A clean rerun of all 36 simulator calls matched the first run with 0 differences over 23 compared fields per run.

- Label: clean rerun
- Evidence: results/rerun.json#/matched; results/rerun.json#/differences; results/rerun.json#/compared
- Display values: 36, 0, 23

## C15

The protocol, runner, analysis, tests and lockfiles (10 files) were sealed before any evaluation seed ran; the development slice, seen before the seal, leaned toward a tie with a mean paired difference of 0.4 steps over 5 seeds.

- Label: locally frozen
- Evidence: results/freeze.json#/files; results/power-check.json#/mean; PROTOCOL.md#status-at-registration
- Display values: 10, 0.4, 5

## C16

All runs are synthetic and use one setup: a dense cube moving n - 1 cells over flat ground in our simulator, not the authors' SRSim, with 9 written choices where the paper leaves details open.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#ours; PROTOCOL.md#data
- Display values: 1, 9

## C17

Not run: a cohort large enough to meet the precision floor (post hoc arithmetic: about 31 seeds if the paired SD stayed at 3.37), the extension at cube side 10 and above, the 8000-module row of Table I, Table II and the rough-terrain runs.

- Label: unrun
- Evidence: PROTOCOL.md#unrun; results/extension/analysis.json#/primary_side/primary/sd
- Display values: 31, 3.37, 10, 8000
