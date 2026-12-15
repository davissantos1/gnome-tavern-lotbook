# Lotbook mutation report — Round 38 — 2026-12-14

## Candidate and command

Command: `TMPDIR=/dev/shm make mutation` (exit 0).

The mutation campaign copied the current Gno realm and mutated the copied
`lotbook.gno`; it first ran the unmodified Gno suite. Exact mutation inputs:

| File | SHA-256 |
|---|---|
| `scripts/mutate_realm.py` | `bbb074406b96a8972ff5b54a1bfc68a69aa373278cf1ff935290418ab9a41d7f` |
| `realms/lotbook/lotbook.gno` | `59203f292ac39b2d9d072006e098ee739f7c7136890f1655a8a2a420adabd465` |
| `realms/lotbook/lotbook_test.gno` | `ccb686c94b325c355fd12b161d6fcd94b5d87cafa0384e8ec99708d0b24bc003` |

## Result

```text
mutants 258 valid, 249 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.5%
```

The score is above the N3 threshold of 80%. The nine survivors match the
previously triaged equivalent or unreachable cases in
`docs/mutacao/2026-12-14-lotbook-round37.md`: tie-break comparator at line 275;
increment guard at 355; refund guards at 366; settlement guard at 408;
unsold-refund guards at 414; tab arithmetic at 492; and ID 0 enumeration at
573. The two logical alternatives at 366 and 414 account for the nine total
mutants. No new survivor class was observed.

This campaign only validates the realm mutation score. It does not clear
REV-08, remote CI, the compromised deployer-wallet incident, contest eligibility,
or deployment. It made no RPC request, wallet action, transaction, publication,
or submission. The full N3 `gate_check.py --full --run` has independent release
blockers; see current `docs/STATUS.md`.
