construtor: OpenCode (operador)
revisor: Muse
marco: ci-semgrep-setup-r2
data: 2026-12-16
veredito: PASS técnico

# Cold review of the Semgrep CI install — PASS (technical only)

Candidate: commit `672c354` (`fix(ci): hash-pin the Semgrep install and harden its tests`),
superseding `07d88c2`, which Muse failed in round 1
(`docs/reviews/2026-12-16_muse_semgrep_setup_request.md`). Request for this round:
`2026-12-16_muse_semgrep_setup_request_r2.md`. Muse ran headless and read-only
(`muse exec --yolo --disable-shell --disable-write --disable-web-tools`).

## Verdict: PASS (technical only), no blocking findings

Muse verified by inspection:

- `scripts/setup_semgrep_ci.sh` pins `VERSION="1.185.0"` and has exactly one `pip install`,
  carrying `--require-hashes --only-binary=:all: -r "$LOCK"`; the partial virtualenv is removed
  on all three failure paths (venv creation, pip install, post-install version check) and
  `GITHUB_PATH` is appended only after the version check passes.
- `scripts/semgrep_lock_ci.txt` has 67 pinned lines including `semgrep==1.185.0`, and its header
  documents the target platform and the regeneration command.
- `Makefile`: `setup` runs the installer, `lint` syntax-checks it, and `security` is unchanged
  (`p/security-audit` + `p/owasp-top-ten` + `--error`).
- Six setup tests in `tests/test_shell_scripts.py` and the lock/pin test in
  `tests/test_ci_ship_config.py` assert real behaviour: the fresh-install test requires exactly
  one `python -m pip install` call containing `--require-hashes`, `-r` and the lock path.
- Compared against `setup_gitleaks_ci.sh` and `ci.yml` (ubuntu-latest, Python 3.12,
  `GNO_INSTALL_ROOT` per step).

Muse's answers: the install path is fail-closed; a partial venv cannot be reused and `PATH` is
never exported before verification; the tests are behavioural, not tautologies; scope is limited
to the reported defect and no earlier invariant (gate level, exact-SHA ship flow, secret
hygiene, no unpinned third-party installs) was weakened.

## Non-blocking findings (recorded, not applied in this candidate)

1. The fresh-install test does not assert `--only-binary=:all:` even though the script passes it.
2. No test fixes `GITHUB_PATH` in the pip-failure case, so "nothing was exported" is implied,
   not asserted.
3. Two cleanup branches remain untested: a failing `python3 -m venv`, and a post-install version
   mismatch (which also removes the venv).
4. Reusing an ambient `semgrep` on `PATH` at the pinned version trusts its version string
   instead of a hash. Muse judged it non-blocking because exploiting it requires control of the
   runner's `PATH`, and `setup_gitleaks_ci.sh` has the same shape; a possible hardening is to
   prefer the managed virtualenv in CI. Recorded for a future round.

## What this PASS does and does not prove

It is a technical PASS for the candidate's code and tests. It does not prove a green CI run; that
requires pushing this exact SHA to a `ci/<sha>` branch and reading the resulting run.
