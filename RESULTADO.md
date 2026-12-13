# Lotbook — current package state

This file records local evidence for the candidate. Contest readiness and prize results remain unverified.

## Local verification — current candidate — 2026-12-13

The exact read-only review snapshot and file hashes are recorded in `docs/reviews/2026-12-13_smoke_patch_source_map.txt`. The 34 executable inputs have aggregate fingerprint `68bf3f1e0f4dd04df1a405d3202fe46006c33b5f2a0e37bc8efab7b4ea0d4a02`; their manifest is `docs/reviews/2026-12-13_smoke_patch_input_fingerprint.txt`.

- TDD caught the stale 25-second reveal window in the local smoke script after the contract minimum became 300 seconds. The script now derives sealed-reveal and anti-snipe durations from the contract. Regression coverage checks both values and the settlement margin.
- `make smoke` passed on a throwaway local `gnodev` node, covering 11 assertions for package gas, escrow, rendered links, sealed-auction reveal/refunds, English-auction refunds/settlement, and zero remaining escrow.
- `make test` passed **219 Python tests and 70 Gno tests**. `make lint`, `git diff --check HEAD`, and `make security` exited 0; Gitleaks scanned 44 commits, while dependency audit and Semgrep passed.
- `python3 -B scripts/mutate_realm.py --minimum 80` exited 0: **247/256 valid mutants killed (96.5%)**, 9 survived, 30 invalid, 0 timeouts, 0 errors. Evidence: `docs/mutacao/2026-12-13-lotbook-round16.md`.
- Muse Spark Round 27 returned a narrow technical/package PASS based on recorded evidence and static inspection; it did not execute commands. Round 29 passed the final smoke-test patch on static review. Reports: `docs/reviews/2026-12-13_muse_round27_review.md` and `docs/reviews/2026-12-13_muse_round29_smoke_review.md`.

Claude has not reviewed this exact candidate. The release remains NOT READY: no testnet/mainnet deployment, public repository, demo, owner eligibility/credential evidence, or submission exists; REV-08 remains open. These local checks are engineering evidence only. DoraHacks has published no numeric project score, and deployed-chain behavior remains unmeasured.

## Historical local verification — 2026-12-11 (superseded for current test counts)

ADR 0005 keeps sealed bidding open to any number of participants. `TestSealedAuctionHasNoParticipantCap` commits 80 unrevealed deposits, advances both deadlines and confirms settlement pays the seller 1,600 ugnot without walking the participants.

The render path escapes Markdown tildes and other punctuation. `TestRenderEscapesTilde` covers titles and descriptions, while the pagination and bid-history regressions cover their respective boundary behavior.

With the absolute local Gno toolchain root on `PATH` and in `GNO_INSTALL_ROOT`/`GNOROOT`, `make test` ran 210 Python tests and 62 Gno cases under Gno v1.8.1 on 2026-12-11. `make lint` and `make security` exited 0 (37 commits, no secret findings, dependency audit clean, Semgrep clean); `python3 scripts/gate_check.py --full` exited 1 only for REV-08; `git diff --check` exited 0. All five realm source files pass `gno fmt -diff`. Stub tests cover balance parsing, simulation safety, path occupancy, gas-price rechecks, locks and mainnet confirmation. CI has not run. These counts are historical; current evidence is above.

No live RPC query or broadcast was run. The local metrics describe engineering coverage; DoraHacks has not provided a numeric score, and Onyx gas and deployed behavior remain unmeasured. The N3 gate still reports REV-08, which requires a deployment and release evidence.

## Open release requirements

The official rules refreshed on 2026-12-11 require working Onyx testnet and Gno.land mainnet deployments, a public repository, demo video and short description. None is complete yet. The Onyx query timed out; mainnet balance was empty and the real v1.8.1 read-only simulation failed because the deployer account does not exist there. No broadcast, publication or submission has occurred. `make setup` now installs checksum-pinned Gno v1.8.1 and Gitleaks 8.30.1; CI has not run on this tree.

## Historical review state — through 2026-12-11

The review counts below describe earlier candidate versions. Current counts and review status are in the 2026-12-13 section above.

- Claude reviews 1, 2, 4 and 5 on 2026-12-11: **FAIL**. Review 3: **PASS** for an earlier local candidate. Round 6 passed its candidate with low-severity findings; round 7 failed on review metadata and release sequence. Round 8 **FAILED** on parser format, funding cutoff sequence, stale/incomplete review records, transaction deposit cap/tests, duplicate references and optional mutation-boundary coverage. The parser now accepts the documented whitespace shape, caps `-max-deposit` at simulated storage fee, and has targeted regression tests; the release sequence and status docs are updated. Those round-8 items were subsequently addressed; see the round-9 through round-11 review records below. Full checks pass except the expected REV-08 gate. The 201/215 mutation result is historical evidence only. No local review or metric approves a mainnet release or establishes contest scoring.
- Claude round 9 **FAILED narrowly** on two stale documents and one missing fresh-balance-drop regression. Those fixes and additional deploy-safety tests are in the candidate. Full checks pass: Python 210/210, Gno 62/62, lint and security exit 0; gate has only REV-08 open. Mutation round 11 killed 200/208 valid mutants (96.2%); survivor triage and reproduction are archived in `docs/mutacao/2026-12-11-lotbook-round11.md`. Claude round 10 passed its reviewed candidate with six low-severity findings, all addressed in this tree. Round 11 passed this local candidate; its one low finding about a stale ignored log was fixed by deleting it. Two nonblocking deployment notes remain (history storage capacity and exact deposit-cap fee drift). Current full checks pass except archived REV-08; no local review or metric approves mainnet release or establishes contest scoring.
- `python3 scripts/gate_check.py --full` still reports the historical critical/high cross-review finding REV-08 as open. This is a release blocker until deployment evidence and the required review state are updated.
