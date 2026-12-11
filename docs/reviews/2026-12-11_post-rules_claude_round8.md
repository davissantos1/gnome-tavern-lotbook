---
construtor: codex
revisor: claude
marco: post-rules-deploy-safety-and-release-plan
data: 2026-12-11
modo: read-only independent review
---
# Claude review — post-rules candidate, round 8

## Verdict

**FAIL.** Findings F1 and F2 were blockers for correctness and eligibility timing. F3–F7 were documentation, reproducibility, or test-coverage findings. F8 was optional follow-up. This review does not approve deployment or release.

## Findings and resolution

| Finding | Severity | Resolution / remaining evidence |
|---|---|---|
| F1: Simulation parser matched literal `HEIGHT: 0`, but Gno documents variable whitespace such as `HEIGHT:     0`; tests used an unrealistic fixture. | Medium | Replaced the literal match with a whitespace-tolerant expression and required an empty `TX HASH` field. Updated the fixture to include padded fields and trailing whitespace. Targeted mainnet tests cover it; full suite still needs rerun. |
| F2: Release instructions placed mainnet deploy before DoraHacks submission, missing the final GNOT funding-screen cutoff. | Medium | Reordered to submit the Onyx build, repository, and demo early enough for GPAS/initial screening by 2026-12-16 01:00 UTC. If selected/funded, deploy mainnet and edit the existing build Details before 2026-12-18 01:00 UTC. If not funded, independent GNOT is still required. |
| F3: The Davi-gate status said the current Claude PASS predated the mainnet update, although round 6 was post-update. | Low | Current status now records the actual round 6–8 verdict history and makes clear round 8 failed; a new PASS is still required. |
| F4: Research notes claimed edits were being reconciled and a historical 2026-12-07 test snapshot was not labeled as historical. | Low | Updated the current state and marked the old section as a historical snapshot superseded by `docs/STATUS.md`. |
| F5: Full records for rounds 1–5 were absent from the project archive. | Low | Full transcripts were not recoverable into the project record. Current status labels their verdicts as summarized history and preserves archived records for later rounds; no transcript details are inferred. |
| F6: Mainnet broadcast used a large generic `-max-deposit` cap, and tests omitted malformed gas/deposit values, missing `OK!`, failed fresh-balance checks, and a package path appearing during fresh recheck. | Medium | Broadcast now caps `-max-deposit` at the simulated storage fee. Added targeted regressions for the listed parsing/recheck failures. Targeted tests passed 15/15; full suite remains to be rerun. |
| F7: Official-reference list duplicated pages already cited in the rules body. | Nit | Removed the repeated event/deployment/gas references while retaining each primary source at its use site. |
| F8: Fourteen surviving realm mutants included money/boundary comparisons that could merit tests. | Nit, optional | Existing 201/215 mutation evidence remains dated; targeted new contract tests were not part of this round. Decide whether those survivors expose reachable behavior before release; mutation result alone is not contest performance. |

## Validation reported in round 8

- Python suite: 187 tests passed.
- Gno suite: 56 tests passed.
- Lint and security checks exited 0.
- Full gate reported only archived critical/high REV-08 open.
- `git diff --check` passed.
- Targeted regression suite after F1/F6 changes: 15/15 passed. Full suite and gate must be rerun on the complete round-8 candidate.

## Remaining blockers

REV-08 remains open pending deployment and release evidence. Onyx balance is unverified; the mainnet deployer has no account/funds and a funded simulation has not been observed. CI, a new Claude review, fresh rules/eligibility check before release, and the optional mutation-survivor decision remain outstanding. The current local candidate is **not approved for release**.
