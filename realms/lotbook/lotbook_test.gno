package lotbook

import (
	"chain"
	"chain/banker"
	"strings"
	"testing"
	"time"

	"gno.land/p/nt/uassert/v0"
)

// Deterministic test users (same derivation as gno.land/p/nt/testutils).
var (
	seller  address = "g1wdjkuer9wgc47h6lta047h6lta047h6l56jtjc"
	bidder1 address = "g1wfjkx6tsd9jkuap3ta047h6lta047h6lkk20gv"
	bidder2 address = "g1wdjkuer9wge97h6lta047h6lta047h6ltfacad"
)

func resetTestState() {
	nextID = 1
	lots = make(map[int]*Lot)
	pending = make(map[address]int64)
}

func pkgAddr() address {
	return chain.PackageAddress("gno.land/r/dev/lotbook")
}

func ugnotCoins(amount int64) chain.Coins {
	return chain.NewCoins(chain.NewCoin(ugnot, amount))
}

func TestCreateAndRender(cur realm, t *testing.T) {
	defer resetTestState()
	// SetRealm must run in the test frame, not a helper, or Previous() stays this realm.
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Used tractor", "Working, 4.000 hours", 1_000_000, 50_000, 3600)
	if id != 1 {
		t.Fatalf("first id: got %d", id)
	}
	lot := GetLot(id)
	if lot.Seller != seller || lot.Title != "Used tractor" || lot.Reserve != 1_000_000 || lot.Status != statusOpen {
		t.Fatalf("unexpected lot: %+v", lot)
	}
	page := Render("")
	if !strings.Contains(page, "Used tractor") || !strings.Contains(page, "open") {
		t.Fatalf("catalog missing lot:\n%s", page)
	}
	detail := Render("1")
	if !strings.Contains(detail, "Used tractor") || !strings.Contains(detail, seller.String()) {
		t.Fatalf("detail missing fields:\n%s", detail)
	}
}

func TestBidRules(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Lot A", "", 100, 10, 3600)

	testing.SetRealm(testing.NewUserRealm(seller))
	testing.SetOriginSend(ugnotCoins(100))
	uassert.AbortsWithMessage(t, cur, "seller cannot bid", func() { Bid(cross(cur), id) })

	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(90))
	testing.IssueCoins(pkgAddr(), ugnotCoins(90))
	uassert.AbortsWithMessage(t, cur, "bid too low", func() { Bid(cross(cur), id) })

	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(100))
	testing.IssueCoins(pkgAddr(), ugnotCoins(100))
	Bid(cross(cur), id)
	lot := GetLot(id)
	if lot.HighestBid != 100 || lot.HighestBidder != bidder1 {
		t.Fatalf("first bid not recorded: %+v", lot)
	}

	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(109))
	testing.IssueCoins(pkgAddr(), ugnotCoins(109))
	uassert.AbortsWithMessage(t, cur, "bid too low", func() { Bid(cross(cur), id) })

	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(110))
	testing.IssueCoins(pkgAddr(), ugnotCoins(110))
	Bid(cross(cur), id)
	lot = GetLot(id)
	if lot.HighestBid != 110 || lot.HighestBidder != bidder2 {
		t.Fatalf("second bid not recorded: %+v", lot)
	}
	if PendingOf(bidder1) != 100 {
		t.Fatalf("outbid refund pending: got %d", PendingOf(bidder1))
	}
}

func TestWithdrawAndSettle(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Lot B", "reserve 200", 200, 50, 3600)

	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(200))
	testing.IssueCoins(pkgAddr(), ugnotCoins(200))
	Bid(cross(cur), id)

	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(250))
	testing.IssueCoins(pkgAddr(), ugnotCoins(250))
	Bid(cross(cur), id)

	testing.SetRealm(testing.NewUserRealm(bidder1))
	Withdraw(cross(cur))
	if PendingOf(bidder1) != 0 {
		t.Fatalf("pending should be cleared")
	}

	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "auction still open", func() { Settle(cross(cur), id) })

	lots[id].EndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(seller))
	Settle(cross(cur), id)
	lot := GetLot(id)
	if lot.Status != statusSettled {
		t.Fatalf("expected settled, got %s", lot.Status)
	}
}

func TestUnsoldRefundAndCancel(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "High reserve", "", 1_000, 10, 3600)

	testing.SetRealm(testing.NewUserRealm(bidder1))
	uassert.AbortsWithMessage(t, cur, "only the seller can cancel", func() { Cancel(cross(cur), id) })

	testing.SetRealm(testing.NewUserRealm(seller))
	Cancel(cross(cur), id)
	if GetLot(id).Status != statusCancelled {
		t.Fatalf("expected cancelled")
	}

	testing.SetRealm(testing.NewUserRealm(seller))
	id2 := CreateLot(cross(cur), "Almost", "", 1_000, 10, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(100))
	uassert.AbortsWithMessage(t, cur, "bid too low", func() { Bid(cross(cur), id2) })

	testing.SetRealm(testing.NewUserRealm(seller))
	id3 := CreateLot(cross(cur), "Cancel blocked", "", 50, 10, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(50))
	testing.IssueCoins(pkgAddr(), ugnotCoins(50))
	Bid(cross(cur), id3)
	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "cannot cancel after a bid", func() { Cancel(cross(cur), id3) })

	// Defensive unsold path: Bid already enforces the reserve, so the test
	// raises the reserve after the fact to exercise the refund on Settle.
	testing.SetRealm(testing.NewUserRealm(seller))
	id4 := CreateLot(cross(cur), "Defensive unsold", "", 50, 10, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(50))
	testing.IssueCoins(pkgAddr(), ugnotCoins(50))
	Bid(cross(cur), id4)
	lots[id4].Reserve = 10_000
	lots[id4].EndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(seller))
	Settle(cross(cur), id4)
	if GetLot(id4).Status != statusUnsold {
		t.Fatalf("expected unsold, got %s", GetLot(id4).Status)
	}
	if PendingOf(bidder1) != 50 {
		t.Fatalf("unsold refund pending: got %d", PendingOf(bidder1))
	}
}

func TestUnknownLotAndRender(cur realm, t *testing.T) {
	defer resetTestState()
	page := Render("")
	if !strings.Contains(page, "No lots yet") {
		t.Fatalf("empty catalog:\n%s", page)
	}
	if Render("nope") != "Lotbook: unknown path." {
		t.Fatalf("bad path")
	}
	if Render("99") != "Lotbook: lot not found." {
		t.Fatalf("missing lot")
	}
	testing.SetRealm(testing.NewUserRealm(bidder1))
	uassert.AbortsWithMessage(t, cur, "lot not found", func() { Bid(cross(cur), 1) })
}

func TestCreateRejectsInvalidInput(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "title required", func() { CreateLot(cross(cur), "  ", "", 0, 1, 1) })
	uassert.AbortsWithMessage(t, cur, "invalid auction parameters", func() { CreateLot(cross(cur), "x", "", -1, 1, 1) })
	uassert.AbortsWithMessage(t, cur, "invalid auction parameters", func() { CreateLot(cross(cur), "x", "", 0, 0, 1) })
	uassert.AbortsWithMessage(t, cur, "invalid auction parameters", func() { CreateLot(cross(cur), "x", "", 0, 1, 0) })
}

func TestBidRejectsMissingFunds(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "No funds", "", 10, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(0))
	uassert.AbortsWithMessage(t, cur, "bid must send ugnot", func() { Bid(cross(cur), id) })
}

func TestBidRejectsAfterEnd(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Expired", "", 10, 1, 3600)
	lots[id].EndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	uassert.AbortsWithMessage(t, cur, "auction ended", func() { Bid(cross(cur), id) })
}

func TestWithdrawRejectsZeroAndRepeat(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(bidder1))
	uassert.AbortsWithMessage(t, cur, "nothing to withdraw", func() { Withdraw(cross(cur)) })
}

func TestOutbidRefundIsWithdrawnOnlyOnce(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "One refund", "", 10, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id)
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(11))
	testing.IssueCoins(pkgAddr(), ugnotCoins(11))
	Bid(cross(cur), id)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	Withdraw(cross(cur))
	uassert.AbortsWithMessage(t, cur, "nothing to withdraw", func() { Withdraw(cross(cur)) })
	if PendingOf(bidder1) != 0 {
		t.Fatalf("withdraw replay left pending funds: %d", PendingOf(bidder1))
	}
}

func TestSettleUnsoldRefundCannotBeClaimedTwice(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Unsold refund", "", 10, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id)
	lots[id].Reserve = 100
	lots[id].EndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(seller))
	Settle(cross(cur), id)
	if PendingOf(bidder1) != 10 {
		t.Fatalf("expected one pending refund, got %d", PendingOf(bidder1))
	}
	uassert.AbortsWithMessage(t, cur, "lot not open", func() { Settle(cross(cur), id) })
	if PendingOf(bidder1) != 10 {
		t.Fatalf("repeat settle changed pending refund: %d", PendingOf(bidder1))
	}
}

func TestCancelRejectsRepeat(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Cancel once", "", 10, 1, 3600)
	Cancel(cross(cur), id)
	uassert.AbortsWithMessage(t, cur, "lot not open", func() { Cancel(cross(cur), id) })
}

func TestSettleClosesExpiredLotWithoutBids(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "User call", "", 10, 1, 3600)
	lots[id].EndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(seller))
	Settle(cross(cur), id)
	if GetLot(id).Status != statusUnsold {
		t.Fatalf("expected unsold")
	}
}

func TestBidRejectsIncrementOverflow(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Overflow guard", "", 1, 1, 3600)
	lots[id].HighestBid = 9223372036854775807
	lots[id].HighestBidder = bidder1
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(1))
	uassert.AbortsWithMessage(t, cur, "bid increment overflow", func() { Bid(cross(cur), id) })
}

func TestBidAndWithdrawDoNotCrossLotBalances(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id1 := CreateLot(cross(cur), "First", "", 10, 1, 3600)
	id2 := CreateLot(cross(cur), "Second", "", 20, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id1)
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	Bid(cross(cur), id2)
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(11))
	testing.IssueCoins(pkgAddr(), ugnotCoins(11))
	Bid(cross(cur), id1)
	if PendingOf(bidder1) != 10 || PendingOf(bidder2) != 0 {
		t.Fatalf("unexpected isolated balances: bidder1=%d bidder2=%d", PendingOf(bidder1), PendingOf(bidder2))
	}
}

func TestGetLotReturnsSnapshot(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Snapshot", "original", 10, 1, 3600)
	snapshot := GetLot(id)
	snapshot.Title = "mutated outside"
	snapshot.Reserve = 0
	actual := GetLot(id)
	if actual.Title != "Snapshot" || actual.Reserve != 10 {
		t.Fatalf("GetLot exposed mutable state: %+v", actual)
	}
}

func TestBidExtendsAuctionNearEnd(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Anti-sniping", "", 10, 1, 3600)
	before := time.Now().Unix() + antiSnipeWindowSec - 1
	lots[id].EndsAt = before
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id)
	if got := GetLot(id).EndsAt; got <= before {
		t.Fatalf("late bid did not extend deadline: before=%d after=%d", before, got)
	}
}

func TestBidDoesNotExtendOutsideAntiSnipeWindow(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "No extension", "", 10, 1, 3600)
	deadline := time.Now().Unix() + antiSnipeWindowSec + 30
	lots[id].EndsAt = deadline
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id)
	if got := GetLot(id).EndsAt; got != deadline {
		t.Fatalf("ordinary bid changed deadline: got=%d want=%d", got, deadline)
	}
}

func TestWithdrawAggregatesOutbidRefundsAcrossLots(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id1 := CreateLot(cross(cur), "Refund one", "", 10, 1, 3600)
	id2 := CreateLot(cross(cur), "Refund two", "", 20, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id1)
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	Bid(cross(cur), id2)
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(11))
	testing.IssueCoins(pkgAddr(), ugnotCoins(11))
	Bid(cross(cur), id1)
	testing.SetOriginSend(ugnotCoins(21))
	testing.IssueCoins(pkgAddr(), ugnotCoins(21))
	Bid(cross(cur), id2)
	if got := PendingOf(bidder1); got != 30 {
		t.Fatalf("combined refund: got=%d want=30", got)
	}
	testing.SetRealm(testing.NewUserRealm(bidder1))
	Withdraw(cross(cur))
	if got := PendingOf(bidder1); got != 0 {
		t.Fatalf("withdraw did not clear combined balance: %d", got)
	}
	if got := banker.NewReadonlyBanker().GetCoins(bidder1).AmountOf(ugnot); got != 30 {
		t.Fatalf("withdraw paid %d ugnot, want 30", got)
	}
}
