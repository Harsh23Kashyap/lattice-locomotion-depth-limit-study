"""Primary analysis for the sealed extension: paired time-step difference, bounded minus unbounded search.

    python3 scripts/analyze_extension.py results/extension/runs.json results/extension/analysis.json
"""
import json
import math
import sys

MARGIN = 2.5          # equivalence margin in time steps (about 5 percent of a 49-step run)
PRECISION = 1.25      # largest allowed 95 percent half-width, half the margin
DISCORDANT_FLOOR = 6  # fewest seeds whose two arms differ in time steps
# Two-sided 95 percent Student t critical values by degrees of freedom.
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093,
        20: 2.086, 25: 2.060, 30: 2.042}


def t_crit(df):
    if df in T975:
        return T975[df]
    below = max(k for k in T975 if k <= df)
    return T975[below]


def interval(values):
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return {"n": n, "mean": mean, "sd": None, "lo": None, "hi": None, "half_width": None}
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    half = t_crit(n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "lo": mean - half, "hi": mean + half, "half_width": half}


def classify(ci, discordant, mechanism_ok):
    if ci["n"] < 2 or ci["half_width"] is None:
        return "inconclusive: fewer than 2 complete pairs"
    if discordant < DISCORDANT_FLOOR:
        return "inconclusive: below the discordant-pair floor"
    if ci["half_width"] > PRECISION:
        return "inconclusive: interval wider than the precision floor"
    if -MARGIN < ci["lo"] and ci["hi"] < MARGIN:
        return "tie"
    if ci["lo"] > 0:
        return "supported" if mechanism_ok else "fewer steps without the predicted parallelism gain"
    if ci["hi"] < 0:
        return "reversed"
    return "inconclusive: interval crosses a margin boundary"


def analyze(records, side=5):
    arms = {"control": {}, "treatment": {}}
    for r in records:
        if r.get("n") == side and r.get("arm") in arms:
            arms[r["arm"]][r["seed"]] = r
    seeds = sorted(set(arms["control"]) | set(arms["treatment"]))
    pairs = [s for s in seeds if arms["control"].get(s, {}).get("completed") and
             arms["treatment"].get(s, {}).get("completed")]
    steps = [arms["control"][s]["time_steps"] - arms["treatment"][s]["time_steps"] for s in pairs]
    parallel = [arms["treatment"][s]["avg_parallel_actuations"] - arms["control"][s]["avg_parallel_actuations"]
                for s in pairs]
    safe = [arms["control"][s]["depth_refusals_globally_safe"] for s in pairs]
    ci_steps = interval(steps) if steps else {"n": 0, "half_width": None}
    ci_par = interval(parallel) if parallel else {"n": 0, "lo": None}
    mechanism_ok = bool(safe) and min(safe) > 0 and ci_par.get("lo") is not None and ci_par["lo"] > 0
    discordant = sum(1 for d in steps if d != 0)
    return {
        "side": side, "seeds_planned": seeds, "complete_pairs": pairs,
        "incomplete": [s for s in seeds if s not in pairs],
        "primary": {"endpoint": "time steps, bounded minus unbounded, mean paired difference",
                    **ci_steps, "margin": MARGIN, "precision_floor": PRECISION,
                    "discordant_pairs": discordant, "discordant_floor": DISCORDANT_FLOOR},
        "mechanism": {"control_safe_depth_refusals": safe, "parallel_gain": ci_par, "ok": mechanism_ok},
        "verdict": classify(ci_steps, discordant, mechanism_ok),
        "ordering_parallel_below_surface": all(
            r["avg_parallel_actuations"] < r["avg_surface_modules"]
            for arm in arms.values() for r in arm.values() if r.get("completed")),
    }


def main(argv):
    src, dst = argv
    with open(src) as f:
        records = json.load(f)["records"]
    result = {"primary_side": analyze(records, 5), "secondary_side": analyze(records, 7)}
    with open(dst, "x") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print(json.dumps({"primary": result["primary_side"]["verdict"],
                      "mean": result["primary_side"]["primary"].get("mean")}))


if __name__ == "__main__":
    main(sys.argv[1:])
