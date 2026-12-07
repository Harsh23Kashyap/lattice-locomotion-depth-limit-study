# Findings

Paper: Fitch and Butler, "Scalable Locomotion for Large Self-Reconfiguring Robots", ICRA 2007. The paper calls its depth-limited connecting-cycle search a conservative mobility test. This study asks whether that limit costs locomotion time against an exact test with no depth limit, on a cube moving over flat ground.

## Primary result

Cube side 5 (125 modules), seeds 100 to 112: 13 of 13 pairs completed. The mean paired difference in time steps, depth-limited control minus unbounded treatment, was 0.0 steps (SD 3.37), with a 95 percent paired t interval of -2.03 to 2.03 steps. The interval uses the 3-decimal table value 2.179 at 12 degrees of freedom, as the protocol states.

Verdict under the sealed protocol: "inconclusive: interval wider than the precision floor". The half-width of 2.03 steps is above the 1.25-step precision floor. The interval does lie inside the 2.5-step tie margin, but the protocol checks precision first, so this is not a tie. Label: actual local execution (results/extension/analysis.json).

12 of 13 pairs differed in time steps (floor 6). The control was slower in 7 pairs, faster in 5 and equal in 1. Per-seed differences ran from -5 to 6 steps.

## The control beside it

| Arm, side 5, 13 runs each | Mean time steps (range) | Mean total actuations | Mean parallel actuations per step | Mean surface modules |
|---|---|---|---|---|
| Control: depth limit 4, doubled after each refusal | 49.08 (45 to 54) | 848.38 | 17.34 | 104.30 |
| Treatment: no depth limit | 49.08 (45 to 55) | 857.77 | 17.51 | 103.84 |

All 26 runs filled the goal without stalling, and with `--assert-connected` on, the robot stayed connected after every round.

## What failed

- Precision. The paired SD was 3.37 steps against a planning SD of 2.0, so 13 seeds gave a half-width of 2.03 steps instead of the planned 1.21.
- The mechanism check. The conservative test did refuse safe moves: each of the 13 control runs refused between 133 and 194 moves that a global check found safe. The predicted payoff did not show. The paired gain in average parallel actuations, treatment minus control, was 0.17, with a 95 percent interval of -0.60 to 0.95 that includes 0.

## Secondary results (descriptive only)

- Cube side 7 (343 modules), seeds 100 to 104, 5 of 5 pairs complete: mean paired difference -0.2 steps, 95 percent interval -10.49 to 10.09 (table value 2.776 at 4 degrees of freedom). 5 discordant pairs is below the floor of 6, so the analysis labels it "inconclusive: below the discordant-pair floor". The control averaged 92.6 steps and the treatment 92.8. Control runs refused 964 to 1038 moves that the global check found safe.
- The paper's ordering, average parallel actuations below average surface modules, held in 36 of 36 runs.
- In the treatment arm the refused_depth field counts moves refused because no connecting path exists at all among the modules not moving that round (mean 123.1 per side 5 run). Those are not depth-limit refusals.

## Baseline

No code or data was released with the paper, so the baseline is a fresh Python reimplementation of Sections III and IV. It came within the 25 percent tolerance written before it ran (actual local execution, development slice, BASELINE_FIDELITY.md):

| Item | Paper, Table I | Ours |
|---|---|---|
| Side 5 total actuations | 1012 | 868.4 (mean of seeds 1 to 5) |
| Side 5 time steps | 53 | 49.0 |
| Side 5 average parallel actuations | 18.2 | 17.73 |
| Side 10 total actuations | 23327 | 18435 (seed 1 only) |
| Side 10 time steps | 243 | 187 |
| Side 10 average parallel actuations | 96.0 | 98.58 |

Our robot takes 14 percent fewer actuations than the paper at side 5 and 21 percent fewer at side 10. Side 10 time steps are 23 percent low, near the edge of the tolerance. Average surface modules were not judged: 104.24 at side 5 against 46.0, and 659.72 at side 10 against 345.3. The paper does not state how it counts surface modules.

## Checks on the result

- Separately implemented local validation (results/extension-validation.json). A standard-library validator that imports no simulator or runner code recomputed the paired differences, the interval, the discordant count, the mechanism check and the verdict from results/extension/runs.json. It matched analysis.json to 1e-9, passed 35 of 35 checks and rejected 8 of 8 planted corruptions. With the exact t value the interval is -2.034 to 2.034 and the verdict is the same.
- Clean rerun (results/rerun.json). All 36 simulator calls re-ran with their original arguments in the locked environment. They matched with 0 differences over 23 compared fields per run; the maximum relative difference in the averages was 0.0. Wall seconds were excluded.
- Locally frozen. The protocol, runner, analysis, tests and lockfiles (10 files) were sealed in results/freeze.json before any evaluation seed ran. The development slice was seen before the seal and leaned toward a tie: mean paired difference 0.4 steps over 5 seeds (results/power-check.json).

## Limits

- One setup. Every run is synthetic: a dense cube moving n - 1 cells over flat ground, in our simulator rather than the authors' SRSim. The paper leaves 9 details open (time-step semantics, depth growth, locks, reward constants and the discount, goal box, value iteration, SlidingCube move preconditions, the surface-module rule, run limits), and each is a written choice here. A different choice could change the size of the difference.
- Our time step is one synchronous round, and value iteration runs centrally over the whole grid. The paper's updates are distributed and asynchronous, which could place refused moves on the critical path more or less often.
- The two arms share only the first round's random order and then diverge, so each paired difference also carries the effect of different random orders after round 1.
- The side 10 baseline rests on one seed, and side 10 was not run in the extension.
- Wall time is recorded and never compared with the paper's CPU times.

## Unrun

- A cohort large enough to meet the precision floor. Post hoc arithmetic only: if the paired SD stayed at 3.37, 31 seeds would give a half-width of 1.235 steps. That would need a written amendment and a new run directory, outside this protocol.
- The extension at cube side 10 and above, the 8000-module row of Table I, Table II and the rough-terrain runs.
- The other three candidate questions in IDEAS.md (exclusive locks, a flattened robot, goal-cell claims).
- A literature search for later work on mobility tests.
- A rerun in a rebuilt environment, and a rerun of the baseline and development runs. Only the 36 extension calls were rerun.
