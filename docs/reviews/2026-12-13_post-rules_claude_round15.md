# Claude cold review — Round 15 — 2026-12-13

construtor: Codex (review-copy assembly and triage)
revisor: Claude

Scope: isolated source review copy under `/home/davi/tmp/gnome-review-round15.JQpZ1g`. The copy was incorrectly assembled from the whole working directory. Claude reported that ignored private deployment credentials and generated caches were present. It did not print credential contents. The copy has been deleted; treat the deployer credential as exposed. This was not a safe exact-candidate review.

## Verdict

**FAIL** — the review copy contained private credentials, and one current test count was stale.

## Findings and disposition

- **High, credential exposure:** the isolated copy included ignored local deploy credentials. Removed the review copy and generated cache artifacts. No credential value is reproduced here. No transaction, deploy or key rotation occurred. Do not use the exposed deployer credential; prepare a replacement and review account/funding implications with the owner before deployment.
- **Medium, stale test count:** `PESQUISA_E_INSTRUCOES.md` reported 64 Gno tests. Corrected it to 65. The authoritative `make test` run on 2026-12-13 passed Python 211/211 and all 65 Gno tests under pinned Gno v1.8.1.
- **Round 14 URL-autolink concern:** Round 15 confirmed the configured pipeline does not enable GFM Linkify; raw URLs remain text. The exact default options are in the pinned local renderer source at `.tmp/gno-toolchain/src/gno.land/pkg/gnoweb/render_config.go`; explicit angle-bracket links and Markdown links are escaped by `escapeMarkdownText`.
- **Round 14 stale-copy findings:** the authoritative repository contains the 205/213 mutation report and archived Claude rounds 12/13. The Round-14 copy omitted them. Do not treat either review copy as a final release candidate.

## Review limitations

Claude ran Python 211 tests and inspected the report and contract logic. It did not run Gno tests, mutation tests, security scans or Git checks. The authoritative local Gno test run passed 65/65; mutation evidence is recorded in `docs/mutacao/2026-12-13-lotbook-round12.md`. A fresh review must use only tracked files plus a reviewed allowlist of current changes, and must exclude credentials, caches, toolchains and other generated private files.
