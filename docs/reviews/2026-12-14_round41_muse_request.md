# Round 41 exact-candidate review request

construtor: Codex
revisor: Muse

## Scope

Adversarial read-only review of `scripts/deploy_onyx.sh` and
`tests/test_shell_scripts.py` at the hashes recorded in
`docs/reviews/2026-12-14_round41_fingerprint.txt`. Review the fresh balance,
default deposit, gas-price and exact package-path checks immediately before
broadcast; numeric bounds; fail-closed query behavior; and whether regressions
prove each stop condition. Do not review release readiness.

## Candidate verification

- `python3 -m unittest tests.test_shell_scripts`: 75 passed.
- `make test`: 279 Python tests and Gno suite passed.
- `make lint`: passed.
- `git diff --check`: passed.
- No live queries, deployment, transaction, publication or submission occurred.

## Review constraints

Do not edit files, run commands, access network, read credentials, sign, deploy,
broadcast, publish or submit. Report PASS/FAIL and every finding with severity,
file/line, evidence, and a regression that proves it. Separate confirmed defects
from questions. Treat fee equality as the intended gas-price tolerance: the
transaction fee is the computed value and unchanged computed fees preserve the
preflight ceiling. Treat strict deposit equality as an intentional conservative
stop condition. The Onyx metadata path echo has not been live-verified and is
outside this code-only review.
