# Working agreement (AI assistants & humans)

This file is the standing contract for how work is done in this repo. Claude Code
reads `AGENTS.md` automatically.

## Protocolo de qualidade (obrigatório, ver `docs/protocolo/`)

1. **Nível**: `QUALIDADE.md` declara N0 a N3; o nível decide os gates (`docs/protocolo/00_Niveis_E_Gates.md`). Rode `python3 scripts/gate_check.py --full` para ver a situação. Em dúvida, suba um nível.
2. **TDD sempre**: teste vermelho antes do código; nunca apagar ou afrouxar teste para passar; bug começa por teste que o reproduz.
3. **Segurança a cada commit e globalmente**: `pre-commit` (segredos, TDD) em todo commit; `make security` no CI; skill `seguranca` em rodada a cada marco e auditoria completa antes do release (`docs/protocolo/02_Seguranca.md`).
4. **Riscos e conformidade** (LGPD, ANATEL, ToS, licenças): triagem no início e revisão periódica em `docs/risk-register.md` (`docs/protocolo/03_Riscos_Regulatorios.md`).
5. **Fluxo com uma IA por etapa** e planejamento sempre com modelo de ponta (`docs/protocolo/01_Fluxo_Desenvolvimento.md`).
6. **Revisão cruzada** por IA de outra família, que não corrige: escreve testes `xfail` que provam o achado (`docs/protocolo/04_Revisao_Cruzada.md`).
7. **Refatoração constante** após cada verde, em commits separados (`refactor:`).
8. **Evidência**: nada é "pronto" ou "validado" sem comando e data; simulado e não medido recebem rótulo (`docs/STATUS.md`).
9. **Git + GitHub obrigatórios**: remoto privado, commit por passo, nunca reescrever histórico, nunca commitar segredo.
10. **Memória**: consultar a AI Memory antes de trabalho substancial; gravar decisões, falhas e handoff com caminho da fonte (`docs/protocolo/05_Melhoria_Continua_E_Memoria.md`).
11. **Melhoria contínua**: toda falha vira teste, gate ou mudança no modelo; retrospectiva em `docs/retro/`.
12. **Portão humano** para envio, publicação, pagamento, inscrição e instalação em campo: só o Davi.

## Always

- **Test.** Run the test suite for any change that touches behavior. No task is
  "done" until tests pass. Add tests for new behavior and regression tests for fixes.
- **Keep CI/CD working.** Every project has CI. Add `cd.yml` only when deployment
  can run safely without an owner-held wallet or irreversible human signature. For
  blockchain deployments, keep signing manual and owner-gated through the documented
  release scripts; never place the wallet key in CI. Changes that affect build,
  test, or deploy must keep the pipeline green and update workflows and `make`
  targets alongside the code. This repository uses hosted `ubuntu-latest` runners
  to reduce the exposure of running public pull-request code on a self-hosted host.
- **Commit often.** Small, logical, reversible commits with clear messages. Don't
  batch unrelated changes. Commit when asked, and at natural checkpoints.
- **Keep it modular.** Clear module boundaries, explicit interfaces, low coupling.
  Split a file/module when it grows a second responsibility.
- **Security first.** No secrets in the repo or logs. Validate external input.
  Least-privilege credentials. Review new dependencies before adding them.
- **Cost analysis before recommending.** Any new tool, service, library, hosting
  choice, or architecture comes with a short cost read across four axes:
  1. Cloud / infra spend (monthly $)
  2. API / token cost (model choice, tokens per call, expected volume)
  3. Dev time & complexity (effort, maintenance, added dependencies)
  4. Vendor lock-in (switching cost, portability)

- **Optimize LLM usage (projects that call an LLM).** Follow the lever order in
  `docs/llm-cost-optimization.md`: prompt caching and input hygiene, then `effort`,
  then model choice — in that order. Route requests by task class via
  `config/model-routing.yml` and switch models automatically when the eval shows a
  benefit: cheaper tier per class where it holds the quality bar, dynamic
  escalation to a stronger model on a failed check, server-side refusal fallback
  always on for `claude-opus-5` / `claude-fable-5`. Judge cost per completed task,
  not per token. Never flip a model tier without `make eval` evidence; never switch
  models mid-conversation (breaks the cache). Log `response.usage` per call.

## Working efficiently (assistant token budget)

Session tokens are a real cost. Most of the spend is *input* — the context
replayed every turn — so the levers that matter are about context size, not
speed. See `docs/agent-usage.md` for the reasoning; the rules:

- **Model policy.** Default session model is **Sonnet** (see `.claude/settings.json`).
  Switch to **Opus** for the low-token, high-leverage moments — initial
  architecture, ambiguous or large refactors, debugging that has gone in
  circles, a plan-mode pass on a non-trivial feature — then switch back to
  Sonnet to execute. Don't run execution-heavy sessions on Opus (that context
  is large and replayed every turn — where the premium actually bites), and
  don't reach for Fable 5 unless the reasoning is genuinely brutal.
- **Plan before executing** non-trivial work. A wrong approach costs many
  execution turns of rework, each replaying a bigger context.
- **Keep context tight.** Targeted reads over whole-file / whole-directory
  sweeps; don't re-read what's already in context; batch independent tool calls
  into one turn.
- **Subagents aren't free.** Each spawn starts cold and re-derives context.
  Use one only when work genuinely fans out across many files; handle
  "thorough, multi-part" tasks inline.
- **`make eval` and `/code-review ultra` spend real API money.** `make eval` is
  gated to prompt/routing changes in CI — don't run it locally on every change.

## Repository defaults

- **Remote repos are private by default.** Opening a repo up is a deliberate,
  explicit decision.
- **License is proprietary / all-rights-reserved by default.** Add an OSI license
  (MIT, Apache-2.0, GPL-3.0) only when deliberately open-sourcing a specific project.
- **`main` is protected in spirit:** green CI before merge, linear history.

## Quality guidelines

- Prefer clarity over cleverness; match surrounding style.
- Handle errors explicitly; fail loud in dev, degrade gracefully in prod.
- Document non-obvious decisions in `docs/adr/`.
- Keep dependencies few and well-maintained.
