#!/usr/bin/env bash
# Simulate Lotbook's permanent mainnet addpkg by default. Broadcasting requires
# --broadcast, a fresh RPC balance check, and a mainnet-specific confirmation.
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
source scripts/env.sh

readonly CHAIN_ID="gnoland-1"
readonly RPC="https://rpc.gno.land:443"
readonly KEY_HOME="${LOTBOOK_GNOKEY_HOME:-$(pwd)/secrets/gnokey}"
readonly KEY_NAME="${LOTBOOK_GNOKEY_NAME:-lotbook-onyx}"
readonly ADDR_FILE="${LOTBOOK_ADDRESS_FILE:-secrets/address}"
readonly PASS_FILE="${LOTBOOK_PASSWORD_FILE:-secrets/keypass}"
readonly SRC_DIR="$(pwd)/realms/lotbook"
readonly GAS_WANTED=40000000
readonly MAX_GAS_FEE=1000000
readonly MAX_DEPOSIT=1000000000000000
readonly CONFIRMATION="DEPLOY LOTBOOK MAINNET PERMANENTLY"
mode="simulate"
if [[ $# -gt 1 ]]; then
  echo "usage: $0 [--broadcast]" >&2
  exit 2
elif [[ $# -eq 1 ]]; then
  if [[ "$1" != "--broadcast" ]]; then
    echo "usage: $0 [--broadcast]" >&2
    exit 2
  fi
  mode="broadcast"
fi

for file in "$ADDR_FILE" "$PASS_FILE"; do
  if [[ ! -f "$file" ]]; then
    echo "required local file is missing: $file" >&2
    exit 1
  fi
done
password_mode="$(stat -c '%a' -- "$PASS_FILE")"
if [[ ! "$password_mode" =~ ^[0-7]{3,4}$ ]] || (( (8#$password_mode & 077) != 0 )); then
  echo "password file permissions are too broad; use mode 600" >&2
  exit 1
fi
if [[ ! -d "$KEY_HOME" || ! -f "$SRC_DIR/lotbook.gno" ]]; then
  echo "local keybase or Lotbook package is missing" >&2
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
    echo "blocked: secrets/ must be gitignored before deployment" >&2
    exit 1
  fi
done

address="$(tr -d '[:space:]' < "$ADDR_FILE")"
if [[ ! "$address" =~ ^g1[0-9a-z]+$ ]]; then
  echo "invalid public address in secrets/address" >&2
  exit 1
fi
if [[ ! "$KEY_NAME" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$ ]]; then
  echo "invalid key name; use only letters, digits, dot, underscore or hyphen" >&2
  exit 1
fi
key_listing="$(gnokey list -home "$KEY_HOME" 2>/dev/null)" || {
  echo "could not read local keybase; deployment cancelled" >&2
  exit 1
}
key_address="$(printf '%s\n' "$key_listing" | awk -v key="$KEY_NAME" 'index($0, ". " key " (") { if (match($0, /addr: [^[:space:]]+/)) print substr($0, RSTART + 6, RLENGTH - 6) }')"
if [[ "$key_address" != "$address" ]]; then
  echo "key name/address do not match; deployment cancelled" >&2
  exit 1
fi
pkgpath="gno.land/r/${address}/lotbook"
mkdir -p .tmp
exec 9>".tmp/deploy-mainnet-${address}.lock"
if ! flock -n 9; then
  echo "another Lotbook mainnet deploy is active for this address" >&2
  exit 1
fi

parse_ugnot() {
  local result="$1"
  local pattern='(^|[[:space:]",])[0-9]+ugnot($|[[:space:]",])'
  if [[ "$result" =~ $pattern ]]; then
    normalize_uint "${BASH_REMATCH[0]//[^0-9]/}"
  fi
}

normalize_uint() {
  local value="$1"
  [[ "$value" =~ ^[0-9]{1,16}$ ]] || return 1
  printf '%s' "$((10#$value))"
}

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
    echo "$label query failed; deployment cancelled" >&2
    exit 1
  fi
  if ! query_response_is_valid "$output"; then
    echo "$label response is malformed; deployment cancelled" >&2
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

# Parse and validate the live storage price per byte.
# Handles multiline output with height: prefix and optional trailing whitespace.
query_storage_price() {
  local output
  local -a lines
  if ! output="$(gnokey query params/vm:p:storage_price -remote "$RPC" 2>&1)"; then
    echo "failed to query storage_price; deployment cancelled" >&2
    exit 1
  fi
  if ! query_response_is_valid "$output"; then
    echo "storage_price response is malformed; deployment cancelled" >&2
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
    echo "storage_price is outside the allowed bounds; deployment cancelled" >&2
    return 1
  else
    echo "could not parse storage_price from RPC response: ${output}" >&2
    exit 1
  fi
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

package_path_exists() {
  printf '%s\n' "$1" \
    | sed -E 's/\r$//; s/[[:space:]]+$//; s/^data:[[:space:]]*//; s/^"//; s/"$//' \
    | grep -Fxq "$pkgpath"
}

echo "Checking whether the permanent package path is already in use..."
paths="$(query_required "vm/qpaths?limit=100" "package-path" --data "$pkgpath")"
if package_path_exists "$paths"; then
  echo "package path already exists on mainnet; refusing permanent redeployment" >&2
  exit 1
fi

gas_price="$(query_required auth/gasprice gas-price)"
if [[ ! "$gas_price" =~ \"gas\"[[:space:]]*:[[:space:]]*\"?([0-9]+)\"? ]]; then
  echo "could not parse live mainnet gas-price unit" >&2
  exit 1
fi
gas_units="${BASH_REMATCH[1]}"
gas_units="$(normalize_uint "$gas_units")" || {
  echo "invalid live mainnet gas-price unit" >&2
  exit 1
}
if [[ ! "$gas_price" =~ \"price\"[[:space:]]*:[[:space:]]*\"([0-9]+)ugnot\" ]]; then
  echo "could not parse live mainnet gas price" >&2
  exit 1
fi
gas_price_amount="${BASH_REMATCH[1]}"
gas_price_amount="$(normalize_uint "$gas_price_amount")" || {
  echo "invalid live mainnet gas price" >&2
  exit 1
}
if (( gas_units <= 0 || gas_units > 1000000 || gas_price_amount <= 0 || gas_price_amount > 1000000 )); then
  echo "invalid live mainnet gas price" >&2
  exit 1
fi

deposit_result="$(query_required params/vm:p:default_deposit storage-deposit)"
max_deposit="$(parse_ugnot "$deposit_result")" || max_deposit=""
if [[ ! "$max_deposit" =~ ^[0-9]+$ ]] || (( max_deposit <= 0 || max_deposit > 1000000000000000 )); then
  echo "could not parse live mainnet storage-deposit limit" >&2
  exit 1
fi

balance_result="$(query_required "bank/balances/$address" balance)"

# ONLY 'absent' is allowed; unknown/error states must fail closed
if ! pkg_status="$(query_package_status)"; then
  echo "package-status query failed; deployment cancelled" >&2
  exit 1
fi
if [[ "$pkg_status" != "absent" ]]; then
  echo "package path status is '$pkg_status' on mainnet; refusing permanent redeployment" >&2
  exit 1
fi
balance="$(parse_ugnot "$balance_result")" || balance=""

# Use a 10% fee margin above the live network rate for the initial simulation.
gas_fee=$(( (GAS_WANTED * gas_price_amount * 110 + gas_units * 100 - 1) / (gas_units * 100) ))
if (( gas_fee <= 0 || gas_fee > MAX_GAS_FEE )); then
  echo "calculated mainnet gas fee exceeds the 1000000ugnot safety ceiling" >&2
  exit 1
fi
stage_dir="$(mktemp -d .tmp/mainnet-lotbook.XXXXXX)"
cleanup() { rm -rf "$stage_dir"; }
trap cleanup EXIT
find "$SRC_DIR" -maxdepth 1 -name '*.gno' ! -name '*_test.gno' -exec cp {} "$stage_dir/" \;
cat > "$stage_dir/gnomod.toml" <<EOF
module = "$pkgpath"
gno = "0.9"
EOF
staged_bytes="$(count_staged_bytes)" || exit 1

echo "Simulating mainnet addpkg for $pkgpath (no transaction will be broadcast)..."
simulation="$(gnokey maketx addpkg \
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
  -simulate only \
  "$KEY_NAME" < "$PASS_FILE" 2>&1)" || {
    printf '%s\n' "$simulation" >&2
    echo "mainnet addpkg simulation failed; no transaction was broadcast" >&2
    exit 1
  }
if (( $(printf '%s\n' "$simulation" | grep -c '^OK!$') != 1 )) \
  || printf '%s\n' "$simulation" | grep -Eq '^(Log:|[Ee]rror:|ERROR:)' \
  || (( $(printf '%s\n' "$simulation" | grep -c '^HEIGHT:') != 1 )) \
  || ! printf '%s\n' "$simulation" | grep -Eq '^HEIGHT:[[:space:]]+0[[:space:]]*$' \
  || (( $(printf '%s\n' "$simulation" | grep -c '^TX HASH:') != 1 )) \
  || ! printf '%s\n' "$simulation" | grep -Eq '^TX HASH:[[:space:]]*$'; then
  echo "simulation output was incomplete; no transaction was broadcast" >&2
  exit 1
fi
if (( $(printf '%s\n' "$simulation" | grep -c '^GAS WANTED:') != 1 )) \
  || (( $(printf '%s\n' "$simulation" | grep -c '^GAS USED:') != 1 )) \
  || ! printf '%s\n' "$simulation" | grep -Eq '^GAS WANTED:[[:space:]]*[0-9]+[[:space:]]*$' \
  || ! printf '%s\n' "$simulation" | grep -Eq '^GAS USED:[[:space:]]*[0-9]+[[:space:]]*$'; then
  echo "simulation response does not prove a read-only result; no follow-up transaction sent" >&2
  exit 1
fi
sim_gas_wanted="$(printf '%s\n' "$simulation" | sed -nE 's/^GAS WANTED:[[:space:]]*([0-9]+)[[:space:]]*$/\1/p' | head -n 1)"
sim_gas_used="$(printf '%s\n' "$simulation" | sed -nE 's/^GAS USED:[[:space:]]*([0-9]+)[[:space:]]*$/\1/p' | head -n 1)"
sim_gas_wanted="$(normalize_uint "$sim_gas_wanted")" || sim_gas_wanted=""
sim_gas_used="$(normalize_uint "$sim_gas_used")" || sim_gas_used=""
if [[ ! "$sim_gas_wanted" =~ ^[0-9]+$ || ! "$sim_gas_used" =~ ^[0-9]+$ ]] \
  || (( sim_gas_wanted != GAS_WANTED || sim_gas_used <= 0 || sim_gas_used > sim_gas_wanted )); then
  echo "simulation gas values are outside the expected bounds; no transaction was broadcast" >&2
  exit 1
fi
has_storage_fee=0
has_total_cost=0
if printf '%s\n' "$simulation" | grep -Eq '^STORAGE FEE:[[:space:]]*[0-9]+ugnot[[:space:]]*$'; then has_storage_fee=1; fi
if printf '%s\n' "$simulation" | grep -Eq '^TOTAL TX COST:[[:space:]]*[0-9]+ugnot[[:space:]]*$'; then has_total_cost=1; fi
if (( has_storage_fee != has_total_cost )); then
  echo "simulation reported only one cost marker; no transaction was broadcast" >&2
  exit 1
fi

fee_buffer=$(( (gas_fee + 9) / 10 ))
live_storage_price="$(query_storage_price)" || exit 1
if (( has_storage_fee == 0 )); then
  # gnokey v1.8.1 -simulate only omits STORAGE FEE and TOTAL TX COST.
  # Estimate deposit from staged bytes and the live storage price:
  #   deposit = staged_bytes * live_storage_price * 2  (2x safety margin)
  # Reject if the estimate exceeds the live default_deposit cap.
  echo "Staged bytes: ${staged_bytes}"
  echo "Live storage price: ${live_storage_price} ugnot/byte"
  estimated_deposit="$(estimate_storage_deposit "$staged_bytes" "$live_storage_price")" || {
    echo "storage-deposit estimate exceeds safe bounds; deployment cancelled" >&2
    exit 1
  }
  echo "Estimated storage deposit (2x margin): ${estimated_deposit} ugnot"
  if (( estimated_deposit > max_deposit )); then
    echo "estimated deposit ${estimated_deposit} ugnot exceeds the live default_deposit cap of ${max_deposit} ugnot; deployment cancelled" >&2
    exit 1
  fi
  echo "Estimate within default_deposit cap (${max_deposit} ugnot)."
  deposit_cap="${estimated_deposit}"
  simulation="$(gnokey maketx addpkg \
    -broadcast=true -pkgpath "$pkgpath" -pkgdir "$stage_dir" \
    -gas-fee "${gas_fee}ugnot" -gas-wanted "$GAS_WANTED" \
    -max-deposit "${deposit_cap}ugnot" -chainid "$CHAIN_ID" -remote "$RPC" \
    -home "$KEY_HOME" -insecure-password-stdin -simulate only \
    "$KEY_NAME" < "$PASS_FILE" 2>&1)" || {
      printf '%s\n' "$simulation" >&2
      echo "estimated-deposit simulation failed; no transaction was broadcast" >&2
      exit 1
    }
  sim_gas_wanted="$(printf '%s\n' "$simulation" | sed -nE 's/^GAS WANTED:[[:space:]]*([0-9]+)[[:space:]]*$/\1/p' | head -n 1)"
  sim_gas_used="$(printf '%s\n' "$simulation" | sed -nE 's/^GAS USED:[[:space:]]*([0-9]+)[[:space:]]*$/\1/p' | head -n 1)"
  sim_gas_wanted="$(normalize_uint "$sim_gas_wanted")" || sim_gas_wanted=""
  sim_gas_used="$(normalize_uint "$sim_gas_used")" || sim_gas_used=""
  if (( $(printf '%s\n' "$simulation" | grep -c '^OK!$') != 1 )) \
    || printf '%s\n' "$simulation" | grep -Eq '^(Log:|[Ee]rror:|ERROR:)' \
    || (( $(printf '%s\n' "$simulation" | grep -c '^HEIGHT:') != 1 )) \
    || ! printf '%s\n' "$simulation" | grep -Eq '^HEIGHT:[[:space:]]+0[[:space:]]*$' \
    || (( $(printf '%s\n' "$simulation" | grep -c '^TX HASH:') != 1 )) \
    || ! printf '%s\n' "$simulation" | grep -Eq '^TX HASH:[[:space:]]*$' \
    || (( $(printf '%s\n' "$simulation" | grep -c '^GAS WANTED:') != 1 )) \
    || (( $(printf '%s\n' "$simulation" | grep -c '^GAS USED:') != 1 )) \
    || (( $(printf '%s\n' "$simulation" | grep -Ec '^(STORAGE FEE:|TOTAL TX COST:)') != 0 )) \
    || [[ ! "$sim_gas_wanted" =~ ^[0-9]+$ || ! "$sim_gas_used" =~ ^[0-9]+$ ]] \
    || (( sim_gas_wanted != GAS_WANTED || sim_gas_used <= 0 || sim_gas_used > sim_gas_wanted )); then
    printf '%s\n' "$simulation" >&2
    echo "estimated-deposit simulation did not validate the broadcast cap; no transaction was broadcast" >&2
    exit 1
  fi
  required_balance=$(( deposit_cap + gas_fee + fee_buffer ))
  printf '%s\n' "$simulation"
  echo "Simulation result is valid; simulation is read-only and using estimated deposit of ${deposit_cap}ugnot (staged_bytes * live_storage_price * 2) as the max-deposit ceiling."
  if [[ "$balance" =~ ^[0-9]+$ ]]; then
    echo "Observed balance: ${balance}ugnot; required for broadcast with 10% fee buffer: ${required_balance}ugnot."
  else
    echo "Mainnet balance is empty or unconfirmed; simulation is read-only and broadcast is unavailable."
  fi
else
  storage_fee="$(printf '%s\n' "$simulation" | sed -nE 's/^STORAGE FEE:[[:space:]]*([0-9]+)ugnot[[:space:]]*$/\1/p')"
  total_cost="$(printf '%s\n' "$simulation" | sed -nE 's/^TOTAL TX COST:[[:space:]]*([0-9]+)ugnot[[:space:]]*$/\1/p')"
  storage_fee="$(normalize_uint "$storage_fee")" || storage_fee=""
  total_cost="$(normalize_uint "$total_cost")" || total_cost=""
  if [[ ! "$storage_fee" =~ ^[0-9]+$ || ! "$total_cost" =~ ^[0-9]+$ ]] \
    || (( storage_fee <= 0 || storage_fee > max_deposit || total_cost < storage_fee + gas_fee || total_cost > 1000000000000000 )); then
    printf '%s\n' "$simulation" >&2
    echo "could not parse simulation storage fee and total cost; no transaction was broadcast" >&2
    exit 1
  fi
  deposit_cap="$storage_fee"
  required_balance=$(( total_cost + fee_buffer ))
  printf '%s\n' "$simulation"
  if [[ "$balance" =~ ^[0-9]+$ ]]; then
    echo "Observed balance: ${balance}ugnot; required for broadcast with 10% fee buffer: ${required_balance}ugnot."
  else
    echo "Mainnet balance is empty or unconfirmed; simulation is read-only and broadcast is unavailable."
  fi
fi

if [[ "$mode" == "simulate" ]]; then
  echo "Simulation only. To broadcast, rerun with --broadcast and type: $CONFIRMATION"
  exit 0
fi
if [[ ! "$balance" =~ ^[0-9]+$ ]]; then
  echo "mainnet ugnot balance is empty or unconfirmed; deployment cancelled" >&2
  exit 1
fi
if (( balance < required_balance )); then
  echo "insufficient mainnet balance for simulated cost plus fee buffer; deployment cancelled" >&2
  exit 1
fi
read -r -p "To permanently publish $pkgpath on $CHAIN_ID, type $CONFIRMATION: " confirmation
if [[ "$confirmation" != "$CONFIRMATION" ]]; then
  echo "confirmation not received; deployment cancelled" >&2
  exit 1
fi

# Recheck balance and package-path occupancy immediately before the permanent call.
latest_balance="$(query_required "bank/balances/$address" balance)"
latest_amount="$(parse_ugnot "$latest_balance")" || latest_amount=""
if [[ ! "$latest_amount" =~ ^[0-9]+$ ]] || (( latest_amount < required_balance )); then
  echo "fresh mainnet balance is empty or below the required amount; deployment cancelled" >&2
  exit 1
fi
latest_gas_price="$(query_required auth/gasprice fresh-gas-price)"
if [[ ! "$latest_gas_price" =~ \"gas\"[[:space:]]*:[[:space:]]*\"?([0-9]+)\"? ]]; then
  echo "fresh mainnet gas-price unit is malformed; deployment cancelled" >&2
  exit 1
fi
latest_gas_units="$(normalize_uint "${BASH_REMATCH[1]}")" || {
  echo "fresh mainnet gas-price unit is invalid; deployment cancelled" >&2
  exit 1
}
if [[ ! "$latest_gas_price" =~ \"price\"[[:space:]]*:[[:space:]]*\"([0-9]+)ugnot\" ]]; then
  echo "fresh mainnet gas price is malformed; deployment cancelled" >&2
  exit 1
fi
latest_gas_price_amount="$(normalize_uint "${BASH_REMATCH[1]}")" || {
  echo "fresh mainnet gas price is invalid; deployment cancelled" >&2
  exit 1
}
if (( latest_gas_units <= 0 || latest_gas_units > 1000000 || latest_gas_price_amount <= 0 || latest_gas_price_amount > 1000000 )); then
  echo "fresh mainnet gas price is outside the allowed bounds; deployment cancelled" >&2
  exit 1
fi
latest_gas_fee=$(( (GAS_WANTED * latest_gas_price_amount * 110 + latest_gas_units * 100 - 1) / (latest_gas_units * 100) ))
if (( latest_gas_fee <= 0 || latest_gas_fee > MAX_GAS_FEE || latest_gas_fee != gas_fee )); then
  echo "mainnet gas price changed or exceeds the safety ceiling; rerun simulation before deployment" >&2
  exit 1
fi
latest_deposit_result="$(query_required params/vm:p:default_deposit fresh-storage-deposit)"
latest_max_deposit="$(parse_ugnot "$latest_deposit_result")" || latest_max_deposit=""
if [[ ! "$latest_max_deposit" =~ ^[0-9]+$ ]] || (( latest_max_deposit <= 0 || latest_max_deposit > 1000000000000000 )); then
  echo "fresh mainnet storage-deposit limit is invalid; deployment cancelled" >&2
  exit 1
fi
if (( latest_max_deposit != max_deposit )); then
  echo "mainnet storage-deposit limit changed; rerun simulation before deployment" >&2
  exit 1
fi
if ! latest_storage_price="$(query_storage_price)"; then exit 1; fi
if (( latest_storage_price != live_storage_price )); then
  echo "mainnet storage price changed; rerun simulation before deployment" >&2
  exit 1
fi
if ! latest_pkg_status="$(query_package_status)"; then
  echo "fresh package-status query failed; deployment cancelled" >&2
  exit 1
fi
if [[ "$latest_pkg_status" != "absent" ]]; then
  echo "package path status is '$latest_pkg_status' on mainnet; deployment cancelled" >&2
  exit 1
fi

# The broadcast cap is the simulated storage fee when cost markers exist, or
# the validated byte-based estimate when gnokey omitted them; never widen it.
echo "Broadcasting one mainnet addpkg transaction..."
broadcast="$(gnokey maketx addpkg \
  -broadcast=true \
  -pkgpath "$pkgpath" \
  -pkgdir "$stage_dir" \
  -gas-fee "${gas_fee}ugnot" \
  -gas-wanted "$GAS_WANTED" \
  -max-deposit "${deposit_cap}ugnot" \
  -chainid "$CHAIN_ID" \
  -remote "$RPC" \
  -home "$KEY_HOME" \
  -insecure-password-stdin \
  "$KEY_NAME" < "$PASS_FILE" 2>&1)" || {
    echo "mainnet transaction failed; inspect the RPC receipt before retrying" >&2
    exit 1
  }
tx_hash="$(printf '%s\n' "$broadcast" | sed -nE 's/^TX HASH:[[:space:]]*([^[:space:]]+)[[:space:]]*$/\1/p')"
if (( $(printf '%s\n' "$broadcast" | grep -c '^OK!$') != 1 )) \
  || printf '%s\n' "$broadcast" | grep -Eq '^(Log:|[Ee]rror:|ERROR:)' \
  || (( $(printf '%s\n' "$broadcast" | grep -c '^TX HASH:') != 1 )) \
  || [[ ! "$tx_hash" =~ ^[A-Za-z0-9+/]{43}=$ ]]; then
  printf '%s\n' "$broadcast" >&2
  echo "broadcast response was incomplete or its base64 transaction hash was malformed; inspect mainnet before retrying" >&2
  exit 1
fi
echo "TX HASH: $tx_hash"
echo "Verify the package source and render at https://gno.land/r/$address/lotbook before release."
