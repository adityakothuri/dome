# Routing handoff (session 9 end, 12 Dec 2026, D-098)

Board: `kicad/dome-a-core/dome-a-core.kicad_pcb` (6 layers). State: kicad-cli DRC **0 errors, parity 0, 25 unconnected**, necks at the session-8 baseline. Open links: `open_links.txt`; per-group reasons and next moves: `out/routing/routing_report.md` "Session 9"; decisions: `state/DECISIONS.md` D-098.
Read `out/routing/s20/HANDOFF.md` first (the .kicad_pro trap still applies).

## Session-9 tools (this folder; all plain python unless noted)
- `gate.py REF.json TAG` — HANDOFF gate + neck per zone / per net vs `neck_base_*.txt`; exit 0 = PASS. Writes `drc_TAG.json`.
- `try.sh OPS.json REF.json TAG [keep]` — backup, `ops.py` (kipython, in-project save, .kicad_pro cmp), gate, revert on FAIL.
- `ops.py OPS.json` ops: track (pts may be "PAD:R1.2"), via, del (uuid prefix), delbox, move. **Run a delbox / del-heavy batch in its own call before ops that read footprints** (pcbnew swig breaks FindFootprintByReference after removals in the same process).
- `esc.py BOARD REF.PAD [--rip] [--at x,y] [--via d,dr] [--r mm]` (kipython) — legal escape-via spots (rule-correct via size), `--rip` lists Default-class blockers, `--at` prints the blockers of one spot.
- `rj.py REF NET START GOAL [L0] [via] [w] [layers]` — one route_astar job + gate; env `GL=` sets the goal layer for point goals (default F.Cu; use In3.Cu for an existing via).
- `escroute.py`, `pair.py REF A B --via`, `trade.py REF PAD GOAL` — escape via(s) + route; trade rips Default blockers and re-routes them.
- `island.py BOARD ZONE LAYER [--write]` (kipython) — stitch vias into GND fill islands.
- `render.py BOARD x0 y0 size OUT.png --layers ... --hl NET,...` (kipython) — labelled square crop (qlmanage).
- `near.py`, `nettr.py`, `nearv.py`, `fppads.py`, `crt.py` (kipython) — local queries.
- `scripts/d098_cut_check.py BOARD NET X,Y` (kipython) — which pads lose the main island if a segment is cut.
