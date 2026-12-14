---
construtor: OpenCode
revisor: Claude
marco: exact-candidate-round39-addendum
data: 2026-12-14
# Review request addendum: the reviewer verdict is still pending; this file is
# not an approval.
---

# Round 39 addendum — the Round 36 request no longer matches the executable tree

Companion to `docs/reviews/2026-12-13_claude_round36_request.md` and
`docs/reviews/2026-12-14_round38_request_addendum.md`. Read this after them, before
answering the pending review. Claude is the reviewer; nothing here replaces a verdict.

## What changed since the Round 36 candidate

`git diff --stat 356de68..HEAD`:

```
 docs/STATUS.md                                     | 62 ++++++++++++++++++++++
 docs/mutacao/2026-12-14-lotbook-round37.md         | 58 ++++++++++++++++++++
 docs/reviews/2026-12-14_round37_fingerprint.txt    | 46 ++++++++++++
 .../reviews/2026-12-14_round38_request_addendum.md | 51 ++++++++++++++++++
 scripts/smoke_local.py                             | 16 ++++++
 tests/test_smoke_local.py                          | 29 ++++++++++
```

`git diff --name-only 356de68..HEAD -- '*.gno' 'scripts/*.sh' '*.toml' 'Makefile'`
is empty: the realm, the Gno tests, the two deploy shell scripts and the Makefile are
byte-identical to the Round 36 candidate. Only one executable Python file and its test
changed, plus documentation.

## The executable change (commit `6f19b1d`)

`scripts/smoke_local.py` gained `check_ports_available()`, called first in `main()`. It
binds `127.0.0.1` on 26657 and then 8888 and exits with
`port <n> is already in use; stop the stale smoke process and retry` when a bind fails.
Rationale: an earlier smoke run in this session failed with `account g1celq… does not
exist` because a stale `gnodev` held those ports, so the new node never bound and the
`gnokey` client talked to the old chain. The project defect being fixed is the misleading
failure mode, not the stale process.

`tests/test_smoke_local.py` adds two regressions: the probe order/addresses for both
ports, and the busy-port message naming port 26657. Both patch `smoke.socket` so no real
port is touched.

Limits to judge explicitly:

- The check binds and immediately closes; it does not reserve the ports. A process that
  grabs a port between the check and `gnodev` startup would still fail later. That race is
  narrow for a single-user local smoke run and is not claimed as solved.
- The probe tests the `127.0.0.1` bind only, matching what the smoke script starts.

## Per-file hashes of the two changed executable files

```
d70d31f16e692203331cadfc63ed8f3e28696af93da4efd1b90f9b5956d53fcb  scripts/smoke_local.py
9a303c4a0aa71eeb4a65c905651544daa9f16ac77bbc69f0decbb1d583b5ea14  tests/test_smoke_local.py
```

Realm hashes are unchanged from Round 37 (`realms/lotbook/lotbook.gno` =
`fb1787f1d83bb3fbcfec6d68a18fe60026391b7c09db42ffdf30206c9bc18dad`).

## Fresh executable-input fingerprint

`docs/reviews/2026-12-14_round39_fingerprint.txt`: 36 inputs, aggregate SHA-256
`90a927ac559883504aed190d3085544b10bfae1cc242c25ddc4ba8d9500a6279` (Round 37 was
`a9df694f…`; the count is identical because two existing files changed in place).

## Verification run on this exact tree — 2026-12-14 15:10 BRT

| Check | Command | Result |
|---|---|---|
| Smoke helper tests | `python3 -m unittest discover -s tests -p 'test_smoke_local.py'` | 7 tests, OK |
| Full suite | `TMPDIR=/home/davi/tmp/gnome-round21 make test` | Python `Ran 272 tests ... OK`, Gno `ok .` |
| Lint | `make lint` | exit 0 |
| Gate | not re-run after this commit | last full run: 1 failure / 0 warnings, REV-08 only |

## Questions for this review

1. Is `check_ports_available()` correct and sufficient for its stated purpose, and are the
   two regressions meaningful rather than tautological?
2. Does the new first-statement call in `main()` change any existing smoke behavior or exit
   semantics in a way the Round 36 review would have judged differently?
3. With only these two files changed, do the Round 36 conclusions (deploy preflight
   fail-closed arithmetic, parser, fee/deposit ceilings, history handling) still hold for
   this tree?

No deployment, transaction, faucet call, publication or submission was made. Onyx
balance rechecked read-only at 15:12 BRT: `100000000ugnot`, still 44,000 ugnot below the
fail-closed preflight requirement.
