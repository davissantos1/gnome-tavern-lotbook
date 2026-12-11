---
construtor: codex
revisor: claude
marco: post-round9-deploy-hardening
data: 2026-12-11
modo: read-only independent review
---
# Claude review — post-rules candidate, round 10

## Verdict

**PASS for this local candidate only.** Claude found no Gno realm defect and confirmed the required round-9 findings and actionable optional findings were fixed or correctly retained as release gates. This PASS does not authorize release and makes no claim about prize competitiveness.

## Evidence Claude inspected

- Python tests: statically counted 203 test functions; Claude's captured unittest output was truncated by gate noise, so it did not independently confirm the final pass line.
- Gno tests: statically counted 62.
- `git diff --check`: exit 0.
- It did not rerun Gno tests, lint, security, mutation, or the gate. Current local runs by the builder show Python 203/203, Gno 62/62, lint/security exit 0, mutation 200/208 valid killed (96.2%), and the full gate with only REV-08 open.
- No CI, funded RPC simulation, deployment, publication, or submission has run.

## Round-9 findings

R1–R3 are resolved. Optional O1–O9 are resolved or explicitly kept as release gates. Claude confirmed the updated metric and status documents, fresh-balance-drop test and exact threshold test, CRLF path normalization, decimal bounds, mainnet fee/balance/confirmation tests, fresh gas-price recheck, BRT/UTC deadline consistency, Gno boundary tests, and mutation survivor triage.

## Residual findings from round 10

| ID | Severity | Finding | Follow-up |
|---|---|---|---|
| N1 | Low | The raw `.log` under `docs/reviews/` is ignored by `*.log`; the Markdown mutation report did not link it. | Keep the Markdown report as the canonical archived output, link it in `docs/STATUS.md`, and remove any claim that the ignored log is archived. |
| N2 | Low | Oversized `normalize_uint` assignments can exit silently under `set -e`. | Add explicit error messages/fallbacks to parse assignments and test the malformed fresh RPC values. |
| N3 | Low | Broadcast checks the command exit and nonempty hash, but not `OK!` or hash shape. | Require the success marker and a 64-character hexadecimal hash; use realistic fixtures and test malformed output. |
| N4 | Low, tests | No tests cover malformed/zero/oversized fresh gas-price fields or a failed broadcast RPC call. | Add stubbed negative cases; keep real chain state unmodified. |
| N5 | Nit | The 201/215 mutation result remained in the current status area without a superseded label. | Mark that run historical and superseded by round 11. |
| N6 | Nit | `-max-deposit` equals simulated storage fee exactly. A fee drift safely rejects the transaction but may still burn gas. | Document this fail-safe behavior and retain the re-simulation gate.

### Follow-up on round-10 review notes

The pinned Gno v1.8.1 source at `.tmp/gno-toolchain/src/gno.land/pkg/keyscli/root.go:93` prints the transaction hash using `base64.StdEncoding.EncodeToString(res.Hash)`. The implementation therefore validates the observed CLI's 32-byte base64 hash shape rather than the suggested hexadecimal shape; tests use a 44-character padded base64 fixture.

## Release blockers

REV-08 remains open. Onyx balance is unverified; the mainnet deployer has no account/funds; the funded simulation output is unobserved; CI has not run; the repository is private; Onyx deploy, demo and DoraHacks submission are outstanding. Rules and eligibility must be refreshed before release. The screening cutoff is 2026-12-15 22:00 BRT / 2026-12-16 01:00 UTC.
