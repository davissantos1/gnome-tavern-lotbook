# Runbook: Service Name

Last review: YYYY-MM-DD. Owner: <name>. Level: N?

## Overview

What the service does, who depends on it, where it runs, one-line diagram: `client -> API -> database`.

## Access and contacts

| Role | Who | How to reach |
|---|---|---|
| Owner | | |
| Backup | | |

Secrets live in `pass` (path: `work/...`). Never paste secrets here.

## Operations

| Task | Command | Expected result |
|---|---|---|
| Start | `make up` | `GET /health` returns 200 |
| Stop | `make down` | |
| View logs | `make logs` | |
| Migrate database | `make migrate` | no error, version N |

## Monitoring

| Signal | Threshold | Action |
|---|---|---|
| 5xx errors | > 1% for 5 min | follow "Incident" |
| Queue or lag | > 60 s | |
| Disk, battery or quota | < 20% | |

## Roll back a release

1. Find the previous tag: `git tag --sort=-creatordate | head`.
2. `git checkout vX.Y.Z && make deploy`.
3. Check `GET /health` and run a smoke test: `make smoke`.
4. Record it in `docs/STATUS.md`.

## Incident

1. **Contain:** turn off the affected function or access; keep the logs.
2. **Assess:** is personal data involved? If yes, notify the privacy owner the same day (check the current regulator deadline at the source).
3. **Fix:** write a test that reproduces it, then `fix:`.
4. **Document:** fill in `POSTMORTEM_TEMPLATE.md` within 5 days.

## Backup and restore

What is copied, where, how often, and the restore command last tested on YYYY-MM-DD.
