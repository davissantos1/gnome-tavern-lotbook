# Onyx read-only simulation of the exact candidate — 2026-12-14

Executed with the pinned `gnokey` v1.8.1 (`/home/davi/.gno/bin/gnokey`) against
the public Onyx RPC `https://rpc.onyx.testnets.gno.land:443`. No transaction was
broadcast: the command used `-simulate only`, the receipt reports `HEIGHT: 0` and
an empty `TX HASH:`. No secret was printed.

Staging reproduced the deploy script exactly: `realms/lotbook/lotbook.gno`
(20,766 bytes) plus a generated `gnomod.toml` (83 bytes, module
`gno.land/r/<deployer>/lotbook`), total 20,849 bytes. Flags:
`-gas-fee 44000ugnot -gas-wanted 40000000 -max-deposit 100000000ugnot
-chainid onyx-1`.

## Output (verbatim, non-secret lines)

```
OK!
GAS WANTED: 40000000
GAS USED:   29051986
HEIGHT:     0
EVENTS:     []
INFO:       estimated gas usage: 29051986 (suggested, with 5% margin: 30504586), gas fee: 30504ugnot, current gas price: 1ugnot/1000gas

TX HASH:    
PKGPATH:    gno.land/r/<deployer>/lotbook
```

`gnokey` exited 0. `GAS USED` (29,051,986) is below `GAS WANTED` (40,000,000),
so the candidate package compiles and executes on Onyx under the script's flags.

## Findings

1. **Real simulation output has no `STORAGE FEE:` and no `TOTAL TX COST:` line.**
   `scripts/deploy_mainnet.sh` requires both markers (`"$simulation" != *"STORAGE FEE:"*`
   / `*"TOTAL TX COST:"*`) and would therefore abort with `simulation output was
   incomplete` on every real run. Its unit tests pass only because the test stub
   fabricates those two lines. This is a real defect on the mainnet path, which
   the organizer requires.
2. **The storage deposit is derivable live.** `gnokey query params/vm:p:storage_price`
   returns `"100ugnot"`. Staged bytes × price = 20,849 × 100 = **2,084,900 ugnot**.
   The local `make smoke` run measured about 2.7M ugnot of deposit for the same
   realm (ratio ≈ 1.29), so any estimate needs a margin (50% gives ≈ 3.13M).
   The default deposit cap (`params/vm:p:default_deposit` = 100,000,000 ugnot) is
   a limit, not a charge; requiring balance ≥ fee + cap is what causes the
   44,000 ugnot shortfall on the deployer's 100,000,000 ugnot balance.

## Proposed fix (implemented in Round 43)

In `scripts/deploy_onyx.sh` and `scripts/deploy_mainnet.sh`:

- query `params/vm:p:storage_price` live and validate it;
- compute staged bytes from the files actually copied and estimate the deposit
  with a documented margin;
- gate on `balance >= gas_fee + deposit_estimate`;
- broadcast with `-max-deposit deposit_estimate` (fail-closed if the real charge
  is higher);
- parse the real simulation markers (`OK!`, `HEIGHT: 0`, empty `TX HASH:`,
  `GAS USED`).

The implementation and regressions are in `scripts/deploy_mainnet.sh` and
`tests/test_shell_scripts.py`. Muse Round 43 returned **PASS** for the
read-only deployment safety review. Its fingerprint lists the current versions
of both scripts and the shell tests; the matching file hashes were verified
locally after review. See `docs/reviews/2026-12-14_muse_round43_request.md` and
`docs/reviews/2026-12-14_muse_round43_fingerprint.txt`.

The real markerless client output is handled by querying/rechecking live storage
price, deriving a 2x byte-based deposit estimate, validating a second read-only
simulation against that exact cap, and carrying the same cap into any later
broadcast. The marker-present branch still rejects malformed or ambiguous cost
markers. The related tests passed in the subsequent integrated suite.

No fresh mainnet simulation with a replacement owner wallet, mainnet
transaction, publication or submission has occurred. Do not reuse the exposed
old wallet. The read-only Onyx simulation proves the client response shape and
Onyx package execution only; it does not prove mainnet deployment or eligibility.
