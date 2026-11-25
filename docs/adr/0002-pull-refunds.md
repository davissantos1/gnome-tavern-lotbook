# ADR 0002 — Use pull refunds

Recorded 2026-11-25. Existing decision documented in the [README](../../README.md) and [2026-11-24 status](../../STATUS_COMP.md).

An English bid credits the displaced bidder in the per-address pending ledger. Sealed settlement uses the same ledger for losing deposits and excess winner deposits. Bidders call `Withdraw` to collect aggregate credits.

This keeps transfers to prior bidders out of the English bid path and allows one withdrawal across lots. Funds remain in the realm until claimed. Clearing pending balances on withdrawal and checking arithmetic protect against repeat claims and overflow. `TestWithdrawAggregatesOutbidRefundsAcrossLots` and `TestOutbidRefundRejectsOverflow` cover these consequences.
