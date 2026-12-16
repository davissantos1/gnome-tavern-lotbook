construtor: Codex
revisor: Muse
marco: round74-external-wallet-fail-closed
data: 2026-12-15
veredito: PASS técnico

# Round 74 cold review — PASS (technical only)

The exact five-file manifest in `2026-12-15_muse_round74_hashes.txt` was verified locally after Muse responded. Muse found the fail-closed canonicalization guard consistent in both deploy scripts. It confirmed that `realpath` or `git check-ignore` errors block; Bash `set -e` does not bypass the caller; quoting and `--` remain intact; both scripts cover in-repository symlinks and `realpath` errors; and permission, key/address, password-stdin, RPC, simulation, confirmation, stale-value and receipt guards remain present.

Tests referenced: Onyx symlink and canonicalization failures in `tests/test_shell_scripts.py`; mirrored mainnet tests; external wallet paths including spaces on both chains. README matches the implementation. Local full suite passed 404 Python tests and the complete Gno realm suite; lint, security and diff checks passed.

## Informational note

Muse observed that a keybase path exactly equal to the repository root was not matched by the `$(pwd)/*` case pattern. That path could skip the ignore check. This was treated as an actionable hardening item and is fixed in the follow-up candidate; the new review manifest covers that fix.

## Limits

Read-only static review. It does not establish secret rotation, wallet funding, deployment, eligibility/GPAS, remote CI, signing, publication, submission, or release approval.
