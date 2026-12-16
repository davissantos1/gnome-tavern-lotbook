construtor: Codex
revisor: Muse
marco: round75-repository-root-secret-path
data: 2026-12-15
veredito: REQUESTED

# Cold adversarial review request — Round 75

Review exactly the files in `docs/reviews/2026-12-15_muse_round75_hashes.txt`. Read-only. Do not edit, run commands, use network/RPC/accounts or credentials, sign, broadcast, deploy, publish or submit. Do not recompute hashes; Codex verifies the manifest.

Round 74 identified that a secret path exactly equal to the repository root did not match the `$(pwd)/*` case pattern. The candidate now includes the repository root alternative and regressions for both Onyx and mainnet. Check this fix and its bypasses: relative paths, symlinks, errors, ignored/unignored paths and Bash case matching. Confirm parity between scripts and that prior permission, selected key/address, password stdin, simulation, balance, confirmation and broadcast guards are preserved. Check README consistency.

Return PASS/FAIL with severity, file/line, exploit path, test and limits. This is technical review only; no wallet rotation, funding, deployment, competition eligibility/GPAS, remote CI, signing, publication or submission is established.
