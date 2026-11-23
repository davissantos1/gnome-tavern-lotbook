#!/bin/bash
# Gera uma chave apenas de testnet no keybase local (gitignore, modo 600).
# Não imprime mnemônico nem senha. Só o endereço g1 no final.
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
source scripts/env.sh

SECRETS="$(pwd)/secrets"
mkdir -p "$SECRETS"
chmod 700 "$SECRETS"
HOME_KB="$SECRETS/gnokey"
mkdir -p "$HOME_KB"
chmod 700 "$HOME_KB"

PASS_FILE="$SECRETS/keypass"
MNEM_FILE="$SECRETS/mnemonic"
ADDR_FILE="$SECRETS/address"
ADD_LOG="$SECRETS/gnokey-add.log"
NAME="lotbook-onyx"

if [[ -f "$HOME_KB"/keybase.db || -f "$HOME_KB"/keys.db ]] || gnokey list -home "$HOME_KB" 2>/dev/null | grep -q "$NAME"; then
  addr="$(gnokey list -home "$HOME_KB" 2>/dev/null | awk -v n="$NAME" '$0 ~ n {for(i=1;i<=NF;i++) if($i ~ /^g1/) {print $i; exit}}')"
  if [[ -n "${addr:-}" ]]; then
    umask 077
    printf '%s\n' "$addr" > "$ADDR_FILE"
    chmod 600 "$ADDR_FILE"
    echo "chave já existia; endereço público em secrets/address (não impresso aqui: use o arquivo)"
    cat "$ADDR_FILE"
    exit 0
  fi
fi

if [[ ! -f "$PASS_FILE" ]]; then
  umask 077
  openssl rand -hex 24 > "$PASS_FILE"
  chmod 600 "$PASS_FILE"
fi

umask 077
# senha duas vezes (confirmação), toda a saída (inclui mnemônico) vai para arquivo 600
{ tr -d "\n" < "$PASS_FILE"; echo; tr -d "\n" < "$PASS_FILE"; echo; } | gnokey add "$NAME" -home "$HOME_KB" -insecure-password-stdin > "$ADD_LOG" 2>&1
chmod 600 "$ADD_LOG"
# extrai mnemônico se o gnokey tiver impresso, e o endereço
python3 - "$ADD_LOG" "$MNEM_FILE" "$ADDR_FILE" "$HOME_KB" "$NAME" <<'PY2'
import re, sys, pathlib, subprocess, os
log, mnem_p, addr_p, home, name = sys.argv[1:]
text = pathlib.Path(log).read_text(encoding="utf-8", errors="replace")
# mnemônico típico: 12 ou 24 palavras minúsculas
words = re.findall(r"\b[a-z]+\b", text)
# heurística: maior sequência de palavras tipo BIP39 no arquivo
# melhor: linha com 12/24 palavras
mnem = ""
for line in text.splitlines():
    parts = line.strip().split()
    if len(parts) in (12, 15, 18, 21, 24) and all(p.isalpha() and p.islower() for p in parts):
        mnem = " ".join(parts)
        break
if mnem:
    pathlib.Path(mnem_p).write_text(mnem + "\n", encoding="utf-8")
    os.chmod(mnem_p, 0o600)
# endereço pelo gnokey list (não pelo log, para não vazar seed no stdout deste parser além do addr)
out = subprocess.check_output(["gnokey", "list", "-home", home], text=True)
addr = ""
for line in out.splitlines():
    if name in line:
        m = re.search(r"g1[0-9a-z]+", line)
        if m:
            addr = m.group(0)
            break
if not addr:
    m = re.search(r"g1[0-9a-z]+", text)
    addr = m.group(0) if m else ""
if not addr:
    sys.stderr.write("falha ao obter endereço; veja o log local (não será impresso)\n")
    sys.exit(1)
pathlib.Path(addr_p).write_text(addr + "\n", encoding="utf-8")
os.chmod(addr_p, 0o600)
print(addr)
PY2

# remove o log bruto (pode conter mnemônico)
rm -f "$ADD_LOG"
# garante permissões do keybase
find "$HOME_KB" -type f -exec chmod 600 {} +
find "$HOME_KB" -type d -exec chmod 700 {} +
echo "chave de testnet criada. endereço público acima. mnemônico e senha só em secrets/ (600, gitignore)."
