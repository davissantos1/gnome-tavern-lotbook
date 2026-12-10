# Fluxo de desenvolvimento

Cada etapa tem uma IA responsável, um artefato e um critério de saída. A regra central: **quem escreve o teste, quem implementa e quem revisa devem ser IAs diferentes** nos níveis N2 e N3. Em N0 e N1 uma IA só pode fazer tudo.

## Etapas

| # | Etapa | IA (padrão) | Artefato | Critério de saída |
|---|---|---|---|---|
| 1 | **Planejamento**: problema, usuários, restrições, critérios de aceite mensuráveis, classificação de nível | Modelo de ponta (Claude Opus/Fable, ou o melhor disponível). Nunca modelo barato aqui | `docs/spec.md`, `QUALIDADE.md`, ADR das decisões grandes | Cada critério de aceite tem número, comando ou exemplo verificável |
| 2 | **Riscos e conformidade**: LGPD, ANATEL, setoriais, ToS, licenças | Modelo de ponta + pesquisa em fonte primária | `docs/risk-register.md` | Nenhum risco alto sem dono e mitigação; ver `03_Riscos_Regulatorios.md` |
| 3 | **Modelo de ameaças** | Modelo de ponta | `docs/threat-model.md` | Ativos, fronteiras, abusos e controles listados |
| 4 | **Testes primeiro (vermelho)**: transformar cada critério em teste que falha | IA B (diferente da que implementará) | `tests/`, vetores de ouro da fonte primária | Todos falham pelo motivo certo |
| 5 | **Implementação (verde)** | IA A (Codex em código pesado; OpenCode em código simples) | `src/` | Testes passam, sem tocar nos testes |
| 6 | **Refatoração** | IA A, depois do verde, em passos pequenos | commits `refactor:` | Testes continuam verdes; sem mudança de comportamento |
| 7 | **Revisão cruzada** | IA de outra família que a A (agy/Argon, ou Claude) | `docs/reviews/AAAA-MM-DD_<marco>.md` e testes `xfail(strict)` | Achados com severidade, arquivo:linha e teste que os prova |
| 8 | **Correção dos achados** | IA A | commits `fix:` | Todos os `xfail` viram regressão normal |
| 9 | **Segurança do marco** | skill `seguranca` (rodada) | relatório `SEC-xx` em `docs/reviews/` | Nenhum achado crítico ou alto aberto |
| 10 | **Integração e CD**: CI verde, release com SBOM, deploy em staging | Automático (GitHub Actions) | tag `vX.Y.Z`, `CHANGELOG.md` | Pipeline verde, evidência de smoke em staging |
| 11 | **Rodada fria (N3)**: IA que não viu o histórico tenta reprovar | IA C, só com repositório e critérios | `docs/reviews/..._fria.md` | Tudo que achar entra no registro, mesmo se descartado |
| 12 | **Portão humano** | Davi | decisão registrada | Aprovação explícita para envio, publicação, instalação |
| 13 | **Retrospectiva e melhoria** | Claude | `docs/retro/AAAA-MM-DD.md`, mudanças no modelo | Cada falha gerou teste, gate ou ajuste do modelo |

## Escolha de IA por tarefa

| Tarefa | Primeira escolha | Motivo |
|---|---|---|
| Planejamento, arquitetura, riscos, crítica, writeup | Claude de ponta | Raciocínio é onde o custo rende |
| Implementação pesada, solvers, decodificadores | Codex | Código longo com verificação |
| Segunda opinião e revisão independente | agy / Argon | Família diferente da que implementou |
| Rascunho, boilerplate, testes mecânicos, varreduras, N0/N1 | OpenCode (NIM, modelos free) | Custo zero ou baixo |
| Leitura interativa extra | Freebuff | Sem custo, quando o Davi está na sessão |
| Tudo que um script resolve | Script (`gate_check.py`, ruff, gitleaks, semgrep) | Determinístico não gasta modelo |

Ordem de custo: determinístico, OpenCode, Codex/agy, Claude de ponta. Subir só quando a etapa exigir.

## Regras de ouro do fluxo

1. **TDD sempre.** Nenhum comportamento novo sem teste vermelho antes. Nunca apagar ou afrouxar teste para passar. Em correção de bug, o primeiro commit é o teste que reproduz.
2. **Commits pequenos e reversíveis**, um passo por commit, mensagem específica. Nada de lote de coisas não relacionadas.
3. **Refatoração constante**: depois de cada verde, uma passada de limpeza (nomes, duplicação, módulo com duas responsabilidades). Dívida técnica anotada em `docs/retro/` não passa de uma retro sem dono.
4. **Planejar com o melhor modelo, executar com o suficiente.** Plano ruim custa muitas voltas de execução.
5. **Registro de evidência**: nada é "pronto" ou "validado" sem comando, data e saída. Número simulado leva `[SIMULADO]`; não medido leva `[NÃO MEDIDO]`.
6. **Modos separados**: `dry_run`, `simulado` e `real` nunca compartilham ledger, banco ou contador. Teste automático falha se o ledger real tiver origem `fixture`.
7. **Portões humanos** valem para o irreversível. A IA entrega o pacote e o checklist; o Davi aceita regras e envia.
8. **Handoff**: ao trocar de IA ou encerrar, registrar estado, decisões, falhas e próximo passo na AI Memory e em `docs/STATUS.md`.
