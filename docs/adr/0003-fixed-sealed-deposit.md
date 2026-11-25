# ADR 0003 — Use fixed escrow for sealed commitments

Recorded 2026-11-25. Existing design documented in the [README](../../README.md) and implemented by `CommitSealedBid` and `RevealSealedBid`.

All bidders post the same published deposit for a lot and commit a digest bound to lot, address, amount and salt. Users reveal later and recover eligible refunds. A missing reveal forfeits the deposit. Revealing a correctly committed positive amount below reserve now preserves the refund, while the bid is ineligible to win.

A variable deposit could disclose the amount during commit. The fixed deposit hides that signal and covers the maximum payable bid. It locks the same amount for every participant and requires users to preserve the salt and return before the reveal deadline. `TestSealedBidCommitRevealSlashAndSettle` exercises settlement and forfeiture and `TestBelowReserveRevealRefundsDeposit` exercises the refund rule.
