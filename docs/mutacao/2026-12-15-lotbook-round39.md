# Lotbook mutation report — Round 39 — 2026-12-15

## Candidate and command

Command: `TMPDIR=/dev/shm make mutation` (exit 0).

The mutation campaign copied the current Gno realm and mutated the copied
`lotbook.gno`; it first ran the unmodified Gno suite. Exact mutation inputs:

| File | SHA-256 |
|---|---|
| `scripts/mutate_realm.py` | `bbb074406b96a8972ff5b54a1bfc68a69aa373278cf1ff935290418ab9a41d7f` |
| `realms/lotbook/lotbook.gno` | `320543eb1f5ad79d05640899de4e943933141931dfeb1e84bff85f1258d5613b` |
| `realms/lotbook/lotbook_test.gno` | `0fa4a79d37703039fe51f887b00132d4448f52235b71fbf9f1ca1a29a36967d4` |

## Result

```text
mutants 261 valid, 252 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.6%
```

The nine survivors are equivalent or unreachable under existing invariants:

- `lotbook.gno:279`, tie-break comparison `<` to `<=`: a bidder cannot reveal twice, so the caller cannot equal the existing bidder address.
- `lotbook.gno:359`, overflow guard `<=` to `<`: increment is validated positive, so the only equality case requires an invalid zero increment.
- `lotbook.gno:370`, `&&` to `||` and `>` to `>=`; `lotbook.gno:412`, `>` to `>=`; and `lotbook.gno:418`, `&&` to `||` and `>` to `>=`: the high-bid amount and bidder are always set and cleared together by guarded transitions; valid bids are at least the reserve.
- `lotbook.gno:496`, tab-column `-` to `+`: this helper only distinguishes whether indentation reaches four columns; any leading tab reaches that threshold either way.
- `lotbook.gno:577`, catalog loop `>` to `>=`: lot IDs begin at 1, and ID 0 is an unreachable nil slot skipped by the loop.

The campaign killed the mutants changing the sealed-salt byte bound and the
reserve-boundary comparison. The regression tests cover a 256-byte salt,
rejection of 257 bytes without consuming the reveal, and acceptance of a sealed
bid exactly at reserve.

This mutation score exceeds the N3 threshold of 80%. It does not clear REV-08,
remote CI, the compromised deployer-wallet incident, contest eligibility, or
deployment. The integrated N3 gate still reports one REV-08 failure and one
remote-CI warning; see `docs/STATUS.md`. No RPC request, wallet action,
transaction, publication, or submission occurred.
