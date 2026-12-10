# Commits semânticos e documentação

Dois objetivos: o histórico conta o que mudou e por quê (e alimenta changelog e versão), e o conhecimento do projeto vive em arquivos versionados, não na cabeça de uma IA. Vale para todos os níveis; o que muda é a profundidade.

## 1. Commits semânticos (Conventional Commits)

Formato: `tipo(escopo): descrição`

- **Tipo** (obrigatório): `feat` funcionalidade nova; `fix` correção de bug; `docs` só documentação; `test` só testes; `refactor` muda estrutura sem mudar comportamento; `perf` desempenho; `build` empacotamento e dependências; `ci` pipeline; `chore` manutenção sem efeito no produto; `style` formatação; `revert` desfaz commit.
- **Escopo** (opcional): módulo ou área em minúsculas, como `sse`, `api`, `gate`.
- **Descrição**: imperativo no presente ("add", "fix"), minúscula, sem ponto final, em inglês, no máximo 72 caracteres na primeira linha. Diga o efeito, não o arquivo ("fix SSE cursor", não "change sse.py").
- **Corpo** (opcional): depois de uma linha em branco. Explica o porquê, a evidência (comando, número) e o risco. Não repete o diff.
- **Mudança que quebra contrato**: `!` depois do tipo/escopo (`feat(api)!: remove v0 route`) e rodapé `BREAKING CHANGE: ...`.
- **Rodapé**: `Co-Authored-By:` da IA que escreveu, `Refs: ADR-005` ou número de issue quando houver.

Exemplos:

```
fix(sse): end the stream when the session expires

The token expired but the stream kept delivering telemetry (REV-04).
Teste: tests/review_m4/test_m4_sse.py::test_stream_encerra_quando_a_sessao_expira

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

### Regras de ciclo (ligam o commit ao TDD)

1. **Bug**: o primeiro commit é `test:` que reproduz (pode ser `xfail(strict)`); o seguinte é `fix:` e remove o `xfail`.
2. **Um passo por commit**, reversível. Refatoração vai em `refactor:` separado e não mistura com `feat`/`fix`.
3. `NO_TEST_REASON` só em `refactor`, `docs`, `style`, `chore`, `build`, `ci`; nunca em `feat` e `fix`.
4. `feat` aumenta a versão menor, `fix` a de correção, `!`/`BREAKING CHANGE` a maior (SemVer).
5. Em monorepo, o escopo pode ser o subprojeto (`fix(truck): ...`). `Commit_Work.py` deve gerar mensagens neste formato.
6. Nunca reescrever histórico publicado para "arrumar" mensagem; erro de formato se corrige no próximo commit.

### Como é aplicado

- Hook `commit-msg` do pre-commit roda `scripts/check_commit_msg.py` e recusa mensagem fora do padrão. Instalação: `make hooks` (instala os hooks `pre-commit`, `commit-msg` e `pre-push`).
- Isentos: `Merge ...`, `Revert "..."` automático do git, `fixup!`, `squash!`, `amend!`.
- Em PR, o título segue o mesmo formato (squash merge usa o título como commit).

## 2. Documentação

Modelos prontos e formatados em `docs/templates/` (README, CHANGELOG, ADR, runbook, postmortem, release notes e `gitmessage.txt`).

Princípio: **documentar o que não dá para ler no código** (decisão, motivo, risco, evidência, operação) e deixar o resto aos testes e nomes claros. Toda doc tem dono, data e fica no repositório. Doc que cita arquivo só cita o que existe e está acessível.

| Documento | Para quê | Quando atualizar | N0 | N1 | N2 | N3 |
|---|---|---|---|---|---|---|
| `README.md` | O que é, como rodar, testar e publicar em 5 minutos | A cada mudança de uso | F | F | F | F |
| `QUALIDADE.md` | Nível, motivo, responsáveis, portões humanos | Mudança de escopo ou risco | F | F | F | F |
| `CHANGELOG.md` | O que mudou por versão (Keep a Changelog), derivado dos commits `feat`/`fix`/`!` | A cada release | | | F | F |
| `docs/spec.md` | Problema, usuários, critérios de aceite mensuráveis | Antes de codar; revisar a cada marco | | F | F | F |
| `docs/adr/NNNN-titulo.md` | Decisão grande: contexto, opções, escolha, consequências | Ao decidir; nunca apagar, só marcar "substituída" | | | F | F |
| `docs/risk-register.md` | Riscos, dono, mitigação, data de revisão | Revisão a cada 180 dias (N2) ou 90 (N3) | | | F | F |
| `docs/threat-model.md` | Ativos, fronteiras, abusos, controles | Mudança de arquitetura | | | F | F |
| `docs/STATUS.md` | Estado atual com evidência (comando, data, saída) | A cada marco e handoff | | F | F | F |
| `docs/reviews/` e `docs/retro/` | Revisões cruzadas e retrospectivas | A cada marco e mês | | | F | F |
| `docs/runbook.md` | Operação: subir, monitorar, reverter, incidente, contatos | Antes do primeiro uso real | | | | F |
| `SECURITY.md` | Como reportar vulnerabilidade, escopo | Raro | F | F | F | F |

F = obrigatório (o gate cobra o que já está nas listas de `00_Niveis_E_Gates.md`; os demais são prática do protocolo).

### Como escrever

- **Inglês simples e direto** (ver `09_Idioma_E_Qualidade_De_Codigo.md`); frases curtas, sem expressões idiomáticas. Conteúdo para usuário final em português fica em arquivos de conteúdo/i18n.
- Afirmação de estado leva evidência: comando, data e resultado, ou a marca `[SIMULADO]`/`[NÃO MEDIDO]`.
- Um assunto por arquivo, título que diga o conteúdo, links relativos entre documentos.
- Docstring só onde o contrato não é óbvio (API pública, invariantes, unidades). Comentário explica o porquê, nunca repete o código.
- Mudou comportamento, mudou a doc **no mesmo commit** (ou no PR). Doc desatualizada é bug de severidade média.

### Fluxo de changelog e versão

1. Commits semânticos acumulam na branch principal.
2. No release, listar `feat`, `fix`, `perf` e `!` desde a última tag em `CHANGELOG.md` sob `## [X.Y.Z] - AAAA-MM-DD`.
3. Subir versão conforme o maior tipo da lista (regra 4 acima) e criar a tag `vX.Y.Z`.

## 3. Memória e handoff

Decisão durável vai para ADR e AI Memory; o estado de trabalho para `docs/STATUS.md`. Ao encerrar ou trocar de IA, o handoff cita commits (hash e mensagem semântica), testes que passam e o próximo passo.
