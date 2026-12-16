construtor: OpenCode (operador)
revisor: Muse
marco: ci-semgrep-setup-r3
data: 2026-12-16
veredito: PASS técnico

# Cold review of the Semgrep CI install — round 3 PASS (technical only)

Candidate: commit `39769c6` (`fix(ci): prefer managed Semgrep venv and harden setup tests`),
superseding `672c354`, which Muse passed in round 2 with four non-blocking notes. Request:
`docs/reviews/2026-12-16_muse_semgrep_setup_request_r3.md`. Muse ran headless and read-only
(`muse exec --yolo --disable-shell --disable-write --disable-web-tools`), so it inspected files
only; the local test counts below are the author's, unverified by Muse.

## Verdict: PASS (technical only), no blocking findings

Muse's answers, verbatim in substance:

1. **Ordering is fail-closed.** Managed-valid exits 0 and exports; managed-present-but-wrong
   refuses without falling through to ambient; a bare `semgrep-venv` path refuses. A tampered
   managed binary cannot fall back to ambient, and a valid managed binary cannot be shadowed by
   ambient inside the script. Residuals are pre-existing, not introduced: ambient reuse trusts a
   version string only, and final `PATH` precedence after the `GITHUB_PATH` append is
   runner-defined rather than script-enforced.
2. **Failure tests are non-vacuous.** Each pins its branch: a mismatched ambient forces the
   install path, and each test asserts its branch-specific stderr plus real cleanup. The
   venv-creation stub really creates the half-written `bin/` the script must remove; the
   pip-failure and wrong-version tests build a virtualenv the script must delete. All three seed
   `GITHUB_PATH` empty and assert it stays empty, so a premature export would fail.
3. **Developer-machine contract intact.** With no managed install and a pinned ambient
   `semgrep`, the flow reuses `PATH` and installs nothing. With `GITHUB_PATH` unset locally the
   managed-first export is a no-op. The only behaviour change — both pinned now prefers managed —
   is the intended fix.
4. **Nothing unrelated weakened.** `--require-hashes`, `--only-binary=:all:`, `-r <lock>`, the
   exact `grep -Fxq` version check and `SEMGREP_SEND_METRICS=off` are all still present; the
   `security` target and the shell-script tests only tighten assertions.

## Local verification on this candidate (author, before the review)

- `python3 -m unittest tests.test_shell_scripts` → `Ran 134 tests`, `OK` (was 131).
- `make test` → `Ran 421 tests in 24.970s`, `OK`, plus the full Gno suite `ok` (was 418).
- `make lint` exit 0; `make security` exit 0 (gitleaks 95 commits, no leaks; Semgrep clean);
  `git diff --check` exit 0.
- `python3 scripts/gate_check.py --full` → 2 failures / 0 warnings: "CI remoto verde: no CI runs
  found" (SHA not pushed yet) and REV-08 (owner-only deployment gate).

## Open, non-blocking

- Ambient reuse still trusts a version string; a runner image shipping a forged `1.185.0` would
  be used when no managed install exists. In CI the managed install is created by `make setup`
  first, so the ambient branch is a developer-machine convenience, not the CI path.
- No change to rule sets, gate levels, exact-SHA ship flow or secret handling.
