# Dome A board

## Ground truth
design/DOME_A_PCB_MEGA_PROMPT.md is the ground truth for the Dome A consolidated PCB
(set by Adi, 28 Nov 2026). Read it fully at the start of every session, before doing
anything, and follow all of its practices. It wins over everything else in this repo.

Older specs are history only: design/prompt.md (Rev B, Witty Pi stays, board.yaml
flow) and design/prompt.pdf (Rev A). Do not design from them.

## What the mega prompt demands, in short (the file itself is the authority)
- Recursive loop every iteration: ORIENT, PICK one target, GROUND in the datasheet,
  ACT, VERIFY, CRITIC, LOG, COMMIT, REPLAN (section 4). Never one-shot.
- State lives in state/ (SPEC.md, requirements.json, intent_netlist.yaml, calcs/,
  datasheets/, PROGRESS.md, DECISIONS.md, RISKS.md, CRITIC/). Read PROGRESS.md tail
  first; leave it saying exactly what the next session does first.
- Hard rules (section 8): no pin number, address or rating from memory; no requirement
  marked passing without an evidence path; never edit intent_netlist.yaml or SPEC.md
  to make a check pass; never waive ERC/DRC; never auto-place; never silently swap a
  part; never place an order or spend money.
- Stop at the three HUMAN GATES (section 5) and wait for sign-off in DECISIONS.md.
  Gates 2 and 3 also need a qualified human hardware engineer.
- Independent critic subagents get artifacts only, never my reasoning (section 7).
  Self-grading does not count.
- Schematic standard (18), floorplan-first placement (19), audit regime (20) and the
  production rules (16) are all mandatory.
- Schedule (section 15): Gate 1 Dec 2, Gate 2 Dec 5, Gate 3 + order Dec 8, deploy
  Jan 4, 2027. Report any slip immediately.

## Tools on this Mac
- Copper KiCad MCP: primary tool for the mega-prompt board (needs KiCad 10)
- kicad-cli: independent cross-check and exports (ERC, DRC, netlist, Gerbers, BOM, STEP)
- kipython: KiCad's Python, the ONLY Python that can import pcbnew
- .venv/bin/python: everything else (easyeda2kicad, kicad-skip)
- Always run `kicad-cli <command> --help` before using a flag.

## Rules
- Commit to git at the end of every iteration, naming the requirement IDs touched.
- Never hand-edit generated KiCad files of the old Rev B flow (design/board.yaml).
