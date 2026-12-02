#!/usr/bin/env python3
"""Round 19 (2 Dec 2026): arrangement V7 = V6 (round 18) with the pack isolation V4 of the netlist at 3644f26 (D-026, D-028) on state/placement/outline_V6.json.
  .venv/bin/python scripts/floorplan_gen_v7.py 96 [--place] [--tmp] [--stage 1|2|3] [--<TUNABLE> value]
ONE hand-made arrangement, NOT an optimum, and NOT a passing one (PACKING.md Round 19). What differs from scripts/floorplan_gen_v6.py:
  cells     four isolation cells (b03_iso x 2, b04_iso x 2): A1 / A2 directly above their input stages (pack node straight up into the cell), P1 above port 1
            beside the charger's exit corner, P2 above port 2 at the left end; every cell's Dd drains face up
  bar       bank bar ABOVE the A cells: the cells' drain edges stand on its bank lane; the dock cells reach the lane's two ends by a bank feed each
  rail      charger-rail parts (clamp, bleed, landing pads, the two NOT FITTED fallback links) between port 1 and the P1 cell at the charger's exit corner
  CHG_BUS   new bus: charger exit link -> rail -> the Dc source of each cell (8.5 A)
  VBAT_SYS  the id the checker requires is now the fallback path JP104 (rail) -> shunt R501 (bar), 8 A: the charger output itself is CHG_BUS
  switch    Starlink switch beside the bar in the same row (left of it)
  clamps    one pack-side clamp per A stage (b03_tvs) between its battery header and its stage
The stack stage + cell + bar is 70.2 mm deep from Yb 36.9: it needs D 108. At D 94 / 96 / 98 the SAME positions are written, so that the checker
states by how much they miss. Power flow: PV -> charger -> CHG_BUS -> cells -> pack nodes -> packs; packs -> pack nodes -> cells -> bank lane -> shunt -> loads.
Buses: own list below."""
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
    "SY": 36.9, "X1": 94.14, "BX": 100.0, "CA1": 95.9, "CP1": 75.6, "CP2": 140.0, "G": 0.2, "TV1": 109.0, "TV2": 140.2, "TV2Y": 38.0, "PVY": -23.35, "RY": 52.6, "W_CHG": 4.0, "P1": 75.44, "P2": 154.3, "SWX": 137.3, "SWY": 0.0, "SLX": 122.87, "B2G": 5.0, "MX": 42.9, "SHY": 60.2, "SLC": 141.5, "SHX": 181.15, "PY2": 22.2, "PY": 19.5,
    "W_PV_POS": 7.75, "W_VBAT": 14.0, "W_BATA2": 3.5, "W_BANK_A2": 3.0, "W_P": 6.75, "W_SL": 8.0, "W_SLV": 8.0, "W_PI": 4.75, "W_RET": 10.0,
}
for k_ in list(T):
    if "--" + k_ in sys.argv:
        T[k_] = float(sys.argv[sys.argv.index("--" + k_) + 1])
STAGE = int(sys.argv[sys.argv.index("--stage") + 1]) if "--stage" in sys.argv else 3


class V7(g2.G2):
    pass


def arrange(H, name=None):
    dropped = ["b12_boost_a", "conn_starlink", "conn_starlink_mf2", "b13_spares", "conn_spare", "ui_env"]      # scope names the checker reads (boost: SL_OUT alias; spares: their three buses are not asked). b12_boost_a, b13_spares, conn_spare and ui_env have no module file any more (blocks removed from the netlist)
    fp.scope_alias(dropped)
    g = V7(name or "V7_D%d" % H, H, "outline V6 (frozen board_envelope_v5.json), band 174 x %.0f mm, one-sided, pack isolation V4 (four cells), two battery inputs; round 19" % H,
           dropped=dropped, outline_file=OUTLINE, W=174.0)
    g.boost, g.one = False, False
    g.L.update(one_sided=True, variant="V7", one_pack=False)
    P = g.place
    st, br, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a"))
    es = lambda id, module, xb, instance=None, why="": P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    SY, X1 = T["SY"], T["X1"]
    cl = MODS["b03_iso"]["bounding_box"]
    CYB = SY + st["h"] + T["G"]
    BY = CYB + cl["h"] + T["G"]
    # lower stretch, right to left
    es("conn_dockR", "conn_dock", T["P1"] - 6.4, "R", "dock R header at the right end of the stretch, right of port 1")
    P("port1", "b04_port", T["P1"], T["PY"], 270, instance="1", why="port 1 upright beside the dock R header, hard against the charger's left end (the charger's output runs on the bottom)")
    es("conn_battery", "conn_battery", X1 - 0.2, "1", "battery A1 header, stage 1 directly behind it")
    es("conn_battery2", "conn_battery", X1 - 0.2 + 10.26 + T["B2G"], "2", "battery A2 header (PROVISIONAL J321), %.1f mm from battery A1's, under stage 1's left half: its lead goes up and across onto stage 2's fuse" % T["B2G"])
    es("conn_starlink", "conn_starlink_dir", T["SLX"], None, "Starlink header group (PROVISIONAL) under stage 2, 3 mm from the dock L header: its link pad beside the foot of the switch")
    es("conn_dockL", "conn_dock", 140.55, "L", "dock L header at the left end of the stretch")
    P("port2", "b04_port", T["P2"], T["PY2"], 270, instance="2", why="port 2 upright left of the dock L header at the band's left end; the column between stage 2 and this port holds the Starlink switch")
    P("in1", "b03_in", X1, SY, 180, instance="1", why="battery A1 input stage behind its header")
    P("in2", "b03_in", X1 + st["w"] + 0.3, SY, 180, instance="2", why="battery A2 input stage (PROVISIONAL)")
    P("isoA1", "b03_iso", T["CA1"], CYB, 180, instance="1", why="A1 isolation cell directly above stage 1: pack node straight up into it, Dd drains up onto the bank lane, Dc source toward the charger")
    P("isoA2", "b03_iso", T["CA1"] + cl["w"] + 0.3, CYB, 180, instance="2", why="A2 isolation cell directly above stage 2")
    P("isoP1", "b04_iso", T["CP1"], T["RY"] + MODS["b01_rail"]["bounding_box"]["h"] + 0.3, 180, instance="1", why="P1 isolation cell above port 1 beside the charger's exit corner: pack node down onto port 1's top end, bank feed left onto the lane")
    P("isoP2", "b04_iso", T["CP2"], CYB, 180, instance="2", why="P2 isolation cell above port 2 at the left end: pack node down onto port 2's top end, bank feed right onto the lane")
    P("rail", "b01_rail", T["CP1"], T["RY"], 180, why="charger-rail parts at the charger's exit corner between port 1 and the P1 cell")
    P("tvs1", "b03_tvs", T["TV1"], 29.9, 180, instance="1", why="pack-side clamp of A1 between the header and the stage, at the fuse's stage-side pad")
    P("tvs2", "b03_tvs", T["TV2"], T["TV2Y"], 90, instance="2", why="pack-side clamp of A2 upright in the column left of stage 2, beside its fuse (no room between the Starlink group and the stage)")
    P("bar", "b03_bar", T["BX"], BY, 180, why="bank bar above the A cells: their drain edges stand on its lane; shunt end toward the charger")
    P("switch", "b12_switch", T["SWX"], BY + T["SWY"], 180, why="Starlink switch left of the bar in the same row: load bus in at its right end, output at its left end")
    # left leg: Pi
    P("conn_pi", "conn_pi", 151.5, -51.5, 90, why="Pi harness header on the left leg's inner edge, plug toward -Xb (exchange 66: Yb -52..-24 preferred)")
    P("pi", "b10_pi_a", 148.0, -25.0, why="Pi regulator across the leg's top above the header: 5 V out of its lower left corner down behind the header onto its +5 V pins")
    P("pisig", "b11_pi_sig", 179.3, -52.0, 270, why="Pi harness signal cluster behind the header in the leg")
    # right: charger, PV, quiet blocks
    CY = H - 8.0 - fp.EDGE - ch["h"]
    P("charger", "b01_charger_a", 0.8, CY, 180, why="charger along the top right under the hinge notch: PV in at its right end, output at its lower left corner")
    P("conn_pv", "conn_pv", -12.21, 0.5 - 25.25, 180, why="PV header on the right leg's top edge, slid 3 mm toward +Xb (exchange 69, option b), plug pointing up into the cut corner")
    P("pv", "b02_pv", 2.95, T["PVY"], 180, why="PV block LEFT of the PV header, turned 180: both inputs face the header, protected PV out of its left side")
    P("aon", "b07_aon", -15.2, -46.8, why="always-on supply in the right leg under the PV header")
    P("usb", "ui_usb", 13.0, -53.0, why="service USB-C (vertical, lid off) in the right leg")
    P("coin", "ui_coin", 18.6, 0.75, 180, why="coin cell clip on the lower edge under the charger, slide path above it up to the charger")
    P("mcu", "b08_mcu", T["MX"], 0.8, 270, why="MCU under the charger (turned 270), right of the dock R header")
    P("shared", "b04_shared", T["MX"] - 1.2, 31.2, why="port references above the MCU")
    P("ts2", "b01_ts2", T["P1"] + 0.35, 8.4, why="PROVISIONAL pack A2 comparator strip under port 1, directly above the two NTC headers")
    P("ntc1", "b03_ntc", T["P1"] + 1.65, 1.0, instance="1", why="pack A1 NTC header on the lower edge under port 1")
    P("ntc2", "b03_ntc", T["P1"] + 9.65, 1.0, instance="2", why="pack A2 NTC header (PROVISIONAL J102) beside it")
    P("audiomoth", "ui_audiomoth", 152.75, 2.45, why="AudioMoth port at the left end under port 2, reaching onto the left strip (exchange 66)")
    P("button", "ui_button", 166.0, 54.9, why="button header at the left end, half on the left strip")
    P("sht", "b15_sht40", T["SHX"], T["SHY"], 90, why="humidity sensor on the left strip's edge beside the vent, 25 mm or more from the power parts of port 2 and the switch")
    g.row_spare = 0.0
    g.geo = dict(SY=SY, BY=BY, CY=CY, X1=X1)
    return g


def posts(g):
    O = g.O
    for k, (x, y) in enumerate(O.d["screws_fixed"]):
        g.screw("S%d" % (k + 1), O.ev(x), O.ev(y), (O.ev(x), O.ev(y)), "enclosure post (outline file)")


def finish(g, place_only=False):
    posts(g)
    g.furniture()
    LB = g.O.d["lid_bosses"]
    g.L["bosses"] = [[g.O.ev(a), g.O.ev(b)] for a, b in LB["plain_bosses_xb"]]
    g.L["bosses_note"] = "the outline file's notches (the lid bosses stand where the board is cut away)"
    g.L["leads"] = []
    lp = g.O.d["lead_points"]
    for m, r in (("audiomoth", "J1401"), ("audiomoth", "J1402"), ("port2", "J432"), ("port1", "J402"), ("ntc1", "J101"), ("ntc2", "J102"), ("button", "J1701")):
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
            hub = "mcu" if (n == "+3V3_AON") else (sorted(have)[0] if have else ms[0])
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
    bl = next(z for z in P["bar"].lanes if z["name"] == "bank")["r"]
    # ---- 1. power
    first("PV_CONN_P", "PV_CONN_P", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"),
          [("top", w_, None, "PV + from the header's pin round the back of its pin row into the fuse, %.2f mm" % w_) for w_ in (4.25, 4.0, 3.75, 3.5, 3.25)],
          via=[(-13.5, -21.0), (-6.0, -26.75)])
    cp_ = ids().get("PV_CONN_P")
    if cp_:      # second copy on the bottom: joined at the header's through-hole pin and by a via field at the fuse
        fb, jb = field_on(g, "F_PVC_1", "PV_CONN_P", 3.65, cp_["rects"][-1], "joins the two copies of PV_CONN_P at the fuse", prefer=c5.centre_line(cp_)[-1])
        if fb:
            wt = cp_["width_mm"]
            cb = first("PV_CONN_P_B", "PV_CONN_P", 3.65, dict(module="conn_pv", net="PV_CONN_P"), dict(junction=jb),
                       [("bottom", w_, None, "second copy of PV_CONN_P on the bottom (in parallel with the top strip: joined by the header's through-hole pin and a via field at the fuse), %.2f mm" % w_) for w_ in (wt, 4.0, 3.5, 3.25)],
                       end_ok=touch_ok(c5.rr(fb))(math.ceil(wt * 4 - 1e-9) / 8.0), extra=dict(doubled_with="PV_CONN_P"))
            if cb:
                cp_["doubled_with"] = "PV_CONN_P_B"
                cp_["amps"] = 3.65
    R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG", ref="Q201"), why="PV - from the header's pin onto the reverse-polarity FET's pads")
    first("PV_POS", "PV_POS", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", net="PV_POS"),
          [("top", w_, None, "protected PV + out of the PV block's left side, over its top and up the band's right end into the charger's input capacitors, %.2f mm (3.1 needed: wider for its length)" % w_) for w_ in (T["W_PV_POS"], 7.0, 6.0)])
    # ---- V4: charger rail CHG_BUS from the exit link to the rail parts and to the Dc source of every cell (8.5 A, _shared.yaml)
    def chg(cid, a_, b_, what):
        return first(cid, "CHG_BUS", 8.5, a_, b_, [(ly, w_, None, "charger rail CHG_BUS %s, %s, %.2f mm (3.7 needed for 8.5 A)" % (what, ly, w_)) for w_ in (T["W_CHG"], 3.75) for ly in ("top", "bottom")])
    chg("CHG_BUS_R", dict(module="charger", net="CHG_BUS", ref="JP101"), dict(module="rail", net="CHG_BUS", ref="D107"), "from the charger's exit link onto the rail clamp")
    chg("CHG_BUS_P1", dict(module="rail", net="CHG_BUS", ref="D107"), dict(module="isoP1", net="CHG_BUS", ref="Q405"), "from the rail onto the P1 cell's Dc source")
    chg("CHG_BUS_A1", dict(module="rail", net="CHG_BUS", ref="JP103"), dict(module="isoA1", net="CHG_BUS", ref="Q307"), "from the rail onto the A1 cell's Dc source")
    chg("CHG_BUS_A2", dict(module="isoA1", net="CHG_BUS", ref="Q307"), dict(module="isoA2", net="CHG_BUS", ref="Q327"), "on from the A1 cell to the A2 cell's Dc source")
    chg("CHG_BUS_P2", dict(module="isoA2", net="CHG_BUS", ref="Q327"), dict(module="isoP2", net="CHG_BUS", ref="Q435"), "on from the A2 cell to the P2 cell's Dc source")
    # the id the checker requires as VBAT_SYS: since V4 the only VBAT_SYS copper outside the bar is the fallback path from JP104 (NOT FITTED) to the shunt's system pad
    first("VBAT_SYS", "VBAT_SYS", 8.0, dict(module="rail", net="VBAT_SYS", ref="JP104"), dict(module="bar", net="VBAT_SYS", ref="R501"),
          [(ly, w_, None, "fallback level B path (JP104 NOT FITTED) from the rail to the shunt's system pad, %s, %.2f mm (3.5 needed)" % (ly, w_)) for w_ in (4.0, 3.5) for ly in ("top", "bottom")])
    R("BATA", "BATA1_P", "top", 7.0, dict(module="conn_battery", net="BATA1_P"), dict(module="in1", net="BATA1_P", ref="F301"), why="battery A1 + from the header's back-row pin up onto its fuse")
    first("BANK_A1", "PK_A1", 7.0, dict(module="in1", net="PK_A1", ref="Q302"), dict(module="isoA1", lane="pk"),
          [("top", w_, None, "pack node of A1 from stage 1's far FET up through the cell's entry lane onto its pack-node strip, %.2f mm" % w_) for w_ in (3.0, 2.9)])
    first("BATA2", "BATA2_P", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"),
          [("top", w_, None, "battery A2 + from its header up and across onto its fuse, %.2f mm" % w_) for w_ in (T["W_BATA2"], 3.5, 3.0)])
    first("BANK_A2", "PK_A2", 7.0, dict(module="in2", net="PK_A2", ref="Q322"), dict(module="isoA2", lane="pk"),
          [("top", w_, None, "pack node of A2 from stage 2's far FET up through the cell's entry lane onto its pack-node strip, %.2f mm" % w_) for w_ in (3.0, 2.9)])
    for k_, q_ in (("isoA1", "Q305"), ("isoA2", "Q325")):
        first("BANKL_" + k_[-2:], "BAT_BANK", 7.0, dict(module=k_, net="BAT_BANK", ref=q_), bank,
              [("top", w_, None, "Dd drains of the %s cell onto the bank lane directly above them, %.2f mm" % (k_[-2:], w_)) for w_ in (6.0, 4.0, 3.0)])
    first("BAT_BANK_P1", "BAT_BANK", 12.0, dict(module="isoP1", net="BAT_BANK", ref="Q403"), bank,
          [("top", w_, None, "bank feed of the P1 cell: from its Dd drains left onto the bank lane's right end, %.2f mm" % w_) for w_ in (6.25, 6.1)])
    first("BAT_BANK_P2", "BAT_BANK", 12.0, dict(module="isoP2", net="BAT_BANK", ref="Q433"), bank,
          [("top", w_, None, "bank feed of the P2 cell: from its Dd drains right onto the bank lane's left end, %.2f mm" % w_) for w_ in (T["W_P"], 6.25, 6.1)])
    for k_, pk_, pm_, r_ in (("PK_P1", "P1_PK", "port1", "R401"), ("PK_P2", "P2_PK", "port2", "R431")):
        first(k_, pk_, 12.0, dict(module="isoP" + k_[-1], lane="pk"), dict(module=pm_, net=pk_, ref=r_),
              [(ly, w_, None, "pack node of dock %s from its cell's strip down onto the port shunt, %s, %.2f mm (6.1 needed for 12 A)" % (k_[-1], ly, w_)) for w_ in (6.25, 6.1) for ly in ("top", "bottom")])
    R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", net="P1_PORT", ref="D401"), dict(module="conn_dockR", net="P1_PORT"), why="port 1 output from its TVS end onto the dock R pin beside it")
    first("PORT2", "P2_PORT", 12.0, dict(module="port2", net="P2_PORT", ref="D431"), dict(module="conn_dockL", net="P2_PORT"),
          [("top", w_, None, "port 2 output from its TVS end across the column onto the dock L pin, %.2f mm" % w_) for w_ in (T["W_P"], 6.25)])
    vl = next(z for z in P["bar"].lanes if z["name"] == "vload")["r"]
    first("VLOAD_SL", "VLOAD", fp.SL_DIRECT_A, vload, dict(module="switch", net="VLOAD", ref="Q1201"),
          [("bottom", w_, None, "load bus (6 A, starlink_direct.md) on the BOTTOM from under the bar's load lane across to under the switch's input pads at its right end, %.2f mm, a via field at each end" % w_) for w_ in (T["W_SL"], 6.0, 5.0, 4.0)],
          start_ok=lambda x, y, tx, ty: x <= vl[2] - 2.0)
    for k_, pt_ in (("F_VSL_0", (vl[2] - 1.6, vl[1] + 7.5)), ("F_VSL_1", (P["switch"].box[0] + 1.9, P["switch"].box[1] + 8.2))):
        f_ = fg._field(g, k_, "VLOAD", fp.SL_DIRECT_A, pt_, "VLOAD_SL changes layer here (bottom to the top copper of the load lane / of the switch's input pads)", maxd=3.0)
    colx = (P["in2"].box[2], P["port2"].box[0])      # the column between stage 2 and port 2: Pi load bus (inner 2) on its right, a row of ground via fields, the Starlink feed (bottom) on its left
    slc = T["SLC"]
    hsl = None
    yh = P["port2"].box[3] + 0.35 + T["W_SLV"] / 2      # the feed's cross run just above port 2's top end, under the bank feed of port 2's foot
    for k_, pt_ in (("G_SL_1", (slc + T["W_SLV"] / 2 + 3.2, yh - T["W_SLV"] / 2 - 1.5)), ("G_P2_D", (slc + T["W_SLV"] / 2 + 3.2, yh - T["W_SLV"] / 2 - 5.0)), ("G_SL_2", (slc + T["W_SLV"] / 2 + 3.2, P["conn_starlink"].box[3] + 1.6))):
        f_ = fg._field(g, k_, "GND", fp.SL_DIRECT_A, pt_, "ground via field in the column between stage 2 and port 2: " + ("port end of the inner-1 return of the bank feed of port 2" if k_ == "G_P2_D" else "the Starlink feed's return"), maxd=4.0)
        if f_:
            g.L["junctions"][k_] = [round((f_["xb0"] + f_["xb1"]) / 2, 2), round((f_["yb0"] + f_["yb1"]) / 2, 2)]
    first("SL_VIN", "SL_VIN", fp.SL_DIRECT_A, dict(module="switch", net="SL_VIN", ref="Q1202"), dict(module="conn_starlink", net="SL_VIN", ref="JP1221"),
          [("bottom", w_, None, "Starlink feed (6 A) on the BOTTOM from under the switch's output FET down, across above port 2's top end and down the column between stage 2 and port 2 to under the isolation link, %.2f mm: the bank feed of port 2 crosses it on top" % w_) for w_ in (T["W_SLV"], 7.5, 7.0, 6.0, 5.0)],
          via=[(P["port2"].box[0] + 3.0, yh), (slc, yh - 6.0), (slc, P["conn_starlink"].box[3] + 1.5)], start_ok=lambda x, y, tx, ty: y >= ty - 1.0)
    sq = g.pads("switch", "SL_VIN", "Q1202")
    if sq and "SL_VIN" in ids():
        fg._field(g, "F_SLV_0", "SL_VIN", fp.SL_DIRECT_A, (sum(d["x"] for d in sq) / len(sq), max(d["r"][3] for d in sq) + 2.0), "SL_VIN changes layer here (the switch's output pins to the bottom)", maxd=3.0)
    # Pi load bus: inner 2 (it crosses the port-2 feed and the port-2 output on top and the Starlink feed on the bottom), then a short top stub
    pb = P["pi"].box
    fpi = fg._field(g, "F_PI_1", "VLOAD", 2.7, (pb[0] + 2.0, pb[3] + 1.6), "the Pi load bus comes up from inner 2 beside the regulator's input", maxd=5.0)
    fp0 = fg._field(g, "F_PI_0", "VLOAD", 2.7, ((vl[0] + vl[2]) / 2, vl[3] - 3.0), "the Pi load bus goes down to inner 2 in the bar's load lane", maxd=5.0)
    if fp0:
        g.L["junctions"]["F_PI_0"] = [round((fp0["xb0"] + fp0["xb1"]) / 2, 2), round((fp0["yb0"] + fp0["yb1"]) / 2, 2)]
    fpm = fg._field(g, "F_PI_M", "VLOAD", 2.7, (colx[1] - 1.7, P["in2"].box[1] + 3.5), "the Pi load bus goes from inner 2 to the bottom in the column, above the signal-lane channel behind the headers", maxd=4.0)
    if fpi and fp0 and fpm:
        g.L["junctions"]["F_PI_1"] = [round((fpi["xb0"] + fpi["xb1"]) / 2, 2), round((fpi["yb0"] + fpi["yb1"]) / 2, 2)]
        g.L["junctions"]["F_PI_M"] = [round((fpm["xb0"] + fpm["xb1"]) / 2, 2), round((fpm["yb0"] + fpm["yb1"]) / 2, 2)]
        w_ = T["W_PI"]
        R("VLOAD_PI", "VLOAD", "inner2", 2.7, vload, dict(junction="F_PI_M"), width=w_, start_ok=touch_ok(c5.rr(fp0))(w_ / 2), end_ok=touch_ok(c5.rr(fpm))(w_ / 2),
          via=[((vl[0] + vl[2]) / 2, P["in2"].box[3] + 4.2), (colx[1] - 2.0, P["in2"].box[3] + 4.2)],
          why="load bus to the Pi regulator in inner 2, %.2f mm (4.65 needed): down under the bar, across over stage 2's top edge and down the column between stage 2 and port 2 to a via field level with stage 2's foot" % w_)
        first("PI_DOWN", "VLOAD", 2.7, dict(junction="F_PI_M"), dict(junction="F_PI_1"),
              [("bottom", w2, None, "Pi load bus on the BOTTOM from the column down past the dock L header to the regulator, %.2f mm (0.8 needed): inner 2 stays free for the signal lanes behind the headers" % w2) for w2 in (3.0, 2.5, 2.0, 1.5)],
              start_ok=touch_ok(c5.rr(fpm))(1.0), end_ok=touch_ok(c5.rr(fpi))(1.0))
        R("PI_IN_STUB", "VLOAD", "top", 2.7, dict(junction="F_PI_1"), dict(module="pi", net="VLOAD"), width=2.0, start_ok=touch_ok(c5.rr(fpi))(1.0),
          why="Pi load bus on top from its via field onto the regulator's input capacitors (inner 2 may not run under the regulator's copper)")
    else:
        g.L["unrouted"].append(dict(id="VLOAD_PI", why="no place for the via field of the Pi load bus beside the regulator"))
    p5 = [d for d in g.pads("conn_pi", "+5V_PI")]
    p5y = sum(d["y"] for d in p5) / len(p5)
    first("5V_PI", "+5V_PI", 5.0, dict(module="pi", lane="p5"), dict(module="conn_pi", net="+5V_PI"),
          [("top", w_, None, "+5V_PI from the regulator's exit lane down behind the header onto BOTH +5 V pins, %.1f mm wide (pi_rail.md line 45: 2 mohm each way)" % w_) for w_ in (6.0, 5.0, 4.0)])
    c5t = ids().get("5V_PI")
    if c5t and c6.cres(c5t) + 0.4 > c5.PI_RAIL_MOHM:
        cb = first("5V_PI_B", "+5V_PI", 2.5, dict(module="pi", lane="p5"), dict(module="conn_pi", net="+5V_PI"),
                   [("bottom", w_, None, "second copy of +5V_PI on the bottom (5V_PI + 5V_PI_B in parallel: pi_rail.md line 45, 2 mohm each way), %.1f mm" % w_) for w_ in (6.0, 5.0, 4.0)], extra=dict(doubled_with="5V_PI"))
        if cb:
            c5t["doubled_with"] = "5V_PI_B"
            c5t["amps"] = 2.5
    fg.fields(g)
    for ly, rl in (("top", "inner1"), ("bottom", "inner2")):
        n0 = len(g.L["unrouted"])
        cu = R("USB", "MCU_USB_CONN_DP", ly, 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, quiet=True,
               extra=dict(ref_layer=rl, pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]),
               why="USB pair on %s next to the %s ground from the socket's ESD array to the MCU's series resistors" % (ly, rl))
        if cu:
            break
        if ly == "top":
            del g.L["unrouted"][n0:]
    if STAGE < 2:
        return
    # ---- 2. ground returns
    WR = T["W_RET"]
    pbx = lambda m: P[m].box
    b2 = P["conn_battery2"].box
    ret("BATA2", a=gnd("conn_battery2"), width=[3.0], layers=("bottom",), pb=(b2[2] + 2.1, P["in2"].box[1] - 0.25), why="battery A2 return into its minus pin, from a ground field beside the lead just below stage 2's fuse") or ret("BATA2", a=gnd("conn_battery2"), layers=("bottom",), why="battery A2 return into its minus pin")
    ret("BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    fp1 = fg._field(g, "G_PORT1_0", "GND", 12.0, (P["port1"].box[0] + 3.0, P["port1"].box[1] - 4.0), "ground end of the return of PORT1, below port 1 beside the dock R header's minus pin", maxd=6.0)
    if fp1:
        g.L["junctions"]["G_PORT1_0"] = [round((fp1["xb0"] + fp1["xb1"]) / 2, 2), round((fp1["yb0"] + fp1["yb1"]) / 2, 2)]
    ret("PORT1", a=dict(junction="G_PORT1_0") if fp1 else None, b=gnd("conn_dockR"))
    fp2 = fg._field(g, "G_PORT2_0", "GND", 12.0, (P["port2"].box[0] + 5.0, P["port2"].box[1] - 1.8), "ground end of the return of PORT2, below port 2", maxd=6.0)
    if fp2:
        g.L["junctions"]["G_PORT2_0"] = [round((fp2["xb0"] + fp2["xb1"]) / 2, 2), round((fp2["yb0"] + fp2["yb1"]) / 2, 2)]
    ret("PORT2", a=dict(junction="G_PORT2_0") if fp2 else None, b=gnd("conn_dockL"), layers=("top", "bottom", "inner1"), why="ground return of PORT2 on top below it into the dock L header's minus pin (the Pi load bus runs down the bottom here)")
    for b_ in ("BANK_A1", "BANK_A2", "BANKL_A1", "BANKL_A2", "BAT_BANK_P1", "BAT_BANK_P2", "PK_P1", "PK_P2", "CHG_BUS_R", "CHG_BUS_P1", "CHG_BUS_A1", "CHG_BUS_A2", "CHG_BUS_P2", "VBAT_SYS"):
        ret(b_) or ret(b_, layers=("inner1",))
    p1b = P["port1"].box
    # Starlink feed return in two parts in series: inner 1 from a ground field at the switch's output to the head of the column, then TOP copper down the column over the feed
    if "SL_VIN" in ids() and "G_SL_1" in g.L["junctions"] and "G_SL_2" in g.L["junctions"]:
        cs = ids()["SL_VIN"]
        f0 = fg._field(g, "G_SL_0", "GND", fp.SL_DIRECT_A, (c5.rr(cs["rects"][0])[2] + 2.0, c5.centre_line(cs)[0][1]), "ground end of the return of SL_VIN at the switch's output", maxd=8.0)
        if f0:
            g.L["junctions"]["G_SL_0"] = [round((f0["xb0"] + f0["xb1"]) / 2, 2), round((f0["yb0"] + f0["yb1"]) / 2, 2)]
            first("GND_SL_VIN", "GND", fp.SL_DIRECT_A, dict(junction="G_SL_0"), dict(junction="G_SL_1"),
                  [("bottom", w_, None, "ground return of the Starlink feed, first part: bottom copper beside the feed from the ground field at the switch's output to the field at the head of the column, %.1f mm wide" % w_) for w_ in (6.5, 6.0, 5.0, 4.0)], returns_for=["SL_VIN"])
        first("GND_SL_VIN_T", "GND", fp.SL_DIRECT_A, dict(junction="G_SL_1"), dict(junction="G_SL_2"),
              [("top", w_, None, "ground return of the Starlink feed, second part: TOP copper down the column over the feed between two ground via fields, %.1f mm wide (15 mohm round trip, starlink_direct.md line 217)" % w_) for w_ in (12.0, 11.0, 10.0, 9.5, 9.0, 8.0, 6.0)], returns_for=["SL_VIN"])
    else:
        ret("SL_VIN")
    bt = P["bar"].box[3]
    ret("VLOAD_SL", width=[3.0], layers=("bottom",), pa=(P["bar"].box[2] - 6.0, bt + 1.6), pb=(P["switch"].box[0] + 3.5, P["switch"].box[3] + 1.0), why="ground return of the Starlink load bus on the bottom along the top edge of the bar and the switch, between ground via fields") or ret("VLOAD_SL")
    ret("PV_POS", width=[12.0, 9.0, 7.0, 6.5, 6.0, 5.0], layers=("bottom",)) or ret("PV_POS")
    if "PV_CONN_P_B" in ids():
        ret(["PV_CONN_P", "PV_CONN_P_B"], amps=7.3, width=20.0, layers=("inner1",), pa=(-12.5, -29.0), pb=(6.0, -27.5)) or ret(["PV_CONN_P", "PV_CONN_P_B"], amps=7.3, layers=("inner1",), pa=(-12.5, -29.0), pb=(6.0, -27.5))
    else:
        ret("PV_CONN_P", width=8.0) or ret("PV_CONN_P", width=4.25)
    ret("PV_NEG", pa=(-5.0, -6.0), pb=(1.5, -6.0)) or ret("PV_NEG", pa=(22.0, -21.5), pb=(22.0, -27.0))
    if "5V_PI_B" in ids():
        lz = next(z for z in P["pi"].lanes if z["name"] == "p5")["r"]
        gp = min(g.pads("conn_pi", "GND"), key=lambda d: abs(d["y"] - p5y) - 0.01 * d["x"])
        f5 = fg._field(g, "G_5V_PI_0", "GND", 5.0, (P["conn_pi"].box[2] + 11.0, lz[1] - 2.0), "ground end of the return of 5V_PI below the regulator's exit, left of the 5 V strip", maxd=6.0)
        f6 = fg._field(g, "G_5V_PI_1", "GND", 5.0, (P["conn_pi"].box[2] + 6.0, gp["y"]), "ground end of the return of 5V_PI behind the header, level with its ground pin %s (a through-hole pin in the inner-1 plane)" % gp["n"], maxd=6.0)
        if f5 and f6:
            for k_, f_ in (("G_5V_PI_0", f5), ("G_5V_PI_1", f6)):
                g.L["junctions"][k_] = [round((f_["xb0"] + f_["xb1"]) / 2, 2), round((f_["yb0"] + f_["yb1"]) / 2, 2)]
            for w_ in (28.0, 25.0, 22.0, 20.0, 18.0, 16.0, 14.0, 12.0, 11.0):
                n0 = len(g.L["unrouted"])
                if R("GND_5V_PI", "GND", "inner1", 5.0, dict(junction="G_5V_PI_0"), dict(junction="G_5V_PI_1"), width=w_, returns_for=["5V_PI", "5V_PI_B"],
                     why="ground return of 5V_PI + 5V_PI_B in the inner-1 plane under them, %.0f mm wide, between a ground via field at the regulator's exit and one behind the header (pi_rail.md line 45: 2 mohm each way)" % w_):
                    break
                if w_ != 11.0:
                    del g.L["unrouted"][n0:]
    else:
        ret("5V_PI", b=gnd("conn_pi"), why="ground return of 5V_PI into the header's ground pins (under 2 mohm, pi_rail.md line 45)")
    ret("PI_DOWN", width=[9.0], layers=("inner1",), why="ground return of the Pi load bus's bottom part in the inner-1 plane over it")
    ret("VLOAD_PI", layers=("inner1",), pb=(colx[1] - 4.9, P["in2"].box[1] + 6.3), via=[(P["bar"].box[0] + 12.5, P["in2"].box[3] + 9.5), (P["in2"].box[2] - 4.0, P["in2"].box[3] + 2.7), (colx[1] - 2.9, P["in2"].box[3] - 8.0)],
        why="ground return of the Pi load bus's inner-2 part in the inner-1 plane along it, between ground via fields") or ret("VLOAD_PI", width=[14.0, 9.0], layers=("inner1",)) or ret("VLOAD_PI", width=2.5, layers=("bottom",))
    ret("PI_IN_STUB", layers=("bottom", "inner1"), why="ground return of the Pi load bus's top stub at the regulator's input")
    fg.fields(g)
    if STAGE < 3:
        return
    # ---- 3. lanes
    lane = 0.5
    fg.LANE_CAND = 12
    fg.lanes(g, only={("charger", "mcu")})
    south = lambda x, y, tx, ty: y <= ty - 0.2
    for cid, m, nets in (("P1_SENSE", "port1", ["PORT1_ISENSE", "PORT1_VSENSE"]), ("P2_SENSE", "port2", ["PORT2_ISENSE", "PORT2_VSENSE"]), ("L_switch_mcu", "switch", ["SL_IMON"]), ("L_slout_mcu", "conn_starlink", ["SL_VOUT_SENSE"])):
        w_ = max(0.5, math.ceil((len(nets) * (c5.TRACK + c5.SPACE) + c5.SPACE) * 4 - 1e-9) / 4.0)
        pick(cid, nets[0], ("inner2", "bottom"), 0.02, dict(module=m, net=nets[0]), dict(module="mcu", net=nets[0], ref="U801"), width=w_, quiet=True, extra=dict(carries=nets),
             why="sense lane for %s between %s and the MCU's ADC pins" % (", ".join(nets), m))
    R("L_bar_charger", "I2C_A_SCL", "inner2", 0.02, dict(module="bar", net="I2C_A_SCL"), dict(module="charger", net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]),
      why="I2C_A from the bank monitor to the charger")
    pick("AON_PV", "PV_POS", ("inner2", "bottom"), 0.15, dict(module="charger", net="PV_POS"), dict(module="aon", net="PV_POS"), width=lane, why="solar leg of the always-on supply from the charger's PV capacitors")
    pick("AON_BAT", "VBAT_SYS", ("inner2", "bottom"), 0.15, dict(module="bar", net="VBAT_SYS"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply from the shunt's system pad (V4: the charger is no longer on VBAT_SYS)")
    pick("5V_AM", "+5V_PI", ("inner2", "bottom"), 0.5, dict(module="pi", net="+5V_PI"), dict(module="audiomoth", net="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm")
    pick("3V3_AON", "+3V3_AON", ("inner2", "bottom"), 0.15, dict(module="aon", net="+3V3_AON"), dict(module="mcu", net="+3V3_AON"), width=lane, why="+3V3_AON trunk from the always-on supply to the MCU, 0.5 mm, 0.15 A (trace_widths.md line 18)")
    pick("TS", "CHG_TS_LEAD", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS_LEAD"), dict(module="charger", net="CHG_TS_LEAD"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS_LEAD"]), why="pack A1 NTC lead line from its header to the series position R141 at the charger")
    pick("L_ts2_ntc2", "CHG_TS2_IN", ("inner2", "bottom"), 0.02, dict(module="ts2", net="CHG_TS2_IN"), dict(module="ntc2", net="CHG_TS2_IN"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS2_IN"]), why="pack A2 NTC line from its header to the comparator strip")
    pick("L_ts2_charger", "CHG_TS", ("inner2", "bottom"), 0.02, dict(module="ts2", net="CHG_TS"), dict(module="charger", net="CHG_TS"), width=1.0, quiet=True, extra=dict(carries=["CHG_TS", "CHG_REGN"]),
         why="NTC line and the comparator's supply REGN between the comparator strip and the charger, one lane 1.0 mm wide")
    small_rails()
    for cid, m, hub_ in (("L_shared_mcu", "shared", "mcu"), ("L_sht_shared", "sht", "shared")):
        pick(cid, "I2C_A_SCL", ("inner2", "bottom"), 0.02, dict(module=m, net="I2C_A_SCL"), dict(module=hub_, net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]), why="I2C_A between %s and %s" % (m, hub_))
    fg.LANE_NAMES.update({("ntc1", "charger"): "TS"})
    fg.lanes(g, order=(("ts2", "ntc2"), ("pisig", "conn_pi"), ("bar", "mcu"), ("shared", "mcu"), ("port2", "shared"), ("port2", "mcu"), ("port1", "shared"), ("port1", "mcu"), ("switch", "mcu"), ("pisig", "mcu"), ("charger", "mcu"), ("sht", "mcu")))
    small_rails(only3v3=True)
    fg.fields(g)
    X = g.ctx()
    g.L.pop("routes", None)
    c5.check_channels(X)
    g.L["routes"] = X.routes_out
    g.L["routes_note"] = "net -> track edges [layer, cx, cy, dx, dy] and vias ['via', cx, cy, layer a, layer b] on the 2 mm channel grid of scripts/pack_checks5.py (origin = lower / right corner of the outline's bounding box); validated at check time"


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r19") if (place_only or "--tmp" in a) else None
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
