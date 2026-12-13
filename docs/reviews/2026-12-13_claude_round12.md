# Claude cold review — Round 12 — 2026-12-13

construtor: Codex (implementation and triage)
revisor: Claude

Scope: exact local code/document delta in an isolated, source-only copy. Claude reviewed `lotbook.gno`, both deployment scripts, README, official-rule record, submission draft, relevant tests, and installed `gnokey` flag help. It ran no project tests or deployment commands.

## Verdict

**FAIL** — three confirmed findings.

## Findings and disposition

1. **Mainnet simulation lacked `-broadcast=true`.** `scripts/deploy_mainnet.sh` used `-simulate only` without the flag required to invoke the simulation path. The test stub accepted the incomplete command. Fixed by adding `-broadcast=true` to the read-only simulation and asserting both flags in `test_mainnet_deploy_defaults_to_simulation_only`. The actual broadcast remains behind the explicit `--broadcast` path and confirmation.
2. **Submission draft asserted unverifiable standing authorization.** Removed the statement from `SUBMISSAO_CANDIDATA.md`; other release notes now describe owner gates without asserting authorization.
3. **Sealed detail mislabeled commit end as generic `Ends`.** Sealed lots now show only explicit commit/reveal deadlines; English lots retain `Ends`. Added `TestSealedDetailShowsOnlyExplicitCommitAndRevealDeadlines`.

Claude also confirmed the 300-second reveal minimum, deadline overflow guards, anti-snipe behavior, catalog deadlines, sealed settlement accounting and privacy wording. No live deploy was attempted.

## Follow-up

The fixes were included in Round 13, which confirmed them and found the stale test-count records documented in `2026-12-13_claude_round13.md`.
