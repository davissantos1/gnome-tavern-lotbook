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

- Candidate file: not applicable yet; this document is preparation, not a deployable submission package.
- Local metric: 35/35 realm tests and 2/2 Python gate tests passing (`make test`, 2026-11-25, Gno v1.8.0); this is engineering evidence, not a DoraHacks score or a leaderboard proxy. The suite includes boundary checks for 64 sealed commitments and 128 English bids, plus regressions that prevent English-only settlement/cancellation from closing sealed lots or trapping deposits. GAS printed by the 128-call test is cumulative harness work, not a single-transaction estimate.
- Live testnet verification: pending confirmed faucet balance and guarded deployment.
- Prior candidate score: none; judged competition with no numeric local score.
- Reproduce local check: `OMP_NUM_THREADS=4 ./scripts/test.sh` from the repository root.
- Remaining before Davi's submission decision: deploy and verify on Onyx, record the deployed demo, prepare the public repository, and review the final description against the live behavior.

Nothing in this file authorizes account creation, terms acceptance, publication, or submission. Those actions remain with Davi.
