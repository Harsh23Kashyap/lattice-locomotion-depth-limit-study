# Substance

## What an expert learns

In this reimplementation the depth-limited connecting-cycle test refused 133 to 194 safe moves in each of 13 runs on a 125-module cube, yet the mean paired change in time steps was 0.0 (95 percent interval -2.03 to 2.03) and the parallelism gain was not distinguishable from 0, with an interval too wide to call a tie.

## Strongest objection

The numbers come from our own synchronous, centralized reimplementation with 9 written choices for details the paper leaves open, not from the authors' SRSim with its distributed, asynchronous updates. Under that scheduler refused moves could fall on the critical path more often, and 13 seeds cannot rule out a cost of up to 2.03 steps, about 4 percent of the 49.08-step mean.

## Auditor verdict

Accept (auditor, 2026-12-05). 17 of 17 claims trace to local records, the separate validator passed 35 of 35 checks and the clean rerun matched on 36 of 36 calls. The finding is inconclusive by the sealed rule, and the package says so rather than calling it a tie; that is a real, if modest, answer to the question, not a thin one.
