#!/usr/bin/env python3
"""Round 17 (1 Dec 2026): arrangement V6 on state/placement/outline_V6.json (CAD_SYNC exchange 69: Pi moved 5 mm, PV option (b), leg plug room 28.4).
  .venv/bin/python scripts/floorplan_gen_v6.py 94 [--place] [--tmp] [--stage 1|2|3]
ONE hand-made arrangement, NOT an optimum. Positions typed in Xb / Yb. No module is mirrored. What differs from round 16b (floorplan_gen_v5.py):
  PV        header slid 3 mm (Xb -12.21..2.6); PV block turned 180 LEFT of the header (inputs face the header, PV + round the back of the pin row);
            protected PV up the band's right end into the charger's PV end, one wide strip
  hub       stages 1.1 mm higher (the battery A2 lead is 4.0 mm wide over the Starlink group); bank bar 11 mm further right (clear of the plain-boss
            notch, a channel left of it for the load bus); stage 2's bank node reaches the lane by a strip over its own top
  charger   output DOUBLED: 4.0 mm on top (the widest that ends on the shunt's pad) + a copy on the bottom, joined by via fields at both ends
  Starlink  switch lying above stage 2 left of the bar; its output goes down a column between stage 2 and port 2 ON THE BOTTOM (the bank feed of
            port 2 crosses that column on top: on one layer the two cannot both be drawn)
  Pi        load bus to the regulator in inner 2 (it has to cross the port-2 feed and the port-2 output); 5 V return in inner 1 behind the header
  quiet     MCU, references and coin cell under the charger; service USB-C and always-on supply in the right leg
Buses: own list below (copied from floorplan_gen_g2.buses and changed where the outline asks)."""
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
    "SY": 36.9, "X1": 99.55, "BX": 104.0, "P1": 80.85, "P2": 154.0, "SWX": 136.5, "SWY": 72.6,
    "W_PV_POS": 7.75, "W_VBAT": 4.0, "W_VBAT_B": 5.0, "W_BATA2": 3.5, "W_BANK_A2": 3.0, "W_P": 6.75, "W_SL": 4.0, "W_SLV": 8.5, "W_PI": 4.75, "W_RET": 10.0,
}
for k_ in list(T):
    if "--" + k_ in sys.argv:
        T[k_] = float(sys.argv[sys.argv.index("--" + k_) + 1])
STAGE = int(sys.argv[sys.argv.index("--stage") + 1]) if "--stage" in sys.argv else 3


class V6(g2.G2):
    pass


def arrange(H, name=None):
    dropped = ["ui_env", "b13_spares", "conn_spare", "b12_boost_a", "conn_starlink", "conn_starlink_mf2"]
    fp.scope_alias(dropped)
    g = V6(name or "V6_D%d" % H, H, "outline V6 (envelope v4 + exchanges 64, 66, 69), band 174 x %.0f mm, one-sided, no boost, two battery inputs; Pi harness header on the left leg; strict checker" % H,
           dropped=dropped, outline_file=OUTLINE, W=174.0)
    g.boost, g.one = False, False
    g.L.update(one_sided=True, variant="V6", one_pack=False)
    P = g.place
    st, br, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a"))
    es = lambda id, module, xb, instance=None, why="": P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    SY, X1 = T["SY"], T["X1"]
    BY = SY + st["h"] + 0.3
    # lower stretch, right to left
    es("conn_dockR", "conn_dock", T["P1"] - 6.4, "R", "dock R header right of port 1")
    P("port1", "b04_port", T["P1"], 19.5, 270, instance="1", why="port 1 upright beside the dock R header; the charger's output goes up the gap between the charger and this port")
    es("conn_battery", "conn_battery", X1 - 0.2, "1", "battery A1 header, stage 1 directly behind it")
    es("conn_battery2", "conn_battery", X1 - 0.2 + 12.76, "2", "battery A2 header (PROVISIONAL J321), 2.5 mm from battery A1's")
    es("conn_starlink", "conn_starlink_dir", X1 - 0.2 + 25.52, None, "Starlink header group (PROVISIONAL), 2.5 mm from battery A2's; its link is reached from the left, above the dock L header")
    es("conn_dockL", "conn_dock", 140.55, "L", "dock L header at the left end of the stretch")
    P("port2", "b04_port", T["P2"], 19.5, 270, instance="2", why="port 2 upright left of the dock L header; the column between stage 2 and this port carries the Starlink feed (bottom) and the Pi load bus (inner 2)")
    P("in1", "b03_in", X1, SY, 180, instance="1", why="battery A1 input stage behind its header")
    P("in2", "b03_in", X1 + st["w"] + 0.3, SY, 180, instance="2", why="battery A2 input stage (PROVISIONAL)")
    P("bar", "b03_bar", T["BX"], BY, 180, why="bank bar above the stages, clear of the plain-boss notch; stage 1's bank node under its lane, stage 2's reaches the lane's left end over its own top")
    P("switch", "b12_switch", T["SWX"], min(T["SWY"], H - 8.0 - fp.EDGE - MODS["b12_switch"]["bounding_box"]["h"]), 180, why="Starlink switch lying above stage 2 and the port-2 feed, left of the bar: load bus in at its right end")
    # left leg: Pi
    P("conn_pi", "conn_pi", 151.5, -51.5, 90, why="Pi harness header on the left leg's inner edge, plug toward -Xb (exchange 66: Yb -52..-24 preferred)")
    P("pi", "b10_pi_a", 148.0, -25.0, why="Pi regulator across the leg's top above the header: 5 V out of its lower left corner down behind the header onto its +5 V pins")
    P("pisig", "b11_pi_sig", 179.3, -52.0, 270, why="Pi harness signal cluster behind the header in the leg")
    # right: charger, PV, quiet blocks
    CY = H - 8.0 - fp.EDGE - ch["h"]
    P("charger", "b01_charger_a", 0.8, CY, 180, why="charger along the top right under the hinge notch: PV in at its right end, output at its lower left corner")
    P("conn_pv", "conn_pv", -12.21, 0.5 - 25.25, 180, why="PV header on the right leg's top edge, slid 3 mm toward +Xb (exchange 69, option b), plug pointing up into the cut corner")
    P("pv", "b02_pv", 2.95, -22.84, 180, why="PV block LEFT of the PV header, turned 180: both inputs face the header, protected PV out of its left side")
    P("aon", "b07_aon", -15.2, -46.8, why="always-on supply in the right leg under the PV header")
    P("usb", "ui_usb", 13.0, -53.0, why="service USB-C (vertical, lid off) in the right leg")
    P("coin", "ui_coin", 18.6, 0.75, 180, why="coin cell clip on the lower edge under the charger, slide path above it up to the charger")
    P("mcu", "b08_mcu", 44.0, 0.8, why="MCU under the charger, right of the dock R header")
    P("shared", "b04_shared", 42.3, 26.3, why="port references above the MCU")
    P("ts2", "b01_ts2", 81.2, 8.4, why="PROVISIONAL pack A2 comparator strip under port 1, directly above the two NTC headers")
    P("ntc1", "b03_ntc", 82.5, 1.0, instance="1", why="pack A1 NTC header on the lower edge under port 1")
    P("ntc2", "b03_ntc", 90.5, 1.0, instance="2", why="pack A2 NTC header (PROVISIONAL J102) beside it")
    P("audiomoth", "ui_audiomoth", 152.75, 3.0, why="AudioMoth port at the left end under port 2, reaching onto the left strip (exchange 66)")
    P("button", "ui_button", 166.0, 54.0, why="button header at the left end, half on the left strip")
    P("sht", "b15_sht40", 181.2, 57.0, 90, why="humidity sensor on the left strip's edge 11 mm above the vent, 25 mm from the power parts of port 2 and the switch")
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

    def small_rails(only3v3=False):
        X = g.ctx()
        ispow = c6.power_pred(X)
        for n in sorted(X.netmods):
            ms = sorted(X.netmods[n])
            if len(ms) < 2 or not (c6.is_rail(n) or ispow(n)) or (n == "+3V3_AON") != only3v3:
                continue
            have = {c[e].get("module") for c in g.L["corridors"] if c5.cnet(c) == n or n in c.get("carries", []) for e in ("from", "to")} - {None}
            todo = [m for m in ms if m not in have]
            if not todo:
                continue
            hub = "mcu" if (n == "+3V3_AON") else (sorted(have)[0] if have else ms[0])
            g_have = [hub] + [m for m in have if m != hub]
            g2.rail(g, n, todo + g_have[:1], g_have[0], width=0.3, amps=0.01, have=g_have, prefix="R_" + n.strip("+")[:8])

    def ret(bus, a=None, b=None, amps=None, width=None, layers=("bottom", "inner1"), why="", pa=None, pb=None, also=()):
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
            for w_ in ([width] if width else []) + [None]:
                n0 = len(g.L["unrouted"])
                c = R("GND_" + names[0], "GND", layer, amps, ends[0], ends[1], width=w_, returns_for=names,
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
    R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG", ref="Q201"), why="PV - from the header's pin onto the reverse-polarity FET's pads")
    first("PV_POS", "PV_POS", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", net="PV_POS"),
          [("top", w_, None, "protected PV + out of the PV block's left side, over its top and up the band's right end into the charger's input capacitors, %.2f mm (3.1 needed: wider for its length)" % w_) for w_ in (T["W_PV_POS"], 7.0, 6.0)])
    # charger output: top 4.0 mm (the widest strip that ends on the shunt's system pad between its neighbours) + a copy on the bottom
    cv = R("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", net="VBAT_SYS", ref="JP101"), dict(module="bar", net="VBAT_SYS", ref="R501"), width=T["W_VBAT"],
           why="charger output from the exit link up the gap between the charger and port 1 and across onto the shunt's system pad, 4.0 mm on top")
    if cv and T["W_VBAT_B"] > 0:
        fa, ja = field_on(g, "F_VBAT_0", "VBAT_SYS", 4.0, cv["rects"][0], "joins the two copies of VBAT_SYS at the charger's exit link", prefer=c5.centre_line(cv)[0])
        fb, jb = field_on(g, "F_VBAT_1", "VBAT_SYS", 4.0, cv["rects"][-1], "joins the two copies of VBAT_SYS at the shunt", prefer=c5.centre_line(cv)[-1])
        if fa and fb:
            h_ = math.ceil(T["W_VBAT_B"] * 4 - 1e-9) / 8.0
            cb = first("VBAT_SYS_B", "VBAT_SYS", 4.0, dict(module="charger", net="VBAT_SYS", ref="JP101"), dict(junction=jb),
                       [("bottom", w_, None, "second copy of VBAT_SYS on the bottom (in parallel with the top strip, joined by a via field at each end), %.2f mm" % w_) for w_ in (T["W_VBAT_B"], 4.5, 4.0)],
                       start_ok=touch_ok(c5.rr(fa))(h_), end_ok=touch_ok(c5.rr(fb))(h_), extra=dict(doubled_with="VBAT_SYS"))
            if cb:
                cv["doubled_with"] = "VBAT_SYS_B"
                cv["amps"] = 4.0
    R("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="in1", net="BATA_P", ref="F301"), why="battery A1 + from the header's back-row pin up onto its fuse")
    R("BANK_A1", "BAT_BANK", "top", 7.0, dict(module="in1", net="BAT_BANK", ref="Q302"), bank, why="bank node of stage 1 up onto the bank lane")
    first("BATA2", "BATA2_P", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"),
          [("top", w_, None, "battery A2 + (PROVISIONAL) from its header up and across above the Starlink group onto its fuse, %.2f mm" % w_) for w_ in (T["W_BATA2"], 3.5, 3.0)])
    first("BANK_A2", "BAT_BANK", 7.0, dict(module="in2", net="BAT_BANK", ref="Q322"), bank,
          [("top", w_, None, "bank node of stage 2 (PROVISIONAL) up over the stage's top and across onto the bank lane's left end, %.2f mm" % w_) for w_ in (T["W_BANK_A2"], 3.0)])
    first("BAT_BANK_P1", "BAT_BANK", 12.0, bank, dict(module="port1", net="BAT_BANK", ref="R401"),
          [("top", w_, None, "bank feed of port 1 on top from the bank lane's right end across to port 1's top end, %.2f mm" % w_) for w_ in (6.25,)], start_ok=lambda x, y, tx, ty: x <= bl[0] + 4.0)
    first("BAT_BANK_P2", "BAT_BANK", 12.0, bank, dict(module="port2", net="BAT_BANK", ref="R431"),
          [("top", w_, None, "bank feed of port 2 on top from the bank lane's left end over stage 2 and down onto port 2's top end, %.2f mm" % w_) for w_ in (T["W_P"], 6.5, 6.25)], start_ok=lambda x, y, tx, ty: x >= bl[2] - 4.0)
    R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", net="P1_PORT", ref="D401"), dict(module="conn_dockR", net="P1_PORT"), why="port 1 output from its TVS end onto the dock R pin beside it")
    first("PORT2", "P2_PORT", 12.0, dict(module="port2", net="P2_PORT", ref="D431"), dict(module="conn_dockL", net="P2_PORT"),
          [("top", w_, None, "port 2 output from its TVS end across the column onto the dock L pin, %.2f mm" % w_) for w_ in (T["W_P"], 6.25)])
    first("VLOAD_SL", "VLOAD", fp.SL_DIRECT_A, vload, dict(module="switch", net="VLOAD", ref="Q1201"),
          [("top", w_, None, "load bus (6 A, starlink_direct.md) from the bar's load lane over the bar's top and down the channel left of it into the switch's right end, %.2f mm" % w_) for w_ in (T["W_SL"], 4.0, 3.25, 2.5)])
    # Starlink feed: on the BOTTOM (the bank feed of port 2 crosses its column on top), between two via fields
    X = g.ctx()
    sp = g.pads("switch", "SL_VIN", "Q1202")
    lp_ = [d for d in g.pads("conn_starlink", "SL_VIN", "JP1221")]
    lpt = max(lp_, key=lambda d: d["y"])
    f0 = fg._field(g, "F_SL_0", "SL_VIN", fp.SL_DIRECT_A, (sum(d["x"] for d in sp) / len(sp) + 2.5, sum(d["y"] for d in sp) / len(sp)), "Starlink feed goes to the bottom at the switch's output", maxd=6.0)
    f1 = fg._field(g, "F_SL_1", "SL_VIN", fp.SL_DIRECT_A, (lpt["x"] + 3.5, lpt["y"]), "Starlink feed comes back to the top at the isolation link's switch-side pad", maxd=6.0)
    if f0 and f1:
        for k_, f_ in (("F_SL_0", f0), ("F_SL_1", f1)):
            g.L["junctions"][k_] = [round((f_["xb0"] + f_["xb1"]) / 2, 2), round((f_["yb0"] + f_["yb1"]) / 2, 2)]
        s0 = R("SL_VIN_A", "SL_VIN", "top", fp.SL_DIRECT_A, dict(module="switch", net="SL_VIN", ref="Q1202"), dict(junction="F_SL_0"), width=4.0, end_ok=touch_ok(c5.rr(f0))(2.0),
               why="switch output on top from its output FET to the via field beside it")
        for w_ in (T["W_SLV"], 7.0, 6.0, 5.0, 4.0):
            n0 = len(g.L["unrouted"])
            h_ = w_ / 2
            sv = R("SL_VIN", "SL_VIN", "bottom", fp.SL_DIRECT_A, dict(junction="F_SL_0"), dict(junction="F_SL_1"), width=w_, start_ok=touch_ok(c5.rr(f0))(h_), end_ok=touch_ok(c5.rr(f1))(h_),
                   why="Starlink feed (6 A) on the BOTTOM down the column between stage 2 and port 2 to the isolation link, %.2f mm: the bank feed of port 2 crosses this column on top" % w_)
            if sv:
                break
            if w_ != 4.0:
                del g.L["unrouted"][n0:]
        R("SL_VIN_C", "SL_VIN", "top", fp.SL_DIRECT_A, dict(junction="F_SL_1"), dict(module="conn_starlink", net="SL_VIN", ref="JP1221"), width=3.5, start_ok=touch_ok(c5.rr(f1))(1.75),
          why="Starlink feed on top from the via field onto the isolation link's switch-side pad")
    else:
        g.L["unrouted"].append(dict(id="SL_VIN", why="no place for the via fields of the Starlink feed"))
    # Pi load bus: inner 2 (it crosses the port-2 feed and the port-2 output on top and the Starlink feed on the bottom), then a short top stub
    pb = P["pi"].box
    fpi = fg._field(g, "F_PI_1", "VLOAD", 2.7, (pb[0] + 2.0, pb[3] + 1.6), "the Pi load bus comes up from inner 2 beside the regulator's input", maxd=5.0)
    vl = next(z for z in P["bar"].lanes if z["name"] == "vload")["r"]
    fp0 = fg._field(g, "F_PI_0", "VLOAD", 2.7, ((vl[0] + vl[2]) / 2, vl[3] - 3.0), "the Pi load bus goes down to inner 2 in the bar's load lane", maxd=5.0)
    if fp0:
        g.L["junctions"]["F_PI_0"] = [round((fp0["xb0"] + fp0["xb1"]) / 2, 2), round((fp0["yb0"] + fp0["yb1"]) / 2, 2)]
    if fpi and fp0:
        g.L["junctions"]["F_PI_1"] = [round((fpi["xb0"] + fpi["xb1"]) / 2, 2), round((fpi["yb0"] + fpi["yb1"]) / 2, 2)]
        w_ = T["W_PI"]
        R("VLOAD_PI", "VLOAD", "inner2", 2.7, vload, dict(junction="F_PI_1"), width=w_, start_ok=touch_ok(c5.rr(fp0))(w_ / 2), end_ok=touch_ok(c5.rr(fpi))(w_ / 2),
          why="load bus to the Pi regulator in inner 2, %.2f mm (4.65 needed): over the bar's top, down the channel left of it, down the column between stage 2 and port 2, between the dock L header and the AudioMoth port" % w_)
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
    ret("BATA2", a=gnd("conn_battery2"), layers=("bottom",), why="battery A2 return into its minus pin") or ret("BATA2", a=gnd("conn_battery2"), width=18.0, layers=("inner1",), why="battery A2 return into its minus pin")
    ret("BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    fp1 = fg._field(g, "G_PORT1_0", "GND", 12.0, (P["port1"].box[0] + 3.0, 15.5), "ground end of the return of PORT1, below port 1 beside the dock R header's minus pin", maxd=6.0)
    if fp1:
        g.L["junctions"]["G_PORT1_0"] = [round((fp1["xb0"] + fp1["xb1"]) / 2, 2), round((fp1["yb0"] + fp1["yb1"]) / 2, 2)]
    ret("PORT1", a=dict(junction="G_PORT1_0") if fp1 else None, b=gnd("conn_dockR"))
    fp2 = fg._field(g, "G_PORT2_0", "GND", 12.0, (P["port2"].box[0] + 5.0, P["port2"].box[1] - 1.8), "ground end of the return of PORT2, below port 2", maxd=6.0)
    if fp2:
        g.L["junctions"]["G_PORT2_0"] = [round((fp2["xb0"] + fp2["xb1"]) / 2, 2), round((fp2["yb0"] + fp2["yb1"]) / 2, 2)]
    ret("PORT2", a=dict(junction="G_PORT2_0") if fp2 else None, b=gnd("conn_dockL"))
    ret("BANK_A1")
    ret("BANK_A2", pa=(pbx("in2")[2] - 1.6, pbx("in2")[3] - 3.0), pb=(pbx("in2")[0] + 3.9, pbx("in2")[3] - 2.7))
    ret("BAT_BANK_P2", width=8.0, layers=("bottom",)) or ret("BAT_BANK_P2", layers=("bottom",)) or ret("BAT_BANK_P2", width=37.0, layers=("inner1",))
    ret("VLOAD_SL", width=WR, layers=("bottom",)) or ret("VLOAD_SL", width=6.0, layers=("bottom",)) or ret("VLOAD_SL", why="ground return of the Starlink load bus, %.0f mm wide for the 15 mohm round trip of starlink_direct.md line 217" % WR)
    if "SL_VIN" in ids():
        for w_ in (8.0, 6.25, 4.0):
            if ret("SL_VIN", amps=6.0, width=w_, also=("SL_VIN_A", "SL_VIN_C"), why="ground return of the Starlink feed (its two top stubs included) beside it between ground via fields, %.2f mm wide" % w_):
                break
            g.L["unrouted"] = [u for u in g.L["unrouted"] if u["id"] != "GND_SL_VIN"] if w_ != 4.0 else g.L["unrouted"]
    ret("VLOAD_PI", width=14.0, layers=("inner1",), also=("PI_IN_STUB",)) or ret("VLOAD_PI", width=9.0, layers=("inner1",), also=("PI_IN_STUB",)) or ret("VLOAD_PI", width=2.5, layers=("bottom",), also=("PI_IN_STUB",))
    ret("PV_POS", width=12.0) or ret("PV_POS", width=9.0)
    ret("PV_CONN_P", width=8.0) or ret("PV_CONN_P", width=4.25)
    ret("PV_NEG", pa=(-5.0, -6.0), pb=(1.5, -6.0)) or ret("PV_NEG", pa=(22.0, -21.5), pb=(22.0, -27.0))
    ret(["VBAT_SYS", "VBAT_SYS_B"] if "VBAT_SYS_B" in ids() else "VBAT_SYS", amps=8.0, width=10.0, why="ground return of the charger output (both copies), beside it between ground via fields, 10 mm wide for its length")
    ret("BAT_BANK_P1", width=8.0)
    if "5V_PI_B" in ids():
        lz = next(z for z in P["pi"].lanes if z["name"] == "p5")["r"]
        gp = min(g.pads("conn_pi", "GND"), key=lambda d: abs(d["y"] - p5y) - 0.01 * d["x"])
        f5 = fg._field(g, "G_5V_PI_0", "GND", 5.0, (lz[0] - 3.0, lz[1] + 1.0), "ground end of the return of 5V_PI at the regulator's exit", maxd=8.0)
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
    pick("AON_BAT", "VBAT_SYS", ("inner2", "bottom"), 0.15, dict(module="charger", net="VBAT_SYS"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply from the charger's output corner")
    pick("5V_AM", "+5V_PI", ("inner2", "bottom"), 0.5, dict(module="pi", net="+5V_PI"), dict(module="audiomoth", net="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm")
    pick("3V3_AON", "+3V3_AON", ("inner2", "bottom"), 0.15, dict(module="aon", net="+3V3_AON"), dict(module="mcu", net="+3V3_AON"), width=lane, why="+3V3_AON trunk from the always-on supply to the MCU, 0.5 mm, 0.15 A (trace_widths.md line 18)")
    pick("TS", "CHG_TS", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS"), dict(module="ts2", net="CHG_TS"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS"]), why="pack A1 NTC line from its header to the comparator strip")
    pick("L_ts2_ntc2", "CHG_TS2_IN", ("inner2", "bottom"), 0.02, dict(module="ts2", net="CHG_TS2_IN"), dict(module="ntc2", net="CHG_TS2_IN"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS2_IN"]), why="pack A2 NTC line from its header to the comparator strip")
    pick("L_ts2_charger", "CHG_TS", ("inner2", "bottom"), 0.02, dict(module="ts2", net="CHG_TS"), dict(module="charger", net="CHG_TS"), width=1.0, quiet=True, extra=dict(carries=["CHG_TS", "CHG_REGN"]),
         why="NTC line and the comparator's supply REGN between the comparator strip and the charger, one lane 1.0 mm wide")
    small_rails()
    for cid, m, hub_ in (("L_shared_mcu", "shared", "mcu"), ("L_sht_shared", "sht", "shared")):
        pick(cid, "I2C_A_SCL", ("inner2", "bottom"), 0.02, dict(module=m, net="I2C_A_SCL"), dict(module=hub_, net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]), why="I2C_A between %s and %s" % (m, hub_))
    fg.LANE_NAMES.update({("ntc1", "charger"): "TS", ("ntc1", "ts2"): "TS"})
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
    folder = os.path.join(fg.ROOT, "out", "tmp", "r17") if (place_only or "--tmp" in a) else None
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
