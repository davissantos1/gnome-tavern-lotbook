## Cold adversarial review request — Round 45 CI shipping gate

Review the exact current CI shipping implementation as a new, read-only
reviewer. Verify the listed candidate file hashes in
`docs/reviews/2026-12-14_muse_round45_ci_fingerprint.txt` if shell access is
available. If not, state that exact binding is unverified and review the file
contents you received. Do not edit files or tests. Do not access credentials,
wallet files, GitHub, any network service, or external APIs; do not push or
install hooks.

Applicable requirements: Work's `docs/protocolo/10_CI_Verde_Ou_Nada.md` says
that main is updated only after CI is green for the exact commit; a `ci/<sha>`
branch must run CI, and red, pending, missing results, or unavailable `gh` must
block the main push. The pre-push guard must deny direct main/master pushes
without green CI. CI must run the same local lint/test/security/mutation checks.
Skipped and neutral workflow conclusions count as green. Only the newest run
per workflow counts. The explicit `CI_OVERRIDE` must include a reason.

Review scope: `Makefile`, `.pre-commit-config.yaml`, both GitHub workflows,
`scripts/gate_check.py`, `scripts/ci_status.py`, `scripts/pre_push_ci.py`,
`scripts/ship.sh`, and the listed regression tests. Focus on: status evaluation
and exit codes; branch/head SHA selection; pre-push environment handling;
clean-tree and CI-before-main ordering; behavior after the main update; workflow
branch triggers; mutation coverage; tests proving the safeguards; and whether
the shipping path could update main with an unverified commit.

Return PASS or FAIL, confirmed defects with file:line, concrete failure path,
and the smallest regression test that would prove each defect. Separate
nonblocking questions from confirmed findings. Do not infer that CI or a push
has actually run from local tests.

The previous cold review found three defects: pushes referenced mutable HEAD
instead of the captured SHA; the post-main check was not bound to that SHA; and
whitespace-only CI_OVERRIDE values were accepted. The candidate claims these
are fixed with regression tests. Confirm the tests actually cover the failure
paths, and look for remaining ways an unverified commit could reach main.

construtor: Codex
revisor: Muse
