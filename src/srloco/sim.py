"""SlidingCube locomotion: a shared lattice value function plus connecting-cycle parallel actuation.

A fresh reimplementation of Fitch and Butler, "Scalable Locomotion for Large Self-Reconfiguring Robots",
ICRA 2007, Sections III and IV. The paper leaves several constants open; each one is a named parameter
here and is listed with its value in BASELINE_FIDELITY.md.
"""
import argparse
import json
import random
import sys
import time
from collections import deque

import numpy as np

DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
ACTIONS = tuple((s, d) for s in DIRS for d in DIRS if sum(a * b for a, b in zip(s, d)) == 0)
NEG = -1e9
BORDER = 3


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def shift(arr, v):
    """out[c] = arr[c + v]. The grid border is at least one empty, blocked cell thick, so wrap-around is harmless."""
    return np.roll(arr, (-v[0], -v[1], -v[2]), axis=(0, 1, 2))


class World:
    def __init__(self, n, gamma=0.95, height_scale=None):
        self.n = n
        self.gamma = gamma
        self.off = (BORDER, BORDER, 1)
        self.shape = (2 * n + 2 * BORDER, n + 2 * BORDER, 2 * n + 3)
        self.inner = np.zeros(self.shape, bool)
        self.inner[1:-1, 1:-1, 1:-1] = True
        self.goal = np.zeros(self.shape, bool)
        self.goal_cells = [(x, y, z) for x in range(n - 1, 2 * n - 1) for y in range(n) for z in range(n)]
        for c in self.goal_cells:
            self.goal[self.idx(c)] = True
        # Goal reward: 0 at ground level, falling linearly toward -1 with height (never reaching it).
        scale = height_scale if height_scale is not None else n + 1
        zs = np.arange(self.shape[2]) - self.off[2]
        hz = -np.clip(zs, 0, None) / scale
        self.reward = np.where(self.goal, hz[None, None, :], -1.0)
        self.occ = np.zeros(self.shape, bool)
        self.cells = set()
        for c in ((x, y, z) for x in range(n) for y in range(n) for z in range(n)):
            self.cells.add(c)
            self.occ[self.idx(c)] = True
        self.V = self.reward / (1 - gamma)

    def idx(self, c):
        return (c[0] + self.off[0], c[1] + self.off[1], c[2] + self.off[2])

    def coord(self, i):
        return (int(i[0]) - self.off[0], int(i[1]) - self.off[1], int(i[2]) - self.off[2])

    def action_masks(self):
        """For each of the 24 (face, direction) actions: feasibility mask and destination offset."""
        occ = self.occ
        free = self.inner & ~occ
        out = []
        for s, d in ACTIONS:
            sub = shift(occ, s)
            sd = add(s, d)
            beyond = shift(occ, sd)
            slide = sub & beyond & shift(free, d)
            convex = sub & ~beyond & shift(free, d) & shift(free, sd)
            out.append((slide, d, convex, sd))
        return out

    def solve(self, masks, tol=1e-6, max_sweeps=2000):
        """Value iteration over every lattice cell, warm-started from the previous solution."""
        V = self.V
        sweeps = 0
        for sweeps in range(1, max_sweeps + 1):
            T = self.reward + self.gamma * V
            best = T.copy()
            for slide, d, convex, sd in masks:
                np.maximum(best, np.where(slide, shift(T, d), NEG), out=best)
                np.maximum(best, np.where(convex, shift(T, sd), NEG), out=best)
            best = np.where(self.inner, best, NEG)
            delta = float(np.max(np.abs(best - V)[self.inner]))
            V = best
            if delta < tol:
                break
        self.V = V
        return sweeps

    def surface_count(self):
        free = self.inner & ~self.occ
        exposed = np.zeros(self.shape, bool)
        for v in DIRS:
            exposed |= shift(free, v)
        return int(np.count_nonzero(self.occ & exposed))

    def goal_filled(self):
        return all(c in self.cells for c in self.goal_cells)

    def neighbors(self, c):
        return [m for m in (add(c, v) for v in DIRS) if m in self.cells]


def connecting_paths(world, m, moving, depth):
    """Modules joining all neighbours of m without passing through m or a module moving this step.

    Breadth-first from the first neighbour, at most `depth` edges per path (None means unbounded).
    Returns the set of modules on the paths, or None if some neighbour is not reached.
    """
    nbrs = world.neighbors(m)
    if len(nbrs) <= 1:
        return set(nbrs)
    start, targets = nbrs[0], set(nbrs[1:])
    parent = {start: None}
    frontier = [start]
    level = 0
    while frontier and not targets <= parent.keys() and (depth is None or level < depth):
        nxt = []
        for u in frontier:
            for v in DIRS:
                w = add(u, v)
                if w in world.cells and w != m and w not in moving and w not in parent:
                    parent[w] = u
                    nxt.append(w)
        frontier = nxt
        level += 1
    if not targets <= parent.keys():
        return None
    path = set()
    for t in targets:
        while t is not None and t not in path:
            path.add(t)
            t = parent[t]
    return path


def step(world, rng, depth, masks, check_global, grow=None):
    """One time step: every module that wants to move tries to lock a connecting cycle and its destination.

    `grow` maps a module position to its count of depth refusals since it last moved; each refusal doubles
    that module's depth limit, so a cycle that exists is found after a bounded number of tries.
    """
    T = world.reward + world.gamma * world.V
    q_arrays = []
    for slide, d, convex, sd in masks:
        q_arrays.append((np.where(slide, shift(T, d), NEG), d, slide))
        q_arrays.append((np.where(convex, shift(T, sd), NEG), sd, convex))
    mods = sorted(world.cells)
    ix = tuple(np.array([world.idx(c)[k] for c in mods]) for k in range(3))
    Q = np.stack([qa[ix] for qa, _, _ in q_arrays])
    stay = T[ix]
    best = Q.max(axis=0)
    wants = [i for i in range(len(mods)) if best[i] > stay[i] + 1e-9]
    rng.shuffle(wants)
    moving, locked, claimed, moves = set(), set(), set(), []
    stats = {"candidates": len(wants), "refused_lock": 0, "refused_depth": 0,
             "depth_refusals_globally_safe": 0}
    for i in wants:
        m = mods[i]
        if m in locked:
            stats["refused_lock"] += 1
            continue
        top = [k for k in range(Q.shape[0]) if Q[k, i] >= best[i] - 1e-9]
        k = rng.choice(top)
        _, off, _ = q_arrays[k]
        a_s, a_d = ACTIONS[k // 2]
        is_slide = k % 2 == 0
        dest = add(m, off)
        through = [dest] if is_slide else [add(m, a_d), dest]
        support = [add(m, a_s)] + ([add(add(m, a_s), a_d)] if is_slide else [])
        if any(c in claimed for c in through) or any(s in moving for s in support):
            stats["refused_lock"] += 1
            continue
        limit = depth
        if depth is not None and grow is not None:
            limit = depth * 2 ** grow.get(m, 0)
            if limit >= len(world.cells):
                limit = None
        path = connecting_paths(world, m, moving, limit)
        if path is None:
            stats["refused_depth"] += 1
            if grow is not None:
                grow[m] = grow.get(m, 0) + 1
            if check_global and connecting_paths(world, m, moving, None) is not None:
                stats["depth_refusals_globally_safe"] += 1
            continue
        moving.add(m)
        locked.update(path)
        locked.update(support)
        claimed.update(through)
        moves.append((m, dest))
    for m, dest in moves:
        world.cells.discard(m)
        world.occ[world.idx(m)] = False
        if grow is not None:
            grow.pop(m, None)
    for m, dest in moves:
        world.cells.add(dest)
        world.occ[world.idx(dest)] = True
    return len(moves), stats


def connected(cells):
    cells = set(cells)
    if not cells:
        return True
    start = next(iter(cells))
    seen = {start}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in DIRS:
            w = add(u, v)
            if w in cells and w not in seen:
                seen.add(w)
                queue.append(w)
    return len(seen) == len(cells)


def run(n, seed, depth=4, grow_depth=True, gamma=0.95, max_steps=None, check_global=False,
        assert_connected=False, tol=1e-4):
    world = World(n, gamma=gamma)
    grow = {} if grow_depth else None
    rng = random.Random(seed)
    max_steps = max_steps if max_steps is not None else 100 * n
    actuations = steps = idle = 0
    surface_total = 0
    sweeps_total = 0
    totals = {"candidates": 0, "refused_lock": 0, "refused_depth": 0,
              "depth_refusals_globally_safe": 0}
    started = time.time()
    completed = world.goal_filled()
    while not completed and steps < max_steps:
        masks = world.action_masks()
        sweeps_total += world.solve(masks, tol=tol)
        surface_total += world.surface_count()
        moved, stats = step(world, rng, depth, masks, check_global, grow)
        for key in totals:
            totals[key] += stats[key]
        steps += 1
        actuations += moved
        if assert_connected and not connected(world.cells):
            raise AssertionError(f"disconnected after step {steps}")
        idle = idle + 1 if moved == 0 else 0
        completed = world.goal_filled()
        if idle >= 3:
            break
    return {
        "n": n, "modules": n ** 3, "seed": seed, "depth": depth, "grow_depth": grow_depth, "gamma": gamma,
        "tol": tol, "max_steps": max_steps,
        "completed": completed, "stalled": (not completed) and idle >= 3,
        "total_actuations": actuations, "time_steps": steps,
        "avg_parallel_actuations": actuations / steps if steps else 0.0,
        "avg_surface_modules": surface_total / steps if steps else 0.0,
        "dp_sweeps": sweeps_total, "connected_at_end": connected(world.cells),
        "in_goal_at_end": sum(1 for c in world.goal_cells if c in world.cells),
        **totals, "wall_seconds": round(time.time() - started, 3),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--depth", type=int, default=4, help="initial connecting-cycle depth limit; 0 means unbounded")
    p.add_argument("--fixed-depth", action="store_true", help="never grow a module's depth limit after a refusal")
    p.add_argument("--gamma", type=float, default=0.95)
    p.add_argument("--max-steps", type=int, default=None)
    p.add_argument("--check-global", action="store_true")
    p.add_argument("--assert-connected", action="store_true", help="fail if any round leaves the robot disconnected")
    a = p.parse_args(argv)
    depth = None if a.depth == 0 else a.depth
    rec = run(a.n, a.seed, depth=depth, grow_depth=not a.fixed_depth, gamma=a.gamma, max_steps=a.max_steps,
              check_global=a.check_global, assert_connected=a.assert_connected)
    json.dump(rec, sys.stdout)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
