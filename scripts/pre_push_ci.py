#!/usr/bin/env python3
"""pre-push hook: deny pushing to main/master unless CI is green for the pushed commit.

Flow: `make ship` pushes the commit to a ci/<sha> branch, waits for GitHub Actions and,
only if green, pushes it to main. A direct push of an unverified commit is refused here
(and by branch protection on GitHub). Emergency override: CI_OVERRIDE="reason" (logged).
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PROTECTED = ("refs/heads/main", "refs/heads/master")
ZERO = "0" * 40
GUIDE = "Use `make ship` (push to ci/<sha>, wait for green, then main). See docs/protocolo/10_CI_Verde_Ou_Nada.md"


def _status(sha: str, branch: str) -> int:
    here = Path(__file__).with_name("ci_status.py")
    return subprocess.run([sys.executable, str(here), "--sha", sha, "--branch", branch], check=False).returncode


def decide(remote_ref: str, local_sha: str, status=_status, override: str | None = None) -> tuple[int, str]:
    if remote_ref not in PROTECTED:
        return 0, ""
    if local_sha == ZERO:
        return 1, f"pre-push: deletion of protected branch {remote_ref.rsplit('/', 1)[-1]} DENIED"
    ci_branch = f"ci/{local_sha[:12]}"
    code = status(local_sha, ci_branch)
    if code == 0:
        return 0, ""
    reason_text = (override or "").strip()
    if reason_text:
        return 0, f"pre-push: OVERRIDE accepted ({reason_text}); CI was not green (code {code})"
    reason = {1: "CI is RED", 2: "CI is still running", 3: f"no CI result for {ci_branch}",
              4: "cannot read GitHub (gh)"}.get(code, f"CI status {code}")
    return 1, f"pre-push: push to {remote_ref.rsplit('/', 1)[-1]} DENIED: {reason}. {GUIDE}"


def main() -> int:
    ref = os.environ.get("PRE_COMMIT_REMOTE_BRANCH", "")
    sha = os.environ.get("PRE_COMMIT_TO_REF", "")
    if not ref or not sha:
        return 0  # not invoked by pre-commit pre-push; nothing to judge
    code, msg = decide(ref, sha, status=_status, override=os.environ.get("CI_OVERRIDE"))
    if msg:
        print(msg, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
