construtor: Codex
revisor: Muse
marco: round54-full-gate-main-push-exact-ci-proof
data: 2026-12-15
---
# Cold adversarial review request — Round 54

Review the exact source candidate in
`docs/reviews/2026-12-15_muse_round54_fingerprint.txt`. Read-only: do not edit,
execute code, use credentials/wallets, contact GitHub, or access network/API
services. If shell/hash tools are unavailable, explicitly say exact binding is
unverified.

Round 53 passed but noted that skipping the entire full gate on a `main` push
also skipped the review/evidence checks. Round 54 removes that skip: the full
`gate_check.py --full --run` step runs on every workflow event. In a GitHub
`push` to `refs/heads/main` only, `check_remote_ci` obtains the checkout's exact
HEAD SHA and asks `ci_status.py` for that SHA on `ci/<first-12-hex>`, where the
same candidate must already have a completed green run from `make ship`. Other
contexts query latest `main`. This means a direct main push without the green
exact-SHA temporary-branch run fails the remote-CI subcheck; it is not skipped.

The workflow scopes `actions: read` and `contents: read` to its one job, exposes
the built-in `github.token` only as `GH_TOKEN` in the quality-gate step, and
uses `persist-credentials: false` on checkout. `make ci` still runs on every
event, and full gate `--run` repeats the N3 tests/lint/security/mutation. Tests
were written first: they failed on the previous self-query, dual-env bypass,
missing exact branch selection and token persistence. The current focused CI
test set passed 180 tests (`tests.test_ci_status`, `test_pre_push_ci`,
`test_ci_ship_config`, `test_gate_check_coverage`, `test_shell_scripts`). A fresh
full N3 run is pending and still must run.

Adversarially inspect:

1. Any path where a local invocation/environment spoof can pass without a green
   remote result for `main`, or, on a main push, the exact SHA on its exact
   `ci/<sha>` branch. Check SHA length, branch-prefix consistency, events and
   failed `git rev-parse` behavior.
2. `ci_status.py` argument/filter semantics for that exact pair and whether a
   completed result can be selected from another branch or SHA.
3. The workflow always runs the full gate, has correct GitHub expression/env
   semantics, and scopes the token safely. Check direct-main behavior and the
   remaining need for server branch protection.
4. Verify the same-SHA `make ship` ordering, all local N3 gates and mutation
   timeout coverage, plus surrounding deploy scripts/status parser.

Return PASS or FAIL with concrete file/line defects, and separate nonblocking
notes. Do not infer actual remote CI, branch protection, credential rotation,
eligibility/funding, deployment, publication or submission. Do not run commands.
