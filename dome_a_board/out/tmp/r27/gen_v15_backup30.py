#!/usr/bin/env python3
"""Round 27 (3 Dec 2026): V15 = V14 (scripts/floorplan_gen_v14.py, untouched) on netlist V7 and outline V8 (scripts/make_outline_v8.py). Modules re-derived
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

MODS = fg.MODS
OUTLINE = "state/placement/outline_V8.json"
T = {      # tunables of this arrangement (mm)
    "FY": 25.5, "CYC": 40.45, "P1F": 75.15, "A1F": 108.34, "P2H": 140.6, "SLX": 78.95, "BX": 101.85, "SWX": 98.61, "SWY": None, "SWR": 0, "S13X": 105.09, "S13Y": 29.5, "P1H": 71.55, "P2Y": 40.45,
    "RLX": 88.75, "RLY": 68.2, "RLR": 180, "S11X": 66.3, "S11Y": 33.0, "S5X": 122.75, "S5Y": 91.75, "S1X": 179.7, "S1Y": 44.5, "S12X": 186.6, "S12Y": -8.0, "PBX": 166.0, "AMX": 147.75, "AMY": -11.9,
    "A1X": None, "A2X": 133.09, "P1X": None, "GAP2": 4.4, "CYG": 0.3, "BYG": 0.0, "JAX": 131.1, "JPX": 155.3, "JY": 35.75, "N1X": 120.59, "N1Y": 8.25, "BTY": None, "BTX": 154.5, "BTR": 0, "TSX": 43.5, "TSY": 0.0, "ADX": 77.0, "ADY": 69.0, "PSX": 176.5, "PSY": -45.6, "IN2DY": 0.75, "A2DY": 0.5, "P1BX": 78.1, "A1BX": 128.0, "RBX": 103.0, "P2BX": 155.0, "A2TX": 131.125, "A2TY": 63.5, "A1SX": 129.25, "A2SX": 133.0, "W_CHB": 7.0, "W_PV_POS": 7.75, "W_P": 6.75, "W_SL": 8.0, "W_SLV": 9.0, "W_PI": 5.0, "VPX": 188.0, "VPY": -10.5, "VPAX": 107.3, "VPAY": 2.25, "VSLX": 102.4, "VPIX": 107.3, "W_RET": 10.0, "W_CHG": 7.0, "VPB": 0, "NP1X": 58.4, "NP1Y": None,
}
for k_ in list(T):
    if "--" + k_ in sys.argv:
        T[k_] = float(sys.argv[sys.argv.index("--" + k_) + 1])
CHG_LAYERS = ("bottom", "top")      # round 22: charger rail as a bottom trunk (R21.7 item 2)
STAGE = int(sys.argv[sys.argv.index("--stage") + 1]) if "--stage" in sys.argv else 3


class V9(g2.G2):
    pass


def arrange(H, name=None):
    dropped = ["b12_boost_a", "conn_starlink", "conn_starlink_mf2", "b13_spares", "conn_spare", "ui_env",
               # round 27: the round-26 module files replaced by their V7 versions (scripts/build_modules_v7.py) and the emptied humidity-sensor module
               "b03_bar", "b11_pi_sig", "b15_sht40", "b04_iso", "b03_iso", "b03_iso_m", "b01_charger_a", "b01_ts2", "ui_button", "b12_switch", "b10_pi_a"]      # scope names the checker reads (boost: SL_OUT alias; spares: their three buses are not asked); none has a module file
    fp.scope_alias(dropped)
    g = V9(name or "V15_D%d" % H, H, "outline V8 (V7 trimmed, 5 posts), band 174 x %.0f mm, one-sided, netlist V7 (D-032 to D-034): four pack columns, bank bar on top; round 27" % H,
           dropped=dropped, outline_file=OUTLINE, W=174.0)
    g.boost, g.one = False, False
    g.L.update(one_sided=True, variant="V9", one_pack=False)
    P = g.place
    es = lambda id, module, xb, instance=None, why="": P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    FY, CY = T["FY"], T["CYC"]
    ch = MODS["b01_charger_a_v7"]["bounding_box"]
    wd = MODS["b04_iso_v7"]["bounding_box"]["w"]
    # front ends: fuse battery pad (rot 180: 3.4 mm from the low-Xb end) straight over the header's + pin (A header 3.0, dock header 3.2 from its low-Xb end).
    # cells: pack-node entry lane centred on the front end's pack-node lane (A cell = fe + 6.9; dock cell = fe + 16.85 - (wd - 10)).
    # Order right to left: dock R | (Starlink group under the gap kept for post S13) | A1 | A2 | dock L (its header jogs right of its front end)
    # round 23: each cell is put so that its free entry lane (the widest gap between part courtyards in its small-part zone, read from the module file)
    # stands centred over its front end's declared pack-node lane 'pkout' (read from the module file); no offset is typed
    fe_c = lane_c("b03_in", "pkout")
    eA1, eA2, eP = entry_c("b03_iso_m_v7"), entry_c("b03_iso_v7"), entry_c("b04_iso_v7", "1")
    hA, hP = max(MODS["b03_iso_v7"]["bounding_box"]["h"], MODS["b03_iso_m_v7"]["bounding_box"]["h"]), MODS["b04_iso_v7"]["bounding_box"]["h"]
    fh = MODS["b03_in"]["bounding_box"]["h"]
    A1X = T["A1X"] if T["A1X"] is not None else T["A1F"] + fe_c - eA1
    A2X = T["A2X"] if T["A2X"] is not None else T["A1F"] + 20.6 + fe_c - eA2
    P1X = T["P1X"] if T["P1X"] is not None else T["P1F"] + fe_c - eP
    P2X = A2X + 20.0 + T["GAP2"]
    p2f = P2X - (fe_c - eP)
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
    P("isoP1", "b04_iso_v7", P1X, CY, 180, instance="1", why="P1 isolation cell above its front end: its entry lane centred over the front end's 6.5 mm pack-node lane (round 23, computed), Dd drains up")
    P("isoA1", "b03_iso_m_v7", A1X, CY, 180, why="A1 isolation cell (drawn the other way round, Dc on its A2 side) above its front end: entry lane centred over the front end's lane (round 23, computed); the A1 and A2 charge diodes face a common gap where the charger rail lands")
    P("isoA2", "b03_iso_v7", A2X, max(CY, A2Y), 180, instance="1", why="A2 isolation cell above its front end: entry lane centred over the front end's lane (round 23, computed)")
    P("isoP2", "b04_iso_v7", P2X, max(CY, T["P2Y"]), 180, instance="2", why="P2 isolation cell at the left end above its front end, %.1f mm from the A2 cell (the dock L charge diode faces that gap)" % T["GAP2"])
    BY = max(CY + MODS["b03_iso_m_v7"]["bounding_box"]["h"], max(CY, A2Y) + MODS["b03_iso_v7"]["bounding_box"]["h"]) + T["BYG"]
    P("bar", "b03_bar_v7", T["BX"], BY, 180, why="bank bar across the tops of the A cells (round 23: Xb %.1f.., clear of the boss notch at Xb 138.6..149 whose top is D - 8): the A1 and A2 drains stand on its lane; the dock cells reach its two ends; load exit up" % T["BX"])
    SWY = T["SWY"] if T["SWY"] is not None else FY - MODS["b12_switch_v7"]["bounding_box"]["h"] - 0.25      # round 27: in the pocket under the passage, its top 0.25 under the front ends
    P("switch", "b12_switch_v7", T["SWX"], SWY, int(T["SWR"]), why="Starlink switch (round 27, re-packed 7.6 mm wide) in the pocket between the Starlink header group and J301, under the passage between the dock R and A1 front ends: VBAT_SYS straight down the dock R / A1 gap onto its VS lane, OUT pins (SL_VIN) toward JP1201 over the header group; the pocket's left 2.5 mm column stays free for the Pi load bus")
    sw_top = SWY + MODS["b12_switch_v7"]["bounding_box"]["h"]
    RLY = T["RLY"] if T["RLY"] is not None else max(sw_top + 0.25, 0.0)
    # charger and right side
    CHY = H - 8.0 - fp.EDGE - ch["h"]
    P("charger", "b01_charger_a_v7", 0.8, CHY, 180, why="charger along the top right under the hinge notch: PV in at its right end, JP101 at its lower left corner")
    P("conn_pv", "conn_pv", -12.21, 0.5 - 25.25, 180, why="PV header on the right leg's top edge (as round 17 / 18)")
    P("pv", "b02_pv", 2.95, -23.35, 180, why="PV block LEFT of the PV header, turned 180 (as round 18)")
    P("rail", "b01_rail", T["RLX"], RLY, int(T["RLR"]), why="charger-rail parts (round 23) turned %d above the switch, beside the bar's shunt end: JP104 (VBAT_SYS) toward the shunt's system pad, CHG_BUS up from the trunk through the dock R / A1 gap" % int(T["RLR"]))
    P("ts2", "b01_ts2_v7", T["TSX"], CHY + ch["h"] + T["TSY"], why="A2 NTC comparator (round 27: flat strip) in the band between the charger's quiet (signal) edge and the top edge, beside post S4: CHG_TS / CHG_REGN short to U101")
    P("adc", "b04_adc", T["ADX"], T["ADY"], why="wing-NTC / Starlink-sense ADC (round 27) in the lower band left of the dock L header, over the dock L NTC group: its three inputs (both wing NTCs, the Starlink current sense) come along the lower edge")
    NP1Y = T["NP1Y"] if T["NP1Y"] is not None else H - 8.0 - fp.EDGE - ch["h"] - MODS["b04_ntc"]["bounding_box"]["h"]
    P("ntcP1", "b04_ntc", T["NP1X"], NP1Y, instance="1", why="dock R wing NTC input (round 27) under the charger's lower left corner, right of the dock R header (lead arrives with the dock lead)")
    P("ntc1", "b03_ntc", T["N1X"], T["N1Y"], instance="1", why="pack A1 NTC header (round 27) over the A2 NTC header between the two battery headers (the Starlink switch took its place beside J1201)")
    P("ntc2", "b03_ntc", T["A1F"] + 12.25, 1.0, instance="2", why="pack A2 NTC header between the A1 and A2 battery headers")
    P("ntcP2", "b04_ntc", 147.1, 1.25, instance="2", why="dock L wing NTC input left of the dock L header, under the AudioMoth port")
    # left end and left leg
    P("audiomoth", "ui_audiomoth", T["AMX"], T["AMY"], why="AudioMoth port at the band's lower left, under the dock L front end, above the Pi buck")
    P("conn_pi", "conn_pi", 151.5, -51.5, 90, why="Pi harness header (20 circuits) on the left leg's inner edge, Yb -51.5..-16.3, plug toward -Xb (enclosure, 2 Dec)")
    P("pi", "b10_pi_a_v7", T["PBX"], -41.0, why="Pi regulator in the left leg beside the harness header (22.4 mm wide since round 21: link upright)")
    P("pisig", "b11_pi_sig_v7", T["PSX"], T["PSY"], why="Pi harness signal cluster in the leg under the regulator, beside the header's signal pins")
    BTY = (T["BTY"] if T["BTY"] is not None else (max(CY, T["P2Y"]) + hP + 0.25))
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


def posts(g):
    """Round 26: the posts are the outline file's list (outline V7, 9 posts), placed where the file says; no move."""
    O = g.O
    ids = O.d.get("screw_ids") or ["S%d" % (k + 1) for k in range(len(O.d["screws_fixed"]))]
    why = {m["id"]: m["why"] for m in O.d.get("screw_moves", []) if "id" in m}
    for sid, (x, y) in zip(ids, O.d["screws_fixed"]):
        nx, ny = O.ev(x), O.ev(y)
        g.screw(sid, nx, ny, (nx, ny), "enclosure post (outline V7): %s" % why.get(sid, ""))


def finish(g, place_only=False):
    posts(g)
    g.furniture()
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

    def small_rails(only3v3=False, mods=None):
        X = g.ctx()
        ispow = c6.power_pred(X)
        for n in sorted(X.netmods):
            ms = sorted(X.netmods[n])
            if len(ms) < 2 or not (c6.is_rail(n) or ispow(n)) or (n == "+3V3_AON") != only3v3:
                continue
            have = {c[e].get("module") for c in g.L["corridors"] if c5.cnet(c) == n or n in c.get("carries", []) for e in ("from", "to")} - {None}
            todo = [m for m in ms if m not in have and (mods is None or m in mods)]
            if not todo:
                continue
            hub = sorted(have)[0] if have else ("pi" if "pi" in ms else ms[0])
            g_have = [hub] + [m for m in have if m != hub]
            g2.rail(g, n, todo + g_have[:1], g_have[0], width=0.3, amps=0.01, have=g_have, prefix="R_" + n.strip("+")[:8])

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
    first("PV_CONN_P", "PV_CONN_P", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"),
          [("top", w_, None, "PV + from the header's pin round the back of its pin row into the fuse, %.2f mm" % w_) for w_ in (4.25, 4.0, 3.75, 3.5, 3.25)],
          via=[(-13.5, -21.0), (-6.0, -26.75)])
    cp_ = ids().get("PV_CONN_P")
    if cp_:
        fb, jb = field_on(g, "F_PVC_1", "PV_CONN_P", 3.65, cp_["rects"][-1], "joins the two copies of PV_CONN_P at the fuse", prefer=c5.centre_line(cp_)[-1])
        if fb:
            wt = cp_["width_mm"]
            cb = first("PV_CONN_P_B", "PV_CONN_P", 3.65, dict(module="conn_pv", net="PV_CONN_P"), dict(junction=jb),
                       [("bottom", w_, None, "second copy of PV_CONN_P on the bottom, %.2f mm" % w_) for w_ in (wt, 4.0, 3.5, 3.25)],
                       end_ok=touch_ok(c5.rr(fb))(math.ceil(wt * 4 - 1e-9) / 8.0), extra=dict(doubled_with="PV_CONN_P"))
            if cb:
                cp_["doubled_with"] = "PV_CONN_P_B"
                cp_["amps"] = 3.65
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
    SL_A, PI_A = 6.7, 2.7
    vsl = first("VLOAD_SL", "VBAT_SYS", SL_A, vload, dict(module="switch", lane="vs"),
                [("top", w_, None, "Starlink feed (VBAT_SYS, 6.7 A) from the bar's load exit down the dock R / A1 gap and the passage onto the switch's VS lane, top, %.2f mm" % w_) for w_ in (3.0, 2.75)], via=[(T["VSLX"], 52.0), (T["VSLX"], 30.0)])
    first("SL_VIN", "SL_VIN", SL_A, dict(module="switch", net="SL_VIN", ref="U1201"), dict(module="conn_starlink", net="SL_VIN", ref="JP1201"),
          [("top", w_, None, "switched Starlink feed from the OUT pins over the header group (under the dock R front end) onto JP1201, top, %.2f mm (6.7 A: 2.72 needed)" % w_) for w_ in (3.0, 2.75)])
    g.L["junctions"]["J_VPA"] = [T["VPAX"], T["VPAY"]]
    g.L["junctions"]["J_VPI"] = [T["VPX"], T["VPY"]]
    first("VLOAD_PI", "VBAT_SYS", PI_A, vload, dict(junction="J_VPA"),
          [("top", w_, None, "Pi load bus (VBAT_SYS branch, 5.9 A) from the bar's load exit down the gap and the passage, through the pocket's free left column, top, %.2f mm" % w_) for w_ in (2.5, 2.25, 2.0)], via=[(T["VPIX"], 52.0), (T["VPIX"], 30.0), (T["VPIX"], 12.0)])
    first("VLOAD_PI_B", "VBAT_SYS", PI_A, dict(junction="J_VPA"), dict(junction="J_VPI"),
          [("bottom", w_, None, "Pi load bus on the bottom along the lower edge (under the header courtyards, which start 3 mm in) to the leg, %.2f mm" % w_) for w_ in (2.25, 2.0)])
    first("VLOAD_PI_T", "VBAT_SYS", PI_A, dict(junction="J_VPI"), dict(module="pi", net="VBAT_SYS"),
          [("top", w_, None, "Pi load bus, last stretch on the top into the Pi buck's input-capacitor row, %.2f mm" % w_) for w_ in (2.5, 2.25)])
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
    WT = sorted({T["W_CHG"], 6.5, 6.0, 5.5, 5.0, 4.5, 4.0}, reverse=True)      # round 27: the trunk runs under the front ends (Yb 32..39.5, between the fuse holders' through-hole pads and the cells)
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
    cuts = [("P1", T["P1BX"]), ("A", T["JAX"]), ("P2", T["JPX"])]      # round 27: no rail branch (the rail clamp D107 is reached by the small CHG_BUS rail)
    prev, pcut, tops = dict(module="charger", net="CHG_BUS", ref="JP101"), None, {}
    for k, (nm, cx) in enumerate(cuts):
        jn = "J_CHG_" + nm
        t_ = tr("CHG_TRUNK_%d" % (k + 1), prev, dict(junction=jn), "to the cut at Xb %.1f (branch %s)" % (cx, nm),
                (lambda h_, pc=pcut: (lambda x, y, tx, ty: eq(x - h_, pc) and eq(y, JY))) if pcut is not None else (lambda h_: (lambda x, y, tx, ty: eq(y, JY))),
                lambda h_, cx=cx: (lambda x, y, tx, ty: eq(x + h_, cx) and eq(y, JY)), jset=(jn, cx))
        if not t_:
            break
        tops[nm] = JY + t_["width_mm"] / 2
        g.L["junctions"][jn] = [cx, tops[nm]]
        prev, pcut = dict(junction=jn), cx
    if "P1" in tops:
        br("CHG_BUS_P1", "J_CHG_P1", tops["P1"], T["P1BX"], dict(module="isoP1", net="CHG_BUS", ref="Q405"), "up under the P1 cell's zone onto its Dc source")
    if "R" in tops:
        br("CHG_BUS_R", "J_CHG_R", tops["R"], T["RBX"], dict(module="rail", net="CHG_BUS", ref="D107"), "up the gap between the dock R and A1 cells onto the rail clamp")
    if "P2" in tops:
        br("CHG_BUS_P2", "J_CHG_P2", tops["P2"], T["JPX"], dict(module="isoP2", net="CHG_BUS", ref="Q435"), "up the A2 / dock L gap onto the P2 Dc source", ws=(4.0, 3.75))
    if "A" in tops:
        # A1 and A2: one branch up the A1 / A2 gap to a junction between the two charge diodes; from there a short top strip onto each Dc source
        g.L["junctions"]["J_CHG_A2T"] = [T["A2TX"], T["A2TY"]]
        a1 = br("CHG_BUS_A", "J_CHG_A", tops["A"], T["JAX"], dict(junction="J_CHG_A2T"), "up the A1 / A2 gap to the junction between the two charge diodes",
                to_j=None, extra=dict(LIM))
        if a1:
            # round 23: the two stubs stand SIDE BY SIDE in the 7.8 mm between the two pack-node pads (PK_A1 pad 126.9 + 0.2, PK_A2 pad 135.08 - 0.2):
            # A1 centred at A1SX, A2 at A2SX, 0.25 mm apart, each 3.75 mm; the junction's via field between them joins them to the bottom branch
            first("CHG_BUS_A2", "CHG_BUS", 8.5, dict(junction="J_CHG_A2T"), dict(module="isoA2", net="CHG_BUS", ref="Q327"),
                  [("top", 3.75, None, "charger rail CHG_BUS onto the A2 Dc source pads, a short top strip beside the via field in the A1 / A2 gap, 3.75 mm")],
                  start_ok=lambda x, y, tx, ty: abs(x - T["A2SX"]) <= 0.13)
            first("CHG_BUS_A1", "CHG_BUS", 8.5, dict(junction="J_CHG_A2T"), dict(module="isoA1", net="CHG_BUS", ref="Q307"),
                  [("top", 3.75, None, "charger rail CHG_BUS onto the A1 Dc source pads, a short top strip beside the via field in the A1 / A2 gap, 3.75 mm")],
                  start_ok=lambda x, y, tx, ty: abs(x - T["A1SX"]) <= 0.13, same_ok=("CHG_BUS_A2",))      # round 24: the A1 stub TOUCHES the A2 stub's edge at the junction (the raster would refuse the shared edge)
    fg.fields(g)      # round 22: the charger-rail via fields are placed now, before other buses take their places (T6: the inner copper of VLOAD_PI and a ground return stood there)
    first("VBAT_SYS", "VBAT_SYS", 8.0, dict(module="rail", net="VBAT_SYS", ref="JP104"), dict(module="bar", lane="vload"),
          [(ly, w_, None, "fallback level B path (JP104 NOT FITTED) from the rail to the shunt's system pad, %s, %.2f mm (3.5 needed)" % (ly, w_)) for ly in ("top", "bottom") for w_ in (4.0, 3.5)])      # round 27: 3.5 needed (fallback, NOT FITTED link); round 22: top first (3.5 mm: between the JP103 pad and the shunt's Kelvin lanes) (the rail stands beside the shunt), bottom kept for VLOAD_SL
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
    for cid, net, a_, b_, amps, ws in (("BANK_A1", "PK_A1", "in1", "isoA1", 12.7, NW), ("BANK_A2", "PK_A2", "in2", "isoA2", 12.7, NW),
                                       ("PK_P1", "P1_PK", "inP1", "isoP1", 12.7, NW), ("PK_P2", "P2_PK", "inP2", "isoP2", 12.7, NW)):      # round 23 (V6f): every pack node 12.6 A -> 6.5 mm
        first(cid, net, amps, dict(module=a_, lane="pkout"), dict(module=b_, lane="pk"),
              [("top", w_, None, "pack node from the front end's lane straight up into the cell's pack-node strip, %.2f mm" % w_) for w_ in ws],
              start_ok=None)      # round 27: the humidity sensor is gone (V7), PK_P2 may start anywhere on its lane
    for cid, m_, q_, amps, ws, lys in (("BANKL_A1", "isoA1", "Q305", 12.7, NW, ("top", "bottom")), ("BANKL_A2", "isoA2", "Q325", 12.7, NW, ("top", "bottom")),
                                       ("BAT_BANK_P1", "isoP1", "Q403", 12.7, NW, ("bottom", "top")), ("BAT_BANK_P2", "isoP2", "Q433", 12.7, NW, ("top", "bottom"))):      # round 23 (V6f): 12.6 A; BAT_BANK_P1 on the bottom first (SL_VIN takes the top of the dock R / A1 gap)
        first(cid, "BAT_BANK", amps, dict(module=m_, net="BAT_BANK", ref=q_), bank,
              [(ly, w_, None, "Dd drains of the %s cell onto the bank lane, %s, %.2f mm" % (m_[3:], ly, w_)) for ly in lys for w_ in ws])      # round 22: bottom as the second choice (BAT_BANK_P2: the button closes the top)
    p5 = [d for d in g.pads("conn_pi", "+5V_PI")]
    first("5V_PI", "+5V_PI", 9.8, dict(module="pi", lane="p5"), dict(module="conn_pi", net="+5V_PI"),
          [(ly, w_, None, "+5V_PI from the regulator's exit lane onto both +5 V pins, %s, %.1f mm (pi_rail.md line 45: 2 mohm each way)" % (ly, w_)) for ly, ws_ in (("top", (6.0, 5.0, 4.0)), ("bottom", (9.0, 8.0, 7.0, 6.0, 5.0, 4.0))) for w_ in ws_])      # round 22: wider on the bottom (T7: 4 mm gave 3.37 mohm, limit 2.0)
    fg.fields(g)
    if STAGE < 2:
        return
    # ---- 2. ground returns
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    ret("BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    ret("BATA2", a=gnd("conn_battery2"), why="battery A2 return into its minus pin")
    ret("PORT1", b=gnd("conn_dockR"))
    ret("PORT2", b=gnd("conn_dockL"), layers=("bottom", "inner1", "top"))
    # round 22: the pack-node buses and bank branches end inside full cells (no ground via-field place within 7 mm): their returns end on ground pads of the
    # two modules the bus joins (the crowbar's / the controllers' ground pins) when no field can be placed
    ENDS = {"BANK_A1": ("in1", "isoA1"), "BANK_A2": ("in2", "isoA2"), "PK_P1": ("inP1", "isoP1"), "PK_P2": ("inP2", "isoP2"),
            "BANKL_A1": ("isoA1", "bar"), "BANKL_A2": ("isoA2", "bar"), "BAT_BANK_P1": ("isoP1", "bar"), "BAT_BANK_P2": ("isoP2", "bar")}
    for b_ in ("BANK_A1", "BANK_A2", "PK_P1", "PK_P2", "BANKL_A1", "BANKL_A2", "BAT_BANK_P1", "BAT_BANK_P2", "CHG_BUS_P1", "CHG_TRUNK_1", "CHG_TRUNK_2", "CHG_BUS_R", "CHG_BUS_A1", "CHG_BUS_A2", "CHG_BUS_P2", "VBAT_SYS"):
        ok_ = ret(b_) or ret(b_, layers=("inner1",))
        if not ok_ and b_ in ENDS and b_ in ids():
            ret(b_, a=gnd(ENDS[b_][0]), b=gnd(ENDS[b_][1]), layers=("bottom", "inner1"), why="ground return of %s between the ground pads of %s and %s (no via-field place in the cells)" % ((b_,) + ENDS[b_]))
    ret("SL_VIN", layers=("bottom", "inner1"))
    ret("VLOAD_SL", width=[14.0], layers=("inner1", "bottom")) or ret("VLOAD_SL")
    ret("PV_POS", width=[12.0, 9.0, 7.0, 6.0], layers=("bottom",)) or ret("PV_POS")
    if "PV_CONN_P_B" in ids():
        ret(["PV_CONN_P", "PV_CONN_P_B"], amps=7.3, width=20.0, layers=("inner1",), pa=(-12.5, -29.0), pb=(6.0, -27.5)) or ret(["PV_CONN_P", "PV_CONN_P_B"], amps=7.3, layers=("inner1",))
    else:
        ret("PV_CONN_P", width=8.0) or ret("PV_CONN_P", width=4.25)
    ret("PV_NEG", pa=(-5.0, -6.0), pb=(1.5, -6.0)) or ret("PV_NEG")
    ret("5V_PI", b=gnd("conn_pi"), width=[11.0, 8.0], layers=("inner1", "bottom"), why="ground return of 5V_PI into the header's ground pins (under 2 mohm, pi_rail.md line 45)")
    ret("VLOAD_PI", layers=("inner1", "bottom"))
    ret("VLOAD_PI_T", layers=("inner1", "bottom"))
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
    R("R_VBAT_SYS_pisig", "VBAT_SYS", "top", 0.01, dict(module="pisig", net="VBAT_SYS"), dict(junction="J_VPI"), width=0.3, why="force-on jumper JP1001 pin 1 to the Pi load bus at its junction beside the buck (V6: lifted from VBAT_SYS)")
    small_rails()
    lanes9(g)
    fg.fields(g)
    X = g.ctx()
    g.L.pop("routes", None)
    c5.check_channels(X)
    g.L["routes"] = X.routes_out
    g.L["routes_note"] = "net -> track edges [layer, cx, cy, dx, dy] and vias ['via', cx, cy, layer a, layer b] on the 2 mm channel grid of scripts/pack_checks5.py (origin = lower / right corner of the outline's bounding box); validated at check time"


HUB_PREF = ("conn_pi", "pisig", "charger", "adc", "bar")
HUB_I2C = ("bar", "charger", "adc", "pisig")


def lanes9(g):
    """fg.lanes with the hub of each net chosen for netlist V6 (no MCU): the Pi harness header for its signals, else the Pi signal cluster (bus A), else the
    charger, the ADC, the bar; else the first module. Same widths and layers as fg.lanes."""
    X = g.ctx()
    shared = {n: m for n, m in X.netmods.items() if len(m) >= 2}
    have = {n for c in g.L["corridors"] for n in [c5.cnet(c)] + list(c.get("carries", []))}
    groups = {}
    for n in sorted(shared):
        if n in have or not c5.lane_kind(n):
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
            w = max(0.5, math.ceil((len(ns) * (c5.TRACK + c5.SPACE) + c5.SPACE) * 4 - 1e-9) / 4.0)
            cid = "L_%s_%s" % (m, hubm) + ("" if depth == 0 else "_%d" % depth)
            depth += 1
            done = None
            for layer in ("inner2", "bottom"):
                n0 = len(g.L["unrouted"])
                done = g.route(cid, ns[0], layer, 0.02, dict(module=m, net=ns[0]), dict(module=hubm, net=ns[0]), width=w, quiet=True, extra=dict(carries=ns),
                               why="lane for %d net(s) between %s and %s" % (len(ns), m, hubm))
                if done:
                    break
                del g.L["unrouted"][n0:]
            if not done and len(ns) > 1 and depth < 6:
                h_ = len(ns) // 2
                pend += [ns[:h_], ns[h_:]]
            elif not done:
                g.L["unrouted"].append(dict(id=cid, why="no free inner-2 or bottom lane for %s" % ", ".join(ns)))


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r27") if (place_only or "--tmp" in a) else None
    g = finish(arrange(H, a[a.index("--name") + 1] if "--name" in a else None), place_only)
    g.L["tunables"] = dict(T)
    f = g.save(folder)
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
