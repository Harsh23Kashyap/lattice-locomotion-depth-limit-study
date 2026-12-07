"""Shared helpers for the runners: package paths, the toolkit import, and one receipted simulator call."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.normpath(os.path.join(PKG, "..", "..", "toolkit"))
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)

from prt import integrity  # noqa: E402

PYTHON = os.path.join("environment", ".venv", "bin", "python")


def sim_cmd(n, seed, depth, fixed=False, check_global=False, assert_connected=False):
    cmd = [PYTHON, "-B", "-m", "srloco.sim", "--n", str(n), "--seed", str(seed), "--depth", str(depth)]
    if fixed:
        cmd.append("--fixed-depth")
    if check_global:
        cmd.append("--check-global")
    if assert_connected:
        cmd.append("--assert-connected")
    return cmd


def run_one(cmd, receipt_path, timeout):
    """Run one simulator call with a gzip receipt; return its parsed record, or a failure record.

    Paths in the command and the receipt are relative to the package, so receipts hold no local home path.
    """
    os.chdir(PKG)
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": "src", "PYTHONHASHSEED": "0"}
    receipt = integrity.run_with_receipt(cmd, os.path.relpath(receipt_path, PKG), cwd=".", timeout=timeout,
                                         env=env, inputs=[os.path.join("src", "srloco", "sim.py")])
    if receipt["returncode"] != 0 or receipt["timed_out"]:
        return {"failed": True, "returncode": receipt["returncode"], "timed_out": receipt["timed_out"],
                "stderr_tail": receipt["stderr"][-2000:]}
    return json.loads(receipt["stdout"].strip().splitlines()[-1])
