# Lotbook realm mutation report — 2026-12-11

## Reproduction

From the project root, with the pinned local Gno v1.8.1 toolchain:

```bash
GNO_ROOT_ABS="$PWD/.tmp/gno-toolchain"
export GNO_INSTALL_ROOT="$GNO_ROOT_ABS" GNOROOT="$GNO_ROOT_ABS/src" PATH="$GNO_ROOT_ABS/bin:$PATH"
python3 -B scripts/mutate_realm.py
```

The mutator ran each candidate against the full `gno test .` suite in a temporary copy. This is local mutation evidence, not a contest score.

## Result

```text
SURVIVED lotbook.gno:266  < -> <=
SURVIVED lotbook.gno:346  <= -> <
SURVIVED lotbook.gno:357  && -> ||
SURVIVED lotbook.gno:357  > -> >=
SURVIVED lotbook.gno:399  > -> >=
SURVIVED lotbook.gno:405  && -> ||
SURVIVED lotbook.gno:405  > -> >=
SURVIVED lotbook.gno:515  > -> >=
mutants 208 valid, 200 killed, 8 survived, 20 invalid -> 96.2%
```

**Score: 200/208 valid mutants killed (96.2%)**, against the N3 threshold of 80%. The 20 invalid mutants did not compile and are excluded from the denominator.

## Survivor triage

| Source line and mutation | Reachability / disposition |
|---|---|
| 266 `<` → `<=` tie-break address comparison | Equal addresses cannot be two bidders in one lot: `CommitSealedBid` keys one entry per address and rejects duplicate commitments. Distinct addresses cannot compare equal, so the mutant is equivalent under public-call invariants. |
| 346 `<=` → `<` minimum-bid overflow check | Every created English lot has `Increment > 0`. Without overflow, `minBid > HighestBid`; with signed overflow, `minBid < HighestBid`. Equality is unreachable under that invariant, so `<` preserves the check. |
| 357 `&&` → `||`; `>` → `>=` refund guard | Bid state writes `HighestBid > 0` and `HighestBidder` together. The mutations differ only for inconsistent zero/empty combinations; `addPending` ignores zero amounts. No public operation creates those combinations. |
| 399 `>` → `>=` settlement guard | For valid state, an English bid always has a nonempty bidder and amount at least its nonnegative reserve. A zero amount has no bidder; the mutant differs only if that invariant is broken. |
| 405 `&&` → `||`; `>` → `>=` unsold-refund guard | Same paired-state invariant as line 357; zero refunds are ignored, and valid bids always set a positive amount with a bidder. |
| 515 `>` → `>=` catalog loop bound | The mutant adds one iteration at ID 0; `lots[0]` is nil and skipped, so rendered output and state are unchanged. |

The prior round-10 mutation survivors were reduced by explicit deadline overflow tests, monotonic ID checks, the anti-snipe boundary test, and a no-bid detail assertion. No surviving mutant was found to change behavior reachable through the current public call flow. Reassess these invariants if storage migration, import, or new auction entry points are added.

The table and result block above reproduce the full stdout emitted by `scripts/mutate_realm.py`; no separate ignored log file is needed.
