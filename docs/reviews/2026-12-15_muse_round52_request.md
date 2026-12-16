construtor: Codex
revisor: Muse
marco: round52-ci-workflow-self-check-fix
data: 2026-12-15
---
# Cold adversarial review request — Round 52

Review the exact source candidate listed in
`docs/reviews/2026-12-15_muse_round52_fingerprint.txt`. This is read-only: do
not edit, execute code, access credentials, wallets, GitHub, network services,
or external APIs. If shell/hash tools are unavailable, explicitly say exact
binding is unverified.

Round 51 found that fail-closed remote CI made the main workflow query its own
pending run. The candidate keeps `gate_check.py --full --run` in CI and sets
`CI_QUALITY_GATE=true` only at workflow-job scope. The gate skips only the
remote-result query if both `CI_QUALITY_GATE=true` and GitHub's
`GITHUB_ACTIONS=true` are present; the rest of the full gate still runs. A
manually set marker outside Actions fails, and ordinary local invocations fail
closed on all nonzero `ci_status` codes and missing scripts. Regression tests
were added first and reproduced the workflow failure, then pass against this
candidate.

Please adversarially inspect:

1. Whether any local invocation, environment spoof, PR context, or workflow
   path can bypass remote green CI beyond the single currently-running GitHub
   workflow's self-check; confirm local `make gate` and `make ship` still fail
   closed when GitHub CI is unknown/red.
2. Whether the CI workflow still runs all local N3 gates, and whether marking
   only the remote-result subcheck SKIP is sound and recorded clearly.
3. Test coverage for exit codes 0–4, missing script, plain `GITHUB_ACTIONS`,
   explicit workflow marker and the marker outside Actions.
4. Exact-SHA/branch shipping logic and the mutation timeout integration for
   regression or failure-path defects.
5. Surrounding deploy scripts and package status parser for regressions in the
   exact fingerprint scope.

Return PASS or FAIL, concrete file/line defects and failure paths, then
nonblocking notes separately. Do not infer owner credential rotation,
eligibility, deployment, submission, branch protection, or actual remote CI.
Do not run commands.
