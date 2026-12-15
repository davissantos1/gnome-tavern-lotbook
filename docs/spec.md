# Lotbook specification

Lotbook is a Gno.land realm for sellers to create ugnot-denominated lots and bidders to participate in English or sealed-bid auctions. Gnoweb provides a read-only catalog and lot pages. Users sign state changes using a wallet or the CLI.

The current event requirements and the 2026-12-11 mainnet update are recorded in [REGRAS_OFICIAIS.md](../REGRAS_OFICIAIS.md). The deadline is 2026-12-18 01:00 UTC. A working Onyx testnet deployment, a Gno.land mainnet deployment with its URL and package path at the top of the build Details, public source, README, working demo video, and short description are required. The rubric weights technical quality 40%, user appeal 20%, creativity 20%, and documentation/demo 20%. The official Gno.land update on 2026-12-14 says a build that did not receive GNOT was not selected for the next review and will not be eligible for prizes, while still listing a second batch. The owner must verify this build's funding/GPAS state and clarify any ambiguity with the organizer. The package path is permanent on mainnet; only deploy after final review and a successful read-only estimate with confirmed funds. The project record has no measured judging gap or evidence supporting the protocol's 30% threshold. Recheck eligibility and full terms before release.

| ID | Acceptance criterion | Verification |
|---|---|---|
| A1 | English bidding enforces reserve and increment, rejects foreign denominations, and credits displaced bidders for withdrawal. | `make test` runs bid and withdrawal regressions. |
| A2 | Sealed commitments bind lot, bidder, amount and salt. Reveal enforces its window and only an eligible bid can win. A correctly revealed positive below-reserve bid within the deposit cap is refundable. | `make test` runs commit/reveal, tie-break and below-reserve settlement tests. |
| A3 | English entry points reject sealed lots; settlement and withdrawal cannot pay twice. | `make test` runs type isolation and repeat-call regressions. |
| A4 | Catalog and detail encode lot text and enforce title and description input limits of 120 and 2,000 bytes. | `make test` runs output and byte-boundary regressions. |
| A6 | No number of earlier bids or commitments can block a new English bid or sealed commitment; settlement does not iterate over bidders. | `make test` (`lotbook_limits_test.gno`). |
| A7 | The catalog renders at most 50 lots per page, newest first, and every link stays inside the realm. | `make test`; `make smoke`. |
| A8 | `addpkg` and one English and one sealed auction succeed as real transactions within the deploy script limits, leaving no ugnot in the realm. | `make smoke` (local node). |
| A5 | Organizer can open the Onyx realm, public source and working demo video. | Davi records the deployed package URL, transaction hash, repository and video URLs before submission. |
| A9 | The exact reviewed package is deployed at its permanent address-based path on mainnet; the build Details show the mainnet URL and package path. | Record the transaction hash and verify the live render and source after a successful `-simulate only` estimate and observed balance check. |

Fiat payments, item delivery, and custody of user wallet keys are outside scope. Mainnet deployment is in scope as a contest requirement, but it is a permanent external action and remains gated on a final cold Muse review, a fresh terms and eligibility check, safe cost estimation, a rotated deploy credential, and sufficient observed balance. Davi owns wallet signing and any public release or submission.
