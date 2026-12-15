# Lotbook release gates

The user authorized work on this active competition. External release is gated on a PASS from the final cold Muse review, a complete security audit, and a fresh check of organizer rules and eligibility. Wallet signing is owner-controlled. No release or submission has happened.

## Current state

- The package is local-only and undeployed. Earlier Onyx faucet/RPC requests returned anti-IP throttling and transaction timeout errors; the user contacted support. Do not bypass verification or retry an uncertain transaction. The mainnet query returned `height: 0` and `data: ""`.
- The real Gno v1.8.1 mainnet `-simulate only` attempt reached RPC and failed with `UnknownAddressError`: the deployer account does not exist on mainnet. No transaction was broadcast. Exact mainnet gas/deposit cost still requires a funded account. Current Gno docs show the expected simulation shape (`HEIGHT: 0`, empty `TX HASH`), define `TOTAL TX COST` as gas fee plus storage deposit, and describe `-max-deposit` as a cap; the deploy script assumptions still need confirmation against the first funded mainnet simulation.
- The Onyx deploy script recomputes the required amount from the live gas price plus a two-times staged-byte storage estimate, bounded by the live `default_deposit`; the old 4,050,000 ugnot value is historical and must not be used as a current funding target. It checks the RPC balance and requires `DEPLOY LOTBOOK ONYX` before broadcasting.
- Mainnet deployment uses chain `gnoland-1` at `https://rpc.gno.land/` and the same key as the testnet build. Mainnet has no faucet; Gno.land docs now say transfers were unlocked after launch. The official page says there will be no funding batch after 2026-12-16.
- `scripts/deploy_mainnet.sh` now simulates by default, checks live gas price, storage-deposit limit, balance, and package-path occupancy. `--broadcast` is a separate path that repeats the balance/path checks and requires `DEPLOY LOTBOOK MAINNET PERMANENTLY`. Its balance threshold comes from the current simulation output, not an Onyx estimate.
- The repository is private. Testnet/mainnet deployment, the public repository, demo video and DoraHacks build are still outstanding. The deadline is 2026-12-17 22:00 BRT. The 2026-12-14 official Gno update says a build that did not receive GNOT was not selected for the next review and is not prize-eligible, while still listing a second GNOT batch. Davi must verify the build's selection and GPAS state in DoraHacks and ask the organizer if eligibility is unclear.
- A prior review copy exposed the deploy key material. Treat the entire old wallet as compromised and abandon it; changing only its passphrase does not revoke the key. Davi must create a fresh deployer wallet in the local secure environment before any deploy or funding. Do not share its seed, private key or passphrase. The new address changes the permanent package path, so confirm the DoraHacks build and any GNOT allocation can use that address before proceeding.
- Current local evidence and the remaining blockers are tracked in `docs/STATUS.md` and `RESULTADO.md`.

## Release sequence

1. Round 43 Muse returned a code PASS and all 18 candidate hashes were verified locally. Complete the full pre-release security audit before release.
2. Davi confirms official GNOT allocation, GPAS status, prize eligibility and whether an improved BUIDL can still enter the final screening. The 2026-12-14 account update still lists the second-batch cutoff at 2026-12-16 01:00 UTC and the final deadline at 2026-12-18 01:00 UTC.
3. Abandon the compromised deployer wallet and create a fresh deployer key locally. Do not reuse the old key or merely change its passphrase; never read, reuse or disclose its secret material. Confirm the new public address matches the build and any required funding before proceeding.
4. Confirm sufficient Onyx funds through the guarded script. If the faucet requires a CAPTCHA, verification or personal input, stop for the user rather than bypassing it or inventing information.
5. Deploy Lotbook to Onyx and verify the live render; record its path and transaction.
6. With Davi's approval at the publication gate, make the repository public, prepare the demo and submit an improved Onyx build only if DoraHacks confirms it remains eligible. Confirm GPAS and the live build contents before submission; only the newest build is judged.
7. Check for mainnet GNOT at the same deployer address. Run `scripts/deploy_mainnet.sh` for a read-only simulation. On the first funded response, compare the real output to the fail-closed parser and tests; confirm total cost includes gas and storage deposit, while `-max-deposit` is only a ceiling. If funds cover the verified cost, Davi signs via the guarded `--broadcast` path; then verify the render and record the permanent package path and transaction hash.
8. If selected and funded, update the existing DoraHacks build through **My BUIDLs → build → Edit → Details**, add the mainnet link and package path at the top, and save before 2026-12-17 22:00 BRT / 2026-12-18 01:00 UTC. Recheck every entry field against current rules.

The user authorized completion of the technical work. Public repository changes, DoraHacks submission and wallet signatures remain owner actions for Davi to confirm at the release gate. Never infer identity, tax or KYC answers; those remain user-provided if requested after a win.

## Repeatable local checks

Run `make test && make lint` from the repository root. The dated totals and gate output belong in `docs/STATUS.md`.
