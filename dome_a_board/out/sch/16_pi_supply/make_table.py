"""Write state/schematic/16_pi_supply.yaml (placement table, sheet 16, round 1, 9 Dec 2026).

Every coordinate is written here in GRID UNITS (1 u = 1.27 mm) and converted, so nothing can land off the grid.
Pin positions: out/sch/16_pi_supply/pinpos.py LIB_ID X Y ROT. Device:R / C / L: rot 0 vertical pin 1 on top, rot 180
pin 1 at the bottom, rot 90 horizontal pin 1 left, rot 270 pin 1 right. U1001 (TPS56837, copper-lcsc symbol) rot 90:
MODE / PGND / VIN / BOOT / SW on the TOP edge at x-4..x+4 u, y-9 u; EN / FB / AGND / PG / SS on the BOTTOM edge, y+9 u.
U1002 LM74700 rot 0 (round 2: centred under Q1001 as TI Fig. 10-1): ANODE (-6, -8), GATE (0, -8), CATHODE (+6, -8), VCAP (-10, +2), EN (-10, +4), GND (0, +8).
Q1001 drawn with the KiCad SO-8 N-MOSFET glyph Transistor_FET:IRF8721PBF-1 (round 2, critic r1 M5), rot 90 mirror y:
S 1-3 stacked at (-4, -2), D 5-8 stacked at (+4, -2), G (0, +4); body diode anode S, cathode D (points to the Pi).
J1001 Conn_02x10_Top_Bottom rot 0: 1..10 at (-4, -8..+10), 11..20 at (+6, -8..+10).
Run: .venv/bin/python out/sch/16_pi_supply/make_table.py   (apply.sh runs it first)
"""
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


# ---------------- band A: Pi buck U1001 like TI Fig. 7-1 (tps56837.pdf p.17), drawn rotated ----------------
X, Y = 106, 53                      # U1001 centre: top pins y 44, bottom pins y 62
part("U1001", X, Y, 90)
YB, YG = 36, 42                     # VBAT_SYS input bus, PGND / input-capacitor return line
CIN = {"C1016": 25, "C1015": 38, "C1009": 51, "C1008": 64, "C1007": 77, "C1010": 90}
for r, x in CIN.items():
    part(r, x, 39, 0)
part("R1001", 89, 44, 270)          # pin 1 right (92) PI_MODE, pin 2 left (86) to its OWN AGND symbol (round 2, critic r1 L5)
part("R1006", 119, 30, 90)          # 116 PI_BOOT, 122 PI_BOOT_C
part("C1011", 135, 30, 90)          # 132 PI_BOOT_C, 138 PI_SW
part("L1001", 145, 34, 90)          # 142 PI_SW, 148 PI_5V_BUCK
COUT = {"C1002": 158, "C1003": 170, "C1004": 182}
for r, x in COUT.items():
    part(r, x, 37, 0)
XM, XF = 204, 190                   # FB divider main column, feed-forward column
part("R1004", XM, 37); part("R1002", XM, 47); part("R1020", XM, 57); part("R1003", XM, 67)
part("R1005", XF, 47); part("C1001", XF, 57)
part("TP1001", 230, 37, 0)          # pins (226, 37) + / (226, 39) GND
part("JP1002", 235, 34, 90)         # 232 PI_5V_BUCK, 238 PI_5V_ANODE
# control pins (bottom edge)
part("C1012", 116, 67, 0)           # SS cap
part("TP1004", 124, 80, 0)
part("R1008", 142, 77, 180)         # pin 1 bottom (80) PG, pin 2 top (74) PI_5V_BUCK
# EN: hardware under-voltage divider (TI Fig. 6-2, p.14) + force-on branch
YE = 76
part("R1023", 82, 65, 0)            # 62 VBAT_SYS, 68 EN
part("JP1001", 56, 54, 270)         # pin 1 top (56, 50) VBAT_SYS, pin 2 bottom (56, 58) PI_FORCE
part("R1022", 56, 69, 0)            # 66 PI_FORCE, 72 EN
part("C1018", 66, 79, 0)
part("R1007", 92, 79, 0)
part("TP1005", 98, YE, 0)

# ---------------- band B: ideal diode like TI LM74700-Q1 Fig. 10-1 (p.16), harness J1001 ----------------
LY = 100
part("Q1001", 218, 102, 90, "y")    # S (214, 100), D (222, 100), G (218, 106)
part("U1002", 218, 122, 0)          # ANODE (212,114) GATE (218,114) CATHODE (224,114) VCAP (208,124) EN (208,126) GND (218,130)
part("C1013", 188, 124, 270)        # pin 1 right (191) VCAP, pin 2 left (185) ANODE
part("C1017", 179, 103, 0)
part("C1006", 236, 103, 0)
part("TP1002", 248, LY, 0)
part("C1005", 258, 103, 0)
JX, JY = 286, 90
part("J1001", JX, JY, 0)            # left pins x 282 (1..10 at y 82..100), right x 292 (11..20)
part("TP1003", 301, 78, 0)

# ---------------- wires ----------------
w = []
# VBAT_SYS bus: symbol (24, 36) -> every input capacitor -> VIN
xs = [19] + sorted(CIN.values()) + [X]
for a, b in zip(xs, xs[1:]):
    w.append(W((a, YB), (b, YB)))
for r, x in CIN.items():
    pass   # capacitor pin 1 sits on the bus point (x, 36): a wire end is there already
w.append(W("U1001.8", (X, YB)))
# PGND / input-capacitor return line y 42: PGND pin up, then left past every capacitor and the R1001 tie to the GND symbol
w.append(W("U1001.9", (X - 2, YG)))
gx = [X - 2, 90, 77, 64, 51, 38, 25, 22]
for a, b in zip(gx, gx[1:]):
    w.append(W((a, YG), (b, YG)))
w.append(W("U1001.10", "R1001.1"))
# BOOT network above the switch node, SW line y 34 to the inductor
w.append(W("U1001.7", (X + 2, 30), "R1006.1"))
w.append(W("R1006.2", "C1011.1"))
w.append(W("U1001.6", (X + 4, 34), (138, 34)))
w.append(W("C1011.2", (138, 34)))
w.append(W((138, 34), "L1001.1"))
# PI_5V_BUCK output line y 34
ox = [148, 158, 170, 182, XM, 226, 232]
for a, b in zip(ox, ox[1:]):
    w.append(W((a, 34), (b, 34)))
w.append(W((226, 34), "TP1001.1"))
# FB divider (TI Eq. 6 p.18) and feed-forward branch (TI R8 / C10)
w.append(W("R1004.2", (XM, 42))); w.append(W((XM, 42), "R1002.1")); w.append(W((XM, 42), (XF, 42), "R1005.1"))
w.append(W("R1002.2", (XM, 53))); w.append(W((XM, 53), "R1020.1")); w.append(W((XM, 53), (XM - 10, 53)))   # label PI_FB_MID at the stub end (a dangling end warns in ERC)
w.append(W("R1005.2", (XF, 51))); w.append(W((XF, 51), "C1001.1")); w.append(W((XF, 51), (XF + 1, 51)))
w.append(W("R1020.2", (XM, 62))); w.append(W((XM, 62), "R1003.1")); w.append(W("C1001.2", (XF, 62), (XM, 62)))
# JP1002 out: PI_5V_ANODE stub
w.append(W("JP1002.2", (242, 34)))
# bottom-edge pins
w.append(W("U1001.2", (X - 2, 64)))                       # FB stub, label PI_FB
w.append(W("U1001.3", (X, 66)))                           # AGND to its GND symbol
w.append(W("U1001.5", (X + 4, 64), "C1012.1"))            # SS
w.append(W("U1001.4", (X + 2, 80), (124, 80)))            # PG
w.append(W((124, 80), "R1008.1"))
w.append(W("R1008.2", (142, 72)))
# EN line y 76
w.append(W("U1001.1", (X - 4, YE), (98, YE)))
ex = [98, 92, 82, 66, 56]
for a, b in zip(ex, ex[1:]):
    w.append(W((a, YE), (b, YE)))
w.append(W((82, 60), "R1023.1")); w.append(W("R1023.2", (82, YE)))
w.append(W((56, 48), "JP1001.1")); w.append(W("JP1001.2", (56, 62))); w.append(W((56, 62), "R1022.1"))
w.append(W((56, 62), (58, 62)))
w.append(W("R1022.2", (56, YE)))
# ideal diode: PI_5V_ANODE line y 100 -> S pins; GATE; CATHODE riser; VCAP / EN
ax = [172, 175, 179, 185, 212, 214]
for a, b in zip(ax, ax[1:]):
    w.append(W((a, LY), (b, LY)))
w.append(W("U1002.6", (212, LY)))
w.append(W("Q1001.4", (218, 110))); w.append(W((218, 110), "U1002.5")); w.append(W((218, 110), (219, 110)))
w.append(W((185, LY), (185, 124))); w.append(W((185, 124), "C1013.2")); w.append(W((185, 124), (185, 126)))
w.append(W("U1002.3", (185, 126)))
w.append(W("C1013.1", "U1002.1"))
# +5V_PI: D pins joined at x 226, CATHODE riser x 228, line to J1001.10, and round the connector to J1001.20
w.append(W("U1002.4", (230, 114), (230, LY)))   # CATHODE jogs right so the PI_OR_GATE label clears it
px = [222, 230, 232, 236, 248, 258, 266, 279, 282]
for a, b in zip(px, px[1:]):
    w.append(W((a, LY), (b, LY)))
w.append(W((279, LY), (279, 104), (298, 104), (298, LY), "J1001.20"))
# J1001 left: labels on 2 u stubs, GND pairs joined and taken left to a GND symbol
for n in (1, 2, 3, 6, 7):
    w.append(W(f"J1001.{n}", (280, JY - 10 + 2 * n)))
for a, b, mid in ((4, 5, 89), (8, 9, 97)):
    ya, yb = JY - 10 + 2 * a, JY - 10 + 2 * b
    w.append(W(f"J1001.{a}", (280, ya))); w.append(W(f"J1001.{b}", (280, yb)))
    w.append(W((280, ya), (280, mid))); w.append(W((280, mid), (280, yb))); w.append(W((280, mid), (278, mid)))
# J1001 right
for n in (12, 13, 14, 15, 16, 17):
    w.append(W(f"J1001.{n}", (294, JY - 30 + 2 * n)))
w.append(W("J1001.18", (294, 96))); w.append(W("J1001.19", (294, 98)))
w.append(W((294, 96), (294, 97))); w.append(W((294, 97), (294, 98))); w.append(W((294, 97), (296, 97)))
# PI_3V3: J1001.11 -> TP1003 -> rail symbol -> PWR_FLAG
w.append(W("J1001.11", (296, 82), (296, 78))); w.append(W((296, 78), (296, 75))); w.append(W((296, 75), (296, 70)))
w.append(W((296, 78), "TP1003.1")); w.append(W((296, 75), (292, 75)))

symbols = []
k = [0]


def sym(lib, val, x, y, rot=None, why=""):
    k[0] += 1
    s = {"ref": f"#PWR16{k[0]:02d}", "lib_id": lib, "value": val, "at": P(x, y)}
    if rot is not None:
        s["rot"] = rot
    symbols.append(s)


sym("power:VCC", "VBAT_SYS", 19, YB)
sym("power:VCC", "VBAT_SYS", 82, 60)
sym("power:VCC", "VBAT_SYS", 56, 48)
sym("power:GND", "GND", 22, YG)
sym("power:GND", "GND", X, 66)
# Copper refuses a power symbol ON a pin (PIN_OVERLAP): each ground pin gets a 1 u stub down to its GND symbol
for pin, (x, y) in {"C1012.2": (116, 70), "C1018.2": (66, 82), "R1007.2": (92, 82), "C1002.2": (158, 40),
                    "C1003.2": (170, 40), "C1004.2": (182, 40), "R1003.2": (XM, 70), "TP1001.2": (226, 39),
                    "C1017.2": (179, 106), "U1002.2": (218, 130), "R1001.2": (86, 44), "C1006.2": (236, 106), "C1005.2": (258, 106)}.items():
    w.append(W(pin, (x, y + 1)))
    sym("power:GND", "GND", x, y + 1)
sym("power:GND", "GND", 278, 89, 270)
sym("power:GND", "GND", 278, 97, 270)
sym("power:GND", "GND", 296, 97, 90)
sym("power:VCC", "+5V_PI", 266, LY)
sym("power:VCC", "PI_3V3", 296, 70)

labels = [
    {"net": "PI_SW", "at": P(112, 34)},
    {"net": "PI_BOOT", "at": P(109, 30)},
    {"net": "PI_BOOT_C", "at": P(123, 30)},
    {"net": "PI_MODE", "at": P(94, 44)},
    {"net": "PI_5V_BUCK", "at": P(193, 34)},
    {"net": "PI_5V_BUCK", "at": P(142, 72), "rot": 90},
    {"net": "PI_FB_TOP", "at": P(191, 42)},
    {"net": "PI_FB_MID", "at": P(194, 53)},
    {"net": "PI_FF", "at": P(191, 51)},
    {"net": "PI_FB", "at": P(192, 62)},
    {"net": "PI_FB", "at": P(X - 2, 64), "rot": 270},
    {"net": "PI_SS", "at": P(111, 64)},
    {"net": "PI_5V_PG", "at": P(109, 80)},
    {"net": "PI_5V_EN", "at": P(57, YE)},
    {"net": "PI_FORCE", "at": P(58, 62)},
    {"net": "PI_OR_GATE", "at": P(219, 110)},
    {"net": "PI_OR_VCAP", "at": P(192, 124)},
    {"net": "PI_5V_ANODE", "at": P(242, 34)},
    {"net": "PI_5V_ANODE", "at": P(172, LY), "rot": 180},
]
GL = {1: "P1_CHG_EN", 2: "I2C_A_SDA", 3: "I2C_A_SCL", 6: "P2_CHG_EN", 7: "SL_SW_EN",
      12: "CHG_VABS", 13: "AM_EN", 14: "PWRBTN_A", 15: "PWRBTN_B", 16: "BTN_LED", 17: "ICHG_A_EN"}
for n, net in GL.items():
    if n <= 10:
        labels.append({"net": net, "at": P(280, JY - 10 + 2 * n), "kind": "global", "rot": 180})
    else:
        labels.append({"net": net, "at": P(294, JY - 30 + 2 * n), "kind": "global"})

nets = ["GND", "VBAT_SYS", "+5V_PI", "PI_3V3", "PI_SW", "PI_BOOT", "PI_BOOT_C", "PI_MODE", "PI_5V_BUCK", "PI_FB_TOP",
        "PI_FB_MID", "PI_FF", "PI_FB", "PI_SS", "PI_5V_PG", "PI_5V_EN", "PI_FORCE", "PI_OR_GATE", "PI_OR_VCAP",
        "PI_5V_ANODE"] + list(GL.values())

spec = {
    "C1007": "10 uF 50 V", "C1008": "10 uF 50 V", "C1009": "10 uF 50 V", "C1015": "10 uF 50 V", "C1016": "10 uF 50 V",
    "C1010": "0.1 uF 50 V X7R", "C1002": "22 uF 25 V", "C1003": "22 uF 25 V", "C1004": "22 uF 25 V",
    "L1001": "3.3 uH 12.8 A", "Q1001": "N-FET 40 V 1.9 mohm", "JP1002": "1 mohm 5 W link, FITTED",
    "JP1001": "force-on, OPEN", "J1001": "Micro-Fit 3.0 2 x 10 RA, 3.5 A / circuit at 22 AWG",
    "TP1001": "5 A dummy load: + / GND", "TP1002": "+5V_PI", "TP1003": "PI_3V3", "TP1004": "PI_5V_PG",
    "TP1005": "PI_5V_EN",
}
# round 3 (critic r2 L3, M2): a second spec line where the part needs one more fact on the drawing
spec2 = {"C1010": "0603 soft-term", "R1001": "500 kHz, ILIM-1, Eco (note 2)"}
RS = ["Reference", "Value", "MPN", "LCSC"]
SP = ["Reference", "Spec"]


def F(x, y, show, justify=None):
    d = {"at": P(x, y), "show": show}
    if justify:
        d["justify"] = justify
    return d


fields = {
    "U1001": F(113.5, 49, ["Reference", "Value", "LCSC"]),
    "R1001": F(84, 45, RS + ["Spec2"], "right"),   # round 2: left of its own GND symbol (L5); round 3: + MODE setting (M2)
    "R1006": F(121.5, 20, RS, "right"),
    "C1011": F(132, 20, RS),
    "L1001": F(141.5, 37, ["Reference", "Spec", "MPN", "LCSC"]),
    "R1004": F(205.5, 35.5, RS), "R1002": F(205.5, 45.5, RS), "R1020": F(205.5, 55.5, RS), "R1003": F(205.5, 65.5, RS),
    "R1005": F(188.5, 45.5, RS, "right"), "C1001": F(188.5, 55.5, RS, "right"),
    "TP1001": F(231.5, 37.5, SP),
    "JP1002": F(232, 24.5, ["Reference", "Spec", "MPN", "LCSC"]),
    "C1012": F(118, 65.5, RS),
    "TP1004": F(125.5, 76.5, SP),
    "R1008": F(143.5, 75.5, RS),
    "R1023": F(83.5, 63, RS),
    "JP1001": F(54.5, 52, ["Reference", "Spec", "MPN", "LCSC"], "right"),
    "R1022": F(54.5, 67, RS, "right"),
    "C1018": F(68, 77.5, RS),
    "R1007": F(93.5, 77.5, RS),
    "TP1005": F(96.5, 71, SP, "right"),
    "Q1001": F(212, 91, ["Reference", "Spec", "MPN", "LCSC"]),
    "U1002": F(221.5, 132.5, ["Reference", "Value", "LCSC"]),
    "C1013": F(186, 129, RS),
    "C1017": F(177, 101.5, RS, "right"),
    "C1006": F(238, 101.5, RS),
    "C1005": F(260, 101.5, RS),
    "TP1002": F(249.5, 95.5, SP),
    "J1001": F(281.5, 75.5, ["Reference", "Spec", "MPN"], "right"),
    "TP1003": F(302.5, 75.5, SP),
}
for r, x in CIN.items():
    fields[r] = F(x + 2, 38.5, SP)
fields["C1010"] = F(91, 30, SP + ["Spec2"])   # round 3 (L3): above the bus, three lines (dielectric, package, soft termination)
for r, x in COUT.items():
    fields[r] = F(x + 2, 36.5, SP)

# notes come from notes16.py (kept apart: long text)
import importlib.util  # noqa: E402
sp = importlib.util.spec_from_file_location("n16", R + "/out/sch/16_pi_supply/notes16.py")
n16 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(n16)

tab = {
    "parts": parts,
    "pwr_flags": {
        "+5V_PI": "Q1001 D / U1002 CATHODE: the Pi rail leaves the ideal diode (sheet_assignment pwr_flag_needed)",
        "PI_3V3": "J1001.11: the Pi's own 3.3 V enters on the harness (sheet_assignment pwr_flag_needed)",
    },
    "patch": {
        "flag": {"+5V_PI": {"ref": "#FLG1601", "at": P(232, LY)}, "PI_3V3": {"ref": "#FLG1602", "at": P(292, 75)},
                 # local flag (as sheet 10 CHG_OVP_MID): PI_5V_ANODE feeds U1002 ANODE (power_in) and is driven only through
                 # the passives L1001 / JP1002 from U1001 SW; not in pwr_flag_needed (RISKS sheet 16 item)
                 "PI_5V_ANODE": {"ref": "#FLG1603", "at": P(175, LY), "local": True}},
        "spec": spec,
        "spec2": spec2,
        # glyph swap (round 2, critic r1 M5): the copper-lcsc BSC014N04LS symbol is a box; the KiCad SO-8 N-MOSFET glyph
        # (same pins 1-3 S, 4 G, 5-8 D, checked by patch_ops against the LIBRARY_V8 pinmap) shows the body diode as TI Fig. 10-1
        "symbol": {"Q1001": {"lib_id": "Transistor_FET:IRF8721PBF-1"}},
        "symbol_fields": {"Description": "BSC014N04LS: Infineon N-channel OptiMOS, 40 V, 1.9 mohm max at VGS 4.5 V, PG-TDSON-8 (KiCad IRF8721PBF-1 glyph only: pins 1-3 S, 4 G, 5-8 D + drain pad; bsc014n04ls.md)"},
        "draw": {"nets": nets, "symbols": symbols, "wires": w, "labels": labels},
    },
    "fields": fields,
    "notes": n16.NOTES,
}
hdr = ("# Placement table, sheet 16_pi_supply (B10: Pi 5 V buck U1001 TPS56837 with the hardware EN under-voltage cut, ideal\n"
       "# diode U1002 LM74700-Q1 + Q1001, isolation link JP1002, Pi harness header J1001). Round 1, 9 Dec 2026.\n"
       "# GENERATED by out/sch/16_pi_supply/make_table.py (grid units -> mm): edit that script, not this file.\n"
       "# Source of every connection: state/intent/B10_pi.yaml. Pins: tps56837.md 2 (Table 4-1 p.3), lm74700-q1.md 2b (DBV,\n"
       "# Table 5-1 p.3), bsc014n04ls.md (1-3 S, 4 G, 5-8 D), connectors.md slot 6 / intent J1001 note (20 circuits).\n")
open(R + "/state/schematic/16_pi_supply.yaml", "w").write(hdr + yaml.safe_dump(tab, sort_keys=False, width=200, allow_unicode=True))
print("table written:", len(parts), "parts,", len(w), "wire runs,", len(symbols), "symbols,", len(labels), "labels,", len(n16.NOTES), "note blocks")
