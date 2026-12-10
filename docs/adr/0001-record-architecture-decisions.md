# 1. Record architecture decisions

Date: 2026-08-31

## Status

Accepted

## Context

We need a lightweight, durable record of significant technical decisions and the
reasoning behind them, so future contributors (human or AI) understand why the
system is shaped the way it is.

## Decision

We use Architecture Decision Records (ADRs), one Markdown file per decision in
`docs/adr/`, numbered sequentially. Copy `template.md` for new records. A decision
warrants an ADR when it is significant and costly to reverse (framework choice,
data store, public API shape, hosting model, auth approach).

## Consequences

- Decisions are discoverable in version control alongside the code.
- Small overhead per significant decision; trivial choices are not recorded.
- Superseded ADRs stay in the repo, marked `Superseded by ADR-NNNN`.
