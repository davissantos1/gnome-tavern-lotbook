#!/usr/bin/env bash
# Install the Semgrep release `make security` needs on a bare hosted runner.
#
# The Quality gate step runs `gate_check.py --ci --run`, which runs `make
# security`. That target calls `semgrep scan`, so the runner must have Semgrep
# installed by `make setup`; on ci/fc7abf239ce5 (run 49700491398) the gate
# failed with "semgrep: No such file or directory" because nothing installed it.
#
# The install is isolated in its own virtualenv under the toolchain root so it
# never touches the runner's system Python, is pinned to one exact version, and
# is verified after installation. Metrics are disabled: the scan must not phone
# home with repository content.
set -euo pipefail

readonly VERSION="1.185.0"
readonly TOOL_HOME="${GNO_INSTALL_ROOT:-$(pwd)/.tmp/gno-toolchain}"
readonly VENV="$TOOL_HOME/semgrep-venv"
readonly BIN_DIR="$VENV/bin"
readonly SEMGREP="$BIN_DIR/semgrep"

command -v python3 >/dev/null

export SEMGREP_SEND_METRICS=off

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

python3 -m venv "$VENV"
"$BIN_DIR/python" -m pip install \
  --disable-pip-version-check \
  --no-input \
  --quiet \
  "semgrep==$VERSION"

if ! "$SEMGREP" --version 2>/dev/null | grep -Fxq "$VERSION"; then
  rm -rf "$VENV"
  echo "installed Semgrep did not report the pinned version" >&2
  exit 1
fi
if [[ -n "${GITHUB_PATH:-}" ]]; then
  printf '%s\n' "$BIN_DIR" >> "$GITHUB_PATH"
fi
echo "Installed Semgrep $VERSION into an isolated virtualenv."
