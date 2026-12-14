construtor: OpenCode (operador)
revisor: Claude

# Exact-candidate adversarial review — Gnome Tavern — Round 36

This is a review request, not an approval. No Claude verdict exists for this candidate.

## What changed since Round 35

Muse Spark Round 33 finding 4 (High) said the Onyx deploy limits were derived from
a local gnodev measurement and never checked against the live network. The fix is
in the working tree and uncommitted when this request was written:

- `scripts/deploy_onyx.sh` no longer carries fixed `GAS_FEE_UGNOT` or
  `MAX_DEPOSIT_UGNOT`. It queries `auth/gasprice` and
  `params/vm:p:default_deposit` from the Onyx RPC, validates both fields,
  recomputes the fee as `GAS_WANTED * price * 110 / (gas * 100)` (10% margin),
  enforces `MAX_GAS_FEE = 1000000` and `MAX_DEPOSIT = 1000000000000000`, and
  derives the minimum balance from the live fee plus the live deposit cap.
- `scripts/deploy_onyx.sh` re-queries the gas price after the confirmation phrase
  and immediately before broadcast; a changed or out-of-bounds value cancels the
  deploy.
- `scripts/smoke_local.py` keeps its own `LOCAL_SMOKE_GAS_FEE` and
  `LOCAL_SMOKE_MAX_DEPOSIT` because the local gnodev smoke cannot reuse live Onyx
  values; it still reads `GAS_WANTED` from the deploy script.
- `tests/test_shell_scripts.py` adds six Onyx regressions (live gas/deposit
  queries, live deposit cap in the transaction, invalid gas price, invalid
  deposit, fee above the ceiling, changed gas price before broadcast) and extends
  `prepare_deploy` so the stub answers the two new queries.
- `tests/test_smoke_local.py` replaces the old three-limit assertion with the
  `GAS_WANTED` check plus a guard that the deploy script no longer contains the
  local-only fee/deposit constants.

## Ask

Review the exact candidate in the isolated source-only packet supplied with this
request. Do not inspect its parent repository, other projects, ignored files,
credentials, or `DAVI_ACAO.md`. Do not use the network, deploy, broadcast,
publish, or submit. Verify every hash in `SOURCE_SHA256SUMS` first.

Adversarially check, in particular:

1. Can the new live-limit path accept a malformed, duplicated, zero, oversized or
   error-marker response and still broadcast?
2. Is the fee arithmetic correct and fail-closed for extreme but syntactically
   valid inputs, and is the 10% margin enough for a legitimate price move?
3. Does the pre-broadcast recheck actually run before the transaction, and can a
   stale `REQUIRED_UGNOT` or a stale deposit cap survive into `addpkg`?
4. Are the new tests proving behavior, or only exercising the stub? Point out any
   assertion that would pass with the old code.
5. Does `scripts/smoke_local.py` still prove what it claims for the local budget?
6. Are the STATUS and rule documents consistent with what was actually verified?

Cite file and line, impact and a regression test for each finding. Return separate
verdicts for (1) exact-candidate technical correctness, (2) prize competitiveness,
and (3) release readiness. No local test is judge evidence, and no prize claim is
made.
