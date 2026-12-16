# Lotbook release gates

## State checked 2026-12-15 22:43 UTC

- Davi created the replacement keybase at `~/.gnokey-lotbook-onyx-fresh`;
  read-only `gnokey list` confirmed its public address matches the one he
  supplied. A fresh official Onyx RPC read-only query reconfirmed
  `300000000ugnot` (300 GNOT). No transaction was signed or sent.
- Davi confirmed that no DoraHacks BUIDL exists yet. The recorded final GNOT
  screening cutoff is 2026-12-16 01:00 UTC / Dec 15 22:00 BRT, about 2h17 away.
  Without Onyx
  deployment, BUIDL submission, GPAS approval, and initial screening by then,
  eligibility is not established. The old exposed wallet remains compromised
  unless revoked; whether it has been retired/revoked is unconfirmed, so do not
  reuse it.
- Onyx and mainnet scripts now accept external keybase/address/password paths,
  enforce private permissions, bind the selected key to the configured address,
  validate key names, and check symlink and resolved paths against gitignore.
  The full local suite passed 408 Python tests and the Gno realm suite; lint and
  security checks passed. Muse Round76 returned technical PASS on the exact
  candidate; earlier review findings are resolved. The
  full N3 gate has two failures: remote CI is unreadable without
  authenticated `gh`, and REV-08 awaits real release artifacts. Evidence:
  `docs/STATUS.md`.

The user authorized work on this active competition. External release is gated on a PASS from the final cold Muse review, a complete security audit, and a fresh check of organizer rules and eligibility. Wallet signing is owner-controlled. No release or submission has happened.

## Current state

- The package is local-only and undeployed. Earlier Onyx faucet/RPC requests returned anti-IP throttling and transaction timeout errors; the user contacted support. Do not bypass verification or retry an uncertain transaction. The mainnet query returned `height: 0` and `data: ""`.
- The real Gno v1.8.1 mainnet `-simulate only` attempt reached RPC and failed with `UnknownAddressError`: the deployer account does not exist on mainnet. No transaction was broadcast. Exact mainnet gas/deposit cost still requires a funded account. Current Gno docs show the expected simulation shape (`HEIGHT: 0`, empty `TX HASH`), define `TOTAL TX COST` as gas fee plus storage deposit, and describe `-max-deposit` as a cap; the deploy script assumptions still need confirmation against the first funded mainnet simulation.
- The Onyx deploy script recomputes the required amount from the live gas price plus a two-times staged-byte storage estimate, bounded by the live `default_deposit`; the old 4,050,000 ugnot value is historical and must not be used as a current funding target. It checks the RPC balance and requires `DEPLOY LOTBOOK ONYX` before broadcasting.
- Mainnet deployment uses chain `gnoland-1` at `https://rpc.gno.land/` and the same key as the testnet build. Mainnet has no faucet; Gno.land docs now say transfers were unlocked after launch. The official page says there will be no funding batch after 2026-12-16.
- **Network release change (checked 2026-12-15 16:17 UTC):** read-only `/status` reports mainnet `v1.9.0` at height 2307176 and Onyx `v1.9.0-rc.2` at height 1881241, both not catching up (`curl -fsSL https://rpc.gno.land/status`; `curl -fsSL https://rpc.onyx.testnets.gno.land/status`). Official issue #6633 confirms mainnet resumed at block 2300803 and Onyx at 1861503; mainnet close-out remains pending: https://github.com/gnolang/gno/issues/6633. Official mainnet and Onyx releases share commit `fc88fda08`. The project toolchain remains pinned to v1.8.1; official v1.9.0 Linux binaries have been checksum-verified locally. A complete local v1.9.0 smoke passed on 2026-12-15 (see `docs/STATUS.md` and `scripts/smoke_local.py`). Repeat it if the realm or toolchain changes, and recheck live RPC/version, storage price, simulation and parser before deployment.
- `scripts/deploy_mainnet.sh` now simulates by default, checks live gas price, storage-deposit limit, balance, and package-path occupancy. `--broadcast` is a separate path that repeats the balance/path checks and requires `DEPLOY LOTBOOK MAINNET PERMANENTLY`. Its balance threshold comes from the current simulation output, not an Onyx estimate.
- The repository is private. Testnet/mainnet deployment, the public repository, demo video and DoraHacks build are still outstanding. The deadline is 2026-12-17 22:00 BRT. The official Gno account reiterated at 2026-12-15 16:14 UTC that the second and final GNOT cutoff is 2026-12-16 01:00 UTC, with payment by 13:00 UTC. For the batch, the build must be submitted, pass testnet GPAS and pass initial screening before the cutoff; GNOT goes to the testnet deploy address, one per address. Builds that do not receive GNOT are not prize-eligible. See `REGRAS_OFICIAIS.md`. Davi must verify the actual build selection and GPAS state in DoraHacks; do not assume eligibility.
- A prior review copy exposed the deploy key material. Treat the entire old wallet as compromised and abandon it; changing only its passphrase does not revoke the key. Davi must create a fresh deployer wallet in the local secure environment before any deploy or funding. Do not share its seed, private key or passphrase. The new address changes the permanent package path, so confirm the DoraHacks build and any GNOT allocation can use that address before proceeding.
- Current local evidence and the remaining blockers are tracked in `docs/STATUS.md` and `RESULTADO.md`.

## Release sequence

1. Round 43 Muse returned a code PASS and all 18 candidate hashes were verified locally. Complete the full pre-release security audit before release.
2. Davi confirmed on 2026-12-15 that no DoraHacks build exists yet. To be considered for the final GNOT batch, the package must be deployed on Onyx, submitted on DoraHacks, pass Onyx GPAS and initial screening by 2026-12-16 01:00 UTC / 2026-12-15 22:00 BRT. GNOT goes to the testnet deploy address. This cutoff is imminent; verify the live organizer status. The final submission deadline is 2026-12-18 01:00 UTC, but a late build is not eligible for the GNOT batch or prizes unless the organizer confirms otherwise.
3. Davi created a fresh deployer key at `~/.gnokey-lotbook-onyx-fresh` and confirmed its public address. The address is funded with 300 GNOT on Onyx by read-only RPC evidence. The old deployer wallet remains compromised and its revocation/retirement status needs confirmation; do not reuse it. Confirm any build/allocation uses the fresh address.
4. Confirm sufficient Onyx funds through the guarded script. If the faucet requires a CAPTCHA, verification or personal input, stop for the user rather than bypassing it or inventing information.
5. Deploy Lotbook to Onyx and verify the live render; record its path and transaction.
6. With Davi's approval at the publication gate, make the repository public, prepare the demo and submit an improved Onyx build only if DoraHacks confirms it remains eligible. Confirm GPAS and the live build contents before submission; only the newest build is judged.
7. Check for mainnet GNOT at the same deployer address. Run `scripts/deploy_mainnet.sh` for a read-only simulation. On the first funded response, compare the real output to the fail-closed parser and tests; confirm total cost includes gas and storage deposit, while `-max-deposit` is only a ceiling. If funds cover the verified cost, Davi signs via the guarded `--broadcast` path; then verify the render and record the permanent package path and transaction hash.
8. If selected and funded, update the existing DoraHacks build through **My BUIDLs → build → Edit → Details**, add the mainnet link and package path at the top, and save before 2026-12-17 22:00 BRT / 2026-12-18 01:00 UTC. Recheck every entry field against current rules.

The user authorized completion of the technical work. Public repository changes, DoraHacks submission and wallet signatures remain owner actions for Davi to confirm at the release gate. Never infer identity, tax or KYC answers; those remain user-provided if requested after a win.

## Repeatable local checks

Run `make test && make lint` from the repository root. The dated totals and gate output belong in `docs/STATUS.md`.
