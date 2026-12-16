package lotbook

import (
	"chain"
	"chain/banker"
	"chain/runtime/unsafe"
	"crypto/sha256"
	"encoding/hex"
	"strconv"
	"strings"
	"time"
)

const ugnot = "ugnot"

// Anti-sniping extends an auction by two minutes when a bid lands in its last
// two minutes. Repeated late bids can extend it again.
const antiSnipeWindowSec int64 = 120
const antiSnipeExtensionSec int64 = 120
const minimumSealedRevealDurationSec int64 = 300
const maxSealedBidSaltBytes = 256
const maxRenderPathBytes = 32

const historyWindow = 128
const catalogPageSize = 50

const (
	statusOpen      = "open"
	statusSettled   = "settled"
	statusUnsold    = "unsold"
	statusCancelled = "cancelled"
	auctionEnglish  = "english"
	auctionSealed   = "sealed-bid"
)

// Lot is an auction denominated in ugnot.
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
	AuctionType   string
	CommitEndsAt  int64
	RevealEndsAt  int64
	Deposit       int64
	RevealedCount int
}

type SealedBid struct {
	Commitment string
	Revealed   bool
	Amount     int64
}

// BidRecord is the public history for English bids. Sealed bids are never
// recorded here because doing so would reveal bidder activity before commit.
type BidRecord struct {
	Bidder address
	Amount int64
	At     int64
}

var (
	realmPath  string
	nextID     int
	lots       map[int]*Lot
	pending    map[address]int64
	sealedBids map[int]map[address]*SealedBid
	bidHistory map[int][]BidRecord
)

func init() {
	realmPath = strings.TrimPrefix(unsafe.CurrentRealm().PkgPath(), "gno.land")
	nextID = 1
	lots = make(map[int]*Lot)
	pending = make(map[address]int64)
	sealedBids = make(map[int]map[address]*SealedBid)
	bidHistory = make(map[int][]BidRecord)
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

func addPending(addr address, amount int64) {
	if amount <= 0 {
		return
	}
	maxInt64 := int64(^uint64(0) >> 1)
	if pending[addr] > maxInt64-amount {
		panic("refund total overflow")
	}
	pending[addr] += amount
}

// Bound stored text and the rendering work attributable to a single lot.
func validateLotText(title, description string) {
	if strings.TrimSpace(title) == "" {
		panic("title required")
	}
	if len(title) > 120 {
		panic("title too long")
	}
	if len(description) > 2000 {
		panic("description too long")
	}
}

func checkedDeadline(now, durationSec int64) (int64, bool) {
	maxInt64 := int64(^uint64(0) >> 1)
	if durationSec > maxInt64-now {
		return 0, false
	}
	return now + durationSec, true
}

func withinAntiSnipeWindow(now, endsAt int64) bool {
	return endsAt > now && endsAt-now <= antiSnipeWindowSec
}

func antiSnipeExtensionDeadline(now int64) int64 {
	endsAt, valid := checkedDeadline(now, antiSnipeExtensionSec)
	if !valid {
		panic("auction extension overflow")
	}
	return endsAt
}

// CreateLot opens an English auction. durationSec is counted from time.Now().
func CreateLot(cur realm, title, description string, reserve, increment, durationSec int64) int {
	prev := cur.Previous()
	_ = requireUser(prev.IsUserCall(), prev.Address())
	seller := prev.Address()
	validateLotText(title, description)
	title = strings.TrimSpace(title)
	if reserve < 0 || increment <= 0 || durationSec <= 0 {
		panic("invalid auction parameters")
	}
	now := time.Now().Unix()
	endsAt, valid := checkedDeadline(now, durationSec)
	if !valid {
		panic("auction duration overflow")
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
		EndsAt:      endsAt,
		Status:      statusOpen,
		AuctionType: auctionEnglish,
	}
	return id
}

// CreateSealedLot opens a commit-reveal auction. Every bidder escrows the same
// published deposit, so the transfer amount does not disclose their bid.
func CreateSealedLot(cur realm, title, description string, reserve, deposit, commitDurationSec, revealDurationSec int64) int {
	prev := cur.Previous()
	_ = requireUser(prev.IsUserCall(), prev.Address())
	validateLotText(title, description)
	title = strings.TrimSpace(title)
	if reserve <= 0 || deposit < reserve || commitDurationSec <= 0 || revealDurationSec < minimumSealedRevealDurationSec {
		panic("invalid sealed auction parameters")
	}
	now := time.Now().Unix()
	commitEndsAt, valid := checkedDeadline(now, commitDurationSec)
	if !valid {
		panic("sealed auction duration overflow")
	}
	revealEndsAt, valid := checkedDeadline(commitEndsAt, revealDurationSec)
	if !valid {
		panic("sealed auction duration overflow")
	}
	id := nextID
	nextID++
	lots[id] = &Lot{ID: id, Seller: prev.Address(), Title: title, Description: strings.TrimSpace(description), Reserve: reserve, Increment: 1, EndsAt: commitEndsAt, CommitEndsAt: commitEndsAt, RevealEndsAt: revealEndsAt, Deposit: deposit, Status: statusOpen, AuctionType: auctionSealed}
	sealedBids[id] = make(map[address]*SealedBid)
	return id
}

// SealedBidCommitment returns the SHA-256 commitment expected by CommitSealedBid.
// Keep the salt secret, unique, and high-entropy; salts are limited to 256 bytes.
func SealedBidCommitment(lotID int, bidder address, amount int64, salt string) string {
	if amount <= 0 || strings.TrimSpace(salt) == "" {
		panic("invalid sealed bid")
	}
	if len(salt) > maxSealedBidSaltBytes {
		panic("sealed bid salt too long")
	}
	preimage := "lotbook-sealed-v1|" + strconv.Itoa(lotID) + "|" + bidder.String() + "|" + strconv.FormatInt(amount, 10) + "|" + salt
	digest := sha256.Sum256([]byte(preimage))
	return hex.EncodeToString(digest[:])
}

// CommitSealedBid escrows the lot's fixed deposit and records one commitment.
func CommitSealedBid(cur realm, lotID int, commitment string) {
	prev := cur.Previous()
	caller := requireUser(prev.IsUserCall(), prev.Address())
	lot := getLot(lotID)
	if lot.AuctionType != auctionSealed {
		panic("not a sealed-bid lot")
	}
	if lot.Status != statusOpen || time.Now().Unix() >= lot.CommitEndsAt {
		panic("commit phase ended")
	}
	if caller == lot.Seller {
		panic("seller cannot bid")
	}
	if len(commitment) != 64 {
		panic("invalid commitment")
	}
	for _, ch := range commitment {
		if !(ch >= '0' && ch <= '9') && !(ch >= 'a' && ch <= 'f') {
			panic("invalid commitment")
		}
	}
	sentCoins := unsafe.OriginSend()
	if sentCoins.AmountOf(ugnot) != lot.Deposit || sentCoins.String() != chain.NewCoins(chain.NewCoin(ugnot, lot.Deposit)).String() {
		panic("must send exact deposit")
	}
	if sealedBids[lotID][caller] != nil {
		panic("commitment already exists")
	}
	sealedBids[lotID][caller] = &SealedBid{Commitment: commitment}
}

// RevealSealedBid reveals a committed amount during the reveal window.
func RevealSealedBid(cur realm, lotID int, amount int64, salt string) {
	prev := cur.Previous()
	caller := requireUser(prev.IsUserCall(), prev.Address())
	lot := getLot(lotID)
	if lot.AuctionType != auctionSealed {
		panic("not a sealed-bid lot")
	}
	now := time.Now().Unix()
	if now < lot.CommitEndsAt {
		panic("commit phase still open")
	}
	if now >= lot.RevealEndsAt {
		panic("reveal phase ended")
	}
	entry := sealedBids[lotID][caller]
	if entry == nil {
		panic("no commitment")
	}
	if entry.Revealed {
		panic("already revealed")
	}
	if amount <= 0 || amount > lot.Deposit {
		panic("invalid revealed bid amount")
	}
	if SealedBidCommitment(lotID, caller, amount, salt) != entry.Commitment {
		panic("commitment mismatch")
	}
	if amount >= lot.Reserve && (amount > lot.HighestBid || (amount == lot.HighestBid && caller.String() < lot.HighestBidder.String())) {
		if lot.HighestBidder != "" {
			addPending(lot.HighestBidder, lot.Deposit)
		}
		lot.HighestBid = amount
		lot.HighestBidder = caller
	} else {
		addPending(caller, lot.Deposit)
	}
	entry.Revealed = true
	entry.Amount = amount
	lot.RevealedCount++
}

// SettleSealedLot credits the winner's change and pays the seller the winning
// bid and the deposits forfeited by bidders who did not reveal.
func SettleSealedLot(cur realm, lotID int) {
	prev := cur.Previous()
	_ = requireUser(prev.IsUserCall(), prev.Address())
	lot := getLot(lotID)
	if lot.AuctionType != auctionSealed {
		panic("not a sealed-bid lot")
	}
	if lot.Status != statusOpen {
		panic("lot not open")
	}
	if time.Now().Unix() < lot.RevealEndsAt {
		panic("reveal phase still open")
	}
	unrevealed := int64(len(sealedBids[lotID]) - lot.RevealedCount)
	maxInt64 := int64(^uint64(0) >> 1)
	if unrevealed > maxInt64/lot.Deposit {
		panic("slash total overflow")
	}
	slashTotal := lot.Deposit * unrevealed
	if lot.HighestBid > maxInt64-slashTotal {
		panic("settlement total overflow")
	}
	if lot.HighestBidder != "" {
		addPending(lot.HighestBidder, lot.Deposit-lot.HighestBid)
		lot.Status = statusSettled
	} else {
		lot.Status = statusUnsold
	}
	payout := slashTotal + lot.HighestBid
	if payout > 0 {
		bk := banker.NewBanker(banker.BankerTypeRealmSend, cur)
		bk.SendCoins(cur.Address(), lot.Seller, chain.NewCoins(chain.NewCoin(ugnot, payout)))
	}
}

// Bid places an English bid. Send the bid in ugnot with -send; the previous
// high bidder, if any, can recover the displaced bid with Withdraw.
func Bid(cur realm, lotID int) {
	prev := cur.Previous()
	caller := requireUser(prev.IsUserCall(), prev.Address())
	sentCoins := unsafe.OriginSend()
	sent := sentCoins.AmountOf(ugnot)
	lot := getLot(lotID)
	if lot.AuctionType != auctionEnglish {
		panic("cannot place English bid on sealed-bid lot")
	}
	if lot.Status != statusOpen {
		panic("lot not open")
	}
	if time.Now().Unix() >= lot.EndsAt {
		panic("auction ended")
	}
	if caller == lot.Seller {
		panic("seller cannot bid")
	}
	if sentCoins.String() != chain.NewCoins(chain.NewCoin(ugnot, sent)).String() {
		panic("bid must send only ugnot")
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
	if withinAntiSnipeWindow(now, lot.EndsAt) {
		lot.EndsAt = antiSnipeExtensionDeadline(now)
	}
	if lot.HighestBid > 0 && lot.HighestBidder != "" {
		addPending(lot.HighestBidder, lot.HighestBid)
	}
	lot.HighestBid = sent
	lot.HighestBidder = caller
	history := bidHistory[lotID]
	// Keep only the most recent historyWindow bids; never reject a bid because
	// the history is full - simply drop the oldest entries to stay within bounds.
	if len(history) >= historyWindow {
		history = history[1:]
	}
	bidHistory[lotID] = append(history, BidRecord{Bidder: caller, Amount: sent, At: now})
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
	if lot.AuctionType != auctionEnglish {
		panic("use sealed settlement for sealed-bid lots")
	}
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
		addPending(lot.HighestBidder, lot.HighestBid)
	}
	lot.Status = statusUnsold
}

// Cancel lets the seller withdraw a lot that still has no bids.
func Cancel(cur realm, lotID int) {
	prev := cur.Previous()
	caller := requireUser(prev.IsUserCall(), prev.Address())
	lot := getLot(lotID)
	if lot.AuctionType != auctionEnglish {
		panic("sealed-bid lots cannot be cancelled")
	}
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

// escapeMarkdownText keeps user supplied lot text from changing the structure
// of gnoweb pages (for example, forging links or adding catalog rows).
func escapeMarkdownText(value string) string {
	escaped := strings.NewReplacer(
		"\r", " ",
		"\n", " ",
		"\\", "\\\\",
		"`", "\\`",
		"*", "\\*",
		"_", "\\_",
		"[", "\\[",
		"]", "\\]",
		"(", "\\(",
		")", "\\)",
		"#", "\\#",
		"&", "&amp;",
		"<", "&lt;",
		">", "&gt;",
		"|", "\\|",
		"~", "\\~",
		"@", "\\@",
		"$", "\\$",
	).Replace(value)
	return escapeLeadingBlockMarker(escapeLeadingIndent(escaped))
}

func escapeLeadingIndent(value string) string {
	columns := 0
	for i := 0; i < len(value); i++ {
		switch value[i] {
		case ' ':
			columns++
		case '\t':
			columns += 4 - columns%4
		default:
			if columns >= 4 {
				return "\u00a0" + value[1:]
			}
			return value
		}
	}
	if columns >= 4 {
		return "\u00a0" + value[1:]
	}
	return value
}

func escapeLeadingBlockMarker(value string) string {
	trimmed := strings.TrimLeft(value, " \t")
	start := len(value) - len(trimmed)
	if len(trimmed) == 1 && (trimmed[0] == '-' || trimmed[0] == '+') {
		return value[:start] + "\\" + value[start:]
	}
	if len(trimmed) >= 2 && (trimmed[0] == '-' || trimmed[0] == '+') && (trimmed[1] == ' ' || trimmed[1] == '\t') {
		return value[:start] + "\\" + value[start:]
	}
	if strings.Count(trimmed, "-") >= 3 && strings.Trim(trimmed, " \t-") == "" {
		return value[:start] + "\\" + value[start:]
	}
	digits := 0
	for digits < len(trimmed) && trimmed[digits] >= '0' && trimmed[digits] <= '9' {
		digits++
	}
	if digits > 0 && digits <= 9 && digits < len(trimmed) && trimmed[digits] == '.' {
		if digits+1 == len(trimmed) || trimmed[digits+1] == ' ' || trimmed[digits+1] == '\t' {
			marker := start + digits
			return value[:marker] + "\\" + value[marker:]
		}
	}
	return value
}

// Render serves the catalog, older catalog pages, and lot details.
func Render(path string) string {
	if len(path) > maxRenderPathBytes {
		return "Lotbook: invalid path."
	}
	path = strings.Trim(path, "/")
	if path == "" || path == "catalog" {
		return renderCatalog(1)
	}
	if strings.HasPrefix(path, "page/") {
		page, err := strconv.Atoi(strings.TrimPrefix(path, "page/"))
		if err != nil || page < 1 {
			return "Lotbook: invalid catalog page."
		}
		return renderCatalog(page)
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

func renderCatalog(page int) string {
	lastID := nextID - 1
	if page > 1 && (lastID == 0 || page-1 > (lastID-1)/catalogPageSize) {
		return "Lotbook: catalog page not found."
	}
	start := lastID - (page-1)*catalogPageSize
	var b strings.Builder
	b.WriteString("# Lotbook\n\n")
	b.WriteString("On-chain auctions in ugnot: English bidding or sealed commit-reveal. Open a lot, follow its rules, and withdraw available refunds.\n\n")
	if nextID == 1 {
		b.WriteString("_No lots yet._\n")
		return b.String()
	}
	b.WriteString("| ID | Title | Auction | Status | Reserve | High bid | Deadlines (UTC) |\n")
	b.WriteString("| --- | --- | --- | --- | --- | --- | --- |\n")
	for id := start; id > 0 && start-id < catalogPageSize; id-- {
		lot := lots[id]
		if lot == nil {
			continue
		}
		b.WriteString("| [")
		b.WriteString(strconv.Itoa(lot.ID))
		b.WriteString("](")
		b.WriteString(realmPath)
		b.WriteString(":lot/")
		b.WriteString(strconv.Itoa(lot.ID))
		b.WriteString(") | ")
		b.WriteString(escapeMarkdownText(lot.Title))
		b.WriteString(" | ")
		b.WriteString(lot.AuctionType)
		b.WriteString(" | ")
		b.WriteString(lot.Status)
		b.WriteString(" | ")
		b.WriteString(formatUgnot(lot.Reserve))
		b.WriteString(" | ")
		if lot.HighestBid > 0 { // sealed bids stay at zero until the first reveal
			b.WriteString(formatUgnot(lot.HighestBid))
		} else {
			b.WriteString("—")
		}
		b.WriteString(" | ")
		if lot.AuctionType == auctionSealed {
			b.WriteString("commit ")
			b.WriteString(formatTime(lot.CommitEndsAt))
			b.WriteString("; reveal ends ")
			b.WriteString(formatTime(lot.RevealEndsAt))
		} else {
			b.WriteString(formatTime(lot.EndsAt))
		}
		b.WriteString(" |\n")
	}
	if start > catalogPageSize {
		b.WriteString("\n[next page](" + realmPath + ":page/" + strconv.Itoa(page+1) + ")\n")
	}
	return b.String()
}

func renderLot(lot *Lot) string {
	var b strings.Builder
	b.WriteString("# ")
	b.WriteString(escapeMarkdownText(lot.Title))
	b.WriteString("\n\n")
	if lot.Description != "" {
		b.WriteString(escapeMarkdownText(lot.Description))
		b.WriteString("\n\n")
	}
	b.WriteString("- ID: ")
	b.WriteString(strconv.Itoa(lot.ID))
	b.WriteString("\n- Seller: `")
	b.WriteString(lot.Seller.String())
	b.WriteString("`\n- Status: ")
	b.WriteString(lot.Status)
	b.WriteString("\n- Auction type: ")
	b.WriteString(lot.AuctionType)
	b.WriteString("\n- Reserve: ")
	b.WriteString(formatUgnot(lot.Reserve))
	if lot.AuctionType == auctionSealed {
		b.WriteString("\n- Commit deadline: ")
		b.WriteString(formatTime(lot.CommitEndsAt))
		b.WriteString("\n- Reveal deadline: ")
		b.WriteString(formatTime(lot.RevealEndsAt))
	} else {
		b.WriteString("\n- Increment: ")
		b.WriteString(formatUgnot(lot.Increment))
		b.WriteString("\n- Ends: ")
		b.WriteString(formatTime(lot.EndsAt))
	}
	if lot.AuctionType == auctionSealed {
		b.WriteString("\n- Fixed bidder deposit: ")
		b.WriteString(formatUgnot(lot.Deposit))
		b.WriteString("\n- Rule: unrevealed deposits are forfeited to the seller; revealed non-winners, including bids below reserve, can withdraw their deposit.")
		if lot.Status != statusOpen {
			b.WriteString("\n- Phase: complete")
		} else if time.Now().Unix() < lot.CommitEndsAt {
			b.WriteString("\n- Phase: commit (bid amounts remain hidden)")
		} else if time.Now().Unix() < lot.RevealEndsAt {
			b.WriteString("\n- Phase: reveal")
		} else {
			b.WriteString("\n- Phase: settlement")
		}
	}
	b.WriteString("\n- Highest bid: ")
	if lot.AuctionType == auctionSealed {
		if time.Now().Unix() < lot.CommitEndsAt {
			b.WriteString("hidden during commit phase")
		} else if lot.HighestBid > 0 {
			b.WriteString(formatUgnot(lot.HighestBid))
			b.WriteString(" (highest revealed) by `")
			b.WriteString(lot.HighestBidder.String())
			b.WriteString("`")
		} else {
			b.WriteString("no valid reveals yet")
		}
	} else if lot.HighestBid > 0 {
		b.WriteString(formatUgnot(lot.HighestBid))
		b.WriteString(" by `")
		b.WriteString(lot.HighestBidder.String())
		b.WriteString("`")
	} else {
		b.WriteString("none yet")
	}
	if lot.AuctionType == auctionSealed && time.Now().Unix() >= lot.RevealEndsAt {
		committedCount := len(sealedBids[lot.ID])
		b.WriteString("\n\n## Seller summary")
		b.WriteString("\n- Commitments: ")
		b.WriteString(strconv.Itoa(committedCount))
		b.WriteString("\n- Revealed bids: ")
		b.WriteString(strconv.Itoa(lot.RevealedCount))
		b.WriteString("\n- Forfeited deposits: ")
		b.WriteString(strconv.Itoa(committedCount - lot.RevealedCount))
	}
	if lot.AuctionType == auctionEnglish {
		bids := bidHistory[lot.ID]
		if len(bids) > 0 {
			b.WriteString("\n\n## Bid history\n\nShowing the latest " + strconv.Itoa(historyWindow) + " bids.\n\n| Time (UTC) | Bidder | Amount |\n| --- | --- | --- |\n")
			for _, bid := range bids {
				b.WriteString("| ")
				b.WriteString(formatTime(bid.At))
				b.WriteString(" | `")
				b.WriteString(bid.Bidder.String())
				b.WriteString("` | ")
				b.WriteString(formatUgnot(bid.Amount))
				b.WriteString(" |\n")
			}
		}
	}
	b.WriteString("\n\n[Back to catalog](" + realmPath + ")\n")
	return b.String()
}
