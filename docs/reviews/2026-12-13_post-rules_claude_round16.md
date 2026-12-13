# Claude cold review — Round 16 — 2026-12-13

construtor: Codex (implementation and triage)
revisor: Claude

## Verdict

**FAIL** for the reviewed source candidate at commit `4d66a57e5`. This review is historical; the
findings below have been addressed in the current working tree, which still requires a fresh review.

## Findings and disposition

- **Low, empty CommonMark markers:** `escapeLeadingBlockMarker` left lone `-`, `+`, and `N.` markers
  unescaped. CommonMark treats these as empty list items; a description followed by the lot metadata
  could therefore change the rendered structure. The implementation now escapes these exact markers.
- **Low, indented code blocks:** four leading spaces or a tab could create a code block. The renderer
  now replaces the first leading whitespace byte with a non-breaking space when indentation reaches
  four columns. Regression coverage includes tab indentation, four-space indentation, the boundary
  with three spaces, newline flattening, empty input, and whitespace-only input.
- **Autolink concern:** the pinned default renderer does not enable GFM Linkify. `@mentions` resolve
  through the internal profile-link extension, and user-supplied angle brackets and explicit
  Markdown link syntax are escaped. No user-selected external link destination was identified.

## Review limits and remaining release gates

The isolated review copy contained 98 source files from the Gnome project and no credentials, caches,
toolchain, or cross-project hub. Its source hashes matched the files at `4d66a57e5`, but it did not
contain `.git`, so the reviewer could not independently verify the commit id. Claude reviewed the
source and static package structure, but did not run the Gno suite, mutation tests, lint, security
checks, or smoke test. The current local evidence is recorded in `docs/STATUS.md` and
`docs/mutacao/2026-12-13-lotbook-round14.md`.

The sealed-bid commitment reveals its salt if the bidder later discloses the commitment input; users
must use a fresh high-entropy salt. The review also noted unbounded lot creation/storage growth. These
are documented operational risks, separate from the Markdown defect. The exposed deployer credential
and owner account/funding review remain release blockers. No deployment or external release occurred.
