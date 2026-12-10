# Ferramentas próprias

Investir tempo em fluxo e ferramenta é parte do trabalho, não desvio. Regra: **se uma etapa se repete em dois projetos, vira ferramenta**.

## O que já temos

| Ferramenta | Faz |
|---|---|
| `scripts/gate_check.py` | Gate determinístico por nível (commit, push, PR) |
| `Brain/Tools/Commit_Work.py` | Agrupa commits do Work, recusa binários e segredos |
| `Brain/Tools/Smoke_Test.py` | Verifica imports e diretórios após mudança estrutural |
| `Brain/Tools/Codex_Ask.sh`, `Claude_Ask.sh`, `Agy_Ask.sh`, `Opencode_Ask.sh` | Ponte entre IAs para a revisão cruzada |
| `Brain/Tools/Humanize_Check.sh` | Checagem de texto longo antes de entregar |
| `Brain/Rotinas/Operador/` | OpenCode como executor contínuo; `escalar-listar` mostra o que ele não conseguiu |
| `Brain/Rotinas/Melhoria_Continua/` | Auditoria semanal de deriva em todos os projetos |
| AI Memory | Memória compartilhada entre IAs |
| Skills `seguranca`, `auditor`, `tdd`, `sdd-2`, `professor` | Rodadas de segurança, revisão, TDD, especificação |

## Ferramentas do protocolo (construídas em 24/11/2026, todas com testes)

| # | Ferramenta | Faz | Uso |
|---|---|---|---|
| 1 | `Brain/Tools/Revisao_Cruzada.sh` | Pacote limpo do git (sem `.env`, sem notas do construtor), varrido com gitleaks, enviado a IA de outra família; salva `docs/reviews/AAAA-MM-DD_marco_revisor.md` com achados ABERTOS | `make review CONSTRUTOR=codex REVISOR=agy MARCO=m1` |
| 2 | `Brain/Tools/Replica_Juiz.py` | Reproduz score oficial conhecido (`docs/juiz.json`) e grava `docs/juiz_replica.json`; o gate lê | `make juiz` |
| 3 | `scripts/check_ledger.py` | Falha se ledger em modo real tiver `fixture`, `dry_run`, simulado ou mock; o gate chama em `tipo: competicao` | automático no gate |
| 4 | `Brain/Tools/Mutacao.py` + `Mutacao_Noite.sh` | Mutation testing em Python sem dependências, meta 80% (módulos em `docs/criticos.txt`) | `make mutation` |
| 5 | `Brain/Tools/Rodada_Fria.sh` | Revisão sem histórico, status nem revisões anteriores | `make review FRIA=--fria ...` |
| 6 | `Brain/Tools/Dossie_Conformidade.py` | Varre o código atrás de sinais de LGPD, ANATEL, veículo, pagamento, ToS etc. e sugere linhas do risk-register | `make dossie` |
| 7 | `Brain/Rotinas/Melhoria_Continua/auditar_projetos.py` | Relatório e painel HTML de nível, falhas e avisos de todos os projetos | timer semanal |

Limites honestos: a mutação só cobre Python (outras linguagens precisam de ferramenta própria); o dossiê é heurística por palavras-chave; a revisão cruzada é tão boa quanto o revisor, e a triagem do planejador continua obrigatória.

## Critério para construir

1. Evita uma falha que já aconteceu ou barateia um passo manual repetido.
2. Determinístico sempre que possível (não gasta modelo).
3. Testado como qualquer N1 e versionado no Brain.
4. Uma frase no `Brain/Rotinas/Auto_Melhoria/BACKLOG.md` antes de começar; instalação de MCP ou serviço novo só com aprovação do Davi.

## Tempo reservado

Reservar uma fração fixa do esforço semanal para ferramenta e modelo (sugestão: um bloco por semana, na cota ociosa da noite), com meta de fechar um item do backlog por semana. A retro mensal revisa a ordem.
