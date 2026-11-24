# Lotbook

Lotbook is an on-chain auction house built for the [Gnome Tavern](https://dorahacks.io/hackathon/gnome-tavern) hackathon on Gno.land. It supports English auctions with a reserve and minimum increment, plus sealed-bid auctions using commit-reveal. The project name does not use the disallowed `Gno` prefix.

The realm renders a Markdown catalog and lot detail pages in gnoweb. English auction details include the on-chain bid history with UTC time, bidder address, and amount. Sealed bids stay hidden during the commit phase; the page only shows revealed amounts once the reveal phase begins.

English bids accept only `ugnot`, so a mistaken multi-denomination transfer cannot leave an unrelated token trapped in the realm. Refund credits use checked `int64` addition and abort before a balance can wrap.

User-supplied lot titles and descriptions are escaped before Markdown rendering, preventing text from forging catalog columns, headings, or links in gnoweb.

## Sealed-bid flow

Every bidder sends the same published deposit, so the transfer amount does not reveal their bid. The bidder calls `SealedBidCommitment(lotID, bidder, amount, salt)` locally and keeps the salt private. During the commit phase, they call `CommitSealedBid` with the resulting hash and send exactly the lot's fixed deposit. During the reveal window, they call `RevealSealedBid` with the amount and salt.

The versioned commitment is SHA-256 of `lotbook-sealed-v1|lotID|address|amount|salt`. Use a strong, unique random salt for each lot. After the reveal window, `SettleSealedLot` pays the highest revealed bid to the seller, credits revealed non-winners for withdrawal, and transfers unrevealed deposits to the seller. Ties go to the lexicographically smallest address.

## Local development (no faucet)

The official toolchain is installed in `~/.gno/bin` (v1.8.0), with `GNOROOT` at `~/.gno/src`.

```bash
source scripts/env.sh
./scripts/test.sh
./scripts/dev.sh   # gnoweb em http://127.0.0.1:8888
```

`gnodev` pre-funds its local development accounts, including `devtest`. No faucet is needed for development or tests. `scripts/dev.sh` keeps the local node's writable home under `.tmp/gnodev-home`.

## Onyx testnet (for deployment)

The hackathon requires a live realm on [Onyx](https://docs.gno.land/resources/gnoland-networks) (`onyx-1`, RPC `https://rpc.onyx.testnets.gno.land:443`). Test tokens come from the [official faucet](https://faucet.gno.land); see `DAVI_ACAO.md` for the current deployment prerequisite.

The testnet key, if present, is stored under `secrets/` (gitignored, mode 600). Never share the mnemonic or password in chat or commit them to git.

After the faucet confirms at least 1,005,000 ugnot, `./scripts/deploy_onyx.sh` queries the public balance and asks the operator to confirm the amount and deployment explicitly before broadcasting one `addpkg` transaction. It deploys under the wallet's address namespace and stages the matching `gnomod.toml` only inside `.tmp/`. The script does not print or persist the key password.

## Project notes

- [REGRAS_OFICIAIS.md](REGRAS_OFICIAIS.md) — hackathon rules
- [PLANO.md](PLANO.md) — project scope and milestones
- [DAVI_ACAO.md](DAVI_ACAO.md) — manual prerequisite for the testnet faucet
- [scripts/deploy_onyx.sh](scripts/deploy_onyx.sh) — guarded Onyx deployment after the faucet
- [STATUS_COMP.md](STATUS_COMP.md) — current progress
