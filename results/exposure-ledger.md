# Exposure ledger

Every simulator output seen before the seal, in order. Evaluation seeds (100 and up) appear here only after the seal.

| When (2026-12-02) | What ran | Seeds | Seen | Purpose |
|---|---|---|---|---|
| 09:00 | sim.run, fixed depth 6, no depth growth, sides 3 and 4 | 0 | side 3 completed in 19 steps; side 4 stalled with 55 of 64 modules in the goal, 258 of 291 depth refusals were safe under an unbounded search | smoke check while debugging; led to adding per-module depth growth, as Section IV describes |
| 09:02 | sim.run, initial depth 4 with growth, sides 3, 4 and 5 | 0 | side 5: 870 actuations, 54 steps, 16.11 parallel, 101.98 surface, completed, connected | smoke check; seen before BASELINE_FIDELITY.md was written, so seed 0 is excluded from the baseline comparison |
| 09:05 to 09:06 | run_dev.py baseline (control settings), side 5 and side 10 | side 5: 1 to 5; side 10: 1 | all counts in BASELINE_FIDELITY.md Verdict | baseline check, after Reported, Ours and Tolerance were written |
| 09:07 | run_dev.py power (unbounded search), side 5 | 1 to 5 | paired step differences -1, 1, 1, 2, -1 against the control | discriminating-power check (results/power-check.json); the tie-leaning result was seen before the seal |
| 09:07 to 09:08 | run_dev.py connectivity (control settings, per-round connectivity check) | same as baseline | identical counts to the baseline on 6 of 6 runs | connectivity and determinism check |
| 09:12 | tests and a side 3 receipt check (seeds 1 and 2) | 1, 2 | side 3 completes; receipts hold no local path | test suite and tooling check |
