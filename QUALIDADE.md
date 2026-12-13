---
nivel: N3
tipo: hackathon
---
# Project quality

Last reviewed: 2026-12-13

| Classification question | Lotbook |
|---|---|
| Reversibility | Local tests are disposable. Onyx broadcasts, public source publication, and contest submission are external actions. |
| Assets at risk | The realm holds bidders' testnet ugnot and the deployer signs with a local wallet. |
| Users | Sellers and bidders use the realm. Judges and visitors use the public testnet demo. |
| Cost of failure | Escrow errors can strand deposits. Missing entry requirements can disqualify Lotbook from prize consideration. |

**N3** applies because of third-party escrow and irreversible contest actions. This is a judged hackathon. The rubric and judge-replication dependency are recorded in [STATUS](docs/STATUS.md).

The archived milestone review identifies Forja as builder and agy as reviewer. Codex maintains the implementation and local regression work. Claude Round 18 (2026-12-13) gave the exact candidate at `758b559bb` a local technical/package PASS and a release-readiness FAIL. Its follow-up observations produced the current source-repository candidate; a fresh exact-candidate review is pending. The N3 gate still has archived critical/high release finding REV-08 open. The local security gate has passed after the current renderer and mutation-runner edits. An independent release security audit remains outstanding.

Davi owns the wallet and faucet interaction, on-chain deployment, repository and demo publication, terms and contest submission, and any winner-only KYC or prize claim.

Template adopted on 2026-11-24 from Brain/Template 2.1.0.
