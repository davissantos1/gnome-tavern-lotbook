#!/usr/bin/env bash
# Ship HEAD to main only if local checks and CI on ci/<sha> are green.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
BASE="${SHIP_BASE:-main}"
SHA="$(git rev-parse HEAD)"
BR="ci/${SHA:0:12}"
test -z "$(git status --porcelain)" || { echo "ship: working tree must be clean" >&2; exit 1; }
echo "ship: local checks"
make ci
python3 scripts/gate_check.py --push
echo "ship: pushing $SHA to $BR"
git push -q origin "$SHA:refs/heads/$BR"
cleanup() { git push -q origin --delete "$BR" >/dev/null 2>&1 || true; }
trap cleanup EXIT
sleep 8  # let GitHub register the runs
if ! python3 scripts/ci_status.py --sha "$SHA" --branch "$BR" --wait --timeout "${SHIP_TIMEOUT:-1200}"; then
  echo "ship: CI is not green; $BASE was NOT updated. Inspect: gh run list --commit $SHA ; gh run view <id> --log-failed" >&2
  exit 1
fi
echo "ship: green, updating $BASE"
git push origin "$SHA:refs/heads/$BASE"
echo "ship: verifying CI on $BASE after the update"
python3 scripts/ci_status.py --sha "$SHA" --branch "$BASE" --wait --timeout "${SHIP_TIMEOUT:-1200}"
