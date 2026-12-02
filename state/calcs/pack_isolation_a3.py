#!/usr/bin/env python3
"""Pack isolation, class A1, third pass, REVISION 2: the proposal of 2 Dec 2026 revised to the conditions of its review.

Writes state/calcs/pack_isolation_a3.md. Needs PyYAML (run with .venv/bin/python), because revision 2 builds the netlist
"after the change list" in memory and runs the pack-isolation walk of scripts/intent_rules.py (R23) on it.
Answers state/CRITIC/2026-12-02_v4_netlist_and_rules.md (H1 to H6, M1) and state/CRITIC/2026-12-02_pack_isolation_a3.md
(per-change conditions, H-1 to H-6, M-1 to M-8).

The script changes no file but its own markdown. The block files, state/footprints.md, pack_isolation_a2.md, the datasheet
notes and text files, the saved forum pages, scripts/intent_lib.py, scripts/intent_rules.py and state/intent/rules.yaml are
READ. It works on the block files in two states: before the change list is applied (every added reference is free) and after
(every added reference is there, on the nets this list gives); a mix of the two stops the script.

Every number in the markdown is computed here. check() stops the script (non-zero exit, no file written) when a rule a
conclusion rests on is broken. The checks on the change list are functions of the netlist after the list (evaluate());
each seeded fault of section 10 is a self-consistent edit of the list and the script stops if one of them passes them.
Limits that are exceeded and reported as such are computed verdicts (printed OVER / NOT MET / THIN), never assertions.

`--json FILE` also writes the change list as data (used to apply it to the block files; nothing is applied by this script).
"""
import copy
import json
import sys

import yaml

sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))), "scripts"))
import intent_lib as IL      # noqa: E402
import intent_rules as IR    # noqa: E402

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


# ------------------------------------------------------------------ figures added for revision 2 (source named at each)
RP = dict(voh_min=2.62, drive_mA=4.0, ft_on=5.5, ft_off=3.63)   # rp2350a.md section 5 (DS p.1337, p.1338): VOH minimum 2.62 V at IOVDD 3.3 V, IOH per drive setting (default 4 mA, DS p.1332); FT pad 5.5 V with IOVDD present, 3.63 V with IOVDD = 0 V (section 3 table, DS p.1332, p.1333)
V33 = (3.135, 3.47)      # V, 3.3 V rail: VREG_AVDD minimum (rp2350a.md section 4), _shared.yaml +3V3_AON maximum
BSS = dict(vth=(0.9, 2.0), idss25=0.1, idss50=15.0, idss125=60.0, vgs=20.0, vds=50.0, rds=10.0)   # bss84l.md p.2: VGS(th) -0.9 to -2.0 V at -250 uA; IDSS uA at -25 V / -50 V / -50 V 125 C; 10 ohm max at -5 V
NXS = dict(dec=0.14, vth_cold_max=1.65, vth_max=1.5, igss5=0.3e-6, rds25=5.0, rds_hot=1.45, vgs_spec=2.5)   # nx138bk.md section 5: Fig. 7 (p.8) one decade per 0.14 V [curve]; Fig. 12 (p.9) max line 1.65 V at -40 C [curve]; IGSS 0.3 uA max at 5 V (p.7); RDSon 5 ohm max at VGS 2.5 V (p.7); x 1.45 at 85 C, Fig. 11 [curve]
CMP = dict(vos=0.008, hyst=(0.002, 0.0072, 0.015), vol=(0.25, 0.35), abs_in=7.0, ft_in=5.5, clamp_mA=10.0, ib_pA=2.0)   # tlv7022.md p.5, p.8, p.16
ADS = dict(z2048=2.7e6, abs_over=0.3, i_max=10e-3)   # ads1115.md section 3 (p.4), section 5 [calc from p.5, p.14]
OV = L502["ovr"]
check("RP2350 VOH minimum 2.62 V is in rp2350a.md (section 5 table)", "| VOH (IOH = 2, 4, 8 or 12 mA per setting) | 2.62 V | IOVDD |" in rd("state/datasheets/rp2350a.md"))
check("RP2350 FT pad limit with IOVDD = 0 V is 3.63 V in rp2350a.md", "| Voltage at IO, FT pads, IOVDD = 0 V | -0.5 V | 3.63 V |" in rd("state/datasheets/rp2350a.md"))
check("TLV7022 input clamp sentence and the 7 V limit are in tlv7022.md", "Input terminals are diode-clamped to VEE" in rd("state/datasheets/tlv7022.md") and "7 V" in rd("state/datasheets/tlv7022.md"))
check("BSS84L threshold and leakage rows are in bss84l.md", "| VGS(th) at -250 uA | -0.9 V | | -2.0 V |" in rd("state/datasheets/bss84l.md") and "| IDSS, VDS -25 V | | | -0.1 uA |" in rd("state/datasheets/bss84l.md"))
check("LM74502 OV thresholds 1.165 / 1.25 / 1.333 V are in lm74502.md (p.6)", "| OV threshold, rising V(OVR) | 1.165 V | 1.25 V | 1.333 V | p.6 |" in rd("state/datasheets/lm74502.md"))
check("PRT-004 text is as quoted", '"requirement": "Each B port current-limited and reverse-protected; contacts dead when unmated."' in rd("state/requirements.json"))
RB = rd("state/datasheets/rp2350b.md")
group("MCU package pins used are the function-table rows of rp2350b.md section 3 (GPIO27 pin 28, GPIO28 pin 36, GPIO29 pin 37, GPIO32 pin 40, GPIO46 pin 57, GPIO47 pin 58)",
      [(re.search(r"^\| %d \| %d \|" % (g, p), RB, re.M) is not None, "GPIO%d" % g) for g, p in ((27, 28), (28, 36), (29, 37), (32, 40), (46, 57), (47, 58))])


def ntc_r(t, b=3380.0):
    """10 k NTC, B = 3380: ASSUMED, as charger_bq25756.md section 5 and rules.yaml (the NTC part is not chosen)."""
    return 10e3 * math.exp(b * (1.0 / (t + 273.15) - 1.0 / 298.15))


def dc_solve(res, fixed, inject=None):
    """Node voltages of a resistor network: res = [(node, node, ohm)], fixed = {node: volts}, inject = {node: amps into it}. Gaussian elimination."""
    nodes = sorted({n for r in res for n in r[:2]} - set(fixed))
    ix = {n: i for i, n in enumerate(nodes)}
    n_ = len(nodes)
    a = [[0.0] * n_ for _ in range(n_)]
    b = [0.0] * n_
    for p, q, o in res:
        g = 1.0 / max(o, 1e-3)
        for x, y in ((p, q), (q, p)):
            if x in ix:
                a[ix[x]][ix[x]] += g
                if y in ix:
                    a[ix[x]][ix[y]] -= g
                else:
                    b[ix[x]] += g * fixed[y]
    for n, cur in (inject or {}).items():
        b[ix[n]] += cur
    for i in range(n_):
        a[i][i] += 1e-15
        p = max(range(i, n_), key=lambda r: abs(a[r][i]))
        a[i], a[p], b[i], b[p] = a[p], a[i], b[p], b[i]
        for r in range(i + 1, n_):
            f = a[r][i] / a[i][i]
            if f:
                for k in range(i, n_):
                    a[r][k] -= f * a[i][k]
                b[r] -= f * b[i]
    x = [0.0] * n_
    for i in reversed(range(n_)):
        x[i] = (b[i] - sum(a[i][k] * x[k] for k in range(i + 1, n_))) / a[i][i]
    v = dict(fixed)
    v.update({n: x[ix[n]] for n in nodes})
    return v


# =================================================================== the change list as data (revision 2)
PARTS = dict(
    pfet=("BSS84LT1G", "C82079"), nfet=("NX138BKVL", "C551589"), buf=("TLV8802DGKR", "C469854"), cmp=("TLV7022DDFR", "C2862588"),
    ina=("INA228AIDGSR", "C2887910"), gh2=("BM02B-GHS-TBT", "C161690"), sch=("BAT54HT1G", "C21107"), link=("CSS2H-2512R-1L00F", "C4175647"),
)
group("every part number and LCSC number used is already in state/intent: " + ", ".join("%s %s" % v for v in PARTS.values()),
      [(pn in INTENT_ALL and lc in INTENT_ALL, pn) for pn, lc in PARTS.values()])
group("every capacitor and odd resistor value string used is already in a block file (same part as an existing position)",
      [(s in INTENT_ALL, s) for s in ("4.7 uF 10% 25 V X7R 0805", "0.1 uF 100 V X7R 0603", "100 nF 16 V X7R 0402", "0.1 uF 16 V X7R 0402", "3.3M 1% 0603", "2.2M 1% 0603", "4.7k 1% 1206, 0.25 W")])

CRT = {}
CRT_TXT = {}
for k, key in (("pfet", "BSS84LT1G"), ("nfet", "NX138BKVL"), ("buf", "TLV8802DGKR"), ("cmp", "TLV7022DDFR"), ("ina", "INA228AIDGSR"), ("gh2", "BM02B-GHS-TBT"),
               ("r1206", "Chip resistors 1206"), ("r0805", "Chip resistors 0805"), ("r0603", "Chip resistors 0603"), ("r0402", "Chip resistors 0402"),
               ("c0805", "Chip capacitors 0805"), ("c0603", "Chip capacitors 0603"), ("c0402", "Chip capacitors 0402"), ("tp", "Test points, 1 pad"), ("sod123", "BZT52C12")):
    CRT[k], CRT_TXT[k] = crt(key)
SER_A = crt("NTMFS5C670NLT1G")[0] + crt("LM74700QDBVRQ1")[0] + CRT["c0603"]     # one more series diode position: FET, controller, pump capacitor
CRT["sod323"], CRT_TXT["sod323"] = CRT["sod123"], CRT_TXT["sod123"] + " (BAT54HT1G has no row in footprints.md: the SOD-123 row is used, ASSUMED)"
EXPECT = {"pfet": {"G", "S", "D"}, "nfet": {"D", "G", "S"}, "buf": set("12345678"), "cmp": set("12345678"), "ina": {str(i) for i in range(1, 11)},
          "gh2": {"1", "2"}, "sod123": {"A", "K"}, "sod323": {"A", "K"}, "tp": {"1"}}

COMP = []      # [finding, block, ref, kind, yaml text, {pin: net}, fitted]
NEWNET = {}    # net -> (finding, block, attrs as yaml text)
SHARED = {}    # net -> attrs as yaml text: lines for _shared.yaml (nets that are in two block files)
RENET = []     # (finding, block, pin, old net, new net)
VALCHG = []    # (finding, block, ref, old value, new value or None, dnp becomes true?)
TEXTCHG = []   # (finding, block, ref, field, new text): role / note text of an existing part that the change makes wrong
NCADD = {}     # pin -> reason


def comp(f, block, ref, kind, text, pins, fitted=True):
    COMP.append([f, block, ref, kind, text, dict(pins), fitted])


def newnet(f, block, net, attrs):
    NEWNET[net] = (f, block, attrs)


# ---- H1 (change 1): GATED dock recovery bypass (B04; lines on the two spare MCU pins GPIO29 / GPIO32 in B08)
R_BYP = 4.7e3
R_BGS, R_BGD = 4.7e3, 3.3e3      # P-FET gate to source / gate to the N-FET drain
R_WPD, R_WG = 2.2e3, 22e3        # wake line pull-down / series resistor to the N-FET gate
DOCK = [dict(p=1, off=0, gpio=29, pin="U801.37", tp="TP809", spare="SPARE_GPIO29", dc="Q405", jp="J401.2", sh="R401.1"),
        dict(p=2, off=30, gpio=32, pin="U801.40", tp="TP810", spare="SPARE_GPIO32", dc="Q435", jp="J431.2", sh="R431.1")]
for d in DOCK:
    p, off = d["p"], d["off"]
    q, qn = "Q%d" % (406 + off), "Q%d" % (407 + off)
    r1, r2, r3, r4, r5 = ("R%d" % (n + off) for n in (424, 425, 426, 427, 428))
    d.update(q=q, qn=qn, r=(r1, r2, r3, r4, r5), pk="P%d_PK" % p, port="P%d_PORT" % p, wake="P%d_WAKE" % p)
    pk, port, wake = d["pk"], d["port"], d["wake"]
    comp("H1", "B04", q, "pfet", '{role: "recovery bypass switch of port %d, P-channel: source %s, drain to %s. OFF by default: its gate is tied to its source by %s and is pulled down only while firmware holds %s high (through %s / %s)", part: BSS84LT1G, lcsc: C82079, value: "-50 V, 10 ohm max at -5 V, SOT-23", pins: [G, S, D], ds: state/datasheets/bss84l.md, note: "pin 1 gate, 2 source, 3 drain; body diode anode on the drain (bss84l.md section 2, p.1, p.5): a live wing reaches %s through %s and this diode with the switch off (pack_isolation_a3.md 1.4)"}'
         % (p, pk, r1, r2, wake, r3, qn, pk, r1), {"G": "P%d_BYP_G" % p, "S": pk, "D": "P%d_BYP_D" % p})
    comp("H1", "B04", r1, "r1206", '{role: "recovery bypass resistor, %s drain to %s: lifts a wing whose protection has cut off, and so powers U%d (VS is on the port), while the bypass is pulsed", value: "4.7k 1%% 1206, 0.25 W", pins: [1, 2]}'
         % (q, port, 401 + off), {"1": "P%d_BYP_D" % p, "2": port})
    comp("H1", "B04", r2, "r0603", '{role: "%s gate to source (%s): holds the bypass off whenever %s is off", value: "4.7k 1%% 0603", pins: [1, 2]}' % (q, pk, qn), {"1": pk, "2": "P%d_BYP_G" % p})
    comp("H1", "B04", r3, "r0603", '{role: "%s gate to %s drain: with %s it sets the gate at 0.41 x the pack node while pulsed", value: "3.3k 1%% 0603", pins: [1, 2]}' % (q, qn, r2), {"1": "P%d_BYP_G" % p, "2": "P%d_BYP_GL" % p})
    comp("H1", "B04", qn, "nfet", '{role: "bypass gate switch of port %d: drain to %s, source GND, gate on %s behind %s. On only while firmware holds %s high", part: NX138BKVL, lcsc: C551589, value: "60 V logic-level N-FET, VGSth 1.5 V max, 5 ohm max at 2.5 V gate, SOT-23 (TO-236AB)", pins: [D, G, S], ds: state/datasheets/nx138bk.md, note: "pins 1 G, 2 S, 3 D (nx138bk.md section 2, p.2), as Q105"}'
         % (p, r3, wake, r5, wake), {"D": "P%d_BYP_GL" % p, "G": "P%d_WAKE_G" % p, "S": "GND"})
    comp("H1", "B04", r4, "r0402", '{role: "%s pull-down: bypass off with a blank MCU, an MCU in reset and an unpowered MCU (MCU-008, PRT-004). 2.2 k, as the stage-off lines: the gate must stay under the NX138BK threshold with the E9 pad leak", value: "2.2k 1%% 0402", pins: [1, 2]}' % wake, {"1": wake, "2": "GND"})
    comp("H1", "B04", r5, "r0402", '{role: "series resistor, %s to the gate of %s: a drain-gate short of %s cannot lift the MCU pin over its limit", value: "22k 1%% 0402", pins: [1, 2]}' % (wake, qn, qn), {"1": wake, "2": "P%d_WAKE_G" % p})
    newnet("H1", "B04", "P%d_BYP_G" % p, '{class: signal, v: 26.0, note: "at the pack node while the bypass is off; 0.41 x the pack node while pulsed"}')
    newnet("H1", "B04", "P%d_BYP_D" % p, '{class: signal, v: 26.0, note: "6.2 mA at most (reversed wing while pulsed)"}')
    newnet("H1", "B04", "P%d_BYP_GL" % p, '{class: signal, v: 26.0, note: "at the pack node while %s is off"}' % qn)
    newnet("H1", "B04", "P%d_WAKE_G" % p, '{class: signal, v: 3.47}')
    SHARED[wake] = '{class: signal, v: 3.47, note: "MCU GPIO%d: high = recovery bypass of dock %d on (firmware pulse only). Pull-down %s in B04"}' % (d["gpio"], p, r4)
    RENET.append(("H1", "B08", d["pin"], d["spare"], wake))
    RENET.append(("H1", "B08", d["tp"] + ".1", d["spare"], wake))
    TEXTCHG.append(("H1", "B08", d["tp"], "role", "test pad %s (GPIO%d): recovery bypass line of dock %d" % (wake, d["gpio"], p)))

# ---- H2 (change 2): probe pad on the charger rail (B01)
comp("H2", "B01", "TP113", "tp", '{role: "test pad CHG_BUS: scope and meter point of the charger rail (REL-012; review L5). Not a load terminal", pins: [1]}', {"1": "CHG_BUS"})

# ---- H3 (change 3): per A pack: node voltage sense on an ADC pin, a stage-off line, and a test load that a one-shot switches off again (B03; MCU pins in B08)
R_DT, R_DB = 1.00e6, 309e3          # divider: two tops in series, one bottom, 0.1 %
R_TEST = 2.2e3                      # test load, 1206
R_OVS, R_OVP, R_PD = 100e3, 330e3, 2.2e3
R_TG, R_TD, C_TD = 22e3, 2.2e6, 4.7e-6     # test-FET gate series resistor; one-shot delay resistor and capacitor
H3 = [dict(tag="A1", pk="PK_A1", u="U301", fet="Q302", base=351, bin=("3", "1", "2"), half="A", adc=("SPARE_GPIO46", "PK_A1_VSENSE", "U801.57", "TP811", "GPIO46 / ADC6"),
           off=("SPARE_GPIO27", "A1_OFF", "U801.28", "TP807", "GPIO27")),
      dict(tag="A2", pk="PK_A2", u="U321", fet="Q322", base=361, bin=("5", "7", "6"), half="B", adc=("SPARE_GPIO47", "PK_A2_VSENSE", "U801.58", "TP812", "GPIO47 / ADC7"),
           off=("SPARE_GPIO28", "A2_OFF", "U801.36", "TP808", "GPIO28"))]
comp("H3", "B03", "U351", "buf", '{role: "dual follower between the two A pack-node dividers and the ADC pads (half A = A1, half B = A2), as U464 in B04", part: TLV8802DGKR, lcsc: C469854, pins: 8, ds: state/datasheets/tlv8802.md, note: "pins as U464: 1 OUT A, 2 -IN A, 3 +IN A, 4 V-, 5 +IN B, 6 -IN B, 7 OUT B, 8 V+ (tlv8802.md section 2, p.3)"}',
     {"1": "A1_VBUF", "2": "A1_VBUF", "3": "A1_VDIV", "4": "GND", "5": "A2_VDIV", "6": "A2_VBUF", "7": "A2_VBUF", "8": "+3V3_AON"})
comp("H3", "B03", "C352", "c0402", '{role: "U351 V+ bypass (pin 8)", value: "0.1 uF 16 V X7R 0402", pins: [1, 2]}', {"1": "+3V3_AON", "2": "GND"})
for h in H3:
    b, t, pk, u = h["base"], h["tag"], h["pk"], h["u"]
    rt1, rt2, rb, rs, rl, rpd, rov, rop, rg, rd_ = ("R%d" % (b + i) for i in range(10))
    cs, cd, q, qk = "C%d" % b, "C%d" % (b + 2), "Q%d" % b, "Q%d" % (b + 1)
    h.update(rt1=rt1, rt2=rt2, rb=rb, rs=rs, rl=rl, rpd=rpd, rov=rov, rop=rop, rg=rg, rd=rd_, cs=cs, cd=cd, q=q, qk=qk)
    pin_in, pin_out, pin_fb = h["bin"]
    off = h["off"][1]
    comp("H3", "B03", rt1, "r0805", '{role: "%s voltage divider top, part 1 of 2", value: "1.00M 0.1%% 0805", pins: [1, 2], note: "OPEN: no part number. A 0.1 %% megohm part with moisture and sulfur data is NOT ON FILE (REL-004, ground truth 16.1; critic 2026-12-02 pack_isolation_a3 M-5). Guard ring and coating at layout"}' % pk, {"1": pk, "2": t + "_VDIV_MID"})
    comp("H3", "B03", rt2, "r0805", '{role: "%s voltage divider top, part 2 of 2", value: "1.00M 0.1%% 0805", pins: [1, 2], note: "OPEN: part number, as %s"}' % (pk, rt1), {"1": t + "_VDIV_MID", "2": t + "_VDIV"})
    comp("H3", "B03", rb, "r0603", '{role: "%s voltage divider bottom", value: "309k 0.1%% 0603", pins: [1, 2], note: "OPEN: part number, as %s"}' % (pk, rt1), {"1": t + "_VDIV", "2": "GND"})
    comp("H3", "B03", cs, "c0402", '{role: "divider tap capacitor at U351 +IN %s", value: "100 nF 16 V X7R 0402", pins: [1, 2]}' % h["half"], {"1": t + "_VDIV", "2": "GND"})
    comp("H3", "B03", rs, "r0402", '{role: "buffer output series resistor to the ADC pad (%s)", value: "1k 1%% 0402", pins: [1, 2]}' % h["adc"][4], {"1": t + "_VBUF", "2": h["adc"][1]})
    comp("H3", "B03", rl, "r1206", '{role: "test load, %s to %s drain: pulls the pack node down against the 4.7 k bypass for the isolation test", value: "2.2k 1%% 1206", pins: [1, 2]}' % (pk, q), {"1": pk, "2": t + "_TST"})
    comp("H3", "B03", q, "nfet", '{role: "test load switch of %s: drain to %s, source GND, gate behind %s. On from the rising edge of %s until %s switches it off again", part: NX138BKVL, lcsc: C551589, value: "60 V logic-level N-FET, VGSth 1.5 V max, 5 ohm max at 2.5 V gate, SOT-23 (TO-236AB)", pins: [D, G, S], ds: state/datasheets/nx138bk.md, note: "pins 1 G, 2 S, 3 D (nx138bk.md section 2, p.2), as Q105"}'
         % (pk, rl, rg, off, qk), {"D": t + "_TST", "G": t + "_TSTG", "S": "GND"})
    comp("H3", "B03", rg, "r0402", '{role: "series resistor, %s to the gate of %s: a drain-gate short of %s cannot lift the MCU pin over its limit; also the load of %s", value: "22k 1%% 0402", pins: [1, 2]}' % (off, q, q, qk), {"1": off, "2": t + "_TSTG"})
    comp("H3", "B03", qk, "nfet", '{role: "test load time limit (one-shot): drain on the gate of %s, source GND, gate on the delay node %s / %s. Switches the test load off some seconds after %s went high, so a stage that is HELD off does not load its pack. Own circuit, not from a reference design: bench", part: NX138BKVL, lcsc: C551589, value: "60 V logic-level N-FET, VGSth 1.5 V max, 5 ohm max at 2.5 V gate, SOT-23 (TO-236AB)", pins: [D, G, S], ds: state/datasheets/nx138bk.md, note: "pins 1 G, 2 S, 3 D (nx138bk.md section 2, p.2), as Q105"}'
         % (q, rd_, cd, off), {"D": t + "_TSTG", "G": t + "_TSTD", "S": "GND"})
    comp("H3", "B03", rd_, "r0603", '{role: "one-shot delay resistor, %s to the gate of %s", value: "2.2M 1%% 0603", pins: [1, 2]}' % (off, qk), {"1": off, "2": t + "_TSTD"})
    comp("H3", "B03", cd, "c0805", '{role: "one-shot delay capacitor at the gate of %s (time constant 10.3 s with %s)", value: "4.7 uF 10%% 25 V X7R 0805", pins: [1, 2]}' % (qk, rd_), {"1": t + "_TSTD", "2": "GND"})
    comp("H3", "B03", rpd, "r0402", '{role: "%s pull-down: stage enabled and test load off with a blank MCU (MCU-008). 2.2 k, not the 4.7 k of the other enables: the gate behind this net must stay under the NX138BK threshold with the E9 pad leak", value: "2.2k 1%% 0402", pins: [1, 2]}' % off, {"1": off, "2": "GND"})
    comp("H3", "B03", rov, "r0402", '{role: "series resistor, %s to %s OV (pin 7)", value: "100k 1%% 0402", pins: [1, 2]}' % (off, u), {"1": off, "2": t + "_OV"})
    comp("H3", "B03", rop, "r0402", '{role: "%s OV (pin 7) pull-down: stage enabled if the series path opens. With %s it puts 0.77 x the line on OV", value: "330k 1%% 0402", pins: [1, 2]}' % (u, rov), {"1": t + "_OV", "2": "GND"})
    newnet("H3", "B03", t + "_VDIV_MID", '{class: analog-sense, v: 26.0, note: "junction of the two 1.00 M parts"}')
    newnet("H3", "B03", t + "_VDIV", '{class: analog-sense, v: 3.47, note: "1.954 V at 14.6 V; clamped by the buffer input diode beyond the rail"}')
    newnet("H3", "B03", t + "_VBUF", '{class: analog-sense, v: 3.47, note: "follower output"}')
    newnet("H3", "B03", t + "_OV", '{class: signal, v: 3.47, note: "LM74502 OV used as a logic off input (lm74502.md section 8, p.18, p.19), as P1_OV in B04"}')
    newnet("H3", "B03", t + "_TST", '{class: signal, v: 26.0, note: "test load mid node"}')
    newnet("H3", "B03", t + "_TSTG", '{class: signal, v: 3.47, note: "test FET gate, behind 22 k"}')
    newnet("H3", "B03", t + "_TSTD", '{class: signal, v: 3.47, note: "one-shot delay node"}')
    SHARED[h["adc"][1]] = '{class: analog-sense, v: 3.47, note: "MCU %s: pack node %s through 2 x 1.00 M / 309 k and U351 (B03)"}' % (h["adc"][4], pk)
    SHARED[off] = '{class: signal, v: 3.47, note: "MCU %s: high = A stage %s open (LM74502 OV) and its test load on for the one-shot time. Pull-down %s in B03"}' % (h["off"][4], u, rpd)
    RENET.append(("H3", "B03", u + ".7", "GND", t + "_OV"))
    for old, new, pin, tp, _ in (h["adc"], h["off"]):
        RENET.append(("H3", "B08", pin, old, new))
        RENET.append(("H3", "B08", tp + ".1", old, new))
        TEXTCHG.append(("H3", "B08", tp, "role", "test pad %s (%s)" % (new, _)))

# ---- H4 (change 4): charge-current default and the high-current state (B01): values and fitted state only
VALCHG.append(("H4", "B01", "R114", "16.5k 1% 0603", "22.6k 1% 0603", False))
for r in ("R115", "Q106"):
    VALCHG.append(("H4", "B01", r, None, None, True))
TEXTCHG.append(("H4", "B01", "R114", "role", "RICHG1, ICHG to PGND (2.2 A nominal by KICHG = 50 A kohm; NOT VERIFIED: KICHG is specified at 10 k, 5 k and 3.33 k only, bq25756.md 5.2, p.8)"))
TEXTCHG.append(("H4", "B01", "R116", "role", "CHG_ICHG_HI pull-down (was the Q106 gate pull-down). STAYS FITTED with Q106 and R115 not fitted: it holds the unused MCU pin GPIO14 low"))

# ---- H5 (change 5): second A pack NTC on a window comparator that pulls TS low (B01; spare ADS1115 input in B04)
RT1, RT2A, RT2B = 9.09e3, 182e3, 44.2e3       # A2 copy of the TS divider; RT2 is split so that its tap can go to the ADS1115
R_IN, R_FA, R_FB_ = 47e3, 3.3e6, 2.2e6        # series resistor of each comparator input; feedback of channel A, of channel B
F_B = R_IN / (R_IN + R_FB_)


def e96():
    out = []
    for k in range(96):
        out.append(round(10 ** (k / 96.0), 2))
    fix = {4.60: 4.64, 9.19: 9.09}     # the two E96 values whose rounding differs from the formula
    return [fix.get(v, v) for v in out]


E96 = e96()
E96K = [v * m for m in (10.0, 100.0) for v in E96]     # kohm, 10 k to 976 k
T_COLD, T_HOT = BQ["t1"], BQ["t5"] + F_B * (BQ["t1"] - BQ["t5"])    # hot tap raised by the largest pull of the feedback resistor (pack A1 at its cold limit)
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
            cost = abs((rmid + rbot) / tot - T_COLD) + abs(rbot / tot - T_HOT)
            if best is None or cost < best[0]:
                best = (cost, rtop, rmid, rbot)
_, RS_TOP, RS_MID, RS_BOT = best
comp("H5", "B01", "J102", "gh2", '{role: "battery A2 NTC header, 2 circuits (pin 1 NTC lead to R149, pin 2 GND), as J101", part: BM02B-GHS-TBT, lcsc: C161690, value: "JST GH 2 circuits, top entry, SMT, 1.25 mm pitch, 1 A / 50 V", pins: 2, ds: state/datasheets/connectors.md}',
     {"1": "CHG_TS2_LEAD", "2": "GND"})
comp("H5", "B01", "R144", "r0603", '{role: "RT1 of the A2 input, REGN to the A2 NTC node (the R119 value)", value: "9.09k 1% 0603", pins: [1, 2]}', {"1": "CHG_REGN", "2": "CHG_TS2"})
comp("H5", "B01", "R145", "r0603", '{role: "RT2 of the A2 input, upper part: A2 NTC node to the ADS1115 tap. R145 + R154 = 226.2 k (the R120 value)", value: "182k 1% 0603", pins: [1, 2]}', {"1": "CHG_TS2", "2": "CHG_TS2_ADC"})
comp("H5", "B01", "R154", "r0603", '{role: "RT2 of the A2 input, lower part: ADS1115 tap to PGND", value: "44.2k 1% 0603", pins: [1, 2]}', {"1": "CHG_TS2_ADC", "2": "GND"})
comp("H5", "B01", "C146", "c0402", '{role: "filter capacitor at the ADS1115 tap (U465 AIN2, B04)", value: "100 nF 16 V X7R 0402", pins: [1, 2]}', {"1": "CHG_TS2_ADC", "2": "GND"})
comp("H5", "B01", "R146", "r0603", '{role: "threshold string top: REGN to the cold tap", value: "%.3gk 0.1%% 0603", pins: [1, 2]}' % RS_TOP, {"1": "CHG_REGN", "2": "CHG_TS_COLD"})
comp("H5", "B01", "R147", "r0603", '{role: "threshold string middle: cold tap to hot tap", value: "%.3gk 0.1%% 0603", pins: [1, 2]}' % RS_MID, {"1": "CHG_TS_COLD", "2": "CHG_TS_HOT"})
comp("H5", "B01", "R148", "r0603", '{role: "threshold string bottom: hot tap to PGND", value: "%.3gk 0.1%% 0603", pins: [1, 2]}' % RS_BOT, {"1": "CHG_TS_HOT", "2": "GND"})
comp("H5", "B01", "C144", "c0402", '{role: "cold tap capacitor", value: "100 nF 16 V X7R 0402", pins: [1, 2]}', {"1": "CHG_TS_COLD", "2": "GND"})
comp("H5", "B01", "C145", "c0402", '{role: "hot tap capacitor", value: "100 nF 16 V X7R 0402", pins: [1, 2]}', {"1": "CHG_TS_HOT", "2": "GND"})
comp("H5", "B01", "R149", "r1206", '{role: "A2 NTC lead series position, J102 pin 1 to the A2 NTC node. FITTED AS 0R, as R141: the protected option (2.2 k here, D108, D109) waits for the same ruling (ts_lead_protection.md) and then covers the TS pin AND both comparator inputs", value: "0R 1206", pins: [1, 2]}',
     {"1": "CHG_TS2_LEAD", "2": "CHG_TS2"})
comp("H5", "B01", "R150", "r0603", '{role: "input filter and series resistor, A2 NTC node to U102 INA- (pin 2). Limits the current in the input clamp to VEE with the node below ground. It does NOT protect the pin against a positive overvoltage: the inputs have no clamp to VCC (tlv7022.md section 3, p.5)", value: "47k 1% 0603", pins: [1, 2]}', {"1": "CHG_TS2", "2": "CHG_TS2_INA"})
comp("H5", "B01", "R155", "r0603", '{role: "input filter and series resistor, A2 NTC node to U102 INB+ (pin 5); as R150. Source resistance of the hysteresis feedback R157", value: "47k 1% 0603", pins: [1, 2]}', {"1": "CHG_TS2", "2": "CHG_TS2_INB"})
comp("H5", "B01", "C142", "c0402", '{role: "input filter capacitor at U102 pin 2 (4.7 ms with R150)", value: "100 nF 16 V X7R 0402", pins: [1, 2]}', {"1": "CHG_TS2_INA", "2": "GND"})
comp("H5", "B01", "C143", "c0402", '{role: "input filter capacitor at U102 pin 5 (4.7 ms with R155)", value: "100 nF 16 V X7R 0402", pins: [1, 2]}', {"1": "CHG_TS2_INB", "2": "GND"})
comp("H5", "B01", "R158", "r0603", '{role: "cold tap to U102 INA+ (pin 3): source resistance of the hysteresis feedback R156, so that the feedback does not move the string", value: "47k 1% 0603", pins: [1, 2]}', {"1": "CHG_TS_COLD", "2": "CHG_TS_COLDF"})
comp("H5", "B01", "R156", "r0603", '{role: "hysteresis feedback of channel A (cold): CHG_TS to U102 pin 3. Own circuit, not from the datasheet (it shows feedback for the push-pull part only, tlv7022.md p.17): bench", value: "3.3M 1% 0603", pins: [1, 2]}', {"1": "CHG_TS", "2": "CHG_TS_COLDF"})
comp("H5", "B01", "R157", "r0603", '{role: "hysteresis feedback of channel B (hot): CHG_TS to U102 pin 5. As R156", value: "2.2M 1% 0603", pins: [1, 2]}', {"1": "CHG_TS", "2": "CHG_TS2_INB"})
comp("H5", "B01", "R151", "r0603", '{role: "bench stand-in for the A2 NTC, across J102, as R140", value: "10k 1% 0603", pins: [1, 2], dnp: true}', {"1": "CHG_TS2_LEAD", "2": "GND"}, fitted=False)
comp("H5", "B01", "U102", "cmp", '{role: "A2 temperature window comparator: either open-drain output pulls CHG_TS low when the A2 NTC node is outside the cold / hot window", part: TLV7022DDFR, lcsc: C2862588, pins: 8, ds: state/datasheets/tlv7022.md, note: "pins 1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC (tlv7022.md section 2, p.4). Supplied from REGN. Inputs: 7 V absolute maximum, no clamp to VCC (p.5): with R149 a link and the lead on a pack terminal they see the pack voltage, as the TS pin does (open ruling)"}',
     {"1": "CHG_TS", "2": "CHG_TS2_INA", "3": "CHG_TS_COLDF", "4": "GND", "5": "CHG_TS2_INB", "6": "CHG_TS_HOT", "7": "CHG_TS", "8": "CHG_REGN"})
comp("H5", "B01", "C139", "c0402", '{role: "U102 VCC bypass (pin 8)", value: "100 nF 16 V X7R 0402", pins: [1, 2]}', {"1": "CHG_REGN", "2": "GND"})
comp("H5", "B01", "D108", "sod123", '{dnp: true, role: "NOT FITTED, as D105: A2 NTC node positive clamp, 5.1 V zener, cathode on the node. With R149 = 2.2 k it holds the node, and so both comparator inputs, at 5.47 V (5.73 V in a surge) against their 7 V limit (ts_lead_protection.md section 2)", part: BZT52C5V1, lcsc: TBD, value: "5.1 V zener, 500 mW, SOD-123", pins: [A, K], ds: state/datasheets/bzt52c12.md}',
     {"A": "GND", "K": "CHG_TS2"}, fitted=False)
comp("H5", "B01", "D109", "sod323", '{dnp: true, role: "NOT FITTED, as D106: A2 NTC node negative clamp, Schottky, anode GND", part: BAT54HT1G, lcsc: C21107, value: "Schottky 30 V 200 mA, SOD-323", pins: [A, K], ds: state/datasheets/bat54ht1g.md}',
     {"A": "GND", "K": "CHG_TS2"}, fitted=False)
newnet("H5", "B01", "CHG_TS2_LEAD", '{class: analog-sense, v: 26.0, note: "leaves the board on the A2 NTC lead, as CHG_TS_LEAD"}')
newnet("H5", "B01", "CHG_TS2", '{class: analog-sense, v: 5.73, note: "A2 NTC node: a second copy of the TS divider. Level typed as CHG_TS (the protected option). With R149 a link and the lead on a pack terminal it is 14.6 V, 26.0 V in a surge: open ruling, as CHG_TS"}')
newnet("H5", "B01", "CHG_TS2_INA", '{class: analog-sense, v: 5.73, note: "U102 pin 2 behind 47 k"}')
newnet("H5", "B01", "CHG_TS2_INB", '{class: analog-sense, v: 5.73, note: "U102 pin 5 behind 47 k, with the feedback R157"}')
newnet("H5", "B01", "CHG_TS_COLD", '{class: analog-sense, v: 5.2, note: "cold fraction of REGN"}')
newnet("H5", "B01", "CHG_TS_COLDF", '{class: analog-sense, v: 5.2, note: "U102 pin 3: cold tap behind 47 k, with the feedback R156"}')
newnet("H5", "B01", "CHG_TS_HOT", '{class: analog-sense, v: 5.2, note: "hot fraction of REGN"}')
SHARED["CHG_TS2_ADC"] = '{class: analog-sense, v: 3.47, note: "tap of the A2 NTC divider (R145 / R154 in B01, 0.195 x the node) to the spare ADS1115 input AIN2 (U465 pin 6, B04). 1.0 V at most in use; with the lead on a pack terminal and R149 a link the input clamp of U465 carries 0.12 mA"}'
RENET.append(("H5", "B04", "U465.6", "GND", "CHG_TS2_ADC"))
TEXTCHG.append(("H5", "B03", "J321", "note", "Revision 2 of pack_isolation_a3.md (PROPOSAL): the 10 k NTC of pack A2 goes to its own header J102 and the window comparator U102 in B01 (section 5); the J101 words in the copied text below are stage 1's"))
TEXTCHG.append(("H5", "B04", "U465", "note", "AIN2 (pin 6) reads the A2 NTC divider tap CHG_TS2_ADC from B01 (pack_isolation_a3.md section 5); it was tied to GND as a spare"))

# ---- M1 (change 7): a second INA228 across the charger output link JP101 (B01)
comp("M1", "B01", "U103", "ina", '{role: "charge monitor: shunt = the 1 mohm link JP101 (Kelvin taps), bus voltage = CHG_BUS. I2C 0x41 (A1 = GND, A0 = VS)", part: INA228AIDGSR, lcsc: C2887910, pins: 10, ds: state/datasheets/ina228.md, note: "pins 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+ (ina228.md section 2, Table 5-1, p.3); address Table 7-2 (p.19): A1 = GND, A0 = VS is 1000001 = 0x41; U501 is 0x40 (A1 = A0 = GND)"}',
     {"1": "GND", "2": "+3V3_AON", "3": "NC", "4": "I2C_A_SDA", "5": "I2C_A_SCL", "6": "+3V3_AON", "7": "GND", "8": "CHG_BUS", "9": "CHG_INN", "10": "CHG_INP"})
comp("M1", "B01", "R152", "r0603", '{role: "U103 IN+ filter, from the Kelvin tap of JP101 on the charger side (CHG_BAT): positive = current into the packs", value: "10 ohm 1% 0603", pins: [1, 2]}', {"1": "CHG_BAT", "2": "CHG_INP"})
comp("M1", "B01", "R153", "r0603", '{role: "U103 IN- filter, from the Kelvin tap of JP101 on the rail side (CHG_BUS)", value: "10 ohm 1% 0603", pins: [1, 2]}', {"1": "CHG_BUS", "2": "CHG_INN"})
comp("M1", "B01", "C140", "c0603", '{role: "U103 differential filter IN+ to IN-. 100 V: with JP101 out and a charger landed on TP112 it sees the whole rail voltage", value: "0.1 uF 100 V X7R 0603", pins: [1, 2]}', {"1": "CHG_INP", "2": "CHG_INN"})
comp("M1", "B01", "C141", "c0402", '{role: "U103 VS bypass", value: "0.1 uF 16 V X7R 0402", pins: [1, 2]}', {"1": "+3V3_AON", "2": "GND"})
newnet("M1", "B01", "CHG_INP", '{class: analog-sense, v: 26.0, note: "Kelvin, pair with CHG_INN"}')
newnet("M1", "B01", "CHG_INN", '{class: analog-sense, v: 26.0}')
NCADD["U103.3"] = "ALERT: 'Can be left floating if unused' (ina228.md pin table, p.39); firmware polls"
TEXTCHG.append(("M1", "B01", "JP101", "note", "FOOTPRINT (revision 2 of pack_isolation_a3.md, section 7): Kelvin taps from the inner pad edges, as R501: this link is the shunt of the charge monitor U103 (R152 / R153). With the link removed (REL-006) U103 reads no current and sees the rail voltage across its inputs"))

ALLREFS = [c[2] for c in COMP]
R23_ROWS = {
    "U351": {"part": "TLV8802", "pins": 8, "joined": [[1, 7, 8]], "oneway": [[3, 8], [5, 8], [2, 8], [6, 8]],
             "source": "pack_isolation_a3 revision 2, 2 Dec 2026: copy of the U464 row for the second TLV8802 (B03). tlv8802.md section 2 pin table and absolute maximum note 3 (p.4): 'Input terminals are diode-clamped to the power-supply rails', so each input (2, 3, 5, 6) conducts INTO V+ (8) when it is above the rail and never out of it; outputs 1, 7 taken as joined to V+ (worst case). Input to input: bias current +/-100 fA typical (p.5), no path. 4 = V- = GND"},
    "U102": {"part": "TLV7022", "pins": 8, "joined": "all",
             "source": "pack_isolation_a3 revision 2, 2 Dec 2026: taken as conducting between ALL its pins (worst case; no claim about its inside is made, and none is needed: every pin is on a net of the charger's REGN / TS circuit, which the BQ25756 row already takes as one node). tlv7022.md section 2 pin table (p.4) for the pin count"},
    "U103": {"part": "INA228", "pins": 10, "joined": [[8, 9, 10]],
             "inferred": "INA228 pins 8 VBUS, 9 IN-, 10 IN+ are taken as one node and as not conducting to 6 VS, 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL; the datasheet note has figures for that (below) and no sentence on the inside of the part with VS unpowered",
             "source": "pack_isolation_a3 revision 2, 2 Dec 2026. ina228.md section 2 pin table (Table 5-1, p.3) and section 5: IN+ / IN- common mode -0.3 to 85 V whatever VS is (p.5), input bias current 2.5 nA maximum per input, differential input impedance 92 kohm typical (so 9 and 10 are joined), VBUS input impedance 0.8 / 1 / 1.2 Mohm to device ground and 10 nA leakage in shutdown (p.5). Unlike U501 this part cannot be taken as conducting between all its pins: it has pins on CHG_BUS and on +3V3_AON, and U501's worst-case row joins +3V3_AON to BAT_BANK. 7 = GND"},
    "U465": {"part": "ADS1115", "pins": 10, "joined": [[1, 2, 7, 8, 9, 10]], "oneway": [[4, 8], [5, 8], [6, 8]],
             "source": "pack_isolation_a3 revision 2, 2 Dec 2026: the part comes into the walk because AIN2 (pin 6) now reads the A2 NTC divider tap, a net of the charger's REGN circuit. ads1115.md section 8 (9.1.3, p.29): 'The analog inputs feature protection diodes to the supply rails', so an input above VDD conducts INTO VDD (8) and never out of it. ADDR, ALERT, AIN3 (tied to VDD), VDD, SDA, SCL taken as one node (worst case). Input to input: common-mode impedance 3 Mohm or more (p.5), no path. 3 = GND"},
}
LM74502_NO_OV = {"part": "LM74502", "pins": 8, "joined": [[1, 2, 3, 4, 5, 6, 8]],
                 "source": "CHANGED by pack_isolation_a3 revision 2, 2 Dec 2026, for the owner to review: was 'joined: all'. Pin 7 (OV) is taken out of the joined set and nothing else: it is now driven from an MCU line (A1_OFF / A2_OFF through 100 k) and the worst-case row would join that line to the pack. lm74502.md section 5: 'OV input leakage, 0 V < V(OV) < 5 V: 12 / 50 / 110 nA' (p.6): an input, as the U401 row already says for the same part. Every other pin stays one node (worst case). NOT ON FILE: the OV pin current with VS negative (reversed pack): the 100 k series part limits it to 0.15 mA [calc], a leak from the 3.3 V rail into a reversed pack, not walked (stated limit). lm74502.md section 2 pin table (Table 5-1, p.3) for the pin count"}
R23_ROWS["U301"] = LM74502_NO_OV
R23_ROWS["U321"] = LM74502_NO_OV
RULES_R = IL.load_yaml(os.path.join(ROOT, "state/intent/rules.yaml"))
INA_TAB = {(m.group(1), m.group(2)): int(m.group(3), 16) for m in re.finditer(r"^\| (GND|VS|SDA|SCL) \| (GND|VS|SDA|SCL) \| [01]{7} \| (0x[0-9A-F]{2}) \|", rd("state/datasheets/ina228.md"), re.M)}
check("the INA228 address table read from ina228.md (Table 7-2, p.19) has all 16 rows, and A1 = GND, A0 = VS is 0x41", len(INA_TAB) == 16 and INA_TAB[("GND", "VS")] == 0x41 and INA_TAB[("GND", "GND")] == 0x40)


def netlist_after(comp_, renet_, val_):
    """The intent netlist with the change list applied, built in memory. Works from the block files before or after the
    list was applied to them: what is already there of THIS list (the unseeded one) is taken out first."""
    comps, nets, nc, seen, errs, warn, nb = IL.load()
    assert not errs, "block files do not load: %s" % errs[:3]
    have = [r for r in ALLREFS if r in comps]
    mode = "applied" if len(have) == len(ALLREFS) else "proposal" if not have else "MIXED"
    before = {n: sorted(v["pins"]) for n, v in nets.items()}, {r: (comps[r].get("value"), bool(comps[r].get("dnp"))) for r in comps}
    for r in have:
        del comps[r]
    for v in nets.values():
        v["pins"] = [p for p in v["pins"] if p.split(".")[0] not in ALLREFS]
    for p in [p for p in nc if p.split(".")[0] in ALLREFS]:
        del nc[p]
    for _, _, pin, old, new in RENET:
        if new in nets and pin in nets[new]["pins"]:
            nets[new]["pins"].remove(pin)
            nets.setdefault(old, {"class": "signal", "v": 3.47, "pins": []})["pins"].append(pin)
    for n in [n for n in nets if not nets[n]["pins"] and (n in NEWNET or n in SHARED)]:
        del nets[n]
    for _, _, ref, old, new, dnp in VALCHG:
        if old:
            comps[ref]["value"] = old
        comps[ref].pop("dnp", None)
    attrs = {n: yaml.safe_load(a[2]) for n, a in NEWNET.items()}
    attrs.update({n: yaml.safe_load(a) for n, a in SHARED.items()})
    for f, blk, ref, kind, text, pins, fitted in comp_:
        d = yaml.safe_load(text)
        d["block"] = blk
        comps[ref] = d
        for pn, nt in pins.items():
            if nt == "NC":
                nc["%s.%s" % (ref, pn)] = "not connected"
            else:
                nets.setdefault(nt, dict(attrs.get(nt, {"class": "signal", "v": 3.47}), pins=[]))["pins"].append("%s.%s" % (ref, pn))
    for _, _, pin, old, new in renet_:
        nets[old]["pins"].remove(pin)
        nets.setdefault(new, dict(attrs.get(new, {"class": "signal", "v": 3.47}), pins=[]))["pins"].append(pin)
        if not nets[old]["pins"]:
            del nets[old]
    for _, _, ref, old, new, dnp in val_:
        if new:
            comps[ref]["value"] = new
        if dnp:
            comps[ref]["dnp"] = True
    seen = {p: n for n, v in nets.items() for p in v["pins"]}
    seen.update({p: "NC" for p in nc})
    return mode, comps, nets, nc, seen, before


def ts2_volts(c, t_a2, t_a1, tripped=None, regn=5.0):
    """DC levels of the A1 / A2 NTC circuit read from the netlist c: every fitted R1xx reachable from the comparator through
    resistors, REGN and GND fixed, a 10 k NTC on each lead. tripped = the level a comparator output holds CHG_TS at."""
    regn_net, ts_net = c.net_of("U101.24"), c.net_of("U101.8")
    start = {c.net_of("U102.%d" % i) for i in (1, 2, 3, 5, 6, 7)} | {ts_net}
    res, got, todo = [], set(), [n for n in start if n]
    edges = {}
    for ref in c.comps:
        if re.match(r"R1\d\d$", ref) and c.fitted(ref) and c.ohms(ref) is not None:
            a, b = c.two_nets(ref)
            if a and b and a != b:
                edges.setdefault(a, []).append((b, ref))
                edges.setdefault(b, []).append((a, ref))
    used = set()
    while todo:
        n = todo.pop()
        if n in got:
            continue
        got.add(n)
        if n in ("GND", regn_net):
            continue
        assert not c.is_power(n), "the NTC comparator network reaches the power net %s through resistors" % n
        for m, ref in edges.get(n, []):
            if ref not in used:
                used.add(ref)
                res.append((n, m, c.ohms(ref)))
            todo.append(m)
    res.append((c.net_of("J102.1"), "GND", ntc_r(t_a2)))
    res.append((c.net_of("J101.1"), "GND", ntc_r(t_a1)))
    fixed = {"GND": 0.0, regn_net: regn}
    if tripped is not None:
        fixed[ts_net] = tripped
    return dc_solve(res, fixed)


def cmp_out(c, v):
    """(channel A low?, channel B low?) from the pin FUNCTIONS of the TLV7022 (tlv7022.md p.4): output low when IN- is above IN+."""
    return v[c.net_of("U102.2")] > v[c.net_of("U102.3")], v[c.net_of("U102.6")] > v[c.net_of("U102.5")]


def ts2_trip(c, which, t_a1, tripped=None):
    """Temperature of pack A2 at which channel 'cold' / 'hot' changes state, by bisection on the netlist's own values."""
    lo, hi = (-30.0, 25.0) if which == "cold" else (25.0, 80.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        a_low, b_low = cmp_out(c, ts2_volts(c, mid, t_a1, tripped))
        if (a_low if which == "cold" else not b_low):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def evaluate(comp_, renet_, val_, want_mode=None):
    """Every check on the change list, as a function of the netlist after it. Returns [(check, detail)] of what FAILS."""
    bad = []

    def no(name, ok, detail=""):
        if not ok:
            bad.append((name, detail))

    try:
        mode, comps, nets, nc, seen, before = netlist_after(comp_, renet_, val_)
        c = IR.Ctx(comps, nets, nc, seen, copy.deepcopy(RULES_R))
        nof = c.net_of
        # K1 structure
        no("K1 structure: every pin of every added part has a net", all(set(x[5]) == EXPECT.get(x[3], {"1", "2"}) for x in comp_))
        single = [n for n, v in nets.items() if len(v["pins"]) == 1 and not re.match(r"(TP|J)\d+", v["pins"][0])]
        no("K1 structure: no net with a single pin", not single, ", ".join(single))
        # K2 pack isolation: the R23 walk of scripts/intent_rules.py on the netlist after the list (follows every path, whatever the nets are called)
        t = copy.deepcopy(RULES_R["pack_isolation"])
        t.setdefault("classified", {}).update(copy.deepcopy(R23_ROWS))
        fails, notes = IR._r23_core(c, t)
        no("K2 pack isolation walk (R23 of scripts/intent_rules.py, with the rows of section 8.3) finds no path between two packs and no unclassified part", not fails, " | ".join(m[:150] for _, m in fails[:3]))
        # K3 comparator sense, from the pin functions: low outside the window, released inside it, outputs on the TS pin
        ts = nof("U101.8")
        no("K3 A2 comparator: both outputs on the net of the charger's TS pin", nof("U102.1") == ts and nof("U102.7") == ts)
        no("K3 A2 comparator: supplied from REGN", nof("U102.8") == nof("U101.24") and nof("U102.4") == "GND")
        st = {tt: cmp_out(c, ts2_volts(c, tt, 25.0)) for tt in (-10.0, 25.0, 60.0)}
        no("K3 A2 comparator: an output is low at -10 C and at 60 C and none at 25 C", st[-10.0][0] and not st[-10.0][1] and not any(st[25.0]) and st[60.0][1] and not st[60.0][0], str(st))
        hyst = (ts2_trip(c, "cold", 25.0, CMP["vol"][0]) - ts2_trip(c, "cold", 25.0), ts2_trip(c, "hot", 25.0) - ts2_trip(c, "hot", 25.0, CMP["vol"][0]))
        no("K3 A2 comparator: with an output low the release point is at least 0.3 C inside the trip point on both channels (the feedback is positive)", min(hyst) >= 0.3, "cold %.2f C, hot %.2f C" % hyst)
        # K4 shunt polarity of the charge monitor: IN+ on the charger side of JP101, bus pin on the rail side
        chg = nof("R102.2")
        jp = [nof("JP101.1"), nof("JP101.2")]
        no("K4 charge monitor: JP101 has one pin on the charger's sense resistor net", jp.count(chg) == 1)
        rail = jp[1] if jp[0] == chg else jp[0]
        via = lambda pin: {o for r, o in c.resistors_on(nof(pin)) if (c.ohms(r) if c.ohms(r) is not None else 1e9) <= 100.0}
        no("K4 charge monitor: IN+ (pin 10) reaches the charger side of JP101 through one filter resistor, IN- (pin 9) the rail side, VBUS (pin 8) is on the rail side",
           via("U103.10") == {chg} and via("U103.9") == {rail} and nof("U103.8") == rail, "IN+ %s, IN- %s, VBUS %s" % (via("U103.10"), via("U103.9"), nof("U103.8")))
        # K5 I2C address from the strap pins and the datasheet table, against every other address on bus A
        tok = lambda ref, pin: {"GND": "GND", nof(ref + ".6"): "VS", nof(ref + ".4"): "SDA", nof(ref + ".5"): "SCL"}.get(nof("%s.%d" % (ref, pin)))
        a103, a501 = INA_TAB.get((tok("U103", 1), tok("U103", 2))), INA_TAB.get((tok("U501", 1), tok("U501", 2)))
        others = {int(d.get("addr", d.get("expect"))) for r, d in RULES_R["i2c"]["bus_A"]["devices"].items() if r != "U103" and ("addr" in d or "expect" in d)}
        no("K5 charge monitor address: the strap pins give 0x41 by the INA228 table, U501 gives 0x40, and 0x41 is no other device's address on bus A",
           a103 == 0x41 and a501 == 0x40 and a103 not in others and nof("U103.4") == nof("U501.4") and nof("U103.5") == nof("U501.5"), "U103 %s, U501 %s" % (a103, a501))
        # K6 FET orientation and gate networks
        between = lambda r, x, y: sorted(str(n) for n in c.two_nets(r)) == sorted(str(n) for n in (x, y))
        for d in DOCK:
            q, qn, (r1, r2, r3, r4, r5) = d["q"], d["qn"], d["r"]
            pk, port, line = nof(d["dc"] + ".D"), nof(d["jp"]), nof(d["pin"])
            no("K6 dock %d bypass: P-FET source on the dock's own pack node (the drain net of its charge diode and the shunt), drain through the bypass resistor to the dock's own port" % d["p"],
               nof(q + ".S") == pk == nof(d["sh"]) and between(r1, nof(q + ".D"), port) and nof(q + ".D") not in (pk, port))
            no("K6 dock %d bypass: gate tied to source by %s, to the N-FET drain by %s; N-FET source on GND, gate behind %s on the MCU line, pull-down %s on that line" % (d["p"], r2, r3, r5, r4),
               between(r2, nof(q + ".G"), nof(q + ".S")) and between(r3, nof(q + ".G"), nof(qn + ".D")) and nof(qn + ".S") == "GND" and between(r5, nof(qn + ".G"), line) and between(r4, line, "GND")
               and len({nof(q + ".G"), nof(q + ".S"), nof(q + ".D"), nof(qn + ".D"), nof(qn + ".G"), line}) == 6)
        # K7 each A pack: sense, stage-off and test load all belong to ONE stage and to the MCU pins of that pack
        for h in H3:
            u, line, adc = h["u"], nof(h["off"][2]), nof(h["adc"][2])
            pkn = nof(h["fet"] + ".D")
            no("K7 %s: %s drives %s (gate net) and the node behind it is the pack node %s" % (h["tag"], u, h["fet"], h["pk"]), nof(u + ".6") == nof(h["fet"] + ".G") and pkn == c.node(h["pk"]))
            no("K7 %s: divider top, test load and sense buffer are on that stage's pack node and end on that pack's ADC pin" % h["tag"],
               nof(h["rt1"] + ".1") == pkn and between(h["rt2"], nof(h["rt1"] + ".2"), nof("U351." + h["bin"][0])) and between(h["rb"], nof("U351." + h["bin"][0]), "GND")
               and nof("U351." + h["bin"][1]) == nof("U351." + h["bin"][2]) and between(h["rs"], nof("U351." + h["bin"][1]), adc) and between(h["rl"], pkn, nof(h["q"] + ".D")))
            no("K7 %s: the OV pin of that stage's controller is fed from that pack's MCU line through %s, with %s to GND; the line has its pull-down" % (h["tag"], h["rov"], h["rop"]),
               between(h["rov"], line, nof(u + ".7")) and between(h["rop"], nof(u + ".7"), "GND") and between(h["rpd"], line, "GND") and nof(u + ".7") != "GND")
            no("K7 %s: test FET source GND, gate behind %s on the same line; one-shot FET drain on that gate, source GND, gate on the delay node (%s from the line, %s to GND)" % (h["tag"], h["rg"], h["rd"], h["cd"]),
               nof(h["q"] + ".S") == "GND" and between(h["rg"], line, nof(h["q"] + ".G")) and nof(h["qk"] + ".D") == nof(h["q"] + ".G") and nof(h["qk"] + ".S") == "GND"
               and between(h["rd"], line, nof(h["qk"] + ".G")) and between(h["cd"], nof(h["qk"] + ".G"), "GND"))
        lines = [nof(h["off"][2]) for h in H3] + [nof(d["pin"]) for d in DOCK] + [nof(h["adc"][2]) for h in H3]
        no("K7 the six MCU pins are on six different nets", len(set(lines)) == 6 and None not in lines)
        # K8 values that the arithmetic rests on, read back from the netlist's own value strings
        r114 = c.ohms("R114")
        no("K8 R114 as written gives a no-firmware charge current under one LF-H's maximum on the top of KICHG and tolerance, and is the 22.6 k the arithmetic uses",
           r114 is not None and BQ["kichg"][2] / (r114 / 1e3) / 0.99 < I_MAX and abs(r114 - 22.6e3) < 1.0, "R114 = %s ohm" % r114)
        no("K8 Q106 and R115 are not fitted; R116 is fitted", not c.fitted("Q106") and not c.fitted("R115") and c.fitted("R116"))
        # K9 default-off of the four new MCU lines: the pull-down on the line keeps the gate under the NX138BK threshold with the E9 pad leak
        for ln, ref in [(nof(h["off"][2]), h["rpd"]) for h in H3] + [(nof(d["pin"]), d["r"][3]) for d in DOCK]:
            o = c.ohms(ref)
            no("K9 pull-down %s keeps its MCU line under the NX138BK minimum threshold at 85 C with the E9 pad leak" % ref, o is not None and c.fitted(ref) and E9_LEAK * o < NX["vth_min"][1], "%s ohm" % o)
        if want_mode:
            no("K0 block files are in one state (all of this list absent, or all of it present)", mode in ("applied", "proposal"), mode)
            if mode == "applied":
                now = {n: sorted(v["pins"]) for n, v in nets.items()}, {r: (comps[r].get("value"), bool(comps[r].get("dnp"))) for r in comps}
                diff = sorted(set(n for n in set(now[0]) | set(before[0]) if now[0].get(n) != before[0].get(n)) | set(r for r in now[1] if now[1][r] != before[1].get(r)))
                no("K0 the block files carry exactly this change list (applied state)", not diff, ", ".join(diff[:8]))
        evaluate.mode, evaluate.ctx = mode, c
    except Exception as e:      # a list the checks cannot read is not a pass
        bad.append(("crash", "%s: %s" % (type(e).__name__, e)))
    return bad


evaluate.mode, evaluate.ctx = "?", None
BASE_BAD = evaluate(COMP, RENET, VALCHG, want_mode=True)
MODE, CTX = evaluate.mode, evaluate.ctx
check("the change list passes every check of evaluate() (K0 to K9) on the netlist after it; block files are in the '%s' state" % MODE, not BASE_BAD, "; ".join("%s (%s)" % b for b in BASE_BAD[:4]))
group("every added reference is used once", [(ALLREFS.count(r) == 1, r) for r in ALLREFS])
group("every new net name is free in the block files (proposal state) or is carried by them with this list's pins (applied state: K0)",
      [(MODE == "applied" or not re.search(r"^  \"?%s\"?:" % re.escape(n), INTENT_ALL, re.M), n) for n in list(NEWNET) + list(SHARED)])
check("TLV7022 pin table used here is the one in tlv7022.md (1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC)",
      all(s in rd("state/datasheets/tlv7022.md") for s in ("| 1 | OUTA |", "| 2 | INA- |", "| 3 | INA+ |", "| 4 | VEE |", "| 5 | INB+ |", "| 6 | INB- |", "| 7 | OUTB |", "| 8 | VCC |")))
check("TLV8802 follower pins as B04 uses them (U464: +IN A 3, OUT A 1, -IN A 2; +IN B 5, OUT B 7, -IN B 6; V+ 8, V- 4)",
      all(p in (net_pins(B04, n) or []) for n, p in (("P1_VDIV", "U464.3"), ("P1_VBUF", "U464.1"), ("P1_VBUF", "U464.2"), ("P2_VDIV", "U464.5"), ("P2_VBUF", "U464.7"), ("P2_VBUF", "U464.6")))
      and "U464.8" in B04 and "U464.4" in B04)
check("LM74502 OV is pin 7 and is used as a logic input on the docks already (P1_OV: U401.7)", "| 7 | OV |" in rd("state/datasheets/lm74502.md") and "U401.7" in (net_pins(B04, "P1_OV") or []))
check("ADS1115 AIN2 is pin 6 and its inputs have protection diodes to the rails (ads1115.md p.3, p.29)", "| 6 | AIN2 |" in rd("state/datasheets/ads1115.md") and "The analog inputs feature protection diodes to the supply rails" in rd("state/datasheets/ads1115.md"))


# ---- seeded faults: each is a self-consistent edit of the list (part line and net list change together, because the nets are derived from the part lines)
def _seed(fn):
    c2, r2, v2 = copy.deepcopy(COMP), list(RENET), list(VALCHG)
    by = {x[2]: x for x in c2}
    out = fn(by, r2, v2)
    return evaluate(c2, out[0] if out else r2, out[1] if out else v2)


def _s_tst(by, r, v):
    for ref, pin in (("R355", "2"), ("R365", "2"), ("Q351", "D"), ("Q361", "D")):
        by[ref][5][pin] = "TST_COM"


def _s_swap(ref, p1, p2):
    def f(by, r, v):
        by[ref][5][p1], by[ref][5][p2] = by[ref][5][p2], by[ref][5][p1]
    return f


def _s_set(ref, pin, net):
    def f(by, r, v):
        by[ref][5][pin] = net
    return f


def _s_ov(by, r, v):
    r2 = [(f, b, p, o, {"A1_OV": "A2_OV", "A2_OV": "A1_OV"}.get(n, n)) if p in ("U301.7", "U321.7") else (f, b, p, o, n) for f, b, p, o, n in r]
    return r2, v


def _s_val(ref, new):
    def f(by, r, v):
        return r, [(a, b, rr, o, new if rr == ref else n, d) for a, b, rr, o, n, d in v]
    return f


def _s_text(ref, old, new):
    def f(by, r, v):
        assert old in by[ref][4]
        by[ref][4] = by[ref][4].replace(old, new)
    return f


def _s_mcu(by, r, v):
    return [(f, b, p, o, {"A1_OFF": "A2_OFF", "A2_OFF": "A1_OFF"}.get(n, n)) if b == "B08" else (f, b, p, o, n) for f, b, p, o, n in r], v


SEEDS = [
    ("both test loads on one new net TST_COM (4.4 k between PK_A1 and PK_A2)", _s_tst, "reviewer, missed by revision 1"),
    ("U102 inputs swapped on channel A (pins 2 and 3: cold comparator inverted)", _s_swap("U102", "2", "3"), "reviewer, missed by revision 1"),
    ("U103 IN+ and IN- swapped (charge reads negative)", _s_swap("U103", "9", "10"), "reviewer, missed by revision 1"),
    ("U103 A0 (pin 2) to GND: address 0x40, collides with U501", _s_set("U103", "2", "GND"), "reviewer, missed by revision 1"),
    ("Q406 source and drain swapped", _s_swap("Q406", "S", "D"), "reviewer, missed by revision 1"),
    ("A1_OV on U321.7 and A2_OV on U301.7 (each line opens the other stage)", _s_ov, "reviewer, missed by revision 1"),
    ("R114 new value text '2.26k 1% 0603' (22 A)", _s_val("R114", "2.26k 1% 0603"), "reviewer, missed by revision 1"),
    ("R424.2 on P2_PORT (dock 1 pack node to dock 2 port)", _s_set("R424", "2", "P2_PORT"), "reviewer, caught by revision 1"),
    ("bypass source of dock 1 on BAT_BANK instead of P1_PK", _s_set("Q406", "S", "BAT_BANK"), "reviewer, caught by revision 1"),
    ("stage-off pull-down R356 4.7k instead of 2.2k", _s_text("R356", 'value: "2.2k 1% 0402"', 'value: "4.7k 1% 0402"'), "reviewer, caught by revision 1"),
    ("U102 inputs swapped on channel B (pins 5 and 6)", _s_swap("U102", "5", "6"), "added"),
    ("MCU lines crossed: A1_OFF on GPIO28 and A2_OFF on GPIO27", _s_mcu, "added"),
    ("one-shot FET Q352 drain on the pack node side (A1_TST) instead of the gate", _s_set("Q352", "D", "A1_TST"), "added"),
    ("U351 half B input on the A1 divider (both ADC pins read pack A1)", _s_set("U351", "5", "A1_VDIV"), "added"),
    ("hysteresis feedback R157 on the hot tap instead of pin 5", _s_set("R157", "2", "CHG_TS_HOT"), "added"),
    ("dock 2 wake pull-down R457 to +3V3_AON", _s_set("R457", "2", "+3V3_AON"), "added"),
    ("U103 bus pin on CHG_BAT (charger side of the link)", _s_set("U103", "8", "CHG_BAT"), "added"),
]
SEED_RES = [(name, origin, _seed(fn)) for name, fn, origin in SEEDS]
group("every seeded fault of the change list fails at least one check of evaluate()", [(bool(res), name) for name, origin, res in SEED_RES])


# =================================================================== areas, counts, fragments
def tally(f):
    cs = [c for c in COMP if c[0] == f]
    return len(cs), sum(1 for c in cs if c[6]), sum(CRT[c[3]] for c in cs)


FIND = ["H1", "H2", "H3", "H4", "H5", "H6", "M1"]
TAL = {f: tally(f) for f in FIND}
TOT = tuple(sum(TAL[f][i] for f in FIND) for i in range(3))
H4_UNFIT = 2    # Q106, R115 become footprints only


def nets_of(f, block):
    """Net -> pins of the parts of finding f in block, derived from the part lines (never typed twice)."""
    out = {}
    for c in COMP:
        if c[0] == f and c[1] == block:
            for pn, nt in c[5].items():
                if nt != "NC":
                    out.setdefault(nt, []).append("%s.%s" % (c[2], pn))
    return out


def frag(f, block):
    out = []
    cs = [c for c in COMP if c[0] == f and c[1] == block]
    if cs:
        out.append("# %s, %s: components ADDED (dnp = footprint only)" % (block, f))
        out += ["  %s: %s" % (c[2], c[4]) for c in cs]
    ns = nets_of(f, block)
    rn = [r for r in RENET if r[0] == f and r[1] == block]
    names = list(ns) + [r[4] for r in rn if r[4] not in ns]
    if names:
        out.append("# %s, %s: nets" % (block, f))
        seen_ = set()
        for name in names:
            if name in seen_:
                continue
            seen_.add(name)
            pins = ns.get(name, []) + [r[2] for r in rn if r[4] == name]
            if name in NEWNET:
                out.append("  %s: %s   # NEW, pins: [%s]" % (name, NEWNET[name][2], ", ".join(pins)))
            elif name in SHARED:
                out.append("  %s: add [%s]   # NEW shared net, _shared.yaml: %s" % (name, ", ".join(pins), SHARED[name]))
            else:
                out.append("  %s: add [%s]" % (name, ", ".join(pins)))
        for old in sorted({r[3] for r in rn}):
            out.append("  %s: remove [%s]%s" % (old, ", ".join(r[2] for r in rn if r[3] == old), "   # the net goes" if old.startswith("SPARE_") else ""))
    for _, b, ref, field, new in [t for t in TEXTCHG if t[0] == f and t[1] == block]:
        out.append("# %s, %s: %s of %s becomes: \"%s\"" % (block, f, field, ref, new))
    return out


if "--json" in sys.argv:
    with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8") as fh:
        json.dump(dict(comp=COMP, newnet=NEWNET, shared=SHARED, renet=RENET, valchg=VALCHG, textchg=TEXTCHG, ncadd=NCADD, r23_rows=R23_ROWS), fh, indent=1)

# =================================================================== section 1: H1 (change 1, gated)
S1 = []
B = S1.append
R_PORT_DIV = 215e3 + 215e3 + 66.5e3     # R412 + R413 + R414 (B04_ports.yaml)
check("port divider values read from B04 are 215 k + 215 k over 66.5 k", value_of(B04, "R412").startswith("215k") and value_of(B04, "R413").startswith("215k") and value_of(B04, "R414").startswith("66.5k"))
TVS_LEAK = 2e-6                          # A max, SMDJ15CA (tvs_port_smdj15ca.md p.2, as a2)
wake = {}
for name, vr in (("hold level", V_HOLD), ("absorb level", V_ABS)):
    vpk = vr - LM["vreg"][1] / 1000.0
    i0 = vpk / (R_BYP + BSS["rds"])                               # into a port at 0 V; BSS84 10 ohm max
    iload = lambda v: v / R_PORT_DIV + L502["ishdn"][1] * 1e-6 + TVS_LEAK
    voc = vpk
    for _ in range(30):
        voc = vpk - iload(voc) * (R_BYP + BSS["rds"])
    wake[name] = (vpk, i0, voc, iload(voc))
K_G = R_BGS / (R_BGS + R_BGD)            # share of the pack node across gate-source while pulsed
I_REV = (V_CHG_MAX + V_FULL) / R_BYP
P_REV = I_REV ** 2 * R_BYP
I_REV_CL = (V_CLAMP + V_PORT_CLAMP) / R_BYP
VGS_ON = (K_G * wake["hold level"][0], K_G * V_FULL, K_G * V_CLAMP)
V_ON_MIN = BSS["vth"][1] / K_G
VDS_OFF = (V_CHG_MAX + V_FULL, V_CLAMP + V_FULL, V_CLAMP + V_PORT_CLAMP)
P_GS = ((K_G * V_FULL) ** 2 / R_BGS, (K_G * V_CLAMP) ** 2 / R_BGS)


def sub_i(vgs, vth):
    """NX138BK drain current below threshold: 250 uA at the threshold, one decade per 0.14 V (nx138bk.md Fig. 7, p.8 [curve], 25 C typical slope)."""
    return 250e-6 * 10 ** ((vgs - vth) / NXS["dec"])


# default-off state: DC solve of the wake line and the gate network, pins of the MCU high-impedance
def wake_state(v_rail_on, vpk=V_FULL, vth=NX["vth_min"][1]):
    line = dc_solve([("LINE", "GND", R_WPD), ("LINE", "GATE", R_WG)], {"GND": 0.0}, {"LINE": E9_LEAK if v_rail_on else 0.0})
    i_n = min(max(sub_i(line["GATE"], vth), NX["idss"] * 1e-6), vpk / (R_BGS + R_BGD))
    v = dc_solve([("PK", "G", R_BGS), ("G", "GL", R_BGD)], {"PK": vpk}, {"GL": -i_n})
    return line["LINE"], line["GATE"], i_n, v["PK"] - v["G"]


ST_OFF = wake_state(False)
ST_RST = wake_state(True)
ST_RST_TYP = wake_state(True, vth=0.8)     # typical part: 1 V at 25 C, about 0.8 V at 85 C (Fig. 12 typical line [curve])
V_PORT_LEAK = BSS["idss25"] * 1e-6 * R_PORT_DIV
I_LINE_HI = V33[1] / R_WPD + V33[1] / (R_WG + NXS["rds25"])   # gate draws nothing; second term is zero in DC and kept out below
I_LINE_HI = V33[1] / R_WPD
V_DG_WAKE = (V_CLAMP * R_WPD / (R_BGS + R_BGD + R_WG + R_WPD), V_FULL * R_WPD / (R_BGS + R_BGD + R_WG + R_WPD))
check("H1: bypass resistor with a reversed wing and the rail at its maximum stays under 80 % of 0.25 W while pulsed", P_REV < 0.8 * 0.25, "%.0f mW" % (P_REV * 1000))
check("H1: P-FET gate-source while pulsed at the 26 V clamp is inside 80 % of 20 V", VGS_ON[2] <= 0.8 * BSS["vgs"], "%.1f V" % VGS_ON[2])
check("H1: P-FET gate-source while pulsed is above its 2.0 V maximum threshold and at or above the 5 V of its on-resistance row, at the charger's hold level", VGS_ON[0] >= 5.0, "%.1f V" % VGS_ON[0])
check("H1: the lifted port is above the LM74502 start-up level and above the pack cut-off", wake["hold level"][2] > max(L502["vs_por_rise_max"], V_CUT), "%.2f V" % wake["hold level"][2])
check("H1 default-off: MCU unpowered, the P-FET gate-source is under 1 % of its 0.9 V minimum threshold", ST_OFF[3] < 0.01 * BSS["vth"][0], "%.1f mV" % (ST_OFF[3] * 1000))
check("H1 default-off: MCU in reset with the E9 pad leak, the N-FET gate is under its minimum threshold at 85 C and the P-FET gate-source stays under half its 0.9 V minimum threshold even with a minimum-threshold N-FET at 85 C",
      ST_RST[1] < NX["vth_min"][1] and ST_RST[3] < 0.5 * BSS["vth"][0], "gate %.2f V, P-FET %.2f V" % (ST_RST[1], ST_RST[3]))
check("H1: the wake line's load is inside the default 4 mA drive, so the 2.62 V VOH minimum applies; the N-FET gate is then at or above the 2.5 V of its on-resistance row", I_LINE_HI * 1000 < RP["drive_mA"] and RP["voh_min"] >= NXS["vgs_spec"], "%.2f mA" % (I_LINE_HI * 1000))
check("H1: a drain-gate short of the bypass N-FET leaves the MCU pin under 3.63 V (FT pad limit with IOVDD = 0 V) at the 26 V clamp", V_DG_WAKE[0] < RP["ft_off"], "%.2f V" % V_DG_WAKE[0])
# housekeeping load of a dock pack node fed by a live wing through R424 and the body diode of the bypass FET, port OFF
PKLOAD_TYP = 2 * LM["ishdn"][0] + LM["icath"][0] + 1.0          # uA: two Dd in shutdown, Dc cathode, D404 1 uA typ (a2 SCH_LEAK)
PKLOAD_MAX = 2 * LM["ishdn"][1] + LM["icath"][1] + 7.0          # D404 7 uA hot ASSUMED (a2)
I_WING_BANK = (V_FULL - V_CUT) / R_BYP

B("## 1. H1 (change 1): a dock pack in protection cut-off cannot be recovered. Revision 2: the bypass is GATED")
B("")
B("### 1.1 Why, and why not the always-on bypass of the first issue")
B("")
B("- Port controller U401 / U431 takes its supply (pin 5, VS) from the port side since V4 (`pack_isolation_a2.md` 1.4). A wing whose protection has cut off shows 0 V (`port_switch.md` section 8, item 2), so the controller has no supply and the port cannot be closed. Nothing else joins P1_PK to P1_PORT.")
B("- The first issue of this file copied the A stage's always-on bypass (Q303 / R303). **That broke PRT-004** (`requirements.json`, severity CRITICAL: \"Each B port current-limited and reverse-protected; contacts dead when unmated.\"): an empty dock carried about 13 V behind 4.7 k every daylight hour (review H-1). It was not named there. The reason given for rejecting the gated version (\"it spends two of the four freed digital pins that H3 needs\") was wrong: H3 takes GPIO27 and GPIO28; GPIO29 and GPIO32 were free.")
B("- Revision 2: the bypass conducts only while firmware holds a line high. Two lines, one per dock: P1_WAKE = GPIO29 (pin 37), P2_WAKE = GPIO32 (pin 40) (`rp2350b.md` section 3; `B08_mcu.yaml` SPARE_GPIO29 on TP809, SPARE_GPIO32 on TP810).")
B("")
B("### 1.2 The change: 7 parts per dock, 1 MCU pin per dock")
B("")
B("```yaml")
S1 += frag("H1", "B04")
B("# B08, H1: the two spare nets get their signal names; test pads TP809, TP810 stay on them")
S1 += frag("H1", "B08")
B("```")
B("")
B("Circuit of dock 1 (dock 2 is the same with references + 30): P1_PK -> Q406 source; Q406 drain -> R424 4.7 k -> P1_PORT. Gate: R425 4.7 k to the source, R426 3.3 k to the drain of Q407; Q407 source GND, gate behind R428 22 k on P1_WAKE; R427 2.2 k from P1_WAKE to GND.")
B("")
B("How a wing comes back [calc]: daylight, the charger rail lifts the dock's pack node through its charge diode (%d to %d mV drop, `lm74700-q1.md` p.6). Firmware sees a port that reads 0 V with a rail that is up, and pulses P1_WAKE." % (LM["vreg"][0], LM["vreg"][2]))
B("")
S1 += table(["Charger rail at", "Pack node P1_PK", "P-FET gate-source while pulsed (0.59 x node; threshold 0.9 to 2.0 V, on-resistance row at 5 V: `bss84l.md` p.2)", "Current into a port at 0 V (cut-off pack)", "Voltage on the open terminals (port divider 496.5 k, U401 in shutdown, TVS leakage)", "Against U401 start-up %.1f V max and the %.1f V cut-off" % (L502["vs_por_rise_max"], V_CUT)],
            [[n, "%.2f V" % w[0], "%.1f V" % (K_G * w[0]), "%.2f mA" % (w[1] * 1000), "%.2f V (%.0f uA through the bypass)" % (w[2], w[3] * 1e6), "above both"] for n, w in wake.items()])
B("")
B("- Sequence: pulse -> port terminals at about %.1f V behind 4.7 k -> the pack's protection sees a charger and closes (**pack behaviour NOT ON FILE: no LF-H datasheet; the release voltage and the current it needs are UNVERIFIED**) -> port voltage = pack voltage, U401 has its supply -> firmware arms the port as today and drops P1_WAKE." % wake["hold level"][2])
B("- Firmware rule (not hardware): pulse only when PORT1_VSENSE reads under 1 V and CHG_BUS (U103) is up; end the pulse when the port reads above %.0f V, when it reads negative, or after 2 s; at most one pulse a minute. The bypass switches on for a pack node above %.1f V (%.1f V threshold maximum / %.2f)." % (V_CUT, V_ON_MIN, BSS["vth"][1], K_G))
B("- While pulsed the gate network takes %.2f mA from the pack node (%.0f mW in R425 at 14.6 V, %.0f mW at the 26 V clamp; 0603, 0.1 W ASSUMED) and the line %.2f mA from the 3.3 V rail." % (V_FULL / (R_BGS + R_BGD) * 1000, P_GS[0] * 1000, P_GS[1] * 1000, I_LINE_HI * 1000))
B("")
B("### 1.3 Default-off state: DC solve with the MCU unpowered and in reset [calc]")
B("")
B("Solved by the script (resistor network of the wake line and of the gate divider, MCU pin high-impedance, pack node at %.1f V). The N-FET below its threshold is taken at 250 uA x 10^((VGS - VGSth) / 0.14 V) (`nx138bk.md` Fig. 7, p.8 [curve]; 25 C slope, typical: an estimate, not a limit) and never under its 1 uA leakage row." % V_FULL)
B("")
S1 += table(["State", "P1_WAKE", "Q407 gate", "Q407 drain current taken", "Q406 gate-source", "Against Q406's 0.9 V minimum threshold", "Bypass"], [
    ["MCU unpowered (3.3 V rail dead): FT pad passes \"very little current\" below 3.63 V with IOVDD = 0 V (`rp2350a.md` section 2)", "%.2f V" % ST_OFF[0], "%.2f V" % ST_OFF[1], "%.1f uA (the larger of the 1 uA IDSS row and the sub-threshold estimate, 25 C; hot NOT ON FILE)" % (ST_OFF[2] * 1e6), "%.1f mV" % (ST_OFF[3] * 1000), "%.1f %%" % (ST_OFF[3] / BSS["vth"][0] * 100), "**off**"],
    ["MCU held in reset or blank, rail up, E9 pad leak 120 uA into the line (`rp2350a.md` 6a: typical, no maximum), N-FET with the MINIMUM threshold at 85 C (0.33 V)", "%.2f V" % ST_RST[0], "%.2f V" % ST_RST[1], "%.0f uA [curve]" % (ST_RST[2] * 1e6), "%.2f V" % ST_RST[3], "%.0f %%" % (ST_RST[3] / BSS["vth"][0] * 100), "**off**"],
    ["the same, typical N-FET (about 0.8 V at 85 C)", "%.2f V" % ST_RST_TYP[0], "%.2f V" % ST_RST_TYP[1], "%.1f uA (IDSS row)" % (ST_RST_TYP[2] * 1e6), "%.1f mV" % (ST_RST_TYP[3] * 1000), "%.1f %%" % (ST_RST_TYP[3] / BSS["vth"][0] * 100), "**off**"],
    ["firmware running, line driven low", "0 V", "0 V", "as the first row", "as the first row", "", "**off**"],
    ["firmware pulse: line at 2.62 V or more (VOH minimum, load %.2f mA of the 4 mA drive)" % (I_LINE_HI * 1000), ">= 2.62 V", ">= 2.62 V (2.5 V row: 5 ohm max)", "%.2f mA" % (V_FULL / (R_BGS + R_BGD) * 1000), "%.1f V at 14.6 V" % VGS_ON[1], "", "on"],
])
B("")
B("- **No bypass conducts unless firmware drives its line high.** No resistor leads from any rail to P1_WAKE or to the gate of Q407; R425 holds the P-FET's gate at its source. That is the reason for 4.7 k there (the A stage uses 3.3 M): %.0f uA of sub-threshold current in Q407 would give %.0f V across 3.3 M." % (ST_RST[2] * 1e6, min(ST_RST[2] * 3.3e6, V_FULL)))
B("- An empty dock with the bypass off: the terminals see the off-state leakage of Q406 into the 496.5 k port divider: %.0f mV at the 0.1 uA row (-25 V, 25 C, `bss84l.md` p.2), on top of what the port FETs Q401 / Q402 already leak (`port_switch.md` line 414: the dead-contact claim rests on FET leakage today). **Hot: NOT ON FILE.** The only hot row is 60 uA at -50 V and 125 C, which across 496.5 k is not a bound at all. Dead to a load, yes: 4.7 k and an off FET cannot feed a contact. Dead to a voltmeter at 70 C: not shown." % (V_PORT_LEAK * 1000))
B("- Drain-gate short of Q407 (single part): the MCU pin sees %.2f V at 14.6 V and %.2f V at the 26 V clamp behind R428, against 3.63 V (FT pad, IOVDD = 0 V) [calc]. The bypass is then on for good: the first issue's state for that dock, found by the daylight port reading on an empty dock." % (V_DG_WAKE[1], V_DG_WAKE[0]))
B("")
B("### 1.4 What it does to the isolation guarantee, and the paths that remain")
B("")
B("- **Pack to pack: nothing.** The netlist after this list is walked by the R23 rule of `scripts/intent_rules.py` (every fitted part, every net, whatever its name: section 10, check K2): no path from any pack terminal to another.")
B("- **PRT-004:** with the line low an empty dock is fed by leakage only (1.3). With the line high it is live behind 4.7 k: firmware's rule, 2 s at a time.")
B("- **Residual path 1, an OFF port is still not an open circuit in one direction.** The body diode of Q406 (anode on the drain, `bss84l.md` p.1) lets a live wing feed its own pack node through R424 with the port off and the bypass off. The node's housekeeping loads then come from the wing: %.1f uA typical, %.1f uA worst per dock [calc: two discharge controllers in shutdown, the charge controller's cathode pin, the leak-return Schottky]. If the bank is below that wing, up to %.1f mA flows on through the dock's own discharge diodes into BAT_BANK and the loads (%.1f V against %.1f V, diode drops neglected). Discharge of a wing into the loads, never into another pack. It is the price of a P-FET with its source on the pack node; a series diode in the bypass would remove it (1 part per dock, not drawn)." % (PKLOAD_TYP, PKLOAD_MAX, I_WING_BANK * 1000, V_FULL, V_CUT))
B("- **The other direction is closed, and that removes the dock half of review H-3.** After a dock's discharge diode has shorted and firmware has opened the port, the bank is on P1_PK. Bank to wing would need Q406's channel (off) or its body diode backwards. The 1.4 mA path of the first issue is gone for the docks; what is left is Q406's leakage.")
B("- **Left open by the gate: no recovery without firmware.** A blank or hung MCU never wakes a wing in cut-off. With no firmware the ports are off anyway (latch default), so no dock pack is charged at all in that state (review of V4, M6).")
B("- Pack-present detection: with the bypass off an empty dock reads 0 V in daylight again; the rule of `port_switch.md` section 8 item 2 holds as written.")
B("")
B("### 1.5 Reversed wing [calc]")
B("")
S1 += table(["Case", "Bypass off (default)", "Bypass pulsed"], [
    ["current in R424", "Q406 leakage only: the body diode is reverse biased (drain below source)", "%.1f mA, %.0f mW in R424 (%.0f %% of 0.25 W) for the 2 s of a pulse; firmware ends the pulse on a negative port reading" % (I_REV * 1000, P_REV * 1000, P_REV / 0.25 * 100)],
    ["Q406 drain-source, wing at -14.6 V, rail at its maximum", "%.1f V (%.0f %% of 50 V)" % (VDS_OFF[0], VDS_OFF[0] / BSS["vds"] * 100), "0 V (on)"],
    ["the same with the pack node at the 26 V clamp", "%.1f V (%.0f %%)" % (VDS_OFF[1], VDS_OFF[1] / BSS["vds"] * 100), "%.1f mA" % ((V_CLAMP + V_FULL) / R_BYP * 1000)],
    ["both TVS clamps at once (26.0 V and -24.4 V): surge only", "**%.1f V: %s** the 50 V rating; current limited by R424" % (VDS_OFF[2], "OVER" if VDS_OFF[2] > BSS["vds"] else "inside"), "%.1f mA" % (I_REV_CL * 1000)],
    ["Q406 gate-source", "0 V", "%.1f V at 14.6 V, %.1f V at the 26 V clamp (%.0f %% of 20 V)" % (VGS_ON[1], VGS_ON[2], VGS_ON[2] / BSS["vgs"] * 100)],
    ["port controller U401 and FETs", "unchanged by this list (`pack_isolation_a2.md` 1.4, `port_switch.md`)", "unchanged"],
])
B("")
B("- A reversed wing on a dead pack node (night): Q406 has gate = source = 0 V and stays off; the port divider and the TVS see the wing as before this list.")
B("")
B("### 1.6 Count, area, what stays open")
B("")
B("- **%d parts, all fitted, %.0f mm2 of courtyard** (SOT-23 %s, 1206 %s, 0603 %s, 0402 %s). 2 MCU pins (the first issue: 8 parts, no pin)." % (TAL["H1"][0], TAL["H1"][2], CRT_TXT["pfet"], CRT_TXT["r1206"], CRT_TXT["r0603"], CRT_TXT["r0402"]))
B("- OPEN: whether an LF-H in cut-off releases on %.1f V behind 4.7 k (bench, with a pack driven into cut-off); `port_switch.md` sections 7, 8, 9 not re-run by their owner for VS on the port and for this bypass; Q406 and Q407 leakage hot (not on file); the 50.4 V double-surge row; the firmware pulse rule; residual path 1." % wake["hold level"][2])
B("- Alternative for the owner: rule that PRT-004 allows the always-on bypass (first issue: 4 parts per dock, no pin, recovery with no firmware, live dock pins in daylight). Not recommended: review H-1.")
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

B("- **Firmware, dawn register writes, corrected (review M-2):** EN_PRECHG = 0 is written only while the lowest pack-node reading is above the precharge level (section 4.3 item 7); the other four writes as above.")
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

# T-c with revision 2: the test load of an A stage is on for the one-shot time only, so the fall is computed without it (as a dock: 4.7 k against the 22 k bleed)
FALL_A = FALL_DOCK
check("H3 test T-c (revision 2): opening the culprit lowers the rail reading by at least twice the 8 % threshold with the test load off", min(FALL_DOCK, FALL_A) > 2 * 0.08, "%.1f %%" % (FALL_A * 100))
# stage-off line: OV divider derived from the pin's guaranteed level, not from the rail (review H-2)
TOL = 0.01
K_OV = (R_OVP * (1 - TOL) / (R_OVP * (1 - TOL) + R_OVS * (1 + TOL)), R_OVP / (R_OVP + R_OVS), R_OVP * (1 + TOL) / (R_OVP * (1 + TOL) + R_OVS * (1 - TOL)))
OV_LEAK_V = L502["ov_leak_nA"] * 1e-9 * (R_OVP * R_OVS / (R_OVP + R_OVS))
OV_HI = RP["voh_min"] * K_OV[0] - OV_LEAK_V                    # lowest OV pin level with the line high
OV_HI_MAX = V33[1] * K_OV[2]
K_OV_NEED = (OV[2] + OV_LEAK_V) / RP["voh_min"]              # ratio at which the lowest pin level only just reaches the highest threshold
OV_BLANK = E9_LEAK * R_PD * K_OV[2] + OV_LEAK_V
OV_OPEN = L502["ov_leak_nA"] * 1e-9 * R_OVP
GATE_BLANK = E9_LEAK * R_PD
I_OFF_LINE = (V33[1] / R_PD + V33[1] / (R_OVS + R_OVP) + V33[1] / R_TG)      # steady, line held high: pull-down, OV divider, gate resistor into the one-shot FET
OV_OLD = (None, RP["voh_min"] * 100e3 * 0.99 / (100e3 * 0.99 + 100e3 * 1.01))
LEAK_SHIFT = (2 * R_DT + R_DB) / (R_DT + R_DT * 100e6 / (R_DT + 100e6) + R_DB) - 1      # 100 Mohm across one of the two top parts
check("H3: the stage-off line's steady load is inside the default 4 mA drive, so the 2.62 V VOH minimum applies", I_OFF_LINE * 1000 < RP["drive_mA"], "%.2f mA" % (I_OFF_LINE * 1000))
check("H3: OV pin with the line at the VOH MINIMUM, 1 % parts and the pin's leakage is at least 30 % over the OV rising MAXIMUM (1.333 V)", OV_HI > 1.30 * OV[2], "%.2f V, %.0f %% over" % (OV_HI, (OV_HI / OV[2] - 1) * 100))
check("H3: with a blank MCU and the E9 pad leak, OV stays under half its rising MINIMUM (stage stays enabled)", OV_BLANK < 0.5 * OV[0], "%.2f V" % OV_BLANK)
check("H3: with a blank MCU and the E9 pad leak, the test FET gate stays under the NX138BK minimum threshold at 85 C", GATE_BLANK < NX["vth_min"][1], "%.2f V against %.2f V" % (GATE_BLANK, NX["vth_min"][1]))
check("H3: the 100 k / 100 k divider of the first issue does NOT reach the OV maximum on VOH minimum (the review's H-2 figure)", OV_OLD[1] < OV[2], "%.3f V" % OV_OLD[1])
# test load time limit (one-shot Q352 / Q362)
TAU_OS = (R_TD * 0.99 * C_TD * 0.9, R_TD * C_TD, R_TD * 1.01 * C_TD * 1.1)      # s: 1 % resistor, 10 % capacitor; DC bias and ageing of the capacitor NOT in it (3.5 V on a 25 V part)
IGSS_DROP = NXS["igss5"] * R_TD
I_KILL_OK = (RP["voh_min"] - NXS["vgs_spec"]) / R_TG          # current the one-shot FET may take before the test FET's gate is under 2.5 V
V_K_START = NX["vth_min"][1] - NXS["dec"] * math.log10(250e-6 / I_KILL_OK)      # gate level at which a minimum-threshold part at 85 C takes that current [curve]
T_ON_MIN = -TAU_OS[0] * math.log(1 - V_K_START / V33[1])
V_K_FULL = NXS["vth_cold_max"] + NXS["dec"]                   # maximum-threshold part at -40 C, one decade above its 250 uA point: 2.5 mA, 16 x the gate resistor's current
V_K_END = RP["voh_min"] - IGSS_DROP                           # where the delay node ends
T_ON_MAX = -TAU_OS[2] * math.log(1 - V_K_FULL / V_K_END)
T_REARM = 5 * TAU_OS[2]
I_TEST_OK, I_TEST_SH = V_FULL * f_nom / R_TEST, V_FULL / R_TEST
Q_TEST = (I_TEST_OK * T_ON_MAX / 3.6, I_TEST_SH * T_ON_MAX / 3.6)   # mAh per test
R_TEST_ON = NXS["rds25"] * NXS["rds_hot"]
V_DG_TEST = (V_CLAMP * R_PD / (R_TEST + R_TG + R_PD), V_FULL * R_PD / (R_TEST + R_TG + R_PD))
check("H3 one-shot: the delay node ends above the level at which a maximum-threshold part at -40 C carries ten times its threshold current", V_K_END > V_K_FULL, "%.2f V against %.2f V" % (V_K_END, V_K_FULL))
check("H3 one-shot: the test load is fully on (gate at 2.5 V or more) for longer than the %.0f ms the reading needs, on the earliest column" % T_HOLD, T_ON_MIN * 1000 > T_HOLD, "%.0f ms" % (T_ON_MIN * 1000))
check("H3 one-shot: the test FET on-resistance at 2.5 V, 85 C is under 1 % of the 2.2 k test load", R_TEST_ON < 0.01 * R_TEST, "%.1f ohm" % R_TEST_ON)
check("H3: a drain-gate short of a test FET leaves the MCU pin under 3.63 V (FT pad limit with IOVDD = 0 V) at the 26 V clamp", V_DG_TEST[0] < RP["ft_off"], "%.2f V" % V_DG_TEST[0])
# what a held-off A pack gives up (stage open, test load off): through R303 and Q303 into its own pack node
HELD_NIGHT = (V_FULL / (2 * R_DT + R_DB) * 1e6 + V_FULL / (3.3e6 + 2.2e6) * 1e6 + 2 * LM["ishdn"][0] + LM["icath"][0] + 1.0,
              V_FULL / (2 * R_DT + R_DB) * 1e6 + V_FULL / (3.3e6 + 2.2e6) * 1e6 + 2 * LM["ishdn"][1] + LM["icath"][1] + 7.0 + NX["idss"])
HELD_LOADS = (HELD_NIGHT[0] - 2 * LM["ishdn"][0] + 2 * LM["iq"][0], HELD_NIGHT[1] - 2 * LM["ishdn"][1] + 2 * LM["iq"][1])
check("B03 still has the A stage gate divider 3.3 M / 2.2 M used for the held-off figure", value_of(B03, "R306").startswith("3.3M") and value_of(B03, "R307").startswith("2.2M"))
I_RESID = (V_FULL - V_CUT) / R303            # bank to pack (or back) through R303 once a discharge diode is shorted and the stage is held open
DAYS_RESID = 4.5 / (I_RESID * 24)
I_LINE_BAT = (I_OFF_LINE * 1e6 * TO_BAT[0], I_OFF_LINE * 1e6 * TO_BAT[1])
I_BLANK_SUB = sub_i(GATE_BLANK, NX["vth_min"][1])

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

B("## 3. H3 (change 3): one shorted diode FET or a gate stuck high ends the guarantee silently on the A packs")
B("")
B("### 3.1 The change: per A pack, a node voltage on an ADC pin, a stage-off line, and a test load with a hardware time limit")
B("")
B("Pins: ADC6 (GPIO46, pin 57) = PK_A1, ADC7 (GPIO47, pin 58) = PK_A2, GPIO27 (pin 28) = A1_OFF, GPIO28 (pin 36) = A2_OFF (`B08_mcu.yaml` SPARE nets; `rp2350b.md` section 3). The other two freed pins go to the docks (section 1).")
B("")
B("```yaml")
S3 += frag("H3", "B03")
B("# B08, H3: the four spare nets get their signal names; test pads TP807, TP808, TP811, TP812 stay on them")
S3 += frag("H3", "B08")
B("```")
B("")
B("- Sense: the port divider and follower of `port_switch.md` section 8 with ten-times-larger tops: 1.00 M + 1.00 M over 309 k (ratio %.3f), %.3f V at 14.6 V, %.1f uA from the pack. 12-bit step %.1f mV at the pack. One TLV8802, one half per pack. **Divider part: OPEN.** No 0.1 %% megohm part with moisture or sulfur data is on file (`OPEN_PARTS.md` line 254 leaves the question open for every 0.1 %% thin-film part; REL-004, ground truth 16.1). 100 Mohm of surface leakage across one 1.00 M part moves the reading by %.2f %% = %.0f mV at the pack [calc]: guard ring and coating at layout, and this term is NOT in the error table of 3.2." % (RATIO, TAP_FULL, I_DIV, LSB * 1000, LEAK_SHIFT * 100, LEAK_SHIFT * V_FULL * 1000))
B("- **Stage-off line, re-derived from the pin (review H-2).** The LM74502's OV pin is used as a logic off input (`lm74502.md` section 8, p.18, p.19; rising threshold %.3f / %.2f / %.3f V, p.6), as the docks use it (P1_OV). The first issue computed the pin level from the 3.135 V rail. The RP2350 guarantees VOH = %.2f V minimum at IOVDD 3.3 V and the drive setting's current (`rp2350a.md` section 5, DS p.1337, p.1338; default drive 4 mA, p.1332); the line's steady load here is %.2f mA. With 100 k / 100 k that gives %.3f V at the pin: under the %.3f V maximum. Revision 2: R357 100 k / R358 330 k, ratio %.3f to %.3f with 1 %% parts (the smallest ratio that would only just do is %.3f). **OV pin with the line high: %.2f V minimum [calc: %.2f V x %.3f - %.0f mV of pin leakage], %.0f %% over the %.3f V maximum threshold**; %.2f V at most (3.47 V rail)." % (OV[0], OV[1], OV[2], RP["voh_min"], I_OFF_LINE * 1000, OV_OLD[1], OV[2], K_OV[0], K_OV[2], K_OV_NEED, OV_HI, RP["voh_min"], K_OV[0], OV_LEAK_V * 1000, (OV_HI / OV[2] - 1) * 100, OV[2], OV_HI_MAX))
B("- Blank MCU: the 2.2 k pull-down holds the line at %.2f V with the E9 pad leak (120 uA typical, `gpio_map.md`): OV at %.2f V against %.3f V minimum, so the stage stays enabled. Series path open: OV sits on 330 k, %.0f mV with its 110 nA leakage." % (GATE_BLANK, OV_BLANK, OV[0], OV_OPEN * 1000))
B("- **Test load with a hardware time limit (review H-3).** The first issue put the 2.2 k load on for as long as the stage was held off: 2.1 mA from a healthy pack for the rest of the deployment. Revision 2: the test FET Q351's gate is fed from the line through R359 22 k; a second FET Q352 has its gate on a delay node (R360 2.2 M, C353 4.7 uF, %.1f s) and pulls Q351's gate to ground once that node has charged. No MCU pin is spent. [calc]:" % TAU_OS[1])
B("")
S3 += table(["Quantity", "Value", "Basis"], [
    ["test load fully on (Q351 gate at 2.5 V or more: 5 ohm max, %.1f ohm at 85 C) from the rising edge for at least" % R_TEST_ON, "**%.0f ms** (the reading is taken at %.0f ms)" % (T_ON_MIN * 1000, T_HOLD),
     "Q352 may take %.1f uA before the gate is under 2.5 V; a minimum-threshold part at 85 C takes that at %.2f V [curve]; delay node from 0 V toward 3.47 V, time constant at its minimum %.1f s" % (I_KILL_OK * 1e6, V_K_START, TAU_OS[0])],
    ["test load off again after at most", "**%.0f s**" % T_ON_MAX, "maximum-threshold part at -40 C (%.2f V [curve]) plus one decade of current = %.2f V; node heading for %.2f V (VOH minimum less %.2f V across 2.2 M at the 0.3 uA gate-leakage maximum); time constant at its maximum %.1f s" % (NXS["vth_cold_max"], V_K_FULL, V_K_END, IGSS_DROP, TAU_OS[2])],
    ["charge taken by one test", "%.3f mAh healthy, %.3f mAh across a shorted diode" % Q_TEST, "%.1f mA / %.1f mA for the longest on-time" % (I_TEST_OK * 1000, I_TEST_SH * 1000)],
    ["line must be low before the next test for", "%.0f s (firmware: one test per pack per night; a second rising edge sooner gives a shorter load time, the node then reads as shorted: a false alarm, not a missed fault)" % T_REARM, "5 time constants of the delay node"],
    ["drain-gate short of Q351: voltage at the MCU pin", "%.2f V at 14.6 V, %.2f V at the 26 V clamp" % (V_DG_TEST[1], V_DG_TEST[0]), "pack node behind 2.2 k, then R359 22 k against the 2.2 k pull-down; limit 3.63 V (FT pad with IOVDD = 0 V), 5.5 V with IOVDD present (`rp2350a.md` section 3)"],
])
B("")
B("- **Residual drain of a pack that is HELD offline** (line high, one-shot expired, pack healthy): the pack feeds its own node through R303: the sense divider and the bypass gate divider of that node, two discharge controllers and the charge controller's cathode pin: **%.0f to %.0f uA with the loads off, %.0f to %.0f uA with the loads on** (the two discharge controllers are then enabled, 80 / 130 uA each, `lm74700-q1.md` p.6) [calc]. It was 2.1 mA. A 4.5 Ah pack lasts years at that." % (HELD_NIGHT[0], HELD_NIGHT[1], HELD_LOADS[0], HELD_LOADS[1]))
B("- **Cost of holding a line high, on the bank:** %.2f mA from the 3.3 V rail (2.2 k pull-down, the gate resistor into Q352, the OV divider) = %.0f to %.0f uA at the battery. With one A pack held offline the board is over the 1 mA idle requirement (PWR-010) by that alone, until the site visit." % (I_OFF_LINE * 1000, I_LINE_BAT[0], I_LINE_BAT[1]))
B("- Blank A2-stepping MCU: both test FET gates sit at %.2f V (pad leak across 2.2 k), under the 0.33 V minimum threshold at 85 C but not at zero: a minimum-threshold part then passes about %.0f uA [curve] from its pack. Typical part: under the 1 uA leakage row. The one-shot does not help here (review L-1)." % (GATE_BLANK, I_BLANK_SUB * 1e6))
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

B("### 3.3 What firmware does when a test fails, and what is left connected (corrected: review H-3)")
B("")
B("- **A pack (T-a, T-c):** hold An_OFF high: that stage is open and stays open. Only if another pack is connected; the last pack is never switched off (firmware rule, no hardware interlock: review M-8). The test load switches itself off within %.0f s. Alarm to the Pi and in the log." % T_ON_MAX)
B("- **Dock (T-b, T-c):** open the port (existing latch). Alarm.")
B("- **The state after a detected fault is NOT \"isolated again\".** The first issue said so; it was wrong for the A packs. With the discharge diode of an A pack shorted, PK_An = BAT_BANK. The stage's own recovery bypass (Q303 / R303, Q323 / R323 in `B03_hub.yaml`: on whenever the node is above 1.5 to 3.3 V) then joins the bank to that pack through 4.7 k for as long as the fault lasts: **up to %.1f mA in either direction** [calc: (%.1f - %.1f) V / 4.7 k], %.0f mAh a day, a 4.5 Ah pack moved in %.0f days. It is three orders of magnitude under the unlimited current of the fault itself, and it is not zero. Removing it needs the A stage's bypass gated as the docks' now are: two more MCU pins, and none is free (GPIO24 / GPIO25 are held for the boost, D-026 item 1). Not drawn. **A detected A-pack fault therefore needs a site visit; the figure to give the owner is %.0f days for a full pack's worth, at the largest difference.**" % (I_RESID * 1000, V_FULL, V_CUT, I_RESID * 24 * 1000, DAYS_RESID, DAYS_RESID))
B("- Docks: after the port is opened nothing but leakage joins the bank to the wing (section 1.4).")
B("- Between a fault and the test that finds it: not isolated at all (3.4 item 2).")
B("")
B("### 3.4 What stays undetected")
B("")
B("1. **Everything, with firmware down.** Detection is firmware. The hardware guarantee is still one part deep.")
B("2. **The time until the next test.** T-a runs at night: a discharge diode that shorts at 09:00 joins that A pack to the bank until dark. The current is limited by the pack protections (7 A) and the fuses only. T-b and T-c are continuous at night.")
B("3. **Leak paths, not shorts.** T-a sees a path under about %.2f to %.2f kohm (pack absent / pack at the bank's voltage). A path above that passes up to %.0f mA at the largest pack difference [calc: %.1f V / %.2f kohm]. T-b sees %.2f A and more." % (RL_ABS / 1000, RL_EQ / 1000, I_UNDET * 1000, V_FULL - V_CUT, RL_ABS / 1000, I_NIGHT + E_D0))
B("4. A fault on the only connected pack (no test is run; no other pack to charge).")
B("5. One open gate drive in a discharge pair (the other FET carries it at 61 to 103 mV: by design, found by production test T13 only).")
B("6. **An open gate drive at a charge diode (H6) and a discharge pair on its body diodes: tests T-d and T-e of 3.2 are NOT relied on.** On the worst-case sum T-d is %s (margins %+.0f / %+.0f mV) and T-e is %s (%+.0f / %+.0f mV); two terms of the error are ASSUMED and the divider's humidity term is missing (3.1). They stay in the table as what firmware can try; no finding is narrowed by them (review H-5)." % (V_OK, m_lo * 1000, m_hi * 1000, V_DD_OK, m_dd_lo * 1000, m_hi * 1000))
B("")
B("### 3.5 New ways to fail that this circuit adds (single parts)")
B("")
B("- An_OFF stuck high (firmware fault, pin fault): a healthy A pack is offline, at the residual drain of 3.1. Both lines high with no dock: the board browns out, the MCU resets, the pull-downs release both stages. In daylight the PV leg keeps the MCU up, so a hung MCU with both lines high holds both A packs off the loads all day: no hardware interlock (review M-8).")
B("- Q351 / Q361 shorted drain to source: %.1f mA from that pack for good (%.0f mAh a day), not visible to any instrument. Listed as accepted risk, not closed. Q351 drain to gate: 3.1 table, last row." % (V_FULL / R_TEST * 1000, V_FULL / R_TEST * 24 * 1000))
B("- Q352 / Q362 shorted drain to source: the test load never comes on (T-a then reads a healthy node as shorted: false alarm). C353 / C363 with lost capacitance: a shorter load time, the same false alarm. Q352 / Q362 open or R360 / R370 open: the test load is back on the hold-off line, the first issue's 2.1 mA.")
B("- R355 / R365 or the test FET open: T-a reads a healthy node as shorted (alarm, pack taken offline for no reason). Fail-safe for isolation, not for availability.")
B("- U351 output stuck low: T-a reads \"healthy\" for ever; stuck high: a healthy pack is taken offline (review M-8). U351 inputs shorted together: the two A packs are joined through 4 Mohm: %.1f uA at the largest difference, under the FET's own 10 uA leakage maximum [calc]." % BUF_COUPLE)
B("- U301 / U321 pin 7 leaves GND: OV now sits on 330 k to GND (%.0f mV with the pin's leakage). What current OV draws with VS negative (reversed pack) is NOT ON FILE (inside its rating, `lm74502.md` p.4): the 100 k series part limits it to 0.15 mA [calc]." % (OV_OPEN * 1000))
B("")
B("### 3.6 Count, area, open items, alternatives")
B("")
B("- **%d parts, all fitted, %.0f mm2 of courtyard.** MCU pins: 2 ADC + 2 digital. Idle: section 8.2." % (TAL["H3"][0], TAL["H3"][2]))
B("- OPEN: the divider part (3.1); the one-shot is my own circuit (bench: on-time at -40, 25 and 85 C; capacitor DC bias and ageing are not in the %.0f ms figure); the 1.4 mA residual path (3.3); the production calibration step and its storage; RP2350 ADC drift (not on file); the owner's answers (section 9)." % (T_ON_MIN * 1000))
B("- Rejected, 1: two FETs in series in every diode position (true single-fault tolerance for shorts): 12 more FETs, 12 more controllers and their 12 pump capacitors: %d parts and %.0f mm2 of courtyard at least, twice the conduction loss," % (36, 12 * SER_A) + " and it makes the open-gate case (H6) twice as likely. Not asked for (D-028 item 3a).")
B("- Rejected, 2: the test load on its own MCU line (no one-shot, 8 parts fewer). Needs a pin: only GPIO24 / GPIO25 (held for the boost) and GPIO14 (still wired to the footprints of the 8 A state, section 4) could give one. For the owner if he gives up one of those.")
B("- Rejected, 3: the two ADC pins alone, no stage-off line. Static voltages do not separate a short from a healthy pack, and after an alarm firmware could do nothing about an A pack.")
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

ITERM_226, ITERM_165, ITERM_301 = (tuple(x * BQ["iterm_frac"] for x in y) for y in (I_226, I_165, I_301))
KP = [(r, ichg(r)) for r in (10.0, 5.0, 3.33)]
check("H4: KICHG is specified at RICHG = 10 k, 5 k and 3.33 k only (bq25756.md / SLUSEN5A p.8)", "RICHG = 10 k, 5 k and 3.33 k (p.8)" in rd("state/datasheets/bq25756.md") and "RICHG = 10k\u03a9, 5k\u03a9," in BQ_TXT and "and 3.33k\u03a9" in BQ_TXT)
check("H4: no resistor inside the specified KICHG points gives a no-firmware current under one LF-H's maximum (the smallest specified current is over it)", KP[0][1][0] > I_MAX, "%.2f A at 10 k" % KP[0][1][0])
check("H4: the pin termination current at 22.6 k is under the 0.25 A minimum of the termination range (stated, not hidden)", ITERM_226[2] < 0.25, "%.2f A" % ITERM_226[2])
B("### 4.3 The change: the pin sets one pack's standard rate; anything higher is a register state that the charger's own watchdog ends")
B("")
B("```yaml")
B("# B01, H4: value and fitted state only; no part added")
B("  R114: value \"16.5k 1%% 0603\" -> \"22.6k 1%% 0603\"   # ICHG pin: %.2f / %.2f / %.2f A by KICHG; NOT VERIFIED at this value (4.4)" % I_226)
B("  Q106, R115: dnp: true   # the GPIO-switched second ICHG resistor is not fitted")
B("  R116: stays fitted   # revision 2 (review L-4): it holds CHG_ICHG_HI (GPIO14) low, so the unused MCU pin does not end on an empty pad")
S4 += frag("H4", "B01")
B("```")
B("")
B("The rule, with numbers:")
B("")
B("1. **Hardware default, no firmware: %.2f / %.2f / %.2f A by arithmetic, NOT VERIFIED** (4.4)." % I_226)
B("2. **More than that only by register:** firmware clears EN_ICHG_PIN (REG0x18 bit 7) and writes ICHG_REG (REG0x02, 50 mA steps). Both are reset by the charger's watchdog (40 s at power-up, `bq25756.md` section 6, p.39, p.42, p.44): if firmware stops kicking it, the pin limit is back within %.0f s. No GPIO holds the high state, so no stuck pin and no pad leak can." % BQ["wd_s"])
B("3. **When the register state may be entered:** watchdog enabled and kicked at least every 10 s; U103 and both port current readings valid; no isolation alarm; every pack that is taking charge inside 0 to 45 C.")
B("4. **What firmware regulates:** the largest per-pack figure, to the standard rate %.2f A. Per-pack figures: dock 1, dock 2 (port sense), and the A side as one figure = U103 current minus the two docks. ICHG_REG goes up one step while all three are under %.2f A and down by the excess at once when one is over. Ceiling %.2f A." % (B_PACK, B_PACK, I_SET_MAX))
B("5. **Worst case into one pack while the loop is settled** [calc]: a dock %.2f A; an A pack %.2f A (the whole A-side figure in one pack, plus 5 %% of the setting (p.8) and both port errors). Both under %.2f A." % (DOCK_WORST, A_WORST, I_MAX))
B("6. **Worst case while it is not:** a pack drops out and the setting goes into the one that is left: up to %.2f A for one loop period (1 s); if firmware dies at that moment, for %.0f s: %.3f Ah, then the pin limit. Whether the pack's own protection objects is NOT ON FILE." % (I_SET_MAX, BQ["wd_s"], EXPO_AH))
B("7. **Firmware, dawn register writes (section 2.2), corrected (review M-2):** EN_PRECHG = 0 removes trickle and precharge for every pack until the next dawn (the bit is reset by REG_RESET only). Write it only while the lowest pack-node reading (PK_A1, PK_A2, the two ports) is above the precharge level; the LF-H's precharge requirement is NOT ON FILE, so the level is the charger's own default until the pack datasheet is on file.")
B("")
B("### 4.4 What is NOT verified at 22.6 k (review H-4), and whether a specified value would do")
B("")
S4 += table(["RICHG", "Inside the points at which KICHG is specified (10 k, 5 k, 3.33 k: `bq25756.md` 5.2, SLUSEN5A p.8)?", "Charge current min / nominal / max by KICHG 48 / 50 / 52 A kohm, 1 % part", "Against one LF-H (%.2f A maximum, %.2f A standard; D-018, UNVERIFIED)" % (I_MAX, I_STD), "Pin termination, 10 % (p.24), against the 0.25 A minimum of the termination range (p.9)"],
            [["%.3g k" % r, "**yes**", "%.2f / %.2f / %.2f A" % i, "**%.2f x the maximum: not acceptable**" % (i[0] / I_MAX), "%.2f to %.2f A: inside" % (i[0] * 0.1, i[2] * 0.1)] for r, i in KP]
            + [["16.5 k (today)", "no", "%.2f / %.2f / %.2f A" % I_165, "%.0f %% of the maximum" % (I_165[2] / I_MAX * 100), "%.2f to %.2f A: inside" % (ITERM_165[0], ITERM_165[2])],
               ["**22.6 k (this change)**", "**no: NOT VERIFIED**", "%.2f / %.2f / %.2f A **by arithmetic only**" % I_226, "%.0f %% of the maximum, if the figure holds" % (I_226[2] / I_MAX * 100), "**%.2f to %.2f A: BELOW the range minimum** (accuracy at 0.25 A is +/-50 %%, p.9)" % (ITERM_226[0], ITERM_226[2])],
               ["30.1 k (H6 column)", "no: NOT VERIFIED", "%.2f / %.2f / %.2f A by arithmetic only" % I_301, "%.0f %% of the maximum, if the figure holds" % (I_301[2] / I_MAX * 100), "%.2f to %.2f A: below the range minimum" % (ITERM_301[0], ITERM_301[2])]])
B("")
B("- **No value inside the specified points gives an acceptable no-firmware current.** The largest specified resistor, 10 k, is 5 A: %.2f A at the bottom of its tolerance, over one LF-H's %.2f A maximum. Every value that suits one pack is outside the points the datasheet states; the board's present 16.5 k is as well." % (KP[0][1][0], I_MAX))
B("- So \"%.2f A maximum\" is **not a datasheet figure**. The +/-4 %% is stated for 5, 10 and 15 A; the I2C setting is +/-5 %% at 2 A (p.8), a different path. Every number of this file that rests on it is conditional: the %.0f %% margin to the pack's maximum, the body-diode temperatures of section 6, the restart figures of section 2." % (I_226[2], (1 - I_226[2] / I_MAX) * 100))
B("- **Termination with no firmware is below the stated range.** Whether the charger terminates at 0.2 A, clamps to 0.25 A or does not terminate is NOT ON FILE.")
B("- **Two bench steps added** to the EVM afternoon (`pack_isolation_a2.md` 5.3): (a) RICHG = 22.6 k and 30.1 k on the EVM, POR defaults, electronic load at 12.8 V: charge current, three readings each; (b) the same set-up, load current stepped down: the current at which charging terminates, and whether it restarts.")
B("")
B("- Parts: none added, %d fewer fitted. Area: none." % H4_UNFIT)
B("- OPEN: no hardware limit per pack (a firmware defect that writes a large ICHG_REG while kicking the watchdog is bounded only by the panel and the 7 A input limit); the LF-H datasheet; FWH-002 and PWR-003 (\"ICHG resistor sets an 8 A hard ceiling\") no longer describe the board: the owner's wording, not changed here. The rule rows for the 3.03 A default and the 8 A state in `rules.yaml` are left as they are and fail (section 8.3).")
B("- Rejected: keep the GPIO-switched 8 A state with a stiffer pull-down. A pin left high by hung firmware still means %.1f A into one pack with no time limit. Also rejected: a current limiter per pack in hardware (four more sense and control stages: not sized)." % I_8A[2])
B("")

# =================================================================== section 5: H5 (change 5)
S5 = []
B = S5.append
F_COLD, F_HOT = (RS_MID + RS_BOT) / (RS_TOP + RS_MID + RS_BOT), RS_BOT / (RS_TOP + RS_MID + RS_BOT)
SLOPE = (37.9e-3 / 4.8, 35.3e-3 / 4.8)       # fraction of REGN per C at the cold and hot thresholds (two_pack_a.md 4.2: 37.9 / 35.3 mV per C at REGN 4.8 V)
check("two_pack_a.md still carries the slopes used here", "37.9 mV per C" in rd("state/calcs/two_pack_a.md") and "35.3 mV per C" in rd("state/calcs/two_pack_a.md"))
check("B01 still has the TS divider this copies (R119 9.09k, R120 226k), and R145 + R154 make the R120 value within 0.1 %", value_of(B01, "R119").startswith("9.09k") and value_of(B01, "R120").startswith("226k") and abs((RT2A + RT2B) / 226e3 - 1) < 0.001)
check("ts_lead_protection.md still gives 5.47 V / 5.73 V / -0.40 V for the protected option", all(x in rd("state/calcs/ts_lead_protection.md") for x in ("**+5.47 V**", "**+5.73 V**", "**-0.40 V**")))


def a1_trip(frac):
    lo, hi = -30.0, 80.0
    for _ in range(60):
        mid = (lo + hi) / 2
        rp = 1.0 / (1.0 / 226e3 + 1.0 / ntc_r(mid))
        if rp / (rp + 9.09e3) > frac:
            lo = mid
        else:
            hi = mid
    return lo


A1_COLD, A1_HOT = a1_trip(BQ["t1"]), a1_trip(BQ["t5"])
A1_CASES = (A1_COLD + 0.3, 25.0, A1_HOT - 0.7)
TR = {}
for ta1 in A1_CASES:
    TR[ta1] = dict(cold=ts2_trip(CTX, "cold", ta1), cold_rel=(ts2_trip(CTX, "cold", ta1, CMP["vol"][1]), ts2_trip(CTX, "cold", ta1, 0.0)),
                   hot=ts2_trip(CTX, "hot", ta1), hot_rel=(ts2_trip(CTX, "hot", ta1, CMP["vol"][1]), ts2_trip(CTX, "hot", ta1, 0.0)))
COLD_RNG = (min(v["cold"] for v in TR.values()), max(v["cold"] for v in TR.values()))
HOT_RNG = (min(v["hot"] for v in TR.values()), max(v["hot"] for v in TR.values()))
HY_C = (min(min(v["cold_rel"]) - v["cold"] for v in TR.values()), max(max(v["cold_rel"]) - v["cold"] for v in TR.values()))
HY_H = (min(v["hot"] - max(v["hot_rel"]) for v in TR.values()), max(v["hot"] - min(v["hot_rel"]) for v in TR.values()))


def string_tol(which):
    worst = 0.0
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1):
                t, m, bo = RS_TOP * (1 + a * 0.001), RS_MID * (1 + b * 0.001), RS_BOT * (1 + c * 0.001)
                f = (m + bo) / (t + m + bo) if which == "c" else bo / (t + m + bo)
                worst = max(worst, abs(f - (F_COLD if which == "c" else F_HOT)))
    return worst


TOL_C = string_tol("c") / SLOPE[0] + CMP["vos"] / BQ["regn"][0] / SLOPE[0]
TOL_H = string_tol("h") / SLOPE[1] + CMP["vos"] / BQ["regn"][0] / SLOPE[1]
# what the two feedback resistors do to pack A1's own channel: TS fraction at A1's own thresholds, for pack A2 anywhere in its window
ts_net = CTX.net_of("U101.8")
A1_SHIFT_C = max(abs(ts2_volts(CTX, t2, A1_COLD)[ts_net] / 5.0 - BQ["t1"]) for t2 in (0.5, 25.0, 44.5)) / SLOPE[0]
A1_SHIFT_H = max(abs(ts2_volts(CTX, t2, A1_HOT)[ts_net] / 5.0 - BQ["t5"]) for t2 in (0.5, 25.0, 44.5)) / SLOPE[1]
I_STRING = BQ["regn"][2] / ((RS_TOP + RS_MID + RS_BOT) * 1e3) * 1e6
I_SINK = BQ["regn"][2] / 9.09e3 * 1e3
TS_LOW = CMP["vol"][1] / BQ["regn"][0]
I_REGN_ADD = I_STRING / 1000 + BQ["regn"][2] / 9.09e3 + 0.02
TAU_IN = R_IN * 100e-9
K_ADS = RT2B / (RT2A + RT2B)
ADS_LOAD = 1 - (1 / (1 / RT2B + 1 / ADS["z2048"])) / RT2B
V_ADS = {t: ts2_volts(CTX, t, 25.0)[CTX.net_of("U465.6")] for t in (0.0, 25.0, 45.0)}
V_ADS_OPEN = BQ["regn"][2] * (RT2A + RT2B) / (RT1 + RT2A + RT2B) * K_ADS
I_ADS_FAULT = (V_CLAMP - (V33[0] + ADS["abs_over"])) / RT2A
ADS_ERR = (0.04 * F_COLD / SLOPE[0], 0.04 * F_HOT / SLOPE[1])      # REGN is not measured: 4.8 to 5.2 V = +/-4 %
I_IN_NEG = (V_FULL - 0.3) / R_IN
check("H5: pack A2's cold cut-off is never colder than pack A1's own by more than 0.15 C and never more than 2 C warmer, for pack A1 anywhere in its window (nominal values)",
      A1_COLD - 0.15 <= COLD_RNG[0] and COLD_RNG[1] <= A1_COLD + 2.0, "%.2f to %.2f C against %.2f C" % (COLD_RNG[0], COLD_RNG[1], A1_COLD))
check("H5: pack A2's hot cut-off is never hotter than pack A1's own by more than 0.15 C and never more than 2 C cooler (nominal values)",
      A1_HOT - 2.0 <= HOT_RNG[0] and HOT_RNG[1] <= A1_HOT + 0.15, "%.2f to %.2f C against %.2f C" % (HOT_RNG[0], HOT_RNG[1], A1_HOT))
check("H5: hysteresis is at least 0.5 C on both channels in every case", min(HY_C[0], HY_H[0]) >= 0.5, "cold %.2f C, hot %.2f C" % (HY_C[0], HY_H[0]))
check("H5: the feedback resistors move pack A1's own cut-offs by less than 0.2 C", max(A1_SHIFT_C, A1_SHIFT_H) < 0.2, "cold %.2f C, hot %.2f C" % (A1_SHIFT_C, A1_SHIFT_H))
check("H5: TS held low by the comparator is under the hot fraction", TS_LOW < BQ["t5"], "%.0f %% against %.1f %%" % (TS_LOW * 100, BQ["t5"] * 100))
check("H5: the ADS1115 tap stays under the 3.3 V rail minimum in use, and its input clamp carries under 2 % of its 10 mA limit with the lead on a pack terminal at the 26 V clamp", V_ADS_OPEN < V33[0] and I_ADS_FAULT < 0.02 * ADS["i_max"], "%.2f V, %.2f mA" % (V_ADS_OPEN, I_ADS_FAULT * 1000))
check("H5: with the lead at -14.6 V and no clamp fitted, the current in each comparator input clamp is under 10 % of its 10 mA limit", I_IN_NEG * 1000 < 0.1 * CMP["clamp_mA"], "%.2f mA" % (I_IN_NEG * 1000))
# production test: decade box on J102, values 1.5 C outside each trip point and 1.5 C inside each release point
BOX = dict(cold_trip=ntc_r(COLD_RNG[0] - 1.5 - TOL_C), cold_rel=ntc_r(max(max(v["cold_rel"]) for v in TR.values()) + 1.5 + TOL_C),
           hot_trip=ntc_r(HOT_RNG[1] + 1.5 + TOL_H), hot_rel=ntc_r(min(min(v["hot_rel"]) for v in TR.values()) - 1.5 - TOL_H))

B("## 5. H5 (change 5): one NTC gates four packs; the second A pack has no temperature input")
B("")
B("### 5.1 What the charger offers")
B("")
B("- One TS input (`bq25756.md` 5.7, p.26, concern 8). Outside its cold and hot fractions of REGN (%.2f %% and %.3f %%) charging is suspended: for every pack, because there is one charger." % (BQ["t1"] * 100, BQ["t5"] * 100))
B("- Switching a charge diode off does not stop charge into that pack: with EN low the current goes through the body diode (`lm74700-q1.md` section 6, p.15).")
B("- With no firmware only A1 and A2 are charged (the ports are off). So those two need hardware; the docks rest on firmware, which already reads their NTCs (ADS1115 U465, `wing_ntc.md`).")
B("")
B("### 5.2 The change: A2's NTC on a window comparator that pulls TS low, with filter, hysteresis and a reading of the node")
B("")
B("```yaml")
S5 += frag("H5", "B01")
S5 += frag("H5", "B04")
S5 += frag("H5", "B03")
B("```")
B("")
B("- A2's NTC gets its own copy of the TS divider from REGN: R144 9.09 k, and R145 182 k + R154 44.2 k = 226.2 k in place of one 226 k part, so that the lower part gives a tap for the ADS1115 (0.195 x the node).")
B("- Threshold string from REGN: %.3g k / %.3g k / %.3g k (E96, 0.1 %%): taps at %.2f %% and %.2f %% of REGN [calc: best of the E96 triples searched by the script]. The cold tap is the charger's own %.2f %%. The hot tap is set %.2f %% of REGN above the charger's %.3f %%: the feedback resistor R157 pulls pin 5 up by that much when pack A1 is at its cold limit, and the hot cut-off must not be late in that case." % (RS_TOP, RS_MID, RS_BOT, F_COLD * 100, F_HOT * 100, BQ["t1"] * 100, (T_HOT - BQ["t5"]) * 100, BQ["t5"] * 100))
B("- Channel A (pins 1, 2, 3): output low when the A2 node (pin 2, behind R150) is above the cold tap (pin 3, behind R158). Channel B (pins 5, 6, 7): output low when the node (pin 5, behind R155) is below the hot tap (pin 6). Either low output holds CHG_TS at %.2f V or less (%.2f mA through R119; `tlv7022.md` p.8), %.0f %% of REGN: under the hot fraction, so the charger suspends, as for a hot pack A1." % (CMP["vol"][1], I_SINK, TS_LOW * 100))
B("- **Input filter** (review M-1): 47 k and 100 nF at each signal input, %.1f ms; 100 nF on each tap. The NTC lead leaves the board and REGN also feeds the gate drivers (R127)." % (TAU_IN * 1000))
B("- **Hysteresis** (review M-1): the part's own is 2 / 7.2 / 15 mV (`tlv7022.md` p.8), 0.04 to 0.3 %% of REGN; the charger's own is 1.25 %% (73.25 %% rising, 72.0 %% falling). Added: R156 3.3 M from CHG_TS to pin 3, R157 2.2 M from CHG_TS to pin 5. When an output pulls CHG_TS low, pin 3 falls (channel A stays tripped) and pin 5 falls (channel B stays tripped). The outputs are open drain, so the feedback's high level is pack A1's own TS voltage: the size of the effect depends on pack A1's temperature. Solved on the netlist's own values [calc: resistor network, 10 k NTC with B = 3380 ASSUMED on both leads, REGN 5.0 V, output low at 0 to %.2f V]:" % CMP["vol"][1])
B("")
S5 += table(["Pack A1 at", "A2 cold cut-off (charging stops below)", "released above", "A2 hot cut-off (charging stops above)", "released below"],
            [["%.1f C" % ta1, "%.2f C" % v["cold"], "%.2f to %.2f C" % (min(v["cold_rel"]), max(v["cold_rel"])), "%.2f C" % v["hot"], "%.2f to %.2f C" % (min(v["hot_rel"]), max(v["hot_rel"]))] for ta1, v in TR.items()]
            + [["**pack A1's own channel (charger, same NTC model)**", "**%.2f C**" % A1_COLD, "%.2f C (72.0 %%)" % a1_trip(0.72), "**%.2f C**" % A1_HOT, "not computed (the rising fraction of T5 is not used here)"]])
B("")
B("- A2 cold cut-off %.2f to %.2f C, hot cut-off %.2f to %.2f C: on the safe side of pack A1's own or within 0.15 C of it. Hysteresis %.1f to %.1f C (cold), %.1f to %.1f C (hot). On top: +/-%.2f C (cold) and +/-%.2f C (hot) for the 0.1 %% string and the comparator's 8 mV offset, and the NTC's own tolerance (part still not chosen, `B01_charger.yaml` J101 note)." % (COLD_RNG[0], COLD_RNG[1], HOT_RNG[0], HOT_RNG[1], HY_C[0], HY_C[1], HY_H[0], HY_H[1], TOL_C, TOL_H))
B("- What the feedback costs pack A1's own channel: its cut-offs move by at most %.2f C (cold) and %.2f C (hot) [calc]." % (A1_SHIFT_C, A1_SHIFT_H))
B("- **The feedback is my own circuit.** The datasheet shows external hysteresis for the push-pull part only (`tlv7022.md` p.17, p.18). Bench: no chatter with the A2 node swept slowly through both thresholds, charger running.")
B("- Everything is a ratio of REGN and is supplied from REGN, which is off without PV (p.21): **nothing at night.** By day %.2f mA more from REGN (string %.0f uA, the second divider, the comparator) against its 70 mA limit (p.11). TI's FAQ advises against powering \"an external device\" from REGN (`refs/web/ti_e2e/1357460.txt`); the note on CHG_REGN in B01 (\"Not for any other load\") is for that block's author to reword." % (I_REGN_ADD, I_STRING))
B("")
B("### 5.3 Input protection: one ruling now covers the TS pin and both comparator inputs [calc]")
B("")
B("TLV7022 inputs: absolute maximum 7 V, \"diode-clamped to VEE\" only, no clamp to VCC; high impedance is stated up to 5.5 V whatever VCC is (`tlv7022.md` section 3, p.5; p.16). The 47 k series parts therefore limit current only for a NEGATIVE input. The first issue's role text (\"limits the input clamp current\") was wrong for the positive case and is corrected in the part lines.")
B("")
S5 += table(["A2 NTC lead on", "As netlisted (R149 a 0R link, D108 / D109 not fitted)", "With the option of `ts_lead_protection.md` (R149 2.2 k, D108 5.1 V zener, D109 Schottky): the figures of its section 2", "Limit"], [
    ["pack +, 14.6 V", "**14.6 V on pins 2 and 5: OVER** (and on REGN through R144 9.09 k, review L-3)", "5.47 V", "7 V absolute maximum (5.5 V for the stated high impedance)"],
    ["pack + during a surge, 26.0 V", "**26.0 V: OVER**", "5.73 V: under the absolute maximum, over the 5.5 V figure for the length of the surge", "7 V"],
    ["pack - of a reversed pack, -14.6 V", "pins clamp to VEE: %.2f mA in each input through its 47 k: inside" % (I_IN_NEG * 1000), "node at -0.40 V: microamps", "10 mA per input"],
    ["ADS1115 AIN2 (U465 pin 6) behind R145 182 k, lead at 26.0 V", "input clamp to VDD carries %.2f mA: inside" % (I_ADS_FAULT * 1000), "inside", "10 mA; VDD + 0.3 V (`ads1115.md` section 3, p.4; 9.1.3, p.29)"],
])
B("")
B("- **As netlisted the A2 input is as unprotected against a lead on pack + as the TS pin is today** (TS: 6 V limit). The protected option is the SAME three parts as for A1 (R141 / D105 / D106), and waits for the same ruling. That ruling now decides three pins. It is not made here.")
B("- The option moves the thresholds: with 2.2 k in the NTC branch the hot cut-off goes to 64 C unless the divider changes with it (`ts_lead_protection.md` section 3). The same holds for R149 with R144 / R145 / R154: **R149 must not become 2.2 k without the divider change, for either pack.** OPEN with the ruling.")
B("")
B("### 5.4 The A2 node as a number: spare ADS1115 input")
B("")
B("- CHG_TS2_ADC (tap of R145 / R154) goes to U465 AIN2 (pin 6, `B04_ports.yaml`; it was tied to GND as a spare). MUX 110b = AIN2 to GND (`ads1115.md` section 6, p.25). Tap [calc, REGN 5.0 V]: %.3f V at 0 C, %.3f V at 25 C, %.3f V at 45 C; %.2f V with the lead open at REGN 5.2 V." % (V_ADS[0.0], V_ADS[25.0], V_ADS[45.0], V_ADS_OPEN))
B("- Accuracy: the ADS1115 input loads the 44.2 k tap by %.1f %% at the +/-2.048 V range (2.7 Mohm [calc in `ads1115.md` section 5]): firmware corrects for it. **REGN is not measured by anything**, and the reading is a voltage, not a ratio: 4.8 to 5.2 V is +/-4 %% = +/-%.1f C at the cold end and +/-%.1f C at the hot end [calc]. Good enough to see that the hardware gate has not gone silent (R147 open, U102 dead: review M-1), not a second cut-off. The charger's TS reading (REG0x37) gives pack A1's ratio; firmware compares the two packs in one box." % (ADS_LOAD * 100, ADS_ERR[0], ADS_ERR[1]))
B("")
B("### 5.5 Production test T14: both thresholds of the A2 gate, every board")
B("")
B("Charger running into a load from a bench supply on the PV input, R140 (10 k) fitted on J101 in place of pack A1's NTC, a decade box on J102. Read CHG_TS on TP106 and the charger's TS status over I2C.")
B("")
S5 += table(["Step", "Decade box", "Model temperature", "Expected"], [
    [1, "10.0 k", "25 C", "CHG_TS at pack A1's level (about 2.6 V at REGN 5 V), charging; AIN2 reads %.3f V +/-5 %%" % V_ADS[25.0]],
    [2, "%.1f k" % (BOX["cold_trip"] / 1000), "1.5 C below the coldest cold cut-off, tolerances included", "CHG_TS under %.2f V, charging suspended" % CMP["vol"][1]],
    [3, "%.1f k" % (BOX["cold_rel"] / 1000), "1.5 C above the warmest release", "released, charging"],
    [4, "%.2f k" % (BOX["hot_trip"] / 1000), "1.5 C above the hottest hot cut-off", "CHG_TS under %.2f V, suspended" % CMP["vol"][1]],
    [5, "%.2f k" % (BOX["hot_rel"] / 1000), "1.5 C below the coolest release", "released, charging"],
    [6, "open (J102 unplugged)", "-", "suspended (an open lead reads cold)"],
])
B("")
B("How each pack's temperature is honoured after this:")
B("")
S5 += table(["Pack", "Sensor", "Stops charge by", "With no firmware"], [
    ["A1", "NTC on J101, TS pin (existing)", "the charger (hardware): all four packs stop. JEITA bands as today (cool under 6 C, warm from 32 C)", "**yes**"],
    ["A2", "NTC on J102, U102 (new)", "the charger (hardware), through TS: all four stop. **Cold / hot window only: no cool or warm band for A2** (review L-2)", "**yes**"],
    ["dock 1, dock 2", "NTC on J402 / J432, ADS1115 (existing)", "firmware: opens that port, or holds CE high if it is the only pack that needs charge", "not charged at all with no firmware (ports off); a port left on by a hung MCU is charged unread: open"],
])
B("")
B("- **With firmware down, one A pack outside 0 to 45 C stops charging for all.** An open NTC lead reads cold: A1's or A2's broken or unplugged lead stops all charging. R151 (as R140) is the bench stand-in.")
B("- **%d placements, %d fitted, %.0f mm2 of courtyard** (header %s, comparator %s). One re-netted pin in B04." % (TAL["H5"][0], TAL["H5"][1], TAL["H5"][2], CRT_TXT["gh2"], CRT_TXT["cmp"]))
B("- OPEN (bench): that TS held near 0 V only suspends (the datasheet says so for a hot pack, not for a pin pulled low); that REGN stays up while charging is suspended by TS; chatter at the thresholds. OPEN (ruling): lead protection, 5.3. OPEN (parts): the NTC; a 5.1 V zener with an LCSC number (D105, D108). Silent single faults that remain: R147 open or U102 dead removes the A2 gate; seen by firmware through AIN2 only, by nothing with firmware down.")
B("- Rejected: A2's NTC on an MCU ADC pin (firmware only; A2 is one of the two packs charged with no firmware, and H3 needs both pins). Both A NTCs joined on TS (`two_pack_a.md` 4.2: a pack at 25 C hides the other up to 85 C).")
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

# ---- section 6 corrected for the review (H-5): T-d is not what narrows H6
_k22, _klim = "proposed default, R114 22.6 k", "limiter, A side worst case (4.3 item 5)"
for _i, _s in enumerate(S6):
    if _s.startswith("1. **No firmware:**"):
        S6[_i] = _s + " **The 22.6 k current itself is NOT VERIFIED (4.4).**"
    if _s.startswith("2. **Firmware:**"):
        S6[_i] = "2. **Firmware: nothing that this file relies on.** Test T-d of section 3.2 (rail minus pack node) is %s on its own error budget and is not cited as closing or narrowing this finding (review H-5). If it does fire: that pack offline, or the register at 1.0 A if it is the only pack (%.0f to %.0f C typical)." % (V_OK, TJ6["after detection: register at 1.0 A"][0], TJ6["after detection: register at 1.0 A"][1])
    if _s.startswith("   Until T-d has acted"):
        S6[_i] = "   The limiter of section 4 allows up to %.2f A into one A pack: %.0f to %.0f C typical, over the 20 C rule and under the maximum, for as long as the fault lasts." % (A_WORST, TJ6[_klim][0], TJ6[_klim][1])
S6.append("- **H6 stays OPEN.** At the proposed default the bound column is %.0f to %.0f C against the 175 C maximum; the typical column meets the 20 C rule only if 60 K/W and the unverified %.2f A both hold. What settles it: the measured Rth of one DFN-5 cell with its copper (bench step 8), the measured current at 22.6 k and 30.1 k (4.4), then the owner's choice between 22.6 k, 30.1 k and a second charge FET per pack (section 9). An overheated charge FET fails short, and a shorted charge FET is found only at night (T-c)." % (TJ6[_k22][2], TJ6[_k22][3], I_226[2]))
S6.append("")

# =================================================================== section 7 (M1, change 7)
S7 = []
B = S7.append
P_LINK = 8.44 ** 2 * 1e-3
I_OFF = 1e-6 / 1e-3 * 1000.0     # mA: 1 uV on 1 mohm
C140_V = 100.0
C140_USE = (V_FULL / C140_V, V_CLAMP / C140_V)
check("M1: C140 at 100 V is at or under the 50 % ceramic rule with JP101 out and the rail at the 26 V clamp; the INA228 differential limit of 40 V holds", C140_USE[1] <= 0.5 and V_CLAMP < 40.0, "%.0f %%" % (C140_USE[1] * 100))
check("B01 JP101 is the CSS2H 1 mohm strip between CHG_BAT and CHG_BUS, and TP112 lands on CHG_BUS", "JP101.1" in (net_pins(B01, "CHG_BAT") or []) and "JP101.2" in (net_pins(B01, "CHG_BUS") or []) and "TP112.1" in (net_pins(B01, "CHG_BUS") or []) and "CSS2H-2512R-1L00F" in B01)
A103 = INA_TAB[("GND", "VS")]
BUS_A = sorted({int(d.get("addr", d.get("expect"))) for r, d in RULES_R["i2c"]["bus_A"]["devices"].items() if r != "U103" and ("addr" in d or "expect" in d)})
B("## 7. M1 (change 7): the INA228 no longer sees charge current (SNS-001, INT-002)")
B("")
B("### 7.1 What the two requirements need")
B("")
B("- SNS-001: \"INA228 measures net battery current with Kelvin shunt connections.\" INT-002: \"... every amp in or out passes through the INA228 shunt.\" (`requirements.json`, section 9 seed.) V4 puts charge and discharge on two rails on purpose (D-026): **no single shunt can carry both.** R501 / U501 see the loads only.")
B("")
B("### 7.2 The change: a second INA228 across the charger output link JP101")
B("")
B("```yaml")
S7 += frag("M1", "B01")
B("# nc: U103.3 (ALERT): \"Can be left floating if unused\" (ina228.md pin table, p.39); firmware polls")
B("```")
B("")
B("- JP101 already is a CSS2H-2512R-1L00F 1 mohm 1 %% strip, and every amp from the charger to the packs passes it: %.0f mW at 8.44 A. **Its footprint changes: Kelvin taps from the inner pad edges, as R501's** (its note said \"sense tabs not used\"; review M-7). R152 / R153 start at those taps." % (P_LINK * 1000))
B("- **Address, from the pins:** A1 (pin 1) on GND, A0 (pin 2) on VS = 1000001 = 0x%02X by Table 7-2 (`ina228.md` section 7, p.19; all 16 rows read by the script). U501 has A1 = A0 = GND = 0x40. Bus A then carries %s and 0x41: no collision (check K5 computes both addresses from the strap pins of the netlist, not from a typed number)." % (A103, ", ".join("0x%02X" % a for a in BUS_A)))
B("- **Polarity, from the netlist:** IN+ (pin 10) through R152 to the charger side of the link (the net of R102.2), IN- (pin 9) through R153 to the rail side, VBUS (pin 8) on the rail side: charge reads positive (check K4).")
B("- **The link-out case** (JP101 is the REL-006 isolation link; review M-7). Link removed and a charger landed on TP112: CHG_BUS is live and CHG_BAT is dead, so U103 has -14.6 V across its inputs, -26.0 V at the clamp: inside the +/-40 V differential rating (`ina228.md` section 3, p.4), behind 10 ohm each. C140 across the inputs sees the same: **100 V part (the value of C302), %.0f %% at 14.6 V and %.0f %% at the clamp** [calc]; the 50 V part of the first issue was at 52 %%. U103 then reads the rail voltage correctly and a current that means nothing: firmware must know the link is out." % (C140_USE[0] * 100, C140_USE[1] * 100))
B("- Net bank current = U103 (in) minus U501 (out): offset %.0f mA each (1 uV maximum, `ina228.md` p.5), gain 0.05 %% plus each strip's 1 %%." % I_OFF)
B("- Not seen by either shunt: an external charger on TP112 (it lands after JP101); the housekeeping currents on the pack nodes; the split between A1 and A2.")
B("- Firmware puts U103 in shutdown at night (%.1f / %.0f uA, p.6). With a blank MCU it runs like U501 (%.0f uA typical)." % (INA["ishdn"][0], INA["ishdn"][1], INA["iq"][0]))
B("- The reversed-pack exception of `pack_isolation_a2.md` 3.4 grows by one part: U103's inputs and bus pin are on CHG_BUS (limit -0.3 V, `ina228.md` section 3) behind 10 ohm, like the charger's SRN.")
B("")
B("- **%d parts, all fitted, %.0f mm2 of courtyard.** No MCU pin." % (TAL["M1"][0], TAL["M1"][2]))
B("- OPEN: the two requirement texts say \"the INA228 shunt\", singular: the owner's ruling, not a rewording here (hard rule 2). INT-005 is the same kind of question.")
B("- Rejected: the charger's own IBAT reading with no part added (accuracy not in the datasheet, `bq25756.md` 5.11). Kept as a cross-check of U103.")
B("")

# =================================================================== section 8: summary
S8 = []
B = S8.append
m_idle = re.findall(r"^\| V4 \| ([AB])\. [^|]*\| [^|]*\| (\d+) \| (\d+)", A2MD, re.M)
check("a2 idle rows for V4 found (typ / worst, cases A and B)", len(m_idle) == 2 and m_idle[0][0] == "A", str(m_idle))
BASE = {k: (float(t), float(w)) for k, t, w in m_idle}
ID = []
ID.append(("H1: dock pack node fed by a live wing through R424 and the body diode of the bypass FET, port OFF (per dock, x 2); bypass gate network: nothing while off", 2 * PKLOAD_TYP, 2 * PKLOAD_MAX + 2 * NX["idss"], 0.0, 2 * NX["idss"]))
ID.append(("H3: two pack-node dividers", 2 * 12.8 / (2 * R_DT + R_DB) * 1e6, 2 * I_DIV, 2 * 12.8 / (2 * R_DT + R_DB) * 1e6, 2 * I_DIV))
ID.append(("H3: buffer U351 on the 3.3 V rail (2 x 0.32 / 0.65 uA)", 2 * BUF["iq"][0] * TO_BAT[0], 2 * BUF["iq"][1] * TO_BAT[1], 2 * BUF["iq"][0] * TO_BAT[0], 2 * BUF["iq"][1] * TO_BAT[1]))
ID.append(("H3: test FETs off, leakage into the pack nodes (1 uA max at 60 V, 25 C; typical not on file); stage-off lines low", 0.0, 2 * NX["idss"], 0.0, 2 * NX["idss"]))
ID.append(("H5: comparator, string, second divider (on REGN: off without PV)", 0.0, 0.0, 0.0, 0.0))
ID.append(("M1: U103 in shutdown on the 3.3 V rail (2.8 / 5 uA)", INA["ishdn"][0] * TO_BAT[0], INA["ishdn"][1] * TO_BAT[1], INA["ishdn"][0] * TO_BAT[0], INA["ishdn"][1] * TO_BAT[1]))
ADD = tuple(sum(x[i] for x in ID) for i in range(1, 5))
NEW = {"A": (BASE["A"][0] + ADD[0], BASE["A"][1] + ADD[1]), "B": (BASE["B"][0] + ADD[2], BASE["B"][1] + ADD[3])}
U103_BLANK = (INA["iq"][0] * TO_BAT[0], INA["iq"][1] * TO_BAT[1])
PINS_USED = ["GPIO27 (pin 28): A1_OFF", "GPIO28 (pin 36): A2_OFF", "GPIO29 (pin 37): P1_WAKE", "GPIO32 (pin 40): P2_WAKE", "GPIO46 / ADC6 (pin 57): PK_A1_VSENSE", "GPIO47 / ADC7 (pin 58): PK_A2_VSENSE"]
B("## 8. Summary")
B("")
B("### 8.1 The set")
B("")
ONE = {"H1": "GATED recovery bypass per dock on GPIO29 / GPIO32", "H2": "no bulk, no pre-load; probe pad; register writes at every dawn (EN_PRECHG conditioned); level A stays the repair",
       "H3": "pack-node sense on ADC6 / ADC7, stage-off line per A pack with the OV divider on VOH minimum, test load with a one-shot time limit", "H4": "R114 22.6 k (NOT VERIFIED); GPIO-switched 8 A state not fitted; higher current by register under the charger's watchdog",
       "H5": "A2 NTC on a window comparator that pulls TS low, with filter, hysteresis, and the node on ADS1115 AIN2", "H6": "no part; stays OPEN", "M1": "second INA228 across JP101 at 0x41, Kelvin taps, 100 V filter capacitor"}
S8 += table(["Finding", "Change", "Placements", "Fitted", "Courtyard, mm2", "MCU pins"],
            [[f, ONE[f], TAL[f][0], ("%d" % TAL[f][1]) if f != "H4" else "-%d (Q106, R115 become footprints)" % H4_UNFIT, "%.0f" % TAL[f][2], {"H3": "2 ADC + 2 digital", "H1": "2 digital"}.get(f, "0")] for f in FIND]
            + [["**Total**", "", "**%d**" % TOT[0], "**%d added, %d removed**" % (TOT[1], H4_UNFIT), "**%.0f** (x %.2f = %.0f, %.1f %% of %.0f mm2; x %.1f = %.0f, %.1f %%)" % (TOT[2], PLACE[0], TOT[2] * PLACE[0], TOT[2] * PLACE[0] / ENVELOPE * 100, ENVELOPE, PLACE[1], TOT[2] * PLACE[1], TOT[2] * PLACE[1] / ENVELOPE * 100), "**6 of the 6 freed by D-028**"]])
B("")
B("- Courtyards from `state/footprints.md`; the two multipliers are those of `pack_isolation_a2.md` 1.6. **Sums and multipliers, not a layout: no module was packed** (review H-6: unchanged, and revision 2 is %d placements where the first issue was 49). On top of the 94 placements and 1334 mm2 of the V4 isolation list, on a floorplan that does not pass." % TOT[0])
B("- MCU pins used: " + "; ".join(PINS_USED) + ". **Spare after this set: GPIO24, GPIO25 only (held for the boost under D-026 item 1).** GPIO14 (CHG_ICHG_HI) keeps its net, its pull-down R116 and the footprints of the 8 A state; it has no job and firmware holds it low.")
B("- I2C: one new device on bus A, 0x41. One new input on the ADS1115 at 0x48 (AIN2).")
B("- New BOM lines: none. Every part number is already in a block file (checked by the script); BZT52C5V1 (D108, not fitted) has no LCSC number yet, as D105. The three 0.1 % divider values per A pack have no part number (3.1).")
B("")
B("### 8.2 Idle current added, against the 1 mA requirement (PWR-010) [calc]")
B("")
S8 += table(["Item", "Case A (ports off): typ, uA", "worst, uA", "Case B (ports on): typ, uA", "worst, uA"], [[x[0]] + ["%.1f" % v for v in x[1:]] for x in ID]
            + [["**Added**"] + ["**%.1f**" % v for v in ADD],
               ["V4 before (`pack_isolation_a2.md` 6.1)", "%.0f" % BASE["A"][0], "%.0f" % BASE["A"][1], "%.0f" % BASE["B"][0], "%.0f" % BASE["B"][1]],
               ["**V4 with this set**", "**%.0f**" % NEW["A"][0], "**%.0f: %s**" % (NEW["A"][1], "OVER" if NEW["A"][1] > 1000 else "inside"), "**%.0f**" % NEW["B"][0], "**%.0f: %s**" % (NEW["B"][1], "OVER" if NEW["B"][1] > 1000 else "inside")]])
B("")
B("- **PWR-010 was not met on the worst column before this set and is not met after it.** The set adds %.0f to %.0f uA. The first row is current from the wings into their own dock nodes, not from the A packs." % (min(ADD), max(ADD)))
B("- Not in the table because they are states, not idle: an A pack held offline costs %.0f to %.0f uA at the battery for the line (3.1); a blank MCU leaves U103 awake, %.0f / %.0f uA at the battery; a blank A2-stepping MCU on worst-case test FETs, about %.0f uA from each A pack (3.1)." % (I_LINE_BAT[0], I_LINE_BAT[1], U103_BLANK[0], U103_BLANK[1], I_BLANK_SUB * 1e6))
B("- 3.3 V rail items are referred to the battery with the factors of `idle_budget.md` (%.3f typical, %.3f pessimistic). 25 C maxima; nothing measured. `idle_budget.md` itself is not re-run." % TO_BAT)
B("")
B("### 8.3 What the rule tables need for this set (`state/intent/rules.yaml`; nothing is changed by this script)")
B("")
B("Rows for the pack-isolation walk (R23, `classified`). Check K2 runs the walk with exactly these rows:")
B("")
S8 += table(["Part", "Pins that conduct inside", "Source, as the row is to be written"],
            [[r, ("all" if v["joined"] == "all" else "joined %s" % v["joined"]) + ("; one way %s" % v["oneway"] if v.get("oneway") else ""), v["source"] + (" INFERRED: " + v["inferred"] if v.get("inferred") else "")] for r, v in R23_ROWS.items()])
B("")
B("- **U301 and U321 are existing rows that CHANGE** (pin 7 leaves the joined set). That is a narrowing of a worst-case row on a datasheet line, and it is for the owner to review. Without it the walk reports a path from every pack to the A packs through the MCU's stage-off lines, which the OV pin's 110 nA leakage does not carry.")
B("- Other new rows: R2 default-off for A1_OFF, A2_OFF, P1_WAKE, P2_WAKE and the four N-FET gates behind them; R3 the address strap of U103; R1 the sense pair of U103 on JP101; R9 supply pins of U102, U103, U351; R12 relations for every pin of the new parts; R4 the OV level on VOH minimum, the 22.6 k current, the A2 string and divider; R5 J102; R16 the fitted state of every new part; R20 the one-shot.")
B("- **Existing rows that this set makes fail, left failing for the owner:** R4 \"charge current ceiling, default (Q106 off)\" (expects 3.03 A; it is 2.21 A) and \"charge current ceiling, Q106 on\" (R115 and Q106 are not fitted). They encode PWR-003 as written.")
B("")

# =================================================================== section 9: owner, unsourced
S9 = []
B = S9.append
B("## 9. Decisions only the owner can make")
B("")
OWN = [
    ("Must \"packs cannot charge each other\" hold with one failed part, with no firmware?", "No: accept \"found within a night by firmware, the pack taken offline, alarm raised\" (section 3). Hardware tolerance of a shorted FET costs about 36 more parts and makes H6 worse."),
    ("May firmware switch an A pack off (A1_OFF / A2_OFF)? After a detected short on an A pack a %.1f mA path through 4.7 k remains until someone comes (%.0f days for a pack's worth). Acceptable?" % (I_RESID * 1000, DAYS_RESID), "Yes to both, never the last connected pack, and a site visit within a month of an alarm. Removing the path needs two more MCU pins (question 9)."),
    ("PRT-004 against dock recovery: the gated bypass keeps empty dock pins dead and means a wing in cut-off is recovered only with firmware running. Or the always-on bypass: recovery with no firmware, 13 V behind 4.7 k on empty pins in daylight.", "Gated (this revision). PRT-004 stays as written."),
    ("Charge current with no firmware: 22.6 k (2.2 A) or 30.1 k (1.7 A), after the bench has measured both? Is the 8 A hardware state dropped (PWR-003, FWH-002 need your wording)?", "Drop the 8 A state now. Choose the resistor with the measured current and the measured Rth in hand, not before (H6)."),
    ("With firmware down, one A pack outside 0 to 45 C stops charging for all four packs; A2 gets no cool / warm band. Acceptable?", "Yes: the safe direction, and what one charger can do in hardware."),
    ("Do two INA228s (charge in on JP101, loads out on R501) meet SNS-001 and INT-002 as written (\"the INA228 shunt\")?", "Yes: rule that the pair is \"the shunt\"."),
    ("Buy a BQ25756EVM for the bench afternoon (money: yours to spend). If the charger will not start on the empty rail without firmware: firmware required to charge, or the level A link fitted?", "Buy it. If the start fails: firmware required, isolation kept; level A only as a field repair."),
    ("NTC lead protection (`ts_lead_protection.md`): fit the 2.2 k / zener / Schottky option with its divider change, or leave the links? It now decides the TS pin and both inputs of the A2 comparator.", "Fit it, with the divider change, on both A inputs; needs the cold-end bench check of that file first."),
    ("Give up a pin for a simpler circuit? GPIO14 (then the 8 A footprints go) or one boost pin: a test-load line (8 parts fewer, no one-shot) or, with two pins, a gated A stage bypass (no 1.4 mA path).", "Not now: decide after the boost question (D-026 item 1) is settled."),
    ("The R23 rule rows of U301 / U321 change (8.3).", "Approve: it is the datasheet's own line, already used for U401 / U431."),
]
S9 += table(["#", "Question", "Recommended answer"], [[i + 1, q, a] for i, (q, a) in enumerate(OWN)])
B("")
B("### OPEN / UNVERIFIED: what could not be sourced (each is marked where it is used)")
B("")
for x in [
    "LF-H pack: no datasheet on file. Charge figures are the D-018 record of the vendor page (UNVERIFIED). Charge over-current protection, release from cut-off (change 1 depends on it), precharge requirement, internal resistance: NOT ON FILE.",
    "BQ25756: charge current at RICHG 22.6 k / 30.1 k (KICHG is specified at 10 k, 5 k, 3.33 k); termination below 0.25 A; trickle current; behaviour on a rail with no battery; TS pulled to 0.35 V; REGN during a TS suspend. Bench only. Two forum threads and one e2echina thread could not be opened (403).",
    "RP2350: VOH at the 1.7 mA these lines draw (only the rated-current minimum is on file, and it is what is used); a maximum for the E9 pad leak (typical only); ADC gain and linearity drift.",
    "NX138BK: leakage hot; sub-threshold current as a limit (one typical 25 C curve is used for the blank-MCU rows and for the one-shot's earliest time). BSS84L: leakage between 25 and 125 C; sub-threshold behaviour. 0603 resistor power rating (0.1 W ASSUMED).",
    "The one-shot (Q352 / Q362) and the comparator feedback (R156 / R157) are my own circuits, not from a reference design: bench before capture. Capacitor DC bias and ageing for C353 / C363.",
    "Divider parts R351 to R353, R361 to R363: no part number, no moisture or sulfur data on file; tracking TCR ASSUMED; no humidity term in the error table.",
    "Thermal: 60 K/W ASSUMED under every junction temperature. Body-diode maximum drop at 1 to 4 A: not on file (1.2 V at 35 A only).",
    "NTMFS5C670NL leakage between 25 and 125 C; LM74502 OV pin current with VS negative; LM74700 supply current while blocking.",
    "TLV7022 supply current at 5 V (figure on file is at 1.8 V); VOL at the 0.57 mA it sinks here (350 mV at 3 mA is used); BAT54HT1G courtyard (no row in `footprints.md`); a 5.1 V zener with an LCSC number (D105, D108); the NTC part.",
    "Not re-run for this set by their owners: `port_switch.md` (VS on the port, bypass), `idle_budget.md`, `derating.md`, `charger_bq25756.md` (TS load on REGN, 22.6 k), `protection_coordination.md`, `trace_widths.md`, `thermal.md`, `layer_count.md`, the floorplan. No module is packed (review H-6).",
]:
    B("- " + x)
B("")

# =================================================================== review conditions, status and assembly
COND = [
    ("1 (H1 dock recovery)", "gated version on GPIO29 / GPIO32, pin level, reversed-wing table; PRT-004 named", "DONE on paper: 1.2, 1.3 (default-off DC solve), 1.5. NOT DONE: `port_switch.md` 7 to 9 re-run (another file's owner); LF-H release behaviour (no datasheet)"),
    ("2 (H2 TP113, register writes)", "pad as written; EN_PRECHG = 0 only above a stated lowest-pack voltage", "DONE: 2.3, 4.3 item 7. The level itself is OPEN (LF-H precharge requirement not on file). H2 stays bench-only"),
    ("3.1 OV divider", "re-derived from VOH minimum 2.62 V, 1 % parts, against 1.333 V; blank-MCU case re-checked", "DONE: 3.1, checks in section 10 (%.2f V, %.0f %% over)" % (OV_HI, (OV_HI / OV[2] - 1) * 100)),
    ("3.2 test load", "not on the hold-off line, or time-bounded in hardware", "DONE: one-shot, off within %.0f s; residual drain %.0f to %.0f uA (3.1). Own circuit: bench" % (T_ON_MAX, HELD_NIGHT[0], HELD_LOADS[1])),
    ("3.3 gate series part", "a drain-gate short cannot exceed the MCU pin rating", "DONE: R359 / R369 22 k, %.2f V at the 26 V clamp against 3.63 V (3.1)" % V_DG_TEST[0]),
    ("3.4 divider part", "part with moisture / sulfur data, guard note", "NOT DONE: no such part on file. OPEN, written in the part lines; guard and coating note in 3.1"),
    ("3.5 \"isolated again\" text", "corrected for the 4.7 k residual path", "DONE: 3.3 (%.1f mA, %.0f days). The path itself is NOT removed (no pin)" % (I_RESID * 1000, DAYS_RESID)),
    ("3.6 T-d / T-e", "not cited as closing anything", "DONE: 3.4 item 6, 6.2"),
    ("4 (H4)", "2.32 A marked not verified; termination below range noted; two bench steps; FWH-002 to the owner", "DONE: 4.4. No value inside the specified KICHG points is acceptable (5 A minimum)"),
    ("5 (H5)", "filter and hysteresis; role text and protection with the R141 ruling; production test; A2 node to the spare ADS1115 input; REGN note reworded by the block's author", "DONE on paper: 5.2 to 5.5. NOT DONE: the ruling (owner); the CHG_REGN note (block author); bench of the feedback"),
    ("6 (H6)", "stays open", "OPEN: 6.2"),
    ("7 (M1)", "Kelvin taps on JP101; C140 100 V or the link-out case stated; address checked; SNS-001 / INT-002 to the owner", "DONE: 7.2 (both the 100 V part and the case)"),
    ("M-3 checks of the checker", "isolation walk through new nets; the seven missed seeds", "DONE: K2 is the R23 walk on the netlist after the list; %d seeded faults, each failing a check (section 10)" % len(SEEDS)),
]
STATUS = [
    ("H1 dock recovery", "NARROWED", "section 1: gated bypass, %d parts, 2 pins; contacts dead unless firmware pulses. Open: LF-H release; no recovery without firmware; `port_switch.md`" % TAL["H1"][0]),
    ("H2 charger on an empty rail", "NARROWED", "section 2: unchanged from the first issue: with firmware a documented case; no-firmware start from 0 V is **bench only**"),
    ("H3 silent FET fault", "NARROWED", "section 3: detection of a SHORTED diode (T-a, T-b, T-c) and a remedy that leaves a %.1f mA path on the A packs. Open: firmware down; time to the next test; open-gate faults (T-d / T-e not relied on)" % (I_RESID * 1000)),
    ("H4 per-pack charge limit", "NARROWED", "section 4: 22.6 k default, **current NOT VERIFIED**; more only under the charger's watchdog. Open: no hardware limit per pack; pack datasheet"),
    ("H5 one NTC for four packs", "NARROWED", "section 5: A2 in hardware through TS, with hysteresis; node readable. Open: lead protection ruling; feedback on the bench; hung MCU with a port on"),
    ("H6 body diode at an open gate drive", "**OPEN**", "section 6: not narrowed by detection. Needs measured Rth and current, then the owner's choice"),
    ("M1 charge current not measured", "NARROWED", "section 7: second INA228 on JP101. Open: the owner's reading of SNS-001 / INT-002"),
]
HEAD = []
B = HEAD.append
B("# Pack isolation, class A1, third pass, REVISION 2: the proposal revised to the conditions of its review (calculation and proposal only)")
B("")
B("Generated by `state/calcs/pack_isolation_a3.py`. Do not edit by hand. **Revision 2, 2 Dec 2026** (overnight branch): the first issue (commit 4a54eb5) was reviewed in `state/CRITIC/2026-12-02_pack_isolation_a3.md` (NOT FIT as written: 6 high, 8 medium); this revision applies that review's per-change conditions. It answers `state/CRITIC/2026-12-02_v4_netlist_and_rules.md`, findings H1 to H6 and M1. **This script changes no file but this one.** Block files as read by this run: **%s** (\"proposal\" = none of this list is in them; \"applied\" = all of it is, on exactly these nets: check K0). [calc] = arithmetic here. [curve] = read from a datasheet figure, named. ASSUMED = not on file. NOT ON FILE / UNVERIFIED / NOT VERIFIED = searched for in the repo, not found. Nothing is measured. The script stops if a rule it relies on is broken (section 10)." % MODE)
B("")
B("Owner requirement this serves (D-026 item 2, D-028 item 1, Adi's words): \"i dont want battereis to be able to charge eachtoher\"; \"that way a battery close to death (lower cvoltage) and a fresher battery can still work together\"; \"the soalr panels shoudl be able to charge all of them\".")
B("")
B("Read for this file: ground truth section 8; both reviews; `pack_isolation_a2.md`; `B01_charger.yaml`, `B03_hub.yaml`, `B04_ports.yaml`, `B08_mcu.yaml`, `_shared.yaml`; `DECISIONS.md` D-018, D-026, D-028; `requirements.json` PRT-004; the notes `bq25756.md`, `lm74700-q1.md`, `lm74502.md`, `ntmfs5c670nl.md`, `ina228.md`, `tlv7022.md`, `ads1115.md`, `tlv8802.md`, `rp2350a.md`, `rp2350b.md`, `nx138bk.md`, `bss84l.md`, `bas21.md` (rows used); `gpio_map.md`, `i2c_map.md`, `two_pack_a.md` section 4, `ts_lead_protection.md`, `port_switch.md` sections 2 and 8; `scripts/intent_rules.py` (R23) and `state/intent/rules.yaml`; the datasheet text at SLUSEN5A p.8, p.23, p.24 and SLUUCT7D p.9; five TI E2E pages (section 2.1).")
B("")
B("## What changed from the first issue, per review condition")
B("")
HEAD += table(["Change / condition", "The review asked for", "Revision 2"], COND)
B("")
B("## Status at stop (written by the script; no finding is closed)")
B("")
HEAD += table(["Finding", "Status", "Where, and what is left"], [[a, b if b.startswith("**") else "**%s**" % b, c] for a, b, c in STATUS])
B("")
B("**%d placements, %d fitted, %.0f mm2 of courtyard, 6 MCU pins (all six freed by D-028), %.0f to %.0f uA more idle current.** The first issue: 49 placements, 4 pins." % (TOT[0], TOT[1], TOT[2], min(ADD), max(ADD)))
B("")

S10 = []
B = S10.append
B("## 10. Checks the script enforces (it exits with an error and writes nothing if one fails)")
B("")
B("The checks on the change list are functions of the netlist AFTER the list (block files plus the list, built in memory): K0 state of the block files, K1 structure, K2 the pack-isolation walk R23 of `scripts/intent_rules.py` (every fitted part, every net: no net-name prefix), K3 comparator sense and hysteresis from the pin functions and a DC solve, K4 shunt polarity, K5 I2C address from the strap pins and the datasheet table, K6 bypass FET orientation and gate network, K7 each A pack's sense / stage-off / test load on one stage and one pair of MCU pins, K8 values read back from the value strings, K9 pull-downs against the pad leak.")
B("")
B("Seeded faults: each is a self-consistent edit of the change list (the nets are derived from the part lines, so a part line and its net cannot disagree). The script stops if one of them passes K0 to K9.")
B("")
S10 += table(["Seeded fault", "Origin", "Checks that fail"], [[n, o, "; ".join(sorted({x[0].split(":")[0].split(" ")[0] for x in res})) + ": " + res[0][0][:110]] for n, o, res in SEED_RES])
B("")
B("| Check | Result | Figures |")
B("|---|---|---|")
for name, ok, detail in CHECKS:
    B("| %s | %s | %s |" % (name, "pass" if ok else "FAIL", detail))
B("")
B("Computed verdicts that are NOT assertions, because a limit is exceeded or thin and is reported as such: test T-d and T-e against the worst-case measurement error (3.2); the body diode on the bound column (6.1); idle current against 1 mA (8.2); Q406 drain-source in the double-surge row (1.5). Status strings, the condition table and the owner questions are written by hand in the script; the numbers inside them are computed.")
B("")

DOC = HEAD + S1 + S2 + S3 + S4 + S5 + S6 + S7 + S8 + S9 + S10
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(DOC) + "\n")
print("wrote %s: %d lines, %d checks, %d seeded faults, block files in the '%s' state" % (os.path.relpath(OUT, ROOT), len(DOC), len(CHECKS), len(SEEDS), MODE))
