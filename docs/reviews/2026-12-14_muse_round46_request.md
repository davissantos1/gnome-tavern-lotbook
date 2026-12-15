# Cold adversarial review request — Round 46 CI shipping gate

construtor: OpenCode (operador)
revisor: Muse

You are a cold, read-only adversarial reviewer. Review the exact current CI
shipping implementation. You have shell, write, and web tools disabled by
invocation flags: do not edit, run commands, access the network, credentials,
wallet files, GitHub, or external services, and do not push, install hooks,
deploy, broadcast, publish, or submit anything.

Exact candidate: git commit `121f6dd4ec4bfa9d7fd10eeadeebe17a527c971e`
(previous reviewed base `4c4b8a5`). The 14 candidate file hashes are in
`docs/reviews/2026-12-14_muse_round46_fingerprint.txt`. Because you cannot run
shell commands, state that exact hash binding is unverified by you; the operator
verified all 14 entries locally with `sha256sum -c` (exit 0) before this request.

## Why this review exists

Round 44 FAIL findings (mutable HEAD push refspecs; post-main check not bound to
the exact commit; whitespace-only `CI_OVERRIDE`) were fixed, then Round 45 found
two more defects: (1) the pre-main CI wait was not branch-bound, so an older
green run for the same SHA from another branch could satisfy it; (2) unknown or
empty completed conclusions were treated as green. The candidate now requires
`--sha` plus the `ci/<sha>` branch for both ship stages, filters by
`headBranch`, accepts only `success`, `skipped`, and `neutral` as green, and
denies deletion of protected branches. Regression tests were added.

## Applicable requirements

Work's `docs/protocolo/10_CI_Verde_Ou_Nada.md`: main is updated only after CI
is green for the exact commit; a `ci/<sha>` branch runs CI; red, pending,
missing results, or unavailable `gh` block the main push. The pre-push guard
denies direct main/master pushes without green CI, including branch deletion.
CI must run the same local lint/test/security/mutation checks. Only `success`,
`skipped`, and `neutral` completed conclusions count as green, and only the
newest run per workflow counts. `CI_OVERRIDE` must include a reason.

## Review scope

`Makefile`, `.pre-commit-config.yaml`, both GitHub workflows,
`scripts/gate_check.py`, `scripts/ci_status.py`, `scripts/pre_push_ci.py`,
`scripts/ship.sh`, and the four listed regression test files.

Focus on: status evaluation and exit codes; branch and head-SHA selection;
pre-push environment handling; clean-tree and CI-before-main ordering; behavior
after the main update; workflow branch triggers; mutation coverage; tests
proving each safeguard; and whether any path could still update main with an
unverified or different commit.

Return **PASS** or **FAIL**, each confirmed defect with file:line and a concrete
failure path plus the smallest regression test that would prove it, and clearly
separate nonblocking questions from confirmed findings. Do not infer that CI or
a push has actually run from local tests.
