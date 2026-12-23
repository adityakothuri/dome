#!/usr/bin/env python3
"""Round 12 (30 Nov 2026): the G1 arrangement (connectivity-first, scripts/floorplan_gen_g1.py) carried to outline U2, ONE-SIDED, no boost, TWO battery
inputs, Starlink header = 2-circuit Mini-Fit (variant b: on the lower plug stretch, at its left end). Files only, no KiCad.

  .venv/bin/python scripts/floorplan_gen_u2c.py 118 --place      # modules + screws + furniture only, to out/tmp/r12
  .venv/bin/python scripts/floorplan_gen_u2c.py 118 --tmp        # with buses, to out/tmp/r12
  .venv/bin/python scripts/floorplan_gen_u2c.py 118              # state/placement/layout_U2_2pack_b_D118.json
  options: --dockR header   (dock R as a header at the right end of the lower plug stretch instead of soldered pads on the right leg)

What is typed here is the ARRANGEMENT (one hand-made arrangement, NOT an optimum). Positions are typed in Xb / Yb. No module is mirrored.
  band, lower stretch (Xb 27..98.5), right to left: Pi harness header, battery A1, battery A2, Starlink header (TVS behind it)
  hub         stages above the battery headers (10 mm strip between for the leads to jog), bank bar above the stages, shunt end to the right
  right       charger across the top right (PV in at its lower right corner, output at its lower left corner beside the shunt); Pi regulator directly
              behind the Pi header; port 1 upright in the band's right end over the right leg, its PORT+ end down onto the soldered dock R pads
  right leg   PV header on the overhang, PV block below it turned so that protected PV leaves upward into a strip along the band's right end
  left        Starlink switch above the bar's left end; port 2 along the lower edge at the left end, PORT+ end toward the dock L header on the left
              overhang; AudioMoth, button, humidity sensor, coin clip at the left end
  left leg    quiet: MCU, port references, service USB-C
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_gen_g1 as g1  # noqa: E402
import floorplan_gen_u1 as u1  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_U2.json"
LEAD_PAD = u1.LEAD_PAD
HW = 14.0          # width of the two 12 A highways (bank feed of each port), mm: see PACKING.md Round 12


def arrange(H, name=None, t=None):
    t = dict(t or {})
    hdr = t.get("dockR") == "header"
    dropped = ["ui_env", "b13_spares", "conn_spare", "b12_boost_a", "conn_starlink"]
    fp.scope_alias(dropped)
    g = g1.G1(name or "U2_2pack_b_D%d" % H, H, "outline U2, one-sided, no boost, two battery inputs, Starlink 2-circuit Mini-Fit on the lower stretch (b), dock R %s, band depth %.0f mm" % ("header" if hdr else "soldered", H),
              dropped=dropped, outline_file=OUTLINE)
    g.boost = False
    g.hdr = hdr
    g.L["one_sided"] = True
    g.L["variant"] = "U2c"
    g.boss_want = (42.5, 122.5)
    st, br, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a"))
    P = g.place
    T = H - fp.EDGE
    XR = t.get("XR", 82.0)                     # Xb of the right edge of stage 1 and of the bank bar
    SY = t.get("SY", 35.5)                     # stages start here: headers reach 25.25, 10 mm strip for the battery leads to jog
    BY = SY + st["h"] + 0.3
    CY = T - ch["h"] - t.get("strip", 5.0)
    g.geo = dict(XR=XR, SY=SY, BY=BY, CY=CY, T=T)

    def edge_s(id, module, xb, instance=None, why=""):
        return P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    # ---------------- lower plug stretch, left end first
    edge_s("conn_starlink", "conn_starlink_mf2", 91.8, why="Starlink header (PROVISIONAL module: 2-circuit Mini-Fit, starlink_direct.md) at the left end of the lower plug stretch, variant (b)")
    edge_s("conn_battery2", "conn_battery", 80.54, "2", "battery A2 header (PROVISIONAL J321)")
    edge_s("conn_battery", "conn_battery", 69.28, "1", "battery A1 header")
    PX = t.get("PX", 27.75)
    edge_s("conn_pi", "conn_pi", PX, why="Pi harness header on the lower stretch right of the battery headers")
    if hdr:
        edge_s("conn_dockR", "conn_dock", 27.3, "R", "dock R HEADER at the right end of the lower plug stretch (accessible; its lead is 56 mm from the carrier)")
    # ---------------- hub
    P("in1", "b03_in", XR, SY, 180, instance="1", why="battery A1 input stage above the headers")
    P("in2", "b03_in", XR + st["w"] + 0.3, SY, 180, instance="2", why="battery A2 input stage (PROVISIONAL)")
    P("bar", "b03_bar", XR, BY, 180, why="bank bar above the stages, shunt at its right end beside the charger's output corner")
    P("ntc2", "b03_ntc", 99.5, 1.0, instance="2", why="pack A2 NTC header (PROVISIONAL J102) on the lower edge left of the Starlink header")
    P("ntc1", "b03_ntc", 107.2, 1.0, instance="1", why="pack A1 NTC header beside it")
    P("ts2", "b01_ts2", 99.5, 9.0, why="PROVISIONAL pack A2 comparator strip above the two NTC headers")
    # ---------------- right: charger, Pi, port 1
    P("charger", "b01_charger_a", 0.81, CY, 180, why="charger across the top right: PV in at its lower right corner, output at its lower left corner beside the bank bar's shunt")
    P("pi", "b10_pi_a", t.get("pix", 30.0), t.get("piy", 21.2), 0, why="Pi regulator directly behind (above) the Pi harness header, set 2 mm to the left of it so that its through-hole test point TP1001 stands clear of the right rail band")
    P("pisig", "b11_pi_sig", 59.35, 1.0, 90, why="Pi harness signal cluster directly beside the Pi harness header")
    P("port1", "b04_port", 8.3, 0.8, 270, instance="1", why="port 1 upright in the band's right end over the right leg: bank feed in at its top end, PORT+ out at its lower end")
    # ---------------- right leg
    P("conn_pv", "conn_pv", -15.25, -25.25, 180, why="PV header on the right leg's top edge where it overhangs the band, plug pointing up")
    P("pv", "b02_pv", t.get("pvx", -4.15), -43.5, 90, why="PV block below the PV header, turned so that protected PV leaves its upper edge into the strip along the band's right end; inputs on its lower edge")
    if not hdr:
        w = LEAD_PAD["pad"] + 1.0
        pr = (11.3, -9.0, 11.3 + LEAD_PAD["pitch"] + w, -9.0 + w)
        g.reserve("pads_port1", pr, None, "dock R lead soldered here: two plated holes %.1f mm in %.1f mm pads at %.1f mm pitch for %d AWG, side by side, + nearer the wall; hole and pad are MY figures (round 7)" % (LEAD_PAD["hole"], LEAD_PAD["pad"], LEAD_PAD["pitch"], LEAD_PAD["awg"]))
        yc = round((pr[1] + pr[3]) / 2, 2)
        g.L["lead_pads"] = [dict(port="port1", lead="dock R", xb0=pr[0], yb0=pr[1], xb1=pr[2], yb1=pr[3], plus=[round(pr[0] + w / 2, 2), yc], minus=[round(pr[2] - w / 2, 2), yc], **LEAD_PAD)]
    # ---------------- left
    P("switch", "b12_switch", XR + 34.72, BY + 18.7, 180, why="Starlink input switch above the bar's left end: load bus in at its right end")
    P("aon", "b07_aon", XR - 3.5, BY + 26.7, 180, why="always-on 3.3 V above the bank bar, left of the charger's output corner")
    P("port2", "b04_port", 140.6, 0.8, 180, instance="2", why="port 2 along the lower edge at the left end: PORT+ end toward the left leg and the dock L header, bank feed in at its right end")
    P("conn_dockL", "conn_dock", 182.85, -25.25, 180, instance="L", why="dock L header on the left leg's top edge where it overhangs the band, plug pointing up")
    P("audiomoth", "ui_audiomoth", 142.75, 35.4, why="AudioMoth port across the left end above port 2")
    P("button", "ui_button", 161.29, 48.6, why="button header at the left end")
    P("sht", "b15_sht40", 169.6, 63.3, why="humidity sensor on the left short edge above the button header")
    P("coin", "ui_coin", 143.0, T - 17.5, why="coin cell clip in the upper left corner, its 20 mm slide path below it (lid off)")
    # ---------------- left leg: quiet
    P("mcu", "b08_mcu", 150.0, -52.4, 0, why="MCU in the left leg (the foot row below it is left to the two screw posts): no switch node within 10 mm, no power return crosses the leg")
    P("usb", "ui_usb", 148.0, -26.6, 90, why="service USB-C (vertical, lid off) above the MCU in the left leg")
    P("shared", "b04_shared", 142.0, 20.2, why="port references in the band directly above port 2, at the top of the left leg")
    return g


def keep_strips(g):
    q = g.geo
    XR, BY, CY = q["XR"], q["BY"], q["CY"]
    return [(0.3, -28.0, 8.0, CY + 2.0, "PV_POS strip along the band's right end"), (8.3, 49.0, XR, CY - 0.6, "bank feed of port 1 (highway) between the Pi regulator and the charger"), (8.3, 33.5, 22.6, 49.0, "bank feed of port 1 down into port 1's top end"),
            (75.2, BY - 6.0, XR, BY + 19.0, "charger output and the bank feed of port 1 between the charger and the bar"), (62.0, 25.3, 125.0, q["SY"] - 0.2, "battery leads between the headers and the stages; Starlink lead"),
            (XR + 31.0, BY - 0.3, 137.0, BY + 15.5, "bank feed of port 2 (highway) left of the bar"), (125.5, 1.0, 140.5, BY + 15.5, "bank feed of port 2 down to port 2"),
            (XR + 10.0, BY + 18.7, XR + 35.0, BY + 26.0, "load bus above the bar to the switch"), (173.0, -12.0, 190.0, 0.5, "port 2 output onto the dock L pin"),
            (140.0, BY + 15.0, 148.0, BY + 40.0, "switch output"), (5.0, -12.0, 27.0, 0.8, "port 1 output onto the dock R pads")]


def screws(g):
    """As scripts/floorplan_gen_g1.screws (a regular pattern, each moved to the nearest free place; posts added for the 45 mm reach rule), on the U:
    the pattern is the band's plus the enclosure's four leg-foot positions, and the reach scan covers every board point."""
    H, O = g.H, g.O
    tp = g.parts("top")
    hv = fp.intent()["v"]

    def free(x, y):
        if not O.rect_inside((x - 3.25, y - 3.25, x + 3.25, y + 3.25), 0.0):
            return False
        if any(fp.pt_rect(x, y, q["r"]) < 3.25 + 0.1 for _, q in tp):
            return False
        if any(fp.pt_rect(x, y, (r["xb0"], r["yb0"], r["xb1"], r["yb1"])) < 3.25 + 0.05 for r in g.L["reserved"]):
            return False
        if any(fp.SLIDE in k["what"] and fp.pt_rect(x, y, k["r"]) < 3.25 + 0.1 for p in g.P.values() for k in p.keep):
            return False
        if any(hv.get(d["net"], 0) > fp.HV_V and fp.pt_rect(x, y, d["r"]) < c5.SCREW_HEAD_R + c5.HV_METAL + 0.05 for p, q in tp for d in q["pads"]):
            return False
        if any(fp.pt_rect(x, y, p.box) < 3.25 + 0.3 for p in g.P.values() if p.id != "charger"):
            return False
        for p in g.P.values():
            for lb in p.lids:
                if fp.pt_rect(x, y, lb["r"]) < 3.5 + 3.0 + 0.6:
                    return False
        return all(math.hypot(x - s["xb"], y - s["yb"]) > 8.0 for s in g.L["screws"])

    def near(x0, y0, rad=22.0):
        best = None
        n = int(rad / 0.5)
        for iy in range(-n, n + 1):
            for ix in range(-n, n + 1):
                x, y = x0 + ix * 0.5, y0 + iy * 0.5
                d = math.hypot(x - x0, y - y0)
                if d <= rad and (best is None or d < best[0]) and free(x, y):
                    best = (d, x, y)
        return best
    Wb = O.band[2] - O.band[0]
    nx, ny = max(2, int(math.ceil((Wb - 7.0) / 62.0)) + 1), max(2, int(math.ceil((H - 7.0) / 60.0)) + 1)
    pts = [(3.5 + i * (Wb - 7.0) / (nx - 1), 3.5 + j * (H - 7.0) / (ny - 1)) for j in range(ny) for i in range(nx)] + [(-12.5, -56.5), (23.5, -56.5), (150.5, -56.5), (186.5, -56.5)]
    for k, (x, y) in enumerate(pts):
        b = near(x, y)
        if b:
            g.screw("H%d" % (k + 1), b[1], b[2], (round(x, 2), round(y, 2)), "pattern position" if b[0] < 0.01 else "pattern position (%.1f, %.1f), MOVED %.1f mm to a free place" % (x, y, b[0]))
        else:
            g.L["notes"].append("pattern screw (%.1f, %.1f): no free place within 22 mm" % (x, y))
    bx0, by0, bx1, by1 = O.bbox
    n = 0
    for _ in range(12):
        far, where = 0.0, None
        for yy in range(int(math.floor(by0)), int(math.ceil(by1)) + 1):
            for xx in range(int(math.floor(bx0)), int(math.ceil(bx1)) + 1):
                if not any(q_[0] - 1e-9 <= xx <= q_[2] + 1e-9 and q_[1] - 1e-9 <= yy <= q_[3] + 1e-9 for q_ in O.rects):
                    continue
                d = min(math.hypot(xx - s["xb"], yy - s["yb"]) for s in g.L["screws"]) if g.L["screws"] else 999
                if d > far:
                    far, where = d, (xx, yy)
        if far <= fp.SCREW_REACH - 0.5:
            break
        b = near(where[0], where[1], 38.0)
        if not b:
            g.L["notes"].append("reach: no free place for a post near (%.0f, %.0f)" % where)
            break
        n += 1
        g.screw("P%d" % n, b[1], b[2], (b[1], b[2]), "ADDED post for the 45 mm reach rule (worst point was (%.0f, %.0f) at %.1f mm)" % (where[0], where[1], far))


def finish(g, place_only=False):
    n0 = len(g.L["reserved"])
    for k, r in enumerate(keep_strips(g)):
        g.reserve("keep%d" % k, r[:4], None, r[4])
    screws(g)
    del g.L["reserved"][n0:]
    g.furniture()
    g.L["leads"] = []
    for m, r in (("audiomoth", "J1401"), ("audiomoth", "J1402"), ("port2", "J432"), ("port1", "J402"), ("ntc1", "J101"), ("ntc2", "J102"), ("button", "J1701")):
        rule = c5.LEAD_RULES[r]
        if rule[1][0] == "point":
            st = list(rule[1][1:])
        else:
            pc, qc = g.find(rule[1][1])
            lp = next((q_ for q_ in g.L.get("lead_pads", []) if q_["port"] == m), None)
            st = ([qc["cx"], pc.face[1]] if pc.out[0] == 0 else [pc.face[0], qc["cy"]]) if qc else (list(lp["plus"]) if lp else [0.0, 0.0])
        g.L["leads"].append(dict(module=m, ref=r, what=rule[0], start=[round(v, 2) for v in st]))
    if not place_only:
        buses(g)
    return g


def gfield(g, fid, amps, pt, what, maxd=7.0):
    f = fg._field(g, fid, "GND", amps, pt, what, maxd=maxd)
    if f:
        g.L["junctions"][fid] = [round((f["xb0"] + f["xb1"]) / 2, 2), round((f["yb0"] + f["yb1"]) / 2, 2)]
        return dict(junction=fid)
    return None


def wret(g, name, buses_, amps, a, b, width, why, layers=("bottom",)):
    """Ground return of a WIDE bus at the bus's own width (fg.ret2 draws returns at the trace_widths.md width only). a / b = end specs; None = not drawn."""
    if a is None or b is None:
        g.L["unrouted"].append(dict(id=name, why="no place for a ground via field at an end of the return"))
        return None
    on = lambda x, y, tx, ty: abs(x - tx) <= width / 2 and abs(y - ty) <= width / 2
    for layer in layers:
        n0 = len(g.L["unrouted"])
        c = fg.Gen.route(g, name, "GND", layer, amps, a, b, width=width, returns_for=list(buses_), why=why,
                         start_ok=on if "junction" in a else None, end_ok=on if "junction" in b else None)
        if c:
            return c
        if layer != layers[-1]:
            del g.L["unrouted"][n0:]
    return None


def buses(g):
    q = g.geo
    XR, BY, CY = q["XR"], q["BY"], q["CY"]
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    J = g.L["junctions"] = {}
    g.L["junction_note"] = "PAD_* = the + pad of a soldered dock lead; J_* = joint of two parts of one bus on the same layer; G_* = centres of ground via fields"
    R = g.route
    # ---- 1. power, on top
    R("PV_POS", "PV_POS", "top", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", net="PV_POS"), width=g.pvw,
      why="protected PV + out of the PV block's upper edge, up the strip between the PV header and the dock R pads, along the band's right end into the charger's input capacitors; %.2f mm wide for the drop budget" % g.pvw)
    R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG"), why="PV - from the header's pin down to the reverse-polarity FET")
    R("PV_CONN_P", "PV_CONN_P", "top", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"), why="PV + from the header's pin down and round into the fuse on the PV block's lower edge")
    R("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", net="VBAT_SYS", ref="JP101"), dict(module="bar", net="VBAT_SYS", ref="R501"), gates={"bar": "parts"},
      why="charger output from the exit link at the charger's lower left corner across onto the shunt's system pad")
    R("BATA2", "BATA2_P", "top", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"), gates={"in2": "parts"}, why="battery A2 + (PROVISIONAL) from its header up and along the strip onto its fuse")
    R("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="in1", net="BATA_P", ref="F301"), gates={"in1": "parts"}, why="battery A1 + from the header's back-row pin up and along the strip onto its fuse")
    R("BANK_A1", "BAT_BANK", "top", 7.0, dict(module="in1", net="BAT_BANK", ref="Q302"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in1": "parts", "bar": "parts"}, why="bank node of stage 1 up onto the bank bar")
    R("BANK_A2", "BAT_BANK", "top", 7.0, dict(module="in2", net="BAT_BANK", ref="Q322"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in2": "parts", "bar": "parts"}, why="bank node of stage 2 (PROVISIONAL) up and along onto the bank bar")
    # bank feed of port 1: a short part at the trace_widths.md width out of the gap between the charger and the bar, then the highway
    J["J_P1"] = [XR - 3.4, BY - 5.0]
    onj = lambda x, y, tx, ty: abs(x - tx) <= 0.26 and abs(y - ty) <= 0.26
    R("BAT_BANK_P1", "BAT_BANK", "top", 12.0, dict(module="bar", net="BAT_BANK", ref="R501"), dict(junction="J_P1"), gates={"bar": "parts", "in1": "parts"}, end_ok=onj,
      why="bank feed of port 1, first part: from the shunt's bank pad at the bar's right end down the gap between the charger and the bar")
    R("BAT_BANK_P1_B", "BAT_BANK", "top", 12.0, dict(junction="J_P1"), dict(module="port1", net="BAT_BANK", ref="R401"), width=HW, gates={"port1": "parts"}, same_ok=("BAT_BANK_P1",),
      start_ok=lambda x, y, tx, ty: abs(y - ty) <= HW / 2 - 3.2 and x <= tx,
      why="bank feed of port 1, HIGHWAY %.1f mm wide between the Pi regulator and the charger to port 1's top end (the hub cannot stand beside both legs: PACKING.md Round 12)" % HW)
    if g.hdr:
        R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", net="P1_PORT", ref="D401"), dict(module="conn_dockR", net="P1_PORT"), gates={"port1": "parts"}, why="port 1 output from its TVS end onto the dock R header's pin")
    else:
        J["PAD_port1"] = list(g.L["lead_pads"][0]["plus"])
        pads = [r for r in g.L["reserved"] if r["id"] == "pads_port1"]
        g.L["reserved"] = [r for r in g.L["reserved"] if r["id"] != "pads_port1"]
        c = R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", net="P1_PORT", ref="D401"), dict(junction="PAD_port1"), gates={"port1": "parts"}, why="port 1 output onto its soldered lead pad directly below the block")
        g.L["reserved"] += pads
        if c:
            c["through"] = list(c.get("through", [])) + ["pads_port1"]
    J["J_P2"] = [XR + 35.2, BY + 7.2]
    R("BAT_BANK_P2", "BAT_BANK", "top", 12.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(junction="J_P2"), gates={"bar": "parts"}, same_ok=("BANK_A1", "BANK_A2"), end_ok=onj,
      why="bank feed of port 2, first part: from the bar's left end out of the bar at the trace_widths.md width")
    R("BAT_BANK_P2_B", "BAT_BANK", "top", 12.0, dict(junction="J_P2"), dict(module="port2", net="BAT_BANK", ref="R431"), width=HW, gates={"port2": "parts"}, same_ok=("BAT_BANK_P2", "BANK_A1", "BANK_A2"),
      start_ok=lambda x, y, tx, ty: abs(y - ty) <= HW / 2 - 3.2 and x >= tx,
      why="bank feed of port 2, HIGHWAY %.1f mm wide from the bar's left end, left above stage 2 and down the column left of the hub to port 2's right end" % HW)
    R("PORT2", "P2_PORT", "top", 12.0, dict(module="port2", net="P2_PORT", ref="D431"), dict(module="conn_dockL", net="P2_PORT"), width=g.p2w, gates={"port2": "parts"}, why="port 2 output from its TVS end down into the left leg and onto the dock L pin")
    R("VLOAD_SL", "VLOAD", "top", 7.5, dict(module="bar", port="VLOAD"), dict(module="switch", port="VLOAD"), start_ok=lambda x, y, tx, ty: x >= tx + 1.0,
      why="load bus from the left half of the bank bar's load exit along the strip above the bar into the switch's right end")
    for layer, why in (("top", "switch output on top round the left of the port 2 highway onto the Starlink header's TVS and pin"),
                       ("bottom", "switch output on the BOTTOM (it has to cross the bank feed of port 2, which is on top) onto the Starlink header's through-hole pin")):
        n0 = len(g.L["unrouted"])
        if R("SL_VIN", "SL_VIN", layer, 7.5, dict(module="switch", port="SL_VIN"), dict(module="conn_starlink", net="SL_VIN", ref="J1201"), width=5.0, why=why + "; 5 mm wide for the drop budget (7.5 A width entered: starlink_direct.md asks 6 A)"):
            break
        if layer == "top":
            del g.L["unrouted"][n0:]
    for layer in ("top", "bottom"):
        n0 = len(g.L["unrouted"])
        if R("VLOAD_PI", "VLOAD", layer, 2.7, dict(module="bar", port="VLOAD"), dict(module="pi", net="VLOAD") if layer == "top" else dict(module="pi", port="VLOAD"), width=1.0, gates={"pi": "parts"} if layer == "top" else None, start_ok=lambda x, y, tx, ty: x <= tx - 1.25,
             why="load bus to the Pi regulator, 1.0 mm (0.8 needed), on the %s" % layer):
            break
        if layer == "top":
            del g.L["unrouted"][n0:]
    g1.first = None
    for w5 in (4.0, 3.0):
        n0 = len(g.L["unrouted"])
        if R("5V_PI", "+5V_PI", "top", 5.0, dict(module="pi", net="+5V_PI", ref="C1005"), dict(module="conn_pi", net="+5V_PI"), width=w5, gates={"pi": "parts"},
             why="+5V_PI from the regulator's output capacitor down onto the header's +5 V pins, %.0f mm wide (pi_rail.md: 2 mohm each way)" % w5):
            break
        if w5 == 4.0:
            del g.L["unrouted"][n0:]
    fg.fields(g)
    if "--power" in sys.argv:
        return
    # ---- 1a. small supplies and the lanes other copper would wall off
    lane = 0.5
    fg.LANE_CAND = 12
    for layer in ("inner2", "bottom"):
        n0 = len(g.L["unrouted"])
        if R("AON_BAT", "VBAT_SYS", layer, 0.15, dict(module="charger", net="VBAT_SYS"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply, from the charger's output corner"):
            break
        if layer == "inner2":
            del g.L["unrouted"][n0:]
    R("AON_PV", "PV_POS", "inner2", 0.15, dict(module="charger", net="PV_POS"), dict(module="aon", net="PV_POS"), width=lane, why="solar leg of the always-on supply, from the charger's PV capacitors along the strip above the charger")
    R("3V3_AON", "+3V3_AON", "inner2", 0.15, dict(module="aon", net="+3V3_AON", ref="C707"), dict(module="mcu", net="+3V3_AON"), width=lane, why="+3V3_AON to the MCU in the left leg")
    R("5V_AM", "+5V_PI", "bottom", 0.5, dict(module="pi", net="+5V_PI"), dict(module="audiomoth", net="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm on the bottom (0.5 A)")
    R("TS", "CHG_TS", "inner2", 0.02, dict(module="ntc1", net="CHG_TS"), dict(module="ts2", net="CHG_TS"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS"]), why="pack A1 NTC line from its header to the comparator strip above it")
    for layer in ("inner2", "bottom"):
        n0 = len(g.L["unrouted"])
        if R("L_ts2_charger", "CHG_TS", layer, 0.02, dict(module="ts2", net="CHG_TS"), dict(module="charger", net="CHG_TS"), width=0.75, quiet=True, extra=dict(carries=["CHG_TS", "CHG_REGN"]),
             why="NTC line and REGN between the comparator strip and the charger"):
            break
        if layer == "inner2":
            del g.L["unrouted"][n0:]
    # ---- 2. ground returns
    def r2(bus, **kw):
        nf, nj = len(g.L["via_fields"]), set(J)
        c = fg.ret2(g, bus, **kw)
        if not c:
            del g.L["via_fields"][nf:]
            for j in set(J) - nj:
                del J[j]
        return c
    r2("BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    r2("BATA2", a=gnd("conn_battery2"), why="battery A2 return into its minus pin")
    for b in ("PV_CONN_P", "PV_NEG", "VBAT_SYS", "BANK_A1", "BANK_A2", "VLOAD_SL", "VLOAD_PI"):
        r2(b)
    r2("SL_VIN", b=gnd("conn_starlink"))
    by = {c["id"]: c for c in g.L["corridors"]}
    if "PV_POS" in by:
        l = c5.centre_line(by["PV_POS"])
        wret(g, "GND_PV_POS", ["PV_POS"], 7.3, gfield(g, "G_PV_POS_0", 7.3, l[0], "ground end of the return of PV_POS at the PV block"), gfield(g, "G_PV_POS_1", 7.3, l[-1], "ground end of the return of PV_POS at the charger"),
             g.pvw, "ground return of PV_POS on the bottom, as wide as the bus")
    if "BAT_BANK_P1_B" in by and "BAT_BANK_P1" in by:
        l0, l1 = c5.centre_line(by["BAT_BANK_P1"]), c5.centre_line(by["BAT_BANK_P1_B"])
        wret(g, "GND_BAT_BANK_P1", ["BAT_BANK_P1", "BAT_BANK_P1_B"], 12.0, gfield(g, "G_P1_0", 12.0, l0[0], "ground end of the return of the port 1 bank feed at the shunt"),
             gfield(g, "G_P1_1", 12.0, l1[-1], "ground end of the return of the port 1 bank feed at port 1"), HW, "ground return of the port 1 bank feed on the bottom, as wide as the highway")
    if "BAT_BANK_P2" in by and "BAT_BANK_P2_B" in by:
        l, l1 = c5.centre_line(by["BAT_BANK_P2"]), c5.centre_line(by["BAT_BANK_P2_B"])
        wret(g, "GND_BAT_BANK_P2", ["BAT_BANK_P2", "BAT_BANK_P2_B"], 12.0, gfield(g, "G_P2_0", 12.0, l[0], "ground end of the return of the port 2 bank feed at the bar"),
             gfield(g, "G_P2_1", 12.0, l1[-1], "ground end of the return of the port 2 bank feed at port 2"), HW, "ground return of the port 2 bank feed on the bottom, as wide as the highway")
    if g.hdr:
        r2("PORT1", b=gnd("conn_dockR"))
    else:
        r2("PORT1")
    r2("PORT2", b=gnd("conn_dockL"))
    f5 = gfield(g, "G_5V_PI_0", 5.0, (g.P["conn_pi"].box[2] - 13.5, g.P["conn_pi"].box[3] + 1.6), "ground end of the return of 5V_PI, between the regulator and the header beside the 5 V strip", maxd=5.0)
    r2("5V_PI", a=f5, b=gnd("conn_pi"), why="ground return of 5V_PI: from a ground via field between the regulator and the header straight into the header's ground pins")
    fg.fields(g)
    if "--noret" in sys.argv:
        return
    # ---- 3. lanes
    south = lambda x, y, tx, ty: True
    for cid, m, nets in (("P1_SENSE", "port1", ["PORT1_ISENSE", "PORT1_VSENSE"]), ("P2_SENSE", "port2", ["PORT2_ISENSE", "PORT2_VSENSE"]), ("L_switch_mcu", "switch", ["SL_IMON"])):
        w_ = max(0.5, math.ceil((len(nets) * (c5.TRACK + c5.SPACE) + c5.SPACE) * 4 - 1e-9) / 4.0)
        for layer in ("inner2", "bottom"):
            n0 = len(g.L["unrouted"])
            if R(cid, nets[0], layer, 0.02, dict(module=m, net=nets[0]), dict(module="mcu", net=nets[0], ref="U801"), width=w_, quiet=True, extra=dict(carries=nets),
                 why="sense lane for %s between %s and the MCU's ADC pins" % (", ".join(nets), m)):
                break
            if layer == "inner2":
                del g.L["unrouted"][n0:]
    R("USB", "MCU_USB_CONN_DP", "top", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, gates={"mcu": "parts", "usb": "parts"}, quiet=True,
      extra=dict(ref_layer="inner1", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]), why="USB pair on top over the inner-1 ground from the socket's ESD array to the MCU's series resistors")
    for cid, m, hub_ in (("L_shared_mcu", "shared", "mcu"), ("L_sht_shared", "sht", "shared")):
        for layer in ("inner2", "bottom"):
            n0 = len(g.L["unrouted"])
            if R(cid, "I2C_A_SCL", layer, 0.02, dict(module=m, net="I2C_A_SCL"), dict(module=hub_, net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]), why="I2C_A between %s and %s" % (m, hub_)):
                break
            if layer == "inner2":
                del g.L["unrouted"][n0:]
    fg.LANE_NAMES.update({("ntc1", "charger"): "TS", ("ntc1", "ts2"): "TS", ("in1", "mcu"): "L_in1_mcu"})
    fg.lanes(g, order=(("ts2", "ntc2"), ("pisig", "conn_pi"), ("charger", "mcu"), ("bar", "mcu"), ("shared", "mcu"), ("port2", "shared"), ("port2", "mcu"), ("port1", "shared"), ("port1", "mcu"), ("switch", "mcu"), ("pisig", "mcu"), ("sht", "mcu")))
    fg.fields(g)


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    name = a[a.index("--name") + 1] if "--name" in a else None
    folder = os.path.join(fg.ROOT, "out", "tmp", "r12") if (place_only or "--tmp" in a) else None
    t = {}
    for k_ in ("strip", "piy", "pix", "XR", "SY", "PX", "pvx", "pvw", "p2w"):
        if "--" + k_ in a:
            t[k_] = float(a[a.index("--" + k_) + 1])
    if "--dockR" in a:
        t["dockR"] = a[a.index("--dockR") + 1]
    g = arrange(H, name, t)
    g.pvw = t.get("pvw", 7.0)
    g.p2w = t.get("p2w", 12.5)
    g = finish(g, place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    if "--pads" in a:
        for ref in ("R501", "JP101", "D301", "Q302", "Q322", "F301", "F321", "R401", "D401", "R431", "D431", "C101", "C1005", "J1201", "D1204", "J201", "F201", "J301", "J321", "J1001", "J431"):
            p, q_ = g.find(ref)
            if q_:
                print("  %-6s %-10s %s" % (ref, p.id, "; ".join("%s (%.1f, %.1f)" % (d["net"], d["x"], d["y"]) for d in q_["pads"] if d["net"])[:230]))
        for m, k in (("pv", "PV_POS"), ("bar", "VLOAD"), ("switch", "VLOAD"), ("switch", "SL_VIN")):
            pp = g.P[m].port(k)
            print("  port %s.%s (%.1f, %.1f)" % (m, k, pp["bx"], pp["by"]))
    print("wrote", os.path.relpath(f, fg.ROOT))
    return f


if __name__ == "__main__":
    main()
