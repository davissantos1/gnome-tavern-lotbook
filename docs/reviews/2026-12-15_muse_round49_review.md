construtor: Codex
revisor: Muse
marco: round49-combined-n3-release-candidate
data: 2026-12-15
---
# Muse Round 49 review — combined N3 candidate

## Scope and candidate binding

Muse read the 15 files listed in
`2026-12-15_muse_round49_fingerprint.txt`, including the CI workflow, shipping
scripts, deployment scripts and parser, their relevant tests, and the Lotbook
realm and tests. It ran with shell and writes disabled and therefore explicitly
could not verify hashes itself. Local `sha256sum -c` passed for every listed
file immediately before the review; no listed source changed during the review.
The review request is `2026-12-15_muse_round49_request.md`.

## Verdict

**PASS — no confirmed defects in the reviewed code, with scope limits.**

Muse found the intended `make ship` path waits for green CI for the exact SHA on
the exact `ci/<sha-prefix>` branch before pushing `main`. The N3 mutation timeout
is limited to the mutation target, with exit 124 treated as failure and other
gate targets retaining 900 seconds. Muse also found the Onyx/mainnet simulations,
pre-broadcast rechecks, transaction receipts, package parser, sealed-bid salt
bound, reveal state ordering, and exact-reserve threshold fail closed in the
reviewed code.

Nonblocking notes:

1. The documented `CI_OVERRIDE` can allow a direct red-CI push when CI itself is
   broken and a nonblank reason is supplied. Work's CI protocol allows that
   exception only with the reason recorded in `docs/STATUS.md`; it was not used.
2. Direct pushes may bypass a missing/uninstalled local hook. The required
   server-side branch-protection configuration could not be verified: GitHub
   CLI authentication is unavailable and the connected GitHub API returned 404
   for this repository. No remote CI run was found.
3. The sealed exact-reserve test verifies leader selection but not settlement
   payout; the existing sealed settlement test covers payout at a higher bid,
   and the English auction has a direct exact-reserve payout test.

This review does not establish branch protection, remote CI, GNOT/GPAS
eligibility, credential rotation, deployment, or submission. The full local N3
gate on this code candidate passed tests, lint, security, and mutation but still
fails on open REV-08 and warns that remote CI has no runs.
