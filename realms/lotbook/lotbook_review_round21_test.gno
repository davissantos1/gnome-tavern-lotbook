package lotbook

import (
	"strconv"
	"strings"
	"testing"
	"time"

	"gno.land/p/nt/uassert/v0"
)

func TestCommitRejectsSameDenominationOverpayment(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Exact deposit", "", 1, 20, 3600, 3600)

	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(21))
	testing.IssueCoins(pkgAddr(), ugnotCoins(21))
	commitment := SealedBidCommitment(id, bidder1, 10, "overpayment")
	uassert.AbortsWithMessage(t, cur, "must send exact deposit", func() {
		CommitSealedBid(cross(cur), id, commitment)
	})
	if sealedBids[id][bidder1] != nil {
		t.Fatal("overpayment must not create a sealed commitment")
	}
}

func TestUnknownLotErrorsAcrossEntryPoints(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(20))

	const missing = "lot not found"
	uassert.AbortsWithMessage(t, cur, missing, func() { CommitSealedBid(cross(cur), 999, strings.Repeat("a", 64)) })
	uassert.AbortsWithMessage(t, cur, missing, func() { RevealSealedBid(cross(cur), 999, 1, "salt") })
	uassert.AbortsWithMessage(t, cur, missing, func() { SettleSealedLot(cross(cur), 999) })
	uassert.AbortsWithMessage(t, cur, missing, func() { Bid(cross(cur), 999) })
	uassert.AbortsWithMessage(t, cur, missing, func() { Settle(cross(cur), 999) })
	uassert.AbortsWithMessage(t, cur, missing, func() { Cancel(cross(cur), 999) })
	uassert.PanicsWithMessage(t, cur, missing, func() { GetLot(999) })
}

func TestEachLateBidExtendsDeadline(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Repeated anti-snipe", "", 10, 1, 3600)

	for i, bidder := range []address{bidder1, bidder2} {
		now := time.Now().Unix()
		// Simulate a later bid arriving in the extension window without sleeping.
		lots[id].EndsAt = now + antiSnipeWindowSec/2
		before := lots[id].EndsAt
		amount := int64(10 + i)
		testing.SetRealm(testing.NewUserRealm(bidder))
		testing.SetOriginSend(ugnotCoins(amount))
		testing.IssueCoins(pkgAddr(), ugnotCoins(amount))
		Bid(cross(cur), id)
		if lots[id].EndsAt <= before || lots[id].EndsAt < now+antiSnipeExtensionSec {
			t.Fatalf("late bid %d did not extend deadline: before=%d after=%d now=%d", i+1, before, lots[id].EndsAt, now)
		}
	}
	if lots[id].HighestBidder != bidder2 || len(bidHistory[id]) != 2 {
		t.Fatalf("second late bid was not processed: bidder=%s history=%d", lots[id].HighestBidder, len(bidHistory[id]))
	}
}

func TestRenderEscapesLeadingAsteriskText(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "*leading title", "*leading description", 1, 1, 3600)
	if !strings.Contains(Render(""), `\*leading title`) {
		t.Fatal("catalog title must escape a leading emphasis marker")
	}
	detail := Render(strconv.Itoa(id))
	if !strings.Contains(detail, `\*leading title`) || !strings.Contains(detail, `\*leading description`) {
		t.Fatalf("detail must escape leading emphasis markers:\n%s", detail)
	}
}
