construtor: OpenCode (operador)
revisor: Muse
marco: public-release-preflight-r1
data: 2026-12-16
---
# Cold adversarial review request — public-release preflight check (round 1)

Read-only adversarial technical review. You are the reviewer, not the author.

MANDATE (hard limits): read files only. Do not edit, create or delete files. Do not run
commands or shell. Do not use network. Do not use credentials, deploy, publish, broadcast or
submit anything. Answer with a verdict plus findings; no code changes.

REPOSITORY: current working directory (private Gno.land hackathon project).

EXACT CANDIDATE: commit `a1f203948962294c5bf1bd3fdba2b8f936093cfd`
("feat(release): add read-only public-release preflight check").
Files touched (4):
  - `scripts/public_release_check.py` (new) — sha256 8bbbfb950111751369090669746a891f2fe121e270e59b6136714b6e5d3215a7
  - `tests/test_public_release_check.py` (new) — sha256 55abcc1a7af4f7f9968a6f3accc0514ac29e655d2051ff057cee036b0fc94930
  - `DAVI_ACAO.md` — sha256 5d8fd94ddb39c86c428d85fb7be0ae6d52d718ea1ecf086a09125d51ae961f35
  - `docs/STATUS.md` — sha256 31094aeb6f04f6471f476281f7c72170f79357c16da1ba3afe1a747aa8df644a

## What this round changes, and why

Owner gate REV-08 requires making the GitHub repository public and adding a license. This
round adds a read-only, stdlib-only preflight script that proves the material conditions for a
safe public release before visibility is flipped, without touching the network or any external
state:

- `scripts/public_release_check.py` runs six checks against `--root`: (1) an OSI license file
  (`LICENSE`/`LICENSE.md`/`LICENSE.txt`) with at least 200 chars; (2) `README.md` present and
  non-empty; (3) no tracked path matching `secrets/`, `.env`, `keypass`, `*.key`, `*.mnemonic`,
  `*.seed`; (4) remote URLs carry no embedded credentials (`://user:pass@`); (5) no tracked file
  contains a PEM private-key block or a quoted 24+ char value assigned to
  secret/password/api-key; (6) clean worktree. It exits 1 if any check fails.
- `tests/test_public_release_check.py` adds 12 unittest cases using temporary local git repos
  (one pass case, one per failure branch, plus CLI exit codes).
- `DAVI_ACAO.md` documents the command to run before flipping visibility (expect only the
  license item to FAIL now, 0 after adding the chosen license).
- `docs/STATUS.md` records the audit: `gitleaks detect` clean over 100 commits, history
  contains no added key/seed/mnemonic/keypass/.env file, tracked files have no email/CPF/
  mnemonic lines, 271 tracked files. No external action happened.

Local verification by the author (not verifiable by Muse with shell disabled):
`python3 -m unittest tests.test_public_release_check` -> 12 tests OK; `make test` -> Ran 433
tests OK (incl. Gno suite ok); `make lint` exit 0; `git diff --check` exit 0; the script run on
the repo reports FAIL only for the missing LICENSE.

## Questions for Muse

1. Are any of the six checks vacuous or wrong in a way that would let a secret-bearing or
   unlicensed repo be reported ready for public release?
2. Do the tests actually pin each branch they claim to cover? Any false confidence?
3. Are the regexes (sensitive path, remote credential, secret assignment) sane — no obvious
   false negatives on what the check claims to cover; are false positives acceptable/documented
   as conservative?
4. Do the `DAVI_ACAO.md` and `docs/STATUS.md` edits overstate anything or misstate the owner
   gate / audit facts?
5. Any reason this script must not be added to the repo or used before the public flip?

Verdict needed: PASS or FAIL with prioritized findings.
