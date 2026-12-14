# Round 42 exact-candidate review request

construtor: Codex
revisor: Muse

## Scope

Adversarial read-only review of the storage price fix and realm logic fix at the hashes recorded in `docs/reviews/2026-12-14_round42_fingerprint.txt`. Review:

1. **deploy_onyx.sh**: live storage_price query, deposit estimation (staged_bytes * price * 2), 2x margin, bounds checking, recheck before broadcast, balance threshold = fee + estimate
2. **deploy_mainnet.sh**: same storage_price logic for simulations without cost markers (gnokey v1.8.1), second simulation with estimated deposit, strict marker validation
3. **tests/test_shell_scripts.py**: regressions for storage_price query, malformed/zero/oversized responses, estimate over cap, storage_price change before broadcast, marker-present compatibility
4. **realms/lotbook/lotbook.gno**: seller summary only for sealed auctions after reveal deadline
5. **scripts/smoke_local.py** and **tests/test_smoke_local.py**: tool_environment helper and tests

## Candidate verification

- `python3 -m unittest tests.test_shell_scripts`: 75 passed.
- `make test`: 305 Python tests and Gno suite passed.
- `make lint`: passed.
- `make security`: passed (Gitleaks 73 commits clean, Semgrep clean).
- `git diff --check`: passed.
- No live queries, deployment, transaction, publication or submission occurred.

## Review constraints

Do not edit files, run commands, access network, read credentials, sign, deploy, broadcast, publish or submit. Report PASS/FAIL and every finding with severity, file/line, evidence, and a regression that proves it. Separate confirmed defects from questions.

Key behaviors to verify:
- Fee equality as gas-price tolerance: computed fee is the ceiling; unchanged computed fee preserves preflight ceiling
- Strict deposit equality as intentional conservative stop condition
- storage_price recheck aborts on any change
- 2x margin on deposit estimation with overflow bounds
- Seller summary only renders for sealed auctions after RevealEndsAt
