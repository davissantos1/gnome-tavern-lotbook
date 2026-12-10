# Security Policy

## Reporting a vulnerability

Report suspected vulnerabilities privately to the maintainer. Do **not** open a
public issue for security problems. Expect an acknowledgement within a few days.

## Baseline expectations for this repository

- **Secrets never enter the repo.** Use environment variables or a secrets
  manager. `.env` files are git-ignored; commit a `.env.example` with dummy values.
- **Dependencies are pinned and audited.** Lockfiles are committed. CI runs a
  dependency audit (see `.github/workflows/security.yml`); review alerts promptly.
- **Input is untrusted.** Validate and sanitize all external input (user data,
  network responses, files, environment).
- **Least privilege.** Tokens, IAM roles, and service accounts get the minimum
  scope needed. Prefer short-lived credentials.
- **Transport security.** All network calls use TLS. No secrets in URLs or logs.
- **Dependency provenance.** Prefer well-maintained libraries; review new
  dependencies before adding them (supply-chain risk).

## Validação contínua

Resumo; o protocolo completo está em `docs/protocolo/02_Seguranca.md`.

- **A cada commit:** gitleaks no staged, regra TDD, hooks do pre-commit.
- **A cada PR:** `make security` (segredos, SAST com semgrep, auditoria de dependências), SBOM nas releases.
- **A cada marco (N2+):** skill `seguranca` em rodada; revisão cruzada.
- **Antes do release e a cada 90 dias (N2+):** auditoria completa, modelo de ameaças e registro de riscos revisados, rotação de credenciais.

## Before each release

- [ ] Dependency audit clean (or exceptions documented)
- [ ] No secrets in git history (`git log -p` spot check / secret scanner clean)
- [ ] Authn/authz paths covered by tests
- [ ] Error messages don't leak internal detail
