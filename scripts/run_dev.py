"""Development-slice runs made before the seal: the baseline check and the discriminating-power check.

    python3 scripts/run_dev.py baseline   writes results/baseline/
    python3 scripts/run_dev.py power      writes results/dev-power/
    python3 scripts/run_dev.py connectivity  writes results/baseline-connectivity/ (baseline configs, every round checked)

Each plan writes into a directory that must not exist yet. Evaluation seeds (100 and up) are refused here.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PKG, integrity, run_one, sim_cmd  # noqa: E402

DEV_SEEDS = (1, 2, 3, 4, 5)
PLANS = {
    "baseline": ("results/baseline",
                 [(5, s, 4, False, True) for s in DEV_SEEDS] + [(10, 1, 4, False, True)]),
    "power": ("results/dev-power",
              [(5, s, 0, False, False) for s in DEV_SEEDS]),
    "connectivity": ("results/baseline-connectivity",
                     [(5, s, 4, False, True) for s in DEV_SEEDS] + [(10, 1, 4, False, True)]),
}


def main(argv):
    if len(argv) != 1 or argv[0] not in PLANS:
        sys.exit(f"usage: run_dev.py {{{','.join(PLANS)}}}")
    rel, configs = PLANS[argv[0]]
    out = os.path.join(PKG, rel)
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {rel}")
    assert all(seed < 100 for _, seed, _, _, _ in configs), "evaluation seeds are sealed"
    os.makedirs(os.path.join(out, "receipts"))
    progress = os.path.join(out, "progress.jsonl")
    records = []
    for n, seed, depth, fixed, check_global in configs:
        name = f"n{n}-s{seed}-d{depth}{'-fixed' if fixed else ''}"
        integrity.append_progress(progress, {"event": "start", "run": name, "at": time.strftime("%H:%M:%S")})
        rec = run_one(sim_cmd(n, seed, depth, fixed, check_global, assert_connected=argv[0] == "connectivity"),
                      os.path.join(out, "receipts", f"{name}.json.gz"), timeout=1800)
        rec["run"] = name
        records.append(rec)
        integrity.append_progress(progress, {"event": "done", "run": name, "at": time.strftime("%H:%M:%S"),
                                             "failed": rec.get("failed", False)})
    with integrity.open_new(os.path.join(out, "runs.json")) as f:
        json.dump({"plan": argv[0], "records": records}, f, indent=1)
        f.write("\n")
    print(json.dumps([{k: r.get(k) for k in ("run", "completed", "total_actuations", "time_steps",
                                              "avg_parallel_actuations", "avg_surface_modules")}
                      for r in records], indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
