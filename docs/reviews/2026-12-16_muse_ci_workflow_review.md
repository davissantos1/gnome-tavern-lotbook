construtor: OpenCode (operador)
revisor: Muse
marco: ci-workflow-load-failure
data: 2026-12-16
veredito: PASS técnico

# Cold review of the CI workflow fix — PASS (technical only)

Candidate: commit `fc7abf239ce5569a801d681e619587516d07b6ed` (`fix(ci): move GNO_INSTALL_ROOT out
of job-level env`), touching `.github/workflows/ci.yml`, `tests/test_ci_ship_config.py` and
`docs/STATUS.md`.

Muse ran headless in read-only mode (`muse exec --disable-write --disable-shell
--disable-web-tools`, request in `2026-12-16_muse_ci_workflow_request.md`) and returned **PASS**
with no blocking findings:

- The diagnosis matches the documented context-availability rule: `runner` is not allowed in
  `jobs.<job_id>.env`, so the old job-level value invalidated the file at load time, which explains
  the 0-job run surfaced under the workflow path instead of the declared name `CI`.
- No other load-time rejection was found in either workflow: `concurrency` uses `github.ref`,
  permissions stay at `actions: read` / `contents: read`, `secrets.GITHUB_TOKEN` appears only in
  step-level env, the job `if:` uses `github.ref`, and every `uses:` is a full SHA.
- Behaviour is preserved: both consumers (`make setup` via `scripts/setup_gno_ci.sh` and
  `scripts/setup_gitleaks_ci.sh`; the gate via `scripts/test.sh` and `Makefile` lint with
  `scripts/env.sh`) carry the same `${{ runner.temp }}/gno-toolchain` in one job, so the directory
  is identical; checkout and setup-python never read the variable.
- The regression tests are sound and stdlib-only: the parser never arms on step-level `env`
  (indent 8), rejects contexts outside the documented seven, and the second test fails if either
  step loses the variable.
- Non-blocking limits of the parser test, as stated by Muse: it keys off exact 4/6-space indents and
  would miss a nonstandard-indented `jobs.*.env`, multiline values or YAML anchors, and it relies on
  each job having an indent-4 key after its `env` block. Acceptable for this repo's uniform style.
- No secret exposure, permission widening or fail-open behaviour; `STATUS.md` does not claim green
  remote CI.

## Local evidence on this candidate (2026-12-16 02:15 UTC)

`make test` → 410 Python tests `OK` plus the full Gno realm suite (`ok .`); `make lint` exit 0;
`git diff --check` exit 0; `gate_check.py --root . --full` → 2 failures / 0 warnings (no `main` CI
run yet; REV-08 open).

## Remote confirmation after the review

Pushing this exact SHA to private branch `ci/fc7abf239ce5` created run `49700491398`, which GitHub
lists as `CI` and which **started jobs** — the pre-fix push had produced a 0-second run with zero
jobs. `Security` (`49700491498`) completed `success` on the same push.

## Limits

Muse's review was static: it did not run tests or `gate_check`, did not access the network, and did
not verify the earlier run, the live context-availability page or any new CI result. It establishes
no deployment, publication, eligibility, GPAS or DoraHacks submission.
