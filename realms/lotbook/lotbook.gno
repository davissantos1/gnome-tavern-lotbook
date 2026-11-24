package lotbook

import (
	"chain"
	"chain/banker"
	"chain/runtime/unsafe"
	"strconv"
	"strings"
	"time"
)

const ugnot = "ugnot"

// Anti-sniping extends an auction by two minutes when a bid lands in its last
// two minutes. Repeated late bids can extend it again.
const antiSnipeWindowSec int64 = 120
const antiSnipeExtensionSec int64 = 120

const (
	statusOpen      = "open"
	statusSettled   = "settled"
	statusUnsold    = "unsold"
	statusCancelled = "cancelled"
)

// Lot is a single English auction denominated in ugnot.
// The winning bid is escrowed in this realm until Settle or, if outbid, Withdraw.
type Lot struct {
	ID            int
	Seller        address
	Title         string
	Description   string
	Reserve       int64
	Increment     int64
	EndsAt        int64
	HighestBid    int64
	HighestBidder address
	Status        string
}

var (
	nextID  int
	lots    map[int]*Lot
	pending map[address]int64
)

func init() {
	nextID = 1
	lots = make(map[int]*Lot)
	pending = make(map[address]int64)
}

// requireUser checks a previous-realm snapshot. It must not take realm as
// its first argument, or it would be a crossing function and Previous()
// would be this realm rather than the user.
func requireUser(isUser bool, addr address) address {
	if !isUser {
		panic("must be called directly by a user (maketx call)")
	}
	return addr
}

func getLot(id int) *Lot {
	lot, ok := lots[id]
	if !ok {
		panic("lot not found")
	}
	return lot
}

// CreateLot opens an English auction. durationSec is counted from time.Now().
func CreateLot(cur realm, title, description string, reserve, increment, durationSec int64) int {
	prev := cur.Previous()
	_ = requireUser(prev.IsUserCall(), prev.Address())
	seller := prev.Address()
	title = strings.TrimSpace(title)
	if title == "" {
		panic("title required")
	}
	if reserve < 0 || increment <= 0 || durationSec <= 0 {
		panic("invalid auction parameters")
	}
	id := nextID
	nextID++
	lots[id] = &Lot{
		ID:          id,
		Seller:      seller,
		Title:       title,
		Description: strings.TrimSpace(description),
		Reserve:     reserve,
		Increment:   increment,
		EndsAt:      time.Now().Unix() + durationSec,
		Status:      statusOpen,
	}
	return id
}

// Bid places an English bid. Send the bid in ugnot with -send; the previous
// high bidder, if any, can recover the displaced bid with Withdraw.
func Bid(cur realm, lotID int) {
	prev := cur.Previous()
	caller := requireUser(prev.IsUserCall(), prev.Address())
	sent := unsafe.OriginSend().AmountOf(ugnot)
	lot := getLot(lotID)
	if lot.Status != statusOpen {
		panic("lot not open")
	}
	if time.Now().Unix() >= lot.EndsAt {
		panic("auction ended")
	}
	if caller == lot.Seller {
		panic("seller cannot bid")
	}
	if sent <= 0 {
		panic("bid must send ugnot")
	}
	minBid := lot.Reserve
	if lot.HighestBid > 0 {
		minBid = lot.HighestBid + lot.Increment
		if minBid <= lot.HighestBid {
			panic("bid increment overflow")
		}
	}
	if sent < minBid {
		panic("bid too low")
	}
	now := time.Now().Unix()
	if lot.EndsAt-now <= antiSnipeWindowSec {
		lot.EndsAt = now + antiSnipeExtensionSec
	}
	if lot.HighestBid > 0 && lot.HighestBidder != "" {
		pending[lot.HighestBidder] = pending[lot.HighestBidder] + lot.HighestBid
	}
	lot.HighestBid = sent
	lot.HighestBidder = caller
}

// Withdraw pays out accumulated refunds (outbid bids, or an unsold high bid).
func Withdraw(cur realm) {
	prev := cur.Previous()
	caller := requireUser(prev.IsUserCall(), prev.Address())
	amt := pending[caller]
	if amt <= 0 {
		panic("nothing to withdraw")
	}
	pending[caller] = 0
	bk := banker.NewBanker(banker.BankerTypeRealmSend, cur)
	bk.SendCoins(cur.Address(), caller, chain.NewCoins(chain.NewCoin(ugnot, amt)))
}

// Settle closes a lot after EndsAt. If the reserve was met, the seller is paid;
// otherwise the high bid is moved to pending withdrawals.
func Settle(cur realm, lotID int) {
	prev := cur.Previous()
	_ = requireUser(prev.IsUserCall(), prev.Address())
	lot := getLot(lotID)
	if lot.Status != statusOpen {
		panic("lot not open")
	}
	if time.Now().Unix() < lot.EndsAt {
		panic("auction still open")
	}
	if lot.HighestBid > 0 && lot.HighestBidder != "" && lot.HighestBid >= lot.Reserve {
		lot.Status = statusSettled
		bk := banker.NewBanker(banker.BankerTypeRealmSend, cur)
		bk.SendCoins(cur.Address(), lot.Seller, chain.NewCoins(chain.NewCoin(ugnot, lot.HighestBid)))
		return
	}
	if lot.HighestBid > 0 && lot.HighestBidder != "" {
		pending[lot.HighestBidder] = pending[lot.HighestBidder] + lot.HighestBid
	}
	lot.Status = statusUnsold
}

// Cancel lets the seller withdraw a lot that still has no bids.
func Cancel(cur realm, lotID int) {
	prev := cur.Previous()
	caller := requireUser(prev.IsUserCall(), prev.Address())
	lot := getLot(lotID)
	if lot.Status != statusOpen {
		panic("lot not open")
	}
	if caller != lot.Seller {
		panic("only the seller can cancel")
	}
	if lot.HighestBid > 0 {
		panic("cannot cancel after a bid")
	}
	lot.Status = statusCancelled
}

// PendingOf is a read-only helper for tests and Render.
func PendingOf(addr address) int64 {
	return pending[addr]
}

// GetLot returns a copy of the lot, or panics if it does not exist.
func GetLot(id int) Lot {
	lot := getLot(id)
	return *lot
}

func formatUgnot(amount int64) string {
	return strconv.FormatInt(amount, 10) + " ugnot"
}

func formatTime(ts int64) string {
	return time.Unix(ts, 0).UTC().Format(time.RFC3339)
}

// Render is the gnoweb page: catalog at "/", lot detail at "/1" or "/lot/1".
func Render(path string) string {
	path = strings.Trim(path, "/")
	if path == "" || path == "catalog" {
		return renderCatalog()
	}
	if strings.HasPrefix(path, "lot/") {
		path = strings.TrimPrefix(path, "lot/")
	}
	id, err := strconv.Atoi(path)
	if err != nil {
		return "Lotbook: unknown path."
	}
	lot, ok := lots[id]
	if !ok {
		return "Lotbook: lot not found."
	}
	return renderLot(lot)
}

func renderCatalog() string {
	var b strings.Builder
	b.WriteString("# Lotbook\n\n")
	b.WriteString("On-chain English auctions, settled in ugnot. Open a lot, bid, withdraw if outbid, and settle after the clock.\n\n")
	if nextID == 1 {
		b.WriteString("_No lots yet._\n")
		return b.String()
	}
	b.WriteString("| ID | Title | Status | Reserve | High bid | Ends (UTC) |\n")
	b.WriteString("| --- | --- | --- | --- | --- | --- |\n")
	for id := 1; id < nextID; id++ {
		lot := lots[id]
		if lot == nil {
			continue
		}
		b.WriteString("| [")
		b.WriteString(strconv.Itoa(lot.ID))
		b.WriteString("](/lot/")
		b.WriteString(strconv.Itoa(lot.ID))
		b.WriteString(") | ")
		b.WriteString(lot.Title)
		b.WriteString(" | ")
		b.WriteString(lot.Status)
		b.WriteString(" | ")
		b.WriteString(formatUgnot(lot.Reserve))
		b.WriteString(" | ")
		if lot.HighestBid > 0 {
			b.WriteString(formatUgnot(lot.HighestBid))
		} else {
			b.WriteString("—")
		}
		b.WriteString(" | ")
		b.WriteString(formatTime(lot.EndsAt))
		b.WriteString(" |\n")
	}
	return b.String()
}

func renderLot(lot *Lot) string {
	var b strings.Builder
	b.WriteString("# ")
	b.WriteString(lot.Title)
	b.WriteString("\n\n")
	if lot.Description != "" {
		b.WriteString(lot.Description)
		b.WriteString("\n\n")
	}
	b.WriteString("- ID: ")
	b.WriteString(strconv.Itoa(lot.ID))
	b.WriteString("\n- Seller: `")
	b.WriteString(lot.Seller.String())
	b.WriteString("`\n- Status: ")
	b.WriteString(lot.Status)
	b.WriteString("\n- Reserve: ")
	b.WriteString(formatUgnot(lot.Reserve))
	b.WriteString("\n- Increment: ")
	b.WriteString(formatUgnot(lot.Increment))
	b.WriteString("\n- Ends: ")
	b.WriteString(formatTime(lot.EndsAt))
	b.WriteString("\n- Highest bid: ")
	if lot.HighestBid > 0 {
		b.WriteString(formatUgnot(lot.HighestBid))
		b.WriteString(" by `")
		b.WriteString(lot.HighestBidder.String())
		b.WriteString("`")
	} else {
		b.WriteString("none yet")
	}
	b.WriteString("\n\n[Back to catalog](/)\n")
	return b.String()
}
