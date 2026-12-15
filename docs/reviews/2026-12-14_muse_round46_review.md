# Muse Round 46 cold review — CI shipping gate

construtor: OpenCode (operador, candidate assembly and local verification)
revisor: Muse (cold adversarial review, shell/write/web disabled)

- Date: 2026-12-14
- Candidate: git commit `121f6dd4ec4bfa9d7fd10eeadeebe17a527c971e` (base of the
  reviewed diff is `4c4b8a5`).
- Fingerprint: `2026-12-14_muse_round46_fingerprint.txt`, 14 files.
- Verdict: **PASS** for the CI shipping gate scope. Confirmed defects: none.
- Exact hash binding: unverified by Muse (no shell). The operator ran
  `sha256sum -c docs/reviews/2026-12-14_muse_round46_fingerprint.txt` at the
  same commit (exit 0) before and after the review.
- Muse did not edit files, run commands, access network, credentials, wallet,
  GitHub, or external services; no push, deploy, broadcast, publication or
  submission occurred.

## Confirmed behavior verified in source

- Both pushes use the captured immutable `$SHA:refs/heads/...`, never `HEAD:`
  (`scripts/ship.sh:13`, `:22`; regression in `tests/test_ci_ship_config.py:37`).
- Pre-main wait uses `--sha "$SHA" --branch "$BR"`; post-main check uses
  `--sha "$SHA" --branch "$BASE"`; `headBranch` is filtered in
  `scripts/ci_status.py:75`.
- Green set is exactly `{success, skipped, neutral}` (`scripts/ci_status.py:19`);
  empty, null, or unknown completed conclusions are red (`:37-38`); newest run
  per workflow wins (`:30-34`).
- Order is clean-tree -> local `make ci` + gate -> push `ci/<sha>` -> wait ->
  push main; any non-green result blocks; post-main failure exits nonzero.
- `CI_OVERRIDE` requires non-blank text (`scripts/pre_push_ci.py:33`);
  protected-branch deletion is denied even with override (`:28-29`); `gh`
  failure blocks (`:36-38`).
- Workflows trigger on `main` and `ci/**`; CI runs `make ci` (lint, test,
  security, mutation).

## Nonblocking questions (recorded, not defects)

1. No required-workflow set: `evaluate` is green when every *observed* run is
   green, even if the `CI` workflow produced no run for that SHA. Needs a
   deliberately CI-breaking commit to exploit; hardening only.
2. `pre_push_ci.main()` returns 0 when `PRE_COMMIT_REMOTE_BRANCH`/
   `PRE_COMMIT_TO_REF` are absent and judges one ref; confirm live push
   populates both.
3. GitHub branch protection / required checks remain a human gate.
4. `scripts/ci_status.py:78` indexes `runs[0]["headSha"]` directly; malformed
   `gh` rows raise outside the documented 0-4 exit contract. Fails closed under
   `ship.sh`; cosmetic.

## Limits

This PASS covers the CI shipping gate only. It does not close REV-08, does not
replace the full N3 run, remote green CI, owner wallet/eligibility actions or
deployment, and does not assert any contest result.
