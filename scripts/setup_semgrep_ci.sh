#!/usr/bin/env bash
# Install the Semgrep release `make security` needs on a bare hosted runner.
#
# The Quality gate step runs `gate_check.py --ci --run`, which runs `make
# security`. That target calls `semgrep scan`, so the runner must have Semgrep
# installed by `make setup`; on ci/fc7abf239ce5 (run 49700491398) the gate
# failed with "semgrep: No such file or directory" because nothing installed it.
#
# The install is isolated in its own virtualenv under the toolchain root and is
# hash-pinned: `scripts/semgrep_lock_ci.txt` lists Semgrep and every transitive
# dependency with its sha256, and pip runs with `--require-hashes`, so a
# tampered or substituted artifact is refused instead of executed. Metrics are
# disabled because the scan must not ship repository content to the vendor.
set -euo pipefail

readonly VERSION="1.185.0"
readonly TOOL_HOME="${GNO_INSTALL_ROOT:-$(pwd)/.tmp/gno-toolchain}"
readonly VENV="$TOOL_HOME/semgrep-venv"
readonly BIN_DIR="$VENV/bin"
readonly SEMGREP="$BIN_DIR/semgrep"
readonly LOCK="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/semgrep_lock_ci.txt"

export SEMGREP_SEND_METRICS=off

command -v python3 >/dev/null
[[ -r "$LOCK" ]] || { echo "missing hash lock: $LOCK" >&2; exit 1; }

# The managed virtualenv is checked first: when `make setup` already built it
# from the hash lock, it is the exact artifact CI is supposed to run, so an
# ambient Semgrep on PATH must not shadow it.
if [[ -x "$SEMGREP" ]]; then
  if "$SEMGREP" --version 2>/dev/null | grep -Fxq "$VERSION"; then
    if [[ -n "${GITHUB_PATH:-}" ]]; then
      printf '%s\n' "$BIN_DIR" >> "$GITHUB_PATH"
    fi
    echo "Semgrep $VERSION already installed."
    exit 0
  fi
  echo "refusing to replace an existing Semgrep install with an unexpected version" >&2
  exit 1
fi
if [[ -e "$VENV" ]]; then
  echo "refusing to reuse an existing path that is not a Semgrep virtualenv: $VENV" >&2
  exit 1
fi

# A pinned Semgrep already on PATH (preinstalled image) is used as is when no
# managed install exists: same version, same rule sets, nothing to install.
if command -v semgrep >/dev/null && semgrep --version 2>/dev/null | grep -Fxq "$VERSION"; then
  echo "Semgrep $VERSION already available on PATH."
  exit 0
fi

if ! python3 -m venv "$VENV"; then
  rm -rf "$VENV"
  echo "could not create the Semgrep virtualenv at $VENV" >&2
  exit 1
fi
if ! "$BIN_DIR/python" -m pip install \
  --disable-pip-version-check \
  --no-input \
  --quiet \
  --require-hashes \
  --only-binary=:all: \
  -r "$LOCK"; then
  rm -rf "$VENV"
  echo "hash-pinned Semgrep install failed; removed the partial virtualenv" >&2
  exit 1
fi

if ! "$SEMGREP" --version 2>/dev/null | grep -Fxq "$VERSION"; then
  rm -rf "$VENV"
  echo "installed Semgrep did not report the pinned version" >&2
  exit 1
fi
if [[ -n "${GITHUB_PATH:-}" ]]; then
  printf '%s\n' "$BIN_DIR" >> "$GITHUB_PATH"
fi
echo "Installed Semgrep $VERSION from the hash-pinned lock."
