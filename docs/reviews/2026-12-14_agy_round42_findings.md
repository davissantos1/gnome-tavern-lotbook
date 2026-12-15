construtor: Codex
revisor: agy
marco: round42-deploy
data: 2026-12-14
---
# Agy Round 42 review findings

The external transcript is `/home/davi/.cache/ai_bridge/agy_20261214_184209.txt`.
The review returned **FAIL**. Its request/fingerprint packet was not present in
the candidate snapshot the reviewer examined, so Round 42 is retained as a
finding source only; it is not a PASS for the current candidate.

## Findings and triage

### [REV-42-01] Review packet did not identify the exact candidate
Severidade: Alta
Status: CORRIGIDO
Onde: `docs/reviews/2026-12-14_round42_fingerprint.txt`
Evidência: the reviewer reported that the packet and fingerprint were absent
from its snapshot. A new fingerprint and cold review request will be generated
only after the source changes are complete.
Correção: preserve this transcript and issue a new request bound to current file
hashes. The fingerprint text previously named a Muse reviewer, while this review
was performed by Agy.
Teste: exact candidate review pending for Round 43.

### [REV-42-02] Mainnet marker-present flow lacked a live storage-price baseline
Severidade: Alta
Status: CORRIGIDO
Onde: `scripts/deploy_mainnet.sh`
Evidência: marker-present simulation could reach the pre-broadcast comparison
without an initialized `live_storage_price`; markerless flow also owned the only
initial query.
Correção: query and validate storage price for either simulation format, then
recheck it immediately before broadcast.
Teste: `tests.test_shell_scripts.ShellScriptTests.test_mainnet_marker_present_storage_price_change_before_broadcast_is_rejected`.

### [REV-42-03] Mainnet marker parser accepted ambiguous or zero-cost data
Severidade: Alta
Status: CORRIGIDO
Onde: `scripts/deploy_mainnet.sh`
Evidência: zero storage fee and duplicate marker lines could be accepted or
misparsed; initial marker checks were not consistently anchored.
Correção: require canonical, unique cost markers and reject a zero storage fee.
Teste: `tests.test_shell_scripts.ShellScriptTests.test_mainnet_marker_present_zero_storage_fee_is_rejected` and `test_mainnet_storage_marker_parser_rejects_noncanonical_values`.

### [REV-42-04] Mainnet simulation and receipt parsing allowed duplicate markers
Severidade: Média
Status: CORRIGIDO
Onde: `scripts/deploy_mainnet.sh`
Evidência: repeated height, hash, gas or success lines were not uniformly
rejected; receipt validation did not require unique anchored `OK!` and hash lines.
Correção: validate exact marker cardinality and reject RPC error output.
Teste: `tests.test_shell_scripts.ShellScriptTests.test_mainnet_deploy_rejects_unanchored_simulation_markers_and_gas_bounds` and `test_mainnet_deploy_rejects_broadcast_without_success_marker`.

### [REV-42-05] Markerless second simulation was not fully bound to its cap
Severidade: Média
Status: CORRIGIDO
Onde: `scripts/deploy_mainnet.sh`
Evidência: second simulation needed to reject failures, duplicate markers, or a
changed response shape before using the estimated deposit as the broadcast cap.
Correção: validate the second receipt and require the expected markerless shape;
the same validated estimated cap is passed to broadcast.
Teste: `tests.test_shell_scripts.ShellScriptTests.test_mainnet_markerless_broadcast_refuses_failed_second_simulation` and `test_mainnet_markerless_broadcast_reuses_validated_estimated_cap`.

### [REV-42-06] Onyx simulation and broadcast receipts accepted ambiguous success
Severidade: Média
Status: CORRIGIDO
Onde: `scripts/deploy_onyx.sh`
Evidência: simulation checks did not enforce one instance of every success,
height, hash and gas marker; broadcast parsing accepted unanchored output.
Correção: require unique anchored markers and reject error lines.
Teste: `tests.test_shell_scripts.ShellScriptTests.test_deploy_onyx_rejects_invalid_simulation_success_markers` and `test_deploy_onyx_rejects_ambiguous_broadcast_receipt`.

### [REV-42-07] Smoke helper environment defaults were inconsistent
Severidade: Baixa
Status: CORRIGIDO
Onde: `scripts/smoke_local.py`
Evidência: a supplied environment without `PATH` raised `KeyError`; an empty
`GNOROOT` remained empty instead of using the configured toolchain.
Correção: provide deterministic defaults and document the helper contract.
Teste: `tests.test_smoke_local.SmokeHelperTests.test_tool_environment_defaults_missing_path_and_empty_gnoroot`.

### [REV-42-08] Deployment documentation and balance status were stale
Severidade: Baixa
Status: CORRIGIDO
Onde: `README.md` and `scripts/deploy_onyx.sh`
Evidência: README described `default_deposit` as the funding threshold, and the
early Onyx balance line showed a gas-only minimum before the estimate check.
Correção: document `default_deposit` as an estimate ceiling and label the first
balance read as preliminary.
Teste: reviewed against the deployment flow; balance arithmetic regressions run
under `tests.test_shell_scripts`.

## Candidate verification after triage

`python3 -m unittest tests.test_shell_scripts tests.test_smoke_local` passed 117
tests on 2026-12-14. The full N3 gate later passed `make test`, `make lint`,
`make security`, and `make mutation`; it still reports REV-08 and the STATUS
evidence defect being repaired in Round 43. This report does not close REV-08.
