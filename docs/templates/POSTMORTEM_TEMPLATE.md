# Postmortem: incident title

- **Incident date:** YYYY-MM-DD, duration: hh:mm
- **Severity:** Critical | High | Medium | Low
- **Author and reviewer:** (reviewer from a different AI family in N3)
- **Status:** Draft | Closed

## Summary

Two sentences: what happened and the impact (users, money, data).

## Timeline

| Time | Event |
|---|---|
| hh:mm | Detection (how) |
| hh:mm | Containment |
| hh:mm | Fix |

## Root cause

What actually failed, with evidence (`file:line`, log, command). Blame the process and the missing check, not a person.

## What worked and what did not

- Worked:
- Failed or missing:

## Actions

| Action | Type (test / gate / model / doc) | Owner | Due | Done |
|---|---|---|---|---|
| Test that reproduces the failure | test | | | |
| Rule in `gate_check.py` or in the protocol | gate | | | |

Every failure becomes a test, a gate or a change to the model; also record it in `Licoes.md`.
