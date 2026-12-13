# Risk and compliance register

Última revisão: 2026-12-13

Owner: Davi. Triage uses the official organizer rules checked 2026-12-13, the checked-in realm, and the deployment scripts. The current rules require both testnet and mainnet deployments, public source, a working demo video, and a project description. Legal basis and publication approval remain owner-gated.

| Data | Subject and purpose | Location, access and retention | Basis and external party |
|---|---|---|---|
| Seller and bidder wallet addresses and auction activity | Participants, attribution of lots and bids, settlement and refunds | Public Onyx transaction and state history after deployment. The project cannot erase chain history. Local tests use deterministic fixtures. | Pseudonymous data could identify someone when linked to other records. Davi to assess legal basis and public-chain disclosure before deployment. |
| Lot title and description | Sellers and any person mentioned, display of listings | Text is public and persistent after deployment. The realm has no deletion flow. | Avoid personal identifiers in demo listings. Davi to assess participant notice and handling before publication. |
| Account and winner identity/tax data | Entrant, contest administration and conditional prize processing | DoraHacks/organizer systems if required. Retention and international processing terms need confirmation. The realm has no fields for these documents. | Davi handles KYC and any W-8BEN directly with authorized parties if requested. |

| ID | Category | Likelihood / impact | Mitigation and residual exposure | Owner | Status and source |
|---|---|---|---|---|---|
| R1 | Escrow integrity | Medium / high | Separate auction entry points, exact denomination checks, pull refunds, single settlement and regression tests. Current local tests pass; Onyx rollback and single-transaction gas remain unmeasured. | Davi | Open for deployment verification. Local test evidence in [status](STATUS.md), 2026-12-13. |
| R2 | Exposed deployer credential | High / high | A temporary Round-15 review copy included ignored deploy credentials. Treat the deployer credential as exposed: do not use it. Before funding or deployment, abandon or replace it and review whether the Onyx account has recoverable test funds. No key rotation or transaction occurred. | Davi | Open; owner decision required. Incident documented in [release gates](../DAVI_ACAO.md), 2026-12-13. |
| R3 | ToS and licensing | High / high | Recheck source/dependency rights and full organizer terms immediately before release. Preserve Lotbook branding and provide the required live Onyx and mainnet links, public repository, demo video, and description. | Davi | Open. [Official rules](../REGRAS_OFICIAIS.md), checked 2026-12-13; refresh before release. |
| R4 | Privacy and transfer | Medium / high | Demo with dedicated testnet addresses and fictional item text. Never commit wallet files or winner identity documents. Public mainnet addresses and auction activity are persistent and cannot be erased; assess disclosure and external processing before release. | Davi | Open. [Official rules](../REGRAS_OFICIAIS.md) and [release gates](../DAVI_ACAO.md), 2026-12-13. |
| R5 | Availability and state growth | Medium / medium | Catalog is paginated; English bid history is bounded; sealed settlement is constant time. Commitment state can grow without a lot/bidder cap. Large-state gas and Onyx limits are not measured. | Davi | Open for deployment verification. Local tests do not establish chain capacity. |
| R6 | Judging and prize | High / high | Keep local tests separate from organizer judging. No official numeric project score is available. Verify current eligibility, KYC and payment terms if selected. | Davi | Open. [Official rules](../REGRAS_OFICIAIS.md) and [status](STATUS.md), 2026-12-13. |
| R7 | Auction integrity | Medium / medium | Shill bidding from a second address and delivery of physical items cannot be enforced on-chain. Do not claim the realm guarantees either. | Davi | Accepted residual risk for a demo; disclosed in README. |
| R8 | Permanent mainnet deployment and funding | High / high | Mainnet package paths and chain state are permanent. Require a live read-only simulation of the exact package, fresh balance/gas/path checks, and a separate explicit broadcast acknowledgment. No mainnet deployer account or verified deployment cost exists. | Davi | Release blocked; see [release gates](../DAVI_ACAO.md) and [official rules](../REGRAS_OFICIAIS.md), 2026-12-13. |

The repository contains a software realm and local/testnet/mainnet scripts. It has no radio equipment, vehicle integration, or physical installation triggering those protocol categories.
