construtor: Codex
revisor: Muse
marco: round48-sealed-salt-and-reserve-boundaries
data: 2026-12-15
---
# Muse Round 48 review — sealed-bid bounds

Date: 2026-12-15

## Scope and candidate binding

Muse reviewed `realms/lotbook/lotbook.gno` and
`realms/lotbook/lotbook_test.gno` read-only using the request in
`2026-12-15_muse_round48_request.md`.

Immediately before the review, `sha256sum -c
docs/reviews/2026-12-15_muse_round48_fingerprint.txt` passed for both files.
The recorded hashes were:

- `lotbook.gno`: `4ef644ae5133c15af15ae6071fb1689ec0267de6642743bf0665938c221bcb3e`
- `lotbook_test.gno`: `3f1dc638d66e9017aca1fb97a079ee41b9dcde7439745a51332e8defed80089e`

Muse ran with shell and writes disabled. It explicitly could not independently
verify the fingerprint and did not run tests; local hash verification supplies
the binding evidence. No source files changed between that verification and the
review response.

## Verdict

**PASS — no confirmed defects in the reviewed change, with scope limits.**

Muse confirmed that the 256-byte cap is applied before SHA-256 and before reveal
state mutation, found no alternate salt-hashing path, and found the shared helper
safe after duplicate-guard removal. The multibyte tests distinguish byte count
from rune count. The exact-reserve comparison matches English settlement's
`>=` rule and sealed-bid constraints.

Nonblocking notes from Muse:

1. Amount validation runs before salt validation, so a request invalid in both
   ways reports the amount error first; both cases reject without state change.
2. The exact-reserve regression asserts leader selection, not the later payout.
   Muse found payout follows the normal winner path.
3. This review does not establish N3 release readiness, remote CI, eligibility,
   deployment, or submission.

Review execution: `muse exec --yolo --disable-shell --disable-write
--no-session-log --disable-web-tools --trust-workspace --workspace .
--prompt-file docs/reviews/2026-12-15_muse_round48_request.md`.
