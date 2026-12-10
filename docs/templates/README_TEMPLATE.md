# Project Name

> One sentence: what it is and who it is for. Quality level: **N?** (see `QUALIDADE.md`).

## What it does

- Capability 1, one line.
- Capability 2.

Out of scope: what the project does **not** do.

## Quick start

```bash
git clone <repo-url> && cd <folder>
cp .env.example .env        # fill in; never commit .env
make setup                  # install dependencies
make test                   # run tests
make run                    # start locally
```

Prerequisites: language and version, tools (`gitleaks`, `pre-commit`), accounts or keys needed (stored in `pass`, never in the repo).

## Usage

Minimal input and output example:

```bash
command --example input
# expected output
```

## Layout

```
src/        source code
tests/      tests (written before the code)
docs/       spec, risks, ADRs, reviews, retro, runbook
scripts/    gate_check.py and project tools
```

## Quality

- Process and levels: `docs/protocolo/`.
- Language and code standard: `docs/protocolo/09_Idioma_E_Qualidade_De_Codigo.md`.
- Before committing: `make hooks` (once). Before opening a PR: `make gate`.
- Commits follow Conventional Commits (`docs/protocolo/08_Commits_E_Documentacao.md`).
- Current state and evidence: `docs/STATUS.md`.

## Security and privacy

Report vulnerabilities as described in `SECURITY.md`. Personal data handled: none | list (see `docs/risk-register.md`).

## License and contact

License: <MIT | proprietary>. Owner: <name>.
