construtor: Codex
revisor: Muse
marco: round73-external-wallet-deploy-path
data: 2026-12-15
veredito: REQUESTED

# Cold adversarial review request — Round 73

Review exactly the files in `docs/reviews/2026-12-15_muse_round73_hashes.txt`.
Read-only only. Do not edit files, run commands, access network/RPC/accounts or
credentials, sign, broadcast, deploy, publish or submit. Do not recompute
hashes; Codex will verify the exact manifest locally after your response.

Focus on `scripts/deploy_onyx.sh` and `scripts/deploy_mainnet.sh` changes that
let an owner use an external fresh keybase, address file and password file.
Check environment-variable handling, path canonicalization and gitignore
protection for any secret path inside the repo, keybase/password permissions,
secret exposure through argv/output/logs, stdin handling, selected key/address
consistency, and whether every existing live RPC, simulation, balance,
confirmation and broadcast guard remains intact. Probe malformed/missing paths,
symlinks, relative paths, insecure permissions, spaces, and malicious key names.
Check whether regressions cover both chain scripts. Confirm README instructions
match implementation. Keep technical readiness separate from release approval.

Return PASS or FAIL with severity, file/line, attack path and regression test.
State all limits. No wallet credential rotation, mainnet funding, Onyx
deployment, DoraHacks eligibility/GPAS, remote CI, signing, publication or
submission is established by this review.
