"""Write state/schematic/18_audiomoth_ui.yaml (placement table, sheet 18, round 1, 9 Dec 2026).

Every coordinate is written here in GRID UNITS (1 u = 1.27 mm) and converted, so nothing can land off the grid.
Pin positions: out/sch/18_audiomoth_ui/pinpos.py LIB_ID X Y ROT [MIRROR]. Device:R / C rot 0 vertical pin 1 on top,
rot 90 horizontal pin 1 left, rot 270 pin 1 right. Device:D_TVS rot 270 vertical pin 1 on top.
U1401 (copper-lcsc:TPS2553DBVR_C55266) rot 0 at (X0, Y0): left IN (-10,-2), GND (-10,0), EN (-10,+2);
right OUT (+10,-2), ILIM (+10,0), FAULT (+10,+2).
D1401 (Power_Protection:USBLC6-2SC6): I/O1 pin 1 (-4,0) / pin 6 (+4,0), I/O2 pin 3 (-4,+2) / pin 4 (+4,+2), VBUS pin 5 (0,-4),
GND pin 2 (0,+6). Q1701 (Transistor_FET:Q_NMOS_GSD): G pin 1 (-4,0), S pin 2 (+2,+4), D pin 3 (+2,-4).
Drawn like TI Figure 9-6 (tps2553.pdf p.23): 5 V on IN with 0.1 uF at the pin on the left, EN from the control line, RILIM
ILIM to GND, OUT to the right with the USB bulk capacitor and the port. ESD array D1401 at the outside-facing header J1401
(usblc6-2sc6.md 8: ST Figure 14, p.8). Button / LED block (B17): low-side N-FET driver, ESD at J1701.
Run: .venv/bin/python out/sch/18_audiomoth_ui/make_table.py   (apply.sh runs it first)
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


YP = 60                    # +5V_PI / AM_VBUS power line (top band)
YE = 74                    # AM_EN line
X0, Y0 = 140, 62           # U1401 centre: left pins x 130, right pins x 150
# ---- B14 power: +5V_PI -> C1402 bulk, C1401 at IN -> U1401 -> AM_VBUS (C1403, C1404, R1404, TP1401) -> D1401 VBUS, J1401.1
part("C1402", 68, YP + 3, 0)
part("C1401", 112, YP + 3, 0)       # at the IN pin; fields on its left
part("U1401", X0, Y0, 0)
part("R1402", 92, YE + 3, 0)          # AM_EN pull-down at the line
part("TP1403", 118, YE, 0)            # AM_EN test pad, pointing up
part("R1401", 154, 71, 0)             # RILIM: pin 1 (68) AM_ILIM, pin 2 (74) GND
part("C1403", 168, YP + 3, 0)         # P (60) AM_VBUS, N (66) GND
part("C1404", 190, YP + 3, 0)
part("R1404", 212, YP + 3, 0)
part("TP1401", 228, YP, 0)
part("D1401", 246, 76, 0)             # VBUS (246, 72), GND (246, 82), I/O1 (242 / 250, 76), I/O2 (242 / 250, 78)
part("J1401", 298, 70, 0)             # pins x 294: 1 (66) AM_VBUS, 2 (68) AM_DM, 3 (70) AM_DP, 4 (72) GND, 5 (74) nc
# ---- B14 data in from the Pi: J1402 mirrored, pins on the right at x 40: 1 (94) .. 7 (106)
part("J1402", 36, 100, 0, "y")
part("TP1402", 56, 94, 0)
# ---- B17: J1701 pins x 300: 1 (123) UI_LED_A, 2 (125) UI_LED_K, 3 (127) PWRBTN_A, 4 (129) PWRBTN_B, 5 / 6 nc
XT = 288                   # ESD column
R1, R2, R3, R4 = 108, 120, 132, 144   # one row per used J1701 circuit, 12 u apart (room for a TVS + GND under each)
part("J1701", 304, 127, 0)
part("D1703", XT, R1 + 3, 270)        # pin 1 (top) on the row, pin 2 GND
part("D1702", XT, R2 + 3, 270)
part("D1701", XT, R3 + 3, 270)
part("D1704", XT, R4 + 3, 270)
part("R1701", 252, R1, 90)            # pin 1 left (249) PI_3V3, pin 2 right (255) UI_LED_A
part("R1702", 252, R2, 270)           # pin 1 right (255) UI_LED_K, pin 2 left (249) UI_LED_D
part("Q1701", 220, R2 + 4, 0)         # D (222, R2), S (222, R2 + 8), G (216, R2 + 4)
part("R1703", 208, R2 + 7, 0)         # pin 1 (R2 + 4) BTN_LED, pin 2 (R2 + 10) GND

# ---------------- wires ----------------
w = []
# +5V_PI rail -> C1402 -> C1401 -> IN
w.append(W((60, YP), (68, YP))); w.append(W((68, YP), (112, YP))); w.append(W((112, YP), "U1401.1"))
# GND pin: left, then down to its symbol (between IN and EN: no crossing)
w.append(W("U1401.2", (126, 62), (126, 67)))
# EN: AM_EN global (26) -> R1402 (92) -> TP1403 (110) -> x 128 -> up to EN
w.append(W((26, YE), (92, YE))); w.append(W((92, YE), (118, YE))); w.append(W((118, YE), (128, YE), (128, 64), "U1401.3"))
# ILIM -> RILIM
w.append(W("U1401.5", (154, 62), "R1401.1"))
# OUT -> AM_VBUS line -> J1401.1
vx = [150, 168, 190, 212, 228, 246, 292]
w.append(W("U1401.6", (168, YP)))
for a, b in zip(vx[1:], vx[2:]):
    w.append(W((a, YP), (b, YP)))
w.append(W((292, YP), (292, 66), "J1401.1"))
w.append(W((246, YP), "D1401.5"))
# data stubs (labels carry AM_DP / AM_DM: the pin orders of J1402 / J1401 (D- above D+) and D1401 (I/O1 above I/O2) differ)
w.append(W("D1401.1", (234, 76))); w.append(W("D1401.3", (234, 78)))
w.append(W("D1401.6", (258, 76))); w.append(W("D1401.4", (258, 78)))
w.append(W("J1401.2", (282, 68))); w.append(W("J1401.3", (282, 70)))
w.append(W("J1401.4", (288, 72), (288, 73)))
w.append(W("J1402.1", "TP1402.1"))
w.append(W("J1402.2", (52, 96))); w.append(W("J1402.3", (52, 98)))
w.append(W("J1402.4", (46, 100), (46, 101)))
# B17 fan-out from J1701 to four rows (jog columns 298 / 294 / 292 / 296: no crossing)
w.append(W("J1701.1", (298, 123), (298, R1), (XT, R1)))
w.append(W("J1701.2", (294, 125), (294, R2), (XT, R2)))
w.append(W("J1701.3", (292, 127), (292, R3), (XT, R3)))
w.append(W("J1701.4", (296, 129), (296, R4), (XT, R4)))
w.append(W((XT, R1), "R1701.2")); w.append(W((XT, R2), "R1702.1"))
w.append(W((XT, R3), (276, R3))); w.append(W((XT, R4), (276, R4)))
w.append(W("R1702.2", "Q1701.3"))
w.append(W("Q1701.1", (208, R2 + 4))); w.append(W((208, R2 + 4), (196, R2 + 4)))
w.append(W("R1701.1", (242, R1), (242, R1 - 2)))   # round 2 (critic L8): arrow on a vertical stub

symbols = []
k = [0]


def sym(lib, val, x, y, rot=None):
    k[0] += 1
    s = {"ref": f"#PWR18{k[0]:02d}", "lib_id": lib, "value": val, "at": P(x, y)}
    if rot is not None:
        s["rot"] = rot
    symbols.append(s)


sym("power:VCC", "+5V_PI", 60, YP)
sym("power:VCC", "PI_3V3", 242, R1 - 2, 0)
# Copper refuses a power symbol ON a pin (PIN_OVERLAP): each ground pin gets a 1 u stub down to its GND symbol
for pin, (x, y) in {"C1402.2": (68, YP + 6), "C1401.2": (112, YP + 6), "R1402.2": (92, YE + 6), "R1401.2": (154, 74),
                    "C1403.2": (168, YP + 6), "C1404.2": (190, YP + 6), "R1404.2": (212, YP + 6), "D1401.2": (246, 82),
                    "D1703.2": (XT, R1 + 6), "D1702.2": (XT, R2 + 6), "D1701.2": (XT, R3 + 6), "D1704.2": (XT, R4 + 6),
                    "Q1701.2": (222, R2 + 8), "R1703.2": (208, R2 + 10)}.items():
    w.append(W(pin, (x, y + 1)))
    sym("power:GND", "GND", x, y + 1)
for x, y in ((126, 67), (288, 73), (46, 101)):
    sym("power:GND", "GND", x, y)

labels = [
    {"net": "AM_EN", "at": P(26, YE), "kind": "global", "rot": 180},
    {"net": "BTN_LED", "at": P(196, R2 + 4), "kind": "global", "rot": 180},
    {"net": "PWRBTN_A", "at": P(276, R3), "kind": "global", "rot": 180},
    {"net": "PWRBTN_B", "at": P(276, R4), "kind": "global", "rot": 180},
    {"net": "AM_VBUS", "at": P(153, YP)},
    {"net": "AM_ILIM", "at": P(154, 68), "rot": 90},
    # stub labels sit on the FREE end of their stub (round 1: mid-stub labels left 8 dangling wire ends, ERC)
    {"net": "AM_DP", "at": P(234, 76)}, {"net": "AM_DM", "at": P(234, 78)},
    {"net": "AM_DP", "at": P(258, 76), "rot": 180}, {"net": "AM_DM", "at": P(258, 78), "rot": 180},
    {"net": "AM_DM", "at": P(282, 68)}, {"net": "AM_DP", "at": P(282, 70)},
    {"net": "AM_PI_VBUS", "at": P(42, 94)},
    {"net": "AM_DM", "at": P(52, 96), "rot": 180}, {"net": "AM_DP", "at": P(52, 98), "rot": 180},
    {"net": "UI_LED_A", "at": P(262, R1)},
    {"net": "UI_LED_K", "at": P(262, R2)},
    {"net": "UI_LED_D", "at": P(226, R2)},
]

nets = ["GND", "+5V_PI", "PI_3V3", "AM_EN", "AM_VBUS", "AM_ILIM", "AM_DP", "AM_DM", "AM_PI_VBUS",
        "BTN_LED", "PWRBTN_A", "PWRBTN_B", "UI_LED_A", "UI_LED_K", "UI_LED_D"]

spec = {
    "U1401": "ILIM 448 / 502 / 562 mA",
    "C1403": "150 uF 10 V polymer",
    "D1401": "USB ESD array, 3.5 pF",
    "J1401": "GH 5 p, to the bulkhead",
    "J1402": "GH 7 p, from a Pi USB port",
    "J1701": "GH 6 p, button",
    "Q1701": "N-FET 60 V, SOT-23",
    "R1701": "TBD (PV0 LED), 0603",
    "R1702": "TBD, may be 0 ohm, 0603",
    "D1701": "5 V bidir. ESD", "D1702": "5 V bidir. ESD", "D1703": "5 V bidir. ESD", "D1704": "5 V bidir. ESD",
    "TP1401": "AM_VBUS", "TP1402": "Pi VBUS (unused)", "TP1403": "AM_EN",
}
RV = ["Reference", "Value", "MPN", "LCSC"]
RS = ["Reference", "Spec", "MPN", "LCSC"]
DV = ["Reference", "Value", "LCSC", "Spec"]
TS = ["Reference", "Spec"]


def F(x, y, show, justify=None):
    d = {"at": P(x, y), "show": show}
    if justify:
        d["justify"] = justify
    return d


fields = {
    "C1402": F(70.5, 62, RV),
    "C1401": F(109.5, 62, RV, "right"),
    "U1401": F(132, 68, DV),
    "R1402": F(93.5, 76.5, RV),
    "TP1403": F(119.5, 76, TS),
    "R1401": F(155.5, 69.5, RV),
    "C1403": F(170.5, 62, RS),
    "C1404": F(192.5, 62, RV),
    "R1404": F(213.5, 62, RV),
    "TP1401": F(229.5, 56, TS),
    "D1401": F(248, 64, DV),
    "J1401": F(302, 66, RS),
    "J1402": F(33, 94, RS, "right"),
    "TP1402": F(57.5, 91, TS),
    "J1701": F(306.5, 123, RS),
    "D1703": F(285.5, R1 + 2, DV, "right"),
    "D1702": F(285.5, R2 + 2, DV, "right"),
    "D1701": F(285.5, R3 + 2, DV, "right"),
    "D1704": F(285.5, R4 + 2, DV, "right"),
    "R1701": F(249, R1 + 3, TS),
    "R1702": F(249, R2 + 3, TS),
    "Q1701": F(225, R2 + 3, RS),
    "R1703": F(206.5, R2 + 7, RV, "right"),
}

sp = importlib.util.spec_from_file_location("n18", R + "/out/sch/18_audiomoth_ui/notes18.py")
n18 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(n18)

tab = {
    "parts": parts,
    "pwr_flags": {},
    "patch": {"spec": spec, "draw": {"nets": nets, "symbols": symbols, "wires": w, "labels": labels}},
    "fields": fields,
    "notes": n18.NOTES,
}
hdr = ("# Placement table, sheet 18_audiomoth_ui (B14: AudioMoth USB power switch U1401 TPS2553 from +5V_PI, USB data pass-through\n"
       "# J1402 -> J1401 with ESD array D1401; B17: panel button contacts and LED ring driver Q1701 at J1701). Round 1, 9 Dec 2026.\n"
       "# GENERATED by out/sch/18_audiomoth_ui/make_table.py (grid units -> mm): edit that script, not this file.\n"
       "# Source of every connection: state/intent/B14_audiomoth.yaml, B17_ui.yaml. Pins: tps2553.md 2 (p.4), usblc6-2sc6.md 2 (p.1),\n"
       "# nx138bk.md 2 (p.2), pesd5v0s1bl.md 2 (p.2), connectors.md (GH); LIBRARY_V8 pinmaps.\n"
       "# No PWR_FLAG on this sheet: +5V_PI and PI_3V3 (sheet 16) and GND (sheet 11) are flagged at their sources.\n")
open(R + "/state/schematic/18_audiomoth_ui.yaml", "w").write(hdr + yaml.safe_dump(tab, sort_keys=False, width=200, allow_unicode=True))
print("table written:", len(parts), "parts,", len(w), "wire runs,", len(symbols), "symbols,", len(labels), "labels,", len(n18.NOTES), "note blocks")
