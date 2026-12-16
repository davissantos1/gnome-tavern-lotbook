package lotbook

import (
	"chain"
	"chain/banker"
	"strconv"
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
	bidder3 address = "g1wdjkuer9wge97h6lta047h6lta047h6ltdddd"
)

type panicResult struct {
	value any
}

func (p *panicResult) Set(value any) {
	p.value = value
}

func catchPanic(fn func()) any {
	var result panicResult
	func() {
		defer testing.Recover(&result)
		fn()
	}()
	return result.value
}

func resetTestState() {
	nextID = 1
	lots = make(map[int]*Lot)
	pending = make(map[address]int64)
	sealedBids = make(map[int]map[address]*SealedBid)
	bidHistory = make(map[int][]BidRecord)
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
	if !strings.Contains(page, "| Auction |") || !strings.Contains(page, "english") || !strings.Contains(page, "Used tractor") || !strings.Contains(page, "open") {
		t.Fatalf("catalog missing lot:\n%s", page)
	}
	detail := Render("1")
	if !strings.Contains(detail, "Used tractor") || !strings.Contains(detail, seller.String()) || !strings.Contains(detail, "Highest bid: none yet") {
		t.Fatalf("detail missing fields:\n%s", detail)
	}
}

func TestSealedDetailShowsOnlyExplicitCommitAndRevealDeadlines(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed deadlines", "", 1, 1, 60, 300)
	detail := Render(strconv.Itoa(id))
	if strings.Contains(detail, "- Ends:") {
		t.Fatalf("sealed detail must not label the commit deadline as the auction end:\n%s", detail)
	}
	if !strings.Contains(detail, "- Commit deadline:") || !strings.Contains(detail, "- Reveal deadline:") {
		t.Fatalf("sealed detail must show both explicit phase deadlines:\n%s", detail)
	}
	if strings.Contains(detail, "- Increment:") {
		t.Fatalf("sealed detail must not show an English-auction increment:\n%s", detail)
	}
}

func TestCreateLotsAssignMonotonicIds(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	first := CreateLot(cross(cur), "First ID", "", 1, 1, 60)
	second := CreateLot(cross(cur), "Second ID", "", 1, 1, 60)
	if first != 1 || second != 2 {
		t.Fatalf("lot IDs are not monotonic: got %d then %d", first, second)
	}
}

func TestDeadlineOverflowGuardAllowsExactMaximum(cur realm, t *testing.T) {
	maxInt64 := int64(^uint64(0) >> 1)
	if deadline, ok := checkedDeadline(10, maxInt64-10); !ok || deadline != maxInt64 {
		t.Fatalf("deadline exactly at max int64 must be accepted, got %d valid=%t", deadline, ok)
	}
	if _, ok := checkedDeadline(10, maxInt64-9); ok {
		t.Fatal("deadline beyond max int64 must be rejected")
	}
	if _, ok := checkedDeadline(maxInt64-antiSnipeExtensionSec+1, antiSnipeExtensionSec); ok {
		t.Fatal("anti-snipe extension beyond max int64 must be rejected")
	}
}

func TestAntiSnipeExtensionOverflowAborts(cur realm, t *testing.T) {
	maxInt64 := int64(^uint64(0) >> 1)
	uassert.PanicsWithMessage(t, cur, "auction extension overflow", func() {
		antiSnipeExtensionDeadline(maxInt64 - antiSnipeExtensionSec + 1)
	})
}

func TestAntiSnipeWindowIncludesExactBoundary(cur realm, t *testing.T) {
	now := int64(100)
	if !withinAntiSnipeWindow(now, now+antiSnipeWindowSec) {
		t.Fatal("bid exactly at anti-snipe boundary must extend the auction")
	}
	if withinAntiSnipeWindow(now, now+antiSnipeWindowSec+1) {
		t.Fatal("bid one second outside the anti-snipe window must not extend")
	}
	if withinAntiSnipeWindow(now, now) || withinAntiSnipeWindow(now, now-1) {
		t.Fatal("expired auction deadlines must not be inside the anti-snipe window")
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
	detail := Render("lot/" + strconv.Itoa(id))
	if !strings.Contains(detail, "## Bid history") || !strings.Contains(detail, bidder1.String()) || !strings.Contains(detail, "100 ugnot") || !strings.Contains(detail, "110 ugnot") {
		t.Fatalf("detail missing chronological bid history:\n%s", detail)
	}
	if len(bidHistory[id]) != 2 || bidHistory[id][0].Bidder != bidder1 || bidHistory[id][1].Amount != 110 {
		t.Fatalf("unexpected bid history: %+v", bidHistory[id])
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

func TestRenderEscapesUserSuppliedMarkdown(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Tool | [link](https://example.invalid) @member", "# forged heading\n| forged | row | $x$", 10, 1, 3600)
	catalog := Render("")
	detail := Render(strconv.Itoa(id))
	if strings.Contains(catalog, "Tool | [link]") || !strings.Contains(catalog, `Tool \| \[link\]\(https://example.invalid\) \@member`) {
		t.Fatalf("catalog did not escape title markup:\n%s", catalog)
	}
	if strings.Contains(detail, "\n# forged heading") || strings.Contains(detail, "\n| forged | row |") || !strings.Contains(detail, `\# forged heading \| forged \| row \| \$x\$`) {
		t.Fatalf("detail did not escape description markup:\n%s", detail)
	}
}

func TestRenderEscapesLeadingBlockMarkdownMarkers(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	for _, tc := range []struct {
		description string
		want        string
	}{
		{"-", `\-`},
		{"- forged bullet", `\- forged bullet`},
		{"+", `\+`},
		{"+ forged bullet", `\+ forged bullet`},
		{"\t- tab-indented bullet", `\- tab-indented bullet`},
		{"\n- newline-indented bullet", `\- newline-indented bullet`},
		{"---", `\---`},
		{"--- heading", "--- heading"},
		{". period prefix", ". period prefix"},
		{"0. zero ordered item", `0\. zero ordered item`},
		{"1. forged ordered item", `1\. forged ordered item`},
		{"3.\ttab-separated ordered item", "3\\.\ttab-separated ordered item"},
		{"2) parenthesized ordered item", `2\) parenthesized ordered item`},
		{"123456789. nine-digit marker", `123456789\. nine-digit marker`},
		{"1234567890. ten-digit text", "1234567890. ten-digit text"},
		{"1.", `1\.`},
		{"-item", "-item"},
	} {
		id := CreateLot(cross(cur), "Marker test", tc.description, 10, 1, 3600)
		detail := Render(strconv.Itoa(id))
		if !strings.Contains(detail, tc.want) {
			t.Fatalf("leading block marker %q was not escaped in detail:\n%s", tc.description, detail)
		}
	}
	if got := escapeMarkdownText("- "); got != `\- ` {
		t.Fatalf("short unordered marker was not escaped: %q", got)
	}
	if got := escapeMarkdownText("-\t tab"); got != "\\-\t tab" {
		t.Fatalf("tab-separated unordered marker was not escaped: %q", got)
	}
	if got := escapeMarkdownText("1.\tordered item"); got != "1\\.\tordered item" {
		t.Fatalf("tab-separated ordered marker was not escaped: %q", got)
	}
	if got := escapeMarkdownText("123"); got != "123" {
		t.Fatalf("digit-only text changed: %q", got)
	}
	for _, tc := range []struct {
		input string
		want  string
	}{
		{"", ""},
		{"\t- tab-indented bullet", "\u00a0- tab-indented bullet"},
		{"    indented code", "\u00a0   indented code"},
		{"    ", "\u00a0   "},
		{"   ", "   "},
		{"   \tindented code", "\u00a0  \tindented code"},
		{"   - indented bullet", "   \\- indented bullet"},
		{"\n\tindented code", "\u00a0\tindented code"},
	} {
		if got := escapeMarkdownText(tc.input); got != tc.want {
			t.Fatalf("leading Markdown indentation for %q: got %q, want %q", tc.input, got, tc.want)
		}
	}
	if got := escapeMarkdownText("\n- newline-indented bullet"); got != " \\- newline-indented bullet" {
		t.Fatalf("newline-flattened list marker was not escaped: %q", got)
	}
	for _, raw := range []string{"-item", ". period prefix", "--- heading", "1234567890. ten-digit text"} {
		if got := escapeMarkdownText(raw); got != raw {
			t.Fatalf("non-marker text %q changed: %q", raw, got)
		}
	}
	shortTitle := CreateLot(cross(cur), "-", "", 10, 1, 3600)
	if !strings.Contains(Render(strconv.Itoa(shortTitle)), "# \\-\n") {
		t.Fatal("single-character marker title should render without changing Markdown structure")
	}
}

func TestCreateRejectsInvalidInput(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "title required", func() { CreateLot(cross(cur), "  ", "", 0, 1, 1) })
	uassert.AbortsWithMessage(t, cur, "invalid auction parameters", func() { CreateLot(cross(cur), "x", "", -1, 1, 1) })
	uassert.AbortsWithMessage(t, cur, "invalid auction parameters", func() { CreateLot(cross(cur), "x", "", 0, 0, 1) })
	uassert.AbortsWithMessage(t, cur, "invalid auction parameters", func() { CreateLot(cross(cur), "x", "", 0, 1, 0) })
	uassert.AbortsWithMessage(t, cur, "auction duration overflow", func() { CreateLot(cross(cur), "x", "", 0, 1, int64(^uint64(0)>>1)) })
}

func TestBidRejectsMissingFunds(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "No funds", "", 10, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(0))
	uassert.AbortsWithMessage(t, cur, "bid must send ugnot", func() { Bid(cross(cur), id) })
}

func TestBidRejectsOtherDenominations(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Wrong denom", "", 10, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	mixed := chain.NewCoins(chain.NewCoin(ugnot, 10), chain.NewCoin("foo", 1))
	testing.SetOriginSend(mixed)
	uassert.AbortsWithMessage(t, cur, "bid must send only ugnot", func() { Bid(cross(cur), id) })
	if GetLot(id).HighestBid != 0 {
		t.Fatal("mixed-denomination transfer changed the auction")
	}
}

func TestOutbidRefundRejectsOverflow(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Refund overflow", "", 10, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id)
	pending[bidder1] = int64(^uint64(0) >> 1)
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(11))
	testing.IssueCoins(pkgAddr(), ugnotCoins(11))
	uassert.AbortsWithMessage(t, cur, "refund total overflow", func() { Bid(cross(cur), id) })
	if got := GetLot(id).HighestBidder; got != bidder1 {
		t.Fatalf("failed refund overflow changed highest bidder: got %s", got)
	}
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

func TestSettlePaysBidExactlyAtReserve(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Exact reserve", "", 10, 1, 3600)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(10))
	testing.IssueCoins(pkgAddr(), ugnotCoins(10))
	Bid(cross(cur), id)
	lots[id].EndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(seller))
	Settle(cross(cur), id)
	if GetLot(id).Status != statusSettled {
		t.Fatalf("bid exactly at reserve should settle, got %s", GetLot(id).Status)
	}
	if got := banker.NewReadonlyBanker().GetCoins(seller).AmountOf(ugnot); got != 10 {
		t.Fatalf("seller payout at exact reserve: got %d want 10", got)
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

func TestSealedBidCommitRevealSlashAndSettle(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed lot", "", 50, 100, 60, 300)
	if GetLot(id).AuctionType != auctionSealed {
		t.Fatal("auction type not stored")
	}
	if page := Render(strconv.Itoa(id)); !strings.Contains(page, "Fixed bidder deposit") || !strings.Contains(page, "bid amounts remain hidden") {
		t.Fatalf("sealed lot page must explain commit phase:\n%s", page)
	}
	if page := Render("catalog"); !strings.Contains(page, "| sealed-bid | open |") {
		t.Fatalf("catalog must identify sealed auction type:\n%s", page)
	}
	secret1, secret2 := "private-salt-one", "private-salt-two"
	hash1 := SealedBidCommitment(id, bidder1, 80, secret1)
	hash2 := SealedBidCommitment(id, bidder2, 70, secret2)
	hash3 := SealedBidCommitment(id, bidder3, 60, "private-salt-three")
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(100))
	testing.IssueCoins(pkgAddr(), ugnotCoins(100))
	CommitSealedBid(cross(cur), id, hash1)
	uassert.AbortsWithMessage(t, cur, "commitment already exists", func() { CommitSealedBid(cross(cur), id, hash1) })
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(100))
	testing.IssueCoins(pkgAddr(), ugnotCoins(100))
	CommitSealedBid(cross(cur), id, hash2)
	testing.SetRealm(testing.NewUserRealm(bidder3))
	testing.SetOriginSend(ugnotCoins(100))
	testing.IssueCoins(pkgAddr(), ugnotCoins(100))
	CommitSealedBid(cross(cur), id, hash3)
	uassert.AbortsWithMessage(t, cur, "commit phase still open", func() { RevealSealedBid(cross(cur), id, 70, secret2) })
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	if page := Render(strconv.Itoa(id)); !strings.Contains(page, "no valid reveals yet") || strings.Contains(page, "hidden during commit phase") {
		t.Fatalf("sealed lot page must update after commit phase, before reveals:\n%s", page)
	}
	testing.SetRealm(testing.NewUserRealm(bidder1))
	uassert.AbortsWithMessage(t, cur, "commitment mismatch", func() { RevealSealedBid(cross(cur), id, 80, "wrong-salt") })
	RevealSealedBid(cross(cur), id, 80, secret1)
	if page := Render(strconv.Itoa(id)); !strings.Contains(page, "80 ugnot (highest revealed) by `"+bidder1.String()+"`") {
		t.Fatalf("sealed lot page missing revealed high bid:\n%s", page)
	}
	if page := Render(strconv.Itoa(id)); strings.Contains(page, "Seller summary") {
		t.Fatalf("seller summary must wait until the reveal deadline:\n%s", page)
	}
	testing.SetRealm(testing.NewUserRealm(bidder2))
	RevealSealedBid(cross(cur), id, 70, secret2)
	uassert.AbortsWithMessage(t, cur, "already revealed", func() { RevealSealedBid(cross(cur), id, 80, secret1) })
	lots[id].RevealEndsAt = time.Now().Unix() + 60
	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "reveal phase still open", func() { SettleSealedLot(cross(cur), id) })
	lots[id].RevealEndsAt = time.Now().Unix() - 1
	page := Render(strconv.Itoa(id))
	if !strings.Contains(page, "## Seller summary") || !strings.Contains(page, "- Commitments: 3") || !strings.Contains(page, "- Revealed bids: 2") || !strings.Contains(page, "- Forfeited deposits: 1") {
		t.Fatalf("seller summary should count reveals and forfeits after the deadline:\n%s", page)
	}
	if strings.Index(page, "- Highest bid:") < 0 || strings.Index(page, "## Seller summary") < strings.Index(page, "- Highest bid:") {
		t.Fatalf("highest bid must appear before the seller summary section:\n%s", page)
	}
	// Bidder 3 deliberately never reveals; that fixed deposit is slashed to seller.
	SettleSealedLot(cross(cur), id)
	if GetLot(id).Status != statusSettled {
		t.Fatalf("expected settled, got %s", GetLot(id).Status)
	}
	if page := Render(strconv.Itoa(id)); !strings.Contains(page, "- Phase: complete") {
		t.Fatalf("settled sealed lot should show a completed phase:\n%s", page)
	}
	if PendingOf(bidder1) != 20 {
		t.Fatalf("winner excess deposit refund: got %d want 20", PendingOf(bidder1))
	}
	if PendingOf(bidder2) != 100 {
		t.Fatalf("revealed losing bidder deposit refund: got %d want 100", PendingOf(bidder2))
	}
	if PendingOf(bidder3) != 0 {
		t.Fatalf("unrevealed bidder must not receive refund")
	}
	bk := banker.NewBanker(banker.BankerTypeRealmSend, cur)
	if got := bk.GetCoins(seller).AmountOf(ugnot); got != 180 {
		t.Fatalf("seller proceeds (80 bid + 100 slash): got %d", got)
	}
	testing.SetRealm(testing.NewUserRealm(bidder1))
	Withdraw(cross(cur))
	if PendingOf(bidder1) != 0 {
		t.Fatal("winner refund remains pending")
	}
}

func TestSealedBidRejectsBadDepositAndCommitment(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed", "", 10, 20, 60, 300)
	uassert.AbortsWithMessage(t, cur, "seller cannot bid", func() {
		CommitSealedBid(cross(cur), id, SealedBidCommitment(id, seller, 10, "seller-salt"))
	})
	testing.SetRealm(testing.NewUserRealm(bidder1))
	uassert.AbortsWithMessage(t, cur, "invalid commitment", func() { CommitSealedBid(cross(cur), id, "not-a-hash") })
	testing.SetOriginSend(ugnotCoins(19))
	uassert.AbortsWithMessage(t, cur, "must send exact deposit", func() { CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder1, 10, "salt")) })
	uassert.AbortsWithMessage(t, cur, "invalid sealed auction parameters", func() { CreateSealedLot(cross(cur), "bad", "", 30, 20, 1, 1) })
	maxInt64 := int64(^uint64(0) >> 1)
	uassert.AbortsWithMessage(t, cur, "sealed auction duration overflow", func() {
		CreateSealedLot(cross(cur), "commit overflow", "", 10, 20, maxInt64, 300)
	})
	uassert.AbortsWithMessage(t, cur, "sealed auction duration overflow", func() {
		CreateSealedLot(cross(cur), "reveal overflow", "", 10, 20, 1, maxInt64)
	})
}

func TestEnglishOnlyOperationsCannotStrandSealedDeposits(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Protected sealed lot", "", 10, 20, 60, 300)
	secret := "protected-settlement-salt"
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder1, 15, secret))

	// The legacy English settlement path must not close the lot when commit
	// ends; bidders still need the full reveal window to recover their deposit.
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	lots[id].EndsAt = lots[id].CommitEndsAt
	testing.SetRealm(testing.NewUserRealm(seller))
	uassert.AbortsWithMessage(t, cur, "use sealed settlement for sealed-bid lots", func() {
		Settle(cross(cur), id)
	})
	uassert.AbortsWithMessage(t, cur, "sealed-bid lots cannot be cancelled", func() {
		Cancel(cross(cur), id)
	})
	if GetLot(id).Status != statusOpen || sealedBids[id][bidder1] == nil {
		t.Fatal("rejected English-only operation changed sealed auction state")
	}
	if got := banker.NewReadonlyBanker().GetCoins(pkgAddr()).AmountOf(ugnot); got != 20 {
		t.Fatalf("sealed deposit moved after rejected operation: %d", got)
	}
}

func TestSealedBidRejectsLateCommitAndInvalidRevealWithoutConsumingReveal(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed boundaries", "", 10, 20, 60, 300)
	hash := SealedBidCommitment(id, bidder1, 15, "boundary-salt")

	// A commit at or after the deadline cannot enter the sealed auction.
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	uassert.AbortsWithMessage(t, cur, "commit phase ended", func() { CommitSealedBid(cross(cur), id, hash) })
	if sealedBids[id][bidder2] != nil {
		t.Fatal("late commit was recorded")
	}

	// A valid commitment is retained after a bad amount or salt is attempted.
	lots[id].CommitEndsAt = time.Now().Unix() + 60
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	CommitSealedBid(cross(cur), id, hash)
	lots[id].CommitEndsAt = time.Now().Unix() - 2
	uassert.AbortsWithMessage(t, cur, "invalid revealed bid amount", func() { RevealSealedBid(cross(cur), id, 21, "boundary-salt") })
	uassert.AbortsWithMessage(t, cur, "commitment mismatch", func() { RevealSealedBid(cross(cur), id, 15, "wrong-salt") })
	if sealedBids[id][bidder1].Revealed {
		t.Fatal("invalid reveal consumed the commitment")
	}
	RevealSealedBid(cross(cur), id, 15, "boundary-salt")
	if !sealedBids[id][bidder1].Revealed || sealedBids[id][bidder1].Amount != 15 {
		t.Fatal("valid reveal was not accepted after rejected attempts")
	}
}

func TestSealedBidSaltHasByteLimit(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed salt limit", "", 10, 300, 60, 300)
	maxSalt := strings.Repeat("s", 256)
	commitment := SealedBidCommitment(id, bidder1, 15, maxSalt)

	// A 256-byte salt is accepted at the boundary and can be revealed.
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(300))
	testing.IssueCoins(pkgAddr(), ugnotCoins(300))
	CommitSealedBid(cross(cur), id, commitment)
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	tooLongSalt := strings.Repeat("s", 257)
	if got := catchPanic(func() { SealedBidCommitment(id, bidder1, 15, tooLongSalt) }); got != "sealed bid salt too long" {
		t.Fatalf("oversized commitment salt panic: got %v", got)
	}
	maxMultibyteSalt := strings.Repeat("é", 128)
	if commitment := SealedBidCommitment(id, bidder1, 15, maxMultibyteSalt); len(commitment) != 64 {
		t.Fatalf("256-byte multibyte salt produced an invalid commitment: %q", commitment)
	}
	tooLongMultibyteSalt := strings.Repeat("é", 129)
	if got := catchPanic(func() { SealedBidCommitment(id, bidder1, 15, tooLongMultibyteSalt) }); got != "sealed bid salt too long" {
		t.Fatalf("oversized multibyte salt panic: got %v", got)
	}
	uassert.AbortsWithMessage(t, cur, "sealed bid salt too long", func() {
		RevealSealedBid(cross(cur), id, 15, tooLongSalt)
	})
	if sealedBids[id][bidder1].Revealed {
		t.Fatal("oversized salt consumed the reveal")
	}
	RevealSealedBid(cross(cur), id, 15, maxSalt)
	if !sealedBids[id][bidder1].Revealed {
		t.Fatal("maximum-size salt was not accepted")
	}
}

func TestSealedBidAtReserveIsValid(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed reserve boundary", "", 10, 20, 60, 300)
	secret := "exact-reserve-salt"
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder1, 10, secret))
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	RevealSealedBid(cross(cur), id, 10, secret)
	if lot := GetLot(id); lot.HighestBid != 10 || lot.HighestBidder != bidder1 {
		t.Fatal("bid at reserve was not selected as the current high bid")
	}
	lots[id].RevealEndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(seller))
	SettleSealedLot(cross(cur), id)
	if got := banker.NewBanker(banker.BankerTypeRealmSend, cur).GetCoins(seller).AmountOf(ugnot); got != 10 {
		t.Fatalf("sealed seller payout at exact reserve: got %d want 10", got)
	}
	if PendingOf(bidder1) != 10 {
		t.Fatalf("sealed bidder refund at exact reserve: got %d want 10", PendingOf(bidder1))
	}
}

func TestSealedSettlementCannotPayTwice(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Settle once", "", 10, 20, 60, 300)
	secret := "single-settlement-salt"
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder1, 15, secret))
	lots[id].CommitEndsAt = time.Now().Unix() - 2
	RevealSealedBid(cross(cur), id, 15, secret)
	lots[id].RevealEndsAt = time.Now().Unix() - 1

	testing.SetRealm(testing.NewUserRealm(seller))
	SettleSealedLot(cross(cur), id)
	if got := banker.NewBanker(banker.BankerTypeRealmSend, cur).GetCoins(seller).AmountOf(ugnot); got != 15 {
		t.Fatalf("first settlement paid %d, want 15", got)
	}
	uassert.AbortsWithMessage(t, cur, "lot not open", func() { SettleSealedLot(cross(cur), id) })
	if got := banker.NewBanker(banker.BankerTypeRealmSend, cur).GetCoins(seller).AmountOf(ugnot); got != 15 {
		t.Fatalf("repeat settlement changed seller proceeds: %d", got)
	}
}

func TestSealedSettlementAllowsExactMaximumPayout(cur realm, t *testing.T) {
	defer resetTestState()
	maxInt64 := int64(^uint64(0) >> 1)
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Maximum payout", "", 1, 1, 60, 300)
	lots[id].RevealEndsAt = time.Now().Unix() - 1
	lots[id].HighestBid = maxInt64
	testing.IssueCoins(pkgAddr(), ugnotCoins(maxInt64))
	SettleSealedLot(cross(cur), id)
	if GetLot(id).Status != statusUnsold {
		t.Fatalf("lot without winner should be unsold, got %s", GetLot(id).Status)
	}
	if got := banker.NewReadonlyBanker().GetCoins(seller).AmountOf(ugnot); got != maxInt64 {
		t.Fatalf("maximum payout: got %d want %d", got, maxInt64)
	}
}

func TestSealedSettlementRejectsPayoutOverflowWithoutChangingState(cur realm, t *testing.T) {
	defer resetTestState()
	maxInt64 := int64(^uint64(0) >> 1)
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Payout overflow", "", 1, 1, 60, 300)
	lots[id].RevealEndsAt = time.Now().Unix() - 1
	lots[id].HighestBid = maxInt64
	sealedBids[id][bidder1] = &SealedBid{}
	testing.IssueCoins(pkgAddr(), ugnotCoins(maxInt64))
	uassert.AbortsWithMessage(t, cur, "settlement total overflow", func() {
		SettleSealedLot(cross(cur), id)
	})
	if GetLot(id).Status != statusOpen {
		t.Fatalf("overflowing settlement changed status to %s", GetLot(id).Status)
	}
	if got := banker.NewReadonlyBanker().GetCoins(seller).AmountOf(ugnot); got != 0 {
		t.Fatalf("overflowing settlement paid %d ugnot", got)
	}
}

func TestSealedBidTieBreakIsDeterministic(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Tied sealed lot", "", 10, 20, 60, 300)
	amount := int64(15)
	secret1, secret2 := "tie-salt-one", "tie-salt-two"

	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder1, amount, secret1))
	testing.SetRealm(testing.NewUserRealm(bidder2))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder2, amount, secret2))

	lots[id].CommitEndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(bidder1))
	RevealSealedBid(cross(cur), id, amount, secret1)
	testing.SetRealm(testing.NewUserRealm(bidder2))
	RevealSealedBid(cross(cur), id, amount, secret2)
	lots[id].RevealEndsAt = time.Now().Unix() - 1
	testing.SetRealm(testing.NewUserRealm(seller))
	SettleSealedLot(cross(cur), id)

	winner := bidder1
	loser := bidder2
	if bidder2.String() < bidder1.String() {
		winner, loser = bidder2, bidder1
	}
	if PendingOf(winner) != 5 || PendingOf(loser) != 20 {
		t.Fatalf("tie winner/refund mismatch: winner %s has %d, loser %s has %d", winner, PendingOf(winner), loser, PendingOf(loser))
	}
	if got := banker.NewBanker(banker.BankerTypeRealmSend, cur).GetCoins(seller).AmountOf(ugnot); got != amount {
		t.Fatalf("seller proceeds on tie: got %d want %d", got, amount)
	}
}

func TestBidRejectsSealedLot(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed", "", 100, 200, 60, 300)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(150))
	uassert.AbortsWithMessage(t, cur, "cannot place English bid on sealed-bid lot", func() { Bid(cross(cur), id) })
	if GetLot(id).HighestBid != 0 || len(bidHistory[id]) != 0 {
		t.Fatal("rejected bid changed the lot")
	}
}

func TestRenderEscapesHTMLDelimiters(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "<b>title</b>", "<i>description</i>", 1, 1, 60)
	if !strings.Contains(Render(""), "&lt;b&gt;title&lt;/b&gt;") ||
		!strings.Contains(Render(strconv.Itoa(id)), "&lt;i&gt;description&lt;/i&gt;") {
		t.Fatal("HTML delimiters were not encoded as text")
	}
}

func TestRenderEscapesTilde(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateLot(cross(cur), "Tool~test", "desc~with~tildes", 1, 1, 3600)
	catalog := Render("")
	detail := Render(strconv.Itoa(id))
	// Tilde must be escaped so it does not form markdown strikethrough
	// The catalog title and detail title/description must all be escaped.
	if !strings.Contains(catalog, `Tool\~test`) {
		t.Fatalf("catalog did not escape tilde in title:\n%s", catalog)
	}
	if !strings.Contains(detail, `\~test`) {
		t.Fatalf("detail did not escape tilde in title:\n%s", detail)
	}
	if !strings.Contains(detail, `\~with\~tildes`) {
		t.Fatalf("detail did not escape tildes in description:\n%s", detail)
	}
}

func TestLotTextByteLimits(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	title := strings.Repeat("é", 60)
	description := strings.Repeat("é", 1000)
	CreateLot(cross(cur), title, description, 1, 1, 60)
	CreateSealedLot(cross(cur), title, description, 1, 2, 60, 300)
	uassert.AbortsWithMessage(t, cur, "title too long", func() { CreateLot(cross(cur), title+"x", "", 1, 1, 60) })
	uassert.AbortsWithMessage(t, cur, "description too long", func() { CreateLot(cross(cur), title, description+"x", 1, 1, 60) })
	uassert.AbortsWithMessage(t, cur, "title too long", func() { CreateSealedLot(cross(cur), title+"x", "", 1, 2, 60, 300) })
	uassert.AbortsWithMessage(t, cur, "description too long", func() { CreateSealedLot(cross(cur), title, description+"x", 1, 2, 60, 300) })
	if nextID != 3 {
		t.Fatal("rejected text allocated a lot")
	}
}

func TestSealedSettlementPublishesWinner(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed", "", 10, 20, 60, 300)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(20))
	testing.IssueCoins(pkgAddr(), ugnotCoins(20))
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder1, 15, "winner"))
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	RevealSealedBid(cross(cur), id, 15, "winner")
	lots[id].RevealEndsAt = time.Now().Unix()
	SettleSealedLot(cross(cur), id)
	lot := GetLot(id)
	if lot.HighestBid != 15 || lot.HighestBidder != bidder1 {
		t.Fatal("settled lot does not publish its winner")
	}
}

func TestBelowReserveRevealRefundsDeposit(cur realm, t *testing.T) {
	defer resetTestState()
	testing.SetRealm(testing.NewUserRealm(seller))
	id := CreateSealedLot(cross(cur), "Sealed", "", 50, 100, 60, 300)
	testing.SetRealm(testing.NewUserRealm(bidder1))
	testing.SetOriginSend(ugnotCoins(100))
	testing.IssueCoins(pkgAddr(), ugnotCoins(100))
	CommitSealedBid(cross(cur), id, SealedBidCommitment(id, bidder1, 40, "below-reserve"))
	lots[id].CommitEndsAt = time.Now().Unix() - 1
	RevealSealedBid(cross(cur), id, 40, "below-reserve")
	lots[id].RevealEndsAt = time.Now().Unix()
	SettleSealedLot(cross(cur), id)
	if PendingOf(bidder1) != 100 || PendingOf(seller) != 0 || GetLot(id).HighestBid != 0 {
		t.Fatal("below-reserve reveal should refund the deposit without selecting a winner")
	}
}
