# Submission draft — Lotbook

This is preparation only. Nothing has been submitted to DoraHacks. The live Onyx deployment, public repository, and recorded demo are still pending.

## Short description

Lotbook is an on-chain auction house for Gno.land, with English auctions and sealed bids protected by commit-reveal. Its gnoweb pages show lot state and English bid history while keeping sealed bids private until the reveal phase.

## Project description

Lotbook lets sellers create English or sealed-bid auctions denominated in ugnot. English auctions support a reserve, minimum increment, pull-based refunds, and a 120-second anti-sniping extension. Sealed auctions use a fixed public deposit and a versioned SHA-256 commitment bound to the lot and bidder; bidders reveal their amount and salt during a separate window. Unrevealed deposits are forfeited at settlement, and refunds remain pull-based. The realm renders a catalog and lot pages in gnoweb, with sealed amounts hidden during the commit phase.

The implementation focuses on explicit escrow rules, checked arithmetic, exact-denomination transfers, safe Markdown rendering, permissionless settlement, and adversarial local tests. Lotbook handles ugnot auction settlement only; it does not custody physical goods or arbitrate delivery disputes.

## Demo video outline (about 90 seconds)

1. **0:00–0:10 — Introduce the deployed product.** Show the Onyx gnoweb URL and identify Lotbook as a Gno.land auction realm. Keep the chain and package identifiers visible long enough to verify the deployment.
2. **0:10–0:30 — English auction.** Open a lot page; point out reserve, increment, deadline, and chronological bid history. Place a valid bid from a second test wallet and show the updated state and anti-sniping deadline behavior.
3. **0:30–0:55 — Sealed auction.** Show the fixed deposit and commit window. Submit a commitment from one wallet; show that the page does not expose bid value or bidder activity during commit. Reveal after the commit window and show the revealed amount.
4. **0:55–1:15 — Settlement and refunds.** Settle after the deadline. Show seller proceeds, unrevealed-deposit forfeiture if the demo setup includes one, and a losing bidder withdrawing their refund.
5. **1:15–1:30 — Engineering evidence.** Show the README's design rules and the passing local test command; close on the live Onyx page.

Do not present gnodev as the live deployment. If the Onyx deploy or the required wallet flow is unavailable, record the blocker and do not imply those steps were demonstrated.

## Readiness and score

- Candidate package: currently local and undeployed. Release requirements are listed below.
- Historical local metric (2026-11-25): 35/35 realm tests and 2/2 Python gate tests passed (`make test`, Gno v1.8.0). On 2026-12-11, `make test` with the absolute local Gno toolchain root configured ran 210 Python tests and 62 Gno cases under v1.8.1; `docs/STATUS.md` records the command and evidence. DoraHacks has published no numeric project score. On-chain behavior is unmeasured.
- Live testnet verification: pending a confirmed Onyx balance and guarded deployment. The official page now also requires a mainnet deployment and its link in the build Details by the same deadline; mainnet funds are not confirmed.
- Prior candidate score: none; judged competition with no numeric local score.
- Reproduce local checks: `make test && make lint` from the repository root.
- Remaining release work: deploy and verify on Onyx, make the repository public, record the working demo, pass screening, obtain mainnet GNOT, deploy under `gnoland-1`, and add the mainnet link and package path to the build Details. The current mainnet account does not exist, so a real `-simulate only` estimate cannot complete until the account is funded.

The user authorized the release sequence for this goal after Claude PASS and a fresh rules and eligibility check. This candidate file records project facts; follow the current goal and `ATIVAS.md` for the authorization and gates.
