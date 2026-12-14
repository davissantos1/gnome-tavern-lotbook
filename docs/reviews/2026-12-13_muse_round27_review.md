---
construtor: Codex
revisor: Muse Spark 1.3
marco: exact-candidate-round27
data: 2026-12-13
---
# Muse Spark Round 27 — exact-candidate re-review — 2026-12-13

Reviewer: Muse Spark 1.3; constructor: Codex. Scope: an isolated read-only copy of the Gnome Tavern candidate, assembled from the current checkout with ignored toolchains, credentials, and the private owner-action document excluded; the review covered official rules, submission artifacts, status claims, Soroban contract, regression tests, test tooling, and prior validation evidence. No network or RPC access, deployment, publication, or edit occurred.

## Verdict

- **Technical/package: PASS, narrowly.** Muse’s shell sandbox failed on startup with a disk-quota error, so this verdict relies on fresh local results and Muse’s static inspection of the corrected source maps, tests, reports, and candidate package. No contract blocker surfaced.
- **Release: FAIL; external release remains blocked.** Deployment, publication, demo, owner eligibility and credential evidence, and submission remain pending. REV-08 stays open until the required release evidence and owner-controlled gates are complete.

## Evidence binding

Round 25 had identified a stale SHA-256 for the Round-15 mutation report. The stale value was corrected in `docs/reviews/2026-12-13_muse_round25_source_map.md` and its current hash was recorded in the Round-27 map. The current mutation-report hash is `bb20edbf6fdd45539812f4fd015ba0330f0f49a59901e59a6df9a18efeb4d11a`.

The 34 executable inputs still match fingerprint `5cb093951cbf34f05410f10ecfdbb4760e21df27622db67212f03518649ba626`. The current isolated copy and `.tmp/review-exact-round27` share 113 file paths. Of those, 112 are byte-identical. The sole differing common file is the corrected Round-25 source-map metadata. The current copy omits `DAVI_ACAO.md` and includes the companion Round-27 map; neither is part of the competition submission. No code or test input changed in the evidence correction.

## Local verification by Codex

On the current Gnome checkout, 2026-12-13:

- `make test` — exit 0; Python 217/217 and Gno 70/70.
- `make lint` — exit 0.
- `git diff --check HEAD` — exit 0.
- `make security` — exit 0; Gitleaks, dependency audit, and Semgrep passed.
- `python3 -B scripts/mutate_realm.py --minimum 80` — exit 0; 247/256 valid mutants killed (96.5%), 9 survived, 30 invalid, 0 timeouts, 0 runner errors. The survivor triage is in `docs/mutacao/2026-12-13-lotbook-round15.md`.

These are local engineering checks. The reviewer recorded them without executing commands. DoraHacks has yet to publish a numeric score for this candidate, and deployed-chain evidence remains unavailable.

## Remaining release gates

REV-08 still requires verified Onyx and mainnet deployments, a public repository, working demo, and DoraHacks build. The prior deployer credential is treated as exposed; the owner must prepare a new credential and review account and funding implications. Personal eligibility and identity/KYC facts must come from the owner. No transaction, publication, submission, payment, or organizer contact occurred.
