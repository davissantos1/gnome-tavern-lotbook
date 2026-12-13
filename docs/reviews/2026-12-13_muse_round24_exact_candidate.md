# Muse Spark Round 24 — exact-candidate static review — 2026-12-13

construtor: Codex (candidate implementation and review-copy assembly)
revisor: Muse Spark 1.3

## Scope and verdict

Read-only review of an isolated, Gnome-only snapshot assembled from project
HEAD `764cafb91181a373906f1b88084c5c17ffa7e80b`, the tracked working-tree diff
(SHA-256 `ce6c8d8cfcee3e090967160a0c6ac797d0a209855f6209a262ac384f91085fcb`),
and all 12 non-ignored untracked project documents. Synthetic snapshot commit:
`a2e1798de2fb4fbe6c1d1f29785a9cada9402bfa`. Ignored `.tmp` contents, local
toolchains, credentials and other projects were excluded. The exact source map
is archived at `docs/reviews/2026-12-13_muse_round24_source_map.md`.

**Technical/package: FAIL, narrowly.** No blocking contract accounting or
authorization defect was found statically. The current package documents still
claimed 66 Gno tests although the current tree contains four additional
Round-21 tests (70 declarations total). A separate Codex verification in this
session passed 217 Python and 70 Gno tests. The three current-count claims were
corrected after this review; a fresh review of the corrected docs is still due.

**Release: FAIL / NOT READY.** No live Onyx or mainnet deployment, public repo,
demo video or DoraHacks build exists. The deployer credential is treated as
exposed and must not be used. The exact-candidate Claude PASS and REV-08 closure
are also outstanding.

## Findings

- **High — stale test counts:** `docs/STATUS.md`, `RESULTADO.md`, and
  `SUBMISSAO_CANDIDATA.md` claimed 66 Gno tests. Static counting found 70
  `Test*` functions: 43 in `lotbook_test.gno`, 15 in
  `lotbook_boundaries_test.gno`, 7 in `lotbook_limits_test.gno`, 4 in
  `lotbook_review_round21_test.gno`, and 1 in `lotbook_property_test.gno`.
  The earlier 66 count is consistent with excluding the four Round-21 tests.
- **High — release evidence absent:** official requirements call for testnet and
  mainnet deployments, public repo, README, working video and short description.
  Current package records those owner/release gates as outstanding.
- **High — deployer credential exposed:** project docs say a review copy
  contained the deployer credential; it was deleted and must never be used for
  transactions. No secret value was inspected. The owner must replace it before
  any funded deployment.
- **High — exact-candidate Claude review pending:** Claude Round 19's PASS
  covered source candidate `c233465d7`, not this current snapshot. Muse review is
  static evidence, not Claude approval.
- **High — REV-08 remains open:** N3 gate requires deployment/release evidence.
- **Medium — no official score:** mutation, lint and local tests are engineering
  evidence only; DoraHacks has published no numeric project score.
- **Low — disclosed design limits:** anti-snipe extension is unbounded and sealed
  lots have no cancel path; docs/tests disclose these behaviors.

## Statics checked

Auction accounting, authorization, sealed-bid deposit/commit/reveal/refund
paths, direct-user checks, English/sealed type separation, overflow guards,
Markdown escaping, pagination, and mainnet simulate-before-broadcast safeguards
read coherently against the project's current rules note. The official rule that
selected builds use the **same testnet key on mainnet** is reflected in the
project's deployment sequence; any replacement key must first be used for the
new testnet build and then reused on mainnet. Do not use the credential marked
exposed.

The mutation report and arithmetic were statically consistent at 247/256 valid
mutants killed (96.5%), 9 survivors, 30 invalid, zero timeouts/errors. The
review itself did not execute tests, mutations, security scans, RPC calls or
deployments. Those local tests and mutation campaign were run separately in the
isolated snapshot; no live chain or contest score is verified.
