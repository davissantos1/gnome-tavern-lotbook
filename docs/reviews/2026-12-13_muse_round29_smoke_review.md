---
construtor: Forja
revisor: Muse Spark 1.3
marco: smoke-patch-round29
data: 2026-12-13
---
# Muse Spark Round 29 — final smoke test review — 2026-12-13

Reviewer: Muse Spark 1.3. Scope: `Makefile`, `scripts/smoke_local.py`, `tests/test_smoke_local.py`, and the corresponding duration constants in `realms/lotbook/lotbook.gno`. Review method: static and read-only. Command execution, network access, and deployment were outside scope.

## Verdict

**PASS for the final smoke-test patch.** Muse found no blocking defect in the inspected files.

Timing is source-linked: the smoke test script reads `minimumSealedRevealDurationSec` and `antiSnipeExtensionSec` from the Gno contract, stops if either is missing, uses a 25-second commit window plus the configured 300-second reveal minimum, waits two seconds after each phase boundary, and settles only after both sealed phases finish.

The English lot lasts 90 seconds, inside the contract’s 120-second anti-snipe window; both bids extend its deadline to 120 seconds after the last bid. The script waits 150 seconds. This leaves 30 seconds of margin.

Two regression tests check reveal duration and the English settlement margin. The Gno boundary suite separately rejects a 299-second reveal at `realms/lotbook/lotbook_boundaries_test.gno:93`; `realms/lotbook/lotbook_test.gno:549` covers a late English bid extension.

## Local verification by Codex

- Red test before the fix: the new helper regression failed because `sealed_auction_durations` was missing.
- Focused helper suite after the fix: **4/4 passed**.
- Final `make smoke`: **PASS** on a throwaway local `gnodev` node. Its 11 assertions covered package gas, escrow, local gnoweb links, sealed reveal/refund/withdrawal, English refund/settlement, and zero remaining escrow.
- Full local verification passed: `make test` ran 219 Python and 70 Gno tests, while lint, diff check, and security exited 0; Gitleaks scanned 44 commits, and dependency audit plus Semgrep passed.
- Mutation campaign on the same current executable fingerprint: **247/256 valid mutants killed (96.5%)**, 9 survived, 30 invalid, 0 timeouts, 0 runner errors. Details: `docs/mutacao/2026-12-13-lotbook-round16.md`.

The executable-input fingerprint is `68bf3f1e0f4dd04df1a405d3202fe46006c33b5f2a0e37bc8efab7b4ea0d4a02`; the input manifest and exact review-copy map are `docs/reviews/2026-12-13_smoke_patch_input_fingerprint.txt` and `docs/reviews/2026-12-13_smoke_patch_source_map.txt`.

## Remaining limits

Only local behavior is covered. System load can still affect wall-clock waits, and repeated late-bid stress falls outside this smoke scenario. Testnet behavior, mainnet behavior, and official contest scores remain unverified. Claude review and owner-controlled release gates remain pending.
