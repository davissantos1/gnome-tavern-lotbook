# PESQUISA E INSTRUÇÕES — DoraHacks_GnomeTavern

## Próximo passo executável 07/12

- **Comando após o portão:** Obter ≥1.005.000 ugnot via faucet oficial e confirmar saldo, então executar deploy guardado e conferir Render na Onyx. Comandos: `gnokey query bank/balances/g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg -remote https://rpc.onyx.testnets.gno.land:443`. Após confirmado: `bash -n scripts/deploy_onyx.sh` e `OMP_NUM_THREADS=4 ./scripts/test.sh` (deve passar 34/34).
- **Prazo:** Competição julgada — prazo final de envio é 17/12/2026 22:00 BRT, mas a validação L4 (deploy Onyx) depende do saldo do faucet antes disso. Inscrição no DoraHacks é do interesse do Davi após conclusão do deploy.
- **O que falha hoje:** Faucet Onyx — saldo ≥1.005.000 ugnot não confirmado. Consulta RPC retorna `height: 0` e `data: ""`. Deploy Onyx está suspenso até que Davi resolva captcha no faucet oficial (https://faucet.gno.land, onyx-1, endereço g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg). Sem ugnot, o ciclo L4→Onyx não pode ser concluído localmente. Os 34 testes locais passam (`OMP_NUM_THREADS=4 ./scripts/test.sh`).

## Mutação N3 — 2026-12-07 (esta rodada)

**Objetivo:** Fortalecer suítes dos módulos críticos listados em `docs/criticos.txt` para atingir ≥80% de mutação.

### Módulos Python (scripts/) — MUTAÇÃO ≥80% ATINGIDA

| Módulo | Testes | Mutação | Status | Comando de verificação |
|---|---|---|---|---|
| `scripts/check_ledger.py` | 22 | **81,2% (13/16)** | ✅ ≥80% | `Mutacao.py --cmd "pytest tests/test_check_ledger.py -q" --files scripts/check_ledger.py --max 30 --seed 1` |
| `scripts/check_commit_msg.py` | 38 | **90,9% (20/22)** | ✅ ≥80% | `Mutacao.py --cmd "pytest tests/test_check_commit_msg.py -q" --files scripts/check_commit_msg.py --max 30 --seed 1` |
| `scripts/gate_check.py` | 129 + 18 novos | **93,3% (56/60)** | ✅ ≥80% (07/12; era 66,7%) | `Mutacao.py --cmd "pytest tests -q --tb=no -p no:cacheprovider" --files scripts/gate_check.py --max 60 --seed 1` |

**Total de testes Python: 147** (eram 2 no início; 129 no meio da rodada, +18 em `tests/test_gate_check_mutants.py` em 07/12)

### Bug corrigido

- **`scripts/check_commit_msg.py` linha 25**: `if len(head) <= MAX:` → `if len(head) > MAX:` — validação de tamanho de header estava invertida (falhava para mensagens curtas). Corrigido e testado.

### Cobertura de testes por arquivo (07/12)

| Arquivo de teste | Testes | Cobertura principal |
|---|---|---|
| `tests/test_check_ledger.py` | 22 | load (JSON list, object, JSONL), violations (fixture, dry, simul, mock, teste, test, sample, exemplo), custom fields, main return codes |
| `tests/test_check_commit_msg.py` | 38 | Todos tipos (feat, fix, docs, style, refactor, perf, test, build, ci, chore, revert), scopes, breaking change, isentos (Merge, Revert, fixup, squash, amend), validações header/body/footer |
| `tests/test_gate_check_extended.py` | 38 | level_of, at_least, is_test, is_src, tdd_rule, check_files (N0-N3 + ADR), check_placeholders, risk register, check_reviews, check_status_evidence, tipo_of, check_tests_exist, check_competicao, check_retro, run_make, git_files |
| `tests/test_gate_check_coverage.py` | 31 | sh() errors, check_git, check_secrets, check_competicao ledger, collect (staged, push, full, competicao, run), main (json, report, normal) |
| `tests/test_gate_check.py` | 2 | TDD gate para realm tests |

### Módulos Gno (realms/lotbook/) — Testes nativos existentes

- `realms/lotbook/lotbook_test.gno`: **34 testes** nativos Gno (CreateLot, Bid, Withdraw, Settle, SealedBid commit/reveal/settle, anti-snipe, limites, overflow, markdown escape, etc.)
- Executados com: `OMP_NUM_THREADS=4 ./scripts/test.sh` (usa `gno test -v .`)

### Próximos passos para mutação N3 completa

1. **`gate_check.py` medido em 07/12**: 56/60 mortos (93,3%); sobreviventes `#52`, `#55`, `#98`, `#127` são constantes de detalhe/divisor sem efeito no veredito. Relatório: `docs/mutacao/2026-12-07-gate_check.md`.
2. **Testes para shell scripts** (`test.sh`, `deploy_onyx.sh`, `request_faucet.sh`, `env.sh`): **feito em 09/12** — `tests/test_shell_scripts.py` (12 testes, stubs de `gnokey`/`curl`/`openssl`, sem rede).
3. **Documentar sobreviventes aceitáveis**: constantes de configuração, caminhos de erro inalcançáveis, etc.

## Histórico

### 2026-11-24 — Regras reconferidas
- Releitura da página oficial: 529 inscritos, fase pública até 08/01/2027, top 10 por 200 perguntas finais (08-13/01), revisão de código 15-31/01.
- Prêmio: transferência bancária ou PayPal, impostos por conta do vencedor. Time até 3 pessoas. Dados CC-BY-SA 4.0.
- **Acurácia mínima 80%** para concorrer ao top 10.

### 2026-11-24 — Cobertura local e recall do documento citado
- Corpus Rel-19 citado pelo Test em `.tmp/3gpp_rel19_cited` (73 docs). Cobertura exata 90/97 citações (92,8%).
- Índice FTS5 local (18.968 chunks, 47 MB). Recall L1 no dev oficial (100 perguntas):
  - k=1: 90/100 (90%)
  - k=3: 94/100 (94%)
  - k=5: 97/100 (97%)
- Recuperação no nível do documento, não acurácia de resposta. O gargalo é o gerador usar o trecho correto.

### 2026-11-24 — Concorrência pela GPU
- RTX 4050 compartilhada. Usar `flock -w 7200 ../_modelos/gpu.lock <comando>` para evitar disputa.
- Lição do Dis-Chem: sem trava, troca de modelo a cada chamada (~36s carregamento), geração cai de 3.3s para ~40s/pergunta.

### 2026-11-24 — Acurácia com contexto no dev congelado (Rel-18 vs Rel-19)
- Com índice Rel-19 (errado para dev Rel-18): ~50% acurácia (k=3, 780 perguntas).
- **Diagnóstico CPU**: resposta correta NÃO está nos trechos recuperados (0/100 no Rel-19).
- Com índice Rel-18 (correto): **68% acurácia** (k=3, 100 perguntas) — +18 pp.
- Teto: 47% das respostas existem no corpus Rel-18; OR retrieval encontra 32% dessas (15/47) com k=20.
- Gargalo imediato: **corpus/recuperação**, não modelo. Próximos: reranker cross-encoder, CoT/few-shot, modelo maior (precisa GPU).

### 2026-12-01 — Mutação N3 `eval/candidate_pipeline.py` (TelcoRetrieve)
- **107/107 mortos (100%)**, meta 80% atingida. Suíte 107 testes + 1 skip.
- Último sobrevivente era `last = len(tokens) + width` em `focus()`; teste `test_focus_last_start_is_exact_tail_window` mata (verificado isolado: `AssertionError: 15 != 20`).
- Evidência: `docs/mutacao/2026-12-01-operador-v4.md`.

### 2026-12-05 — Acurácia dev com Rel-18 (release correta)
- Baseline k=3: **68%** (100 perguntas, Gemma 3n E4B-it, CPU).
- Ainda abaixo do piso 80% para top 10.
- Próximos para GPU: acurácia completa 780 perguntas, modelo maior (Qwen2.5 7B/14B), reranker cross-encoder, CoT/few-shot.

---

## Portões do Davi (não tocar — só ele executa)

1. **Conta/inscrição no DoraHacks** (Gnome Tavern Hackathon / Gno.land)
2. **Aceite de regras** da competição
3. **Faucet Onyx** — resolver captcha e obter ≥1.005.000 ugnot no endereço `g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg`
4. **Deploy Onyx** — executar `scripts/deploy_onyx.sh` após confirmar saldo (comando guardado, requer digitação de `DEPLOY LOTBOOK ONYX`)
5. **Envio/submissão** final na plataforma

---

## Comandos de validação local (rodar antes de dizer "pronto")

```bash
# Testes Python (129 testes)
cd /home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern
python -m pytest tests/ -v

# Testes Gno (34 testes)
OMP_NUM_THREADS=4 ./scripts/test.sh

# Sintaxe shell scripts
bash -n scripts/deploy_onyx.sh
bash -n scripts/request_faucet.sh
bash -n scripts/test.sh
bash -n scripts/check_commit_msg.py

# Mutação check_ledger.py
python3 /home/davi/Work/Brain/Tools/Mutacao.py --cmd "python -m pytest tests/test_check_ledger.py -q --tb=no" --files scripts/check_ledger.py --max 30 --seed 1

# Mutação check_commit_msg.py
python3 /home/davi/Work/Brain/Tools/Mutacao.py --cmd "python -m pytest tests/test_check_commit_msg.py -q --tb=no" --files scripts/check_commit_msg.py --max 30 --seed 1

# Gate check completo
python3 scripts/gate_check.py --full --root .
```