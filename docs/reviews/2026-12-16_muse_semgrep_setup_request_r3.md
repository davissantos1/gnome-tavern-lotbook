construtor: OpenCode (operador)
revisor: Muse
marco: ci-semgrep-setup-r3
data: 2026-12-16
---
# Cold adversarial review request — CI security-tool installation (round 3)

Read-only adversarial technical review. You are the reviewer, not the author.

MANDATE (hard limits): read files only. Do not edit, create or delete files. Do not run
commands or shell. Do not use network. Do not use credentials, deploy, publish, broadcast or
submit anything. Answer with a verdict plus findings; no code changes.

REPOSITORY: current working directory (private Gno.land hackathon project).

EXACT CANDIDATE: commit `39769c6` ("fix(ci): prefer managed Semgrep venv and harden setup
tests"). It supersedes `672c354`, which you passed in round 2 with four non-blocking notes.
Files touched by this round (both):
  - `scripts/setup_semgrep_ci.sh`
  - `tests/test_shell_scripts.py`

## What this round changes, and why

The round-2 PASS carried four non-blocking notes. Three were test-coverage gaps, one was a
design question. All four are addressed; no rule set, gate level, exact-SHA ship flow or secret
handling is touched.

1. Note "assert `--only-binary`": `test_setup_semgrep_installs_from_the_hash_pinned_lock` now
   asserts `--only-binary=:all:` in the single logged `python -m pip install` argv, next to the
   existing `--require-hashes` and `-r <lock>` assertions.
2. Note "assert no `GITHUB_PATH` write on failure": the pip-failure test now sets `GITHUB_PATH`
   and asserts the file is still empty. The same assertion is added to the two new failure
   tests below, so all three failure paths are covered by the no-export rule.
3. Note "test `venv`-creation and post-install-version cleanup branches": two new tests.
   - `test_setup_semgrep_removes_the_venv_when_venv_creation_fails` — a `python3` stub whose
     `-m venv` creates a half-written `bin/` and exits 1; the script must remove the partial
     virtualenv, exit non-zero and not export `GITHUB_PATH`.
   - `test_setup_semgrep_removes_the_venv_when_the_installed_version_is_wrong` — pip reports
     success but the installed binary reports `0.0.0`; the script must remove the virtualenv,
     exit non-zero and not export `GITHUB_PATH`.
4. Note "consider preferring the managed virtualenv over an ambient `semgrep` on `PATH`":
   implemented. The managed install (`$GNO_INSTALL_ROOT/semgrep-venv/bin/semgrep`) is now
   checked **before** the ambient `PATH` lookup, so the artifact `make setup` built from the
   hash lock cannot be shadowed by whatever the runner image ships. Ordering is now:
   managed install → non-venv path refusal → ambient pinned Semgrep → install from lock.
   A mismatched managed binary still refuses (fail-closed) instead of falling through to an
   ambient one. New test: `test_setup_semgrep_prefers_the_managed_install_over_an_ambient_one`
   (both report `1.185.0`; the managed `bin` is the one exported).
   The existing `test_setup_semgrep_reuses_pinned_semgrep_already_on_path` still holds: with no
   managed install present, a pinned ambient Semgrep is reused and nothing is installed.

## Local verification on this candidate (verify what you can from the files)

- `python3 -m unittest tests.test_shell_scripts` → `Ran 134 tests`, `OK` (was 131).
- `make test` → `Ran 421 tests in 24.970s`, `OK`, plus the full Gno suite `ok` (was 418).
- `make lint` exit 0; `make security` exit 0 (gitleaks: 95 commits, no leaks; Semgrep clean);
  `git diff --check` exit 0.
- `python3 scripts/gate_check.py --full` → **2 failures / 0 warnings**: "CI remoto verde: no CI
  runs found" (this SHA is not pushed yet) and REV-08 (owner-only deployment gate, unchanged).

## Questions

1. Is the new ordering fail-closed? Name any sequence in which a tampered, stale or ambient
   binary can be the `semgrep` that `make security` runs.
2. Do the three failure tests assert real cleanup and real absence of a `GITHUB_PATH` export, or
   can any of them still pass vacuously (for example, because the stub never reached the branch)?
3. Does the managed-first ordering break the documented `make setup` contract on a developer
   machine that already has a pinned Semgrep on `PATH`?
4. Anything unrelated to the four notes, or any earlier invariant weakened (hash pinning,
   `--require-hashes`, `--only-binary`, metrics off, rule sets, gate levels, exact-SHA ship
   flow, secret hygiene)?

Answer with an explicit verdict: PASS (technical only) or FAIL with blocking findings.
