construtor: Codex
revisor: Muse
marco: round48-sealed-salt-and-reserve-boundaries
data: 2026-12-15
---
# Cold adversarial review request — Round 48 sealed-bid input and boundary tests

Review the exact source candidate in
`docs/reviews/2026-12-15_muse_round48_fingerprint.txt`. Do not edit files or
tests. Do not access credentials, wallets, GitHub, network services, or external
APIs. If shell or hash tooling is unavailable, say exact binding is unverified.

The change caps a sealed-bid commitment salt at 256 bytes in
`SealedBidCommitment`. An earlier audit found `RevealSealedBid` accepted an
unbounded user-controlled salt and passed it into SHA-256; the transaction
caller could waste gas with an oversized value. `RevealSealedBid` delegates to
the bounded helper before hashing or mutating state. A regression covers the
256-byte accepted boundary, 257-byte rejection, and preservation of a valid
commitment after the rejection. Another regression covers a sealed bid exactly
equal to reserve.

Adversarially review the changed helper/call path, byte-count semantics in Gno,
reveal state ordering, commitment compatibility, boundary tests, and possible
ways to bypass the bound through other entry points. Check the exact-reserve
test against settlement rules and existing invariants. Also inspect whether
the duplicate guard removal is safe because the shared commitment helper
rejects oversized salt. Return PASS or FAIL, confirmed defects with file:line
and failure path, nonblocking notes separately. Do not infer a N3 release PASS,
remote CI, eligibility, deployment, or submission from local test evidence.
