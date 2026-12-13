# Claude review — Round 18

Date: 2026-12-13
construtor: Codex
revisor: Claude
Candidate: commit `758b559bb` in an isolated Gnome-only Git snapshot

## Verdict

- **Local technical/package candidate: PASS.** Claude found no unresolved code, package, rules, metric, or reproducibility blocker within the supplied scope.
- **Release readiness: FAIL / NOT READY.** The review confirmed external release blockers: no Onyx deployment, no mainnet deployment or account, private repository, no demo or entry update, exposed deployer credential, and open N3 finding REV-08.

The PASS applies to that exact local candidate only. It does not approve a release or establish contest scoring.

## Checks in the isolated copy

- `make test`: exit 0; Python 212/212 and Gno 66/66 with pinned Gno v1.8.1.
- `make lint`: exit 0.
- `git diff --check HEAD^ HEAD`: exit 0.
- SHA-256 manifest: all 103 entries verified against the 104 tracked files (manifest excludes itself).
- Gitleaks: two synthetic project-only commits scanned; no leaks found.
- Mutation report arithmetic and the listed surviving operators were checked statically; the full mutation campaign was not rerun.
- `make security`, smoke tests, and mutation campaign were not run in this review.

## Follow-up observations

1. Escape `@` and `$` in user-rendered Markdown to neutralize gnoweb mention and math extensions.
2. Clarify that a late English bid resets the deadline to 120 seconds after that bid, rather than always adding 120 seconds.
3. Do not display an English-auction increment on sealed-bid detail pages.
4. State mutation-tool limits, and do not count timeouts or unclassified runner errors as killed mutants.
5. Refresh current review references while retaining clearly labeled historical counts.
6. Use relative paths in any reusable checksum manifest.
7. Keep documented risks for unbounded storage/gas growth, Sybil behavior, and sealed-bid salt entropy.

The first five items led to a new candidate. This newer candidate requires another Claude review. The checksum manifest for Round 18 was temporary and is not used as a portable project artifact.
