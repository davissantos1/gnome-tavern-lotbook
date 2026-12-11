---
construtor: codex
revisor: claude
marco: pre-deploy
data: 2026-12-10
modo: revisão de marco
---
# Pre-deploy review (deploy NOT executed)

> Archive note: Claude authored the findings below on 2026-12-10. Status labels and implementation follow-up were added later by the implementation agent; they are not part of the original independent review. Current verification is recorded in `docs/STATUS.md` and the post-rules Claude review record. Test counts below are dated snapshots, not current totals.

### [PD-01] The bid cap lets one bidder lock an English auction at a trivial price
Severidade: Crítica
Status: IMPLEMENTED (implementation-agent follow-up; current candidate reviewed separately)

`Bid` previously aborted once `bidHistory` held 128 entries, allowing one account to outbid itself
128 times with minimum increment, displacing other bids and potentially locking the auction.
`Bid` keeps only the most recent `historyWindow` bids without rejecting new bids
(`realms/lotbook/lotbook.gno:349-352`).
`TestBidHistoryWindowNeverBlocksBids` exercises a bid after the history window is full.

### [PD-02] `scripts/deploy_onyx.sh` always cancels
Severidade: Alta
Status: IMPLEMENTED (implementation-agent follow-up; current candidate reviewed separately)

The balance guard previously rejected any RPC output containing `height: 0`, even when accompanied
by valid balance data (e.g. `height: 0` with `data: "100000000ugnot"`). The current script extracts
ugnot from the complete multiline query result, rejects a balance below the required 4,050,000 ugnot,
and asks for the broadcast phrase only after that check. Stubbed regressions cover the multiline
response and a misleading high typed value. No real RPC query or broadcast was run.

### [PD-03] The 64-commitment cap lets sybil accounts fill a sealed auction
Severidade: Média
Status: IMPLEMENTED (implementation-agent follow-up; current candidate reviewed separately)

By reading, not tested: 64 funded accounts can commit, reveal low and recover deposits, excluding others.

### [PD-04] The catalog renders every lot with no pagination
Severidade: Média
Status: IMPLEMENTED (implementation-agent follow-up; current candidate reviewed separately)

By reading; already in the risk register.

## Implementation follow-up — 2026-12-11 (Claude PASS for local candidate)

- PD-02: the parser and minimum-balance findings were fixed in the 2026-12-11 snapshot. At that time, the Python suite had 172 tests; this dated count is superseded by the current 187-test suite. The regression paired a 1,000,000 ugnot RPC balance with a typed 4,050,000 value.
- PD-03: the cap, rejection check and rendered cap claim were removed to restore accepted ADR 0005. `TestSealedAuctionHasNoParticipantCap` verifies 80 commitments can be accepted and settled; the test failed before the change at commitment 65 and passed in the full local Gno suite. The 1,600 ugnot payout is a local test result, not a chain observation.
- PD-04: the catalog is paginated; `TestCatalogIsPaginatedNewestFirst` passes in the full local Gno suite. Claude confirmed page-bound arithmetic for 50, 51 and 100 lots.
- Documentation follow-up: corrected the stale test totals and faucet threshold, reconciled the PD-01 status, and recorded the tilde escaping behavior. `RESULTADO.md`, `docs/STATUS.md`, `PESQUISA_E_INSTRUCOES.md`, `STATUS_COMP.md`, `DAVI_ACAO.md`, `ALT_FEITO.md`, `SUBMISSAO_CANDIDATA.md`, and `README.md` now distinguish current local evidence from the undeployed release state.

The 2026-12-11 DoraHacks update requiring mainnet was discovered after this PASS. This review does not validate a mainnet deployment or release package.

## N3 gaps at the time of this review (2026-12-10 snapshot)

No cold review round, no mutation run on the realm (only on Python helpers), 4 commits not pushed so CI has
not run on this code, gas for `addpkg` (5,000,000) not simulated.
