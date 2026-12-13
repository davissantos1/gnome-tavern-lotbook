# Lotbook mutation report — Round 15 — 2026-12-13

## Exact current candidate

The campaign ran against isolated Gnome-only snapshot
`bf8e0cfd1774d28067abe8c7dab955a21f74f115`, built from project HEAD
`764cafb91181a373906f1b88084c5c17ffa7e80b`, its tracked diff, and 15
non-ignored untracked project documents. Ignored `.tmp` contents were excluded.
The 34 executable inputs have fingerprint
`5cb093951cbf34f05410f10ecfdbb4760e21df27622db67212f03518649ba626`; the
manifest and source map are `docs/reviews/2026-12-13_code_test_fingerprint.txt`
and `docs/reviews/2026-12-13_muse_round25_source_map.md`.

With pinned Gno v1.8.1, the current mutation runner exited 0:

```text
mutants 256 valid, 247 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.5%
```

## Reproduction

From the project root, set `WORK_TMP` to a writable directory outside the
repository, then run:

```bash
export GNO_INSTALL_ROOT="$PWD/.tmp/gno-toolchain"
export GNOROOT="$GNO_INSTALL_ROOT/src"
export PATH="$GNO_INSTALL_ROOT/bin:$PATH"
mkdir -p "$WORK_TMP"
TMPDIR="$WORK_TMP" make mutation
```

The runner first confirms the unmodified suite passes. A timeout or runner error
fails the campaign; only an observed test failure counts as a killed mutant.

## Survivors and disposition

The nine survivors match Round 14; its source-level invariant analysis remains
applicable and is preserved there:

| Mutant | Disposition |
|---|---|
| `lotbook.gno:275` `<` → `<=` tie-break | Equivalent: a bidder can commit only once per lot, so distinct bidders cannot have equal addresses. |
| `lotbook.gno:355` `<=` → `<` increment overflow guard | Equivalent under the validated positive-increment invariant. |
| `lotbook.gno:366` `&&` → `||`; `>` → `>=` refund guard | No valid public state pairs a positive bid with an empty bidder or a zero bid with a bidder; non-positive pending credits are ignored. |
| `lotbook.gno:408` `>` → `>=` settlement guard | Equivalent under the same bid/bidder state invariant. |
| `lotbook.gno:414` `&&` → `||`; `>` → `>=` unsold-refund guard | Equivalent under the same public-call state invariant and non-positive-credit guard. |
| `lotbook.gno:492` `-` → `+` tab-column arithmetic | Equivalent for this helper: any leading tab already triggers code-indent neutralization. |
| `lotbook.gno:573` `>` → `>=` catalog ID bound | Adds ID 0 only; `lots[0]` is nil and skipped, so the rendered output is unchanged. |

There are nine survivors across seven rows because the refund guards at lines 366
and 414 each have two operator mutants. This is local engineering evidence,
not a DoraHacks score or evidence of on-chain behavior.
