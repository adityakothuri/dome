# Isolated text-to-cad from the local clone: no agent-app plugin, no ~/.local/bin launcher, no telemetry. Source from bash or zsh.
_T="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
export CAD_STATE_DIR="$_T/cad_state"
export CAD_ENGINE_DIR="$_T/cad_engine"
export CAD_LAUNCHER_DIR="$_T/cad_bin"
export CAD_INSTALLATION_VERSION=0.11.3-dev.0
export CAD_TELEMETRY=off
export CAD_UPDATE_CHECK=0
export PATH="$_T/text-to-cad/.venv/bin:$PATH"
export CAD_ENGINE_WORKERS="${CAD_ENGINE_WORKERS:-2}"
