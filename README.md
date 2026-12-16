# Lotbook

Lotbook is an on-chain auction house built for the [Gnome Tavern](https://dorahacks.io/hackathon/gnome-tavern) hackathon on Gno.land. It supports English auctions with a reserve and minimum increment, plus sealed-bid auctions using commit-reveal. The project name does not use the disallowed `Gno` prefix.

The realm renders a Markdown catalog and lot detail pages in gnoweb. Lot titles and descriptions are limited to 120 and 2,000 input bytes, respectively. The catalog labels each lot as `english` or `sealed-bid`, so bidders can identify its rules before opening it. The catalog shows 50 lots per page, newest first. Follow the next page link to see older lots. The catalog's `Deadlines (UTC)` column shows the single closing time for English lots and `commit <timestamp>; reveal ends <timestamp>` for sealed-bid lots. English auctions keep and display the latest 128 bids with UTC time, bidder address, and amount. Each new bid beyond that window replaces the oldest record. Sealed bids stay hidden during the commit phase; the page reports the highest valid reveal once the reveal phase begins, or says no valid reveals have arrived yet. After the reveal deadline, the lot page adds a seller summary with commitment, reveal, and forfeiture counts. After settlement or cancellation, the sealed phase label changes to `complete` instead of continuing to imply that settlement is pending.

English bids accept only `ugnot`, so a mistaken multi-denomination transfer cannot leave an unrelated token trapped in the realm. Auction deadline creation and refund credits use checked `int64` arithmetic and abort before values can wrap.

User-supplied lot titles and descriptions are escaped before Markdown rendering. Markdown punctuation, including tildes, is escaped, and line breaks are flattened to prevent text from forging catalog columns, headings, or links in gnoweb.

## Design decisions

- **Refunds are pull-based.** Outbid bidders receive a credit and call `Withdraw` when ready. This keeps a new bid from making external payment calls and lets one withdrawal collect credits from multiple lots.
- **The sealed deposit is fixed and public.** Each bidder escrows the same amount, while the bid and salt stay off-chain until reveal. A valid revealed bid cannot exceed the deposit. A positive bid below reserve can be revealed and refunded, but cannot win. Bidders receive a full withdrawal credit as soon as they reveal a losing bid or a later reveal displaces them. At settlement, the seller receives the winning bid and the winner receives a withdrawal credit for the unused deposit. A missing reveal forfeits the deposit.
- **Deadlines use chain time.** English lots use `EndsAt`; sealed lots have separate commit and reveal deadlines. An accepted English bid with 120 seconds or less remaining resets `EndsAt` to 120 seconds after that bid's chain time. Settlement is permissionless after the relevant deadline.
- **Pages are read-only views.** `Render` exposes the catalog, lot state, English bid history, and sealed phase. The commit phase omits bidder activity and bid values from the realm page only; public chain transactions and addresses remain inspectable. Transactions are invoked separately through Gno tooling or a compatible wallet.
- **State and failure behavior are explicit.** Lot status prevents repeat settlement/cancellation; refunds are zeroed before sending; integer additions are checked; incoming English bids and sealed deposits require exact `ugnot` transfers. A failed transaction reverts its state changes.
- **Rendered text neutralizes gnoweb extensions.** User supplied `@mentions` and `$math$` are escaped and displayed as text, alongside Markdown and HTML structure characters.
- **Auction operations are type-specific.** English `Bid`, `Settle`, and `Cancel` reject sealed-bid lots. This preserves the sealed reveal window and prevents a seller or caller from closing a lot while bidder deposits are escrowed.

These choices keep the realm small and make the escrow and privacy rules visible in both tests and the gnoweb page. They also define the current product boundary: Lotbook auctions ugnot only and does not custody physical goods or arbitrate delivery disputes.

## Sealed-bid flow

Every bidder sends the same published deposit, so the transfer amount does not reveal their bid. The bidder calls `SealedBidCommitment(lotID, bidder, amount, salt)` locally and keeps the salt private. During the commit phase, they call `CommitSealedBid` with the resulting hash and send exactly the lot's fixed deposit. During the reveal window, they call `RevealSealedBid` with the amount and salt.

## Minimum reveal window

A sealed lot's reveal period must be at least **300 seconds** (5 minutes). `CreateSealedLot` rejects any `revealDurationSec` below this minimum with `"invalid sealed auction parameters"`. Bids revealed within the window are valid; unrevealed deposits are forfeited to the seller at settlement.

The versioned commitment is SHA-256 of `lotbook-sealed-v1|lotID|address|amount|salt`. Use a strong, unique random salt for each lot. Sealed auctions accept any number of bidders. Reveals update the leader and credit non-winners, so settlement takes constant time regardless of participation. After the reveal window, `SettleSealedLot` pays the winning bid and unrevealed deposits to the seller and credits the winner’s unused deposit for withdrawal. Ties go to the lexicographically smallest address.

The salt must be generated with a cryptographically secure random source, kept private until reveal, and unique for each lot. The contract cannot enforce salt entropy; weak or reused salts can make a commitment guessable. Sealed bidding also does not prevent Sybil bidders from using multiple addresses.

## Calling the realm

The gnoweb pages are read-only. Until a wallet front end is available, users call state-changing functions with `gnokey maketx call`. Replace the uppercase placeholders with a local key name, the deployed realm path, the lot ID, and the auction parameters. Run `gnokey` with the Onyx chain ID and RPC shown below; transaction commands require a funded Onyx account.

```bash
export LOTBOOK_PATH='gno.land/r/<deployer-address>/lotbook'
export ONYX_RPC='https://rpc.onyx.testnets.gno.land:443'
export ONYX_KEY_HOME='/path/to/your/gnokey-home'
export KEY_NAME='your-local-key-name'  # gnokey expects it after the flags

# Create an English lot: title, description, reserve, increment, duration in seconds.
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func CreateLot \
  -args 'Vintage field camera' -args 'Test lot' -args 100000 -args 10000 -args 3600 \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"

# Bid on lot 1. The sent amount is the full bid.
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func Bid \
  -args 1 -send 110000ugnot \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"

# After the deadline anyone may settle.
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func Settle \
  -args 1 \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"

# A displaced bidder collects the refund.
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func Withdraw \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"
```

For a sealed lot, call `CreateSealedLot` with title, description, reserve, fixed deposit, commit duration, and reveal duration. Each bidder calculates `SealedBidCommitment(lotID, bidderAddress, amount, salt)` locally. The preimage is `lotbook-sealed-v1|<lotID>|<bidder-address>|<amount>|<salt>` and the commitment is its lowercase SHA-256 hex digest. For example, use a strong random salt and compute it without adding the salt to shell history:

```bash
read -r -s -p 'Private bid salt: ' BID_SALT; printf '\n'
PREIMAGE="lotbook-sealed-v1|2|<bidder-address>|150000|${BID_SALT}"
COMMITMENT="$(printf '%s' "$PREIMAGE" | sha256sum | cut -d ' ' -f 1)"
unset PREIMAGE  # keep BID_SALT somewhere private until the reveal
```

Keep the amount and salt privately so you can reveal them later. Call `CommitSealedBid` with the commitment and `-send <fixed-deposit>ugnot`. During the reveal window call `RevealSealedBid` with the same amount and salt; after the reveal deadline call `SettleSealedLot`. Never put the salt or key password in shell history, a shared log, or the repository. The command examples are templates: verify the realm path, lot ID, deadlines, and exact arguments before broadcasting.

```bash
# Title, description, reserve, fixed deposit, commit seconds, reveal seconds.
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func CreateSealedLot \
  -args 'Sealed camera' -args 'Test lot' -args 100000 -args 200000 -args 3600 -args 3600 \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"

# Commit: send exactly the fixed deposit. Lot 2 is the sealed one here.
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func CommitSealedBid \
  -args 2 -args "$COMMITMENT" -send 200000ugnot \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"

# Reveal during the reveal window (the salt becomes public at this point).
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func RevealSealedBid \
  -args 2 -args 150000 -args "$BID_SALT" \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"

# After the reveal deadline anyone may settle; refunds use Withdraw.
gnokey maketx call -pkgpath "$LOTBOOK_PATH" -func SettleSealedLot \
  -args 2 \
  -gas-fee 20000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote "$ONYX_RPC" -home "$ONYX_KEY_HOME" -broadcast "$KEY_NAME"
```

## Local development (no faucet)

The pre-existing user-local toolchain in `~/.gno/bin` is v1.8.0. CI-equivalent checks use the verified Gno v1.8.1 toolchain installed by `make setup` in the ignored `.tmp/gno-toolchain` directory; set `GNO_INSTALL_ROOT="$PWD/.tmp/gno-toolchain"` when running those checks or deployment scripts.

```bash
source scripts/env.sh
./scripts/test.sh
./scripts/dev.sh   # gnoweb em http://127.0.0.1:8888
```

`gnodev` pre-funds its local development accounts, including `devtest`. No faucet is needed for development or tests. `scripts/dev.sh` keeps the local node's writable home under `.tmp/gnodev-home`.

## Onyx testnet (for deployment)

The hackathon requires a live realm on [Onyx](https://docs.gno.land/resources/gnoland-networks) (`onyx-1`, RPC `https://rpc.onyx.testnets.gno.land:443`) and Gno.land mainnet (`gnoland-1`, RPC `https://rpc.gno.land:443`). The mainnet package path is permanent. Follow the guarded procedures in `DAVI_ACAO.md`; do not reuse Onyx gas or deposit estimates for mainnet.

The testnet key, if present, is stored under `secrets/` (gitignored, mode 600). Never share the mnemonic or password in chat or commit them to git.

For a replacement keybase outside the repository, keep the keybase directory
mode `700` and password file mode `600`. Both deploy scripts accept
`LOTBOOK_GNOKEY_HOME`, `LOTBOOK_GNOKEY_NAME`, `LOTBOOK_ADDRESS_FILE`, and
`LOTBOOK_PASSWORD_FILE`. Keep the address and password files outside the repo;
the scripts enforce those permissions. Run the scripts from Bash with these
variables set in the environment. The scripts read the password from the file
through stdin and never print it. For example, point the variables at the new
keybase and locally created files, then run `./scripts/deploy_onyx.sh`; it
performs the normal live checks and asks for the explicit deployment phrase
before broadcasting.

The current Onyx script checks the observed RPC balance before broadcasting one `addpkg` transaction. It derives the balance threshold from the live gas price plus a two-times staged-byte storage estimate; the live `default_deposit` parameter is a ceiling for that estimate. The 4,050,000 ugnot figure was a prior network estimate, not a fixed script threshold or a mainnet estimate. Mainnet deployment checks the current gas price, deposit ceiling and storage price, then simulates the exact package before any broadcast.

Run `./scripts/deploy_mainnet.sh` for a mainnet-only simulation. It checks the live mainnet fee, deposit limit, balance and address namespace, then prints the estimated cost without broadcasting. The separate `--broadcast` mode requires the simulated balance plus a fee buffer and the phrase `DEPLOY LOTBOOK MAINNET PERMANENTLY`; the script rechecks balance and package-path occupancy immediately before sending.

## Project notes

- [REGRAS_OFICIAIS.md](REGRAS_OFICIAIS.md) — hackathon rules
- [PLANO.md](PLANO.md) — project scope and milestones
- [DAVI_ACAO.md](DAVI_ACAO.md) — deployment gates and prerequisites
- [scripts/deploy_onyx.sh](scripts/deploy_onyx.sh) — guarded Onyx deployment after the faucet
- [STATUS_COMP.md](STATUS_COMP.md) — current progress
