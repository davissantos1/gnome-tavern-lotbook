---
construtor: codex
revisor: claude
marco: post-rules-local-candidate
data: 2026-12-11
modo: read-only independent review
---
# Claude review — post-rules local candidate, round 6

- Date: 2026-12-11
- Reviewer: Claude via `Brain/Tools/Claude_Ask.sh` (read-only)
- Scope: complete current uncommitted candidate diff, official requirements as recorded locally, tests, setup, security and deployment safety.
- Verdict: **PASS for the current local candidate**, with low-severity findings F1–F7. This is not a release approval and says nothing about prize competitiveness.

## Reviewer evidence

- Python: 187 tests passed; Gno: 56 tests passed on Gno v1.8.1.
- Lint, security scan and `git diff --check` passed.
- N3 gate had one failure: archived critical/high REV-08 remains open.
- CI had not run. No Onyx or mainnet deployment, public repository, demo or submission existed.
- Onyx funds were unverified after an RPC timeout. The real mainnet simulation reached RPC but returned `UnknownAddressError` because the deployer account does not exist.

## Findings and implementation follow-up

| Finding | Severity | Follow-up |
|---|---|---|
| F1: CI Semgrep 1.189.0 differed from the local 1.185.0 result; rule packs were live. | Low | Pin CI to 1.185.0 to match the measured local version; document that registry packs remain live and unpinned. |
| F2: successful funded-account simulation output had not been observed; mainnet parser expects `HEIGHT: 0` and no `TX HASH`. | Low | Explicitly record the unverified format assumption; parser remains fail-closed pending a funded account. |
| F3: old pre-deploy review used stale test count and implementation annotations implied Claude authorship. | Low | Label old totals as dated snapshots; distinguish original reviewer text from implementation-agent status/follow-up annotations and remove unsupported authorship claims. |
| F4: no current realm mutation score. | Low | `make mutation` on 2026-12-11: 201/215 killed (93.5%), 14 survived, 19 invalid; threshold is 80%. Survivors and command are recorded in `docs/STATUS.md`. |
| F5: `STATUS_COMP.md` next step omitted mainnet, repository and demo. | Nit | Replaced with the complete REV-08 release sequence. |
| F6: Onyx deploy script redundantly requested a typed balance and mishandled leading-zero decimal values. | Nit | Removed the redundant prompt; the RPC value is authoritative. Regression tests cover low RPC funds and broadcast confirmation. |
| F7: CI checkout was shallow and official references repeated. | Nit | Added `fetch-depth: 0` to CI and removed duplicate links. |

## Release blockers

REV-08 remains open until deployment and release evidence exist. Onyx funds and deployment are unverified; no mainnet deployer account/funds exist; no funded mainnet simulation has been observed; repository, demo and DoraHacks build are absent; CI has not run. Recheck current event rules and eligibility before release. A new independent Claude review is required after the follow-up edits.
