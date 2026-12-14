construtor: Codex
revisor: Claude

# Exact-candidate adversarial review — Gnome Tavern — Round 34

Review the isolated, read-only candidate at `/var/tmp/gnome-qpkgmeta-exact-review`. Do not inspect its parent repository, other projects, credentials, ignored files, or `DAVI_ACAO.md`. Do not use the network, contact anyone, deploy, broadcast, publish, or submit.

Begin by checking `SOURCE_SHA256SUMS` against every listed source file and confirming there are no unlisted candidate files. The snapshot intentionally has no `.git` directory and excludes `DAVI_ACAO.md`; do not claim a Git-history audit or owner-action review.

Adversarially review the current exact package-path guards in `scripts/deploy_onyx.sh` and `scripts/deploy_mainnet.sh`, plus `scripts/parse_package_status.py` and their integration tests. Check the documented `gnokey query vm/qpkgmeta_json --data <pkgpath>` syntax, target-path binding, strict response parsing, status handling, query failures, both late rechecks, time-of-check races, simulation/broadcast gates, shell behavior, and test fidelity. Read project rules, official-rule notes, risk register, and current status. Try to find a concrete fail-open or false refusal; cite exact file and line for each finding and give a regression test that demonstrates it. Distinguish static observations from recorded local test evidence. Do not run commands or edit files.

Return separate explicit verdicts for (1) exact-candidate technical correctness: PASS or FAIL; (2) prize competitiveness: PASS or NO PASS; and (3) release readiness: PASS or NOT READY. A local parser/test PASS must not be presented as judge evidence or a prize guarantee. If a review area cannot be verified from this snapshot, identify it and withhold the affected PASS.
