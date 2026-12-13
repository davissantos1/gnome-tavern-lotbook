# Lotbook realm mutation report — Round 14 — 2026-12-13

## Current-candidate rerun — Round 19 — 2026-12-13

After Round 18, the runner was changed so only an observed test failure counts as killed; compile
failures are invalid, while timeouts and unclassified runner errors fail the run. On the current
candidate, with pinned Gno v1.8.1 and `GNO_INSTALL_ROOT` configured, `make mutation` exited 0:

```text
mutants 256 valid, 247 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.5%
```

The nine survivors are `lotbook.gno:275`, `:355`, `:366` (two mutants), `:408`, `:414` (two
mutants), `:492`, and `:573`. Their public-call invariant dispositions below still apply; the two
source line numbers shifted after the renderer changes. A second full run after the Round-19 zero-valid-mutant guard produced the same result with no timeouts or runner errors.

## Reproduction

From the project root with the pinned Gno v1.8.1 installation:

```bash
export GNO_INSTALL_ROOT="$PWD/.tmp/gno-toolchain"
export GNOROOT="$GNO_INSTALL_ROOT/src"
export PATH="$GNO_INSTALL_ROOT/bin:$PATH"
TMPDIR=/dev/shm/gnome-mutation make mutation
```

The baseline suite passed before mutations were applied.

This historical run predates the Round-18 review fix to mutation outcome handling. The earlier
runner counted any non-compile failure and every timeout as a killed mutant. The current runner
counts only observed test failures as killed; compilation failures remain invalid, and timeouts or
unclassified runner errors make the run fail. Re-run mutation testing on the current candidate
before using the score as current evidence.

## Result

```text
mutants 256 valid, 247 killed, 9 survived, 30 invalid -> 96.5%
```

The new Markdown cases kill the mutants that omit lone list markers, mishandle empty input, or fail
to neutralize exactly four leading spaces. The remaining survivors are equivalent or unreachable
under valid public-call invariants:

| Mutant | Disposition |
|---|---|
| `lotbook.gno:275` `<` → `<=` address tie-break | Equivalent: a user can commit only once per lot, so distinct revealed bidders cannot have equal addresses. |
| `lotbook.gno:355` `<=` → `<` minimum-bid overflow guard | Equivalent under `Increment > 0`; `HighestBid + Increment` cannot equal `HighestBid` without zero increment. |
| `lotbook.gno:366` `&&` → `||`; `>` → `>=` refund guard | No valid state pairs a positive bid with an empty bidder or a zero bid with a bidder; `addPending` ignores non-positive amounts. |
| `lotbook.gno:408` `>` → `>=` settlement guard | Equivalent under the same bid/bidder state invariant; the empty lot also has no bidder. |
| `lotbook.gno:414` `&&` → `||`; `>` → `>=` unsold-refund guard | Equivalent under the same public-call state invariant and non-positive-credit guard. |
| `lotbook.gno:492` `-` → `+` tab-column arithmetic | Equivalent for the current helper: any leading tab is already enough to trigger code-indent neutralization; only the four-column threshold is used. |
| `lotbook.gno:573` `>` → `>=` catalog ID bound | Adds ID 0 only; `lots[0]` is nil and skipped, leaving rendered output unchanged. |

There are nine survivors across seven table rows because the two bid-refund guards each have two
operator mutants.
This is local engineering evidence, not a competition score.
