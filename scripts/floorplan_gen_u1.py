#!/usr/bin/env python3
"""Round 7 (30 Nov 2026): arrangements on outline U1 (state/placement/outline_U1.json). Files only, no KiCad.

  .venv/bin/python scripts/floorplan_gen_u1.py i 95            # variant i at band depth 95: writes state/placement/layout_U1_min_i.json
  .venv/bin/python scripts/floorplan_gen_u1.py ii 93 --place   # modules, screws and furniture only (no buses), to out/tmp/r7: the quick depth search
  .venv/bin/python scripts/floorplan_gen_u1.py iii 93 --tmp    # with buses, to out/tmp/r7

Variants (reduced scope: no environment port, no spare outputs):
  i    everything on top. Dock R header on the lower stretch, dock L header on the left short end, PV header on the right short end.
  ii   as i, but no dock headers: both dock leads are soldered to pad pairs on the left leg beside the two port blocks.
  iii  as ii, with the MCU block and the port references UNDER the left leg.
What is typed here is the ARRANGEMENT. Bus rectangles, via fields, rests, bosses, lid steps come from scripts/floorplan_gen.py (Gen), limits from
scripts/floorplan_pack.py and scripts/pack_checks5.py. The arrangement is one hand-made attempt per variant, NOT an optimum: see PACKING.md round 7."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

OUTLINE = "state/placement/outline_U1.json"
MODS = fg.MODS
# soldered dock lead pads (variant ii / iii): 16 AWG. Conductor 1.29 mm (AWG table value, ASSUMPTION: no repo file gives a 16 AWG conductor diameter);
# hole 1.7 mm and pad 3.2 mm are MY figures (hole = conductor + 0.4, annular ring 0.75). Pitch 5.0 mm between the + and - pads.
LEAD_PAD = dict(hole=1.7, pad=3.2, pitch=5.0, awg=16)


def arrange(variant, H, folder=None):
    assert variant in ("i", "ii", "iii")
    real = variant
    if variant == "iii":
        variant = "i"      # iii = i (the pluggable docks) with the MCU block under the left leg
    dropped = ["ui_env", "b13_spares", "conn_spare"] + (["conn_dock"] if variant != "i" else [])
    g = fg.Gen("U1_min_" + real, H, "outline U1, variant %s, band depth %.0f mm (reduced scope)" % (real, H), dropped=dropped, outline_file=OUTLINE)
    g.boss_want = (42.5, 122.5)      # outline_U1.json lid_bosses: centres Xb 47 and 127, 9 wide (80 mm apart: the checker asks 100 to 130)
    T = g.T
    L = g.L
    L["variant"] = real
    st, br, sw, bo, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b12_switch", "b12_boost_a", "b01_charger_a"))
    # ---------------- right block: PV header on the right short end, PV protection above it, charger across the top
    g.place("conn_pv", "conn_pv", 3.0, 2.5, rot=90, why="PV header on the right short end (plug leaves toward Xb < 0), Yb 2.5..17.3 of the 0..18 plug-clear stretch; 2.5 mm up so that the +5V_PI bus can pass between it and the leg corner")
    g.place("pv", "b02_pv", 0.75, 21.5, rot=90, why="PV protection directly above the PV header and under the charger's PV corner. It cannot stand on the right leg: no 3.25 mm strip passes the corner between the PV header and the leg's inner edge")
    g.place("charger", "b01_charger_a", 0.8, T - ch["h"], rot=180, why="charger across the top right, in the band: PV in at its right end, output at its lower left corner")
    g.place("pi", "b10_pi_a", -3.85, -29.85, rot=270, why="Pi regulator at the top of the right leg: +5V_PI leaves at its upper left corner, 20 mm from the Pi header's pins")
    if variant == "i":
        g.place("aon", "b07_aon", -0.3, -49.9, why="always-on 3.3 V on the right leg (0.15 A in and out: lanes only), 3 mm from the Pi regulator")
    # ---------------- lower plug stretch Xb 27..98.5. The Micro-Fit headers (tail length not on file) stand left of the right rail band; a Mini-Fit may stand in it
    # Pi harness header at the right end: there its plug room clears the Pi post (Xb 54..71), and +5V_PI from the right leg reaches it past the leg
    # corner. Its pins then stand in the right rail band (Micro-Fit tail length is not on file: the checker fails it). A dock header at the right end
    # would wall the right leg off: nothing passes in front of a header.
    g.place("conn_pi", "conn_pi", 27.0, 4.5, why="Pi harness header at the right end of the lower stretch, 20 mm from the Pi regulator on the right leg")
    if variant == "i":
        g.place("conn_dockR", "conn_dock", 54.16, 3.0, instance="R", why="dock R header left of the Pi harness header")
    g.place("conn_starlink", "conn_starlink", 61.56, 0.0, why="Starlink header on the lower stretch")
    g.place("conn_battery", "conn_battery", 76.9, 3.0, instance="1", why="battery A1 header")
    g.place("conn_battery2", "conn_battery", 88.16, 3.0, instance="2", why="battery A2 header (PROVISIONAL J321), 1 mm from A1; ends at Xb 98.42")
    if variant == "i":
        g.place("pisig", "b11_pi_sig", -15.2, -25.0, rot=90, why="Pi harness signal cluster upright on the right leg beside the Pi regulator (lanes to the header on inner 2)")
    else:
        g.place("pisig", "b11_pi_sig", 63.0, 20.95, rot=90, why="Pi harness signal cluster upright under the charger, left of the Pi harness header (outside the rail band: it holds a through-hole jumper)")
    # ---------------- hub: two input stages over the headers, bank bar above them, Starlink switch above the bar
    HX = 78.7      # 3.56 mm lane between the charger (Xb 75.14) and the hub for the charger output (3.5 mm)
    SY = 29.4      # 3.9 mm strip over the header tops (Yb 25.5..29.4): the second battery lead jogs in it on top
    g.place("in1", "b03_in", HX, SY, rot=180, instance="1", why="battery A1 input stage above its header")
    g.place("in2", "b03_in", HX + st["w"] + 0.3, SY, rot=180, instance="2", why="battery A2 input stage (PROVISIONAL) beside the first")
    BY = SY + st["h"] + 0.3
    g.place("bar", "b03_bar", HX, BY, rot=180, why="bank bar above the stages: both bank nodes land on its lane from below, shunt at its right end toward the charger output")
    bar_top = BY + br["h"]
    g.place("switch", "b12_switch", 83.7, bar_top + 3.6, rot=180, why="Starlink input switch directly above the bank bar's load exit")
    g.place("boost", "b12_boost_a", 116.9, T - bo["h"], rot=180, why="30 V boost across the top left: input at its right end beside the switch")
    g.place("ntc1", "b03_ntc", 98.8, 0.8, instance="1", why="pack A1 NTC header left of the battery headers")
    g.place("ntc2", "b03_ntc", 98.8, 7.65, instance="2", why="pack A2 NTC header (PROVISIONAL J102) above it")
    # ---------------- ports, MCU, small blocks
    if variant == "i":
        g.place("port1", "b04_port", 42.2, 25.6, instance="1", why="port 1 in the free zone under the charger above the dock R header: bank feed in at its left end beside the charger output, PORT+ out at its right end and round to the dock pin")
        g.place("conn_dockL", "conn_dock", 148.75, 13.6, rot=270, instance="L", why="dock L header on the left short end, Yb 13.6..20.0 of the 0..20 stretch")
        g.place("port2", "b04_port", 142.5, 20.3, rot=270, instance="2", why="port 2 upright above the dock L header: bank feed in at its top, PORT+ out at its foot onto the header's pin")
        g.place("shared", "b04_shared", -14.0, -59.2, why="port references at the foot of the right leg")
        g.place("button", "ui_button", 161.2, 20.3, why="button header at the left end")
        g.place("audiomoth", "ui_audiomoth", 158.7, -13.7, why="AudioMoth port across the top of the left leg")
        g.place("coin", "ui_coin", 148.0, -31.3, why="coin cell clip on the left leg, its 20 mm slide path below it on the leg")
        g.place("ts2", "b01_ts2", 156.0, -59.1, why="PROVISIONAL pack A2 comparator strip at the foot of the left leg: no free place beside the charger at this depth (its TS pin is on the charger's top edge); lanes only")
        if real == "i":
            g.place("mcu", "b08_mcu", 105.9, 0.8, why="MCU on TOP at the lower edge left of the battery headers (variant i: nothing under the board)")
            g.place("usb", "ui_usb", 177.2, -38.5, why="service USB-C on the left leg beside the coin cell")
        else:
            g.place("mcu", "b08_mcu", 163.9, -59.2, rot=90, side="bottom", why="MCU UNDER the left leg (10 mm clear there; 2.2 mm tall), upright along the outer edge so that the foot screw at the inner corner keeps its post; nothing on that leg carries over 1 A")
            g.place("usb", "ui_usb", 110.0, 0.8, why="service USB-C at the lower edge left of the battery headers (the MCU's place in variant i)")
    else:
        g.place("port2", "b04_port", 154.75, -19.2, rot=180, instance="2", why="port 2 at the top of the left leg: bank feed in at its right end from the feed lane along the leg's inner edge, PORT+ out at its left end onto the soldered lead pads under it")
        g.place("port1", "b04_port", 154.75, -43.4, rot=180, instance="1", why="port 1 under it on the left leg, same way; its feed runs in the same lane on the other outer layer")
        g.place("aon", "b07_aon", 107.0, 0.8, rot=90, why="always-on 3.3 V at the lower edge left of the NTC headers")
        g.place("mcu", "b08_mcu", -13.5, -59.2, why="MCU on TOP at the foot of the right leg (lanes only pass the leg corner)")
        g.place("shared", "b04_shared", 36.0, 29.0, why="port references in the free zone under the charger")
        g.place("ts2", "b01_ts2", 36.0, 38.3, why="PROVISIONAL pack A2 comparator strip in the free zone under the charger (its TS pin is on the charger's top edge: lanes of about 50 mm)")
        g.place("button", "ui_button", 161.2, 31.6, why="button header at the left end")
        g.place("audiomoth", "ui_audiomoth", 160.3, 0.8, rot=90, why="AudioMoth port at the lower left end of the band")
        g.place("coin", "ui_coin", 124.7, 21.0, why="coin cell clip left of the second stage, its 20 mm slide path below it down to the lower edge")
        g.place("usb", "ui_usb", 150.0, -59.2, rot=90, why="service USB-C at the foot of the left leg")
    g.place("sht", "b15_sht40", 169.6, 56.5, why="humidity sensor on the left short edge, 5 mm above the vent")
    return g


def screws(g):
    """Screws offered by the enclosure (outline_U1.json screws_offered), moved where parts stand; posts added where the 45 mm reach asks."""
    H = g.H
    tp, bp = g.parts("top"), g.parts("bottom")
    off = [(-12.5, -56.5), (23.5, -56.5), (150.5, -56.5), (186.5, -56.5), (3.5, 22.0), (170.5, 22.0), (3.5, H - 3.5), (87.0, H - 3.5), (170.5, H - 3.5)]

    def free(x, y):
        if not g.O.rect_inside((x - 3.25, y - 3.25, x + 3.25, y + 3.25), 0.0):
            return False
        if any(fp.pt_rect(x, y, q["r"]) < 3.25 + 0.1 for _, q in tp) or any(fp.pt_rect(x, y, q["r"]) < 3.5 + 0.1 for _, q in bp):
            return False
        if any(p.side == "bottom" and fp.pt_rect(x, y, p.box) < 3.5 + c5.POST_CLR + 0.05 for p in g.P.values()):
            return False
        if any(fp.pt_rect(x, y, (r["xb0"], r["yb0"], r["xb1"], r["yb1"])) < 3.25 + 0.05 for r in g.L["reserved"]):
            return False
        if any(fp.SLIDE in k["what"] and fp.pt_rect(x, y, k["r"]) < 3.25 + 0.1 for p in g.P.values() for k in p.keep):
            return False      # not in the coin cell's slide path
        hv = fp.intent()["v"]
        if any(hv.get(d["net"], 0) > fp.HV_V and fp.pt_rect(x, y, d["r"]) < c5.SCREW_HEAD_R + c5.HV_METAL for p, q in tp for d in q["pads"]):
            return False
        return all(math.hypot(x - s["xb"], y - s["yb"]) > 8.0 for s in g.L["screws"])

    def near(x0, y0, rad=12.0):
        best = None
        n = int(rad / 0.5)
        for iy in range(-n, n + 1):
            for ix in range(-n, n + 1):
                x, y = x0 + ix * 0.5, y0 + iy * 0.5
                d = math.hypot(x - x0, y - y0)
                if d <= rad and (best is None or d < best[0]) and free(x, y):
                    best = (d, x, y)
        return best
    for k, (x, y) in enumerate(off):
        b = near(x, y)
        if b:
            g.screw("H%d" % (k + 1), b[1], b[2], (x, y), "offered position" if b[0] < 0.01 else "offered (%.1f, %.1f), MOVED %.1f mm to a free place" % (x, y, b[0]))
        else:
            g.L["notes"].append("offered screw (%.1f, %.1f): NO free place within 12 mm" % (x, y))
    # posts for the reach rule: add the free point that covers the worst board point, until the furthest point is within 45 mm
    n = n_off = len(g.L["screws"])      # added posts are P1, P2 ...: the offered screws keep H1 to H9 (a number is skipped where no free place was found)
    for _ in range(8):
        far, where = 0.0, None
        bb = g.O.bbox
        for yy in range(int(math.floor(bb[1])), int(math.ceil(bb[3])) + 1):
            for xx in range(int(math.floor(bb[0])), int(math.ceil(bb[2])) + 1):
                if not any(q_[0] - 1e-9 <= xx <= q_[2] + 1e-9 and q_[1] - 1e-9 <= yy <= q_[3] + 1e-9 for q_ in g.O.rects):
                    continue
                d = min(math.hypot(xx - s["xb"], yy - s["yb"]) for s in g.L["screws"]) if g.L["screws"] else 999
                if d > far:
                    far, where = d, (xx, yy)
        if far <= fp.SCREW_REACH - 0.5:
            break
        # a post between the worst point and the middle of the board
        b = near(where[0], where[1], 38.0)      # the free place nearest to the worst point
        if not b:
            g.L["notes"].append("reach: no free place for a post near (%.0f, %.0f)" % where)
            break
        n += 1
        g.screw("P%d" % (n - n_off), b[1], b[2], (b[1], b[2]), "ADDED post for the 45 mm reach rule (worst point was (%.0f, %.0f) at %.1f mm)" % (where[0], where[1], far))


def lead_pads(g):
    """Variant ii / iii: soldered dock lead pads on the left leg under each port block, at its PORT+ end (reserved rectangles; the pads are not parts of the netlist)."""
    out = []
    w = LEAD_PAD["pad"] + 1.0
    for pid, name in (("port2", "dock L"), ("port1", "dock R")):
        if (pid == "port2" and "conn_dockL" in g.P) or (pid == "port1" and "conn_dockR" in g.P):
            continue      # that dock plugs in
        p = g.P[pid]
        pp = p.port("PORT+ to the dock")
        x1 = min(p.box[2], pp["bx"])
        r = (round(x1 - LEAD_PAD["pitch"] - w, 2), round(p.box[1] - 0.4 - w, 2), round(x1, 2), round(p.box[1] - 0.4, 2))
        if not g.O.rect_inside(r, 0.75):      # no board under the port: the pads go above it, starting at its PORT+ end
            x0 = max(p.box[0], pp["bx"]) if pp["bx"] < (p.box[0] + p.box[2]) / 2 else min(p.box[2], pp["bx"]) - LEAD_PAD["pitch"] - w
            r = (round(x0 + 0.1, 2), round(p.box[3] + 0.4, 2), round(x0 + 0.1 + LEAD_PAD["pitch"] + w, 2), round(p.box[3] + 0.4 + w, 2))
        g.reserve("pads_" + pid, r, None, "%s lead soldered here: two plated holes %.1f mm in %.1f mm pads at %.1f mm pitch for %d AWG (+ pad at the port's PORT+ end); hole and pad are MY figures" % (name, LEAD_PAD["hole"], LEAD_PAD["pad"], LEAD_PAD["pitch"], LEAD_PAD["awg"]))
        yc = round((r[1] + r[3]) / 2, 2)
        out.append(dict(port=pid, lead=name, xb0=r[0], yb0=r[1], xb1=r[2], yb1=r[3], plus=[round(r[2] - w / 2, 2), yc], minus=[round(r[2] - w / 2 - LEAD_PAD["pitch"], 2), yc], **LEAD_PAD))
    g.L["lead_pads"] = out


def finish(g, variant, place_only=False):
    screws(g)
    if "conn_dockR" not in g.P:
        lead_pads(g)
    if any(p.side == "bottom" and p.id == "mcu" for p in g.P.values()):
        m = g.P["mcu"].box
        g.reserve("tp_mcu", getattr(g, "tp_box", None) or (m[0] + 7.1, m[1] + 7.2, m[0] + 24.6, m[1] + 12.95), "mcu", "top-side test pads and SWD pads of the MCU, through-connected; on the top of the leg's foot over the MCU block, beside the comparator strip")
    g.furniture()
    refs = [("audiomoth", "J1401"), ("audiomoth", "J1402"), ("port2", "J432"), ("port1", "J402"), ("in1", "J101"), ("in2", "J102"), ("button", "J1701")]
    g.L["leads"] = []
    for m, r in refs:
        rule = c5.LEAD_RULES[r]
        if rule[1][0] == "point":
            st = list(rule[1][1:])
        else:
            pq = g.find(rule[1][1])
            lp = next((q_ for q_ in g.L.get("lead_pads", []) if q_["port"] == m), None)
            st = [pq[1]["cx"], 0.0] if pq[1] else (list(lp["plus"]) if lp else [0.0, 0.0])      # soldered lead: it arrives at its pads
        g.L["leads"].append(dict(module=m, ref=r, what=rule[0], start=st))
    if not place_only:
        buses(g, variant)
    return g


def buses(g, variant):
    P = g.P
    variant = "i" if "conn_dockR" in P else "ii"
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    mb = P["mcu"].box
    under = P["mcu"].side == "bottom"
    g.L["junctions"] = {}
    if under:
        g.L["junctions"]["MCU_3V3"] = [mb[0] + 18.0, mb[3] + 0.4]
    g.L["junction_note"] = "MCU_* / J_* junctions stand at the edge of the MCU's underside box; G_* junctions are the centres of ground via fields"
    R = g.route
    # ---- 1. power on the outer layers
    R("PV_CONN_P", "PV_CONN_P", "top", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"), why="PV + from the header's pin round the back of the header up into the fuse")
    R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG"), why="PV - from the header's pin up to the reverse-polarity FET")
    R("PV_POS", "PV_POS", "top", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", port="PV_POS"), why="protected PV + straight up into the charger's panel-side corner")
    R("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="in1", net="BATA_P", ref="F301"), gates={"in1": "parts"}, why="battery A1 + from the header's back-row pin up through the strip onto its fuse")
    R("BATA2", "BATA2_P", "top", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"), gates={"in2": "parts"}, why="battery A2 + (PROVISIONAL) from its header up and along the strip onto its fuse")
    R("BANK_A1", "BAT_BANK", "top", 7.0, dict(module="in1", net="BAT_BANK", ref="Q302"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in1": "parts", "bar": "parts"}, why="bank node of stage 1 up onto the bank bar")
    R("BANK_A2", "BAT_BANK", "top", 7.0, dict(module="in2", net="BAT_BANK", ref="Q322"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in2": "parts", "bar": "parts"}, same_ok=("BANK_A1",), why="bank node of stage 2 (PROVISIONAL) up and along onto the bank bar")
    R("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", net="VBAT_SYS", ref="JP101"), dict(module="bar", net="VBAT_SYS", ref="R501"), gates={"bar": "parts"},
      why="charger output from the exit link at the charger's lower left corner up the lane between the charger and stage 1 onto the shunt's system pad")
    R("BAT_BANK_P1", "BAT_BANK", "bottom", 12.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port1", port="BAT_BANK"), same_ok=("BANK_A1", "BANK_A2"), why="bank feed of port 1 on the bottom from the bank bar")
    R("BAT_BANK_P2", "BAT_BANK", "top", 6.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port2", port="BAT_BANK"), width=3.25, gates={"bar": "parts"}, same_ok=("BANK_A1", "BANK_A2"), extra=dict(doubled_with="BAT_BANK_P2_B"),
      why="bank feed of port 2, TOP copy, 3.25 mm (half of 12 A): along the bank bar's lane and on to the port")
    R("BAT_BANK_P2_B", "BAT_BANK", "bottom", 6.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port2", port="BAT_BANK"), width=3.25, same_ok=("BAT_BANK_P1",), extra=dict(doubled_with="BAT_BANK_P2"), why="bank feed of port 2, BOTTOM copy, the other half of the 12 A")
    if variant == "i":
        n0 = len(g.L["unrouted"])
        if not R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", port="PORT+ to the dock"), dict(module="conn_dockR", net="P1_PORT"), why="port 1 output on top round the right end of the port block and under it onto the dock R pin"):
            del g.L["unrouted"][n0:]
            R("PORT1", "P1_PORT", "top", 6.0, dict(module="port1", port="PORT+ to the dock"), dict(module="conn_dockR", net="P1_PORT"), width=3.25, extra=dict(doubled_with="PORT1_B"), why="port 1 output, TOP copy, 3.25 mm (half of 12 A): round the right end of the port block onto the dock R pin")
            R("PORT1_B", "P1_PORT", "bottom", 6.0, dict(module="port1", port="PORT+ to the dock"), dict(module="conn_dockR", net="P1_PORT"), width=3.25, extra=dict(doubled_with="PORT1"), why="port 1 output, BOTTOM copy, the other half")
        R("PORT2", "P2_PORT", "top", 12.0, dict(module="port2", port="PORT+ to the dock"), dict(module="conn_dockL", net="P2_PORT"), why="port 2 output down onto the dock L pin")
    else:
        for cid, pid, net in (("PORT1", "port1", "P1_PORT"), ("PORT2", "port2", "P2_PORT")):
            lp = next(q for q in g.L["lead_pads"] if q["port"] == pid)
            g.L["junctions"]["PAD_" + pid] = lp["plus"]
            R(cid, net, "top", 12.0, dict(module=pid, port="PORT+ to the dock"), dict(junction="PAD_" + pid), why="port output onto its soldered lead pad (through-hole) beside the block")
    R("VLOAD_SL", "VLOAD", "top", 7.5, dict(module="bar", net="VLOAD", ref="Q602"), dict(module="switch", port="VLOAD"), gates={"bar": "parts"}, why="load bus from the bank bar's load exit up into the Starlink input switch")
    R("SL_VIN", "SL_VIN", "top", 7.5, dict(module="switch", port="SL_VIN"), dict(module="boost", port="SL_VIN"), why="switch output into the boost's input end")
    R("5V_PI", "+5V_PI", "top", 5.0, dict(module="pi", port="+5V_PI"), dict(module="conn_pi", net="+5V_PI"), why="+5V_PI from the regulator on the right leg past the leg corner onto the header's +5 V pins")
    fg.fields(g)
    n0 = len(g.L["unrouted"])
    if not R("SL_OUT", "SL_OUT", "inner2", 2.2, dict(module="boost", net="SL_OUT"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"), width=4.0, why="30 V to the Starlink header on inner 2 (4 mm for 2.2 A)"):
        del g.L["unrouted"][n0:]
        R("SL_OUT", "SL_OUT", "bottom", 2.2, dict(module="boost", net="SL_OUT"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"), width=0.75, why="30 V to the Starlink header on the BOTTOM, 0.75 mm: no 4 mm inner-2 strip is free")
    n0 = len(g.L["unrouted"])
    if not R("VLOAD_PI", "VLOAD", "inner2", 2.7, dict(module="bar", net="VLOAD"), dict(module="pi", port="VLOAD"), width=5.0, why="load bus to the Pi regulator on the right leg: 5 mm inner-2 shape (layer_count.md)"):
        del g.L["unrouted"][n0:]
        R("VLOAD_PI", "VLOAD", "bottom", 2.7, dict(module="bar", net="VLOAD"), dict(module="pi", port="VLOAD"), width=1.0, why="load bus to the Pi regulator on the BOTTOM, 1.0 mm (0.8 needed): no 5 mm inner-2 strip is free")
    fg.fields(g)
    # ---- 2. lanes
    lane = 0.5
    n0 = len(g.L["unrouted"])
    if not under and not R("USB", "MCU_USB_CONN_DP", "top", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, gates={"mcu": "parts", "usb": "parts"}, quiet=True,
                           extra=dict(ref_layer="inner1", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]), why="USB pair on top over inner 1 from the socket's ESD array to the MCU's series resistors"):
        del g.L["unrouted"][n0:]
        under = True      # no top strip: the pair goes to the bottom next to inner 2
    if under:
      R("USB", "MCU_USB_CONN_DP", "bottom", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, gates={"mcu": "parts", "usb": "parts"}, quiet=True,
        extra=dict(ref_layer="inner2", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]), why="USB pair on the BOTTOM next to inner 2 from vias at the socket's ESD array to the MCU's series resistors")
    under = P["mcu"].side == "bottom"
    R("AON_PV", "PV_POS", "inner2", 0.15, dict(module="pv", net="PV_POS", ref="D201"), dict(module="aon", net="PV_POS"), width=lane, why="solar leg of the always-on supply")
    R("AON_BAT", "VBAT_SYS", "inner2", 0.15, dict(module="bar", net="VBAT_SYS", ref="TP501"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply")
    R("3V3_AON", "+3V3_AON", "inner2", 0.15, dict(module="aon", net="+3V3_AON", ref="C707"), dict(junction="MCU_3V3") if under else dict(module="mcu", net="+3V3_AON"), width=lane, why="+3V3_AON to the MCU")
    R("5V_AM", "+5V_PI", "inner2", 0.5, dict(module="pi", net="+5V_PI", ref="C1005"), dict(module="audiomoth", port="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm on inner 2 (0.5 A)")
    fg.LANE_CAND = 4      # run time: each try is a maze search over the whole U (variant iii took over 15 minutes at 30)
    fg.LANE_NAMES.update({("in1", "charger"): "TS", ("in1", "ts2"): "TS", ("in1", "mcu"): "L_in1_mcu"})
    fg.lanes(g, order=(("pisig", "conn_pi"), ("pisig", "mcu"), ("in1", "charger"), ("ts2", "charger"), ("in2", "ts2"), ("charger", "mcu"), ("port1", "mcu"), ("port2", "shared"), ("port2", "mcu"), ("bar", "mcu"), ("port1", "shared")))
    # ---- 3. ground returns
    r2 = fg.ret2
    r2(g, "BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    r2(g, "BATA2", a=gnd("conn_battery2"), why="battery A2 return into its minus pin")
    for b in ("PV_POS", "PV_CONN_P", "PV_NEG", "VBAT_SYS", "BANK_A1", "BANK_A2", "BAT_BANK_P1", "VLOAD_SL", "SL_VIN"):
        r2(g, b)
    r2(g, ["BAT_BANK_P2", "BAT_BANK_P2_B"], amps=12.0)
    if variant == "i":
        r2(g, ["PORT1", "PORT1_B"] if any(c_["id"] == "PORT1_B" for c_ in g.L["corridors"]) else "PORT1", b=gnd("conn_dockR"), amps=12.0)
        r2(g, "PORT2", b=gnd("conn_dockL"))
    else:
        r2(g, "PORT1")
        r2(g, "PORT2")
    r2(g, "5V_PI", b=gnd("conn_pi"))
    r2(g, "SL_OUT", b=gnd("conn_starlink"))
    r2(g, "VLOAD_PI")
    fg.fields(g)


def main():
    a = sys.argv[1:]
    variant, H = a[0], float(a[1])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r7") if (place_only or "--tmp" in a) else None
    g = finish(arrange(variant, H), variant, place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    print("wrote", os.path.relpath(f, fg.ROOT))


if __name__ == "__main__":
    main()
