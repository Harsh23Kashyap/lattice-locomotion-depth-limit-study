"""Write public/data.json from validated results only. Fails if the validation did not pass, the rerun did not match,
or a projected input changed after validation."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")

# LOCAL_STATUS.json is a validation input, but every later stage rewrites it and nothing here reads it.
STATUS_FILES = {"LOCAL_STATUS.json"}

RUN_FIELDS = ["run", "arm", "n", "modules", "seed", "completed", "stalled", "time_steps", "total_actuations",
              "avg_parallel_actuations", "avg_surface_modules", "candidates", "refused_lock", "refused_depth",
              "depth_refusals_globally_safe", "connected_at_end", "in_goal_at_end"]
SUMMARY_FIELDS = ["n", "mean", "sd", "lo", "hi", "half_width", "precision_floor", "discordant_pairs", "discordant_floor"]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def project():
    validation = load("results/extension-validation.json")
    assert validation["passed"] is True, "extension validation did not pass"
    for rel, digest in validation["inputs"].items():
        if rel in STATUS_FILES:
            continue
        assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after validation"
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "clean rerun did not match"

    claims = load("claims.json")["claims"]
    records = load("results/extension/runs.json")["records"]
    analysis = load("results/extension/analysis.json")

    sides = []
    for key in ("primary_side", "secondary_side"):
        side = analysis[key]
        by_seed = {}
        for r in records:
            if r["n"] == side["side"]:
                by_seed.setdefault(r["seed"], {})[r["arm"]] = {k: r[k] for k in RUN_FIELDS}
        cases = []
        for seed in side["complete_pairs"]:
            pair = by_seed[seed]
            cases.append({"seed": seed, "control": pair["control"], "treatment": pair["treatment"],
                          "step_difference": pair["control"]["time_steps"] - pair["treatment"]["time_steps"]})
        sides.append({"side": side["side"], "role": key, "verdict": side["verdict"],
                      "summary": {k: side["primary"][k] for k in SUMMARY_FIELDS},
                      "parallel_gain": {k: side["mechanism"]["parallel_gain"][k] for k in ("mean", "lo", "hi")},
                      "cases": cases})

    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "label", "text", "display_values")} for c in claims],
            "sides": sides,
            "sources": {"runs": "results/extension/runs.json", "analysis": "results/extension/analysis.json",
                        "runs_sha256": sha256(os.path.join(PKG, "results/extension/runs.json")),
                        "validation": "results/extension-validation.json", "rerun": "results/rerun.json"}}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = project()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
