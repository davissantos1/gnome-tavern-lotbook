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
readonly KEY_HOME="${LOTBOOK_GNOKEY_HOME:-$(pwd)/secrets/gnokey}"
readonly KEY_NAME="${LOTBOOK_GNOKEY_NAME:-lotbook-onyx}"
readonly ADDR_FILE="${LOTBOOK_ADDRESS_FILE:-secrets/address}"
readonly PASS_FILE="${LOTBOOK_PASSWORD_FILE:-secrets/keypass}"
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
password_mode="$(stat -c '%a' -- "$PASS_FILE")"
if [[ ! "$password_mode" =~ ^[0-7]{3,4}$ ]] || (( (8#$password_mode & 077) != 0 )); then
  echo "password file permissions are too broad; use mode 600" >&2
  exit 1
fi
if [[ ! -d "$KEY_HOME" || ! -f "$SRC_DIR/lotbook.gno" ]]; then
  echo "keybase local ou pacote Lotbook ausente" >&2
  exit 1
fi
keybase_mode="$(stat -c '%a' -- "$KEY_HOME")"
if [[ ! "$keybase_mode" =~ ^[0-7]{3,4}$ ]] || (( (8#$keybase_mode & 077) != 0 )); then
  echo "keybase directory permissions are too broad; use mode 700" >&2
  exit 1
fi
check_secret_path_ignored() {
  local secret_path="$1" path lexical_path resolved_path repo_root
  if ! repo_root="$(pwd -P)"; then
    return 1
  fi
  if ! lexical_path="$(realpath -sm -- "$secret_path")" || ! resolved_path="$(realpath -m -- "$secret_path")"; then
    return 1
  fi
  for path in "$lexical_path" "$resolved_path"; do
    case "$path" in
      "$repo_root"|"$repo_root"/*)
        if ! git check-ignore -q -- "${path#"$repo_root/"}"; then
          return 1
        fi
        ;;
    esac
  done
}
for secret_path in "$KEY_HOME" "$PASS_FILE" "$ADDR_FILE"; do
  if ! check_secret_path_ignored "$secret_path"; then
    echo "bloqueado: confira o .gitignore para secrets/ antes do deploy" >&2
    exit 1
  fi
done

address="$(tr -d '[:space:]' < "$ADDR_FILE")"
if [[ ! "$address" =~ ^g1[0-9a-z]+$ ]]; then
  echo "endereço público inválido em secrets/address" >&2
  exit 1
fi
if [[ ! "$KEY_NAME" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$ ]]; then
  echo "invalid key name; use only letters, digits, dot, underscore or hyphen" >&2
  exit 1
fi
key_listing="$(gnokey list -home "$KEY_HOME" 2>/dev/null)" || {
  echo "could not read local keybase; deploy cancelled" >&2
  exit 1
}
key_address="$(printf '%s\n' "$key_listing" | awk -v key="$KEY_NAME" 'index($0, ". " key " (") { if (match($0, /addr: [^[:space:]]+/)) print substr($0, RSTART + 6, RLENGTH - 6) }')"
if [[ "$key_address" != "$address" ]]; then
  echo "key name/address do not match; deploy cancelled" >&2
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

# Count bytes of staged regular files (including gnomod.toml) for storage-deposit estimate.
count_staged_bytes() {
  local total=0
  local f
  for f in "$stage_dir"/*; do
    if [[ -f "$f" ]]; then
      total=$(( total + $(wc -c < "$f") ))
    fi
  done
  (( total > 0 )) || return 1
  printf '%s' "$total"
}

# Parse a strict successful ABCI response for the live storage price per byte.
query_storage_price() {
  local output
  local -a lines
  if ! output="$(gnokey query params/vm:p:storage_price -remote "$RPC" 2>&1)"; then
    echo "failed to query storage_price; deploy cancelled" >&2
    exit 1
  fi
  if ! query_response_is_valid "$output"; then
    echo "storage_price response is malformed; deploy cancelled" >&2
    exit 1
  fi
  mapfile -t lines <<< "$output"
  if (( ${#lines[@]} == 2 )) \
    && [[ "${lines[0]}" =~ ^height:[[:space:]]*[0-9]+[[:space:]]*$ ]] \
    && [[ "${lines[1]}" =~ ^data:[[:space:]]*\"([0-9]{1,16})ugnot\"[[:space:]]*$ ]]; then
    local amount="${BASH_REMATCH[1]}"
    if (( 10#$amount > 0 && 10#$amount <= MAX_DEPOSIT )); then
      printf '%s' "$((10#$amount))"
      return 0
    fi
    echo "storage_price is outside the allowed bounds; deploy cancelled" >&2
    return 1
  fi
  echo "could not parse storage_price from RPC response: ${output}" >&2
  exit 1
}

estimate_storage_deposit() {
  local staged_bytes="$1"
  local storage_price="$2"
  local max_safe=9000000000000000
  local normalized_bytes normalized_price
  [[ "$staged_bytes" =~ ^[0-9]{1,9}$ && "$storage_price" =~ ^[0-9]{1,16}$ ]] || return 1
  normalized_bytes="$(normalize_uint "$staged_bytes")" || return 1
  normalized_price="$(normalize_uint "$storage_price")" || return 1
  (( normalized_bytes > 0 && normalized_price > 0 )) || return 1
  (( normalized_bytes <= max_safe / normalized_price / 2 )) || return 1
  printf '%s' "$((normalized_bytes * normalized_price * 2))"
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
REQUIRED_UGNOT="$gas_fee"
echo "Gas Onyx: ${GAS_WANTED} gas a ${LIVE_GAS_PRICE}ugnot/${LIVE_GAS_UNITS} gas = ${gas_fee}ugnot; depósito limitado pelo default_deposit ${max_deposit}ugnot."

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
echo "Saldo RPC confirmado: ${ugnot_extracted} ugnot; verificação final incluirá a estimativa do depósito."

# ONLY 'absent' is allowed; unknown/error states must fail closed
if ! status_present="$(query_package_status)"; then
  echo "consulta de status do pacote falhou; deploy cancelado" >&2
  exit 1
fi
if [[ "$status_present" != "absent" ]]; then
  echo "package path status is '$status_present'; refusing addpkg" >&2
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

# Count staged regular file bytes (including gnomod.toml) for the storage-deposit estimate.
staged_bytes="$(count_staged_bytes)" || exit 1
echo "Bytes staged: ${staged_bytes}"

# Query the live storage price per byte from the Onyx RPC.
live_storage_price="$(query_storage_price)" || exit 1
echo "Live storage price: ${live_storage_price} ugnot/byte"

# Estimate deposit as staged_bytes * live_storage_price * 2 (2x safety margin).
estimated_deposit="$(estimate_storage_deposit "$staged_bytes" "$live_storage_price")" || {
  echo "storage-deposit estimate exceeds safe bounds; deploy cancelled" >&2
  exit 1
}
echo "Estimated storage deposit (2x margin): ${estimated_deposit} ugnot"

# Reject if the estimate exceeds the live default_deposit cap (from the initial
# preflight query). The ceiling must not be reduced during the deploy flow.
if (( estimated_deposit > max_deposit )); then
  echo "estimated deposit ${estimated_deposit} ugnot exceeds the live default_deposit cap of ${max_deposit} ugnot; deploy cancelled" >&2
  exit 1
fi
echo "Estimate within default_deposit cap (${max_deposit} ugnot)."

estimate_required=$((gas_fee + estimated_deposit))
if (( ugnot_extracted < estimate_required )); then
  echo "saldo abaixo do mínimo conservador de ${estimate_required} ugnot; deploy cancelado" >&2
  exit 1
fi
# Use the estimate as -max-deposit instead of the raw ceiling.
max_deposit_for_broadcast="${estimated_deposit}"
# Prove the exact estimated-deposit transaction before requesting owner confirmation.
echo "Simulando addpkg com o depósito estimado antes do broadcast..."
simulation="$(gnokey maketx addpkg \
  -broadcast=true -pkgpath "$pkgpath" -pkgdir "$stage_dir" \
  -gas-fee "${gas_fee}ugnot" -gas-wanted "$GAS_WANTED" \
  -max-deposit "${estimated_deposit}ugnot" -chainid "$CHAIN_ID" -remote "$RPC" \
  -home "$KEY_HOME" -insecure-password-stdin -simulate only \
  "$KEY_NAME" < "$PASS_FILE" 2>&1)" || {
    printf '%s\n' "$simulation" >&2
    echo "estimated-deposit simulation failed; refusing broadcast" >&2
    exit 1
  }
simulation_gas_wanted="$(printf '%s\n' "$simulation" | sed -nE 's/^GAS WANTED:[[:space:]]*([0-9]+)[[:space:]]*$/\1/p' | head -n 1)"
simulation_gas_used="$(printf '%s\n' "$simulation" | sed -nE 's/^GAS USED:[[:space:]]*([0-9]+)[[:space:]]*$/\1/p' | head -n 1)"
simulation_gas_wanted="$(normalize_uint "$simulation_gas_wanted")" || simulation_gas_wanted=""
simulation_gas_used="$(normalize_uint "$simulation_gas_used")" || simulation_gas_used=""
if ! printf '%s\n' "$simulation" | grep -Fxq 'OK!' \
  || printf '%s\n' "$simulation" | grep -Eq '^(Log:|[Ee]rror:|ERROR:)' \
  || (( $(printf '%s\n' "$simulation" | grep -c '^OK!$') != 1 )) \
  || (( $(printf '%s\n' "$simulation" | grep -c '^HEIGHT:') != 1 )) \
  || ! printf '%s\n' "$simulation" | grep -Eq '^HEIGHT:[[:space:]]+0[[:space:]]*$' \
  || (( $(printf '%s\n' "$simulation" | grep -c '^TX HASH:') != 1 )) \
  || ! printf '%s\n' "$simulation" | grep -Eq '^TX HASH:[[:space:]]*$' \
  || (( $(printf '%s\n' "$simulation" | grep -c '^GAS WANTED:') != 1 )) \
  || (( $(printf '%s\n' "$simulation" | grep -c '^GAS USED:') != 1 )) \
  || [[ ! "$simulation_gas_wanted" =~ ^[0-9]+$ || ! "$simulation_gas_used" =~ ^[0-9]+$ ]] \
  || (( simulation_gas_wanted != GAS_WANTED || simulation_gas_used <= 0 || simulation_gas_used > simulation_gas_wanted )); then
  printf '%s\n' "$simulation" >&2
  echo "estimated-deposit simulation did not prove success; refusing broadcast" >&2
  exit 1
fi

printf '%s\n' "$simulation"

read -r -p "Para transmitir addpkg para $pkgpath em $CHAIN_ID (depósito estimado ${estimated_deposit}ugnot), digite DEPLOY LOTBOOK ONYX: " confirmation
if [[ "$confirmation" != "DEPLOY LOTBOOK ONYX" ]]; then
  echo "confirmação não recebida; deploy cancelado" >&2
  exit 1
fi

# After confirmation, re-read storage_price; abort if the per-byte price moved.
fresh_storage_price="$(query_storage_price)" || exit 1
if (( live_storage_price != fresh_storage_price )); then
  echo "storage_price Onyx mudou desde a estimativa (${live_storage_price} -> ${fresh_storage_price} ugnot/byte); deploy cancelled" >&2
  exit 1
fi
echo "storage_price Onyx confirmado: ${fresh_storage_price} ugnot/byte (sem alterações desde a estimativa)."
# Recheck the gas rate after confirmation so a changed fee cannot be broadcast.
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
fresh_required=$((fresh_gas_fee + estimated_deposit))

# Recompute the required balance from the fresh fee and the estimated deposit,
# then compare it against a fresh live balance instead of the pre-confirmation
# snapshot. The estimate is used as the deposit ceiling.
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
if ! broadcast="$(gnokey maketx addpkg \
  -broadcast=true \
  -pkgpath "$pkgpath" \
  -pkgdir "$stage_dir" \
  -gas-fee "${gas_fee}ugnot" \
  -gas-wanted "$GAS_WANTED" \
  -max-deposit "${max_deposit_for_broadcast}ugnot" \
  -chainid "$CHAIN_ID" \
  -remote "$RPC" \
  -home "$KEY_HOME" \
  -insecure-password-stdin \
  "$KEY_NAME" < "$PASS_FILE" 2>&1)"; then
  printf '%s\n' "$broadcast" >&2
  echo "transação Onyx falhou; confira o estado da rede antes de tentar novamente" >&2
  exit 1
fi
tx_hash="$(printf '%s\n' "$broadcast" | sed -nE 's/^TX HASH:[[:space:]]*([^[:space:]]+)[[:space:]]*$/\1/p')"
if (( $(printf '%s\n' "$broadcast" | grep -c '^OK!$') != 1 )) \
  || printf '%s\n' "$broadcast" | grep -Eq '^(Log:|[Ee]rror:|ERROR:)' \
  || (( $(printf '%s\n' "$broadcast" | grep -c '^TX HASH:') != 1 )) \
  || [[ ! "$tx_hash" =~ ^[A-Za-z0-9+/]{43}=$ ]]; then
  printf '%s\n' "$broadcast" >&2
  echo "resposta de broadcast Onyx sem recibo válido; confira a rede antes de tentar novamente" >&2
  exit 1
fi
printf '%s\n' "$broadcast"

echo "addpkg aceito pelo RPC (hash: $tx_hash). Após alguns segundos, verifique o Render em: https://onyx.testnets.gno.land/r/${address}/lotbook"
