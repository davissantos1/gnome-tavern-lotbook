construtor: Codex
revisor: Muse
marco: round68-ci-bootstrap-and-deploy-parser
data: 2026-12-15
veredito: REQUESTED

# Cold adversarial review request — Round 68

Review the exact candidate inputs listed in
`docs/reviews/2026-12-15_muse_round68_hashes.txt`. This is a read-only review.
Do not edit files, execute commands, access network/RPC/accounts/credentials,
sign, broadcast, deploy, publish or submit. Do not infer deployment or prize
eligibility from local evidence.

## Scope

1. Check the new `--ci` gate mode and GitHub workflow for bootstrap deadlocks,
   recursive pending-run checks, SHA/branch binding, fail-open paths, and
   differences from strict local `--full` behavior.
2. Confirm only explicitly classified release findings are deferred in CI mode,
   that untagged critical/high open findings still fail, and that `--ci` runs the
   full local N3 test/lint/security/mutation set.
3. Review workflow token scope and child-process environment handling. Confirm
   Actions read access is limited to querying CI status and checkout credentials
   are not persisted.
4. Review the current candidate’s tests and protocol documentation for the CI
   mode. Identify misleading assertions, missing adversarial cases, or any
   weakened prior gate.
5. Recheck the mainnet markerless simulation/parser resolution against the
   exact current script/test hashes. The old `gnokey v1.8.1` sample has no
   `STORAGE FEE` or `TOTAL TX COST`; confirm the fallback remains bounded by live
   storage price, a second read-only simulation and the same `-max-deposit` cap.
6. Keep technical review separate from release readiness. REV-08, remote CI,
   wallet replacement, GNOT/GPAS eligibility, deployment, publication and owner
   actions remain separate gates unless the candidate contains evidence that
   actually closes them.

Return PASS or FAIL with every confirmed or potential finding, severity,
file/line, concrete failure path and a regression test. State what you could not
verify. Do not claim independent hash verification; Codex will verify the
manifest locally after the review.
