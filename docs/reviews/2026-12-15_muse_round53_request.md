construtor: Codex
revisor: Muse
marco: round53-workflow-main-self-check-without-bypass
data: 2026-12-15
---
# Cold adversarial review request — Round 53

Review the exact source candidate in
`docs/reviews/2026-12-15_muse_round53_fingerprint.txt`. Read only. Do not edit,
execute code, access credentials, wallets, GitHub, external network or APIs. If
shell/hash tools are unavailable, state that exact binding is unverified.

Round 52 returned FAIL because a local caller could set both
`GITHUB_ACTIONS=true` and `CI_QUALITY_GATE=true` to bypass missing/red remote
CI. The candidate removes that environment-variable bypass. Instead, the full
quality-gate step runs on pull requests and `ci/**` branches but is skipped only
for a push event on `main`, where querying the same workflow would see its own
pending run. `make ci` still runs on the main push. The `make ship` path requires
the same SHA to pass on `ci/<sha>` before it updates `main`. The workflow job
has read-only `actions: read` / `contents: read`; the built-in `github.token` is
passed through `GH_TOKEN` only to the quality-gate step, allowing
`ci_status.py` to inspect main on PR/ci branches without exposing the token to
the earlier test/security commands. The workflow expression uses single-quoted
string literals.

Tests were written first and failed on the previous candidate for the two-env
spoof, missing event/ref condition, and absent Actions read permission/token.
The current candidate passes the focused gate/workflow tests. Fresh full N3 is
pending; an earlier full run on the previous candidate passed local test, lint,
security and mutation but still failed remote CI (no runs) and the archived
critical/high REV-08.

Adversarially verify:

1. No local invocation or environment variables can bypass remote CI; the full
   gate condition skips only a main push, not PRs, `ci/**`, or other events.
2. The Actions token permissions are least-privilege and `gh` can use the token
   to query `main`; the workflow still runs N3 local gates on the exact SHA
   before `make ship` pushes it to main.
3. The main push's always-running `make ci` still covers test, lint, security,
   and mutation. Examine edge cases such as a direct main push without a prior
   `ci/<sha>` run and state limitations clearly.
4. Verify exact-SHA/branch ship sequencing, CI status semantics, mutation
   timeout behavior, and surrounding deploy scripts/status parser.

Return PASS or FAIL with concrete file/line defects, then nonblocking notes.
Do not infer remote run results, branch protection, credential rotation,
eligibility, deployment, publication or submission. Do not run commands.
