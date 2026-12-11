# Lotbook release gates

The user authorized work on this active competition. External release is gated on an explicit Claude PASS for the final candidate and a fresh check of the organizer rules and eligibility. No release has happened yet.

## Current state

- The package is local-only and undeployed. The latest Onyx query timed out; the mainnet query returned `height: 0` and `data: ""`.
- The real Gno v1.8.1 mainnet `-simulate only` attempt reached RPC and failed with `UnknownAddressError`: the deployer account does not exist on mainnet. No transaction was broadcast. Exact mainnet gas/deposit cost still requires a funded account. Current Gno docs show the expected simulation shape (`HEIGHT: 0`, empty `TX HASH`), define `TOTAL TX COST` as gas fee plus storage deposit, and describe `-max-deposit` as a cap; the deploy script assumptions still need confirmation against the first funded mainnet simulation.
- The Onyx deploy script requires at least 4,050,000 ugnot: 50,000 for fees and up to 4,000,000 for the package deposit. It checks the RPC balance and requires `DEPLOY LOTBOOK ONYX` before broadcasting.
- Mainnet deployment uses chain `gnoland-1` at `https://rpc.gno.land/` and the same key as the testnet build. Mainnet has no faucet; Gno.land docs now say transfers were unlocked after launch. The official page says there will be no funding batch after 2026-12-16.
- `scripts/deploy_mainnet.sh` now simulates by default, checks live gas price, storage-deposit limit, balance, and package-path occupancy. `--broadcast` is a separate path that repeats the balance/path checks and requires `DEPLOY LOTBOOK MAINNET PERMANENTLY`. Its balance threshold comes from the current simulation output, not an Onyx estimate.
- The repository is private. Testnet/mainnet deployment, the public repository, demo video and DoraHacks build are still outstanding. The deadline is 2026-12-17 22:00 BRT; it was refreshed from the official page on 2026-12-11.
- Current local evidence and the remaining blockers are tracked in `docs/STATUS.md` and `RESULTADO.md`.

## Release sequence

1. Obtain Claude's explicit PASS for the final code, package and documentation.
2. Refresh official requirements, deadline, eligibility and licensing. The page checked on 2026-12-11 requires testnet and mainnet deployments by 2026-12-18 01:00 UTC, and its final funding batch screens eligible builds by 2026-12-16 01:00 UTC.
3. Confirm sufficient Onyx funds through the guarded script. If the faucet requires a CAPTCHA or personal input, stop for the user rather than bypassing it or inventing information.
4. Deploy Lotbook to Onyx and verify the live render; record its path and transaction.
5. Publish the allowed repository and demo and submit the Onyx build early enough for GPAS and initial screening by 2026-12-15 22:00 BRT / 2026-12-16 01:00 UTC. Confirm the live build and its contents before submission.
6. Check for mainnet GNOT at the same deployer address. Run `scripts/deploy_mainnet.sh` for a read-only simulation. On the first funded response, compare the real output to the fail-closed parser and tests; confirm total cost includes gas and actual storage deposit, while `-max-deposit` is only a ceiling. The broadcast cap equals the simulated storage fee exactly; a fee increase safely rejects the transaction and requires a fresh simulation, though an attempted transaction may still consume gas. If funds cover the verified measured cost, deploy using `--broadcast` and the required mainnet confirmation, then verify the render and record the permanent package path and transaction hash.
7. If selected and funded in the final batch (scheduled 2026-12-16 10:00 BRT / 13:00 UTC), edit the existing DoraHacks build through **My BUIDLs → build → Edit → Details**, add the mainnet link and package path at the top, and save before 2026-12-17 22:00 BRT / 2026-12-18 01:00 UTC. If not funded, obtain enough GNOT independently before attempting the permanent deployment; otherwise the mainnet requirement cannot be met. Recheck every updated entry field against current rules.

The user authorized these release actions after the stated gates. Never infer identity, tax or KYC answers; those remain user-provided if requested after a win.

## Repeatable local checks

Run `make test && make lint` from the repository root. The dated totals and gate output belong in `docs/STATUS.md`.
