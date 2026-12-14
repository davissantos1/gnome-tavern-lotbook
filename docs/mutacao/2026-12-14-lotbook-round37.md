# Lotbook mutation report — Round 37 — 2026-12-14

## Why this rerun was required

The Round 17 campaign (2026-12-13) was recorded against a snapshot whose
`realms/lotbook/lotbook.gno` hashed `8b96f9b81f5b49d397bbb19073afb9560938724a3abccf6fa20c700106d5022f`.
The current committed realm hashes
`fb1787f1d83bb3fbcfec6d68a18fe60026391b7c09db42ffdf30206c9bc18dad` (last changed by
commit `897652b`), already before the Round 36 deploy-script change. An executable-input
fingerprint comparison of the current tree against
`docs/reviews/2026-12-13_qpkgmeta_history_fingerprint.txt` shows the realm sources and
Gno tests among the changed inputs, so the earlier 247/256 result did not describe this
realm content. This campaign was run against the current content to replace that gap.

## Exact executable candidate

The campaign ran against the current worktree's 36 executable inputs (one more than the
Round 17 snapshot: `tests/test_parse_package_status.py`). Their aggregate SHA-256 is
`a9df694fab1e01db5492b545adbd770f515c18b9947b43f77b41f5443dcce19c`; the full per-file
list is `docs/reviews/2026-12-14_round37_fingerprint.txt`.

## Result

`make mutation` exited 0 on 2026-12-14. The runner first confirmed that the unmodified
Gno suite passed, then executed the campaign:

```text
mutants 256 valid, 247 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.5%
```

The score is above the N3 goal of 80% and no mutant timed out. Survivors in this run:

| Mutant | Prior disposition (semantics unchanged) |
|---|---|
| `lotbook.gno:275` `<` → `<=` | Equivalent tie-break path; distinct bidders cannot submit equal addresses. |
| `lotbook.gno:355` `<=` → `<` | Equivalent increment guard under the positive-increment invariant. |
| `lotbook.gno:366` `&&` → `\|\|`; `>` → `>=` | Equivalent refund guards under valid bid/bidder state. |
| `lotbook.gno:408` `>` → `>=` | Equivalent settlement guard under the bid/bidder invariant. |
| `lotbook.gno:414` `&&` → `\|\|`; `>` → `>=` | Equivalent unsold-refund guard under public-call state. |
| `lotbook.gno:492` `-` → `+` | Equivalent tab-column arithmetic because a leading tab already triggers code-indent neutralization. |
| `lotbook.gno:573` `>` → `>=` | Adds ID 0 only; `lots[0]` is nil and skipped in rendering. |

These are the same seven sites and the same semantic classes already triaged in
`docs/mutacao/2026-12-13-lotbook-round15.md` and `round17.md`; only line numbers shifted.
No new survivor class appeared and none of them is a behavioural difference reachable
through the public API.

## Verification on this tree (2026-12-14 01:30 BRT)

- `make test` exited 0: Python `Ran 270 tests ... OK` plus the Gno suite `ok .`.
- `make lint` exited 0.
- `python3 scripts/gate_check.py --full` reports 1 failure and 0 warnings; the remaining
  failure is REV-08 (archived 2026-11-24 critical/high pre-release finding, which needs
  deployment evidence).

This is local engineering evidence only. It is not an official score, a deployment or a
release decision. REV-08 remains open, no transaction or broadcast was made, and no Claude
verdict exists for this candidate.
