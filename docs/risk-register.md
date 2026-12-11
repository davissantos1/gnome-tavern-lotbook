# Risk and compliance register

Última revisão: 2026-12-10

Owner: Davi. Triage uses the project-recorded organizer rules and the checked-in realm and deployment script. Legal basis and publication approval are pending.

| Data | Subject and purpose | Location, access and retention | Basis and external party |
|---|---|---|---|
| Seller and bidder wallet addresses and auction activity | Participants, attribution of lots and bids, settlement and refunds | Public Onyx transaction and state history after deployment. The project cannot erase chain history. Local tests use deterministic fixtures. | Pseudonymous data could identify someone when linked to other records. Davi to assess legal basis and public-chain disclosure before deployment. |
| Lot title and description | Sellers and any person mentioned, display of listings | Text is public and persistent after deployment. The realm has no deletion flow. | Avoid personal identifiers in demo listings. Davi to assess participant notice and handling before publication. |
| Account and winner identity/tax data | Entrant, contest administration and conditional prize processing | DoraHacks/organizer systems if required. Retention and international processing terms need confirmation. The realm has no fields for these documents. | Davi handles KYC and any W-8BEN directly with authorized parties if requested. |

| ID | Category | Likelihood / impact | Mitigation and residual exposure | Owner | Status and source |
|---|---|---|---|---|---|
| R1 | Escrow integrity | Medium / high | Separate auction entry points, exact denomination checks, pull refunds, single settlement and regression tests. Onyx rollback and single-transaction gas remain unmeasured. | Davi | Open for deployment verification. Realm and tests reviewed 2026-11-25. |
| R2 | Account and wallet | Medium / high | Wallet and passphrase paths are ignored by Git. Deployment requires a confirmed balance and explicit broadcast acknowledgment. Public faucet and RPC availability are dependencies. | Davi | Open. [Deployment script](../scripts/deploy_onyx.sh) reviewed 2026-11-25. |
| R3 | ToS and licensing | High / high | Publish only after reviewing rights to source and dependencies and approving licensing. Use Lotbook branding and retain live Onyx, public repo and video links before submission. | Davi | Open. [Organizer rules as recorded](../REGRAS_OFICIAIS.md), read 2026-11-23 and reread 2026-11-25. |
| R4 | Privacy and transfer | Medium / high | Demo with dedicated testnet addresses and fictional item text. Never commit wallet files or winner identity documents. Assess public-chain retention and external processing before publication. | Davi | Open. [Contest reread](../STATUS_COMP.md) and realm, 2026-11-25. |
| R5 | Availability | Medium / medium | Catalog paginated, no participation caps per ADR 0005, constant-time settlement. Unbounded commitment state can still grow; transaction cost and Onyx limits are [NOT MEASURED]. `addpkg` was measured on a local node at about 29M gas and 2.7M ugnot deposit; Onyx figures are [NOT MEASURED] until a verified deployment. | Davi | Open for deployment verification. `make smoke`, 2026-12-10; no-cap regression, 2026-12-11. |
| R7 | Auction integrity | Medium / medium | Shill bidding from a second address and delivery of the physical item cannot be enforced on-chain. The README must not claim otherwise. | Davi | Accepted for a testnet demo, 2026-12-10. |
| R6 | Judging and prize | High / high | Keep test metrics separate from the organizer rubric. Obtain and cite an official numeric result before creating a replica fixture. Verify KYC and prize terms if selected. | Davi | Open. [Contest rules](../REGRAS_OFICIAIS.md) and [status](STATUS.md), 2026-11-25. |

The repository contains a software realm and local/testnet scripts. It has no radio equipment, vehicle integration, or physical installation triggering those protocol categories.
