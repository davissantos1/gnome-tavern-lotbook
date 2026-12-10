---
construtor: codex
revisor: claude
marco: pre-deploy
data: 2026-12-10
modo: revisão de marco
---
# Pre-deploy review (deploy NOT executed)

### [PD-01] The bid cap lets one bidder lock an English auction at a trivial price
Severidade: Crítica
Status: ABERTO

`Bid` aborts once `bidHistory` holds 128 entries. One account can outbid itself 128 times with the minimum
increment; displaced bids stay withdrawable. Evidence (temporary copy, `gno test -run TestProof`):
reserve 1000, increment 1, attacker wins at 1127 ugnot while a 5,000,000 ugnot bid is rejected.
Fix: never reject a bid because of history length; keep only the most recent N records.
`TestEnglishAuctionCapsRenderedBidHistory` currently asserts the faulty behaviour and must change.

### [PD-02] `scripts/deploy_onyx.sh` always cancels
Severidade: Alta
Status: ABERTO

The balance guard rejects any output containing `height: 0`, which a successful query also prints
(live 2026-12-10: `height: 0` with `data: "100000000ugnot"`). The final echo also points to
`latest.testnets.gno.land` instead of the Onyx web host (not verified).

### [PD-03] The 64-commitment cap lets sybil accounts fill a sealed auction
Severidade: Média
Status: ABERTO

By reading, not tested: 64 funded accounts can commit, reveal low and recover deposits, excluding others.

### [PD-04] The catalog renders every lot with no pagination
Severidade: Média
Status: ABERTO

By reading; already in the risk register.

## N3 gaps

No cold review round, no mutation run on the realm (only on Python helpers), 4 commits not pushed so CI has
not run on this code, gas for `addpkg` (5,000,000) not simulated.
