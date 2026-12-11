#!/usr/bin/env bash
set -euo pipefail

readonly VERSION="8.30.1"
readonly ASSET="gitleaks_${VERSION}_linux_x64.tar.gz"
readonly SHA256="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
readonly TOOL_HOME="${GNO_INSTALL_ROOT:-$(pwd)/.tmp/gno-toolchain}"
readonly BIN_DIR="$TOOL_HOME/bin"
readonly GITLEAKS="$BIN_DIR/gitleaks"
readonly WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

command -v curl >/dev/null
command -v tar >/dev/null
command -v sha256sum >/dev/null
mkdir -p "$BIN_DIR"

if [[ -x "$GITLEAKS" ]] && "$GITLEAKS" version 2>/dev/null | grep -Fxq "$VERSION"; then
  if [[ -n "${GITHUB_PATH:-}" ]]; then
    printf '%s\n' "$BIN_DIR" >> "$GITHUB_PATH"
  fi
  echo "Gitleaks $VERSION already installed."
  exit 0
fi
if [[ -e "$GITLEAKS" ]]; then
  echo "refusing to replace an existing Gitleaks binary with an unexpected version" >&2
  exit 1
fi

curl --fail --location --silent --show-error \
  "https://github.com/gitleaks/gitleaks/releases/download/v${VERSION}/${ASSET}" \
  -o "$WORK_DIR/$ASSET"
printf '%s  %s\n' "$SHA256" "$WORK_DIR/$ASSET" | sha256sum --check --status
tar -xzf "$WORK_DIR/$ASSET" -C "$WORK_DIR" gitleaks
install -m 0755 "$WORK_DIR/gitleaks" "$GITLEAKS"
if ! "$GITLEAKS" version 2>/dev/null | grep -Fxq "$VERSION"; then
  rm -f "$GITLEAKS"
  echo "installed Gitleaks binary did not report the pinned version" >&2
  exit 1
fi
if [[ -n "${GITHUB_PATH:-}" ]]; then
  printf '%s\n' "$BIN_DIR" >> "$GITHUB_PATH"
fi
echo "Installed Gitleaks $VERSION with a verified release checksum."
