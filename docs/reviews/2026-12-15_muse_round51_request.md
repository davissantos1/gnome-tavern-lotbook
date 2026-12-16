construtor: Codex
revisor: Muse
marco: round51-fail-closed-remote-ci-gate
data: 2026-12-15
---
# Cold adversarial review request — Round 51 fail-closed remote CI gate

Review the exact candidate listed in
`docs/reviews/2026-12-15_muse_round51_fingerprint.txt`. Do not edit files or
tests. Do not access credentials, wallets, GitHub, network services, or external
APIs. If shell/hash tooling is unavailable, say exact binding is unverified.

Round 49/50 reviewed the broader CI, deployment and contract candidate and
found no confirmed defects. Their review exposed a gate-policy gap: `check_remote_ci`
warned on pending/no-run/unreadable GitHub states and passed outright when
`GITHUB_ACTIONS=true`, despite Work's Green CI or nothing rule. Regression tests
were changed first and failed against the prior behavior. The current code
returns FAIL for every nonzero `ci_status` result and for a missing status
script; it no longer skips based on `GITHUB_ACTIONS`. Focused gate coverage now
passes 35 tests.

Adversarially verify:

1. The remote CI gate cannot report PASS without an actual green result and
   cannot be bypassed with pending/no runs, missing `gh`, missing script, or
   environment variables.
2. This stricter check does not make the configured CI workflow self-fail while
   it is still running; inspect the workflow/Makefile call graph.
3. Tests prove pass/fail for exit codes 0–4 and environment bypass, without
   weakening any existing failure gate.
4. Recheck the surrounding exact-SHA branch shipping logic and mutation timeout
   mapping for interactions or regressions.

Return PASS or FAIL, concrete file:line defects and failure paths, and
nonblocking notes separately. Do not infer remote CI, branch protection,
eligibility/funding, credential rotation, deployment, or submission. Do not run
code.
