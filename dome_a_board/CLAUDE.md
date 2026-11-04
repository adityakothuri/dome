# Dome A board

Full spec: design/prompt.md (Rev B, current). Read it fully before doing anything.
Original Rev A is design/prompt.pdf (history only; Rev B supersedes it).

## Tools on this Mac
- kicad-cli: checks and exports (ERC, DRC, Gerbers, BOM, STEP)
- kipython: KiCad's Python, the ONLY Python that can import pcbnew
- .venv/bin/python: everything else (easyeda2kicad, kicad-skip)
- Always run `kicad-cli <command> --help` before using a flag.

## Rules
- Work one checkpoint at a time and stop for my OK.
- Never hand-edit generated KiCad files. Change design/board.yaml and rebuild.
- Commit to git after every passing build.
