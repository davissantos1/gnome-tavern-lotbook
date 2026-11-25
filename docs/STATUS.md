# Lotbook status

Última revisão: 2026-11-25

## Local evidence

- Baseline on 2026-11-25: `OMP_NUM_THREADS=4 GOMAXPROCS=4 ./scripts/test.sh` ran 30 realm tests and passed 30.
- Review follow-up on 2026-11-25: `make test` passed 35/35 Gno v1.8.0 tests and 2/2 Python tests. `make lint` exited 0.
- N3 gate on 2026-11-25: `python3 scripts/gate_check.py --full` exited 1 with one failure and zero warnings. The archived review still has critical release finding REV-08 open.
- Security on 2026-11-25: `make security` exited 2. Gitleaks scanned 25 commits with zero leaks. Semgrep reported seven mutable GitHub Actions references in the inherited workflows. The dependency audit target is still a placeholder. An SBOM, mutation score, broader input property testing, and independent release security audit remain outstanding.
- [SIMULADO] Gno tests use local fixture identities and simulated balances. Runner gas totals cover entire test scenarios. [NÃO MEDIDO] Single-transaction Onyx gas and deployed gnoweb output.
- Judge replica on 2026-11-25: `python3 ~/Work/Brain/Tools/Replica_Juiz.py --root .` exited 1 because `docs/juiz.json` is absent. No official numeric score is recorded. The contest uses an organizer rubric, and local test counts measure engineering checks. The inherited `tipo: hackathon` does not activate the gate script's `tipo: competicao` replica check. The competition protocol still requires judge evidence before treating a local score as a proxy.

## Davi gates

1. Confirm account and eligibility terms, complete the faucet interaction, and verify at least 1,005,000 ugnot in the deployer wallet. The latest recorded Onyx check in [the contest log](../STATUS_COMP.md) reports zero balance.
2. Authorize and perform the Onyx broadcast. Record the package URL and transaction hash and verify catalog and lot rendering. Capture gas for individual transactions.
3. Confirm publication rights and the license, then authorize public repository and working demo publication. Add the URLs and submit under the name Lotbook. These three release artifacts block [REV-08](reviews/2026-11-24_pre-envio-24-11_agy.md).
4. Obtain an official numeric result with source link and date if the organizer releases one. Only then can a judge replica case be recorded. Complete winner-only KYC or prize paperwork if selected.
5. Arrange a second-family review of the changed code and an independent cold review before release. Confirm GitHub visibility, branch protection and runner status through the repo account.

## Handoff

[The archived review](reviews/2026-11-24_pre-envio-24-11_agy.md) maps the findings to fixes and test evidence. [The escrow ADR](adr/0003-fixed-sealed-deposit.md) records how disclosure and refunds work. [The risk register](risk-register.md) tracks residual chain, privacy and competition risks.
