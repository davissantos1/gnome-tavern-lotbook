construtor: Codex
revisor: Muse
marco: round68-ci-bootstrap-and-deploy-parser
data: 2026-12-15
veredito: PASS

# Muse Round 68 cold review

Muse's interactive read-only review returned **PASS**: no confirmed blocking
defect in the 24 listed files. It reported five potential findings. This is a
technical review, not release approval. Muse did not recompute hashes or access
network/RPC, Actions evidence, or wallet state. It noted that the agy review was
only partly readable, and could not verify README cost wording against live gas
and deposit values.

## Findings

1. **Potential medium — unrestricted release deferral.**
   `scripts/gate_check.py:222-227` defers any critical/high open review block
   carrying `Gate: release`, without binding that exception to a known release
   finding. A future code defect could be tagged and hidden from CI while strict
   `--full` remains red. Regression: a tagged non-release finding must still
   fail `--ci`, or enforce an explicit finding allowlist.
2. **Potential medium-low — English critical findings ignored.**
   `scripts/gate_check.py:218-221` recognizes only Portuguese severity/status
   labels. An English `Severity: Critical` / `Status: OPEN` block could pass
   silently. Regression: English critical/open findings must fail in `--ci`
   and `--full`.
3. **Potential low — skipped/neutral CI conclusions count as green.**
   `scripts/ci_status.py:19` treats both as success. The current workflow has no
   conditional jobs, limiting the immediate path. Regression: a run whose only
   workflow concludes `skipped` must not exit successfully.
4. **Potential low — security workflow checkout credentials persist.**
   Four checkout steps in `.github/workflows/security.yml` omit
   `persist-credentials: false`, unlike the quality workflow. Regression:
   assert this setting on every checkout in both workflows.
5. **Low evidence gap — token-stripping behavior lacks coverage.**
   `scripts/gate_check.py:50-53,359` strips GitHub tokens from default children
   and passes them only to the CI query, but the reviewed tests do not pin that
   behavior despite `docs/STATUS.md:107-108` saying token-inheritance tests
   exist. Regression: test `sh` and `run_make` child environments.

## Confirmed by Muse

- No self-deadlock: workflow uses `--ci --run`; the SHA-named CI branch and PR
  validate the current run, and a main push checks the exact SHA on the CI
  branch.
- SHA binding, fail-closed remote CI, and the full test/lint/security/mutation
  set in `--ci` appear correctly wired.
- Only explicitly release-classified findings defer; untagged critical/high
  findings remain failures.
- Markerless mainnet simulation fallback uses live storage price, staged bytes,
  a bounded second read-only simulation, and the same deposit cap for broadcast;
  mixed marker output fails closed.
- Release gates remain separate and NO-GO.

## Local follow-up required

Codex must recompute every hash in
`docs/reviews/2026-12-15_muse_round68_hashes.txt`; any fix invalidates this
candidate review and requires a new cold review of the changed candidate.
