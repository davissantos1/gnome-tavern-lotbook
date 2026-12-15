#!/usr/bin/env python3
"""Read GitHub Actions results and turn them into a verdict (docs/protocolo/10).

  ci_status.py --sha <sha>            verdict for one commit (default: HEAD)
  ci_status.py --branch main          verdict for the latest commit on a branch
  ci_status.py --wait --timeout 900   poll until the runs finish

Exit codes: 0 green, 1 red, 2 pending, 3 no runs, 4 gh unavailable. Stdlib only; needs `gh`.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from dataclasses import dataclass

GREEN = {"success", "skipped", "neutral"}
NO_RUNS_GRACE = 180  # seconds


@dataclass
class Verdict:
    state: str  # green | red | pending | none
    failed: list[str]


def evaluate(runs: list[dict]) -> Verdict:
    latest: dict[str, dict] = {}
    for r in runs:  # keep only the newest run of each workflow (re-runs replace old results)
        name = r.get("workflowName") or r.get("name") or "?"
        if name not in latest or r.get("databaseId", 0) > latest[name].get("databaseId", 0):
            latest[name] = r
    if not latest:
        return Verdict("none", [])
    failed = [n for n, r in latest.items()
              if r.get("status") == "completed" and r.get("conclusion") not in GREEN]
    if failed:
        return Verdict("red", sorted(failed))
    if any(r.get("status") != "completed" for r in latest.values()):
        return Verdict("pending", [])
    return Verdict("green", [])


def exit_code(v: Verdict) -> int:
    return {"green": 0, "red": 1, "pending": 2, "none": 3}[v.state]


def wait_for(fetch, timeout: float, interval: float, sleep=time.sleep, clock=time.monotonic) -> Verdict:
    start = clock()
    while True:
        v = evaluate(fetch())
        elapsed = clock() - start
        # GitHub takes a while to register the runs of a fresh push.
        waiting = v.state == "pending" or (v.state == "none" and elapsed < NO_RUNS_GRACE)
        if not waiting or elapsed >= timeout:
            return v
        sleep(interval)


def _gh(*args: str) -> str:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout


def runs_for(sha: str | None, branch: str | None) -> list[dict]:
    cmd = ["run", "list", "--limit", "30", "--json", "workflowName,status,conclusion,databaseId,headSha,headBranch,url"]
    if sha:
        cmd += ["--commit", sha]
    if branch:
        cmd += ["--branch", branch]
    runs = json.loads(_gh(*cmd))
    if sha:
        runs = [r for r in runs if r.get("headSha") == sha]
    if branch and runs:
        runs = [r for r in runs if r.get("headBranch") == branch]
    if branch and not sha and runs:  # latest commit of the branch only
        head = runs[0]["headSha"]
        runs = [r for r in runs if r["headSha"] == head]
    return runs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sha")
    ap.add_argument("--branch")
    ap.add_argument("--wait", action="store_true")
    ap.add_argument("--timeout", type=float, default=900)
    ap.add_argument("--interval", type=float, default=15)
    a = ap.parse_args(argv)
    sha = a.sha
    if not sha and not a.branch:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    try:
        fetch = lambda: runs_for(sha, a.branch)
        v = wait_for(fetch, a.timeout, a.interval) if a.wait else evaluate(fetch())
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(f"ci_status: cannot read GitHub (gh missing or not authenticated): {e}", file=sys.stderr)
        return 4
    label = {"green": "CI green", "red": "CI RED: " + ", ".join(v.failed), "pending": "CI still running",
             "none": "no CI runs found"}[v.state]
    print(f"ci_status: {label}")
    return exit_code(v)


if __name__ == "__main__":
    sys.exit(main())
