# Lotbook release gates

## State checked 2026-12-16 03:25 UTC (supersedes the 01:39 block below)

- **Remote CI is readable and green for the previous SHA.** `gh` is authenticated as
  `davissantos1`, so the old "gh missing/unauthenticated" blocker is stale. Run
  `49704398134` (branch `ci/bd8dad178522`, commit `bd8dad1`) finished **success** in
  12m37s with `0 falha(s), 0 aviso(s)`; it was the first green remote CI for this repo.
- **New reviewed candidate pushed for exact-SHA CI:** code `39769c6` (Muse round-3 PASS,
  `docs/reviews/2026-12-16_muse_semgrep_setup_review_r3.md`), docs `eb8c5e3`, pushed to
  `ci/eb8c5e30767e`. Run `49708161345` finished **success in 12m59s** with `0 falha(s),
  0 aviso(s)` (`PASS make test/lint/security/mutation`); `ci_status.py` returns `CI green`.
- **Onyx balance rechecked read-only (2026-12-16 03:52 UTC):** the replacement address
  `g1hjrz8c4f3cmugkzep6p7gpfstkys69unzacjvc` holds **`300000000ugnot` (300 GNOT)** with
  `sequence: 0`, confirmed in three consecutive queries. **The 400 GNOT written here at 03:18
  UTC is wrong for this address** and was withdrawn: the `400000000ugnot` belongs to the
  retired address `g17vlcuv…`. 300 GNOT is still far above the preflight requirement
  (gas `44000ugnot`, deposit estimate `4220000ugnot`), so funds do not block the deploy.
- **Onyx deployment blocker is the key password file.** The last preflight
  (2026-12-16 01:58 UTC) stopped at `invalid account password`: `secrets/keypass` (mode 600,
  or `LOTBOOK_PASSWORD_FILE`) must contain the passphrase chosen for
  `lotbook-onyx-fresh`. Create it outside the repo or as an ignored `secrets/keypass`,
  tell the operator only that it is ready (never the password), and the operator can rerun
  the read-only preflight; only Davi approves the broadcast prompt.
- **Mainnet** has no faucet and the final GNOT screening cutoff (2026-12-16 01:00 UTC) has
  passed with no BUIDL on record. A mainnet deployment needs GNOT that Davi obtains from an
  eligible source; RPC/gnoweb may still be unstable during v1.9.0 infrastructure work.
- **REV-08 owner actions that remain (deadline 2026-12-17 22:00 BRT / 2026-12-18 01:00 UTC):**
  (1) create the key password file so the Onyx deploy can be simulated and then broadcast
  with Davi's approval; (2) make the GitHub repository public and add a license (choose the
  license; run `python3 scripts/public_release_check.py --root .` first — it must show only
  the license item as FAIL before flipping visibility and 0 failures after); (3) record
  the demo video; (4) submit the DoraHacks build with the public repo URL and the deployment
  evidence, after rechecking the official page. Nothing was signed, deployed, published or
  submitted by the operator.

## State checked 2026-12-16 01:39 UTC

- The final GNOT screening cutoff (2026-12-16 01:00 UTC / Dec 15 22:00 BRT)
  has passed. The last owner-reported status was no DoraHacks BUIDL; current
  submission, GPAS, initial screening, organizer exception, and prize eligibility
  remain unconfirmed. The final submission deadline recorded in
  `REGRAS_OFICIAIS.md` is 2026-12-18 01:00 UTC (Dec 17 22:00 BRT); recheck the
  official page before taking action.
- The last read-only Onyx RPC check on 2026-12-15 showed 300 GNOT. A mainnet
  balance query on 2026-12-16 failed at DNS resolution, so mainnet funding is
  unknown. No signing or broadcast occurred. The old exposed wallet remains
  unusable until its revocation is confirmed.
- Current full N3 gate at HEAD `933da81` has two failures: remote CI unreadable
  without authenticated `gh`, and release finding REV-08 still open. The new
  untracked `docs/reviews/review1.md` is low severity and does not close REV-08.
- The official Gno.land account now warns that mainnet gnoweb/RPC/indexer may
  be temporarily unavailable while v1.9.0 infrastructure is deployed; the
  project RPC DNS failure is consistent with service instability but its cause
  is not established. Recheck before simulation/deployment (`REGRAS_OFICIAIS.md`).
- Davi authorized publication of the private CI branch. Exact commit
  `933da81698d5500b0c2b0eaa4a81d32d4f8f05cb` was pushed to
  `ci/933da81` (62 commits beyond remote `main`), confirmed via read-only
  `git ls-remote`. `make ci-status` could not read workflow status because
  `gh` is missing/unauthenticated; CI is unknown, not green.
- Davi confirmed that no BUIDL exists. GPAS/triage and prize eligibility remain
  unconfirmed. The final GNOT screening cutoff has passed; the final submission
  deadline recorded in `REGRAS_OFICIAIS.md` remains Dec 18 01:00 UTC. Check the
  official page before submission.
- The replacement key's G1 address works on both Onyx and mainnet; it does not
  need a separate mainnet account. Mainnet has no faucet, and Onyx faucet GNOT
  cannot fund mainnet. Obtain real, unlocked mainnet GNOT from an eligible
  organizer allocation or another source that explicitly supports `gnoland-1`,
  then confirm via the mainnet balance query. `scripts/deploy_mainnet.sh` runs
  simulation by default; the owner must review live cost/balance and run the
  explicit `--broadcast` flow to sign. Gno documents mainnet as no-faucet and
  transfer-enabled; official post warns RPC/gnoweb may be temporarily down.
- If the old private key/seed was exposed, it cannot be revoked on-chain. Keep
  the old wallet abandoned, move any remaining assets from each network to the
  new address if safe/possible, then remove old local key material and replace
  reused passwords. Deleting a local key file alone does not revoke copied keys.
- Owner actions remain: acquire/confirm mainnet GNOT, run the guarded simulation
  when RPC is healthy, perform any irreversible signing personally, and
  authenticate GitHub locally so exact-SHA CI can be read.
- Onyx preflight just confirmed the new address has 300 GNOT and estimated
  gas/deposit successfully, but `-simulate only` aborted because `secrets/keypass`
  does not unlock the new key. Create a local mode-600 password file containing
  the password chosen for `lotbook-onyx-fresh` (for example, outside the repo at
  `~/.gnokey-lotbook-onyx-fresh/keypass`), then tell me only that it is ready.
  Do not send the password. I can rerun simulation; only you should approve the
  interactive broadcast prompt.

## Earlier state — 2026-12-15 22:43 UTC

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
