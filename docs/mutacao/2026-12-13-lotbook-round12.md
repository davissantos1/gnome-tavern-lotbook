# Lotbook realm mutation report — 2026-12-13

## Reproduction

From the project root with the pinned Gno v1.8.1 installation:

```bash
export GNO_INSTALL_ROOT="$PWD/.tmp/gno-toolchain"
export GNOROOT="$GNO_INSTALL_ROOT/src"
export PATH="$GNO_INSTALL_ROOT/bin:$PATH"
TMPDIR=/dev/shm/gnome-tests make mutation
```

`scripts/mutate_realm.py` now places `GNO_INSTALL_ROOT/bin` before the user-local default and derives `GNOROOT` from the same installation when unset. `tests/test_mutate_realm.py::test_uses_the_configured_gno_toolchain_before_user_default` checks this routing.

## Result

```text
mutants 213 valid, 205 killed, 8 survived, 20 invalid -> 96.2%
```

The 8 survivors were inspected against public-call invariants:

| Mutant | Disposition |
|---|---|
| `lotbook.gno:275` `<` → `<=` address tie-break | Equivalent: the same bidder cannot commit/reveal twice for one lot; distinct addresses cannot compare equal. |
| `lotbook.gno:355` `<=` → `<` minimum-bid overflow guard | Equivalent under `Increment > 0`: `HighestBid + Increment` cannot equal `HighestBid` without overflow, and overflow cannot produce equality in the valid state. |
| `lotbook.gno:366` `&&` → `||`; `>` → `>=` refund guard | Equivalent under the public state invariant that positive `HighestBid` and non-empty `HighestBidder` are written together; zero refund is ignored. |
| `lotbook.gno:408` `>` → `>=` settlement guard | No behavior change for valid state: the bidder-presence conjunct remains false when the empty lot has zero bid. |
| `lotbook.gno:414` `&&` → `||`; `>` → `>=` unsold-refund guard | Equivalent under the same paired bid state invariant; no public operation creates the inconsistent states where behavior differs. |
| `lotbook.gno:524` `>` → `>=` catalog ID bound | Adds ID 0 only; `lots[0]` is nil and skipped, so page output is unchanged. |

This run adds orthogonal invalid-parameter checks for sealed lots, so reserve, deposit, commit duration and reveal duration are no longer rejected only because another field is invalid. It also directly tests `antiSnipeExtensionDeadline` overflow and kills removal of its panic. Mutation score is local engineering evidence, not a contest score.
