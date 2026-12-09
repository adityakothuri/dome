"""Write state/schematic/17_starlink.yaml (placement table, sheet 17, round 1, 9 Dec 2026).

Every coordinate is written here in GRID UNITS (1 u = 1.27 mm) and converted, so nothing can land off the grid.
Pin positions: out/sch/17_starlink/pinpos.py LIB_ID X Y ROT [MIRROR]. Device:R / C rot 0 vertical pin 1 on top, rot 90
horizontal pin 1 left, rot 270 pin 1 right. D_Schottky / D_Zener (pin 1 = K): rot 270 cathode on top, rot 180 cathode right.
U1201 (dome-a-local:BTG7016A-1EPW) rot 0 at (X0, Y0): left VS (-8,-10), IN (-8,-6), DEN (-8,-4), I2t (-8,0), OCT (-8,+2),
GND (-8,+10); right OUT 8 / 9 / 10 / 12 / 13 / 14 at (+8,-10..0), IS (+8,+4), IDL (+8,+6), NC (+8,+10).
Drawn like Infineon Figure 54 (btg7016a-1epw.pdf p.77): VBAT_SYS on top into VS with CVS1, IN / DEN from the controller
(here the Pi line SL_SW_EN) through RIN / RDEN on the left, RI2t / ROCT / RGND / CVSGND on the device GND pin, OUT to the
right with COUT and the load, IS chain RSENSE / RIS_PROT / CSENSE to the ADC (here U465 AIN2 on sheet 15).
Run: .venv/bin/python out/sch/17_starlink/make_table.py   (apply.sh runs it first)
"""
import importlib.util

import yaml

R = "/Users/sandhyakothuri/dome-a-pcb"
U = 1.27


def m(v):
    return round(v * U, 2)


def P(x, y):
    return [m(x), m(y)]


def W(*pts):
    return [P(*p) if isinstance(p, tuple) else p for p in pts]


parts = {}


def part(ref, x, y, rot=0, mirror=None):
    parts[ref] = {"at": P(x, y), "rot": rot}
    if mirror:
        parts[ref]["mirror"] = mirror


X0, Y0 = 130, 96           # U1201 centre: left pins x 122, right pins x 138
YB = 56                    # VBAT_SYS bus (top band)
YI, YD = 72, 92            # IN line (SL_SW_EN / SL_IN), DEN line (SL_DEN_HOLD / SL_DENP)
YO = 76                    # SL_VIN / SL_OUT output line
YS = 100                   # IS sense line (SL_IS / SL_IMON)
XD = 100                   # SL_DGND vertical

part("U1201", X0, Y0, 0)
# ---- supply: CVS1 on the bus
part("C1202", 116, YB + 3, 0)
# ---- IN / DEN from the Pi line (D-068 peak hold), Figure 54 RIN / RDEN
part("R1211", 34, YD + 3, 0)          # pull-down at the line
part("D1205", 56, YD, 180)            # A (53) left on SL_SW_EN, K (59) right on SL_DEN_HOLD
part("C1212", 70, YD + 3, 0)
part("R1213", 88, YD + 3, 0)
part("R1202", 98, YD, 90)             # RDEN: pin 1 (95) SL_DEN_HOLD, pin 2 (101) SL_DENP
part("TP1204", 112, YD, 180)          # SL_DENP test pad, pointing down
part("R1201", 104, YI, 90)            # RIN: pin 1 (101) SL_SW_EN, pin 2 (107) SL_IN
part("TP1203", 114, YI, 0)            # SL_IN test pad, pointing up
# ---- device GND pin network (Figure 54: RI2t, ROCT to the GND pin; RGND to module ground; CVSGND VS to GND pin)
part("R1205", 110, 108, 270)          # pin 1 right (113) SL_I2T, pin 2 left (107) SL_DGND
part("R1204", 110, 120, 270)          # pin 1 right (113) SL_OCT, pin 2 left (107) SL_DGND
part("C1201", 90, 114, 90)            # pin 1 left (87) VBAT_SYS, pin 2 right (93) SL_DGND
part("R1206", XD, 135, 0)             # pin 1 (132) SL_DGND, pin 2 (138) GND
# ---- output: OUT pins joined, SL_VIN line, link, SL_OUT line, header
part("C1203", 150, YO + 3, 0)
part("D1201", 168, YO + 3, 270)       # K (76) top on SL_VIN, A (82) GND
part("TP1201", 186, YO, 0)
part("TP1202", 200, 80, 0)            # pads 1 (196, 80) SL_VIN, 2 (196, 82) GND
part("JP1201", 214, YO, 90)           # pin 1 (211) SL_VIN, pin 2 (217) SL_OUT
part("TP1205", 230, YO, 0)
part("C1209", 240, YO + 3, 0)
part("R1229", 258, YO + 3, 0)         # pin 1 (76) SL_OUT, pin 2 (82) SL_DAMP
part("C1211", 258, 88, 0)             # pin 1 (85) SL_DAMP, pin 2 (91) GND
part("D1204", 276, YO + 3, 270)       # K (76) SL_OUT, A (82) GND
part("J1201", 298, 80, 0, "x")        # mirrored: pin 2 (294, 78) SL_OUT above pin 1 (294, 80) GND
# ---- IS sense chain to U465 AIN2 (sheet 15)
part("R1207", 148, YS + 3, 0)
part("R1208", 158, YS, 90)            # pin 1 (155) SL_IS, pin 2 (161) SL_IMON
part("C1204", 172, YS + 3, 0)
part("R1212", 190, YS + 3, 0)
part("D1202", 208, YS - 3, 270)       # K (94) top to PI_3V3, A (100) SL_IMON

# ---------------- wires ----------------
w = []
# VBAT_SYS bus -> VS (wire up from the pin tip)
w.append(W((96, YB), (116, YB))); w.append(W((116, YB), (122, YB)))
w.append(W("U1201.15", (122, YB)))
# IN line: global label (26) -> node A (34) -> R1201 -> SL_IN -> TP1203 -> jog x 118 -> IN
w.append(W((26, YI), (34, YI))); w.append(W((34, YI), "R1201.1"))
w.append(W("R1201.2", (114, YI))); w.append(W((114, YI), (118, YI), (118, 90), "U1201.2"))
# node A down to the DEN branch: R1211 pull-down, D1205 peak-hold diode
w.append(W((34, YI), (34, YD))); w.append(W((34, YD), "D1205.2"))
w.append(W("D1205.1", (70, YD))); w.append(W((70, YD), (88, YD))); w.append(W((88, YD), "R1202.1"))
w.append(W("R1202.2", (112, YD))); w.append(W((112, YD), "U1201.3"))
# I2t / OCT / GND pin to the SL_DGND network
w.append(W("U1201.5", (118, 96), (118, 108), "R1205.1"))
w.append(W("U1201.7", (120, 98), (120, 120), "R1204.1"))
w.append(W("U1201.1", (122, 132), (116, 132))); w.append(W((116, 132), (XD, 132)))   # split at the flag #FLG1701
w.append(W("R1205.2", (XD, 108))); w.append(W((XD, 108), (XD, 114))); w.append(W((XD, 114), (XD, 120)))
w.append(W("R1204.2", (XD, 120))); w.append(W((XD, 120), (XD, 132))); w.append(W((XD, 132), "R1206.1"))
w.append(W("C1201.2", (XD, 114))); w.append(W("C1201.1", (84, 114)))
# OUT pins joined (p.8 note 1) on x 142, up to the SL_VIN line
outs = {8: 86, 9: 88, 10: 90, 12: 92, 13: 94, 14: 96}
for pin, y in outs.items():
    w.append(W(f"U1201.{pin}", (142, y)))
ys = sorted(outs.values())
for a, b in zip(ys, ys[1:]):
    w.append(W((142, a), (142, b)))
w.append(W((142, 86), (142, YO)))
vx = [142, 150, 168, 186, 196]
for a, b in zip(vx, vx[1:]):
    w.append(W((a, YO), (b, YO)))
w.append(W((196, YO), "JP1201.1")); w.append(W((196, YO), "TP1202.1"))
ox = [230, 240, 258, 276, 290]
w.append(W("JP1201.2", (230, YO)))
for a, b in zip(ox, ox[1:]):
    w.append(W((a, YO), (b, YO)))
w.append(W((290, YO), (290, 78), "J1201.2"))
w.append(W("R1229.2", (258, 84))); w.append(W((258, 84), "C1211.1")); w.append(W((258, 84), (260, 84)))
# IS chain
w.append(W("U1201.4", (148, YS))); w.append(W((148, YS), "R1208.1"))
sx = [172, 190, 208, 226]
w.append(W("R1208.2", (172, YS)))
for a, b in zip(sx, sx[1:]):
    w.append(W((a, YS), (b, YS)))

symbols = []
k = [0]


def sym(lib, val, x, y, rot=None):
    k[0] += 1
    s = {"ref": f"#PWR17{k[0]:02d}", "lib_id": lib, "value": val, "at": P(x, y)}
    if rot is not None:
        s["rot"] = rot
    symbols.append(s)


sym("power:VCC", "VBAT_SYS", 96, YB)
sym("power:VCC", "VBAT_SYS", 84, 114)
# Copper refuses a power symbol ON a pin (PIN_OVERLAP): each ground pin gets a 1 u stub down to its GND symbol
for pin, (x, y) in {"C1202.2": (116, YB + 6), "R1211.2": (34, YD + 6), "C1212.2": (70, YD + 6), "R1213.2": (88, YD + 6),
                    "R1206.2": (XD, 138), "C1203.2": (150, YO + 6), "D1201.2": (168, YO + 6), "TP1202.2": (196, 82),
                    "C1209.2": (240, YO + 6), "C1211.2": (258, 91), "D1204.2": (276, YO + 6), "R1207.2": (148, YS + 6),
                    "C1204.2": (172, YS + 6), "R1212.2": (190, YS + 6)}.items():
    w.append(W(pin, (x, y + 1)))
    sym("power:GND", "GND", x, y + 1)
w.append(W("J1201.1", (292, 80), (292, 83)))
sym("power:GND", "GND", 292, 83)
w.append(W("D1202.1", (208, 93)))
sym("power:VCC", "PI_3V3", 208, 93)

labels = [
    {"net": "SL_SW_EN", "at": P(26, YI), "kind": "global", "rot": 180},
    {"net": "SL_IMON", "at": P(226, YS), "kind": "global"},
    {"net": "SL_IN", "at": P(108, YI)},
    {"net": "SL_DEN_HOLD", "at": P(73, YD)},
    {"net": "SL_DENP", "at": P(102, YD)},
    {"net": "SL_I2T", "at": P(118, 106), "rot": 90},
    {"net": "SL_OCT", "at": P(120, 118), "rot": 90},
    {"net": "SL_DGND", "at": P(104, 132)},
    {"net": "SL_VIN", "at": P(152, YO)},
    {"net": "SL_OUT", "at": P(242, YO)},
    {"net": "SL_DAMP", "at": P(260, 84)},
    {"net": "SL_IS", "at": P(149, YS)},
]

nets = ["GND", "VBAT_SYS", "PI_3V3", "SL_SW_EN", "SL_IMON", "SL_IN", "SL_DEN_HOLD", "SL_DENP", "SL_I2T", "SL_OCT",
        "SL_DGND", "SL_VIN", "SL_OUT", "SL_DAMP", "SL_IS"]

spec = {
    "R1211": "4.7 k 1 % pull-down", "R1201": "4.7 k 1 % (RIN)", "R1202": "4.7 k 1 % (RDEN)", "R1213": "22 k 1 % bleed",
    "R1204": "30.1 k 1 % (ROCT)", "R1205": "21.5 k 1 % (RI2t)", "R1206": "47 R 1 % (RGND, p.78)",
    "R1207": "1.00 k 1 % (RSENSE)", "R1208": "4.7 k 1 % (RIS_PROT)", "R1212": "1.30 k 1 %",
    "C1201": "22 nF 50 V X7R", "C1202": "100 nF 50 V X7R", "C1203": "100 nF 50 V X7R", "C1204": "10 nF 50 V X7R",
    "C1212": "22 nF 50 V X7R", "C1209": "2.2 uF 100 V X7R", "C1211": "22 uF 50 V X7R", "R1229": "0.22 R 1 % 1206",
    "D1205": "Schottky 30 V 0.2 A", "D1202": "Schottky 30 V 0.2 A", "D1201": "Schottky 40 V 5 A",
    "D1204": "TVS 16 V 3 kW", "JP1201": "1.0 milliohm link, FITTED",
    "U1201": "pin 15 = EP = VS",
    "TP1201": "SL_VIN", "TP1203": "SL_IN", "TP1204": "SL_DENP", "TP1205": "SL_OUT", "TP1202": "dummy-load pads",
    "J1201": "JST VH 2 p",
}
spec2 = {
    "C1201": "0603 soft (CVSGND)", "C1202": "0603 soft (CVS1)", "C1203": "0603 soft (COUT)", "C1204": "0402 (CSENSE)",
    "C1212": "0603 soft (hold)", "C1209": "1210 soft", "C1211": "1210, DNP (B4)", "R1229": "DNP (bench B4)", "J1201": "10 A, AWG 16",
}
RS = ["Reference", "Spec", "MPN", "LCSC"]
CS = ["Reference", "Spec", "Spec2"]
TS = ["Reference", "Spec"]


def F(x, y, show, justify=None):
    d = {"at": P(x, y), "show": show}
    if justify:
        d["justify"] = justify
    return d


fields = {
    "U1201": F(124, 76, ["Reference", "Value", "LCSC", "Spec"]),
    "C1202": F(113.5, 58, CS, "right"),
    "R1211": F(32.5, 93.5, RS, "right"),
    "D1205": F(52, 83.5, RS),
    "C1212": F(72.5, 94.5, CS),
    "R1213": F(89.5, 94.5, RS),
    "R1202": F(95, 83.5, RS),
    "TP1204": F(110.5, 95.5, TS, "right"),
    "R1201": F(99, 64.5, RS),
    "TP1203": F(115.5, 68.5, TS),
    "R1205": F(101, 100.5, RS),
    "R1204": F(103, 122.5, RS),
    "C1201": F(83, 117, CS),
    "R1206": F(101.5, 134.5, RS),
    "C1203": F(152.5, 78.5, CS),
    "D1201": F(169.5, 78.5, RS),
    "TP1201": F(187.5, 73, TS),
    "TP1202": F(203, 80, TS),
    "JP1201": F(208, 66.5, RS),
    "TP1205": F(231.5, 73, TS),
    "C1209": F(242.5, 78.5, CS),
    "R1229": F(259.5, 77.5, CS),
    "C1211": F(260.5, 88.5, CS),
    "D1204": F(277.5, 78.5, RS),
    "J1201": F(300, 84, ["Reference", "Spec", "Spec2", "MPN", "LCSC"]),
    "R1207": F(149.5, 103, RS),
    "R1208": F(155, 92, RS),
    "C1204": F(174.5, 102.5, CS),
    "R1212": F(191.5, 102.5, RS),
    "D1202": F(209.5, 93, RS),
}

sp = importlib.util.spec_from_file_location("n17", R + "/out/sch/17_starlink/notes17.py")
n17 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(n17)

tab = {
    "parts": parts,
    "pwr_flags": {},
    "patch": {
        # local flag (precedent sheet 10 CHG_OVP_MID, sheet 16 PI_5V_ANODE): SL_DGND feeds U1201 pin 1 GND (power_in in the
        # symbol) and is reached from board GND only through the passive RGND R1206 (Figure 54 p.77); not in pwr_flag_needed
        # (RISKS sheet 17 item 1)
        "flag": {"SL_DGND": {"ref": "#FLG1701", "at": P(116, 132), "local": True}},
        "spec": spec, "spec2": spec2, "draw": {"nets": nets, "symbols": symbols, "wires": w, "labels": labels}},
    "fields": fields,
    "notes": n17.NOTES,
}
hdr = ("# Placement table, sheet 17_starlink (B12: Starlink output switch U1201 BTG7016A-1EPW on VBAT_SYS, D-068 DEN peak hold,\n"
       "# IS sense chain to U465 AIN2, output clamp D1201, isolation link JP1201, TVS D1204, header J1201). Round 2, 9 Dec 2026.\n"
       "# GENERATED by out/sch/17_starlink/make_table.py (grid units -> mm): edit that script, not this file.\n"
       "# Source of every connection: state/intent/B12_starlink.yaml. Pins: btg7016a-1epw.md 2 (p.7, p.8), bat54ht1g.md (pin 1 K),\n"
       "# ss54.md / tvs_bat_smdj16a.md (band = K), connectors.md (J1201 circuit 1 GND, 2 SL_OUT); LIBRARY_V8 pinmaps.\n"
       "# No PWR_FLAG on this sheet: VBAT_SYS (sheet 15), GND (sheet 11) and PI_3V3 (sheet 16) are flagged at their sources.\n")
open(R + "/state/schematic/17_starlink.yaml", "w").write(hdr + yaml.safe_dump(tab, sort_keys=False, width=200, allow_unicode=True))
print("table written:", len(parts), "parts,", len(w), "wire runs,", len(symbols), "symbols,", len(labels), "labels,", len(n17.NOTES), "note blocks")
