# Gnome Tavern restart handoff — 2026-12-15

## Current continuation — 2026-12-16 01:58 UTC

- The final GNOT screening cutoff (2026-12-16 01:00 UTC / Dec 15 22:00 BRT)
  passed. Davi confirmed that no BUIDL exists; no current
  evidence confirms submission, GPAS, initial screening, an organizer exception,
  or prize eligibility. The recorded final submission deadline remains
  2026-12-18 01:00 UTC (Dec 17 22:00 BRT); recheck the official event page.
- Current local HEAD is `933da81`. Full gate output has exactly two failures:
  remote CI is unreadable because `gh` is missing/unauthenticated, and archived
  critical/high REV-08 remains open until real release artifacts exist. The
  untracked `docs/reviews/review1.md` is low severity and does not address
  REV-08.
- Davi authorized CI branch publication. Exact SHA
  `933da81698d5500b0c2b0eaa4a81d32d4f8f05cb` is confirmed on private branch
  `ci/933da81`; it contains 62 commits over remote `main`. Post-push `make
  ci-status` failed because local `gh` is missing/unauthenticated, so the
  remote workflow result remains unknown. Do not call it green.
- The last read-only Onyx RPC check on Dec 15 reported 300 GNOT. The mainnet
  balance query attempted on Dec 16 failed at DNS resolution; mainnet funding is
  unknown. No wallet transaction, deployment, publication, or submission was
  performed. The exposed old credential must not be reused; revocation remains
  unconfirmed.
- At 01:42 UTC the official Gno.land timeline reported that mainnet v1.9.0 had
  resumed while gnoweb/RPC/indexer may remain temporarily unavailable during
  infrastructure work. This is consistent with transient service issues but
  does not prove the cause of the local DNS failure; see `REGRAS_OFICIAIS.md`.
- Onyx preflight with the new key reached the testnet RPC and confirmed 300 GNOT,
  gas estimate 44,000 ugnot, and estimated storage deposit 4,220,000 ugnot. The
  exact simulation then aborted because `secrets/keypass` does not unlock the
  new key. No signature/broadcast occurred. Davi should create a mode-600 local
  password file for this key outside the repo and say only when it is ready; do
  not transmit any credential through chat.
- Current project state and next owner actions are recorded in `docs/STATUS.md`
  and `DAVI_ACAO.md`. Local progress can continue, but the goal is not complete:
  N3 is red and competition deployment/submission are unconfirmed.

## Continuation update — 2026-12-15 22:43 UTC

- The exact Round76 Muse cold review returned technical PASS. Its five-file manifest was verified after the response; report: `docs/reviews/2026-12-15_muse_round76_review.md`. Round75's high finding was the logical-vs-physical checkout path mismatch; both deploy scripts now compare using `pwd -P`, with symlink-checkout regressions for Onyx and mainnet.
- Fresh local verification: `make test` passed 408 Python tests and the complete Gno realm suite; `make lint`, `make security`, and `git diff --check` passed. `python3 scripts/gate_check.py --root . --full --json` reports exactly two failures: remote CI cannot be read because `gh` is missing/unauthenticated, and REV-08 remains open pending release artifacts. All other gate checks, including EVID and required review-report structure, pass.
- Wallet state remains: replacement keybase matches Davi's public address; a fresh read-only Onyx RPC query reconfirmed 300 GNOT. No wallet transaction or deployment occurred. Davi's last reported status is no DoraHacks BUIDL. The organizer's latest reminder says the GNOT screening cutoff is Dec 16 01:00 UTC (Dec 15 22:00 BRT), about 2h17 away at this checkpoint; inclusion requires a submitted BUIDL, Onyx GPAS and initial screening. None are confirmed for Lotbook. Final build submission deadline remains Dec 18 01:00 UTC. See `REGRAS_OFICIAIS.md`.
- Human actions now gate progress: Davi must create/submit the BUIDL, provide the owner-controlled Onyx deployment by running the guarded script with the fresh key, and ensure GPAS/initial screening occur before cutoff if still possible. He must also authenticate `gh` locally so CI can be verified. Never reuse the exposed old wallet or send a seed/password/token in chat. Do not publish, submit or sign on his behalf.
- Do not mark the `/goal` complete: public deployment, remote CI and REV-08 evidence are still absent.

## Goal
Complete DoraHacks Gnome Tavern with a fully green N3 gate and confirmed competition deployment. The `/goal` remains active. Do not mark complete until N3 and deployment are confirmed. Public release, DoraHacks submission, wallet signing/broadcast, and other owner-gated actions must follow the project instructions and competition rules.

## Current repository state
- Repository: `/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern`.
- Current HEAD at handoff: `cf9f7ee docs(gnome-tavern): record eligibility and N3 blockers` (docs-only commit).
- The worktree contains many pre-existing uncommitted CI/gate changes, contract/tests, and review/mutation evidence. **Inspect `git status --short` and diffs before editing or staging. Do not reset or overwrite them.**
- Project marker: `workspace=work`, `project=dorahacks_gnometavern`.
- No deployment, wallet transaction, repository publication, push, or DoraHacks submission has been performed.

## Latest verified N3 state
- On 2026-12-15, `gnokey list` read-only confirmed the fresh keybase at `~/.gnokey-lotbook-onyx-fresh` matches Davi's supplied public address; Onyx RPC at 20:38 UTC showed `300000000ugnot` (300 GNOT). No transaction was signed or sent. Davi still reports no DoraHacks BUIDL. The recorded GNOT cutoff is 2026-12-16 01:00 UTC / Dec 15 22:00 BRT; deploy, submission, GPAS and initial screening remain absent/unconfirmed.
- `deploy_onyx.sh` and `deploy_mainnet.sh` now support external keybase/address/password paths, enforce private permissions, bind key name to the configured address, reject flag-like names and check lexical plus resolved secret paths against gitignore. README and regression tests cover the flow. Latest full test run passed 401 Python tests and the full Gno realm suite; lint and security passed. Muse Round73's initial findings have regressions; cold review of the exact updated deployment candidate remains pending.
- Muse Round71 was verified against its original exact 42-file manifest. Round72 exposed Markdown-decorated labels, same-line fields, uncommon/interleaved Unicode/list/quote prefixes, heading markers, zero-width characters, unclosed fences, emphasis/bullet interaction, emoji/symbol prefixes and fullwidth labels; regressions cover these plus closed code examples. Muse returned a technical PASS for the exact candidate; see `docs/reviews/2026-12-15_muse_round72_review.md`. All seven hashes were checked. The parser passes 101 focused tests and the full local suite passes 390 Python tests plus the complete Gno realm suite; lint/security pass. Four low/informational format limitations remain documented. This is not release approval.
- Latest `python3 scripts/gate_check.py --root . --full --json` has exactly two failures: remote GitHub CI cannot be read without authenticated `gh`, and archived critical/high REV-08 remains open until real release evidence exists.
- Latest integrated full gate on the source/docs before the pending CI-mode work: `make test`, `make lint`, `make security`, `make mutation`, and EVID all PASS; aggregate **2 failures, 0 warnings**.
- The two failures are: remote CI has no verifiable run (`ci_status: no CI runs found`; shell `gh` is unauthenticated and connected read-only GitHub returned 404 for the private repo), and archived critical/high REV-08 remains open pending real release artifacts.
- Mutation Round41: 263 valid, 254 killed, 9 survivors, 30 invalid (96.6%). Latest current-source disposable local Gno v1.9.0 smoke passed; addpkg used 32,539,705 gas. Local smoke is not public-chain deployment evidence.
- Muse Round67 cold review returned technical PASS for its exact fingerprinted scope. It is not a release approval. Check its hash manifest before relying on that review; source changes invalidate the fingerprint.
- `docs/STATUS.md` and `REGRAS_OFICIAIS.md` contain the Dec 15 evidence and official competition timing. Replacement wallet and Onyx funding are confirmed; no DoraHacks build or deployment exists, and retirement/revocation of the exposed old wallet remains unconfirmed.

## Completed technical step: CI bootstrap / release-gate separation
The workflow deadlock is addressed in the current uncommitted candidate. `.github/workflows/ci.yml` now invokes `python3 scripts/gate_check.py --ci --run` directly, avoiding a duplicate `make ci` step while preserving the full Makefile `ci` target. `--ci` runs all quality/security/tests/mutation and static checks. For push to a SHA-named `ci/<prefix>` branch and PR, it accepts only the current Actions run after validating the GitHub context and exact checked-out `GITHUB_SHA`; it never queries its own pending run. Main pushes query the exact SHA on `ci/<prefix>`. Local `--full` remains strict and still fails on missing remote CI and REV-08.

Only a finding explicitly marked `Gate: release` can be deferred in CI mode. The archived REV-08 finding received that classification without changing severity/status; all untagged critical/high open findings still fail. Focused verification passed: `python3 -m unittest tests.test_ci_ship_config tests.test_gate_check_coverage` (54 tests), `git diff --check`. The integrated full N3 run passed `make test`, `make lint`, `make security`, and `make mutation`; it also caught an EVID formatting defect in the new STATUS paragraph. After that line was fixed, a fresh static full gate reports EVID PASS and exactly **2 failures**: remote CI unavailable and REV-08 release artifacts absent. Exact current evidence is in `docs/STATUS.md`.

The earlier mainnet simulation/parser defect is resolved in the Round 43 candidate: markerless `gnokey v1.8.1` simulation is supported through live storage-price estimation, a bounded second simulation, and a matching broadcast cap. Current `deploy_mainnet.sh` and shell-test hashes still match the Round43 Muse-reviewed fingerprint. This does not constitute a fresh mainnet simulation using a replacement owner wallet; do not reuse the exposed wallet.

An earlier incorrect OpenCode test draft queried the run from inside itself and weakened the Makefile assertion. It was replaced after inspection. A test helper also wrote a fake `ci_status.py` into the source checkout; that file was restored from HEAD, and the replacement tests now use isolated temp roots. Review all current diffs before staging.

## Owner/security/eligibility blockers
- The prior deploy credential was exposed in an old review artifact. Davi previously said it had not been rotated. Treat that credential/wallet as compromised; do not reuse it. Ask only for non-secret status and never request/display keys, seed phrases, passwords, or tokens.
- Fresh owner-controlled deploy wallet and secret-rotation/revocation status must be confirmed.
- GNOT allocation, selected build, testnet GPAS and prize eligibility are not confirmed. Official reminder recorded in `REGRAS_OFICIAIS.md`: the second/final GNOT batch cutoff was 2026-12-16 01:00 UTC, payment by 13:00 UTC; final submission deadline 2026-12-18 01:00 UTC. Verify current rules/status before acting; deadlines may have passed.
- GitHub CLI is not authenticated; remote CI remains unverified. Davi may need to authenticate locally, without sharing credentials.
- REV-08 remains open until actual required deployment/public repository/demo artifacts and release conditions are evidenced. Public release/submission remains owner-gated.

## Immediate next steps
1. Audit the complete candidate diff; run `auditor` and a fresh cold Muse review on the exact post-change source/docs. Verify review fingerprints locally and rerun the static gate after review records are finalized.
2. Obtain authenticated, read-only GitHub CI evidence for the exact commit. Then run the `--ci` workflow in GitHub Actions; local code cannot prove Actions self-run behavior or a green remote status.
3. Recheck current official competition rules and eligibility. Past GNOT selection/payment cutoffs may have elapsed; establish whether the build remains eligible before any release action.
4. Ask Davi only for non-secret status needed to replace/revoke the exposed credential, confirm fresh wallet/funding and eligibility, and authenticate GitHub locally. Do not accept secrets in chat.
5. Resolve REV-08 with actual required deployment and release artifacts. Do not sign, broadcast, publish, submit, or mark the goal complete without all gates and owner-controlled actions.

## First files to read on restart
- `AGENTS.md`, `QUALIDADE.md`, and `docs/protocolo/` (especially gates, CI, memory and security).
- `docs/STATUS.md`, `DAVI_ACAO.md`, `REGRAS_OFICIAIS.md`.
- `scripts/gate_check.py`, `scripts/ci_status.py`, `.github/workflows/ci.yml`, `Makefile`, `scripts/ship.sh`.
- `tests/test_gate_check_coverage.py`, `tests/test_ci_ship_config.py`, current `git diff`.
- Latest Muse review request/report/fingerprint and matching hash manifest.

## Restart note — 2026-12-15, latest session
The user is restarting the session. Resume this same `/goal`; do not treat the restart as cancellation.

- **Muse Round68 completed** with technical PASS and five potential findings; `docs/reviews/2026-12-15_muse_round68_review.md` records them. All five were addressed and tested. The first post-fix full run caught a stale test assertion and a prose false-positive; both were fixed. The integrated run at 2026-12-15 19:13 UTC then passed `make test`, `make lint`, `make security`, `make mutation`, and EVID, with aggregate **2 failures, 0 warnings** (remote CI has no run; REV-08 remains open). Focused suite passed 112 tests.
- **Muse Round69 completed** with technical PASS and three potential review-parser gaps. All three have now been addressed with tests: bullet-prefixed severity/status labels are recognized, preamble before the first `###` is scanned, and the CI release exception requires the unique REV-08 block whose hash equals the allowlisted archived finding. Focused tests passed 81; `git diff --check` passed. Fresh static `--full --json` still shows only remote CI and REV-08; EVID passes. The integrated N3 gate and a fresh exact-candidate Muse review are still pending after these latest changes.
- Round69's 27-file manifest was verified locally after Muse's review. Its report is `docs/reviews/2026-12-15_muse_round69_review.md`. A new Round70 request/fingerprint must cover the updated code and STATUS/handoff before another cold review.
- **Owner status, from explicit answers already received:** deploy credential has not been rotated; GNOT/build selection and wallet funding are unknown. Do not ask for any secret. The prior exposed credential/wallet must not be reused. Ask only whether revocation/rotation and replacement-wallet setup are complete when needed.
- User asked how to contact Gno support and requested an English message. A draft was prepared for the user to send; no message was sent by the assistant.
- The user's latest question was “como envia?” about the DoraHacks build. The steps were given in chat; no build was submitted. Distinguish: submit/update the BUIDL on the event page, wait for and verify Onyx GPAS, then confirm initial screening/GNOT association in the account. The organizer's current Dec 15 update says the final GNOT screening cutoff is **2026-12-16 01:00 UTC / Dec 15 22:00 BRT**; at the current checkpoint (Dec 15 20:09 UTC / 17:09 BRT) it is still upcoming. Payment is due by 13:00 UTC. Final submission deadline is Dec 18 01:00 UTC. Check the current organizer page before acting; do not assume a late build/new wallet inherits eligibility. The prior instructions were: sign in at `https://dorahacks.io/hackathon/gnome-tavern/detail`, choose **Submit BUIDL**, verify the existing build before creating/updating because newest build replaces earlier one, provide track/repository/demo/Onyx details, submit, and inspect GPAS/status. This is owner-controlled and no submission was authorized/performed by the assistant.
- The user's question “como faz?” about the exposed credential was answered: abandon the compromised wallet/key, revoke/rotate it locally, make a new deployer wallet in a separate secure keystore, keep recovery material private, and share only its public address if needed. The user has not confirmed rotation or a replacement wallet. Never request secrets.
- Current continuation checkpoint — 2026-12-15 20:09 UTC: direct `make test` passed 370 Python tests and the full Gno realm suite; `make lint`, `make security`, and `python3 -u scripts/mutate_realm.py` also passed (96.6%, 0 timeouts/errors). Mutation needed `TMPDIR=/tmp`; the first two attempts with a GNO_INSTALL_ROOT override and `/dev/shm` stalled inside child `gno test` and were interrupted. A fresh static full gate still has exactly two blockers: unauthenticated remote `gh` CI lookup and open REV-08; EVID passes. The integrated full run was interrupted at `make test` after no visible output, but that target was then run directly and passed. Fresh exact-candidate Muse review remains pending. `docs/STATUS.md` now records these commands and their results.
- Fresh official organizer update checked at 20:09 UTC confirms GNOT cutoff **2026-12-16 01:00 UTC / Dec 15 22:00 BRT**, about 2h51m after this checkpoint. Davi has been asked to confirm the BUIDL/GPAS state and exposed-wallet revocation/new-wallet state; no submission or key operation has been performed.
- Latest user clarification: **there is no DoraHacks build yet**. Davi asked how to create a new wallet; provided the `gnokey add lotbook-onyx-fresh -home ~/.gnokey-lotbook-onyx-fresh` steps, offline mnemonic storage, and how to list only the public address. No key was created. At 20:20 UTC the GNOT cutoff was about 1h40m away. A new build also needs an Onyx deployment and GPAS before submission/initial screening, so the owner must act quickly and signing stays on Davi's device. The official timeline is linked in `docs/STATUS.md` and `REGRAS_OFICIAIS.md`.
- Davi tried `source scripts/env.sh` in fish and received a parse error because the script uses Bash syntax. Instructions were corrected: start `bash`, then source the script and run `gnokey add`; return with `exit`. No secret material was entered in chat.
- Muse Round70 reviewed the exact 38-file manifest and returned technical PASS, then listed three low parser findings (numbered/Unicode prefixes, H4 boundaries, spaces before colons). The candidate now has three regression tests that failed before the parser fix and pass after; focused suite: 84 tests. Full `make test` passed 373 Python tests and Gno realm suite with `TMPDIR=/tmp`; lint/security passed. The same mutation inputs as Round41 remain byte-identical and had a 96.6% result. Current static gate still has remote CI authentication and REV-08 failures. Round71 exact-candidate review is now required after the parser changes. Details: `docs/STATUS.md` and the Round70 review report.
- Next: complete integrated full N3 on the updated parser; prepare Round70 exact-file hashes/request, run the cold Muse review, verify hashes locally, resolve any findings, then rerun N3. Preserve all unrelated uncommitted work. No commit/push is implied by this note.
