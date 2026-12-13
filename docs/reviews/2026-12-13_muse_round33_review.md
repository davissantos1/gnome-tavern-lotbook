# Muse Spark Round 33 — Gnome Tavern — 2026-12-13

construtor: Forja
revisor: Muse Spark 1.3

## Codex verification supplement

Muse reviewed snapshot /var/tmp/gnome-round33-88bfad8. The complete 121-entry SHA256SUMS verification returned exit 0 locally. Fresh local verification on the same executable candidate returned exit 0: OMP_NUM_THREADS=4 GOMAXPROCS=4 make test (Python 219/219; Gno suite ok) and OMP_NUM_THREADS=4 GOMAXPROCS=4 make lint. These local results are separate from Muse's review; Muse did not run commands. The full gate_check.py --full remains FAIL with two findings recorded in docs/STATUS.md.

The report below is Muse's review output, preserved verbatim.

---

Independent read-only review of `/var/tmp/gnome-round33-88bfad8`. No commands, network, edits, or outside access were used.

## Map and manifest check

The source map lists 121 candidate files and the manifest lists 121 files. The path sets match, and every sampled hash matches between the two files.

The map itself and `SHA256SUMS` are correctly excluded from both lists. The sorted-manifest digest `5d30ab2c…`, byte count `568405`, and all test/mutation counts are recorded-only in this read-only session because shell execution is disabled.

Round 33 is Round 32 plus two evidence files: the Round 32 request and Round 32 source map. Overlapping hashes are unchanged.

## Three verdicts

| Area | Verdict |
|---|---|
| Technical and package correctness, static only | Narrow PASS, no blocking contract defect found |
| Prize competitiveness on included evidence | FAIL, nothing judge-scored or deployed |
| Release and submission readiness | FAIL and NOT READY |

No overall pass. Blocking release items remain.

## Findings

**1. Blocking — release evidence absent.**

No Onyx or mainnet deployment, public repository, demo video, DoraHacks build, owner eligibility or credential evidence, or exact-candidate Claude PASS exists. `SUBMISSAO_CANDIDATA.md:28` and `docs/STATUS.md:43` state this directly. `REV-08` stays open. Minimal remedy: complete the documented Davi gates in order. Test idea: gate script reports zero critical or high open findings after each artifact lands.

**2. Blocking — deployer credential treated as exposed.**

`docs/threat-model.md:17` and `docs/risk-register.md:16` record that a prior review copy included ignored credentials. No rotation occurred. Minimal remedy: abandon the credential and create a fresh deployer key. Test idea: Gitleaks plus a negative test proving the old address is never used.

**3. Blocking — live costs and behavior unmeasured.**

Onyx gas and deposit, single-transaction Onyx gas, and deployed gnoweb output are explicitly unmeasured in `docs/STATUS.md:42`, `RESULTADO.md:15`, and `docs/threat-model.md:15`. The 219 Python, 70 Gno, 11 smoke assertions, and 247/256 mutation kills are recorded-only here and were not rerun. Minimal remedy: rerun the pinned suite and measure one funded Onyx transaction. Test idea: assert observed Onyx gas and deposit against the script limits.

**4. High — Onyx limits are local-derived.**

[deploy_onyx.sh](/var/tmp/gnome-round33-88bfad8/scripts/deploy_onyx.sh:17) bases `GAS_WANTED`, `MAX_DEPOSIT_UGNOT`, and the 4,050,000 threshold on local gnodev 1.8.0, not Onyx. The script checks balance but never re-queries live Onyx gas price or deposit. [README.md](/var/tmp/gnome-round33-88bfad8/README.md:124) correctly scopes that threshold to Onyx and warns against mainnet reuse. Minimal remedy: add a live Onyx gas-price and deposit-parameter query with a ceiling, as the mainnet script does. Test idea: stub RPC responses with higher and lower values and prove the script aborts.

**5. Medium — package-path occupancy check is fragile and Onyx has none.**

[deploy_mainnet.sh](/var/tmp/gnome-round33-88bfad8/scripts/deploy_mainnet.sh:98) and [:249](/var/tmp/gnome-round33-88bfad8/scripts/deploy_mainnet.sh:249) query `vm/qpaths?limit=100`. More than 100 paths can hide occupancy. [deploy_mainnet.sh](/var/tmp/gnome-round33-88bfad8/scripts/deploy_mainnet.sh:91) also parses occupancy through `sed` and exact-line matching. `deploy_onyx.sh` has no occupancy check. Minimal remedy: query the exact package path or paginate, and add the same guard to Onyx or document why redeploy there is safe. Test idea: fixtures with 101 paths, quoted output, and an already-occupied path.

**6. Medium — isolated-snapshot links point outside the snapshot.**

[README.md](/var/tmp/gnome-round33-88bfad8/README.md:120) and [:132](/var/tmp/gnome-round33-88bfad8/README.md:132) link `DAVI_ACAO.md`, and [risk-register.md](/var/tmp/gnome-round33-88bfad8/docs/risk-register.md:16) links `../DAVI_ACAO.md`. That file is intentionally excluded from the review snapshot. Minimal remedy: keep the link for the full repo but add a snapshot-scope note or a checked-in placeholder pointer. Test idea: a link checker that passes both in the full repo and in the Gnome-only snapshot file set.

**7. Low — external rule and endpoint claims need rechecking.**

[REGRAS_OFICIAIS.md](/var/tmp/gnome-round33-88bfad8/REGRAS_OFICIAIS.md:3) records a browser check on 2026-12-13 and warns dates and awards can change. No web access was used here. Minimal remedy: recheck the official page immediately before release. Test idea: record the recheck date and cited URL in the release packet.

**8. Low — history-window trim only removes one entry.**

[lotbook.gno](/var/tmp/gnome-round33-88bfad8/realms/lotbook/lotbook.gno:374) drops one oldest record when full. Normal bidding keeps length at 128, but an already-oversize history would shrink by only one per bid. Minimal remedy: loop or slice down to the window. Test idea: seed 130 records, bid once, and assert length 128.

## Prior concerns

Onyx gas and deposit: documentation now scopes the local estimate to Onyx and requires live simulation for mainnet, but no live Onyx measurement exists. The concern is mitigated in prose and remains open as evidence.

Path occupancy: mainnet rechecks balance, gas price, and path immediately before broadcast. The `limit=100` and Onyx gap above remain.

Prior Muse evidence-binding finding: resolved in the included map. The corrected Round-15 hash `bb20edbf…` appears in the Round 33 map, and the smoke-patch fingerprint `68bf3f1e…` matches both the map and the smoke input manifest. The previously omitted Round-16 report and smoke-patch evidence are now listed.

## Inspected versus recorded

Independently inspected: `lotbook.gno`, both deploy scripts, `smoke_local.py`, `gate_check.py`, `spec.md`, `REGRAS_OFICIAIS.md`, `README.md`, `Makefile`, `QUALIDADE.md`, `threat-model.md`, `risk-register.md`, boundary and limit tests, mutation survivor triage, and the map-to-manifest comparison.

Recorded-only: all test pass counts, smoke-assertion results, Gitleaks/Semgrep runs, mutation kills, manifest digests, balances, faucet state, and any official score. DoraHacks has published no numeric project score in the included sources, so none is claimed.
