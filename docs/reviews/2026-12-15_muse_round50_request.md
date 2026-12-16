construtor: Codex
revisor: Muse
marco: round50-exact-sealed-payout-and-combined-n3-candidate
data: 2026-12-15
---
# Cold adversarial review request — Round 50 current N3 candidate

Review the exact executable candidate listed in
`docs/reviews/2026-12-15_muse_round50_fingerprint.txt`. Do not edit files or
tests. Do not access credentials, wallet files, GitHub, network services, or
external APIs. If shell or hash tooling is unavailable, say exact binding is
unverified.

Round 49 reviewed this same combined N3 candidate and found no confirmed code
defect. It noted that the exact-reserve sealed-bid test did not settle the lot
or assert payout/refund. The current test now reveals an exact-reserve bid,
settles the sealed lot, and asserts the seller receives the reserve and the
bidder receives the unspent deposit. The focused Gno v1.8.1 test passed.

Review the test's setup, clock transition, settlement path, and balance
assertions. Then recheck the related sealed-bid helper and reveal state ordering,
the `>=` reserve comparison, and whether these assertions genuinely prove
exact-reserve behavior without relying on unrelated state.

Also recheck the combined CI/deployment candidate for any previously noted
defect or bypass: exact-SHA/branch `make ship` sequence; mutation timeout
fail-closed behavior; deployment simulation, arithmetic, parser and receipt
checks; and regression tests. The full N3 gate previously passed tests, lint,
security and mutation but still failed only on open REV-08 and warned that
remote CI has no runs. Do not infer remote CI, branch protection, eligibility,
credential rotation, deployment or submission.

Return PASS or FAIL, confirmed defects with file:line evidence and failure
paths, and nonblocking notes separately. Do not edit files or run code.
