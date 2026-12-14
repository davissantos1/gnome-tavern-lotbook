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
# Gas and deposit come from the live Onyx RPC at run time, never from a local
# measurement. The local gnodev 1.8.0 run (scripts/smoke_local.py) needed
# ~28.5M gas and ~2.7M ugnot of storage, so GAS_WANTED keeps that margin; the
# fee and the deposit cap are recomputed from Onyx and bounded by the ceilings
# below. A live value outside the bounds cancels the deploy instead of
# broadcasting with a local-derived guess.
readonly GAS_WANTED=40000000
readonly MAX_GAS_FEE=1000000
readonly MAX_DEPOSIT=1000000000000000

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

normalize_uint() {
  local value="$1"
  [[ "$value" =~ ^[0-9]{1,16}$ ]] || return 1
  printf '%s' "$((10#$value))"
}

parse_ugnot() {
  local result="$1"
  local pattern='(^|[[:space:]",])[0-9]+ugnot($|[[:space:]",])'
  if [[ "$result" =~ $pattern ]]; then
    normalize_uint "${BASH_REMATCH[0]//[^0-9]/}"
  fi
}

# Validate the live default-deposit answer against the ceiling. Shared by the
# preflight query and the fresh query taken right before broadcast, so both
# paths fail closed on a missing, malformed or out-of-bounds value.
parse_deposit_result() {
  local result="$1"
  local label="$2"
  local amount
  amount="$(parse_ugnot "$result")" || amount=""
  if [[ ! "$amount" =~ ^[0-9]+$ ]] || (( amount <= 0 || amount > MAX_DEPOSIT )); then
    echo "$label: depósito padrão inválido; deploy cancelado" >&2
    return 1
  fi
  printf '%s' "$amount"
}

# Extract the ugnot balance from a validated query answer. Fails closed when
# the answer carries no ugnot amount.
parse_balance_result() {
  local result="$1"
  local label="$2"
  local amount=''
  local pattern='(^|[[:space:]",])[0-9]+ugnot($|[[:space:]",])'
  if [[ "$result" =~ $pattern ]]; then
    amount="${BASH_REMATCH[0]//[^0-9]/}"
  fi
  if [[ -z "$amount" ]]; then
    echo "$label: saldo ugnot não confirmado pela RPC; deploy cancelado" >&2
    return 1
  fi
  amount="$(normalize_uint "$amount")" || {
    echo "$label: saldo ugnot inválido; deploy cancelado" >&2
    return 1
  }
  printf '%s' "$amount"
}

# Read the live Onyx gas price unit and amount. Both fields must be present,
# numeric and inside the bounds; otherwise the caller cancels the deploy.
read_gas_price() {
  local label="$1"
  local result
  result="$(query_required auth/gasprice "$label")" || exit 1
  if [[ ! "$result" =~ \"gas\"[[:space:]]*:[[:space:]]*\"?([0-9]+)\"? ]]; then
    echo "$label: could not parse live gas-price unit" >&2
    return 1
  fi
  LIVE_GAS_UNITS="$(normalize_uint "${BASH_REMATCH[1]}")" || {
    echo "$label: invalid live gas-price unit" >&2
    return 1
  }
  if [[ ! "$result" =~ \"price\"[[:space:]]*:[[:space:]]*\"([0-9]+)ugnot\" ]]; then
    echo "$label: could not parse live gas price" >&2
    return 1
  fi
  LIVE_GAS_PRICE="$(normalize_uint "${BASH_REMATCH[1]}")" || {
    echo "$label: invalid live gas price" >&2
    return 1
  }
  if (( LIVE_GAS_UNITS <= 0 || LIVE_GAS_UNITS > 1000000 || LIVE_GAS_PRICE <= 0 || LIVE_GAS_PRICE > 1000000 )); then
    echo "$label: live gas price is outside the allowed bounds" >&2
    return 1
  fi
  return 0
}

# 10% margin above the live rate, so a small upward move between the query and
# the transaction does not underpay the fee.
gas_fee_for_live_price() {
  printf '%s' "$(( (GAS_WANTED * LIVE_GAS_PRICE * 110 + LIVE_GAS_UNITS * 100 - 1) / (LIVE_GAS_UNITS * 100) ))"
}

echo "Consultando o preço de gas e o depósito padrão na Onyx..."
read_gas_price "consulta de gas-price" || { echo "deploy cancelado" >&2; exit 1; }
gas_fee="$(gas_fee_for_live_price)"
if (( gas_fee <= 0 || gas_fee > MAX_GAS_FEE )); then
  echo "taxa de gas calculada excede o teto de segurança de ${MAX_GAS_FEE} ugnot; deploy cancelado" >&2
  exit 1
fi
deposit_result="$(query_required params/vm:p:default_deposit "consulta de storage-deposit")" || exit 1
max_deposit="$(parse_deposit_result "$deposit_result" "consulta de storage-deposit")" || exit 1
REQUIRED_UGNOT=$((gas_fee + max_deposit))
echo "Gas Onyx: ${GAS_WANTED} gas a ${LIVE_GAS_PRICE}ugnot/${LIVE_GAS_UNITS} gas = ${gas_fee}ugnot; depósito máximo ${max_deposit}ugnot."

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
ugnot_extracted="$(parse_balance_result "$balance_result" "consulta de saldo")" || exit 1
if (( ugnot_extracted < REQUIRED_UGNOT )); then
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

# Recheck the live gas price right before broadcast: a price that moved since
# the first query makes the computed fee stale, so the deploy is cancelled
# instead of broadcasting an underpaid transaction.
read_gas_price "consulta de gas-price antes do broadcast" || { echo "deploy cancelado" >&2; exit 1; }
fresh_gas_fee="$(gas_fee_for_live_price)"
if (( fresh_gas_fee != gas_fee )); then
  echo "preço de gas Onyx mudou ou excede o teto de segurança; deploy cancelado" >&2
  exit 1
fi

# The confirmation authorizes the values seen before it, so every value that
# affects the fee or the deposit is re-read after confirmation and staging.
# Any change, invalid answer or failed query cancels the deploy: broadcasting
# with a stale cap, fee or package path would spend gas on a doomed addpkg.
fresh_deposit_result="$(query_required params/vm:p:default_deposit "consulta de storage-deposit antes do broadcast")" || exit 1
fresh_deposit="$(parse_deposit_result "$fresh_deposit_result" "consulta de storage-deposit antes do broadcast")" || exit 1
if (( fresh_deposit != max_deposit )); then
  echo "storage-deposit Onyx mudou desde a confirmação (${max_deposit} -> ${fresh_deposit} ugnot); deploy cancelado" >&2
  exit 1
fi
fresh_required=$((fresh_gas_fee + fresh_deposit))

# Recompute the required balance from the fresh fee and deposit, then compare
# it against a fresh live balance instead of the pre-confirmation snapshot.
fresh_balance_result="$(query_required "bank/balances/$address" "consulta de saldo antes do broadcast")" || exit 1
fresh_balance="$(parse_balance_result "$fresh_balance_result" "consulta de saldo antes do broadcast")" || exit 1
if (( fresh_balance < fresh_required )); then
  echo "saldo abaixo do mínimo conservador de ${fresh_required} ugnot; deploy cancelado" >&2
  exit 1
fi

# ONLY 'absent' is allowed; another deployment may have taken the exact path
# between the preflight and the broadcast, so the status is queried again.
if ! fresh_status="$(query_package_status)"; then
  echo "consulta de status do pacote falhou; deploy cancelado" >&2
  exit 1
fi
if [[ "$fresh_status" != "absent" ]]; then
  echo "package path status is '$fresh_status'; refusing addpkg" >&2
  exit 1
fi

echo "Transmitindo uma transação addpkg para $pkgpath..."
gnokey maketx addpkg \
  -broadcast=true \
  -pkgpath "$pkgpath" \
  -pkgdir "$stage_dir" \
  -gas-fee "${gas_fee}ugnot" \
  -gas-wanted "$GAS_WANTED" \
  -max-deposit "${max_deposit}ugnot" \
  -chainid "$CHAIN_ID" \
  -remote "$RPC" \
  -home "$KEY_HOME" \
  -insecure-password-stdin \
  "$KEY_NAME" < "$PASS_FILE"

echo "addpkg enviado. Após alguns segundos, verifique o Render em: https://onyx.testnets.gno.land/r/${address}/lotbook"
