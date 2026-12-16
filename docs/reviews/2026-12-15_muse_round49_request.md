construtor: Codex
revisor: Muse
marco: round49-combined-n3-release-candidate
data: 2026-12-15
---
# Cold adversarial review request — Round 49 combined N3 candidate

Review the exact executable candidate listed in
`docs/reviews/2026-12-15_muse_round49_fingerprint.txt`. Do not edit files or
tests. Do not access credentials, wallet files, GitHub, network services, or
external APIs. Review source and tests only. If shell or hash tooling is
unavailable, say exact binding is unverified.

The candidate combines the N3 mutation-timeout bound, pre-push exact-SHA and
`ci/<sha-prefix>` branch validation, local CI mutation timeout, Onyx/mainnet
deployment simulation and receipt checks, package-status parsing, and the
sealed-bid 256-byte salt bound / exact-reserve behavior. The full local N3 run
completed tests, lint, security, and mutation successfully; the overall gate
still fails only on open REV-08 and warns that remote CI has no runs. Do not
infer a release PASS from those local checks.

Review adversarially for:

1. Any path that can push `main` without green CI for the exact source SHA on
   the intended `ci/<sha-prefix>` branch, including status-code handling,
   branch/ref handling, deletion, overrides, and `make ship` sequencing.
2. Any way mutation timeouts or errors are converted to success, or the larger
   N3 timeout accidentally weakens other gate limits.
3. Unsafe parsing, integer arithmetic, stale-state checks, or confirmation/
   broadcast paths in Onyx or mainnet deployment; simulation values and
   receipts must fail closed.
4. Any bypass of the sealed-salt size bound or reveal-state mutation before
   validation; verify byte-count semantics and exact-reserve settlement.
5. Whether the regression tests exercise the failure paths claimed and whether
   any existing check was weakened or bypassed.

Return PASS or FAIL, exact file:line evidence and reproducible failure paths for
confirmed defects, and nonblocking notes separately. Do not claim remote CI,
eligibility/funding, credential rotation, deployment, or submission.
