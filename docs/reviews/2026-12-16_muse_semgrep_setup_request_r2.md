construtor: OpenCode (operador)
revisor: Muse
marco: ci-semgrep-setup-r2
data: 2026-12-16
---
# Cold adversarial review request — CI security-tool installation (round 2)

Read-only adversarial technical review. You are the reviewer, not the author.

MANDATE (hard limits): read files only. Do not edit, create or delete files. Do not run
commands or shell. Do not use network. Do not use credentials, deploy, publish, broadcast or
submit anything. Answer with a verdict plus findings; no code changes.

REPOSITORY: current working directory (private Gno.land hackathon project).

EXACT CANDIDATE: commit 672c354 ("fix(ci): hash-pin the Semgrep install and harden its
tests"). It supersedes 07d88c2, which you failed in round 1. Files touched by the pair:
  - Makefile
  - scripts/setup_semgrep_ci.sh (new)
  - scripts/semgrep_lock_ci.txt (new)
  - tests/test_ci_ship_config.py
  - tests/test_shell_scripts.py

## Defect being fixed

GitHub Actions run 49700491398, job `build`, step `Quality gate`:

    PASS  make test
    PASS  make lint
    FAIL  make security  -> p-top-ten --error --quiet .
    make: semgrep: No such file or directory
    make: *** [Makefile:40: security] Error 127

`make security` needs Semgrep; no setup step installed it on the bare runner.

## Round-1 findings and what changed

1. BLOCKING "weak integrity: no hash pin, unlike setup_gitleaks_ci.sh".
   `scripts/semgrep_lock_ci.txt` now pins Semgrep 1.185.0 plus every transitive package
   (67 pinned distributions) with sha256 hashes, and pip runs with `--require-hashes
   --only-binary=:all: -r <lock>`. A tampered or substituted artifact is refused, not
   executed. The lock is resolved for CPython 3.12 x86_64 Linux (the runner) and its header
   documents the exact command that regenerates it.
2. BLOCKING "tests over-claim: the fabricated venv's python exits 0 for any argv, so the
   fresh-install test passes whether or not the pin was used".
   The fabricated `bin/python` now appends its argv to the stub log; the fresh-install test
   asserts exactly one `python -m pip install` call containing `--require-hashes`, `-r` and the
   lock path.
3. "No test for refusing a non-venv path, and none for cleanup after a failed install".
   Both added: `test_setup_semgrep_refuses_to_reuse_a_non_venv_path` and
   `test_setup_semgrep_removes_the_venv_when_the_pinned_install_fails`.
4. "A pip failure exits before the rm -rf, poisoning later runs". Both the `venv` creation and
   the `pip install` are now guarded: on failure the partial virtualenv is removed and the
   script exits non-zero.
5. Note "a local make security pass does not prove the venv path works". Accepted and
   addressed by design: a Semgrep already on PATH at the pinned version is reused
   (`test_setup_semgrep_reuses_pinned_semgrep_already_on_path`), and a mismatched ambient
   Semgrep does not short-circuit the managed install. The venv path itself is what CI
   exercises.
6. `SEMGREP_SEND_METRICS=off` was not considered a weakening. Unchanged; the rule set
   (`p/security-audit`, `p/owasp-top-ten`) and `--error` semantics are untouched.

## Local verification on this candidate (verify what you can from the files)

- `make test`: 418 Python tests `OK` plus the full Gno suite `ok`.
- `make lint`: exit 0. `git diff --check`: exit 0.
- Lock validation, run with a throwaway virtualenv (not the repo): `pip install --dry-run
  --ignore-installed --only-binary=:all: --platform manylinux_2_34_x86_64 --platform
  manylinux2014_x86_64 --platform manylinux_2_17_x86_64 --python-version 3.12
  --require-hashes -r scripts/semgrep_lock_ci.txt` → exit 0, so the lock is complete and every
  hash matches the artifact pip would download for the runner.
- `python3 scripts/gate_check.py --root . --full`: 2 failures — "CI remoto verde: no CI runs
  found" (candidate not pushed yet) and REV-08 (owner deployment gate). No warnings.

## Questions

1. Is the hash lock complete and fail-closed for the runner, and can any path still install
   or use an unverified artifact?
2. Can a failure leave a half-created virtualenv that a later run treats as valid, or leave the
   venv `bin` on `GITHUB_PATH` without a working Semgrep?
3. Do the six setup tests now assert real behaviour rather than tautologies? Name any test that
   can still pass vacuously.
4. Does reusing an ambient Semgrep at the pinned version create a way to skip verification in
   CI (for example, a runner image shipping a stale binary with a forged version string)?
5. Anything unrelated to the reported defect, or any earlier invariant weakened (gate levels,
   exact-SHA ship flow, secret hygiene, no unpinned third-party installs)?

Answer with an explicit verdict: PASS (technical only) or FAIL with blocking findings.
