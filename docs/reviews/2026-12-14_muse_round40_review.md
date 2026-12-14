# Muse Round 40 review — Onyx pre-broadcast gates

construtor: OpenCode
revisor: Muse

- Candidate: commit `173d9ae` plus the uncommitted Onyx regressions in `tests/test_shell_scripts.py`.
- Mode: read-only adversarial review with shell, write, and web tools disabled.
- Verdict: **FAIL** for test coverage and one confirmed numeric parsing defect.
- Scope excludes release readiness.

## Confirmed findings

1. **Medium — oversized live balance bypasses the numeric length bound.**
   `scripts/deploy_onyx.sh`, `parse_balance_result`: the extracted integer is passed directly to Bash arithmetic without `normalize_uint`, unlike the live deposit parser. Add a regression with a 17+ digit balance and reject it before confirmation or broadcast.
2. **High — fresh RPC failure and malformed-response paths lack Onyx regression coverage.**
   The new fresh balance, deposit, and gas-price calls are fail-closed in source, but tests cover only changed numeric values. Add tests for nonzero query results and malformed fresh responses, asserting no `maketx` call.
3. **High — fresh package-status query failure is not expressible in the stub.**
   The package-status stub has one fixed exit code for both calls. Add per-call status/exit sequencing and test second-call failure with no broadcast.
4. **Low — exact-path test validates arguments only for the first parser invocation.**
   Assert that both preflight and pre-broadcast calls use the same RPC and exact package path.

## Open questions

- Gas-price comparison currently rejects fee changes but allows a raw price/unit change that rounds to the same fee. Confirm whether fee equality is the intended tolerance.
- Deposit comparison requires strict equality; a lower fresh deposit also cancels. Confirm whether this conservative rule is intentional.
- The live Onyx metadata path echo was not verified because network access was outside the review scope.

Muse did not edit files or run commands. The review used no network, credentials, deployment, signing, broadcast, publication, or submission.
