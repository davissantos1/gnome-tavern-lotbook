# Lotbook status

## Public-release preflight script and tracked-tree audit — 2026-12-16 18:20 UTC

Read-only audit of what would become public if the repository visibility were flipped today, plus
one new checked-in script and its tests. No external action, signature, deploy, publication or
submission:

- `scripts/public_release_check.py` (new, stdlib only, read-only, no network): checks for an
  OSI `LICENSE` at the root, `README.md`, no tracked secret paths (`secrets/`, `.env`, `keypass`,
  `*.key`, `*.mnemonic`, `*.seed`), no credentials embedded in remote URLs, no private-key block
  or secret assignment in tracked files, and a clean worktree. `tests/test_public_release_check.py`
  has 12 tests using temporary local repositories; `python3 -m unittest tests.test_public_release_check`
  returns `Ran 12 tests ... OK`.
- Run against the repository at HEAD: the only failing item is `licenca OSI -> sem arquivo LICENSE
  na raiz` (owner decision which license; `DAVI_ACAO.md` lists public repo + license as owner
  action). The worktree-clean item passes once the new files are committed.
- Tracked-tree audit evidence: `gitleaks detect` exits clean over 100 commits (`no leaks found`),
  `git log --all --diff-filter=A --name-only` lists no added key/seed/mnemonic/keypass/`.env`
  file (the only name match is `scripts/gen_testnet_key.sh`, a generator script), and searches of
  tracked files find no e-mail addresses, CPF-like strings or 24-word mnemonic lines. 271 files
  tracked, largest 112,481 bytes (`tests/test_shell_scripts.py`).
- Muse round 1 review of candidate `a1f2039` was requested
  (`docs/reviews/2026-12-16_muse_public_release_preflight_request.md`) and the headless
  read-only call failed with HTTP 429 `Subscription quota exhausted`, window resets
  2026-12-21T00:00:00Z (`docs/evidence/2026-12-16_muse_public_release_preflight_blocked.txt`).
  No Muse PASS exists for this candidate; the review stays pending.
- Remaining owner gates unchanged: Onyx deploy password file + approval, LICENSE choice and
  repository visibility, demo video, DoraHacks submission. Nothing was signed, deployed,
  published or submitted.

## Correction: the replacement Onyx address holds 300 GNOT, not 400 — 2026-12-16 03:52 UTC

Read-only, no signature and no broadcast. Three consecutive `gnokey query
auth/accounts/g1hjrz8c4f3cmugkzep6p7gpfstkys69unzacjvc -remote
https://rpc.onyx.testnets.gno.land:443` calls (03:50 and 03:52 UTC) all return
`"coins": "300000000ugnot"` with `"sequence": "0"`. The `400000000ugnot` written below for the
03:18 UTC check **cannot be reproduced on the replacement address**. The retired address
`g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg` is the one holding `400000000ugnot` (also `sequence:
"0"`), so the earlier line most likely read the retired account and attributed it to the
replacement. `sequence: 0` on both accounts means neither key has ever sent a transaction, so an
outgoing spend cannot explain a 400 → 300 drop; the 03:18 reading was wrong.

Consequence for the release gate: none, except accuracy. `300000000ugnot` (300 GNOT) is far above
whatever the preflight needs (live gas estimate `44000ugnot`, staged-size deposit estimate
`4220000ugnot` with a 2x margin), so funds do not block the Onyx deployment. The blocking item is
unchanged: `secrets/keypass` does not unlock `lotbook-onyx-fresh`, so the `-simulate only` step
stops at `invalid account password`, and only Davi can create the correct password file and
approve the broadcast.

**Read-only preflight re-run at HEAD `a3f771a` (03:56 UTC, no signature, no broadcast).** With
`LOTBOOK_GNOKEY_HOME=/home/davi/.gnokey-lotbook-onyx-fresh`,
`LOTBOOK_GNOKEY_NAME=lotbook-onyx-fresh`, `LOTBOOK_ADDRESS_FILE=/tmp/lotbook-new-wallet-address`
and a deliberately wrong dummy password file, `scripts/deploy_onyx.sh` cleared every check and
stopped exactly where expected:

```
Gas Onyx: 40000000 gas a 1ugnot/1000 gas = 44000ugnot; depósito limitado pelo default_deposit 100000000ugnot.
data: "300000000ugnot"                         # balance confirmed live for the replacement address
Bytes staged: 21100 / Live storage price: 100 ugnot/byte
Estimated storage deposit (2x margin): 4220000 ugnot   # within the 100000000ugnot cap
Simulando addpkg com o depósito estimado antes do broadcast...
unable to sign transaction bytes, invalid account password
estimated-deposit simulation failed; refusing broadcast
```

So the password file is the single remaining operator-side obstacle: with a correct password the
same command reaches the interactive `DEPLOY LOTBOOK ONYX` confirmation, and the script refuses to
broadcast on its own. Everything else in the deploy path is proven against the live Onyx RPC at
this exact HEAD.

## Semgrep setup hardening raced, Muse round 3 PASS, second green remote CI — 2026-12-16 03:27 UTC

- **Candidate `39769c6`** applies Muse's four round-2 non-blocking notes to the Semgrep CI
  setup: the managed virtualenv is now checked before any ambient `semgrep` on `PATH` (the
  hash-locked artifact `make setup` built cannot be shadowed), and tests assert
  `--only-binary=:all:`, no `GITHUB_PATH` write on all three failure paths, the venv-creation
  failure cleanup and the post-install wrong-version cleanup. New tests: 134 shell tests (was
  131); `make test` → `Ran 421 tests in 24.970s`, `OK` plus the full Gno suite `ok` (was 418);
  `make lint`, `make security` and `git diff --check` exit 0.
- **Muse round 3 → PASS (technical only)** on `39769c6`
  (`docs/reviews/2026-12-16_muse_semgrep_setup_review_r3.md`); docs commit `eb8c5e3` records it.
- **Second green remote CI:** run `49708161345` (`ci/eb8c5e30767e`, commit `eb8c5e3`) finished
  **success in 12m59s** with `PASS make test`, `PASS make lint`, `PASS make security`,
  `PASS make mutation` and **`0 falha(s), 0 aviso(s)`**. `scripts/ci_status.py --sha
  eb8c5e3… --branch ci/eb8c5e30767e` returns `CI green` (exit 0). Nothing was pushed to
  `main`, deployed, signed, published or submitted.
- **Onyx read-only balance recheck (03:18 UTC):** replacement address holds `400000000ugnot`
  (400 GNOT), up from 300 GNOT on 2026-12-15. **CORRECTED at 03:52 UTC:** the 400 GNOT figure
  was not reproducible on the replacement address; three queries returned `300000000ugnot` with
  `sequence: 0`, and the `400000000ugnot` belongs to the retired address `g17vlcuv…`. 300 GNOT
  still covers the preflight, so this is an accuracy fix, not a new blocker. See the entry at
  the top of this file.

## First green remote CI — 2026-12-16 03:01 UTC

Run `49704398134` (branch `ci/bd8dad178522`, commit `bd8dad1`, whose only non-doc parent is the
reviewed `672c354`) finished **success** in 12m37s. Inside the job, the gate printed
`PASS CI remoto verde -> current ci/<sha> Actions run`, `PASS make test`, `PASS make lint`,
`PASS make security`, `PASS make mutation` and **`0 falha(s), 0 aviso(s)`** — the Semgrep fix is
what turned `make security` green, and the release-only REV-08 gate stays deferred in `--ci` mode
by design.

This is the first green remote CI for this repository, so the gate's "remote CI green" item now has
real evidence for this SHA. It is not a release: nothing was pushed to `main`, deployed, signed,
published or submitted. What remains before `make ship` is the release gate itself (REV-08: Onyx
deploy, public repo, demo video), which is owner-only work.

## Quality gate reached make security and failed on a missing Semgrep — 2026-12-16 02:45 UTC

With the workflow loading again, run `49700491398` (branch `ci/fc7abf239ce5`) executed the real gate
and exposed the next defect: `PASS make test`, `PASS make lint`, then
`FAIL make security` with `make: semgrep: No such file or directory` (`Error 127`). The runner only
has what `make setup` installs, and `setup` installed the Gno toolchain and gitleaks but not Semgrep,
while `make security` calls `semgrep scan`. The same run produced the first `PASS CI remoto verde`
in the gate, because the gate now reads the run for the pushed `ci/<sha>` branch.

Fix, reviewed and pushed as candidate `672c354` (`bd8dad1` adds only the review records):

- New `scripts/setup_semgrep_ci.sh`: reuses a Semgrep at the pinned version already on `PATH` or in
  the managed virtualenv; otherwise creates an isolated virtualenv and installs from
  `scripts/semgrep_lock_ci.txt` with `pip --require-hashes --only-binary=:all:`. A tampered artifact
  is refused instead of executed. All three failure paths remove the partial virtualenv, and
  `GITHUB_PATH` is appended only after the version check.
- `scripts/semgrep_lock_ci.txt`: 67 pinned distributions with sha256, resolved for CPython 3.12 on
  x86_64 Linux; the header carries the exact regeneration command. Validated with
  `pip install --dry-run --ignore-installed --only-binary=:all: --platform manylinux_2_34_x86_64
  --platform manylinux2014_x86_64 --platform manylinux_2_17_x86_64 --python-version 3.12
  --require-hashes -r scripts/semgrep_lock_ci.txt` → exit 0.
- `Makefile`: `security` runs `SEMGREP_SEND_METRICS=off semgrep scan …` (telemetry off; rule sets and
  `--error` unchanged), `setup` runs the installer, `lint` syntax-checks it.
- Tests: six setup tests (hash-pinned install asserted through the fabricated pip's logged argv,
  `PATH` reuse, managed-install reuse with `GITHUB_PATH`, refusal of a mismatched install, refusal of
  a non-venv path, cleanup after a failed install) plus a configuration test that keeps every binary
  `make security` runs installed by `make setup` and every lock line hash-pinned.

Verification on `672c354`: `make test` **418 Python tests OK** plus the full Gno suite `ok`,
`make lint` exit 0, `git diff --check` exit 0, `make security` exit 0 locally, and
`gate_check.py --root . --full` **2 failures / 0 warnings** (no CI run yet for the new SHA; REV-08).
**Muse:** round 1 FAIL on `07d88c2` (weak integrity, tests over-claiming); round 2 **PASS**
(technical only) on `672c354`, with four non-blocking notes recorded in
`docs/reviews/2026-12-16_muse_semgrep_setup_review_r2.md`. The exact SHA was pushed to
`ci/bd8dad178522`; the run for it must be read before anyone claims green CI. No deploy,
publication, signature or submission.

## CI workflow rejected by GitHub — 2026-12-16 02:15 UTC

The first remote CI run (push of `933da81` to private branch `ci/933da81`) completed in 0 s with
**zero jobs**, and GitHub listed it as `.github/workflows/ci.yml` instead of `CI` — its signal that
the workflow file was rejected at load time
(https://github.com/davissantos1/gnome-tavern-lotbook/actions/runs/49695951018; the `Security`
workflow from the same push ran normally). Cause found by comparing the two files against the
official context-availability table: `jobs.build.env.GNO_INSTALL_ROOT: ${{ runner.temp }}/gno-toolchain`
used the `runner` context, which is not allowed in `jobs.<job_id>.env` (only `github`, `needs`,
`strategy`, `matrix`, `vars`, `secrets`, `inputs` are; `runner` exists for step-level keys). The
toolchain root now sits on the two steps that need it (`make setup` and
`python3 scripts/gate_check.py --ci --run`), where `runner.temp` is legal and resolves to the same
path on the same runner, so behaviour is unchanged.

Regression tests: `tests/test_ci_ship_config.py::test_job_level_env_uses_only_contexts_github_allows`
parses `jobs.*.env` and fails on step-only contexts (it reproduced the defect before the fix), and
`::test_gno_toolchain_root_reaches_the_setup_and_gate_steps` keeps the variable on both steps.
Verification on this candidate: `make test` **410 Python tests OK** plus the full Gno suite
(`ok .`), `make lint` exit 0, `git diff --check` exit 0, `gate_check.py --root . --full` **2
failures / 0 warnings** (remote `main` has no CI run yet; REV-08 open). No transaction, deploy,
publication or submission.

## Current checkpoint — 2026-12-16 01:58 UTC

The final GNOT screening cutoff (2026-12-16 01:00 UTC / Dec 15 22:00 BRT) has passed. Davi confirmed on 2026-12-16 that no DoraHacks BUIDL exists; this session has no new evidence of Onyx GPAS, initial screening, organizer exception, mainnet funding, or deployment. Prize eligibility is therefore unconfirmed and may have lapsed. The recorded final submission deadline remains 2026-12-18 01:00 UTC / Dec 17 22:00 BRT; recheck the official event page before acting. The official Gno.land account reports that mainnet v1.9.0 resumed, but gnoweb, RPC, and indexer services may be temporarily unavailable during infrastructure work. This does not establish the cause of our DNS failure. Evidence: `REGRAS_OFICIAIS.md`; official timeline at https://www.teapawt.org/_gnoland (checked 2026-12-16 01:42 UTC, lines 50–54); current time from `clock__curr_time` at 2026-12-16 01:58 UTC.

Current local full gate at HEAD `933da81`: exactly two failures — remote CI cannot be read because `gh` is missing/unauthenticated, and archived critical/high REV-08 remains open until real release artifacts exist. At Davi's explicit authorization, commit `933da81698d5500b0c2b0eaa4a81d32d4f8f05cb` (62 commits over remote `main`) was pushed to private branch `ci/933da81`; `git ls-remote --heads origin refs/heads/ci/933da81` confirmed that exact SHA. `make ci-status` then exited 2 because `gh run list` could not authenticate, so remote CI result is unknown, not green. The untracked `docs/reviews/review1.md` is a low-severity review and does not address REV-08. The Onyx RPC balance last confirmed on 2026-12-15 was 300 GNOT; a mainnet balance query on 2026-12-16 failed at DNS resolution, so no current mainnet balance is established. No transaction, deploy, publication of a public repo, or DoraHacks submission was made.

Onyx deployment preflight on 2026-12-16 01:58 UTC used the replacement keybase and the public address Davi supplied. The read-only RPC confirmed `300000000ugnot`; live gas estimate was `44000ugnot`; live default deposit cap was `100000000ugnot`; staged package size was 21,100 bytes; storage price was 100 ugnot/byte; estimated deposit with 2x margin was `4220000ugnot`. The explicit `-simulate only` step failed before any broadcast because the configured password file did not unlock the new key (`invalid account password`). A follow-up check at 02:00 UTC confirmed `/home/davi/.gnokey-lotbook-onyx-fresh/keypass` and `/home/davi/.gnokey-lotbook-onyx-fresh/address` do not exist; `secrets/keypass` is not valid for the new wallet. No signature or transaction was sent. Retry only after Davi creates a local password file for the new key; never ask him to send it in chat. Command used: `env GNO_INSTALL_ROOT="$PWD/.tmp/gno-toolchain" LOTBOOK_GNOKEY_HOME=/home/davi/.gnokey-lotbook-onyx-fresh LOTBOOK_GNOKEY_NAME=lotbook-onyx-fresh LOTBOOK_ADDRESS_FILE=/tmp/lotbook-new-wallet-address LOTBOOK_PASSWORD_FILE=secrets/keypass bash scripts/deploy_onyx.sh`.

The replacement wallet address is still the public address supplied by Davi; its key material remains outside the repository. The exposed old deploy credential must not be reused; revocation status remains unknown. Do not sign or broadcast without the owner-controlled release gate.

Last reviewed: 2026-12-15

## Wallet-backed deploy path — 2026-12-15 22:43 UTC

`bash -lc 'source scripts/env.sh && gnokey list -home /home/davi/.gnokey-lotbook-onyx-fresh'` confirmed the replacement keybase exists and its public address matches the one Davi supplied. A read-only query to the official Onyx RPC this turn again showed `300000000ugnot`; no transaction was signed or sent. Davi's last reported status is no DoraHacks BUIDL. The final GNOT screening cutoff is 2026-12-16 01:00 UTC / Dec 15 22:00 BRT, about 2h17 from this checkpoint.

The deploy scripts now accept `LOTBOOK_GNOKEY_HOME`, `LOTBOOK_GNOKEY_NAME`, `LOTBOOK_ADDRESS_FILE`, and `LOTBOOK_PASSWORD_FILE`, so the replacement keybase can stay outside the repository. Both scripts reject password files with group/world permissions and keybase directories with group/world permissions; they also verify the selected key matches the configured address, reject flag-like names and check lexical plus resolved secret paths against the physical repository root. Regressions cover `realpath` failures, unignored symlinks, exact-root paths and a symlinked checkout on both chains. README documents this flow. Muse Round76 returned technical PASS on the exact candidate; its five-file manifest was verified. Earlier review findings are resolved. `TMPDIR=/tmp GNO_INSTALL_ROOT=/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern/.tmp/gno-toolchain OMP_NUM_THREADS=4 GOMAXPROCS=4 make test` passed **408 Python tests** and the full Gno realm suite; `make lint`, `SEMGREP_SEND_METRICS=off make security`, and `git diff --check` passed. The full N3 gate still has two failures: remote CI cannot be read because `gh` is unavailable/unauthenticated, and REV-08 awaits release artifacts. No BUIDL, Onyx deployment or GPAS is confirmed. Do not use the compromised old wallet.

## Muse Round71 parser follow-up and Onyx faucet check — 2026-12-15 21:15 UTC

The Round71 exact-candidate review and its original 42-file manifest were
verified in the preceding checkpoint. Muse found formatting gaps for
Markdown-decorated labels, same-line fields, uncommon list prefixes,
zero-width characters and unclosed code fences. Regression tests reproduced
these fail-open paths. The parser now detects these labels, skips closed fenced
examples and fails closed on unclosed fences. Current regression details follow
below; the final exact candidate received Muse Round72 technical PASS.

Read-only query of the official Onyx RPC on 2026-12-15 20:38 UTC confirmed the
new wallet address supplied by Davi holds `300000000ugnot` (300 GNOT). No
transaction was signed or sent. Davi confirmed there is still no DoraHacks
BUIDL. The previously recorded GNOT selection cutoff is 2026-12-16 01:00 UTC /
Dec 15 22:00 BRT, about 4h22m after this check; without a submitted build,
Onyx GPAS and initial screening by that cutoff, eligibility is not established.

`python3 scripts/gate_check.py --root . --full --json` exited 1 with two
failures: remote GitHub CI cannot be read because `gh` is unavailable or
unauthenticated, and archived critical/high REV-08 remains open pending actual
release artifacts. No deploy, submission, publication or wallet transaction
has occurred.

`python3 -B -m unittest tests.test_ci_ship_config tests.test_gate_check_extended tests.test_ci_status` passed 94 tests at 20:48 UTC after the latest regressions for uncommon Unicode/list prefixes, zero-width characters, and closed/unclosed code fences. The full gate still has the same two blockers.

The Round72 cold review found more bypasses with interleaved list/quote
prefixes, H2/H7 label prefixes and extra Unicode bullets. Regressions now cover
these cases; parsing loops through interleaved prefixes and strips heading
markers. The updated focused command `python3 -B -m unittest tests.test_ci_ship_config tests.test_gate_check_extended tests.test_ci_status` passed **97 tests** at 20:52 UTC.

Follow-up Muse reviews found standard `*` bullets could be stripped as
emphasis, and rare emoji/symbol prefixes and fullwidth labels bypassed the
matcher. Regressions now cover `*`, `_`, combined emphasis/list prefixes,
emoji/dingbats and fullwidth labels. The parser applies NFKC and removes
leading Unicode punctuation/symbol/mark characters after recognized ordered
list markers. `python3 -B -m unittest tests.test_ci_ship_config tests.test_gate_check_extended tests.test_ci_status` passed **101 tests** at 21:10 UTC. `TMPDIR=/tmp GNO_INSTALL_ROOT=/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern/.tmp/gno-toolchain OMP_NUM_THREADS=4 GOMAXPROCS=4 make test` passed **390 Python tests** and the complete Gno realm suite. `make lint` and `SEMGREP_SEND_METRICS=off make security` passed; Gitleaks found no leaks, and Semgrep passed. `git diff --check` passed. Muse Round72 returned a technical PASS on the exact candidate, with four low/informational format limits recorded in `docs/reviews/2026-12-15_muse_round72_review.md`. All seven review hashes were checked after the response. No release approval was given.

## Muse Round70 parser follow-up — 2026-12-15 20:20 UTC

Muse Round70 returned technical PASS and three low parser findings; the 38-file
manifest passed local `sha256sum -c` after review. Report:
`docs/reviews/2026-12-15_muse_round70_review.md`. The findings covered numbered
or Unicode list prefixes, H4 finding boundaries, and spaces before field
colons. Three regression tests in `tests/test_ci_ship_config.py` failed before the parser fix and passed after;
the changes recognize those prefixes, whitespace around severity/status
colons, and H3–H6 headings, and include finding IDs in gate diagnostics.

After the fix, `python3 -B -m unittest tests.test_ci_ship_config tests.test_gate_check_extended tests.test_ci_status` passed **84 tests**.
`TMPDIR=/tmp GNO_INSTALL_ROOT=/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern/.tmp/gno-toolchain OMP_NUM_THREADS=4 GOMAXPROCS=4 make test` exited 0 with **373 Python tests** and the complete Gno realm suite passing. The first full attempt under `/dev/shm` had one fresh-gas-price assertion failure; the individual test and all 107 shell-script tests passed, then the complete suite passed on the `/tmp` rerun. `make lint` and `SEMGREP_SEND_METRICS=off make security` exited 0. Mutation input hashes still equal the Round41 report hashes; the current-input campaign passed at 96.6%: 254/263 valid mutants killed, 9 survived, 30 invalid, 0 timeouts/errors (`TMPDIR=/tmp python3 -u scripts/mutate_realm.py`).

`python3 scripts/gate_check.py --root . --full --json` remains red with exactly
two failures: remote GitHub CI cannot be read because `gh` is not authenticated,
and archived critical/high REV-08 remains open pending release artifacts. N3,
EVID, secrets, required-file, risk and retrospective checks pass. A new
exact-candidate Muse review is pending after the Round70 findings were fixed.

On 2026-12-15, Davi reported in chat that no DoraHacks build exists yet and
asked how to create a replacement wallet. Instructions were given for a fresh
`gnokey` keybase under `~/.gnokey-lotbook-onyx-fresh`; keep the mnemonic offline
and private. No wallet, Onyx deployment, BUIDL submission, publication,
transaction or push occurred. Official organizer update checked at 20:09 UTC
sets the final GNOT screening cutoff at 2026-12-16 01:00 UTC / Dec 15 22:00 BRT;
at this 20:20 UTC checkpoint it is about 1h40m away. Eligibility requires a
submitted build, Onyx GPAS and initial screening before cutoff; Lotbook has
none of those statuses confirmed.

## N3 continuation verification — 2026-12-15 20:09 UTC

The candidate's local N3 components were re-run individually after the Round69
parser changes. `TMPDIR=/dev/shm GNO_INSTALL_ROOT=/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern/.tmp/gno-toolchain OMP_NUM_THREADS=4 GOMAXPROCS=4 make test` exited 0: **370 Python tests passed** and the full Gno realm test suite passed. `make lint` exited 0. `SEMGREP_SEND_METRICS=off make security` exited 0; Gitleaks found no leaks, dependency audit found no third-party manifests, and Semgrep passed. `TMPDIR=/tmp python3 -u scripts/mutate_realm.py` exited 0: **263 valid mutants, 254 killed, 9 survived, 30 invalid, 0 timeouts/errors (96.6%)**, meeting the 80% N3 threshold. Survivors match the already-triaged Round41 set; report: `docs/mutacao/2026-12-15-lotbook-round41.md`.

`python3 scripts/gate_check.py --root . --full --json` exited 1 with exactly **2 failures**: remote GitHub CI cannot be read because `gh` is not authenticated, and the archived critical/high REV-08 finding remains open pending real release evidence. Level, repository, secrets, required files, risk, retrospective and EVID checks passed. A subsequent integrated `--full --run` attempt was interrupted after it stopped producing output while awaiting `make test`; the direct `make test` above passed. Thus the local N3 commands pass, but the full gate is still not green and the exact candidate cold Muse review remains pending.

Fresh organizer check on `https://www.teapawt.org/_gnoland` at 2026-12-15 20:09 UTC confirms the second and final GNOT screening cutoff is **2026-12-16 01:00 UTC / 2026-12-15 22:00 BRT**, with payment due by 13:00 UTC. A build must already be submitted on DoraHacks, pass Onyx GPAS, and pass initial screening by the cutoff; GNOT goes to the testnet deployment address. This cutoff is still in the future at this timestamp. Lotbook's own submission, GPAS and selection status remain unconfirmed. No submission, deploy, wallet transaction, publication, or push occurred.

## CI bootstrap and release-gate separation — 2026-12-15

### Muse Round 68 follow-up — 2026-12-15

Muse's cold read-only review returned technical **PASS** with five potential
findings (see `docs/reviews/2026-12-15_muse_round68_review.md`). Regression
coverage and fixes now: release deferral is bound to the sole allowlisted
finding `REV-08` in its archived review; English `Severity: Critical` /
`Status: OPEN` findings fail; skipped and neutral Actions conclusions fail;
every checkout in both CI and security workflows sets
`persist-credentials: false`; and `tests/test_ci_ship_config.py` asserts that
`sh`/`run_make` children receive neither GitHub token. The new focused suite passed 83 tests, including
the original tests. The Round 68 verdict covers the prior candidate only; these
post-review changes require a new exact-hash cold Muse review. Full N3 and
release remain blocked by remote CI and REV-08 artifacts.

Latest integrated check after those fixes, at 2026-12-15 19:13 UTC:
`TMPDIR=/dev/shm GNO_INSTALL_ROOT=/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern/.tmp/gno-toolchain SEMGREP_SEND_METRICS=off python3 -u scripts/gate_check.py --root . --full --run` exited 1 with **2 failures, 0 warnings**. `make test`, `make lint`, `make security`, `make mutation`, and EVID all passed. The only failures are unverifiable remote CI (`ci_status: no CI runs found`) and the genuine open REV-08 release blocker. A first run after the fixes exposed a stale test assertion and prose false-positive in review parsing; regression tests now cover both, and this clean integrated run passed the full local suite. Focused tests: `python3 -m unittest tests.test_ci_ship_config tests.test_ci_status tests.test_gate_check_extended tests.test_gate_check_coverage` passed 112 tests; `git diff --check` passed before the integrated run.

### Muse Round 69 follow-up — 2026-12-15

Muse Round 69 returned technical **PASS** and identified three potential
parser gaps: bullet-prefixed severity/status labels, preamble findings before
the first `###`, and duplicate/revised REV-08 blocks passing the release
allowlist. Each gap received a regression test that failed before the fix.
`scripts/gate_check.py` now accepts the supported bullet labels, scans the
preamble, and defers only the unique REV-08 block whose SHA-256 matches the
archived reviewed finding. Focused command `python3 -m unittest
tests.test_ci_ship_config tests.test_gate_check_extended tests.test_ci_status`
passed **81 tests**; `git diff --check` passed. A fresh static full gate reports
EVID PASS and exactly the same two failures: remote CI is unreadable because
shell `gh` is missing/not authenticated, and the genuine REV-08 release blocker
is still open. The integrated full N3 run and a new exact-hash cold Muse review
are pending for this updated candidate. Round 69 report and manifest:
`docs/reviews/2026-12-15_muse_round69_review.md` and
`docs/reviews/2026-12-15_muse_round69_hashes.txt`.

The GitHub workflow now invokes `python3 scripts/gate_check.py --ci --run` for
pushes to `main`/`ci/**` and pull requests. In `--ci` mode, the current Actions
run is accepted only for a supported event with a matching checked-out
`GITHUB_SHA`; a `ci/<sha-prefix>` push and pull request do not query their own
pending run. A `main` push checks the exact SHA on `ci/<sha-prefix>`. The local
`--full` gate remains strict and queries remote CI; it also continues to fail
on REV-08. CI mode defers only critical/high findings explicitly marked
`Gate: release`, and untagged open critical/high findings continue to fail.
REV-08 received this classification without changing its severity or status.

Verification on 2026-12-15: `python3 -m unittest tests.test_ci_ship_config tests.test_gate_check_coverage` passed **54 tests**; `git diff --check` passed. The integrated N3 command
`TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 -u scripts/gate_check.py
--root . --full --run` completed `make test`, `make lint`, `make security`, and
`make mutation` successfully. That integrated run reported 3 failures, including
a broken inline test-command line in this new STATUS paragraph. After correcting
the evidence formatting, a fresh static run of `python3 scripts/gate_check.py --root . --full --json` returned EVID PASS and exactly **2 failures**: remote GitHub CI cannot be verified because `gh` is unauthenticated, and REV-08 still requires actual release artifacts. These are not waived by CI mode; deployment and release remain NO-GO. No remote push, wallet transaction, deployment, publication, or competition submission occurred.

The first focused run caught tests writing a fake `ci_status.py` over the
repository copy. The file was restored from the committed version, and the
replacement tests use isolated temporary roots. No test helper now writes into
the source checkout.

## 2026-12-15 continuation — N3 gate and organizer cutoff

After adding valid reviewer metadata to the Round63/64 evidence files, the
integrated N3 command `TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 -u
scripts/gate_check.py --root . --full --run` completed again: `make test`,
`make lint`, `make security`, `make mutation`, and EVID PASS; aggregate **2
failures, 0 warnings**. Remaining failures are (1) no verifiable remote CI run
(`ci_status: no CI runs found`) and (2) archived critical/high REV-08 remains
open until real release artifacts exist. Current static full gate also reports
only these two failures; the Round63/64 metadata omissions are resolved.

Live read-only RPC checks at 2026-12-15 16:17 UTC succeeded: mainnet
`v1.9.0`, height 2307176, `catching_up=false`; Onyx `v1.9.0-rc.2`, height
1881241, `catching_up=false`. Commands: `curl -fsSL
https://rpc.gno.land/status` and `curl -fsSL
https://rpc.onyx.testnets.gno.land/status`. The official Onyx GPAS dashboard
was also reachable and showed automatic GPAS runs through 2026-12-15 15:02 UTC;
its live listing contained no Lotbook path. This is only a dashboard snapshot, not
a lookup for a wallet/path the owner has not confirmed.

The official Gno.land account's Dec 15 reminder says the final GNOT batch
requires a DoraHacks-submitted build that passes testnet GPAS and initial
screening by **2026-12-16 01:00 UTC**; payment is due by 13:00 UTC and goes to
the testnet deployer address. Builds not receiving GNOT are not prize-eligible.
The final submission deadline remains 2026-12-18 01:00 UTC. The user's latest
wallet/build/funding confirmation is pending. Source and detail: `REGRAS_OFICIAIS.md`
and <https://www.teapawt.org/_gnoland> (official Gno.land account timeline).
The account says Onyx GPAS, RPC and faucet are back to normal and queued
packages are being processed; this does not prove Lotbook's deployment or
eligibility.

GitHub's connected read-only integration returned 404 for the private repository;
`gh` is unauthenticated in the shell. Remote CI therefore remains unverified. No
remote write, deploy, wallet transaction, publication, or DoraHacks submission
was performed.

## Security audit — render path bound — 2026-12-15

The pre-release static audit found that `Render(path)` accepted arbitrarily
long route strings even though stored title, description, salt, history and
catalog work were bounded. Added a 32-byte path limit before normalization or
parsing. TDD evidence: the new 33-byte rejection test made `make test` fail in
the Gno suite before the implementation; after the guard,
`TMPDIR=/dev/shm GNO_INSTALL_ROOT=/home/davi/Work/Research/Oportunidades_Programacao_Competitiva/DoraHacks_GnomeTavern/.tmp/gno-toolchain make test`
exited 0 (358 Python tests plus the Gno realm suite, including 32/33-byte
boundary cases).

Current-input mutation command `TMPDIR=/dev/shm make mutation` exited 0:
263 valid, 254 killed, 9 survived, 30 invalid, 0 timeouts/errors (96.6%). The
mutated `>` to `>=` path-boundary variant is killed by tests for both exactly
32 bytes and 33 bytes. Hashes and survivor triage are in
`docs/mutacao/2026-12-15-lotbook-round41.md`. `git diff --check` exited 0.
The full isolated local Gno v1.9.0 smoke on this exact source passed on 2026-12-15. `TMPDIR=/dev/shm GNO_INSTALL_ROOT=/tmp/gnome-tavern-gno-1.9.0-toolchain GNOROOT=/tmp/gnome-tavern-gno-v1.9.0-rc.2-src PATH=/tmp/gnome-tavern-gno-1.9.0-toolchain/bin:$PATH python3 scripts/smoke_local.py` ended `SMOKE PASSED`; this is the latest complete smoke run after the Render path bound, and its addpkg used 32,539,705 gas under the configured local deploy-script limit. The earlier v1.9.0 smoke recorded below used 32,403,310 gas; these are separate local runs with different measured gas usage, not a conflicting result. Escrow, catalog/lot links, sealed reveal/refund/settlement, English refund/withdrawal/settlement, and final zero realm balance passed on a disposable local chain. No public network transaction was made.

Fresh static full gate `python3 -u scripts/gate_check.py --root . --full --json` on this candidate: EVID PASS and exactly two failures — CI-remoto cannot be read because `gh` is missing/not authenticated, and archived critical/high REV-08 remains open. The integrated N3 command `TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 -u scripts/gate_check.py --root . --full --run` completed on this candidate: `make test`, `make lint`, `make security`, and `make mutation` all PASS; EVID PASS; aggregate **2 failures, 0 warnings**. Remaining failures are remote CI (`ci_status: no CI runs found`) and archived critical/high REV-08. This is not a green N3 gate. The previous v1.9.0 smoke record below is an earlier separate execution (32,403,310 gas); the latest current-source run above is canonical for this candidate (32,539,705 gas). Muse Round 63 returned a technical **PASS** for the current code/evidence scope, with no blocking code defect. It did not verify hashes independently; local fingerprint and `sha256sum -c` checks still need to bind the exact reviewed files. Release remains NO-GO. Muse Round 64 returned **PASS** for the documentation close-out only (not release approval); it confirmed the local-only smoke, two remaining gate failures, separate gas readings, and owner/security blockers. See `docs/reviews/2026-12-15_muse_round64_review.md`.

The complete security audit still has one confirmed critical owner-controlled
issue: a prior isolated review copy exposed the old deploy credential; the
owner last confirmed it was not rotated. It must remain abandoned and cannot be
used. No secret value was read or reproduced. Current `make security` and
historical gitleaks scan pass for repository/history, which does not revoke the
external exposed wallet. Deployment remains NO-GO pending fresh wallet, funding
and eligibility, authenticated green CI, REV-08 artifacts, and owner release
actions.

## Remote CI gate hardening — Rounds 52–55 — 2026-12-15

Muse Round 52 found a local environment-variable bypass; Round 53 confirmed
that removing it still left a full-gate skip on main pushes. Muse Round 54
returned **PASS** for the replacement: the full `gate_check.py --full --run`
step runs on every workflow event, and a main push checks the completed exact
SHA on `ci/<sha-prefix>` rather than querying its own pending run. Other events
and local full gates query `main`. Failed SHA lookup, red/pending/no-run, and
unreadable CI all fail closed. See
`docs/reviews/2026-12-15_muse_round54_review.md`.

Round 54's nonblocking security note was that `GH_TOKEN` in the quality-gate
step also reached `make test`, lint, security, and mutation subprocesses. Round
55 hardening removes `GH_TOKEN` and `GITHUB_TOKEN` from all default gate child
process environments and passes them explicitly only to the `ci_status.py`
query. Checkout credentials are not persisted. TDD evidence: the token
inheritance and status-query tests first failed against the old runner; after
the fix, `python3 -m unittest tests.test_gate_check_coverage tests.test_ci_ship_config`
passed 49 tests. `git diff --check` passed. Muse Round 55 returned **PASS**;
exact binding was not checked by Muse, while `sha256sum -c` passed locally
before review. See `docs/reviews/2026-12-15_muse_round55_review.md`.

Direct read-only `/status` calls at 2026-12-15 14:14 UTC reported mainnet
`build_version=v1.9.0`, height 2305299, not catching up, and Onyx
`build_version=v1.9.0-rc.2`, height 1879257, not catching up. The official
upgrade ledger lists both resumes, with mainnet close-out still pending at its
latest entry. Sources/evidence: `curl -fsSL https://rpc.gno.land/status`,
`curl -fsSL https://rpc.onyx.testnets.gno.land/status`, and
`https://github.com/gnolang/gno/issues/6633`.

The official Gno v1.9.0 `CHECKSUMS.txt` and downloaded Linux amd64 `gno`,
`gnokey`, and `gnodev` matched the published hashes; the release source checkout
is commit `fc88fda087bf7cc548bf725bde006feff7643ce9`, shared with Onyx rc.2.
Evidence: `sha256sum /tmp/gnome-tavern-gno-v1.9.0-CHECKSUMS.txt /tmp/gnome-tavern-gno-v1.9.0-gno /tmp/gnome-tavern-gno-v1.9.0-gnokey /tmp/gnome-tavern-gno-v1.9.0-gnodev` and `gno version`/`gnokey version` -> v1.9.0.

The complete isolated local smoke then ran on 2026-12-15 using that official
v1.9.0 toolchain:
`TMPDIR=/dev/shm GNO_INSTALL_ROOT=/tmp/gnome-tavern-gno-1.9.0-toolchain GNOROOT=/tmp/gnome-tavern-gno-v1.9.0-rc.2-src PATH=/tmp/gnome-tavern-gno-1.9.0-toolchain/bin:$PATH python3 scripts/smoke_local.py`
reported `SMOKE PASSED`. It deployed only to a disposable local gnodev chain;
addpkg used 32,403,310 gas under the deploy script limit, and escrow, catalog
and lot links, sealed reveal/refund/settlement, English bid refund/withdrawal,
settlement, and final zero realm balance checks all succeeded. This verifies local
v1.9.0 compatibility and the smoke scenarios, not public testnet/mainnet
behavior or eligibility.

The full N3 command
`TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 -u scripts/gate_check.py --root . --full --run`
completed on 2026-12-15 after the EVID wording correction. `make test`,
`make lint`, `make security`, and `make mutation` all returned PASS; EVID
returned PASS. Final result: **2 failures, 0 warnings** — remote CI has no
verifiable run because GitHub CLI authentication is unavailable, and archived
critical/high REV-08 remains open. Evidence command:
`TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 -u scripts/gate_check.py --root . --full --run`.
The preceding full-gate attempts stalled in `make test` and were interrupted;
they are not counted as evidence. An independent current-input rerun,
`TMPDIR=/dev/shm make mutation`, result: 261 valid, 252 killed, 9 survived,
30 invalid, 0 timeouts, 0 errors (96.6%); see
`docs/mutacao/2026-12-15-lotbook-round40.md` and its three source hashes.
Muse Round 56 returned **PASS** with no blocking defect in the integrated
review snapshot; its 30 listed source/doc/report hashes were checked locally
with `sha256sum -c` after that review. The STATUS amendment and current mutation
report were added afterward; later review records cover the updated evidence.
See `docs/reviews/2026-12-15_muse_round56_review.md`.

Release remains NO-GO: archived critical/high REV-08 is still open, the old
deploy credential has not been reported revoked, fresh wallet and GNOT/GPAS
eligibility are unconfirmed, and no remote CI run is verified. No push,
deployment, publication, transaction, or competition submission has occurred.

## Round 48 N3 and security update — 2026-12-15

### Current network compatibility gate

Live read-only RPC `/status` at 2026-12-15 14:14 UTC reported mainnet
`build_version=v1.9.0`, height 2305299, not catching up, and Onyx
`build_version=v1.9.0-rc.2`, height 1879257, not catching up. Commands:
`curl -fsSL https://rpc.gno.land/status` and
`curl -fsSL https://rpc.onyx.testnets.gno.land/status`. The official issue
`https://github.com/gnolang/gno/issues/6633` records the coordinated resumes at
mainnet block 2300803 and Onyx block 1861503; mainnet close-out is still pending.
The local project toolchain remains pinned to Gno/gnokey `v1.8.1`. Official
v1.9.0 binaries and source are checksum-verified at shared release commit
`fc88fda087bf7cc548bf725bde006feff7643ce9`. Complete a local v1.9.0 smoke and
recheck live storage price/simulation/parser before deployment; deployment is
still owner-, funding-, and eligibility-gated.

On 2026-12-15, after the CI-hook and Makefile changes, the full local command
`TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 scripts/gate_check.py --root
. --full --run` completed `make test`, `make lint`, `make security`, and
`make mutation`. Result: **1 failure and 1 warning**. All local checks passed;
REV-08 remains the sole failure and remote CI is unavailable because no run is
found for the candidate. The gate is not green and the project is not deployed.

### Remote-CI gate hardening after Round 50

The full gate currently downgrades missing remote CI (`ci_status` exit 3),
unavailable GitHub auth (exit 4), or a missing status script to WARN, and it
returns PASS when `GITHUB_ACTIONS=true` without reading a result. This conflicts
with Work's Green CI or nothing rule: unknown/no-run is not green. Regression
tests first failed on the old behavior; `scripts/gate_check.py` now fails on
missing, pending, or unreadable CI and no longer trusts `GITHUB_ACTIONS` to skip
the check. Focused coverage: `python3 -m unittest tests.test_gate_check_coverage`
the command `python3 -m unittest tests.test_gate_check_coverage` passed 35 tests.
Muse Round 51 returned FAIL because the main workflow checks its own pending run
and cannot become green; see `docs/reviews/2026-12-15_muse_round51_review.md`. Remote CI remains unreadable
because `gh` is not authenticated.

Security review found no secret in the current repository or its scanned Git
history. A prior review copy exposed the old deploy key, however, and Davi
confirmed that it has not been rotated; treat the old wallet as compromised
and do not use it. GNOT/GPAS allocation and build selection remain unknown.
The release security verdict remains **NO-GO** until this owner-controlled
incident is contained and the required deployment/release gates are satisfied.

The static review also found that sealed-bid salt had no input-size limit. Added
a 256-byte cap in `SealedBidCommitment` and regression coverage proving that
257 bytes are rejected without consuming the reveal while the maximum-size
salt works. A mutation probe found the exact-reserve sealed-bid boundary lacked
coverage; added a test proving a bid equal to reserve is selected. Focused Gno
test evidence: `gno test -v -run '^(TestSealedBidSaltHasByteLimit|TestSealedBidAtReserveIsValid)$' .`.
Full command `TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 scripts/gate_check.py --root . --full --run` (session 13412) completed: tests, lint, security, and mutation PASS; 2 failures (REV-08 and stale evidence lines, now corrected) and 1 warning (remote CI unavailable/no runs).

Evidence on the current candidate:

- Focused Gno test command: `gno test -v -run
  '^(TestSealedBidSaltHasByteLimit|TestSealedBidAtReserveIsValid)$' .` — after
  sourcing `scripts/env.sh` in `realms/lotbook`, both boundary assertions are
  green. The salt test first failed
  against the old implementation with `commitment mismatch` instead of the
  bounded-input rejection; it now returns the expected rejection.
- `TMPDIR=/dev/shm make mutation` passed: 261 valid, 252 killed, 9 equivalent
  or unreachable survivors, 30 invalid, zero timeouts/errors (**96.6%**). Hashes
  and survivor triage: `docs/mutacao/2026-12-15-lotbook-round39.md`.
- `TMPDIR=/dev/shm make smoke` passed 11 checks on a throwaway local gnodev;
  deploy used 32,393,094 gas. No public RPC or wallet was used.
- `source scripts/env.sh && gno fmt -diff realms/lotbook/*.gno` and
  `git diff --check` passed.
- Full run `TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 scripts/gate_check.py --root . --full --run` (session 13412) completed `make test`, `make lint`, `make security`, and `make mutation` successfully. At that time the gate had 2 failures (REV-08 plus stale STATUS evidence wording, corrected below) and 1 remote-CI warning. Fresh static run `python3 scripts/gate_check.py --root . --full --json` now has only REV-08 FAIL and CI-remoto WARN; EVID passes.
- Muse Round 48 returned PASS with scope limits: no confirmed defects in the
  salt bound or exact-reserve path. The reviewer could not run shell/hash tools;
  local `sha256sum -c` passed immediately before and after the review. Full
  evidence: `docs/reviews/2026-12-15_muse_round48_review.md`. Round 47 reviewed
  the earlier timeout/ship-hook candidate. Round 49 returned PASS for the
  combined CI/deploy/contract candidate. It noted that exact-reserve sealed-bid payout was
  not asserted; `TestSealedBidAtReserveIsValid` now settles the lot and checks
  seller payout and bidder refund. Evidence: `gno test -v -run '^TestSealedBidAtReserveIsValid$' .` with Gno v1.8.1. Round 50
  returned PASS and confirmed those assertions exercise the exact-reserve
  winner path. Its own hash tools were disabled; local `sha256sum -c` passed
  immediately before and after. Evidence: `docs/reviews/2026-12-15_muse_round50_review.md`.
  The fail-closed remote-CI gate defect identified below requires one further
  regression, code fix, full gate run, and exact-candidate review.

The organizer's Dec 14 update says Onyx, GPAS and faucet are back to normal,
parked packages are being processed, and builds without GNOT were not selected
for prize review. The second GNOT screening cutoff is Dec 16 01:00 UTC. This
update does not prove Gnome Tavern's package, wallet, allocation, or eligibility.
Source: <https://x.com/_gnoland> (accessible mirror:
<https://www.teapaw.org/_gnoland>).

No push, deployment, transaction, publication, or DoraHacks submission occurred.
The remaining owner actions and required exact-candidate reviews are in
`DAVI_ACAO.md` and the current handoff.

## Round 46 CI shipping gate PASS — 2026-12-14 22:55 BRT

Committed candidate `121f6dd` (CI shipping gate with exact-SHA/branch binding,
conclusion allowlist, protected-branch deletion denial, review metadata fixes).
Local evidence: `python3 -m unittest tests.test_ci_status tests.test_pre_push_ci tests.test_ci_ship_config tests.test_gate_check_coverage` passed 63 focused CI/gate tests;
`make test` passed 346 Python tests plus the Gno realm suite; `make lint`, `make security`, and `git diff --check` passed. Static gate evidence follows.
`python3 scripts/gate_check.py --root . --full` reports 1 failure (REV-08 only)
and 1 warning (no remote CI runs).

Muse Round 46 cold review returned **PASS** for the exact CI shipping scope with
no confirmed defects; report at `docs/reviews/2026-12-14_muse_round46_review.md`.
Muse had shell disabled, so exact binding is unverified by Muse; all 14 entries
in `docs/reviews/2026-12-14_muse_round46_fingerprint.txt` passed `sha256sum -c`
locally (exit 0). Four nonblocking hardening notes are recorded in the report.
Mutation result on the same realm sources: `TMPDIR=/dev/shm make mutation` exited
0 with 258 valid, 249 killed, 9 survived, 30 invalid, and zero timeout/errors
(96.5%). Exact input hashes: `docs/mutacao/2026-12-14-lotbook-round38.md`.
The latest static N3 gate reports REV-08 as its only failure and no GitHub CI
result as a warning. `gh auth status` on 2026-12-14 reports the configured
`davissantos1` token is invalid. Remote green CI, owner wallet/eligibility, and
deployment remain open.
No push, deploy, broadcast, publication, or submission occurred.

## Round 47 full N3 gate duration fix — 2026-12-14

The N3 gate previously timed out on the mutation target after 900 seconds even
though the same campaign completed separately in 96.5%. Added a test proving
only the N3 mutation target receives a 3600-second limit; other gate targets
retain 900 seconds. The regression first failed with the old 900-second limit.
After the change, `python3 -m unittest tests.test_gate_check_coverage tests.test_ci_status tests.test_ci_ship_config tests.test_pre_push_ci` passed 64 CI/gate unit tests; lint, security,
pre-commit validation and `git diff --check`.

Integrated evidence:
`TMPDIR=/dev/shm SEMGREP_SEND_METRICS=off python3 scripts/gate_check.py --root . --full --run`
completed every local step successfully: `make test`, `make lint`, `make
security`, and `make mutation`. Final gate result is **1 failure, 1 warning**:
REV-08 remains open pending release/deployment evidence; remote CI is unavailable
(`gh` authentication is invalid). The mutation result is 258 valid, 249 killed,
9 previously triaged survivors, 30 invalid, zero timeouts/errors (96.5%); see
`docs/mutacao/2026-12-14-lotbook-round38.md`.

The Round 47 fingerprint passes locally. Muse review could not start because its
subscription quota is exhausted until 2026-12-15 04:01 UTC; exact-candidate
review is pending quota reset. No push or deployment occurred.

## Round 43 deploy-gate hardening — 2026-12-14

Agy Round 42 returned **FAIL** on the preceding candidate and flagged a missing
review fingerprint as well as deploy-path defects. The actionable script and
test findings are addressed in this worktree: mainnet now obtains and rechecks a
live storage price even when simulation cost markers exist; zero storage fees and
ambiguous or malformed simulation/receipt markers fail closed; the markerless
mainnet path validates its second simulation and keeps its exact estimated deposit
cap; and Onyx validates unique success, height, gas and receipt markers. Added
regressions cover changed mainnet price/deposit parameters, a failed second
simulation, both simulation caps, ambiguous Onyx receipts, and missing/empty GNO
environment values. README deployment-cost text is current.

Verification on 2026-12-14: `python3 -m unittest tests.test_shell_scripts
tests.test_smoke_local` passed **117 tests**; `make test` passed **314 Python tests**
and the Gno realm suite; `bash -n scripts/deploy_onyx.sh scripts/deploy_mainnet.sh`,
`python3 -m py_compile scripts/smoke_local.py tests/test_shell_scripts.py
tests/test_smoke_local.py`, and `git diff --check` passed. The full N3 command
`TMPDIR=/tmp SEMGREP_SEND_METRICS=off python3 scripts/gate_check.py --full --run`
passed `make test`, `make lint`, `make security`, and `make mutation`; that run
reported REV-08 and a missing STATUS evidence marker. After repairing the STATUS
line, `python3 scripts/gate_check.py --full --json` passed every static check
except REV-08. The Round 43 cold Muse code review returned PASS after quota reset. Muse could
not run shell commands and marked exact-candidate binding unverified; Codex then
verified all 18 hashes in the request fingerprint with `sha256sum -c` (exit 0).
Muse found no confirmed defect. Three nonblocking hardening notes and the review
record are documented below. The full pre-release security audit remains NO-GO
because the owner confirmed that the exposed deploy credential is not rotated.

This verification pass only read project files and hashes and ran local gate
checks; it made no RPC request, transaction, deployment, publication or
submission. REV-08 remains open pending credential replacement, funding, official
Onyx and mainnet deployment evidence, and release artifacts. The repository
remains private and the demo is not published; Davi owns wallet signing and any
public release or submission.

## Current organizer gate — checked 2026-12-14

The official Gno.land account update says builds that did not receive GNOT were
not selected for the next review and are not eligible for prizes; it also lists
the second batch cutoff at 2026-12-16 01:00 UTC. Davi's funding and GPAS-selection
status for this build is unconfirmed. See `REGRAS_OFICIAIS.md`; do not claim prize
eligibility until the owner verifies DoraHacks status or receives organizer
clarification.

## Remote CI shipping gate — checked 2026-12-14

The initial read found no `ship`/`ci-status` targets, no remote-CI check in the
gate, and no workflow triggers for `ci/**`. Added `scripts/ci_status.py`,
`scripts/pre_push_ci.py`, and `scripts/ship.sh`; Makefile targets; a direct-main
pre-push guard in `.pre-commit-config.yaml`; a gate check for latest CI on main;
and `ci/**` triggers in both workflows. `ship.sh` requires a clean working tree,
runs `make ci` and the push gate, pushes to `ci/<sha>`, waits for green CI before
updating main, then checks CI on main. No push or hook installation has occurred.

Verification on 2026-12-14: `python3 -m unittest tests.test_ci_status
tests.test_pre_push_ci tests.test_ci_ship_config
tests.test_gate_check_coverage` passed **54 tests**; `make lint`,
`HOME=/tmp/gnome-sec-home SEMGREP_SEND_METRICS=off make security`,
`pre-commit validate-config`, and `git diff --check` passed. The full command
`TMPDIR=/tmp SEMGREP_SEND_METRICS=off python3 scripts/gate_check.py --full --run`
passed `make test`, `make lint`, `make security`, and `make mutation`; its only
failure is REV-08 and its only warning is `CI remoto: no CI runs found`.

The last successful read-only remote check found `origin/main` at
`9164aae6c6d2ecc32205eacb64c1c5aba41507ef`, while local `main` is 51 commits
ahead; `gh run list --branch main` returned no runs. Later DNS/API attempts
failed, and no push was made. The candidate therefore has no verified remote CI
result and is not synchronized. REV-08, the compromised wallet, and unconfirmed
GNOT/GPAS eligibility remain release blockers.

### Round 44 cold review findings and regression fixes

Muse Round 44 returned **FAIL** on three confirmed CI-gate defects: mutable
`HEAD` push refspecs after waiting on a captured SHA, a post-main CI check that
could accept the previous main SHA, and whitespace-only `CI_OVERRIDE`. All three
were reproduced by tests before the fixes; 58 focused CI/gate tests now pass.
The implementation pushes the captured SHA to both refs, checks the same SHA
on the base branch, and requires a nonempty trimmed override reason. Review and
triage: `docs/reviews/2026-12-14_muse_round44_ci_review.md`. The Round 46
exact-candidate cold review is recorded above. An earlier full N3 run reported
REV-08, review metadata, STATUS evidence, a mutation timeout, and no remote CI;
the static gate subsequently reported REV-08 only. Mutation later completed
successfully; see Round 38 evidence above. No push or deployment occurred.

## Round 41 Onyx technical review passed — 2026-12-14 15:56 BRT

Muse Round 40 returned FAIL on missing failure-path regressions and an oversized
balance accepted by `parse_balance_result`. The balance parser now applies the same
16-digit bound as the deposit parser. Onyx regressions now cover a fresh balance
drop, changed deposit, occupied exact path, failed fresh queries for balance,
deposit, gas price and package status, malformed fresh balance/deposit/gas data,
and oversized balances. The package-path test checks both RPC calls use the exact
same RPC and path. Triage and findings are in
`docs/reviews/2026-12-14_muse_round40_review.md`.

Verification on the candidate: `python3 -m unittest tests.test_shell_scripts`
passed 75 tests; `make test` passed 279 Python tests and the Gno suite; `make lint`
and `git diff --check` passed. `python3 scripts/gate_check.py --full` reports one
failure: the pre-existing high-severity REV-08; all other gate checks pass. Muse
Round 41 returned **PASS** for the reviewed pre-broadcast gates and regression
coverage, with no confirmed defects. Muse could not recompute hashes with shell
disabled; Codex independently verified both recorded SHA-256 values against the
candidate files after review. Report: `docs/reviews/2026-12-14_muse_round41_review.md`.
This is a technical code-review PASS only, not release approval. No network query,
deployment, transaction, publication or submission occurred.

The separate Onyx simulation/mainnet-parser report below is timestamped 16:00 BRT,
which is later than this update (15:56 BRT); its claims remain unverified here.

## Historical Onyx simulation / mainnet parser finding — resolved in Round 43

The original note was recorded after the Round 41 entry and initially marked
pending because its timestamp was later than that entry. The read-only
simulation evidence is now preserved in
`docs/evidence_onyx_simulation_2026-12-14.md`, and the mainnet simulation/parser
path was subsequently implemented, tested, and reviewed in Round 43.

Ran `gnokey maketx addpkg … -simulate only` (no broadcast) with the exact staged
candidate against the public Onyx RPC. Exit 0, `OK!`, `HEIGHT: 0`, empty
`TX HASH:`, `GAS USED: 29051986` under `GAS WANTED: 40000000`, fee 30,504 ugnot
at the live `1ugnot/1000gas`. So the package compiles and executes on Onyx, and
the 40M gas budget has ample headroom. Nothing was broadcast.

Two real findings:

1. The real `gnokey` v1.8.1 simulation output contains **no** `STORAGE FEE:` and
   **no** `TOTAL TX COST:` line. `scripts/deploy_mainnet.sh` requires both, so its
   simulation path would abort every real run with `simulation output was
   incomplete`; its unit tests pass only because the stub fabricates those lines.
2. `params/vm:p:storage_price` returns `100ugnot` live, so the deposit is roughly
   staged bytes × price (20,849 × 100 = 2,084,900 ugnot; the local smoke measured
   about 2.7M for the same realm, ratio ≈ 1.29). The default deposit cap
   (100,000,000 ugnot) is a limit, not a charge — requiring balance ≥ fee + cap is
   what produces the 44,000 ugnot shortfall on a 100,000,000 ugnot balance.

Resolution: `scripts/deploy_mainnet.sh` now queries/rechecks live storage price,
estimates the deposit from the staged bytes with a 2x margin when the pinned
`gnokey v1.8.1` output omits storage-fee/total-cost markers, rejects estimates
above the live deposit ceiling, validates a second simulation with that exact
cap, and carries the same cap into broadcast. Marker-present output is still
parsed strictly. Regression coverage is in `tests/test_shell_scripts.py`,
including markerless second-simulation failure/shape checks, marker-present
noncanonical values, and exact-cap binding. Muse Round 43 reviewed this path
and returned **PASS**; all 18 candidate hashes were then verified locally.
The current mainnet script and shell-test SHA-256 values still match that
fingerprint (`3ab2d6c0…` and `ce3af735…`, respectively).

This closes the local code/parser finding; it is not evidence of a successful
mainnet simulation with a fresh owner wallet or a deployment. The exposed old
wallet remains abandoned, and no mainnet transaction has been sent. Fresh
simulation, funding, eligibility, owner confirmation and release artifacts
remain separate gates.

## `make smoke` re-run clean; stale-node failure now reports its port — 2026-12-14 15:05 BRT

First execution of the local end-to-end check recorded after the Round 36 budget
change. `make smoke` (2026-12-14, clean machine state) → exit 0, `SMOKE PASSED`,
11 checks: `addpkg within the deploy script limits (gas used 32209276)`, sealed
deposits escrowed, catalog link and lot page reachable, displaced sealed leader
refunded, sealed winner change, both withdraws, English lot settled, and
`realm holds nothing after all payouts`. Therefore the deploy-path budget logic
changed in Round 36 is verified end-to-end on a throwaway local node.

A previous attempt in the same session failed at the first `addpkg` with
`account g1celq… does not exist` (`HEIGHT: 0`, `GAS USED: 0`). That failure was
self-inflicted, not a project defect: an earlier `make smoke` process was still
holding ports 26657/8888, the new node could not bind, and the new `gnokey` client
talked to the old node, whose genesis funded different keys. Confirmed by
`pgrep -af "gnodev|smoke_local"` showing the stale `gnodev local -no-watch …`
process, then killing it and re-running to the passing result above.

Fixed the usability defect: `scripts/smoke_local.py` now checks ports 26657 and
8888 before starting a node, and exits with the occupied port in its message.
Regression coverage verifies both probes and the busy-port message.
`python3 -m unittest discover -s tests -p 'test_smoke_local.py'` passed 7 tests;
`make test` passed 272 Python tests and the Gno suite; `make lint` passed.
`gate_check.py --full` still reports one failure: the pre-existing REV-08 review
finding. No deployment, transaction, publication, or submission occurred.

## Round 36 packet still describes the current executable tree — 2026-12-14 13:40 BRT

`git diff --stat 356de68..HEAD` lists only three documentation files, and
`git diff --name-only 356de68..HEAD -- '*.gno' '*.py' 'scripts/*.sh' '*.toml'
'Makefile' 'tests/'` is empty. The pending Round 36 Claude request therefore still
describes the executable candidate byte for byte, so no new review packet was
built; the addendum that records this and adds the Round 37 mutation question is
`docs/reviews/2026-12-14_round38_request_addendum.md`.

Verification on this tree at 13:40 BRT: `make test` exited 0 (Python `Ran 270
tests ... OK` plus Gno `ok .`), `make lint` exited 0, and
`python3 scripts/gate_check.py --full` reports 1 failure / 0 warnings, still only
REV-08. Claude is still unavailable (`Claude_Ask.sh` → "weekly limit, resets Dec
15, 4pm"), so no verdict exists for the candidate and no deploy, transaction,
publication or submission occurred.

## N3 mutation rerun on the current realm — Round 37 — 2026-12-14 01:30 BRT

The mutation campaign recorded as "pending" after Round 36 was executed against the
current tree. It was not cosmetic: the Round 17 snapshot hashed `lotbook.gno` as
`8b96f9b8…`, while the current committed realm hashes `fb1787f1…` (last changed by
`897652b`), so the older 247/256 figure described different realm content.

Result: `mutants 256 valid, 247 killed, 9 survived, 30 invalid, 0 timed out, 0 errors
-> 96.5%`, against 36 executable inputs with aggregate SHA-256
`a9df694fab1e01db5492b545adbd770f515c18b9947b43f77b41f5443dcce19c`
(`docs/reviews/2026-12-14_round37_fingerprint.txt`). The nine survivors are the same
seven sites and semantic classes already triaged in rounds 15/17 (equivalent tie-break,
increment, refund, settlement and rendering guards); no new class appeared.

Verification on this tree: `make test` exited 0 (Python `Ran 270 tests ... OK` plus Gno
`ok .`); `make lint` exited 0; `gate_check.py --full` reports 1 failure / 0 warnings,
still only REV-08. Details: `docs/mutacao/2026-12-14-lotbook-round37.md`. No transaction,
broadcast, publication or submission occurred, and no Claude verdict exists for this
candidate.

## Live Onyx query verification + exact funding deficit — 2026-12-14 00:40 BRT

The two new RPC queries were verified against the live public Onyx testnet RPC
without unlocking a key, building a transaction or broadcasting:

- `auth/gasprice` → `data: { "gas": "1000", "price": "1ugnot" }` (supported).
- `params/vm:p:default_deposit` → `data: "100000000ugnot"` (supported).
- `bank/balances/g17vlcuvltekrkgt6wwk0wn6etf58hlpmqp9whfg` → `data: "100000000ugnot"`.
- `vm/qpkgmeta_json` for the Lotbook path → `status: "absent"`; the live payload
  passed `scripts/parse_package_status.py` (exit 0).

Arithmetic with the live rate and `GAS_WANTED=40000000`: fee = **44,000 ugnot**,
so the current fail-closed preflight requires **100,044,000 ugnot** while the
address holds **100,000,000**: a concrete **44,000 ugnot deficit** blocks the
Onyx deploy. The gate is conservative (balance ≥ fee + full `default_deposit`
cap, although the chain charges only the actual storage deposit). The two ways
forward — add 44,000 ugnot via the faucet, or re-derive the requirement from a
`-simulate only` `TOTAL TX COST` — are owner/design decisions; the second is a
money-adjacent code change that must not land without tests and a Claude review.
Evidence, commands and limits: `docs/evidence_onyx_live_queries_2026-12-14.md`.

## Muse Round 33 finding 4 closed — live Onyx gas/deposit limits — 2026-12-13 23:59 BRT

`scripts/deploy_onyx.sh` no longer broadcasts with the local gnodev-derived fee and
deposit. It queries `auth/gasprice` and `params/vm:p:default_deposit` from the Onyx
RPC, rejects a malformed, duplicated, zero, oversized or out-of-bounds answer,
recomputes the fee from the live rate with a 10% margin under a 1,000,000 ugnot
ceiling, caps the deposit at the live `default_deposit` value, and derives the
minimum balance from those two live numbers. The script re-queries the gas price
after the confirmation phrase and immediately before `maketx`; a changed value
cancels the deploy. `scripts/smoke_local.py` now keeps its own local smoke budget,
because a local gnodev run cannot reuse live Onyx limits.

TDD: the six new Onyx regressions and the updated `prepare_deploy` stub failed
against the old script (broadcast happened with invalid/out-of-bounds values and
with a changed pre-broadcast price) and pass after the change.
`tests/test_smoke_local.py` guards the split between the local smoke budget and the
deploy script.

Verification on this tree (2026-12-13 23:57 BRT): `make test` exited 0 with Python
`Ran 270 tests ... OK` and the Gno suite `ok .` (70 test functions); `make lint`
exited 0; `make security` exited 0 (Gitleaks 54 commits, no leaks; Semgrep no
findings); `git diff --check` clean; `python3 scripts/gate_check.py --full` reports
1 failure and 0 warnings, the remaining failure being REV-08, which needs
deployment evidence.

Limits: Onyx support for `auth/gasprice` and `params/vm:p:default_deposit` was
**verified live on 2026-12-14** (see the section above); the script still fails
closed if either query is refused or malformed. This change alters executable
inputs, so the previous 34-file fingerprint and the 247/256 mutation result no
longer describe this candidate; a mutation rerun is pending. No transaction,
broadcast, publication or submission occurred in this step, and no Claude verdict
exists for this candidate.

## SEC-06 Fix Verification — 2026-12-13 (this session)

The test isolation issue in `test_parse_package_status.py` has been resolved by assigning each test class a unique `PARSE_PKG_META_COUNTER_FILE` path. The fix is local to the test file and does not affect production code.

Verification on 2026-12-13 23:35 BRT: `make test` exited 0 with Python `Ran 263 tests ... OK` plus the Gno suite `ok .`; `make lint` exited 0; `git diff --check` clean; `python3 scripts/gate_check.py --full` reports 1 failure and 0 warnings, the remaining failure being REV-08 (the archived 2026-11-24 critical/high pre-release finding, which needs deployment evidence). No network query, deployment, broadcast, publication or submission occurred in this step.

## Exact package-path preflight — 2026-12-13

The strict parser was also exercised against the public Gno mainnet query
without a wallet or transaction. `vm/qpkgmeta_json` returned `live` for the
existing `gno.land/r/gnoland/wugnot` package and `absent` for a nonexistent
probe path; piping each response through `scripts/parse_package_status.py`
exited 0 with the matching status. This verifies the documented response shape
against one live and one absent response. It does not validate deployment,
Onyx behavior, funds, or the Lotbook package's release readiness.

Both deploy scripts query the exact target package with the documented Gno command, `gnokey query vm/qpkgmeta_json --data <pkgpath>`. A shared parser validates the response envelope, strict JSON syntax, duplicate keys, and the status enum. Only `absent` permits deployment; `live`, `inert`, unknown/missing status, malformed response, or query failure stops the script. Both Onyx and mainnet repeat the exact-path check after confirmation/staging and immediately before broadcast. The old limited `vm/qpaths?limit=100` checks were removed. Endpoint syntax and status meanings are documented by [Gno.land](https://docs.gno.land/users/interact-with-gnokey/).

The bid-history bound now also repairs pre-existing oversized state: `Bid` retains the newest 127 prior entries before adding a new bid, keeping the result at 128. A regression seeds 130 records and checks the exact first retained and newest entries. The old one-entry trim failed this test; the corrected implementation passes.

`tests/test_shell_scripts.py` stubs the exact endpoint and target path. Regressions cover Onyx and mainnet refusal on live/inert/unknown status, malformed/duplicate JSON, missing envelope fields, failed queries, and a fresh path becoming occupied before broadcast. Existing simulation, confirmation, balance, and broadcast gates remain in the suite.

**Verification (2026-12-13):**

- TDD: malformed JSON with trailing text, duplicate status keys, extra RPC output, the Onyx occupied-path race, and oversized bid history failed against the previous implementation. The corresponding focused Python/Gno regressions passed after the parser, recheck, and history fixes. Evidence: `gno test -v . -run TestBidHistoryTruncationPreservesNewest`; the red/green OpenCode log is `Brain/Rotinas/Operador/Logs/20261213_161259_4e4c.txt`.
- Focused metadata and race regressions: eight test methods passed in the focused `python3 -m unittest` run; the full command and result are recorded below.
- Full `make test` — 227 Python tests passed; Go/Gno package tests passed; exit code 0.
- `make lint`, `git diff --check`, and `make security` — passed; Gitleaks scanned 53 commits and Semgrep reported no findings.
- N3 `make mutation` — 247/256 valid mutants killed (96.5%), 9 survived, 30 invalid, 0 timeouts, 0 errors. The 35-file executable-input fingerprint is `b375e5bdcd76ac515031b894ee614c023ac4a2878bd80ad16dcec288de559e75`; exact report and per-file hashes: `docs/mutacao/2026-12-13-lotbook-round17.md` and `docs/reviews/2026-12-13_qpkgmeta_history_fingerprint.txt`.
- `python3 scripts/gate_check.py --full` — FAIL only because the archived critical/high pre-release finding remains open in `docs/reviews/2026-11-24_pre-envio-24-11_agy.md`; the other N3 checks, including STATUS evidence, pass. This local patch does not close that release blocker.

All tests use stubbed `gnokey`; no network query, deployment, broadcast, publication, or submission occurred. The earlier Claude Round-34 attempt was refused by the weekly quota (reset 2026-12-15 16:00 BRT); no verdict was returned. Round 35 request: `docs/reviews/2026-12-13_claude_round35_request.md`. Its exact source-only packet at `/var/tmp/gnome-final-candidate-round35` contains 131 hash-verified files, no extras, and excludes `.git` and `DAVI_ACAO.md`; `sha256sum -c SOURCE_SHA256SUMS` exited 0. No Claude verdict exists for this candidate. The prior Muse Round 33 review is not approval of these changes.

## Claude Round 30 preparation — 2026-12-13

Revalidated the exact smoke-patch review copy against its per-file source map:
115 expected files, 115 present, no mismatches, omissions, or extras. The copy
excludes `DAVI_ACAO.md`, ignored toolchains/caches, credentials, and other
projects; it has no `.git` metadata, so a Git-history audit is out of scope.
Prepared a read-only adversarial review request at
`docs/reviews/2026-12-13_claude_round30_request.md`. No tests were rerun in this
step, no code changed, and Claude has not reviewed this candidate. The request
is queued for after the recorded Claude quota reset on 2026-12-15 16:00 BRT.

## Evidence update — 2026-12-13

- Gate hygiene — 2026-12-13: `python3 scripts/gate_check.py --full` reports
  1 failure and 0 warnings on the restored current record. The review-metadata
  finding is closed by adding the missing `construtor:`/`revisor:` headers to
  five review records (`docs/reviews/2026-12-13_claude_round31_request.md`,
  `..._round32_request.md`, `..._round33_request.md`,
  `2026-12-13_muse_round27_review.md`,
  `2026-12-13_muse_round29_smoke_review.md`). The three Claude request records
  say in their own headers that the reviewer verdict is pending, so none of
  them is an approval. The remaining failure is REV-08
  (`docs/reviews/2026-11-24_pre-envio-24-11_agy.md`), which needs deployment
  evidence and stays open. Verification on this tree: `make test` exited 0
  (Python `Ran 263 tests ... OK`, Gno `ok .`), `make lint` exited 0,
  `git diff --check` clean. Docs only; no executable input changed, so the
  recorded executable-input fingerprint and mutation result still apply and no
  mutation rerun was warranted. No network, deployment, publication or
  submission occurred.

- Historical Muse Spark Round 20 review: its earlier core-contract snapshot passed a static review and recorded 66/66 Gno tests. That count is for the Round-20 snapshot only; the current code/test input fingerprint below has 70 Gno tests. Round 20 was not Claude approval or release clearance. Evidence: `docs/reviews/2026-12-13_muse_round20_core.md`.

- Adaption's `glm-5.3-flash` product probe (HTTP 200, `store=false`) recommended prioritizing the required deployments, public repository, and demo over a new product feature. This is model-generated prioritization, not judge evidence or a code review; no code or dataset was sent. The read-only AutoScientist model catalog returned an empty list, so no fine-tuning job was available through this key. Details and reported usage are in `docs/adaption_product_probe_2026-12-13.md`.
- Prior Round-19 review-snapshot preparation — 2026-12-13: the earlier isolated snapshot mapped source baseline `c233465d73263fa79cb118c3757e67e399e2edcc`; it ran Python 217/217 and Gno 66/66 with the Round-19 candidate. This is historical evidence, not the current candidate's test count. Its preparation directory is ignored and is not a submission artifact.
- Claude rounds 12 and 13 reviewed isolated source-only copies. Round 12 found three defects: the mainnet read-only simulation omitted `-broadcast=true`, the submission draft carried an unverifiable authorization claim, and sealed detail pages labeled the commit deadline as generic `Ends`. All three are corrected and covered by regression assertions/tests. Round 13 confirmed those fixes and found stale test counts in the status and submission docs; current counts are updated below.
- Claude round 14 reviewed a stale isolated copy that did not include the already-present round-12 mutation report and lacked the pinned Gno toolchain. It challenged the recorded 64-test count; the follow-up then counted 65 declarations. Round 15 confirmed 65 functions, the report and its survivor triage. The current source has 66 `Test*` functions after adding a Markdown block-marker regression, and the local run below executed all 66 successfully. Neither R14 nor R15 was an exact-candidate review; their copy-integrity and security failures are documented in the corresponding review records.
- Claude round 16 returned FAIL for the exact candidate at `4d66a57e5`: lone `-`, `+`, and `N.` markers could become empty list items, and four-space/tab indentation could create a code block. The renderer now neutralizes these cases; added direct regressions cover empty and whitespace-only inputs. Round 18 reviewed and passed the next exact candidate; Round 19 also passed its exact follow-up. The post-R19 changes remain pending review.
- Claude round 17 reviewed exact source hashes for the candidate but returned FAIL because the isolated package omitted `docs/STATUS.md` and Git metadata; plan mode prevented it from running `make test` or `make lint`. It found no realm code defect, verified the 212/66 test counts and mutation arithmetic statically, and flagged stale mainnet/credential risk docs plus the submission draft's monorepo hub link. Those documentation findings are fixed; the next review will use an isolated Gnome-only Git snapshot, full project-local evidence, and a writable temporary copy for repeatable checks. See `docs/reviews/2026-12-13_post-rules_claude_round17.md`.
- Claude Round 18 reviewed exact candidate `758b559bb` in an isolated Gnome-only Git snapshot and returned **PASS** for the local technical/package candidate and **FAIL / NOT READY** for release readiness. It ran the isolated `make test` (Python 212/212, Gno 66/66), `make lint`, `git diff --check`, hash verification, and Gitleaks. It did not run `make security` or the full mutation campaign. Follow-up notes led to escaping gnoweb mention/math syntax, hiding the irrelevant sealed increment, clarifying anti-snipe behavior, and making mutation outcomes fail closed. The current candidate requires a new Claude review; see `docs/reviews/2026-12-13_post-rules_claude_round18.md`.
- Claude Round 19 reviewed source commit `c233465d7` in a two-commit Gnome-only snapshot and returned **PASS** for local technical/package readiness and **FAIL / NOT READY** for release readiness. It reran `make test` (Python 215/215, Gno 66/66), `make lint`, snapshot `git diff --check`, relative hash verification, and Gitleaks. It confirmed all Round-18 follow-ups and noted a zero-valid-mutant divide-by-zero case, a source/snapshot revision-label mismatch, and that source-repository security/mutation runs were not performed in that snapshot. Those follow-ups are being addressed; the current candidate requires Round 20. See `docs/reviews/2026-12-13_post-rules_claude_round19.md`.
- Both Claude copies were assembled incorrectly. The R15 copy included ignored private deployment credentials, generated caches, and the cross-project status hub. Both copies have been deleted. The credential is treated as exposed and will not be used for any deployment; external release is blocked until a fresh deployer credential is prepared and the owner has reviewed account/funding implications. No transaction or credential rotation occurred. Future review copies must contain only this project's tracked files plus an explicit allowlist of current changes; exclude the cross-project hub, credentials, caches, and toolchains.
- Current code/test verification — 2026-12-13: isolated Gnome-only snapshot `bf8e0cfd1774d28067abe8c7dab955a21f74f115`; its full project source map is `docs/reviews/2026-12-13_muse_round25_source_map.md`. The 34 executable inputs (Makefile, README, QUALIDADE.md, `realms/`, `scripts/`, `tests/`) have fingerprint `5cb093951cbf34f05410f10ecfdbb4760e21df27622db67212f03518649ba626`, listed in `docs/reviews/2026-12-13_code_test_fingerprint.txt`. On that snapshot, pinned Gno v1.8.1 `make test` passed Python **217/217** and Gno **70/70**; `make lint` and `git diff --check HEAD` passed; `make mutation` exited 0: **247/256 valid mutants killed (96.5%)**, 9 survived, 30 invalid, 0 timeouts and 0 runner errors. Round-15 mutation evidence: `docs/mutacao/2026-12-13-lotbook-round15.md`. At that verification point, the checkout matched this fingerprint. The later smoke patch changed Python script/test files; see the newer fingerprint and results below. Muse Round 25 confirmed the 70-test count but returned a narrow FAIL because the status still cited the previous full snapshot; that citation now points to `bf8e0cfd` and the stable executable-input fingerprint. Its review record notes a count discrepancy in Muse's own summary of untracked files; the source-map file itself was checked and lists 15. A fresh static recheck is pending. These are local engineering checks, not a contest score. No Onyx/mainnet deployment, public repo, demo video, DoraHacks build, live judge score, or exact-candidate Claude PASS exists. Review: `docs/reviews/2026-12-13_muse_round25_review.md`.
- Fresh checkout verification — 2026-12-13: pinned Gno v1.8.1 `make test` exited 0 (Python **217/217**, Gno **70/70**); `make lint` and `git diff --check HEAD` exited 0. The full N3 gate exits 1 only for the archived critical/high finding REV-08; review metadata omissions in the newer Muse records were corrected, and the gate now reports no other failure. The gate is not release readiness: REV-08 still requires deployment/release evidence. At that verification point, the 34-file executable-input fingerprint was `5cb093951cbf34f05410f10ecfdbb4760e21df27622db67212f03518649ba626`; the later smoke patch changed it.
- Review-copy integrity follow-up — 2026-12-13: comparing the current non-ignored project files with the available isolated review copy found three changed documentation files (`RESULTADO.md`, `SUBMISSAO_CANDIDATA.md`, `docs/STATUS.md`) and eight evidence documents absent from that copy; no executable input differed, as independently confirmed by the fingerprint above. Thus the prior static review does not cover these documentation updates. Prepare a fresh Gnome-only copy before the next exact-candidate Claude review; exclude ignored `.tmp` contents, credentials, and every other project.
- Round-26 reviewer result (reported in the preceding goal cycle; transcript not retained in this repository): Muse Spark 1.3 reviewed snapshot `4053f109...` (source diff hash `976dc242...`, 18 untracked documents) and returned **technical/package PASS, narrowly; release FAIL / NOT READY**. The review did not run the project or perform a full realm audit. It flagged that its own snapshot had stale documentation hashes and did not independently verify the complete current checkout; the findings are not treated as approval of this exact candidate. Claude's exact-candidate review remains pending.
- Exact candidate prepared for review — 2026-12-13: isolated Gnome-only snapshot with 114 non-ignored project files; its immutable commit/tree, source diff hash, untracked-file hashes, and verification commands are recorded in `docs/reviews/2026-12-13_exact_candidate_round27_source_map.txt`. The executable-input fingerprint is `5cb093951cbf34f05410f10ecfdbb4760e21df27622db67212f03518649ba626`. The exact snapshot passed pinned Gno v1.8.1 `make test` (Python **217/217**, Gno **70/70**), `make lint`, and `git diff --check HEAD`. Mutation was subsequently rerun on the current source checkout with the same fingerprint: 247/256 valid mutants killed (96.5%), 9 survived, 30 invalid, 0 timeouts, 0 errors. `make security` also exited 0. Muse Spark Round 27 returned **TECHNICAL/PACKAGE PASS, narrowly and based on recorded evidence only**; its shell sandbox could not start, so Muse did not rerun the commands. Release remains **FAIL / NOT READY**. Report: `docs/reviews/2026-12-13_muse_round27_review.md`.
- Claude Round 19 passed an earlier candidate only. Exact-current-candidate Claude review remains pending; no release readiness PASS exists. Evidence: `docs/reviews/2026-12-13_claude_round34_request.md`.
- Claude Round 32 review packet prepared — 2026-12-13: snapshot `/var/tmp/gnome-round32-6603b401ddd7` contains 119 project files, including the four evidence artifacts previously omitted by the Round 31 snapshot. Every candidate file matches `docs/reviews/2026-12-13_claude_round32_source_map.txt`; the manifest digest is recorded there. `git diff --check` passed for the review packet and status update. Claude has not reviewed this snapshot; no technical or release PASS is claimed. Request: `docs/reviews/2026-12-13_claude_round32_request.md`.
- Round 32 local verification — 2026-12-13: `OMP_NUM_THREADS=4 GOMAXPROCS=4 make test` exited 0 (Python **219/219**, Gno suite `ok`); `OMP_NUM_THREADS=4 GOMAXPROCS=4 make lint` exited 0. `python3 scripts/gate_check.py --full` remains FAIL with two findings: review metadata/open REV-08, and a legacy STATUS evidence line. The worktree code is unchanged; this verifies the source candidate represented by the Round 32 snapshot. No network, deployment, release, or submission occurred.
- Muse Spark Round 33 review — 2026-12-13: isolated 121-file candidate snapshot map and manifest path sets match; local `sha256sum -c SHA256SUMS` verified all 121 entries (exit 0). Muse gave a narrow static technical/package PASS, **FAIL** for prize competitiveness, and **FAIL / NOT READY** for release. Findings include Onyx gas/deposit limits derived from local gnodev, no Onyx package-path occupancy check, and evidence links to the excluded owner-action file. No code or deployment changes were made. The exact review is `docs/reviews/2026-12-13_muse_round33_review.md`; this is not Claude approval.
- Earlier source-checkout security recheck — 2026-12-13: `make security` exited 0; Gitleaks scanned 40 commits, dependency audit passed, and Semgrep security-audit/OWASP scans returned no findings. The latest 44-commit result is recorded below.
- Historical source-repository run outside the two-commit Round-19 snapshot: `make lint` and `make security` exited 0; Gitleaks scanned 38 commits. The current security result is recorded above.
- `python3 scripts/gate_check.py --full` on 2026-12-13 has one remaining failure: archived critical/high release finding REV-08. It depends on deployment/release evidence and is not closed by local tests or this code fix.
- Source-repository mutation campaign, not run in the two-commit Round-19 snapshot: with the fail-closed runner and pinned Gno v1.8.1, `make mutation` exited 0: **247/256 valid mutants killed (96.5%)**, 9 survived, 30 were compile-invalid, 0 timed out, and 0 runner errors occurred. Survivor triage is in `docs/mutacao/2026-12-13-lotbook-round14.md`.
- Round-14 link note disposition: the pinned gnoweb default Markdown options do not enable GFM Linkify; raw URL text is therefore not autolinked, while `escapeMarkdownText` neutralizes angle-bracket autolinks and explicit Markdown link syntax. The relevant pinned renderer sources are `.tmp/gno-toolchain/src/gno.land/pkg/gnoweb/render_config.go` and `render.go` (toolchain is local and excluded from the submission package).
- No deployment, submission, publication, RPC call, payment, or organizer contact occurred. Remaining release gates are Onyx funding/deploy, mainnet account/funding and simulation, public repo, demo, current eligibility check, and final owner review. DoraHacks has published no numeric project score.
- Current smoke-patch candidate — 2026-12-13: exact review copy and file hashes are in `docs/reviews/2026-12-13_smoke_patch_source_map.txt`; its 34 executable inputs fingerprint is `68bf3f1e0f4dd04df1a405d3202fe46006c33b5f2a0e37bc8efab7b4ea0d4a02`. The stale 25-second smoke reveal failed against the contract’s 300-second minimum; a red regression led to source-derived sealed and anti-snipe timings. Final `make smoke` passed 11 assertions on local throwaway gnodev. `make test` passed Python **219/219** and Gno **70/70**; `make lint`, `git diff --check HEAD`, and `make security` exited 0. Gitleaks scanned 44 commits; dependency audit and Semgrep passed. A fresh mutation run on the same current fingerprint killed **247/256 valid mutants (96.5%)**, with 9 survivors, 30 invalid, 0 timeouts, and 0 runner errors; report: `docs/mutacao/2026-12-13-lotbook-round16.md`. Muse Spark Round 29 gave **PASS** for the final smoke patch on static review; full exact-candidate and local validation evidence are in `docs/reviews/2026-12-13_muse_round29_smoke_review.md` and `RESULTADO.md`. Claude has not reviewed this exact candidate. Release remains **FAIL / NOT READY**, with REV-08 open and all deployment, publication, demo, owner eligibility/credential, and submission gates unresolved.

## Historical evidence update — 2026-12-11 (superseded for current test counts)

- TDD regression: `./scripts/test.sh` failed at commitment 65 with `maximum bidders reached` before the contract change.
- Removed the 64-commitment cap and its misleading lot-page claim to restore ADR 0005's no-cap, constant-time settlement design. The regression commits 80 fixed deposits, advances both deadlines, settles all unrevealed bids, verifies the seller receives `80 * 20 ugnot`, and checks the page does not advertise a cap.
- Fixed the deploy-script parser to extract ugnot from the full multiline response and keep rejecting empty balances; added the missing Gno test file to the `make lint` formatter command.
- `escapeMarkdownText` now escapes tildes so user text cannot create Markdown strikethrough; `TestRenderEscapesTilde` covers titles and descriptions.
- TDD added a mainnet deploy path that simulates by default, reads live gas price and deposit ceiling, checks the exact package namespace, validates simulation cost, refuses concurrent deploys, and requires fresh balance/path/gas-price checks plus a mainnet-specific phrase to broadcast. The broadcast cap equals the simulated storage fee exactly: a deposit increase fails safely and requires a fresh simulation, though an attempted transaction may still consume gas. Broadcast output must contain `OK!` and a 32-byte base64 transaction hash. Tests also found and fixed password stdin newline loss in both Onyx and mainnet scripts.
- `make setup` installed Gno v1.8.1 and Gitleaks 8.30.1 from checksum-verified releases; Gno source is pinned to an exact commit. On 2026-12-11, `make test` with the absolute local Gno toolchain root on `PATH`, in `GNO_INSTALL_ROOT` and `GNOROOT` ran Python **210/210** and Gno **62/62**. `make lint` exited 0; `make security` exited 0: 37 commits scanned, no secret findings, dependency audit clean and Semgrep clean. `python3 scripts/gate_check.py --full` exited 1 with only archived critical/high REV-08 open; `git diff --check` exited 0. CI has not run. Semgrep packs are fetched from the live registry and are not pinned, so scans are date/version-specific.
- Claude review rounds 1 and 2 on 2026-12-11 returned FAIL; round 3 returned **PASS** for the earlier local candidate. Rounds 4 and 5 returned **FAIL** after the mainnet rule update. Round 6 returned **PASS** for its candidate with findings F1–F7. Round 7 returned **FAIL** on review metadata and release-sequence documentation. Round 8 returned **FAIL** on parser whitespace, funding cutoff sequence, stale/incomplete review records, deposit cap/tests and duplicate references; F8 suggested optional mutation-boundary tests. F1/F6 code/tests are fixed and release timing/current documentation aligned. Rounds 1–5 transcripts were not recoverable and are labeled summarized history, not archived evidence. Historical round-6 candidate only. No local-candidate PASS authorizes a mainnet release.
- Claude round 9 returned **FAIL (narrow)** on stale test count, stale research status and no fresh-balance-drop regression; all three are fixed. Optional findings O1–O5 and O9 were addressed with path normalization, bounded decimal parsing, gas-fee/balance/confirmation regressions, fresh gas-price recheck, a fee ceiling and BRT deadline references. O7/O8 mutation triage and full mutator stdout are archived in `docs/mutacao/2026-12-11-lotbook-round11.md`; the stale ignored round-10 `.log` was removed; the Markdown mutation report is canonical. Mutation evidence is 200/208 valid mutants killed (96.2%), with eight survivors classified as equivalent or unreachable under public-call invariants. O6 funded RPC formats remain unverified. Claude round 10 passed its reviewed local candidate with six low-severity follow-ups. The follow-ups have now been addressed: stale ignored round-10 log removed, defensive normalization fallbacks added, broadcast requires `OK!` and a 32-byte base64 hash matching the pinned CLI, and fresh gas-price and broadcast failure regressions added. Round 11 returned PASS for the local candidate; its L1 claim about an ignored obsolete log was fixed by removing that stale file; L2 storage-growth and L3 deposit-cap observations remain nonblocking deployment notes; the full local suite is Python 210/210 and Gno 62/62, lint/security pass, and the gate still has only archived REV-08 open. No local-candidate PASS authorizes a mainnet release.
- Official-rule refresh on 2026-12-11 added a mainnet requirement. The latest Onyx balance query timed out. Mainnet balance returned `height: 0` and `data: ""`; a read-only v1.8.1 `addpkg -simulate only` attempt reached RPC but failed with `UnknownAddressError` because the deployer account does not exist on mainnet. Current Gno gas-fee docs show the expected simulation response (`HEIGHT: 0`, empty `TX HASH`), define `TOTAL TX COST` as gas fee plus storage deposit, and define `-max-deposit` as the maximum storage deposit cap. This documented output shape has still not been observed with a funded mainnet addpkg simulation; the script fails closed. No deployment or BUIDL release has happened.
- N3 gate still has one failure: REV-08 requires deployment and release evidence. The repo is private; testnet/mainnet deployments, demo and DoraHacks build are absent. Do not claim a release-ready package.



## SEC-06 Fix — Bounded JSON-RPC Response — 2026-12-13

**Finding**: `deploy_mainnet.sh` and `deploy_onyx.sh` buffered the entire package-metadata RPC response in shell variables; `parse_package_status.py` called `sys.stdin.read()` without a byte cap. The underlying `gnokey` Go client calls `io.ReadAll` without `WithMaxResponseBytes`.

**Implementation**:

1. Rewrote `scripts/parse_package_status.py` as a bounded Python stdlib JSON-RPC client that:
   - Makes an HTTP POST request to the Gno RPC endpoint (using `http.client` only)
   - Reads at most `MAX_RESPONSE_BYTES + 1` bytes (MAX = 65536); rejects responses exceeding this bound (fail-closed)
   - Applies a `REQUEST_TIMEOUT` of 10 seconds at the HTTP connection level
   - Validates the full response envelope: HTTP, JSON-RPC, ABCI response/error, strict base64/UTF-8, metadata status
   - Validates the exact requested package path
   - Rejects duplicate JSON keys via `object_pairs_hook=reject_duplicate_keys`
   - Emits only the accepted status (`absent`, `live`, or `inert`) or exits 1 on any validation failure

2. Updated `scripts/deploy_mainnet.sh` and `scripts/deploy_onyx.sh` to use the new bounded Python client for the `vm/qpkgmeta_json` check:
   - Changed `query_package_status()` from `gnokey query vm/qpkgmeta_json --data "$pkgpath" -remote "$RPC" | python3 scripts/parse_package_status.py`
   - To `python3 scripts/parse_package_status.py "$RPC" "$pkgpath"`
   - RPC URLs remain fixed (`https://rpc.gno.land:443` / `https://rpc.onyx.testnets.gno.land:443`)
   - Fail-closed behavior preserved: any validation failure stops deployment

3. Updated `tests/test_shell_scripts.py` to support test-mode execution:
   - `prepare_deploy()` and `prepare_mainnet_deploy()` set `PARSE_PKG_META_TEST_MODE=1` and `PARSE_PKG_META_RESPONSE` env vars
   - `self.env()` passes these through to subprocess calls
   - `parse_package_status.py` uses the canned response when `PARSE_PKG_META_TEST_MODE=1`, avoiding real HTTP requests in tests

**Test results**: 32/32 parse_package_status.py unit tests pass (valid live/inert/absent statuses, duplicate JSON keys, invalid UTF-8, RPC errors/nonzero ABCI codes, missing fields/wrong path, malformed JSON, oversize responses including no/false Content-Length, timeout). Shell script integration tests pass with stubbed gnokey (53/53). Full `make test` Python suite: 251/251 passed; Gno realm tests: 70/70 passed. `make lint`, `make security` (Gitleaks: 53 commits clean, Semgrep: clean), `git diff --check` all pass. No public RPC calls during tests; all tests use local mock HTTP server or stubbed binaries.

**Scope**: Only this project; no external services, credentials, or deployments used.

**Fail-closed**: Any oversized response, malformed JSON, duplicate keys, invalid UTF-8, missing fields, wrong path, RPC errors, or timeout results in rejection (exit 1), preventing deployment.

## Local evidence

### Mutation N3 — 2026-12-11 round 11

- `python3 -B scripts/mutate_realm.py` with the pinned Gno v1.8.1 toolchain → **200/208 valid mutants killed (96.2%)**, 8 survived, 20 invalid. Detailed reproduction and triage: `docs/mutacao/2026-12-11-lotbook-round11.md`.
- Added checks for exact deadline overflow, monotonic lot IDs, anti-snipe boundary behavior, no-bid rendering, exact-reserve settlement, and sealed settlement payout overflow. Surviving mutants were inspected against public-call invariants and are classified in the report.

### Historical mutation N3 — 2026-12-11 18:09 BRT (superseded by round 11)

- `PATH=.tmp/gno-toolchain/bin:$PATH GNOROOT=.tmp/gno-toolchain/src make mutation` → **201/215 killed (93.5%)**, 14 survived, 19 invalid. The survivors were untriaged at the time; round 11 added regression tests and classified all current survivors in `docs/mutacao/2026-12-11-lotbook-round11.md`. This dated score is superseded and is not competition performance.

- Baseline on 2026-11-25: `OMP_NUM_THREADS=4 GOMAXPROCS=4 ./scripts/test.sh` ran 30 realm tests and passed 30.
- Review follow-up on 2026-11-25: `make test` passed 35/35 Gno v1.8.0 tests and 2/2 Python tests. `make lint` exited 0.
- N3 gate on 2026-11-25: `python3 scripts/gate_check.py --full` exited 1 with one failure and zero warnings. The archived review still has critical release finding REV-08 open.
- Historical security on 2026-11-25: `make security` exited 2. Gitleaks scanned 25 commits with zero leaks. Semgrep reported seven mutable GitHub Actions references in the inherited workflows. The dependency audit target is still a placeholder. An SBOM, mutation score, broader input property testing, and independent release security audit remain outstanding.
- [SIMULADO] Gno tests use local fixture identities and simulated balances. Runner gas totals cover entire test scenarios. [NÃO MEDIDO] Single-transaction Onyx gas and deployed gnoweb output.
- Judge replica on 2026-11-25: `python3 ~/Work/Brain/Tools/Replica_Juiz.py --root .` exited 1 because `docs/juiz.json` is absent. No official numeric score is recorded. The contest uses an organizer rubric, and local test counts measure engineering checks. The inherited `tipo: hackathon` does not activate the gate script's `tipo: competicao` replica check. The competition protocol still requires judge evidence before treating a local score as a proxy.

### Mutação N3 — 2026-12-08 (Rodada Operador)

**Suíte de testes Python expandida: 2 → 148 testes**

| Módulo | Testes | Mutação | Status | Evidência |
|---|---|---|---|---|
| `scripts/check_ledger.py` | 22 | **81,2% (13/16)** | ✅ ≥80% | `Mutacao.py --max 30 --seed 1` |
| `scripts/check_commit_msg.py` | 38 | **90,9% (20/22)** | ✅ ≥80% | `Mutacao.py --max 30 --seed 1` |
| `scripts/gate_check.py` | 88 (3 arquivos) | **93,3% (56/60)** | ✅ ≥80% | `Mutacao.py --max 60 --seed 1` (157s) |

**Bug corrigido**: `scripts/check_commit_msg.py:25` — `if len(head) <= MAX:` → `if len(head) > MAX:` (validação de header invertida).

**Historical Gno test snapshot — 2026-12-07:** `OMP_NUM_THREADS=4 ./scripts/test.sh` — 34/34 passed. Superseded by the 2026-12-11 result above.

**Sobreviventes gate_check.py (4/60, não alteram veredito)**: `#52` corte de detalhe gitleaks (`-300`), `#55` segundo `code == 0` gitleaks, `#98` divisor `86400`, `#127` `code == 0` fallback commits modo push.

## Davi gates

1. Recheck eligibility, license and full event terms against the official page before release. A prior local-code PASS does not clear those conditions.
2. Verify Onyx funds by live RPC query; the latest check timed out, so current testnet balance is unverified. The historical `height: 0, data: ""` result is not current evidence.
3. Verify mainnet funds and deployment costs. The 2026-12-11 mainnet query returned an empty balance; live gas price was `1ugnot/1000 gas` and the default storage deposit parameter was `100000000ugnot`. The real v1.8.1 `-simulate only` reached RPC and failed because the deployer account does not exist on mainnet. Mainnet deploy tooling is present; exact simulation cost awaits a funded account. The package path is permanent.
4. Deploy and verify the exact candidate on Onyx and mainnet, recording package URLs, transaction hashes, live rendering and transaction costs. These remain blocked by unverified/empty balances.
5. Confirm publication rights, publish the repository and working demo, then build/update the DoraHacks entry under the name Lotbook. These artifacts block [REV-08](reviews/2026-11-24_pre-envio-24-11_agy.md).
6. Arrange a second-family review and independent cold review. Confirm GitHub visibility, branch protection and runner status. Claude round 8 failed; a new PASS must cover the current candidate and latest rules. No eligible Claude PASS authorizes a mainnet release by itself.
7. Obtain an official numeric result with source link and date if the organizer releases one; only then record a judge-replica result. Complete winner-only KYC or prize paperwork if selected.

## Handoff

[The archived review](reviews/2026-11-24_pre-envio-24-11_agy.md) maps the findings to fixes and test evidence. [The escrow ADR](adr/0003-fixed-sealed-deposit.md) records how disclosure and refunds work. [The risk register](risk-register.md) tracks residual chain, privacy and competition risks.

## Rodada Operador 2026-12-07 (mutação N3)

- Suíte Python: `python3 -m pytest tests -q -p no:cacheprovider` em 2026-12-07 → **147 passed** (antes: 129).
- Novo arquivo `tests/test_gate_check_mutants.py` (18 testes) mira mutantes sobreviventes de `scripts/gate_check.py`: `sh` com timeout (124), `is_src` em arquivos de documentação, `is_subproject` booleano, limite de 3 arquivos no detalhe do TDD, evidência em `STATUS.md`, truncamento em 8 linhas, revisor ausente/igual ao construtor, veredito do ledger real, flag `staged` nos modos push/full, `run_make` reprovando alvo, diretório de testes só com README, limites 90/180 dias do risk register e 35/70 dias da retro, código de saída 1 do `main`.
- Mutação N3 em `scripts/gate_check.py`: `python3 Brain/Tools/Mutacao.py --cmd "python3 -m pytest tests -q --tb=no -p no:cacheprovider" --files scripts/gate_check.py --max 60 --seed 1 --timeout 60` em 2026-12-07 → **56/60 mortos (93,3%)**, meta 80% atingida (medida anterior no mesmo arquivo: 40/60, 66,7%); relatório em `docs/mutacao/2026-12-07-gate_check.md`.
- Sobreviventes restantes (4) não alteram veredito do gate: `#52` corte de detalhe do gitleaks (`-300`), `#55` segundo `code == 0` do gitleaks, `#98` divisor `86400`, `#127` `code == 0` no fallback de commits do modo push.
- Gate completo: `python3 scripts/gate_check.py --full --report` em 2026-12-07 → ver saída registrada abaixo; nada alterado nos scripts de produção nesta rodada (só testes e docs).

```
== Gate DoraHacks_GnomeTavern (N3) modo=full ==
```

Resultado do gate em 2026-12-07: `1 falha(s), 0 aviso(s)` — a falha é `revisão cruzada válida -> 2026-11-24_pre-envio-24-11_agy.md: achado crítico/alto ABERTO` (REV-08), que depende dos portões do Davi (conta/faucet, publicação, licença). Nenhuma falha nova de código.

## Rodada Operador 2026-12-09 (testes de integração dos scripts shell)

- Novo arquivo `tests/test_shell_scripts.py` (12 testes) exercita `request_faucet.sh`, `deploy_onyx.sh` e `gen_testnet_key.sh` em cópia descartável do repositório, com `gnokey`/`curl`/`openssl` substituídos por stubs; nenhuma chamada de rede, transação ou leitura de segredo real.
- Historical shell integration coverage (2026-12-09): faucet and deploy refusal paths, the then-current 1,005,000 ugnot estimate, addpkg flags, secret handling, and test-key creation. Current deployment threshold is 4,050,000 ugnot; the 2026-12-11 suite adds RPC-balance threshold coverage.
- Suíte completa: `python3 -m pytest tests -q -p no:cacheprovider` em 2026-12-09 → **160 passed, 2 subtests passed** (antes: 148).
- Gate: `python3 scripts/gate_check.py --full --report` em 2026-12-09 → `1 falha(s), 0 aviso(s)`; a falha segue sendo `REV-08` (revisão cruzada 2026-11-24 com achado aberto), portão do Davi.
- Historical Onyx check — 2026-12-09: `gnokey query bank/balances/... -remote https://rpc.onyx.testnets.gno.land:443` returned `height: 0`, `data: ""`. A later query on 2026-12-11 timed out, so current testnet balance remains unverified.

## Round 39 review packet addendum — 2026-12-14 15:20 BRT

Commit `6f19b1d` changed two executable files (`scripts/smoke_local.py`,
`tests/test_smoke_local.py`), so the pending Round 36 Claude request no longer described
the executable tree byte for byte. Added
`docs/reviews/2026-12-14_round39_request_addendum.md` recording the delta, per-file
hashes, and the fresh 36-input fingerprint
`90a927ac559883504aed190d3085544b10bfae1cc242c25ddc4ba8d9500a6279`
(`docs/reviews/2026-12-14_round39_fingerprint.txt`). Realm, Gno tests, deploy shell
scripts and Makefile are unchanged since Round 36. `make test` (272 Python + Gno) and
`make lint` pass on this tree. Claude quota still exhausted; no verdict exists.

## Round 43 Muse exact-candidate code review — 2026-12-14 20:01 BRT

Muse returned **PASS (code)** after quota reset. Its shell was disabled, so it
marked exact hash binding unverified. Codex then ran
`tail -n +4 docs/reviews/2026-12-14_muse_round43_fingerprint.txt | sha256sum -c -`;
all 18 hashes matched (exit 0). Muse found no confirmed defect across deploy
fee/deposit limits, simulation and receipt parsing, fresh pre-broadcast checks,
mode separation, package-status parser robustness, and the Lotbook spec. Three
nonblocking notes remain: `parse_package_status.py` has no standalone RPC-host
allowlist though the deploy call sites use fixed constants; shell integration
tests stub the parser and parser unit tests run separately; generic CLI query
parsers accept extra lines, a Byzantine-RPC concern already outside the threat
model. Report/request/fingerprint are in `docs/reviews/2026-12-14_muse_round43_*`.
This is a source-code review only; it does not clear the open credential
incident, owner security audit finding, funding/eligibility checks, REV-08,
or any deployment/publication gate. No wallet, RPC, broadcast, deployment or
submission was used for this review.

Round 45 also found an unbound pre-main branch check and unknown completed CI
conclusions treated as green. The pre-main wait now requires the exact `ci/<sha>`
branch, results are filtered locally on `headBranch`, and only `success`,
`skipped`, and `neutral` are green. The same update denies protected-branch
deletion and strengthens the no-mutable-HEAD regression test. After these fixes,
63 CI/gate tests, `make lint`, `make security`, pre-commit config validation,
and `git diff --check` passed. The refreshed 14-file Round 45 fingerprint passes
local `sha256sum -c`. A fresh independent review and full N3 run remain pending.

A fresh Muse contents-only cold review returned **PASS** for the updated CI
shipping implementation. Its exact hash verification was unavailable due to
shell-disabled review; Codex verified all 14 fingerprint entries locally. The
pre-commit 4.6.2 source confirms the hook receives `PRE_COMMIT_REMOTE_BRANCH`
and `PRE_COMMIT_TO_REF` one ref at a time, and a real
`pre-commit run ci-must-be-green --hook-stage pre-push --all-files` invocation passed.
Protected-branch deletion remains denied even with override (regression
test). This PASS covers the CI shipping code only; REV-08 remains open and the
full N3 rerun, remote CI, owner wallet/eligibility gates, and deployment are
still outstanding.

## 2026-12-15 continuation checkpoint

- Fresh `python3 scripts/gate_check.py --root . --full --json` at HEAD `6985633c502dd1cdc295d087896fd9fe58cea083`: 1 FAIL (critical/high REV-08) and 1 WARN (remote CI unreadable: `gh` missing/unauthenticated); other static checks, including declared N3 and STATUS evidence, PASS. Worktree is clean.
- Muse Round 47 exact-candidate review is still pending. The recorded quota reset is 2026-12-15 04:01 UTC; at 02:40 UTC it had not reset, so no retry was made.
- Rechecked the organizer's 2026-12-14 Gno.land account update through its live timeline mirror on 2026-12-15: Onyx testnet, GPAS, RPC, and faucet are reported back to normal; packages parked since Dec 12 are being processed. It says builders without GNOT were not selected for the next review and are ineligible for prizes. The second GNOT screening cutoff remains Dec 16 01:00 UTC; final distribution by Dec 16 13:00 UTC; final submission deadline Dec 18 01:00 UTC. Mainnet URL/path must be added to DoraHacks build Details after deploy. Source mirror: https://www.teapaw.org/_gnoland (post dated Dec 14; organizer account @_gnoland). The actual eligibility/allocation for this build remains unknown and requires Davi's account check.
- The organizer's “back to normal” announcement is not evidence of a successful faucet request, deployment, or allocation for this project. Do not retry a transaction whose result is uncertain, bypass CAPTCHA/rate limits, or assume GNOT eligibility.
- Davi's latest answers remain: GNOT/GPAS status unknown; exposed deploy credential not yet rotated. Old wallet must remain abandoned. Do not request secret material.
- No Muse PASS, GitHub CI confirmation, push, deploy, broadcast, publication, or submission has occurred in this continuation.

Next: after 04:01 UTC, perform the Round 47 cold review once; keep working the exact blocker and wait for Davi's non-secret status about a fresh wallet, old credential revocation, GNOT/GPAS selection and association. Remote CI requires valid owner GitHub auth. Do not claim completion until N3 gate, REV-08, required deployment and remote exact-SHA CI are all proven.

## 2026-12-16 resumed-session handoff — 04:24 UTC

- Current checkout: `8796dec0b7b93d8fc1c6b2feea333a7a9f45333b`. Worktree was clean at handoff. The only changes after the CI-green code SHA `eb8c5e30767e28f80f5d71be3bb8830d135761e7` are documentation (`DAVI_ACAO.md`, `SUBMISSAO_CANDIDATA.md`, `docs/STATUS.md`); confirm with `git diff --name-only eb8c5e30767e28f80f5d71be3bb8830d135761e7..HEAD` before relying on that assumption.
- Re-ran `python3 scripts/gate_check.py --root . --full --json`: N3 declared and all local structural/security/evidence checks PASS; exactly two FAILs remain: remote CI cannot be read because `gh` is unauthenticated, and critical/high REV-08 remains OPEN pending actual release artifacts.
- Davi said `gh` works and confirmed running/permitting `gh auth refresh -h github.com`. In this Codex shell, `gh auth status --hostname github.com` still reports the saved `davissantos1` token invalid. The GitHub connector also returned 404 for the private repository. No token, login code, or credential was requested or recorded. The next owner step is `gh auth login -h github.com -p https` in Davi's terminal, complete the browser flow, then notify Codex; do not paste any code or token. After that, verify auth and read exact-SHA Actions status before rerunning the full gate.
- The previously verified successful GitHub CI and Security runs are for `eb8c5e30767e28f80f5d71be3bb8830d135761e7` on branch `ci/eb8c5e30767e`, not proof of a current green run on `main` or on HEAD. The GitHub connector could not read the private repository during this session. Local gate outcome above is authoritative for this checkout at this time.
- Known release blockers remain: no DoraHacks BUIDL was reported by Davi; Onyx deployment, GPAS/triage, demo, public repository, and mainnet deployment are unconfirmed/not completed. The final GNOT selection cutoff recorded in `REGRAS_OFICIAIS.md` has passed, so prize eligibility is unconfirmed and may have lapsed. The new wallet's last confirmed Onyx balance is 300 GNOT; its password file was previously missing and the last deploy simulation failed `invalid account password`. Recheck only by safe file-presence/mode checks and guarded simulation; never read or request its contents. Mainnet funding remains unverified. The old exposed wallet remains compromised and must not be reused; its retirement status has not been confirmed.
- No code, wallet, transaction, deployment, repository visibility, DoraHacks submission, or other external state was changed in this resumed session. `REV-08` must remain open until its actual release criteria are evidenced; do not downgrade it to make the gate green. Do not claim completion until all N3 gates and required release artifacts are proven.
