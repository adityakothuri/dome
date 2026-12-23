#!/usr/bin/env python3
"""Round 9 (30 Nov 2026): arrangements on outline U2 with the underside used (U2b) and the all-on-top comparison (U2_top). Files only, no KiCad.

  .venv/bin/python scripts/floorplan_gen_u2b.py 2s 76 --place         # two-sided, modules + screws + furniture only, to out/tmp/r9 (the depth search)
  .venv/bin/python scripts/floorplan_gen_u2b.py top 84 --place        # everything on top
  .venv/bin/python scripts/floorplan_gen_u2b.py 2s 76 --name U2b      # with buses: state/placement/layout_U2b.json
  .venv/bin/python scripts/floorplan_gen_u2b.py 2s 81 --name U2b_fallback

What is typed here is the ARRANGEMENT (one hand-made arrangement per mode, NOT an optimum). Bus rectangles, via fields, rests, bosses, lid steps come from
scripts/floorplan_gen.py (Gen); limits from scripts/floorplan_pack.py and scripts/pack_checks5.py.

Arrangement (both modes), following CAD_SYNC exchange 40:
  right leg   PV header on the overhang, Pi regulator at the foot, Pi signal cluster beside it, PV protection above the regulator, the soldered dock R pads
              above that, port 1 UPRIGHT from the leg up into the band's right end (the "neck"): dock R lead about 30 mm from its carrier in both shell variants
  band        charger top right; two input stages over the battery headers; bank bar ABOVE the stages (shunt at the charger end); coin cell + slide path at
              the lower edge left of the battery headers; port 2 at the lower left; Starlink switch above it; AudioMoth, button, humidity sensor at the left end
  left leg    dock L header on the overhang, boost upright, service USB-C in the strip below the dock header
  2s          MCU, always-on supply, port references, comparator strip UNDER the band's left half (Yb 0 to 43.9); their test pads relayed to top-side strips
  top         the same four blocks on top above the second stage and the left region"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_gen_u1 as u1  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_U2.json"
LEAD_PAD = u1.LEAD_PAD
TPK = ("TP", "TP2", "PADS4")


def tp_area(mod):
    return sum(q["courtyard_w"] * q["courtyard_l"] for q in MODS[mod]["parts"] if q["kind"] in TPK)


def arrange(mode, H, name=None):
    two = mode == "2s"
    g = fg.Gen(name or ("U2b" if two else "U2_top"), H, "outline U2, %s, band depth %.0f mm, reduced scope, dock R soldered beside the right leg" % ("two-sided (U2b)" if two else "all on top", H),
               dropped=["ui_env", "b13_spares", "conn_spare"], outline_file=OUTLINE)
    g.boss_want = (42.5, 122.5)
    g.mode = mode
    T = g.T
    g.L["variant"] = "U2b" if two else "U2_top"
    st, br, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a"))
    P = g.place
    # ---------------- right leg and the neck
    P("conn_pv", "conn_pv", -15.25, -25.25, rot=180, why="PV header on the right leg's top edge where it overhangs the band, plug pointing up into the bay")
    P("pi", "b10_pi_a", -0.99, -59.15, rot=270, why="Pi regulator at the foot of the right leg: +5V_PI up the leg's inner edge to the Pi harness header")
    P("pisig", "b11_pi_sig", -15.25, -59.25, rot=90, why="Pi harness signal cluster beside the Pi regulator")
    P("pv", "b02_pv", 0.5, -29.75, rot=180, why="PV protection above the Pi regulator, inputs facing the back of the PV header; protected PV leaves on the inner side and runs up the leg's inner strip to the charger")
    # soldered dock R pads: 3 mm from the PV block's box (PV-voltage pads), then port 1
    w = LEAD_PAD["pad"] + 1.0
    pr = (6.0, -9.0, 6.0 + LEAD_PAD["pitch"] + w, -9.0 + w)
    g.reserve("pads_port1", pr, None, "dock R lead soldered here: two plated holes %.1f mm in %.1f mm pads at %.1f mm pitch for %d AWG; hole and pad are MY figures" % (LEAD_PAD["hole"], LEAD_PAD["pad"], LEAD_PAD["pitch"], LEAD_PAD["awg"]))
    yc = round((pr[1] + pr[3]) / 2, 2)
    g.L["lead_pads"] = [dict(port="port1", lead="dock R", xb0=pr[0], yb0=pr[1], xb1=pr[2], yb1=pr[3], plus=[round(pr[2] - w / 2, 2), yc], minus=[round(pr[2] - w / 2 - LEAD_PAD["pitch"], 2), yc], **LEAD_PAD)]
    P("port1", "b04_port", 5.6, -4.5, rot=270, instance="1", why="port 1 upright, from the right leg up into the band's right end: PORT+ end down onto the soldered dock R pads, bank feed in at its top end")
    P("charger", "b01_charger_a", 0.8, T - ch["h"], rot=180, why="charger across the top right of the band: PV in at its right end, output at its lower left corner")
    # ---------------- lower plug stretch
    P("conn_pi", "conn_pi", 27.0, 4.5, why="Pi harness header at the right end of the lower stretch (clear of the Pi post)")
    P("conn_starlink", "conn_starlink", 54.16, 0.0, why="Starlink header")
    P("ntc1", "b03_ntc", 67.6, 7.0, instance="1", why="pack A1 NTC header between the Starlink and battery headers")
    P("ntc2", "b03_ntc", 67.6, 13.9, instance="2", why="pack A2 NTC header (PROVISIONAL J102) above it")
    P("conn_battery", "conn_battery", 76.9, 3.0, instance="1", why="battery A1 header")
    P("conn_battery2", "conn_battery", 88.16, 3.0, instance="2", why="battery A2 header (PROVISIONAL J321)")
    # ---------------- hub: stages over the headers, bank bar above them (shunt end toward the charger output)
    HX, SY = 78.7, 29.4
    P("in1", "b03_in", HX, SY, rot=180, instance="1", why="battery A1 input stage above its header")
    P("in2", "b03_in", HX + st["w"] + 0.3, SY, rot=180, instance="2", why="battery A2 input stage (PROVISIONAL)")
    P("bar", "b03_bar", HX, SY + st["h"] + 0.3, rot=180, why="bank bar above the stages: both bank nodes land on its lane from below, shunt at its right end 4 mm from the charger output lane")
    # ---------------- lower left: coin cell with its slide path, port 2, switch
    P("coin", "ui_coin", 118.72, 0.75, rot=90, why="coin cell clip at the lower edge, its 20 mm slide path between it and the battery headers (lid off: the cell slides out toward the Pi side)")
    P("port2", "b04_port", 136.52, 0.9, rot=180, instance="2", why="port 2 at the lower left, PORT+ end toward the left leg and the dock L header")
    P("switch", "b12_switch", 143.0, 20.6, rot=180, why="Starlink input switch above port 2: load bus in at its right end, output at its left end down the left edge strip into the boost")
    P("audiomoth", "ui_audiomoth", 142.75, 35.4, why="AudioMoth port across the left region above the switch")
    P("button", "ui_button", 161.29, 48.6, why="button header at the left end")
    P("sht", "b15_sht40", 169.6, 63.3, why="humidity sensor on the left short edge above the button header")
    # ---------------- left leg
    P("conn_dockL", "conn_dock", 182.85, -25.25, rot=180, instance="L", why="dock L header on the left leg's top edge where it overhangs the band, plug pointing up")
    P("boost", "b12_boost_a", 147.85, -59.15, rot=270, why="30 V boost upright on the left leg: input at its top end under the switch output")
    if two:
        P("usb", "ui_usb", 136.85, T - 11.8, rot=90, why="service USB-C (vertical, lid off) on top at the top edge above the AudioMoth port (the strip of the left leg beside the boost is 0.2 mm too narrow for it)")
    else:
        P("usb", "ui_usb", 146.8, 55.5, why="service USB-C (vertical, lid off) on top left of the MCU")
    if two:
        P("mcu", "b08_mcu", 138.0, 0.8, rot=270, side="bottom", why="MCU UNDER the band's left end (under port 2 and the switch; 2.2 mm tall; allowed zone Yb 0 to 43.9)")
        P("aon", "b07_aon", 99.2, 0.9, rot=180, side="bottom", why="always-on 3.3 V UNDER the coin cell's slide path (4.5 mm tall)")
        P("ts2", "b01_ts2", 127.5, 0.9, rot=90, side="bottom", why="PROVISIONAL pack A2 comparator strip UNDER the board above the always-on supply")
        P("shared", "b04_shared", 99.2, 20.0, rot=180, side="bottom", why="port references UNDER the board between the always-on supply and the MCU")
        # top-side relay strips for the test pads of the under-board blocks
        a = tp_area("b08_mcu")
        g.tp = [("tp_mcu", "mcu", (114.5, T - 10.5, 114.5 + round(a / 6.0 + 0.26, 1), T - 4.5)), ("tp_shared", "shared", (130.5, T - 4.0, 130.5 + round(tp_area("b04_shared") / 4.0 + 0.26, 1), T)),
                ("tp_aon", "aon", (130.5, T - 8.5, 130.5 + round(tp_area("b07_aon") / 4.0 + 0.26, 1), T - 4.5))]
    else:
        P("mcu", "b08_mcu", 110.2, 55.5, why="MCU on TOP above the second stage, left of the bank bar")
        P("aon", "b07_aon", 78.7, br["h"] + SY + st["h"] + 0.6, rot=180, why="always-on 3.3 V on top ABOVE the bank bar: the only free place 25 mm from the humidity sensor and 3 mm from the charger; this block sets the depth")
        P("shared", "b04_shared", 47.5, 21.0, why="port references on top under the charger, above the Starlink header")
        P("ts2", "b01_ts2", 28.0, 21.0, why="PROVISIONAL pack A2 comparator strip on top under the charger, above the Pi harness header")
        g.tp = []
    return g


KEEP = [(19.5, -30.0, 26.6, 28.5, "inner strip of the right leg: PV_POS and +5V_PI"), (0.3, -13.2, 5.4, 28.5, "right edge strip beside port 1: PV_POS"), (0.3, -13.2, 19.7, -9.3, "PV_POS across the leg above the PV block"),
        (166.0, -6.0, 173.6, 40.0, "left edge strip: SL_VIN, SL_OUT, PORT2"), (132.8, 24.3, 142.6, 62.0, "column right of the switch: load bus on top, port 2 feed under it"),
        (110.0, 55.2, 125.0, 62.2, "above the second stage: stage 2 bank node, load bus"), (75.2, 28.0, 78.6, 60.0, "lane between the charger and stage 1: charger output")]


def finish(g, place_only=False):
    for tid, mid, r in g.tp:
        g.reserve(tid, r, mid, "top-side test / debug pads of the under-board block %s, through-connected (vias)" % mid)
    n0 = len(g.L["reserved"])
    for k, r in enumerate(KEEP):      # bus strips kept free of screw posts while the screws are chosen; removed again below (they are not boxes)
        g.reserve("keep%d" % k, r[:4], None, r[4])
    u1.screws(g)
    del g.L["reserved"][n0:]
    g.furniture()
    refs = [("audiomoth", "J1401"), ("audiomoth", "J1402"), ("port2", "J432"), ("port1", "J402"), ("ntc1", "J101"), ("ntc2", "J102"), ("button", "J1701")]
    g.L["leads"] = []
    for m, r in refs:
        rule = c5.LEAD_RULES[r]
        if rule[1][0] == "point":
            st = list(rule[1][1:])
        else:
            pq = g.find(rule[1][1])
            lp = next((q_ for q_ in g.L.get("lead_pads", []) if q_["port"] == m), None)
            st = [pq[1]["cx"], 0.0] if pq[1] else (list(lp["plus"]) if lp else [0.0, 0.0])
        g.L["leads"].append(dict(module=m, ref=r, what=rule[0], start=st))
    if not place_only:
        buses(g)
    return g


def buses(g):
    P = g.P
    two = P["mcu"].side == "bottom"
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    mb = P["mcu"].box
    g.L["junctions"] = {"PAD_port1": list(g.L["lead_pads"][0]["plus"])}
    if two:
        g.L["junctions"]["MCU_3V3"] = [mb[0] + 12.0, mb[3] + 0.5]
    g.L["junction_note"] = "PAD_* = the + pad of a soldered dock lead; MCU_* / J_* junctions stand at the edge of the MCU's underside box; G_* junctions are the centres of ground via fields"
    R = g.route
    # ---- 1. power
    R("PV_CONN_P", "PV_CONN_P", "top", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"), why="PV + from the header's pin round the back of the header into the fuse")
    R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG"), why="PV - from the header's pin to the reverse-polarity FET")
    R("PV_POS", "PV_POS", "top", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", net="PV_POS", ref="C101"), why="protected PV + across the leg above the PV block, up the right edge strip beside port 1 and into the charger's panel-side corner (C101)")
    pads = [r for r in g.L["reserved"] if r["id"] == "pads_port1"]      # the corridor ends ON the + pad: the pad rectangle is not an obstacle for it (named in `through`)
    g.L["reserved"] = [r for r in g.L["reserved"] if r["id"] != "pads_port1"]
    c = R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", net="P1_PORT", ref="D401"), dict(junction="PAD_port1"), gates={"port1": "parts"}, why="port 1 output onto its soldered lead pad directly below the block")
    g.L["reserved"] += pads
    if c:
        c["through"] = list(c.get("through", [])) + ["pads_port1"]
    R("5V_PI", "+5V_PI", "top", 5.0, dict(module="pi", net="+5V_PI", ref="C1005"), dict(module="conn_pi", net="+5V_PI"), gates={"pi": "parts"}, why="+5V_PI from the regulator's output capacitor up the leg's inner edge past the leg corner onto the header's +5 V pins")
    R("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="in1", net="BATA_P", ref="F301"), gates={"in1": "parts"}, why="battery A1 + from the header's back-row pin up through the strip onto its fuse")
    R("BATA2", "BATA2_P", "top", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"), gates={"in2": "parts"}, why="battery A2 + (PROVISIONAL) from its header up and along the strip onto its fuse")
    R("BANK_A1", "BAT_BANK", "top", 7.0, dict(module="in1", net="BAT_BANK", ref="Q302"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in1": "parts", "bar": "parts"}, why="bank node of stage 1 up onto the bank bar")
    R("BANK_A2", "BAT_BANK", "top", 7.0, dict(module="in2", net="BAT_BANK", ref="Q322"), dict(module="bar", net="BAT_BANK", ref="D301"), gates={"in2": "parts", "bar": "parts"}, why="bank node of stage 2 (PROVISIONAL) up and along onto the bank bar")
    R("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", net="VBAT_SYS", ref="JP101"), dict(module="bar", net="VBAT_SYS", ref="R501"), gates={"bar": "parts"},
      why="charger output from the exit link at the charger's lower left corner up the lane between the charger and stage 1 onto the shunt's system pad")
    R("VLOAD_SL", "VLOAD", "top", 7.5, dict(module="bar", port="VLOAD"), dict(module="switch", port="VLOAD"), why="load bus from the bank bar's load exit on its top edge, along the strip above the bar, over the second stage and down the column right of the switch")
    R("SL_VIN", "SL_VIN", "top", 7.5, dict(module="switch", port="SL_VIN"), dict(module="boost", port="SL_VIN"), why="switch output down the left edge strip into the boost's input end")
    n0 = len(g.L["unrouted"])
    if not R("BAT_BANK_P2", "BAT_BANK", "bottom", 12.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port2", net="BAT_BANK", ref="R431"), same_ok=("BANK_A1", "BANK_A2"), why="bank feed of port 2 on the BOTTOM from the bank bar down the column right of the switch (the top of that column carries the load bus)"):
        del g.L["unrouted"][n0:]
        R("BAT_BANK_P2", "BAT_BANK", "top", 12.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port2", net="BAT_BANK", ref="R431"), gates={"bar": "parts", "port2": "parts"}, same_ok=("BANK_A1", "BANK_A2"), why="bank feed of port 2 on top from the bank bar")
    n0 = len(g.L["unrouted"])
    if not R("BAT_BANK_P1", "BAT_BANK", "bottom", 12.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port1", port="BAT_BANK"), same_ok=("BANK_A1", "BANK_A2", "BAT_BANK_P2"), why="bank feed of port 1 on the BOTTOM from the bank bar under the charger's lower edge to the top end of port 1"):
        del g.L["unrouted"][n0:]
        R("BAT_BANK_P1", "BAT_BANK", "top", 12.0, dict(module="bar", net="BAT_BANK", ref="D301"), dict(module="port1", port="BAT_BANK"), gates={"bar": "parts"}, same_ok=("BANK_A1", "BANK_A2", "BAT_BANK_P2"), why="bank feed of port 1 on top")
    n0 = len(g.L["unrouted"])
    if not R("PORT2", "P2_PORT", "bottom", 12.0, dict(module="port2", port="PORT+ to the dock"), dict(module="conn_dockL", net="P2_PORT"), why="port 2 output on the BOTTOM round the corner of the left leg (the boost's box leaves no 6.25 mm top strip there) onto the dock L pin"):
        del g.L["unrouted"][n0:]
        R("PORT2", "P2_PORT", "top", 12.0, dict(module="port2", port="PORT+ to the dock"), dict(module="conn_dockL", net="P2_PORT"), why="port 2 output on top onto the dock L pin")
    fg.fields(g)
    if "--power" in sys.argv:
        return
    n0 = len(g.L["unrouted"])
    if not R("SL_OUT", "SL_OUT", "inner2", 2.2, dict(module="boost", net="SL_OUT"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"), width=4.0, why="30 V to the Starlink header on inner 2 (4 mm for 2.2 A)"):
        del g.L["unrouted"][n0:]
        R("SL_OUT", "SL_OUT", "bottom", 2.2, dict(module="boost", net="SL_OUT"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"), width=0.75, why="30 V to the Starlink header on the BOTTOM, 0.75 mm: no 4 mm inner-2 strip is free")
    # ---- 2. lanes
    lane = 0.5
    R("USB", "MCU_USB_CONN_DP", "bottom" if two else "top", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, gates={"mcu": "parts", "usb": "parts"}, quiet=True,
      extra=dict(ref_layer="inner2" if two else "inner1", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]), why="USB pair from the socket's ESD array to the MCU's series resistors")
    if two:      # an inner-2 lane may not run over an under-board box: it ends on a junction at the edge of the box and goes down there
        ab = P["aon"].box
        g.L["junctions"].update({"J_AON_PV": [ab[2] - 2.0, ab[3] + 1.0], "J_AON_BAT": [ab[2] - 5.0, ab[3] + 1.0], "J_AON_3V3": [ab[2] + 1.5, ab[3] - 3.0]})
        e_pv, e_bat, e_3v3 = dict(junction="J_AON_PV"), dict(junction="J_AON_BAT"), dict(junction="J_AON_3V3")
    else:
        e_pv, e_bat, e_3v3 = dict(module="aon", net="PV_POS"), dict(module="aon", net="VBAT_SYS"), dict(module="aon", net="+3V3_AON", ref="C707")
    R("AON_PV", "PV_POS", "inner2", 0.15, dict(module="pv", net="PV_POS", ref="D201"), e_pv, width=lane, why="solar leg of the always-on supply")
    R("AON_BAT", "VBAT_SYS", "inner2", 0.15, dict(module="bar", net="VBAT_SYS", ref="TP501"), e_bat, width=lane, why="battery leg of the always-on supply")
    R("3V3_AON", "+3V3_AON", "inner2", 0.15, e_3v3, dict(junction="MCU_3V3") if two else dict(module="mcu", net="+3V3_AON"), width=lane, why="+3V3_AON to the MCU")
    R("5V_AM", "+5V_PI", "inner2", 0.5, dict(module="pi", net="+5V_PI", ref="C1005"), dict(module="audiomoth", net="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm on inner 2 (0.5 A)")
    fg.LANE_CAND = 12
    fg.LANE_NAMES.update({("ntc1", "charger"): "TS", ("ntc1", "ts2"): "TS", ("in1", "mcu"): "L_in1_mcu"})
    fg.lanes(g, order=(("pisig", "conn_pi"), ("pisig", "mcu"), ("ntc1", "charger"), ("ts2", "charger"), ("ntc2", "ts2"), ("charger", "mcu"), ("port1", "mcu"), ("port2", "shared"), ("port2", "mcu"), ("bar", "mcu"), ("port1", "shared")))
    # ---- 2b. the two long inner-2 runs AFTER the lanes (round 9: drawn first they wall the lanes off; drawn last they take what is left, or the bottom)
    n0 = len(g.L["unrouted"])
    if not R("VLOAD_PI", "VLOAD", "inner2", 2.7, dict(module="bar", port="VLOAD"), dict(module="pi", port="VLOAD"), width=5.0, why="load bus to the Pi regulator on the right leg: 5 mm inner-2 shape (layer_count.md)"):
        del g.L["unrouted"][n0:]
        R("VLOAD_PI", "VLOAD", "bottom", 2.7, dict(module="bar", port="VLOAD"), dict(module="pi", port="VLOAD"), width=1.0, why="load bus to the Pi regulator on the BOTTOM, 1.0 mm (0.8 needed): no 5 mm inner-2 strip is free")
    fg.fields(g)
    if "--noret" in sys.argv:
        return
    # ---- 3. ground returns
    r2 = fg.ret2
    r2(g, "BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    r2(g, "BATA2", a=gnd("conn_battery2"), why="battery A2 return into its minus pin")
    for b in ("PV_POS", "PV_CONN_P", "PV_NEG", "VBAT_SYS", "BANK_A1", "BANK_A2", "BAT_BANK_P1", "BAT_BANK_P2", "VLOAD_SL", "SL_VIN", "PORT1"):
        r2(g, b)
    r2(g, "PORT2", b=gnd("conn_dockL"))
    r2(g, "5V_PI", b=gnd("conn_pi"))
    r2(g, "SL_OUT", b=gnd("conn_starlink"))
    r2(g, "VLOAD_PI")
    fg.fields(g)


def main():
    a = sys.argv[1:]
    mode, H = a[0], float(a[1])
    place_only = "--place" in a
    name = a[a.index("--name") + 1] if "--name" in a else None
    folder = os.path.join(fg.ROOT, "out", "tmp", "r9") if (place_only or "--tmp" in a) else None
    g = finish(arrange(mode, H, name), place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    print("wrote", os.path.relpath(f, fg.ROOT))


if __name__ == "__main__":
    main()
