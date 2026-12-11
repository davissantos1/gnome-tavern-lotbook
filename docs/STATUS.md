# Lotbook status

Last reviewed: 2026-12-11

## Evidence update — 2026-12-11

- TDD regression: `./scripts/test.sh` failed at commitment 65 with `maximum bidders reached` before the contract change.
- Removed the 64-commitment cap and its misleading lot-page claim to restore ADR 0005's no-cap, constant-time settlement design. The regression commits 80 fixed deposits, advances both deadlines, settles all unrevealed bids, verifies the seller receives `80 * 20 ugnot`, and checks the page does not advertise a cap.
- Fixed the deploy-script parser to extract ugnot from the full multiline response and keep rejecting empty balances; added the missing Gno test file to the `make lint` formatter command.
- `escapeMarkdownText` now escapes tildes so user text cannot create Markdown strikethrough; `TestRenderEscapesTilde` covers titles and descriptions.
- TDD added a mainnet deploy path that simulates by default, reads live gas price and deposit ceiling, checks the exact package namespace, validates simulation cost, refuses concurrent deploys, and requires fresh balance/path/gas-price checks plus a mainnet-specific phrase to broadcast. The broadcast cap equals the simulated storage fee exactly: a deposit increase fails safely and requires a fresh simulation, though an attempted transaction may still consume gas. Broadcast output must contain `OK!` and a 32-byte base64 transaction hash. Tests also found and fixed password stdin newline loss in both Onyx and mainnet scripts.
- `make setup` installed Gno v1.8.1 and Gitleaks 8.30.1 from checksum-verified releases; Gno source is pinned to an exact commit. On 2026-12-11, `make test` with the absolute local Gno toolchain root on `PATH`, in `GNO_INSTALL_ROOT` and `GNOROOT` ran Python **210/210** and Gno **62/62**. `make lint` exited 0; `make security` exited 0: 37 commits scanned, no secret findings, dependency audit clean and Semgrep clean. `python3 scripts/gate_check.py --full` exited 1 with only archived critical/high REV-08 open; `git diff --check` exited 0. CI has not run. Semgrep packs are fetched from the live registry and are not pinned, so scans are date/version-specific.
- Claude review rounds 1 and 2 on 2026-12-11 returned FAIL; round 3 returned **PASS** for the earlier local candidate. Rounds 4 and 5 returned **FAIL** after the mainnet rule update. Round 6 returned **PASS** for its candidate with findings F1–F7. Round 7 returned **FAIL** on review metadata and release-sequence documentation. Round 8 returned **FAIL** on parser whitespace, funding cutoff sequence, stale/incomplete review records, deposit cap/tests and duplicate references; F8 suggested optional mutation-boundary tests. F1/F6 code/tests are fixed and release timing/current documentation aligned. Rounds 1–5 transcripts were not recoverable and are labeled summarized history, not archived evidence. Historical round-6 candidate only. No local-candidate PASS authorizes a mainnet release.
- Claude round 9 returned **FAIL (narrow)** on stale test count, stale research status and no fresh-balance-drop regression; all three are fixed. Optional findings O1–O5 and O9 were addressed with path normalization, bounded decimal parsing, gas-fee/balance/confirmation regressions, fresh gas-price recheck, a fee ceiling and BRT deadline references. O7/O8 mutation triage and full mutator stdout are archived in `docs/mutacao/2026-12-11-lotbook-round11.md`; the stale ignored round-10 `.log` was removed; the Markdown mutation report is canonical. Mutation evidence is 200/208 valid mutants killed (96.2%), with eight survivors classified as equivalent or unreachable under public-call invariants. O6 funded RPC formats remain unverified. Claude round 10 passed its reviewed local candidate with six low-severity follow-ups. The follow-ups have now been addressed: stale ignored round-10 log removed, defensive normalization fallbacks added, broadcast requires `OK!` and a 32-byte base64 hash matching the pinned CLI, and fresh gas-price and broadcast failure regressions added. Round 11 returned PASS for the local candidate; its L1 claim about an ignored obsolete log was fixed by removing that stale file; L2 storage-growth and L3 deposit-cap observations remain nonblocking deployment notes; the full local suite is Python 210/210 and Gno 62/62, lint/security pass, and the gate still has only archived REV-08 open. No local-candidate PASS authorizes a mainnet release.
- Official-rule refresh on 2026-12-11 added a mainnet requirement. The latest Onyx balance query timed out. Mainnet balance returned `height: 0` and `data: ""`; a read-only v1.8.1 `addpkg -simulate only` attempt reached RPC but failed with `UnknownAddressError` because the deployer account does not exist on mainnet. Current Gno gas-fee docs show the expected simulation response (`HEIGHT: 0`, empty `TX HASH`), define `TOTAL TX COST` as gas fee plus storage deposit, and define `-max-deposit` as the maximum storage deposit cap. This documented output shape has still not been observed with a funded mainnet addpkg simulation; the script fails closed. No deployment or BUIDL release has happened.
- N3 gate still has one failure: REV-08 requires deployment and release evidence. The repo is private; testnet/mainnet deployments, demo and DoraHacks build are absent. Do not claim a release-ready package.

## Local evidence

### Mutation N3 — 2026-12-11 round 11

- `python3 -B scripts/mutate_realm.py` with the pinned Gno v1.8.1 toolchain → **200/208 valid mutants killed (96.2%)**, 8 survived, 20 invalid. Detailed reproduction and triage: `docs/mutacao/2026-12-11-lotbook-round11.md`.
- Added checks for exact deadline overflow, monotonic lot IDs, anti-snipe boundary behavior, no-bid rendering, exact-reserve settlement, and sealed settlement payout overflow. Surviving mutants were inspected against public-call invariants and are classified in the report.

### Historical mutation N3 — 2026-12-11 18:09 BRT (superseded by round 11)

- `PATH=.tmp/gno-toolchain/bin:$PATH GNOROOT=.tmp/gno-toolchain/src make mutation` → **201/215 killed (93.5%)**, 14 survived, 19 invalid. The survivors were untriaged at the time; round 11 added regression tests and classified all current survivors in `docs/mutacao/2026-12-11-lotbook-round11.md`. This dated score is superseded and is not competition performance.

- Baseline on 2026-11-25: `OMP_NUM_THREADS=4 GOMAXPROCS=4 ./scripts/test.sh` ran 30 realm tests and passed 30.
- Review follow-up on 2026-11-25: `make test` passed 35/35 Gno v1.8.0 tests and 2/2 Python tests. `make lint` exited 0.
- N3 gate on 2026-11-25: `python3 scripts/gate_check.py --full` exited 1 with one failure and zero warnings. The archived review still has critical release finding REV-08 open.
- Historical security on 2026-11-25: `make security` exited 2. Gitleaks scanned 25 commits with zero leaks. Semgrep reported seven mutable GitHub Actions references in the inherited workflows. The dependency audit target is still a placeholder. An SBOM, mutation score, broader input property testing, and independent release security audit remain outstanding.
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

**Historical Gno test snapshot — 2026-12-07:** `OMP_NUM_THREADS=4 ./scripts/test.sh` — 34/34 passed. Superseded by the 2026-12-11 result above.

**Sobreviventes gate_check.py (4/60, não alteram veredito)**: `#52` corte de detalhe gitleaks (`-300`), `#55` segundo `code == 0` gitleaks, `#98` divisor `86400`, `#127` `code == 0` fallback commits modo push.

## Davi gates

1. Recheck eligibility, license and full event terms against the official page before release. A prior local-code PASS does not clear those conditions.
2. Verify Onyx funds by live RPC query; the latest check timed out, so current testnet balance is unverified. The historical `height: 0, data: ""` result is not current evidence.
3. Verify mainnet funds and deployment costs. The 2026-12-11 mainnet query returned an empty balance; live gas price was `1ugnot/1000 gas` and the default storage deposit parameter was `100000000ugnot`. The real v1.8.1 `-simulate only` reached RPC and failed because the deployer account does not exist on mainnet. Mainnet deploy tooling is present; exact simulation cost awaits a funded account. The package path is permanent.
4. Deploy and verify the exact candidate on Onyx and mainnet, recording package URLs, transaction hashes, live rendering and transaction costs. These remain blocked by unverified/empty balances.
5. Confirm publication rights, publish the repository and working demo, then build/update the DoraHacks entry under the name Lotbook. These artifacts block [REV-08](reviews/2026-11-24_pre-envio-24-11_agy.md).
6. Arrange a second-family review and independent cold review. Confirm GitHub visibility, branch protection and runner status. Claude round 8 failed; a new PASS must cover the current candidate and latest rules. No eligible Claude PASS authorizes a mainnet release by itself.
7. Obtain an official numeric result with source link and date if the organizer releases one; only then record a judge-replica result. Complete winner-only KYC or prize paperwork if selected.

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
- Historical shell integration coverage (2026-12-09): faucet and deploy refusal paths, the then-current 1,005,000 ugnot estimate, addpkg flags, secret handling, and test-key creation. Current deployment threshold is 4,050,000 ugnot; the 2026-12-11 suite adds RPC-balance threshold coverage.
- Suíte completa: `python3 -m pytest tests -q -p no:cacheprovider` em 2026-12-09 → **160 passed, 2 subtests passed** (antes: 148).
- Gate: `python3 scripts/gate_check.py --full --report` em 2026-12-09 → `1 falha(s), 0 aviso(s)`; a falha segue sendo `REV-08` (revisão cruzada 2026-11-24 com achado aberto), portão do Davi.
- Historical Onyx check — 2026-12-09: `gnokey query bank/balances/... -remote https://rpc.onyx.testnets.gno.land:443` returned `height: 0`, `data: ""`. A later query on 2026-12-11 timed out, so current testnet balance remains unverified.
