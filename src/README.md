# src

`srloco/sim.py` is our Python reimplementation of the lattice planner and connecting-cycle mobility test from Fitch and Butler, ICRA 2007. No code was released with the paper; the 9 details it leaves open are written choices in BASELINE_FIDELITY.md.

Run one simulation from the package folder (the runners in scripts/ call it this way):

```
PYTHONPATH=src environment/.venv/bin/python -B -m srloco.sim --help
```
