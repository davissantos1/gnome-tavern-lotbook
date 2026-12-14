# Muse Round 39 review — Gnome Tavern Onyx deploy

construtor: Codex
revisor: Muse

- Reviewer: Muse Code, `muse-spark-1.3`
- Review mode: read-only static review of the current checkout
- Scope: Onyx pre-broadcast gates and the Round 36/38 review packet
- Verdict: **FAIL** for technical correctness of the current candidate
- No commands, network calls, deployments, broadcasts, or submissions were made by Muse.

## Candidate and packet

The current checkout includes commit `6f19b1d` (`fix(smoke): fail fast when a stale node holds ports 26657/8888`). The Round 36 request and Round 38 addendum predate that executable change, so they do not describe the exact current tree. Round 39 fingerprint and addendum record the changed smoke files, but this review did not independently run hash verification.

## New blocking findings

### SEC-15a — Onyx reuses stale balance and deposit values

- Severity: Medium
- Status: Confirmed by static source review
- Location: `scripts/deploy_onyx.sh:151-183`, `scripts/deploy_onyx.sh:211-228`
- Evidence: the script reads `default_deposit` and the deployer balance before asking for confirmation. After confirmation, it refreshes only the gas price. `maketx addpkg` then uses the earlier deposit cap and fee.
- Impact: if the account balance or live deposit cap changes before broadcast, the script proceeds with stale preflight values. The transaction may fail or spend gas despite the earlier confirmation check.
- Minimum correction: after confirmation and staging, refresh the balance, default deposit, and gas price; recompute the fee and required balance; abort if any value is invalid, over its ceiling, or no longer meets the preflight.
- Regression proof: stub successive RPC replies so the pre-confirmation checks pass and the fresh post-confirmation balance or deposit fails. Assert the script exits without invoking broadcast.

### SEC-15b — Onyx package status is not rechecked before broadcast

- Severity: Medium
- Status: Confirmed by static source review
- Location: `scripts/deploy_onyx.sh:185-195`, `scripts/deploy_onyx.sh:211-228`
- Evidence: the exact package status is checked before confirmation. After confirmation, the script stages files and checks only gas price before broadcasting.
- Impact: another deployment using the same package path can make the preflight stale. The script still attempts `addpkg`, which may fail after incurring transaction cost.
- Minimum correction: repeat `query_package_status` after confirmation and staging, immediately before broadcast; allow only `absent`.
- Regression proof: stub the initial package status as `absent` and the fresh status as occupied. Assert the script exits without invoking broadcast.

The current `docs/STATUS.md` statement that both Onyx and mainnet repeat the exact-path check after confirmation is inaccurate for Onyx. Correct it with the code change.

## Existing release blockers

- REV-08 remains open because no deployment evidence exists.
- The recorded Onyx balance is 44,000 ugnot below the conservative preflight requirement.
- No official deployment, score, publication, demo, or submission exists.

The findings above have not been fixed in this review record. The deployment path remains blocked pending regressions, corrections, and a Muse review of the resulting exact candidate.
