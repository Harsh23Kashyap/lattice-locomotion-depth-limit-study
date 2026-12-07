# Paper selection: Zachary Butler, RIT

Checked 2026-12-02. Rule for this package: shortlist at most 2 papers and take the first that passes the feasibility gate (CPU-only Apple laptop, free pip tools, public or no data, primary experiment plus its clean rerun under about 30 minutes). Both candidates are papers linked from Butler's research page (https://www.cs.rit.edu/~zjb/research.html). His computing education papers were not surveyed under this rule.

## Candidate 1: Scalable Locomotion for Large Self-Reconfiguring Robots

- Venue and year: IEEE International Conference on Robotics and Automation (ICRA), Rome, 10 to 14 April 2007, pages 2248 to 2253. DOI 10.1109/ROBOT.2007.363654 (from OpenAlex).
- Authors, from the PDF title page: Robert Fitch (National ICT Australia, University of New South Wales) and Zack Butler (Department of Computer Science, Rochester Institute of Technology). Butler is author 2 of 2. OpenAlex lists the same two authors with Butler at RIT.
- Open access: author copy at https://www.cs.rit.edu/~zjb/pubs/icra07.pdf (6 pages, carries the 2007 IEEE copyright line). OpenAlex marks the publisher version closed.
- Code and license: no code is linked in the paper or on the research page. The authors ran the SRSim simulator, cited to Fitch's 2004 Dartmouth PhD thesis; no release was looked for beyond those two places. There is no LICENSE to read. The plan is a fresh reimplementation from Sections II to IV.
- Data and license: none. The experiment is a synthetic simulation of cube-shaped robots on flat ground.
- Feasibility gate:
  - Authorship: pass (title page affiliation matches the RIT directory).
  - Access: pass (openly readable author copy).
  - Artifact: pass by reimplementation. The method is fully described at the algorithm level: a lattice MDP with Bellman backups stored per module face, greedy moves on the value function, and a depth-limited connecting-cycle search with locking for safe parallel moves. Pure Python with numpy from pip, no compiled toolchain.
  - Data: pass (none needed).
  - Compute fit: pass at reduced size, estimated and not measured. Table I reports robots of 125, 1000 and 8000 modules needing 1012, 23327 and 616493 actuations. Cubes of side 4 to 10 should fit in minutes each in Python; side 20 likely does not fit the 15-minute run budget and is dropped.
  - Scale: pass. Table I itself reports sides 5 and 10, so 2 of its 3 rows can be compared at full size. The reported trend (average parallel actuations below average surface modules, time steps growing more slowly than module count) is visible across those two rows.
  - Timing: the "CPU time per motion" column is a wall-clock measure on a 2007 workstation and is excluded; only counts (actuations, time steps, parallel actuations, surface modules) are reproduced.
  - Result: pass. Fidelity risk: the paper gives no numeric collision penalty, height reward, depth limit or definition of a serial time step, so these become documented choices.
- Substance scores:
  - Scientific value 19/30: a constant-memory-per-module planner plus a local, connectivity-safe parallel actuation scheme; the scaling claim rests on 3 robot sizes and one shape.
  - Centrality 22/25: self-reconfigurable robot locomotion is the main line of his research page; he is co-author with a co-designed algorithm, not first author.
  - Headroom 14/20: the paper names open issues (sparse shapes degrade, no assignment of modules to goals, flattened shapes predicted but not run, rough-terrain results only qualitative).
  - Scale invariance 12/15: the reported rows at sides 5 and 10 are directly reachable; the 8000-module row is not.
  - Application and fit 8/10: CPU simulation of a published coordination algorithm, which matches the steer toward multi-robot planning.
  - Total 75/100.

## Candidate 2: Reconfigurable Teams: Cooperative Goal Seeking with Self-Reconfigurable Robots

- Venue and year: the DARS paper linked from the research page (file dars08.pdf). OpenAlex dates the published version 2009, DOI 10.1007/978-3-642-00644-9_37.
- Authors, from the PDF title page: Zack Butler and Eric Fabricant, both Department of Computer Science, Rochester Institute of Technology. Butler is author 1 of 2.
- Open access: https://www.cs.rit.edu/~zjb/pubs/dars08.pdf (11 pages).
- Code, data, compute: not evaluated. Candidate 1 passed first, and the speed-first rule stops the search there.
- Substance scores: not scored.

## Chosen paper

Chosen paper: Candidate 1, Fitch and Butler, "Scalable Locomotion for Large Self-Reconfiguring Robots", ICRA 2007.

Why it won: it is the first candidate to pass the gate. It is a published distributed planning and coordination algorithm that can be reimplemented as a CPU simulation with pip tools, needs no data, and Table I reports counts at two robot sizes this laptop can run in full.
