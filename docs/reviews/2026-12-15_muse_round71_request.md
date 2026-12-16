construtor: Codex
revisor: Muse
marco: round71-parser-format-hardening
data: 2026-12-15
veredito: REQUESTED

# Cold adversarial review request — Round 71

Review exactly the candidate files listed in
`docs/reviews/2026-12-15_muse_round71_hashes.txt`. This is a read-only review.
Do not edit files, run commands, access network/RPC/accounts/credentials, sign,
broadcast, deploy, publish, or submit. Do not claim to recompute hashes;
Codex will verify the manifest locally after your response.

## Review focus

1. Check the Round70 findings are fixed: numbered prefixes such as `1.`,
   Unicode list markers, whitespace before field colons, and finding
   identification for H3 through H6. Confirm the parser still fails closed for
   critical/open findings and that details identify the parsed finding ID.
2. Probe additional formatting cases including mixed English/Portuguese
   labels, indentation, duplicate IDs, H7 or malformed headings, code-fenced
   examples, blockquotes, prose examples, and release tags. Distinguish a
   blocking fail-open path from a low nonblocking mismatch.
3. Confirm `--full` remains strict on archived REV-08; only `--ci` can defer
   that unique exact-hash block. No other critical/high open finding may be
   deferred, including with list prefixes or nested headings.
4. Recheck CI exact-SHA binding, pending self-run behavior, skipped/neutral
   conclusions, token stripping and workflow checkout credential persistence.
5. Confirm deployment scripts and mainnet simulation parser are unchanged and
   retain live-balance/storage-price checks, the second simulation and matching
   broadcast deposit cap. Keep technical review separate from release approval.
6. Check that the documented N3 evidence is internally consistent and does not
   claim deployment, DoraHacks submission, eligibility, wallet rotation or
   remote CI that the files do not prove.

Return PASS or FAIL. List each finding with severity, file/line, exploit or
failure path, and a regression test. State all scope limits, especially
eligibility, funding, owner wallet, remote CI, deployment and submission.
