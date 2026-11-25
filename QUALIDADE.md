---
nivel: N3
tipo: hackathon
---
# Project quality

Última revisão: 2026-11-25

| Classification question | Lotbook |
|---|---|
| Reversibility | Local tests are disposable. Onyx broadcasts, public source publication, and contest submission are external actions. |
| Assets at risk | The realm holds bidders' testnet ugnot and the deployer signs with a local wallet. |
| Users | Sellers and bidders use the realm. Judges and visitors use the public testnet demo. |
| Cost of failure | Escrow errors can strand deposits. Missing entry requirements can disqualify Lotbook from prize consideration. |

**N3** applies because of third-party escrow and irreversible contest actions. This is a judged hackathon. The rubric and judge-replication dependency are recorded in [STATUS](docs/STATUS.md).

The archived milestone review identifies Forja as builder and agy as reviewer. Codex wrote and ran the follow-up regressions and fixes on 2026-11-25. The independent cold review and release security audit are outstanding.

Davi owns the wallet and faucet interaction, on-chain deployment, repository and demo publication, terms and contest submission, and any winner-only KYC or prize claim.

Template adopted on 2026-11-24 from Brain/Template 2.1.0.
