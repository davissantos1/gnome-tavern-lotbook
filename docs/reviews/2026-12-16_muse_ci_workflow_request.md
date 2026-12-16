construtor: OpenCode (operador)
revisor: Muse
marco: ci-workflow-load-failure
data: 2026-12-16
---
Read-only adversarial technical review. You are the reviewer, not the author.

MANDATE (hard limits): read files only. Do not edit, create or delete files. Do not run
commands or shell. Do not use network. Do not use credentials, deploy, publish, broadcast or
submit anything. Answer with a verdict plus findings; no code changes.

REPOSITORY: current working directory (private Gno.land hackathon project).

EXACT CANDIDATE: commit fc7abf239ce5569a801d681e619587516d07b6ed ("fix(ci): move
GNO_INSTALL_ROOT out of job-level env"), which changes only:
  - .github/workflows/ci.yml
  - tests/test_ci_ship_config.py
  - docs/STATUS.md (record of this round)

OBSERVED FACT THAT MOTIVATED THE CHANGE
Pushing commit 933da81 to private branch ci/933da81 created two GitHub Actions runs from the same
push: "Security" ran normally (4 checks) and the CI workflow produced run 49695951018 that finished
in 0 s with ZERO jobs, surfaced by GitHub as ".github/workflows/ci.yml" instead of its declared name
"CI" and with the notice "This run likely failed because of a workflow file issue".

DIAGNOSIS UNDER REVIEW
Before the change, .github/workflows/ci.yml had, at job level:
    env:
      GNO_INSTALL_ROOT: ${{ runner.temp }}/gno-toolchain
The claim is that `runner` is not an allowed context in `jobs.<job_id>.env`. Per the official
"Context availability" table, jobs.<job_id>.env permits only github, needs, strategy, matrix, vars,
secrets, inputs, while `runner` is available for step-level keys such as jobs.<job_id>.steps.env.
A disallowed context invalidates the whole workflow file, so the run is created without jobs.

THE FIX
The job-level `env` block was removed; `GNO_INSTALL_ROOT: ${{ runner.temp }}/gno-toolchain` was added
to the `env` of the two steps that need the Gno toolchain: "Setup" (runs `make setup`, which calls
scripts/setup_gno_ci.sh and scripts/setup_gitleaks_ci.sh) and "Quality gate (level from
QUALIDADE.md)" (runs `python3 scripts/gate_check.py --ci --run`, which runs make test/lint/security
and lints with `source scripts/env.sh; gno fmt -diff realms/lotbook/*.gno`). scripts/env.sh reads
GNO_INSTALL_ROOT to build PATH/GNOROOT; the setup scripts fall back to $(pwd)/.tmp/gno-toolchain when
the variable is absent.

REGRESSION TESTS ADDED (tests/test_ci_ship_config.py)
  - test_job_level_env_uses_only_contexts_github_allows: a stdlib-only line parser collects
    `jobs.<id>.env` (4-space `env:` keys, 6-space children) for both workflows and rejects any
    `${{ <ctx> ... }}` whose context is outside the allowed set. It failed before the fix with
    "'runner' not found in frozenset(...)".
  - test_gno_toolchain_root_reaches_the_setup_and_gate_steps: asserts both steps still carry the
    variable.

LOCAL EVIDENCE ON THIS CANDIDATE (2026-12-16 02:15 UTC)
  - make test: 410 Python tests OK plus the full Gno realm suite (ok . 1.68s)
  - make lint: exit 0
  - git diff --check: exit 0
  - python3 scripts/gate_check.py --root . --full: 2 failures / 0 warnings — remote `main` has no
    CI run yet (the gate reads `ci_status.py --branch main`), and archived REV-08 remains open.
  - Before the fix the same parser test failed; the failing run 49695951018 is public evidence that
    the pre-fix workflow never executed.

REVIEW QUESTIONS
1. Is the diagnosis consistent with the documented context-availability rules, and is there any other
   construct left in .github/workflows/ci.yml or .github/workflows/security.yml that GitHub would
   reject at load time (contexts, expression syntax, key placement, action references)?
2. Does the fix preserve behaviour? Specifically: is `runner.temp` the same directory for both steps
   of the same job, does anything in the job need GNO_INSTALL_ROOT before the Setup step, and is any
   step left without the variable that needs the toolchain (checkout, setup-python, and the gate)?
3. Are the two regression tests sound — do they actually catch the defect, do they avoid false
   passes (e.g. step-level env being read as job-level env, comments, indentation drift), and do they
   use only the standard library so CI does not need extra dependencies?
4. Does the change introduce any secret exposure, permission widening, or fail-open behaviour, and
   does docs/STATUS.md overstate what is proven (no green remote CI exists yet for any commit)?
5. Anything else that would make this candidate unsafe to push as the CI-branch candidate?

Reply in this shape:
VERDICT: PASS or FAIL (technical scope only)
FINDINGS: one bullet per finding, each marked blocking or non-blocking, with the file and line.
LIMITS: what this review did not verify.
