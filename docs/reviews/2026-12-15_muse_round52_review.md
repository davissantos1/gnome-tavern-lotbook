construtor: Codex
revisor: Muse
marco: round52-ci-workflow-self-check-fix
data: 2026-12-15
veredito: FAIL
binding_exato: nao-verificado
---
# Muse Round 52 — review record

Muse returned **FAIL**. The exact fingerprint was not verified by Muse because
shell/hash tools were unavailable; Codex verified the listed hashes locally
before review.

## Blocking finding

The proposed `CI_QUALITY_GATE=true` plus `GITHUB_ACTIONS=true` self-check skip
trusts plain environment variables. Any local shell can set both, causing
`make gate` to exit successfully with remote CI red or unavailable. The test
suite explicitly expected `SKIP` for that pair, locking in the bypass. Muse
confirmed the workflow still ran local N3 checks, and found no defect in the
exact-SHA/branch ship logic, mutation timeout, deploy scripts, or status parser.

## Nonblocking notes

- A subproject root can omit the remote check by design.
- No test proved a remote `SKIP` could not mask other local failures.
- The workflow repeated test and mutation suites.

## Disposition

The environment-marker bypass was removed. The workflow now runs the full gate
on CI branches and pull requests, while skipping that step only on a push event
to `main` (where the same workflow run is still pending). The Actions token is
granted read-only Actions permission so `ci_status.py` can read the existing
main baseline. Regression tests were written first and failed against the
previous candidate. Round 53 must review the refreshed exact fingerprint.
