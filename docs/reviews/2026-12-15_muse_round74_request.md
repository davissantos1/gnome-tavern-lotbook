construtor: Codex
revisor: Muse
marco: round74-external-wallet-fail-closed
data: 2026-12-15
veredito: REQUESTED

# Cold adversarial review request — Round 74

Review exactly the files in `docs/reviews/2026-12-15_muse_round74_hashes.txt`. Read-only only. Do not edit files, run commands, access network/RPC/accounts or credentials, sign, broadcast, deploy, publish or submit. Do not recompute hashes; Codex will verify the manifest locally after your response.

Focus on fail-closed canonicalization in both deploy scripts and regression parity. Can a `realpath` failure or malformed path make the gitignore check allow a secret path? Do both Onyx and mainnet reject unignored in-repository symlink secrets and fail closed when canonicalization fails? Check Bash `set -e` behavior, quoting, and whether existing permission/key-address/password-stdin/balance/simulation/confirmation/broadcast guards remain intact. Compare tests to both scripts. Keep technical readiness separate from release approval.

Return PASS or FAIL with severity, file/line, attack path and regression test. State all limits. No wallet credential rotation, mainnet funding, Onyx deployment, DoraHacks eligibility/GPAS, remote CI, signing, publication or submission is established by this review.
