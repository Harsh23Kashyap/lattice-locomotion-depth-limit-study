# Gap: Fitch and Butler, ICRA 2007

## Demonstrated

- A lattice robot made of SlidingCube modules moves over flat ground using one shared value function over lattice positions (24 stored action values per module) and greedy moves on it, while a local connecting-cycle search with locks lets many modules move in the same time step without disconnecting the robot.
- Evidence: Table I, one run per size in the SRSim serial simulator, for cubes of 125, 1000 and 8000 modules moving n - 1 module lengths: 1012, 23327 and 616493 actuations in 53, 243 and 930 time steps, with 18.2, 96.0 and 663 average parallel actuations against 46.0, 345.3 and 2928 average surface modules. Table II gives the first 10 time steps only for 15625 to 421875 modules. Rough terrain (Section V.A) is shown qualitatively, with no numbers.
- Assumptions: modules are planned as independent agents; message passing is simulated serially, not concurrently; the goal is a bounding box moved by an operator; collision penalty, height reward, depth limit and time-step accounting are not given as numbers.

## Reproducible here

- Sides 5 and 10 of Table I at full length (counts only: actuations, time steps, average parallel actuations, and a surface-module count under a stated rule), from a fresh Python reimplementation, on a development slice of seeds.
- Not reproduced: the CPU time column (2007 workstation wall clock), the 8000-module row and Table II (over the run budget), and rough terrain (no reported numbers to compare).
- Nine choices fill the gaps in the text; they are listed in BASELINE_FIDELITY.md under Ours.

## Weakness

- Section IV calls the depth-limited mobility test conservative ("we do not find all mobile modules") and expects it to work well in dense shapes, but the paper never measures how many safe moves it refuses or what those refusals cost in time steps. The depth growth rule is also unspecified.
- One run per robot size, with no seeds and no spread, so a difference of a few time steps between variants cannot be judged from the paper.
- The surface-module counting rule is not stated; the 125-module row lists 46.0 average surface modules, below the 98 modules on the faces of the starting cube.
- Flattened shapes are predicted to parallelize closer to linearly, but are not run.

## Prior work

- The paper itself names the exact alternative: articulation points of the connectivity graph give mobility exactly, in linear time per check, and the authors chose the bounded local search to keep the check constant time. It reports no measurement of the trade-off.
- Later work was not searched (quick depth). The closest work met during the reading is reference [9], Vassilvitskii, Yim and Suh, "A complete, local and parallel reconfiguration algorithm for cube style modular robots", ICRA 2002, seen only as a citation in Section I.A, not read.

## Outcomes

- Useful: the exact mobility test (unbounded connecting-cycle search) changes the time steps to fill the goal by more than the equivalence margin in PROTOCOL.md, and the mechanism check agrees: the control arm refuses moves that an unbounded search would accept, and the treatment arm moves more modules per step.
- Tie: the 95 percent interval of the paired difference lies inside the equivalence margin. This supports the paper's expectation that the local test costs little in dense shapes, measured rather than asserted.
- Failure or inconclusive: the interval crosses a margin boundary, runs stall or disconnect, or the step difference appears without the parallelism difference that the mechanism predicts.
