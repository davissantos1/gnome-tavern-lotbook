# 0005: No sealed participant cap; settlement does not walk bidders

Status: accepted, 2026-12-10

The 64-bidder cap existed to bound the settlement loop and let one person fill an auction with accounts.
The leading bid is now tracked at reveal time: a reveal that cannot win, or a leader that is displaced, is
credited at once (a running maximum never decreases, so the result is final). Settlement only pays the
seller the winning bid plus `deposit * (commitments - reveals)` and credits the winner's change.
Ties still go to the lexicographically smallest address. `TestSealedBidCapsParticipants` was replaced by
`TestSealedAuctionHasNoParticipantCap`.
