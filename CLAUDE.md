# Dome A consolidated PCB (dome-a-core)

## Ground truth
design/DOME_A_PCB_MEGA_PROMPT.md is the ground truth (set by Adi, 28 Nov 2026).
Read it fully at the start of every session and follow all of its practices.
It is 851 lines: read it in two parts, it does not fit in one Read.

## Every session starts like this (section 4, ORIENT)
1. `git log -10`, tail of state/PROGRESS.md, state/RISKS.md
2. `python3 scripts/req_summary.py`
3. Do exactly what the last PROGRESS.md entry says under "Next"

## Never
- Write a pin number, address or rating from memory (datasheet file + page, or it does not go in)
- Mark a requirement passing without an evidence path; reword or delete a requirement
- Edit state/intent_netlist.yaml or state/SPEC.md to make a check pass
- Waive ERC/DRC, auto-place, one-shot the board, silently swap a part
- Place an order or spend money
- Pass the three HUMAN GATES without sign-off in state/DECISIONS.md

## Tools
- Copper KiCad MCP (see state/TOOLS.md for real tool names and quirks).
  If the tools are not loaded: `python3 scripts/copper_call.py call <tool> '<json>'`
- kicad-cli as the independent cross-check. Run `kicad-cli <command> --help` before any new flag.
- Datasheet PDFs live in refs/datasheets/. Read them with `pdftotext -layout`.
- On the 8 GB Mac: one heavy job at a time.
- New computer: `python -m venv .venv`, install `requirements.txt` (made with Python 3.15), install KiCad and the Copper plugin. Clone the enclosure repo `dome` to `~/dome` and this one to `~/dome-a-pcb`: some notes and scripts use those places or Mac paths (`/Users/sandhyakothuri/...`).

## Commit
At the end of every iteration, naming the requirement IDs touched.
