"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    with open(DIST) as f:
        data = json.load(f)
    problems = []

    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, claims.json has {len(claims)}")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "display_values", "label")):
            problems.append(f"claim {c['id']} differs from claims.json")

    records = {r["run"]: r for r in load("results/extension/runs.json")["records"]}
    analysis = load("results/extension/analysis.json")
    seen = 0
    for side in data["sides"]:
        src = analysis[side["role"]]
        if side["side"] != src["side"] or side["verdict"] != src["verdict"]:
            problems.append(f"side {side['side']}: side or verdict differs")
        for k, v in side["summary"].items():
            if src["primary"][k] != v:
                problems.append(f"side {side['side']}: summary {k} differs")
        for k, v in side["parallel_gain"].items():
            if src["mechanism"]["parallel_gain"][k] != v:
                problems.append(f"side {side['side']}: parallel gain {k} differs")
        if [c["seed"] for c in side["cases"]] != src["complete_pairs"]:
            problems.append(f"side {side['side']}: seeds differ from complete_pairs")
        for case in side["cases"]:
            for arm in ("control", "treatment"):
                run = case[arm]
                rec = records.get(run["run"])
                if rec is None:
                    problems.append(f"{run['run']} not in runs.json")
                    continue
                seen += 1
                for k, v in run.items():
                    if rec[k] != v:
                        problems.append(f"{run['run']}: {k} differs")
            if case["step_difference"] != case["control"]["time_steps"] - case["treatment"]["time_steps"]:
                problems.append(f"side {side['side']} seed {case['seed']}: step difference wrong")
    if seen != len(records):
        problems.append(f"{seen} runs projected, runs.json has {len(records)}")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {seen} runs)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
