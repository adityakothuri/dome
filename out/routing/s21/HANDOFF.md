# Routing handoff (session 10, 12 Dec 2026, D-099) -- READ THIS BLOCK FIRST
State: kicad-cli DRC **0 errors, parity 0, 19 unconnected**; neck baseline not worse; **power-path check 0 splits**.
Open links with positions: `open_links.txt` (regenerated). Decisions: state/DECISIONS.md D-099.
**Gate change:** `gate.py` now also runs `scripts/d099_power_paths.py BOARD --erode 0.4` and FAILS on any SPLIT
(every Power / PV net joined through >= 0.8 mm copper, 0.3 mm for the trace_widths "0.3 mm track" nets). Keep it in
the final sign-off and paste its output into AUDIT_PACK.md (main's order).
**Lesson:** a gate / enable track on F.Cu through a power pour splits it; the old neck gate did not see it. Put new
signal links on In3 (escape via at both ends), never across a power pour on F.Cu. The gate now catches it
(e.g. an F.Cu A2_DDB_EN end split PK_A2).
`ops.py` del fixed (deletes after the first were silently skipped before).

Next, in order (each through `try.sh` / `rj.py ... keep` + gate; commit at each new best):
1. A1_DDB_EN -> TP309: In3 track ends at 93.03,64.25. The only TP309 escape via (96.66,68.05) needs the In3 A1_CHG_EN
   segment 2171cc1a (x 96.17, y 64.5-71.5) jogged to x 97.3 (works), but the via then necks the CHG_BUS B.Cu pour
   (neck gate 1 -> 2). Try a TP309 via + a small CHG_BUS B.Cu reshape / extra CHG_BUS stitch via so the neck test holds.
2. A2_DDB_EN -> R335.2: route must stay off F.Cu (the F.Cu end splits PK_A2); R335.2 has no escape spot
   (BAT_BANK B.Cu / A2_CHG_EN In3); try an In3 route to a via beside R335 after moving A2_CHG_EN In3 a little.
3. Pin slivers (Power nets, 0.85 vias only): U304.9 (PK_A1) and U407.9 (P1_PK): copy the twin U324.9 / U437.9 fan-out
   (F.Cu stub diagonal to the PK pour); rj U304.9 -> U302.6 on F.Cu found no path. A1_CHG_IN U304.2 -> NT302.1,
   OVP U105.3 / U105.9 / U105.12, BAT_BANK U322.4 island, U501.8.
4. Singles: P1_CHG_ENP (R430.2 - U407.6), I2C_A_SDA at U501.4, A1_SNS_P (U502.11 - NT301.2).
5. U101: SRN (pin 13), DRV_SUP, REGN.
6. PV corner: CHG_VACP R182.2 (In3 VACP track now runs y 29.64 x 176.75-182.8, 2.5 mm north of R182.2 but GND
   C116.2 / D110.2 copper at 0.6 mm boxes every via), CHG_ACP R103.2 - D111.1 (PV_POS sliver between). Likely needs
   R182 re-placed (D-099 entry + placement_plan.json) or the C116 / D110 GND copper moved. VACP / ACP / PV_POS / ACN
   are mutually 0.15 mm (D-079), 0.6 to GND / Stage / Power, 1.0 to Default.
Then the Finish list in the task (silk_refs, ERC, fab pack via scripts/fab_pack_cli.sh -- zones must be REFILLED
and saved before export, the saved fills are stale after ops.py edits -- ORDER_NOTES incl. JP103 / JP104 wire note and
the D104 / D107 in-pad power vias, AUDIT_PACK.md, PROGRESS / routing_report).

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
