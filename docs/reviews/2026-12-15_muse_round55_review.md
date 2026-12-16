construtor: Codex
revisor: Muse
marco: round55-ci-token-isolation
data: 2026-12-15
veredito: PASS
binding_exato: nao-verificado
---
# Muse Round 55 — review record

Muse returned **PASS**. The reviewer could not recompute the fingerprint because
shell/hash tools were unavailable; Codex verified all listed hashes locally
before the review.

Muse confirmed that `gate_check.sh` (the shared Python `sh` helper) strips
`GH_TOKEN` and `GITHUB_TOKEN` on its default subprocess path. Only
`check_remote_ci` passes an explicit environment copy to `ci_status.py`, which
invokes `gh`; no test, lint, security, mutation, git, or gitleaks subprocess
receives the token. The full gate, exact-SHA main-push behavior, workflow token
scope, shipping sequence, mutation timeout and deploy scripts/status parser
retain the Round 54 properties.

Nonblocking notes: the explicit environment reaches `ci_status.py`'s local
`git rev-parse` fallback (not used by the gate's branch-qualified call), and
tests do not explicitly assert that `GITHUB_TOKEN` is preserved for the remote
query. Server branch protection remains unverified.
