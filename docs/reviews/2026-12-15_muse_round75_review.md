construtor: Codex
revisor: Muse
marco: round75-repository-root-secret-path
data: 2026-12-15
veredito: FAIL — finding fixed in follow-up

# Round 75 cold review — FAIL (high finding fixed in follow-up)

The Round75 manifest was checked before Muse reviewed it; the three code/test hashes naturally differ now because this follow-up contains the remediation. During Round75, Muse found that the repository-root equality fix still compared paths from `realpath` with logical `$(pwd)`. Running through a symlinked checkout could make an unignored in-repository secret miss both pattern branches and allow deployment.

The finding was fixed in the Round76 candidate: both deploy scripts compare against `pwd -P`, fail closed if it cannot be read, and strip the physical repository root when passing paths to `git check-ignore`. Regression tests execute both scripts through a symlinked checkout with an empty `.gitignore` and assert blocking before any stubbed chain command. The prior exact-root tests remain.

The review was static and did not run tests or access network, wallets, signing, broadcast or release systems. Round76 cold review is required for the remediation.
