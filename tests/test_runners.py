import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze_extension as ax  # noqa: E402
import run_extension as rx  # noqa: E402


def make_pkg(tmp_path, sealed_text, current_text):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text(current_text)
    digest = rx.integrity.sha256_file(str(tmp_path / "PROTOCOL.md")) if sealed_text == current_text else "0" * 64
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": digest}}))
    return str(tmp_path)


def test_preflight_refuses_without_seal(tmp_path):
    assert rx.preflight(str(tmp_path)) == ["no seal: results/freeze.json is missing"]


def test_preflight_refuses_changed_file(tmp_path):
    pkg = make_pkg(tmp_path, "sealed", "edited")
    assert rx.preflight(pkg) == ["changed: PROTOCOL.md"]


def test_preflight_refuses_to_overwrite(tmp_path):
    pkg = make_pkg(tmp_path, "same", "same")
    assert rx.preflight(pkg) == []
    os.makedirs(os.path.join(pkg, rx.OUT))
    assert rx.preflight(pkg) == [f"refusing to overwrite {rx.OUT}"]


def test_plan_uses_only_evaluation_seeds_and_both_arms():
    jobs = rx.plan()
    assert all(seed >= 100 for _, seed, _, _ in jobs)
    assert len([j for j in jobs if j[0] == 5]) == 2 * len(rx.PRIMARY_SEEDS) == 26


def records(diffs, parallel_gain=0.5, safe=10):
    out = []
    for i, d in enumerate(diffs):
        seed = 100 + i
        out.append({"n": 5, "seed": seed, "arm": "control", "completed": True, "time_steps": 50 + d,
                    "avg_parallel_actuations": 17.0, "avg_surface_modules": 100.0,
                    "depth_refusals_globally_safe": safe})
        out.append({"n": 5, "seed": seed, "arm": "treatment", "completed": True, "time_steps": 50,
                    "avg_parallel_actuations": 17.0 + parallel_gain + 0.1 * (i % 3),
                    "avg_surface_modules": 100.0, "depth_refusals_globally_safe": 0})
    return out


def test_classifies_tie():
    res = ax.analyze(records([1, -1, 0, 1, -1, 1, -1, 0, 1, -1, 1, -1, 0]))
    assert res["verdict"] == "tie"


def test_classifies_supported():
    res = ax.analyze(records([4, 5, 4, 6, 5, 4, 5, 6, 4, 5, 4, 5, 6]))
    assert res["verdict"] == "supported"


def test_supported_steps_without_mechanism_is_flagged():
    res = ax.analyze(records([4, 5, 4, 6, 5, 4, 5, 6, 4, 5, 4, 5, 6], parallel_gain=-0.5))
    assert res["verdict"] == "fewer steps without the predicted parallelism gain"


def test_incomplete_pairs_are_dropped_and_reported():
    recs = records([1, -1, 0, 1, -1, 1, -1, 0, 1, -1, 1, -1, 0])
    recs[0]["completed"] = False
    res = ax.analyze(recs)
    assert res["incomplete"] == [100] and len(res["complete_pairs"]) == 12
