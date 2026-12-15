# Lotbook status

Last reviewed: 2026-12-14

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

## Reported Onyx read-only simulation and mainnet parser finding — timestamp 16:00 BRT, pending verification

This section's timestamp is in the future relative to the 15:56 BRT Round 41
update above. Treat its simulation evidence and mainnet parser claim as pending
verification; do not use it as established status yet.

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

Proposed fix, not implemented here because it is money-adjacent: query the live
storage price, estimate the deposit from staged bytes with a documented margin,
gate on `balance ≥ fee + estimate`, broadcast with `-max-deposit estimate`, and
parse the markers `gnokey` really prints. It needs tests and an exact-candidate
adversarial Muse review. Evidence:
`docs/evidence_onyx_simulation_2026-12-14.md`.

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
