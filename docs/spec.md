# Lotbook specification

Lotbook is a Gno.land realm for sellers to create ugnot-denominated lots and bidders to participate in English or sealed-bid auctions. Gnoweb provides a read-only catalog and lot pages. Users sign state changes using a wallet or the CLI.

The [recorded contest rules](../REGRAS_OFICIAIS.md) cite DoraHacks on 2026-11-23. The [2026-11-25 reread](../STATUS_COMP.md) records global entry for adults subject to sanctions exclusions, with Brazil outside the listed exclusions. The entry deadline recorded in the rules is 2026-12-18 01:00 UTC. A live Gno.land testnet deployment, public source, README, demo video, and short description are required. The rubric weights technical quality 40%, user appeal 20%, creativity 20%, and docs/demo 20%. The project record has no visible count of rival submissions, measured judging gap, or estimate supporting the protocol's 30% threshold. Eligibility and permission for reuse, AI assistance, and submission remain subject to Davi's review of the organizer's terms.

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

Mainnet deployment, fiat payments, item delivery, and custody of user wallet keys are outside scope.
