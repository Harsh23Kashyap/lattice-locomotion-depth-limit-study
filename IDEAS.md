# Ideas

## Candidates

1. Exact mobility test against the bounded one. Replace the depth-limited connecting-cycle search (initial depth 4, doubling after each refusal) with an unbounded search over the same non-moving modules, which is equivalent to an articulation-point test. Measure time steps to fill the goal at 125 modules. Cost: one parameter, same simulator, about 4 seconds per run.
2. Exclusive locks against shared locks. Section IV describes a test-and-set lock; the baseline lets several movers share a locked module. Making locks exclusive measures how much parallelism the literal reading of the lock gives up. Cost: a small code change.
3. Flattened robot at equal module count. The paper predicts, without running it, that flattened rectangles parallelize closer to linearly. Compare 125 modules as a 5 x 5 x 5 cube and as a 25 x 5 x 1 slab moving the same distance. Cost: generalize the start shape and goal box.
4. Goal-cell claims. The planner does not assign modules to goal cells, so many modules head to the same cell. Let a module claim its target cell and measure wasted actuations. Cost: a new message type and reward change, larger than the others.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is reference [9] of the chosen paper, Vassilvitskii, Yim and Suh, "A complete, local and parallel reconfiguration algorithm for cube style modular robots", ICRA 2002, seen only as a citation and not read. Within the chosen paper, Section IV states the trade-off behind candidate 1 (constant-time local check, some mobile modules missed) and reports no measurement of it.

## Chosen hypothesis

Candidate 1. Mechanism: with a depth limit, a module whose neighbours are joined only by a long path is refused even though its move is safe; the refusal delays it at least one step and may block modules behind it. If this mechanism matters, then on the 125-module cube the unbounded search fills the goal in fewer time steps than the bounded search with growth, the control arm logs depth refusals that an unbounded search would have accepted, and the treatment arm averages more actuations per step.

Outcomes that can be told apart:

- Supported: mean paired difference (bounded minus unbounded) in time steps above the equivalence margin, with more parallel actuations per step in the unbounded arm.
- Tie: the 95 percent interval of the paired difference inside the equivalence margin; depth growth recovers refused modules quickly enough that the limit costs no measurable time.
- Reversed: the unbounded arm takes more steps (more simultaneous moves produce more lock conflicts or detours), visible as a higher lock-refusal count.
