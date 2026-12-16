# Submission draft — Lotbook

This is preparation only. Nothing has been submitted to DoraHacks. The live Onyx deployment, public repository, and recorded demo are still pending.

## Short description

Lotbook is an on-chain auction house for Gno.land, with English auctions and sealed bids protected by commit-reveal. Its gnoweb pages show lot state and English bid history while keeping sealed bids private until the reveal phase.

## Project description

Lotbook lets sellers create English or sealed-bid auctions denominated in ugnot. English auctions support a reserve, minimum increment, pull-based refunds, and a 120-second anti-sniping reset: an accepted bid in the final 120 seconds sets the deadline to 120 seconds after that bid's chain time. Sealed auctions use a fixed public deposit and a versioned SHA-256 commitment bound to the lot and bidder; bidders reveal their amount and salt during a separate window. Unrevealed deposits are forfeited at settlement, and refunds remain pull-based. The realm renders a catalog and lot pages in gnoweb, with sealed amounts hidden during the commit phase.

The implementation focuses on explicit escrow rules, checked arithmetic, exact-denomination transfers, safe Markdown rendering, permissionless settlement, and adversarial local tests. Lotbook handles ugnot auction settlement only; it does not custody physical goods or arbitrate delivery disputes.

## Demo video outline (about 90 seconds)

1. **0:00–0:10 — Introduce the deployed product.** Show the Onyx gnoweb URL and identify Lotbook as a Gno.land auction realm. Keep the chain and package identifiers visible long enough to verify the deployment.
2. **0:10–0:30 — English auction.** Open a lot page; point out reserve, increment, deadline, and chronological bid history. Place a valid bid from a second test wallet and show the updated state and anti-sniping deadline behavior.
3. **0:30–0:55 — Sealed auction.** Show the fixed deposit and commit window. Submit a commitment from one wallet; show that the realm page does not expose bid value or bidder activity during commit. State that chain transactions and addresses remain public. Reveal after the commit window and show the revealed amount.
4. **0:55–1:15 — Settlement and refunds.** Settle after the deadline. Show seller proceeds, unrevealed-deposit forfeiture if the demo setup includes one, and a losing bidder withdrawing their refund.
5. **1:15–1:30 — Engineering evidence.** Show the README's design rules and the passing local test command; close on the live Onyx page.

Do not present gnodev as the live deployment. If the Onyx deploy or the required wallet flow is unavailable, record the blocker and do not imply those steps were demonstrated.

## Readiness and score

- Candidate package: local and **not yet deployed on Onyx or mainnet**. This file is a draft only; nothing has been submitted to DoraHacks.
- Current local evidence (2026-12-16, HEAD `a3f771a`): `make test` passed **421 Python tests** plus the complete Gno realm suite; `make lint`, `SEMGREP_SEND_METRICS=off make security` and `git diff --check` exited 0. Full evidence: `docs/STATUS.md` and `docs/mutacao/2026-12-15-lotbook-round41.md`.
- Reviews on the exact candidate: Muse **PASS** Round 76 for the external-wallet deployment path (its five-file hash manifest was verified locally with `sha256sum -c`); Muse **PASS** Round 43/45/46 for the CI shipping gate; Muse **PASS** rounds 2 and 3 for the hash-pinned Semgrep setup in `scripts/setup_semgrep_ci.sh`, the last one on code `39769c6`. Reports are in `docs/reviews/`.
- **Remote CI is green on the private release branch** (read-only check, 2026-12-16): runs `49708161345` and `49708161356` on `ci/eb8c5e30767e` (commit `eb8c5e3`) finished **success** in 12m59s, with `PASS make test`, `PASS make lint`, `PASS make security`, `PASS make mutation` and `0 falha(s), 0 aviso(s)`; `python3 scripts/ci_status.py --branch ci/eb8c5e30767e` prints `CI green`. The earlier green pair was `49704398134`/`49704398154` on `ci/bd8dad178522` (commit `bd8dad1`).
- N3 is not fully green. `python3 scripts/gate_check.py --root . --full` reports **2 failures and 0 warnings**: no CI run exists on `main`, because the release gate is meant to run in `--ci` mode for the exact SHA; and critical/high **REV-08** remains open pending the release artifacts (deployment, public repository, demo). Mutation inputs still match Round41 exactly; that campaign killed 254/263 valid mutants (96.6%), with 9 survivors, 30 invalid, and no timeouts or errors.
- Repository state (read-only, 2026-12-16): `davissantos1/gnome-tavern-lotbook` is **private and has no licence file**. Both are release blockers that require the owner.
- Wallet and competition status (checked 2026-12-16): the replacement Onyx keybase (`lotbook-onyx-fresh`) matches the public address Davi supplied and held **300 GNOT** (`300000000ugnot`, `sequence: 0`) in three consecutive read-only queries at 03:50–03:52 UTC, comfortably above the preflight requirement (live gas `44000ugnot`, deposit estimate `4220000ugnot` with a 2x margin). An earlier note of 400 GNOT was **not reproducible on this address**; the retired address `g17vlcuv…` is the one holding 400 GNOT, so that figure is not attributed here. The remaining blocker is the **key password file**: the 2026-12-16 01:58 UTC read-only preflight reached the `-simulate only` step and stopped at `invalid account password`, because `secrets/keypass` belongs to the retired wallet. No transaction was signed or broadcast. A mainnet balance query failed at DNS resolution. Davi confirmed on 2026-12-16 that no DoraHacks BUIDL exists; Onyx deployment and GPAS remain unconfirmed. The exposed old deployment credential must not be reused; its revocation status is unknown.
- Organizer timing and requirements are recorded in `REGRAS_OFICIAIS.md`: the second and final GNOT screening cutoff was 2026-12-16 01:00 UTC / Dec 15 22:00 BRT and has passed. No build submission, Onyx GPAS, initial screening, or organizer exception is confirmed, so prize eligibility is unconfirmed and may have lapsed. The recorded final submission deadline is 2026-12-18 01:00 UTC; recheck the official page. A required mainnet deployment link and realm path must be added to build Details before that deadline. Lotbook has not reached these gates.
- Prior candidate score: none; DoraHacks has published no numeric score for Lotbook.
- Reproduce local checks: `TMPDIR=/tmp GNO_INSTALL_ROOT="$PWD/.tmp/gno-toolchain" OMP_NUM_THREADS=4 GOMAXPROCS=4 make test`, then `make lint` and `SEMGREP_SEND_METRICS=off make security` from the repository root.
- Remaining release work: perform the owner-controlled Onyx deployment; create and submit the DoraHacks BUIDL; pass GPAS and initial screening; make the repository public and record a truthful demo; obtain mainnet funds if selected, deploy under `gnoland-1`, and add the mainnet URL and package path to the BUIDL Details. A mainnet simulation is not evidence of deployment.

Before any release, recheck the official rules, eligibility, licensing and owner gates. Current local evidence is in `docs/STATUS.md`; the official rule transcription is in `REGRAS_OFICIAIS.md`. This candidate file records project facts only.
