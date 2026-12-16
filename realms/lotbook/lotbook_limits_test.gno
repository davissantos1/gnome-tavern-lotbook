package lotbook

import (
	"chain/banker"
	"strconv"
	"strings"
	"testing"
	"time"
)

func sendAs(user address, amount int64) {
	testing.SetOriginSend(ugnotCoins(amount))
	testing.IssueCoins(pkgAddr(), ugnotCoins(amount))
}

func balanceOf(addr address) int64 {
	return banker.NewReadonlyBanker().GetCoins(addr).AmountOf(ugnot)
}

// ADR 0004: the history window bounds storage; it never closes an auction.
func TestBidHistoryWindowNeverBlocksBids(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Open to all", "", 1000, 1, 3600)
	for i := 0; i < historyWindow; i++ {
		testing.SetRealm(testing.NewUserRealm(bidder1))
		sendAs(bidder1, int64(1000+i))
		Bid(cross(cur), id)
	}
	testing.SetRealm(testing.NewUserRealm(bidder2))
	sendAs(bidder2, 5_000_000)
	Bid(cross(cur), id)
	lot := GetLot(id)
	if lot.HighestBidder != bidder2 || lot.HighestBid != 5_000_000 {
		t.Fatalf("honest bid after the window was not accepted: %+v", lot)
	}
	history := bidHistory[id]
	if len(history) != historyWindow {
		t.Fatalf("history length: got %d want %d", len(history), historyWindow)
	}
	if history[0].Amount != 1001 || history[historyWindow-1].Amount != 5_000_000 {
		t.Fatalf("window must drop the oldest record: first %d last %d", history[0].Amount, history[historyWindow-1].Amount)
	}
	if page := Render(strconv.Itoa(id)); !strings.Contains(page, "latest 128 bids") {
		t.Fatalf("page must say the history is a window:\n%s", page)
	}
}

// ADR 0005: settlement is constant-time, so sealed auctions do not cap participants.
func TestSealedAuctionHasNoParticipantCap(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed without cap", "", 10, 20, 60, 300)
	const participants = 80
	for i := 0; i < participants; i++ {
		user := address("test-only-key-" + strconv.Itoa(i))
		testing.SetRealm(testing.NewUserRealm(user))
		sendAs(user, 20)
		CommitSealedBid(cross(cur), id, SealedBidCommitment(id, user, 10, "salt-"+strconv.Itoa(i)))
	}
	if len(sealedBids[id]) != participants {
		t.Fatalf("expected %d commitments, got %d", participants, len(sealedBids[id]))
	}
	// An unrevealed bidder pays the fixed deposit. Settlement uses counts, not a
	// participant loop, and remains callable with more than 64 commitments.
	lots[id].CommitEndsAt = time.Now().Unix() - 2
	lots[id].RevealEndsAt = time.Now().Unix() - 1
	SettleSealedLot(cross(cur), id)
	if GetLot(id).Status != statusUnsold || balanceOf(seller) != participants*20 {
		t.Fatalf("settlement after %d unrevealed commitments: status %s seller balance %d", participants, GetLot(id).Status, balanceOf(seller))
	}
	if page := Render(strconv.Itoa(id)); strings.Contains(page, "Maximum bidders") {
		t.Fatalf("lot page must not advertise a false participant cap:\n%s", page)
	}
}

// Settlement must not walk the participants, so refunds are credited at reveal.
func TestOutbidRevealIsRefundedWithoutWaitingForSettlement(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Refunds", "", 10, 100, 60, 300)
	users := []address{bidder1, bidder2, bidder3}
	amounts := []int64{40, 70, 5}
	for i, user := range users {
		testing.SetRealm(testing.NewUserRealm(user))
		sendAs(user, 100)
		CommitSealedBid(cross(cur), id, SealedBidCommitment(id, user, amounts[i], "salt"))
	}
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(bidder1))
	RevealSealedBid(cross(cur), id, 40, "salt")
	if PendingOf(bidder1) != 0 {
		t.Fatalf("leader must stay escrowed: %d", PendingOf(bidder1))
	}
	testing.SetRealm(testing.NewUserRealm(bidder2))
	RevealSealedBid(cross(cur), id, 70, "salt")
	if PendingOf(bidder1) != 100 || PendingOf(bidder2) != 0 {
		t.Fatalf("displaced leader refund: b1 %d b2 %d", PendingOf(bidder1), PendingOf(bidder2))
	}
	testing.SetRealm(testing.NewUserRealm(bidder3))
	RevealSealedBid(cross(cur), id, 5, "salt")
	if PendingOf(bidder3) != 100 {
		t.Fatalf("below-reserve reveal refund: %d", PendingOf(bidder3))
	}
	lots[id].RevealEndsAt = time.Now().Unix() - 1
	SettleSealedLot(cross(cur), id)
	if PendingOf(bidder1) != 100 || PendingOf(bidder2) != 30 || PendingOf(bidder3) != 100 {
		t.Fatalf("final refunds: %d %d %d", PendingOf(bidder1), PendingOf(bidder2), PendingOf(bidder3))
	}
	if balanceOf(seller) != 70 || balanceOf(pkgAddr()) != 230 {
		t.Fatalf("seller %d realm %d", balanceOf(seller), balanceOf(pkgAddr()))
	}
}

func TestSealedTieGoesToSmallestAddressInAnyRevealOrder(cur realm, t *testing.T) {
	small, large := bidder1, bidder2
	if large.String() < small.String() {
		small, large = large, small
	}
	for _, order := range [][]address{{small, large}, {large, small}} {
		resetTestState()
		testing.SetRealm(testing.NewUserRealm(seller))
		id := CreateSealedLot(cross(cur), "Tie", "", 10, 20, 60, 300)
		for _, user := range order {
			testing.SetRealm(testing.NewUserRealm(user))
			sendAs(user, 20)
			CommitSealedBid(cross(cur), id, SealedBidCommitment(id, user, 15, "salt"))
		}
		lots[id].CommitEndsAt = time.Now().Unix() - 1
		for _, user := range order {
			testing.SetRealm(testing.NewUserRealm(user))
			RevealSealedBid(cross(cur), id, 15, "salt")
		}
		if GetLot(id).HighestBidder != small || PendingOf(large) != 20 || PendingOf(small) != 0 {
			t.Fatalf("tie: winner %s, small %d, large %d", GetLot(id).HighestBidder, PendingOf(small), PendingOf(large))
		}
	}
	resetTestState()
}

func createPlainLots(cur realm, count int) {
	testing.SetRealm(testing.NewUserRealm(seller))
	for i := 1; i <= count; i++ {
		CreateLot(cross(cur), "item-"+strconv.Itoa(i)+"-x", "", 1, 1, 3600)
	}
}

func TestCatalogIsPaginatedNewestFirst(cur realm, t *testing.T) {
	defer resetTestState()
	createPlainLots(cross(cur), catalogPageSize+5)
	first := Render("")
	if !strings.Contains(first, "item-55-x") || !strings.Contains(first, "item-6-x") || strings.Contains(first, "item-5-x") {
		t.Fatalf("first page must hold the newest %d lots:\n%s", catalogPageSize, first)
	}
	if strings.Index(first, "item-55-x") > strings.Index(first, "item-54-x") {
		t.Fatal("newest lot must come first")
	}
	if !strings.Contains(first, ":page/2)") {
		t.Fatalf("first page must link to the next one:\n%s", first)
	}
	second := Render("page/2")
	if !strings.Contains(second, "item-5-x") || !strings.Contains(second, "item-1-x") || strings.Contains(second, "item-6-x") {
		t.Fatalf("second page content:\n%s", second)
	}
	if strings.Contains(second, ":page/3)") {
		t.Fatal("last page must not link further")
	}
}

func TestRenderRejectsHostilePaths(cur realm, t *testing.T) {
	defer resetTestState()
	createPlainLots(cross(cur), 2)
	for _, path := range []string{"page/0", "page/-1", "page/abc", "page/99999999999999999999", "page/9223372036854775807", "page/", "lot/", "lot/0", "lot/-5", "lot/abc", "../..", "%%", "1/2"} {
		page := Render(path)
		if strings.Contains(page, "item-1-x") || strings.Contains(page, "item-2-x") {
			t.Fatalf("path %q rendered lot data:\n%s", path, page)
		}
		if !strings.Contains(page, "Lotbook:") {
			t.Fatalf("path %q must report an error:\n%s", path, page)
		}
	}
}

func TestRenderRejectsOversizedPaths(cur realm, t *testing.T) {
	path := strings.Repeat("9", 33)
	if got := Render(path); got != "Lotbook: invalid path." {
		t.Fatalf("oversized path response: got %q", got)
	}
	boundary := strings.Repeat("9", 32)
	if got := Render(boundary); got != "Lotbook: unknown path." {
		t.Fatalf("maximum-size path response: got %q", got)
	}
}

// A link to "/lot/1" leaves the realm in gnoweb (HTTP 400 on gnodev 1.8.0).
func TestLinksStayInsideTheRealm(cur realm, t *testing.T) {
	defer resetTestState()
	createPlainLots(cross(cur), 1)
	catalog := Render("")
	if !strings.Contains(catalog, "](/r/dev/lotbook:lot/1)") || strings.Contains(catalog, "](/lot/") {
		t.Fatalf("catalog lot link:\n%s", catalog)
	}
	if detail := Render("lot/1"); !strings.Contains(detail, "[Back to catalog](/r/dev/lotbook)") {
		t.Fatalf("detail back link:\n%s", detail)
	}
}
