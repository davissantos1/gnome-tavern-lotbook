---
construtor: codex
revisor: claude
marco: post-rules-deploy-guard-round8-fixes
data: 2026-12-11
modo: read-only independent review
---
# Claude review — post-rules candidate, round 9

## Verdict

**FAIL (narrow).** No realm defect or unsafe broadcast path was found. Three required findings remain: stale candidate test count, stale research status, and a missing regression for a fresh balance that falls below the required amount. This review does not approve release.

## Required findings and resolution

| Finding | Severity | Resolution / evidence |
|---|---|---|
| R1: `SUBMISSAO_CANDIDATA.md:28` said 187 Python tests while current evidence is 192. | Low | Updated the candidate doc to 192 and the reproducible toolchain description. |
| R2: `PESQUISA_E_INSTRUCOES.md:5` said round-8 findings were being resolved and did not record round 9. | Low | Updated the current status with round-8 disposition, round-9 FAIL and the next review gate. |
| R3: fresh balance recheck did not test a sufficient initial balance dropping below the threshold immediately before broadcast. | Low–Medium | Added a regression where the fresh balance is `2748399ugnot`, one ugnot below the required `2748400ugnot`; it must refuse broadcast. Full shell test suite and Claude re-review are pending. |

## Optional findings and disposition

| Finding | Disposition |
|---|---|
| O1: `qpaths` parser failed to normalize CRLF/trailing whitespace. | Parser strips line-ending CR and trailing whitespace; regression covers both. |
| O2: RPC numeric fields could be interpreted as octal or overflow Bash arithmetic. | Normalize decimal integers explicitly, reject values longer than 16 digits and cap gas fee at 1,000,000 ugnot; regression covers leading zeroes and oversized inputs. |
| O3: transaction fee, exact balance boundary, wrong confirmation, missing hash, deposit cap and nonzero height lacked regressions. | Added targeted regressions for each case, including the exact `44000ugnot` gas fee and `2748400ugnot` balance boundary. |
| O4: gas price could change between simulation and broadcast. | Fresh gas price is queried again before broadcast; any changed fee or invalid value cancels and requires a new simulation. Regression covers a changed price. |
| O5: two 10% fee buffers stack, and no explicit absolute fee ceiling was documented. | Retained the conservative 10% margin in the simulated gas fee plus 10% balance buffer, documenting both, and added a 1,000,000 ugnot gas-fee ceiling with a regression. |
| O6: funded RPC response shapes remain unverified. | Kept the first funded simulation comparison and `qpaths` shape as release gates; no live call was performed. |
| O7: several Gno mutation survivors concern financial/boundary logic. | No contract mutation was made in this documentation/deploy-guard round. Survivors remain a required pre-release review item; no equivalence claim is made. |
| O8: raw realm mutation output was not archived. | Rerun mutation and archive its full report before another review or release decision. |
| O9: screening cutoff was missing in BRT from two documents. | Added BRT and UTC times to `DAVI_ACAO.md` and `STATUS_COMP.md`. |

## Round-9 validation and release blockers

Claude independently reran Python 192/192, Gno 56/56, the full gate (only REV-08 open) and `git diff --check`. It did not rerun lint, security or mutation. The local owner-side follow-up adds more mainnet safety tests and guards after this review, so they require full local verification and a new Claude review.

REV-08 remains open pending deployment and release evidence. Onyx balance is unverified; the mainnet deployer has no account/funds and a funded simulation has not been observed. CI, a new Claude PASS, and a fresh rules/eligibility check before release remain outstanding. No transaction, publication or submission has occurred.
