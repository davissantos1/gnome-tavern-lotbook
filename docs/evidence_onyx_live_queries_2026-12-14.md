---
date: 2026-12-14
author: OpenCode_operator
scope: read-only live Onyx queries, no transaction, no wallet unlock
rpc: https://rpc.onyx.testnets.gno.land:443
gnokey: v1.8.0 (local ~/.gno/bin; the docs' pinned toolchain is v1.8.1)
---

# Live Onyx query evidence — 2026-12-14 00:40 BRT

Read-only `gnokey query` calls against the public Onyx testnet RPC. No key was
unlocked, no transaction was built or broadcast, no faucet was called, and no
secret file was read. Address used is the public deployer address already recorded
in `docs/STATUS.md`.

## Results

| Query | Raw response | Meaning |
|---|---|---|
| `auth/gasprice` | `height: 0` / `data: { "gas": "1000", "price": "1ugnot" }` | Supported. 1 ugnot per 1000 gas. |
| `params/vm:p:default_deposit` | `height: 0` / `data: "100000000ugnot"` | Supported. Default storage-deposit parameter = 10^8 ugnot. |
| `bank/balances/g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg` | `height: 0` / `data: "100000000ugnot"` | The deployer address now holds 100,000,000 ugnot (100 GNOT). |
| `vm/qpkgmeta_json` for `gno.land/r/g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg/lotbook` | `{"path":".../lotbook","status":"absent"}` | Package path is free; only `absent` permits deployment. |

The exact-path parser accepted the live payload:
`gnokey query vm/qpkgmeta_json ... | python3 scripts/parse_package_status.py <rpc> <pkgpath>`
printed `absent` and exited 0.

## Consequence for `deploy_onyx.sh` (arithmetic only, nothing executed)

With `GAS_WANTED=40000000` and the live rate above,
`gas_fee = (40000000 * 1 * 110 + 1000 * 100 - 1) / (1000 * 100) = 44000` ugnot.
`REQUIRED_UGNOT = 44000 + 100000000 = 100044000` ugnot.

Current balance is `100000000` ugnot, so the current fail-closed preflight cancels
the deploy with a **44,000 ugnot (0.044 GNOT) deficit**. The gate is conservative:
it requires balance ≥ fee + the full live `default_deposit` cap, while the chain
charges only the actual storage deposit (a `-simulate only` run previously reported
about 2.7M ugnot for this package). Options, in order of owner risk:

1. Obtain at least 44,000 ugnot more on Onyx (faucet; needs Davi's captcha).
2. Change the preflight to derive the requirement from a `-simulate only`
   `TOTAL TX COST` before broadcast instead of the deposit cap. This is a real
   code change with money-adjacent risk and needs its own tests and a Claude
   review after the quota reset; do not land it unreviewed.

## Limits

- `gnokey` in this environment is v1.8.0, not the v1.8.1 pinned in the project
  docs. Query output shape is identical, but toolchain parity is not established.
- `height: 0` is the same shape seen for these queries before; the node reports
  the current state without a height for ABCI queries.
- Nothing here proves a transaction would succeed: the deploy simulation, the
  `-max-deposit` acceptance and the actual broadcast remain unverified.
