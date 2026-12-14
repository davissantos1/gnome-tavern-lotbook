package lotbook

import (
	"chain"
	"strconv"
	"strings"
	"testing"
	"time"

	"gno.land/p/nt/uassert/v0"
)

const maxAmount = int64(^uint64(0) >> 1)

func englishLot(cur realm) int {
	testing.SetRealm(testing.NewUserRealm(seller))
	return CreateLot(cross(cur), "English", "", 100, 10, 3600)
}

func sealedLot(cur realm) int {
	testing.SetRealm(testing.NewUserRealm(seller))
	return CreateSealedLot(cross(cur), "Sealed", "", 10, 20, 3600, 3600)
}

func commitAs(cur realm, user address, id int, amount int64) {
	testing.SetRealm(testing.NewUserRealm(user))
	sendAs(user, 20)
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, user, amount, "s"))
}

func TestOnlyDirectUsersCanChangeState(cur realm, t *testing.T) {
	defer resetTestState()
	english := englishLot(cross(cur))
	sealed := sealedLot(cross(cur))
	testing.SetRealm(testing.NewCodeRealm("gno.land/r/dev/proxy"))
	const message = "must be called directly by a user (maketx call)"
	uassert.AbortsWithMessage(t, cur, message, func() { CreateLot(cross(cur), "x", "", 1, 1, 1) })
	uassert.AbortsWithMessage(t, cur, message, func() { CreateSealedLot(cross(cur), "x", "", 1, 1, 1, 1) })
	uassert.AbortsWithMessage(t, cur, message, func() { CommitSealedBid(cross(cur), sealed, "") })
	uassert.AbortsWithMessage(t, cur, message, func() { RevealSealedBid(cross(cur), sealed, 1, "s") })
	uassert.AbortsWithMessage(t, cur, message, func() { SettleSealedLot(cross(cur), sealed) })
	uassert.AbortsWithMessage(t, cur, message, func() { Bid(cross(cur), english) })
	uassert.AbortsWithMessage(t, cur, message, func() { Withdraw(cross(cur)) })
	uassert.AbortsWithMessage(t, cur, message, func() { Settle(cross(cur), english) })
	uassert.AbortsWithMessage(t, cur, message, func() { Cancel(cross(cur), english) })
}

func TestPendingCreditBoundaries(cur realm, t *testing.T) {
	defer resetTestState()
	addPending(bidder1, 0)
	if _, found := pending[bidder1]; found {
		t.Fatal("zero credit must not create an entry")
	}
	addPending(bidder1, maxAmount-1)
	addPending(bidder1, 1)
	if pending[bidder1] != maxAmount {
		t.Fatalf("credit up to the maximum: %d", pending[bidder1])
	}
	uassert.PanicsWithMessage(t, cur, "refund total overflow", func() { addPending(bidder1, 1) })
}

func TestLotTextExactLimits(cur realm, t *testing.T) {
	validateLotText(strings.Repeat("a", 120), strings.Repeat("b", 2000))
	uassert.PanicsWithMessage(t, cur, "title too long", func() { validateLotText(strings.Repeat("a", 121), "") })
	uassert.PanicsWithMessage(t, cur, "description too long", func() { validateLotText("a", strings.Repeat("b", 2001)) })
}

func TestEnglishParameterBoundaries(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	now := time.Now().Unix()
	CreateLot(cross(cur), "free reserve", "", 0, 1, 1)
	CreateLot(cross(cur), "longest", "", 0, 1, maxAmount-now)
	const message = "invalid auction parameters"
	uassert.AbortsWithMessage(t, cur, message, func() { CreateLot(cross(cur), "x", "", -1, 1, 1) })
	uassert.AbortsWithMessage(t, cur, message, func() { CreateLot(cross(cur), "x", "", 0, 0, 1) })
	uassert.AbortsWithMessage(t, cur, message, func() { CreateLot(cross(cur), "x", "", 0, 1, 0) })
	uassert.AbortsWithMessage(t, cur, "auction duration overflow", func() { CreateLot(cross(cur), "x", "", 0, 1, maxAmount-now+1) })
}

func TestSealedParameterBoundaries(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	now := time.Now().Unix()
	CreateSealedLot(cross(cur), "smallest", "", 1, 1, 1, 300)
	CreateSealedLot(cross(cur), "long commit", "", 1, 1, maxAmount-now-301, 300)
	CreateSealedLot(cross(cur), "long reveal", "", 1, 1, 1, maxAmount-now-1)
	const message = "invalid sealed auction parameters"
	uassert.AbortsWithMessage(t, cur, message, func() { CreateSealedLot(cross(cur), "x", "", 0, 1, 1, 300) })
	uassert.AbortsWithMessage(t, cur, message, func() { CreateSealedLot(cross(cur), "x", "", 2, 1, 1, 300) })
	uassert.AbortsWithMessage(t, cur, message, func() { CreateSealedLot(cross(cur), "x", "", 1, 1, 0, 300) })
	uassert.AbortsWithMessage(t, cur, message, func() { CreateSealedLot(cross(cur), "x", "", 1, 1, 1, 0) })
	uassert.AbortsWithMessage(t, cur, message, func() { CreateSealedLot(cross(cur), "x", "", 1, 1, 1, 299) })
	const overflow = "sealed auction duration overflow"
	uassert.AbortsWithMessage(t, cur, overflow, func() { CreateSealedLot(cross(cur), "x", "", 1, 1, maxAmount-now+1, 300) })
	uassert.AbortsWithMessage(t, cur, overflow, func() { CreateSealedLot(cross(cur), "x", "", 1, 1, 1, maxAmount-now) })
}

func TestCommitmentInputBoundaries(cur realm, t *testing.T) {
	SealedBidCommitment(1, bidder1, 1, "s")
	uassert.PanicsWithMessage(t, cur, "invalid sealed bid", func() { SealedBidCommitment(1, bidder1, 0, "s") })
	uassert.PanicsWithMessage(t, cur, "invalid sealed bid", func() { SealedBidCommitment(1, bidder1, 1, "  ") })
}

func TestCommitGuards(cur realm, t *testing.T) {
	defer resetTestState()
	english := englishLot(cross(cur))
	id := sealedLot(cross(cur))
	testing.SetRealm(testing.NewUserRealm(bidder1))
	sendAs(bidder1, 20)
	uassert.AbortsWithMessage(t, cur, "not a sealed-bid lot", func() { CommitSealedBid(cross(cur), english, "") })
	for _, bad := range []string{strings.Repeat("a", 63), strings.Repeat("a", 65), "g" + strings.Repeat("a", 63),
		"A" + strings.Repeat("a", 63), "/" + strings.Repeat("a", 63), ":" + strings.Repeat("a", 63), "`" + strings.Repeat("a", 63)} {
		uassert.AbortsWithMessage(t, cur, "invalid commitment", func() { CommitSealedBid(cross(cur), id, bad) })
	}
	CommitSealedBid(cross(cur), id, "09af"+strings.Repeat("0", 60))

	depositWithForeignDenom := chain.NewCoins(chain.NewCoin(ugnot, 20), chain.NewCoin("foo", 1))
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(depositWithForeignDenom)
	uassert.AbortsWithMessage(t, cur, "must send exact deposit", func() {
		CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder2, 10, "s"))
	})

	testing.SetRealm(testing.NewUserRealm(bidder2))
	sendAs(bidder2, 20)
	lots[id].Status = statusSettled
	uassert.AbortsWithMessage(t, cur, "commit phase ended", func() { CommitSealedBid(cross(cur), id, strings.Repeat("a", 64)) })
	lots[id].Status = statusOpen
	lots[id].CommitEndsAt = time.Now().Unix()
	uassert.AbortsWithMessage(t, cur, "commit phase ended", func() { CommitSealedBid(cross(cur), id, strings.Repeat("a", 64)) })
}

func TestRevealWindowAndAmountBoundaries(cur realm, t *testing.T) {
	defer resetTestState()
	english := englishLot(cross(cur))
	id := sealedLot(cross(cur))
	commitAs(cross(cur), bidder1, id, 10)
	commitAs(cross(cur), bidder2, id, 20)
	commitAs(cross(cur), bidder3, id, 21)
	now := time.Now().Unix()
	lots[id].CommitEndsAt = now
	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "not a sealed-bid lot", func() { RevealSealedBid(cross(cur), english, 1, "s") })
	uassert.AbortsWithMessage(t, cur, "no commitment", func() { RevealSealedBid(cross(cur), id, 10, "s") })
	testing.SetRealm(testing.NewUserRealm(bidder3))
	uassert.AbortsWithMessage(t, cur, "invalid revealed bid amount", func() { RevealSealedBid(cross(cur), id, 21, "s") })
	uassert.AbortsWithMessage(t, cur, "invalid revealed bid amount", func() { RevealSealedBid(cross(cur), id, 0, "s") })
	testing.SetRealm(testing.NewUserRealm(bidder1))
	RevealSealedBid(cross(cur), id, 10, "s") // exactly the reserve, exactly at commit end
	if lots[id].HighestBidder != bidder1 {
		t.Fatal("a reveal at the reserve must lead")
	}
	testing.SetRealm(testing.NewUserRealm(bidder2))
	lots[id].RevealEndsAt = now
	uassert.AbortsWithMessage(t, cur, "reveal phase ended", func() { RevealSealedBid(cross(cur), id, 20, "s") })
	lots[id].RevealEndsAt = now + 1
	RevealSealedBid(cross(cur), id, 20, "s") // exactly the deposit
	if lots[id].HighestBid != 20 {
		t.Fatalf("deposit-sized bid: %d", lots[id].HighestBid)
	}
}

func TestSealedSettlementBoundaries(cur realm, t *testing.T) {
	defer resetTestState()
	english := englishLot(cross(cur))
	empty := sealedLot(cross(cur))
	testing.SetRealm(testing.NewUserRealm(seller)) // must be set in the test frame
	uassert.AbortsWithMessage(t, cur, "not a sealed-bid lot", func() { SettleSealedLot(cross(cur), english) })
	lots[empty].RevealEndsAt = time.Now().Unix()
	SettleSealedLot(cross(cur), empty)
	if lots[empty].Status != statusUnsold {
		t.Fatalf("no reveals must end unsold: %s", lots[empty].Status)
	}

	huge := sealedLot(cross(cur))
	lots[huge].RevealEndsAt = time.Now().Unix()
	lots[huge].Deposit = maxAmount
	sealedBids[huge][bidder1] = &SealedBid{}
	sealedBids[huge][bidder2] = &SealedBid{}
	uassert.AbortsWithMessage(t, cur, "slash total overflow", func() { SettleSealedLot(cross(cur), huge) })
	delete(sealedBids[huge], bidder2)
	lots[huge].HighestBid = 1
	uassert.AbortsWithMessage(t, cur, "settlement total overflow", func() { SettleSealedLot(cross(cur), huge) })
}

func TestEnglishBidAndSettleBoundaries(cur realm, t *testing.T) {
	defer resetTestState()
	id := englishLot(cross(cur))
	now := time.Now().Unix()
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(0))
	uassert.AbortsWithMessage(t, cur, "bid must send ugnot", func() { Bid(cross(cur), id) })
	sendAs(bidder1, 100)
	lots[id].Status = statusCancelled
	uassert.AbortsWithMessage(t, cur, "lot not open", func() { Bid(cross(cur), id) })
	lots[id].Status = statusOpen
	lots[id].EndsAt = now
	uassert.AbortsWithMessage(t, cur, "auction ended", func() { Bid(cross(cur), id) })

	lots[id].EndsAt = now + 121
	Bid(cross(cur), id)
	if lots[id].EndsAt != now+121 {
		t.Fatalf("bid outside the window must not extend: %d", lots[id].EndsAt-now)
	}
	lots[id].EndsAt = now + 10
	lots[id].Increment = maxAmount
	testing.SetRealm(testing.NewUserRealm(bidder2))
	sendAs(bidder2, 200)
	uassert.AbortsWithMessage(t, cur, "bid increment overflow", func() { Bid(cross(cur), id) })
	lots[id].Increment = 10
	Bid(cross(cur), id)
	if lots[id].EndsAt != now+120 {
		t.Fatalf("late bid must extend to 120s: %d", lots[id].EndsAt-now)
	}
	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "cannot cancel after a bid", func() { Cancel(cross(cur), id) })
	lots[id].EndsAt = now
	Settle(cross(cur), id)
	if lots[id].Status != statusSettled {
		t.Fatalf("settle exactly at the end: %s", lots[id].Status)
	}
}

func TestCatalogPageEdges(cur realm, t *testing.T) {
	defer resetTestState()
	if !strings.Contains(Render("page/1"), "# Lotbook") || !strings.HasPrefix(Render("page/2"), "Lotbook:") {
		t.Fatal("empty catalog has exactly one page")
	}
	createPlainLots(cross(cur), 50)
	if strings.Contains(Render(""), ":page/2)") || !strings.HasPrefix(Render("page/2"), "Lotbook:") {
		t.Fatal("50 lots fit one page")
	}
	createPlainLots(cross(cur), 1) // lot 51
	if !strings.Contains(Render(""), ":page/2)") || !strings.Contains(Render("page/2"), ":lot/1)") {
		t.Fatal("lot 51 opens a second page")
	}
}

func TestCatalogShowsBothSealedDeadlines(cur realm, t *testing.T) {
	defer resetTestState()
	id := sealedLot(cross(cur))
	commitEndsAt := int64(1790000000)
	revealEndsAt := int64(1790000300)
	lots[id].CommitEndsAt = commitEndsAt
	lots[id].RevealEndsAt = revealEndsAt
	catalog := Render("")
	want := "commit " + formatTime(commitEndsAt) + "; reveal ends " + formatTime(revealEndsAt)
	if !strings.Contains(catalog, want) {
		t.Fatalf("sealed lot catalog row must distinguish commit and final deadlines; want %q in:\n%s", want, catalog)
	}
}

func TestSealedPhaseTextAtDeadlines(cur realm, t *testing.T) {
	defer resetTestState()
	id := sealedLot(cross(cur))
	path := strconv.Itoa(id)
	now := time.Now().Unix()
	if page := Render(path); !strings.Contains(page, "- Phase: commit") || strings.Contains(page, "Seller summary") {
		t.Fatalf("commit phase:\n%s", page)
	}
	if !strings.Contains(Render(""), "| — |") {
		t.Fatal("catalog must show no sealed bid before reveals")
	}
	lots[id].CommitEndsAt = now
	if page := Render(path); !strings.Contains(page, "- Phase: reveal") || !strings.Contains(page, "no valid reveals yet") {
		t.Fatalf("reveal phase starts at the commit deadline:\n%s", page)
	}
	lots[id].RevealEndsAt = now
	if page := Render(path); !strings.Contains(page, "- Phase: settlement") || !strings.Contains(page, "## Seller summary") {
		t.Fatalf("settlement starts at the reveal deadline:\n%s", page)
	}
}

func TestNoHistorySectionWithoutBids(cur realm, t *testing.T) {
	defer resetTestState()
	id := englishLot(cross(cur))
	if page := Render(strconv.Itoa(id)); strings.Contains(page, "## Bid history") {
		t.Fatalf("empty history:\n%s", page)
	}
}

func TestCommitRejectsExactDepositMixedWithAnotherCoin(cur realm, t *testing.T) {
	defer resetTestState()
	id := sealedLot(cross(cur))
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(chain.Coins{chain.NewCoin("foreign", 5), chain.NewCoin(ugnot, 20)})
	uassert.AbortsWithMessage(t, cur, "must send exact deposit", func() {
		CommitSealedBid(cross(cur), id, strings.Repeat("a", 64))
	})
}
