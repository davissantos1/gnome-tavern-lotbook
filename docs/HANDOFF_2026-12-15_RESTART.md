# Gnome Tavern restart handoff — 2026-12-15

## Goal
Complete DoraHacks Gnome Tavern with a fully green N3 gate and confirmed competition deployment. The goal remains active. No deployment, wallet transaction, public release, or submission has been performed.

## Current source state
- Repository: `/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern`.
- HEAD: `6985633c502dd1cdc295d087896fd9fe58cea083`. Working tree contains uncommitted work; inspect `git status --short` before editing.
- Rounds 48–55 Muse cold reviews cover remote-CI hardening. Muse Round 63 returned a technical PASS for the exact current code/evidence scope, with no blocking code defect; its separate smoke gas readings are clarified in STATUS. Muse Round 64 returned a documentation-review **PASS only**, not release approval; see `docs/reviews/2026-12-15_muse_round64_review.md`. Release verdict remains **NO-GO**. Hash verification was performed locally, not by Muse; if any scoped file changes, regenerate and check the fingerprint.
- N3 session 62496 is exited; its result predates the latest Render path size limit and is stale.
- Fresh static full gate on current candidate: EVID PASS and exactly two FAIL — remote CI unreadable because `gh` is missing/not authenticated, and archived critical/high REV-08 remains open.
- The complete `scripts/smoke_local.py` passed on the current contract using official checksum-verified Gno v1.9.0. It ran only on a disposable local chain; no public transaction. Latest addpkg measurement: 32,539,705 gas; earlier separate local run: 32,403,310 gas.

## Latest technical change
Round 55 makes `scripts/gate_check.py` spawn ordinary children without GH_TOKEN/GITHUB_TOKEN; only `ci_status.py` receives credential environment when checking Actions. On GitHub `push` to `refs/heads/main`, gate checks CI for exact HEAD on `ci/<first12>`; other invocations query main. `.github/workflows/ci.yml` runs the full gate for every event and uses read-only action/content permissions. Focused verification passed: `python3 -m unittest tests.test_gate_check_coverage tests.test_ci_ship_config` (49 tests), `git diff --check`, Muse Round55 PASS.

## Chain/toolchain evidence
- Read-only RPC checks on 2026-12-15: mainnet Gno v1.9.0 and Onyx v1.9.0-rc.2, both `catching_up=false`; source commit `fc88fda087bf7cc548bf725bde006feff7643ce9` is shared. Official upgrade issue: https://github.com/gnolang/gno/issues/6633. Recheck live state before any deploy.
- Official v1.9.0 binaries in `/tmp/gnome-tavern-gno-1.9.0-toolchain/bin` were checksum-verified against official release checksums. Source root `/tmp/gnome-tavern-gno-v1.9.0-rc.2-src`. See previous working-session context and STATUS for hashes.
- Project pinned toolchain is still v1.8.1; deployment compatibility needs evidence and docs update.

## Owner actions/blockers
- Prior deploy credential was exposed in an old review artifact and Davi said it had not yet been replaced. Treat old key/wallet as compromised and do not reuse it. Ask only for status, never request or print keys/seeds/passwords.
- Need a fresh owner-controlled deploy wallet and confirmation its secret has been rotated/revoked safely.
- Need confirm organizer GNOT funding/build selection and eligibility. Official Gno account reminder on Dec 15 says a submitted build must pass Onyx GPAS and initial screening by 2026-12-16 01:00 UTC; batch sent by 13:00 UTC to the testnet deploy address. Builds not receiving GNOT are not prize-eligible. Final deadline: 2026-12-18 01:00 UTC. Davi’s current wallet/build/funding status has been requested. See `REGRAS_OFICIAIS.md`.
- GitHub CLI was unauthenticated/invalid and no CI runs were visible. Owner may need to authenticate `gh` locally; never solicit token text.
- `REV-08` remains open until required Onyx deployment, public repository/demo artifacts, and release conditions have real evidence. Confirm instructions in `DAVI_ACAO.md`; public release/submission is owner-gated.

## Safe next steps
1. Record the current smoke and fresh static gate results in `docs/STATUS.md`; run the integrated N3 gate (`TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 -u scripts/gate_check.py --root . --full --run`) on the exact candidate.
2. After STATUS is final, fingerprint and cold-review the exact candidate with Muse; check the hashes locally before/after. Re-run the static gate and `git diff --check`.
3. Inspect `DAVI_ACAO.md`, current competition rules and deployment scripts. Resolve REV-08 through actual required artifacts; do not invent evidence.
4. Ask Davi for non-secret status on credential rotation/new wallet, funding/eligibility, and GitHub authentication; explain only specific owner-controlled steps needed.
5. Do not sign, broadcast, publish, submit, or mark the goal complete without the required owner action and confirmed green N3/CI.

## Files to inspect first
- `docs/STATUS.md` — evidence ledger and exact current gates.
- `DAVI_ACAO.md` — owner-only actions and release boundary.
- `docs/HANDOFF_2026-12-14.md` — longer previous chronology.
- `docs/reviews/2026-12-15_muse_round55_review.md` and `...fingerprint.txt`.
- `scripts/gate_check.py`, `.github/workflows/ci.yml`, and `scripts/smoke_local.py`.
