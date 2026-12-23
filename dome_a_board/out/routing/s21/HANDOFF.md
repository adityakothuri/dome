# Routing handoff (session 12, 12 Dec 2026, D-101) -- DONE
State: kicad-cli DRC **0 errors, 0 unconnected, parity 0**; gate PASS; d099 0 splits. Final evidence `out/final/`; fab pack `out/fab/`;
audit pack `AUDIT_PACK.md`. Work files `s12/` (ops json per step, refill.py, clean1.py = single-item dangling clean-up with a DRC check per item).
Lessons: clean_dangling.py on the whole DRC list breaks links (stubs that KiCad calls dangling still carry connections),
so run it one item at a time. The CHG_LINK B.Cu pour under U105 is the only west-east LINK bridge: do not cut it.
If anything moves again: refill + save, then rerun gate.py and fab_pack_cli.sh.

# Routing handoff (session 11, 12 Dec 2026, D-100) -- READ THIS BLOCK FIRST
State: kicad-cli DRC **0 errors, parity 0, 5 unconnected** (from 19); neck baseline not worse; **d099 power-path 0 splits**.
Reference DRC for the gate: `ref11.json` (= `s21_s11_final.json`). Open links: `open_links.txt`. Work files / renders: `s11/`.
Decisions: state/DECISIONS.md D-100 (part moves C129 / R106 / R105 -0.25 mm x; neck-check fix). Not orderable yet.

**Gate fix (important):** `scripts/d095d_neck.py` (per zone) and `scripts/d099_power_paths.py` now call `Unfracture()` before
eroding. KiCad stores fills fractured (holes joined to the outline by zero-width slits); eroding a fractured poly opens every
slit, so one new via could cut a big pour into "islands" far from the via (seen: one 0.4 via at TP309 made CHG_BUS B.Cu
1 -> 2 islands at x 77-89; unfractured it is 1 island). Earlier sessions' "neck" rejections may have been this artifact,
so re-try links that were dropped for a neck reason. The per-net union check is unchanged (it already Simplify()s).

**Trick that worked twice:** an LM74800 pin trapped by a sliver of another net's pour: route the pin across the sliver on
F.Cu, then re-join whatever fragment that cut off with 0.85 / 0.3 in-pad vias (POFV) + an inner link (U407.9 / P1_DC_MID:
C416.1 and Q408.5 vias, In3 / B.Cu). Use `kipython zfrag.py BOARD ZONE` after the cut to see the orphan fragment.

**rj.py gotcha:** it keeps any route that lowers the total vs the REF you pass, so a shell loop over options with the same
REF stacks duplicate routes. Run one option at a time (or `&& break` on rj's exit code, not on `tail`'s).

Next, in order (each through `try.sh` / `rj.py` + gate; commit at each new best):
1. DONE (e5d09dc, a02ee8d): U304.2 A1_CHG_IN (A1_CHG_EN escape via + U304 GND stitch via moved, 0.15 mm DC_MID link to the
   Q308.5 pour, s11/a1x.json + a1y.json) and the C311.1 A1_CHG_IN fragment (0.85 in-pad via, s11/c311a.json).
2. U304.9 PK_A1 (zone-fragment item 92.01, 41.84 = the U304.9 sliver). Tried (s11/pka1.json): 0.25 mm F.Cu U304.9 ->
   (92.6,52.15) -> (92.6,52.55) -> (92.1,52.85) -> PK_A1 pour under U302 closes PK_A1 but orphans U304.10 (VS, its own
   0.5 mm2 fragment) and the C308.2 / C312.1 / U304.12 DC_MID fragment (they hung on the A1_DC_MID strip x 92.25-92.75).
   C312.1 / C308.2 can take a 0.85 in-pad via to the DC_MID via at 97.37,54.05, but U304.10 then has no exit (pin 10 ->
   pin 12 inside the pin row needs 0.45 mm, there is 0.43, and the A1_DC_CAP via 93.54,53.15 is there). Options: go north
   instead: give U302.4 its BAT_BANK by an in-pad 0.85 via + In3 to the U303.4 via (as done for U322.4), delete the F.Cu
   stub BAT_BANK via (92.3,50.6) -> U302.4 and move that via ~0.4 mm north-east, then run PK_A1 from U304.9 north-west
   to the PK_A1 pour above U302.4 / U302.5 (the U324.9 twin route shape).
3. U105.9 (OUT, CHG_BUS) + the CHG_OVP_MID zone-fragment item (= U105.12's own sliver, zfrag frag 3): pin 9 is boxed by
   pins 8 / 10, C148.1 (VS cap, directly north) and the EP; the pin-10 -> C148.1 MID link runs over it. Needs C148 (and
   C147) moved ~0.6-1.0 mm north or east (record in D-10x + placement_plan.json, VS cap distance gets worse: say so),
   then pin 9 north to a 0.85 via and In3 to the CHG_BUS In3 track end (131.80, 48.23). U105.12 (C pin): same pass.
4. PV corner: VACP R182.2 and ACP R103.2 <-> D111.1. No legal 0.85 via near R182.2 (In2 REGN y 30.85 Power 0.6, In2 TS1
   y 32.0 Default 1.0, In2 BST_A / In3 ACOV y 32.6) and no F.Cu path (C116 pads 0.95 apart, need 1.2). ACP: D111.1 and
   R103.2 are both west of the PV_POS strip but the C113.2 / C114.2 GND 0.6 mm clearances and R103.1 close the channel.
   Plan: re-place R182 (allowed, record D-10x) next to the VACP In3 track / D110.1 group, or move the In2 TS1 / BST_A
   tracks out from under R182 so a via at ~ (181.5, 33.6) is legal; R103.2 has a legal escape via at (176.91, 38.055).
Then the Finish list (main's task): refill + save zones, clean dangling, silk_refs, final DRC + ERC, fab_pack_cli.sh,
ORDER_NOTES, AUDIT_PACK.md, PROGRESS / routing_report.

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
