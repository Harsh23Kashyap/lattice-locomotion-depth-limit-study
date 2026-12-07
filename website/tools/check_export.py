"""Check a seed-pair export from the site: provenance, claim ids and every run value against the saved records.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the export matches website/dist/data.json (or public/data.json) and results/extension/runs.json.
"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def site_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def check(export):
    problems = []
    data = site_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if export.get("schema") != 1:
        problems.append("schema is not 1")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs from data.json")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from data.json")
    known = {c["id"] for c in data["claims"]}
    ids = export.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append(f"claim ids {ids} not all in data.json")

    runs_path = os.path.join(PKG, "results", "extension", "runs.json")
    with open(runs_path, "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != data["sources"]["runs_sha256"]:
        problems.append("results/extension/runs.json changed since data.json was built")
    records = {r["run"]: r for r in json.loads(raw)["records"]}

    case = export.get("case") or {}
    side = next((s for s in data["sides"] if s["side"] == case.get("side")), None)
    if side is None or case.get("seed") not in [c["seed"] for c in side["cases"]]:
        problems.append(f"side {case.get('side')} seed {case.get('seed')} is not a saved pair")
    for arm in ("control", "treatment"):
        run = case.get(arm) or {}
        rec = records.get(run.get("run"))
        if rec is None:
            problems.append(f"{arm} run {run.get('run')} not in runs.json")
            continue
        if rec["arm"] != arm or rec["seed"] != case.get("seed") or rec["n"] != case.get("side"):
            problems.append(f"{arm} run {run['run']} does not belong to this pair")
        for k, v in run.items():
            if rec.get(k) != v:
                problems.append(f"{run['run']}: {k} is {v!r}, runs.json has {rec.get(k)!r}")
    try:
        want = case["control"]["time_steps"] - case["treatment"]["time_steps"]
        if case.get("step_difference") != want:
            problems.append(f"step_difference {case.get('step_difference')} should be {want}")
    except (KeyError, TypeError):
        problems.append("time steps missing")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1]) as f:
        export = json.load(f)
    problems = check(export)
    for p in problems:
        print("FAIL", p)
    case = export.get("case", {})
    print("export check", "FAIL" if problems else "PASS", f"(side {case.get('side')}, seed {case.get('seed')})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
