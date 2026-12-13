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

- Candidate package: currently local and undeployed. Release requirements are listed below.
- Current local evidence (2026-12-13): the isolated review snapshot and full file map are recorded in `docs/reviews/2026-12-13_smoke_patch_source_map.txt`; the 34 executable inputs have aggregate fingerprint `68bf3f1e0f4dd04df1a405d3202fe46006c33b5f2a0e37bc8efab7b4ea0d4a02`. `make test` passed 219 Python and 70 Gno tests; `make smoke` passed 11 end-to-end assertions on a throwaway local gnodev node; lint, diff check, and security passed. Mutation killed 247/256 valid mutants (96.5%), with 9 survivors and 30 invalid. Evidence: `docs/reviews/2026-12-13_smoke_patch_input_fingerprint.txt`, `docs/mutacao/2026-12-13-lotbook-round16.md`, and `RESULTADO.md`. Muse Spark Round 27 gave a narrow technical/package PASS based on recorded evidence; Round 29 passed the smoke-test patch on static review. Claude has not reviewed this exact candidate. Release is not ready: no Onyx/mainnet deployment, public repository, demo, owner eligibility/credential evidence, or submission exists; REV-08 remains open. DoraHacks has published no numeric project score.
- Live testnet verification: pending a confirmed Onyx balance and guarded deployment. The official page now also requires a mainnet deployment and its link in the build Details by the same deadline; mainnet funds are not confirmed.
- Prior candidate score: none; judged competition with no numeric local score.
- Reproduce local checks: `make test && make lint` from the repository root.
- Remaining release work: deploy and verify on Onyx, make the repository public, record the working demo, pass screening, obtain mainnet GNOT, deploy under `gnoland-1`, and add the mainnet link and package path to the build Details. The current mainnet account does not exist, so a real `-simulate only` estimate cannot complete until the account is funded.

Before any release, recheck the official rules, eligibility, licensing and owner gates. Current local evidence is in `docs/STATUS.md`; the official rule transcription is in `REGRAS_OFICIAIS.md`. This candidate file records project facts only.
