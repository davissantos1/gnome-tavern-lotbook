# Fonte este arquivo antes de gno/gnokey/gnodev.
#   source scripts/env.sh
if [[ -n "${GNO_INSTALL_ROOT:-}" ]]; then
  export PATH="$GNO_INSTALL_ROOT/bin:$PATH"
  export GNOROOT="${GNOROOT:-$GNO_INSTALL_ROOT/src}"
else
  export PATH="$HOME/.gno/bin:$PATH"
  export GNOROOT="${GNOROOT:-$HOME/.gno/src}"
fi
