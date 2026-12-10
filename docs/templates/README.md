# Templates de documentação

Templates are in English (project standard). Copie, renomeie e preencha. Nenhum fica na raiz de `docs/` para o gate não cobrar `<preencher>` de arquivo que o projeto ainda não precisa.

| Template | Copiar para | Quando |
|---|---|---|
| `README_TEMPLATE.md` | `README.md` | Todo projeto |
| `CHANGELOG_TEMPLATE.md` | `CHANGELOG.md` | N2+ (no primeiro release) |
| `ADR_TEMPLATE.md` | `docs/adr/ADR-NNN-titulo.md` | Decisão grande |
| `RUNBOOK_TEMPLATE.md` | `docs/runbook.md` | N3, antes do primeiro uso real |
| `POSTMORTEM_TEMPLATE.md` | `docs/retro/AAAA-MM-DD_incidente.md` | Após incidente |
| `RELEASE_NOTES_TEMPLATE.md` | corpo da release no GitHub | Cada tag |
| `gitmessage.txt` | `git config commit.template docs/templates/gitmessage.txt` | Ajuda a escrever o commit |

Spec, risco, ameaças, STATUS, revisão e retro já têm ficha em `docs/` e `docs/reviews|retro/TEMPLATE.md`.
