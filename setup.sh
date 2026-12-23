#!/usr/bin/env bash
# One-time setup on macOS / Linux. Windows: setup.ps1
set -euo pipefail
cd "$(dirname "$0")"
command -v uv >/dev/null || { curl -LsSf https://astral.sh/uv/install.sh | sh; export PATH="$HOME/.local/bin:$PATH"; }
[ -d dome_cad/.venv ] || uv venv --python 3.12 dome_cad/.venv
uv pip install -p dome_cad/.venv/bin/python -r dome_cad/requirements.txt
[ -e dome_cad/v2/out/slice_kitF ] || ln -s slice_kitF_p1s_asa dome_cad/v2/out/slice_kitF
# Board scripts use ~/dome-a-pcb: link it to dome_a_board when nothing is there (an old clone is left alone)
[ -e "$HOME/dome-a-pcb" ] || ln -s "$PWD/dome_a_board" "$HOME/dome-a-pcb"
dome_cad/.venv/bin/python check_setup.py
