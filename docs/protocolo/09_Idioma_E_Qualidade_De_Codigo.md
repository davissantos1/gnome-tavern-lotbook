# Language and code quality standard

Applies to every project, every level (N0 to N3), new or adopted. This guide is written in Portuguese for the team, but **everything a project produces is in English**.

## 1. Language: English for everything

| Artifact | Language |
|---|---|
| Identifiers (variables, functions, classes, modules, files, folders, branches, tags) | English |
| Code comments, docstrings, log and error messages | English |
| Commit messages, PR titles and descriptions, issues | English |
| Documentation (`README`, `docs/`, ADRs, runbooks, risk register, reviews, retro, STATUS, CHANGELOG) | English |
| Tests (names, descriptions, fixtures, assertions messages) | English |
| API fields, database schema, config keys, environment variables | English |

Rules:

1. Write plain, direct English. Short sentences, no idioms; translation tools and non-native readers must be able to follow.
2. **Only exception:** content addressed to end users in a given market (UI copy, marketing text, legal notices, sent emails, official documents in Portuguese). It lives in localizable files (i18n resources or content folders), never in code identifiers, and the project's `QUALIDADE.md` states which languages the product speaks. Domain terms with no good translation (for example `CPF`, `MEI`, `LGPD`, `ANATEL`) keep their name and are explained once in a glossary (`docs/glossary.md`).
3. Do not rename existing projects in bulk. Adopted projects switch on touch: new and edited code, comments, docs and commits are English; legacy text is translated when the file is next changed. Track the remaining legacy in `docs/STATUS.md`.
4. Humanized-writing checks (`Humanize_Check.sh`) apply to long Portuguese deliverables for people, not to project docs.

## 2. Code quality standard

Code must follow the **idiomatic, market-standard conventions of its language** and the principles below. A reviewer (human or AI) rejects code that does not, and the cross-review checks it explicitly.

### Principles

- **KISS**: the simplest design that meets the acceptance criteria. Complexity needs a written reason (ADR).
- **YAGNI**: build only what a current criterion or test demands. No speculative parameters, hooks, layers or config.
- **DRY, with judgment**: remove real duplication of knowledge; do not merge code that only looks alike. Prefer duplication over a wrong abstraction.
- **SOLID** where it fits: single responsibility per module and function; depend on abstractions at boundaries (I/O, clock, network, database) so they can be faked in tests; open for extension through composition, not inheritance.
- **Clean Code**: intention-revealing names, small functions (one level of abstraction, usually under 30 lines), few parameters (three or fewer; group into a typed object beyond that), no flag arguments, no dead code, no commented-out code, no magic numbers (named constants with units), early returns instead of deep nesting, comments explain *why* not *what*.
- **Fail fast and explicit**: validate at the boundary, raise specific errors, never swallow exceptions, no silent defaults that hide missing data.
- **Pure core, effects at the edge**: business rules are pure and deterministic; time, randomness, files and network are injected.
- **Immutability by default**; shared mutable state needs justification.
- **Law of Demeter, composition over inheritance, tell don't ask.**

### Design patterns: use when the problem calls for it

Name the pattern in the docstring or ADR only when it is real. Common, useful ones: Strategy (swap algorithms), Adapter (wrap external APIs), Repository (data access boundary), Factory (construction with rules), Observer or event bus (decoupled notification), Builder (complex immutable objects), Decorator (cross-cutting behavior), State machine (explicit lifecycles). Avoid pattern for pattern's sake, deep hierarchies and singletons that hide global state.

### Language conventions (follow the community standard, enforce with tooling)

| Language | Style and naming | Tooling (must pass in `make lint`) |
|---|---|---|
| Python | PEP 8 and PEP 257; `snake_case` functions, `PascalCase` classes, `UPPER_SNAKE` constants; type hints on public APIs | `ruff` (lint and format), `mypy` or `pyright`, `pytest` |
| TypeScript/JavaScript | `camelCase` values, `PascalCase` types and components; `strict` mode on; no `any` without comment | `eslint`, `prettier`, `tsc --noEmit`, `vitest` or `jest` |
| Go | `gofmt`, effective Go, errors as values | `go vet`, `staticcheck`, `go test` |
| Rust | `rustfmt`, API guidelines | `clippy -D warnings`, `cargo test` |
| Shell | `shellcheck` clean, `set -euo pipefail`, quote variables | `shellcheck`, `shfmt` |
| SQL | lowercase snake_case, explicit columns, migrations versioned and reversible | migration linter |

Files and folders follow the language convention (Python and JS packages `snake_case` or `kebab-case` per ecosystem). The Work monorepo rule `Pascal_Snake_Case` applies only to top-level project folders.

### Definition of done for code

1. Tests written first and passing; behavior covered, edge cases and hostile input included.
2. Lint, format and type checks clean (`make lint`, `make typecheck`).
3. No new warnings, no `TODO` without an issue or ADR link, no dead code.
4. Public functions and modules have a one-line docstring in English when the name is not enough.
5. Complexity within limits (suggested: cyclomatic complexity 10 or less per function; flag above 15 in review).
6. Security checklist of `02_Seguranca.md` passed.

### How it is enforced

- Language, formatting and types by tooling in the pre-commit hook and CI (deterministic, no model cost).
- Principles (KISS, YAGNI, naming, patterns) by the cross-review: the reviewer prompt lists them, and a violation is a finding with `file:line`, evidence and a test or a concrete simplification.
- The planning model records pattern choices as ADRs when they are non-obvious; the refactoring step after each green looks for duplication, long functions, unclear names and speculative code.
