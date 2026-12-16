construtor: Codex
revisor: Muse
marco: round71-parser-format-hardening
data: 2026-12-15
veredito: PASS

# Muse Round 71 cold review — 2026-12-15

Muse returned **PASS — technical review only, no release approval**. Codex
verified all 42 files in `docs/reviews/2026-12-15_muse_round71_hashes.txt` with
`sha256sum -c` after the review; all entries matched.

## Confirmed

- Round70 parser fixes for numbered prefixes, Unicode bullets, whitespace
  around field colons, H4 boundaries, preamble scanning and finding-ID
  diagnostics were present and regression-tested.
- Strict `--full` still fails archived REV-08. Only `--ci` defers the unique
  exact-hash archived block; no other critical/high finding is deferred.
- Exact-SHA workflow checks, self-run/pending handling, skipped/neutral
  conclusions, token stripping and `persist-credentials: false` checkouts hold.
- Deploy scripts and package-status parser retain live state checks, bounded
  second simulation, and matching broadcast deposit cap.
- H7/malformed headings, fenced examples, prose examples and repeated release
  tags remained fail-closed or red.

## Findings to fix

1. **Low — combined list markers are missed.** `- 1. Severity: Critical` can
   bypass label recognition. Add a regression requiring failure in `--full`
   and `--ci`.
2. **Low — blockquoted labels are missed.** `> Status: OPEN` and quoted
   severity labels can bypass recognition. Add a regression requiring failure
   in both modes.

## Reviewed by design, not a defect

Muse noted `Gate: release` requires the canonical column-zero spelling. A
prefixed or indented variant remains red because the allowlist also pins the
complete archived finding block by its exact SHA-256. That is fail-closed and
preserves exact-content deferral. Existing test
`test_release_finding_is_deferred_only_in_ci_mode` proves the canonical block
defers only in CI while strict full mode fails; no parser relaxation was made.

## Scope limits

Muse did not recompute hashes, run commands, or access network/RPC/accounts.
Remote CI, wallet rotation, funding beyond the later read-only balance query,
eligibility, deployment, broadcast, publication and DoraHacks submission were
not established by this review. The status files claim none of those as done.

## Review execution

`muse exec --yolo --disable-shell --disable-write --disable-web-tools
--trust-workspace --workspace . --prompt-file
docs/reviews/2026-12-15_muse_round71_request.md` exited 0. The 42-file manifest
was locally checked after Muse's response.
