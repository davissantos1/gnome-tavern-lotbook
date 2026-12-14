construtor: OpenCode (operador)
revisor: Claude

# Addendum to the Round 36 exact-candidate request — 2026-12-14

This is a review-request addendum, not an approval. No Claude verdict exists for
this candidate; the weekly quota was still exhausted at the 2026-12-14 13:40 BRT
live check (`Claude_Ask.sh` answered `You've hit your weekly limit · resets Dec
15, 4pm`).

## Why this addendum exists

The Round 36 request was written against commit `356de68`. The tree has since
moved to `14df8e3` (Round 37 mutation evidence). A reviewer needs to know, before
spending a quota slot, whether the Round 36 packet still describes the current
executable candidate.

## Exact-tree verification (run 2026-12-14 13:40 BRT)

- `git diff --stat 356de68..HEAD` lists exactly three files, all documentation:
  `docs/STATUS.md`, `docs/mutacao/2026-12-14-lotbook-round37.md`,
  `docs/reviews/2026-12-14_round37_fingerprint.txt` (124 insertions, 0 deletions).
- `git diff --name-only 356de68..HEAD -- '*.gno' '*.py' 'scripts/*.sh' '*.toml' 'Makefile' 'tests/'`
  returns nothing: **no executable input differs**. The Round 36 packet's hashes
  therefore still describe the current executable candidate; no new packet was
  built.
- `make test` exited 0 on this tree (`Ran 270 tests ... OK` plus the Gno package
  suite `ok .`); `make lint` exited 0; `python3 scripts/gate_check.py --full`
  reports 1 failure / 0 warnings, still only REV-08 (needs deployment evidence).

## Evidence added since Round 36

Round 37 reran the N3 mutation campaign on the current realm: 256 valid mutants,
247 killed, 9 survived, 30 invalid, 0 timeouts → 96.5%, against 36 executable
inputs with aggregate SHA-256
`a9df694fab1e01db5492b545adbd770f515c18b9947b43f77b41f5443dcce19c`. The nine
survivors are the seven sites already triaged in rounds 15/17; report
`docs/mutacao/2026-12-14-lotbook-round37.md`, fingerprint
`docs/reviews/2026-12-14_round37_fingerprint.txt`.

## Ask (same six questions as Round 36, plus one)

Keep the Round 36 questions 1–6. Additionally:

7. Do the Round 37 survivor classes really correspond to the previously triaged
   equivalent mutants, or does one of them hide a behavioural gap that the
   current test suite cannot kill?

Return the same three separate verdicts (exact-candidate technical correctness,
prize competitiveness, release readiness). No local test is judge evidence and no
prize claim is made.
