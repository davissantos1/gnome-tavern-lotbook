# Lotbook threat model

Última revisão: 2026-11-25

Assets include escrowed ugnot, payout balances, lot and bid state, the deployer key and passphrase, unrevealed salts and amounts, and the integrity and availability of gnoweb pages.

The wallet and CLI sign Gno calls crossing into the realm. Caller identity comes from the previous user realm. The contract trusts the chain for time, origin coins, transaction rollback, and banker transfers. Users control lot text, commitment strings, reveal inputs, attached coins, IDs, and render paths. Gnoweb consumes realm-generated Markdown. The deploy script crosses from local secrets to the Onyx RPC after human authorization.

| ID | Threat | Control and verification |
|---|---|---|
| T1 | Spoofed seller or bidder, or calls routed through another realm | Direct-user requirement, seller-only cancellation, seller bid rejection and bidder-specific commitments. `TestBidRules`, `TestUnsoldRefundAndCancel`, and `TestSealedBidRejectsBadDepositAndCommitment` exercise auction rules. |
| T2 | Funds stranded by wrong auction entry point or paid twice | Auction-type guards, terminal status, pending balances cleared on withdrawal. `TestBidRejectsSealedLot`, `TestEnglishOnlyOperationsCannotStrandSealedDeposits`, `TestSealedSettlementCannotPayTwice`, and `TestWithdrawRejectsZeroAndRepeat`. |
| T3 | Commitment guessed or reveal stolen | SHA-256 commitment binds bidder and lot; bidders must use fresh unpredictable salts. Test `TestSealedBidRejectsLateCommitAndInvalidRevealWithoutConsumingReveal` covers mismatched reveal and retry. Addresses, deposit amounts and reveal transactions are public on-chain. |
| T4 | Stored markup changes a catalog or lot page | Encode HTML delimiters and escape Markdown structural characters. `TestRenderEscapesUserSuppliedMarkdown` and `TestRenderEscapesHTMLDelimiters` inspect realm output. Onyx gnoweb rendering remains unmeasured. |
| T5 | Oversized state or render work | 120/2,000-byte input limits, 128 English bids and 64 sealed commitments per lot. `TestLotTextByteLimits`, `TestEnglishAuctionCapsRenderedBidHistory`, and `TestSealedBidCapsParticipants`. Catalog growth with total lot count remains a risk. |
| T6 | Signing secrets or test fixtures reach a public release | Secret paths remain local, history is scanned by the gate, and deployment requires explicit confirmation. Gno harness balances are simulated and provide no evidence of a real broadcast. |

Public-node compromise, browser extensions, testnet governance and physical item delivery are outside the realm's control. This model records local controls and does not constitute an Onyx security audit.
