#!/usr/bin/env python3
"""Round 29 (4 Dec 2026): V17 = V16b (scripts/floorplan_gen_v16b.py, untouched) on netlist D-046..D-060 with the modules of
scripts/build_modules_v8.py (*_v8: the four cells with their D-044 shunts and the D-050 A-path pairs, the bar with U502, the charger with the D-047 /
D-049 / D-051 parts, the D-046 OV barrier strip, the two-comparator TS strip, PV with D204, ADC with R1212, Pi buck with C1010 0603, AudioMoth
without R1403), checked by checker V10 (scripts/floorplan_pack_v10.py). What changed and why: PACKING.md "Round 29", HANDOFF_V17.md.
  - A1 is no longer drawn mirrored: one A-cell module, two instances (A1, A2 = refs + 20); its entry lane decides its place over the front end.
  - The cells are 3.75 / 4.0 mm taller (zone 17.75 / 18.0 mm, was 13 / 14): the shunt with its via-field square and the HGATE FET need it; the row has
    no width for them (four 3.9 mm shunt columns against the slack of the row, PACKING.md Round 29). D 84 -> D (argument; 88 is the smallest the
    dock L cell + F_BB_P2 field + panel button allow under the hinge cut-out at D - 8).
  - The charger rail: JP101 -> CHG_LINK (bottom) -> OV barrier strip in the charger / dock R gap -> trunk (bottom) -> a short bottom branch into each
    cell's field square at its shunt. No CHG_BUS copper between the cells any more (the A1 / A2 gap stubs and F03 are gone).
  - The ADC sits above the bank bar beside U501 / U502; the TS strip runs to the charger's corner; rest R5 under the charger's lid zone (critic M2).
  - Via fields at the project via (0.3 / 0.85 mm, 1.3 mm pitch, 0.9596 A: layer_count.md V6g rules 2, 3; critic overnight_5 M6).
  .venv/bin/python scripts/floorplan_gen_v17.py 88 [--place] [--tmp]
Round 28b (3 Dec 2026, final fixes of CRITIC 2026-12-04_final_readiness M2 and M7): V16b = V16 (scripts/floorplan_gen_v16.py, untouched)
with three changes and nothing else: (1) a board rest R4 under the board beside the far end of the Pi harness header J1001 (M2: up to 160 N to mate,
Molex PS-43045 item 7, 8.0 N per circuit x 20; S9 is the only support near it); (2) the Pi-buck branch of VBAT_SYS (VLOAD_PI, VLOAD_PI_B,
VLOAD_PI_T) typed at the calc current 5.9 A (state/calcs/bus_widths_v7.md row "System bus to Pi buck", 5.9 A, 1.1 mm at 2 oz) instead of 2.7 A
(M7); (3) every via field this generator sizes or reserves counted at 0.9596 A per 0.3 mm via (state/calcs/layer_count.md V6g rule 3,
scripts/pack_checks9.via_amps), not the 1.0 A of pack_checks5.VIA_A: F_BB_P1 / F_BB_P2 14 vias (were 13), F_5V_PI 11 (was 10), F05 / F06 at
5.9 A 7 (were 3). The checker files are not edited.
  .venv/bin/python scripts/floorplan_gen_v16b.py 84 [--place] [--tmp]
Round 28 (3 Dec 2026): V16 = V15 (scripts/floorplan_gen_v15.py, untouched) for checker V9 (scripts/pack_checks9.py): the layout declares its
stack-up (2 oz outer / 1 oz inner, D-031) and the solid GND plane on inner 1 (layer_count.md V6g rule 1); the ground-return STRIPS of stage 2 are
replaced by GND via fields at the power-return parts (charger low-side FETs, Pi buck, PV reverse FET), sized at 0.96 A per via (layer_count.md rule 3),
and by one-via stitching fields in every bottom ground-fill region. Charger trunk 12 mm (bottom, Yb 34..46); 13-via BAT_BANK fields reserved over
the dock cells' Dd tabs (rail parts raised to RLY 70.2, dock L cell 0.2 mm lower, button 0.33 mm higher); +5V_PI field reserved so that the force-on
jumper's VBAT_SYS runs up the leg's right edge; small rails by a fixed copy of g2.rail (rail16); several orders tried for the small rails and lanes.
D 84, outline V8, posts and connectors as V15. See PACKING.md "Round 28".
  .venv/bin/python scripts/floorplan_gen_v16.py 84 [--place] [--tmp] [--<TUNABLE> value]
Round 27 (3 Dec 2026): V15 = V14 (scripts/floorplan_gen_v14.py, untouched) on netlist V7 and outline V8 (scripts/make_outline_v8.py). Modules re-derived
for V7 by scripts/build_modules_v7.py (*_v7 files; the round-26 files are untouched and listed in `dropped`): bank bar without the load disconnect
(33 x 10.15, was 33 x 20.81), Pi signal cluster without the PCA9306 group, dock cells with the back-to-back charge pair (Q408, C416, LM74800), charger
42.5 mm deep, A2 NTC comparator as a flat strip and the panel button in one row (both into the band between the charger / dock L cell and the top
edge), switch and Pi buck with VLOAD read as VBAT_SYS (D-033), humidity sensor gone. D 84. See PACKING.md "Round 27".
  .venv/bin/python scripts/floorplan_gen_v15.py 84 [--place] [--tmp] [--<TUNABLE> value]
Round 26 (3 Dec 2026): V14 = V13 (scripts/floorplan_gen_v13.py, untouched) made SMALLER (owner, 3 Dec: no empty board, less protrusion off the dish):
outline V7 (scripts/make_outline_v7.py: right strip removed, right leg shortened, left strip narrowed, 9 screw posts instead of 14, read from the outline
file as they stand: no post moves here); D lowered to what the column stack allows (the bank bar over the A cells sets it: bar top 88.08 -> D 89);
charger-rail parts down onto the top of the dock R cell (RLY 68.2); panel button turned 90 onto the top of the dock L cell (BTX 158.95, BTY 68.0, BTR 90),
under the hinge cut-out's D - 8 at D 89. See PACKING.md "Round 26".
  .venv/bin/python scripts/floorplan_gen_v14.py 89 [--place] [--tmp] [--<TUNABLE> value]
Round 25 (3 Dec 2026): V13 = V12 at D 95 (owner's choice: minimum protrusion) with the Starlink switch moved DOWN beside the Starlink header group
(CRITIC 2026-12-03_plan_freeze section 2 / M1 fallback: the dock R / A1 gap buses do not all fit). Defaults are the D 95 tunables of round 24
(P1F 75.15, P1H 71.55, S5X 122.75, S5Y 91.75); the charger-rail parts keep their round-24 place (RLY 80.11) instead of standing on the switch.
See PACKING.md "Round 25".
Round 24 (3 Dec 2026): V12 = V11 with the A2 cell 0.25 mm toward dock L (A2X 133.09, GAP2 3.35) so that the A1 and A2 charger stubs
(3.75 mm, top) TOUCH at the junction J_CHG_A2T (131.125, 63.5): both charge diodes fed at full width (CRITIC 2026-12-03_plan_freeze H1). New tunables
P1H (dock R header Xb, default under its front end) and P2Y (dock L cell floor, 40.45: left-strip gap). D 95: --P1F 75.15 --P1H 71.55 --S5X 122.75 --S5Y 91.75.
See PACKING.md "Round 24".
Round 23 (3 Dec 2026): arrangement V11 = V10 (scripts/floorplan_gen_v10.py, untouched) on netlist V6f: every pack-node / bank bus 12.6 A (6.5 mm),
cells aligned to their front ends by computation (the free entry lane of each cell over the front end's declared lane), bank bar out of the boss notch,
switch lowered onto the dock R cell with the charger-rail parts above it, charger trunk cut at every branch (strips that only touch). See PACKING.md
"Round 23". Round 22 text follows.
Round 22 (2 Dec 2026): arrangement V10 = V9 (scripts/floorplan_gen_v9.py, round 21, untouched) with the round-22 changes listed in PACKING.md "Round 22"
(isolation cells: wider entry lanes, A1 cell drawn the other way round and shifted so that the A1 / A2 charge diodes face a common 4 mm gap; charger rail as
one bottom trunk; the five missing buses; lanes). Round 21 text follows.
Round 21 (2 Dec 2026): arrangement V9 for netlist V6 (D-029: Pi is the only computer; fuse + crowbar in front of each pack's isolation cell; Starlink
BTG7016A-1EPW; Pi harness J1001 20 circuits) on state/placement/outline_V6.json. Copied from scripts/floorplan_gen_v7.py (v6 / v7 untouched).
  .venv/bin/python scripts/floorplan_gen_v9.py 96 [--place] [--tmp] [--stage 1|2|3] [--<TUNABLE> value]
ONE hand-made arrangement, NOT an optimum. Four pack COLUMNS above the lower stretch, right to left dock R (P1), A1, A2, dock L (P2):
  header (lower edge) -> front end (fuse + crowbar, b03_in / b04_in, turned 180: the fuse's battery pad directly over the header's + pin) -> isolation cell
  (turned 180: pack node in from below, Dd drains up) -> bank bar (turned 180) across the tops of the two A cells; the dock cells' drains reach its lane ends.
  Starlink: shallow header group between dock R and A1; switch above the dock R cell beside the bar's load exit; SL_VIN down on the bottom.
  Charger top right as before; charger rail parts under its exit corner; CHG_BUS from JP101 to the four Dc sources.
  Pi: J1001 on the left leg's inner edge Yb -51.5..-16.3 (enclosure, 2 Dec); buck above it reaching into the band; signal cluster in the leg.
  AudioMoth above the buck at the band's lower left; NTC headers between the battery headers; dock-L NTC group left of the dock L header.
Post S11 moved 4.9 mm ((71.2, 33.0) -> (66.3, 33.0)) so that the dock R front end can stand over its header. Buses: own list below."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_gen_g2 as g2  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402
import pack_checks6 as c6  # noqa: E402
import pack_checks9 as c9  # noqa: E402
import pack_checks10 as c10  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_V9.json"      # round 31: V8 with the lower-right cut 8 mm lower (scripts/make_outline_v9.py 8), for the 50.5 mm charger
T = {      # tunables of this arrangement (mm)
    "FY": 25.5, "CYC": 40.45, "P1F": 75.15, "A1F": 108.34, "P2H": 140.6, "SLX": 78.95, "BX": 101.85, "SWX": 98.61, "SWY": None, "SWR": 0, "S13X": 105.09, "S13Y": 29.5, "P1H": 71.55, "P2Y": 40.25,
    "RLX": None, "RLY": None, "RLR": 180, "S11X": 66.3, "S11Y": 33.0, "S5X": 122.75, "S5Y": 91.75, "S1X": 179.7, "S1Y": 44.5, "S12X": 186.6, "S12Y": -8.0, "PBX": 166.0, "AMX": 147.75, "AMY": -11.9,
    "A1X": None, "A2X": None, "P1X": None, "VPK": None, "GAP2": 3.2, "CYG": 0.3, "BYG": 0.0, "JAX": 131.1, "JPX": 155.3, "JY": 40.0, "N1X": 120.59, "N1Y": 8.25, "BTY": None, "BTX": 154.5, "BTR": 0, "TSX": 48.4, "TSY": 0.25, "ADX": 112.0, "ADY": None, "ADR": 0, "PSX": 166.25, "PSY": -46.2, "IN2DY": 0.75, "A2DY": 0.5, "P1BX": 78.1, "A1BX": 128.0, "RBX": 103.0, "P2BX": 155.0, "A2TX": 131.125, "A2TY": 63.5, "A1SX": 129.25, "A2SX": 133.0, "W_CHB": 8.0, "W_PV_POS": 7.75, "W_P": 6.75, "W_SL": 8.0, "W_SLV": 9.0, "W_PI": 5.0, "VPX": 188.0, "VPY": -10.5, "VPAX": 107.3, "VPAY": 2.25, "VSLX": 102.4, "VPIX": 107.3, "VPIXW": 106.9, "VPMY": 44.0, "W_RET": 10.0, "W_CHG": 12.0, "VPB": 0, "NP1X": 58.4, "NP1Y": None, "ORD": 1, "LTOP": 1, "R5X": 22.4, "R5Y": 72.8, "BTG": 0.45,
}
for k_ in list(T):
    if "--" + k_ in sys.argv:
        T[k_] = float(sys.argv[sys.argv.index("--" + k_) + 1])
CHG_LAYERS = ("bottom", "top")      # round 22: charger rail as a bottom trunk (R21.7 item 2)
STAGE = int(sys.argv[sys.argv.index("--stage") + 1]) if "--stage" in sys.argv else 3


# round 29 (D-054, critic overnight_5 M4): the router keeps PV-voltage copper 1.0 mm (+ 0.05 raster margin) from foreign pads, strips and via fields,
# as checker V10 tests. floorplan_gen.Gen.raster (untouched) hard-codes 0.55 for the 0.5 mm rule: its source is re-compiled here with that one
# figure replaced; nothing else of it changes.
import inspect  # noqa: E402
import textwrap  # noqa: E402
_RSRC = textwrap.dedent(inspect.getsource(fg.Gen.raster))
assert _RSRC.count("0.55 if") == 3, "floorplan_gen.Gen.raster changed: review the V17 PV-clearance patch"
_RNS = dict(vars(fg))
_RNS["PV_KEEP"] = c10.PV_CLR + 0.05
exec(compile(_RSRC.replace("0.55 if", "PV_KEEP if"), fg.__file__ + " (raster, V17 PV 1.0 mm)", "exec"), _RNS)


class V9(g2.G2):
    raster = _RNS["raster"]


V16_DOCK_H = 27.62      # b04_iso_v7 height: the V16b tunables RLY 70.2 / BTY 68.65 were set on it; V17 adds the height the v8 cell gained


def arrange(H, name=None):
    c10.via_model()      # round 29 (critic M6): every field at the project via, 0.3 / 0.85 mm on a 1.3 mm pitch, 0.9596 A per via (checker V10 uses the same)
    dropped = ["b12_boost_a", "conn_starlink", "conn_starlink_mf2", "b13_spares", "conn_spare", "ui_env",
               # round 27: the round-26 module files replaced by their V7 versions (scripts/build_modules_v7.py) and the emptied humidity-sensor module
               "b03_bar", "b11_pi_sig", "b15_sht40", "b04_iso", "b03_iso", "b03_iso_m", "b01_charger_a", "b01_ts2", "ui_button", "b12_switch", "b10_pi_a",
               # round 29: the V7 files replaced by their v8 versions (scripts/build_modules_v8.py)
               "b03_bar_v7", "b03_iso_v7", "b03_iso_m_v7", "b04_iso_v7", "b01_charger_a_v7", "b01_ts2_v7", "b02_pv", "b04_adc", "b10_pi_a_v7", "ui_audiomoth", "b01_rail", "b12_switch_v7"]      # scope names the checker reads (boost: SL_OUT alias; spares: their three buses are not asked); none has a module file
    dropped += (["b02_pv_v8"] if T.get("PVRET") else ["b02_pv_v9", "b02_pvret_v9"])      # round 34: the PV block in one or two placements
    fp.scope_alias(dropped)
    g = V9(name or "V17_D%g" % H, H, "outline V8 (5 posts), band 174 x %.0f mm, one-sided, netlist D-046..D-060: four pack columns with the charge shunts in the cells, OV barrier strip, bank bar on top, 2 oz / 1 oz, GND plane on inner 1; round 29" % H,
           dropped=dropped, outline_file=OUTLINE, W=174.0)
    g.boost, g.one = False, False
    g.L.update(one_sided=True, variant="V9", one_pack=False)
    g.L["stackup"] = dict(outer_oz=2, inner_oz=1, source="DECISIONS D-031 (agent's pick, needs Adi); state/calcs/layer_count.md V6g stack-up table; state/calcs/trace_widths.md section 1 'Outer 2 oz'")
    g.L["gnd_plane"] = dict(layer="inner1", net="GND", source="state/calcs/layer_count.md V6g 'Plane rules' 1: inner 1 is GND only, one solid plane", cuts=[])
    P = g.place
    es = lambda id, module, xb, instance=None, why="": P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    FY, CY = T["FY"], T["CYC"]
    ch = MODS["b01_charger_a_v8"]["bounding_box"]
    wd = MODS["b04_iso_v8"]["bounding_box"]["w"]
    dH = MODS["b04_iso_v8"]["bounding_box"]["h"] - V16_DOCK_H
    # front ends: fuse battery pad (rot 180: 3.4 mm from the low-Xb end) straight over the header's + pin (A header 3.0, dock header 3.2 from its low-Xb end).
    # cells: pack-node entry lane centred on the front end's pack-node lane (A cell = fe + 6.9; dock cell = fe + 16.85 - (wd - 10)).
    # Order right to left: dock R | (Starlink group under the gap kept for post S13) | A1 | A2 | dock L (its header jogs right of its front end)
    # round 23: each cell is put so that its free entry lane (the widest gap between part courtyards in its small-part zone, read from the module file)
    # stands centred over its front end's declared pack-node lane 'pkout' (read from the module file); no offset is typed
    fe_c = lane_c("b03_in", "pkout")
    eA1, eA2, eP = entry_c("b03_iso_v8", "1"), entry_c("b03_iso_v8", "2"), entry_c("b04_iso_v8", "1")
    hA, hP = MODS["b03_iso_v8"]["bounding_box"]["h"], MODS["b04_iso_v8"]["bounding_box"]["h"]
    fh = MODS["b03_in"]["bounding_box"]["h"]
    A1X = T["A1X"] if T["A1X"] is not None else T["A1F"] + fe_c - eA1
    A2X = T["A2X"] if T["A2X"] is not None else T["A1F"] + 20.6 + fe_c - eA2
    P1X = T["P1X"] if T["P1X"] is not None else T["P1F"] + fe_c - eP
    eP2 = entry_c("b04_iso_l_v8", "1")
    P2X = A2X + 20.0 + T["GAP2"]
    p2f = P2X - (fe_c - eP2)
    A2Y = FY + T["IN2DY"] + fh + T["CYG"]
    CY = max(CY, FY + fh + T["CYG"])
    P("inP1", "b04_in", T["P1F"], FY, 180, instance="1", why="dock R front end over its header: fuse battery pad on the + pin, pack-node lane up into the P1 cell")
    P("in1", "b03_in", T["A1F"], FY, 180, instance="1", why="battery A1 front end over its header; the gap right of it holds post S13")
    P("in2", "b03_in", T["A1F"] + 20.6, FY + T["IN2DY"], 180, instance="2", why="battery A2 front end over its header (round 22: %.2f mm higher, so that PORT2 (bottom) passes between the dock L header's ground pin and this fuse holder's courtyard on the 0.25 mm router raster)" % T["IN2DY"])
    P("inP2", "b04_in", p2f, FY, 180, instance="2", why="dock L front end under its cell; its header stands %.1f mm to the right (the stretch ends at Xb 147): PORT2 jogs on the bottom" % (p2f + 3.4 - T["P2H"] - 3.2))
    es("conn_dockR", "conn_dock", T["P1H"] if T["P1H"] is not None else T["P1F"] + 0.2, "R", "dock R header under its front end (stretch Xb 68.5..147)")
    es("conn_battery", "conn_battery", T["A1F"] + 0.4, "1", "battery A1 header under its front end")
    es("conn_battery2", "conn_battery", T["A1F"] + 20.6 + 0.4, "2", "battery A2 header under its front end")
    es("conn_dockL", "conn_dock", T["P2H"], "L", "dock L header at the left end of the stretch")
    es("conn_starlink", "conn_starlink_dir", T["SLX"], None, "Starlink header group (shallow, round 21) between the dock R and battery A1 headers, under post S13's gap")
    P("isoP1", "b04_iso_v8", P1X, CY, 180, instance="1", why="P1 isolation cell above its front end: its entry lane centred over the front end's 6.5 mm pack-node lane (round 23, computed), Dd drains up")
    P("isoA1", "b03_iso_v8", A1X, CY, 180, instance="1", why="A1 isolation cell (round 29: no longer mirrored, Dc + shunt at its dock R end) above its front end: entry lane centred over the front end's lane (computed)")
    P("isoA2", "b03_iso_v8", A2X, max(CY, A2Y), 180, instance="2", why="A2 isolation cell above its front end: entry lane centred over the front end's lane (round 23, computed)")
    P("isoP2", "b04_iso_l_v8", P2X, T["P2Y"], 180, instance="1", why="P2 isolation cell at the left end above its front end, %.1f mm from the A2 cell (the dock L charge diode faces that gap)" % T["GAP2"])
    BY = max(CY + hA, max(CY, A2Y) + hA) + T["BYG"]
    P("bar", "b03_bar_v8", T["BX"], BY, 180, why="bank bar across the tops of the A cells (round 23: Xb %.1f.., clear of the boss notch at Xb 138.6..149 whose top is D - 8): the A1 and A2 drains stand on its lane; the dock cells reach its two ends; load exit up" % T["BX"])
    SWY = T["SWY"] if T["SWY"] is not None else FY - MODS["b12_switch_v8"]["bounding_box"]["h"] - 0.25      # round 27: in the pocket under the passage, its top 0.25 under the front ends
    P("switch", "b12_switch_v8", T["SWX"], SWY, int(T["SWR"]), why="Starlink switch (round 27, re-packed 7.6 mm wide) in the pocket between the Starlink header group and J301, under the passage between the dock R and A1 front ends: VBAT_SYS straight down the dock R / A1 gap onto its VS lane, OUT pins (SL_VIN) toward JP1201 over the header group; the pocket's left 2.5 mm column stays free for the Pi load bus")
    sw_top = SWY + MODS["b12_switch_v8"]["bounding_box"]["h"]
    # round 29: the rail parts over the dock R cell with room for the F_BB_P1 field (two rows at the project 1.3 mm pitch) between, 0.25 mm each side
    RLY = T["RLY"] if T["RLY"] is not None else round(CY + hP + 0.25 + 2 * c5.VIA_PITCH + 0.25, 2)
    # charger and right side
    CHY = H - 8.0 - fp.EDGE - ch["h"]
    P("charger", "b01_charger_a_v8", 0.8, CHY, 180, why="charger along the top right under the hinge notch: PV in at its right end, JP101 at its lower left corner")
    P("conn_pv", "conn_pv", -12.21, 0.5 - 25.25, 180, why="PV header on the right leg's top edge (as round 17 / 18)")
    if T.get("PVRET"):      # round 32c (V18): the PV return block (Q201 + D205 along its axis) below the PV header, where the leg is 36 mm wide
        P("pvret", "b02_pvret_v9", T["PVRET"][0], T["PVRET"][1], 0, why="PV return block (round 32c): reverse FET Q201 with D205 along its drain-source axis (NEW_PARTS_D061.md, coordinator), below the PV header in the leg's lower end")
    P("pv", T.get("PVMOD", "b02_pv_v8"), T.get("PVX", 2.95), -23.35, 180, why="PV block LEFT of the PV header, turned 180 (as round 18); round 31: its fuse end where V16b had it, the block growing up into the band's free right end with D204 / D205 / D206 (D-053, D-062)")
    RLX = T["RLX"] if T["RLX"] is not None else round(T["BX"] - MODS["b01_rail_v8"]["bounding_box"]["w"], 2)      # round 29: its VBAT_SYS end against the bar's W end
    P("rail", "b01_rail_v8", RLX, RLY, int(T["RLR"]), why="charger-rail parts (round 23) turned %d above the switch, beside the bar's shunt end: JP104 (VBAT_SYS) toward the shunt's system pad, CHG_BUS up from the trunk through the dock R / A1 gap" % int(T["RLR"]))
    P("ts2", "b01_ts_v8", T["TSX"], CHY + ch["h"] + T["TSY"], why="pack temperature window comparators A2 (U102) and A1 (U104, D-050) in one flat strip in the band between the charger's quiet (signal) edge and the top edge, beside post S4")
    bar_top = BY + MODS["b03_bar_v8"]["bounding_box"]["h"]
    P("adc", "b04_adc_v8", T["ADX"], T["ADY"] if T["ADY"] is not None else bar_top + 0.25, int(T["ADR"]), why="wing-NTC / Starlink-sense ADC (with R1212, D-052) above the bank bar beside the monitors U501 / U502 on bus A (round 29: its V16b place over the dock R cell is the OV barrier's)")
    # round 29 (D-046): the OV barrier strip in the gap between the charger's exit corner (JP101) and the dock R cell, standing on the dock R front end
    ovw = MODS["b01_ovp_v8"]["bounding_box"]["w"]
    ovx = P1X - ovw
    if ovx < 0.8 + ch["w"] - 1e-6:
        raise SystemExit("V17: the OV barrier strip (%.2f mm) does not fit between the charger (Xb %.2f) and the dock R cell (Xb %.2f)" % (ovw, 0.8 + ch["w"], P1X))
    P("ovp", "b01_ovp_v8", ovx, FY + fh, 0, why="D-046 charger-output OV barrier: U105 + Q108 / Q109 in the %.2f mm gap between the charger's exit corner and the dock R cell; CHG_LINK from JP101 pin 2 into its top field square (bottom layer), CHG_BUS out of its bottom field square onto the trunk" % (P1X - 0.8 - ch["w"]))
    NP1Y = T["NP1Y"] if T["NP1Y"] is not None else H - 8.0 - fp.EDGE - ch["h"] - MODS["b04_ntc"]["bounding_box"]["h"]
    P("ntcP1", "b04_ntc", T["NP1X"], NP1Y, instance="1", why="dock R wing NTC input (round 27) under the charger's lower left corner, right of the dock R header (lead arrives with the dock lead)")
    P("ntc1", "b03_ntc", T["N1X"], T["N1Y"], instance="1", why="pack A1 NTC header (round 27) over the A2 NTC header between the two battery headers (the Starlink switch took its place beside J1201)")
    P("ntc2", "b03_ntc", T["A1F"] + 12.25, 1.0, instance="2", why="pack A2 NTC header between the A1 and A2 battery headers")
    P("ntcP2", "b04_ntc", 147.1, 1.25, instance="2", why="dock L wing NTC input left of the dock L header, under the AudioMoth port")
    # left end and left leg
    P("audiomoth", "ui_audiomoth_v8", T["AMX"], T["AMY"], why="AudioMoth port at the band's lower left, under the dock L front end, above the Pi buck")
    P("conn_pi", "conn_pi", 151.5, -51.5, 90, why="Pi harness header (20 circuits) on the left leg's inner edge, Yb -51.5..-16.3, plug toward -Xb (enclosure, 2 Dec)")
    P("pi", "b10_pi_a_v8", T["PBX"], -12.07 - MODS["b10_pi_a_v8"]["bounding_box"]["h"], why="Pi regulator in the left leg beside the harness header (22.4 mm wide since round 21: link upright)")
    P("pisig", "b11_pi_sig_v7", T["PSX"], T["PSY"], why="Pi harness signal cluster in the leg under the regulator, beside the header's signal pins")
    hL = MODS["b04_iso_l_v8"]["bounding_box"]["h"]
    BTY = (T["BTY"] if T["BTY"] is not None else round(T["P2Y"] + hL + 0.78 + (c5.VIA_PITCH - 1.0) + T["BTG"], 2))      # round 29: V16b's 0.78 mm over the dock L cell for the one-row F_BB_P2 field, + what the 1.3 mm pitch adds
    P("button", "ui_button_v7", T["BTX"], BTY, int(T["BTR"]), why="panel button group (round 27: one row, 6.6 mm deep) on the top of the dock L cell, under the hinge cut-out's D - 8, %0.f mm from its lead point (184, 64)" % 0)
    g.row_spare = 0.0
    g.rest_avoid = {"conn_dockL": [(140.0, 18.5, 157.0, 26.0)]}      # round 22: PORT2 runs on the bottom from the + pin along Yb 19..25 to the fuse (in2's fuse holder closes the bottom above Yb 25.5)
    g.geo = dict(FY=FY, CY=CY, BY=BY, CHY=CHY)
    return g


def _placed(module, inst=None, rot=180):
    d = dict(id="t", module=module, xb=0.0, yb=0.0, rot=rot, mirror=False, side="top")
    if inst:
        d["instance"] = inst
    return fp.Placed(d, MODS[module])


def lane_c(module, name):
    """Xb centre of a declared lane of the module, placed at Xb 0 turned 180."""
    z = next(z for z in _placed(module).lanes if z["name"] == name)
    return (z["r"][0] + z["r"][2]) / 2


def entry_c(module, inst=None):
    """Xb centre of a cell's free entry lane (module at Xb 0, turned 180): the widest gap between the part courtyards below its pack-node strip."""
    p = _placed(module, inst)
    pk = next(z for z in p.lanes if z["name"] == "pk")["r"]
    rs = sorted((q["r"][0], q["r"][2]) for q in p.parts if q["r"][3] <= pk[1] + 1e-6)
    gaps, x = [], 0.0
    for a, b in rs:
        if a > x + 1e-9:
            gaps.append((a - x, x, a))
        x = max(x, b)
    if x < p.W - 1e-9:
        gaps.append((p.W - x, x, p.W))
    w, a, b = max(gaps)
    return (a + b) / 2


POST_MOVES = {"S4": (44.9, "D-3.5", "solar audit M6 / critic overnight_5 M2: at (40, D-3.5) the post clamped the board 1.7 mm from the charger QFN U101 (1063 microstrain worst case, plate model); 4.9 mm along the top edge (inside the outline file's 5 mm post tolerance, `screws`) the worst case drops to 722 microstrain; the TS comparator strip moves right of its keep-out")}


def posts(g):
    """Round 27: the posts are the outline file's list (outline V8, 5 posts), placed where the file says; no move."""
    O = g.O
    ids = O.d.get("screw_ids") or ["S%d" % (k + 1) for k in range(len(O.d["screws_fixed"]))]
    why = {m["id"]: m["why"] for m in O.d.get("screw_moves", []) if "id" in m}
    for sid, (x, y) in zip(ids, O.d["screws_fixed"]):
        nx, ny = O.ev(x), O.ev(y)
        if sid in POST_MOVES:      # round 30 (solar audit M6): the move is the board session's proposal; the enclosure session has not taken it yet
            mx, my, mwhy = POST_MOVES[sid]
            g.screw(sid, mx, O.ev(my), (nx, ny), "enclosure post MOVED by round 30 from (%.2f, %.2f): %s" % (nx, ny, mwhy))
            continue
        g.screw(sid, nx, ny, (nx, ny), "enclosure post (outline V8): %s" % why.get(sid, ""))


def rest_j1001(g):
    """Round 28b (CRITIC 2026-12-04 M2): one board rest under the board beside the FAR end of J1001 (the end away from post S9 at (150.5, -56.5)),
    found with the same filters as floorplan_gen.Gen.furniture's rest search (inside the outline 0.5 mm, clear of through-hole joints by 0.6 mm and of
    underside parts, out of the rail bands, 5.6 mm from posts, 4.5 mm from other rests, within REST_NEAR - 2 of the header box), scored by the distance
    to the middle of the header's far end. Placed before the buses, so the router keeps the bottom copper off it."""
    L, O = g.L, g.O
    p = g.P["conn_pi"]
    th = g.thpads()
    bp = g.parts("bottom")
    far = ((p.box[0] + p.box[2]) / 2, p.box[3])      # Yb -16.34 end (S9 is at the Yb -56.5 end)
    best = None
    for iy in range(0, 2 * 24 + 1):
        for ix in range(0, int((p.box[2] - p.box[0] + 24) * 2) + 1):
            x, y = p.box[0] - 12.0 + ix * 0.5, p.box[3] - 12.0 + iy * 0.5
            if not O.rect_inside((x - 2.0, y - 2.0, x + 2.0, y + 2.0), 0.5 - 1e-9) or fp.pt_rect(x, y, p.box) > fp.REST_NEAR - 2.0:
                continue
            if any(fp.pt_rect(x, y, d["r"]) < 2.0 + 0.6 for _, _, d in th):
                continue
            if any(fp.pt_rect(x, y, q["r"]) < 2.0 + 0.1 for _, q in bp):
                continue
            if any(pp.side == "bottom" and fp.pt_rect(x, y, pp.box) < c5.REST_R + c5.POST_CLR + 0.05 for pp in g.P.values()):
                continue
            if any(fp.intent()["v"].get(d["net"], 0) > fp.HV_V and fp.pt_rect(x, y, d["r"]) < c5.REST_R + c5.HV_METAL for _, _, d in th):
                continue
            rr = (x - 2, y - 2, x + 2, y + 2)
            if fp.band_hit(rr, False) or fp.band_hit(rr, True):
                continue
            if any(math.hypot(x - s["xb"], y - s["yb"]) < 5.6 for s in L["screws"]) or any(math.hypot(x - s["xb"], y - s["yb"]) < 4.5 for s in L["rests"]):
                continue
            sc = math.hypot(x - far[0], y - far[1])
            if best is None or sc < best[0]:
                best = (sc, x, y)
    if best:
        L["rests"].append({"id": "R%d" % (len(L["rests"]) + 1), "xb": round(best[1], 2), "yb": round(best[2], 2), "for": "conn_pi",
                           "why": "round 28b, CRITIC 2026-12-04 M2: J1001 mate force up to 160 N (Molex PS-43045 item 7); beside the header's far end, %.1f mm from its middle" % best[0]})
    else:
        L["notes"].append("round 28b: no place found for a rest beside J1001's far end")


def rest_charger(g):
    """Round 29 (critic overnight_5 M2): one board rest under the board below the charger's lid zone, so that the lid gap-pad force over Q101 / Q102,
    Q103 / Q104 and L101 (state/placement/ENCLOSURE_PAD_FORCES.md, up to 85 N) goes straight into the shell instead of bending the charger wing
    round post S4. Same filters as rest_j1001 (inside the outline 0.5 mm, 0.6 mm clear of through-hole joints, clear of underside parts and rail
    bands, 5.6 mm from posts, 4.5 mm from other rests) and 3 mm (REST_R + HV_METAL) from every PV-voltage pad on either side; scored by the distance
    to the force-weighted centre of the three lid contacts (nominal forces of ENCLOSURE_PAD_FORCES.md: 8, 8, 5 N)."""
    L, O = g.L, g.O
    th = g.thpads()
    bp = g.parts("bottom")
    cs = []
    for st, f in zip(L.get("lid_steps", []), (8.0, 8.0)):
        r = st["inner"]
        cs.append(((r["xb0"] + r["xb1"]) / 2, (r["yb0"] + r["yb1"]) / 2, f))
    for pd in L.get("pedestals", []):
        if "L101" in pd.get("what", ""):
            cs.append(((pd["xb0"] + pd["xb1"]) / 2, (pd["yb0"] + pd["yb1"]) / 2, 5.0))
    if not cs:
        L["notes"].append("round 29: no lid contacts found: no charger rest")
        return
    W_ = sum(c[2] for c in cs)
    tx, ty = sum(c[0] * c[2] for c in cs) / W_, sum(c[1] * c[2] for c in cs) / W_
    cx_, cy_ = tx, ty
    if T["R5X"] is not None:      # round 29: the target picked by the plate model (state/calcs/board_flex_v17.md, rest sweep); the filters below still decide
        tx, ty = T["R5X"], T["R5Y"]
    feas = []
    hv = [d for p_, q_, d in g.ctx().pads if fp.intent()["v"].get(d["net"], 0) > fp.HV_V]
    best = None
    for iy in range(-30, 31):
        for ix in range(-40, 41):
            x, y = tx + ix * 0.5, ty + iy * 0.5
            if not O.rect_inside((x - 2.0, y - 2.0, x + 2.0, y + 2.0), 0.5 - 1e-9):
                continue
            if any(fp.pt_rect(x, y, d["r"]) < 2.0 + 0.6 for _, _, d in th):
                continue
            if any(fp.pt_rect(x, y, q["r"]) < 2.0 + 0.1 for _, q in bp):
                continue
            if any(fp.pt_rect(x, y, d["r"]) < c5.REST_R + c5.HV_METAL for d in hv):
                continue
            rr = (x - 2, y - 2, x + 2, y + 2)
            if fp.band_hit(rr, False) or fp.band_hit(rr, True):
                continue
            if any(math.hypot(x - s_["xb"], y - s_["yb"]) < 5.6 for s_ in L["screws"]) or any(math.hypot(x - s_["xb"], y - s_["yb"]) < 4.5 for s_ in L["rests"]):
                continue
            sc = math.hypot(x - tx, y - ty)
            feas.append((round(x, 2), round(y, 2)))
            if best is None or sc < best[0]:
                best = (sc, x, y)
    g.rest_feasible = feas
    if best:
        L["rests"].append({"id": "R%d" % (len(L["rests"]) + 1), "xb": round(best[1], 2), "yb": round(best[2], 2), "for": "charger lid zone",
                           "why": "round 29, critic overnight_5 M2: carries the lid gap-pad force of the charger's FET steps and L101 pedestal (up to 85 N, ENCLOSURE_PAD_FORCES.md) into the shell; the feasible place nearest the target (%.1f, %.1f) (the plate model's lowest-strain place, state/calcs/board_flex_v17.md; the force-weighted centre of the lid contacts is (%.1f, %.1f)), 3 mm or more from every PV-voltage pad" % (tx, ty, cx_, cy_)})
    else:
        L["notes"].append("round 29: no place found for a rest under the charger's lid zone")


def rest_at(g, ref, label, why, dx=0.0, dy=0.0):
    """Round 30 (checker V10b `screw rule`: a 20 N push at a top-entry header): one board rest under the board as near the part's centre as the
    rest filters of rest_j1001 allow (outline 0.5 mm, 0.6 mm from through-hole joints, underside parts, rail bands, 5.6 mm from posts, 4.5 mm from
    rests, PV-voltage pads 3 mm)."""
    L, O = g.L, g.O
    q = next(q for p_ in g.P.values() for q in p_.parts if q["ref"] == ref)
    tx, ty = q["cx"] + dx, q["cy"] + dy
    th, bp = g.thpads(), g.parts("bottom")
    hv = [d for p_, q_, d in g.ctx().pads if fp.intent()["v"].get(d["net"], 0) > fp.HV_V]
    best = None
    for iy in range(-24, 25):
        for ix in range(-24, 25):
            x, y = tx + ix * 0.5, ty + iy * 0.5
            if not O.rect_inside((x - 2.0, y - 2.0, x + 2.0, y + 2.0), 0.5 - 1e-9):
                continue
            if any(fp.pt_rect(x, y, d["r"]) < 2.0 + 0.6 for _, _, d in th) or any(fp.pt_rect(x, y, b["r"]) < 2.1 for _, b in bp):
                continue
            if any(fp.pt_rect(x, y, d["r"]) < c5.REST_R + c5.HV_METAL for d in hv):
                continue
            rr = (x - 2, y - 2, x + 2, y + 2)
            if fp.band_hit(rr, False) or fp.band_hit(rr, True):
                continue
            if any(math.hypot(x - s_["xb"], y - s_["yb"]) < 5.6 for s_ in L["screws"]) or any(math.hypot(x - s_["xb"], y - s_["yb"]) < 4.5 for s_ in L["rests"]):
                continue
            sc = math.hypot(x - tx, y - ty)
            if best is None or sc < best[0]:
                best = (sc, x, y)
    if best:
        L["rests"].append({"id": "R%d" % (len(L["rests"]) + 1), "xb": round(best[1], 2), "yb": round(best[2], 2), "for": label, "why": why + " (%.1f mm from %s's centre)" % (best[0], ref)})
    else:
        L["notes"].append("round 30: no place for a rest under %s" % ref)


def enclosure(g):
    """Round 29: the pedestals with their parts (L101; the optional L1001 pedestal of ENCLOSURE_PAD_FORCES.md, over its body + 0.5 mm), and one
    `enclosure` block in board frame Xb / Yb for the enclosure session: screws, rests, pedestals, lid steps, outline file and D."""
    L = g.L
    for pd in L.get("pedestals", []):
        if "ref" not in pd:
            for p_ in g.P.values():
                for q in p_.parts:
                    if q["ref"] in ("L101", "L1201") and fp.ov(q["body"], (pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"])):
                        pd["ref"] = q["ref"]
    q = g.P["pi"].part("L1001")
    if q:
        b = q["body"]
        L["pedestals"].append(dict(ref="L1001", xb0=round(b[0] - 0.5, 2), yb0=round(b[1] - 0.5, 2), xb1=round(b[2] + 0.5, 2), yb1=round(b[3] + 0.5, 2), clear=round(q["h"] + 1.0, 2),
                                   what="Pi buck inductor L1001 (optional pedestal, ENCLOSURE_PAD_FORCES.md: 0.75 -> 1.0 mm pad): body + 0.5 mm, underside %.1f mm above the board (1.0 mm pad on the %.1f mm inductor); board frame from the checker's transform (critic overnight_5 M3: the enclosure's reader mirrored it)" % (q["h"] + 1.0, q["h"])))
    L["enclosure"] = dict(
        frame="board frame Xb / Yb of %s at D %g (Xb = enclosure x + 87, Yb = enclosure y + 54.5); every rectangle [xb0, yb0, xb1, yb1] mm" % (OUTLINE, g.H if hasattr(g, "H") else 0),
        outline_file=OUTLINE, D=None,
        screws=[dict(id=s_["id"], xb=s_["xb"], yb=s_["yb"]) for s_ in L["screws"]],
        rests=[dict(id=r_["id"], xb=r_["xb"], yb=r_["yb"], dia=4.0, **{"for": r_.get("for", "")}) for r_ in L["rests"]],
        pedestals=[dict(ref=pd.get("ref"), rect=[pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]], underside_mm=pd.get("clear")) for pd in L["pedestals"]],
        lid_steps=[dict(name=st["name"], fets=st["fets"], inner=[st["inner"][k] for k in ("xb0", "yb0", "xb1", "yb1")], inner_clear_mm=st["inner"].get("clear_mm"),
                        outer=[st["outer"][k] for k in ("xb0", "yb0", "xb1", "yb1")], outer_clear_mm=st["outer"].get("clear_mm")) for st in L.get("lid_steps", [])],
        note="checked by checker V10 `enclosure`: every pedestal lies over its named part's body, every lid step's 2.0 mm step over its named FETs")


def finish(g, place_only=False):
    posts(g)
    g.furniture()
    rest_j1001(g)
    rest_charger(g)
    rest_at(g, "J1701", "button", "round 30, checker V10b screw rule: a 20 N push at the top-entry panel-button header J1701 deflected the board 1.19 mm (plate model, limit 0.5 mm): a rest under it, no post. Aimed 4.5 mm toward the left edge, off the bottom path BAT_BANK_P2 takes from the Q433 tab (rests keep bottom copper away)", dx=4.5)
    enclosure(g)
    LB = g.O.d["lid_bosses"]
    g.L["bosses"] = [[g.O.ev(a), g.O.ev(b)] for a, b in LB["plain_bosses_xb"]]
    g.L["bosses_note"] = "the outline file's notches (the lid bosses stand where the board is cut away)"
    g.L["leads"] = []
    lp = g.O.d["lead_points"]
    for m, r in (("audiomoth", "J1401"), ("audiomoth", "J1402"), ("ntcP2", "J432"), ("ntcP1", "J402"), ("ntc1", "J101"), ("ntc2", "J102"), ("button", "J1701")):
        rule = c5.LEAD_RULES[r]
        if rule[1][0] == "point":
            st = [g.O.ev(v) for v in lp[r]]
        else:
            pc, qc = g.find(rule[1][1])
            st = [qc["cx"], pc.face[1]] if pc.out[0] == 0 else [pc.face[0], qc["cy"]]
        g.L["leads"].append(dict(module=m, ref=r, what=rule[0], start=[round(v, 2) for v in st]))
    if not place_only:
        buses(g)
    return g


def clen(c):
    return sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c["rects"])


def touch_ok(r):
    """End test of a strip that must TOUCH the via field r: its end square overlaps the field."""
    def mk(h):
        return lambda x, y, tx, ty: min(x + h, r[2]) - max(x - h, r[0]) > 0.2 and min(y + h, r[3]) - max(y - h, r[1]) > 0.2
    return mk


def field_on(g, fid, net, amps, rect, what, prefer=None):
    """A via field of `net` that touches the strip rectangle `rect` (dict), as near `prefer` as it can be. Returns (field, junction name) or (None, None)."""
    r = c5.rr(rect)
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    horiz = rect["flow"] == "x"
    pts = []
    n = int(((r[2] - r[0]) if horiz else (r[3] - r[1])) / 0.5) + 1
    for i in range(n):
        pts.append((r[0] + 0.5 * i, cy) if horiz else (cx, r[1] + 0.5 * i))
    if prefer:
        pts.sort(key=lambda p: abs(p[0] - prefer[0]) + abs(p[1] - prefer[1]))
    for pt in pts:
        nf, nn = len(g.L["via_fields"]), len(g.L["notes"])
        f = fg._field(g, fid, net, amps, pt, what, maxd=1.0)
        del g.L["notes"][nn:]
        if f and c5.gap(c5.rr(f), r) < 1e-6:
            g.L["junctions"][fid] = [round((f["xb0"] + f["xb1"]) / 2, 2), round((f["yb0"] + f["yb1"]) / 2, 2)]
            return f, fid
        del g.L["via_fields"][nf:]
    g.L["notes"].append("NO via field of %s touching %s found: %s" % (net, fid, what))
    return None, None


def buses(g):
    P = g.P
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    g.L["junctions"] = {}
    g.L["junction_note"] = "G_* junctions are the centres of ground via fields; F_* of power via fields"
    R = g.route
    ids = lambda: {c["id"]: c for c in g.L["corridors"]}

    def first(cid, net, amps, a, b, tries, **kw):
        for layer, width, gates, why in tries:
            n0 = len(g.L["unrouted"])
            c = R(cid, net, layer, amps, a, b, width=width, gates=gates, why=why, **kw)
            if c:
                return c
            if (layer, width, gates, why) != tries[-1]:
                del g.L["unrouted"][n0:]
        return None

    def pick(cid, net, layers, amps, a, b, **kw):
        cand = []
        for layer in layers:
            n0 = len(g.L["unrouted"])
            c = R(cid, net, layer, amps, a, b, **kw)
            del g.L["unrouted"][n0:]
            if not c:
                continue
            ln = clen(c)
            pa, pb = g.target(a), g.target(b)
            man = min(abs(u[0] - v[0]) + abs(u[1] - v[1]) for u in pa for v in pb)
            g.L["corridors"].remove(c)
            cand.append((ln > fp.DETOUR[0] * man + fp.DETOUR[1] - 12.0, ln, c))
            if not cand[-1][0]:
                break
        if not cand:
            g.L["unrouted"].append(dict(id=cid, why="no free strip on %s" % " or ".join(layers)))
            return None
        c = min(cand, key=lambda t: t[:2])[2]
        g.L["corridors"].append(c)
        return c

    def small_rails(only3v3=False, mods=None, nets=None):
        X = g.ctx()
        ispow = c6.power_pred(X)
        for n in sorted(X.netmods):
            if nets is not None and n not in nets:
                continue
            ms = sorted(X.netmods[n])
            if len(ms) < 2 or not (c6.is_rail(n) or ispow(n)) or (n == "+3V3_AON") != only3v3:
                continue
            have = {c[e].get("module") for c in g.L["corridors"] if c5.cnet(c) == n or n in c.get("carries", []) for e in ("from", "to")} - {None}
            todo = [m for m in ms if m not in have and (mods is None or m in mods)]
            if not todo:
                continue
            hub = sorted(have)[0] if have else ("pi" if "pi" in ms else ms[0])
            g_have = [hub] + [m for m in have if m != hub]
            rail16(g, n, todo + g_have[:1], g_have[0], width=0.3, amps=0.01, have=g_have, prefix="R_" + n.strip("+")[:8])

    def ret(bus, a=None, b=None, amps=None, width=None, layers=("bottom", "inner1"), why="", pa=None, pb=None, also=(), via=()):
        """Ground return of a bus between ground via fields at its ends (or the given ends), `width` wide (default: the width for its current)."""
        bs = [c for c in g.L["corridors"] if c["id"] in ([bus] if isinstance(bus, str) else bus)]
        if not bs:
            return None
        names = [c["id"] for c in bs]
        g.L["unrouted"] = [u for u in g.L["unrouted"] if u["id"] != "GND_" + names[0]]
        amps = amps or max(c["amps"] for c in bs) * (2 if "doubled_with" in bs[0] and len(bs) > 1 else 1)
        l0, l1 = c5.centre_line(bs[0]), c5.centre_line(bs[0])
        nf, nj = len(g.L["via_fields"]), set(g.L["junctions"])
        ends = []
        names = names + [n_ for n_ in also if n_ in ids()]
        for k, (spec, pt) in enumerate(((a, pa or l0[0]), (b, pb or l1[-1]))):
            if spec is not None:
                ends.append(spec)
                continue
            jn = "G_%s_%d" % (names[0], k)
            f = fg._field(g, jn, "GND", amps, pt, "ground end of the return of %s" % " + ".join(names), maxd=7.0 if (pa, pb)[k] is None else 9.0)
            if not f:
                g.L["unrouted"].append(dict(id="GND_" + names[0], why="no place for a ground via field within 7 mm of the bus end (%.1f, %.1f)" % pt))
                del g.L["via_fields"][nf:]
                return None
            g.L["junctions"][jn] = [round((f["xb0"] + f["xb1"]) / 2, 2), round((f["yb0"] + f["yb1"]) / 2, 2)]
            ends.append(dict(junction=jn))
        blen = clen(bs[0])
        kept = None
        for layer in layers:
            for w_ in (list(width) if isinstance(width, (list, tuple)) else ([width] if width else [])) + [None]:
                n0 = len(g.L["unrouted"])
                c = R("GND_" + names[0], "GND", layer, amps, ends[0], ends[1], width=w_, returns_for=names, via=via,
                      why=why or "ground return of %s, beside it, between ground via fields / through-hole ground pins" % " + ".join(names))
                del g.L["unrouted"][n0:]
                if c:
                    break
            if not c:
                continue
            if clen(c) <= fp.RETURN_LEN[0] * blen + fp.RETURN_LEN[1]:
                if kept:
                    g.L["corridors"].remove(kept)
                return c
            if kept is None or clen(c) < clen(kept):
                if kept:
                    g.L["corridors"].remove(kept)
                kept = c
            else:
                g.L["corridors"].remove(c)
        if kept:
            return kept
        del g.L["via_fields"][nf:]
        for j in set(g.L["junctions"]) - nj:
            del g.L["junctions"][j]
        g.L["unrouted"].append(dict(id="GND_" + names[0], why="no free return strip for %.1f A on %s" % (amps, " or ".join(layers))))
        return None

    bank = dict(module="bar", lane="bank")
    vload = dict(module="bar", lane="vload")
    # ---- 1. power: PV (as round 18 / 19)
    # round 30 (solar audit L2): PV + on the BOTTOM straight from the header's pin to the fuse, under the PV - strip (a pair: smallest loop); the V16b
    # top route round the back of the pin row (30 mm, loop about 150 mm2) only if the bottom has no room
    cp_ = first("PV_CONN_P", "PV_CONN_P", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"),
                [("bottom", w_, None, "PV + on the bottom straight from the header's pin under the PV - strip into the fuse, %.2f mm (a pair with PV_NEG, solar audit L2)" % w_) for w_ in (4.25, 4.0, 3.5, 3.0, 2.5, 2.0, 1.75)])
    if not cp_:
        first("PV_CONN_P", "PV_CONN_P", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"),
              [("top", w_, None, "PV + from the header's pin round the back of its pin row into the fuse, %.2f mm" % w_) for w_ in (4.25, 4.0, 3.75, 3.5, 3.25)],
              via=[(-13.5, -21.0), (-6.0, -26.75)])
    if T.get("PVRET"):      # round 32c: PV - onto the TVS column's PV_NEG pads, then on into the return block's FET drain
        first("PV_NEG", "PV_NEG", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", port="PV_NEG"),
              [(ly_, w_, None, "PV - from the header's pin onto the TVS column's PV_NEG port (D201 / D204), %s, %.2f mm (round 34)" % (ly_, w_)) for ly_ in ("top", "bottom") for w_ in (3.25, 3.1)])
        first("PV_NEG_Q", "PV_NEG", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pvret", net="PV_NEG", ref="Q201"),
              [(ly_, w_, None, "PV - from the header's PV- pin (through hole) down into the return block onto Q201's drain, %s, %.2f mm (round 34)" % (ly_, w_)) for ly_ in ("bottom", "top") for w_ in (3.5, 3.25, 3.1)])
        first("PV_POS_G", "PV_POS", 0.05, dict(module="pv", net="PV_POS", ref="F201"), dict(module="pvret", net="PV_POS", ref="R201"),
              [(ly_, 0.5, None, "PV + gate feed from the fuse's PV_POS end to R201 / R203 in the return block, %s, 0.5 mm (round 32c)" % ly_) for ly_ in ("top", "bottom", "inner2")])
    else:
        R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG", ref="Q201"), why="PV - from the header's pin onto the reverse-polarity FET's pads")
    first("PV_POS", "PV_POS", 7.4, dict(module="pv", net="PV_POS"), dict(module="charger", net="PV_POS"),      # round 22: from a PV_POS power PAD of the PV block (the port point touched no pad: `pads` failed since round 21)
          [("top", w_, None, "protected PV + up the band's right end into the charger's input capacitors, %.2f mm" % w_) for w_ in (T["W_PV_POS"], 7.0, 6.0, 5.0, 4.0, 3.25)])

    # ---- loads
    # round 25: with VPB 1 the load bus to the Starlink switch also carries the Pi load (one feed out of the bar's load exit, which has room for
    # one strip only); VLOAD_PI then branches from a via field on its last strip near the switch
    # round 27: the switch stands in the pocket beside J1201 under the passage between the dock R and A1 front ends. Starlink: VBAT_SYS from the bar's
    # load exit straight down the dock R / A1 gap and the passage onto the switch's VS lane (top, no layer change); SL_VIN from the OUT pins over the
    # header group (between its top and the dock R front end) onto JP1201 (top). Pi: a second VBAT_SYS strip beside it down the gap and the passage,
    # down the pocket's free left column to a via field at its foot, then on the bottom along the lower edge (under the header courtyards) to the leg.
    # V7: SL_VIN i = 6.7 A. The Pi branch: bus_widths_v7.md "System bus to Pi buck" 5.9 A needs 1.1 mm at the decided 2 oz (D-031); the 1 oz checker
    # types it at 2.7 A (floorplan_pack.REQUIRED VLOAD_PI); the pocket column leaves 2.1 mm between the switch and the A1 front end: drawn 2.0 mm,
    # entered at the checker's 2.7 A (2.0 mm is over the 2 oz figure for 5.9 A). No power on inner layers (bus_widths_v7.md).
    SL_A, PI_A = 6.7, 5.91      # round 28b (M7): 5.9 A, bus_widths_v7.md "System bus to Pi buck"; + 0.01 A force-on jumper. Round 28 typed 2.71. the Pi load bus also feeds the force-on jumper's 0.01 A (R_VBAT_SYS_pisig branches from J_VPI)
    vsl = first("VLOAD_SL", "VBAT_SYS", SL_A, vload, dict(module="switch", lane="vs"),
                [("top", w_, None, "Starlink feed (VBAT_SYS, 6.7 A) from the bar's load exit down the dock R / A1 gap and the passage onto the switch's VS lane, top, %.2f mm" % w_) for w_ in (3.0, 2.75, 2.5, 2.25, 2.0)], via=[(T["VSLX"], 52.0), (T["VSLX"], 30.0)])      # round 29: 1.4 mm needed at 2 oz (6.7 A); the dock R cell stands 2.5 mm nearer A1
    first("SL_VIN", "SL_VIN", SL_A, dict(module="switch", net="SL_VIN", ref="U1201"), dict(module="conn_starlink", net="SL_VIN", ref="JP1201"),
          [("top", w_, None, "switched Starlink feed from the OUT pins over the header group (under the dock R front end) onto JP1201, top, %.2f mm (6.7 A: 2.72 needed)" % w_) for w_ in (3.0, 2.75)])
    g.L["junctions"]["J_VPI"] = [T["VPX"], T["VPY"]]
    # round 30 (critic M5, owner: fix the flow FAIL without touching budgets): the bottom run along the lower edge is drawn FIRST, as wide as fits, with its
    # start junction J_VPA lifted to the strip's centre line (V16b pinned it at Yb 2.25, so nothing over 2.5 mm could start there); the top feed is then
    # two pieces: wide down the dock R / A1 gap to J_VPM just above the front ends, 2.0 mm through the passage and the pocket column to J_VPA.
    vpb = None
    if T.get("VPK"):      # round 32b (V18, coordinator: flow budget): the bottom run in two pieces at J_VPK inside the left leg; the leg stretch
        g.L["junctions"]["J_VPK"] = list(T["VPK"])      # (the part with room) drawn after the edge-band piece, as wide as fits, the pinch width only where the pinch is
    for w_ in (6.0, 5.5, 5.0, 4.5, 4.0, 3.5, 3.0, 2.75, 2.5, 2.25, 2.0):
        g.L["junctions"]["J_VPA"] = [T["VPAX"], round(0.75 + w_ / 2, 2)]
        n0 = len(g.L["unrouted"])
        vpb = R("VLOAD_PI_B", "VBAT_SYS", "bottom", PI_A, dict(junction="J_VPA"), dict(junction="J_VPK" if T.get("VPK") else "J_VPI"), width=w_,
                why="Pi load bus on the bottom along the lower edge (under the header courtyards) to the leg, %.2f mm (round 30: widest that fits, start junction on its centre line)" % w_)
        if vpb:
            break
        del g.L["unrouted"][n0:]
    if T.get("VPK") and vpb:
        for w2 in (9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.5, 3.0, 2.5):
            n0 = len(g.L["unrouted"])
            if R("VLOAD_PI_B2", "VBAT_SYS", "bottom", PI_A, dict(junction="J_VPK"), dict(junction="J_VPI"), width=w2, same_ok=("VLOAD_PI_B",),
                 why="Pi load bus on the bottom through the left leg, %.2f mm (round 32b: the leg stretch as wide as fits; the lower-edge pour of the plan)" % w2):
                break
            del g.L["unrouted"][n0:]
    g.L["junctions"]["J_VPM"] = [T["VPIX"], T["VPMY"]]
    first("VLOAD_PI", "VBAT_SYS", PI_A, vload, dict(junction="J_VPM"),
          [("top", w_, None, "Pi load bus (VBAT_SYS branch, 5.9 A) from the bar's load exit down the dock R / A1 gap to J_VPM above the front ends, top, %.2f mm (round 30: wide where the gap allows)" % w_) for w_ in (4.5, 4.0, 3.5, 3.0, 2.5, 2.0)],
          via=[(T["VPIXW"], 60.0)])
    wide = ids().get("VLOAD_PI")
    if wide:      # the narrow piece starts with its square's top edge ON the wide piece's lowest edge (they touch, no shared copper): J_VPM on that edge
        lowr = min(wide["rects"], key=lambda r_: r_["yb0"])
        ybot = lowr["yb0"]
        g.L["junctions"]["J_VPM"] = [round(min(lowr["xb1"], max(lowr["xb0"], wide["rects"][-1]["xb0"])), 3), ybot]      # within 1 mm of the wide piece's END rect and of the narrow piece
        for w_ in (2.5, 2.25, 2.0):
            n0 = len(g.L["unrouted"])
            c_ = R("VLOAD_PI2", "VBAT_SYS", "top", PI_A, dict(junction="J_VPM"), dict(junction="J_VPA"), width=w_, via=[(T["VPIX"], 30.0), (T["VPIX"], 12.0)],
                   start_ok=(lambda x, y, tx, ty, h_=w_ / 2: abs(y + h_ - ybot) <= 0.13 and lowr["xb0"] + h_ - 1e-6 <= x <= lowr["xb1"] - h_ + 1e-6),
                   why="Pi load bus through the passage and the pocket's free left column to J_VPA, top, %.2f mm (round 30: from the wide piece's lower edge)" % w_)
            if c_:
                break
            if w_ != 2.0:
                del g.L["unrouted"][n0:]
    first("VLOAD_PI_T", "VBAT_SYS", 5.9, dict(junction="J_VPI"), dict(module="pi", net="VBAT_SYS"),
          [("top", w_, None, "Pi load bus, last stretch on the top into the Pi buck's input-capacitor row, %.2f mm" % w_) for w_ in (2.5, 2.25)])
    # round 28: the force-on jumper's VBAT_SYS up the leg's right edge (top) to the Pi load bus junction, drawn BEFORE the +5V_PI via field takes that edge
    # round 28: the +5V_PI layer-change field (bottom bus onto the buck's exit lane) as one column 0.25 mm in from the round-27 place, so that the
    # force-on jumper's VBAT_SYS can run up the leg's right edge (top, 0.5 mm, between that field and the 0.5 mm edge band) to the Pi load bus junction
    # round 28b (M7): 11 vias at 0.96 A per via (was 10): the one column grows by one pitch, tried upward first (downward meets Q1001.5)
    n5 = math.ceil(9.8 / c9.via_amps())
    # round 30: under the buck's exit lane p5 (the Pi signal cluster moved left to free it): 4 x 3 at the 1.3 mm pitch, its top 0.3 mm under the module
    pz = next(z for z in g.P["pi"].lanes if z["name"] == "p5")["r"]
    sh5 = [(4, round(pz[1] - 0.3 - 3 * c5.VIA_PITCH - dy_, 2), round(min(pz[2] + 0.5, 189.25) - 4 * c5.VIA_PITCH - dx_, 2)) for dy_ in (0.0, 0.25, 0.5) for dx_ in (0.0, 0.5, 1.0, 1.5)]
    for nc_, y0_, x0_ in sh5:
        y1_ = y0_ + math.ceil(n5 / nc_) * c5.VIA_PITCH
        f5 = dict(id="F_5V_PI", net="+5V_PI", amps=9.8, xb0=x0_, yb0=y0_, xb1=x0_ + nc_ * c5.VIA_PITCH, yb1=y1_, vias=n5, **{"for": "5V_PI, from end (bottom to the lane 'p5'), reserved (round 28; 11 vias round 28b)"})
        pr5 = c5.field_problems(g.ctx(), f5)
        if not pr5:
            g.L["via_fields"].append(f5)
            break
        g.L["notes"].append("F_5V_PI reservation refused at Yb %.2f..%.2f: %s" % (y0_, y1_, "; ".join(pr5)))
    R("R_VBAT_SYS_pisig", "VBAT_SYS", "top", 0.01, dict(junction="J_VPI"), dict(module="pisig", net="VBAT_SYS"), width=0.3, why="force-on jumper JP1001 pin 1 fed from the Pi load bus junction beside the buck (V6: lifted from VBAT_SYS); round 28: down the leg's right edge, 0.01 A counted in the Pi load bus (5.91 A, round 28b)")
    # ---- charger rail CHG_BUS (8.5 A): JP101 -> P1 cell (channel beside the charger) -> A1 -> A2 -> P2; rail parts off JP101
    def chg(cid, a_, b_, what):
        return first(cid, "CHG_BUS", 8.5, a_, b_, [(ly, w_, None, "charger rail CHG_BUS %s, %s, %.2f mm (3.8 needed for 8.5 A; wider for the 3.88 mohm budget)" % (what, ly, w_))
                                                   for ly in CHG_LAYERS for w_ in sorted({T["W_CHG"], 8.0, 7.0, 6.0, 5.0, 4.0}, reverse=True) if w_ <= T["W_CHG"]])      # round 22: the bottom trunk first, widest that fits
    # round 22 (R21.7 item 2): ONE wide bottom trunk under the cells' small-part zones (Yb about 40 to 54 is free on the bottom: no FET, controller or
    # through-hole part there) from the exit link JP101 to a junction under the A1 / A2 gap and on to one under the A2 / dock L gap; from each junction a
    # branch up the gap onto the charge diodes' sources (the A1 and A2 diodes face the same gap since round 22); dock R straight from JP101 as before.
    # Budget arithmetic (0.4915 mohm per square at 1 oz, from the 3.88 mohm / 30 mm / 3.8 mm target): trunk 57 mm + 24 mm at 14 mm, branches 11 to 15 mm at 6 mm.
    # The checker adds the currents of strips of one net that OVERLAP on a layer (floorplan_pack `corridors`) and joins strips that TOUCH (pack_checks7
    # net_graph): so the tree is drawn as strips that only touch: trunk 1 ends with its square's edge on Xb JAX, trunk 2 starts there; each branch starts
    # with its square's lower edge on the trunk's upper edge, at a junction standing on that edge. A1 -> A2 is a 4 mm TOP strip across the gap.
    JY = T["JY"]
    WT = sorted({T["W_CHG"], 11.0, 10.0, 9.0, 8.0, 7.5, 7.0, 6.5, 6.0, 5.5, 5.0, 4.5, 4.0}, reverse=True)      # round 28: band Yb 34..46 on the bottom (F321 courtyard to 33.75, U407 from 47.1): JY 40, up to 12 mm      # round 27: the trunk runs under the front ends (Yb 32..39.5, between the fuse holders' through-hole pads and the cells)
    WT = [w_ for w_ in WT if w_ <= T["W_CHG"]]
    eq = lambda a, b: abs(a - b) <= 0.13
    LIM = dict(limit_A=8.5, limit_src="one charger feeds every branch: CHG_BUS i = 8.5 A (_shared.yaml), the charger output current")

    def tr(cid, a_, b_, what, sok, eok, jset=None):
        for w_ in WT:
            h_ = w_ / 2
            if jset:
                g.L["junctions"][jset[0]] = [jset[1], JY + h_]      # the far junction on the upper edge of this width
            n0 = len(g.L["unrouted"])
            c = R(cid, "CHG_BUS", "bottom", 8.5, a_, b_, width=w_, why="charger rail trunk CHG_BUS %s, bottom, %.2f mm (3.8 needed for 8.5 A; wide for the 3.88 mohm budget)" % (what, w_),
                  start_ok=sok(h_) if sok else None, end_ok=eok(h_) if eok else None, extra=dict(LIM))
            if c:
                return c
            if w_ != WT[-1]:
                del g.L["unrouted"][n0:]
        return None

    def br(cid, jn, top_y, jx, b_, what, ws=None, to_j=None, extra=None):
        for ly in ("bottom",):
            for w_ in (ws or (T["W_CHB"], 6.0, 5.0, 4.0)):
                if w_ > T["W_CHB"]:
                    continue
                hb = w_ / 2
                n0 = len(g.L["unrouted"])
                c = R(cid, "CHG_BUS", ly, 8.5, dict(junction=jn), b_, width=w_, why="charger rail branch CHG_BUS %s, %s, %.2f mm, from the trunk's upper edge" % (what, ly, w_),
                      start_ok=(lambda x, y, tx, ty, hb=hb: eq(y - hb, top_y) and abs(x - jx) <= hb - 0.5), end_ok=to_j, extra=extra)
                if c:
                    return c
                del g.L["unrouted"][n0:]
        g.L["unrouted"].append(dict(id=cid, why="no free bottom branch from the trunk's edge at (%.1f, %.1f)" % (jx, top_y)))
        return None
    # round 23: the trunk is CUT at every branch (PACKING.md R22.5 `corridors`: one feeder per junction): pieces JP101 -> J_CHG_P1 -> J_CHG_R -> J_CHG_A ->
    # J_CHG_P2 that only touch (a piece ends with its square's edge on the cut, the next starts there); each junction stands on the trunk's upper edge at
    # the cut, where its branch starts. Every trunk piece and the A1 / A2 branch carry limit_A = 8.5 A (one charger output feeds all branches).
    # round 29 (D-044 / D-046): JP101 pin 2 (CHG_LINK) -> the OV barrier strip (bottom layer into its top field square, then the strip's CHG_LINK lane
    # onto Q108) -> Q109's sources (CHG_BUS) -> its bottom field square -> the trunk (bottom, under the front ends / cell zones) -> at each cell a
    # short bottom branch up into the cell's field square, onto its shunt's CHG_BUS pad. The trunk is cut at every branch as in round 23.
    first("CHG_LINK", "CHG_LINK", 8.5, dict(module="charger", net="CHG_LINK", ref="JP101"), dict(module="ovp", lane="link"),
          [("bottom", w_, None, "D-046: charger output behind the link JP101 (CHG_LINK) to the OV barrier strip's field square, bottom, %.2f mm (1.9 needed for 8.5 A at 2 oz)" % w_) for w_ in (6.0, 5.0, 4.5, 4.0, 3.5, 3.0, 2.5, 2.0)],
          extra=dict(LIM), **({"via": T["CHGLINK_VIA"]} if T.get("CHGLINK_VIA") else {}))      # round 35: optional waypoint (V18 keeps the link up the charger's E edge, off the trunk's band)
    shx = {}
    for nm, cid, ref in (("P1", "isoP1", "R423"), ("A1", "isoA1", "R317"), ("A2", "isoA2", "R337"), ("P2", "isoP2", "R453")):
        q = g.P[cid].part(ref)
        shx[nm] = (round((q["r"][0] + 1.3) * 4) / 4, cid, ref)      # round 29: the free 2.6 mm column under the cell's field square (build_modules_v8 cell8 'chgb')
    cuts = sorted(((nm, v[0]) for nm, v in shx.items()), key=lambda t: t[1])
    prev, pcut, tops = dict(module="ovp", net="CHG_BUS", ref="Q109"), None, {}
    for k, (nm, cx) in enumerate(cuts):
        jn = "J_CHG_" + nm
        t_ = tr("CHG_TRUNK_%d" % (k + 1), prev, dict(junction=jn), "to the cut at Xb %.1f (branch %s)" % (cx, nm),
                (lambda h_, pc=pcut: (lambda x, y, tx, ty: eq(x - h_, pc) and eq(y, JY))) if pcut is not None else None,
                lambda h_, cx=cx: (lambda x, y, tx, ty: eq(x + h_, cx) and eq(y, JY)), jset=(jn, cx))
        if not t_:
            break
        tops["_lo_" + nm] = None
        tops[nm] = round(max(r_["yb1"] for r_ in t_["rects"] if r_["xb0"] - 1e-6 <= cx <= r_["xb1"] + 1e-6) if any(r_["xb0"] - 1e-6 <= cx <= r_["xb1"] + 1e-6 for r_ in t_["rects"]) else JY + t_["width_mm"] / 2, 3)      # round 29: the piece's real upper edge at the cut (the first piece starts at Q109's pads, off the JY centre line)
        tops["_lo_" + nm] = tops[nm]
        g.L["junctions"][jn] = [cx, tops[nm]]
        prev, pcut = dict(junction=jn), cx
    trs = [r_ for c_ in g.L["corridors"] if c_["id"].startswith("CHG_TRUNK_") for r_ in c_["rects"]]
    for nm, cx in cuts:
        if nm in tops:      # round 29: the branch starts on the HIGHEST trunk edge at the cut (pieces of different widths meet there)
            hi = max([tops[nm]] + [r_["yb1"] for r_ in trs if r_["xb0"] - 1e-6 <= cx <= r_["xb1"] + 1e-6])
            jb = "J_CHG_" + nm
            if hi > tops[nm] + 1e-6:      # the branch stands on the wider piece's edge: its own junction there (the trunk pieces keep theirs)
                tops[nm], jb = hi, "J_CHG_%sB" % nm
                g.L["junctions"][jb] = [cx, hi]
            br("CHG_BUS_" + nm, jb, tops[nm], cx, dict(module=shx[nm][1], net="CHG_BUS", ref=shx[nm][2]),
               "up into the %s cell's field square onto the CHG_BUS pad of its shunt %s" % (nm, shx[nm][2]), ws=(2.5, 2.25, 2.0), extra=dict(LIM))
            if jb != "J_CHG_" + nm:
                # round 30: the narrower piece ending at this cut, the wider piece starting there and the branch all touch at the cut; the junction record
                # is the ONE point within 1 mm of all three (round 29 named a junction no trunk piece fed: bookkeeping only, the copper touched)
                lo_ = tops.get("_lo_" + nm) or hi
                g.L["junctions"][jb] = [cx, round((lo_ + hi) / 2, 3)]
                for c_ in g.L["corridors"]:
                    if c_["id"].startswith("CHG_TRUNK_") and c_["to"].get("junction") == "J_CHG_" + nm:
                        c_["to"] = dict(junction=jb)
                    if c_["id"].startswith("CHG_TRUNK_") and c_["from"].get("junction") == "J_CHG_" + nm:
                        c_["from"] = dict(junction=jb)
                g.L["junctions"].pop("J_CHG_" + nm, None)
    # round 28: the BAT_BANK via fields over the dock cells' Dd tabs are reserved before any other bus can take their place (fields `fields`, CRITIC H5)
    # P1: above the Dd tabs (the rail parts moved right, RLX 75.5). P2: the panel button stands 1 mm over the tabs, so the field is one row of 13 along
    # the cell top, left of the Q433 tab (over the Q435 tab, 0.3 mm from it), searched from the tab's upper left corner
    for fid_, q_, at_ in (("F_BB_P1", "Q403", None), ("F_BB_P2", "Q433", "ul")):
        pq_ = g.find(q_)
        tab = max((d for d in pq_[1]["pads"] if d["net"] == "BAT_BANK"), key=lambda d: (d["r"][2] - d["r"][0]) * (d["r"][3] - d["r"][1]))
        pt_ = (tab["x"], tab["y"]) if at_ is None else (tab["r"][0] - 1.0, tab["r"][3] - 0.6)
        if at_ is None:      # two rows of seven right over the tabs (0.25 mm clear of the tab), so that the rail parts can stand above them (RLY 70.2)
            y0_ = tab["r"][3] + 0.25
            x0_ = tab["r"][0] + 0.5
            f_ = dict(id=fid_, net="BAT_BANK", amps=12.7, xb0=x0_, yb0=y0_, xb1=x0_ + 7 * c5.VIA_PITCH, yb1=y0_ + 2 * c5.VIA_PITCH, vias=math.ceil(12.7 / c9.via_amps()), **{"for": "BAT_BANK layer change at the Dd tab of %s (reserved, round 28; round 29: project via pitch)" % q_})
            if not c5.field_problems(g.ctx(), f_):
                g.L["via_fields"].append(f_)
                continue
        fg._field(g, fid_, "BAT_BANK", 12.7, pt_, "BAT_BANK layer change at the Dd tab of %s (reserved, round 28)" % q_, maxd=c5.FIELD_NEAR - 0.05)
    fg.fields(g)      # round 22: the charger-rail via fields are placed now, before other buses take their places (T6: the inner copper of VLOAD_PI and a ground return stood there)
    first("VBAT_SYS", "VBAT_SYS", 8.0, dict(module="rail", net="VBAT_SYS", ref="JP104"), dict(module="bar", lane="vload"),
          [(ly, w_, None, "fallback level B path (JP104 NOT FITTED) from the rail to the shunt's system pad, %s, %.2f mm (3.5 needed)" % (ly, w_)) for ly in ("top", "bottom") for w_ in (4.0, 3.5)])      # round 28: the rail stands right of the dock R cell top (RLX 75.5); the BAT_BANK field above the Dd tabs is reserved first      # round 27: 3.5 needed (fallback, NOT FITTED link); round 22: top first (3.5 mm: between the JP103 pad and the shunt's Kelvin lanes) (the rail stands beside the shunt), bottom kept for VLOAD_SL
    fg.fields(g)
    fg.fields(g)      # round 27: the load buses' via fields before the pack buses look for theirs
    # ---- packs: header -> fuse; fuse lane -> cell; cell drains -> bank lane
    for cid_, net_, m1_, m2_, f_ in (("BATA", "BATA1_P", "conn_battery", "in1", "F301"), ("BATA2", "BATA2_P", "conn_battery2", "in2", "F321")):      # round 23 (V6f): BATA1_P / BATA2_P i = 11.1 A
        first(cid_, net_, 11.1, dict(module=m1_, net=net_), dict(module=m2_, net=net_, ref=f_),
              [("top", w_, None, "battery + from the header's pins straight up onto its fuse, %.2f mm (11.1 A, B03_hub.yaml)" % w_) for w_ in (5.75, 5.5)])
    R("PORT1", "P1_PORT", "top", 12.0, dict(module="conn_dockR", net="P1_PORT"), dict(module="inP1", net="P1_PORT", ref="F401"), width=6.25, why="dock R + from the header's pin straight up onto its fuse")
    first("PORT2", "P2_PORT", 12.0, dict(module="conn_dockL", net="P2_PORT"), dict(module="inP2", net="P2_PORT", ref="F431"),
          [(ly, w_, None, "dock L + from the header's pin across to its fuse, %s, %.2f mm" % (ly, w_)) for ly in ("top", "bottom") for w_ in (T["W_P"], 6.25)])
    NW = (6.75, 6.6)      # round 27 (V7): every pack node and BAT_BANK i = 12.7 A -> 6.6 mm (pack_checks7.tw: 6.57 rounded up)
    NWK = NW + (6.0, 5.5, 5.0, 4.75, 4.5, 4.0, 3.5)      # round 29: pack-node strips into a cell may narrow to 3.5 mm (12.7 A needs 3.3 mm at 2 oz, D-031): the dock R entry lands beside its HGATE FET
    for cid, net, a_, b_, amps, ws in (("BANK_A1", "PK_A1", "in1", "isoA1", 12.7, NW), ("BANK_A2", "PK_A2", "in2", "isoA2", 12.7, NW),
                                       ("PK_P1", "P1_PK", "inP1", "isoP1", 12.7, NW), ("PK_P2", "P2_PK", "inP2", "isoP2", 12.7, NW)):      # round 23 (V6f): every pack node 12.6 A -> 6.5 mm
        first(cid, net, amps, dict(module=a_, lane="pkout"), dict(module=b_, lane="pk"),
              [("top", w_, None, "pack node from the front end's lane straight up into the cell's pack-node strip, %.2f mm" % w_) for w_ in NWK],
              start_ok=None)      # round 27: the humidity sensor is gone (V7), PK_P2 may start anywhere on its lane
    for cid, m_, q_, amps, ws, lys in (("BANKL_A1", "isoA1", "Q305", 12.7, NW, ("top", "bottom")), ("BANKL_A2", "isoA2", "Q325", 12.7, NW, ("top", "bottom")),
                                       ("BAT_BANK_P1", "isoP1", "Q403", 12.7, NW, ("bottom", "top")), ("BAT_BANK_P2", "isoP2", "Q433", 12.7, (8.0, 7.5) + NW, ("top", "bottom"))):      # round 23 (V6f): 12.6 A; BAT_BANK_P1 on the bottom first (SL_VIN takes the top of the dock R / A1 gap)
        first(cid, "BAT_BANK", amps, dict(module=m_, net="BAT_BANK", ref=q_), bank,
              [(ly, w_, None, "Dd drains of the %s cell onto the bank lane, %s, %.2f mm" % (m_[3:], ly, w_)) for ly in lys for w_ in ws])      # round 22: bottom as the second choice (BAT_BANK_P2: the button closes the top)
    p5 = [d for d in g.pads("conn_pi", "+5V_PI")]
    first("5V_PI", "+5V_PI", 9.8, dict(module="pi", lane="p5"), dict(module="conn_pi", net="+5V_PI"),
          [(ly, w_, None, "+5V_PI from the regulator's exit lane onto both +5 V pins, %s, %.1f mm (pi_rail.md line 45: 2 mohm each way)" % (ly, w_)) for ly, ws_ in (("top", (6.0, 5.0, 4.0)), ("bottom", (9.0, 8.0, 7.0, 6.0, 5.0, 4.0))) for w_ in ws_])      # round 22: wider on the bottom (T7: 4 mm gave 3.37 mohm, limit 2.0)
    fg.fields(g)
    if STAGE < 2:
        return
    # ---- 2. ground returns: the inner-1 GND plane (round 28, checker V9 `returns` plane mode). No return strips (round 27's stage 2, see
    # scripts/floorplan_gen_v15.py); a GND via field next to the GND pads of every power-return part instead.
    plane_fields(g)
    fg.fields(g)
    if STAGE < 3:
        return
    # ---- 3. lanes
    pick("5V_AM", "+5V_PI", ("inner2", "bottom"), 0.5, dict(module="pi", net="+5V_PI"), dict(module="audiomoth", net="+5V_PI"), width=0.5, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm")
    pick("TS", "CHG_TS_LEAD", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS_LEAD"), dict(module="charger", net="CHG_TS_LEAD"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS_LEAD"]), why="pack A1 NTC lead line from its header to the series position R141 at the charger")
    # round 22: PI_FORCE from the force-on jumper (signal cluster) straight up into the Pi buck on the top (the generic rail goes to inner 2 / bottom and
    # cannot reach a pad inside the Pi buck's copper square)
    R("R_PI_FORCE_pi", "PI_FORCE", "top", 0.01, dict(module="pisig", net="PI_FORCE"), dict(module="pi", net="PI_FORCE"), width=0.3, why="force-on line from JP1001 into the Pi buck's EN side, top")
    # round 27: the force-on jumper's VBAT_SYS (pin 1, in the signal cluster under the buck) to the Pi load bus junction beside the buck, top, 0.3 mm
    # round 28: the small rails and the signal lanes are drawn one after another on a grid router with no rip-up, so the order decides what walls
    # inner 2 off. Several orders are tried from the same start; the one with the fewest undrawn lanes / rails (then the fewest detours, then the
    # least copper) is kept. The orders are listed in ORDERS; each try is reported.
    import copy
    keys = ("corridors", "unrouted", "junctions", "via_fields", "notes")
    snap = {k: copy.deepcopy(g.L[k]) for k in keys}
    n_un0 = len(snap["unrouted"])
    ids0 = {c["id"] for c in snap["corridors"]}

    def do(step):
        kind, nets = step
        if kind == "rails":
            small_rails(nets=nets)
        else:
            lanes9(g, only=nets)

    def score():
        un = [u["id"] for u in g.L["unrouted"][n_un0:]]
        det, tot = 0, 0.0
        for c in g.L["corridors"]:
            if c["id"] in ids0:
                continue
            ln = clen(c)
            tot += ln
            try:
                pa, pb = g.target(c["from"]), g.target(c["to"])
                man = min(abs(u[0] - v[0]) + abs(u[1] - v[1]) for u in pa for v in pb)
                det += ln > fp.DETOUR[0] * man + fp.DETOUR[1]
            except Exception:
                pass
        return (len(set(un)), det, round(tot, 1)), sorted(set(un))
    best, tried = None, []
    orders = [list(o) for o in ORDERS]
    k = 0
    while k < len(orders) and k < 19:      # round 32b: 14 -> 17 (three new orders in front)
        for kk in keys:
            g.L[kk] = copy.deepcopy(snap[kk])
        for step in orders[k]:
            do(step)
        do(("lanes", None))
        sc, un = score()
        tried.append("order %d %s: %d undrawn (%s), %d detours, %.0f mm" % (k, " > ".join("%s(%s)" % (a_, "all" if b_ is None else ",".join(b_)) for a_, b_ in orders[k]), sc[0], ", ".join(un) or "-", sc[1], sc[2]))
        print("ORDER " + tried[-1])
        if best is None or sc < best[0]:
            best = (sc, k, {kk: copy.deepcopy(g.L[kk]) for kk in keys}, un)
        if sc[:2] == (0, 0):
            break
        if k == len(orders) - 1 and len(orders) < 12 and best[3]:      # adaptive: the best order's undrawn nets first
            nets_ = tuple(sorted({u.split("_")[0] for u in []} | {n for n in PRIO_LANES if any(n in u_ for u_ in best[3])}))
            first_ = [("lanes", nets_)] if nets_ else []
            rails_ = [r_ for r_ in best[3] if r_.startswith("R_")]
            cand = first_ + ([("rails", None)] if rails_ else []) + [st for st in orders[best[1]] if st not in first_]
            if cand not in orders:
                orders.append(cand)
        k += 1
    for kk in keys:
        g.L[kk] = best[2][kk]
    g.L["route_orders"] = tried + ["kept: order %d" % best[1]]
    fg.fields(g)
    stitch(g)
    FAR_STITCH[0] = True      # round 30: a region with no GND pad within 3 mm of a free cell takes its tie anywhere in it (checker `returns` e asks only for a tie)
    stitch(g)
    FAR_STITCH[0] = False
    X = g.ctx()
    g.L.pop("routes", None)
    c5.check_channels(X)
    g.L["routes"] = X.routes_out
    g.L["routes_note"] = "net -> track edges [layer, cx, cy, dx, dy] and vias ['via', cx, cy, layer a, layer b] on the 2 mm channel grid of scripts/pack_checks5.py (origin = lower / right corner of the outline's bounding box); validated at check time"


def rail16(g, net, mods, hub, width=0.5, amps=0.15, prefix=None, layers=("inner2", "bottom"), have=None):
    """Round 28: scripts/floorplan_gen_g2.py rail() (untouched) copied with one fix: the branch never ends on its OWN top stub (round 27 could join a
    module's stub to itself when its stub was the nearest copper of the rail, leaving the module off the rail: `routes` then saw separate pieces).
    A supply rail as corridors of its own: every module of `mods` joined to the rail's copper already drawn (a junction on the nearest strip of the rail
    on that layer), else to the nearest module already on the rail."""
    done, todo = [hub] + [m for m in (have or []) if m != hub], [m for m in mods if m != hub and m in g.P and m not in (have or [])]
    cen = lambda m: ((g.P[m].box[0] + g.P[m].box[2]) / 2, (g.P[m].box[1] + g.P[m].box[3]) / 2)
    quiet = bool(c5.lane_kind(net))
    while todo:
        def near_cu(m_):      # distance from the module to the rail copper already drawn (else to the nearest module on the rail)
            c_ = cen(m_)
            ds = [abs(min(max(c_[0], k["xb0"]), k["xb1"]) - c_[0]) + abs(min(max(c_[1], k["yb0"]), k["yb1"]) - c_[1]) for o in g.L["corridors"] if c5.cnet(o) == net and o.get("amps", 0) < 1.0 for k in o["rects"]]
            return min(ds + [abs(cen(d)[0] - c_[0]) + abs(cen(d)[1] - c_[1]) for d in done])
        m = min(todo, key=near_cu)
        to = min(done, key=lambda d: abs(cen(d)[0] - cen(m)[0]) + abs(cen(d)[1] - cen(m)[1]))
        todo.remove(m)
        cid = "%s_%s" % (prefix or ("R_" + net.strip("+")), m)
        pads = [d for q in g.P[m].parts for d in q["pads"] if d["net"] == net]
        px, py = sum(d["x"] for d in pads) / len(pads), sum(d["y"] for d in pads) / len(pads)
        c, cand = None, []
        src = dict(module=m, net=net)
        for layer in tuple(layers) + tuple("stub:" + l_ for l_ in layers):
            if layer.startswith("stub:"):
                # the pad cannot be left on inner 2 or the bottom (under the Pi buck's copper, a through-hole field): a top stub to a junction just outside the box
                layer = layer[5:]
                if "junction" not in src:
                    b_ = g.P[m].box
                    stub = None
                    for jx, jy in sorted(((b_[0] - 1.0, py), (b_[2] + 1.0, py), (px, b_[1] - 1.0), (px, b_[3] + 1.0)), key=lambda t: abs(t[0] - px) + abs(t[1] - py)):
                        jn = "J_%s_stub" % cid
                        g.L["junctions"][jn] = [round(jx * 4) / 4, round(jy * 4) / 4]
                        n0 = len(g.L["unrouted"])
                        stub = g.route(cid + "_stub", net, "top", amps, dict(module=m, net=net), dict(junction=jn), width=width, quiet=quiet, why="supply rail %s: top stub from the pad in %s to a via just outside its box" % (net, m))
                        if stub:
                            break
                        del g.L["unrouted"][n0:]
                        del g.L["junctions"][jn]
                    if not stub:
                        break
                    src = dict(junction="J_%s_stub" % cid)
            # nearest point of the rail's own copper on this layer
            best, alts = None, []
            for o in g.L["corridors"]:
                if c5.cnet(o) != net or c5.clayer(o) not in ("inner2", "bottom", "top") or o.get("amps", 0) >= 1.0 or o["id"] == cid + "_stub":
                    continue      # a strip of the rail on any layer: the branch ends on it with a via
                for k in o["rects"]:
                    r = c5.rr(k)
                    qx, qy = min(max(px, r[0]), r[2]), min(max(py, r[1]), r[3])
                    if k["flow"] == "x":
                        qy = (r[1] + r[3]) / 2
                    else:
                        qx = (r[0] + r[2]) / 2
                    d_ = abs(qx - px) + abs(qy - py)
                    alts.append((d_, qx, qy, o["id"]))
                    if best is None or d_ < best[0]:
                        best = (d_, qx, qy)
            tries, seen_o = [], set()
            for d_, qx, qy, oid in sorted(alts):      # the nearest point of each of the four nearest strips of the rail
                if oid in seen_o or len(seen_o) >= 4:
                    continue
                seen_o.add(oid)
                tries.append(dict(junction="J_" + cid, _pt=[round(qx * 4) / 4, round(qy * 4) / 4]))
            tries += [dict(module=t_, net=net) for t_ in [to] + sorted((d for d in done if d != to), key=lambda d: abs(cen(d)[0] - cen(m)[0]) + abs(cen(d)[1] - cen(m)[1]))[:4]]
            for tgt in tries:
                if "_pt" in tgt:
                    g.L["junctions"]["J_" + cid] = tgt.pop("_pt")
                n0 = len(g.L["unrouted"])
                c = g.route(cid, net, layer, amps, src, tgt, width=width, quiet=quiet, same_ok=[o["id"] for o in g.L["corridors"] if c5.cnet(o) == net and o.get("amps", 0) < 1.0],
                            why="supply rail %s, %.2f mm (trace_widths.md line 18: 0.3 mm or wider), from %s to %s" % (net, width, m, "the rail's trunk" if "junction" in tgt else tgt["module"]))
                del g.L["unrouted"][n0:]
                if c:
                    ln = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c["rects"])
                    tp = g.L["junctions"][tgt["junction"]] if "junction" in tgt else g.target(tgt)[0]
                    sp = g.L["junctions"][src["junction"]] if "junction" in src else (px, py)
                    man = abs(tp[0] - sp[0]) + abs(tp[1] - sp[1])
                    g.L["corridors"].remove(c)
                    cand.append((ln > fp.DETOUR[0] * man + fp.DETOUR[1] - 12.0, ln, c, dict(g.L["junctions"]).get("J_" + cid)))
                    if not cand[-1][0]:
                        break
                    c = None
            if best:
                g.L["junctions"].pop("J_" + cid, None)
            if cand and not min(cand, key=lambda t: t[:2])[0]:
                break
        if cand:
            over, ln, c, jp = min(cand, key=lambda t: t[:2])
            g.L["corridors"].append(c)
            if "junction" in c["to"] and c["to"]["junction"] == "J_" + cid:
                g.L["junctions"]["J_" + cid] = jp
        else:
            g.L["unrouted"].append(dict(id=cid, why="no free strip of %.2f mm for the rail %s from %s" % (width, net, m)))
        done.append(m)


FAR_STITCH = [False]


def stitch(g):
    """Round 28 (checker V9 `returns` e): every bottom ground-fill region of 25 mm2 or more gets a one-via GND field tying it to the inner-1 plane,
    on a free cell of the region within 3 mm of a GND pad (the `fields` rule for a field's own net)."""
    X = g.ctx()
    regs, org = c9.bottom_regions(X)
    k = 0
    for n_, cx_, cy_, cells in regs:
        if n_ < fp.GND_ISLAND or c9.region_tied(X, cells, org):
            continue
        gnd = [d for p, q, d in X.pads if d["net"] == "GND"]
        done = False
        for (ix, iy) in sorted(cells, key=lambda c: (abs(c[0] + org[0] + 0.5 - cx_) + abs(c[1] + org[1] + 0.5 - cy_))):
            x, y = ix + org[0] + 0.5, iy + org[1] + 0.5
            h_ = c5.VIA_PITCH / 2      # round 30: one via at the project pitch (V16's 1.0 mm cell holds 0 vias at 1.3 mm: no stitch could pass since round 29)
            r = (x - h_, y - h_, x + h_, y + h_)
            if not any(c5.gap(r, d["r"]) <= c5.FIELD_NEAR for d in gnd) and not FAR_STITCH[0]:
                continue
            f = dict(id="G_ST%d" % (k + 1), net="GND", amps=0.5, xb0=r[0], yb0=r[1], xb1=r[2], yb1=r[3], vias=1, **{"for": "ties the bottom ground-fill region of %d mm2 round (%.0f, %.0f) to the inner-1 plane" % (n_, cx_, cy_)})
            if c5.field_problems(X, f):
                continue
            g.L["via_fields"].append(f)
            k += 1
            done = True
            break
        if not done:
            g.L["notes"].append("NO stitching field for the bottom ground-fill region of %d mm2 round (%.0f, %.0f)" % (n_, cx_, cy_))


def plane_fields(g):
    """Round 28: GND via fields into the inner-1 plane next to the GND pads of every power-return part that has SMD GND pads (scripts/pack_checks9.py
    return_parts: the switch-node low sides Q102 / Q103 and U1001, the PV reverse FET Q201), each of ceil(I / 0.96 A) vias (layer_count.md V6g rule 3)."""
    va = c9.via_amps()
    X = g.ctx()
    keep = c5.VIA_A
    for ref, mid, amps, why, sw in c9.return_parts(X):
        p, q = X.byref[ref]
        gp = [d for d in q["pads"] if d["net"] == "GND"]
        if not gp or all(d["th"] for d in gp):
            continue
        c5.VIA_A = va
        try:
            f = None
            for d in sorted(gp, key=lambda d: -(d["r"][2] - d["r"][0]) * (d["r"][3] - d["r"][1])):
                nn = len(g.L["notes"])
                f = fg._field(g, "G_%s" % ref, "GND", amps, (d["x"], d["y"]), "plane return of %s (%s, %.1f A): GND pads to inner 1 at %.2f A per via" % (ref, why, amps, va), maxd=c5.FIELD_NEAR - 0.05)
                if f:
                    del g.L["notes"][nn:]
                    break
            if f:
                g.L["junctions"][f["id"]] = [round((f["xb0"] + f["xb1"]) / 2, 2), round((f["yb0"] + f["yb1"]) / 2, 2)]
        finally:
            c5.VIA_A = keep


HUB_PREF = ("conn_pi", "pisig", "charger", "adc", "bar")
HUB_I2C = ("bar", "charger", "adc", "pisig")


PRIO_LANES = ("CHG_VABS", "P2_NTC_ADC", "SL_IMON", "P1_NTC_ADC", "CHG_TS2_LEAD")
ORDERS = (      # round 28: the orders tried for the small rails and the signal lanes (the remaining lanes are always drawn last)
    # round 36: the nets J1001 gained from the netlist (I2C_A) and the three left undrawn, first
    (("lanes", ("I2C_A_SCL", "I2C_A_SDA", "CHG_VABS", "CHG_TS2_LEAD", "P1_NTC_ADC")), ("rails", ("PI_3V3",)), ("rails", None), ("lanes", PRIO_LANES)),
    (("lanes", ("CHG_VABS", "I2C_A_SCL", "I2C_A_SDA")), ("lanes", ("CHG_TS2_LEAD", "SL_IMON", "P1_NTC_ADC")), ("rails", None), ("lanes", PRIO_LANES)),
    # round 32b (V18): the three V18 left undrawn (CHG_VABS charger > Pi harness, P1_NTC_ADC, PI_3V3 from the switch) first, in three orders
    (("lanes", ("CHG_VABS", "P1_NTC_ADC")), ("rails", ("PI_3V3",)), ("lanes", ("SL_IMON", "CHG_TS2_LEAD")), ("rails", None), ("lanes", PRIO_LANES)),
    (("rails", ("PI_3V3",)), ("lanes", ("CHG_VABS", "P1_NTC_ADC")), ("lanes", ("SL_IMON", "CHG_TS2_LEAD")), ("rails", None), ("lanes", PRIO_LANES)),
    (("lanes", ("SL_IMON", "CHG_TS2_LEAD")), ("lanes", ("CHG_VABS", "P1_NTC_ADC")), ("rails", ("PI_3V3",)), ("lanes", ("CHG_VABS", "P2_NTC_ADC")), ("rails", None), ("lanes", PRIO_LANES)),
    (("rails", None), ("lanes", PRIO_LANES)),
    (("lanes", ("CHG_VABS", "P2_NTC_ADC")), ("rails", None), ("lanes", PRIO_LANES)),
    (("lanes", PRIO_LANES), ("rails", None)),
    (("lanes", ("CHG_VABS",)), ("rails", None), ("lanes", PRIO_LANES)),
    (("lanes", ("P2_NTC_ADC",)), ("lanes", ("CHG_VABS",)), ("rails", None), ("lanes", PRIO_LANES)),
    (("lanes", ("CHG_VABS", "P2_NTC_ADC", "SL_IMON", "CHG_TS2_LEAD")), ("rails", None), ("lanes", PRIO_LANES)),
    (("lanes", ("SL_IMON", "CHG_TS2_LEAD")), ("lanes", ("CHG_VABS", "P2_NTC_ADC")), ("rails", None), ("lanes", PRIO_LANES)),
    # round 30: the charger's bus-A pair (through U106) and the PI_3V3 rail first: V17 round 29 left I2C_A_SCL short of the charger and PI_3V3 in two pieces
    (("lanes", ("I2C_A_SCL", "I2C_A_SDA")), ("rails", ("PI_3V3",)), ("rails", None), ("lanes", PRIO_LANES)),
    (("rails", ("PI_3V3",)), ("lanes", ("I2C_A_SCL", "I2C_A_SDA")), ("rails", None), ("lanes", PRIO_LANES)),
)


def lanes9(g, only=None):
    """fg.lanes with the hub of each net chosen for netlist V6 (no MCU): the Pi harness header for its signals, else the Pi signal cluster (bus A), else the
    charger, the ADC, the bar; else the first module. Same widths and layers as fg.lanes."""
    X = g.ctx()
    shared = {n: m for n, m in X.netmods.items() if len(m) >= 2}
    have = {n for c in g.L["corridors"] for n in [c5.cnet(c)] + list(c.get("carries", []))}
    groups = {}
    for n in sorted(shared):
        if n in have or not c5.lane_kind(n) or (only is not None and n not in only):
            continue
        ms = sorted(shared[n])
        hubm = next((h for h in (HUB_I2C if n.startswith("I2C_A") else HUB_PREF) if h in ms), ms[0])      # round 22: bus A meets at the bar (central), not in the leg
        for m in ms:
            if m != hubm:
                groups.setdefault((m, hubm), []).append(n)
    for (m, hubm), nets in sorted(groups.items(), key=lambda t: -len(t[1])):
        pend = [nets]
        depth = 0
        while pend:
            ns = pend.pop(0)
            w = max(T.get("LANE_MIN", 0.5), math.ceil((len(ns) * (c5.TRACK + c5.SPACE) + c5.SPACE) * 4 - 1e-9) / 4.0)
            if T.pop("_W1", False) and len(ns) == 1:
                w = 0.2
            cid = "L_%s_%s" % (m, hubm) + ("" if depth == 0 else "_%d" % depth)
            depth += 1
            done = None
            for layer in ("inner2", "bottom") + (("top",) if T["LTOP"] else ()):      # round 28 (LTOP 1): a lane may also run on the top between the boxes
                n0 = len(g.L["unrouted"])
                done = g.route(cid, ns[0], layer, 0.02, dict(module=m, net=ns[0]), dict(module=hubm, net=ns[0]), width=w, quiet=True, extra=dict(carries=ns),
                               why="lane for %d net(s) between %s and %s" % (len(ns), m, hubm))
                if done:
                    break
                del g.L["unrouted"][n0:]
            if not done and len(ns) > 1 and depth < 6:
                h_ = len(ns) // 2
                pend += [ns[:h_], ns[h_:]]
            elif not done and T.get("LANE_MIN") and len(ns) == 1 and w > 0.2 + 1e-9:
                pend.insert(0, ns)      # round 36: a single net with no lane at the grid width is retried once as ONE 0.2 mm track (the router keeps the spacing)
                T["_W1"] = True
            elif not done:
                g.L["unrouted"].append(dict(id=cid, why="no free inner-2, bottom%s lane for %s" % (" or top" if T["LTOP"] else "", ", ".join(ns))))


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r29") if (place_only or "--tmp" in a) else None
    g = finish(arrange(H, a[a.index("--name") + 1] if "--name" in a else None), place_only)
    g.L["tunables"] = dict(T)
    g.L["enclosure"]["D"] = H
    g.L["enclosure"]["frame"] = g.L["enclosure"]["frame"].replace("at D 0", "at D %g" % H)
    f = g.save(folder)
    if place_only and getattr(g, "rest_feasible", None) is not None:
        json_ = __import__("json")
        json_.dump(g.rest_feasible, open(os.path.join(os.path.dirname(f), "rest_feasible.json"), "w"))
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    for c in g.L["corridors"]:
        if c.get("amps", 0) >= 1.0 and c5.cnet(c) != "GND":
            print("BUS %-12s %-6s %5.2f mm wide %6.1f mm long" % (c["id"], c["layer"], c["width_mm"], clen(c)))
    print("wrote %s" % os.path.relpath(f, fg.ROOT))


if __name__ == "__main__":
    main()
