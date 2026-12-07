"""Clean rerun of all 36 extension calls into results/rerun/, judged by the Rerun tolerance in PROTOCOL.md.

    python3 -B validate/clean_rerun.py      (from the toolkit folder, through prt heavy)

Reuses the locked environment/.venv without a rebuild. Bytecode is never written (-B and
PYTHONDONTWRITEBYTECODE) and never read from a cache: PYTHONPYCACHEPREFIX points at an empty
directory, so every module compiles from source. Each call repeats the exact argv kept in its
original receipt. Refuses to start if a sealed file changed or if results/rerun/ already exists.
"""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = "results/extension"
OUT = "results/rerun"
PREFIX = f"{OUT}/empty-pycache-prefix"
REL_TOL = 1e-9
EXCLUDED = ["wall_seconds", "receipt seconds", "progress timestamps"]
OUTER = "cd toolkit && python3 -m prt heavy -- python3 -B ../projects/lattice-locomotion-depth-limit-study/validate/clean_rerun.py"


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def changed_sealed_files():
    with open("results/freeze.json") as f:
        files = json.load(f)["files"]
    return [p for p, h in files.items() if not os.path.exists(p) or sha256(p) != h]


def compare(orig, new):
    diffs, max_rel = [], 0.0
    for key in sorted(set(orig) | set(new)):
        if key in EXCLUDED:
            continue
        if key not in orig or key not in new:
            diffs.append({"run": orig.get("run"), "field": key, "original": orig.get(key), "rerun": new.get(key)})
            continue
        a, b = orig[key], new[key]
        if key.startswith("avg_") and isinstance(a, float) and isinstance(b, float):
            rel = abs(a - b) / max(abs(a), abs(b), 1e-300)
            max_rel = max(max_rel, rel)
            if rel > REL_TOL:
                diffs.append({"run": orig["run"], "field": key, "original": a, "rerun": b, "relative": rel})
        elif type(a) is not type(b) or a != b:
            diffs.append({"run": orig["run"], "field": key, "original": a, "rerun": b})
    return diffs, max_rel


def main():
    os.chdir(PKG)
    changed = changed_sealed_files()
    if changed:
        sys.exit("sealed files changed: " + ", ".join(changed))
    for path in (OUT, "results/rerun.json"):
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
    with open(f"{ORIG}/runs.json") as f:
        original = json.load(f)["records"]
    os.makedirs(f"{OUT}/receipts")
    os.makedirs(PREFIX)
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": "src", "PYTHONHASHSEED": "0",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1", "PYTHONPYCACHEPREFIX": PREFIX}
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    records, calls, diffs, failed, max_rel = [], [], [], [], 0.0
    for orig in original:
        name = orig["run"]
        with gzip.open(f"{ORIG}/receipts/{name}.json.gz", "rt") as f:
            cmd = json.load(f)["cmd"]
        calls.append(" ".join(cmd))
        with open(f"{OUT}/progress.jsonl", "a") as f:
            f.write(json.dumps({"event": "start", "run": name, "at": time.strftime("%H:%M:%S")}) + "\n")
        t0 = time.time()
        try:
            proc = subprocess.run(cmd, cwd=".", env=env, capture_output=True, text=True, timeout=1800)
            rc, out, err, timed_out = proc.returncode, proc.stdout, proc.stderr, False
        except subprocess.TimeoutExpired as exc:
            rc, out, err, timed_out = None, exc.stdout or "", exc.stderr or "", True
        receipt = {"cmd": cmd, "cwd": ".", "env": env, "returncode": rc, "timed_out": timed_out,
                   "seconds": round(time.time() - t0, 3), "stdout": out, "stderr": err,
                   "input_sha256": {"src/srloco/sim.py": sha256("src/srloco/sim.py")}}
        with gzip.open(f"{OUT}/receipts/{name}.json.gz", "xt") as f:
            json.dump(receipt, f)
        if rc != 0 or timed_out:
            failed.append(name)
            diffs.append({"run": name, "field": "returncode", "original": 0, "rerun": rc, "timed_out": timed_out})
            new = {"run": name, "failed": True}
        else:
            new = json.loads(out.strip().splitlines()[-1])
            new.update({"run": name, "arm": orig["arm"], "n": orig["n"], "seed": orig["seed"]})
            d, rel = compare(orig, new)
            diffs += d
            max_rel = max(max_rel, rel)
        records.append(new)
        with open(f"{OUT}/progress.jsonl", "a") as f:
            f.write(json.dumps({"event": "done", "run": name, "at": time.strftime("%H:%M:%S"),
                                "failed": name in failed}) + "\n")
    leftover = sum(len(files) for _, _, files in os.walk(PREFIX))
    if leftover == 0:
        for root, dirs, _ in sorted(os.walk(PREFIX), key=lambda w: -len(w[0])):
            os.rmdir(root)
    else:
        diffs.append({"field": "pycache prefix", "files_written": leftover})
    with open(f"{OUT}/runs.json", "x") as f:
        json.dump({"records": records}, f, indent=1)
        f.write("\n")
    pairs = {}
    for r in records:
        if r.get("n") == 5 and not r.get("failed"):
            pairs.setdefault(r["seed"], {})[r["arm"]] = r["time_steps"]
    paired = [p["control"] - p["treatment"] for p in pairs.values() if len(p) == 2]
    compared = sorted({k for r in original for k in r if k not in EXCLUDED})
    rec = {
        "label": "clean rerun",
        "environment": ("locked environment/.venv reused, no rebuild (Python and pins from environment/uv.lock); "
                        "python -B with PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory "
                        "so no cached bytecode is read, PYTHONNOUSERSITE=1, PATH /usr/bin:/bin, PYTHONPATH src, "
                        "PYTHONHASHSEED 0; sealed files checked against results/freeze.json before the first call"),
        "commands": [OUTER],
        "call_commands": calls,
        "calls": len(records),
        "failed_calls": failed,
        "output_dir": OUT,
        "started": started,
        "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "pycache_prefix_files_after_run": leftover,
        "compared": [f"results/extension/runs.json records[*].{k}" for k in compared],
        "excluded_fields": EXCLUDED,
        "tolerances": {"integer, boolean and string fields, and the gamma and tol parameters": "exact",
                       "avg_parallel_actuations, avg_surface_modules": f"relative difference at most {REL_TOL}"},
        "max_relative_difference_in_averages": max_rel,
        "primary_endpoint_rerun": {"pairs": len(paired), "mean_paired_time_steps": sum(paired) / len(paired) if paired else None},
        "runs_sha256": sha256(f"{OUT}/runs.json"),
        "matched": not diffs and not failed and len(records) == len(original),
        "differences": diffs,
    }
    with open("results/rerun.json", "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": rec["matched"], "calls": rec["calls"], "differences": len(diffs)}))


if __name__ == "__main__":
    main()
