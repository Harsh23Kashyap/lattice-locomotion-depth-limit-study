# Data and licenses

## Our code and text

MIT License (LICENSE): src/, scripts/, validate/, tests/, website/src, website/build, website/tools and the prose files.

## Data

- No external dataset is used. Every number in results/ comes from our own simulator runs on synthetic robots (dense cubes of side 5, 7 and 10 on flat ground).
- Paper values quoted for comparison (Table I counts at sides 5 and 10) come from Fitch and Butler, "Scalable Locomotion for Large Self-Reconfiguring Robots", ICRA 2007, DOI 10.1109/ROBOT.2007.363654, IEEE copyright. The paper is cited and not redistributed.
- No code or data was released with the paper, and none is used.

## Dependencies

- Python: numpy 2.5.5 (BSD-3-Clause) and pytest 9.2.0 (MIT), pinned in environment/uv.lock.
- Website build: Vite 7.3.8 (MIT) and TypeScript 5.9.3 (Apache-2.0), installed by `npm ci` and not committed.

None of these requires a license other than MIT for our code.
