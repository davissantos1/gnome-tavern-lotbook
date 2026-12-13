# Lotbook mutation report — Round 16 — 2026-12-13

## Exact executable candidate

The current 34 executable inputs have aggregate SHA-256 `68bf3f1e0f4dd04df1a405d3202fe46006c33b5f2a0e37bc8efab7b4ea0d4a02`; the complete input list is `docs/reviews/2026-12-13_smoke_patch_input_fingerprint.txt`. The updated inputs include the sealed-reveal and anti-snipe smoke timing helpers and their regression tests. The Gno contract and Gno tests are unchanged from Round 15.

## Result

On the current checkout, `python3 -B scripts/mutate_realm.py --minimum 80` exited 0:

```text
mutants 256 valid, 247 killed, 9 survived, 30 invalid, 0 timed out, 0 errors -> 96.5%
```

The nine survivors are unchanged and retain the Round-15 dispositions in `docs/mutacao/2026-12-13-lotbook-round15.md`. The runner first confirmed that the unmodified Gno suite passed. Timeouts and runner errors were zero.

This is local engineering evidence. It does not measure DoraHacks judging or deployed-chain behavior.
