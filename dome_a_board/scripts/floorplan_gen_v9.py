#!/usr/bin/env python3
"""Round 21 (2 Dec 2026): arrangement V9 for netlist V6 (D-029: Pi is the only computer; fuse + crowbar in front of each pack's isolation cell; Starlink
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
OUTLINE = "state/placement/outline_V6.json"
T = {      # tunables of this arrangement (mm)
    "FY": 25.5, "CYC": 40.25, "P1F": 71.35, "A1F": 108.34, "P2H": 140.6, "SLX": 78.95, "BX": 121.6, "SWX": 76.3, "SWY": 72.0, "S13X": 105.09, "S13Y": 29.5,
    "RLX": 49.0, "RLY": 28.0, "S11X": 66.3, "S11Y": 33.0, "S1X": 179.7, "S1Y": 44.5, "S12X": 186.6, "S12Y": -8.0, "PBX": 166.0, "AMX": 147.75, "AMY": -11.9,
    "W_PV_POS": 7.75, "W_P": 6.75, "W_SL": 8.0, "W_SLV": 9.0, "W_PI": 4.75, "W_RET": 10.0, "W_CHG": 9.0,
}
for k_ in list(T):
    if "--" + k_ in sys.argv:
        T[k_] = float(sys.argv[sys.argv.index("--" + k_) + 1])
STAGE = int(sys.argv[sys.argv.index("--stage") + 1]) if "--stage" in sys.argv else 3


class V9(g2.G2):
    pass


def arrange(H, name=None):
    dropped = ["b12_boost_a", "conn_starlink", "conn_starlink_mf2", "b13_spares", "conn_spare", "ui_env"]      # scope names the checker reads (boost: SL_OUT alias; spares: their three buses are not asked); none has a module file
    fp.scope_alias(dropped)
    g = V9(name or "V9_D%d" % H, H, "outline V6 (frozen board_envelope_v5.json), band 174 x %.0f mm, one-sided, netlist V6 (D-029): four pack columns, bank bar on top; round 21" % H,
           dropped=dropped, outline_file=OUTLINE, W=174.0)
    g.boost, g.one = False, False
    g.L.update(one_sided=True, variant="V9", one_pack=False)
    P = g.place
    es = lambda id, module, xb, instance=None, why="": P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    FY, CY = T["FY"], T["CYC"]
    ch = MODS["b01_charger_a"]["bounding_box"]
    wd = MODS["b04_iso"]["bounding_box"]["w"]
    # front ends: fuse battery pad (rot 180: 3.4 mm from the low-Xb end) straight over the header's + pin (A header 3.0, dock header 3.2 from its low-Xb end).
    # cells: pack-node entry lane centred on the front end's pack-node lane (A cell = fe + 6.9; dock cell = fe + 16.85 - (wd - 10)).
    # Order right to left: dock R | (Starlink group under the gap kept for post S13) | A1 | A2 | dock L (its header jogs right of its front end)
    dk = 16.85 - (wd - 10.0)
    P("inP1", "b04_in", T["P1F"], FY, 180, instance="1", why="dock R front end over its header: fuse battery pad on the + pin, pack-node lane up into the P1 cell")
    P("in1", "b03_in", T["A1F"], FY, 180, instance="1", why="battery A1 front end over its header; the 6.5 mm gap right of it holds post S13")
    P("in2", "b03_in", T["A1F"] + 20.6, FY, 180, instance="2", why="battery A2 front end over its header")
    p2f = T["A1F"] + 6.9 + 20.6 + 20.3 + 0.3 - dk
    P("inP2", "b04_in", p2f, FY, 180, instance="2", why="dock L front end under its cell; its header stands %.1f mm to the right (the stretch ends at Xb 147): PORT2 jogs on the bottom" % (p2f + 3.4 - T["P2H"] - 3.2))
    es("conn_dockR", "conn_dock", T["P1F"] + 0.2, "R", "dock R header under its front end (stretch Xb 68.5..147)")
    es("conn_battery", "conn_battery", T["A1F"] + 0.4, "1", "battery A1 header under its front end")
    es("conn_battery2", "conn_battery", T["A1F"] + 20.6 + 0.4, "2", "battery A2 header under its front end")
    es("conn_dockL", "conn_dock", T["P2H"], "L", "dock L header at the left end of the stretch")
    es("conn_starlink", "conn_starlink_dir", T["SLX"], None, "Starlink header group (shallow, round 21) between the dock R and battery A1 headers, under post S13's gap")
    P("isoP1", "b04_iso", T["P1F"] + dk, CY, 180, instance="1", why="P1 isolation cell above its front end: pack node straight up into the entry lane, Dd drains up")
    P("isoA1", "b03_iso", T["A1F"] + 6.9, CY, 180, instance="1", why="A1 isolation cell above its front end, Dd drains up onto the bank lane")
    P("isoA2", "b03_iso", T["A1F"] + 20.6 + 6.9, CY, 180, instance="2", why="A2 isolation cell above its front end, Dd drains up onto the bank lane")
    P("isoP2", "b04_iso", p2f + dk, CY, 180, instance="2", why="P2 isolation cell at the left end above its front end")
    BY = CY + MODS["b03_iso"]["bounding_box"]["h"] + 0.3
    P("bar", "b03_bar", T["BX"], BY, 180, why="bank bar across the tops of the A cells: both A cells' drains stand on its lane; the dock cells reach its two ends; load exit up")
    P("switch", "b12_switch", T["SWX"], T["SWY"], 0, why="Starlink switch above the dock R cell beside the bar: VLOAD in at its top from the bar's load exit, SL_VIN down to the header group")
    # charger and right side
    CHY = H - 8.0 - fp.EDGE - ch["h"]
    P("charger", "b01_charger_a", 0.8, CHY, 180, why="charger along the top right under the hinge notch: PV in at its right end, JP101 at its lower left corner")
    P("conn_pv", "conn_pv", -12.21, 0.5 - 25.25, 180, why="PV header on the right leg's top edge (as round 17 / 18)")
    P("pv", "b02_pv", 2.95, -23.35, 180, why="PV block LEFT of the PV header, turned 180 (as round 18)")
    P("rail", "b01_rail", T["RLX"], T["RLY"], 0, why="charger-rail parts under the charger's exit corner")
    P("ts2", "b01_ts2", 30.0, 1.0, why="A2 NTC comparator under the charger, quiet side")
    P("adc", "b04_adc", 30.0, 12.0, why="wing-NTC / Starlink-sense ADC under the charger, quiet side")
    P("ntcP1", "b04_ntc", 55.0, 1.0, instance="1", why="dock R wing NTC input right of the dock R header (lead arrives with the dock lead)")
    P("ntc1", "b03_ntc", T["A1F"] - 8.6, 1.0, instance="1", why="pack A1 NTC header right of the A1 battery header, beside the Starlink group")
    P("ntc2", "b03_ntc", T["A1F"] + 12.25, 1.0, instance="2", why="pack A2 NTC header between the A1 and A2 battery headers")
    P("ntcP2", "b04_ntc", 147.1, 1.25, instance="2", why="dock L wing NTC input left of the dock L header, under the AudioMoth port")
    # left end and left leg
    P("audiomoth", "ui_audiomoth", T["AMX"], T["AMY"], why="AudioMoth port at the band's lower left, under the dock L front end, above the Pi buck")
    P("conn_pi", "conn_pi", 151.5, -51.5, 90, why="Pi harness header (20 circuits) on the left leg's inner edge, Yb -51.5..-16.3, plug toward -Xb (enclosure, 2 Dec)")
    P("pi", "b10_pi_a", T["PBX"], -41.0, why="Pi regulator in the left leg beside the harness header (22.4 mm wide since round 21: link upright)")
    P("pisig", "b11_pi_sig", 165.25, -51.0, why="Pi harness signal cluster in the leg under the regulator, beside the header's signal pins")
    P("button", "ui_button", 155.0, 69.8, why="button header at the band's upper left, near its lead point")
    P("sht", "b15_sht40", 181.15, 17.65, 270, why="humidity sensor on the left strip's edge below the vent")
    g.row_spare = 0.0
    g.geo = dict(FY=FY, CY=CY, BY=BY, CHY=CHY)
    return g


def posts(g):
    O = g.O
    MV = {(179.0, 44.5): ("S1", "the dock L cell reaches the left strip"), (71.2, 33.0): ("S11", "the dock R front end stands over its header"), (105.5, 29.5): ("S13", "it stands in the gap between the dock R and A1 front ends")}
    for k, (x, y) in enumerate(O.d["screws_fixed"]):
        nx, ny = O.ev(x), O.ev(y)
        mv = MV.get((round(nx, 1), round(ny, 1)))
        if mv:
            tx, ty = T[mv[0] + "X"], T[mv[0] + "Y"]
            g.screw("S%d" % (k + 1), tx, ty, (nx, ny), "enclosure post, moved %.1f mm: %s" % (math.hypot(tx - nx, ty - ny), mv[1]))
            continue
        g.screw("S%d" % (k + 1), nx, ny, (nx, ny), "enclosure post (outline file)")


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
    first("PV_POS", "PV_POS", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", net="PV_POS"),
          [("top", w_, None, "protected PV + up the band's right end into the charger's input capacitors, %.2f mm" % w_) for w_ in (T["W_PV_POS"], 7.0, 6.0)])

    # ---- charger rail CHG_BUS (8.5 A): JP101 -> P1 cell (channel beside the charger) -> A1 -> A2 -> P2; rail parts off JP101
    def chg(cid, a_, b_, what):
        return first(cid, "CHG_BUS", 8.5, a_, b_, [(ly, w_, None, "charger rail CHG_BUS %s, %s, %.2f mm (3.8 needed for 8.5 A; wider for the 3.88 mohm budget)" % (what, ly, w_))
                                                   for ly in ("top", "bottom") for w_ in (T["W_CHG"], 6.0, 4.0)])
    chg("CHG_BUS_P1", dict(module="charger", net="CHG_BUS", ref="JP101"), dict(module="isoP1", net="CHG_BUS", ref="Q405"), "from the charger's exit link up the channel onto the P1 cell's Dc source")
    chg("CHG_BUS_R", dict(module="charger", net="CHG_BUS", ref="JP101"), dict(module="rail", net="CHG_BUS", ref="D107"), "from the exit link onto the rail clamp")
    chg("CHG_BUS_A1", dict(module="isoP1", net="CHG_BUS", ref="Q405"), dict(module="isoA1", net="CHG_BUS", ref="Q307"), "on from the P1 cell to the A1 cell's Dc source")
    chg("CHG_BUS_A2", dict(module="isoA1", net="CHG_BUS", ref="Q307"), dict(module="isoA2", net="CHG_BUS", ref="Q327"), "on from the A1 cell to the A2 cell's Dc source")
    chg("CHG_BUS_P2", dict(module="isoA2", net="CHG_BUS", ref="Q327"), dict(module="isoP2", net="CHG_BUS", ref="Q435"), "on from the A2 cell to the P2 cell's Dc source")
    first("VBAT_SYS", "VBAT_SYS", 8.0, dict(module="rail", net="VBAT_SYS", ref="JP104"), dict(module="bar", net="VBAT_SYS", ref="R501"),
          [(ly, w_, None, "fallback level B path (JP104 NOT FITTED) from the rail to the shunt's system pad, %s, %.2f mm (3.5 needed)" % (ly, w_)) for ly in ("bottom", "top") for w_ in (8.0, 6.0, 4.0)])
    # ---- packs: header -> fuse; fuse lane -> cell; cell drains -> bank lane
    R("BATA", "BATA1_P", "top", 7.3, dict(module="conn_battery", net="BATA1_P"), dict(module="in1", net="BATA1_P", ref="F301"), width=3.1, why="battery A1 + from the header's pin straight up onto its fuse")
    R("BATA2", "BATA2_P", "top", 7.3, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"), width=3.1, why="battery A2 + from the header's pin straight up onto its fuse")
    R("PORT1", "P1_PORT", "top", 12.0, dict(module="conn_dockR", net="P1_PORT"), dict(module="inP1", net="P1_PORT", ref="F401"), width=6.25, why="dock R + from the header's pin straight up onto its fuse")
    first("PORT2", "P2_PORT", 12.0, dict(module="conn_dockL", net="P2_PORT"), dict(module="inP2", net="P2_PORT", ref="F431"),
          [(ly, w_, None, "dock L + from the header's pin across to its fuse, %s, %.2f mm" % (ly, w_)) for ly in ("top", "bottom") for w_ in (T["W_P"], 6.25)])
    for cid, net, a_, b_, amps, ws in (("BANK_A1", "PK_A1", "in1", "isoA1", 10.0, (4.75, 4.7, 4.65)), ("BANK_A2", "PK_A2", "in2", "isoA2", 10.0, (4.75, 4.7, 4.65)),
                                       ("PK_P1", "P1_PK", "inP1", "isoP1", 12.0, (6.25, 6.1, 6.05)), ("PK_P2", "P2_PK", "inP2", "isoP2", 12.0, (6.25, 6.1, 6.05))):
        first(cid, net, amps, dict(module=a_, lane="pkout"), dict(module=b_, lane="pk"),
              [("top", w_, None, "pack node from the front end's lane straight up into the cell's pack-node strip, %.2f mm" % w_) for w_ in ws])
    for cid, m_, q_, amps, ws in (("BANKL_A1", "isoA1", "Q305", 10.0, (6.0, 4.75)), ("BANKL_A2", "isoA2", "Q325", 10.0, (6.0, 4.75)),
                                  ("BAT_BANK_P1", "isoP1", "Q403", 12.0, (T["W_P"], 6.25, 6.1)), ("BAT_BANK_P2", "isoP2", "Q433", 12.0, (T["W_P"], 6.25, 6.1))):
        first(cid, "BAT_BANK", amps, dict(module=m_, net="BAT_BANK", ref=q_), bank,
              [("top", w_, None, "Dd drains of the %s cell onto the bank lane, %.2f mm" % (m_[3:], w_)) for w_ in ws])
    # ---- loads
    first("VLOAD_SL", "VLOAD", fp.SL_DIRECT_A, vload, dict(module="switch", lane="vs"),
          [(ly, w_, None, "load bus from the bar's load exit to the Starlink switch's exposed pad, %s, %.2f mm" % (ly, w_)) for ly in ("top", "bottom") for w_ in (T["W_SL"], 6.0, 4.0)])
    first("SL_VIN", "SL_VIN", fp.SL_DIRECT_A, dict(module="switch", net="SL_VIN", ref="U1201"), dict(module="conn_starlink", net="SL_VIN", ref="JP1201"),
          [(ly, w_, None, "switched Starlink feed from the switch's OUT pins down to the isolation link at the header, %s, %.2f mm" % (ly, w_)) for ly in ("bottom", "top") for w_ in (T["W_SLV"], 8.0, 6.0, 4.0)])
    first("VLOAD_PI", "VLOAD", 2.7, vload, dict(module="pi", net="VLOAD"),
          [(ly, w_, None, "load bus to the Pi regulator in the leg, %s, %.2f mm" % (ly, w_)) for ly in ("inner2", "bottom") for w_ in (T["W_PI"], 3.0, 2.0)])
    p5 = [d for d in g.pads("conn_pi", "+5V_PI")]
    first("5V_PI", "+5V_PI", 5.0, dict(module="pi", lane="p5"), dict(module="conn_pi", net="+5V_PI"),
          [(ly, w_, None, "+5V_PI from the regulator's exit lane onto both +5 V pins, %s, %.1f mm (pi_rail.md line 45: 2 mohm each way)" % (ly, w_)) for ly in ("top", "bottom") for w_ in (6.0, 5.0, 4.0)])
    fg.fields(g)
    if STAGE < 2:
        return
    # ---- 2. ground returns
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    ret("BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    ret("BATA2", a=gnd("conn_battery2"), why="battery A2 return into its minus pin")
    ret("PORT1", b=gnd("conn_dockR"))
    ret("PORT2", b=gnd("conn_dockL"), layers=("bottom", "inner1", "top"))
    for b_ in ("BANK_A1", "BANK_A2", "PK_P1", "PK_P2", "BANKL_A1", "BANKL_A2", "BAT_BANK_P1", "BAT_BANK_P2", "CHG_BUS_P1", "CHG_BUS_R", "CHG_BUS_A1", "CHG_BUS_A2", "CHG_BUS_P2", "VBAT_SYS"):
        ret(b_) or ret(b_, layers=("inner1",))
    ret("SL_VIN", width=[12.0, 10.0, 8.0], layers=("inner1", "top", "bottom")) or ret("SL_VIN")
    ret("VLOAD_SL", width=[10.0, 8.0], layers=("inner1", "bottom")) or ret("VLOAD_SL")
    ret("PV_POS", width=[12.0, 9.0, 7.0, 6.0], layers=("bottom",)) or ret("PV_POS")
    if "PV_CONN_P_B" in ids():
        ret(["PV_CONN_P", "PV_CONN_P_B"], amps=7.3, width=20.0, layers=("inner1",), pa=(-12.5, -29.0), pb=(6.0, -27.5)) or ret(["PV_CONN_P", "PV_CONN_P_B"], amps=7.3, layers=("inner1",))
    else:
        ret("PV_CONN_P", width=8.0) or ret("PV_CONN_P", width=4.25)
    ret("PV_NEG", pa=(-5.0, -6.0), pb=(1.5, -6.0)) or ret("PV_NEG")
    ret("5V_PI", b=gnd("conn_pi"), width=[11.0, 8.0], layers=("inner1", "bottom"), why="ground return of 5V_PI into the header's ground pins (under 2 mohm, pi_rail.md line 45)")
    ret("VLOAD_PI", layers=("inner1", "bottom"))
    fg.fields(g)
    if STAGE < 3:
        return
    # ---- 3. lanes
    pick("5V_AM", "+5V_PI", ("inner2", "bottom"), 0.5, dict(module="pi", net="+5V_PI"), dict(module="audiomoth", net="+5V_PI"), width=0.5, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm")
    pick("TS", "CHG_TS_LEAD", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS_LEAD"), dict(module="charger", net="CHG_TS_LEAD"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS_LEAD"]), why="pack A1 NTC lead line from its header to the series position R141 at the charger")
    small_rails()
    lanes9(g)
    fg.fields(g)
    X = g.ctx()
    g.L.pop("routes", None)
    c5.check_channels(X)
    g.L["routes"] = X.routes_out
    g.L["routes_note"] = "net -> track edges [layer, cx, cy, dx, dy] and vias ['via', cx, cy, layer a, layer b] on the 2 mm channel grid of scripts/pack_checks5.py (origin = lower / right corner of the outline's bounding box); validated at check time"


HUB_PREF = ("conn_pi", "pisig", "charger", "adc", "bar")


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
        hubm = next((h for h in HUB_PREF if h in ms), ms[0])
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
    folder = os.path.join(fg.ROOT, "out", "tmp", "r21") if (place_only or "--tmp" in a) else None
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
