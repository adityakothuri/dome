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
import re
import sys
import time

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
    keep_ = {k: copy.deepcopy(getattr(m, k)) for k in ("kelv", "lids") if hasattr(m, k)}      # round 32b: build() shifts these in place (modlib)
    with tempfile.TemporaryDirectory() as td:
        M.MOD_DIR = td
        try:
            out = m.build()
        finally:
            M.MOD_DIR = old
            for k, v in keep_.items():
                setattr(m, k, v)
    return CC.check_module(out, _IV)[0]

NL = "netlist D-046..D-060 (HEAD ef9746b)"
# round 36 (coordinator, found while rendering): J1201 is a JST B2PS-VH (B12_starlink.yaml V6b), not a Mini-Fit: its own kind, body 7.86 wide, 10.9 deep,
# 8.5 high (jst_vh.pdf p.3), courtyard 8.86 x 17.25 and pads read from KiCad's Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal (state/footprints.md
# row J1201, PASS). Mated plug room in front of the face: NOT ON FILE (VH p.4 '(20.5)' unexplained), the Mini-Fit plug keep-out is kept (ASSUMED).
M.kind("JSTVH_2", 7.86, 10.9, 8.5, (8.86, 17.25), "JST VH B2PS-VH (jst_vh.pdf p.3 / p.4; KiCad JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal)", cy=(8.86, 17.25))
M.REF_KIND["J1201"] = "JSTVH_2"
M.EDGE_CONN = tuple(M.EDGE_CONN) + ("JSTVH",)
WSON = B7.WSON
DFN = "copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL"
# ---- parts of D-044 .. D-060 the round-27 tables do not know (footprints of state/LIBRARY_V7.md; modlib.py is not edited)
M.kind("VQFN16", 3.0, 3.0, 1.0, (3.4, 3.4), src="PAC1954 VQFN-16 3 x 3 (pac1954.md section 1, p.84); courtyard 4.2 x 4.2 read from Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm", cy=(4.2, 4.2))
M.REF_KIND.update({"U105": "WSON12", "U304": "WSON12", "U324": "WSON12", "U502": "VQFN16", "U106": "VSSOP8", "R1212": "R0603", "U501": "VSSOP10", "D1205": "SOD323", "C1212": "C0603", "R1213": "R0603"})      # U501: INA237AIDGSR, the INA228 land (D-058, NEW_PARTS_D046.md)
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
    "D205": ("Diode_SMD:D_SMC", "5.0SMDJ54A (D-062, NEW_PARTS_D061.md: the land pattern of D201 / D204)"),
    "D206": ("Diode_SMD:D_SMC", "5.0SMDJ54A (D-062, NEW_PARTS_D061.md: the land pattern of D201 / D204)"),
    "Q112": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL, the footprint of Q105"),
    "Q115": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL (D-070)"), "Q116": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL (D-070)"),
    "Q117": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL (D-070)"),
    "D207": ("Package_TO_SOT_SMD:TO-277A", "FSV12100V (D-069), the footprint of D103 / D104"),
    "C160": ("copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD", "100SXV15M, the footprint of C101 (D-069)"),
    "D1205": ("Diode_SMD:D_SOD-323", "BAT54HT1G as D1202 (D-068)"),
    "D110": ("Diode_SMD:Nexperia_CFP3_SOD-123W", "PMEG10010ELRX, the footprint of D101 (D-075)"),
    "D111": ("Diode_SMD:Nexperia_CFP3_SOD-123W", "PMEG10010ELRX, the footprint of D101 (D-075)"),
    "D112": ("Diode_SMD:Nexperia_CFP3_SOD-123W", "PMEG10010ELRX, the footprint of D101 (D-075)"),
    "C1212": ("Capacitor_SMD:C_0603_1608Metric", "GCJ188R71H223KA01D 0603 (D-068; footprints.json row C1212 is a stale 1210)"),
    "Q113": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL, the footprint of Q105"),
    "Q114": ("copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", "NX138BKVL, the footprint of Q105"),
    "C156": ("Capacitor_SMD:C_1210_3225Metric", "GCJ32DR72A225KA01L 1210 (D-063)"), "C157": ("Capacitor_SMD:C_1210_3225Metric", "GCJ32DR72A225KA01L 1210 (D-063)"),
    "C158": ("Capacitor_SMD:C_1210_3225Metric", "GCJ32DR72A225KA01L 1210 (D-063)"), "C159": ("Capacitor_SMD:C_1210_3225Metric", "GCJ32DR72A225KA01L 1210 (D-063)"),
    "C1010": ("Capacitor_SMD:C_0603_1608Metric", "GCJ188R71H104KA12D 0603 (D-055; footprints.json still has the 0402 row)"),
    "C113": ("Capacitor_SMD:C_1206_3216Metric", "GCJ31CR72A105KA01L 1206 (D-055; footprints.json still has the 0805 row)"),
})
for r_ in ("R317", "R337", "R423", "R453"):
    M.FP_STANDIN[r_] = ("Resistor_SMD:R_2512_6332Metric", "WSLP25125L000FEA (LIBRARY_V7 row R317 R337 R423 R453)")
M.FP_STANDIN["R1212"] = ("Resistor_SMD:R_0603_1608Metric", "D-052: 1.30 k 0603 (the modlib row R1212 = WSL2512 is a stale round-1 reference)")
M.FP_FIXED.update({"C1010": (2.96, 1.46), "C113": (4.56, 2.3), "R1212": (2.96, 1.46), "C1212": (2.96, 1.46), "R1213": (2.96, 1.46)})      # KiCad C_0603_1608Metric / C_1206_3216Metric courtyards (files above)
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
# round 30 (solar audit H3): module-internal PV clearance. D-054: PV-voltage copper (intent v > 30 V) keeps 1.0 mm from copper of other nets. Inside a
# module the floorplan cannot route around a pad, so the PARTS must stand apart: no pad on a PV-voltage net within 1.0 mm (copper edge to copper
# edge) of a pad on a low-voltage net of ANOTHER part. Pads of one footprint are exempt (the BQ25756's 0.5 mm pitch: a KiCad custom rule names that
# exemption, PLAN). pv_fix() moves the offending low-voltage (else the smaller) part to the nearest free place that keeps the rule.
PV_CLR_MOD = 1.0
PV_V = 50.0      # PV-voltage nets: intent v over 50 V = exactly D-054's list (PV_POS, CHG_VIN, CHG_SW1, PV_CONN_P, PV_NEG, CHG_ACP / ACN, CHG_VIN_DAMP, CHG_SNB1, CHG_HIDRV1, CHG_BTST1, CHG_BTST1_C, CHG_Q101_G at 87.1 / 92.3 V); the 31 to 40 V gate-drive nets of the cells are not PV
_HV = set()


BARRIER_06 = ("CHG_LINK", "CHG_OVP_")      # NEW_PARTS_D046.md "Layout rules added": CHG_LINK / CHG_OVP_MID 0.6 mm to other nets (string voltage only in a shorted-Q101 fault)


def clr_of(net):
    """Clearance a PV-voltage net keeps from a low-voltage net: 0.6 mm for the barrier group (NEW_PARTS_D046.md), 1.0 mm for every other net over 30 V
    (D-054's list, extended to every >30 V net as the floorplan checker's `pads` does)."""
    return 0.6 if net.startswith(BARRIER_06) else PV_CLR_MOD


def hv_nets():
    """Nets above 30 V by the intent's `v` (the figure every floorplan check uses: floorplan_pack.intent, HV_V 30 V)."""
    if not _HV:
        import floorplan_pack as _fp
        _HV.update(n for n, v in _fp.intent()["v"].items() if v > PV_V)
    return _HV


def pads_abs(m, ref):
    p = m.parts[ref]
    pads, cy, src, flag = M.pads_of(ref, p["kind"])
    out = []
    for (num, x, y, w, h, th), net in zip(pads, M.pad_nets(ref, pads)):
        rx, ry = M._rot(x, y, p["rot"])
        ww, hh = (w, h) if p["rot"] % 180 == 0 else (h, w)
        cx, cy_ = p["x"] + rx, p["y"] + ry
        out.append((net, (cx - ww / 2, cy_ - hh / 2, cx + ww / 2, cy_ + hh / 2)))
    return out


def _gap(a, b):
    dx = max(0.0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0.0, max(a[1], b[1]) - min(a[3], b[3]))
    return math.hypot(dx, dy)


import pv_rule18 as PR  # noqa: E402


def pv_pairs(m, only=None):
    """Round 32 (V18): [(gap, hv part, hv pad net, lv part, lv pad net, need)] under the SCOPED D-054 rule (scripts/pv_rule18.py, critic H3 ruling,
    pending owner signature); `only`: pairs involving that part."""
    P = {r: pads_abs(m, r) for r in m.parts if not r.startswith("_")}
    HV = PR.pv_nets()
    out = []
    refs = sorted(P)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if only and only not in (a, b):
                continue
            for na, ra in P[a]:
                for nb, rb in P[b]:
                    lim = PR.need(a, na, b, nb)
                    if lim is None:
                        continue
                    g = _gap(ra, rb)
                    if g < lim - 1e-6:
                        out.append((round(g, 3), a, na, b, nb, lim) if na in HV else (round(g, 3), b, nb, a, na, lim))
    return out


def pv_pairs_v17(m, only=None):
    """[(gap, hv part, hv pad net, lv part, lv pad net)] under PV_CLR_MOD; `only`: pairs involving that part."""
    HV = hv_nets()
    P = {r: pads_abs(m, r) for r in m.parts if not r.startswith("_")}
    out = []
    refs = sorted(P)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if only and only not in (a, b):
                continue
            for na, ra in P[a]:
                for nb, rb in P[b]:
                    if not na or not nb or na == nb:
                        continue
                    ha, hb = na in HV, nb in HV
                    if ha == hb:
                        continue
                    g = _gap(ra, rb)
                    if g < clr_of(na if ha else nb) - 1e-6:
                        out.append((round(g, 3), a, na, b, nb) if ha else (round(g, 3), b, nb, a, na))
    return out


FIXED_PV = ("R129", "R130", "R131", "R132", "R133", "R134", "C118", "C119", "U105", "Q108", "Q109", "U101", "Q101", "Q102", "Q103", "Q104", "L101", "R101", "R102", "JP101", "C101", "C102", "C103", "C104", "C105", "C106", "C107", "C127", "C128",
            "C137", "C138", "F201", "D201", "D204", "Q201")


def cheap_ok(m, mv):
    """Fast stand-ins for the module checks a moved part can break (round 31, coordinator: minutes, not hours): every decoupling entry naming the part
    keeps its pad-to-pin copper distance, no Kelvin route crosses a pad of another net of the part. Gate / bootstrap parts are not moved at all
    (FIXED_PV). The full scripts/cluster_check.py check_module runs once on the result."""
    P = pads_abs(m, mv)
    for k in getattr(m, "kelv", []):
        net_ok = {n for n, _ in pads_abs(m, k["shunt"])} if k["shunt"] in m.parts else set()
        for a, b in zip(k["route"], k["route"][1:]):
            r = (min(a[0], b[0]) - k["width"] / 2, min(a[1], b[1]) - k["width"] / 2, max(a[0], b[0]) + k["width"] / 2, max(a[1], b[1]) + k["width"] / 2)
            if any(n not in net_ok and _gap(r, q) < CC.PAD_CLR + 0.05 for n, q in P):      # round 32: the module checker's pad clearance, not touch
                return False
    for d in m.dec:
        if mv not in (d["cap"], d["ic"]) or d["cap"] not in m.parts or d["ic"] not in m.parts:
            continue
        nums = []
        for a, sep, b in re.findall(r"(\d+)(?:\s*(-|/)\s*(\d+))?", str(d["pin"]).split(" ")[0]):
            nums += list(range(int(a), int(b) + 1)) if sep == "-" else [int(a)] + ([int(b)] if b else [])
        ic, cap = m.parts[d["ic"]], m.parts[d["cap"]]
        ipads, _, _, _ = M.pads_of(d["ic"], ic["kind"])
        ip = [q for q in pads_abs(m, d["ic"]) for pp in [None]]
        names = [q[0] for q in ipads]
        sel = [ip[i] for i, nm in enumerate(names) if nm.isdigit() and int(nm) in nums] or ip
        cnets = {n for n, _ in pads_abs(m, d["cap"])}
        want = [(n, r) for n, r in sel if n in cnets]
        if not want:
            continue
        cp = pads_abs(m, d["cap"])
        for n, r in want:
            if min(_gap(r, q) for nn, q in cp if nn == n) > d.get("max_mm", 2.0) + 1e-6:
                return False
    return True


def pv_fix(m, box, max_moves=80):
    """Move parts until no module-internal PV-voltage / low-voltage pad pair is closer than PV_CLR_MOD. Returns the list of moves and what is left."""
    moves, stuck = [], set()
    t_end = time.time() + 300.0      # round 31: a time budget (the module checks run once at the end)
    for _ in range(max_moves):
        if time.time() > t_end:
            break
        prs = [p_ for p_ in pv_pairs(m) if (p_[1], p_[3]) not in stuck]
        if not prs:
            break
        g, hp, hn, lp, ln = min(prs)
        HV = hv_nets()
        cand = [r for r in (lp, hp) if r not in FIXED_PV]
        cand.sort(key=lambda r: (any(n in HV for n, _ in pads_abs(m, r)), m._dims(m.parts[r]["kind"], 0)[0] * m._dims(m.parts[r]["kind"], 0)[1]))
        done = False
        for mv in cand:
            p = m.parts[mv]
            x0, y0, r0 = p["x"], p["y"], p["rot"]
            best = None
            for rad in [k * 0.05 for k in range(1, 20)] + [k * 0.25 for k in range(4, 49)]:      # fine steps first: a 0.06 mm nudge must not become a 0.25 mm move; 12 mm at most
                for ang in range(0, 360, 12):
                    x, y = x0 + rad * math.cos(math.radians(ang)), y0 + rad * math.sin(math.radians(ang))
                    for rot in (r0, (r0 + 90) % 360, (r0 + 180) % 360, (r0 + 270) % 360):
                        p.update(x=round(x, 3), y=round(y, 3), rot=rot)
                        rc = m.rect(mv)
                        if rc[0] < box[0] - 1e-6 or rc[1] < box[1] - 1e-6 or rc[2] > box[2] + 1e-6 or rc[3] > box[3] + 1e-6:
                            continue
                        try:
                            m.free_check()
                        except ValueError:
                            continue
                        if pv_pairs(m, only=mv):
                            continue
                        if not cheap_ok(m, mv):
                            continue
                        best = (rad, x, y, rot)
                        break
                    if best:
                        break
                if best:
                    break
            if best:
                p.update(x=round(best[1], 3), y=round(best[2], 3), rot=best[3])
                moves.append("%s %.2f mm (was %.2f mm from %s.%s %s)" % (mv, best[0], g, hp if mv == lp else lp, hn if mv == lp else ln, "PV" if mv == lp else "low-voltage"))
                done = True
                break
            p.update(x=x0, y=y0, rot=r0)
        if not done:
            stuck.add((hp, lp))
    left = pv_pairs(m)
    if moves:
        m.note("Round 30 (solar audit H3, D-054): module-internal PV clearance %.1f mm enforced by moving: %s." % (PV_CLR_MOD, "; ".join(moves)))
    if left:
        m.note("Round 30: PV pairs still under %.1f mm (both parts fixed by the power stage): %s" % (PV_CLR_MOD, "; ".join("%s %s / %s %s %.2f mm" % (a, na, b, nb, g) for g, a, na, b, nb in left)))
    return moves, left


def pv_fix_evict(m, box, max_rounds=30):
    """Second pass for the pairs pv_fix could not clear (a part tied to an IC pin with no free place that keeps both its pin distance and the PV
    clearance): the mover may take a place now held by small low-voltage parts, which are then re-placed by the pv_fix search. A move is kept only if
    no module-check failure is added and no PV pair is left on any part touched."""
    done = []
    SMALL = 16.0
    t_end = time.time() + 300.0
    for _ in range(max_rounds):
        if time.time() > t_end:
            break
        prs = pv_pairs(m)
        if not prs:
            break
        progress = False
        for g, hp, hn, lp, ln in sorted(prs):
            movers = [r for r in (lp, hp) if r not in FIXED_PV]
            for mv in movers:
                p = m.parts[mv]
                x0, y0, r0 = p["x"], p["y"], p["rot"]
                saved = {r: dict(m.parts[r]) for r in m.parts}
                ok = False
                for rad in [k * 0.2 for k in range(1, 26)]:
                    for ang in range(0, 360, 15):
                        for rot in (r0, (r0 + 90) % 360, (r0 + 180) % 360, (r0 + 270) % 360):
                            for r in list(m.parts):
                                m.parts[r] = dict(saved[r])
                            m.parts[mv].update(x=round(x0 + rad * math.cos(math.radians(ang)), 3), y=round(y0 + rad * math.sin(math.radians(ang)), 3), rot=rot)
                            rc = m.rect(mv)
                            if rc[0] < box[0] - 1e-6 or rc[1] < box[1] - 1e-6 or rc[2] > box[2] + 1e-6 or rc[3] > box[3] + 1e-6:
                                continue
                            hit = [r for r in m.parts if r != mv and not r.startswith("_") and _ovl(m.rect(r), rc)]
                            if any(r in FIXED_PV or m._dims(m.parts[r]["kind"], 0)[0] * m._dims(m.parts[r]["kind"], 0)[1] > SMALL for r in hit):
                                continue
                            if pv_pairs(m, only=mv) and not all(r in hit for _, a, _, b, _ in pv_pairs(m, only=mv) for r in (a, b) if r != mv):
                                continue
                            ev = {r: m.parts.pop(r) for r in hit}
                            if pv_pairs(m, only=mv):
                                m.parts.update(ev)
                                continue
                            placed_all = True
                            for r, pr in ev.items():
                                m.parts[r] = pr
                                if not _replace(m, r, box):
                                    placed_all = False
                                    break
                            if placed_all and cheap_ok(m, mv):
                                ok = True
                                break
                        if ok:
                            break
                    if ok:
                        break
                if ok:
                    done.append("%s (evicting %s)" % (mv, ", ".join(sorted(hit)) or "none"))
                    progress = True
                    break
                for r in list(m.parts):
                    if r in saved:
                        m.parts[r] = dict(saved[r])
                for r in [r for r in m.parts if r not in saved]:
                    del m.parts[r]
            if progress:
                break
        if not progress:
            break
    if done:
        m.note("Round 31: PV clearance second pass moved %s." % "; ".join(done))
    return done, pv_pairs(m)


def _ovl(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 1e-6 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-6


def _replace(m, mv, box):
    p = m.parts[mv]
    x0, y0, r0 = p["x"], p["y"], p["rot"]
    for rad in [k * 0.25 for k in range(1, 49)]:
        for ang in range(0, 360, 15):
            for rot in (r0, (r0 + 90) % 360, (r0 + 180) % 360, (r0 + 270) % 360):
                p.update(x=round(x0 + rad * math.cos(math.radians(ang)), 3), y=round(y0 + rad * math.sin(math.radians(ang)), 3), rot=rot)
                rc = m.rect(mv)
                if rc[0] < box[0] - 1e-6 or rc[1] < box[1] - 1e-6 or rc[2] > box[2] + 1e-6 or rc[3] > box[3] + 1e-6:
                    continue
                try:
                    m.free_check()
                except ValueError:
                    continue
                if pv_pairs(m, only=mv):
                    continue
                if not cheap_ok(m, mv):
                    continue
                return True
    p.update(x=x0, y=y0, rot=r0)
    return False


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
ICHG_CLUSTER = ["R181", "TP118", "R114", "Q110", "Q111", "R179", "Q112", "Q113", "Q114", "Q117", "Q115", "Q116", "R183", "R184", "R185", "R186", "R187", "R180", "TP117", "TP119", "TP120", "TP121"]      # round 32 (V18, H1)
CHG_NEW = ["R171", "R172", "U106", "C154", "C155"]      # round 32: the ICHG parts moved to ICHG_CLUSTER (poured first, at pin 9)      # round 31 (D-065): R163 gone; R179, Q112 to Q114, R180, TP117 the A-pair ICHG leg at pin 9


def _free_at(m, ref, x, y, rot):
    p = m.parts[ref]
    p.update(x=round(x, 3), y=round(y, 3), rot=rot)
    rc = m.rect(ref)
    for o in m.parts:
        if o != ref and _ovl(rc, m.rect(o)):
            return None
    return rc


def _pin_gap(m, ref, net, pins):
    U = pads_abs(m, "U101")
    pp = M.pads_of("U101", m.parts["U101"]["kind"])[0]
    upins = [r for (num, *_), (n, r) in zip(pp, U) if num in {str(k) for k in pins}]
    mine = [r for n, r in pads_abs(m, ref) if (n == net if net else n)]
    return min(_gap(a, b) for a in mine for b in upins)


def _best_at_pin(m, ref, net, pins, box, rots, R=10.0, step=0.25, band=None, ok=None):
    """Closest free place (any of `rots`) for `ref` in `box`: the one whose `net` pad is nearest to U101 `pins` (pad edge to pad edge)."""
    pxy = [pad_at(m, "U101", k) for k in pins]
    cx, cy = sum(t[0] for t in pxy) / len(pxy), sum(t[1] for t in pxy) / len(pxy)
    best = None
    n = int(R / step)
    for rot in rots:
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                x, y = cx + i * step, cy + j * step
                rc = _free_at(m, ref, x, y, rot)
                if rc is None or rc[0] < box[0] - 1e-6 or rc[1] < box[1] - 1e-6 or rc[2] > box[2] + 1e-6 or rc[3] > box[3] + 1e-6:
                    continue
                g = _pin_gap(m, ref, net, pins)
                if band and not (band[0] <= g <= band[1]):
                    continue
                if best is not None and g >= best[0] - 1e-9:
                    continue
                if pv_pairs(m, only=ref):
                    continue      # the clamp keeps the scoped D-054 clearance itself
                if ok and not ok(m, ref):
                    continue
                if best is None or g < best[0] - 1e-9:
                    best = (g, x, y, rot)
    return best


def _cands_at_pin(m, ref, net, pins, box, rot, k, R=10.0, step=0.25):
    """The k nearest feasible places (pin distance, x, y) of `ref` at turn `rot`, at least 1 mm apart from each other."""
    pxy = [pad_at(m, "U101", q) for q in pins]
    cx, cy = sum(t[0] for t in pxy) / len(pxy), sum(t[1] for t in pxy) / len(pxy)
    n = int(R / step)
    allc = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = cx + i * step, cy + j * step
            rc = _free_at(m, ref, x, y, rot)
            if rc is None or rc[0] < box[0] - 1e-6 or rc[1] < box[1] - 1e-6 or rc[2] > box[2] + 1e-6 or rc[3] > box[3] + 1e-6:
                continue
            allc.append((_pin_gap(m, ref, net, pins), x, y))
    allc.sort()
    out = []
    for g, x, y in allc:
        if len(out) >= k:
            break
        m.parts[ref].update(x=x, y=y, rot=rot)
        if pv_pairs(m, only=ref):
            continue
        if all(math.hypot(x - a, y - b) >= 1.0 for _, a, b in out):
            out.append((g, x, y))
    return out


def clamps_at_pins(m, box, singles, pair):
    """Round 32 (V18, critic M2; NEW_PARTS_D073.md): the BQ25756 pin clamps placed by an explicit rule, not poured: each at the free place whose
    cathode pad is nearest to its own pin(s), cathode toward the pin. D111 / D112 as a pair in ONE turn (the turn that makes the larger of their two
    pin distances smallest, ties by the difference), so their copper and leakage match."""
    for ref, net, pins in singles:
        m.at(ref, -100.0, -100.0, 0, "")
        b = _best_at_pin(m, ref, net, pins, box, (0, 90, 180, 270))
        if b is None:
            raise ValueError("no free place for %s at U101 pins %s" % (ref, pins))
        m.parts[ref].update(x=b[1], y=b[2], rot=b[3], why="round 32 (V18, M2): pin clamp at U101 pin(s) %s, cathode %.2f mm from the pin (explicit rule: nearest free place, cathode toward the pin)" % ("/".join(map(str, pins)), b[0]))
    if not pair:
        return
    # round 32b (coordinator ruling): the pair jointly. For each turn, the first clamp's 12 nearest feasible places (1 mm apart or more) are tried, and
    # for each the second clamp's nearest place with its pin distance within 0.45 mm of the first's; the pair with the smaller larger distance wins.
    best = None
    t0 = time.time()
    for order in (pair, pair[::-1]):
        for rot in (0, 90, 180, 270):
            for i_, (ref, net, pins) in enumerate(order):
                if ref in m.parts:
                    m.parts[ref].update(x=-100.0 - 10 * i_, y=-100.0, rot=0)
                else:
                    m.at(ref, -100.0 - 10 * i_, -100.0, 0, "")
            (r1, n1, p1), (r2, n2, p2) = order
            c1 = _cands_at_pin(m, r1, n1, p1, box, rot, 12)
            for g1, x1, y1 in c1:
                if time.time() - t0 > 600:
                    break
                m.parts[r1].update(x=x1, y=y1, rot=rot)
                b = _best_at_pin(m, r2, n2, p2, box, (rot,), band=(g1 - 0.45, g1 + 0.45))
                if b is not None:
                    sc = (max(g1, b[0]), abs(g1 - b[0]))
                    if best is None or sc < best[0]:
                        best = (sc, [(r1, (g1, x1, y1, rot)), (r2, b)])
            for i_, (ref, net, pins) in enumerate(order):
                m.parts[ref].update(x=-100.0 - 10 * i_, y=-100.0, rot=0)
    if best is None:
        raise ValueError("no free place for the clamp pair %s" % [t[0] for t in pair])
    for ref, b in best[1]:
        net, pins = next((t[1], t[2]) for t in pair if t[0] == ref)
        m.parts[ref].update(x=b[1], y=b[2], rot=b[3], why="round 32 (V18, M2): pin clamp at U101 pin %s, cathode %.2f mm from the pin; D111 / D112 one turn (symmetric pair, NEW_PARTS_D073.md)" % ("/".join(map(str, pins)), b[0]))


RELOC_R = 3.0
RELOC_PART = {"Q105": 10.0}      # round 32b: the FB-divider switch (priority 10, a quiet-side logic part) beside the DNP D103 (CHG_SW1)
RELOC_TP = 20.0      # round 32b: test pads (TP104 beside the DNP R139) may be re-seated within 20 mm (nearest free place first); R139 itself stays (coordinator)


def clear_port_lanes(m, R=8.0):
    """Round 32b: a part whose courtyard stands in a port's lane (module checker `port ... blocked by`) is re-seated, nearest free place within R mm
    that keeps out of every port lane, keeps the scoped PV rule and the Kelvin routes (cheap_ok)."""
    keep_ = {k: copy.deepcopy(getattr(m, k)) for k in ("kelv", "lids") if hasattr(m, k)}
    old = M.MOD_DIR
    with tempfile.TemporaryDirectory() as td:
        M.MOD_DIR = td
        try:
            out = m.build()
        finally:
            M.MOD_DIR = old
            for k, v in keep_.items():
                setattr(m, k, v)
    real = [r for r in m.parts if not r.startswith("_")]
    bx = m.box(real)
    lanes = [[q["lane"][0] + bx[0], q["lane"][1] + bx[1], q["lane"][2] + bx[0], q["lane"][3] + bx[1], q["net"]] for q in out["ports"] if q.get("lane")]
    moved = []
    for k_, ln in enumerate(lanes):
        m.lane("portlane%d" % k_, ln[0], ln[1], ln[2], ln[3])
    for ln in lanes:
        for r in real:
            if r == "TP111" or not _ovl(m.rect(r), tuple(ln[:4])):
                continue
            if any(n == ln[4].split(" ")[0] for n, _ in pads_abs(m, r)):
                continue
            p = m.parts[r]
            x0, y0, r0 = p["x"], p["y"], p["rot"]
            best = None
            n = int(R / 0.25)
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    dd = math.hypot(i * 0.25, j * 0.25)
                    if dd > R or (best and dd >= best[0]):
                        continue
                    for rot in (r0, (r0 + 90) % 360, (r0 + 180) % 360, (r0 + 270) % 360):
                        p.update(x=round(x0 + i * 0.25, 3), y=round(y0 + j * 0.25, 3), rot=rot)
                        rc = m.rect(r)
                        if rc[0] < bx[0] - 1e-6 or rc[1] < bx[1] - 1e-6 or rc[2] > bx[2] + 1e-6 or rc[3] > bx[3] + 1e-6:
                            continue
                        if any(_ovl(rc, m.rect(o)) for o in m.parts if o != r) or pv_pairs(m, only=r) or not cheap_ok(m, r):
                            continue
                        best = (dd, p["x"], p["y"], rot)
                        break
            p.update(x=x0, y=y0, rot=r0)
            if best:
                p.update(x=best[1], y=best[2], rot=best[3])
                moved.append("%s %.2f mm out of the %s port lane" % (r, best[0], ln[4]))
    m.unblock()
    if moved:
        m.note("Round 32b: port lanes cleared (scripts/build_modules_v8.py clear_port_lanes): " + "; ".join(moved))
    return moved


def nudge_pass(m, max_nudge=0.5):
    """Round 32 (V18, critic H3): NOT the retired auto-mover. A pair under the scoped PV clearance by at most `max_nudge` mm (0.5 mm, a tenth of the smallest move the retired mover made) is opened by moving the
    SMALLER part straight away from the other by the shortfall + 0.02 mm, only if it then overlaps nothing; parts of the hot loops, the FETs, the IC
    and the inductor never move. Every nudge is written into the module notes. Pairs short by more stay as FAILs for the checker."""
    fixed = {"U101", "Q101", "Q102", "Q103", "Q104", "L101", "R101", "R102", "C112", "C126"}
    done = []
    went = {}
    real = [r for r in m.parts if not r.startswith("_")]
    bx0 = m.box(real)
    for _ in range(40):
        bad = [t for t in pv_pairs(m) if t[5] - t[0] <= max_nudge + 1e-9]
        if not bad:
            break
        moved = False
        for g, a, na, b, nb, lim in bad:
            cand = [r for r in (a, b) if r not in fixed]
            if not cand:
                continue
            cand.sort(key=lambda r: (m.rect(r)[2] - m.rect(r)[0]) * (m.rect(r)[3] - m.rect(r)[1]))
            for mv in cand:
                other = b if mv == a else a
                ra = [r for n, r in pads_abs(m, mv) if n == (na if mv == a else nb)][0]
                rb = [r for n, r in pads_abs(m, other) if n == (nb if mv == a else na)][0]
                ca, cb = ((ra[0] + ra[2]) / 2, (ra[1] + ra[3]) / 2), ((rb[0] + rb[2]) / 2, (rb[1] + rb[3]) / 2)
                dx, dy = ca[0] - cb[0], ca[1] - cb[1]
                L = math.hypot(dx, dy) or 1.0
                ux, uy = (dx / L, 0.0) if abs(dx) >= abs(dy) else (0.0, dy / L)
                ux, uy = (math.copysign(1.0, ux) if ux else 0.0), (math.copysign(1.0, uy) if uy else 0.0)
                s_ = lim - g + 0.02
                if (-ux, -uy) in went.get(mv, set()):
                    continue      # no ping-pong: a part never goes back the way it came
                p = m.parts[mv]
                x0, y0 = p["x"], p["y"]
                p.update(x=round(x0 + ux * s_, 3), y=round(y0 + uy * s_, 3))
                rc = m.rect(mv)
                if rc[0] < bx0[0] - 1e-6 or rc[1] < bx0[1] - 1e-6 or rc[2] > bx0[2] + 1e-6 or rc[3] > bx0[3] + 1e-6 or any(_ovl(rc, m.rect(o)) for o in m.parts if o != mv) or not cheap_ok(m, mv) or len(pv_pairs(m, only=mv)) > len([t for t in bad if mv in (t[1], t[3])]):
                    p.update(x=x0, y=y0)
                    continue
                went.setdefault(mv, set()).add((ux, uy))
                done.append("%s %.2f mm (%s)" % (mv, s_, other))
                moved = True
                break
            if moved:
                break
            # round 32b: neither part alone can take the whole shortfall: both move apart, the shortfall split 50/50, 25/75 or 75/25
            if len(cand) == 2:
                ra = [r for n, r in pads_abs(m, a) if n == na][0]
                rb = [r for n, r in pads_abs(m, b) if n == nb][0]
                dx, dy = (ra[0] + ra[2] - rb[0] - rb[2]) / 2, (ra[1] + ra[3] - rb[1] - rb[3]) / 2
                ux, uy = ((math.copysign(1.0, dx), 0.0) if abs(dx) >= abs(dy) else (0.0, math.copysign(1.0, dy)))
                tot = lim - g + 0.04
                xa, ya, xb, yb = m.parts[a]["x"], m.parts[a]["y"], m.parts[b]["x"], m.parts[b]["y"]
                for fr in (0.5, 0.25, 0.75, 0.1, 0.9):
                    m.parts[a].update(x=round(xa + ux * tot * fr, 3), y=round(ya + uy * tot * fr, 3))
                    m.parts[b].update(x=round(xb - ux * tot * (1 - fr), 3), y=round(yb - uy * tot * (1 - fr), 3))
                    ok_ = all(not (m.rect(r)[0] < bx0[0] - 1e-6 or m.rect(r)[1] < bx0[1] - 1e-6 or m.rect(r)[2] > bx0[2] + 1e-6 or m.rect(r)[3] > bx0[3] + 1e-6)
                              and not any(_ovl(m.rect(r), m.rect(o)) for o in m.parts if o != r) and cheap_ok(m, r) for r in (a, b))
                    if ok_ and not pv_pairs(m, only=a) and not pv_pairs(m, only=b):
                        done.append("%s %.2f mm / %s %.2f mm apart" % (a, tot * fr, b, tot * (1 - fr)))
                        moved = True
                        break
                    m.parts[a].update(x=xa, y=ya)
                    m.parts[b].update(x=xb, y=yb)
                if moved:
                    break
        if not moved:
            break
    # second stage: a part still short is re-seated within RELOC_R mm of where it stands (all four turns), never a hot-loop, FET, IC, inductor,
    # shunt, Kelvin filter or pin-clamp part, only where it overlaps nothing, stays in the module box, keeps every decoupling distance and Kelvin
    # route (cheap_ok) and then has no PV pair at all. The critic's objection to the retired mover was moves of 7.5 to 21.5 mm that split the
    # ACP / ACN filter pair; 3 mm keeps every part beside the pin or neighbour it was placed for.
    keep = fixed | {"TP111", "D103", "R103", "R104", "R105", "R106", "C113", "C114", "C115", "C129", "D110", "D111", "D112", "R181", "R129", "R130", "R131", "R132", "R133", "R134",
                    "C118", "C119", "C120", "C121"}
    for _ in range(30):
        left = pv_pairs(m)
        if not left:
            break
        moved = False
        for g, a, na, b, nb, lim in left:
            cand = sorted([r for r in (a, b) if r not in keep and r != "R139"], key=lambda r: (not r.startswith("TP"), (m.rect(r)[2] - m.rect(r)[0]) * (m.rect(r)[3] - m.rect(r)[1])))
            for mv in cand:
                p = m.parts[mv]
                x0, y0, r0 = p["x"], p["y"], p["rot"]
                best = None
                R_ = RELOC_TP if mv.startswith("TP") else RELOC_PART.get(mv, RELOC_R)      # round 32b (coordinator): a test pad may go further
                n = int(R_ / 0.25)
                for i in range(-n, n + 1):
                    for j in range(-n, n + 1):
                        dd = math.hypot(i * 0.25, j * 0.25)
                        if dd > R_ or (best and dd >= best[0]):
                            continue
                        for rot in (r0, (r0 + 90) % 360, (r0 + 180) % 360, (r0 + 270) % 360):
                            p.update(x=round(x0 + i * 0.25, 3), y=round(y0 + j * 0.25, 3), rot=rot)
                            rc = m.rect(mv)
                            if rc[0] < bx0[0] - 1e-6 or rc[1] < bx0[1] - 1e-6 or rc[2] > bx0[2] + 1e-6 or rc[3] > bx0[3] + 1e-6:
                                continue
                            if any(_ovl(rc, m.rect(o)) for o in m.parts if o != mv):
                                continue
                            if pv_pairs(m, only=mv) or not cheap_ok(m, mv):
                                continue
                            best = (dd, p["x"], p["y"], rot)
                            break
                p.update(x=x0, y=y0, rot=r0)
                if best:
                    p.update(x=best[1], y=best[2], rot=best[3])
                    done.append("%s re-seated %.2f mm (%s)" % (mv, best[0], a if mv == b else b))
                    moved = True
                    break
            if moved:
                break
        if not moved:
            break
    if done:
        m.note("Round 32 (V18): PV-clearance nudges of 0.5 mm or less and re-seats within 3 mm (scripts/build_modules_v8.py nudge_pass, not the retired auto-mover): " + "; ".join(done))
    return done


LOOP_FETS = {"buck": ("Q101", "CHG_VIN", "Q102", "GND"), "boost": ("Q104", "CHG_OUT", "Q103", "GND")}
LOOP_ROW1 = {"buck": ["C108", "C109", "C110", "C111", "C112"], "boost": ["C122", "C123", "C124", "C125", "C126"]}
LOOP_ROW2 = {"buck": ["C156", "C157", "C158", "C159"]}


def orient_loop_caps(m):
    """Round 32 (V18, critic H2): the hot-loop ceramics turned by rule, not by eye. First row (C108 to C112, C122 to C126): the pad nearest the FET
    pair takes the net of the FET pad nearest to it (VIN over Q101's drain, GND over Q102's source; CHG_OUT over Q104's drain, GND over Q103's
    source), so each loop closes on the top layer without crossing. C112 / C126 (the 0603 high-frequency parts) straddle the pair: VIN / CHG_OUT
    pad toward the high-side FET. Second row (C156 to C159): the pad toward the first row takes the net of the first-row pad it faces (pad to pad,
    same net). Turning by 180 degrees keeps every courtyard where it was."""
    def pads(ref):
        return pads_abs(m, ref)
    def ctr(r):
        return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    def d(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])
    for k, (hs, hsn, ls, lsn) in LOOP_FETS.items():
        fet = [(n, ctr(r)) for ref in (hs, ls) for n, r in pads(ref) if n in (hsn, lsn)]
        for c in LOOP_ROW1[k]:
            for _ in range(2):
                pp = [(n, ctr(r)) for n, r in pads(c)]
                near = min(pp, key=lambda t: min(d(t[1], f[1]) for f in fet))
                fnet = min(fet, key=lambda f: d(f[1], near[1]))[0]
                if near[0] == fnet:
                    break
                m.parts[c]["rot"] = (m.parts[c]["rot"] + 180) % 360
        row1 = [(n, ctr(r)) for c in LOOP_ROW1[k] for n, r in pads(c)]
        for c in LOOP_ROW2.get(k, []):
            for _ in range(2):
                pp = [(n, ctr(r)) for n, r in pads(c)]
                near = min(pp, key=lambda t: min(d(t[1], f[1]) for f in row1))
                fnet = min(row1, key=lambda f: d(f[1], near[1]))[0]
                if near[0] == fnet:
                    break
                m.parts[c]["rot"] = (m.parts[c]["rot"] + 180) % 360
    for k in LOOP_ROW1:
        for row in (LOOP_ROW1[k][:4], LOOP_ROW2.get(k, [])):
            row = sorted(row, key=lambda c: m.parts[c]["x"])
            for i in range(len(row) - 1):
                a, b = row[i], row[i + 1]
                need_ = 0.0
                for na, ra in pads(a):
                    for nb, rb in pads(b):
                        lim = PR.need(a, na, b, nb)
                        if lim is not None:
                            need_ = max(need_, lim + 0.05 - _gap(ra, rb))
                if need_ > 0:
                    for c in row[i + 1:]:
                        m.parts[c]["x"] = round(m.parts[c]["x"] + need_, 3)
    m.note("Round 32 (V18, critic H2): hot-loop ceramics turned by rule (scripts/build_modules_v8.py orient_loop_caps): " + ", ".join("%s %d" % (c, m.parts[c]["rot"]) for k in LOOP_ROW1 for c in LOOP_ROW1[k] + LOOP_ROW2.get(k, [])))


# =====================================================================================================================================================
# Round 33 (critic state/CRITIC/2026-12-04_floorplan_V18_review.md F1, F2, F3; coordinator: EXPLICIT placement, not search). Coordinates in the
# module file's frame (origin = the module box's lower left corner, as b01_charger_a_v8.json prints them), applied after the depth search.
# Copper this arrangement is drawn for (top layer, no vias in the hot loops):
#   buck  - VIN strip over Q101's drain up to the polymer VIN pads (Yb-module 36..38 = the VIN bar under C104 to C107); GND strip over Q102's
#           source up to a GND bar at y 29.0..31.3 above L101; SW1 pour in the band y 16.0..19.6 under both pin rows to L101's pad (F1);
#   boost - GND strip over Q103's source, CHG_OUT strip over Q104's drain up to the polymer OUT pads; ceramics in one column across the pair.
CHARGER_TABLE = [
    # ref,  x,     y,     rot, reason
    ("C112", 22.69, 27.81, 0,   "F2: buck HF 0603 across the pair: CHG_VIN pad over Q101's drain side, GND pad over Q102's source side (TI Fig 9-1, EVM C80)"),
    ("C109", 22.70, 30.15, 0,   "F2: buck input 1210 across the pair (column A, first; the declared 'through one 4.7 uF' loop): CHG_VIN pad on the VIN strip over Q101, GND pad on the GND strip over Q102"),
    ("C108", 22.70, 33.35, 0,   "F2: buck input 1210 across the pair (column A, second)"),
    ("C110", 26.85, 33.60, 270, "F2: buck input 1210 in the row between the GND bar (y 29.0..31.3, from Q102's source) and the VIN bar under the polymers: GND pad down, VIN pad up"),
    ("C111", 30.05, 33.60, 270, "F2: as C110, second in the row"),
    ("C156", 33.25, 33.60, 270, "F2: as C110 (D-063 second four), third in the row"),
    ("C157", 36.45, 33.60, 270, "F2: as C110, fourth in the row"),
    ("C158", 12.95, 31.45, 180, "round 34 (8 mm rule): buck input 1210 left of Q101's VIN strip above R101: CHG_VIN pad right on the VIN strip, GND pad left to the plane (two vias)"),
    ("C159", 12.95, 34.65, 180, "round 34: as C158, above it"),
    ("C126", 52.66, 27.81, 180, "F2: boost HF 0603 across the pair: GND pad over Q103's source, CHG_OUT pad over Q104's drain (EVM C17)"),
    ("C123", 52.66, 29.70, 180, "F2: boost output 1206 across the pair, column (first; the declared 'through one 10 uF' loop): GND pad left over Q103, CHG_OUT pad right over Q104"),
    ("C122", 52.66, 32.00, 180, "F2: as C123, second"),
    ("C124", 52.66, 34.30, 180, "F2: as C122, third"),
    ("C125", 52.66, 36.60, 180, "F2: as C122, fourth; under the CHG_OUT polymers' pads"),
    ("D103", 25.10, 15.98, 90,  "F1: DNP Schottky across Q102 turned so its SW1 tab is part of the SW1 pour in the band and its GND pins sit below the band"),
    ("R131", 30.95, 14.40, 0,   "F1: Q101 gate resistor out of the SW1 band, by U101's gate-drive pins; the gate leaves Q101 pin 4 into the inter-FET gap and drops through one via (critic F1)"),
    ("R135", 15.00, 14.85, 0,   "F1: SW1 snubber resistor out of the band, left of the SW1 pour's end at Q101 pin 1"),
    ("C132", 18.90, 14.60, 0,   "F1: SW1 snubber capacitor (DNP) beside R135, under the band"),
]
F3_PINS = [      # round 36 (coordinator, F3), priority order: FB divider and ILIM at the SE pins, FSW at pin 36 BEFORE the VAC divider members
    # (R107 / R108 / R109 / R182, re-placed after it at their own pins 32 to 35), then R114 behind R181, the FB switch group, the test pads last
    ("R110", "CHG_FB", (12,)), ("R111", "CHG_FBG", (11,)), ("R117", "CHG_ILIM", (10,)), ("R118", "CHG_FSW", (36,)),
    ("TP118", "CHG_ICHG", (9,)), ("R174", "CHG_SCL", (1,)), ("R175", "CHG_SDA", (2,)),      # round 36b: the test pad and the I2C pull-ups give the SE / SW pin room to the programming network and follow it
    ("R182", "CHG_VACP", (32, 33)), ("R107", "CHG_ACUV", (34,)), ("R108", "CHG_ACOV", (35,)), ("R109", "CHG_ACOV", (35,)),
    ("R114", "CHG_ICHG_N", (9,)), ("Q105", "CHG_FB_SW", (12,)), ("TP108", "CHG_ICHG_N", (9,)), ("TP109", "CHG_ILIM", (10,)), ("R112", "CHG_FB", (12,)),
    ("R113", "CHG_VABS", (12,)), ("TP105", "CHG_REGN", (24,))]
ICHG_REPOUR = ["Q110", "Q111", "R179", "Q112", "Q113", "Q114", "Q117", "Q115", "Q116", "R183", "R184", "R185", "R186", "R187", "R180", "TP117", "TP119", "TP120", "TP121"]


def _quiet_ok(m, ref):
    """Kelvin routes kept (cheap_ok) and every pad 2.0 mm or more from switch-node pads (critic F3 / coordinator)."""
    if not cheap_ok(m, ref):
        return False
    mine = pads_abs(m, ref)
    for o in m.parts:
        if o == ref or o.startswith("_"):
            continue
        for n, r in pads_abs(m, o):
            if n in ("CHG_SW1", "CHG_SW2") and any(_gap(r, q) < 2.0 for _, q in mine):
                return False
    return True


def apply_charger_table(m):
    real = [r for r in m.parts if not r.startswith("_")]
    bx = m.box(real)
    moved = [r for r, *_ in CHARGER_TABLE] + [r for r, _, _ in F3_PINS] + ICHG_REPOUR
    for i, r in enumerate(moved):      # park every part the table, F3 or the ICHG re-pour moves, so that none blocks another
        m.parts[r].update(x=-200.0 - 10 * i, y=-200.0)
    for r, x, y, rot, why in CHARGER_TABLE:
        m.parts[r].update(x=round(x + bx[0], 3), y=round(y + bx[1], 3), rot=rot, why="round 33/34: " + why)
    m.lane("sw1band", 16.0 + bx[0], 16.0 + bx[1], 30.4 + bx[0], 19.6 + bx[1])
    m.lane("gnbar", 25.0 + bx[0], 29.0 + bx[1], 45.0 + bx[0], 31.3 + bx[1])
    m.lane("gq103", 45.9 + bx[0], 27.1 + bx[1], 48.1 + bx[0], 38.8 + bx[1])
    m.lane("linkcol", 64.0 + bx[0], 13.5 + bx[1], 74.34 + bx[0], 50.5 + bx[1])
    m.lane("tp101", 67.8 + bx[0], 0.0 + bx[1], 74.34 + bx[0], 3.8 + bx[1])      # round 36: room under the CHG_VIN test pad TP101 so it can keep 1.0 mm from TP111 (the re-poured ICHG legs took it)      # round 36: the strip over CHG_LINK's bottom run (JP101 to the barrier); no re-poured sensitive pad may land there      # round 34: Q103's own GND field column beside its sources (critic: `returns`)
    for r, net, pins in F3_PINS:
        b = _best_at_pin(m, r, net, pins, (bx[0], bx[1], bx[2], 15.5 + bx[1]), (0, 90, 180, 270), R=14.0, step=0.25, ok=_quiet_ok)
        if b is None:
            b = _best_at_pin(m, r, net, pins, (bx[0], bx[1], bx[2], bx[3]), (0, 90, 180, 270), R=40.0, step=0.5, ok=cheap_ok)
        if b is None:
            raise ValueError("round 34: no quiet place for %s" % r)
        print("F3 %s %s pin %s: %.2f mm at (%.2f, %.2f)" % (r, net, pins, b[0], b[1] - bx[0], b[2] - bx[1]))
        m.parts[r].update(x=b[1], y=b[2], rot=b[3], why="round 34 (F3): %s pad %.2f mm from U101 pin %s, 2 mm or more from switch-node pads, Kelvin routes kept (explicit rule: nearest free place to the pin, in the order of F3_PINS)" % (net, b[0], "/".join(map(str, pins))))
    r181 = m.parts["R181"]
    for r in ICHG_REPOUR:      # the ICHG legs behind R181: each at the free quiet place nearest R181
        b = None
        for R_ in (12.0, 25.0, 45.0):
            b = _best_at_pin(m, r, None, (9,), (bx[0], bx[1], bx[2], 15.5 + bx[1]), (0, 90, 180, 270), R=R_, step=0.5, ok=_quiet_ok)
            if b:
                break
        if b is None:      # the quiet side is full: anywhere in the module, Kelvin routes kept
            b = _best_at_pin(m, r, None, (9,), (bx[0], bx[1], bx[2], bx[3]), (0, 90, 180, 270), R=60.0, step=0.5, ok=cheap_ok)
        if b is None:
            raise ValueError("round 34: no place for %s" % r)
        m.parts[r].update(x=b[1], y=b[2], rot=b[3], why="round 34 (F3): ICHG leg re-poured behind R181 after the programming network took the pins (nearest free quiet place to pin 9)")
    m.unblock()
    m.note("Round 33 (critic 2026-12-04_floorplan_V18_review F1 / F2 / F3): explicit table CHARGER_TABLE in scripts/build_modules_v8.py (ceramics across the FET pairs, "
           "SW1 band cleared, gate resistor by the driver) and the programming network at its pins (F3_PINS); orient_loop_caps retired.")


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
    src = src.replace('for i, c in enumerate(["C101", "C102", "C103"]):', 'for i, c in enumerate(["C101", "C102", "C103", "C160"]):')      # round 31 (D-069): C160 the fourth panel-side polymer, in the column
    src = src.replace('m.at(c, xc, ytop - pl / 2 - i * pl, 270,', 'm.at(c, xc, ytop - pl / 2 - i * pl, (270, 90, 270, 90)[i],')      # round 30 (H3): the middle polymer turned over, so that neighbours face GND to GND and PV_POS to PV_POS (no PV / GND pad pair 0.5 mm apart; the column keeps its length)
    # round 31 (D-063): C156 to C159 (2.2 uF 1210 soft) join C108 to C111 in the buck input loop: a second row directly beyond the first, the polymer
    # strip starts beyond both rows
    a_ = '    m.flow(["C108", "C109", "C110", "C111"], fb[0] + 0.3, yc, 12.9, "buck input loop ceramics in one row directly beyond Q101 / Q102 (EVM C150, C42, C8, C5)", 90, False)\n'
    assert a_ in src
    src = src.replace(a_, a_ + '    m.flow(["C156", "C157", "C158", "C159"], fb[0] + 0.3, max(m.rect(c_)[3] for c_ in ("C108", "C109", "C110", "C111")), 12.9, "round 31 (D-063): the second four 2.2 uF of the buck input loop, a row directly beyond C108 to C111", 90, False)\n')
    assert '    top = m.rect("C108")[3]' in src
    src = src.replace('    top = m.rect("C108")[3]', '    top = max(m.rect(c_)[3] for c_ in ("C108", "C156"))')
    # round 32: Q101 / Q102 stay 1.5 mm apart (1.75 mm cost the 0.25 mm the OV barrier strip needs between the charger and the dock R cell); R132's
    # low-side gate-drive nets are power-stage nets under the scoped rule (scripts/pv_rule18.py STAGE), 0.6 mm
    a_d1 = 'm.at("D101", m.rect("R129")[0] - 2.25 - 1.7,'
    assert a_d1 in src
    pass      # round 32: tried D101 2.5 mm further W for the clamps; it cost 1 mm of depth, so D101 stays      # round 32 (V18, M2): 2.5 mm further W, so that the ACP / ACN clamps D111 / D112 fit at pins 29 / 30
    a_sf = 'm.fill(s_parts, quiet, "quiet side below and beside the IC\'s logic pins: FB divider and its switch (priority 10), ICHG / ILIM programming with their RC (priority 8), TS divider, pull-ups, test pads", None, (0.0, u[1] - 2.0))'
    assert a_sf in src, "s_parts fill changed"
    src = src.replace(a_sf, a_sf[:-1] + ', gap=0.3)')      # round 32 (V18): 1.0 mm pad to pad beside the PV-side parts
    a_wf = 'm.parts["U101"]["y"] - 2.5))'
    assert a_wf in src
    src = src.replace(a_wf, 'm.parts["U101"]["y"] - 2.5), gap=0.5)      # round 32 (V18): 0.5 mm between courtyards = 1.0 mm pad to pad, the scoped D-054 PV-to-signal figure')
    src = src.replace('wparts = ["C116", "C117", "R107", "R108", "R109", "R118"]', 'wparts = ["R182", "C116", "C117", "R107", "R108", "R109"] + (["R161"] if "R161" in M.intent() else []) + ["R118"]')      # round 31 (D-071): R182 between the PV_POS copper and the VAC pins, first
    src = src.replace('"R111", "R112", "R113", "R119", "R120", "R140", "R114", "R115", "R116", "R137",', '"R111", "R112", "R113", "R119", "R120", "R140", "R137",')
    # round 32 (V18, critic 2026-12-04 H1 / M2): BEFORE any other quiet-side part, (1) the pin clamps D110 / D111 / D112 each poured at its own pin
    # (NEW_PARTS_D073.md "at U101 pins 32 / 33, 30, 29"), D111 / D112 the same turn; (2) the whole ICHG network in one cluster at pin 9: R181 first
    # (closest free place to the pin; NEW_PARTS_D068.md, TI Table 9-1 "minimize ground return"), TP118 beside it, then R114 and the five legs
    a_w = '    m.fill(wparts, quiet,'
    assert a_w in src
    src = src.replace(a_w, """    p9_ = P(9)
    clamps_at_pins(m, (p9_[0] - 3.0, quiet[1], quiet[2], quiet[3]), [("R181", "CHG_ICHG", (9,))], [])
    clamps_at_pins(m, (quiet[0], quiet[1], p9_[0] - 3.0, quiet[3]), [("R174", "CHG_SCL", (1,)), ("R175", "CHG_SDA", (2,))], [])      # round 32: the A-side I2C pull-ups at pins 1 / 2 (were poured into the PV corner)
    m.fill(%r, (p9_[0] - 3.0, quiet[1], quiet[2], quiet[3]), "round 32 (V18, H1): the ICHG network in one cluster at U101 pin 9 east of the pin, R181 placed first by explicit rule, TP118 beside it, R114 and the legs Q110 to Q117 / R179 / R183 to R187 around them with one short GND return (TI Table 9-1 priority 8)", None, (p9_[0], p9_[1] - 1.5))
    clamps_at_pins(m, quiet, [("D110", "CHG_VACP", (32, 33))], [("D112", "CHG_ACN", (29,)), ("D111", "CHG_ACP", (30,))])
""" % ICHG_CLUSTER[1:] + a_w)
    # round 29: the D-047 ICHG legs beside R114, the D-049 TS divider and the D-051 I2C buffer group, poured after the V7 quiet-side parts
    anchor = '    jr = m.rect("JP101")\n'
    assert anchor in src
    src = src.replace(anchor, '''    m.fill(%r, quiet, "round 29 (D-047 / D-049 / D-051): ICHG legs Q110 / Q111 + R162 / R163 beside R114 at the ICHG pin (priority 8, short ground return), TS fixed divider R171 / R172 at pin 8, I2C buffer U106 with its bypasses and A-side pull-ups at pins 1 / 2", None, (P(1)[0], P(1)[1] - 2.0), gap=0.5)      # round 32 (V18): poured at pins 1 / 2, not at the module corner
''' % CHG_NEW + anchor)
    best = None
    for depth in [52.0 - 0.5 * k for k in range(0, 23)]:
        code = src.replace('DEPTH = {"a": 47.0, "b": 46.0}', 'DEPTH = {"a": %.2f, "b": 46.0}' % depth)
        ns = {"__name__": "b01_charger_v8", "M": M, "clamps_at_pins": clamps_at_pins}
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
    apply_charger_table(best)      # round 33 (critic 2026-12-04_floorplan_V18_review F1 / F2 / F3): explicit table, replaces orient_loop_caps
    pos0 = {r_: (p_["x"], p_["y"], p_["rot"]) for r_, p_ in best.parts.items()}
    port0 = {f_ for f_ in module_fails(best) if "blocked by" in f_}
    nd_ = nudge_pass(best)
    for _ in range(4):      # round 32b: a nudge or re-seat that newly blocks a port lane (module checker `port`) is undone
        bl = sorted({mm.group(1) for f_ in module_fails(best) if f_ not in port0 for mm in [re.search(r"blocked by (\w+)", f_)] if mm})
        bl = [r_ for r_ in bl if r_ in pos0 and (best.parts[r_]["x"], best.parts[r_]["y"], best.parts[r_]["rot"]) != pos0[r_]]
        if not bl:
            break
        for r_ in bl:
            best.parts[r_].update(x=pos0[r_][0], y=pos0[r_][1], rot=pos0[r_][2])
        nd_.append("undone (port lane): " + ", ".join(bl))
    nd_ += clear_port_lanes(best)
    print("charger nudges:", nd_)
    bxc = best.box([r_ for r_ in best.parts if not r_.startswith("_")])
    if os.environ.get("V8_AUTOMOVE"):      # round 32 (V18, critic H3): the auto-mover is retired; it broke TI's layout priorities
        mv_, left_ = pv_fix(best, bxc)
    else:
        mv_, left_ = [], pv_pairs(best)
    print("charger PV clearance: %d moves, %d pairs left %s" % (len(mv_), len(left_), left_[:6]))
    if left_ and os.environ.get("V8_EVICT"):      # round 31: off by default (it lost parts on a failed eviction; coordinator: bounded build)
        mv2, left_ = pv_fix_evict(best, bxc)
        print("charger PV clearance, second pass: %s; %d pairs left %s" % (mv2, len(left_), left_))
    best.note("Round 29 (%s): V7 charger + Q110 / Q111 / R162 / R163 (D-047), R171 / R172 (D-049), U106 / C154 / C155 / R174 / R175 (D-051) in the quiet side; C113 1206 (D-055)." % NL)
    return apply_table(best, CHG_R37, CHG_PIN_PARTS)      # round 37: explicit control-area table (audit B1 / H1 to H3)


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
    mv_, left_ = (pv_fix(m, (0.0, 0.0, W, top)) if os.environ.get("V8_AUTOMOVE") else (nudge_pass(m), pv_pairs(m)))      # round 32 (V18, H3): auto-mover retired
    print("ovp PV clearance: %d moves, %d pairs left %s" % (len(mv_), len(left_), left_[:6]))
    top = max(top, max(m.rect(p_)[3] for p_ in m.parts))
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
    """Round 31: + D205 (across Q201) and D206 (PV_POS to GND beside D201 / D204), D-062; Q201 upright with its GND field column.
    defs/b02_b07_b13_b15.pv (round 19, untouched) re-run with the second PV TVS D204 (D-053) directly beside D201 (module S = board up, toward the
    band), both upright across PV_POS / PV_NEG with their pads in line, so that the copper to both is equal; the PV+ test pad TP201 that stood
    there is poured beside the fuse instead. Same parts otherwise, same order of the power flow (J201 -> F201 -> D201 / D204 -> charger)."""
    m = Module("b02_pv_v8", "B02", "B2 PV input protection: fuse, two TVS (D-053), reverse-polarity FET in the return")
    m.at("F201", 0, 0, 0, "PV fuse first after the header: W end from J201 circuit 3, E end = PV_POS")
    m.next("D201", "F201", "E", 1.2, 90, 0, "5 kW TVS across PV_POS / PV_NEG right after the fuse, before anything else sees the surge; needs copper at both pads (5.0smdj54ca.md note: rating assumes 8 x 8 mm copper)", align="hi")
    m.next("D204", "D201", "S", 0.2, 90, 0, "second 5 kW TVS (D-053) beside D201, same turn, pads in line with D201's: equal PV_POS / PV_NEG copper to both (D-055 surge share)", align="lo")
    m.next("D206", "D204", "S", 0.6, 90, 0, "round 31 (D-062): common-mode TVS PV_POS to GND beside D201 / D204, its anode on the GND copper of the PV-side polymers and Q201's source", align="lo")
    m.next("D207", "D206", "S", 0.6, 90, 0, "round 31 (D-070): negative-surge Schottky PV_POS (tab) to GND beside D206, same copper", align="lo")
    # round 31: Q201 stands upright (5.9 mm wide) with its sources (GND) E, so that its 8-via GND field (2 x 4 at the 1.3 mm pitch, 2.6 mm) fits between it
    # and the TVS column; the common-mode TVS D205 (D-062: within 5 mm of Q201's drain AND source pads) stands directly S of it, across both
    f1 = m.rect("F201")
    put(m, "Q201", 0.0, 0.0, "GND", "E", "reverse-polarity FET in the PV return, upright: drain tab (PV_NEG) W toward the header, sources (GND) E toward its plane field")
    q2 = m.rect("Q201")
    m.parts["Q201"]["x"] = round(m.parts["Q201"]["x"] + (f1[0] - q2[0]), 3)
    m.parts["Q201"]["y"] = round(m.parts["Q201"]["y"] + (f1[1] - 1.4 - q2[3]), 3)
    q2 = m.rect("Q201")
    m.lane("fgnd", q2[2] + 0.05, q2[1], q2[2] + 2.75, q2[3])      # free column E of Q201's GND sources for its plane field (checker `returns` b)
    put(m, "D205", 0.0, 0.0, "PV_NEG", "N", "round 31 (D-062): common-mode TVS across Q201 drain (PV_NEG) and source (GND), upright directly S of it, cathode N against Q201's lower edge (its drain tab W and sources E both within 5 mm)")
    d5 = m.rect("D205")
    m.parts["D205"]["x"] = round(m.parts["D205"]["x"] + (q2[0] - d5[0]), 3)
    m.parts["D205"]["y"] = round(m.parts["D205"]["y"] + (q2[1] - 0.3 - d5[3]), 3)
    m.next("D202", "D205", "S", 0.6, 0, 0, "12 V gate clamp at the FET gate / source", align="lo")
    m.next("R202", "D202", "E", 0.3, 0, 0, "gate discharge at the FET")
    m.next("R201", "D202", "S", 0.5, 0, 0, "gate feed from PV+, 100 V class: kept 0.5 mm from other copper (5.6: clearance on PV nets)", align="lo")
    m.next("TP202", "R201", "E", 0.2, 0, 0, "test pad PV return (not ground)")
    bx = m.box(list(m.parts))
    bx = (bx[0], bx[1] - 2.6, bx[2], bx[3])
    m.fill(["TP201"], bx, "test pad PV+ after the fuse, beside the fuse's PV_POS end (round 29: its place beside D201 is D204's)", None, (m.rect("F201")[2], m.rect("F201")[1]))
    bx = m.box(list(m.parts))
    m.fill(["D203"], (bx[0], bx[1] - 3.6, bx[2], bx[3]), "gate turn-off diode across R201 (anode gate net, cathode PV_POS)", None, (m.parts["R201"]["x"], m.rect("R201")[1] - 1.0))
    bx = m.box(list(m.parts))
    m.fill(["R203"], (bx[0], bx[1] - 3.0, bx[2], bx[3]), "round 31 (D-070): 47 R in series with D203's cathode, next to D203", None, (m.parts["D203"]["x"], m.rect("D203")[1] - 0.8))
    bx = m.box(list(m.parts))
    m.fill(["TP203"], (bx[0], bx[1] - 3.3, bx[2], bx[3]), "landing pad pair PV_POS / GND (plated holes, NOT populated; STOP note in the netlist)", None, (bx[2] - 4.0, bx[1] - 1.5))
    m.unblock()
    bx = m.box(list(m.parts))
    mv_, left_ = (pv_fix(m, bx) if os.environ.get("V8_AUTOMOVE") else (nudge_pass(m), pv_pairs(m)))      # round 32 (V18, H3): auto-mover retired
    print("pv PV clearance: %d moves, %d pairs left %s" % (len(mv_), len(left_), left_[:6]))
    m.note("TP202 is PV_NEG, NOT ground (solar audit L5): silkscreen 'PV-, NOT GND' beside it; a scope ground clipped there shorts Q201 (BRINGUP note).")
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
    return apply_table(rebuild("b10_pi_a_v7", "b10_pi_a_v8", change=change, note="C1010 at the 0603 land of D-055 (was 0402) in its old place across pins 8 / 9; the capacitor row N of U1001 moved N to make room."), PI_R37)


def switch():
    """build_modules_v7.switch (round 27) re-run: R1203 removed (D-065), the DEN hold D1205 / C1212 / R1213 added at U1201 between the IN line and R1202
    (D-068); the module may be up to 23 mm deep (the pocket under the front ends)."""
    import inspect
    src = inspect.getsource(B7.switch)
    src = src.replace('Module("b12_switch_v7",', 'Module("b12_switch_v8",')
    src = src.replace('"R1201", "R1202", "R1211", "R1203", "TP1203", "TP1204"]', '"R1201", "R1211", "D1205", "R1202", "C1212", "R1213", "TP1203", "TP1204"]')
    assert '"D1205"' in src
    ns = dict(B7.__dict__)
    ns.update(M=M, Module=Module, put=put, pad_at=pad_at)
    exec(compile(src, "b12_switch_v8", "exec"), ns)
    m = ns["switch"]()
    m.note("Round 31 (%s): R1203 removed (D-065); D1205 / C1212 / R1213 DEN hold (D-068) beside R1201 / R1211 / R1202." % NL)
    return apply_table(m, SW_R37)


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


RET = ["Q201", "D205", "D202", "R202", "R201", "TP202", "D203", "R203"]


def pv_split():
    """Round 32c (V18, coordinator: approved). The PV block in TWO placements so that D205 can lie along Q201's drain-to-source axis:
    b02_pv_v9 = b02_pv_v8 without the return parts (fuse F201 first, D201 / D204 in line as before, D-055; D206 / D207, TP201, TP203; same places);
    b02_pvret_v9 = the reverse-polarity FET Q201 with D205 directly beside it along its axis (PV_NEG pad under the drain side, GND pad under the
    sources: both within 5 mm, NEW_PARTS_D061.md), its GND field column, and the gate parts. Placed below the PV header, where the leg is 36 mm wide."""
    a = rebuild("b02_pv_v8", "b02_pv_v9", "B2 PV input protection: fuse and the TVS column (the reverse FET block is b02_pvret_v9)", drop=RET,
                note="Round 32c: the return parts moved to b02_pvret_v9 (D205 along Q201's axis); everything else where b02_pv_v8 had it.")
    m = Module("b02_pvret_v9", "B02", "B2 PV return: reverse-polarity FET Q201 with its common-mode TVS D205 along its drain-source axis, gate parts")
    put(m, "Q201", 0.0, 0.0, "GND", "S", "reverse-polarity FET in the PV return, axis vertical: drain tab (PV_NEG) N, sources (GND) S, at the block's lower edge")
    q2 = m.rect("Q201")
    put(m, "D205", 0.0, 0.0, "GND", "S", "round 32c (D-062, coordinator): common-mode TVS beside Q201 along its drain-source axis: PV_NEG pad level with the drain tab, GND pad level with the sources")
    d5 = m.rect("D205")
    sy = sum(pad_at(m, "Q201", n_)[1] for n_ in ("1", "2", "3")) / 3.0
    dg = pad_at(m, "D205", "GND")
    m.parts["D205"]["x"] = round(m.parts["D205"]["x"] + (q2[0] - 0.2 - d5[2]), 3)
    m.parts["D205"]["y"] = round(m.parts["D205"]["y"] + (sy - dg[1]), 3)
    # round 34: Q201's 8-via GND field (2 x 4 at 1.3 mm) BESIDE its sources (E), not under them, so that the block's upper 3.5 mm (where the
    # PV_CONN_P bottom run passes under it) holds no FET (checker `under bus`)
    m.lane("fgnd", q2[2] + 0.05, q2[1], q2[2] + 2.85, q2[1] + 5.35)
    bx = m.box(["Q201", "D205", "_fgnd"])
    gate_box = (bx[2] + 0.3, bx[1], bx[2] + 0.3 + 9.0, bx[3])
    g_ = pad_at(m, "Q201", "4")
    m.fill(["D202", "R202", "R201", "TP202", "D203", "R203"], gate_box, "gate clamp, discharge, feed from PV+, turn-off diode with its 47 R, PV- test pad (silk 'PV-, NOT GND'), beside the FET's gate", None, (gate_box[0], g_[1]), gap=0.5)
    m.unblock()
    nudge_pass(m)
    m.note("TP202 is PV_NEG, NOT ground (solar audit L5): silkscreen 'PV-, NOT GND' beside it; a scope ground clipped there shorts Q201 (BRINGUP note).")
    bx = m.box(list(m.parts))
    m.port("PV_NEG from J201 circuit 1 (through the TVS column of b02_pv_v9)", m.parts["Q201"]["x"], bx[3], "N", 7.3, 3.1)
    m.port("GND (Q201 sources) to the plane", m.parts["Q201"]["x"], bx[1], "S", 7.3, 3.1)
    m.keepout("PV nets up to 87 V clamp: 1.0 mm or more to any other net (D-054 scoped)", bx[0], bx[1], bx[2], bx[3])
    return apply_table(a, PV_R37), apply_table(m, PVRET_R37)


# =====================================================================================================================================================
# Round 37 (5 Dec 2026, placement-reasonableness audit state/CRITIC/2026-12-05_placement_reasonableness.md B1, H1 to H4, M1 to M7; EXPLICIT tables,
# no search). Coordinates are in each module file's own frame (origin = the lower-left corner of its bounding box, as the JSON prints them). The
# bounding box of every module touched is frozen (box_extra), so no block moves on the board. apply_table() runs at the end of each builder, and
# `build_modules_v8.py r37` applies the same tables to the committed round-36 module files (rebuild from JSON, no search re-run).
R37 = "round 37 (placement-reasonableness audit)"

# ---- charger control area (B1, H2, M1, M2 part). Board frame of this module: Xb = 0.8 + x, Yb = 81.0 - y (y 0 = the module's top-edge side).
#  ICHG network (B1): one block W of R181 / R114 / TP108 at pin 9, three FET columns + the dock-2 leg, each series pair touching, each 1 M gate
#  resistor beside its FET's gate pad, enables entering from the module's y = 0 edge (the TS strip / channel side) as one bundle:
#   col A2 x 50.65..55.51: Q114 over Q117 (the A-chain tail, Q117 to GND) with R187 (ICHG_A_EN -> Q114 gate) on their E side, R180 under it;
#   col A1 x 55.51..60.37: R179 (CHG_ICHG_N -> A1) under Q112, Q113 over Q112, R185 / R186 beside their gates;
#   col D1 x 60.37..65.23: Q110 (drain on CHG_ICHG_N) under Q115, R183 beside both gates;
#   x 65.4..73.12: dock-2 leg Q111 -> Q116 in a row with R184 under the two gates; R137 + C134 (DNP RC) together over Q111's drain; R127 beside.
#  Test pads: one row over the SRP / SRN Kelvin run (pads 0.2 mm or more off it), a second row above (TP117, TP120, TP106), none over 2.8 mm.
#  Input corner (H2): R139 + C136 (DNP damping leg) between R101's PV_POS pad and the SW1 test pad TP102 (moved 2.3 mm into the SW1 band), TP101 on
#  the CHG_VIN side of R101 beside C158.  R131 turned (M1, gate-drive 17.9 -> 15.3 mm).  C130 at pins 13 / 14 beside C129 (M2).
CHG_PIN_PARTS = ["U106", "C154", "C155", "JP102", "R122", "R142", "R159", "R171", "R172"]      # H1 / H3 / M3: to b01_pin_v8 at pins 1 to 8
CHG_R37 = [
    ("R187", 51.38, 4.27, 90, "B1: 1 M gate resistor of Q114 (ICHG_A_EN -> CHG_ICHG_G5), beside Q114's gate pad (0.45 mm) and Q117's gate (ICHG_A_EN), 9.7 mm from any switch-node pad"),
    ("Q117", 53.81, 3.39, 90, "B1: A-chain tail switch (ICHG_A_EN), drain up onto Q114's source (CHG_ICHG_A4), source down to GND"),
    ("Q114", 53.81, 7.25, 90, "B1: A-chain switch 3, drain up toward Q113's source (CHG_ICHG_A3) across the column gap"),
    ("R180", 51.58, 0.57, 0, "B1: ICHG_A_EN pull-down under R187 / Q117's gate"),
    ("R179", 56.385, 0.73, 0, "B1: RICHG3 leg resistor, CHG_ICHG_N pad toward the ICHG_N node, A1 pad under Q112's drain (0.45 mm)"),
    ("Q112", 57.21, 3.39, 270, "B1: A-chain switch 1, drain down onto R179, source up onto Q113's drain"),
    ("Q113", 57.21, 7.25, 270, "B1: A-chain switch 2 over Q112 (series pair touching), source toward Q114"),
    ("R185", 59.64, 3.90, 90, "B1: 1 M gate resistor of Q112 (A1_CHG_EN), beside its gate pad (0.7 mm)"),
    ("R186", 59.64, 7.40, 90, "B1: 1 M gate resistor of Q113 (A2_CHG_EN), beside its gate pad (0.7 mm), 7.7 mm from the nearest switch-node pad"),
    ("Q110", 62.07, 1.93, 270, "B1: dock-1 ICHG switch, drain down on CHG_ICHG_N, source up onto Q115's drain"),
    ("Q115", 62.07, 5.79, 270, "B1: dock-1 series FET over Q110 (series pair touching), source to GND"),
    ("R183", 64.50, 4.91, 270, "B1: 1 M gate resistor of Q110 (P1_CHG_EN), between Q110's and Q115's gate pads (0.7 mm each)"),
    ("Q111", 67.33, 3.16, 180, "B1: dock-2 ICHG switch, drain W on CHG_ICHG_N, source E onto Q116's drain"),
    ("Q116", 71.19, 3.16, 180, "B1: dock-2 series FET beside Q111 (out of the power stage; was between L101 and the bulk row)"),
    ("R184", 70.31, 0.73, 180, "B1: 1 M gate resistor of Q111 (P2_CHG_EN), under Q111's and Q116's gate pads (0.7 mm each)"),
    ("R137", 66.88, 5.59, 0, "B1: DNP ICHG RC resistor (EVM R201) on CHG_ICHG_N over Q111's drain"),
    ("C134", 69.84, 5.59, 0, "B1: DNP ICHG RC capacitor (EVM C201) touching R137 (0.5 mm pad to pad)"),
    ("R127", 66.88, 0.73, 0, "round 37: REGN -> DRV_SUP 10 R moved out of the ICHG block's column (no place at pins 23 / 24, C120 / C121 hold them)"),
    ("R138", 48.63, 11.90, 90, "round 37: ILIM RC resistor beside TP109 (CHG_ILIM) in the test-pad row over the SRP / SRN Kelvin run"),
    ("C135", 50.09, 11.90, 90, "round 37: ILIM RC capacitor touching R138"),
    ("TP104", 52.07, 11.40, 0, "L4: CHG_OUT test pad under D104's CHG_OUT tab (1.8 mm)"),
    ("C131", 54.05, 11.90, 90, "M2 (partial): SRN pin cap in the row; no place within 3 mm of pin 13 (R110 / R111 / C129 / R105 / R106 hold it, TI priority 9)"),
    ("TP121", 56.03, 11.40, 0, "B1: CHG_ICHG_A4 midpoint pad over the A columns"),
    ("TP119", 58.53, 11.40, 0, "B1: CHG_ICHG_D1 midpoint pad over the dock-1 column"),
    ("TP114", 61.03, 11.40, 0, "H3: CE pin test pad (CHG_CE_PIN; the CE strap went to b01_pin_v8, no test-pad room there)"),
    ("TP117", 56.65, 13.90, 0, "B1: ICHG_A_EN test pad, second row"),
    ("TP120", 59.15, 13.90, 0, "B1: CHG_ICHG_D2 midpoint pad, second row"),
    ("TP106", 61.65, 13.90, 0, "M3: CHG_TS test pad (the TS divider went to b01_pin_v8, no test-pad room there)"),
    ("TP105", 20.85, 1.45, 0, "round 37: REGN test pad beside R119's REGN pad (its row place went to the ICHG pads)"),
    ("R128", 44.35, 13.73, 90, "round 37: DRV_SUP -> both bootstrap anodes, its BST_A pad beside D102's (was 14.7 mm off)"),
    ("C130", 42.48, 8.45, 180, "M2: SRP pin cap beside C129 at pins 13 / 14 (SRP pad 2.5 mm from pin 14), GND pad toward U101"),
    ("R139", 10.53, 2.38, 90, "H2: DNP input damping resistor across the input bank: PV_POS pad toward C160's PV_POS pad (the end of the polymer column), not on the ACP / ACN sense taps; outside the buck lid step (a 1206 under it would be allowed, the capacitor would not)"),
    ("C136", 13.41, 2.40, 270, "H2: DNP damping capacitor touching R139 (DAMP pads in line, PV_POS 0.65 mm from its GND pad), outside the lid step (critic M6)"),
    ("D105", 16.95, 2.45, 90, "round 37: A1 NTC zener clamp, moved 6 mm W in the NTC-input group to give the damping leg the corner"),
    ("R140", 18.83, 1.58, 90, "round 37: NTC bench stand-in beside D105"),
    ("R119", 19.58, 3.93, 180, "round 37: A1 NTC pull-up, TS1 pad toward D105 / R141, REGN pad toward TP105"),
    ("TP101", 10.65, 31.45, 0, "H2: CHG_VIN test pad beside C158 / R101's CHG_VIN pad (1.0 / 1.2 mm), off the polymer zone"),
    ("R131", 30.95, 14.40, 180, "M1: Q101 gate resistor turned (gate-drive straight line 17.9 -> 15.3 mm)"),
]

# ---- new module b01_pin_v8 (H1, H3, M3): the free board area between the lid notch (Xb 35.4) and the TS strip (Xb 44.5), directly beyond U101's
# pins 1 to 10 (Yb 81.25..88.75, 1 mm body clearance to the top edge). Placed turned 180 like the charger: Xb = 36.4 + x, Yb = 88.75 - y (y 7.5 =
# the side facing U101). U106 with its two bypasses at pins 1 / 8, the CE strap at pin 7, the TS fixed divider at pin 8.
PIN_W, PIN_H = 7.88, 7.5
PIN_R37 = [
    ("U106", 4.705, 1.75, 0, "H1: TCA9517A, A side (pins 2 / 3) toward U101 pins 1 / 2 and R174 / R175 (6 mm), B side (6 / 7) toward the I2C_A lane"),
    ("C154", 2.60, 3.96, 0, "H1: VCCA (REGN) bypass under pin 1 (0.7 mm)"),
    ("C155", 6.80, 3.96, 0, "H1: VCCB (PI_3V3) bypass under pin 8 (0.7 mm)"),
    ("R142", 0.73, 1.75, 90, "H3: CE divider upper leg (VBAT_SYS -> CHG_CE_PIN), CE_PIN pad down onto R159's"),
    ("R159", 0.73, 6.02, 90, "H3: CE divider lower leg (CHG_CE_PIN -> GND)"),
    ("JP102", 2.19, 6.02, 90, "H3: CE disable link, CHG_CE_PIN pad toward U101 pin 7 (4.9 mm), CHG_CE_N pad beside R122's"),
    ("R122", 3.65, 6.02, 90, "H3: CE strap (CHG_CE_N -> GND) beside JP102"),
    ("R172", 5.11, 6.02, 270, "M3: TS fixed divider bottom leg (CHG_TS -> GND), TS pad toward U101 pin 8"),
    ("R171", 6.57, 6.02, 90, "M3: TS fixed divider top leg (REGN -> CHG_TS), TS pad toward U101 pin 8"),
]

# ---- pack / dock cells (H4, M8): the LM74800 at the HGATE FET with A at the shunt's CHG_IN pad, C / VS at the common drain, OUT at the pack-node
# strip; CAP and VS capacitors at their pins. Identical in all four cells (A1 / A2 = b03_iso_v8, P2 = b04_iso_l_v8; P1 = b04_iso_v8 for the
# controller group). DGATE (pin 1) to the DGATE FET's gate stays 14.9 mm: that gate pad is the corner pad of the FET's source column on the cell's W
# edge, under the CHG_IN lane (NTMFS5C670NL pins 1-3 S, 4 G at the end of the row), so no controller place inside the cell is nearer.
ISO_A = [
    ("U304", 6.23, 15.32, 0, "H4: LM74800 at the HGATE FET: HGATE (8) 1.8 mm from Q308's gate, A (2) 1.1 mm from the shunt's A1_CHG_IN pad, C / VS at Q308's drain, OUT (9) at the pack-node strip"),
    ("U302", 9.98, 15.67, 270, "H4: Dd-a controller beside U304, GATE (5) down toward Q305's gate across the pack-node strip (7.5 mm, the strip is 6.6 mm)"),
    ("C308", 6.80, 17.75, 180, "H4: CAP capacitor at pin 11 (1.1 mm)"),
    ("C306", 10.08, 18.45, 180, "H4: U302 VCAP at pin 1 (0.5 mm)"),
    ("C312", 6.80, 19.21, 0, "H4: middle-node (VS) capacitor beside C308"),
    ("U303", 9.98, 21.23, 270, "H4: Dd-b controller over U302"),
    ("C307", 10.08, 24.01, 180, "H4: U303 VCAP at pin 1 (0.5 mm)"),
    ("C311", 4.91, 21.42, 90, "round 37: CHG_IN node capacitor beside the shunt"),
    ("C309", 6.37, 21.42, 90, "round 37: pack-node capacitor"),
    ("C310", 5.66, 23.68, 0, "round 37: BAT_BANK capacitor"),
]
ISO_P = dict(U304="U407", U302="U405", U303="U406", C308="C412", C306="C410", C307="C411", C312="C416", C309="C413", C310="C414", C311="C415")
ISO_P2 = [(ISO_P[r], x, y, rot, why) for r, x, y, rot, why in ISO_A] + [
    ("R421", 7.67, 23.90, 90, "round 37: Dd-a EN feed off the BAT_BANK capacitor's place")]
ISO_P1 = [(ISO_P[r], x, y, rot, why) for r, x, y, rot, why in ISO_A if r in ("U304", "C308", "C312", "C311", "C309", "C310")] + [
    ("C415", 4.91, 21.42, 90, "round 37: CHG_IN node capacitor beside the shunt (as A1 / A2 / P2)"),
    ("R421", 7.62, 20.91, 90, "round 37: Dd-a EN feed"), ("R422", 8.62, 20.91, 90, "round 37: Dd-b EN feed"),
    ("R430", 5.66, 25.14, 180, "M8: P1_CHG_EN series resistor touching its pull-down R429 (was 12.8 mm apart)"),
    ("R429", 8.10, 25.14, 0, "M8: P1_CHG_EN pull-down touching R430"),
    ("TP407", 5.80, 30.98, 0, "round 37b: EN test pad where C412 / C416 stood in round 36: its pad keeps the CHG_TRUNK_1 via field F03 from lying as a 9 x 1 strip across P1's pack-node entry (round 37 run 2: PK_P1 found no strip)")]      # TP405 stays at its round-36 place: it keeps the CHG_TRUNK_1 via field F03 out of P1's pack-node entry (run 1 of round 37: the field moved there and PK_P1 found no strip)
ISO_P1 = list({t[0]: t for t in ISO_P1}.values())

# ---- Pi buck (M4, M7)
PI_R37 = [
    # M4 NOT done: the free square E of VIN pin 8 is U1001's 11-via GND return field G_U1001 (run 1 of round 37 put C1009 / C1015 there: `returns` FAIL)
    ("R1022", 7.23, 18.92, 180, "M7: force-on resistor at the EN node (EN pad beside C1018's); the long run from JP1001 is now PI_FORCE (VBAT_SYS through the jumper)"),
    ("C1018", 4.71, 18.91, 180, "M7: EN filter turned so its EN pad meets R1022's"),
]
# ---- Starlink switch (M5, partial): the programming resistors take the rows directly under the VS / output capacitors (which keep the pins)
SW_R37 = [
    ("R1204", 2.63, 12.47, 0, "M5: OCT resistor in the first row under the VS capacitors, OCT pad toward pin 7 (was 13.0 mm)"),
    ("R1205", 1.48, 11.01, 0, "M5: I2t resistor in the second row (was 15.1 mm)"),
    ("R1207", 1.48, 9.55, 0, "M5: IS resistor in the third row (was 17.2 mm from pin 4)"),
    ("R1208", 4.68, 8.46, 0, "M5: IS -> IMON resistor beside R1207 and C1204"),
    ("C1203", 6.19, 4.75, 90, "round 37: output capacitor in R1204's old place"),
    ("R1201", 4.23, 2.54, 0, "round 37: IN series resistor in R1205's old place"),
    ("R1211", 2.02, 1.48, 90, "round 37: IN pull-down in R1207's old place"),
    ("R1202", 4.23, 1.08, 0, "round 37: DEN resistor in R1208's old place"),
]
# ---- PV (M6)
PV_R37 = [("D201", 11.93, 36.30, 270, "M6: turned 180 so the two PV_NEG pads of D201 / D204 face each other (one land) and PV_POS is at both ends of the column (was PV_POS 0.70 mm from PV_NEG)")]
PVRET_R37 = [("R203", 17.43, 8.69, 180, "M6: turned and 0.35 mm N: PV_Q_D 1.0 mm from R201's PV_POS / PV_Q_G pads (was 0.66 mm)")]


def apply_table(m, table, drop=(), tag=R37):
    """Freeze the module box (the JSON frame) and put every listed part at its table place (module-file frame); drop parts that move to another
    module. Raises if a courtyard overlaps."""
    real = [r for r in m.parts if not r.startswith("_")]
    rs = [m.rect(r) for r in real] + list(getattr(m, "box_extra", []) or [])
    ox, oy = min(r[0] for r in rs), min(r[1] for r in rs)
    m.box_extra = [(ox, oy, max(r[2] for r in rs), max(r[3] for r in rs))]
    for r in drop:
        m.parts.pop(r, None)
    for r, x, y, rot, why in table:
        m.parts[r].update(x=round(x + ox, 3), y=round(y + oy, 3), rot=rot % 360, why="%s: %s" % (tag, why))
    m.free_check()
    m.note("Round 37 (%s): explicit table in scripts/build_modules_v8.py moved %s%s." % (tag, ", ".join(t[0] for t in table), ("; to b01_pin_v8: " + ", ".join(drop)) if drop else ""))
    return m


def pins():
    m = Module("b01_pin_v8", "B01", "B1 charger pin-side parts (round 37): I2C buffer U106 with its bypasses, CE strap / divider / link, TS fixed divider, beyond U101 pins 1 to 10")
    for r, x, y, rot, why in PIN_R37:
        m.at(r, x, y, rot, "%s: %s" % (R37, why))
    m.box_extra = [(0.0, 0.0, PIN_W, PIN_H)]
    m.free_check()
    m.decouple("C154", "U106", "1 VCCA", "S", 2.0)
    m.decouple("C155", "U106", "8 VCCB", "S", 2.0)
    m.note("Round 37 (audit H1 / H3 / M3): placed turned 180 at (36.4, 81.25), the area between the lid notch and the TS strip beyond U101 pins 1 to 10; its y = 7.5 side faces the pins.")
    return m


def retable(name, table, drop=(), new_name=None):
    """Round 37: the committed module file rebuilt from its JSON (no search) with the table applied, box frozen to the file's bounding box."""
    d = json.load(open(os.path.join(PL, "modules", name + ".json")))
    m = rebuild(name, new_name or name, note="round 37 retable")
    ex = d.get("extra_checks") or {}
    m.gates, m.boots, m.kelv, m.lids, m.fars = (copy.deepcopy(ex.get(k, [])) for k in ("gate_paths", "boot_paths", "kelvin", "lid_blocks", "far_from"))
    m.extra.pop("extra_checks", None)
    std = {"module", "block", "title", "units", "origin", "variant_group", "variant", "instances", "intent_files", "parts", "decoupling", "hot_loops", "ports",
           "keepouts", "bounding_box", "courtyard_area_sum_mm2", "max_height", "needs_from_neighbours", "problems", "notes", "extra_checks", "handedness", "provisional"}
    for k, v in d.items():
        if k not in std:
            m.extra[k] = copy.deepcopy(v)
    m.box_extra = [(0.0, 0.0, d["bounding_box"]["w"], d["bounding_box"]["h"])]
    return apply_table(m, table, drop)


R37_TABLES = {"b01_charger_a_v8": (CHG_R37, CHG_PIN_PARTS), "b03_iso_v8": (ISO_A, ()), "b04_iso_l_v8": (ISO_P2, ()), "b04_iso_v8": (ISO_P1, ()),
              "b10_pi_a_v8": (PI_R37, ()), "b12_switch_v8": (SW_R37, ()), "b02_pv_v9": (PV_R37, ()), "b02_pvret_v9": (PVRET_R37, ())}


BUILD = {"b03_bar_v8": bar, "b01_charger_a_v8": charger, "b01_ovp_v8": ovp, "b01_ts_v8": ts, "b02_pv_v8": pv, "b04_adc_v8": adc, "b10_pi_a_v8": pi,
         "ui_audiomoth_v8": audiomoth, "b01_rail_v8": rail, "b12_switch_v8": switch, "b01_pin_v8": pins}


def main():
    only = set(sys.argv[1:])
    if "r37" in only:      # round 37: the explicit tables on the committed module files + the new pin-side module
        for nm, (tab, drop) in R37_TABLES.items():
            out = retable(nm, tab, drop).build()
            print("%-18s %3d parts  %6.2f x %5.2f (round 37 table, %d moved)" % (out["module"], len(out["parts"]), out["bounding_box"]["w"], out["bounding_box"]["h"], len(tab)))
        out = pins().build()
        print("%-18s %3d parts  %6.2f x %5.2f" % (out["module"], len(out["parts"]), out["bounding_box"]["w"], out["bounding_box"]["h"]))
        return
    for nm, fn in BUILD.items():
        if only and nm not in only:
            continue
        out = fn().build()
        bb = out["bounding_box"]
        print("%-18s %3d parts  %6.2f x %5.2f  %6.0f mm2 (courtyards %6.0f)" % (out["module"], len(out["parts"]), bb["w"], bb["h"], bb["area_mm2"], out["courtyard_area_sum_mm2"]))
    if "conn_starlink" in only:      # round 36: J1201 on its JST VH kind
        m_ = rebuild("conn_starlink_dir", "conn_starlink_dir", note="Round 36: J1201 is a JST B2PS-VH (kind JSTVH_2; was the MINIFIT_2 size label).")
        out = m_.build()
        print("conn_starlink_dir:", [(p_["ref"], p_["kind"], p_["w"], p_["l"], p_["h"]) for p_ in out["parts"] if p_["ref"] == "J1201"], out["bounding_box"])
        return
    if "conn_pi" in only:      # round 34 (final audit H1): J1001's pad nets re-read from the netlist (circuits 9 / 19 GND, 17 ICHG_A_EN, 2 / 3 I2C_A)
        m_ = rebuild("conn_pi", "conn_pi", note="Round 34 (final audit H1): pad nets re-read from state/intent (the round-23 file had 9 / 19 on +5V_PI, 17 on SL_DEN, 2 / 3 on PI_SDA / PI_SCL).")
        out = m_.build()
        print("conn_pi rebuilt:", [(q["n"], q["net"]) for p_ in out["parts"] for q in p_["pads"] if q["n"] in ("2", "3", "9", "17", "19")])
        return
    if "pv_split" in only:
        for m_ in pv_split():
            out = m_.build()
            bb = out["bounding_box"]
            print("%-18s %3d parts  %6.2f x %5.2f  %6.0f mm2 (courtyards %6.0f)" % (out["module"], len(out["parts"]), bb["w"], bb["h"], bb["area_mm2"], out["courtyard_area_sum_mm2"]))
        return
    if not only or only & {"b03_iso_v8", "b04_iso_v8", "b04_iso_l_v8"}:
        for m in iso_cells():
            apply_table(m, R37_TABLES[m.name][0])      # round 37 (audit H4 / M8)
            out = m.build()
            bb = out["bounding_box"]
            print("%-18s %3d parts  %6.2f x %5.2f  %6.0f mm2 (courtyards %6.0f)" % (out["module"], len(out["parts"]), bb["w"], bb["h"], bb["area_mm2"], out["courtyard_area_sum_mm2"]))


if __name__ == "__main__":
    main()
