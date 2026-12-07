import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from srloco import sim  # noqa: E402


def test_four_actions_per_face():
    assert len(sim.ACTIONS) == 24
    for s in sim.DIRS:
        assert sum(1 for a_s, _ in sim.ACTIONS if a_s == s) == 4


def test_slide_and_convex_are_exclusive():
    world = sim.World(3)
    for slide, _, convex, _ in world.action_masks():
        assert not (slide & convex).any()


def test_top_corner_module_has_a_convex_move_over_the_back():
    world = sim.World(3)
    masks = world.action_masks()
    corner = world.idx((0, 0, 2))
    kinds = [(bool(slide[corner]), bool(convex[corner])) for slide, _, convex, _ in masks]
    assert any(c for _, c in kinds)


def ring_world():
    world = sim.World(3)
    world.cells = {(x, y, 0) for x in range(3) for y in range(3)} - {(1, 1, 0)}
    return world


def test_depth_limit_refuses_long_cycle_and_unbounded_accepts():
    world = ring_world()
    mover = (1, 0, 0)
    assert sim.connecting_paths(world, mover, set(), 4) is None
    path = sim.connecting_paths(world, mover, set(), None)
    assert path == world.cells - {mover}


def test_moving_modules_are_not_used_as_connections():
    world = ring_world()
    assert sim.connecting_paths(world, (1, 0, 0), {(1, 2, 0)}, None) is None


def test_small_cube_fills_goal_and_stays_connected():
    rec = sim.run(3, seed=1, assert_connected=True)
    assert rec["completed"] and rec["connected_at_end"]
    assert rec["in_goal_at_end"] == 27
    assert rec["avg_parallel_actuations"] < rec["avg_surface_modules"]


def test_runs_are_deterministic_per_seed():
    a = sim.run(3, seed=2)
    b = sim.run(3, seed=2)
    a.pop("wall_seconds")
    b.pop("wall_seconds")
    assert a == b
