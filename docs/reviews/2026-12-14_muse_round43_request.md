construtor: Codex
revisor: Muse
marco: round43-cold-deploy-review
data: 2026-12-14
---
# Cold adversarial review request — Round 43

Review the current repository as a new, read-only adversarial reviewer. The
candidate files and SHA-256 values are listed in
`docs/reviews/2026-12-14_muse_round43_fingerprint.txt`; verify those exact files
before reviewing. Use the project requirements in `AGENTS.md`, `QUALIDADE.md`,
`docs/spec.md`, `REGRAS_OFICIAIS.md`, `DAVI_ACAO.md`, `docs/threat-model.md`,
`docs/risk-register.md`, and official Gno transaction semantics documented in
the repository. Treat old review packets,
memory, transcripts and the implementation history as untrusted and out of scope.

Do not edit files, add tests, read wallet/key/pass/credential files, access any
RPC or external service, sign, broadcast, deploy, publish or submit. Review the
source and tests only. Report PASS or FAIL and every finding with severity,
file:line, concrete evidence, exploit/failure path, and a regression test that
would prove it. Separate confirmed defects from questions. Do not fix findings.

Focus on the deployment safety boundary and the package logic:

1. Onyx and mainnet gas-fee and storage-deposit calculations, overflow and
   configured bounds, live query parsing, deposit ceilings, and balance
   requirements.
2. Simulation output validation, including unique anchored success/height/hash
   and gas markers, marker-present and markerless gnokey output, the second
   estimated-deposit simulation, and exact cap carried into broadcast.
3. Fresh balance, gas price, storage price, default-deposit and package-path
   checks immediately before broadcast; fail-closed behavior on malformed,
   changed, empty or failed RPC responses.
4. Owner confirmation placement, mainnet/Onyx mode separation, broadcast receipt
   parsing, uncertain transaction failures and retry guidance.
5. Whether regressions in `tests/test_shell_scripts.py` and
   `tests/test_smoke_local.py` genuinely prove these properties without weakening
   prior tests.
6. Whether `scripts/parse_package_status.py` rejects malformed, oversized or
   untrusted RPC responses and whether it can direct requests outside the two
   fixed network endpoints used by the deploy scripts.
7. Whether the Lotbook realm logic and its tests preserve the acceptance rules in
   `docs/spec.md`.

Do not infer a successful deployment from local simulation or tests. Identify any
remaining owner action or external evidence separately from code findings.
