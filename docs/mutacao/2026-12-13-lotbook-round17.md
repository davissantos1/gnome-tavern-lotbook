# Lotbook mutation report — Round 17 — 2026-12-13

## Exact executable candidate

The campaign ran against the current worktree's 35 executable inputs. Their aggregate SHA-256 is `b375e5bdcd76ac515031b894ee614c023ac4a2878bd80ad16dcec288de559e75`; the full per-file list is `docs/reviews/2026-12-13_qpkgmeta_history_fingerprint.txt`.

## Result

`make mutation` exited 0 on 2026-12-13. The runner first confirmed that the unmodified Gno suite passed, then executed the mutation campaign:

```text
mutants 256 valid, 247 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.5%
```

No surviving mutant was reported in the updated history-truncation block. The new seeded 130-entry regression passed in the unmodified suite and fails the old one-entry trimming behavior. The nine survivors match the semantic classes recorded in `docs/mutacao/2026-12-13-lotbook-round15.md`; their source line numbers shifted in this candidate.

Survivors in this run:

| Mutant | Prior disposition |
|---|---|
| `lotbook.gno:275` `<` → `<=` | Equivalent tie-break path; distinct bidders cannot submit equal addresses. |
| `lotbook.gno:355` `<=` → `<` | Equivalent increment-guard boundary under the positive-increment invariant. |
| `lotbook.gno:366` `&&` → `||`; `>` → `>=` | Equivalent refund guards under valid bid/bidder state. |
| `lotbook.gno:409` `>` → `>=` | Equivalent settlement guard under the bid/bidder invariant. |
| `lotbook.gno:415` `&&` → `||`; `>` → `>=` | Equivalent unsold-refund guard under public-call state. |
| `lotbook.gno:493` `-` → `+` | Equivalent tab-column arithmetic because a leading tab already triggers code-indent neutralization. |
| `lotbook.gno:574` `>` → `>=` | Adds ID 0 only; `lots[0]` is nil and skipped in rendering. |

This is local engineering evidence only. It is not an official score or deployed-chain evidence. The N3 gate still fails on the separate archived critical/high pre-release finding REV-08.
