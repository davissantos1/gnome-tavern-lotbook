# Lotbook threat model

Last reviewed: 2026-12-13

Assets include escrowed ugnot, payout balances, lot and bid state, the deployer key and passphrase, unrevealed salts and amounts, the permanent mainnet package path, and the integrity and availability of gnoweb pages.

The wallet and CLI sign Gno calls crossing into the realm. Caller identity comes from the previous user realm. The contract trusts the chain for time, origin coins, transaction rollback, and banker transfers. Users control lot text, commitment strings, reveal inputs, attached coins, IDs, and render paths. Gnoweb consumes realm-generated Markdown. The deployment scripts cross from local secrets to Onyx or mainnet RPCs only after explicit owner confirmation. Mainnet package paths and public-chain transactions are permanent.

| ID | Threat | Control and verification |
|---|---|---|
| T1 | Spoofed seller or bidder, or calls routed through another realm | Direct-user requirement, seller-only cancellation, seller bid rejection and bidder-specific commitments. `TestBidRules`, `TestUnsoldRefundAndCancel`, and `TestSealedBidRejectsBadDepositAndCommitment` exercise auction rules. |
| T2 | Funds stranded by wrong auction entry point or paid twice | Auction-type guards, terminal status, pending balances cleared on withdrawal. `TestBidRejectsSealedLot`, `TestEnglishOnlyOperationsCannotStrandSealedDeposits`, `TestSealedSettlementCannotPayTwice`, and `TestWithdrawRejectsZeroAndRepeat`. |
| T3 | Commitment guessed or reveal stolen | SHA-256 commitment binds bidder and lot; bidders must use fresh unpredictable salts. Test `TestSealedBidRejectsLateCommitAndInvalidRevealWithoutConsumingReveal` covers mismatched reveal and retry. Addresses, deposit amounts and reveal transactions are public on-chain. |
| T4 | Stored markup changes a catalog or lot page | Encode HTML delimiters, escape Markdown structural characters and list markers, and neutralize code-block indentation. `TestRenderEscapesUserSuppliedMarkdown`, `TestRenderEscapesHTMLDelimiters`, and `TestRenderEscapesLeadingBlockMarkdownMarkers` cover these inputs. On-chain gnoweb rendering remains unmeasured. |
| T5 | Lockout or unaffordable work caused by many bids, bidders or lots | No participation caps: the English history is a 128-record window (ADR 0004), sealed settlement is constant time (ADR 0005), the catalog is paginated, text is limited to 120/2,000 bytes. `lotbook_limits_test.gno`. Gas as lots and bidders grow by thousands is [NÃO MEDIDO]. |
| T7 | A bidder who does not like the outcome withholds the reveal | Fixed deposit is forfeited to the seller. The seller cannot bid from the same address, but a second address is not detectable; shill bidding is an accepted residual risk of any pseudonymous auction. |
| T6 | Signing secrets or test fixtures reach a public release | Ignore local credential paths, scan Git history, and keep deployment behind explicit confirmation. A prior Round-15 review copy included ignored deploy key material; treat the entire wallet as compromised and abandon it. Changing only the passphrase does not revoke the key. No replacement wallet or transaction has been confirmed. Check whether Onyx test funds are recoverable without reusing the old key. |
| T8 | Permanent mainnet deployment is unaffordable or targets the wrong package | Require a funded account, live gas/deposit query, exact package path, read-only simulation, fresh balance/path checks, and a separate typed broadcast confirmation. The mainnet account does not exist and actual deployment cost is unmeasured; no mainnet transaction has occurred. |

Public-node compromise, browser extensions, chain governance, mainnet permanence, and physical item delivery are outside the realm's control. This model records local controls and does not constitute an Onyx or mainnet security audit. No public release or deployment has occurred.
