#!/bin/bash
# Pede tokens de teste no faucet oficial da Onyx (onyx-1). Não imprime chaves.
set -euo pipefail
cd "$(dirname "$0")/.."
ADDR_FILE=secrets/address
if [[ ! -f "$ADDR_FILE" ]]; then
  echo "rode antes: scripts/gen_testnet_key.sh" >&2
  exit 1
fi
ADDR="$(tr -d '[:space:]' < "$ADDR_FILE")"
if [[ ! "$ADDR" =~ ^g1[0-9a-z]+$ ]]; then
  echo "endereço público inválido em secrets/address" >&2
  exit 1
fi
echo "solicitando drip no faucet da Onyx para $ADDR ..."
# Endpoint JSON-RPC oficial; o hub https://faucet.gno.land aponta para cá.
curl -sS -m 30 -X POST 'https://faucet.onyx.testnets.gno.land/' \
  -H 'Content-Type: application/json' \
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"drip\",\"params\":[\"$ADDR\"]}"
echo
echo "confira o saldo com:"
echo "  source scripts/env.sh"
echo "  gnokey query bank/balances/$ADDR -remote https://rpc.onyx.testnets.gno.land:443"
