construtor: Codex
revisor: Muse
marco: round55-ci-token-isolation
data: 2026-12-15
---
# Cold adversarial review request — Round 55

Review the exact source candidate in
`docs/reviews/2026-12-15_muse_round55_fingerprint.txt`. Read-only: no edits,
command execution, credentials, wallets, GitHub, or external network/API.
State if exact hashes cannot be checked.

Muse Round 54 passed the same-SHA branch proof and full-gate-on-every-event
design, but noted that the `GH_TOKEN` set for the quality-gate step was
inherited by every test/lint/security/mutation subprocess spawned by
`gate_check.py --run`. This candidate extends `gate_check.sh` with optional
explicit child environments. By default it removes `GH_TOKEN` and
`GITHUB_TOKEN` before any subprocess. `check_remote_ci` supplies a copy of the
environment explicitly only to `ci_status.py`, which invokes `gh`. Regression
tests were added first: one proves both token variables are stripped for normal
children; the other proves the CI-status query still receives GH_TOKEN. The
tests failed before the code change and now pass.

The previous Round 54 properties remain in scope: full gate runs every workflow
event; a main push checks exact current HEAD on `ci/<12-char SHA>`; other events
query `main`; no environment-only bypass; exact shipping waits; mutation timeout
and fail-closed deploy parser/scripts. Focus on whether the token isolation
actually holds for all subprocess paths in `gate_check.py`, whether the token
is needed only by the GitHub CLI query, and whether `ci_status.py` or shell
invocation could leak it elsewhere.

The focused suites
`python3 -m unittest tests.test_gate_check_coverage tests.test_ci_ship_config`
passed 49 tests. A fresh full N3 gate has not completed yet. Do not infer remote
CI, server branch protection, wallet rotation, eligibility, deployment, or
submission. Return PASS or FAIL with file/line findings and separate
nonblocking notes. Do not run code.
