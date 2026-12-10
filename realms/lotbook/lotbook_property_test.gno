package lotbook

import (
	"strconv"
	"testing"
	"time"
)

// Deterministic pseudo-random walk over every state-changing entry point.
// Invariant: the realm always holds at least what it owes, and once every lot
// is closed and every refund withdrawn it holds nothing.
type walker struct{ state uint64 }

func (w *walker) next(n int) int {
	w.state = w.state*6364136223846793005 + 1442695040888963407
	return int((w.state >> 33) % uint64(n))
}

func owed() int64 {
	var total int64
	for _, user := range []address{seller, bidder1, bidder2, bidder3} {
		total += pending[user]
	}
	return total
}

func TestFundsAreConservedAcrossRandomHistories(cur realm, t *testing.T) {
	users := []address{bidder1, bidder2, bidder3}
	for seed := 1; seed <= 12; seed++ {
		resetTestState()
		startRealm := balanceOf(pkgAddr())
		w := &walker{state: uint64(seed) * 2654435761}
		amounts := make(map[string]int64)
		testing.SetRealm(testing.NewUserRealm(seller))
		english := CreateLot(cross(cur), "english", "", int64(1+w.next(20)), int64(1+w.next(5)), 3600)
		sealed := CreateSealedLot(cross(cur), "sealed", "", 10, 50, 3600, 3600)
		for step := 0; step < 40; step++ {
			user := users[w.next(len(users))]
			testing.SetRealm(testing.NewUserRealm(user))
			switch w.next(4) {
			case 0:
				lot := lots[english]
				amount := lot.Reserve
				if lot.HighestBid > 0 {
					amount = lot.HighestBid + lot.Increment
				}
				amount += int64(w.next(10))
				sendAs(user, amount)
				Bid(cross(cur), english)
			case 1:
				if pending[user] > 0 {
					Withdraw(cross(cur))
				}
			case 2:
				if sealedBids[sealed][user] == nil && lots[sealed].CommitEndsAt > time.Now().Unix() {
					amount := int64(1 + w.next(50))
					amounts[user.String()] = amount
					sendAs(user, 50)
					CommitSealedBid(cross(cur), sealed, SealedBidCommitment(sealed, user, amount, "s"))
				}
			case 3:
				if step > 20 && lots[sealed].Status == statusOpen {
					lots[sealed].CommitEndsAt = time.Now().Unix() - 1
					entry := sealedBids[sealed][user]
					if entry != nil && !entry.Revealed {
						RevealSealedBid(cross(cur), sealed, amounts[user.String()], "s")
					}
				}
			}
			if held := balanceOf(pkgAddr()) - startRealm; held < owed() {
				t.Fatalf("seed %d step %d: holds %d owes %d", seed, step, held, owed())
			}
		}
		lots[english].EndsAt = time.Now().Unix() - 1
		lots[sealed].CommitEndsAt = time.Now().Unix() - 1
		lots[sealed].RevealEndsAt = time.Now().Unix() - 1
		testing.SetRealm(testing.NewUserRealm(seller))
		Settle(cross(cur), english)
		SettleSealedLot(cross(cur), sealed)
		for _, user := range users {
			if pending[user] > 0 {
				testing.SetRealm(testing.NewUserRealm(user))
				Withdraw(cross(cur))
			}
		}
		if left := balanceOf(pkgAddr()) - startRealm; left != 0 {
			t.Fatalf("seed " + strconv.Itoa(seed) + ": realm kept " + strconv.FormatInt(left, 10))
		}
	}
	resetTestState()
}
