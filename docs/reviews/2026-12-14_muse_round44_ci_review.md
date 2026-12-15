# Muse Round 44 CI shipping review

Reviewer: Muse (cold adversarial review)
Constructor: Codex
Date: 2026-12-14
Candidate: CI shipping implementation based on `4c4b8a5` plus the uncommitted
N3 workflow changes; this was a contents-only review because Muse shell access
was disabled.

## Verdict

**FAIL.** Muse identified three confirmed defects:

1. `scripts/ship.sh` captured `SHA` and waited for CI on that SHA, but both
   pushes used mutable `HEAD`. If HEAD moved during the wait, a different commit
   could be pushed to the CI branch and then to main without that commit's CI.
2. The post-main check used only `--branch main`. `scripts/ci_status.py` could
   therefore evaluate the previous main commit's green runs before the candidate
   SHA's runs appeared.
3. `scripts/pre_push_ci.py` accepted a whitespace-only `CI_OVERRIDE` as a reason.

## Disposition

The candidate now pushes the captured SHA to both refs, binds the post-main
check to both SHA and branch, filters returned runs by exact `headSha`, and
strips the override reason before accepting it. Regression tests were added for
both SHA/branch filters, stale old main runs, both push refspecs, final SHA-bound
verification, and whitespace-only override. The new tests failed before the
implementation changes and passed afterwards.

Validation on 2026-12-14: 58 CI/gate unit tests passed; `make lint`, `make
security`, `pre-commit validate-config`, and `git diff --check` passed. Full N3
gate completed with all local checks green; remaining gate state is one failure
(open REV-08 and this review request awaiting a valid review record) and one
warning (no GitHub CI runs found). No push or deployment occurred.

## Limitations

Exact file hashes were not checked by Muse because shell access was disabled.
This is not a passing review. A new exact-candidate cold review is required.

## Round 45 follow-up and fixes

Muse Round 45 confirmed the Round 44 fixes, then found two further defects:
(1) the pre-main wait was not branch-bound to `ci/<sha>`, so an older green run
for the same commit from another branch could be accepted; (2) unknown or empty
completed conclusions were implicitly treated as green. The pre-push local guard
also allowed deletion of protected branches, and the prior ship test did not
assert absence of mutable HEAD refspecs.

The current candidate addresses these findings: the pre-main wait supplies both
SHA and `ci/<sha>`, `ci_status.py` requests and locally filters `headBranch`, and
only `success`, `skipped`, and `neutral` completed conclusions count as green.
Deletion of main/master is denied. Tests were added for branch filtering,
unknown/empty/null conclusions, protected-branch deletion, and absence of HEAD
pushes. **These changes still require an independent cold review and full N3
rerun.** Round 45 itself remains FAIL, with exact binding unverified by Muse;
the local fingerprint check was refreshed after these fixes.

Round 45 technical follow-up: Muse identified the unbound `ci/<sha>` wait and
unknown completed conclusions as defects. Both are fixed and covered by
regressions. Muse's next contents-only review returned **PASS**, with exact hash
binding unverified because shell was disabled. Local fingerprint verification
for all 14 listed files passed after updating the candidate. The final concerns
about real pre-commit environment handling and protected-ref deletion were
checked: pre-commit 4.6.2's installed `hook_impl.py` passes one update at a time
and exposes `PRE_COMMIT_REMOTE_BRANCH` and `PRE_COMMIT_TO_REF`; a real
`pre-commit run ci-must-be-green --hook-stage pre-push --all-files` invocation
passed in this checkout. Protected branch deletion is denied, including when a
CI_OVERRIDE reason is provided (unit regression). The installed repo hook is
not present, so no live push hook installation or remote push was tested.

construtor: Codex
revisor: Muse
