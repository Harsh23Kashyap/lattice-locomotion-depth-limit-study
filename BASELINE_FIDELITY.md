# Baseline fidelity: SlidingCube locomotion on flat ground

Sections Reported, Ours and Tolerance were written on 2026-12-02 before the baseline runner ran. One smoke check ran earlier while the simulator was being debugged (cube sides 3, 4 and 5, seed 0 each); its output was seen and is recorded in results/exposure-ledger.md. Seed 0 is therefore left out of the baseline comparison.

## Reported

Fitch and Butler, ICRA 2007, Table I (page 5, inspected as an image). An n x n x n cube moves the length of n - 1 modules over flat ground in the SRSim serial simulator. One time step is the time for one actuation; modules actuate in parallel within a step.

| Cube side | Modules | Total actuations | Time steps | Avg parallel actuations | Avg surface modules |
|---|---|---|---|---|---|
| 5 | 125 | 1012 | 53 | 18.2 | 46.0 |
| 10 | 1000 | 23327 | 243 | 96.0 | 345.3 |

The orderings this baseline must show: average parallel actuations stay below average surface modules at both sizes, and time steps grow more slowly than module count (paper: 243 / 53 = 4.6 times the steps for 8 times the modules). The paper reports one run per size and no seeds or spread. The CPU time column and the 8000-module row are excluded (see READ_COVERAGE.json).

## Ours

A fresh Python reimplementation (src/srloco/sim.py) of Sections III and IV, run centrally on one CPU. The paper leaves these points open; each is a fixed choice here:

1. Time step: one synchronous round. Every module whose best action beats staying put is tried once, in a seeded random order; accepted moves are applied together at the end of the round. A round with zero moves still counts as a step.
2. Connecting-cycle search: breadth-first from the first neighbour, through modules other than the mover and other than modules already moving this round. The initial depth limit is 4 edges per path; each refusal doubles that module's limit, the limit resets when the module moves, and it becomes unbounded once it reaches the module count.
3. Locks: modules on the cycle and the support modules of the move cannot move in that round; several movers may share a locked module. Destination and pass-through cells are exclusive, and no module enters a cell vacated in the same round.
4. Rewards: an action that collides is infeasible, which acts as the large negative reward; -1 for an action ending outside the goal; h(z) = -z / (n + 1) for an action ending in the goal at height z, which runs from 0 at the ground toward -1. The paper states no discount; a discount of 0.95 is used so that resting in the goal has a finite value.
5. Goal: an n x n x n box shifted n - 1 cells along x (x from n - 1 to 2n - 2, same y and z ranges). The run ends when every goal cell holds a module.
6. Dynamic programming: centralized value iteration over the whole grid each round, warm-started from the previous round, until the largest change is below 1e-4. The paper's updates are distributed and asynchronous.
7. SlidingCube moves: a module at c with face neighbour q = c + s and direction d slides to c + d when q + d holds a module and c + d is free; otherwise it makes a convex move to c + s + d when c + d and c + s + d are free. Support must be a module; the ground blocks motion but does not support a slide.
8. Surface modules: modules with at least one empty face-adjacent cell above the ground, averaged over rounds. The paper's counting rule is not stated, so this column is reported and not judged.
9. Limits: at most 100 n rounds; three consecutive rounds with no move end the run as stalled.

Development slice: cube side 5 with seeds 1 to 5, and cube side 10 with seed 1. Evaluation seeds (from 100 up, see PROTOCOL.md) are not run before the seal.

## Tolerance

Set before the baseline runner ran, with the caveat in the opening paragraph:

- Side 5: the mean over seeds 1 to 5 of total actuations, time steps and average parallel actuations each lies within 25 percent of the reported value (actuations 759 to 1265, time steps 39.75 to 66.25, parallel 13.65 to 22.75).
- Side 10: seed 1 lies within 25 percent of each reported count (actuations 17495 to 29159, time steps 182.25 to 303.75, parallel 72.0 to 120.0).
- Orderings: average parallel actuations below average surface modules at both sizes, and the ratio of time steps (side 10 over side 5) below the module ratio of 8.
- Every run completes (goal box full) and the robot stays connected after every round.

Verdict rule: "within tolerance" if every item holds. If a count misses but the orderings hold, the discrepancy is reported beside the number and the extension still runs, since it compares two variants of this same simulator. If an ordering fails, the extension design is revisited before the seal.

## Verdict

Within tolerance on every judged item (actual local execution, development slice, `python3 scripts/run_dev.py baseline` under `prt heavy`, 2026-12-02 09:05 to 09:06; records in results/baseline/runs.json).

| Item | Reported | Ours | Tolerance | Holds |
|---|---|---|---|---|
| Side 5 total actuations (mean of 5 seeds) | 1012 | 868.4 (838 to 901) | 759 to 1265 | yes, 14 percent low |
| Side 5 time steps (mean of 5 seeds) | 53 | 49.0 (47 to 50) | 39.75 to 66.25 | yes, 8 percent low |
| Side 5 avg parallel actuations (mean of 5 seeds) | 18.2 | 17.73 (17.14 to 18.51) | 13.65 to 22.75 | yes, 3 percent low |
| Side 10 total actuations (seed 1) | 23327 | 18435 | 17495 to 29159 | yes, 21 percent low |
| Side 10 time steps (seed 1) | 243 | 187 | 182.25 to 303.75 | yes, 23 percent low, near the edge |
| Side 10 avg parallel actuations (seed 1) | 96.0 | 98.58 | 72.0 to 120.0 | yes, 3 percent high |
| Parallel below surface, both sizes | yes | 17.73 below 104.24; 98.58 below 659.72 | must hold | yes |
| Steps ratio, side 10 over side 5 | 4.6 | 3.82 | below 8 | yes |
| All runs complete and stay connected | not stated | 6 of 6 complete; every round connected | must hold | yes |

Notes beside the numbers:

- Connectivity after every round was checked in a replay of the same 6 configurations with the per-round check on (`python3 scripts/run_dev.py connectivity`, results/baseline-connectivity/runs.json). The replay used the simulator after a command-line flag was added and gave identical counts on 6 of 6 runs.
- Our robot takes fewer actuations than the paper at both sizes (14 and 21 percent). Likely causes, not tested: the discount and height constants, and whole-grid value iteration each round instead of asynchronous updates.
- Average surface modules differ by a factor of 2.3 at side 5 (104.24 against 46.0) and 1.9 at side 10 (659.72 against 345.3). The paper's counting rule is unknown, so this column was not judged.
- Side 10 rests on one seed. Wall time per run was 2.7 to 2.9 seconds at side 5 and 23.4 seconds at side 10 on this laptop, which is not compared with the paper.
- Receipts for these development runs hold local absolute paths, so they were moved to private/receipts-local-paths/; the runner now writes package-relative receipts.
