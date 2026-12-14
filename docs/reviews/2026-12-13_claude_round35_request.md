construtor: Codex
revisor: Claude

# Exact-candidate adversarial review — Gnome Tavern — Round 35

Review the isolated source-only candidate at `/var/tmp/gnome-final-candidate-round35`. Do not inspect its parent repository, any other project, ignored files, credentials, or `DAVI_ACAO.md`. Do not use the network, contact anyone, deploy, broadcast, publish, or submit. Do not edit files or run commands.

Start by verifying that every source file listed in `SOURCE_SHA256SUMS` matches and that the candidate file list has no omissions or unlisted files. The packet has no `.git` directory and excludes `DAVI_ACAO.md`; do not claim a history or owner-action audit.

Adversarially review the exact package-path checks in `scripts/deploy_onyx.sh` and `scripts/deploy_mainnet.sh`, the strict `vm/qpkgmeta_json` response parser, the final Onyx/mainnet rechecks, and the associated stubbed integration tests. Check the documented query syntax and target path, JSON/envelope validation, unknown/error states, time-of-check races, and simulation/broadcast safety. Also review `Bid` history truncation in `realms/lotbook/lotbook.gno` and the 130-entry regression test for exact retention of the newest records. Read the project rules, official-rule notes, specification, risk register, status, and mutation report.

Try to find a concrete false acceptance, false refusal, invariant violation, test gap, rules mismatch, or unsupported readiness claim. Cite exact file and line, impact, and a regression test for each finding. Distinguish static inspection from recorded test evidence; do not claim commands were run. Return separate explicit verdicts for (1) exact-candidate technical correctness: PASS or FAIL; (2) prize competitiveness: PASS or NO PASS; and (3) release readiness: PASS or NOT READY. No local test or mutation result is official judge evidence or a prize guarantee. If a scope cannot be checked from the packet, identify it and withhold the affected PASS.
