# Melhoria contínua, persistência e memória

Conhecimento que fica só na conversa se perde. Este protocolo transforma cada falha e cada acerto em algo que o próximo projeto herda automaticamente.

## Regra de ouro

**Toda falha gera uma de três coisas**, na ordem de preferência:
1. Um **teste** (regressão) no projeto onde aconteceu;
2. Um **gate** no `gate_check.py` (vale para todos os projetos);
3. Uma **mudança no modelo** (`Brain/Template`) ou nos protocolos.

Falha sem uma das três é falha que vai se repetir. O `Brain/Rotinas/Melhoria_Continua/Licoes.md` guarda o histórico (lição, origem, o que mudou).

## Memória (AI Memory)

1. Todo projeto tem `.ai-memory.toml` com `workspace` e `project` exatos. Chamadas de memória sempre passam os dois.
2. **Antes de trabalho substancial**: consultar a memória do projeto e checar o handoff contra os arquivos atuais. Memória é contexto histórico, não autoridade.
3. **Depois de cada marco**: gravar decisão, falha, verificação e próximo passo, com o caminho da fonte (ADR, revisão, commit). Nada de segredo ou `.env`.
4. **Ao trocar de IA ou encerrar**: handoff com estado, o que não foi medido e o que falta.
5. Decisões duráveis viram ADR em `docs/adr/`; a memória aponta para o ADR, não duplica.
6. Preferências e regras do Davi vão para a memória de usuário/feedback, com o motivo.

## Persistência das mudanças

- Git e GitHub obrigatórios: commit por passo concluído, remoto privado, `main` protegido, linear. Nunca reescrever histórico.
- Commit antes de operação destrutiva ou em lote (checkpoint).
- `CHANGELOG.md` por release; `docs/STATUS.md` com o estado e a evidência.
- Nada importante só em `/tmp`, só na conversa ou só no disco local sem commit.

## Ciclos

| Cadência | O que acontece | Onde fica |
|---|---|---|
| Por commit | Gates rápidos (segredos, TDD, lint) | pre-commit |
| Por marco | Revisão cruzada, `seguranca` em rodada, registro na memória | `docs/reviews/` |
| Por release | Auditoria completa, SBOM, checklist, changelog | releases |
| 35 dias (N3) / 70 dias (N2) | **Retrospectiva** `docs/retro/AAAA-MM-DD.md`: o que quebrou, o que pegou, o que automatizar, dívida técnica com dono | `docs/retro/` |
| Semanal (todos os projetos) | `auditar_projetos.py` roda o gate em modo relatório, aponta deriva do modelo e projetos sem nível | `Brain/Rotinas/Melhoria_Continua/` |
| Mensal | Revisão do próprio modelo: o que as retros pediram, o que mudou nas ferramentas e nas regras (LGPD, ANATEL, ToS), publicação de nova versão do `Brain/Template` | `Brain/Template/CHANGELOG.md` |

## Versão do modelo e adoção em projetos antigos

- O modelo tem versão em `Brain/Template/CHANGELOG.md`. Cada projeto registra em `QUALIDADE.md` qual versão adotou.
- Projeto novo: `scripts/new-project.sh`. Projeto antigo: `scripts/adopt-project.sh <dir> <nível>`, que **só adiciona o que falta**, nunca sobrescreve, e termina com `gate_check.py --report` para listar a lacuna.
- Lacunas viram backlog com dono. Não se refatora projeto antigo sem pedido; o relatório diz o que falta, a decisão de corrigir é do Davi.

## Refatoração constante

- Depois de cada verde (passo 6 do fluxo), uma passada de limpeza em passos pequenos, com testes verdes.
- Sinais para refatorar: arquivo com segunda responsabilidade, duplicação, função que não cabe numa tela, teste difícil de escrever (acoplamento).
- Dívida técnica entra em `docs/retro/` com dono e prazo. Dívida em N3 que passa por duas retros sem andar sobe para o Davi decidir.
- Refatoração nunca muda comportamento: mesmo conjunto de testes antes e depois, commit separado (`refactor:`).
