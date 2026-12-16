# Lotbook mutation report — Round 40 — 2026-12-15

## Candidate and command

Command: `TMPDIR=/dev/shm make mutation` (exit 0). The campaign ran after the
full N3 gate and uses the current working-tree realm inputs below.

| File | SHA-256 |
|---|---|
| `scripts/mutate_realm.py` | `bbb074406b96a8972ff5b54a1bfc68a69aa373278cf1ff935290418ab9a41d7f` |
| `realms/lotbook/lotbook.gno` | `4ef644ae5133c15af15ae6071fb1689ec0267de6642743bf0665938c221bcb3e` |
| `realms/lotbook/lotbook_test.gno` | `a15271870be758bb4dc7fa312d014029a43f091e9a76a8e0bef72cf87098ce4b` |

## Result

```text
mutants 261 valid, 252 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.6%
```

Survivors:

- `lotbook.gno:279`, `<` to `<=`: a bidder cannot reveal twice, so the caller cannot equal the existing bidder address.
- `lotbook.gno:359`, `<=` to `<`: positive increment validation makes the equality case require an invalid zero increment.
- `lotbook.gno:370`, `&&` to `||` and `>` to `>=`; `lotbook.gno:412`, `>` to `>=`; and `lotbook.gno:418`, `&&` to `||` and `>` to `>=`: guarded transitions keep high-bid amount and bidder set/cleared together; valid bids are at least reserve.
- `lotbook.gno:496`, `-` to `+`: the helper only distinguishes whether indentation reaches four columns; any leading tab reaches that threshold either way.
- `lotbook.gno:577`, `>` to `>=`: lot IDs start at 1 and the ID 0 nil slot is unreachable and skipped.

The campaign killed mutations to the sealed-salt byte bound and reserve-boundary
comparison. The regression suite covers a 256-byte salt, rejection of 257 bytes
without consuming reveal, and acceptance of a sealed bid exactly at reserve.
Score exceeds the N3 80% target. This does not clear REV-08, remote CI, owner
credential rotation, contest eligibility, or deployment. No RPC request,
wallet action, transaction, publication, or submission occurred.
