#!/usr/bin/env python3
"""Pack isolation, class A1, third pass: one recommended change per finding of the review of 2 Dec 2026.

Writes state/calcs/pack_isolation_a3.md. Standard library only.
Answers state/CRITIC/2026-12-02_v4_netlist_and_rules.md, findings H1 to H6 and M1.
A calculation and a proposal: nothing in state/intent, SPEC.md, requirements.json, the rule files or any
other calc is changed. The block files, state/footprints.md, pack_isolation_a2.md, the datasheet text files
and the saved forum pages are READ, and the script stops if what it relies on there has changed.

Every number in the markdown is computed here. check() stops the script (non-zero exit, no file written)
when a rule a conclusion rests on is broken. Limits that are exceeded and reported as such are computed
verdicts (printed OVER / NOT MET / THIN), never assertions.
"""
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "pack_isolation_a3.md")
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    assert ok, "CHECK FAILED: %s %s" % (name, detail)


def group(name, items):
    bad = [w for ok, w in items if not ok]
    check("%s (%d tested)" % (name, len(items)), not bad, "failed: %s" % ", ".join(bad[:5]) if bad else "")


def row(*cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def table(head, rows):
    return [row(*head), "|" + "---|" * len(head)] + [row(*r) for r in rows]


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def interp(tab, x):
    ks = sorted(tab)
    if x <= ks[0]:
        return tab[ks[0]]
    if x >= ks[-1]:
        return tab[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= x <= b:
            return tab[a] + (tab[b] - tab[a]) * (x - a) / (b - a)


# ------------------------------------------------------------------ files read
B01 = rd("state/intent/B01_charger.yaml")
B03 = rd("state/intent/B03_hub.yaml")
B04 = rd("state/intent/B04_ports.yaml")
B08 = rd("state/intent/B08_mcu.yaml")
BLOCK = {"B01": B01, "B03": B03, "B04": B04, "B08": B08}
FPS = rd("state/footprints.md")
A2MD = rd("state/calcs/pack_isolation_a2.md")
DEC = rd("state/DECISIONS.md")
INTENT_ALL = "".join(rd("state/intent/" + f) for f in sorted(os.listdir(os.path.join(ROOT, "state/intent"))) if f.endswith(".yaml"))
WEB = {n: rd("refs/web/ti_e2e/%s.txt" % n) for n in ("1357460", "1494285", "1451199", "1446134", "1400818")}
EVM_TXT = rd("refs/datasheets/txt/bq25756evm_ug.txt")
BQ_TXT = rd("refs/datasheets/txt/bq25756.txt")


def refs_of(txt):
    return set(re.findall(r"^  ([A-Z]+\d+):", txt, re.M))


def net_pins(txt, net):
    m = re.search(r"^  %s:\s*\{.*?pins:\s*\[(.*?)\]" % re.escape(net), txt, re.M | re.S)
    return [p.strip() for p in m.group(1).split(",") if p.strip()] if m else None


def crt(key):
    """Courtyard W x L of the table row of state/footprints.md whose first cell starts with key: mm2 and the text."""
    for ln in FPS.splitlines():
        if ln.startswith("| " + key):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            m = re.match(r"([\d.]+) x ([\d.]+)", cells[-1])
            if m:
                return float(m.group(1)) * float(m.group(2)), "%s x %s" % (m.group(1), m.group(2))
    raise AssertionError("footprint row not found in state/footprints.md: " + key)


def value_of(txt, ref):
    m = re.search(r"^  %s:\s*\{.*?value:\s*\"([^\"]*)\"" % ref, txt, re.M)
    return m.group(1) if m else None


# ------------------------------------------------------------------ figures carried over (source named at each)
V_FULL = 14.6            # V, D-018
V_CUT = 8.0              # V, LF-H cut-off "set at >= 8 V", D-018
V_CLAMP = 26.0           # V, SMDJ16A clamp (tvs_bat_smdj16a.md), as pack_isolation_a2.py
V_PORT_CLAMP = 24.4      # V, SMDJ15CA at 123 A (tvs_port_smdj15ca.md)
V_ABS, V_HOLD = 14.205, 13.476      # V, charger_bq25756.md section 1 (as pack_isolation_a2.py)
V_CHG_MAX = 14.316       # V, absorb at the top of tolerance (pack_isolation_a2.py)
C_CHG = (138e-6, 171e-6, 231e-6)    # F, charger rail after derating: min / typ / top (pack_isolation_a2.py, a1 3.2)
T_AIR = 70.0             # C, PHASE1_FINDINGS F-30 (as a2)
RTH_BOARD = 60.0         # K/W, ASSUMED (as a2)
ENVELOPE = 22010.0       # mm2, envelope v5 (as a2)
PLACE = (1.75, 2.0)      # a2 1.6: hub module bounding box over courtyard sum; 2.0 ASSUMED
BODY_IDLE = (0.43, 0.62)  # V, NTMFS5C670NL body diode at 1.3 to 50 mA (pack_isolation_a1.md 1.7 [curve])
AON_OFF = 7.01           # V, always-on supply turn-off at its input node, typical (always_on.md section 7)
# LM74700-Q1 (SNOSD17G): lm74700-q1.md section 5
LM = dict(vreg=(13.0, 20.0, 29.0), vfull=(34.0, 50.0, 57.0), iq=(80.0, 130.0), ishdn=(0.9, 1.5), ien=(3.0, 5.0), icath=(1.7, 2.2),
          en_ih=(1.06, 2.0, 2.6), por_rise_max=3.9)
# NTMFS5C670NL (ntmfs5c670nl.md p.1, p.2; Figures 5 and 10 as read in pack_isolation_a2.py)
FET = dict(r10=(5.1, 6.1), tjmax=175.0, idss25=10.0, idss125=250.0, vsd35=(0.9, 1.2),
           factor={-50: 0.70, 0: 0.87, 25: 1.00, 50: 1.13, 75: 1.28, 100: 1.45, 125: 1.63, 150: 1.83, 175: 2.05})
K_VF = (1.0e-3, 1.8e-3)  # V/K, as pack_isolation_a2.py
# LM74502 (SNOSDE5A): lm74502.md sections 3, 5
L502 = dict(ishdn=(0.9, 1.5), ovr=(1.165, 1.25, 1.333), ov_leak_nA=110.0, ov_toff_us=(0.6, 1.0), vs_por_rise_max=3.9, en_fall=(1.027, 1.14, 1.235))
# BQ25756 (SLUSEN5A): bq25756.md
BQ = dict(kichg=(48.0, 50.0, 52.0), ichg_acc=(0.05, 0.03), wd_s=40.0, vbat_short_rise=(2.8, 3.0, 3.2), vrechg=0.976, iterm_frac=0.10,
          t1=0.7325, t5=0.34375, regn=(4.8, 5.0, 5.2), deglitch_ms=(200.0, 220.0, 40.0))
# INA228 (ina228.md section 5, p.5, p.6)
INA = dict(vbus_gain=0.0005, vbus_off=0.0025, vbus_drift_ppm=20.0, iq=(640.0, 750.0), ishdn=(2.8, 5.0), zin=(0.8e6, 1.0e6, 1.2e6))
# port current sense (port_switch.md section 2)
PORT_I = dict(zero=0.040, gain=0.256 / 7.0, enob9=0.064, pad=0.010)
# TLV8802 (tlv8802.md p.5), ADS1115 (ads1115.md p.5), RP2350 ADC (rp2350b.md 3.1; port_switch.md section 8)
BUF = dict(vos=0.0045, iq=(0.32, 0.65), cm_max_below_rail=0.9)
ADC = dict(ref_tol=0.03, enob_half_lsb_frac=1.0 / 2 ** 9 / 2)   # reference +/-3 % ASSUMED in port_switch.md section 8
NX = dict(vth_min=(0.5, 0.33), idss=1.0, vds=60.0)   # nx138bk.md section 5 (p.7), Fig. 12 (p.9) [curve]
E9_LEAK = 120e-6         # A, RP2350 erratum E9 (rp2350a.md 6a, as gpio_map.md)
TO_BAT = (0.333, 0.417)  # 3.3 V rail current referred to the battery: typ / pessimistic (idle_budget.md, "Biggest contributors")
I_STD, I_MAX = 2.25, 3.45   # A, LF-H charge: standard / maximum. DECISIONS.md D-018 (vendor page record). No pack datasheet on file: UNVERIFIED

check("LF-H charge figures 2.25 A standard / 3.45 A maximum are in DECISIONS.md (D-018 record of the vendor page)",
      "charge 2.25 A standard / 3.45 A maximum" in DEC)
check("no LF-H pack datasheet note exists in state/datasheets (so the pack figures stay UNVERIFIED)",
      not any(("lf-h" in f.lower() or "lfh" in f.lower() or "r567" in f.lower()) for f in os.listdir(os.path.join(ROOT, "state/datasheets"))))

L = []
A = L.append


def vf25(i):
    """NTMFS5C670NL body diode, 25 C, typical: Figure 10 (p.4) [curve] as read in pack_isolation_a1.py / a2.py."""
    return 0.70 + 0.09 * math.log10(i)


VF_MAX_ADD = FET["vsd35"][1] - FET["vsd35"][0]   # 0.3 V: the only maximum on file is 1.2 V against 0.9 V typical, at 35 A (p.2)


def tj_bd(i, k, add=0.0, rth=RTH_BOARD, tair=T_AIR):
    """Body diode carrying i: T = tair + rth * i * (vf25 + add - k (T - 25)), solved."""
    t = (tair + rth * i * (vf25(i) + add + 25.0 * k)) / (1.0 + rth * i * k)
    return t, i * (vf25(i) + add - k * (t - 25.0))


def i_at(tlim, k, add=0.0):
    lo, hi = 0.05, 12.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if tj_bd(mid, k, add)[0] > tlim:
            hi = mid
        else:
            lo = mid
    return lo


def dc_drop_max(i):
    """Healthy charge diode: the larger of the regulation maximum and i x RDS(on) max at its own temperature (as a2 tj_on)."""
    tj = T_AIR
    for _ in range(60):
        r = FET["r10"][1] * interp(FET["factor"], tj)
        drop = max(LM["vreg"][2], i * r)
        tj = T_AIR + i * drop / 1000.0 * RTH_BOARD
    return drop / 1000.0


# =================================================================== the change list as data
PARTS = dict(
    pfet=("BSS84LT1G", "C82079"), nfet=("NX138BKVL", "C551589"), buf=("TLV8802DGKR", "C469854"), cmp=("TLV7022DDFR", "C2862588"),
    ina=("INA228AIDGSR", "C2887910"), gh2=("BM02B-GHS-TBT", "C161690"), sch=("BAT54HT1G", "C21107"), link=("CSS2H-2512R-1L00F", "C4175647"),
)
group("every part number and LCSC number used is already in state/intent: " + ", ".join("%s %s" % v for v in PARTS.values()),
      [(pn in INTENT_ALL and lc in INTENT_ALL, pn) for pn, lc in PARTS.values()])

CRT = {}
CRT_TXT = {}
for k, key in (("pfet", "BSS84LT1G"), ("nfet", "NX138BKVL"), ("buf", "TLV8802DGKR"), ("cmp", "TLV7022DDFR"), ("ina", "INA228AIDGSR"), ("gh2", "BM02B-GHS-TBT"),
               ("r1206", "Chip resistors 1206"), ("r0805", "Chip resistors 0805"), ("r0603", "Chip resistors 0603"), ("r0402", "Chip resistors 0402"),
               ("c0603", "Chip capacitors 0603"), ("c0402", "Chip capacitors 0402"), ("tp", "Test points, 1 pad"), ("sod123", "BZT52C12")):
    CRT[k], CRT_TXT[k] = crt(key)
SER_A = crt("NTMFS5C670NLT1G")[0] + crt("LM74700QDBVRQ1")[0] + CRT["c0603"]     # one more series diode position: FET, controller, pump capacitor
CRT["sod323"], CRT_TXT["sod323"] = CRT["sod123"], CRT_TXT["sod123"] + " (BAT54HT1G has no row in footprints.md: the SOD-123 row is used, ASSUMED)"

COMP = []      # (finding, block, ref, kind, yaml text, {pin: net}, fitted)
NETADD = []    # (finding, block, net, [pins], new?, attrs text)
RENET = []     # (finding, block, pin, old net, new net)
VALCHG = []    # (finding, block, ref, old value starts with, new value, dnp change)


def comp(f, block, ref, kind, text, pins, fitted=True):
    COMP.append((f, block, ref, kind, text, pins, fitted))


def addnet(f, block, net, pins, new=None):
    NETADD.append((f, block, net, pins, new))


# ---- H1: dock recovery bypass (B04), a copy of Q303 / R303 / R306 / R307 of the A stage
R_BYP = 4.7e3
R_GS, R_GG = 3.3e6, 2.2e6
for p, off in ((1, 0), (2, 30)):
    q, r1, r2, r3 = "Q%d" % (406 + off), "R%d" % (424 + off), "R%d" % (425 + off), "R%d" % (426 + off)
    pk, port = "P%d_PK" % p, "P%d_PORT" % p
    comp("H1", "B04", q, "pfet", '{role: "recovery bypass switch of port %d, P-channel: source %s, drain to %s, gate on the divider %s / %s. Off while the pack node is dead. Copy of Q303 (B03)", part: BSS84LT1G, lcsc: C82079, value: "-50 V, 10 ohm max at -5 V, SOT-23", pins: [G, S, D], ds: state/datasheets/bss84l.md, note: "pin 1 gate, 2 source, 3 drain (bss84l.md section 2, p.1, p.5), as Q303"}'
         % (p, pk, r1, r2, r3), {"G": "P%d_BYP_G" % p, "S": pk, "D": "P%d_BYP_D" % p})
    comp("H1", "B04", r1, "r1206", '{role: "recovery bypass resistor, %s drain to %s: lifts a wing whose protection has cut off and so powers U%d (VS is on the port). Copy of R303", value: "4.7k 1%% 1206, 0.25 W", pins: [1, 2]}'
         % (q, port, 401 + off), {"1": "P%d_BYP_D" % p, "2": port})
    comp("H1", "B04", r2, "r0603", '{role: "%s gate divider, gate to source (%s). Copy of R306", value: "3.3M 1%% 0603", pins: [1, 2]}' % (q, pk), {"1": pk, "2": "P%d_BYP_G" % p})
    comp("H1", "B04", r3, "r0603", '{role: "%s gate divider, gate to GND. Copy of R307", value: "2.2M 1%% 0603", pins: [1, 2]}' % q, {"1": "P%d_BYP_G" % p, "2": "GND"})
    addnet("H1", "B04", pk, [q + ".S", r2 + ".1"])
    addnet("H1", "B04", "P%d_BYP_G" % p, [q + ".G", r2 + ".2", r3 + ".1"], '{class: signal, v: 10.4, note: "0.4 x pack node: as HUB1_BYP_G"}')
    addnet("H1", "B04", "P%d_BYP_D" % p, [q + ".D", r1 + ".1"], '{class: signal, v: 26.0, note: "as HUB1_BYP_D; 6.2 mA at most (reversed wing, charger rail up)"}')
    addnet("H1", "B04", port, [r1 + ".2"])
    addnet("H1", "B04", "GND", [r3 + ".2"])

# ---- H2: probe pad on the charger rail (B01)
comp("H2", "B01", "TP113", "tp", '{role: "test pad CHG_BUS: scope and meter point of the charger rail (REL-012; review L5). Not a load terminal", pins: [1]}', {"1": "CHG_BUS"})
addnet("H2", "B01", "CHG_BUS", ["TP113.1"])

# ---- H3: per A pack: node voltage sense on an ADC pin, and a stage-off / test-load line (B03, MCU pins in B08)
R_DT, R_DB = 1.00e6, 309e3          # divider: two tops in series, one bottom, 0.1 %
R_TEST = 2.2e3                      # test load, 1206
R_OVS, R_OVP, R_PD = 100e3, 100e3, 2.2e3
H3 = [dict(tag="A1", pk="PK_A1", u="U301", base=351, bin=("3", "1", "2"), half="A", adc=("SPARE_GPIO46", "PK_A1_VSENSE", "U801.57", "TP811", "GPIO46 / ADC6"),
           off=("SPARE_GPIO27", "A1_OFF", "U801.28", "TP807", "GPIO27")),
      dict(tag="A2", pk="PK_A2", u="U321", base=361, bin=("5", "7", "6"), half="B", adc=("SPARE_GPIO47", "PK_A2_VSENSE", "U801.58", "TP812", "GPIO47 / ADC7"),
           off=("SPARE_GPIO28", "A2_OFF", "U801.36", "TP808", "GPIO28"))]
comp("H3", "B03", "U351", "buf", '{role: "dual follower between the two A pack-node dividers and the ADC pads (half A = A1, half B = A2), as U464 in B04", part: TLV8802DGKR, lcsc: C469854, pins: 8, ds: state/datasheets/tlv8802.md, note: "pins as U464: 1 OUT A, 2 -IN A, 3 +IN A, 4 V-, 5 +IN B, 6 -IN B, 7 OUT B, 8 V+ (tlv8802.md section 2, p.3)"}',
     {"1": "A1_VBUF", "2": "A1_VBUF", "3": "A1_VDIV", "4": "GND", "5": "A2_VDIV", "6": "A2_VBUF", "7": "A2_VBUF", "8": "+3V3_AON"})
comp("H3", "B03", "C352", "c0402", '{role: "U351 V+ bypass (pin 8)", value: "0.1 uF 16 V X7R 0402", pins: [1, 2]}', {"1": "+3V3_AON", "2": "GND"})
addnet("H3", "B03", "+3V3_AON", ["U351.8", "C352.1"])
addnet("H3", "B03", "GND", ["U351.4", "C352.2"])
for h in H3:
    b, t, pk, u = h["base"], h["tag"], h["pk"], h["u"]
    rt1, rt2, rb, cs, rs, q, rl, rpd, rov, rop = ("R%d" % b, "R%d" % (b + 1), "R%d" % (b + 2), "C%d" % b, "R%d" % (b + 3), "Q%d" % b, "R%d" % (b + 4), "R%d" % (b + 5), "R%d" % (b + 6), "R%d" % (b + 7))
    pin_in, pin_out, pin_fb = h["bin"]
    comp("H3", "B03", rt1, "r0805", '{role: "%s voltage divider top, part 1 of 2", value: "1.00M 0.1%% 0805", pins: [1, 2]}' % pk, {"1": pk, "2": t + "_VDIV_MID"})
    comp("H3", "B03", rt2, "r0805", '{role: "%s voltage divider top, part 2 of 2", value: "1.00M 0.1%% 0805", pins: [1, 2]}' % pk, {"1": t + "_VDIV_MID", "2": t + "_VDIV"})
    comp("H3", "B03", rb, "r0603", '{role: "%s voltage divider bottom", value: "309k 0.1%% 0603", pins: [1, 2]}' % pk, {"1": t + "_VDIV", "2": "GND"})
    comp("H3", "B03", cs, "c0402", '{role: "divider tap capacitor at U351 +IN %s", value: "100 nF 16 V X7R 0402", pins: [1, 2]}' % h["half"], {"1": t + "_VDIV", "2": "GND"})
    comp("H3", "B03", rs, "r0402", '{role: "buffer output series resistor to the ADC pad (%s)", value: "1k 1%% 0402", pins: [1, 2]}' % h["adc"][4], {"1": t + "_VBUF", "2": h["adc"][1]})
    comp("H3", "B03", q, "nfet", '{role: "test load switch of %s: drain to %s, source GND, gate on %s. On only while firmware holds the stage off for the isolation test", part: NX138BKVL, lcsc: C551589, value: "60 V logic-level N-FET, VGSth 1.5 V max, 5 ohm max at 2.5 V gate, SOT-23 (TO-236AB)", pins: [D, G, S], ds: state/datasheets/nx138bk.md, note: "pins 1 G, 2 S, 3 D (nx138bk.md section 2, p.2), as Q105"}'
         % (pk, rl, h["off"][1]), {"D": t + "_TST", "G": h["off"][1], "S": "GND"})
    comp("H3", "B03", rl, "r1206", '{role: "test load, %s to %s drain: pulls the pack node down against the 4.7 k bypass while the stage is held off", value: "2.2k 1%% 1206", pins: [1, 2]}' % (pk, q), {"1": pk, "2": t + "_TST"})
    comp("H3", "B03", rpd, "r0402", '{role: "%s pull-down: stage enabled and test load off with a blank MCU (MCU-008). 2.2 k, not the 4.7 k of the other enables: the gate on this net must stay under the NX138BK threshold with the E9 pad leak", value: "2.2k 1%% 0402", pins: [1, 2]}' % h["off"][1], {"1": h["off"][1], "2": "GND"})
    comp("H3", "B03", rov, "r0402", '{role: "series resistor, %s to %s OV (pin 7)", value: "100k 1%% 0402", pins: [1, 2]}' % (h["off"][1], u), {"1": h["off"][1], "2": t + "_OV"})
    comp("H3", "B03", rop, "r0402", '{role: "%s OV (pin 7) pull-down: stage enabled if the series path opens", value: "100k 1%% 0402", pins: [1, 2]}' % u, {"1": t + "_OV", "2": "GND"})
    addnet("H3", "B03", pk, [rt1 + ".1", rl + ".1"])
    addnet("H3", "B03", t + "_VDIV_MID", [rt1 + ".2", rt2 + ".1"], '{class: analog-sense, v: 26.0, note: "junction of the two 1.00 M parts"}')
    addnet("H3", "B03", t + "_VDIV", [rt2 + ".2", rb + ".1", cs + ".1", "U351." + pin_in], '{class: analog-sense, v: 3.47, note: "1.954 V at 14.6 V; clamped by the buffer input diode beyond the rail"}')
    addnet("H3", "B03", t + "_VBUF", ["U351." + pin_out, "U351." + pin_fb, rs + ".1"], '{class: analog-sense, v: 3.47, note: "follower output"}')
    addnet("H3", "B03", h["adc"][1], [rs + ".2"])
    addnet("H3", "B03", h["off"][1], [q + ".G", rpd + ".1", rov + ".1"])
    addnet("H3", "B03", t + "_OV", [rov + ".2", rop + ".1", u + ".7"], '{class: signal, v: 3.47, note: "LM74502 OV used as a logic off input (lm74502.md section 8, p.18, p.19), as P1_OV in B04"}')
    addnet("H3", "B03", t + "_TST", [q + ".D", rl + ".2"], '{class: signal, v: 26.0, note: "test load mid node"}')
    addnet("H3", "B03", "GND", [rb + ".2", cs + ".2", q + ".S", rpd + ".2", rop + ".2"])
    RENET.append(("H3", "B03", u + ".7", "GND", t + "_OV"))
    for old, new, pin, tp, _ in (h["adc"], h["off"]):
        RENET.append(("H3", "B08", pin, old, new))
        RENET.append(("H3", "B08", tp + ".1", old, new))

# ---- H4: charge-current default and the high-current state (B01): values and fitted state only
VALCHG.append(("H4", "B01", "R114", "16.5k", "22.6k 1% 0603", None))
for r in ("R115", "R116", "Q106"):
    VALCHG.append(("H4", "B01", r, None, None, "dnp: true"))

# ---- H5: second A pack NTC on a window comparator that pulls TS low (B01)


def e96():
    out = []
    for k in range(96):
        out.append(round(10 ** (k / 96.0), 2))
    fix = {4.60: 4.64, 9.19: 9.09}     # the two E96 values whose rounding differs from the formula
    return [fix.get(v, v) for v in out]


E96 = e96()
E96K = [v * m for m in (10.0, 100.0) for v in E96]     # kohm, 10 k to 976 k
best = None
for rtop in E96K:
    if not 10.0 <= rtop <= 60.0:
        continue
    for rmid in E96K:
        if not 10.0 <= rmid <= 90.0:
            continue
        for rbot in E96K:
            if not 10.0 <= rbot <= 80.0:
                continue
            tot = rtop + rmid + rbot
            if not 60.0 <= tot <= 200.0:
                continue
            ec = (rmid + rbot) / tot - BQ["t1"]
            eh = rbot / tot - BQ["t5"]
            cost = abs(ec) + abs(eh)
            if best is None or cost < best[0]:
                best = (cost, rtop, rmid, rbot, ec, eh)
_, RS_TOP, RS_MID, RS_BOT, ERR_C, ERR_H = best
comp("H5", "B01", "J102", "gh2", '{role: "battery A2 NTC header, 2 circuits (pin 1 NTC lead to R149, pin 2 GND), as J101", part: BM02B-GHS-TBT, lcsc: C161690, value: "JST GH 2 circuits, top entry, SMT, 1.25 mm pitch, 1 A / 50 V", pins: 2, ds: state/datasheets/connectors.md}',
     {"1": "CHG_TS2_LEAD", "2": "GND"})
comp("H5", "B01", "R144", "r0603", '{role: "RT1 of the A2 input, REGN to the A2 NTC node (the R119 value)", value: "9.09k 1% 0603", pins: [1, 2]}', {"1": "CHG_REGN", "2": "CHG_TS2"})
comp("H5", "B01", "R145", "r0603", '{role: "RT2 of the A2 input, A2 NTC node to PGND (the R120 value)", value: "226k 1% 0603", pins: [1, 2]}', {"1": "CHG_TS2", "2": "GND"})
comp("H5", "B01", "R146", "r0603", '{role: "threshold string top: REGN to the cold tap", value: "%.3gk 0.1%% 0603", pins: [1, 2]}' % RS_TOP, {"1": "CHG_REGN", "2": "CHG_TS_COLD"})
comp("H5", "B01", "R147", "r0603", '{role: "threshold string middle: cold tap to hot tap", value: "%.3gk 0.1%% 0603", pins: [1, 2]}' % RS_MID, {"1": "CHG_TS_COLD", "2": "CHG_TS_HOT"})
comp("H5", "B01", "R148", "r0603", '{role: "threshold string bottom: hot tap to PGND", value: "%.3gk 0.1%% 0603", pins: [1, 2]}' % RS_BOT, {"1": "CHG_TS_HOT", "2": "GND"})
comp("H5", "B01", "R149", "r1206", '{role: "A2 NTC lead series position, J102 pin 1 to the A2 NTC node. FITTED AS 0R, as R141: the protected option waits for the same ruling (ts_lead_protection.md)", value: "0R 1206", pins: [1, 2]}',
     {"1": "CHG_TS2_LEAD", "2": "CHG_TS2"})
comp("H5", "B01", "R150", "r0603", '{role: "series resistor, A2 NTC node to both comparator inputs (limits the input clamp current, tlv7022.md section 3, p.5)", value: "10k 1% 0603", pins: [1, 2]}', {"1": "CHG_TS2", "2": "CHG_TS2_IN"})
comp("H5", "B01", "R151", "r0603", '{role: "bench stand-in for the A2 NTC, across J102, as R140", value: "10k 1% 0603", pins: [1, 2], dnp: true}', {"1": "CHG_TS2_LEAD", "2": "GND"}, fitted=False)
comp("H5", "B01", "U102", "cmp", '{role: "A2 temperature window comparator: either open-drain output pulls CHG_TS low when the A2 NTC node is outside the charger\'s own cold / hot fractions", part: TLV7022DDFR, lcsc: C2862588, pins: 8, ds: state/datasheets/tlv7022.md, note: "pins 1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC (tlv7022.md section 2, p.4). Supplied from REGN"}',
     {"1": "CHG_TS", "2": "CHG_TS2_IN", "3": "CHG_TS_COLD", "4": "GND", "5": "CHG_TS2_IN", "6": "CHG_TS_HOT", "7": "CHG_TS", "8": "CHG_REGN"})
comp("H5", "B01", "C139", "c0402", '{role: "U102 VCC bypass (pin 8)", value: "100 nF 16 V X7R 0402", pins: [1, 2]}', {"1": "CHG_REGN", "2": "GND"})
comp("H5", "B01", "D108", "sod123", '{dnp: true, role: "NOT FITTED, as D105: A2 NTC node positive clamp, 5.1 V zener, cathode on the node", part: BZT52C5V1, lcsc: TBD, value: "5.1 V zener, 500 mW, SOD-123", pins: [A, K], ds: state/datasheets/bzt52c12.md}',
     {"A": "GND", "K": "CHG_TS2"}, fitted=False)
comp("H5", "B01", "D109", "sod323", '{dnp: true, role: "NOT FITTED, as D106: A2 NTC node negative clamp, Schottky, anode GND", part: BAT54HT1G, lcsc: C21107, value: "Schottky 30 V 200 mA, SOD-323", pins: [A, K], ds: state/datasheets/bat54ht1g.md}',
     {"A": "GND", "K": "CHG_TS2"}, fitted=False)
addnet("H5", "B01", "CHG_TS2_LEAD", ["J102.1", "R149.1", "R151.1"], '{class: analog-sense, v: 26.0, note: "leaves the board on the A2 NTC lead, as CHG_TS_LEAD"}')
addnet("H5", "B01", "CHG_TS2", ["R149.2", "R144.2", "R145.1", "R150.1", "D108.K", "D109.K"], '{class: analog-sense, v: 26.0, note: "A2 NTC node: a second copy of the TS divider. 26.0 V only with the lead on a pack terminal and R149 a link (open ruling, as CHG_TS)"}')
addnet("H5", "B01", "CHG_TS2_IN", ["R150.2", "U102.2", "U102.5"], '{class: analog-sense, v: 5.2, note: "comparator inputs behind 10 k"}')
addnet("H5", "B01", "CHG_TS_COLD", ["R146.2", "R147.1", "U102.3"], '{class: analog-sense, v: 5.2, note: "cold fraction of REGN"}')
addnet("H5", "B01", "CHG_TS_HOT", ["R147.2", "R148.1", "U102.6"], '{class: analog-sense, v: 5.2, note: "hot fraction of REGN"}')
addnet("H5", "B01", "CHG_REGN", ["R144.1", "R146.1", "U102.8", "C139.1"])
addnet("H5", "B01", "CHG_TS", ["U102.1", "U102.7"])
addnet("H5", "B01", "GND", ["J102.2", "R145.2", "R148.2", "R151.2", "U102.4", "C139.2", "D108.A", "D109.A"])

# ---- M1: a second INA228 across the charger output link JP101 (B01)
comp("M1", "B01", "U103", "ina", '{role: "charge monitor: shunt = the 1 mohm link JP101 (Kelvin tabs), bus voltage = CHG_BUS. I2C 0x41 (A1 = GND, A0 = VS)", part: INA228AIDGSR, lcsc: C2887910, pins: 10, ds: state/datasheets/ina228.md, note: "pins 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+ (ina228.md section 2, Table 5-1, p.3); address Table 7-2 (p.19)"}',
     {"1": "GND", "2": "+3V3_AON", "3": "NC", "4": "I2C_A_SDA", "5": "I2C_A_SCL", "6": "+3V3_AON", "7": "GND", "8": "CHG_BUS", "9": "CHG_INN", "10": "CHG_INP"})
comp("M1", "B01", "R152", "r0603", '{role: "U103 IN+ filter, from the Kelvin tab of JP101 on the charger side (CHG_BAT): positive = current into the packs", value: "10 ohm 1% 0603", pins: [1, 2]}', {"1": "CHG_BAT", "2": "CHG_INP"})
comp("M1", "B01", "R153", "r0603", '{role: "U103 IN- filter, from the Kelvin tab of JP101 on the rail side (CHG_BUS)", value: "10 ohm 1% 0603", pins: [1, 2]}', {"1": "CHG_BUS", "2": "CHG_INN"})
comp("M1", "B01", "C140", "c0603", '{role: "U103 differential filter IN+ to IN-", value: "0.1 uF 50 V X7R 0603", pins: [1, 2]}', {"1": "CHG_INP", "2": "CHG_INN"})
comp("M1", "B01", "C141", "c0402", '{role: "U103 VS bypass", value: "0.1 uF 16 V X7R 0402", pins: [1, 2]}', {"1": "+3V3_AON", "2": "GND"})
addnet("M1", "B01", "CHG_BAT", ["R152.1"])
addnet("M1", "B01", "CHG_BUS", ["R153.1", "U103.8"])
addnet("M1", "B01", "CHG_INP", ["R152.2", "C140.1", "U103.10"], '{class: analog-sense, v: 26.0, note: "Kelvin, pair with CHG_INN"}')
addnet("M1", "B01", "CHG_INN", ["R153.2", "C140.2", "U103.9"], '{class: analog-sense, v: 26.0}')
addnet("M1", "B01", "GND", ["U103.1", "U103.7", "C141.2"])
addnet("M1", "B01", "+3V3_AON", ["U103.2", "U103.6", "C141.1"])
addnet("M1", "B01", "I2C_A_SDA", ["U103.4"])
addnet("M1", "B01", "I2C_A_SCL", ["U103.5"])

# ---- checks on the list itself
EXPECT = {"pfet": {"G", "S", "D"}, "nfet": {"D", "G", "S"}, "buf": set("12345678"), "cmp": set("12345678"), "ina": {str(i) for i in range(1, 11)},
          "gh2": {"1", "2"}, "sod123": {"A", "K"}, "sod323": {"A", "K"}, "tp": {"1"}}
group("every pin of every added part has a net", [(set(c[5]) == EXPECT.get(c[3], {"1", "2"}), c[2]) for c in COMP])
group("every added reference is free in its block file as read now, and used once",
      [(c[2] not in refs_of(BLOCK[c[1]]) and [x[2] for x in COMP].count(c[2]) == 1, c[2]) for c in COMP])
allpins = {}
for f, blk, netname, pins, new in NETADD:
    for p in pins:
        allpins.setdefault(p, []).append(netname)
group("every pin of every added part is on exactly one net of the lists, the net its part line names",
      [(allpins.get("%s.%s" % (c[2], pn)) == [nt], "%s.%s" % (c[2], pn)) for c in COMP for pn, nt in c[5].items() if nt != "NC"])
group("every new net name is free in every block file",
      [(not re.search(r"^  %s:" % re.escape(n[2]), INTENT_ALL, re.M), n[2]) for n in NETADD if n[4]])
group("every re-netted pin is on the net this list moves it from, in the block file as read now",
      [(pin in (net_pins(BLOCK[blk], old) or []), "%s on %s" % (pin, old)) for _, blk, pin, old, new in RENET])
group("H4: the parts whose value or fitted state changes are in B01 with the value this list assumes",
      [((value_of(B01, ref) or "").startswith(old) if old else (re.search(r"^  %s:" % ref, B01, re.M) is not None and not re.search(r"^  %s:.*dnp: true" % ref, B01, re.M)), ref)
       for _, blk, ref, old, new, d in VALCHG])
check("0x41 (A1 = GND, A0 = VS) is in the INA228 address table and free on bus A (i2c_map.md: 0x40, 0x44, 0x48, 0x52, 0x6B)",
      "| GND | VS | 1000001 | 0x41 |" in rd("state/datasheets/ina228.md") and "0x41" not in rd("state/calcs/i2c_map.md"))
check("TLV7022 pin table used here is the one in tlv7022.md (1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC)",
      all(s in rd("state/datasheets/tlv7022.md") for s in ("| 1 | OUTA |", "| 2 | INA- |", "| 3 | INA+ |", "| 4 | VEE |", "| 5 | INB+ |", "| 6 | INB- |", "| 7 | OUTB |", "| 8 | VCC |")))
check("TLV8802 follower pins as B04 uses them (U464: +IN A 3, OUT A 1, -IN A 2; +IN B 5, OUT B 7, -IN B 6; V+ 8, V- 4)",
      all(p in (net_pins(B04, n) or []) for n, p in (("P1_VDIV", "U464.3"), ("P1_VBUF", "U464.1"), ("P1_VBUF", "U464.2"), ("P2_VDIV", "U464.5"), ("P2_VBUF", "U464.7"), ("P2_VBUF", "U464.6")))
      and "U464.8" in B04 and "U464.4" in B04)
check("LM74502 OV is pin 7 and is used as a logic input on the docks already (P1_OV: U401.7)", "| 7 | OV |" in rd("state/datasheets/lm74502.md") and "U401.7" in (net_pins(B04, "P1_OV") or []))

# pack chains: no added part may touch two of them, or a pack chain and BAT_BANK / CHG_BUS (H1 statement, section 1.3)
CHAIN = {"A1": re.compile(r"^(PK_A1|BATA1_|HUB1_|A1_)"), "A2": re.compile(r"^(PK_A2|BATA2_|HUB2_|A2_)"), "P1": re.compile(r"^P1_"), "P2": re.compile(r"^P2_")}


def chains(nets):
    return {k for k, rx in CHAIN.items() for n in nets if rx.match(n) and not n.endswith("_VSENSE") and not n.endswith("_OFF")}


cross = []
for c in COMP:
    if not c[6]:
        continue
    ns = set(c[5].values())
    ch = chains(ns)
    if len(ch) > 1 or (ch and (ns & {"BAT_BANK", "CHG_BUS", "VBAT_SYS", "VLOAD"})):
        cross.append((c[2], sorted(ch), sorted(ns)))
check("the only added fitted part with pins on two pack chains is the shared sense buffer U351, behind the two megohm dividers; none joins a pack chain to BAT_BANK, CHG_BUS, VBAT_SYS or VLOAD",
      [x[0] for x in cross] == ["U351"], "crossing parts: " + ", ".join(x[0] for x in cross))


# =================================================================== areas and counts
def tally(f):
    cs = [c for c in COMP if c[0] == f]
    return len(cs), sum(1 for c in cs if c[6]), sum(CRT[c[3]] for c in cs)


FIND = ["H1", "H2", "H3", "H4", "H5", "H6", "M1"]
TAL = {f: tally(f) for f in FIND}
TOT = tuple(sum(TAL[f][i] for f in FIND) for i in range(3))
H4_UNFIT = 3    # Q106, R115, R116 become footprints only


def frag(f, block):
    out = []
    cs = [c for c in COMP if c[0] == f and c[1] == block]
    if cs:
        out.append("# %s, %s: components ADDED (dnp = footprint only)" % (block, f))
        out += ["  %s: %s" % (c[2], c[4]) for c in cs]
    ns = [n for n in NETADD if n[0] == f and n[1] == block]
    if ns:
        out.append("# %s, %s: nets" % (block, f))
        merged = {}
        order = []
        for _, _, name, pins, new in ns:
            if name not in merged:
                merged[name] = [[], new]
                order.append(name)
            merged[name][0] += pins
        for name in order:
            pins, new = merged[name]
            rem = [p for ff, b, p, old, nw in RENET if ff == f and b == block and old == name]
            if new:
                out.append("  %s: %s   # NEW, pins: [%s]" % (name, new, ", ".join(pins)))
            else:
                out.append("  %s: add [%s]%s" % (name, ", ".join(pins), ("; remove [%s]" % ", ".join(rem)) if rem else ""))
    return out


# =================================================================== section 1: H1
S1 = []
B = S1.append
DC_DROP = (LM["vreg"][0] / 1000.0, LM["vreg"][2] / 1000.0)
R_PORT_DIV = 215e3 + 215e3 + 66.5e3     # R412 + R413 + R414 (B04_ports.yaml)
check("port divider values read from B04 are 215 k + 215 k over 66.5 k", value_of(B04, "R412").startswith("215k") and value_of(B04, "R413").startswith("215k") and value_of(B04, "R414").startswith("66.5k"))
TVS_LEAK = 2e-6                          # A max, SMDJ15CA (tvs_port_smdj15ca.md p.2, as a2)
wake = {}
for name, vr in (("hold level", V_HOLD), ("absorb level", V_ABS)):
    vpk = vr - LM["vreg"][1] / 1000.0
    i0 = vpk / (R_BYP + 10.0)                               # into a port at 0 V; BSS84 10 ohm max
    iload = lambda v: v / R_PORT_DIV + L502["ishdn"][1] * 1e-6 + TVS_LEAK
    voc = vpk
    for _ in range(30):
        voc = vpk - iload(voc) * (R_BYP + 10.0)
    wake[name] = (vpk, i0, voc, iload(voc))
I_REV = (V_CHG_MAX + V_FULL) / R_BYP
P_REV = I_REV ** 2 * R_BYP
I_REV_CL = (V_CLAMP + V_PORT_CLAMP) / R_BYP
VGS_Q = (R_GS / (R_GS + R_GG) * V_FULL, R_GS / (R_GS + R_GG) * V_CLAMP)
check("H1: bypass resistor with a reversed wing and the rail at its maximum stays under 80 % of 0.25 W", P_REV < 0.8 * 0.25, "%.0f mW" % (P_REV * 1000))
check("H1: Q406 gate-source at the 26 V clamp is inside 80 % of 20 V", VGS_Q[1] <= 0.8 * 20.0, "%.1f V" % VGS_Q[1])
check("H1: the lifted port is above the LM74502 start-up level and above the pack cut-off", wake["hold level"][2] > max(L502["vs_por_rise_max"], V_CUT), "%.2f V" % wake["hold level"][2])
# night path with the port OFF and a live wing: wing -> R -> body diode of the P-FET -> pack node
PKLOAD_TYP = V_FULL / (R_GS + R_GG) * 1e6 + 2 * LM["ishdn"][0] + LM["icath"][0] + 1.0          # uA: gate divider, two Dd in shutdown, Dc cathode, D404 1 uA typ (a2 SCH_LEAK)
PKLOAD_MAX = V_FULL / (R_GS + R_GG) * 1e6 + 2 * LM["ishdn"][1] + LM["icath"][1] + 7.0          # D404 7 uA hot ASSUMED (a2)
DIV_ONLY = V_FULL / (R_GS + R_GG) * 1e6

B("## 1. H1: a dock pack in protection cut-off cannot be recovered")
B("")
B("### 1.1 Why, and what the A stages do")
B("")
B("- Port controller U401 / U431 takes its supply (pin 5, VS) from the port side since V4 (`pack_isolation_a2.md` 1.4). A wing whose protection has cut off shows 0 V (`port_switch.md` section 8, item 2), so the controller has no supply and the port cannot be closed. Nothing else joins P1_PK to P1_PORT.")
B("- The A stages have the answer already: PK_A1 -> Q303 (BSS84, on while the pack node is above 1.5 to 3.3 V) -> R303 4.7 k -> BATA1_F (`B03_hub.yaml`, `battery_input_stage.md` 4.2). The controller is on the pack side there too (U301.5 on BATA1_F).")
B("")
B("### 1.2 Recommended change: the same bypass on each dock (4 parts per port, no MCU pin)")
B("")
B("```yaml")
S1 += frag("H1", "B04")
B("```")
B("")
B("How a wing comes back [calc]: the charger rail lifts the dock's pack node through its charge diode (%d to %d mV drop, `lm74700-q1.md` p.6); the bypass lifts the port." % (LM["vreg"][0], LM["vreg"][2]))
B("")
S1 += table(["Charger rail at", "Pack node P1_PK", "Current into a port at 0 V (cut-off pack)", "Voltage on the open terminals (port divider 496.5 k, U401 in shutdown, TVS leakage)", "Against U401 start-up %.1f V max and the %.1f V cut-off" % (L502["vs_por_rise_max"], V_CUT)],
            [[n, "%.2f V" % w[0], "%.2f mA" % (w[1] * 1000), "%.2f V (%.0f uA through the bypass)" % (w[2], w[3] * 1e6), "above both"] for n, w in wake.items()])
B("")
B("- Sequence: daylight, rail up -> port terminals at about %.1f V behind 4.7 k -> the pack's protection sees a charger and closes (**pack behaviour NOT ON FILE: no LF-H datasheet; the release voltage and the current it needs are UNVERIFIED**) -> port voltage = pack voltage, U401 has its supply -> firmware arms the port as today -> full charge current through the switch." % wake["hold level"][2])
B("- Reversed wing with the rail up: %.1f mA, %.0f mW in R424 (%.0f %% of 0.25 W; the A stage figure in `B03_hub.yaml` is 181 mW). At both TVS clamps together %.1f mA: surge only [calc]." % (I_REV * 1000, P_REV * 1000, P_REV / 0.25 * 100, I_REV_CL * 1000))
B("- Q406 gate: %.1f V at a full pack node, %.1f V at the 26 V clamp (%.0f %% of the 20 V rating): the Q303 figures." % (VGS_Q[0], VGS_Q[1], VGS_Q[1] / 20 * 100))
B("- No firmware: nothing changes. The ports stay off (latch default); the wing is woken but not charged.")
B("")
B("### 1.3 What it does to the isolation guarantee")
B("")
B("- **Pack to pack: nothing.** Every added part has both power pins inside one dock's own chain (P1_PK, P1_BYP_G, P1_BYP_D, P1_PORT) or on GND: checked by the script for every added part of this file (section 10). The node that feeds the bypass, P1_PK, can only be raised by its own charge diode from CHG_BUS or by its own wing. BAT_BANK cannot feed it (discharge diodes), and no other pack node can.")
B("- **What does change: an OFF port is no longer an open circuit.** The body diode of Q406 (drain to source) lets a live wing feed its own pack node through 4.7 k with the port off. The node then carries its housekeeping loads from the wing: %.1f uA typical, %.1f uA worst per dock [calc: gate divider %.1f uA, two discharge controllers in shutdown, the charge controller's cathode pin, the leak-return Schottky]. If the bank is more than a body diode below that wing, up to (wing - bank - %.2f V) / 4.7 k flows on into BAT_BANK and the loads: %.1f mA at the largest difference (%.1f V against %.1f V). That is discharge of a wing into the loads, never into another pack." % (PKLOAD_TYP, PKLOAD_MAX, DIV_ONLY, BODY_IDLE[0], (V_FULL - V_CUT - BODY_IDLE[0]) / R_BYP * 1000, V_FULL, V_CUT))
B("- **An empty dock is live in daylight:** about %.1f V behind 4.7 k (%.1f mA into a short) on the bare dock pins. The pack-present rule of `port_switch.md` section 8 (\"8 V to 15 V, stable\") no longer tells a pack from an empty dock while the rail is up. Firmware rule that still works: decide presence at night (rail dead, bypass off, an empty port reads 0 V), or arm and open again if no current flows (its existing 10 minute rule)." % (wake["hold level"][2], wake["hold level"][1] * 1000))
B("- New single faults: R424 short = the wing is tied to its own pack node through Q406 (10 ohm, 130 mA part): the port trip no longer disconnects that wing and Q406 burns; still the same pack. Q406 drain-source short = today's body diode path without the gate: a reversed wing can then pull a dead pack node negative through 4.7 k, which is the case Q303 exists to stop (`battery_side.md` 4.1).")
B("")
B("### 1.4 Count, area, open items, alternative")
B("")
B("- **%d parts, all fitted, %.0f mm2 of courtyard** (SOT-23 %s, 1206 %s, 0603 %s)." % (TAL["H1"][0], TAL["H1"][2], CRT_TXT["pfet"], CRT_TXT["r1206"], CRT_TXT["r0603"]))
B("- Left open: whether an LF-H in cut-off releases on %.1f V behind 4.7 k (bench, with a pack driven into cut-off); `port_switch.md` sections 7, 8, 9 re-run with the bypass; the daylight pack-present rule in firmware; a wing that is reversed AND a pack node that is dead rely on Q406 being off, as on the A stage." % wake["hold level"][2])
B("- Rejected: a bypass that firmware pulses (a second FET per port on a freed MCU pin: about 6 parts per port, 2 pins; not drawn). It keeps an empty dock dead and removes the daylight ambiguity, but it spends two of the four freed digital pins that H3 needs, and it has no copy on file. To reconsider if live dock pins are not wanted.")
B("")

# =================================================================== section 2: H2
S2 = []
B = S2.append
QUOTES = [
    ("1357460", "There will not be a problem if the BQ25756 or BQ25750 is charging without a battery attached."),
    ("1357460", "This is not possible with the BQ25756. You'll have to use the BQ25758 to do this."),
    ("1357460", "Yes, termination is enabled by default."),
    ("1357460", "Yes, the BATSNS resistor has to be 5m"),
    ("1494285", "I recommend setting EN_PFM=0 and EN_TERM=0 if you are operating without a connected battery."),
    ("1451199", "Trickle charge is \u2248150mA."),
    ("1451199", "unfortunately the charger does not start with a load and default parameter."),
    ("1451199", "If i set EN_PRECHG=0 the charger starts."),
    ("1451199", "The minimum capacitance for the charger to be stable is 80\u00b5F on both VAC and VBAT."),
    ("1446134", "This is normal operation for the charger."),
    ("1446134", "Keep in mind, that the minimum capacitance is 80\u00b5F so your capacitance can be reduced."),
    ("1400818", "You'll need to set EN_TERM=0, EN_PRECHG=0, and you'll need to make sure the system load doesn't exceed charge current set."),
]
group("every forum sentence quoted in section 2 is in the saved page text under refs/web/ti_e2e/", [(q in WEB[n], "%s: %s" % (n, q[:40])) for n, q in QUOTES])
check("EVM guide sentence on 2000 uF is in the text file (SLUUCT7D p.9)", "When testing without a real battery, connect 2000\u00b5F of capacitance across the input." in EVM_TXT)
check("datasheet supercapacitor settings are in the text file (SLUSEN5A p.23, p.24)", "setting the EN_PRECHG bit to 0 can disable both of these charging regions" in BQ_TXT and "EN_CHG_TMR = 0" in BQ_TXT)
check("the start-up thread ends without an answer from TI (last post is TI's question)", WEB["1451199"].rstrip().endswith("Ethan Galloway") and "If you remove the 1k" in WEB["1451199"][-900:])

R143 = 22e3
check("R143 is 22k in B01", value_of(B01, "R143").startswith("22k"))
R_FB = 249e3 + 32.0e3
check("FB divider values read from B01 are 249 k and 32.0 k", value_of(B01, "R110").startswith("249k") and value_of(B01, "R111").startswith("32.0k"))
POLY_MAX = 1092.0        # uA, four polymers at rated voltage (B01 comment; a2 4.1)
D107_LEAK = (8.4, 250.0)  # uA, FSV12100V 25 C / 75 C typical [curve] (a2 CLAMP)
V_ST = BQ["vbat_short_rise"][1]
ld_typ = V_ST / R143 * 1e6 + V_ST / R_FB * 1e6 + V_ST / INA["zin"][1] * 1e6 + 4 * LM["ien"][0]
ld_max = V_ST / (R143 * 0.99) * 1e6 + V_ST / R_FB * 1e6 + V_ST / INA["zin"][0] * 1e6 + 4 * LM["iq"][1] + POLY_MAX + D107_LEAK[1]
FORUM_LOAD = V_ST / 1e3 * 1e6      # uA: the 1 kohm of thread 1451199 at the same 3 V
TRICKLE = 150e3                    # uA, forum figure, not a datasheet value
# restart cycle against capacitance
i_cv_typ = (V_HOLD / R143 + V_HOLD / R_FB + V_HOLD / INA["zin"][1]) * 1e6 + 4 * LM["iq"][0]
i_cv_max = (V_HOLD / (R143 * 0.99) + V_HOLD / R_FB + V_HOLD / INA["zin"][0]) * 1e6 + 4 * LM["iq"][1] + POLY_MAX + D107_LEAK[1]
DV_RE = (1 - BQ["vrechg"]) * V_HOLD
FIXED = sum(BQ["deglitch_ms"]) / 1000.0
cyc = []
for name, c in (("board minimum", C_CHG[0]), ("board, top of tolerance", C_CHG[2]), ("board + 2 x 470 uF", C_CHG[1] + 940e-6), ("board + 2000 uF (the EVM guide's bench figure)", C_CHG[1] + 2000e-6)):
    t_fast = c * DV_RE / (i_cv_max * 1e-6)
    t_slow = c * DV_RE / (i_cv_typ * 1e-6)
    cyc.append((name, c, t_fast, t_slow, FIXED + t_fast, FIXED + t_slow))
ITERM_PIN = (BQ["kichg"][0] / 22.6 / 1.01 * BQ["iterm_frac"], BQ["kichg"][2] / 22.6 / 0.99 * BQ["iterm_frac"])
P_PRELOAD = ITERM_PIN[1] * V_HOLD
check("H2: the charger rail keeps TI's 80 uF minimum with no pack on it", C_CHG[0] >= 80e-6, "%.0f uF" % (C_CHG[0] * 1e6))
check("H2: the rail's static load at the 3 V start threshold is under the load of the unanswered forum case, on the worst column", ld_max < FORUM_LOAD, "%.0f uA against %.0f uA" % (ld_max, FORUM_LOAD))

B("## 2. H2: the BQ25756 on a rail with no battery behind it")
B("")
B("### 2.1 Evidence: what could be read, and what it says")
B("")
B("The forum pages returned HTTP 403 to the fetch tool, as the reviewer found. Five of them were fetched on 2 Dec 2026 with `curl` and a browser user agent; their thread text is saved under `refs/web/ti_e2e/` and every sentence quoted below is checked against those files by the script. **They are forum posts by one TI applications engineer, not datasheet statements.**")
B("")
S2 += table(["Source", "Read?", "What it says (quoted)", "What it settles"], [
    ["BQ25756 datasheet SLUSEN5A p.23, p.24 (`refs/datasheets/txt/bq25756.txt`)", "yes, on file", "\"Supercapacitors do not require Trickle Charge or Pre-charge regions when the voltage is low. For supercapacitor charging, setting the EN_PRECHG bit to 0 can disable both of these charging regions\"; recommended: EN_PRECHG = 0, EN_TERM = 0, EN_CHG_TMR = 0", "a capacitor-only load is a documented use, with three register writes"],
    ["Datasheet, battery absent", "yes", "no battery-detect function, no trickle current value, nothing on a rail with no battery (`bq25756.md` section 12, NOT FOUND list)", "**nothing: the datasheet is silent**"],
    ["EVM guide SLUUCT7D p.9 (`refs/datasheets/txt/bq25756evm_ug.txt` line 405)", "yes, on file", "\"When testing without a real battery, connect 2000\u00b5F of capacitance across the input.\"", "a bench recipe in the test procedure. No reason given, no rating"],
    ["E2E FAQ 1357460, \"[FAQ] BQ2575X FAQ Page\"", "yes (`refs/web/ti_e2e/1357460.txt`)", "\"There will not be a problem if the BQ25756 or BQ25750 is charging without a battery attached. The charger will charge the output capacitors, reach the charge voltage and then terminate. The capacitor voltage will then fall and reach the recharge threshold of the charger. At recharge, the charger will start the process over again.\" Also: \"Yes, termination is enabled by default.\"", "TI staff call the restart cycle expected and not a problem"],
    ["same FAQ", "yes", "\"How do I set EN_PRECHG mode on startup without I2C to charge super capacitors? This is not possible with the BQ25756. You'll have to use the BQ25758 to do this.\"", "**no hardware way to switch trickle and precharge off: it takes firmware**"],
    ["E2E 1494285, \"Operation without a connected battery\"", "yes (`1494285.txt`)", "\"I recommend setting EN_PFM=0 and EN_TERM=0 if you are operating without a connected battery.\" The user had 120 uF and cites the 2000 uF figure; TI asks for the load and does not ask for more capacitance. The user reports the output swinging (\"repeatedly charges and discharges\")", "two more register writes; 2000 uF not asked for by TI"],
    ["E2E 1446134, \"device operating mode without battery\" (BQ25756E)", "yes (`1446134.txt`)", "the fast-charge / termination cycle with no battery: \"This is normal operation for the charger.\" \"Keep in mind, that the minimum capacitance is 80\u00b5F so your capacitance can be reduced.\" (the user's capacitor list is a picture: not read)", "80 uF is the figure TI staff apply with no battery"],
    ["E2E 1400818, \"Behaviour without a Battery\" (BQ25756E)", "yes (`1400818.txt`)", "\"The BQ25756E can regulate a steady DC-DC output though. You'll need to set EN_TERM=0, EN_PRECHG=0, and you'll need to make sure the system load doesn't exceed charge current set.\"", "steady regulation with no battery is possible, with firmware"],
    ["E2E 1451199, \"Startup without Battery\"", "yes (`1451199.txt`); the attached schematic not read", "\"Trickle charge is \u2248150mA.\" The user, with a 1 kohm load on the output and POR defaults: \"unfortunately the charger does not start with a load and default parameter.\" \"If i set EN_PRECHG=0 the charger starts.\" Three boards, 80 uF and 800 uF tried. **The thread ends with TI's question, no answer.**", "**a reported case of no start from 0 V on defaults with a light load, unexplained.** The only trickle figure anywhere, and it is a forum figure"],
    ["E2E 1427531 \"operation with system load but no battery\", 1325826 \"driving the system when the battery is absent\"", "**no: HTTP 403 with every method tried**", "-", "NOT VERIFIED"],
    ["e2echina 1080650, \"EN_PFM causing charge not terminating when host MCU not present\"", "**no: HTTP 403**; search summary only", "(summary) with PFM at its default the charge did not terminate with no host", "NOT VERIFIED"],
])
B("")
B("### 2.2 What that means for this board")
B("")
B("- **With firmware running the rail is a documented case.** Five writes after every power-good edge: EN_PRECHG = 0 and EN_TERM = 0 (REG0x14 bits 0 and 3), EN_CHG_TMR = 0 (REG0x15 bit 3), EN_PFM = 0 (REG0x19 bit 5), and the watchdog policy (`bq25756.md` section 6, p.42 to p.45). EN_PRECHG, EN_TERM and EN_PFM are not reset by the charger's watchdog; EN_CHG_TMR is (p.42), so firmware keeps the watchdog kicked or rewrites it. All are lost at the power-on reset that happens every dawn (p.20), so they are written every dawn.")
B("- **The MCU is awake at dawn even with every pack dead:** the always-on supply has a PV leg (D702 and R701 from PV_POS, `B07_always_on.yaml`). So \"no firmware\" means a blank or hung MCU, not an empty battery.")
B("- **With no firmware two things are left to the charger's defaults:** (a) the start from a dead rail goes through trickle charge, which cannot be switched off in hardware (FAQ), and one unanswered report says it did not start with a light load; (b) once the packs are full it restarts every %.2f to %.2f s all day (table below), which TI staff call normal." % (cyc[0][4], cyc[1][5]))
B("")
B("Static load on the dead rail at the %.1f V trickle threshold [calc], against the two forum figures:" % V_ST)
B("")
S2 += table(["Column", "R143 22 k", "FB divider 281 k", "U103 bus pin (M1, new)", "four charge-diode controllers", "polymers, D107", "Total", "Share of the forum's failing load (1 kohm = %.0f uA)" % FORUM_LOAD, "Share of the forum's 150 mA"], [
    ["typical", "%.0f uA" % (V_ST / R143 * 1e6), "%.0f uA" % (V_ST / R_FB * 1e6), "%.0f uA" % (V_ST / INA["zin"][1] * 1e6), "%.0f uA (EN pins only: under their start-up level)" % (4 * LM["ien"][0]), "not counted (no typical on file)", "**%.0f uA**" % ld_typ, "%.0f %%" % (ld_typ / FORUM_LOAD * 100), "%.2f %%" % (ld_typ / TRICKLE * 100)],
    ["worst", "%.0f uA" % (V_ST / (R143 * 0.99) * 1e6), "%.0f uA" % (V_ST / R_FB * 1e6), "%.0f uA" % (V_ST / INA["zin"][0] * 1e6), "%.0f uA (all four awake at their maximum)" % (4 * LM["iq"][1]), "%.0f + %.0f uA (maxima at rated voltage / 75 C)" % (POLY_MAX, D107_LEAK[1]), "**%.0f uA**" % ld_max, "%.0f %%" % (ld_max / FORUM_LOAD * 100), "%.1f %%" % (ld_max / TRICKLE * 100)],
])
B("")
B("- The rail's load is %.0f to %.0f %% of the load in the unanswered report. That is not a pass: the cause of that report is unknown. It says the bleed must not be made heavier, and that **a pre-load is the wrong direction**." % (ld_typ / FORUM_LOAD * 100, ld_max / FORUM_LOAD * 100))
B("")
B("Restart cycle with firmware down and every pack full, against rail capacitance [calc: decay of %.2f V (2.4 %% of the hold level, p.23) into the rail's own load of %.0f to %.0f uA, plus %.0f ms of deglitch and start (p.14, p.21, as `pack_isolation_a2.md` 5.1)]:" % (DV_RE, i_cv_typ, i_cv_max, FIXED * 1000))
B("")
S2 += table(["Rail capacitance", "Decay to the recharge level", "One restart every", "Restarts in a 12 h day"],
            [[n, "%.0f uF: %.0f to %.0f ms" % (c * 1e6, tf * 1000, ts * 1000), "%.2f to %.2f s" % (pf, ps), "%.0f to %.0f" % (43200 / ps, 43200 / pf)] for n, c, tf, ts, pf, ps in cyc])
B("")
B("- **More bulk does not remove the cycle.** 2000 uF more takes it from about %.0f thousand to %.0f to %.0f thousand restarts a day, with parts that are not on file (the 39 uF polymer already on this rail has a 11.60 x 8.80 mm courtyard). TI staff apply 80 uF with no battery (threads 1446134, 1451199); the board has %.0f uF minimum." % (43200 / cyc[0][5] / 1000, 43200 / cyc[3][5] / 1000, 43200 / cyc[3][4] / 1000, C_CHG[0] * 1e6))
B("- **A pre-load does not remove it either.** Termination is at 10 %% of the ICHG pin setting (p.24): %.2f to %.2f A with 22.6 k. Holding the charger out of termination needs a load above that: %.1f W burned all day. And a load at start is the condition of the unanswered report." % (ITERM_PIN[0], ITERM_PIN[1], P_PRELOAD))
B("")
B("### 2.3 Recommended change")
B("")
B("```yaml")
S2 += frag("H2", "B01")
B("```")
B("")
B("1. **No bulk and no pre-load added.** R143 stays 22 k (the dawn reset and the 30 s rule of `pack_isolation_a2.md` 3.5 rest on it).")
B("2. **TP113 on CHG_BUS** (review L5): the rail has no probe point today.")
B("3. **Firmware, every power-good edge:** the five writes of 2.2. This is the path TI documents (p.23, p.24) and its staff recommend.")
B("4. **Fallback link state unchanged:** JP103 (level A, `pack_isolation_a2.md` 4.2) stays a footprint. It is the repair if the charger will not start on the empty rail: pack A1 then sits on the rail, and A1 can charge the other packs through their charge diodes. That breaks D-026 in one direction, so it is not the default.")
B("5. U103 (M1) reads the rail voltage and the charge current: the restart cycle and a failed start become visible to firmware and in the logs.")
B("")
B("Parts: %d (a pad), %.0f mm2. Rejected: (a) 2000 uF on the rail (table above: no cure; no such part on file, area not costed); (b) a keep-alive resistor from a pack or from BAT_BANK to the rail so that it never starts from 0 V: it works electrically, but it is a path from one pack to the others through their charge diodes, about (14.6 - 8.0) V / R of it: against D-026 in the letter; (c) the same from the PV side: needs a 60 to 100 V current source that is not on file." % (TAL["H2"][0], TAL["H2"][2]))
B("")
B("### 2.4 What remains bench-only (a BQ25756EVM, `pack_isolation_a2.md` 5.3; nothing on paper closes these)")
B("")
B("1. **Start from 0 V on POR defaults with this board's rail load** (%.0f to %.0f uA at 3 V): does it leave trickle? The one report on file says a charger did not, with %.0f uA. Step 1 and 2 of that procedure." % (ld_typ, ld_max, FORUM_LOAD))
B("2. The trickle current itself (the forum's 150 mA is not a datasheet figure).")
B("3. If step 1 fails: does one write of EN_PRECHG = 0 start it, as that report says? Then the board charges with firmware only, and the owner decides whether that is enough (section 9).")
B("4. Hours of the restart cycle on %.0f to %.0f uF: no fault bit, no current above the pin setting, clean switch nodes (TI staff say normal; no figure for how long)." % (C_CHG[0] * 1e6, C_CHG[2] * 1e6))
B("5. Regulation with EN_TERM = 0 and every charge diode blocked, then with one pack taking 10 mA to 1 A (also the light-load stability of the LM74700).")
B("6. Level A as the repair (step 7).")
B("")

# =================================================================== section 3: H3
S3 = []
B = S3.append
RATIO = (2 * R_DT + R_DB) / R_DB
TAP_FULL = V_FULL / RATIO
I_DIV = V_FULL / (2 * R_DT + R_DB) * 1e6
LSB = 3.3 / 4096 * RATIO
R303 = 4.7e3
check("R303 / R323 are 4.7k in B03", value_of(B03, "R303").startswith("4.7k") and value_of(B03, "R323").startswith("4.7k"))
# Dd-short test: stage held off, test load on, rail dead
f_nom = R_TEST / (R_TEST + R303)
f_max = R_TEST * 1.01 / (R_TEST * 1.01 + R303 * 0.99)
PK_H_MAX = V_FULL * f_max
BANK_MIN = AON_OFF
R_THR = 0.85
E_X = ADC["ref_tol"] + 0.002 + BUF["vos"] * RATIO / V_CUT + ADC["enob_half_lsb_frac"] * 3.3 * RATIO / V_CUT   # uncalibrated ADC channel against the INA228, fraction at 8 V
E_INA = INA["vbus_gain"] + INA["vbus_off"] / V_CUT
rh = PK_H_MAX / BANK_MIN * (1 + E_X) / (1 - E_INA)
rs = (1 - E_X) / (1 + E_INA)
check("H3 test: a healthy node reads under the 0.85 threshold with the ADC uncalibrated, pack full, bank at the always-on turn-off level", rh < R_THR, "%.2f" % rh)
check("H3 test: a shorted discharge diode reads over the 0.85 threshold with the ADC uncalibrated", rs > R_THR, "%.2f" % rs)
g = lambda r: 1.0 / r
RL_ABS = R_TEST * (1 / (R_THR * (1 + E_X)) - 1)                                    # pack absent: PK = BANK x RT / (RT + Rl)
a_, c_ = g(R303), g(R_TEST)
RL_EQ = 1.0 / ((R_THR * (1 + E_X)) * c_ / (1 - R_THR * (1 + E_X)) - a_)            # pack at the bank's voltage
I_UNDET = (V_FULL - V_CUT) / RL_ABS
P_T_OK, P_T_SH, P_T_CL = (V_FULL * f_nom) ** 2 / R_TEST, V_FULL ** 2 / R_TEST, V_CLAMP ** 2 / R_TEST
check("H3: the test load under a shorted diode at a full bank is under 80 % of 0.25 W", P_T_SH < 0.8 * 0.25, "%.0f mW" % (P_T_SH * 1000))
TAU = 1e-6 * (R_TEST * R303 / (R_TEST + R303)) + 100e-9 * (2 * R_DT * R_DB / (2 * R_DT + R_DB))
T_HOLD = math.ceil(5 * TAU * 1000 / 50.0) * 50.0     # ms
R143_ = 22e3
FALL_DOCK = 1 - R143_ / (R143_ + R_BYP)                       # culprit dock, port opened: the wing still feeds the rail through its 4.7 k bypass against the 22 k bleed
_rl = R_TEST * R143_ / (R_TEST + R143_)
FALL_A = 1 - _rl / (_rl + R303)                              # culprit A pack, stage held off with its test load on
check("H3 test T-c: opening the culprit lowers the rail reading by at least twice the 8 % threshold", min(FALL_DOCK, FALL_A) > 2 * 0.08, "%.0f %%, %.0f %%" % (FALL_DOCK * 100, FALL_A * 100))
# OV line
OV_HI = 3.135 * R_OVP / (R_OVP + R_OVS) - L502["ov_leak_nA"] * 1e-9 * (R_OVP * R_OVS / (R_OVP + R_OVS))
OV_BLANK = E9_LEAK * R_PD * R_OVP / (R_OVP + R_OVS)
GATE_BLANK = E9_LEAK * R_PD
check("H3: OV pin is above its rising maximum with the pin high and the rail at 3.135 V", OV_HI > L502["ovr"][2], "%.2f V" % OV_HI)
check("H3: with a blank MCU and the E9 pad leak, OV stays under its rising minimum (stage stays enabled)", OV_BLANK < L502["ovr"][0], "%.2f V" % OV_BLANK)
check("H3: with a blank MCU and the E9 pad leak, the test FET gate stays under the NX138BK minimum threshold at 85 C", GATE_BLANK < NX["vth_min"][1], "%.2f V against %.2f V" % (GATE_BLANK, NX["vth_min"][1]))
# dock night-current rule
E_D0 = PORT_I["zero"] + PORT_I["enob9"] / 2 + PORT_I["pad"]
I_NIGHT = 0.25
check("H3: dock night-current threshold is 3 x the zero error of the port current sense", I_NIGHT >= 3 * E_D0, "%.0f mA against %.0f mA" % (I_NIGHT * 1000, E_D0 * 1000))
# rail lift by leakage of the four blocking charge diodes (night)
LIFT25 = 4 * FET["idss25"] * 1e-6 * R143
# voltage comparisons across instruments, after one production calibration
V_REF = V_ABS
TERMS = [
    ("3.3 V rail (ADC reference) since calibration, tracked with the ADS1115 rail reading (AIN3): gain error 0.15 % max, long-term 0.05 % (`ads1115.md` p.5)", 0.0020, "on file"),
    ("drop in R802 as the ADC current moves between 142 and 202 uA (`B08_mcu.yaml` R802 note): 12 mV of 3.3 V", 12e-3 / 3.3 / 2, "[calc]"),
    ("divider ratio drift, 0.1 % parts at 25 ppm/K tracking over 45 K (TCR to be specified with the part)", 2 * 25e-6 * 45, "ASSUMED"),
    ("RP2350 ADC gain and linearity drift since calibration", 0.0030, "**NOT ON FILE** (`port_switch.md` section 8): ASSUMED"),
    ("INA228 bus voltage: gain 0.05 %, 20 ppm/K over 45 K (`ina228.md` p.5)", INA["vbus_gain"] + INA["vbus_drift_ppm"] * 1e-6 * 45, "on file"),
]
E_FRAC = sum(t[1] for t in TERMS)
E_ABS = ADC["enob_half_lsb_frac"] * 3.3 * RATIO + INA["vbus_off"] + BUF["vos"] * 0.0   # buffer offset is calibrated out; its drift (1 uV/K) is neglected
E_V = E_FRAC * V_REF + E_ABS
E_RSS = math.sqrt(sum((t[1] * V_REF) ** 2 for t in TERMS) + (ADC["enob_half_lsb_frac"] * 3.3 * RATIO) ** 2 + INA["vbus_off"] ** 2)
VF_HOT_MIN = vf25(1.0) - K_VF[1] * (FET["tjmax"] - 25.0)
DC_OK = dc_drop_max(I_MAX)
DC_OK8 = dc_drop_max(8.44)
T_V = 0.25
m_lo, m_hi = T_V - DC_OK - E_V, VF_HOT_MIN - T_V - E_V
def vd(m):
    return "MET" if m > 0.02 else ("THIN" if m > 0 else "NOT MET")


V_OK = vd(min(m_lo, m_hi))
DD_OK = 0.103     # V, discharge pair survivor at 10 A (pack_isolation_a2.md 2.2)
check("a2 still gives 103 mV for the surviving discharge FET at 10 A", "103 mV" in A2MD)
m_dd_lo = T_V - DD_OK - E_V
V_DD_OK = vd(min(m_dd_lo, m_hi))
m_rss = min(T_V - DD_OK, VF_HOT_MIN - T_V) - E_RSS
BUF_COUPLE = (V_FULL - V_CUT) / (4 * R_DT) * 1e6
check("H3: the two A dividers into one dual buffer couple the packs by less than the FET leakage figure even with the buffer inputs shorted together", BUF_COUPLE < FET["idss25"], "%.1f uA" % BUF_COUPLE)
check("H3: divider tap at a full pack is inside the buffer's input range at a 3.2 V rail", TAP_FULL < 3.2 - BUF["cm_max_below_rail"], "%.3f V" % TAP_FULL)

B("## 3. H3: one shorted diode FET or a gate stuck high ends the guarantee silently on the A packs")
B("")
B("### 3.1 Recommended change: per A pack, a node voltage on an ADC pin and a stage-off line with a test load")
B("")
B("Pins: ADC6 (GPIO46, pin 57) = PK_A1, ADC7 (GPIO47, pin 58) = PK_A2, GPIO27 (pin 28) = A1_OFF, GPIO28 (pin 36) = A2_OFF: four of the six pins freed by D-028 (`B08_mcu.yaml` SPARE nets; `rp2350b.md` section 3). GPIO29 and GPIO32 stay spare.")
B("")
B("```yaml")
S3 += frag("H3", "B03")
B("# B08, H3: the four spare nets get their signal names; test pads TP807, TP808, TP811, TP812 stay on them")
for h in H3:
    for old, new, pin, tp, gp in (h["adc"], h["off"]):
        B("  %s -> %s: {pins: [%s, %s.1]}   # %s" % (old, new, pin, tp, gp))
B("```")
B("")
B("- Sense: the port divider and follower of `port_switch.md` section 8 with ten-times-larger tops: 1.00 M + 1.00 M over 309 k (ratio %.3f), %.3f V at 14.6 V, %.1f uA from the pack (the 215 k version would take %.0f uA from each A pack at night). 12-bit step %.1f mV at the pack. One TLV8802, one half per pack." % (RATIO, TAP_FULL, I_DIV, V_FULL / R_PORT_DIV * 1e6, LSB * 1000))
B("- Stage-off line: the LM74502's OV pin as a logic off input (`lm74502.md` section 8, p.18, p.19: gate off within %.1f to %.1f us, charge pump kept running), the way the docks already use it (P1_OV). Pin high = that A stage open AND its 2.2 k test load on. OV sees %.2f V at a 3.135 V rail against %.3f V maximum threshold [calc]. Blank MCU: the 2.2 k pull-down holds the line at %.2f V even with the E9 pad leak (120 uA, `gpio_map.md`): OV at %.2f V against %.3f V minimum, so the stage stays enabled, and the test FET's gate is under the NX138BK's minimum threshold (%.2f V at 25 C, about %.2f V at 85 C [curve], `nx138bk.md` p.7, p.9), so the test load stays off. With the 4.7 k of the other enables it would be %.2f V: over. Cost: %.1f mA from the 3.3 V rail for the %.0f ms the line is high." % (L502["ov_toff_us"][0], L502["ov_toff_us"][1], OV_HI, L502["ovr"][2], GATE_BLANK, OV_BLANK, L502["ovr"][0], NX["vth_min"][0], NX["vth_min"][1], E9_LEAK * 4.7e3, 3.3 / R_PD * 1000, T_HOLD))
B("")
B("### 3.2 What is measured, thresholds and tolerances [calc]")
B("")
B("Instruments: PK_A1, PK_A2 (new, RP2350 ADC); BAT_BANK (INA228 U501, bus pin); CHG_BUS voltage and charge current (INA228 U103, section 7); each dock's port voltage and current (existing, ADC0 to ADC3).")
B("")
S3 += table(["Test", "When", "What firmware does", "Healthy", "Faulty", "Threshold", "Margin with tolerances"], [
    ["T-a: discharge diode of an A pack shorted or stuck on", "night, rail dead, at least one other pack connected; each A pack in turn, once a night",
     "hold An_OFF high for %.0f ms (5 time constants of the node and the divider tap = %.0f ms), read PK_An and BAT_BANK, release" % (T_HOLD, 5 * TAU * 1000),
     "node is the pack through 4.7 k against 2.2 k: at most %.2f V (full pack, 1 %% parts); 0 V with no pack" % PK_H_MAX,
     "node = BAT_BANK (held by the other pack through the short)",
     "PK_An / BAT_BANK > %.2f" % R_THR,
     "healthy reads at most %.2f (bank at its lowest, %.2f V), faulty at least %.2f, **with the ADC uncalibrated** (reference 3 %% ASSUMED, divider, buffer offset, half an effective step)" % (rh, BANK_MIN, rs)],
    ["T-b: discharge diode of a dock shorted or stuck on", "night, rail dead, port on; continuous",
     "read the port current", "0 A in the charge direction (the rail is dead and the discharge diodes block)",
     "current into the wing = another pack is charging it", "charge-direction current > %.2f A for 2 s" % I_NIGHT,
     "zero error %.0f mA (amplifier 40, half an effective ADC step 32, pad 10: `port_switch.md` section 2): the threshold is %.1f x that" % (E_D0 * 1000, I_NIGHT / E_D0)],
    ["T-c: any charge diode shorted or stuck on", "night, 60 s after power-good goes away; continuous",
     "read CHG_BUS on U103; if high, open each stage / port in turn and watch the same reading",
     "rail bled to 0 V in about 16 s (`pack_isolation_a2.md` 5.2); leakage of four blocking FETs lifts it at most %.2f V at 25 C maxima" % LIFT25,
     "rail = that pack's node; it falls by %.0f %% or more when the culprit's port is opened and by %.0f %% when it is an A stage (one instrument, no calibration)" % (FALL_DOCK * 100, FALL_A * 100),
     "CHG_BUS > 0.85 x highest pack node, then a fall of more than 8 %",
     "at the FET's 125 C leakage maximum (250 uA each) the lift is not bounded on paper: nothing on file between 25 and 125 C"],
    ["T-d: charge diode on its body diode (open gate drive, H6)", "day, that pack taking more than 1 A",
     "CHG_BUS (U103) minus the pack node (ADC; docks: port voltage plus current x path)",
     "at most %.0f mV at 3.45 A (%.0f mV at 8.44 A)" % (DC_OK * 1000, DC_OK8 * 1000), "at least %.2f V (1 A, junction at 175 C, 1.8 mV/K)" % VF_HOT_MIN,
     "difference > %.2f V" % T_V,
     "**%s on the worst-case sum**: error %.0f mV (root-sum-square %.0f mV), margins %+.0f / %+.0f mV. Needs one production calibration of each ADC channel; two terms are ASSUMED (table below)" % (V_OK, E_V * 1000, E_RSS * 1000, m_lo * 1000, m_hi * 1000)],
    ["T-e: both discharge diodes of a pack on their body diodes", "loads on, more than 1 A from the bank",
     "highest pack node minus BAT_BANK", "at most %.0f mV (one FET of the pair carrying 10 A, `pack_isolation_a2.md` 2.2)" % (DD_OK * 1000), "at least %.2f V" % VF_HOT_MIN,
     "difference > %.2f V" % T_V, "**%s on the worst-case sum**: margins %+.0f / %+.0f mV (%+.0f mV on the root-sum-square)" % (V_DD_OK, m_dd_lo * 1000, m_hi * 1000, m_rss * 1000)],
])
B("")
B("Error of a pack-node reading (ADC) against a rail reading (INA228) at %.1f V, after one calibration of each ADC channel against the INA228 at the production test:" % V_REF)
B("")
S3 += table(["Term", "Size", "Basis"], [[t[0], "%.2f %% = %.0f mV" % (t[1] * 100, t[1] * V_REF * 1000), t[2]] for t in TERMS]
            + [["half an effective ADC step at ENOB 9, at the pack", "%.0f mV" % (ADC["enob_half_lsb_frac"] * 3.3 * RATIO * 1000), "`rp2350b.md` 3.1"],
               ["INA228 bus offset", "%.1f mV" % (INA["vbus_off"] * 1000), "`ina228.md` p.5"],
               ["**Sum, worst case / root-sum-square**", "**%.0f mV / %.0f mV**" % (E_V * 1000, E_RSS * 1000), ""]])
B("")
B("### 3.3 What firmware does when a test fails")
B("")
B("- **A pack (T-a, T-c, T-d, T-e):** hold An_OFF high: that stage is open, the pack is offline, and the fault can no longer carry current between packs. Only if another pack is connected; the last pack is never switched off. The 2.2 k test load stays on the faulty node while the line is high: %.0f mW in a healthy case, %.0f mW across a shorted diode (%.0f %% of 0.25 W; %.0f mW at the 26 V clamp, surge only). Raise the alarm to the Pi and in the log." % (P_T_OK * 1000, P_T_SH * 1000, P_T_SH / 0.25 * 100, P_T_CL * 1000))
B("- **Dock (T-b, T-c, T-d, T-e):** open the port (existing latch). Alarm.")
B("- T-d with no other pack to fall back on: charge current register down to 1.0 A (section 6) instead of taking the pack offline.")
B("- The guarantee after a detected fault: three packs, isolated again. Between the fault and the next test: not isolated (next line).")
B("")
B("### 3.4 What stays undetected")
B("")
B("1. **Everything, with firmware down.** Detection is firmware. The hardware guarantee is still one part deep.")
B("2. **The time until the next test.** T-a runs at night: a discharge diode that shorts at 09:00 joins that A pack to the bank until dark. The current is limited by the pack protections (7 A) and the fuses only. T-b and T-c are continuous at night, T-d and T-e whenever current flows.")
B("3. **Leak paths, not shorts.** T-a sees a path under about %.2f to %.2f kohm (pack absent / pack at the bank's voltage). A path above that passes up to %.0f mA at the largest pack difference [calc: %.1f V / %.2f kohm]. T-b sees %.2f A and more." % (RL_ABS / 1000, RL_EQ / 1000, I_UNDET * 1000, V_FULL - V_CUT, RL_ABS / 1000, I_NIGHT + E_D0))
B("4. A fault on the only connected pack (no test is run; no other pack to charge).")
B("5. One open gate drive in a discharge pair (the other FET carries it at 61 to 103 mV: by design, found by production test T13 only).")
B("6. A shorted discharge diode on a pack that is the highest one: harmless while it is the highest; T-a still finds it that night.")
B("")
B("### 3.5 New ways to fail that this circuit adds (single parts)")
B("")
B("- An_OFF stuck high (firmware fault, pin fault): a healthy A pack is offline and its node carries %.1f mA. Both lines high with no dock: the board browns out, the MCU resets, the pull-downs release both stages." % (V_FULL * f_nom / R_TEST * 1000))
B("- Q351 / Q361 shorted drain to source: %.1f mA from that pack for good (%.0f mAh a day), not visible to any instrument: the INA228 does not see pack-node currents. Listed as accepted risk, not closed." % (V_FULL / R_TEST * 1000, V_FULL / R_TEST * 24 * 1000))
B("- R355 / R365 or the test FET open: T-a reads a healthy node as shorted (alarm, pack taken offline for no reason). Fail-safe for isolation, not for availability.")
B("- U351 inputs shorted together: the two A packs are joined through 4 Mohm: %.1f uA at the largest difference, under the FET's own 10 uA leakage maximum [calc]." % BUF_COUPLE)
B("- U301 / U321 pin 7 leaves GND: OV now sits on 100 k to GND. OV leakage 110 nA maximum (`lm74502.md` p.6) gives 11 mV. What OV does with VS negative (reversed pack) is inside its rating at 0 to 3.3 V (p.4); what current it then draws is NOT ON FILE: the 100 k series part limits it to 0.15 mA [calc].")
B("")
B("### 3.6 Count, area, open items, alternatives")
B("")
B("- **%d parts, all fitted, %.0f mm2 of courtyard.** MCU pins: 2 ADC + 2 digital. Idle: section 8.2." % (TAL["H3"][0], TAL["H3"][2]))
B("- Left open: the production calibration step and its storage; RP2350 ADC drift (not on file); the test's effect on a pack that is the only source of the always-on rail at that moment (never test the last pack: firmware rule, no hardware interlock); the owner's answer to \"must it hold with one failed part\" (section 9); R23 has to learn that An_OV and An_TST are not paths.")
B("- Rejected, 1: two FETs in series in every diode position (true single-fault tolerance for shorts): 12 more FETs, 12 more controllers and their 12 pump capacitors: %d parts and %.0f mm2 of courtyard at least, twice the conduction loss," % (36, 12 * SER_A) + " and it makes the open-gate case (H6) twice as likely. Not asked for (D-028 item 3a).")
B("- Rejected, 2: the two ADC pins alone, no stage-off line (10 parts fewer). Static voltages do not separate a short from a healthy pack: a healthy pack that conducts sits 13 to 103 mV above the bank, and a shorted one sits at the bank; a healthy idle pack can sit anywhere below. Without opening the stage there is no reading only a short can produce, and after an alarm firmware could do nothing about an A pack.")
B("")

# =================================================================== section 4: H4
S4 = []
B = S4.append


def ichg(rk):
    return (BQ["kichg"][0] / rk / 1.01, BQ["kichg"][1] / rk, BQ["kichg"][2] / rk / 0.99)


I_165, I_226, I_301 = ichg(16.5), ichg(22.6), ichg(30.1)
I_8A = ichg(1.0 / (1.0 / 16.5 + 1.0 / 10.0))
check("H4: 16.5 k gives the 3.18 A worst case and the 8 A state 8.44 A, as the review quotes", abs(I_165[2] - 3.183) < 0.005 and abs(I_8A[2] - 8.436) < 0.01, "%.3f A, %.3f A" % (I_165[2], I_8A[2]))
check("H4: 22.6 k keeps the no-firmware current under one LF-H's maximum charge with the pin at the top of tolerance", I_226[2] < I_MAX, "%.2f A" % I_226[2])
e_d = lambda i: PORT_I["zero"] + PORT_I["gain"] * i + PORT_I["enob9"] / 2 + PORT_I["pad"]
B_PACK = I_STD
I_SET_MAX = 3 * B_PACK
DOCK_WORST = B_PACK + e_d(B_PACK)
A_WORST = B_PACK + BQ["ichg_acc"][0] * I_SET_MAX + 2 * e_d(B_PACK)
check("H4 rule: worst current into one pack under the limiter stays under the 3.45 A maximum", max(DOCK_WORST, A_WORST) < I_MAX, "dock %.2f A, A side %.2f A" % (DOCK_WORST, A_WORST))
EXPO_AH = I_SET_MAX * BQ["wd_s"] / 3600.0
B("## 4. H4: no hardware limit on charge current per pack")
B("")
B("### 4.1 The pack's limit: what is on file")
B("")
S4 += table(["Figure", "Value", "Source", "Status"], [
    ["LF-H1P6S4R2WRH-V1 charge current", "%.2f A standard, %.2f A maximum" % (I_STD, I_MAX), "`DECISIONS.md` D-018 (record of the vendor page by the enclosure session)", "**UNVERIFIED: no pack datasheet in `state/datasheets/` or `refs/datasheets/`**"],
    ["LF-H charge over-current protection (threshold, delay)", "-", "searched `state/`, `refs/`; `two_pack_a.md` section 0 lists it NOT FOUND", "**NOT ON FILE**"],
    ["LF-H discharge protection", "7 A + 7 A polyswitch", "D-018", "UNVERIFIED, vendor page"],
    ["PR-CU-R567 (the earlier battery A, still named in `B03_hub.yaml`)", "1.32 A standard, 3.3 A maximum", "D-018", "UNVERIFIED; superseded by D-021 / D-028 (two LF-H in A)"],
])
B("")
B("### 4.2 Why the present arrangement fails, in numbers [calc]")
B("")
S4 += table(["State", "ICHG pin resistor", "Current, min / nominal / max (KICHG 48 / 50 / 52 A kohm, 1 % part; `bq25756.md` 5.2, p.8, p.24)", "Into one LF-H (the lowest pack takes all of it)"], [
    ["default today", "R114 16.5 k", "%.2f / %.2f / %.2f A" % I_165, "%.0f %% of the maximum, %.1f x standard" % (I_165[2] / I_MAX * 100, I_165[2] / I_STD)],
    ["8 A state today (CHG_ICHG_HI high)", "16.5 k parallel 10 k", "%.2f / %.2f / %.2f A" % I_8A, "**%.1f x the maximum**; entered by one GPIO, or by the E9 pad leak on a blank A2-stepping MCU (0.56 V on a 0.5 V gate)" % (I_8A[2] / I_MAX)],
    ["proposed default", "R114 22.6 k", "%.2f / %.2f / %.2f A" % I_226, "%.0f %% of the maximum, %.2f x standard" % (I_226[2] / I_MAX * 100, I_226[2] / I_STD)],
    ["lower default (H6 column)", "R114 30.1 k", "%.2f / %.2f / %.2f A" % I_301, "%.0f %% of the maximum, %.2f x standard" % (I_301[2] / I_MAX * 100, I_301[2] / I_STD)],
])
B("")
B("### 4.3 Recommended change: the pin sets one pack's standard rate; anything higher is a register state that the charger's own watchdog ends")
B("")
B("```yaml")
B("# B01, H4: value and fitted state only; no part added")
B("  R114: value \"16.5k 1%% 0603\" -> \"22.6k 1%% 0603\"   # ICHG pin: %.2f / %.2f / %.2f A (charger_bq25756.md 7.4 recommends the same value)" % I_226)
B("  Q106, R115, R116: dnp: true   # the GPIO-switched second ICHG resistor is not fitted. CHG_ICHG_HI (GPIO14) keeps its footprints and is driven low")
B("```")
B("")
B("The rule, with numbers:")
B("")
B("1. **Hardware default, no firmware: %.2f A maximum** whichever pack takes it: under one LF-H's %.2f A by %.0f %%." % (I_226[2], I_MAX, (1 - I_226[2] / I_MAX) * 100))
B("2. **More than that only by register:** firmware clears EN_ICHG_PIN (REG0x18 bit 7) and writes ICHG_REG (REG0x02, 50 mA steps). Both are reset by the charger's watchdog (40 s at power-up, `bq25756.md` section 6, p.39, p.42, p.44): if firmware stops kicking it, the pin limit is back within %.0f s. No GPIO holds the high state, so no stuck pin and no pad leak can." % BQ["wd_s"])
B("3. **When the register state may be entered:** watchdog enabled and kicked at least every 10 s; U103 and both port current readings valid; no isolation alarm; every pack that is taking charge inside 0 to 45 C.")
B("4. **What firmware regulates:** the largest per-pack figure, to the standard rate %.2f A. Per-pack figures: dock 1, dock 2 (port sense), and the A side as one figure = U103 current minus the two docks (the split between A1 and A2 cannot be measured: both are treated as one pack). ICHG_REG goes up one step while all three are under %.2f A and down by the excess at once when one is over. Ceiling %.2f A (three figures at the standard rate)." % (B_PACK, B_PACK, I_SET_MAX))
B("5. **Worst case into one pack while the loop is settled** [calc]: a dock %.2f A (port sense error %.0f mA at that current: `port_switch.md` section 2); an A pack %.2f A (the whole A-side figure in one pack, plus 5 %% of the setting (p.8) and both port errors). Both under %.2f A." % (DOCK_WORST, e_d(B_PACK) * 1000, A_WORST, I_MAX))
B("6. **Worst case while it is not:** a pack drops out and the setting goes into the one that is left: up to %.2f A for one loop period (1 s); if firmware dies at that moment, for %.0f s: %.3f Ah, %.1f %% of a 4.5 Ah pack, then the pin limit. Whether the pack's own protection objects is NOT ON FILE." % (I_SET_MAX, BQ["wd_s"], EXPO_AH, EXPO_AH / 4.5 * 100))
B("")
B("- Parts: none added, %d fewer fitted. Area: none." % H4_UNFIT)
B("- Left open: there is still **no hardware limit per pack**: a firmware defect that writes a large ICHG_REG while kicking the watchdog is bounded only by the panel's power and the 7 A input limit. The LF-H datasheet (charge protection threshold). FWH-002 (\"charge current writable per number of connected packs\") no longer describes the rule and cannot be reworded here: for the owner. The two A packs share one figure, so two low A packs charge at %.2f A each." % (B_PACK / 2))
B("- Rejected: keep the GPIO-switched 8 A state with a stiffer pull-down (2.2 k: %.2f V at the pad leak, under the 0.33 V gate threshold at 85 C). It removes the blank-MCU case but a pin left high by hung firmware still means %.1f A into one pack with no time limit, until the MCU's own watchdog acts. Also rejected: a current limiter per pack in hardware (four more sense and control stages: not sized, far outside the board)." % (E9_LEAK * 2.2e3, I_8A[2]))
B("")

# =================================================================== section 5: H5
S5 = []
B = S5.append
F_COLD, F_HOT = (RS_MID + RS_BOT) / (RS_TOP + RS_MID + RS_BOT), RS_BOT / (RS_TOP + RS_MID + RS_BOT)
SLOPE = (37.9e-3 / 4.8, 35.3e-3 / 4.8)       # fraction of REGN per C at the cold and hot thresholds (two_pack_a.md 4.2: 37.9 / 35.3 mV per C at REGN 4.8 V)
CMP_ERR = 15.5e-3                             # V, comparator offset + half hysteresis (two_pack_a.md 4.2, from tlv7022.md p.8)
check("two_pack_a.md still carries the slopes and the comparator figure used here", "37.9 mV per C" in rd("state/calcs/two_pack_a.md") and "35.3 mV per C" in rd("state/calcs/two_pack_a.md") and "+/-15.5 mV" in rd("state/calcs/two_pack_a.md"))


def string_tol(which):
    worst = 0.0
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1):
                t, m, bo = RS_TOP * (1 + a * 0.001), RS_MID * (1 + b * 0.001), RS_BOT * (1 + c * 0.001)
                f = (m + bo) / (t + m + bo) if which == "c" else bo / (t + m + bo)
                worst = max(worst, abs(f - (F_COLD if which == "c" else F_HOT)))
    return worst


ERR_C_DEG = (abs(F_COLD - BQ["t1"]) + string_tol("c")) / SLOPE[0] + CMP_ERR / BQ["regn"][0] / SLOPE[0]
ERR_H_DEG = (abs(F_HOT - BQ["t5"]) + string_tol("h")) / SLOPE[1] + CMP_ERR / BQ["regn"][0] / SLOPE[1]
I_STRING = BQ["regn"][2] / ((RS_TOP + RS_MID + RS_BOT) * 1e3) * 1e6
I_SINK = BQ["regn"][2] / 9.09e3 * 1e3
TS_LOW = 0.35 / BQ["regn"][0]
I_REGN_ADD = I_STRING / 1000 + BQ["regn"][2] / 9.09e3 * 1e3 + 0.02
check("H5: the string taps are within 1 C of the charger's own thresholds, tolerances and comparator included", max(ERR_C_DEG, ERR_H_DEG) < 1.0, "cold %.2f C, hot %.2f C" % (ERR_C_DEG, ERR_H_DEG))
check("H5: TS held low by the comparator is under the hot fraction", TS_LOW < BQ["t5"], "%.0f %% against %.1f %%" % (TS_LOW * 100, BQ["t5"] * 100))
check("B01 still has the TS divider this copies (R119 9.09k, R120 226k)", value_of(B01, "R119").startswith("9.09k") and value_of(B01, "R120").startswith("226k"))
B("## 5. H5: one NTC gates four packs; the second A pack has no temperature input")
B("")
B("### 5.1 What the charger offers")
B("")
B("- One TS input (`bq25756.md` 5.7, p.26, concern 8). Outside its cold and hot fractions of REGN (%.2f %% and %.3f %%) charging is suspended: for every pack, because there is one charger." % (BQ["t1"] * 100, BQ["t5"] * 100))
B("- Switching a charge diode off does not stop charge into that pack: with EN low the current goes through the body diode (`lm74700-q1.md` section 6, p.15). So a per-pack hardware cut-off is either the pack's stage / port (which also takes it off the loads) or the charger for everybody.")
B("- With no firmware only A1 and A2 are charged (the ports are off). So those two need hardware; the docks can rest on firmware, which already reads their NTCs (ADS1115 U465, `wing_ntc.md`).")
B("")
B("### 5.2 Recommended change: A2's NTC on a window comparator that pulls TS low (the H3 option of `two_pack_a.md` 4.2, now with references)")
B("")
B("```yaml")
S5 += frag("H5", "B01")
B("```")
B("")
B("- A2's NTC gets its own copy of the TS divider (R144 / R145 = the R119 / R120 values) from REGN. A three-resistor string from REGN makes the charger's own two fractions: %.3g k / %.3g k / %.3g k (E96, 0.1 %%) gives %.2f %% and %.2f %% against %.2f %% and %.3f %% [calc: best of the E96 triples searched by the script]." % (RS_TOP, RS_MID, RS_BOT, F_COLD * 100, F_HOT * 100, BQ["t1"] * 100, BQ["t5"] * 100))
B("- Channel A (pins 1, 2, 3): output low when the A2 node is above the cold tap. Channel B (pins 5, 6, 7): output low when it is below the hot tap. Either low output holds CHG_TS at 0.35 V or less (%.2f mA through R119; `tlv7022.md` p.8), %.0f %% of REGN: under the hot fraction, so the charger suspends, as for a hot pack A1." % (I_SINK, TS_LOW * 100))
B("- Threshold error against A1's own channel [calc]: cold %.2f C, hot %.2f C (string value and 0.1 %% tolerance, comparator offset and half its hysteresis), on top of the NTC's own tolerance (part still not chosen, `B01_charger.yaml` J101 note)." % (ERR_C_DEG, ERR_H_DEG))
B("- Everything is a ratio of REGN and is supplied from REGN, which is off without PV (p.21): **nothing at night.** By day %.2f mA more from REGN (string %.0f uA, the second divider, the comparator) against its 70 mA limit (p.11). TI's FAQ advises against powering \"an external device\" from REGN (`refs/web/ti_e2e/1357460.txt`); this is the kind of load the TS divider already is, and it is stated here for the reviewer." % (I_REGN_ADD, I_STRING))
B("")
B("How each pack's temperature is honoured after this:")
B("")
S5 += table(["Pack", "Sensor", "Stops charge by", "With no firmware"], [
    ["A1", "NTC on J101, TS pin (existing)", "the charger (hardware): all four packs stop", "**yes**"],
    ["A2", "NTC on J102, U102 (new)", "the charger (hardware), through TS: all four stop", "**yes**"],
    ["dock 1, dock 2", "NTC on J402 / J432, ADS1115 (existing)", "firmware: opens that port, or holds CE high if it is the only pack that needs charge", "not charged at all with no firmware (ports off); a port left on by a hung MCU is charged unread: open, below"],
])
B("")
B("- **\"The panels charge all four packs\" then has a temperature condition: with firmware down, one A pack outside 0 to 45 C stops charging for all.** With firmware, a dock outside the window is taken off and the rest go on.")
B("- An open NTC lead reads cold: A1's or A2's broken or unplugged lead stops all charging. An A pack fitted without its NTC plugged in does the same. R151 (as R140) is the bench stand-in.")
B("- Temperatures as numbers: A1 from the charger's TS reading (REG0x37, `bq25756.md` 5.11); A2 not as a number (TS status only). The spare ADS1115 input AIN2 is the place for it if wanted (8 more parts, `two_pack_a.md` 4.2 option H1).")
B("")
B("- **%d placements, %d fitted, %.0f mm2 of courtyard** (header %s, comparator %s)." % (TAL["H5"][0], TAL["H5"][1], TAL["H5"][2], CRT_TXT["gh2"], CRT_TXT["cmp"]))
B("- Left open: that TS held near 0 V only suspends (the datasheet says so for a hot pack, not for a pin pulled low: bench, as `two_pack_a.md` 4.2 notes); that REGN stays up while charging is suspended by TS (implied, since the TS divider is fed from it; `bq25756.md` 5.9 says REGN needs \"charging enabled\": bench); the lead protection of both A NTC inputs (R141 / R149 are links until the owner rules, `ts_lead_protection.md`: with the lead on a pack terminal the comparator inputs see up to 14.6 V against a 7 V rating, as the TS pin does against 6 V); a hung MCU with a port on; a sensor that has come off its pack reads air (no circuit sees that).")
B("- Rejected: A2's NTC on a freed ADC pin (GPIO46 or 47, with the `wing_ntc.md` network: 8 parts, as option H1 of `two_pack_a.md` 4.2). Firmware only, and A2 is one of the two packs that are charged with no firmware. The two ADC pins are also the only ones, and H3 needs them. Also rejected: both A NTCs joined on TS (`two_pack_a.md` 4.2: a pack at 25 C hides the other up to 85 C).")
B("")

# =================================================================== section 6: H6
S6 = []
B = S6.append
ROWS6 = [("default today, R114 16.5 k", I_165[2]), ("proposed default, R114 22.6 k", I_226[2]), ("lower default, R114 30.1 k", I_301[2]),
         ("limiter, A side worst case (4.3 item 5)", A_WORST), ("limiter, a dock worst case", DOCK_WORST), ("after detection: register at 1.0 A", 1.0 * (1 + BQ["ichg_acc"][0])),
         ("register ceiling into one pack (up to %.0f s)" % BQ["wd_s"], I_SET_MAX)]


def verdict(t):
    return "**over the maximum**" if t > FET["tjmax"] else ("over the 20 C rule" if t > FET["tjmax"] - 20 else "inside")


TJ6 = {}
r6 = []
for name, i in ROWS6:
    a = tj_bd(i, K_VF[1])[0]
    b_ = tj_bd(i, K_VF[0])[0]
    c = tj_bd(i, K_VF[1], VF_MAX_ADD)[0]
    d = tj_bd(i, K_VF[0], VF_MAX_ADD)[0]
    TJ6[name] = (a, b_, c, d)
    r6.append([name, "%.2f A" % i, "%.0f to %.0f C: %s" % (a, b_, verdict(max(a, b_))), "%.0f to %.0f C: %s" % (c, d, verdict(max(c, d)))])
I155 = (i_at(155.0, K_VF[0]), i_at(155.0, K_VF[1]))
I175M = (i_at(175.0, K_VF[0], VF_MAX_ADD), i_at(175.0, K_VF[1], VF_MAX_ADD))
I155M = (i_at(155.0, K_VF[0], VF_MAX_ADD), i_at(155.0, K_VF[1], VF_MAX_ADD))
check("H6: this model reproduces the a2 figures for 3.18 A (164 to 182 C) and 2.32 A (143 to 154 C)",
      abs(TJ6["default today, R114 16.5 k"][0] - 164) < 1.5 and abs(TJ6["default today, R114 16.5 k"][1] - 182) < 1.5 and abs(TJ6["proposed default, R114 22.6 k"][0] - 143) < 1.5 and abs(TJ6["proposed default, R114 22.6 k"][1] - 154) < 1.5,
      str([round(x) for x in TJ6["default today, R114 16.5 k"][:2] + TJ6["proposed default, R114 22.6 k"][:2]]))
check("H6: with 22.6 k the body diode of a charge FET stays under the 20 C rule on the typical curve with no firmware", max(TJ6["proposed default, R114 22.6 k"][:2]) < FET["tjmax"] - 20)
SCH_LEAK = D107_LEAK
B("## 6. H6: an open gate drive at a charge diode puts its body diode at 176 to 216 C at the default current")
B("")
B("### 6.1 Junction temperature of the body diode [calc]")
B("")
B("Model of `pack_isolation_a2.md` 2.1 (typical curve 0.70 V at 1 A, 0.79 V at 10 A; 1.0 to 1.8 mV/K; 60 K/W ASSUMED; 70 C air; 175 C maximum, project rule 155 C). Second column: the same with %.1f V added, the difference between the only maximum on file (1.2 V at 35 A, p.2) and its typical: the reviewer's method. It is a bound, not a datasheet figure at these currents." % VF_MAX_ADD)
B("")
S6 += table(["Case", "Current in the one body diode", "Typical curve", "Typical + %.1f V" % VF_MAX_ADD], r6)
B("")
B("- Under 155 C up to %.1f to %.1f A on the typical curve; with %.1f V added, under 175 C up to %.1f to %.1f A and under 155 C up to %.1f to %.1f A." % (I155[0], I155[1], VF_MAX_ADD, I175M[0], I175M[1], I155M[0], I155M[1]))
B("")
B("### 6.2 Recommended measure: lower the current the fault can see, then detect it. No part added")
B("")
B("1. **No firmware:** R114 22.6 k (section 4). The body diode is at %.0f to %.0f C on the typical curve, inside the 20 C rule; on the bound column %.0f to %.0f C. With 16.5 k today: %.0f to %.0f C typical." % (TJ6["proposed default, R114 22.6 k"][0], TJ6["proposed default, R114 22.6 k"][1], TJ6["proposed default, R114 22.6 k"][2], TJ6["proposed default, R114 22.6 k"][3], TJ6["default today, R114 16.5 k"][0], TJ6["default today, R114 16.5 k"][1]))
B("2. **Firmware:** test T-d of section 3 (rail minus pack node above %.2f V while that pack takes more than 1 A). Then: that pack offline (stage or port), or the register at 1.0 A if it is the only pack: %.0f to %.0f C typical." % (T_V, TJ6["after detection: register at 1.0 A"][0], TJ6["after detection: register at 1.0 A"][1]))
B("   Until T-d has acted the limiter of section 4 allows up to %.2f A into one A pack: %.0f to %.0f C typical, over the 20 C rule and under the maximum. T-d is checked every loop period while current flows." % (A_WORST, TJ6["limiter, A side worst case (4.3 item 5)"][0], TJ6["limiter, A side worst case (4.3 item 5)"][1]))
B("3. **Every board, before it ships:** test T13 (`pack_isolation_a2.md` 2.2): each controller switched off at its EN pad under current, thermocouple on the FET.")
B("")
B("- Left open: **60 K/W is ASSUMED: every figure here moves with it** (bench step 8 of `pack_isolation_a2.md` 5.3). With firmware down the fault is not detected; it is then bounded by the 22.6 k default only. On the bound column the 22.6 k default is not shown under 175 C: 30.1 k (%.2f A maximum) would be, at %.0f %% less charge power with no firmware. That choice is in section 9." % (I_301[2], (1 - I_301[1] / I_226[1]) * 100))
B("- Rejected, 1: a Schottky across each charge FET (FSV12100V, on file). Its reverse leakage is a path from a pack to the dead rail and through the other charge diodes into lower packs: %.1f uA at 25 C, %.0f uA at 75 C, typical (`fsv12100v.md` [curve]): four of them put up to a milliamp of pack-to-pack current behind the guarantee. And no forward drop under 12 A is on file to show that it, not the body diode, takes the current." % (SCH_LEAK[0], SCH_LEAK[1]))
B("- Rejected, 2: a second charge FET and controller per pack (20 parts, 275 mm2, `pack_isolation_a2.md` 2.2 option M3). It covers the open gate drive with no firmware, and doubles the number of charge FETs that can short. If the owner wants the no-firmware case closed in hardware, this is the way (section 9).")
B("")

# =================================================================== section 7 (M1)
S7 = []
B = S7.append
P_LINK = 8.44 ** 2 * 1e-3
I_OFF = 1e-6 / 1e-3 * 1000.0     # mA: 1 uV on 1 mohm
B("## 7. M1: the INA228 no longer sees charge current (SNS-001, INT-002)")
B("")
B("### 7.1 What the two requirements need")
B("")
B("- SNS-001: \"INA228 measures net battery current with Kelvin shunt connections.\" INT-002: \"... every amp in or out passes through the INA228 shunt.\" (`requirements.json`, section 9 seed.) Their purpose: one trusted figure for what the bank has gained and lost (state of charge, energy logs).")
B("- V4 puts charge and discharge on two rails on purpose (D-026): charge enters on CHG_BUS, loads leave on BAT_BANK. **No single shunt can carry both.** R501 / U501 see the loads only, never a negative current (`pack_isolation_a2.md` 1.1).")
B("")
B("### 7.2 Recommended change: a second INA228 across the charger output link JP101")
B("")
B("```yaml")
S7 += frag("M1", "B01")
B("# nc: U103.3 (ALERT): \"Can be left floating if unused\" (ina228.md pin table, p.39); firmware polls")
B("```")
B("")
B("- JP101 already is a CSS2H-2512R-1L00F 1 mohm 1 %% strip with Kelvin tabs (`B01_charger.yaml`: \"sense tabs not used\"), and every amp from the charger to the packs passes it: %.0f mW at 8.44 A. No power part is added." % (P_LINK * 1000))
B("- Net bank current = U103 (in) minus U501 (out), both INA228 on the same 1 mohm part type: offset %.0f mA each (1 uV maximum, `ina228.md` p.5), gain 0.05 %% plus the strip's 1 %%." % I_OFF)
B("- U103's bus pin gives CHG_BUS to 0.05 % + 2.5 mV: the rail reading that tests T-c and T-d of section 3 and the bench items of section 2 use. Address 0x41 (A0 to VS, Table 7-2 p.19): free on bus A (`i2c_map.md`).")
B("- Not seen by either shunt: an external charger on TP112 (it lands after JP101, by design of REL-006 / REL-007); the housekeeping currents on the pack nodes (microamps, and the test load of section 3 while it is on); the split between A1 and A2.")
B("- Firmware puts U103 in shutdown at night (%.1f / %.0f uA, p.6). At power-up it runs continuously like U501 (%.0f uA typical) until firmware says otherwise: with a blank MCU that is on the 3.3 V rail all night." % (INA["ishdn"][0], INA["ishdn"][1], INA["iq"][0]))
B("- The reversed-pack exception of `pack_isolation_a2.md` 3.4 grows by one part: U103's inputs and bus pin are on CHG_BUS (limit -0.3 V, `ina228.md` section 3) behind 10 ohm, like the charger's SRN.")
B("")
B("- **%d parts, all fitted, %.0f mm2 of courtyard.** No MCU pin." % (TAL["M1"][0], TAL["M1"][2]))
B("- Left open: the two requirement texts say \"the INA228 shunt\", singular; whether two instruments meet them is the owner's ruling, not a rewording here (hard rule 2). State of charge per A pack is still not measurable. INT-005 (\"one field-replaceable fuse on the main battery path\") is the same kind of question and is not touched here.")
B("- Rejected: the charger's own IBAT reading (REG0x2F, 2 mA step) with no part added. Its accuracy is not in the datasheet (`bq25756.md` 5.11), it is \"only valid for DC states\" (p.30), and with MPPT on the ADC is under the device's control (p.45). Kept as a cross-check of U103.")
B("")

# =================================================================== section 8: summary
S8 = []
B = S8.append
m_idle = re.findall(r"^\| V4 \| ([AB])\. [^|]*\| [^|]*\| (\d+) \| (\d+)", A2MD, re.M)
check("a2 idle rows for V4 found (typ / worst, cases A and B)", len(m_idle) == 2 and m_idle[0][0] == "A", str(m_idle))
BASE = {k: (float(t), float(w)) for k, t, w in m_idle}
# added idle current at the battery, uA
ID = []
ID.append(("H1: dock pack node kept alive through the bypass, port OFF, live wing (per dock, x 2)", 2 * PKLOAD_TYP, 2 * PKLOAD_MAX, 2 * DIV_ONLY, 2 * DIV_ONLY))
ID.append(("H3: two pack-node dividers", 2 * 12.8 / (2 * R_DT + R_DB) * 1e6, 2 * I_DIV, 2 * 12.8 / (2 * R_DT + R_DB) * 1e6, 2 * I_DIV))
ID.append(("H3: buffer U351 on the 3.3 V rail (2 x 0.32 / 0.65 uA)", 2 * BUF["iq"][0] * TO_BAT[0], 2 * BUF["iq"][1] * TO_BAT[1], 2 * BUF["iq"][0] * TO_BAT[0], 2 * BUF["iq"][1] * TO_BAT[1]))
ID.append(("H3: test FETs off, leakage into the pack nodes (1 uA max at 60 V, 25 C; typical not on file)", 0.0, 2 * NX["idss"], 0.0, 2 * NX["idss"]))
ID.append(("H5: comparator, string, second divider (on REGN: off without PV)", 0.0, 0.0, 0.0, 0.0))
ID.append(("M1: U103 in shutdown on the 3.3 V rail (2.8 / 5 uA)", INA["ishdn"][0] * TO_BAT[0], INA["ishdn"][1] * TO_BAT[1], INA["ishdn"][0] * TO_BAT[0], INA["ishdn"][1] * TO_BAT[1]))
ADD = tuple(sum(x[i] for x in ID) for i in range(1, 5))
NEW = {"A": (BASE["A"][0] + ADD[0], BASE["A"][1] + ADD[1]), "B": (BASE["B"][0] + ADD[2], BASE["B"][1] + ADD[3])}
U103_BLANK = (INA["iq"][0] * TO_BAT[0], INA["iq"][1] * TO_BAT[1])
PINS_USED = ["GPIO46 / ADC6 (pin 57): PK_A1_VSENSE", "GPIO47 / ADC7 (pin 58): PK_A2_VSENSE", "GPIO27 (pin 28): A1_OFF", "GPIO28 (pin 36): A2_OFF"]
B("## 8. Summary")
B("")
B("### 8.1 The recommended set")
B("")
ONE = {"H1": "recovery bypass per dock, copy of the A stage's (Q303 / R303)", "H2": "no bulk, no pre-load; probe pad; five register writes at every dawn; level A stays the repair",
       "H3": "pack-node sense on ADC6 / ADC7 and a stage-off + test-load line per A pack", "H4": "R114 22.6 k; GPIO-switched 8 A state not fitted; higher current by register under the charger's watchdog",
       "H5": "A2 NTC on a window comparator that pulls TS low", "H6": "22.6 k default + test T-d + production test; no part", "M1": "second INA228 across JP101"}
S8 += table(["Finding", "Recommended change", "Placements", "Fitted", "Courtyard, mm2", "MCU pins"],
            [[f, ONE[f], TAL[f][0], ("%d" % TAL[f][1]) if f != "H4" else "-%d (Q106, R115, R116 become footprints)" % H4_UNFIT, "%.0f" % TAL[f][2], {"H3": "2 ADC + 2 digital"}.get(f, "0")] for f in FIND]
            + [["**Total**", "", "**%d**" % TOT[0], "**%d added, %d removed**" % (TOT[1], H4_UNFIT), "**%.0f** (x %.2f = %.0f, %.1f %% of %.0f mm2; x %.1f = %.0f, %.1f %%)" % (TOT[2], PLACE[0], TOT[2] * PLACE[0], TOT[2] * PLACE[0] / ENVELOPE * 100, ENVELOPE, PLACE[1], TOT[2] * PLACE[1], TOT[2] * PLACE[1] / ENVELOPE * 100), "**4 of the 6 freed**"]])
B("")
B("- Courtyards from `state/footprints.md`; the two multipliers are those of `pack_isolation_a2.md` 1.6. **Sums and multipliers, not a layout: no module was packed.** On top of the 94 placements and 1334 mm2 of the V4 isolation list, on a floorplan that does not pass.")
B("- MCU pins: " + "; ".join(PINS_USED) + ". Still spare: GPIO29, GPIO32 (and GPIO24, GPIO25, held for the boost under D-026 item 1). GPIO14 (CHG_ICHG_HI) loses its job.")
B("- I2C: one new device on bus A, 0x41.")
B("- New BOM lines: none. Every part number is already in a block file (checked by the script); BZT52C5V1 (D108, not fitted) has no LCSC number yet, as D105.")
B("")
B("### 8.2 Idle current added, against the 1 mA requirement (PWR-010) [calc]")
B("")
S8 += table(["Item", "Case A (ports off): typ, uA", "worst, uA", "Case B (ports on): typ, uA", "worst, uA"], [[x[0]] + ["%.1f" % v for v in x[1:]] for x in ID]
            + [["**Added**"] + ["**%.1f**" % v for v in ADD],
               ["V4 before (`pack_isolation_a2.md` 6.1)", "%.0f" % BASE["A"][0], "%.0f" % BASE["A"][1], "%.0f" % BASE["B"][0], "%.0f" % BASE["B"][1]],
               ["**V4 with this set**", "**%.0f**" % NEW["A"][0], "**%.0f: %s**" % (NEW["A"][1], "OVER" if NEW["A"][1] > 1000 else "inside"), "**%.0f**" % NEW["B"][0], "**%.0f: %s**" % (NEW["B"][1], "OVER" if NEW["B"][1] > 1000 else "inside")]])
B("")
B("- **PWR-010 was not met on the worst column before this set and is not met after it.** The set adds %.0f to %.0f uA; %.0f %% of the worst-case addition in case A is the dock nodes kept alive by the H1 bypass, and that current comes from the wings." % (min(ADD), max(ADD), ID[0][2] / ADD[1] * 100))
B("- With a blank MCU U103 is not in shutdown: %.0f / %.0f uA more at the battery (as U501 today)." % U103_BLANK)
B("- 3.3 V rail items are referred to the battery with the factors of `idle_budget.md` (%.3f typical, %.3f pessimistic). 25 C maxima; nothing measured." % TO_BAT)
B("")

# =================================================================== section 9: owner, unsourced
S9 = []
B = S9.append
B("## 9. Decisions only the owner can make")
B("")
OWN = [
    ("Must \"packs cannot charge each other\" hold with one failed part, with no firmware?", "No: accept \"found within a night by firmware, the pack taken offline, alarm raised\" (section 3). Hardware tolerance of a shorted FET costs about 36 more parts and makes H6 worse."),
    ("May firmware switch an A pack off (the new A1_OFF / A2_OFF lines)?", "Yes, never the last connected pack. Without it an alarm on an A pack has no remedy."),
    ("Charge current with no firmware: 2.2 A (22.6 k) or 1.7 A (30.1 k)? And is the 8 A hardware state dropped?", "22.6 k, and drop it: higher current only as a register state that the charger's 40 s watchdog ends. FWH-002 then needs your wording."),
    ("With firmware down, one A pack outside 0 to 45 C stops charging for all four packs. Acceptable?", "Yes: it is the safe direction, and it is what the one-charger design can do in hardware."),
    ("Do two INA228s (charge in on JP101, loads out on R501) meet SNS-001 and INT-002 as written (\"the INA228 shunt\")?", "Yes: rule that the pair is \"the shunt\". One shunt for both directions is not possible with D-026."),
    ("Buy a BQ25756EVM for the bench afternoon (money: yours to spend). If the charger will not start on the empty rail without firmware: ship with firmware required to charge, or with the level A link fitted (pack A1 can then charge the others)?", "Buy it. If the start fails: firmware required, isolation kept; level A only as a field repair."),
    ("Empty dock pins carry about 13 V behind 4.7 k in daylight after H1. Acceptable?", "Yes (3 mA into a short). If not: the pulsed bypass, 4 more parts and both remaining spare pins."),
]
S9 += table(["#", "Question", "Recommended answer"], [[i + 1, q, a] for i, (q, a) in enumerate(OWN)])
B("")
B("### What could not be sourced (each is marked where it is used)")
B("")
B("- LF-H pack: no datasheet on file. Charge figures are the D-018 record of the vendor page (UNVERIFIED). Charge over-current protection, the cut-off release behaviour (H1 depends on it), internal resistance: NOT ON FILE.")
B("- BQ25756: trickle current (forum: about 150 mA), behaviour on a rail with no battery, why the reported start failed, IBAT / VBAT ADC accuracy: not in the datasheet. Two forum threads and one e2echina thread could not be opened (403).")
B("- Thermal: 60 K/W ASSUMED under every junction temperature. Body-diode maximum drop at 1 to 4 A: not on file (1.2 V at 35 A only).")
B("- RP2350 ADC gain and linearity drift; divider tracking TCR (to be specified); NX138BK leakage hot; NTMFS5C670NL leakage between 25 and 125 C; LM74502 OV pin current with VS negative; LM74700 supply current while blocking.")
B("- TLV7022 supply current at 5 V (figure on file is at 1.8 V); BAT54HT1G courtyard (no row in `footprints.md`); a 5.1 V zener with an LCSC number (as D105).")
B("- Not re-run for this set by their owners: `port_switch.md` (bypass), `idle_budget.md`, `derating.md`, `gpio_map.md`, `i2c_map.md`, `charger_bq25756.md` (TS load on REGN), the rule tables (R2, R12, R15, R23 rows for the new nets), `layer_count.md`, the floorplan.")
B("")

# =================================================================== status and assembly
STATUS = [
    ("H1 dock recovery", "NARROWED", "section 1: bypass copied from the A stage, 8 parts, pin level. Open: the LF-H's release behaviour; `port_switch.md`"),
    ("H2 charger on an empty rail", "NARROWED", "section 2: five sources read and quoted; with firmware it is a documented case; no-firmware start from 0 V is **bench only** and one report on file says it can fail"),
    ("H3 silent FET fault", "NARROWED", "section 3: detection and a remedy with four freed pins, thresholds computed. Open: firmware down; time to the next test; on the worst-case measurement error test T-d is %s and T-e is %s" % (V_OK, V_DD_OK)),
    ("H4 per-pack charge limit", "NARROWED", "section 4: 2.32 A in hardware, more only under the charger's watchdog. Open: no hardware limit per pack; pack datasheet"),
    ("H5 one NTC for four packs", "NARROWED", "section 5: A2 in hardware through TS; docks in firmware. Open: lead protection ruling; hung MCU with a port on"),
    ("H6 body diode at an open gate drive", "NARROWED", "section 6: %.0f to %.0f C typical at the new default, detection by T-d. Open: 60 K/W; the bound column; firmware down" % (TJ6["proposed default, R114 22.6 k"][0], TJ6["proposed default, R114 22.6 k"][1])),
    ("M1 charge current not measured", "NARROWED", "section 7: second INA228 on JP101. Open: the owner's reading of SNS-001 / INT-002"),
]
HEAD = []
B = HEAD.append
B("# Pack isolation, class A1, third pass: one recommended change per finding of the review of 2 Dec 2026 (calculation and proposal only)")
B("")
B("Generated by `state/calcs/pack_isolation_a3.py`. Do not edit by hand. New file, 2 Dec 2026 (overnight branch). Answers `state/CRITIC/2026-12-02_v4_netlist_and_rules.md`, findings H1 to H6 and M1, for the V4 netlist as it stands in `state/intent/`. **Nothing in `state/intent/`, `SPEC.md`, `requirements.json`, the rule files or any other calc is changed by this file.** The block files are read by the script (references, present nets, values). [calc] = arithmetic here. [curve] = read from a datasheet figure by an earlier file, named. ASSUMED = not on file. NOT ON FILE / UNVERIFIED = searched for in the repo, not found. Nothing is measured. The script stops if a rule it relies on is broken (section 10).")
B("")
B("Owner requirement this serves (D-026 item 2, D-028 item 1, Adi's words): \"i dont want battereis to be able to charge eachtoher\"; \"that way a battery close to death (lower cvoltage) and a fresher battery can still work together\"; \"the soalr panels shoudl be able to charge all of them\".")
B("")
B("Read for this file: ground truth section 8; the review; `pack_isolation_a2.md` and its script; `B01_charger.yaml`, `B03_hub.yaml`, `B04_ports.yaml`, `B08_mcu.yaml`, `B07_always_on.yaml` (PV leg), `_shared.yaml`; `DECISIONS.md` D-018, D-021, D-025 to D-028; the notes `bq25756.md`, `bq25756evm.md`, `lm74700-q1.md`, `lm74502.md`, `ntmfs5c670nl.md`, `ina228.md`, `tlv7022.md`, `ads1115.md`, `tlv8802.md`, `rp2350b.md` (ADC), `nx138bk.md`, `bss84l.md` (rows used); `gpio_map.md`, `i2c_map.md`, `two_pack_a.md` section 4, `port_switch.md` sections 2 and 8; the datasheet text at SLUSEN5A p.23, p.24 and SLUUCT7D p.9; five TI E2E pages (section 2.1).")
B("")
B("## Status at stop (written by the script; no finding is closed)")
B("")
HEAD += table(["Finding", "Status", "Where, and what is left"], [[a, "**%s**" % b, c] for a, b, c in STATUS])
B("")
B("**The recommended set in one paragraph.** Copy the A stage's recovery bypass onto each dock (H1). Leave the charger rail as it is, add a probe pad, and have firmware write five register bits at every dawn; the start with no firmware stays a bench question (H2). Give each A pack a node voltage on a freed ADC pin and a line that opens its stage and loads its node, so that firmware can prove a diode is not shorted and take the pack off if it is (H3). Set the charger's pin to one pack's standard rate and let higher current exist only as a register state that the charger's own watchdog ends (H4). Put the second A pack's NTC on a comparator that pulls the charger's one TS pin low (H5). That lower default also takes the open-gate body diode from %.0f to %.0f C down to %.0f to %.0f C on the typical curve; detection does the rest (H6). Measure charge current with a second INA228 on the link that is already a 1 mohm shunt (M1). **%d placements, %d fitted, %.0f mm2 of courtyard, 4 MCU pins, %.0f to %.0f uA more idle current.**" % (TJ6["default today, R114 16.5 k"][0], TJ6["default today, R114 16.5 k"][1], TJ6["proposed default, R114 22.6 k"][0], TJ6["proposed default, R114 22.6 k"][1], TOT[0], TOT[1], TOT[2], min(ADD), max(ADD)))
B("")

S10 = []
B = S10.append
B("## 10. Checks the script enforces (it exits with an error and writes nothing if one fails)")
B("")
B("| Check | Result | Figures |")
B("|---|---|---|")
for name, ok, detail in CHECKS:
    B("| %s | %s | %s |" % (name, "pass" if ok else "FAIL", detail))
B("")
B("Computed verdicts that are NOT assertions, because a limit is exceeded or thin and is reported as such: test T-d and T-e against the worst-case measurement error (3.2); the body diode on the bound column (6.1); idle current against 1 mA (8.2). Status strings and the owner questions are written by hand in the script; the numbers inside them are computed.")
B("")

DOC = HEAD + S1 + S2 + S3 + S4 + S5 + S6 + S7 + S8 + S9 + S10
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(DOC) + "\n")
print("wrote %s: %d lines, %d checks" % (os.path.relpath(OUT, ROOT), len(DOC), len(CHECKS)))
