"""Sealed extension run: bounded connecting-cycle search (control) against an unbounded one (treatment).

    python3 scripts/run_extension.py

Refuses to start unless results/freeze.json matches every sealed file, and refuses to overwrite
results/extension/. Writes one gzip receipt per simulator call, progress in JSONL, then the analysis
and results/extension-run.json.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PKG, integrity, run_one, sim_cmd  # noqa: E402
import analyze_extension  # noqa: E402

PRIMARY_SEEDS = tuple(range(100, 113))     # 13 seeds, from the precision calculation in PROTOCOL.md
SECONDARY_SEEDS = tuple(range(100, 105))   # side 7, descriptive only
ARMS = {"control": {"depth": 4, "check_global": True}, "treatment": {"depth": 0, "check_global": False}}
OUT = "results/extension"


def plan():
    jobs = []
    for side, seeds in ((5, PRIMARY_SEEDS), (7, SECONDARY_SEEDS)):
        for seed in seeds:
            for arm, cfg in ARMS.items():
                jobs.append((side, seed, arm, cfg))
    return jobs


def preflight(pkg=PKG):
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        return ["no seal: results/freeze.json is missing"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(os.path.join(pkg, OUT)):
        problems.append(f"refusing to overwrite {OUT}")
    return problems


def main():
    problems = preflight()
    if problems:
        sys.exit("preflight failed: " + "; ".join(problems))
    out = os.path.join(PKG, OUT)
    os.makedirs(os.path.join(out, "receipts"))
    progress = os.path.join(out, "progress.jsonl")
    records = []
    for side, seed, arm, cfg in plan():
        name = f"n{side}-s{seed}-{arm}"
        integrity.append_progress(progress, {"event": "start", "run": name, "at": time.strftime("%H:%M:%S")})
        rec = run_one(sim_cmd(side, seed, cfg["depth"], check_global=cfg["check_global"], assert_connected=True),
                      os.path.join(out, "receipts", f"{name}.json.gz"), timeout=1800)
        rec.update({"run": name, "arm": arm, "n": side, "seed": seed})
        records.append(rec)
        integrity.append_progress(progress, {"event": "done", "run": name, "at": time.strftime("%H:%M:%S"),
                                             "failed": rec.get("failed", False)})
    runs_path = os.path.join(out, "runs.json")
    with integrity.open_new(runs_path) as f:
        json.dump({"records": records}, f, indent=1)
        f.write("\n")
    analysis_path = os.path.join(out, "analysis.json")
    analyze_extension.main([runs_path, analysis_path])
    failed = [r["run"] for r in records if r.get("failed")]
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "failed_runs": failed, "failure_kept": bool(failed),
                   "outputs": [f"{OUT}/runs.json", f"{OUT}/analysis.json", f"{OUT}/progress.jsonl"],
                   "runs_sha256": integrity.sha256_file(runs_path)}, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
