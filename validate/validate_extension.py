"""Independent validator for the sealed extension run (PROTOCOL.md, Validation scope).

    python3 -B validate/validate_extension.py [--dry]

Reads only raw outputs (results/extension/runs.json, receipts, progress.jsonl, analysis.json and the
run records) plus constants copied from PROTOCOL.md. Uses the standard library only and imports no
simulator or runner code. Recomputes the paired time-step endpoint, its 95 percent paired t interval
(critical value from its own Student t inverse), the discordant count, the mechanism check and the
verdict, then reruns the record checks on planted corruptions, each of which must be rejected.
Writes results/extension-validation.json in exclusive mode unless --dry is given.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = "results/extension/runs.json"
ANALYSIS = "results/extension/analysis.json"
PROGRESS = "results/extension/progress.jsonl"
RUN_RECORD = "results/extension-run.json"
RUNNER_RECORD = "results/extension-run.runner.json"
SEAL = "results/freeze.json"
OUT = "results/extension-validation.json"

# From PROTOCOL.md (Evaluation cohort, Methods, Analysis plan); confirmed against its text below.
COHORTS = {"primary_side": (5, list(range(100, 113))), "secondary_side": (7, list(range(100, 105)))}
ARMS = ("control", "treatment")
DEPTH = {"control": "4", "treatment": "0"}
# Records carry depth null for an unbounded search; the receipt command still says --depth 0.
DEPTH_FIELD = {"control": 4, "treatment": None}
MARGIN, PRECISION_FLOOR, DISCORDANT_FLOOR, MAX_STEPS_PER_SIDE = 2.5, 1.25, 6, 100
RUNNER_FIELDS = ("run", "arm")
TOL = 1e-9


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    with open(path, "rb") as f:
        return sha256_bytes(f.read())


def serialize(records):
    return (json.dumps({"records": records}, indent=1) + "\n").encode()


def betacf(a, b, x):
    tiny, c, d = 1e-300, 1.0, 1.0 - (a + b) * x / (a + 1.0)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 400):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                    -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 + num * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + num / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1.0) < 1e-15:
            break
    return h


def reg_inc_beta(a, b, x):
    if x <= 0.0 or x >= 1.0:
        return 0.0 if x <= 0.0 else 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * betacf(a, b, x) / a
    return 1.0 - front * betacf(b, a, 1.0 - x) / b


def t_cdf(t, df):
    tail = 0.5 * reg_inc_beta(df / 2.0, 0.5, df / (df + t * t))
    return 1.0 - tail if t >= 0 else tail


def t_crit(df, p=0.975):
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if t_cdf(mid, df) < p else (lo, mid)
    return (lo + hi) / 2.0


def t_table(df):
    """PROTOCOL.md uses tabulated critical values; printed t tables give 3 decimals."""
    return round(t_crit(df), 3)


def paired_interval(diffs, crit=t_table):
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1)) if n > 1 else float("nan")
    half = crit(n - 1) * sd / math.sqrt(n) if n > 1 else float("nan")
    return {"n": n, "mean": mean, "sd": sd, "lo": mean - half, "hi": mean + half, "half_width": half}


def verdict(n_pairs, discordant, lo, hi, half, mech_ok):
    if n_pairs < 2:
        return "inconclusive", "fewer than 2 complete pairs"
    if discordant < DISCORDANT_FLOOR:
        return "inconclusive", "below the discordant-pair floor"
    if half > PRECISION_FLOOR:
        return "inconclusive", "interval wider than the precision floor"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie", ""
    if lo > 0 and mech_ok:
        return "supported", ""
    if lo > 0:
        return "fewer steps without the predicted parallelism gain", ""
    if hi < 0:
        return "reversed", ""
    return "inconclusive", "interval crosses a margin boundary"


def close(a, b, tol=TOL):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= tol * max(1.0, abs(a), abs(b))
    return a == b


def plan():
    return [(side, seed, arm) for side, seeds in COHORTS.values() for seed in seeds for arm in ARMS]


def analyse_side(records, side, seeds):
    by = {(r.get("seed"), r.get("arm")): r for r in records if r.get("n") == side}
    complete = [s for s in seeds if all(by.get((s, a), {}).get("completed") is True for a in ARMS)]
    steps = [by[(s, "control")]["time_steps"] - by[(s, "treatment")]["time_steps"] for s in complete]
    primary = paired_interval(steps) if steps else {"n": 0}
    discordant = sum(1 for d in steps if d != 0)
    safe = [by[(s, "control")]["depth_refusals_globally_safe"] for s in complete]
    gain = paired_interval([by[(s, "treatment")]["avg_parallel_actuations"] -
                            by[(s, "control")]["avg_parallel_actuations"] for s in complete]) if complete else {"n": 0}
    mech_ok = bool(safe) and all(x >= 1 for x in safe) and gain.get("lo", -1) > 0
    cls, reason = verdict(len(complete), discordant, primary.get("lo"), primary.get("hi"),
                          primary.get("half_width"), mech_ok)
    side_runs = [r for r in records if r.get("n") == side]
    ordering = all(r["avg_parallel_actuations"] < r["avg_surface_modules"] for r in side_runs)
    return {"complete_pairs": complete, "incomplete": [s for s in seeds if s not in complete],
            "paired_differences": steps, "primary": primary, "discordant_pairs": discordant,
            "safe_depth_refusals": safe, "parallel_gain": gain, "mechanism_ok": mech_ok,
            "verdict_class": cls, "verdict_reason": reason, "ordering": ordering,
            "arm_means": {a: {k: sum(by[(s, a)][k] for s in complete) / len(complete)
                              for k in ("time_steps", "avg_parallel_actuations", "refused_depth")}
                          for a in ARMS} if complete else {}}


def record_checks(records, ctx):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    raw = serialize(records)
    check("runs.json sha256 equals runs_sha256 in both run records",
          sha256_bytes(raw) == ctx["run_record"]["runs_sha256"] == ctx["runner_record"]["runs_sha256"],
          sha256_bytes(raw))
    want = plan()
    got = [(r.get("n"), r.get("seed"), r.get("arm")) for r in records]
    check("membership: 36 runs, side 5 seeds 100 to 112 and side 7 seeds 100 to 104, both arms",
          sorted(got, key=str) == sorted(want, key=str) and len(set(got)) == len(got) == 36,
          f"{len(got)} records, {len(set(got))} distinct")
    check("order: side 5 then side 7, seeds ascending, control before treatment", got == want)
    check("run names match n, seed and arm",
          all(r.get("run") == f"n{r.get('n')}-s{r.get('seed')}-{r.get('arm')}" for r in records))
    bad_arm = [r.get("run") for r in records
               if r.get("arm") not in DEPTH_FIELD or r.get("depth") != DEPTH_FIELD[r["arm"]]
               or (r.get("arm") == "control" and r.get("grow_depth") is not True)
               or (r.get("arm") == "treatment" and r.get("depth_refusals_globally_safe") != 0)]
    check("arm settings: control depth 4 with growth; treatment depth null (unbounded, --depth 0) with no global check",
          not bad_arm,
          f"mismatched: {bad_arm}")
    bad_rec = []
    for r in records:
        rc = ctx["receipts"].get(r.get("run"))
        if rc is None or rc["returncode"] != 0 or rc["timed_out"]:
            bad_rec.append(f"{r.get('run')}: receipt missing or call failed")
            continue
        out = json.loads(rc["stdout"].strip().splitlines()[-1])
        if out != {k: v for k, v in r.items() if k not in RUNNER_FIELDS}:
            bad_rec.append(f"{r.get('run')}: record differs from receipt stdout")
        cmd = rc["cmd"]
        expect = ["--n", str(r.get("n")), "--seed", str(r.get("seed")), "--depth", DEPTH.get(r.get("arm"), "?")]
        flags_ok = ("--check-global" in cmd) == (r.get("arm") == "control") and "--assert-connected" in cmd
        if cmd[1:4] != ["-B", "-m", "srloco.sim"] or cmd[4:10] != expect or not flags_ok:
            bad_rec.append(f"{r.get('run')}: receipt command does not match the arm")
        if rc["input_sha256"].get("src/srloco/sim.py") != ctx["seal"]["files"]["src/srloco/sim.py"]:
            bad_rec.append(f"{r.get('run')}: simulator hash differs from the seal")
    check("each record equals its receipt stdout; receipt command, exit code and simulator hash agree",
          not bad_rec, "; ".join(bad_rec[:6]))
    bad_inv = []
    for r in records:
        n = r.get("n", 0)
        try:
            if r["modules"] != n ** 3 or r["max_steps"] != MAX_STEPS_PER_SIDE * n:
                bad_inv.append(f"{r['run']}: modules or max_steps")
            if r["completed"] and (r["in_goal_at_end"] != r["modules"] or not r["connected_at_end"] or r["stalled"]):
                bad_inv.append(f"{r['run']}: completed without every goal cell filled and connected")
            if not 0 < r["time_steps"] <= r["max_steps"]:
                bad_inv.append(f"{r['run']}: time steps out of range")
            if not close(r["avg_parallel_actuations"], r["total_actuations"] / r["time_steps"], 1e-12):
                bad_inv.append(f"{r['run']}: average parallel actuations is not actuations over time steps")
            counts = ("total_actuations", "time_steps", "refused_lock", "refused_depth",
                      "depth_refusals_globally_safe", "dp_sweeps", "candidates", "in_goal_at_end")
            if any(type(r[k]) is not int or r[k] < 0 for k in counts):
                bad_inv.append(f"{r['run']}: a count is not a non-negative integer")
            if r["depth_refusals_globally_safe"] > r["refused_depth"]:
                bad_inv.append(f"{r['run']}: more safe depth refusals than depth refusals")
        except (KeyError, TypeError, ZeroDivisionError) as exc:
            bad_inv.append(f"{r.get('run')}: {exc!r}")
    check("per-run invariants: completed runs fill all n^3 goal cells and stay connected; "
          "avg parallel actuations = actuations / time steps; counts are non-negative integers",
          not bad_inv, "; ".join(bad_inv[:6]))
    for key, (side, seeds) in COHORTS.items():
        try:
            mine = analyse_side(records, side, seeds)
        except (KeyError, TypeError, ZeroDivisionError) as exc:
            check(f"{key}: recomputation", False, repr(exc))
            continue
        theirs = ctx["analysis"][key]
        tp, mp = theirs["primary"], mine["primary"]
        check(f"{key}: complete and incomplete pairs match analysis.json",
              mine["complete_pairs"] == theirs["complete_pairs"] and mine["incomplete"] == theirs["incomplete"])
        check(f"{key}: paired time-step mean, SD and 95 percent interval match analysis.json",
              all(close(mp.get(k), tp.get(k)) for k in ("n", "mean", "sd", "lo", "hi", "half_width")),
              f"recomputed mean {mp.get('mean')}, interval {mp.get('lo')} to {mp.get('hi')}")
        check(f"{key}: discordant pairs match analysis.json", mine["discordant_pairs"] == tp["discordant_pairs"],
              f"{mine['discordant_pairs']} of {len(mine['complete_pairs'])}")
        tm = theirs["mechanism"]
        check(f"{key}: mechanism check (safe refusals and parallel-gain interval) matches analysis.json",
              mine["safe_depth_refusals"] == tm["control_safe_depth_refusals"]
              and all(close(mine["parallel_gain"].get(k), tm["parallel_gain"].get(k))
                      for k in ("n", "mean", "sd", "lo", "hi", "half_width"))
              and mine["mechanism_ok"] == tm["ok"],
              f"ok={mine['mechanism_ok']}, gain {mine['parallel_gain'].get('lo')} to {mine['parallel_gain'].get('hi')}")
        label = mine["verdict_class"] + (f": {mine['verdict_reason']}" if mine["verdict_reason"] else "")
        check(f"{key}: verdict from the PROTOCOL.md order matches analysis.json",
              theirs["verdict"] == label if mine["verdict_reason"] else theirs["verdict"].startswith(label), label)
        check(f"{key}: paper ordering (parallel below surface) matches analysis.json",
              mine["ordering"] == theirs["ordering_parallel_below_surface"])
        ctx.setdefault("recomputed", {})[key] = mine
    return checks


def reported_count_checks(ctx):
    """Counts stated in the run records and status file, recomputed from the raw outputs."""
    rec, status = ctx["recomputed"], ctx["status"]["stages"]["extension"]
    p5, p7 = rec["primary_side"], rec["secondary_side"]
    runs = ctx["records"]
    events = ctx["progress"]
    order = [r["run"] for r in runs]
    ev_ok = (len(events) == 72 and [e["run"] for e in events] == [x for x in order for _ in (0, 1)]
             and [e["event"] for e in events] == ["start", "done"] * 36
             and all(e.get("failed") is False for e in events if e["event"] == "done"))
    ctrl5 = [r for r in runs if r["n"] == 5 and r["arm"] == "control"]
    treat5 = [r for r in runs if r["n"] == 5 and r["arm"] == "treatment"]
    m = p5["arm_means"]
    out = [
        ("36 receipts and 36 calls exited 0 (extension-run.json receipts 36, failed_runs empty)",
         len(ctx["receipts"]) == 36 == ctx["run_record"]["receipts"] and ctx["run_record"]["failed_runs"] == []
         and all(rc["returncode"] == 0 and not rc["timed_out"] for rc in ctx["receipts"].values()), ""),
        ("72 progress events, start and done per run in run order, none failed", ev_ok, f"{len(events)} events"),
        ("13 of 13 side 5 pairs and 5 of 5 side 7 pairs complete",
         len(p5["complete_pairs"]) == 13 and len(p7["complete_pairs"]) == 5, ""),
        ("status file primary interval and half-width match to 3 decimals",
         [round(p5["primary"]["lo"], 3), round(p5["primary"]["hi"], 3)] == status["primary_ci95"]
         and round(p5["primary"]["half_width"], 3) == status["primary_half_width"]
         and p5["primary"]["mean"] == status["primary_mean_paired_steps"], ""),
        ("safe depth refusals 133 to 194 in 13 of 13 side 5 control runs",
         min(p5["safe_depth_refusals"]) == 133 and max(p5["safe_depth_refusals"]) == 194
         and sum(1 for x in p5["safe_depth_refusals"] if x >= 1) == 13, ""),
        ("side 5 arm means: 49.08 steps both arms; parallel 17.34 control, 17.51 treatment; "
         "treatment refused_depth 123.1",
         round(m["control"]["time_steps"], 2) == 49.08 == round(m["treatment"]["time_steps"], 2)
         and round(m["control"]["avg_parallel_actuations"], 2) == 17.34
         and round(m["treatment"]["avg_parallel_actuations"], 2) == 17.51
         and round(m["treatment"]["refused_depth"], 1) == 123.1, json.dumps(m)),
        ("treatment arm logs 0 safe depth refusals (global check off) in 13 of 13 side 5 runs",
         all(r["depth_refusals_globally_safe"] == 0 for r in treat5) and len(treat5) == 13 == len(ctrl5), ""),
        ("side 7: mean -0.2, interval -10.49 to 10.09, 5 discordant pairs",
         round(p7["primary"]["mean"], 2) == -0.2 and round(p7["primary"]["lo"], 2) == -10.49
         and round(p7["primary"]["hi"], 2) == 10.09 and p7["discordant_pairs"] == 5, ""),
        ("paper ordering held in 36 of 36 runs",
         sum(1 for r in runs if r["avg_parallel_actuations"] < r["avg_surface_modules"]) == 36, ""),
        ("run record verdicts equal the recomputed verdicts",
         ctx["run_record"]["primary_verdict"] == ctx["analysis"]["primary_side"]["verdict"]
         and ctx["run_record"]["secondary_verdict"] == ctx["analysis"]["secondary_side"]["verdict"], ""),
    ]
    return [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in out]


def setup_checks(ctx):
    proto = ctx["protocol"]
    seal_bad = [p for p, h in ctx["seal"]["files"].items() if sha256_file(p) != h]
    needles = ["seeds 100 to 112 (13 seeds)", "seeds 100 to 104", "plus or minus 2.5 steps",
               "half-width of at most 1.25 steps", "at least 6 complete pairs", "relative difference of 1e-9",
               "`--depth 4`", "`--depth 0`", "100 n rounds"]
    missing = [s for s in needles if s not in re.sub(r"\s+", " ", proto)]
    t12, t4 = t_crit(12), t_crit(4)
    return [
        {"name": "sealed files (PROTOCOL.md, code, lockfiles) match results/freeze.json", "ok": not seal_bad,
         "detail": f"{len(ctx['seal']['files']) - len(seal_bad)} of {len(ctx['seal']['files'])} match"},
        {"name": "validator constants appear in PROTOCOL.md", "ok": not missing, "detail": f"missing: {missing}"},
        {"name": "runner record sha256 equals runner_record_sha256 in extension-run.json",
         "ok": sha256_file(RUNNER_RECORD) == ctx["run_record"]["runner_record_sha256"], "detail": ""},
        {"name": "own t critical values agree with printed tables (df 12: 2.179, df 4: 2.776)",
         "ok": round(t12, 3) == 2.179 and round(t4, 3) == 2.776, "detail": f"df 12 {t12:.9f}, df 4 {t4:.9f}"},
    ]


CORRUPTIONS = [
    ("reorder: swap the first two records", lambda r: r.__setitem__(slice(0, 2), [r[1], r[0]])),
    ("reorder: move the side 7 block before side 5", lambda r: r.__setitem__(slice(None), r[26:] + r[:26])),
    ("score change: seed 105 treatment time steps plus 1",
     lambda r: next(x for x in r if x["run"] == "n5-s105-treatment").__setitem__(
         "time_steps", next(x for x in r if x["run"] == "n5-s105-treatment")["time_steps"] + 1)),
    ("score change: seed 108 control average parallel actuations times 1.01",
     lambda r: next(x for x in r if x["run"] == "n5-s108-control").__setitem__(
         "avg_parallel_actuations", next(x for x in r if x["run"] == "n5-s108-control")["avg_parallel_actuations"] * 1.01)),
    ("membership change: drop the seed 112 pair", lambda r: r.__setitem__(slice(24, 26), [])),
    ("membership change: relabel seed 112 as seed 113",
     lambda r: [x.update({"seed": 113, "run": x["run"].replace("s112", "s113")}) for x in r if x["seed"] == 112 and x["n"] == 5]),
    ("label flip: swap arm labels of the seed 100 pair",
     lambda r: [x.update({"arm": "treatment" if x["arm"] == "control" else "control",
                          "run": f"n5-s100-{'treatment' if x['arm'] == 'control' else 'control'}"})
                for x in r if x["seed"] == 100 and x["n"] == 5]),
]


def load():
    ctx = {}
    with open(RUNS) as f:
        ctx["records"] = json.load(f)["records"]
    for key, path in (("analysis", ANALYSIS), ("run_record", RUN_RECORD), ("runner_record", RUNNER_RECORD),
                      ("seal", SEAL), ("status", "LOCAL_STATUS.json")):
        with open(path) as f:
            ctx[key] = json.load(f)
    with open(PROGRESS) as f:
        ctx["progress"] = [json.loads(line) for line in f if line.strip()]
    with open("PROTOCOL.md") as f:
        ctx["protocol"] = f.read()
    ctx["receipts"] = {}
    rdir = "results/extension/receipts"
    for name in sorted(os.listdir(rdir)):
        with gzip.open(os.path.join(rdir, name), "rt") as f:
            ctx["receipts"][name[:-len(".json.gz")]] = json.load(f)
    return ctx


def main(argv):
    os.chdir(PKG)
    ctx = load()
    raw_matches = serialize(ctx["records"]) == open(RUNS, "rb").read()
    checks = setup_checks(ctx)
    checks.append({"name": "re-serialized records reproduce runs.json byte for byte (so corrupted copies are hashed the same way)",
                   "ok": raw_matches, "detail": ""})
    checks += record_checks(ctx["records"], ctx)
    checks += reported_count_checks(ctx)
    p5 = ctx["recomputed"]["primary_side"]
    exact = paired_interval(p5["paired_differences"], crit=t_crit)
    by5 = {(r["seed"], r["arm"]): r for r in ctx["records"] if r["n"] == 5}
    gain_exact = paired_interval([by5[(s, "treatment")]["avg_parallel_actuations"] - by5[(s, "control")]["avg_parallel_actuations"]
                                  for s in p5["complete_pairs"]], crit=t_crit)
    mech_exact = all(x >= 1 for x in p5["safe_depth_refusals"]) and gain_exact["lo"] > 0
    v_exact = verdict(len(p5["complete_pairs"]), p5["discordant_pairs"], exact["lo"], exact["hi"], exact["half_width"], mech_exact)
    checks.append({"name": "sensitivity: the exact t critical value instead of the 3-decimal table gives the same side 5 verdict",
                   "ok": v_exact == (p5["verdict_class"], p5["verdict_reason"]) and mech_exact == p5["mechanism_ok"],
                   "detail": f"exact t: interval {exact['lo']:.6f} to {exact['hi']:.6f}; table t 2.179: half-width {p5['primary']['half_width']:.6f}"})
    corruption_tests = []
    for name, corrupt in CORRUPTIONS:
        recs = copy.deepcopy(ctx["records"])
        corrupt(recs)
        sub = dict(ctx)
        sub.pop("recomputed", None)
        failed = [c["name"] for c in record_checks(recs, sub) if not c["ok"]]
        corruption_tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    data = bytearray(open(RUNS, "rb").read())
    data[data.index(b'"time_steps": 45') + 15] = ord("6")
    corruption_tests.append({"name": "file bytes: one digit changed in runs.json",
                             "rejected": sha256_bytes(bytes(data)) != ctx["run_record"]["runs_sha256"],
                             "failed_checks": ["runs.json sha256"]})
    p7 = ctx["recomputed"]["secondary_side"]
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corruption_tests)
    rec = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {p: sha256_file(p) for p in (RUNS, ANALYSIS, PROGRESS, RUN_RECORD, RUNNER_RECORD, SEAL,
                                                "LOCAL_STATUS.json", "PROTOCOL.md")},
        "receipts_checked": len(ctx["receipts"]),
        "passed": passed,
        "checks": checks,
        "corruption_tests": corruption_tests,
        "recomputed": {
            "primary_endpoint": p5["primary"]["mean"],
            "primary_endpoint_definition": "mean paired difference in time steps, side 5, control (depth 4) minus treatment (depth 0)",
            "primary_sd": p5["primary"]["sd"],
            "primary_ci95": [p5["primary"]["lo"], p5["primary"]["hi"]],
            "primary_half_width": p5["primary"]["half_width"],
            "primary_ci95_exact_t": [exact["lo"], exact["hi"]],
            "t_critical_df12_table": t_table(12),
            "t_critical_df12_exact": t_crit(12),
            "complete_pairs": f"{len(p5['complete_pairs'])} of 13",
            "discordant_pairs": f"{p5['discordant_pairs']} of {len(p5['complete_pairs'])}",
            "mechanism_ok": p5["mechanism_ok"],
            "parallel_gain_ci95": [p5["parallel_gain"]["lo"], p5["parallel_gain"]["hi"]],
            "verdict": p5["verdict_class"] + (f": {p5['verdict_reason']}" if p5["verdict_reason"] else ""),
            "secondary_side7": {"mean": p7["primary"]["mean"], "ci95": [p7["primary"]["lo"], p7["primary"]["hi"]],
                                "discordant_pairs": f"{p7['discordant_pairs']} of {len(p7['complete_pairs'])}",
                                "verdict": p7["verdict_class"] + (f": {p7['verdict_reason']}" if p7["verdict_reason"] else "")},
        },
        "not_checked": ["re-simulation (covered by results/rerun.json)", "wall seconds",
                        "average surface modules against the paper (rule unknown, see BASELINE_FIDELITY.md)"],
    }
    if "--dry" in argv:
        print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                          "corruptions": [(t["name"], t["rejected"], len(t["failed_checks"])) for t in corruption_tests],
                          "recomputed": rec["recomputed"]}, indent=1))
        return
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(json.dumps({"passed": passed, "checks": len(checks), "corruption_tests": len(corruption_tests)}))


if __name__ == "__main__":
    main(sys.argv[1:])
