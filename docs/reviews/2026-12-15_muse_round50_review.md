construtor: Codex
revisor: Muse
marco: round50-exact-sealed-payout-and-combined-n3-candidate
data: 2026-12-15
---
# Muse Round 50 review — exact-reserve sealed settlement

## Scope and candidate binding

Muse reviewed the 15 executable and test files listed in
`2026-12-15_muse_round50_fingerprint.txt`. Muse had shell and hash tools
disabled and stated it could not independently verify the fingerprint. Local
`sha256sum -c` passed for every listed file immediately before and after the
review; no listed source changed during the review. Muse did not run code.

## Verdict

**PASS — no confirmed defect in the reviewed scope.**

The reviewer confirmed the exact-reserve test uses a reserve of 10 and a deposit
of 20, reveals a bid of 10, then settles the lot. The seller's payout of 10 and
the bidder's pending refund of 10 jointly exercise the exact-reserve winner path.
The focused local test had already passed under the pinned Gno v1.8.1 toolchain.
Muse also rechecked the salt helper ordering, byte-count tests, exact
`>=` threshold, CI shipping sequence, mutation timeout behavior, and deploy
parsing/receipt checks.

Nonblocking notes:

1. `ship.sh` can fail in its post-main verification after main has moved; this
   reports a remote issue but cannot undo the push. Its pre-push checks still
   gate the main update.
2. Concurrent movement of `main` depends on server-side branch protection;
   GitHub rules could not be verified because the connected API returned 404
   and the GitHub CLI is unauthenticated.
3. A full fresh code candidate review does not establish remote CI, branch
   protection, eligibility/funding, credential rotation, deployment, or
   submission.

Review request: `2026-12-15_muse_round50_request.md`.
