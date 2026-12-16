# Lotbook mutation report — Round 41 — 2026-12-15

## Candidate and command

Command: `TMPDIR=/dev/shm make mutation` (exit 0). Mutation inputs:

| File | SHA-256 |
|---|---|
| `scripts/mutate_realm.py` | `bbb074406b96a8972ff5b54a1bfc68a69aa373278cf1ff935290418ab9a41d7f` |
| `realms/lotbook/lotbook.gno` | `e69f0d0a58d9da1ef69deaa3c23b0e9e2e1d724e56f7625e169886ad4f87f94c` |
| `realms/lotbook/lotbook_test.gno` | `a15271870be758bb4dc7fa312d014029a43f091e9a76a8e0bef72cf87098ce4b` |
| `realms/lotbook/lotbook_limits_test.gno` | `6b0766ab839e799085fdebbfae8da9eeddc5a2eb2eebd1240b20da5a0e67279e` |

## Result

```text
mutants 263 valid, 254 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.6%
```

The nine survivors are:

- `lotbook.gno:280`, `<` to `<=`: a bidder cannot reveal twice, so the caller cannot equal the existing bidder address.
- `lotbook.gno:360`, `<=` to `<`: positive increment validation makes the equality case require an invalid zero increment.
- `lotbook.gno:371`, `&&` to `||` and `>` to `>=`; `lotbook.gno:413`, `>` to `>=`; and `lotbook.gno:419`, `&&` to `||` and `>` to `>=`: guarded transitions keep high-bid amount and bidder set/cleared together; valid bids are at least reserve.
- `lotbook.gno:497`, `-` to `+`: this helper only uses whether indentation reaches four columns; the tested leading-tab cases remain on the same side of that threshold under the mutant.
- `lotbook.gno:581`, `>` to `>=`: lot IDs start at 1 and the ID 0 nil slot is unreachable and skipped.

The campaign killed the `Render` path-length guard boundary mutation (`>` to
`>=`); `TestRenderRejectsOversizedPaths` covers both 33-byte rejection and the
inclusive 32-byte boundary. Score exceeds the N3 80% target. No RPC, wallet,
transaction, publication, or submission occurred.
