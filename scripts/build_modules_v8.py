#!/usr/bin/env python3
"""Round 29 (4 Dec 2026): placement modules for netlist D-046 .. D-060 (state/intent/*.yaml at ef9746b; state/placement/NEW_PARTS_D046.md).

Writes NEW module files state/placement/modules/<name>_v8.json. The *_v7 files, the round-26 files, scripts/build_modules_v7.py and
state/placement/defs/*.py are not touched (this script imports build_modules_v7 only for its modlib patches; nothing of it is rebuilt).
Every courtyard and pad is read from the footprint files named in state/LIBRARY_V7.md (stand-ins listed below), every pad net from the netlist.

  b03_iso_v8       ONE A-cell module for both A packs (instance 1 = A1, instance 2 = A2, refs + 20), no longer drawn mirrored: the V7 dock cell
                   (back-to-back pair, LM74800) with the D-050 A parts (Q308 HGATE FET, U304 LM74800 WSON-12, C312 middle-node capacitor) and the
                   D-044 shunt R317 IN the cell: the shunt stands upright in the cell's end column under the Dc FET, its A1_CHG_IN pad toward the
                   pack-node strip; a 2.0 mm A1_CHG_IN lane (8.5 A at 2 oz: 1.9 mm) runs from that pad past the HGATE FET (moved 2.15 mm inward)
                   to the Dc source pads at the cell edge; the CHG_BUS pad faces the front end, where a free square is kept for the via field that
                   brings the charger rail up from the bottom trunk. No CHG_BUS copper is needed in the gaps between cells any more.
  b04_iso_v8       the dock R cell drawn the same way with R423; entry lane in the middle as V7 (it must stand over the dock R front end with the
                   OV barrier strip beside it, and land on the pack-node strip E of the HGATE FET): its zone is the tallest of the four.
  b01_rail_v8      the charger-rail parts (D107, R143, TP112, JP103, JP104) in two rows, 9.5 mm instead of 11.5 mm deep, for the band over the dock R cell.
  b04_iso_l_v8     the dock L cell (refs + 30: R453 ...) with its entry lane at the far end: one wide small-part column, a shorter cell.
  b03_bar_v8       bank bar without the four 10 uF bank ceramics (C503 .. C506 removed, D-055) and with the charge-current monitor U502 PAC1954
                   (VQFN-16 3 x 3, courtyard 4.2 x 4.2 from Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm) + C507 in the monitor row
                   (critic overnight_5 M1: U502 did not fit the V7 box); the row is made as deep as U502 needs; the bus TVS D301 moved W off the
                   lane's E end so that the bar can rise under post S3.
  b01_charger_a_v8 the V7 charger with the D-047 ICHG legs (Q110, Q111, R162, R163), the D-049 TS divider (R171, R172) and the D-051 I2C buffer
                   group (U106, C154, C155, R174, R175) poured into the quiet side with the other programming parts; C113 at 1206 (D-055).
  b01_ovp_v8       NEW: the D-046 charger-output over-voltage barrier U105 + Q108 / Q109 (100 V pair) + C147, C148, C149, C153, R164, R165,
                   R173, TP115, TP116 as one 5.9 mm strip for the gap between the charger's exit corner and the dock R cell: Q109 (source
                   CHG_BUS) at the bottom over the trunk, Q108 above it drain to drain (CHG_OVP_MID one copper island), the controller and its
                   small parts above, and a free square for the CHG_LINK via field at the top.
  b01_ts_v8        the A2 window comparator strip (U102 group) with the D-050 A1 window comparator U104 and its parts (C150 .. C152, R166 .. R169,
                   R176 .. R178) beside the shared threshold string.
  b02_pv_v8        b02_pv with the second PV TVS D204 (D-053) under D201 (same pads, PV_POS / PV_NEG).
  b04_adc_v8       b04_adc with the IMON divider resistor R1212 (D-052) at AIN2.
  b10_pi_a_v8      b10_pi_a_v7 with C1010 at its new 0603 land (D-055) on the same centre.
  ui_audiomoth_v8  ui_audiomoth without R1403 (not in the netlist since V6; critic overnight_5 L1).

  .venv/bin/python scripts/build_modules_v8.py [name ...]
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_modules_v7 as B7  # noqa: E402  (modlib patches of round 27; its main() is not run)

M = B7.M
PL = B7.PL
from modlib import Module, pad_at  # noqa: E402
from b03_hub import put, pour  # noqa: E402
import cluster_check as CC  # noqa: E402
import tempfile  # noqa: E402

_IV = {}


def module_fails(m):
    """scripts/cluster_check.py check_module on m as built (written to a scratch folder, not to the modules folder): its FAIL lines."""
    if not _IV:
        for r, c in M.intent().items():
            _IV[r] = c.get("value") or c.get("part")
    old = M.MOD_DIR
    with tempfile.TemporaryDirectory() as td:
        M.MOD_DIR = td
        try:
            out = m.build()
        finally:
            M.MOD_DIR = old
    return CC.check_module(out, _IV)[0]

NL = "netlist D-046..D-060 (HEAD ef9746b)"
WSON = B7.WSON
DFN = "copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL"
# ---- parts of D-044 .. D-060 the round-27 tables do not know (footprints of state/LIBRARY_V7.md; modlib.py is not edited)
M.kind("VQFN16", 3.0, 3.0, 1.0, (3.4, 3.4), src="PAC1954 VQFN-16 3 x 3 (pac1954.md section 1, p.84); courtyard 4.2 x 4.2 read from Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm", cy=(4.2, 4.2))
M.REF_KIND.update({"U105": "WSON12", "U304": "WSON12", "U324": "WSON12", "U502": "VQFN16", "U106": "VSSOP8", "R1212": "R0603", "U501": "VSSOP10"})      # U501: INA237AIDGSR, the INA228 land (D-058, NEW_PARTS_D046.md)
M.FP_STANDIN.update({
    "U105": (WSON, "LM74800 DRR (LIBRARY_V7 row U105 U304 U324 U407 U437)"), "U304": (WSON, "LM74800 DRR"), "U324": (WSON, "LM74800 DRR"),
    "Q308": (DFN, "NTMFS5C670NLT1G (LIBRARY_V7)"), "Q328": (DFN, "NTMFS5C670NLT1G (LIBRARY_V7)"),
    "Q108": ("dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm", "BSC070N10LS5 (LIBRARY_V7 row Q101 .. Q109)"),
    "Q109": ("dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm", "BSC070N10LS5 (LIBRARY_V7 row Q101 .. Q109)"),
    "Q110": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL, the footprint of Q105"),
    "Q111": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL, the footprint of Q105"),
    "U104": ("copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR", "TLV7022DDFR (LIBRARY_V7 row U102 U104)"),
    "U106": ("Package_SO:VSSOP-8_3x3mm_P0.65mm", "TCA9517ADGKR (LIBRARY_V7 row U106)"),
    "U502": ("Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm", "PAC1954T-E/4MX (LIBRARY_V7 row U502)"),
    "D204": ("Diode_SMD:D_SMC", "5.0SMDJ54CA (LIBRARY_V7 row D201 D204)"),
    "C1010": ("Capacitor_SMD:C_0603_1608Metric", "GCJ188R71H104KA12D 0603 (D-055; footprints.json still has the 0402 row)"),
    "C113": ("Capacitor_SMD:C_1206_3216Metric", "GCJ31CR72A105KA01L 1206 (D-055; footprints.json still has the 0805 row)"),
})
for r_ in ("R317", "R337", "R423", "R453"):
    M.FP_STANDIN[r_] = ("Resistor_SMD:R_2512_6332Metric", "WSLP25125L000FEA (LIBRARY_V7 row R317 R337 R423 R453)")
M.FP_STANDIN["R1212"] = ("Resistor_SMD:R_0603_1608Metric", "D-052: 1.30 k 0603 (the modlib row R1212 = WSL2512 is a stale round-1 reference)")
M.FP_FIXED.update({"C1010": (2.96, 1.46), "C113": (4.56, 2.3), "R1212": (2.96, 1.46)})      # KiCad C_0603_1608Metric / C_1206_3216Metric courtyards (files above)
if abs(M.K["C0603"]["cw"] - 2.96) > 1e-6:
    # the same modlib quirk build_modules_v7.py fixed for R0603: the first 0603 capacitor with an 0402 footprint row (C1010) renamed the BASE kind
    # C0603 to the 0402 courtyard 1.82 x 0.92, so every 0603 capacitor was poured at 0402 size. Give that size its own name, put the base back on
    # the KiCad C_0603_1608Metric courtyard (2.96 x 1.46, read from the footprint file by pads_of).
    M.K["C0603_c0402fp"] = dict(M.K["C0603"])
    for key, nm in list(M._derived.items()):
        if nm == "C0603":
            M._derived[key] = "C0603_c0402fp"
    M.K["C0603"].update(cw=2.96, cl=1.46)
M._fp.clear()
M._fpfile.clear()
M._load_fp()


# =====================================================================================================================================================
def rebuild(name, new, title=None, drop=(), add=None, change=None, note=""):
    """Re-create a module from its JSON (same parts, same centres and turns, same ports and keep-outs), dropping refs, changing refs (callback)
    and adding parts (callback). Courtyards and pads are re-read from the footprints (the stand-ins above)."""
    d = json.load(open(os.path.join(PL, "modules", name + ".json")))
    m = Module(new, d["block"], title or d["title"])
    for p in d["parts"]:
        if p["ref"] in drop:
            continue
        m.at(p["ref"], p["x"], p["y"], p["rot"], p.get("why", ""))
        if p.get("dnp"):
            m.parts[p["ref"]]["dnp"] = True
    for q in d["ports"]:
        m.port(q["net"], q["x"], q["y"], q.get("side_of_box", q.get("side")), q.get("current_A"), q.get("min_copper_mm"), q.get("note", ""))
    for k in d["keepouts"]:
        m.keepout(k["what"], k["x0"], k["y0"], k["x1"], k["y1"])
    for s in d.get("notes", []):
        m.note(s)
    for s in d.get("needs_from_neighbours", []):
        m.need(s)
    m.dec = [dict(dc) for dc in d.get("decoupling", []) if dc.get("cap") not in drop]
    for lp in d.get("hot_loops", []) or []:
        m.loop(lp["name"], lp["parts"], lp.get("evm", ""))
    for k in ("extra_checks", "handedness"):
        if d.get(k) is not None:
            m.extra[k] = copy.deepcopy(d[k])
    if d.get("instances"):
        m.instances = d["instances"]
    if change:
        change(m)
    if add:
        add(m)
    m.note("Round 29 (%s): rebuilt from %s.json by scripts/build_modules_v8.py. %s" % (NL, name, note))
    m.free_check()
    return m


# =====================================================================================================================================================
WC = 20.0
LW = 2.0          # CHG_IN lane: 8.5 A (A1_CHG_IN / P1_CHG_IN i = CHG_BUS i, _shared.yaml) needs 1.9 mm at 2 oz outer (trace_widths.md section 1)
FIELD_SQ = 4.1    # free square for the 9-via CHG_BUS field: ceil(8.5 / 0.9596) = 9 vias, 3 x 3 on the project 1.3 mm pitch (layer_count.md V6g rule 2) = 3.9 mm, + 0.1 each side


def pad_at_net(m, ref, pin):
    """The net of pad `pin` of a placed part."""
    p = m.parts[ref]
    pads, cy, src, flag = M.pads_of(ref, p["kind"])
    for q, n in zip(pads, M.pad_nets(ref, pads)):
        if q[0] == str(pin):
            return n
    raise KeyError("%s has no pad %s" % (ref, pin))


def cell8(name, block, title, r, pk, mid, chgin, zone_h, entry_x, PKW=6.6, PKA=12.7, ECLR=1.3, order="jp,tp,caps,ren", inst=None):
    """build_modules_v7.cell(dock=True) re-drawn for D-044 / D-050: the shunt in the cell, the HGATE FET moved 2.15 mm inward for the CHG_IN lane."""
    m = Module(name, block, title)
    B = lambda x0, yr0, x1, yr1: (x0, -yr1, x1, -yr0)
    Z = zone_h
    yf = Z + PKW
    put(m, r["dc"], 3.51, yf + 0.5 + 3.03, chgin, "W", "charge diode Dc (DGATE FET) lying at the W end: source (%s) at the cell's W edge, where the CHG_IN lane arrives" % chgin)
    put(m, r["dda"], 7.02 + 0.3 + 3.03, yf + 3.51, pk, "N", "discharge diode Dd-a upright: source N on the pack-node strip, drain S = BAT_BANK at the cell's far edge")
    put(m, r["ddb"], 7.02 + 0.6 + 6.06 + 3.03, yf + 3.51, pk, "N", "discharge diode Dd-b upright beside Dd-a, same nets")
    depth = yf + 7.02
    # HGATE FET of the back-to-back pair in the strip band at the W end, 2.15 mm in from the edge (the CHG_IN lane runs W of it), drain toward Dc's drain
    put(m, r["dc2"], LW + 0.15 + 3.51, Z + 0.2 + 3.03, pk, "E", "load-switch (HGATE) FET of the back-to-back charge pair: drain tab (%s) over the Dc drain tab, sources E onto the pack-node strip; %.2f mm in from the W edge for the CHG_IN lane" % (mid, LW + 0.15))
    q8 = m.rect(r["dc2"])
    lx0 = round(q8[2], 2)
    m.lane("pk", lx0, -yf, WC, -Z)
    # the shunt upright in the end column of the zone: CHG_IN pad S (toward the strip band and the lane), CHG_BUS pad N (toward the front end)
    sk = M.kind_of(r["sh"])[0]
    sw, sl = m._dims(sk, 90)
    put(m, r["sh"], sw / 2, Z - sl / 2, chgin, "S", "D-044 charge-path shunt upright in the cell's end column: %s pad S onto the %.1f mm CHG_IN lane up to the Dc source pads, CHG_BUS pad N toward the front end where the charger rail's via field lands (Kelvin taps from the inner pad edges, pac1954.md section 9)" % (chgin, LW))
    s_ = m.rect(r["sh"])
    if s_[0] < -1e-6 or s_[3] > -Z + sl + 1e-6 or s_[1] < -Z - 1e-6:
        raise ValueError("%s: shunt %s outside its column %s" % (name, r["sh"], s_))
    m.lane("chgin", 0.0, -yf, LW, -Z)
    fy0 = s_[3] + 0.25
    if fy0 + FIELD_SQ > 1e-6:
        raise ValueError("%s: zone %.2f too short for the shunt and its via-field square" % (name, Z))
    m.lane("chgf", 0.0, fy0, max(FIELD_SQ, s_[2]), fy0 + FIELD_SQ)
    m.lane("chgb", 0.0, fy0 + FIELD_SQ - 0.01, 2.6, 0.0)      # round 29: a 2.6 mm column from the field square to the cell's front-end edge kept free, so that the bottom branch from the trunk passes under no part
    EW = PKW + ECLR
    m.lane("entry", entry_x - EW / 2, -Z, entry_x + EW / 2, 0.0)
    if entry_x - EW / 2 < max(FIELD_SQ, s_[2]) - 1e-6:
        raise ValueError("%s: entry lane at %.2f meets the shunt column" % (name, entry_x))
    zone = B(0.0, 0.0, WC, Z)
    gx = {k: pad_at(m, r[k], 4)[0] for k in ("dc", "dda", "ddb")}
    for k, u, c in (("dda", "ua", "ca"), ("ddb", "ub", "cb"), ("dc", "uc", "cc")):
        near_ = (max(gx[k], 7.5 if k == "dc" else 4.5), -Z + 0.2)
        why_ = "controller of %s directly across the pack-node strip from its FET's gate pad (GATE short and direct)" % r[k]
        pin_cap = 11 if k == "dc" else 1
        placed = False
        for rot_ in ((270, 0, 90, 180) if k == "ddb" else (0, 90, 180, 270)):      # round 29: the turn whose VCAP / CAP pin can take its capacitor at the pin
            try:
                m.fill([r[u]], zone, why_, rot_, near_)
            except ValueError:
                continue
            try:
                m.hug(r[c], r[u], pin_cap, "charge-pump / VCAP capacitor at its pin (lm74700 p.17; LM74800 CAP pin 11 to VS, lm7480.md section 5)")
                rc = m.rect(r[c])
                pc_, pu_ = pad_at(m, r[c], pad_at_net(m, r[u], pin_cap)), pad_at(m, r[u], pin_cap)
                if not (rc[0] < -1e-6 or rc[2] > WC + 1e-6 or rc[3] > 1e-6) and abs(pc_[0] - pu_[0]) + abs(pc_[1] - pu_[1]) <= 2.7:
                    placed = True
                    break
                del m.parts[r[c]]
            except (ValueError, KeyError):
                m.parts.pop(r[c], None)
            del m.parts[r[u]]
        if not placed:
            pour(m, [r[u]], [zone], why_, near_)
            pour(m, [r[c]], [zone], "VCAP / CAP capacitor inside the cell, as near its pin as the zone allows", pad_at(m, r[u], pin_cap))
        m.decouple(r[c], r[u], "%d VCAP" % pin_cap, "W", 2.0)
    pour(m, [r["cmid"]], [zone], "middle-node capacitor (%s to GND) at the controller's VS / C pins (lm7480.md)" % mid, pad_at(m, r["uc"], 10))
    tpn = (WC - 2.0, -1.5)
    for grp in order.split(","):
        if grp == "jp":
            pour(m, [r["jp"]], [zone], "fallback level B link across the Dd pair, pack node to BAT_BANK, NOT FITTED (pack_isolation_a2.md 4.2)", (WC - 4.0, -1.5))
        elif grp == "caps":
            pour(m, [r["cpk"], r["cbank"], r["cchg"]], [zone], "node capacitors: pack node, BAT_BANK at the Dd drains, CHG_IN at the Dc source", (WC / 2, -Z + 1.0))
        elif grp == "ren":
            for rr_ in r["ren"]:
                m.fill([rr_], zone, "EN feed resistors (Dd EN from the pack node, D-056) / Dc EN pull-down and series resistor", None, (WC / 2, -Z / 2), gap=0.1)
        elif grp == "tp":
            pour(m, r["tp"], [zone], "pack-node test pad and the three EN test pads (bring-up test T13)", tpn)
    m.unblock()
    bx = m.box(list(m.parts))
    top = min(0.0, max(m.rect(p_)[3] for p_ in m.parts))
    m.box_extra = [(0.0, -depth, WC, max(top, fy0 + FIELD_SQ))]
    m.keepout("LANE name=pk net=%s amps=%g layer=top dir=x node=%s :: pack-node strip joining the Dd sources and the sources of the HGATE FET %s, %.1f mm; the pack node enters it from the N edge through the free entry lane" % (
        pk, PKA, r["dda"], r["dc2"], PKW), lx0, -yf, WC, -Z)
    m.keepout("LANE name=chgin net=%s amps=8.5 layer=top dir=y node=%s :: D-044 charge path between the shunt %s and the Dc source pads, %.1f mm along the cell's W edge past the HGATE FET (8.5 A, 1.9 mm at 2 oz, trace_widths.md section 1)" % (
        chgin, r["sh"], r["sh"], LW), 0.0, -yf, LW, -Z)
    m.port("%s (pack node) from its front end, through the entry lane onto the strip" % pk, entry_x, 0.0, "N", 12.7, PKW, "pack node 12.7 A: 6.6 mm; the entry lane is %.1f mm" % EW)
    da, db = pad_at(m, r["dda"], "BAT_BANK"), pad_at(m, r["ddb"], "BAT_BANK")
    m.port("BAT_BANK (drains of the Dd pair) onto the bank lane", (da[0] + db[0]) / 2, -depth, "S", 12.7, 6.6, "both drain tabs at the far edge")
    sc = pad_at(m, r["sh"], "CHG_BUS")
    m.port("CHG_BUS (charger rail) onto the shunt's CHG_BUS pad, from a via field in the free square N of it", sc[0], 0.0, "N", 8.5, 1.9, "charger rail 8.5 A (_shared.yaml), from the bottom trunk")
    if inst:
        m.instances = inst
    m.extra["chg_field_square"] = dict(note="kept free of parts for the CHG_BUS via field (9 vias) at the shunt's CHG_BUS pad", rect=[0.0, round(fy0, 3), round(max(FIELD_SQ, s_[2]), 3), round(fy0 + FIELD_SQ, 3)])
    m.note("Round 29 (%s): scripts/build_modules_v8.py cell8, from build_modules_v7.cell (dock path); small-part zone %.2f mm." % (NL, Z))
    m.note("D-044 / D-050: back-to-back charge pair %s (DGATE, source %s) + %s (HGATE, source %s), common drain %s = LM74800 %s C / VS; shunt %s between CHG_BUS and %s in the cell; %s exposed pad floats (lm7480.md p.3): no via under it." % (
        r["dc"], chgin, r["dc2"], pk, mid, r["uc"], r["sh"], chgin, r["uc"]))
    return m


A = dict(dda="Q305", ddb="Q306", dc="Q307", dc2="Q308", ua="U302", ub="U303", uc="U304", ca="C306", cb="C307", cc="C308", cmid="C312", cpk="C309", cbank="C310", cchg="C311",
         ren=["R314", "R315"], tp=["TP307", "TP308", "TP309", "TP310"], jp="JP302", sh="R317")
P = dict(dda="Q403", ddb="Q404", dc="Q405", dc2="Q408", ua="U405", ub="U406", uc="U407", ca="C410", cb="C411", cc="C412", cmid="C416", cpk="C413", cbank="C414", cchg="C415",
         ren=["R421", "R422", "R429", "R430"], tp=["TP404", "TP405", "TP406", "TP407"], jp="JP401", sh="R423")
ZONE = float(os.environ.get("V8_ZONE", "23.0"))      # searched DOWN from here; the smallest that pours is kept


def iso_cells():
    out = []
    for nm, r, pk, mid, chgin, ex, inst, title in (
            ("b03_iso_v8", A, "PK_A1", "A1_DC_MID", "A1_CHG_IN", 16.05, [{"name": "A1 isolation cell", "ref_offset": 0}, {"name": "A2 isolation cell", "ref_offset": 20}],
             "B3 isolation cell of an A pack (D-050): Dd pair, LM74800 back-to-back charge pair with its shunt (D-044), node capacitors, fallback link"),
            ("b04_iso_v8", P, "P1_PK", "P1_DC_MID", "P1_CHG_IN", 11.0, [{"name": "P1 isolation cell (dock R)", "ref_offset": 0}],
             "B4 isolation cell of the dock R pack: Dd pair, LM74800 back-to-back charge pair with its shunt (D-044), node capacitors, fallback link; entry lane in the middle (11.0 as V7): the cell must stand 5.9 mm from the charger for the OV barrier strip and its entry must land on the pack-node strip E of the HGATE FET"),
            ("b04_iso_l_v8", P, "P1_PK", "P1_DC_MID", "P1_CHG_IN", 16.05, [{"name": "P2 isolation cell (dock L)", "ref_offset": 30}],
             "B4 isolation cell of the dock L pack (refs + 30): as b04_iso_v8 with the entry lane at the far end, so that the small parts pour into one 7.8 mm column (the dock L front end follows the cell)")):
        last, err = None, None
        for z in [ZONE - 0.25 * k for k in range(0, 41)]:      # every height from ZONE down to ZONE - 8 is tried (the greedy pour is not monotonic); the smallest that pours is kept
            try:
                m = cell8(nm, "B03" if nm.startswith("b03") else "B04", title, r, pk, mid, chgin, z, ex, inst=inst)
                m.free_check()
                fl = module_fails(m)
                if fl:
                    err = "Z %.2f: %s" % (z, fl[0])
                    continue
                last = m
            except (ValueError, KeyError) as e:
                err = e
        if last is None:
            raise SystemExit("%s: no zone height from %.2f works: %s" % (nm, ZONE, err))
        out.append(last)
    return out


# =====================================================================================================================================================
def bar():
    """build_modules_v7.bar without C503 .. C506 and with U502 + C507 in a monitor row as deep as U502's courtyard; D301 W of the lane's E end."""
    m = Module("b03_bar_v8", "B03", "B3 / B5 bank bar (D-044 / D-055): 12.7 A bank lane, shunt R501 + monitor U501, bus TVS D301, charge-current monitor U502 + C507; load exit = VBAT_SYS at the shunt")
    BARH, WB, VLW = 6.6, 33.0, 6.6
    put(m, "R501", 0.0, BARH / 2, "VBAT_SYS", "W", "bank shunt lying across the W end of the bank lane: BAT_BANK pad E inside the lane = the bank node, VBAT_SYS pad W on the load exit lane (ina228.md section 9: Kelvin pair from the inner pad edges)")
    XL = VLW + 0.15
    m.parts["R501"]["x"] = round(VLW + 0.075, 3)
    pb, ps = pad_at(m, "R501", "BAT_BANK"), pad_at(m, "R501", "VBAT_SYS")
    assert pb[0] > XL and ps[0] < VLW, (pb, ps)
    m.lane("bank", XL, -BARH, WB, 0.0)
    m.lane("vload", 0.0, -BARH, VLW, 0.0)
    XT = float(os.environ.get("V8_BAR_TVS_X", "24.0"))      # TVS centre from the W edge (V7: WB - 3.35 = 29.65): 6 mm in from the E end, clear of post S3
    for rot in (90, 270):
        m.at("D301", XT, 0, rot, "battery bus TVS upright across the bank lane's S edge, %.1f mm from the E end (round 29: clear of post S3): cathode pad in the lane, ground pad below (D-029)" % (WB - XT))
        k_, a_ = pad_at(m, "D301", "BAT_BANK"), pad_at(m, "D301", "GND")
        if k_[1] > a_[1]:
            break
        del m.parts["D301"]
    a_ = pad_at(m, "D301", "GND")
    m.parts["D301"]["y"] = round(m.parts["D301"]["y"] - (a_[1] - (-BARH - 0.15 - 1.65)), 3)
    d3 = m.rect("D301")
    if d3[3] > 0:
        m.parts["D301"]["y"] = round(m.parts["D301"]["y"] - d3[3], 3)
    d3 = m.rect("D301")
    yb = -BARH - 0.15
    m.at("U501", 0, 0, 0, "battery monitor under the shunt, sense pins 9 / 10 toward it (ina228.md section 9, Figure 10-1; INA237 same land, D-058)")
    u = m.rect("U501")
    m.parts["U501"]["x"] = round(m.parts["U501"]["x"] - u[0] + 0.0, 3)
    m.parts["U501"]["y"] = round(m.parts["U501"]["y"] - (u[3] - yb), 3)
    u = m.rect("U501")
    HR = max(u[3] - u[1], M.K["VQFN16"]["cl"]) + 0.2
    zone = (0.0, yb - HR, d3[0] - 0.05, yb)
    p6 = pad_at(m, "U501", 6)
    m.pad_to("C502", "PI_3V3", (u[2] + 0.46, p6[1]), 90, "VS bypass AT pin 6, against the IC's E edge (ina228 layout item 2)")
    c2 = m.rect("C502")
    if c2[1] < u[1]:
        m.parts["C502"]["y"] = round(m.parts["C502"]["y"] + (u[1] - c2[1]), 3)
    m.decouple("C502", "U501", "6 VS", "E", 2.0)
    pour(m, ["C501", "R502", "R503"], [zone], "INA237 input filter beside the IC at pins 9 / 10, at the end of the Kelvin pair", (u[2] + 1.0, (u[1] + u[3]) / 2))
    pour(m, ["U502"], [zone], "D-044 charge-current monitor PAC1954 in the monitor row: its four SENSE pairs run on inner 2 under the bank lane to the four shunts in the cells (critic overnight_5 M1)", (zone[2] - 3.0, yb - HR / 2))
    m.hug("C507", "U502", 2, "U502 VDD bypass at pin 2 (pac1954.md p.18: 100 nF near the IC)")
    m.decouple("C507", "U502", "2 VDD", "W", 2.0)
    zone_e = (d3[2] + 0.05, yb - HR, WB, yb)
    pour(m, ["TP305"], [zone, zone_e], "ground test pad beside the monitor (ground truth 16.3)", (u[2] + 6.0, (u[1] + u[3]) / 2))
    m.unblock()
    m.at("TP302", (m.rect("R501")[2] + d3[0]) / 2, -BARH / 2, 0, "BAT_BANK test pad on the bank lane copper (ground truth 16.3)")
    m.at("TP501", 1.25, -BARH + 1.25, 0, "VBAT_SYS test pad on the load exit lane copper, below the shunt's system pad (ground truth 16.3)")
    bx = m.box(list(m.parts))
    bx = (0.0, min(bx[1], -BARH), WB, 0.0)
    m.box_extra = [bx]
    m.keepout("LANE name=bank net=BAT_BANK amps=12.7 layer=top dir=x node=R501 :: bank bar: %.1f mm of top copper for 12.7 A on one layer, from the shunt's bank pad to the E edge; the cells' Dd drains land on it, the dock feeds reach its ends" % BARH, XL, -BARH, WB, 0.0)
    m.keepout("LANE name=vload net=VBAT_SYS amps=12.7 layer=top dir=y node=R501 :: load exit (VBAT_SYS, D-033): %.1f mm of top copper from the shunt's system pad straight to the N edge" % VLW, 0.0, -BARH, VLW, 0.0)
    m.port("BAT_BANK (bank lane; the cells' Dd drains land on it from N, the dock feeds reach its ends)", (XL + WB) / 2, 0.0, "N", 12.7, BARH, "BAT_BANK 12.7 A: 6.6 mm, the declared lane 'bank'")
    m.port("VBAT_SYS (load exit; also the fallback level B landing from JP104)", VLW / 2, 0.0, "N", 12.7, VLW, "VBAT_SYS 12.7 A: the declared lane 'vload' at the W end")
    gd = pad_at(m, "D301", "GND")
    m.port("GND (star point at the hub)", gd[0], bx[1], "S", 15, 8.3)
    m.port("I2C_A, PI_3V3 (U501, U502)", m.parts["U501"]["x"], bx[1], "S")
    m.port("SENSE1..4 +/- of U502 (four Kelvin pairs from the cell shunts, inner 2)", m.parts["U502"]["x"], bx[1], "S")
    m.note("Round 29 (%s): C503 .. C506 removed (D-055); U502 PAC1954 + C507 added (D-044) in a %.2f mm monitor row; D301 %.1f mm from the E end." % (NL, HR, WB - XT))
    m.note("ina228.md section 9 (p.39), Figure 10-1: Kelvin connection from the inner pad edges of R501 straight to pins 10 / 9 through R502 / R503 + C501; VS bypass at pin 6.")
    return m


# =====================================================================================================================================================
CHG_NEW = ["Q110", "Q111", "R162", "R163", "R171", "R172", "U106", "C154", "C155", "R174", "R175"]


def charger():
    """build_modules_v7.charger's source edits + the D-047 / D-049 / D-051 parts in the quiet side; depth searched downward as in V7."""
    src = open(os.path.join(PL, "defs", "b01_charger.py")).read()
    src = src.replace('Module("b01_charger_" + variant, "B01",', 'Module("b01_charger_" + variant + "_v8", "B01",')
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
    src = src.replace('wparts = ["C116", "C117", "R107", "R108", "R109", "R118"]', 'wparts = ["C116", "C117", "R107", "R108", "R109"] + (["R161"] if "R161" in M.intent() else []) + ["R118"]')
    src = src.replace('"R111", "R112", "R113", "R119", "R120", "R140", "R114", "R115", "R116", "R137",', '"R111", "R112", "R113", "R119", "R120", "R140", "R114", "R137",')
    # round 29: the D-047 ICHG legs beside R114, the D-049 TS divider and the D-051 I2C buffer group, poured after the V7 quiet-side parts
    anchor = '    jr = m.rect("JP101")\n'
    assert anchor in src
    src = src.replace(anchor, '''    m.fill(%r, quiet, "round 29 (D-047 / D-049 / D-051): ICHG legs Q110 / Q111 + R162 / R163 beside R114 at the ICHG pin (priority 8, short ground return), TS fixed divider R171 / R172 at pin 8, I2C buffer U106 with its bypasses and A-side pull-ups at pins 1 / 2", None, (0.0, u[1] - 2.0))
''' % CHG_NEW + anchor)
    best = None
    for depth in [47.0 - 0.5 * k for k in range(0, 13)]:
        code = src.replace('DEPTH = {"a": 47.0, "b": 46.0}', 'DEPTH = {"a": %.2f, "b": 46.0}' % depth)
        ns = {"__name__": "b01_charger_v8", "M": M}
        exec(compile(code, "b01_charger_v8", "exec"), ns)
        try:
            m = ns["build"]("a")
            m.free_check()
            bx = m.box(list(m.parts))
            if bx[3] - bx[1] > depth + 0.01:
                break
            best = m
        except (ValueError, KeyError) as e:
            print("charger depth %.1f: %s" % (depth, e))
            break
    if best is None:
        raise SystemExit("charger: no depth works")
    best.note("Round 29 (%s): V7 charger + Q110 / Q111 / R162 / R163 (D-047), R171 / R172 (D-049), U106 / C154 / C155 / R174 / R175 (D-051) in the quiet side; C113 1206 (D-055)." % NL)
    return best


# =====================================================================================================================================================
def ovp():
    """D-046 charger-output OV barrier: U105 LM74800 with Q109 (HGATE, source CHG_BUS) and Q108 (DGATE, source CHG_LINK), drain to drain
    (CHG_OVP_MID one copper island). A 5.9 mm strip (the TDSON-8 courtyard is 5.9 x 7.44, upright) for the gap between the charger's exit corner and
    the dock R cell; y up = board up at rot 0. Bottom: a free square for the CHG_BUS via field, over the bottom trunk (the rail starts there).
    Q109 above it (sources down), Q108 above Q109 (sources up), the controller directly over Q108's source / gate row (DGATE and A short,
    lm7480.md layout order) beside a 1.9 mm CHG_LINK lane along the strip's W edge, the test pads, and a free square for the CHG_LINK via field at
    the top: CHG_LINK comes from JP101 pin 2 (charger exit corner) on the bottom layer."""
    m = Module("b01_ovp_v8", "B01", "Charger-output over-voltage barrier (D-046): LM74800 U105 + BSC070N10LS5 pair Q108 / Q109, CAP / VS / input / output capacitors, OV ladder, EN, test pads")
    W, LWL = 5.9, 1.9
    y = FIELD_SQ
    m.lane("f_bus", 0.0, 0.0, W, y)
    put(m, "Q109", W / 2, -(y + 3.72), "CHG_BUS", "S", "HGATE FET of the barrier upright, source pads (CHG_BUS) S onto the via-field square over the bottom trunk, drain tab N")
    q9 = m.rect("Q109")
    m.parts["Q109"]["y"] = round(m.parts["Q109"]["y"] + (y - q9[1]), 3)
    q9 = m.rect("Q109")
    put(m, "Q108", W / 2, -(q9[3] + 3.72), "CHG_LINK", "N", "DGATE FET of the barrier upright drain to drain with Q109 (CHG_OVP_MID one copper island), source / gate pads (CHG_LINK) N toward U105")
    q8 = m.rect("Q108")
    m.parts["Q108"]["y"] = round(m.parts["Q108"]["y"] + (q9[3] - q8[1]), 3)
    q8 = m.rect("Q108")
    m.lane("l_link", 0.0, q8[3], LWL, q8[3] + 30.0)
    zone = (LWL + 0.15, q8[3], W, q8[3] + 30.0)
    m.fill(["U105"], zone, "LM74800 directly over Q108's source / gate row: DGATE (1) and A (2) short (lm7480.md layout order); HGATE (8) and OUT (9) run down the strip edge to Q109 (slow load-switch drive)", None, (W / 2, q8[3]))
    m.hug("C147", "U105", 11, "CAP to VS at pins 11 / 10 (lm7480.md section 5)")
    rc = m.rect("C147")
    if rc[0] < zone[0] - 1e-6 or rc[2] > W + 1e-6:
        del m.parts["C147"]
        pour(m, ["C147"], [zone], "CAP to VS at pins 11 / 10, as near as the strip allows", pad_at(m, "U105", 11))
    m.decouple("C147", "U105", "11 CAP", "N", 2.0)
    pour(m, ["C148", "C149", "C153"], [zone], "VS to GND at pin 10, CHG_LINK (A) to GND at pin 2, CHG_BUS (OUT) to GND at pin 9", pad_at(m, "U105", 10))
    pour(m, ["R164", "R165", "R173"], [zone], "OV ladder (CHG_OVP_SW - OV - GND) and EN from VS at pins 4 / 5 / 6; the OV node kept short", pad_at(m, "U105", 5))
    top = max(m.rect(p_)[3] for p_ in m.parts if not p_.startswith("_"))
    m.at("TP116", 1.25, top + 0.05 + 1.25, 0, "CHG_LINK test pad on the CHG_LINK lane (ground truth 16.3)")
    m.at("TP115", W - 1.25, top + 0.05 + 1.25, 0, "U105 EN test pad (ground truth 16.3)")
    top = top + 0.05 + 2.5
    m.unblock()
    m.box_extra = [(0.0, 0.0, W, top + FIELD_SQ)]
    m.keepout("LANE name=link net=CHG_LINK amps=8.5 layer=top dir=y node=Q108 :: CHG_LINK from the via-field square at the N end down the W edge past U105 onto Q108's sources, %.1f mm (8.5 A, 1.9 mm at 2 oz)" % LWL, 0.0, q8[3], LWL, top)
    m.keepout("LANE name=flink net=CHG_LINK amps=8.5 layer=top dir=x node=Q108 :: free square for the CHG_LINK via field (9 vias at 1.3 mm) where the bottom feed from JP101 pin 2 comes up", 0.0, top, W, top + FIELD_SQ)
    m.keepout("LANE name=fbus net=CHG_BUS amps=8.5 layer=top dir=x node=Q109 :: free square for the CHG_BUS via field (9 vias at 1.3 mm) at Q109's sources, over the bottom trunk", 0.0, 0.0, W, FIELD_SQ)
    m.extra["field_squares"] = dict(note="kept free of parts: CHG_BUS field (S end, over the bottom trunk) and CHG_LINK field (N end, from JP101 pin 2 on the bottom)",
                                    bus=[0.0, 0.0, W, FIELD_SQ], link=[0.0, round(top, 3), W, round(top + FIELD_SQ, 3)])
    m.port("CHG_BUS (to the bottom trunk through the field square at the S end)", W / 2, 0.0, "S", 8.5, 1.9)
    m.port("CHG_LINK (from JP101 pin 2 through the field square at the N end, bottom layer)", W / 2, top + FIELD_SQ, "N", 8.5, 1.9)
    m.note("D-046 (calcs/ov_barrier.md): U105 opens the charger output above 15.98 .. 17.02 V; in a shorted-Q101 fault CHG_LINK / CHG_OVP_MID sit at the string voltage (52 V cold): 0.6 mm to other nets (NEW_PARTS_D046.md).")
    m.note("Layout items for Phase 4: HGATE (pin 8) and OUT (pin 9) run about %.0f mm down the strip edge to Q109's gate / source (HGATE is the slow load-switch drive; DGATE and A are short); U105's RTN pad floats, no copper of another net and no via under it." % (q8[3] - q9[1]))
    m.loop("barrier pass path", ["Q108", "Q109"], "series pass, not a switching loop")
    return m


# =====================================================================================================================================================
def ts():
    """build_modules_v7.ts2 + the A1 window comparator U104 group E of the shared threshold string (R146 .. R148)."""
    m = Module("b01_ts_v8", "B01", "Pack temperature window comparators: A2 (U102, with divider, threshold string, filters, hysteresis) and A1 (U104, D-050) on the shared taps, flat strip")
    m.at("U102", 0, 0, 0, "A2 window comparator: open-drain outputs (pins 1, 7) on A2_CHG_EN (D-050)")
    m.hug("C139", "U102", 8, "supply bypass at pin 8 (tlv7022.md section 9 item 1)")
    m.decouple("C139", "U102", "8 VCC", "N", 2.0)
    u = m.rect("U102")
    H = 7.6
    yc = (u[1] + u[3]) / 2
    LEN = float(os.environ.get("V8_TS_E", "26.0"))
    box = (u[0] - 16.0, yc - H / 2, u[2] + LEN, yc + H / 2)
    m.fill(["R150", "C142", "R155", "C143", "R158"], box, "input filters and the cold-tap feed at the comparator inputs (pins 2, 3, 5)", None, (u[0] - 1.0, yc))
    m.fill(["R146", "R147", "R148", "C144", "C145", "R156", "R157"], box, "threshold string with its tap capacitors, hysteresis feedback", None, (u[2] + 1.0, yc))
    m.fill(["R144", "R145", "R154", "R149", "R151", "D108", "D109"], box, "A2 divider, lead series position, bench stand-in and the two NOT FITTED clamps toward the J102 end", None, (u[0] - 6.0, yc))
    xs = max(m.rect(p_)[2] for p_ in m.parts)
    m.fill(["U104"], box, "A1 window comparator (D-050) E of the shared threshold string R146 .. R148", None, (xs + 3.0, yc))
    vcc = next(c for c in ("C150", "C151", "C152") if "CHG_REGN" in [n for n in M.pad_nets(c, M.pads_of(c, M.kind_of(c)[0])[0])])
    m.hug(vcc, "U104", 8, "supply bypass at pin 8 (tlv7022.md section 9 item 1)")
    m.decouple(vcc, "U104", "8 VCC", "N", 2.0)
    u4 = m.rect("U104")
    rest = [c for c in ("C150", "C151", "C152") if c != vcc] + ["R166", "R167", "R176", "R168", "R169", "R177", "R178"]
    m.fill(rest, box, "A1 comparator input filters, divider taps, hysteresis feedback from A1_CHG_EN / A2_CHG_EN (6.8 M) and the REGN pull-ups R177 / R178 at the outputs", None, ((u4[0] + u4[2]) / 2, yc))
    bx = m.box(list(m.parts))
    m.port("CHG_REGN, CHG_TS2_LEAD from J102, CHG_TS1 taps; A1_CHG_EN / A2_CHG_EN to the A cells (U304 / U324 pin 6)", m.parts["U102"]["x"], bx[1], "S")
    m.note("Round 29 (%s): b01_ts2_v7's parts re-poured in the same %.1f mm strip with the D-050 A1 comparator U104 and its ten parts E of the threshold string." % (NL, H))
    return m


# =====================================================================================================================================================
def pv():
    """defs/b02_b07_b13_b15.pv (round 19, untouched) re-run with the second PV TVS D204 (D-053) directly beside D201 (module S = board up, toward the
    band), both upright across PV_POS / PV_NEG with their pads in line, so that the copper to both is equal; the PV+ test pad TP201 that stood
    there is poured beside the fuse instead. Same parts otherwise, same order of the power flow (J201 -> F201 -> D201 / D204 -> charger)."""
    m = Module("b02_pv_v8", "B02", "B2 PV input protection: fuse, two TVS (D-053), reverse-polarity FET in the return")
    m.at("F201", 0, 0, 0, "PV fuse first after the header: W end from J201 circuit 3, E end = PV_POS")
    m.next("D201", "F201", "E", 1.2, 90, 0, "5 kW TVS across PV_POS / PV_NEG right after the fuse, before anything else sees the surge; needs copper at both pads (5.0smdj54ca.md note: rating assumes 8 x 8 mm copper)", align="hi")
    m.next("D204", "D201", "S", 0.2, 90, 0, "second 5 kW TVS (D-053) beside D201, same turn, pads in line with D201's: equal PV_POS / PV_NEG copper to both (D-055 surge share)", align="lo")
    m.next("Q201", "F201", "S", 1.4, 180, 0, "reverse-polarity FET in the PV return: drain (PV_NEG) W toward the header, source (GND) E", align="lo")
    m.next("D202", "Q201", "S", 0.6, 0, 0, "12 V gate clamp at the FET gate / source", align="lo")
    m.next("R202", "D202", "E", 0.3, 0, 0, "gate discharge at the FET")
    m.next("R201", "D202", "S", 0.5, 0, 0, "gate feed from PV+, 100 V class: kept 0.5 mm from other copper (5.6: clearance on PV nets)", align="lo")
    m.next("TP202", "R201", "E", 0.2, 0, 0, "test pad PV return (not ground)")
    bx = m.box(list(m.parts))
    m.fill(["TP201"], bx, "test pad PV+ after the fuse, beside the fuse's PV_POS end (round 29: its place beside D201 is D204's)", None, (m.rect("F201")[2], m.rect("F201")[1]))
    bx = m.box(list(m.parts))
    m.fill(["D203"], (bx[0], bx[1] - 3.6, bx[2], bx[3]), "gate turn-off diode across R201 (anode gate net, cathode PV_POS)", None, (m.parts["R201"]["x"], m.rect("R201")[1] - 1.0))
    bx = m.box(list(m.parts))
    m.fill(["TP203"], (bx[0], bx[1] - 3.3, bx[2], bx[3]), "landing pad pair PV_POS / GND (plated holes, NOT populated; STOP note in the netlist)", None, (bx[2] - 4.0, bx[1] - 1.5))
    bx = m.box(list(m.parts))
    m.port("PV_CONN_P from J201 circuit 3", bx[0], m.parts["F201"]["y"], "W", 7.3, 3.1, "PV input 7.3 A")
    m.port("PV_NEG from J201 circuit 1", bx[0], m.parts["Q201"]["y"], "W", 7.3, 3.1)
    m.port("PV_POS to the charger (and the always-on solar leg)", bx[2], m.parts["D201"]["y"], "E", 7.3, 3.1)
    m.port("GND", bx[2], m.parts["Q201"]["y"], "E", 7.3, 3.1)
    m.keepout("PV nets up to 87 V clamp: 1.0 mm or more to any other net (D-054), no low-voltage part inside this box", bx[0], bx[1], bx[2], bx[3])
    m.note("Round 29 (%s): defs/b02_b07_b13_b15.pv re-run by scripts/build_modules_v8.py with D204 (D-053) beside D201; TP201 moved beside the fuse." % NL)
    m.note("No TI layout example applies; arrangement follows the power flow (19.1: PV connector -> PV protection -> charger); PV clearance 1.0 mm (D-054).")
    m.need("W side: both PV wires from conn_pv. E side: PV_POS and GND to the charger's W side.")
    m.need("Nothing at battery voltage or 3.3 V may sit inside or cross this box.")
    return m


def adc():
    def add(m):
        u = m.rect("U465")
        m.at("R1212", 0, 0, 0, "SL_IMON to GND (D-052, 1.30 k): the IMON divider leg at AIN2")
        rr = m.rect("R1212")
        bx = m.box(list(m.parts))
        m.parts["R1212"]["x"] = round(m.parts["R1212"]["x"] + (bx[2] + 0.05 - rr[0]), 3)
        m.parts["R1212"]["y"] = round(m.parts["R1212"]["y"] + ((u[1] + u[3]) / 2 - (rr[1] + rr[3]) / 2), 3)
    return rebuild("b04_adc", "b04_adc_v8", add=add, note="R1212 (D-052) at the E end beside AIN2.")


def pi():
    def change(m):
        # the 0402 sat in a 0.92 mm slot between U1001's N edge and the input-capacitor row, directly across pins 8 / 9 (tps56837.md Figure 7-18):
        # no 0603 place elsewhere keeps the 2.0 mm decoupling limit (searched). The capacitor row and everything N of U1001 move N by what the
        # 0603 needs (1.46 - 0.92 mm), the 0603 takes the old 0402 place; the module grows by that much (the layout lowers it, its top edge stays).
        u = m.rect("U1001")
        above = [ref for ref in m.parts if ref != "C1010" and m.rect(ref)[1] >= u[3] - 1e-3]
        c = m.rect("C1010")
        slot = min(m.rect(ref)[1] for ref in above if m.rect(ref)[0] < c[2] and m.rect(ref)[2] > c[0]) - u[3]
        dy = round(1.46 - slot + 0.01, 3)
        for ref in above:
            m.parts[ref]["y"] = round(m.parts[ref]["y"] + dy, 3)
        for q in m.ports:
            if q["y"] >= u[3] - 1e-3:
                q["y"] = round(q["y"] + dy, 3)
        m.parts["C1010"]["rot"] = 0 if m.parts["C1010"]["rot"] % 180 == 0 else 180
        c = m.rect("C1010")
        m.parts["C1010"]["y"] = round(m.parts["C1010"]["y"] + (u[3] - c[1]), 3)
        m.note("Round 29: C1010 0603 (D-055) in its 0402 place across pins 8 / 9; the input-capacitor row and the parts N of U1001 moved %.2f mm N." % dy)
    return rebuild("b10_pi_a_v7", "b10_pi_a_v8", change=change, note="C1010 at the 0603 land of D-055 (was 0402) in its old place across pins 8 / 9; the capacitor row N of U1001 moved N to make room.")


def audiomoth():
    return rebuild("ui_audiomoth", "ui_audiomoth_v8", drop=("R1403",), note="R1403 dropped: not in the netlist (critic overnight_5 L1).")


def rail():
    """defs/b03_iso.rail (round 22, untouched) in two rows instead of three: JP104 at the E end of the near row with its VBAT_SYS pad E (toward the bar's
    load exit when turned 180), the clamp D107 lying W of it; JP103, the landing pad pair TP112 and the bleed R143 in the far row."""
    m = Module("b01_rail_v8", "B01", "B1 charger rail parts at the cells: negative clamp, bleed, landing pads, the two NOT FITTED fallback links (V4, D-028), two rows")
    put(m, "JP104", 0.0, 0.0, "VBAT_SYS", "E", "fallback level B link CHG_BUS to VBAT_SYS, NOT FITTED: VBAT_SYS pad E toward the bar's load exit")
    m.next("D107", "JP104", "W", 0.3, 0, 0, "CHG_BUS negative clamp (anode GND, cathode CHG_BUS) lying W of JP104", align="hi")
    m.next("JP103", "JP104", "S", 0.3, 0, 0, "fallback level A link CHG_BUS to PK_A1, NOT FITTED", align="hi")
    m.next("TP112", "D107", "S", 0.3, 0, 0, "landing pad pair CHG_BUS / GND (plated holes, NOT populated; STOP note in the netlist)", align="hi")
    m.next("R143", "D107", "W", 0.2, 0, 0, "CHG_BUS bleed 22 k", align="hi")
    bx = m.box(list(m.parts))
    k = pad_at(m, "D107", "CHG_BUS")
    m.port("CHG_BUS (charger rail)", k[0], bx[3], "N", 8.5, 1.9, "charger rail 8.5 A")
    a = pad_at(m, "JP103", "PK_A1")
    m.port("PK_A1 (fallback level A, link NOT FITTED)", bx[2], a[1], "E", 8.5, 1.9)
    v = pad_at(m, "JP104", "VBAT_SYS")
    m.port("VBAT_SYS (fallback level B, link NOT FITTED) to the shunt's system pad", bx[2], v[1], "E", 8, 1.8)
    m.note("Round 29 (%s): defs/b03_iso.rail's parts in two rows (9.5 mm, was 11.5) for the band over the dock R cell, whose zone grew for the D-044 shunt." % NL)
    m.need("Beside the dock R cell top and the bank bar's W end: CHG_BUS, PK_A1 and VBAT_SYS all within reach.")
    return m


BUILD = {"b03_bar_v8": bar, "b01_charger_a_v8": charger, "b01_ovp_v8": ovp, "b01_ts_v8": ts, "b02_pv_v8": pv, "b04_adc_v8": adc, "b10_pi_a_v8": pi,
         "ui_audiomoth_v8": audiomoth, "b01_rail_v8": rail}


def main():
    only = set(sys.argv[1:])
    for nm, fn in BUILD.items():
        if only and nm not in only:
            continue
        out = fn().build()
        bb = out["bounding_box"]
        print("%-18s %3d parts  %6.2f x %5.2f  %6.0f mm2 (courtyards %6.0f)" % (out["module"], len(out["parts"]), bb["w"], bb["h"], bb["area_mm2"], out["courtyard_area_sum_mm2"]))
    if not only or only & {"b03_iso_v8", "b04_iso_v8", "b04_iso_l_v8"}:
        for m in iso_cells():
            out = m.build()
            bb = out["bounding_box"]
            print("%-18s %3d parts  %6.2f x %5.2f  %6.0f mm2 (courtyards %6.0f)" % (out["module"], len(out["parts"]), bb["w"], bb["h"], bb["area_mm2"], out["courtyard_area_sum_mm2"]))


if __name__ == "__main__":
    main()
