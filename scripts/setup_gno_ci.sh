#!/usr/bin/env bash
set -euo pipefail

readonly VERSION="v1.8.1"
readonly EXPECTED_COMMIT="296f29ac3a70e2110bdc84c0975aa43625b31132"
readonly GNO_HOME="${GNO_INSTALL_ROOT:-$(pwd)/.tmp/gno-toolchain}"
readonly BIN_DIR="$GNO_HOME/bin"
readonly SRC_DIR="$GNO_HOME/src"
readonly WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

command -v curl >/dev/null
command -v git >/dev/null
command -v sha256sum >/dev/null
mkdir -p "$BIN_DIR"

if [[ -x "$BIN_DIR/gno" && -x "$BIN_DIR/gnokey" && -x "$BIN_DIR/gnodev" ]] \
  && [[ -f "$SRC_DIR/go.mod" ]] \
  && [[ "$(git -C "$SRC_DIR" rev-parse HEAD 2>/dev/null || true)" == "$EXPECTED_COMMIT" ]]; then
  echo "Gno $VERSION toolchain already installed."
  exit 0
fi
if [[ -e "$SRC_DIR" ]]; then
  echo "refusing to replace existing source tree: $SRC_DIR" >&2
  exit 1
fi

readonly BASE_URL="https://github.com/gnolang/gno/releases/download/$VERSION"
for binary in gno gnokey gnodev; do
  case "$binary" in
    gno) expected="8fd0cb38dee165891aceeb225c65d97d5ffdb4424109854472f07e45e4175d92" ;;
    gnokey) expected="196938766ca6123404c415a40537cce455af0715c8b54f15445866ea95e035f6" ;;
    gnodev) expected="22f8c60290440c143e4c0e041f2ff733fa35db1cce85f7ea510a42d7a9db1d3f" ;;
  esac
  curl --fail --location --silent --show-error "$BASE_URL/${binary}_linux_amd64" -o "$WORK_DIR/$binary"
  printf '%s  %s\n' "$expected" "$WORK_DIR/$binary" | sha256sum --check --status
  chmod 0755 "$WORK_DIR/$binary"
done

git init --quiet "$WORK_DIR/src"
git -C "$WORK_DIR/src" remote add origin https://github.com/gnolang/gno.git
git -C "$WORK_DIR/src" fetch --quiet --depth 1 origin "$EXPECTED_COMMIT"
git -C "$WORK_DIR/src" checkout --quiet --detach FETCH_HEAD
actual_commit="$(git -C "$WORK_DIR/src" rev-parse HEAD)"
if [[ "$actual_commit" != "$EXPECTED_COMMIT" ]]; then
  echo "Gno source commit mismatch for $VERSION" >&2
  exit 1
fi

mkdir -p "$(dirname "$SRC_DIR")"
for binary in gno gnokey gnodev; do
  install -m 0755 "$WORK_DIR/$binary" "$BIN_DIR/$binary"
done
mv "$WORK_DIR/src" "$SRC_DIR"
echo "Installed Gno $VERSION and verified source/binary checksums."
