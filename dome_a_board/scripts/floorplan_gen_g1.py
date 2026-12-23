#!/usr/bin/env python3
"""Round 11 (30 Nov 2026): arrangement on outline G1, the ideal one-sided W x H rectangle (state/placement/outline_G1.json). Files only, no KiCad.

  .venv/bin/python scripts/floorplan_gen_g1.py 200 130 --place      # modules + screws + furniture only, to out/tmp/r11
  .venv/bin/python scripts/floorplan_gen_g1.py 200 130 --tmp        # with buses, to out/tmp/r11
  .venv/bin/python scripts/floorplan_gen_g1.py 200 130              # with buses: state/placement/layout_G1_200x130.json

What is typed here is the ARRANGEMENT (one hand-made arrangement, NOT an optimum), by the connectivity plan of PACKING.md R10.1 to R10.3. Positions are
typed in the SCREEN frame (sx = distance from the left end as drawn = W - Xb; y = Yb) and converted. Bus rectangles, via fields, rests, bosses, lid steps
come from scripts/floorplan_gen.py (Gen); limits from scripts/floorplan_pack.py and scripts/pack_checks5.py. No module is mirrored.

Arrangement:
  hub         battery A1 / A2 headers on the lower edge, their input stages above them, the bank bar above the stages (shunt end to the right)
  right       charger along the upper edge (PV in at its right end, output at its lower left corner straight down into the shunt); PV header on the right
              end with the PV block above it, feeding the charger's panel end; dock R header on the right end with port 1 behind it
  above hub   Pi regulator directly above the bank bar's load exit, Pi harness header on the upper edge directly behind it (5 V run a few mm)
  left        Starlink switch left of the bar's load exit, boost upright at the left end, Starlink header on the upper edge at the boost's output;
              port 2 at the lower left with the dock L header on the lower edge at its PORT+ end
  quiet       MCU, port references, service USB-C, always-on supply, comparator strip in the lower right corner, away from every switch node and outside
              the straight bands from the loads to the star point (battery A1 minus pin)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_G1.json"


class G1(fg.Gen):
    def S(self, id, module, sx, y, rot=0, instance=None, why=""):
        """Place by the screen-left / lower corner of the module box (without a connector's set-back)."""
        bb = MODS[module]["bounding_box"]
        w = bb["w"] if rot % 180 == 0 else bb["h"]
        return self.place(id, module, self.W - sx - w, y, rot=rot, instance=instance, why=why)

    def route(self, cid, net, layer, amps, frm, to, **kw):
        """Ground returns end ON the centre of their ground via field (within 0.5 mm), so the strip always touches the field."""
        if net == "GND" and fp.width_for(amps, layer in ("top", "bottom")) <= 2.0:
            on = lambda x, y, tx, ty: abs(x - tx) <= 0.51 and abs(y - ty) <= 0.51
            if "junction" in frm:
                kw.setdefault("start_ok", on)
            if "junction" in to:
                kw.setdefault("end_ok", on)
        return fg.Gen.route(self, cid, net, layer, amps, frm, to, **kw)

    def edge(self, id, module, side, at, instance=None, why=""):
        """Edge connector with its mating face on the board edge. side S | N | R (right end, Xb 0) | L (left end); at = screen-left (S, N) or lower (R, L) corner."""
        m = MODS[module]
        w, h, sb = m["bounding_box"]["w"], m["bounding_box"]["h"], -m["board_edge_y"]
        if side == "S":
            return self.S(id, module, at, sb, 0, instance, why)
        if side == "N":
            return self.S(id, module, at, self.H - sb - h, 180, instance, why)
        if side == "R":
            return self.S(id, module, self.W - sb - h, at, 90, instance, why)
        return self.S(id, module, sb, at, 270, instance, why)


def arrange(W, H, name=None, t=None):
    t = dict(t or {})
    boost = bool(t.get("boost"))          # DECISIONS D-022: the 30 V boost is out of scope; boost=True keeps the pre-D-022 arrangement for the record
    dropped = ["ui_env", "b13_spares", "conn_spare"] + ([] if boost else ["b12_boost_a"])
    fp.scope_alias(dropped)
    g = G1(name or "G1_%dx%d" % (W, H), H, "outline G1 (ideal one-sided rectangle), %.0f x %.0f mm, reduced scope, two battery inputs" % (W, H),
           dropped=dropped, outline_file=OUTLINE, W=W)
    g.boost = boost
    g.L["one_sided"] = True
    g.L["variant"] = "G1"
    g.boss_want = (W - 190.0, W - 80.0)
    st, br, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a"))
    S, E = g.S, g.edge
    T = H - fp.EDGE
    R = t.get("R", W - t.get("wr", 100.0))            # screen x of the right edge of stage 1 and of the bank bar
    SY = 29.4                            # stages start here (as U2b: header 25.25 + 4.15)
    BY = SY + st["h"] + 0.3              # bank bar
    CX = R + 6.0                         # charger's left end: its output corner 8 mm right of the shunt; a 6 mm lane channel between it and the Pi regulator
    CY = T - ch["h"] - t.get("strip", 5.0)               # 5 mm lane strip between the charger's signal side and the upper edge
    g.geo = dict(R=R, SY=SY, BY=BY, CX=CX, CY=CY)
    # ---------------- hub
    E("conn_battery", "conn_battery", "S", R + 1.8 - 10.26, instance="1", why="battery A1 header on the lower edge")
    E("conn_battery2", "conn_battery", "S", R + 1.8 - 10.26 - 11.26, instance="2", why="battery A2 header (PROVISIONAL J321) beside it")
    S("in1", "b03_in", R - st["w"], SY, 180, "1", "battery A1 input stage above its header")
    S("in2", "b03_in", R - 2 * st["w"] - 0.3, SY, 180, "2", "battery A2 input stage (PROVISIONAL)")
    S("bar", "b03_bar", R - br["w"], BY, 180, why="bank bar above the stages: both bank nodes land on it from below, shunt at its right end under the charger's output corner, load exit on its top edge")
    S("ntc1", "b03_ntc", R + 31.5, 1.0, instance="1", why="pack A1 NTC header right of the battery headers")
    S("ntc2", "b03_ntc", R - 27.9, 1.0, instance="2", why="pack A2 NTC header (PROVISIONAL J102) left of the battery headers")
    # ---------------- right: charger, PV, port 1
    S("charger", "b01_charger_a", CX, CY, 180, why="charger along the upper edge: PV in at its right end, output at its lower left corner straight down into the bank bar's shunt")
    px = CX + 69.84 - 8.34            # PV block's output directly under the charger's PV port
    E("conn_pv", "conn_pv", "R", t.get("pvh", CY - 34.75), why="PV header on the right end, plug leaving to the right")
    S("pv", "b02_pv", px, CY - 16.3, 90, why="PV block behind and above the PV header, directly under the charger's panel end: inputs on its lower edge, protected PV out of its upper edge 1 mm below the charger's PV port")
    S("port1", "b04_port", R + 4.0, 19.5, 270, "1", "port 1 upright right of stage 1: bank feed in at its top end 20 mm from the shunt's bank pad, PORT+ out at its lower end straight onto the dock R pin (the electrical budget of the chain decides this place, R11.3)")
    E("conn_dockR", "conn_dock", "S", R + 23.4, instance="R", why="dock R header on the lower edge beside port 1's PORT+ end")
    # ---------------- above the hub: Pi
    S("pi", "b10_pi_a", R - 30.0, BY + br["h"] + t.get("gpi", 5.5), 180, why="Pi regulator directly above the bank bar's load exit, its 5 V output at its top right corner under the header's +5 V pins")
    E("conn_pi", "conn_pi", "N", R - 29.0, why="Pi harness header on the upper edge directly behind (above) the Pi regulator")
    # ---------------- left: Starlink, port 2
    S("switch", "b12_switch", R - 61.0, 64.0, 180, why="Starlink input switch left of the bank bar: load bus in at its right end, output at its left end")
    if boost:
        S("boost", "b12_boost_a", 2.0, 64.0, 90, why="30 V boost upright at the left end: input at its lower end beside the switch output, output on its right side near the top")
        E("conn_starlink", "conn_starlink", "N", 34.0, why="Starlink header on the upper edge beside the boost's output")
    else:
        E("conn_starlink", "conn_starlink", "L", t.get("slh", 60.5), why="Starlink header (PROVISIONAL size: D-022, the direct-from-battery redesign may ask for a larger one) on the left end directly behind the switch output")
    S("pisig", "b11_pi_sig", R - 54.0, T - 9.88, why="Pi harness signal cluster on the upper edge directly beside the Pi harness header")
    S("port2", "b04_port", R - 67.4, 19.5, 270, "2", "port 2 upright left of stage 2: bank feed in at its top end from the bank bar's left end, PORT+ out at its lower end straight onto the dock L pin")
    E("conn_dockL", "conn_dock", "S", R - 48.0, instance="L", why="dock L header on the lower edge beside port 2's PORT+ end")
    S("audiomoth", "ui_audiomoth", R - 63.2, 94.0, why="AudioMoth port left of the Pi regulator, 30 mm from the Pi regulator's 5 V output")
    S("coin", "ui_coin", max(1.0, min(6.0, R - 94.0)), T - 21.25, 0, why="coin cell clip in the upper left corner, its 20 mm slide path below it (lid off)")
    S("button", "ui_button", max(0.75, min(2.0, R - 98.0)), 30.0, why="button header at the left end")
    S("sht", "b15_sht40", W - 8.0, 0.85, why="humidity sensor on the lower edge near the right end, 25 mm or more from every power part (the vent is cut at the edge nearest to it)")
    # ---------------- quiet zone, lower right
    S("aon", "b07_aon", R + 25.0, CY - 3.3 - 16.8, 180, why="always-on 3.3 V directly under the charger's power edge: solar leg from the charger's PV capacitors and battery leg from its output corner, both short, its three exits on the free side facing the charger")
    S("mcu", "b08_mcu", R + 31.5, t.get("my", 18.0), 270, why="MCU on top right of port 1: ADC side down toward the port references and the lanes from both ports, USB side toward the socket; no switch node within 10 mm, outside the return bands of both ports and of the Starlink switch")
    S("shared", "b04_shared", R + 31.5, 8.6, why="port references directly below the MCU's ADC side, 10 mm from port 1")
    S("usb", "ui_usb", R + 59.0, 12.0, why="service USB-C (vertical, lid off) beside the MCU's USB side")
    S("ts2", "b01_ts2", R + 40.5, 1.0, why="PROVISIONAL pack A2 comparator strip beside the pack A1 NTC header")
    return g


def keep_strips(g):
    """Strips kept free of screw posts while the screws are chosen (bus lanes); not boxes, removed again."""
    q = g.geo
    R, BY, CX, CY = q["R"], q["BY"], q["CX"], q["CY"]
    W, H = g.W, g.H
    sx = lambda a, b, y0, y1, what: (W - b, y0, W - a, y1, what)
    return [sx(R - 0.5, CX + 5.0, BY - 2.0, CY, "charger output down into the shunt"), sx(R, R + 24.0, 52.3, 60.0, "bank feed of port 1"), sx(R + 16.0, R + 31.0, 12.0, 31.0, "port 1 output onto the dock R pin, its return"),
            sx(R - 71.0, R - 18.0, 55.0, 63.5, "bank feed of port 2 (bottom) and its return"), sx(R - 55.0, R - 40.0, 12.0, 31.0, "port 2 output onto the dock L pin, its return"),
            sx(R - 48.0, R - 0.5, 25.5, 29.2, "battery leads and their returns between the headers and the stages"), sx(R + 1.0, R + 9.0, 15.0, 29.2, "battery A1 return field"),
            sx(R - 34.5, R - 12.0, BY + 18.5, BY + 24.5, "load bus over the bar to the switch and the Pi regulator"), sx(0.5, R - 60.0, 60.0, 76.0, "switch output onto the Starlink header, its return"),
            sx(W - 40.0, W - 25.5, 36.0, CY, "PV pins to the PV block behind the header, and the return beside them"), sx(W - 33.0, W - 12.0, 57.0, CY - 16.0, "PV pins to the PV block"),
            sx(R - 16.0, R - 0.5, 104.0, 114.0, "5 V onto the Pi harness header, its return field"),
            sx(R + 22.5, R + 31.4, 19.0, 56.0, "lane gap between port 1 and the MCU"), sx(R + 0.3, CX - 0.3, 82.0, H - 0.5, "lane channel between the Pi regulator and the charger"), sx(CX, W - 0.5, CY + 47.2, H - 0.5, "lane strip above the charger")]


def screws(g):
    """Screws anywhere (outline G1): a regular pattern, each moved to the nearest free place; posts added until every board point is within 45 mm."""
    W, H = g.W, g.H
    tp = g.parts("top")
    hv = fp.intent()["v"]

    def free(x, y):
        if not g.O.rect_inside((x - 3.25, y - 3.25, x + 3.25, y + 3.25), 0.0):
            return False
        if any(fp.pt_rect(x, y, q["r"]) < 3.25 + 0.1 for _, q in tp):
            return False
        if any(fp.pt_rect(x, y, (r["xb0"], r["yb0"], r["xb1"], r["yb1"])) < 3.25 + 0.05 for r in g.L["reserved"]):
            return False
        if any(fp.SLIDE in k["what"] and fp.pt_rect(x, y, k["r"]) < 3.25 + 0.1 for p in g.P.values() for k in p.keep):
            return False
        if any(hv.get(d["net"], 0) > fp.HV_V and fp.pt_rect(x, y, d["r"]) < c5.SCREW_HEAD_R + c5.HV_METAL + 0.05 for p, q in tp for d in q["pads"]):
            return False
        if any(fp.pt_rect(x, y, p.box) < 3.25 + 0.3 for p in g.P.values() if p.id not in ("charger", "boost")):
            return False      # not in a module box (the two large blocks have free pockets)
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
    nx, ny = max(2, int(math.ceil((W - 7.0) / 62.0)) + 1), max(2, int(math.ceil((H - 7.0) / 60.0)) + 1)
    k = 0
    for j in range(ny):
        for i in range(nx):
            x, y = 3.5 + i * (W - 7.0) / (nx - 1), 3.5 + j * (H - 7.0) / (ny - 1)
            b = near(x, y)
            k += 1
            if b:
                g.screw("H%d" % k, b[1], b[2], (round(x, 2), round(y, 2)), "pattern position" if b[0] < 0.01 else "pattern position (%.1f, %.1f), MOVED %.1f mm to a free place" % (x, y, b[0]))
            else:
                g.L["notes"].append("pattern screw (%.1f, %.1f): no free place within 22 mm" % (x, y))
    n = 0
    for _ in range(10):
        far, where = 0.0, None
        for yy in range(0, int(math.ceil(H)) + 1):
            for xx in range(0, int(math.ceil(W)) + 1):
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
        pq = g.find(r)
        if rule[1][0] == "point":
            st = list(g.O.edge_point(pq[1]["cx"], pq[1]["cy"]))
        else:
            pc, qc = g.find(rule[1][1])
            st = [qc["cx"], pc.face[1]] if pc.out[0] == 0 else [pc.face[0], qc["cy"]]
        g.L["leads"].append(dict(module=m, ref=r, what=rule[0], start=[round(v, 2) for v in st]))
    if not place_only:
        buses(g)
    return g


def buses(g):
    P = g.P
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    g.L["junctions"] = {}
    g.L["junction_note"] = "G_* junctions are the centres of ground via fields"
    R = g.route

    def first(cid, net, amps, a, b, tries, **kw):
        """Try (layer, width, gates) in turn; the first strip that exists is kept."""
        for layer, width, gates, why in tries:
            n0 = len(g.L["unrouted"])
            c = R(cid, net, layer, amps, a, b, width=width, gates=gates, why=why, **kw)
            if c:
                return c
            if (layer, width, gates, why) != tries[-1]:
                del g.L["unrouted"][n0:]
        return None
    # ---- 1. power, all on top
    R("PV_CONN_P", "PV_CONN_P", "top", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"), why="PV + from the header's pin round the back of the header up into the fuse")
    R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG"), why="PV - from the header's pin up to the reverse-polarity FET")
    R("PV_POS", "PV_POS", "top", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", net="PV_POS"), why="protected PV + out of the PV block's upper edge into the charger's input capacitors at its right end")
    R("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", net="VBAT_SYS", ref="JP101"), dict(module="bar", net="VBAT_SYS", ref="R501"), gates={"bar": "parts"},
      why="charger output from the exit link at the charger's lower left corner straight down onto the shunt's system pad")
    R("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="in1", net="BATA_P", ref="F301"), gates={"in1": "parts"}, why="battery A1 + from the header's back-row pin up onto its fuse")
    R("BATA2", "BATA2_P", "top", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"), gates={"in2": "parts"}, why="battery A2 + (PROVISIONAL) from its header up onto its fuse")
    R("BANK_A1", "BAT_BANK", "top", 7.0, dict(module="in1", net="BAT_BANK", ref="Q302"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in1": "parts", "bar": "parts"}, why="bank node of stage 1 up onto the bank bar")
    R("BANK_A2", "BAT_BANK", "top", 7.0, dict(module="in2", net="BAT_BANK", ref="Q322"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in2": "parts", "bar": "parts"}, why="bank node of stage 2 (PROVISIONAL) up and along onto the bank bar")
    first("BAT_BANK_P1", "BAT_BANK", 12.0, dict(module="bar", net="BAT_BANK", ref="R501"), dict(module="port1", net="BAT_BANK", ref="R401"),
          [("top", None, {"bar": "parts", "in1": "parts", "port1": "parts"}, "bank feed of port 1 on top from the shunt's bank pad at the bar's right end straight across to port 1's top end, 20 mm")])
    first("BAT_BANK_P2", "BAT_BANK", 12.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port2", net="BAT_BANK", ref="R431"),
          [("bottom", None, None, "bank feed of port 2 on the BOTTOM from the bank bar to port 2's right end: on top the bar's left end is where stage 2's bank node lands, the two would share copper")])
    R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", net="P1_PORT", ref="D401"), dict(module="conn_dockR", net="P1_PORT"), gates={"port1": "parts"}, why="port 1 output from its TVS end onto the dock R pin beside it")
    R("PORT2", "P2_PORT", "top", 12.0, dict(module="port2", net="P2_PORT", ref="D431"), dict(module="conn_dockL", net="P2_PORT"), gates={"port2": "parts"}, why="port 2 output from its TVS end onto the dock L pin below it")
    R("VLOAD_SL", "VLOAD", "top", 7.5, dict(module="bar", port="VLOAD"), dict(module="switch", port="VLOAD"), start_ok=lambda x, y, tx, ty: x >= tx + 1.0,
      why="load bus from the left half of the bank bar's load exit along the strip above the bar into the switch's right end")
    if g.boost:
        R("SL_VIN", "SL_VIN", "top", 7.5, dict(module="switch", port="SL_VIN"), dict(module="boost", port="SL_VIN"), why="switch output from its left end into the boost's input at its lower end")
    else:
        R("SL_VIN", "SL_VIN", "top", 7.5, dict(module="switch", port="SL_VIN"), dict(module="conn_starlink", net="SL_VIN"), why="switch output from its left end straight onto the Starlink header's + pins (D-022: no boost; 7.5 A, the switch's input current)")
    R("VLOAD_PI", "VLOAD", "top", 2.7, dict(module="bar", port="VLOAD"), dict(module="pi", net="VLOAD"), width=1.0, gates={"pi": "parts"}, start_ok=lambda x, y, tx, ty: x <= tx - 1.25,
      why="load bus to the Pi regulator on top, 1.0 mm (0.8 needed), from the right half of the bar's load exit straight up onto the regulator's input capacitors (separate copper beside the Starlink strip)")
    first("5V_PI", "+5V_PI", 5.0, dict(module="pi", net="+5V_PI", ref="C1005"), dict(module="conn_pi", net="+5V_PI"),
          [("top", 4.0, {"pi": "parts"}, "+5V_PI from the regulator's output capacitor up onto the header's +5 V pins: 4 mm wide (pi_rail.md: 2 mohm each way = 4.1 squares)"),
           ("top", 3.0, {"pi": "parts"}, "+5V_PI from the regulator's output capacitor up onto the header's +5 V pins, 3 mm wide")])
    if g.boost:
        first("SL_OUT", "SL_OUT", 2.2, dict(module="boost", net="SL_OUT"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"),
              [("top", 0.75, {"boost": "parts"}, "30 V from the boost's output onto the Starlink header's pins beside it, on top, 0.75 mm (0.6 needed)"),
               ("inner2", 4.0, None, "30 V to the Starlink header on inner 2 (4 mm for 2.2 A)")])
    fg.fields(g)
    if "--power" in sys.argv:
        return
    # ---- 1a. the lanes that other copper would wall off, drawn first: charger to the MCU directly below it, the always-on legs
    lane = 0.5
    fg.LANE_CAND = 12
    fg.lanes(g, only={("charger", "mcu")})
    R("L_bar_charger", "I2C_A_SCL", "inner2", 0.02, dict(module="bar", net="I2C_A_SCL"), dict(module="charger", net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]),
      why="I2C_A from the bank monitor to the charger, beside the charger's lane to the MCU (which carries the bus on): drawn this way the two never cross")
    R("AON_PV", "PV_POS", "inner2", 0.15, dict(module="charger", net="PV_POS"), dict(module="aon", net="PV_POS"), width=lane, why="solar leg of the always-on supply, from the charger's PV capacitors a few mm above it")
    R("AON_BAT", "VBAT_SYS", "bottom", 0.15, dict(module="charger", net="VBAT_SYS"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply, from the charger's output corner along its power edge on the BOTTOM (it crosses under the charger's lane to the MCU)")
    R("3V3_AON", "+3V3_AON", "inner2", 0.15, dict(module="aon", net="+3V3_AON", ref="C707"), dict(module="mcu", net="+3V3_AON"), width=lane, why="+3V3_AON to the MCU")
    R("5V_AM", "+5V_PI", "bottom", 0.5, dict(module="pi", net="+5V_PI"), dict(module="audiomoth", net="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm on the bottom (0.5 A; on inner 2 it would wall the Pi signal lanes off)")
    # ---- 1b. the NTC chord (bottom layer, before the returns): it runs from the lower edge to the charger and would cross every lane between the two halves on inner 2
    R("TS", "CHG_TS", "inner2", 0.02, dict(module="ntc1", net="CHG_TS"), dict(module="ts2", net="CHG_TS"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS"]), why="pack A1 NTC line from its header to the comparator strip beside it")
    first("L_ts2_charger", "CHG_TS", 0.02, dict(module="ts2", net="CHG_TS"), dict(module="charger", net="CHG_TS"),
          [("bottom", 0.75, None, "NTC line and REGN between the comparator strip and the charger on the BOTTOM: up the channel between the Pi regulator and the charger and along the strip above the charger (crosses under the lanes of inner 2)")],
          quiet=True, extra=dict(carries=["CHG_TS", "CHG_REGN"]), via=[(g.W - (g.geo["R"] + 62.0), 50.0)])
    # ---- 2. ground returns, BEFORE the lanes (round 11): each beside its bus on the bottom fill, else in the inner-1 plane
    def r2(bus, **kw):
        nf, nj = len(g.L["via_fields"]), set(g.L["junctions"])
        c = fg.ret2(g, bus, **kw)
        if not c:      # no return found: the ground fields placed for it are taken out again (an orphan field fails `fields`)
            del g.L["via_fields"][nf:]
            for j in set(g.L["junctions"]) - nj:
                del g.L["junctions"][j]
        return c
    r2("BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    r2("BATA2", a=gnd("conn_battery2"), why="battery A2 return into its minus pin")
    for b in ("PV_POS", "PV_CONN_P", "PV_NEG", "VBAT_SYS", "BANK_A1", "BANK_A2", "BAT_BANK_P1", "BAT_BANK_P2", "VLOAD_SL", "VLOAD_PI"):
        r2(b)
    if g.boost:
        r2("SL_VIN")
    else:
        r2("SL_VIN", b=gnd("conn_starlink"))
    fp1 = fg._field(g, "G_PORT1_0", "GND", 12.0, (g.W - (g.geo["R"] + 18.0), 15.5), "ground end of the return of PORT1, below port 1 beside the dock R header's minus pin", maxd=6.0)
    if fp1:
        g.L["junctions"]["G_PORT1_0"] = [round((fp1["xb0"] + fp1["xb1"]) / 2, 2), round((fp1["yb0"] + fp1["yb1"]) / 2, 2)]
    r2("PORT1", a=dict(junction="G_PORT1_0") if fp1 else None, b=gnd("conn_dockR"))
    r2("PORT2", b=gnd("conn_dockL"))
    f5 = fg._field(g, "G_5V_PI_0", "GND", 5.0, (g.W - (g.geo["R"] - 13.5), g.P["conn_pi"].box[1] - 2.4), "ground end of the return of 5V_PI, between the regulator and the header beside the 5 V strip", maxd=5.0)
    if f5:
        g.L["junctions"]["G_5V_PI_0"] = [round((f5["xb0"] + f5["xb1"]) / 2, 2), round((f5["yb0"] + f5["yb1"]) / 2, 2)]
    r2("5V_PI", a=dict(junction="G_5V_PI_0") if f5 else None, b=gnd("conn_pi"), why="ground return of 5V_PI: from a ground via field between the regulator and the header straight into the header's ground pins (under 2 mohm, pi_rail.md line 45)")
    if g.boost:
        r2("SL_OUT", b=gnd("conn_starlink"))
    fg.fields(g)
    # ---- 3. lanes. The ADC lines first: they reach the MCU's ADC pins from the free side (from below), so one does not wall the next off
    south = lambda x, y, tx, ty: y <= ty - 0.2
    for cid, m, nets in (("P1_SENSE", "port1", ["PORT1_ISENSE", "PORT1_VSENSE"]), ("P2_SENSE", "port2", ["PORT2_ISENSE", "PORT2_VSENSE"]), ("L_switch_mcu", "switch", ["SL_IMON"])) + ((("L_boost_mcu", "boost", ["SL_VOUT_SENSE"]),) if g.boost else ()):
        w_ = max(0.5, math.ceil((len(nets) * (c5.TRACK + c5.SPACE) + c5.SPACE) * 4 - 1e-9) / 4.0)
        for layer in ("inner2", "bottom"):
            n0 = len(g.L["unrouted"])
            if R(cid, nets[0], layer, 0.02, dict(module=m, net=nets[0]), dict(module="mcu", net=nets[0], ref="U801"), width=w_, quiet=True, end_ok=south, extra=dict(carries=nets),
                 why="sense lane for %s between %s and the MCU's ADC pins, arriving from below" % (", ".join(nets), m)):
                break
            if layer == "inner2":
                del g.L["unrouted"][n0:]
    R("USB", "MCU_USB_CONN_DP", "top", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, gates={"mcu": "parts", "usb": "parts"}, quiet=True,
      extra=dict(ref_layer="inner1", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]), why="USB pair on top over the inner-1 ground from the socket's ESD array to the MCU's series resistors")
    # the I2C_A trunk (the charger's lane above carries it to the MCU): references and humidity sensor join it at the MCU; the bank bar joins it at the charger (lane L_bar_charger, drawn with the charger's lane)
    for cid, m, hub_ in (("L_shared_mcu", "shared", "mcu"), ("L_sht_shared", "sht", "shared")):
        for layer in ("inner2", "bottom"):
            n0 = len(g.L["unrouted"])
            if R(cid, "I2C_A_SCL", layer, 0.02, dict(module=m, net="I2C_A_SCL"), dict(module=hub_, net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]),
                 why="I2C_A between %s and %s" % (m, hub_)):
                break
            if layer == "inner2":
                del g.L["unrouted"][n0:]
    fg.LANE_NAMES.update({("ntc1", "charger"): "TS", ("ntc1", "ts2"): "TS", ("in1", "mcu"): "L_in1_mcu"})
    fg.lanes(g, order=(("ts2", "ntc2"), ("pisig", "conn_pi"), ("bar", "mcu"), ("shared", "mcu"), ("port1", "shared"), ("port1", "mcu"), ("port2", "shared"), ("port2", "mcu"), ("switch", "mcu"), ("boost", "mcu"), ("pisig", "mcu"), ("charger", "mcu"), ("sht", "mcu")))
    fg.fields(g)


def main():
    a = sys.argv[1:]
    W, H = float(a[0]), float(a[1])
    place_only = "--place" in a
    name = a[a.index("--name") + 1] if "--name" in a else None
    folder = os.path.join(fg.ROOT, "out", "tmp", "r11") if (place_only or "--tmp" in a) else None
    t = {}
    if "--wr" in a:      # distance from the hub line (right edge of stage 1 and of the bank bar) to the right end, default 100
        t["wr"] = float(a[a.index("--wr") + 1])
    for k_ in ("strip", "gpi", "my"):
        if "--" + k_ in a:
            t[k_] = float(a[a.index("--" + k_) + 1])
    if "--boost" in a:
        t["boost"] = True
    g = finish(arrange(W, H, name, t), place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    print("wrote", os.path.relpath(f, fg.ROOT))
    return f


if __name__ == "__main__":
    main()
