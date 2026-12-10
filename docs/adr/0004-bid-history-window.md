# 0004: The English bid history is a window, not a limit

Status: accepted, 2026-12-10

`Bid` used to abort after 128 records, so one account could outbid itself 128 times and close the auction
at a trivial price. `historyWindow` (128) now only bounds the records kept and rendered: the oldest is
dropped and the bid is always accepted. `TestEnglishAuctionCapsRenderedBidHistory`, which asserted the old
rejection, was replaced by `TestBidHistoryWindowNeverBlocksBids`.
