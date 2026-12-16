# Níveis e gates

Todo projeto declara um nível em `QUALIDADE.md`. O nível decide quais gates reprovam o commit, o push, o PR e o release. **Git e GitHub valem para todos os níveis, inclusive N0.**

## Matriz de gates

Legenda: **F** = reprova (obrigatório), **A** = aviso, **-** = não exigido.

| Gate | N0 Vitrine | N1 Interno | N2 Produto / envio externo | N3 Crítico |
|---|---|---|---|---|
| Git + remoto GitHub privado, `main` protegido | F | F | F | F |
| `QUALIDADE.md`, `AGENTS.md`, `SECURITY.md`, `.ai-memory.toml` | F | F | F | F |
| Segredos: gitleaks no staged (commit) e no histórico (CI) | F | F | F | F |
| CI verde antes do merge | A | F | F | F |
| TDD: código de produção só muda junto com teste | - | A | F | F |
| Suíte de testes da regra de negócio | - | F | F | F |
| SAST (semgrep) + auditoria de dependências + SBOM | - | A | F | F |
| Modelo de ameaças (`docs/threat-model.md`) | - | - | F | F |
| Registro de riscos e conformidade, revisado a cada 180 dias | - | - | F | 90 dias |
| Revisão de segurança global (skill `seguranca`, auditoria completa) | - | - | antes do release | a cada marco e antes do release |
| Revisão cruzada arquivada (construtor ≠ revisor, famílias diferentes) | - | pontos de envio | 1 por release | 1 por marco, mais rodada fria |
| ADRs das decisões | - | - | A | F (≥2) |
| Fuzz/propriedades nas entradas externas | - | - | A | F |
| Mutation testing nos módulos críticos (meta ≥80% mortos) | - | - | - | F |
| `docs/STATUS.md` com evidência por afirmação | - | - | A | F |
| Modos `dry_run` / simulado / real separados | - | F onde há envio | F | F |
| Retrospectiva (`docs/retro/`) | - | - | a cada 70 dias | a cada 35 dias |
| Portão humano para o irreversível | F | F | F | F |

## Como classificar

Responder as quatro perguntas de `QUALIDADE.md`. Uma resposta alta em qualquer pergunta sobe o nível.

| Nível | Exemplos nossos |
|---|---|
| N0 | Videram_Site, Portfolio_Site, site De Lucca, landing pages |
| N1 | Rotina de e-mails, Social_Media, Book_AI, geradores, Operador |
| N2 | Pocket_Pet_App, anúncios e lojas, webhooks, qualquer coisa que cobre ou envie algo a terceiros |
| N3 | Truck_Telemetry, Volvo_Module_Tracker, competições com envio irreversível e prêmio |

## Onde cada gate roda

| Momento | O que roda | Como |
|---|---|---|
| A cada commit | segredos no staged, regra TDD, formatação | `pre-commit` → `gate_check.py --staged` |
| A cada push | TDD no intervalo, segredos no histórico | hook `pre-push` → `gate_check.py --push` |
| A cada PR | CI completo: lint, testes, SAST, dependências, SBOM e `gate_check.py --ci --run` | `.github/workflows/ci.yml`, `security.yml` |
| A cada marco (N2/N3) | revisão cruzada, `seguranca` em rodada, atualização de riscos | `docs/protocolo/04` |
| Antes do release | `seguranca` em auditoria completa, rodada fria (N3), checklist de lançamento | `docs/protocolo/02` |
| Semanal, todos os projetos | auditoria de deriva do gate e do modelo | `Brain/Rotinas/Melhoria_Continua/` |

Qualquer gate que falhe não se contorna apagando ou afrouxando teste, regra ou verificação. A única exceção prevista é `NO_TEST_REASON="motivo"` no commit (renomeação, formatação, mudança sem comportamento), que vira aviso e fica registrado.

O modo `--ci` executa os mesmos testes locais e gates de segurança de `--full --run`. Ele adia apenas achados críticos/altos marcados explicitamente `Gate: release`, que dependem de artefatos do release e não bloqueiam a integração de código. O gate local `--full` permanece estrito e continua reprovando esses achados até que a evidência real feche o achado; `--ci` não declara N3 de release aprovado.
