construtor: Codex
revisor: Muse
marco: round47-n3-gate-timeout
data: 2026-12-14
---
# Cold adversarial review request — Round 47 N3 gate timeout

Review the exact CI/N3 gate candidate listed in
`docs/reviews/2026-12-14_muse_round47_fingerprint.txt`. Do not edit files or
tests. Do not access credentials, wallet files, GitHub, network services, or
external APIs.

Work's N3 full gate uses `make mutation`, which ran longer than the previous
900-second subprocess timeout. A separate current campaign finished with
96.5%, zero timeouts/errors. The candidate changes `run_make` to allow up to
3600 seconds for only the N3 mutation target; other targets retain 900 seconds.
An added test asserts this timeout routing. Review whether this correctly
addresses a real campaign duration without weakening failure handling, hiding
mutation timeouts, or letting other targets hang. Also cold-review the exact-SHA
CI shipping protections and regression tests for any path that can update main
without green CI for that SHA on `ci/<sha>`.

Return PASS or FAIL, confirmed defects with file:line and failure paths, and
nonblocking questions separately. Verify hashes if shell access is available;
otherwise state exact binding is unverified. Do not infer a deployment or remote
CI result from local tests.
