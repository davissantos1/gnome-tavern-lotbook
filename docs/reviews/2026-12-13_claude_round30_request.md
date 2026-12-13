---
construtor: Codex
revisor: Claude
marco: exact-smoke-candidate-round30
data: 2026-12-13
---
# Claude review request — Gnome Tavern — Round 30

Try to reject the exact current local candidate. This is a read-only technical,
package, and competition-rule review. Do not modify the candidate, access any
other project, use network/API calls, deploy, publish, contact DoraHacks, or
inspect Davi's private action file.

## Candidate identity

- Source repository HEAD: `6e6f84ec9c35dc68dd4d3efb759561790dc47936`.
- Exact review snapshot: `/var/tmp/gnome-smoke-final-5rqhhu9s`.
- Snapshot manifest: 115 files; expected sorted-manifest SHA-256
  `4e52b82255ca4d932343d8010f67d038febfdfcc0d099b2d69e397e2fe04a029`.
- Per-file source hashes are listed in
  `docs/reviews/2026-12-13_smoke_patch_source_map.txt` in the source repo.
- Codex rechecked the snapshot against that list on 2026-12-13: 115/115 files
  matched, with no missing, extra, or mismatched files. `DAVI_ACAO.md`, ignored
  caches/toolchains, credentials, and all other projects are excluded.
- The review snapshot has no `.git` directory. Do not claim a Git-history audit
  or a `git diff` check from that copy. If a Git-based command is necessary,
  explain the limitation and use a disposable copy only.

## Review work

1. Read the snapshot's `AGENTS.md`, `docs/spec.md`, `REGRAS_OFICIAIS.md`,
   `docs/risk-register.md`, `QUALIDADE.md`, `RESULTADO.md`, and `SUBMISSAO_CANDIDATA.md`.
2. Independently inspect the Gno contract, its boundary/property tests, shell
   deployment scripts, smoke harness, release gate, and package contents. Look
   for consensus/security defects, broken invariants, arithmetic/bounds issues,
   misleading claims, stale rules, missing reproducibility, and weaknesses a
   competition judge could penalize.
3. If the environment permits, rerun `make test` and `make lint` in the snapshot
   with the pinned Gno v1.8.1 toolchain at
   `/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern/.tmp/gno-toolchain`.
   Report the exact commands and outputs. Do not access ignored credentials.
4. Evaluate three verdicts separately:
   - local technical/package correctness;
   - evidence for prize competitiveness;
   - release/submission readiness under current rules.
5. Every finding must include severity, file and line, concrete evidence, a
   minimal correction, and a regression-test idea. Return `PASS` only when no
   blocking technical/package findings remain. Do not imply that a technical
   PASS proves prize competitiveness or authorizes release.

## Existing evidence to verify, not assume

The source status records fingerprint
`68bf3f1e0f4dd04df1a405d3202fe46006c33b5f2a0e37bc8efab7b4ea0d4a02`,
Python 219/219 and Gno 70/70 tests, local smoke 11 assertions, lint/security
success, and 247/256 valid mutation kills. Treat these as dated claims; verify
which ones your review can reproduce. The prior Muse Spark Round 29 review was
narrow and static. Claude has not reviewed this exact candidate.

The release gate is recorded as NOT READY: REV-08 remains open; there is no
Onyx/mainnet deployment, public repository, public demo, or owner-reviewed
eligibility/credential state. No official numeric score is recorded. Preserve
these distinctions in your verdict.
