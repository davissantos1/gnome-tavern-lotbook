#!/usr/bin/env bash
# Deploy Lotbook to Onyx after the wallet has been funded through the faucet.
# This script will broadcast one addpkg transaction only after balance checks
# and an explicit confirmation. It never prints or writes wallet secrets.
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
source scripts/env.sh

readonly CHAIN_ID="onyx-1"
readonly RPC="https://rpc.onyx.testnets.gno.land:443"
readonly KEY_HOME="$(pwd)/secrets/gnokey"
readonly KEY_NAME="lotbook-onyx"
readonly ADDR_FILE="secrets/address"
readonly PASS_FILE="secrets/keypass"
readonly SRC_DIR="$(pwd)/realms/lotbook"
# Measured on a local gnodev 1.8.0 node (scripts/smoke_local.py): addpkg uses ~28.5M gas and
# ~2.7M ugnot of storage deposit. Onyx gas price on 2026-12-10: 1ugnot per 1000 gas.
readonly GAS_FEE_UGNOT=50000
readonly GAS_WANTED=40000000
readonly MAX_DEPOSIT_UGNOT=4000000
readonly REQUIRED_UGNOT=$((GAS_FEE_UGNOT + MAX_DEPOSIT_UGNOT))

for file in "$ADDR_FILE" "$PASS_FILE"; do
  if [[ ! -f "$file" ]]; then
    echo "arquivo local ausente: $file" >&2
    exit 1
  fi
done
if [[ ! -d "$KEY_HOME" || ! -f "$SRC_DIR/lotbook.gno" ]]; then
  echo "keybase local ou pacote Lotbook ausente" >&2
  exit 1
fi
for secret_path in secrets/gnokey secrets/keypass secrets/address; do
  if ! git check-ignore -q "$secret_path"; then
    echo "bloqueado: confira o .gitignore para secrets/ antes do deploy" >&2
    exit 1
  fi
done

address="$(tr -d '[:space:]' < "$ADDR_FILE")"
if [[ ! "$address" =~ ^g1[0-9a-z]+$ ]]; then
  echo "endereço público inválido em secrets/address" >&2
  exit 1
fi
pkgpath="gno.land/r/${address}/lotbook"
mkdir -p .tmp
exec 9>".tmp/deploy-onyx-${address}.lock"
if ! flock -n 9; then
  echo "another Lotbook Onyx deploy is active for this address" >&2
  exit 1
fi

# Reject a gnokey query answer that is not the documented success shape: a
# `height:` line, a `data:` line, and no error/log marker. gnokey prints
# "Log: <log>" and exits nonzero when the ABCI query fails; checking the marker
# keeps a stale or partial answer from being read as success.
query_response_is_valid() {
  local output="$1"
  [[ -n "$output" ]] || return 1
  if printf '%s\n' "$output" | grep -Eq '^(Log:|[Ee]rror:|ERROR:)'; then
    return 1
  fi
  printf '%s\n' "$output" | grep -Eq '^height:[[:space:]]*[0-9]+[[:space:]]*$' || return 1
  printf '%s\n' "$output" | grep -Eq '^data:' || return 1
  return 0
}

query_required() {
  local query="$1"
  local label="$2"
  shift 2
  local output
  if ! output="$(gnokey query "$query" "$@" -remote "$RPC" 2>&1)"; then
    echo "$label falhou; deploy cancelado" >&2
    exit 1
  fi
  if ! query_response_is_valid "$output"; then
    echo "$label response is malformed; deploy cancelado" >&2
    exit 1
  fi
  printf '%s' "$output"
}

# Package-status preflight. The parser is the only component allowed to
# interpret the RPC envelope, and its CLI has no environment test mode, so an
# inherited variable cannot replace the node's answer.
query_package_status() {
  python3 scripts/parse_package_status.py "$RPC" "$pkgpath"
}

echo "Consultando o saldo público de $address na Onyx..."
balance_result="$(query_required "bank/balances/$address" "consulta de saldo")" || exit 1
if [[ "$balance_result" == *'data: ""'* ]]; then
  echo "saldo ugnot não confirmado pela RPC; deploy cancelado" >&2
  exit 1
fi
printf '%s\n' "$balance_result"
# Extract ugnot amount from RPC response; handle formats like:
#   data: "100000000ugnot"
#   height: 0 (may appear alongside a valid balance)
ugnot_extracted=''
ugnot_amount='(^|[[:space:]",])[0-9]+ugnot($|[[:space:]",])'
if [[ "$balance_result" =~ $ugnot_amount ]]; then
  ugnot_extracted="${BASH_REMATCH[0]//[^0-9]/}"
fi
if [[ -z "$ugnot_extracted" ]]; then
  echo "saldo ugnot não confirmado pela RPC; deploy cancelado" >&2
  exit 1
fi
if (( 10#$ugnot_extracted < REQUIRED_UGNOT )); then
  echo "saldo abaixo do mínimo conservador de ${REQUIRED_UGNOT} ugnot; deploy cancelado" >&2
  exit 1
fi
echo "Saldo RPC confirmado: ${ugnot_extracted} ugnot (mínimo: ${REQUIRED_UGNOT})."

# ONLY 'absent' is allowed; unknown/error states must fail closed
if ! status_present="$(query_package_status)"; then
  echo "consulta de status do pacote falhou; deploy cancelado" >&2
  exit 1
fi
if [[ "$status_present" != "absent" ]]; then
  echo "package path status is '$status_present'; refusing addpkg" >&2
  exit 1
fi
read -r -p "Para transmitir addpkg para $pkgpath em $CHAIN_ID, digite DEPLOY LOTBOOK ONYX: " confirmation
if [[ "$confirmation" != "DEPLOY LOTBOOK ONYX" ]]; then
  echo "confirmação não recebida; deploy cancelado" >&2
  exit 1
fi

mkdir -p .tmp
stage_dir="$(mktemp -d .tmp/onyx-lotbook.XXXXXX)"
cleanup() { rm -rf "$stage_dir"; }
trap cleanup EXIT
# Only the realm source goes on-chain; test files would add storage cost and test-only imports.
find "$SRC_DIR" -maxdepth 1 -name '*.gno' ! -name '*_test.gno' -exec cp {} "$stage_dir/" \;
cat > "$stage_dir/gnomod.toml" <<EOF
module = "$pkgpath"
gno = "0.9"
EOF

echo "Transmitindo uma transação addpkg para $pkgpath..."
gnokey maketx addpkg \
  -broadcast=true \
  -pkgpath "$pkgpath" \
  -pkgdir "$stage_dir" \
  -gas-fee "${GAS_FEE_UGNOT}ugnot" \
  -gas-wanted "$GAS_WANTED" \
  -max-deposit "${MAX_DEPOSIT_UGNOT}ugnot" \
  -chainid "$CHAIN_ID" \
  -remote "$RPC" \
  -home "$KEY_HOME" \
  -insecure-password-stdin \
  "$KEY_NAME" < "$PASS_FILE"

echo "addpkg enviado. Após alguns segundos, verifique o Render em: https://onyx.testnets.gno.land/r/${address}/lotbook"
