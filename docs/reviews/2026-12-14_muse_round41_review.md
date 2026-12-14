# Muse Round 41 review — Onyx pre-broadcast candidate

construtor: Codex
revisor: Muse

- Candidate: `scripts/deploy_onyx.sh` and `tests/test_shell_scripts.py` listed in `2026-12-14_round41_fingerprint.txt`.
- Verdict: **PASS** for the Onyx pre-broadcast gates and reviewed regression coverage; no confirmed defects.
- Muse ran with shell, write, and web tools disabled. It did not access network or credentials, sign, deploy, broadcast, publish, or submit.
- Muse could not recompute the file hashes in its read-only environment. Codex independently ran `sha256sum` after the review; both hashes matched the recorded values exactly.

## Confirmed behavior

- Fresh gas fee changes, deposit changes, insufficient fresh balance, and occupied package path all stop before `maketx`.
- The numeric ceilings and fail-closed RPC response validation hold in the reviewed source.
- Round 40 added regression coverage for fresh query failures and malformed responses across all four checks, plus an oversized balance; tests assert no broadcast.
- Strict deposit equality and fee equality as the gas-price tolerance were explicitly accepted in the review request.

## Questions, not defects

- The balance parser takes the first `ugnot` amount if a response contains multiple amounts; current Onyx faucet funding is single-denomination. No split-balance regression exists.
- Address syntax permits short `g1...` strings; exact-path status preflight mitigates a wrong target.
- The `Log:` marker check is line-anchored; nonzero query exits still fail closed.
- No exact-equality Onyx balance-boundary test exists. The ordinary funded happy path and below-minimum refusal are covered.
- Live Onyx metadata path echo remains unverified; outside this code-only review.

These are recorded as hardening questions, not blockers. Release readiness was out of scope and is not approved by this review.
