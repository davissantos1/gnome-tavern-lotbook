construtor: OpenCode (operador)
revisor: Muse
marco: ci-semgrep-setup
data: 2026-12-16
veredito: FAIL (rodada 1; corrigido em 672c354, PASS na rodada 2)
---
# Cold adversarial review request — CI security-tool installation

Read-only adversarial technical review. You are the reviewer, not the author.

MANDATE (hard limits): read files only. Do not edit, create or delete files. Do not run
commands or shell. Do not use network. Do not use credentials, deploy, publish, broadcast or
submit anything. Answer with a verdict plus findings; no code changes.

REPOSITORY: current working directory (private Gno.land hackathon project).

EXACT CANDIDATE: commit 07d88c2 ("fix(ci): install semgrep in setup so the quality gate can
run"), which changes only:
  - Makefile
  - scripts/setup_semgrep_ci.sh (new)
  - tests/test_ci_ship_config.py
  - tests/test_shell_scripts.py

## Observed failure this candidate fixes

GitHub Actions run 49700491398 on branch ci/fc7abf239ce5 (job `build`, step `Quality gate`):

    PASS  make test
    PASS  make lint
    FAIL  make security  -> p-top-ten --error --quiet .
    2:20AM INF 89 commits scanned. ... no leaks found
    make: semgrep: No such file or directory
    make: *** [Makefile:40: security] Error 127

So the gate's `make security` step ran gitleaks (installed by `make setup` ->
`scripts/setup_gitleaks_ci.sh`) and then failed because no setup step installed semgrep.

## What the candidate does

1. `scripts/setup_semgrep_ci.sh` installs Semgrep pinned to `1.185.0` inside an isolated
   virtualenv at `${GNO_INSTALL_ROOT:-$(pwd)/.tmp/gno-toolchain}/semgrep-venv`, verifies the
   binary reports exactly that version after install, refuses to replace an existing install
   whose version differs, refuses to reuse an existing non-virtualenv path, removes a failed
   install, and appends the venv `bin` to `$GITHUB_PATH` when that file is present.
2. `Makefile`: `setup` now runs the new installer; `lint` gains `bash -n` for it;
   `security` runs `SEMGREP_SEND_METRICS=off semgrep scan ...` so the scan never ships
   repository content to the vendor.
3. Tests: three shell-script tests (fresh install into the isolated venv with `GITHUB_PATH`
   export, reuse of a matching install with no external command, refusal of a mismatched
   install) and two configuration tests (every binary `make security` runs is installed by
   `make setup` and syntax-checked by `make lint`; the installer pins an exact version, uses
   the `semgrep==$VERSION` pin, sets `SEMGREP_SEND_METRICS` and never falls back to an
   unpinned `pip install semgrep`).

## Local verification on the candidate (author's claim; verify what you can from the files)

- `make test`: 415 Python tests `OK` plus the full Gno suite `ok . 2.06s`.
- `make lint`: exit 0. `git diff --check`: exit 0.
- `make security` locally: exit 0 (gitleaks 90 commits, no leaks; semgrep silent with
  `--error --quiet`).
- `python3 scripts/gate_check.py --root . --full`: 2 failures — "CI remoto verde: no CI runs
  found" (the candidate is not pushed yet) and REV-08 (owner deployment gate). No warnings.

## Questions for the reviewer

1. Does the installer stay fail-closed? Can any path leave a Semgrep of the wrong version on
   `PATH`, silently skip installation, or leave a half-created virtualenv that a later run
   would treat as valid?
2. Is pinning `semgrep==1.185.0` from PyPI adequate for a CI runner, and is the post-install
   version check a real check rather than a tautology? Name the residual supply-chain risk
   honestly.
3. Do the tests actually exercise the behaviour they claim (especially the fabricated-venv
   stub in `tests/test_shell_scripts.py`), or do any of them pass vacuously?
4. Does moving `make security` to `SEMGREP_SEND_METRICS=off` weaken the scan, change its rule
   set or exit semantics, or hide findings?
5. Is anything in the diff unrelated to the reported defect, or does it weaken an earlier
   invariant (gate levels, exact-SHA ship flow, secret hygiene)?

Answer with an explicit verdict: PASS (technical only) or FAIL with blocking findings.
