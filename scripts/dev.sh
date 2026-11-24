#!/bin/bash
# Sobe o gnodev local (sem faucet). gnoweb em http://127.0.0.1:8888
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
source scripts/env.sh
cd realms/lotbook
mkdir -p ../../.tmp/gnodev-home
gnodev -home "$(cd ../.. && pwd)/.tmp/gnodev-home" . 2>&1 | sed -E 's/mnemonic="[^"]+"/mnemonic="[redacted]"/g'
