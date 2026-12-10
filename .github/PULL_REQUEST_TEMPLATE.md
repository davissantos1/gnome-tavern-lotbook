## What & why

_Short description of the change and the reason for it._

## Checklist

- [ ] Tests added/updated and passing locally (`make test`)
- [ ] `make lint` and `make fmt` clean
- [ ] No secrets, keys, or credentials in the diff
- [ ] New dependencies reviewed (maintenance, license, supply-chain risk)
- [ ] Docs / ADR updated if the change is significant
- [ ] Cost impact considered (infra, API/token, complexity, lock-in)
- [ ] TDD: o teste foi escrito antes e falhou pelo motivo certo (commit separado em bug fix)
- [ ] `make security` limpo (segredos, SAST, dependências)
- [ ] `docs/risk-register.md` e `docs/threat-model.md` atualizados se mudou dado, hardware, fornecedor ou fronteira
- [ ] Revisão cruzada arquivada em `docs/reviews/` (N2+ por release, N3 por marco)
- [ ] `docs/STATUS.md` só com afirmações que têm comando e data
- [ ] Nada irreversível (envio, publicação, instalação) sem o Davi
