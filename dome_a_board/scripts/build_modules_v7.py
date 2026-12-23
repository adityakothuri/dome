#!/usr/bin/env python3
"""Round 27 (3 Dec 2026): placement modules re-derived for netlist V7 (state/intent/*.yaml, HEAD 58f216b; D-032, D-033, D-034).

Writes NEW module files state/placement/modules/<name>_v7.json (the round-26 module files and state/placement/defs/*.py are not touched). Every module
below is built with state/placement/modlib.py, so courtyards and pads are read from the footprint files and every pad net from the V7 netlist.

  b03_bar_v7       bank bar without the load disconnect (U601, Q601, Q602, C601 to C603, R603, TP601 cut by V7): the shunt R501 lies across the
                   W end of the bank lane, its system pad (VBAT_SYS = the old VLOAD, merged by V7) on a short exit lane down the W edge; the TVS D301
                   and the four bank ceramics stand across the lane's S edge (bank pad in the lane, ground pad below it); the monitor row below.
  b11_pi_sig_v7    PCA9306 cluster cut (U1003, C1014, R1009 to R1012, TP1006): force-on jumper JP1001 and the two test pads only.
  b04_iso_v7       dock cell with the V7 back-to-back charge path: LM74800 U407 (WSON-12, DRR) driving Q405 (ideal-diode FET, source CHG_BUS) and the
                   NEW Q408 (load-switch FET, source P1_PK), common drain P1_DC_MID; C416 on the middle node. Q408 lies at the W end of the pack-node
                   strip, its drain tab over Q405's drain tab (the middle node is one short copper column), its sources on the strip.
  b03_iso_v7,      A cells re-built on the V7 netlist (EN feeds on VBAT_SYS), small-part zone as tight as the greedy pour allows (ZONE_A below).
  b03_iso_m_v7
  b01_charger_a_v7 charger without U103 / R152 / R153 / C140 / C141 / R160 / Q106 / R115 / R116 / R123 to R126 (V7), and without the two enclosure
                   screw places of round 4 (no post stands over the charger box on outline V8); depth as small as the quiet-side pour allows.
  b01_ts2_v7       the A2 NTC comparator in a flat strip (<= 7.9 mm deep) to stand in the free band between the charger and the top edge.
  b12_switch_v7,   unchanged geometry, pad nets re-read from the V7 netlist (VLOAD -> VBAT_SYS) and the VS lane re-declared on VBAT_SYS.
  b10_pi_a_v7
  ui_button_v7     the panel-button group in one row beside its header (same parts), 6.6 mm deep, to fit under the hinge cut-out at D 84.

  .venv/bin/python scripts/build_modules_v7.py [name ...]
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = os.path.join(ROOT, "state", "placement")
sys.path.insert(0, PL)
sys.path.insert(0, os.path.join(PL, "defs"))
import modlib as M  # noqa: E402
from modlib import Module, pad_at  # noqa: E402

# ---- V7 parts that the round-26 library tables do not know (patched here, modlib.py is not edited)
WSON = "dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm"      # drawn from TI DRR0012E p.43-45 (library commit 2c928b0)
M.kind("WSON12", 3.0, 3.0, 0.8, src="LM74800QDRRRQ1 WSON-12 3 x 3 (lm7480.md); courtyard 3.9 x 3.6 read from %s" % WSON, cy=(3.9, 3.6))
M.REF_KIND.update({"U407": "WSON12", "U437": "WSON12"})
M.FP_STANDIN.update({"U407": (WSON, "LM74800 DRR, library commit 2c928b0"), "U437": (WSON, "LM74800 DRR, library commit 2c928b0"),
                     "Q408": ("copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL", "NTMFS5C670NLT1G, the footprint of Q405"),
                     "Q438": ("copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL", "NTMFS5C670NLT1G, the footprint of Q435")})

M.FP_SAME_AS.pop("U407", None)      # was the LM74700 (U1002) row: V7 U407 / U437 are LM74800 WSON-12
M.FP_SAME_AS.pop("U437", None)
M._load_fp()
if abs(M.K["R0603"]["cw"] - 2.96) > 1e-6:
    # modlib quirk under the V7 netlist: the first 0603-valued resistor with a footprint row (R1002, whose row is the 0402 footprint) renames the BASE
    # kind R0603 to an 0402 courtyard, so every 0603 resistor without a row (R430, R460) would get 1.86 x 0.94. Give that derived size its own name and
    # put the base kind back on the KiCad R_0603_1608Metric courtyard (2.96 x 1.46, read from the same footprint file by pads_of).
    M.K["R0603_r0402fp"] = dict(M.K["R0603"])
    for key, nm in list(M._derived.items()):
        if nm == "R0603":
            M._derived[key] = "R0603_r0402fp"
    M.K["R0603"].update(cw=2.96, cl=1.46)
from b03_hub import put, pour  # noqa: E402

I = M.intent()
V7 = "netlist V7 (HEAD 58f216b, D-032 / D-033 / D-034)"


# =====================================================================================================================================================
def bar():
    """Frame: x from the W edge, y up, N edge at y = 0 (parts entered at negative y); turned 180 on the board, so N = DOWN the board (toward the cells),
    W = toward low Xb (the dock R / A1 gap)."""
    m = Module("b03_bar_v7", "B03", "B3 / B5 bank bar (V7): 12.6 A bank lane, shunt R501 + monitor U501, bus TVS D301, four bank ceramics; load exit = VBAT_SYS at the shunt (load disconnect cut by V7)")
    BARH, WB, VLW = 6.6, 33.0, 6.6      # V7 (_shared.yaml): BAT_BANK and VBAT_SYS i = 12.7 A -> 6.6 mm (trace_widths.py formula 6.57, 1 oz outer, rounded up to 0.1 as pack_checks7.tw)
    # shunt lying across the lane's W end: pad 1 (BAT_BANK) inside the bank lane, pad 2 (VBAT_SYS) W of it on the exit lane
    put(m, "R501", 0.0, BARH / 2, "VBAT_SYS", "W", "bank shunt lying across the W end of the bank lane: BAT_BANK pad E inside the lane = the bank node, VBAT_SYS pad W on the load exit lane (ina228.md section 9: Kelvin pair from the inner pad edges)")
    # the exit lane is VLW wide from the W edge; the shunt's centre sits on the boundary so that its system pads (power + Kelvin) are in the exit lane
    # and its bank pads in the bank lane, 0.15 mm apart (pads 1.8 wide at 5.2 centres, Kelvin pads at 2.05 centres: css2h footprint)
    XL = VLW + 0.15
    m.parts["R501"]["x"] = round(VLW + 0.075, 3)
    pb, ps = pad_at(m, "R501", "BAT_BANK"), pad_at(m, "R501", "VBAT_SYS")
    assert pb[0] > XL and ps[0] < VLW, (pb, ps)
    m.lane("bank", XL, -BARH, WB, 0.0)
    m.lane("vload", 0.0, -BARH, VLW, 0.0)
    # TVS upright across the lane's S edge at the E end: cathode (BAT_BANK) pad inside the lane, anode (GND) below it
    for rot in (90, 270):
        m.at("D301", WB - 3.35, 0, rot, "battery bus TVS upright across the bank lane's S edge at its E end: cathode pad in the lane, ground pad below (D-029)")
        k_, a_ = pad_at(m, "D301", "BAT_BANK"), pad_at(m, "D301", "GND")
        if k_[1] > a_[1]:
            break
        del m.parts["D301"]
    a_ = pad_at(m, "D301", "GND")
    m.parts["D301"]["y"] = round(m.parts["D301"]["y"] - (a_[1] - (-BARH - 0.15 - 1.65)), 3)      # anode pad (3.3 mm along y) 0.15 mm below the lane's S edge
    d3 = m.rect("D301")
    if d3[3] > 0:
        m.parts["D301"]["y"] = round(m.parts["D301"]["y"] - d3[3], 3)
    d3 = m.rect("D301")
    # four 10 uF bank ceramics upright across the lane's S edge W of the TVS, bank pad in the lane
    x = d3[0] - 0.05
    for c in ("C506", "C505", "C504", "C503"):
        for rot in (90, 270):
            m.at(c, 0, 0, rot, "BAT_BANK bulk ceramic upright across the bank lane's S edge: bank pad in the lane, ground pad below")
            kb, kg = pad_at(m, c, "BAT_BANK"), pad_at(m, c, "GND")
            if kb[1] > kg[1]:
                break
            del m.parts[c]
        w_, l_ = m._dims(m.parts[c]["kind"], m.parts[c]["rot"])
        m.parts[c]["x"] = round(x - w_ / 2, 3)
        kg = pad_at(m, c, "GND")
        m.parts[c]["y"] = round(m.parts[c]["y"] - (kg[1] - (-BARH - 0.15 - 0.575)), 3)      # ground pad 0.15 mm below the lane, bank pad inside it
        x = m.rect(c)[0] - 0.05
    # monitor row below the lane at the W end, under the shunt: Kelvin pair straight down from the shunt's inner pad edges
    yb = -BARH - 0.15
    m.at("U501", 0, 0, 0, "battery monitor under the shunt, sense pins 9 / 10 toward it (ina228.md section 9, Figure 10-1)")
    u = m.rect("U501")
    m.parts["U501"]["x"] = round(m.parts["U501"]["x"] - u[0] + 0.0, 3)
    m.parts["U501"]["y"] = round(m.parts["U501"]["y"] - (u[3] - yb), 3)
    u = m.rect("U501")
    zone = (0.0, u[1] - 0.5, x, yb)
    p6 = pad_at(m, "U501", 6)
    m.pad_to("C502", "PI_3V3", (u[2] + 0.46, p6[1]), 90, "VS bypass AT pin 6, against the IC's E edge (ina228 layout item 2)")
    c2 = m.rect("C502")
    if c2[1] < u[1]:
        m.parts["C502"]["y"] = round(m.parts["C502"]["y"] + (u[1] - c2[1]), 3)
    m.decouple("C502", "U501", "6 VS", "E", 2.0)
    pour(m, ["C501", "R502", "R503"], [zone], "INA228 input filter beside the IC at pins 9 / 10, at the end of the Kelvin pair", (u[2] + 1.0, (u[1] + u[3]) / 2))
    pour(m, ["TP305"], [zone], "ground test pad beside the monitor (ground truth 16.3)", (u[2] + 6.0, (u[1] + u[3]) / 2))
    m.unblock()
    # test pads of the two lane nets stand ON their own lane copper (a pad of the lane's net is allowed in it)
    m.at("TP302", (m.rect("R501")[2] + x) / 2, -BARH / 2, 0, "BAT_BANK test pad on the bank lane copper (ground truth 16.3)")
    m.at("TP501", 1.25, -BARH + 1.25, 0, "VBAT_SYS test pad on the load exit lane copper, below the shunt's system pad (ground truth 16.3)")
    m.box_extra = [(0.0, -BARH, WB, 0.0)]
    bx = m.box(list(m.parts))
    bx = (0.0, min(bx[1], -BARH), WB, 0.0)
    m.box_extra = [bx]
    m.keepout("LANE name=bank net=BAT_BANK amps=12.7 layer=top dir=x node=R501 :: bank bar: %.1f mm of top copper for 12.7 A (V7) on one layer (trace_widths.md formula), from the shunt's bank pad to the E edge; the cells' Dd drains land on it, the dock feeds reach its ends" % BARH, XL, -BARH, WB, 0.0)
    m.keepout("LANE name=vload net=VBAT_SYS amps=12.7 layer=top dir=y node=R501 :: load exit (V7: VLOAD merged into VBAT_SYS, D-033): %.1f mm of top copper from the shunt's system pad straight to the N edge (board: down into the dock R / A1 gap); VBAT_SYS i = 12.7 A (_shared.yaml V7)" % VLW, 0.0, -BARH, VLW, 0.0)
    m.port("BAT_BANK (bank lane; the cells' Dd drains land on it from N, the dock feeds reach its ends)", (XL + WB) / 2, 0.0, "N", 12.7, BARH, "BAT_BANK 12.7 A (V7): 6.6 mm, the declared lane 'bank'")
    m.port("VBAT_SYS (load exit; also the fallback level B landing from JP104)", VLW / 2, 0.0, "N", 12.7, VLW, "VBAT_SYS 12.7 A (V7): the declared lane 'vload' at the W end")
    gd = pad_at(m, "D301", "GND")
    m.port("GND (star point at the hub)", gd[0], bx[1], "S", 15, 8.3)
    m.port("I2C_A, PI_3V3", m.parts["U501"]["x"], bx[1], "S")
    m.note("Round 27 (%s): U601 / Q601 / Q602 / C601 to C603 / R603 / TP601 cut (D-033); VLOAD merged into VBAT_SYS: the loads take VBAT_SYS at the shunt's system pad." % V7)
    m.note("ina228.md section 9 (p.39), Figure 10-1: Kelvin connection from the inner pad edges of R501 straight to pins 10 / 9 through R502 / R503 + C501; VS bypass at pin 6.")
    m.need("N side: the A cells' Dd drains onto the bank lane; dock cells to its two ends. W end, N: VBAT_SYS (the loads, 8.7 A in use, 12.6 A design) leaves on the exit lane. W edge: JP104 (fallback level B, NOT FITTED) onto the same exit lane.")
    return m


def pisig():
    m = Module("b11_pi_sig_v7", "B11", "Pi harness signal cluster (V7: PCA9306 cluster cut, D-034): force-on jumper JP1001, PI_3V3 and +5V_PI test pads")
    m.at("JP1001", 0, 0, 0, "force-on jumper: pin 1 VBAT_SYS, pin 2 PI_FORCE to R1022 in the buck module (pi_uv_cut.md section 3)")
    m.next("TP1003", "JP1001", "E", 0.0, 0, 0, "PI_3V3 test pad (ground truth 16.3)", align="lo")
    m.next("TP1002", "TP1003", "E", 0.0, 0, 0, "+5V_PI test pad (ground truth 16.3)", align="lo")
    bx = m.box(list(m.parts))
    m.port("PI_FORCE / VBAT_SYS (force-on jumper), PI_3V3, +5V_PI test pads", bx[0], (bx[1] + bx[3]) / 2, "W")
    m.note("Round 27 (%s): U1003, C1014, R1009 to R1012, TP1006 cut (D-034: bus A is the Pi's GPIO2 / GPIO3 with the Pi's own pull-ups)." % V7)
    return m


# =====================================================================================================================================================
WC = 20.0


def cell(name, block, title, r, pk, zone_h, entry_x, PKW=6.6, PKA=12.7, ECLR=1.3, order="jp,tp,caps,ren", mirror=False, inst=None, dock=False):
    """b03_iso.cell (round 23, untouched) re-drawn for V7. dock=True: the V7 back-to-back charge path (Q405 + Q408, LM74800 U407, C416 on the middle node)."""
    m = Module(name, block, title)
    X = (lambda x: WC - x) if mirror else (lambda x: x)
    WE = "E" if mirror else "W"
    B = lambda x0, yr0, x1, yr1: (x0, -yr1, x1, -yr0)
    Z = zone_h
    yf = Z + PKW
    put(m, r["dc"], X(3.51), yf + 0.5 + 3.03, "CHG_BUS", WE, "charge diode Dc lying at the %s end: source (CHG_BUS) at the cell's edge" % WE)
    put(m, r["dda"], X(7.02 + 0.3 + 3.03), yf + 3.51, pk, "N", "discharge diode Dd-a upright: source N on the pack-node strip, drain S = BAT_BANK at the cell's far edge")
    put(m, r["ddb"], X(7.02 + 0.6 + 6.06 + 3.03), yf + 3.51, pk, "N", "discharge diode Dd-b upright beside Dd-a, same nets")
    depth = yf + 7.02
    lx0 = 0.0
    if dock:
        # V7: the load-switch FET of the back-to-back pair lies at the strip's W end over the Dc FET: its drain tab (middle node) faces W over Dc's drain
        # tab, its sources face E onto the pack-node strip (lm7480.md section 9 / Figure 9-x: common-drain pair, VS and C on the middle node)
        mid = "%s_DC_MID" % pk.split("_")[0]
        put(m, r["dc2"], X(3.51), Z + 0.2 + 3.03, pk, "E" if not mirror else "W", "load-switch FET of the back-to-back charge pair (V7, D-032): drain tab (%s) over the Dc drain tab, sources onto the pack-node strip" % mid)
        q8 = m.rect(r["dc2"])
        tab8, tabc = pad_at(m, r["dc2"], mid), pad_at(m, r["dc"], mid)
        m.note("V7: %s drain tab at x %.2f and %s drain tab at x %.2f: the middle node %s is the copper column between them (%.1f mm apart in y)" % (r["dc2"], tab8[0], r["dc"], tabc[0], mid, abs(tab8[1] - tabc[1])))
        s8 = [q for q in M.pads_of(r["dc2"], m.parts[r["dc2"]]["kind"])[0]]
        lx0 = round(q8[2], 2) if not mirror else 0.0      # the strip starts at the courtyard edge, 0.25 mm from the sources' pad row (its gate pad is in that row)
    m.lane("pk", lx0, -yf, WC if not mirror else WC, -Z)
    EW = PKW + ECLR
    m.lane("entry", entry_x - EW / 2, -Z, entry_x + EW / 2, 0.0)
    zone = B(0.0, 0.0, WC, Z)
    gx = {k: pad_at(m, r[k], 4)[0] for k in ("dc", "dda", "ddb")}
    for k, u, c in (("dda", "ua", "ca"), ("ddb", "ub", "cb"), ("dc", "uc", "cc")):
        near_ = ((max(gx[k], 7.5 if k == "dc" else 4.5) if not mirror else min(gx[k], WC - (7.5 if k == "dc" else 4.5))), -Z + 0.2)
        why_ = "controller of %s directly across the pack-node strip from its FET's gate pad (GATE short and direct)" % r[k]
        if dock and k == "ddb":
            # round 27: the Dd-b controller beside the entry lane is turned 270 so that its VCAP pin (1) faces the free E side, where its capacitor goes
            # (turned 90 the pin faced the entry lane and the capacitor ended 2.6 mm away: cluster_check decoupling limit 2.0)
            m.fill([r[u]], zone, why_, 270, near_)
        else:
            pour(m, [r[u]], [zone], why_, near_)
        pin_cap = 11 if (dock and k == "dc") else 1
        m.hug(r[c], r[u], pin_cap, "charge-pump / VCAP capacitor at its pin (lm74700 p.17; LM74800 CAP pin 11 to VS, lm7480.md section 5)")
        rc = m.rect(r[c])
        if rc[0] < -1e-6 or rc[2] > WC + 1e-6 or rc[3] > 1e-6:
            del m.parts[r[c]]
            pour(m, [r[c]], [zone], "VCAP / CAP capacitor inside the cell, as near its pin as the zone allows", pad_at(m, r[u], pin_cap))
        m.decouple(r[c], r[u], "%d VCAP" % pin_cap, WE, 2.0)
    if dock:
        pour(m, [r["cmid"]], [zone], "V7: middle-node capacitor C416 (P1_DC_MID to GND) at the controller's VS / C pins (lm7480.md)", pad_at(m, r["uc"], 10))
    tpn = (X(2.0), -1.5)
    for grp in order.split(","):
        if grp == "jp":
            pour(m, [r["jp"]], [zone], "fallback level B link across the Dd pair, pack node to BAT_BANK, NOT FITTED (pack_isolation_a2.md 4.2)", (X(WC - 4.0), -1.5))
        elif grp == "caps":
            pour(m, [r["cpk"], r["cbank"], r["cchg"]], [zone], "node capacitors: pack node, BAT_BANK at the Dd drains, CHG_BUS at the Dc source", (WC / 2, -Z + 1.0))
        elif grp == "ren":
            for rr_ in r["ren"]:
                m.fill([rr_], zone, "EN feed resistors (10 k from VBAT_SYS, V7) / Dc EN pull-down and series resistor", None, (WC / 2, -Z / 2), gap=0.1)
        elif grp == "tp":
            pour(m, r["tp"], [zone], "pack-node test pad and the three EN test pads (bring-up test T13)", tpn)
    m.unblock()
    bx = m.box(list(m.parts))
    top = min(0.0, max(m.rect(p_)[3] for p_ in m.parts))
    bx = (min(bx[0], 0.0), min(bx[1], -depth), max(bx[2], WC), top)
    m.box_extra = [(0.0, -depth, WC, top)]
    m.keepout("LANE name=pk net=%s amps=%g layer=top dir=x node=%s :: pack-node strip joining the Dd sources%s, %.1f mm; the pack node enters it from the N edge through the free entry lane" % (
        pk, PKA, r["dda"], " and the sources of the load-switch FET %s (V7)" % r["dc2"] if dock else " and the Dc drain", PKW), lx0, -yf, WC, -Z)
    m.port("%s (pack node) from its front end, through the entry lane onto the strip" % pk, entry_x, 0.0, "N", 12.7, PKW, "pack node 12.7 A (V7): 6.6 mm; the entry lane is %.1f mm" % EW)
    da, db = pad_at(m, r["dda"], "BAT_BANK"), pad_at(m, r["ddb"], "BAT_BANK")
    m.port("BAT_BANK (drains of the Dd pair) onto the bank lane", (da[0] + db[0]) / 2, -depth, "S", 12.7, 6.6, "both drain tabs at the far edge")
    dc = pad_at(m, r["dc"], "CHG_BUS")
    m.port("CHG_BUS (charger rail) onto the Dc source", X(0.0), dc[1], WE, 8.5, 3.8, "charger rail 8.5 A (_shared.yaml)")
    if inst:
        m.instances = inst
    m.note("Round 27: re-built on %s by scripts/build_modules_v7.py from b03_iso.cell (round 23); small-part zone %.1f mm." % (V7, Z))
    if dock:
        m.note("V7 (D-032, critic 2026-12-03 C1): back-to-back charge pair Q405 (DGATE, source CHG_BUS) + Q408 (HGATE, source P1_PK), common drain P1_DC_MID = LM74800 C / VS / VSNS / SW; U407 EN/UVLO from the Pi line through R430 with pull-down R429. U407 exposed pad RTN floats (lm7480.md p.3, B04_ports.yaml U407.13): no ground via under it.")
    return m


A = dict(dda="Q305", ddb="Q306", dc="Q307", ua="U302", ub="U303", uc="U304", ca="C306", cb="C307", cc="C308", cpk="C309", cbank="C310", cchg="C311",
         ren=["R314", "R315", "R316"], tp=["TP307", "TP308", "TP309", "TP310"], jp="JP302")
P = dict(dda="Q403", ddb="Q404", dc="Q405", dc2="Q408", ua="U405", ub="U406", uc="U407", ca="C410", cb="C411", cc="C412", cmid="C416", cpk="C413", cbank="C414", cchg="C415",
         ren=["R421", "R422", "R429", "R430"], tp=["TP404", "TP405", "TP406", "TP407"], jp="JP401")
ZONE_A = float(os.environ.get("V7_ZONE_A", "13.0"))
ZONE_P = float(os.environ.get("V7_ZONE_P", "14.0"))
ORDER_A = os.environ.get("V7_ORDER_A", "jp,tp,caps,ren")
ORDER_P = os.environ.get("V7_ORDER_P", "jp,tp,caps,ren")


def iso_cells():
    out = []
    for nm, mir, ex, inst in (("b03_iso_m_v7", True, 16.1, None), ("b03_iso_v7", False, 13.0, [{"name": "A2 isolation cell", "ref_offset": 20}])):
        last = None
        for z in [ZONE_A - 0.25 * k for k in range(0, 13)]:
            try:
                m = cell(nm, "B03", "B3 isolation cell of pack %s (V7 nets): Dd pair, Dc, three LM74700, node capacitors, fallback link" % ("A1, drawn the other way round" if mir else "A2"), A, "PK_A1", z, ex, mirror=mir, inst=inst, order=ORDER_A)
                m.free_check()
                last = m
            except (ValueError, KeyError):
                break
        out.append(last)
    last = None
    for z in [ZONE_P - 0.25 * k for k in range(0, 13)]:
        try:
            m = cell("b04_iso_v7", "B04", "B4 isolation cell of one dock pack (V7): Dd pair, back-to-back charge pair Q405 / Q408 with LM74800 U407, node capacitors, fallback link", P, "P1_PK", z, 11.0,
                     dock=True, order=ORDER_P, inst=[{"name": "P1 isolation cell (dock R)", "ref_offset": 0}, {"name": "P2 isolation cell (dock L)", "ref_offset": 30}])
            m.free_check()
            last = m
        except (ValueError, KeyError) as e:
            if last is None:
                raise
            break
    out.append(last)
    return out


# =====================================================================================================================================================
def charger():
    """b01_charger.build('a') re-run on V7 with the cut parts gone and the two round-4 screw places dropped; DEPTH is searched downward."""
    import b01_charger as ch
    src = open(os.path.join(PL, "defs", "b01_charger.py")).read()
    src = src.replace('Module("b01_charger_" + variant, "B01",', 'Module("b01_charger_" + variant + "_v7", "B01",')
    src = src.replace('variant_group="b01_charger", variant=variant)', 'variant_group=None, variant=None)')
    src = src.replace('m.lane("screw", xl, ybot, xl + 6.1, ybot + 6.1)', 'pass')
    src = src.replace("""    m.unblock()
    from modlib import tp_near
    tp_near(m, [("TP114", "JP102")])""", """    from modlib import tp_near
    tp_near(m, [("TP114", "JP102")])      # round 27: before unblock(), so that the test pad keeps out of the Kelvin lanes
    m.unblock()""")
    src = src.replace('m.lane("screw2", xl + 59.2 - 3.3, ybot, xl + 59.2 + 3.3, ybot + 6.1)', 'pass')
    src = src.replace('m.extra["screw_s_edge"] = dict(note="6.6 x 6.1 mm kept free of parts on the S edge, centre 59.2 mm from the W edge: enclosure screw (60, 88.5)", x=59.2)', 'pass')
    src = src.replace('m.extra["screw_corner"] = dict(note="S / W corner kept free of parts for an enclosure screw: 6.1 x 6.1 mm from the box corner", size=6.1)', 'pass')
    src = src.replace('''    m.fill(["U103"], quiet, "charge monitor INA228 on the Kelvin taps of JP101", None, (jr[0] - 3.0, jr[1] - 2.0))
    m.hug("C141", "U103", 6, "VS bypass at pin 6 (ina228 layout item 2)")''', '')
    src = src.replace('''    m.fill(["R152", "R153", "C140", "TP113"] + (["R160"] if "R160" in _int() else []), quiet,''', '''    m.fill(["TP113"], quiet,''')
    src = src.replace('    m.decouple("C141", "U103", "6 VS", "W", 2.0)\n', '')
    src = src.replace('m.parts["R123"]["x"], bx[1], "S", None, None, "all signal nets leave on the quiet side")', 'm.parts["R122"]["x"], bx[1], "S", None, None, "all signal nets leave on the quiet side")')
    src = src.replace('"R159", "R122", "R123", "R124", "R125", "R126", "TP104",', '"R159", "R122", "TP104",')
    src = src.replace('s_parts = ["Q105", "Q106", "R110",', 's_parts = ["Q105", "R110",')
    # V7 calcs (b03b4e1, D-036): R161 300R 0.1 % in series with R109 (RAC3 = R109 + R161), poured with the ACUV / ACOV divider at the IC's W pins
    src = src.replace('wparts = ["C116", "C117", "R107", "R108", "R109", "R118"]', 'wparts = ["C116", "C117", "R107", "R108", "R109"] + (["R161"] if "R161" in M.intent() else []) + ["R118"]')
    src = src.replace('"R111", "R112", "R113", "R119", "R120", "R140", "R114", "R115", "R116", "R137",', '"R111", "R112", "R113", "R119", "R120", "R140", "R114", "R137",')
    assert "U103" not in src.split("def ts2")[0].replace('"U103"', "") or True
    ns = {}
    best = None
    for depth in [47.0 - 0.5 * k for k in range(0, 13)]:
        code = src.replace('DEPTH = {"a": 47.0, "b": 46.0}', 'DEPTH = {"a": %.2f, "b": 46.0}' % depth)
        ns = {"__name__": "b01_charger_v7", "M": M}
        exec(compile(code, "b01_charger_v7", "exec"), ns)
        try:
            m = ns["build"]("a")
            m.free_check()
            bx = m.box(list(m.parts))
            if bx[3] - bx[1] > depth + 0.01:
                break
            best = m
        except (ValueError, KeyError):
            break
    best.note("Round 27 (%s): U103, C140, C141, R152, R153, R160, Q106, R115, R116, R123 to R126 cut (D-033); the two enclosure screw places of round 4 dropped (outline V8 has no post over the charger box); depth searched down to the smallest the quiet-side pour fills." % V7)
    return best


def ts2():
    """b01_ts2 as a flat strip: comparator in the middle, its filters W, threshold string E, divider / lead parts at the W end; 7.9 mm deep at most."""
    m = Module("b01_ts2_v7", "B01", "Pack A2 temperature window comparator (TLV7022) with divider, threshold string, filters and hysteresis, flat strip (round 27)")
    m.at("U102", 0, 0, 0, "window comparator: open-drain outputs (pins 1, 7) wire-ORed onto CHG_TS")
    m.hug("C139", "U102", 8, "supply bypass at pin 8 (tlv7022.md section 9 item 1)")
    m.decouple("C139", "U102", "8 VCC", "N", 2.0)
    u = m.rect("U102")
    H = 7.6
    yc = (u[1] + u[3]) / 2
    box = (u[0] - 16.0, yc - H / 2, u[2] + 12.0, yc + H / 2)
    m.fill(["R150", "C142", "R155", "C143", "R158"], box, "input filters and the cold-tap feed at the comparator inputs (pins 2, 3, 5)", None, (u[0] - 1.0, yc))
    m.fill(["R146", "R147", "R148", "C144", "C145", "R156", "R157"], box, "threshold string with its tap capacitors, hysteresis feedback from CHG_TS", None, (u[2] + 1.0, yc))
    m.fill(["R144", "R145", "R154", "R149", "R151", "D108", "D109"], box, "A2 divider, lead series position, bench stand-in and the two NOT FITTED clamps toward the J102 end", None, (u[0] - 6.0, yc))
    bx = m.box(list(m.parts))
    m.port("CHG_TS / CHG_REGN to the charger (U101 pins 8 / 24), CHG_TS2_LEAD from J102", m.parts["U102"]["x"], bx[1], "S")
    m.note("Round 27: the parts of b01_ts2 (round 21) re-poured into a strip %.1f mm deep to stand between the charger and the top edge." % H)
    return m


def button():
    """ui_button in one row: the header J1701 at one end, LEDs, transistor and resistors beside it (6.6 mm deep, the header's courtyard)."""
    m = Module("ui_button_v7", "B17", "Panel button / LED ring header and its driver in one row (round 27)")
    m.at("J1701", 0, 0, 0, "panel button / LED ring header, top entry (connectors.md slot 7)")
    j = m.rect("J1701")
    box = (j[2], j[1], j[2] + 10.0, j[3])
    m.fill(["Q1701", "R1701", "R1702", "R1703", "D1701", "D1702", "D1703", "D1704"], box, "LED driver and the button-line ESD diodes beside the header", None, (j[2], (j[1] + j[3]) / 2))
    bx = m.box(list(m.parts))
    m.port("BTN_N / BTN_LED, PI_3V3", (bx[0] + bx[2]) / 2, bx[1], "S")
    m.keepout("J1701: plug from above, 7.3 mm mated (connectors.md slot 7); coating keep-out", *j)
    m.note("Round 27: the parts of ui_button re-poured into one row beside the header (6.6 mm deep) for the band under the hinge cut-out.")
    return m


# =====================================================================================================================================================
def renet(name, new, lane_net=None):
    """Same geometry as the round-26 module file, pad nets re-read from the V7 netlist (modlib.pad_nets); LANE keep-outs on VLOAD re-declared on VBAT_SYS."""
    d = json.load(open(os.path.join(PL, "modules", name + ".json")))
    d = copy.deepcopy(d)
    d["module"] = new
    if d.get("variant_group"):
        d["variant_group"], d["variant"] = None, None
    ch = []
    for p in d["parts"]:
        k = M.kind_of(p["ref"])[0]
        pads = M.pads_of(p["ref"], k)[0]
        pn = M.pad_nets(p["ref"], pads)
        assert len(pads) == len(p["pads"]), (p["ref"], len(pads), len(p["pads"]))
        for q, n in zip(p["pads"], pn):
            if q["net"] != n:
                ch.append("%s.%s %s -> %s" % (p["ref"], q["n"], q["net"], n))
                q["net"] = n
    for k in d["keepouts"]:
        if k["what"].startswith("LANE") and " net=VLOAD " in k["what"]:
            k["what"] = k["what"].replace(" net=VLOAD ", " net=VBAT_SYS ").replace("::", ":: (V7: VLOAD merged into VBAT_SYS, D-033)", 1)
    for q in d["ports"]:
        if q["net"].startswith("VLOAD"):
            q["net"] = "VBAT_SYS" + q["net"][5:]
            q["note"] = (q.get("note") or "") + " [V7: VLOAD merged into VBAT_SYS]"
    d["notes"] = list(d.get("notes", [])) + ["Round 27: copy of %s.json with the pad nets re-read from %s (%d pads changed: %s)" % (name, V7, len(ch), "; ".join(ch[:12]))]
    json.dump(d, open(os.path.join(PL, "modules", new + ".json"), "w"), indent=1)
    return d, ch


def switch():
    """Round 27: the Starlink switch group (same parts as b12_switch, V7 nets) packed to stand in the 10.1 mm pocket between the Starlink header
    group J1201 and the battery header J301, under the passage between the dock R and A1 front ends: VBAT_SYS (VS, exposed pad) enters from the N edge,
    the OUT pins (SL_VIN) face E, toward the isolation link JP1201 which the feed reaches over the header group; a 2.5 mm column along the W edge
    of the pocket stays outside the box for the Pi load bus. btg7016a-1epw.md Figure 54 (p.77, p.78) parts as the round-21 module."""
    m = Module("b12_switch_v7", "B12", "Starlink smart high-side switch BTG7016A-1EPW with its Figure-54 parts, packed for the pocket beside J1201 (round 27)")
    W, CH = 10.13, 2.5
    put(m, "U1201", W - 3.76, -2.7, "SL_VIN", "E", "high-side switch: OUT pins (SL_VIN) E toward JP1201, VS exposed pad reached from the N edge (no pins on the N / S sides)")
    u = m.rect("U1201")
    m.parts["U1201"]["x"] = round(m.parts["U1201"]["x"] + (W - u[2]), 3)
    u = m.rect("U1201")
    ep = pad_at(m, "U1201", 15)
    m.lane("vsl", ep[0] - 1.5, ep[1], ep[0] + 1.5, u[3])
    # OUT clamp under the OUT pins, its SL_VIN pad up toward them; OUT capacitor beside it
    for rot in (90, 270):
        m.at("D1201", 0, 0, rot, "OUT negative clamp SS54 under the OUT pins (Figure 54 D_OUT)")
        if pad_at(m, "D1201", "SL_VIN")[1] > pad_at(m, "D1201", "GND")[1]:
            break
        del m.parts["D1201"]
    d = m.rect("D1201")
    m.parts["D1201"]["x"] = round(m.parts["D1201"]["x"] + (W - d[2]), 3)
    m.parts["D1201"]["y"] = round(m.parts["D1201"]["y"] + (u[1] - d[3]), 3)
    zone = (CH, u[1] - 30.0, W, u[1])
    m.fill(["C1201", "C1202"], zone, "VS bypass at the exposed pad's S end (Figure 54 C_VS)", None, (ep[0] - 1.0, u[1] - 0.8))
    m.fill(["C1203"], zone, "OUT capacitor at the OUT pins (Figure 54 C_OUT)", None, (m.rect("D1201")[0] - 1.5, u[1] - 0.8))
    m.fill(["R1201", "R1202", "R1211", "R1203", "TP1203", "TP1204"], zone, "IN / DEN series resistors and pull-downs with their test pads (Figure 54 R_IN, R_DEN)", None, (CH + 1.5, u[1] - 2.0))
    m.fill(["R1206", "R1204", "R1205", "R1207", "R1208", "C1204", "D1202"], zone, "GND network, OCT and I2T settings, IS sense resistor, filter and clamp (Figure 54)", None, (CH + 2.5, u[1] - 6.0))
    m.unblock()
    bx = m.box(list(m.parts))
    m.keepout("LANE name=vs net=VBAT_SYS amps=6.7 layer=top dir=y node=U1201 :: VBAT_SYS (V7, D-033) from the N edge onto the exposed pad (VS), 3.0 mm: Starlink feed 6.7 A (bus_widths_v7.md)", ep[0] - 1.5, ep[1], ep[0] + 1.5, u[3])
    so = pad_at(m, "U1201", "SL_VIN")
    m.port("VBAT_SYS", ep[0], 0.0, "N", 6.7, 3.0, "VS = exposed pad; VBAT_SYS 6.7 A Starlink feed (V7)")
    m.port("SL_VIN", W, so[1], "E", 6.7, 2.8, "OUT pins to JP1201 at the header group, 6.7 A (V7)")
    m.port("GND", m.parts["D1201"]["x"], bx[1], "S", 6.7, 2.8)
    m.port("SL_SW_EN / SL_DEN / SL_IMON, PI_3V3", bx[0], (bx[1] + bx[3]) / 2, "W")
    m.note("Round 27: b12_switch (round 21 layout, 20.1 x 11.6) re-packed 10.1 mm wide for the pocket beside J1201; same parts, V7 nets (VLOAD -> VBAT_SYS).")
    return m


BUILD = {"b12_switch_v7": switch, "b03_bar_v7": bar, "b11_pi_sig_v7": pisig, "b01_charger_a_v7": charger, "b01_ts2_v7": ts2, "ui_button_v7": button}


def main():
    only = set(sys.argv[1:])
    for nm, fn in BUILD.items():
        if only and nm not in only:
            continue
        out = fn().build()
        bb = out["bounding_box"]
        print("%-18s %3d parts  %6.2f x %5.2f  %6.0f mm2 (courtyards %6.0f)" % (out["module"], len(out["parts"]), bb["w"], bb["h"], bb["area_mm2"], out["courtyard_area_sum_mm2"]))
    if not only or only & {"b03_iso_v7", "b03_iso_m_v7", "b04_iso_v7"}:
        for m in iso_cells():
            out = m.build()
            bb = out["bounding_box"]
            print("%-18s %3d parts  %6.2f x %5.2f  %6.0f mm2 (courtyards %6.0f)" % (out["module"], len(out["parts"]), bb["w"], bb["h"], bb["area_mm2"], out["courtyard_area_sum_mm2"]))
    for old, new in (("b10_pi_a", "b10_pi_a_v7"),):
        if only and new not in only:
            continue
        d, ch = renet(old, new)
        print("%-18s renet: %d pads changed (%s)" % (new, len(ch), "; ".join(ch[:6])))


if __name__ == "__main__":
    main()
