# Lotbook status

Última revisão: 2026-12-07

## Local evidence

- Baseline on 2026-11-25: `OMP_NUM_THREADS=4 GOMAXPROCS=4 ./scripts/test.sh` ran 30 realm tests and passed 30.
- Review follow-up on 2026-11-25: `make test` passed 35/35 Gno v1.8.0 tests and 2/2 Python tests. `make lint` exited 0.
- N3 gate on 2026-11-25: `python3 scripts/gate_check.py --full` exited 1 with one failure and zero warnings. The archived review still has critical release finding REV-08 open.
- Security on 2026-11-25: `make security` exited 2. Gitleaks scanned 25 commits with zero leaks. Semgrep reported seven mutable GitHub Actions references in the inherited workflows. The dependency audit target is still a placeholder. An SBOM, mutation score, broader input property testing, and independent release security audit remain outstanding.
- [SIMULADO] Gno tests use local fixture identities and simulated balances. Runner gas totals cover entire test scenarios. [NÃO MEDIDO] Single-transaction Onyx gas and deployed gnoweb output.
- Judge replica on 2026-11-25: `python3 ~/Work/Brain/Tools/Replica_Juiz.py --root .` exited 1 because `docs/juiz.json` is absent. No official numeric score is recorded. The contest uses an organizer rubric, and local test counts measure engineering checks. The inherited `tipo: hackathon` does not activate the gate script's `tipo: competicao` replica check. The competition protocol still requires judge evidence before treating a local score as a proxy.

### Mutação N3 — 2026-12-08 (Rodada Operador)

**Suíte de testes Python expandida: 2 → 148 testes**

| Módulo | Testes | Mutação | Status | Evidência |
|---|---|---|---|---|
| `scripts/check_ledger.py` | 22 | **81,2% (13/16)** | ✅ ≥80% | `Mutacao.py --max 30 --seed 1` |
| `scripts/check_commit_msg.py` | 38 | **90,9% (20/22)** | ✅ ≥80% | `Mutacao.py --max 30 --seed 1` |
| `scripts/gate_check.py` | 88 (3 arquivos) | **93,3% (56/60)** | ✅ ≥80% | `Mutacao.py --max 60 --seed 1` (157s) |

**Bug corrigido**: `scripts/check_commit_msg.py:25` — `if len(head) <= MAX:` → `if len(head) > MAX:` (validação de header invertida).

**Testes Gno nativos**: `OMP_NUM_THREADS=4 ./scripts/test.sh` — 34/34 passam (lotbook_test.gno).

**Sobreviventes gate_check.py (4/60, não alteram veredito)**: `#52` corte de detalhe gitleaks (`-300`), `#55` segundo `code == 0` gitleaks, `#98` divisor `86400`, `#127` `code == 0` fallback commits modo push.

## Davi gates

1. Confirm account and eligibility terms, complete the faucet interaction, and verify at least 1,005,000 ugnot in the deployer wallet. The latest recorded Onyx check in [the contest log](../STATUS_COMP.md) reports zero balance.
2. Authorize and perform the Onyx broadcast. Record the package URL and transaction hash and verify catalog and lot rendering. Capture gas for individual transactions.
3. Confirm publication rights and the license, then authorize public repository and working demo publication. Add the URLs and submit under the name Lotbook. These three release artifacts block [REV-08](reviews/2026-11-24_pre-envio-24-11_agy.md).
4. Obtain an official numeric result with source link and date if the organizer releases one. Only then can a judge replica case be recorded. Complete winner-only KYC or prize paperwork if selected.
5. Arrange a second-family review of the changed code and an independent cold review before release. Confirm GitHub visibility, branch protection and runner status through the repo account.

## Handoff

[The archived review](reviews/2026-11-24_pre-envio-24-11_agy.md) maps the findings to fixes and test evidence. [The escrow ADR](adr/0003-fixed-sealed-deposit.md) records how disclosure and refunds work. [The risk register](risk-register.md) tracks residual chain, privacy and competition risks.

## Rodada Operador 2026-12-07 (mutação N3)

- Suíte Python: `python3 -m pytest tests -q -p no:cacheprovider` em 2026-12-07 → **147 passed** (antes: 129).
- Novo arquivo `tests/test_gate_check_mutants.py` (18 testes) mira mutantes sobreviventes de `scripts/gate_check.py`: `sh` com timeout (124), `is_src` em arquivos de documentação, `is_subproject` booleano, limite de 3 arquivos no detalhe do TDD, evidência em `STATUS.md`, truncamento em 8 linhas, revisor ausente/igual ao construtor, veredito do ledger real, flag `staged` nos modos push/full, `run_make` reprovando alvo, diretório de testes só com README, limites 90/180 dias do risk register e 35/70 dias da retro, código de saída 1 do `main`.
- Mutação N3 em `scripts/gate_check.py`: `python3 Brain/Tools/Mutacao.py --cmd "python3 -m pytest tests -q --tb=no -p no:cacheprovider" --files scripts/gate_check.py --max 60 --seed 1 --timeout 60` em 2026-12-07 → **56/60 mortos (93,3%)**, meta 80% atingida (medida anterior no mesmo arquivo: 40/60, 66,7%); relatório em `docs/mutacao/2026-12-07-gate_check.md`.
- Sobreviventes restantes (4) não alteram veredito do gate: `#52` corte de detalhe do gitleaks (`-300`), `#55` segundo `code == 0` do gitleaks, `#98` divisor `86400`, `#127` `code == 0` no fallback de commits do modo push.
- Gate completo: `python3 scripts/gate_check.py --full --report` em 2026-12-07 → ver saída registrada abaixo; nada alterado nos scripts de produção nesta rodada (só testes e docs).

```
== Gate DoraHacks_GnomeTavern (N3) modo=full ==
```

Resultado do gate em 2026-12-07: `1 falha(s), 0 aviso(s)` — a falha é `revisão cruzada válida -> 2026-11-24_pre-envio-24-11_agy.md: achado crítico/alto ABERTO` (REV-08), que depende dos portões do Davi (conta/faucet, publicação, licença). Nenhuma falha nova de código.

## Rodada Operador 2026-12-09 (testes de integração dos scripts shell)

- Novo arquivo `tests/test_shell_scripts.py` (12 testes) exercita `request_faucet.sh`, `deploy_onyx.sh` e `gen_testnet_key.sh` em cópia descartável do repositório, com `gnokey`/`curl`/`openssl` substituídos por stubs; nenhuma chamada de rede, transação ou leitura de segredo real.
- Cobertura dos caminhos de recusa: faucet sem `secrets/address`, endereço malformado, faucet válido (POST `drip` correto); deploy sem arquivos, segredo fora do `gitignore`, falha/`height: 0` na consulta de saldo, saldo confirmado abaixo de 1.005.000 ugnot, frase de confirmação errada; caminho feliz verificando `addpkg`, `-pkgpath`, `-gas-fee 5000ugnot`, `-chainid onyx-1` e `gnomod.toml` gerado, sem vazar a senha no log; `gen_testnet_key.sh` reaproveitando chave existente e criando chave nova com `keypass`/`address` em modo 600 e remoção do log bruto.
- Suíte completa: `python3 -m pytest tests -q -p no:cacheprovider` em 2026-12-09 → **160 passed, 2 subtests passed** (antes: 148).
- Gate: `python3 scripts/gate_check.py --full --report` em 2026-12-09 → `1 falha(s), 0 aviso(s)`; a falha segue sendo `REV-08` (revisão cruzada 2026-11-24 com achado aberto), portão do Davi.
- Faucet reconsultado nesta rodada: `gnokey query bank/balances/... -remote https://rpc.onyx.testnets.gno.land:443` → `height: 0`, `data: ""` — rede ainda sem saldo; deploy permanece bloqueado.
