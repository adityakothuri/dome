#!/usr/bin/env python3
"""Pack isolation, class A1, second pass: the circuit taken to a pin-level change list (D-026).

Writes state/calcs/pack_isolation_a2.md. Standard library only.
A study and a proposal: nothing in state/intent, SPEC.md, requirements.json or any other calc is changed.
The block files are READ (reference designators, present net membership, part numbers) and the script
stops if what it relies on there has changed.

Every number in the markdown is computed here. check() stops the script (non-zero exit, no file
written) when a rule a conclusion rests on is broken. Limits that are exceeded and reported as such
are computed verdicts (printed OVER / EXCEEDED / NOT HELD), never assertions.
"""
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "pack_isolation_a2.md")
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    assert ok, "CHECK FAILED: %s %s" % (name, detail)


def group(name, items):
    """One listed check for a family of the same test: items = [(ok, what)]. Fails on the first broken one."""
    bad = [w for ok, w in items if not ok]
    check("%s (%d tested)" % (name, len(items)), not bad, "failed: %s" % ", ".join(bad[:5]) if bad else "")


def interp(tab, x):
    ks = sorted(tab)
    if x <= ks[0]:
        return tab[ks[0]]
    if x >= ks[-1]:
        return tab[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= x <= b:
            return tab[a] + (tab[b] - tab[a]) * (x - a) / (b - a)


def row(*cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def table(head, rows):
    return [row(*head), "|" + "---|" * len(head)] + [row(*r) for r in rows]


def rd(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


# ------------------------------------------------------------------ files read
B01 = rd("state/intent/B01_charger.yaml")
B03 = rd("state/intent/B03_hub.yaml")
B04 = rd("state/intent/B04_ports.yaml")
FPS = rd("state/footprints.md")
INTENT_ALL = "".join(rd("state/intent/" + f) for f in sorted(os.listdir(os.path.join(ROOT, "state/intent"))) if f.endswith(".yaml"))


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


# ------------------------------------------------------------------ LM74700-Q1 (SNOSD17G), lm74700-q1.md
LM = dict(
    vreg=(13.0, 20.0, 29.0), vfull=(34.0, 50.0, 57.0), vrev=(-17.0, -11.0, -2.0),     # mV, p.6
    isrc=(3.0, 11.0), ipump=(162.0, 300.0, 600.0), vcap_off=(11.6, 13.0, 13.9),      # p.6, p.7
    uvlor=(5.8, 6.6, 7.7), entdly=(75.0, 110.0), trev=(0.45, 0.75), tfwd=(1.4, 2.6),  # p.7
    iq=(80.0, 130.0), ishdn=(0.9, 1.5), ien=(3.0, 5.0), icath=(1.7, 2.2),             # uA, p.6, p.7
    en_ih_max=2.6, en_il_min=0.5, por_rise_max=3.9, por_fall=(2.2, 2.8, 3.1),         # V, p.6
    abs_anode=(-65.0, 65.0), abs_gate=15.0, abs_ca=(-5.0, 75.0),                      # V, p.5
    vcap_min_uF=0.1, ciss_ratio=10.0, vth_max_rule=2.5, vgs_rating_min=15.0, vds_rec_max=60.0,   # p.5, p.17
)
# DBV (SOT-23-6) pin table: lm74700-q1.md section 2b = datasheet Table 5-1, p.3
LM_PINS = {1: "VCAP", 2: "GND", 3: "EN", 4: "CATHODE", 5: "GATE", 6: "ANODE"}

# ------------------------------------------------------------------ system figures (sources as in pack_isolation_a1.py)
V_FULL = 14.6            # V, D-018
V_CUT = 8.0              # V, LF-H cut-off, D-018
V_CLAMP = 26.0           # V, SMDJ16A clamp, tvs_bat_smdj16a.md
I_LFH = 7.0              # A, LF-H protection, D-018
I_DOCK = 10.0            # A, dock port trip figure (port_switch.md 3)
I_CHG_LFH = 3.45         # A, LF-H maximum charge, D-018
I_CHG_8A = 8.44          # A, 8 A state at the top of tolerance (pack_isolation_a1.md 4.1)
ICHG_NOFW = {"22.6 k (proposed, charger_bq25756.md 7.4)": 2.32, "16.5 k (in B01 today)": 3.18}   # A, maxima, pack_isolation_a1.md 4.3
I_LOAD = 8.27            # A, mixed_bank.md 1.1
T_AIR = 70.0             # C, PHASE1_FINDINGS F-30
T_AIR_HI = 85.0          # C, sensitivity asked for by the review (M1)
RTH_BOARD = 60.0         # K/W, ASSUMED
RTH_DS = 41.0            # K/W, NTMFS5C670NL on 650 mm2 of 2 oz copper (p.1, Note 2)
ENVELOPE = 22010.0       # mm2, envelope v5 (CAD_SYNC.md)
PLACE = (1.75, 2.0)      # two_pack_a.md 1.5; 2.0 ASSUMED
V_ABS, V_HOLD = 14.205, 13.476      # charger_bq25756.md section 1
V_CHG_MAX = 14.316       # V, absorb at the top of tolerance
C_CHG = (138e-6, 171e-6, 231e-6)    # F, charger output after derating: min / typ / top of tolerance (pack_isolation_a1.md 3.2)

FET = dict(   # NTMFS5C670NL, refs/datasheets/ntmfs5c670nl.pdf p.1, p.2 (text), Figures 5, 10 [curve]; ntmfs5c670nl.md
    part="NTMFS5C670NLT1G", lcsc="C179626", vds=60.0, vgs=20.0, vth_max=2.0, r10=(5.1, 6.1), ciss_max=1800.0, qg=(20.0, 26.0),
    idss25=10.0, idss125=250.0, idss_typ=0.1, is_pulse=440.0, id_ta=17.0, tjmax=175.0, eas=166.0,
    factor={-50: 0.70, 0: 0.87, 25: 1.00, 50: 1.13, 75: 1.28, 100: 1.45, 125: 1.63, 150: 1.83, 175: 2.05},
    vsd35=(0.9, 1.2, 0.8),      # V at 35 A: typ 25 C, max 25 C, typ 125 C (p.2)
)
# Stage FETs and clamp parts (repo notes)
R_Q301 = 1.24            # mohm max 25 C, SQJA36EP (sqja36ep.md p.2)
R_Q302 = 1.45            # mohm max 25 C, BSC014N06NS (bsc014n06ns.md p.5)
Q301_IDM = 600.0         # A (sqja36ep.md section 3)
Q302_IDM = 1028.0        # A (bsc014n06ns.md section 3)
Q302_IAV = 50.0          # A: Diagram 13 (bsc014n06ns.pdf p.10, rendered for this file) is flat at 50 A; EAS 580 mJ is given at ID 50 A
Q302_VBR = (60.0, 64.5)  # V: minimum at 25 C (p.5); Diagram 15 (p.10) [curve] top of the line at 175 C
U301_VS_MIN = -65.0      # V, lm74502.md section 3 (p.4)
U301_SRC_OVER_VS = 0.3   # V, SRC <= V(VS) + 0.3 V with VS <= 0 (p.4)
TVS = dict(part="SMDJ15CA", lcsc="C224065", vrwm=15.0, vbr=(16.7, 18.5), vc=24.4, ipp=123.0, ppk=3000.0, ir=2.0, tc=0.001)   # tvs_port_smdj15ca.md (p.1, p.2)
CLAMP = dict(part="FSV12100V", lcsc="C895434", ifsm=220.0, vf12=(0.598, 0.670), leak=(8.4, 250.0))                         # fsv12100v.md
I2T_FUSE = 102.0         # A2s typical melting, 0891010 (fuses_lowprofile.md section 2)
HFE = (60.0, 100.0)      # MMBT3904: minimum at 50 mA and at 10 mA, VCE 1 V (mmbt3904l.md line 38)
R312 = 10.0              # kohm, pulse base feed (B03_hub.yaml)
VBE_TRIP = 0.9           # V, battery_input_stage.md 4.4
QG_STAGE = 107.0 + 104.0     # nC max, SQJA36EP + BSC014N06NS (pack_isolation_a1.py line 480)
R_PATH = (16.2, 41.5)    # mohm, pack terminals to the bank node (two_pack_a.md section 0)
R_JP101 = 1.0
ESR_EFF = 1.0 / (1.0 / 15.0 + 1.0 / 20.0)    # mohm: two polymers each side of R102 (pack_isolation_a1.py line 478)
V_FLOOR = -1.0           # V, CHG_BUS floor while the clamp and the charger's body diodes carry the current: ASSUMED (the reviewer's figure)
L_RANGE = (0.05, 0.3, 0.6)   # uH: the REVIEWER'S ESTIMATE (CRITIC 2026-12-02 H1). Nothing on file.

L = []
A = L.append

# =================================================================== 1. the circuit and the change list
PARTS = dict(
    fet=("NTMFS5C670NLT1G", "C179626", "NTMFS5C670NLT1G"),
    lm=("LM74700QDBVRQ1", "C2941042", "LM74700QDBVRQ1"),
    tvs=("SMDJ15CA", "C224065", "SMDJ15CA"),
    sch=("PMEG10010ELRX", "C179426", "PMEG10010ELR"),
    clamp=("FSV12100V", "C895434", "FSV12100V"),
    link=("CSS2H-2512R-1L00F", "C4175647", "CSS2H-2512R-1L00F"),
    bulk=("CL31B106KBHNNNE", "C89632", "CL31B106KBHNNNE"),
)
group("every part number and LCSC number used is in state/intent or state/footprints.md: " + ", ".join("%s %s" % (v[0], v[1]) for v in PARTS.values()),
      [((pn in INTENT_ALL or pn in FPS) and lc in (INTENT_ALL + FPS), pn) for pn, lc, _ in PARTS.values()])

CRT = {}
CRT_TXT = {}
for k, key in (("fet", "NTMFS5C670NLT1G"), ("lm", "LM74700QDBVRQ1"), ("tvs", "SMDJ15CA"), ("sch", "PMEG10010ELR"), ("clamp", "FSV12100V"),
               ("link", "CSS2H-2512R-1L00F"), ("bulk", "CL31B106KBHNNNE"), ("c0603", "Chip capacitors 0603"), ("r0402", "Chip resistors 0402"),
               ("r0603", "Chip resistors 0603"), ("tp", "Test points, 1 pad"), ("cmp", "TLV7022DDFR")):
    CRT[k], CRT_TXT[k] = crt(key)

COMP = []      # (variant set, block, ref, kind, yaml text, {pin: net}, fitted)
NETS = {}      # name -> dict(new, cls, v, i, add [], rem [], note, vs)
RENET = []     # (block, pin, old net, new net, variants)


def net(name, vs, pins, new=False, cls=None, v=None, i=None, note=""):
    n = NETS.setdefault(name, dict(new=new, cls=cls, v=v, i=i, add=[], rem=[], note=note, vs=set()))
    for p in pins:
        n["add"].append((p, vs))
    n["vs"] |= set(vs)
    if new:
        n.update(new=True, cls=cls, v=v, i=i)
        if note:
            n["note"] = note


def comp(vs, block, ref, kind, text, pins, fitted=True):
    COMP.append((vs, block, ref, kind, text, pins, fitted))
    for p, nn in pins.items():
        net(nn, vs, ["%s.%s" % (ref, p)])


def fet_line(ref, role):
    return ('%s: {role: "%s", part: %s, lcsc: %s, value: "60 V, 6.1 mohm max at 10 V, DFN5 5 x 6 (SO-8FL)", pins: [D, G, S], ds: state/datasheets/ntmfs5c670nl.md, '
            'note: "pins 1-3 S, 4 G, 5 (tab) D (ntmfs5c670nl.md section 2, p.1)"}'
            % (ref, role, PARTS["fet"][0], PARTS["fet"][1]))


def lm_line(ref, role):
    return ('%s: {role: "%s", part: %s, lcsc: %s, pins: 6, ds: state/datasheets/lm74700-q1.md, '
            'note: "DBV pins as section 1.2 (Table 5-1, p.3); Figure 10-1 (p.16)"}'
            % (ref, role, PARTS["lm"][0], PARTS["lm"][1]))


def diode(vs, block, tag, pk, src, dst, uref, qref, cref, rref, tpref, en_net, en_from, what, nprefix):
    """One LM74700 + FET ideal diode: FET source = ANODE = src, drain = CATHODE = dst."""
    g, vc, en = "%s_G" % nprefix, "%s_VCAP" % nprefix, "%s_EN" % nprefix
    comp(vs, block, qref, "fet", fet_line(qref, "%s: source %s, drain %s" % (what, src, dst)), {"S": src, "D": dst, "G": g})
    comp(vs, block, uref, "lm", lm_line(uref, "%s controller: ANODE %s, CATHODE %s" % (what, src, dst)),
         {"1": vc, "2": "GND", "3": en, "4": dst, "5": g, "6": src})
    comp(vs, block, cref, "c0603", '%s: {role: "%s charge pump capacitor, VCAP to ANODE (pin 1 to pin 6; >= 0.1 uF and >= 10 x Ciss, p.5, p.17)", value: "0.47 uF 50 V X7R 0603", pins: [1, 2]}' % (cref, uref),
         {"1": vc, "2": src})
    comp(vs, block, rref, "r0402", '%s: {role: "%s EN (pin 3) feed from %s: %s", value: "10k 1%% 0402", pins: [1, 2]}' % (rref, uref, en_from, en_net), {"1": en_from, "2": en})
    comp(vs, block, tpref, "tp", '%s: {role: "test pad on %s EN: hold it to GND with a clip to switch that diode off (bring-up, test T13)", pins: [1]}' % (tpref, uref), {"1": en})
    net(g, vs, [], True, "signal", 40, None, "gate, up to 13.9 V above %s (p.7). Direct, short (p.23): no series part" % src)
    net(vc, vs, [], True, "signal", 40, None, "charge pump, referenced to ANODE (p.3)")
    net(en, vs, [], True, "signal", 26.0, None, "EN behind 10 k. Floating = off (3 uA sink, p.15)")


def connection(vs, block, tag, pk, base, extra_stage_note=""):
    """Dd pair + Dc + capacitors + link at one pack node. base = dict of reference names."""
    b = base
    diode(vs, block, tag, pk, pk, "BAT_BANK", b["UA"], b["QA"], b["CA"], b["RA"], b["TA"], "high with the loads on, shutdown at night", "VLOAD", "discharge diode Dd-a of %s" % tag, "%s_DDA" % tag)
    diode(vs, block, tag, pk, pk, "BAT_BANK", b["UB"], b["QB"], b["CB"], b["RB"], b["TB"], "as the first; own resistor so one open part cannot switch both off", "VLOAD", "discharge diode Dd-b of %s (second of the pair, section 2)" % tag, "%s_DDB" % tag)
    diode(vs, block, tag, pk, "CHG_BUS", pk, b["UC"], b["QC"], b["CC"], b["RC"], b["TC"], "on whenever the charger rail is up", "CHG_BUS", "charge diode Dc of %s" % tag, "%s_DC" % tag)
    comp(vs, block, b["CPK"], "c0603", '%s: {role: "%s to GND: Dd ANODE >= 22 nF and Dc CATHODE >= 0.1 uF (p.5, p.17)", value: "1 uF 50 V X5R 0603", pins: [1, 2]}' % (b["CPK"], pk), {"1": pk, "2": "GND"})
    comp(vs, block, b["CBK"], "c0603", '%s: {role: "BAT_BANK to GND at the Dd cathodes of %s (>= 0.1 uF, p.5)", value: "0.1 uF 50 V X7R 0603", pins: [1, 2]}' % (b["CBK"], tag), {"1": "BAT_BANK", "2": "GND"})
    comp(vs, block, b["CCH"], "c0603", '%s: {role: "CHG_BUS to GND at the Dc anode of %s (>= 22 nF, p.5)", value: "0.1 uF 50 V X7R 0603", pins: [1, 2]}' % (b["CCH"], tag), {"1": "CHG_BUS", "2": "GND"})
    comp(vs, block, b["TPK"], "tp", '%s: {role: "test point %s", pins: [1]}' % (b["TPK"], pk), {"1": pk})
    comp(vs, block, b["JP"], "link", '%s: {role: "fallback level B link across the Dd pair of %s, %s to BAT_BANK, NOT FITTED (section 4)", part: %s, lcsc: %s, value: "1 mohm 1%% 2512 strip", pins: [1, 2], ds: state/datasheets/css2h-2512r-1l00f.md, dnp: true}'
         % (b["JP"], tag, pk, PARTS["link"][0], PARTS["link"][1]), {"1": pk, "2": "BAT_BANK"}, fitted=False)


def a_base(off):
    n = lambda p, k: "%s%d" % (p, k + off)
    return dict(QA=n("Q", 305), QB=n("Q", 306), QC=n("Q", 307), UA=n("U", 302), UB=n("U", 303), UC=n("U", 304), CA=n("C", 306), CB=n("C", 307), CC=n("C", 308),
                CPK=n("C", 309), CBK=n("C", 310), CCH=n("C", 311), RA=n("R", 314), RB=n("R", 315), RC=n("R", 316),
                TPK=n("TP", 307), TA=n("TP", 308), TB=n("TP", 309), TC=n("TP", 310), JP=n("JP", 302), TVS=n("D", 306))


def p_base(off):
    n = lambda p, k: "%s%d" % (p, k + off)
    return dict(QA=n("Q", 403), QB=n("Q", 404), QC=n("Q", 405), UA=n("U", 405), UB=n("U", 406), UC=n("U", 407), CA=n("C", 410), CB=n("C", 411), CC=n("C", 412),
                CPK=n("C", 413), CBK=n("C", 414), CCH=n("C", 415), RA=n("R", 421), RB=n("R", 422), RC=n("R", 423),
                TPK=n("TP", 404), TA=n("TP", 405), TB=n("TP", 406), TC=n("TP", 407), JP=n("JP", 401), DS=n("D", 403), DL=n("D", 404))


BOTH, V4 = ("V4", "V3"), ("V4",)

# ---- shared nets
net("CHG_BUS", BOTH, [], True, "power-high", 26.0, 8.5,
    "charger rail: battery side of JP101; anodes of the four (three) charge diodes. No pack is on it. Dead at night. -1 to -2.2 V for microseconds in the D-017 window event of section 3 (declared excursion)")
for pk, vs, i_, what in (("PK_A1", BOTH, 10, "pack node of A1 behind its D-017 stage"), ("PK_A2", V4, 10, "pack node of A2 behind its D-017 stage"),
                         ("P1_PK", BOTH, 7.0, "pack node of dock 1 on the board side of its shunt"), ("P2_PK", BOTH, 7.0, "pack node of dock 2 on the board side of its shunt")):
    net(pk, vs, [], True, "power-high", 26.0, i_, "%s: Dd anodes, Dc cathode. Not joined to any other pack node. Leak return to GND by its own Schottky (about -0.2 V with a reversed pack)" % what)

# ---- B01
comp(BOTH, "B01", "D107", "clamp", 'D107: {role: "CHG_BUS negative clamp: anode GND, cathode CHG_BUS, at the battery side of JP101 (section 3)", part: %s, lcsc: %s, value: "Schottky 12 A 100 V, TO-277", pins: [A, K], ds: state/datasheets/fsv12100v.md}'
     % (PARTS["clamp"][0], PARTS["clamp"][1]), {"A": "GND", "K": "CHG_BUS"})
R_BLEED = 22.0   # kohm
comp(BOTH, "B01", "R143", "r0603", 'R143: {role: "CHG_BUS bleed to GND: discharges the dead rail (dawn power-on reset, wait time of section 3.5)", value: "%.0fk 1%% 0603", pins: [1, 2]}' % R_BLEED, {"1": "CHG_BUS", "2": "GND"})
comp(BOTH, "B01", "JP103", "link", 'JP103: {role: "fallback level A link, CHG_BUS to PK_A1 (across the charge diode of A1), NOT FITTED (section 4)", part: %s, lcsc: %s, value: "1 mohm 1%% 2512 strip", pins: [1, 2], ds: state/datasheets/css2h-2512r-1l00f.md, dnp: true}'
     % (PARTS["link"][0], PARTS["link"][1]), {"1": "CHG_BUS", "2": "PK_A1"}, fitted=False)
comp(BOTH, "B01", "JP104", "link", 'JP104: {role: "fallback level B link, CHG_BUS to VBAT_SYS, NOT FITTED (section 4)", part: %s, lcsc: %s, value: "1 mohm 1%% 2512 strip", pins: [1, 2], ds: state/datasheets/css2h-2512r-1l00f.md, dnp: true}'
     % (PARTS["link"][0], PARTS["link"][1]), {"1": "CHG_BUS", "2": "VBAT_SYS"}, fitted=False)
RENET.append(("B01", "JP101.2", "VBAT_SYS", "CHG_BUS", BOTH))
HAS_TP112 = "TP112" in refs_of(B01)
if HAS_TP112:
    RENET.append(("B01", "TP112.1", "VBAT_SYS", "CHG_BUS", BOTH))
else:
    comp(BOTH, "B01", "TP112", "tp2", 'TP112: {role: "external-charger landing pad pair (REL-007): pad 1 = CHG_BUS, pad 2 = GND", pins: [1, 2]}', {"1": "CHG_BUS", "2": "GND"})

# ---- B03 stage 1 (A1)
a1b = a_base(0)
for pin in ("Q302.D", "Q303.S", "R306.1", "D302.K"):
    RENET.append(("B03", pin, "BAT_BANK", "PK_A1", BOTH))
comp(BOTH, "B03", a1b["TVS"], "tvs", '%s: {role: "pack-side clamp, bidirectional, BATA_F to GND at J301 (battery_input_stage.md 4.9 option 1; section 3)", part: %s, lcsc: %s, value: "15 V stand-off, 24.4 V clamp at 123 A", pins: [1, 2], ds: state/datasheets/tvs_port_smdj15ca.md}'
     % (a1b["TVS"], PARTS["tvs"][0], PARTS["tvs"][1]), {"1": "BATA_F (V4: BATA1_F)", "2": "GND"})
connection(BOTH, "B03", "A1", "PK_A1", a1b)
for k in range(503, 507):
    comp(BOTH, "B03", "C%d" % k, "bulk", 'C%d: {role: "BAT_BANK bulk (the polymers stay on the charger rail)", part: %s, lcsc: %s, value: "10 uF 10%% 50 V X7R 1206", pins: [1, 2], ds: state/datasheets/bulk_caps.md}'
         % (k, PARTS["bulk"][0], PARTS["bulk"][1]), {"1": "BAT_BANK", "2": "GND"})

# ---- B03 stage 2 (A2): the stage itself is a +20 copy of the stage-1 lines of B03_hub.yaml (two_pack_a.md section 6), then the diodes
S1 = ["J301", "F301", "U301", "Q301", "Q302", "R303", "Q303", "R306", "R307", "R305", "R308", "R309", "D305", "R313", "C304", "JP301", "C301", "R304", "C303",
      "Q304", "D303", "R310", "R311", "R312", "C305", "D304", "C302", "TP301", "TP303", "TP304", "TP306", "D302"]


def plus20(s):
    return re.sub(r"\b([A-Z]+)(3\d\d)\b", lambda m: "%s%d" % (m.group(1), int(m.group(2)) + 20), s)


def ren2(n):
    for a, b in (("BATA_", "BATA2_"), ("HUB_RB_", "HUB2_RB_"), ("HUB_PRES_", "HUB2_PRES_"), ("HUB_BYP_", "HUB2_BYP_")):
        if n.startswith(a):
            return b + n[len(a):]
    return n


STAGE2 = []     # (new ref, copy of, part / value)
for r in S1:
    m = re.search(r"^  %s: \{(.*)$" % r, B03, re.M)
    assert m is not None, "CHECK FAILED: B03 stage-1 line missing for the +20 copy: " + r
    body = m.group(1)
    pm = re.search(r"part: \"?([^,\"}]+)", body)
    vm = re.search(r"value: \"([^\"]+)\"", body)
    STAGE2.append((plus20(r), r, (pm.group(1).strip() if pm else "") + ((" ; " if pm and vm else "") + vm.group(1) if vm else "") or "copper / pad only"))
S2NETS = []     # (name, pins)
b3_netblock = B03[B03.index("\nnets:"):B03.index("\nnc:")]
for m in re.finditer(r"^  ([A-Z0-9_+]+):\s*\{(.*?)pins:\s*\[(.*?)\]", b3_netblock, re.M | re.S):
    name, pins = m.group(1), [p.strip() for p in m.group(3).split(",") if p.strip()]
    mine = [p for p in pins if p.split(".")[0] in S1]
    if not mine:
        continue
    new = ren2(name)
    if name == "BAT_BANK":
        new = "PK_A2"
    S2NETS.append((new, [plus20(p) for p in mine], name))
stage2_pins = sum(len(p) for _, p, _ in S2NETS)
a2b = a_base(20)
comp(V4, "B03", a2b["TVS"], "tvs", '%s: {role: "pack-side clamp of stage 2, BATA2_F to GND at J321", part: %s, lcsc: %s, value: "15 V stand-off, 24.4 V clamp at 123 A", pins: [1, 2], ds: state/datasheets/tvs_port_smdj15ca.md}'
     % (a2b["TVS"], PARTS["tvs"][0], PARTS["tvs"][1]), {"1": "BATA2_F", "2": "GND"})
connection(V4, "B03", "A2", "PK_A2", a2b)
net("PK_A2", V4, [p for n_, pp, _ in S2NETS if n_ == "PK_A2" for p in pp])

# ---- B04 ports
for tag, off in (("P1", 0), ("P2", 30)):
    pb = p_base(off)
    pk, port, src, sh = "%s_PK" % tag, "%s_PORT" % tag, "%s_SRC" % tag, "%s_SH" % tag
    u, q2 = "U%d" % (401 + off), "Q%d" % (402 + off)
    RENET.append(("B04", "R%d.1" % (401 + off), "BAT_BANK", pk, BOTH))
    RENET.append(("B04", "R%d.1" % (402 + off), "BAT_BANK", pk, BOTH))
    for pin in ("%s.5" % u, "C%d.2" % (401 + off), "C%d.1" % (402 + off)):
        RENET.append(("B04", pin, sh, port, BOTH))
    comp(BOTH, "B04", pb["DS"], "sch", '%s: {role: "Schottky across the body diode of %s: anode %s, cathode %s. Keeps %s SRC within 0.3 V of VS with a reversed wing (lm74502.md section 3, p.4), as D304 does on the A stage", part: %s, lcsc: %s, value: "Schottky 1 A, 100 V, SOD-123W", pins: [A, K], ds: state/datasheets/pmeg10010elr.md}'
         % (pb["DS"], q2, src, port, u, PARTS["sch"][0], PARTS["sch"][1]), {"A": src, "K": port})
    comp(BOTH, "B04", pb["DL"], "sch", '%s: {role: "leakage return of %s: anode GND, cathode %s (the INA186 inputs on this node have a -0.3 V limit; D302 no longer reaches it)", part: %s, lcsc: %s, value: "Schottky 1 A, 100 V, SOD-123W", pins: [A, K], ds: state/datasheets/pmeg10010elr.md}'
         % (pb["DL"], pk, pk, PARTS["sch"][0], PARTS["sch"][1]), {"A": "GND", "K": pk})
    connection(BOTH, "B04", tag, pk, pb)

# ---- checks on the list itself
EXPECT = {"fet": {"D", "G", "S"}, "lm": {"1", "2", "3", "4", "5", "6"}, "c0603": {"1", "2"}, "r0402": {"1", "2"}, "r0603": {"1", "2"}, "tp": {"1"}, "tp2": {"1", "2"},
          "link": {"1", "2"}, "tvs": {"1", "2"}, "sch": {"A", "K"}, "clamp": {"A", "K"}, "bulk": {"1", "2"}}
used = {"B01": refs_of(B01), "B03": refs_of(B03), "B04": refs_of(B04)}
seen = set()
g_pins, g_free, g_renet, g_or, g_path = [], [], [], [], []
for vs, block, ref, kind, text, pins, fitted in COMP:
    g_pins.append((set(pins) == EXPECT[kind], ref))
    g_free.append((ref not in used[block] and ref not in seen and ref not in [s[0] for s in STAGE2], ref))
    seen.add(ref)
group("every pin of every added part has a net (LM74700: pins 1 to 6; FET: D, G, S)", g_pins)
group("every added reference is free in its block file as read now, and used once", g_free)
group("every stage-2 reference (stage 1 + 20) is free in B03_hub.yaml", [(new not in used["B03"], new) for new, old, _ in STAGE2])
check("all %d stage-1 lines needed for the +20 copy were found in B03_hub.yaml" % len(S1), len(STAGE2) == len(S1))
for block, pin, old, new, vs in RENET:
    txt = {"B01": B01, "B03": B03, "B04": B04}[block]
    have = net_pins(txt, old)
    g_renet.append((have is not None and pin in have, "%s on %s" % (pin, old)))
    net(new, vs, [pin])
    NETS.setdefault(old, dict(new=False, cls=None, v=None, i=None, add=[], rem=[], note="", vs=set()))["rem"].append((pin, vs))
for vs, block, ref, kind, text, pins, fitted in COMP:
    if kind == "lm":
        q = [c for c in COMP if c[3] == "fet" and c[5]["G"] == pins["5"]][0]
        g_or.append((q[5]["S"] == pins["6"] and q[5]["D"] == pins["4"], ref))
        is_dd = pins["4"] == "BAT_BANK"
        g_path.append(((is_dd and pins["6"].endswith(("PK", "PK_A1", "PK_A2"))) or (pins["6"] == "CHG_BUS" and pins["4"] != "BAT_BANK"), ref))
group("every re-netted pin is on the net this list moves it from, in the block file as read now", g_renet)
group("every LM74700: ANODE (6) = its FET's source, CATHODE (4) = its FET's drain (p.3, Figure 10-1 p.16)", g_or)
group("no diode joins two pack nodes: every Dd is pack node to BAT_BANK, every Dc is CHG_BUS to pack node", g_path)
group("every new net has a class and a voltage, and a current if it is power-high",
      [(bool(n["cls"] and n["v"] and (n["i"] or n["cls"] != "power-high")), name) for name, n in NETS.items() if n["new"]])
pack_nodes = [n for n in NETS if n in ("PK_A1", "PK_A2", "P1_PK", "P2_PK")]
group("no fitted two-pin part joins a pack node to another pack node, to BAT_BANK or to CHG_BUS",
      [(not (c[6] and len(set(c[5].values()) & set(pack_nodes + ["BAT_BANK", "CHG_BUS"])) > 1), c[2]) for c in COMP if c[3] not in ("fet", "lm")])
check("LM74502 SRC limit used for the dock option is the one in lm74502.md", "V(VS) + 0.3 V" in rd("state/datasheets/lm74502.md"))
check("LM74700 DBV pin table in lm74700-q1.md is the one used here", all(("| %d | %s |" % (k, v)) in rd("state/datasheets/lm74700-q1.md") for k, v in LM_PINS.items()))


def count(variant, pred=lambda c: True):
    cs = [c for c in COMP if variant in c[0] and pred(c)]
    return len(cs), sum(1 for c in cs if c[6]), sum(CRT["tp" if c[3] == "tp2" else c[3]] * (2 if c[3] == "tp2" else 1) for c in cs)


# stage-2 base (the D-017 stage copy) from two_pack_a.md 1.5: 32 parts, 716 mm2 with the header and the NTC header; D322 added here
STAGE2_PARTS, STAGE2_MM2 = 32, 716.0
N4, F4, M4 = count("V4")
N3, F3, M3 = count("V3")
PAIR_EXTRA = lambda v: count(v, lambda c: "_DDB" in "".join(c[5].values()) or c[2] in [b["TB"] for b in (a1b, a2b, p_base(0), p_base(30))])
E4, _, EM4 = PAIR_EXTRA("V4")
E3, _, EM3 = PAIR_EXTRA("V3")

S1L = []
B = S1L.append
B("## 1. The circuit and the complete change list")
B("")
B("### 1.1 The circuit (one pack connection; every connection is the same)")
B("")
B("```")
B("                       +--- Dd-a: Q S>D, LM74700 (ANODE = PKn, CATHODE = BAT_BANK, EN <- VLOAD 10k) ---+")
B(" pack --[plug, fuse]--[D-017 stage or port switch]-- PKn                                               +-- BAT_BANK --[R501 1 mohm, INA228]-- VBAT_SYS --[U601]-- VLOAD")
B("                 |                                   |  +--- Dd-b: second FET + second LM74700, same nets, own EN resistor ---+        (loads, always-on supply)")
B("        TVS to GND (A packs:                        |")
B("        new; docks: D401/D431)                       +--- Dc: Q D<S, LM74700 (ANODE = CHG_BUS, CATHODE = PKn, EN <- CHG_BUS 10k) --- CHG_BUS --[JP101]-- CHG_BAT (BQ25756: R102, SRN, FB, 4 polymers)")
B("                                                     |                                                                 |")
B("                                             1 uF + Schottky to GND                                     D107 clamp, R143 bleed, TP112 landing pads to GND")
B("```")
B("")
B("- Each sub-circuit and where it is copied from: **Dd, Dc** = LM74700-Q1 Figure 10-1 (SNOSD17G p.16), capacitor minimums p.5 / p.17, EN use p.15, layout p.23. **Stage** = LM74502 Figure 9-1 (SNOSDE5A p.14) with the D-017 additions, unchanged. "
  "**Dock controller with VS on the pack side and a Schottky across the pack-side FET** = the same Figure 9-1 as the A stage uses it (`B03_hub.yaml` U301, D304). **BATA_F TVS** = `battery_input_stage.md` 4.9 option 1. "
  "**Charger** = BQ25756 Figure 7-1 (SLUSEN5A p.59) up to JP101. **NOT from any figure on file:** a charger behind per-pack ideal diodes; two LM74700 stages in parallel on one source (the Dd pair); the Q304 clamp of D-017.")
B("- What the charger's FB and SRN see: both stay on CHG_BAT (R110.1, R106.1 in `B01_charger.yaml`), which is CHG_BUS through JP101. While any pack takes charge that is the LOWEST conducting pack node + %.0f to %.0f mV (p.6); "
  "with no pack conducting it is the rail's own %.0f to %.0f uF. No pack voltage is on those pins at night (the rail is dead)." % (LM["vreg"][0], LM["vreg"][2], C_CHG[0] * 1e6, C_CHG[2] * 1e6))
B("- Where the bank shunt sits and what it measures: **R501 and U501 stay where they are** (BAT_BANK to VBAT_SYS, U501.8 on BAT_BANK). Current: the sum of what all packs (and the charger through a pack node: Dc, PKn, Dd) deliver to the loads; never negative. "
  "Voltage: the HIGHEST pack node minus the Dd drop: %.0f to %.0f mV with the loads on, a body diode (0.43 to 0.62 V at idle currents, `pack_isolation_a1.md` 1.7) with the loads off. **So with the loads off the INA228 does not read a pack voltage** (review M3): firmware reads it with LOAD_EN high only. "
  "Charge current is read at the charger (IBAT ADC) and per dock (port shunts, which stay on the pack nodes P1_PK / P2_PK); the A packs have no sense of their own." % (LM["vreg"][0], LM["vfull"][2]))
B("")
B("### 1.2 Pins of every new LM74700QDBVRQ1 (pin numbers and names: `lm74700-q1.md` section 2b = datasheet Table 5-1, p.3)")
B("")
prow = []
for vs, block, ref, kind, text, pins, fitted in COMP:
    if kind == "lm":
        prow.append([ref, "/".join(vs), block] + ["%s" % pins[str(k)] for k in range(1, 7)])
L_PINS = table(["Ref", "Variant", "Block", "1 VCAP", "2 GND", "3 EN", "4 CATHODE", "5 GATE", "6 ANODE"], prow)
S1L += L_PINS
B("")
B("- VCAP capacitor from pin 1 to pin 6 (ANODE), not to GND (p.3). EN: each Dd from VLOAD through its own 10 k (VLOAD is 0 V with the loads off, at least 7.65 V with them on, `low_voltage.md` section 1; thresholds %.1f / %.1f V, p.6); "
  "each Dc from CHG_BUS through its own 10 k. **What can disable a Dc:** a clip from its EN pad to GND (1.5 mA through the 10 k at 14.6 V) for bring-up and test T13, or removing the 10 k (EN floating is OFF: 3 uA internal sink, p.15) for fallback level B. No firmware line: no MCU pin is free (`two_pack_a.md` 3.3)."
  % (LM["en_il_min"], LM["en_ih_max"]))
B("- No 0 ohm part in any gate line and no gate-to-source resistor: GATE to gate is one short track as p.23 asks (the 0 ohm positions of `pack_isolation_a1.md` are dropped: they were a single-part cause of finding H2).")
B("")


def frag(variant, block):
    out = ["```yaml", "# %s, %s: components ADDED (dnp = footprint only)" % (block, variant)]
    for vs, blk, ref, kind, text, pins, fitted in COMP:
        if blk == block and variant in vs:
            out.append("  " + text)
    out.append("# %s, %s: nets" % (block, variant))
    for name, n in NETS.items():
        add = [p for p, vs in n["add"] if variant in vs and blk_of(p) == block]
        rem = [p for p, vs in n["rem"] if variant in vs and blk_of(p) == block]
        if not add and not rem:
            continue
        shown = {"BATA_F (V4: BATA1_F)": "BATA1_F" if variant == "V4" else "BATA_F"}.get(name, name)
        owner = (OWNER.get(name) or blk_of([p for p, vs in n["add"]][0])) if n["new"] else None
        if n["new"] and owner == block:
            hdr = "{class: %s, v: %s%s, pins: [%s]" % (n["cls"], n["v"], (", i: %s" % n["i"]) if n["i"] else "", ", ".join(add))
            out.append("  %s: %s%s}   # NEW" % (shown, hdr, (', note: "%s"' % n["note"]) if n["note"] else ""))
        else:
            ops = (["add [%s]" % ", ".join(add)] if add else []) + (["remove [%s]" % ", ".join(rem)] if rem else [])
            out.append("  %s: %s%s" % (shown, "; ".join(ops), "   # new net, defined in %s" % owner if n["new"] else ""))
    out.append("```")
    return out


REF_BLOCK = {c[2]: c[1] for c in COMP}
OWNER = {"CHG_BUS": "B01", "PK_A1": "B03", "PK_A2": "B03", "P1_PK": "B04", "P2_PK": "B04"}


def blk_of(pin):
    r = pin.split(".")[0]
    if r in REF_BLOCK:
        return REF_BLOCK[r]
    m = re.match(r"[A-Z]+(\d)", r)
    return {"1": "B01", "3": "B03", "5": "B03", "6": "B03", "4": "B04"}[m.group(1)]


B("### 1.3 V4 (two packs in A, two docks): change list by block, written as the block files are written")
B("")
B("Reference designators were checked free against the three block files at run time (section 9). `B01_charger.yaml` was being edited by another worker while this ran: it now holds JP102, R141, R142, D105, D106 and TP112, so this list starts at D107, R143, JP103. "
  "A new net is given in full; for an existing net only the pins added and removed are given. In a shared net of one block the pins of the other blocks are listed in that other block's fragment.")
B("")
B("**B01 (charger).** Re-netted: " + "; ".join("%s %s -> %s" % (p, o, n) for b_, p, o, n, v in RENET if b_ == "B01") + ". Nothing removed. R114 / R115 values are another worker's (`charger_bq25756.md` 7.4) and are not touched here.")
B("")
S1L += frag("V4", "B01")
B("")
B("**B03, stage 1 (A1) and the bank.** First the rename of `two_pack_a.md` section 6 (BATA_ -> BATA1_, HUB_RB_ -> HUB1_RB_, HUB_PRES_ -> HUB1_PRES_, HUB_BYP_ -> HUB1_BYP_; V4 only). Re-netted: "
  + "; ".join("%s %s -> %s" % (p, o, n) for b_, p, o, n, v in RENET if b_ == "B03") + ". **D302 moves with them**: its job (leak return for a reversed pack on a dead bus, `battery_input_stage.md` 4.3) is now needed on PK_A1, the node Q302 and Q303 leak out of; "
  "BAT_BANK needs none (every Dd blocks that direction). **Value change:** C305 47 nF 50 V -> 47 nF 100 V X7R 0603 (it sees the pack-side clamp voltage, section 3.3; a 100 V 0603 part of that value is NOT ON FILE: to be chosen). C302 is already 100 V in the block. Footprint of every diode FET: `copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL`, PASS in `state/footprints.md`; controller: `Package_TO_SOT_SMD:SOT-23-6`, PASS.")
B("")
S1L += frag("V4", "B03")
B("")
B("**B03, stage 2 (A2): does not exist in the block yet.** Defined here as `two_pack_a.md` section 6 does: every stage-1 line of `B03_hub.yaml` as it stands today, reference + 20, nets BATA2_ / HUB2_, with the bus-side pins on PK_A2 instead of BAT_BANK. "
  "Role and note text = the stage-1 line with A2 for A; C325 takes the 100 V value like C305. %d parts (read from the block by the script; D322 is the copy of D302, which `two_pack_a.md` did not double because both stages shared the bank node). "
  "The second NTC input (J102 and the comparator of `two_pack_a.md` section 4) is in B01 and is NOT part of this list; the B01 references that study proposed (R141 to R145) are now taken by other parts and need new numbers." % len(STAGE2))
B("")
S1L += table(["New ref", "Copy of", "Part / value (from the stage-1 line)"], [list(x) for x in STAGE2])
B("")
B("```yaml")
B("# B03, V4: nets of stage 2 (a +20 copy of the stage-1 nets; PK_A2 and GND are completed by the fragment above)")
for name, pins, old in S2NETS:
    B("  %s: {pins: [%s]}   # copy of %s%s" % (name, ", ".join(pins), old, " (class, v, i as that net)" if name not in ("GND", "PK_A2") else ""))
B("```")
B("")
B("**B04 (ports).** Re-netted: " + "; ".join("%s %s -> %s" % (p, o, n) for b_, p, o, n, v in RENET if b_ == "B04") + ". BAT_BANK loses R401.1, R402.1, R431.1, R432.1. P1_SH / P2_SH keep R401.2 / R431.2, Q401.D / Q431.D and the Kelvin taps R403.1 / R433.1 only.")
B("")
S1L += frag("V4", "B04")
B("")
B("### 1.4 The dock controller supply (U401.5 / U431.5): the net, the reason, and what it does to `port_switch.md`")
B("")
drow = [
    ("VS stays on P1_SH (today's line)", "P1_SH = P1_PK through 2 mohm. P1_PK is fed only by Dc (charger rail) or by the wing through a port that is already on. **At night an off port has no supply and cannot be switched on** (a wing docked after dusk, or a port that tripped, stays off until the sun is up)", "rejected"),
    ("VS on BAT_BANK (\"VS = bus\", as `port_switch.md` assumes)", "alive whenever firmware is. But with the port on, SRC = P1_PK, and P1_PK sits ABOVE BAT_BANK by the Dd drop: %.0f to %.0f mV in regulation, a body diode (0.43 to 0.62 V) whenever the loads are off or Dd is waking. "
     "LM74502 absolute maximum with VS > 0: SRC <= V(VS) (SNOSDE5A p.4, `lm74502.md` section 3). Outside it by up to a diode drop, every night" % (LM["vreg"][0], LM["vfull"][2]), "rejected on p.4"),
    ("**VS on P1_PORT (pack side), Schottky D403 across Q402** (chosen)", "the arrangement of the A stage (U301: VS on BATA_F, D304 across Q301) = TI Figure 9-1 with the pack as the supply. Alive whenever a wing is on the port. "
     "A reversed wing makes VS negative: the controller cannot enhance the FETs even if firmware arms it, and D403 holds SRC within about 0.21 V of VS at leakage currents (typical, extrapolated curve, as for D304: `battery_input_stage.md` 4.4). Port on and current flowing board to wing: SRC is above VS by I x RDS(on) of Q402 = %.0f mV at %.0f A: "
     "the same millivolt figure every LM74502 on this board already has in one current direction" % (I_LFH * R_Q302, I_LFH), "**chosen**"),
]
S1L += table(["Option", "What happens", "Verdict"], drow)
B("")
B("Consequences for `port_switch.md` (NOT re-run here; each line is a section its owner has to redo before capture):")
B("")
e_dock = 0.5 * C_CHG[2] * (V_CHG_MAX ** 2 - V_CUT ** 2) * 1000
for x in [
    "Section 0 (drawing), section 11 (BOM line \"VS = bus\"): VS = port; D403 / D433, D404 / D434 added.",
    "Section 5 and 5.1 (short on an ON port): the source behind the port is no longer a stiff bank. BAT_BANK cannot feed it (Dd). What can: the charger rail's %.0f uF (%.1f mJ in all from %.2f V) plus the charger's own current limit, and the wing itself. "
    "The first microseconds are as computed there (same loop); after that the event ends by itself. **New:** VS collapses with the shorted port, so the controller that has to pull the gate down loses its supply during the fault. What GATE does then is NOT ON FILE: bench." % (C_CHG[2] * 1e6, 0.5 * C_CHG[2] * V_CHG_MAX ** 2 * 1000, V_CHG_MAX),
    "Section 6 (slow turn-on): arming a port onto a wing that is lower than the charger rail discharges the rail into the wing through the ramping FET pair: up to %.1f mJ (rail %.2f V, wing %.1f V), then the charger current. The case that section already passed is 22.0 mJ at 29.2 V (its section 7), so this is bounded by it on energy, not shown on current. Bench T10." % (e_dock, V_CHG_MAX, V_CUT),
    "Section 7 (reversed pack): the double fault \"reversed pack and firmware arms anyway\" needs VS positive; with VS on the port it is negative. SRC against VS: D403. EN and OV pins with VS <= 0 may sit between V(VS) and V(VS) + 65 V (p.4): 0 to 3.3 V is inside.",
    "Section 8 (arming rule): \"within 0.2 V of the bus\" is no longer what prevents pack-to-pack current (the diodes do). The rule becomes: positive port voltage above the cut-off, nothing else. **With a fallback link fitted (section 4) the 0.2 V rule is a safety rule again: two firmware builds, selected by a board strap or a stored flag. Stated, not designed.** Concern 6 of that file (no path that brings a pack within 0.2 V) disappears.",
    "Section 9 (standing current): the LM74502's 45 / 65 uA (on) and 0.9 / 1.5 uA (off) come from the wing, not from the bank. The kit total is unchanged.",
    "INA186 inputs: now on P1_PK / P2_PK. Limit -0.3 V (that file, 5.1): held by D404 / D434 at leakage currents (typical curve). The node cannot follow CHG_BUS negative (Dc blocks that way).",
    "\"A B pack alone cannot start a dead board\" (section 7) stays true: the latch needs the 3.3 V rail, which needs BAT_BANK.",
]:
    B("- " + x)
B("")
B("### 1.5 V3 (one pack in A, two docks)")
B("")
v4only = [c[2] for c in COMP if c[0] == V4]
B("V3 is V4 without the second A stage: **drop** the whole stage-2 table of 1.3 (%d parts), the rename to BATA1_ / HUB1_ (the nets keep today's names; D306.1 is on BATA_F), the net PK_A2, and these %d parts of the fragments: %s. "
  "B01 and B04 are identical to V4. Everything else in this file (clamps, links, levels, bench) is the same; the charger default R114 is then sized for one LF-H either way."
  % (len(STAGE2), len(v4only), ", ".join(v4only)))
B("")
B("### 1.6 Parts count and courtyard area (NOT packed layouts)")
B("")
B("Courtyards read from `state/footprints.md` by the script: DFN-5 %s, SOT-23-6 %s, SMC %s, SOD-123W %s, TO-277A %s, 2512 strip %s, 1206 %s, 0603 %s, 0402 %s, test pad %s mm."
  % (CRT_TXT["fet"], CRT_TXT["lm"], CRT_TXT["tvs"], CRT_TXT["sch"], CRT_TXT["clamp"], CRT_TXT["link"], CRT_TXT["bulk"], CRT_TXT["c0603"], CRT_TXT["r0402"], CRT_TXT["tp"]))
B("")
arow = []
for nm, n, f, m in (("**V4**, isolation parts of this list", N4, F4, M4), ("V4 with single Dd (no second FET / controller; section 2 option M1)", N4 - E4, F4 - E4, M4 - EM4),
                    ("V4 including the second A stage itself (%d parts, %.0f mm2: `two_pack_a.md` 1.5)" % (STAGE2_PARTS, STAGE2_MM2), N4 + STAGE2_PARTS, F4 + STAGE2_PARTS - 1, M4 + STAGE2_MM2),
                    ("**V3**, isolation parts of this list", N3, F3, M3), ("V3 with single Dd", N3 - E3, F3 - E3, M3 - EM3),
                    ("for comparison: `pack_isolation_a1.md` section 6, four connections", 72, 67, 882.0)):
    arow.append([nm, n, f, "%.0f" % m, "%.0f (%.1f %%)" % (m * PLACE[0], m * PLACE[0] / ENVELOPE * 100), "%.0f (%.1f %%)" % (m * PLACE[1], m * PLACE[1] / ENVELOPE * 100)])
S1L += table(["Variant", "Placements", "Fitted", "Courtyard sum, mm2", "x %.2f, mm2 (share of %.0f mm2)" % (PLACE[0], ENVELOPE), "x %.1f" % PLACE[1]], arow)
B("")
B("- **These are sums of courtyards and two multipliers. Neither is a layout; no module was packed and no layout file was opened.** The x %.2f is the present hub module's bounding box over its courtyard sum (`two_pack_a.md` 1.5); x %.1f is ASSUMED. "
  "The base board does not pack on envelope v5 as it is (review H6: 28 to 29 of 34 checks)." % PLACE)
B("- **A1 here costs more than `pack_isolation_a1.md` said: %.0f mm2 of courtyard against 882 mm2 (V4).** The difference is the second Dd FET and controller per connection (%d parts, %.0f mm2), the two pack-side TVS (%.0f mm2), the port Schottkys, the EN resistors and pads; the dock FET is now the same DFN-5 part."
  % (M4, E4, EM4, 2 * CRT["tvs"]))
B("- One FET part number (NTMFS5C670NLT1G) and one controller in every diode position: V4 %d + %d, V3 %d + %d. The BSC027N06LS5 of the first pass is dropped (its footprint was unchecked and its stock thin): with two FETs in parallel the pair is what has to sit in the p.17 window (6.2)."
  % (sum(1 for c in COMP if c[3] == "fet"), sum(1 for c in COMP if c[3] == "lm"), sum(1 for c in COMP if c[3] == "fet" and "V3" in c[0]), sum(1 for c in COMP if c[3] == "lm" and "V3" in c[0])))
B("- Not in the list and still owed by their owners: `_shared.yaml` (classes of CHG_BUS and the PK nets; BAT_BANK note), `derating.md` rows for every new part, `battery_input_stage.md` 4.2 / 4.3 with the bypass and D302 on PKn, `battery_side.md` section 6 for a BAT_BANK with 4 x 10 uF and no polymer, `low_voltage.md` 3.3, `port_switch.md` as listed in 1.4, `layer_count.md`.")
B("")

# =================================================================== 2. H2 open gate drive
S2L = []
B = S2L.append


def vf25(i):
    """NTMFS5C670NL body diode, 25 C, typical: Figure 10 (p.4) [curve] as read in pack_isolation_a1.py: 0.70 V at 1 A, 0.79 V at 10 A."""
    return 0.70 + 0.09 * math.log10(i)


K_VF = (1.0e-3, 1.8e-3)   # V/K: p.2 table (0.9 -> 0.8 V typ from 25 to 125 C at 35 A) / the 125 C curve of Figure 10 near 1 A (0.18 V lower) [curve]


def tj_bd(i, rth, k, tair):
    """Body diode carrying i: T = tair + rth * i * (vf25 - k (T - 25)), solved."""
    t = (tair + rth * i * (vf25(i) + 25.0 * k)) / (1.0 + rth * i * k)
    return t, i * (vf25(i) - k * (t - 25.0))


def tj_on(i, vreg_mv, tair, rth=RTH_BOARD):
    """One FET enhanced, maximum RDS(on) at its own temperature, drop at least the regulation threshold."""
    tj = tair
    for _ in range(80):
        r = FET["r10"][1] * interp(FET["factor"], tj)
        drop = max(vreg_mv, i * r)
        p = i * drop / 1000.0
        tj = tair + p * rth
    return tj, drop, p


B("## 2. H2: an open gate drive leaves a body diode carrying the full current")
B("")
B("### 2.1 Junction temperature with the body diode conducting (no mitigation) [calc]")
B("")
B("Body-diode drop of the NTMFS5C670NL: 25 C typical curve 0.70 V at 1 A, 0.79 V at 10 A (Figure 10, p.4 [curve]); falling with temperature by %.1f mV/K (table p.2: 0.9 V to 0.8 V typical at 35 A from 25 to 125 C) to %.1f mV/K (the 125 C curve near 1 A [curve]). "
  "Thermal resistance: %.0f K/W on 650 mm2 of 2 oz copper (p.1, Note 2: a figure this board will not reach) and %.0f K/W ASSUMED. Air %.0f C. Maximum junction %.0f C (p.1); project rule 20 C under it = %.0f C."
  % (K_VF[0] * 1000, K_VF[1] * 1000, RTH_DS, RTH_BOARD, T_AIR, FET["tjmax"], FET["tjmax"] - 20))
B("")
POS = [("Dd, A pack", I_LFH, "LF-H protection"), ("Dd, dock, working limit", 7.0, "`port_switch.md` 3a"), ("Dd, dock, trip level", I_DOCK, "port trip"),
       ("Dc, no firmware, R114 22.6 k", ICHG_NOFW["22.6 k (proposed, charger_bq25756.md 7.4)"], "ICHG pin maximum, all into one pack"),
       ("Dc, no firmware, R114 16.5 k", ICHG_NOFW["16.5 k (in B01 today)"], "as above"), ("Dc, LF-H maximum charge", I_CHG_LFH, "firmware ceiling per pack"),
       ("Dc, 8 A state into one pack", I_CHG_8A, "firmware error or one pack left")]
hrow = []
BD = {}
for name, i, basis in POS:
    a = tj_bd(i, RTH_BOARD, K_VF[1], T_AIR)
    b_ = tj_bd(i, RTH_BOARD, K_VF[0], T_AIR)
    c = tj_bd(i, RTH_DS, K_VF[1], T_AIR)
    BD[name] = (a, b_, c)
    worst = max(a[0], b_[0])
    hrow.append([name, "%.2f A (%s)" % (i, basis), "%.2f V, %.1f W" % (vf25(i), i * vf25(i)), "%.1f to %.1f W" % (a[1], b_[1]), "%.0f to %.0f C" % (a[0], b_[0]), "%.0f C" % c[0],
                 "**over the maximum**" if worst > FET["tjmax"] else ("over the 20 C rule" if worst > FET["tjmax"] - 20 else "inside")])
S2L += table(["Position", "Current", "Drop and loss at 25 C", "Loss at the settled temperature (the drop falls as it heats; beyond 175 C the model is an extrapolation and the part is gone)", "Tj on %.0f K/W" % RTH_BOARD, "Tj on %.0f K/W, %.1f mV/K" % (RTH_DS, K_VF[1] * 1000), "Against %.0f C / %.0f C" % (FET["tjmax"], FET["tjmax"] - 20)], hrow)
B("")


def i_at(tlim, k):
    lo, hi = 0.5, 12.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if tj_bd(mid, RTH_BOARD, k, T_AIR)[0] > tlim:
            hi = mid
        else:
            lo = mid
    return lo


i155 = (i_at(FET["tjmax"] - 20, K_VF[0]), i_at(FET["tjmax"] - 20, K_VF[1]))
i175 = (i_at(FET["tjmax"], K_VF[0]), i_at(FET["tjmax"], K_VF[1]))
B("- **On %.0f K/W a body diode stays under %.0f C up to %.1f to %.1f A and under the %.0f C maximum up to %.1f to %.1f A** [calc]. Every discharge position is far beyond that, and so is a charge diode at the LF-H maximum."
  % (RTH_BOARD, FET["tjmax"] - 20, i155[0], i155[1], FET["tjmax"], i175[0], i175[1]))
B("- Single parts that cause it at one diode: the EN resistor open, the VCAP capacitor shorted or cracked, an open joint at VCAP, GND (pin 2), EN, GATE or ANODE of the controller, an open gate joint at the FET. (The 0 ohm gate links of the first pass are gone.)")
B("- Today's stage fails the other way (no gate drive = pack offline). **This is a fault class A1 adds.**")
B("")
B("### 2.2 The options, each with its cost and what it leaves undetected")
B("")
# detector numbers
RS = dict(pk=(866.0, 20.0, 133.0), bank=(866.0, 133.0), chg=(866.0, 150.0))     # kohm, E96 values at 0.1 %: NOT checked for stock
kL = RS["pk"][2] / sum(RS["pk"])
kH = (RS["pk"][1] + RS["pk"][2]) / sum(RS["pk"])
kB = RS["bank"][1] / sum(RS["bank"])
kC = RS["chg"][1] / sum(RS["chg"])
VOS = 0.008        # V, TLV7022 input offset maximum (tlv7022.md p.8)
CMP_IQ = (4.7, 9.0)   # uA per channel at 1.8 V (p.8); the figure at 3.3 V is NOT ON FILE


def thr(v, kref, ksen):
    nom = v * (kref / ksen - 1.0)
    tol = v * 2 * 0.002 * (1 - kref) + VOS / ksen
    return nom - tol, nom, nom + tol


t8 = thr(V_CUT, kB, kL)
t14 = thr(V_FULL, kB, kL)
t8c = thr(V_CUT, kH, kC)
t14c = thr(V_FULL, kH, kC)
norm_max = max(LM["vfull"][2], tj_on(I_DOCK, LM["vreg"][2], T_AIR)[1]) / 1000.0
vf_fault = vf25(2.0) - K_VF[1] * 125.0
C_WAKE = 0.47
t_wake = LM["entdly"][1] / 1000 + C_WAKE * 1.1 * LM["uvlor"][2] / LM["ipump"][0] * 1000        # ms, worst (p.13 equation 1, p.7)
tau_need = -t_wake / math.log(1 - min(t8[0], t8c[0]) / 0.75)
t_trip = -tau_need * math.log(1 - max(t14[2], t14c[2]) / vf_fault) if max(t14[2], t14c[2]) < vf_fault else float("inf")
T_ON_MIN = 140.0   # ms, shortest re-close delay of the D-017 stage (DECISIONS D-017: on 0.14 to 0.77 s)
duty = t_trip / (t_trip + T_ON_MIN)
p_hic = duty * I_LFH * vf_fault
tj_hic = T_AIR + RTH_BOARD * p_hic
det_parts_dock = 2 * 7 + 6
det_ua = 2 * V_FULL / sum(RS["pk"]) * 1000 + V_FULL / sum(RS["bank"]) * 1000
pair_h7 = tj_on(I_LFH / 2, LM["vreg"][2], T_AIR)
pair_h10 = tj_on(I_DOCK / 2, LM["vreg"][2], T_AIR)
one7 = tj_on(I_LFH, LM["vreg"][2], T_AIR)
one10 = tj_on(I_DOCK, LM["vreg"][2], T_AIR)
one7h = tj_on(I_LFH, LM["vreg"][2], T_AIR_HI)
one10h = tj_on(I_DOCK, LM["vreg"][2], T_AIR_HI)
check("Dd pair, one gate drive open: the surviving FET at 7 A in 70 C air is 20 C under its maximum", one7[0] <= FET["tjmax"] - 20, "%.0f C" % one7[0])
check("Dd pair, one gate drive open: the surviving FET at 10 A in 70 C air is 20 C under its maximum", one10[0] <= FET["tjmax"] - 20, "%.0f C" % one10[0])
check("Dd pair, one gate drive open: the failed FET's body diode sees less than 0.3 V", one10[1] / 1000.0 < 0.3, "%.0f mV at 10 A" % one10[1])
orow = [
    ("M0: nothing (first pass)", "0", "table 2.1: %.0f to %.0f C at 7 A, more at 10 A" % (BD["Dd, A pack"][0][0], BD["Dd, A pack"][1][0]), "everything; no symptom on the A packs", "not acceptable unattended"),
    ("M1: remove the causes that can be removed + production test", "-2 parts per connection (the gate links); test T13 on every board with the EN pads",
     "catches assembly faults (tombstoned resistor, open joint) before deployment", "any joint or capacitor that fails in service", "necessary, not sufficient"),
    ("**M2: a second FET and a second controller in parallel at every Dd** (in the change list)",
     "+%d parts, +%.0f mm2 courtyard (V4); +%d, +%.0f (V3); +%.1f / +%.1f uA per pack at night" % (E4, EM4, E3, EM3, LM["ishdn"][0] + LM["icath"][0], LM["ishdn"][1] + LM["icath"][1]),
     "with one gate drive open the other FET carries everything: %.0f mV, %.0f mW, %.0f C at %.0f A; %.0f mV, %.0f mW, %.0f C at %.0f A (worst RDS(on), %.0f C air, %.0f K/W); the failed FET's body diode sees that drop and does not conduct. No trip, no logic, nothing that can switch a healthy pack off"
     % (one7[1], one7[2] * 1000, one7[0], I_LFH, one10[1], one10[2] * 1000, one10[0], I_DOCK, T_AIR, RTH_BOARD),
     "the first open is silent (harmless, found only by T13); a second open on the same pack is table 2.1; a SHORTED FET (packs joined) is twice as likely and as silent as before; two LM74700 regulating in parallel has no figure on file (bench T12)", "**recommended for Dd**"),
    ("M3: the same pair at every Dc", "+%d parts, +%.0f mm2 (V4)" % (E4, EM4), "as M2 for the charge path", "as M2", "owner's choice: 2.1 shows a single Dc on its body diode is inside the 20 C rule only up to %.1f A" % i155[0]),
    ("M4: detect and trip in hardware (dual comparator per pack on divided PKn / BAT_BANK / CHG_BUS; consequence without firmware)",
     "docks only: %d parts, about %.0f uA at night from the dividers + %.0f / %.0f uA per comparator pair on the 3.3 V rail (figure at 1.8 V; 3.3 V NOT ON FILE)" % (det_parts_dock, det_ua, 2 * CMP_IQ[0], 2 * CMP_IQ[1]),
     "threshold %.2f to %.2f V at %.1f V and %.2f to %.2f V at %.1f V (0.1 %% dividers, %.0f mV offset, p.8) against a normal drop of at most %.2f V and a hot body diode of about %.2f V at 2 A. On a dock the comparator can clear the existing latch (P1_CLR_N): port off and latched, no firmware"
     % (t8[0], t8[2], V_CUT, t14[0], t14[2], V_FULL, VOS * 1000, norm_max, vf_fault),
     "currents too small to heat; the detector's own faults; a false trip costs a wing until firmware re-arms",
     "**not adopted.** On an A stage there is no latch: the stage would re-close after %.2f s and trip again. To ignore the %.0f ms a Dd or Dc legitimately spends on its body diode while its pump starts (p.13), the filter needs %.0f ms; a real fault is then seen after %s ms: duty %.0f %%, %.1f W average, %.0f C. And every Dc starts from a dead rail at dawn at the same moment: a filter that is too short would open all packs together. Too many ways to switch a healthy pack off on a one-spin board"
     % (T_ON_MIN / 1000, t_wake, tau_need, ("%.0f" % t_trip) if t_trip != float("inf") else "never", duty * 100, p_hic, tj_hic)),
    ("M5: firmware only, from what is already measured", "0 parts", "docks: port voltage sense against the INA228 bus voltage shows a Dd on its body diode (0.5 V and more against %.2f V) while the port carries current; firmware opens the port" % norm_max,
     "A packs (no per-pack voltage or current); every Dc; anything with firmware down", "use it as well: free"),
]
S2L += table(["Option", "Cost", "What it does", "What stays undetected", "Verdict"], [list(x) for x in orow])
B("")
B("- **Result for Dd:** closed on paper for any single open in a gate drive, on two conditions that are not paper: that two controllers share one FET pair's job without fighting (bench T12), and that the assumed %.0f K/W holds for the surviving FET. In %.0f C air the survivor is at %.0f C (7 A) and %.0f C (10 A): %s."
  % (RTH_BOARD, T_AIR_HI, one7h[0], one10h[0], "inside the 20 C rule" if max(one7h[0], one10h[0]) <= FET["tjmax"] - 20 else "**the 10 A figure is outside the 20 C rule at that air temperature**"))
dc_lfh = BD["Dc, LF-H maximum charge"]
dc_nofw = BD["Dc, no firmware, R114 22.6 k"]


def against(t):
    return "over the %.0f C maximum" % FET["tjmax"] if t > FET["tjmax"] else ("under the maximum but outside the 20 C rule" if t > FET["tjmax"] - 20 else "inside the 20 C rule")


def span(a, b):
    return against(a) if against(a) == against(b) else "%s on the first figure, %s on the second" % (against(a), against(b))


B("- **Result for Dc: NOT closed.** A single Dc with an open gate drive is at %.0f to %.0f C at the LF-H maximum of %.2f A on the assumed %.0f K/W (%s), and far over in the 8 A state if all of it goes into one pack. "
  "The charge current is bounded by the charger even with no firmware: %.2f A with 22.6 k gives %.0f to %.0f C (%s); with the 16.5 k that is in the block today, %.2f A and %.0f to %.0f C (%s). The owner chooses between M3 (%d more parts) and accepting this with T13 on every board."
  % (dc_lfh[0][0], dc_lfh[1][0], I_CHG_LFH, RTH_BOARD, span(dc_lfh[0][0], dc_lfh[1][0]), ICHG_NOFW["22.6 k (proposed, charger_bq25756.md 7.4)"],
     dc_nofw[0][0], dc_nofw[1][0], span(dc_nofw[0][0], dc_nofw[1][0]), ICHG_NOFW["16.5 k (in B01 today)"], BD["Dc, no firmware, R114 16.5 k"][0][0], BD["Dc, no firmware, R114 16.5 k"][1][0],
     span(BD["Dc, no firmware, R114 16.5 k"][0][0], BD["Dc, no firmware, R114 16.5 k"][1][0]), E4))
B("- Normal state of the pair (both drives working): each FET carries half: %.0f mV, %.0f mW each at %.0f A total; %.0f mV, %.0f mW each at %.0f A (worst column). The hot single-FET figure the review found above the full-conduction threshold (60.6 mV at 7 A against %.0f mV) is %.0f mV for the pair's survivor and regulation (%.0f mV) for the healthy pair."
  % (pair_h7[1], pair_h7[2] * 1000, I_LFH, pair_h10[1], pair_h10[2] * 1000, I_DOCK, LM["vfull"][2], one7[1], pair_h7[1]))
B("")

# =================================================================== 3. H1 reversed pack with inductance
S3L = []
B = S3L.append


def event(r_pack, r_path, esr, l_uh, hfe):
    r_a = esr + R_JP101 + FET["r10"][0] + R_Q302          # mohm: capacitor to the stage's source node
    r_b = r_path + r_pack - R_Q302                        # mohm: source node to the pack EMF (Q301 on this side)
    r = (r_a + r_b) / 1000.0
    ll, c = l_uh * 1e-6, C_CHG[2]
    i, vc, q, t, dt = 0.0, V_CHG_MAX, QG_STAGE * 1e-9, 0.0, 2e-9
    ipk = i2t = t_neg = t_low = 0.0
    floor = False
    while q > 0 and t < 400e-6:
        i += (vc + V_FULL - i * r) / ll * dt
        if not floor:
            vc -= i * dt / c
            if vc <= V_FLOOR:
                vc, floor = V_FLOOR, True
        v_src = vc - i * r_a / 1000.0
        if v_src < -VBE_TRIP:
            if not t_neg:
                t_neg = t
            q -= hfe * (-v_src - VBE_TRIP) / (R312 * 1000.0) * dt
        if vc - i * esr / 1000.0 < -0.3:
            t_low += dt
        ipk = max(ipk, i)
        i2t += i * i * dt
        t += dt
    opened = q <= 0
    vclamp = TVS["vbr"][1] + (TVS["vc"] - TVS["vbr"][1]) / TVS["ipp"] * i          # straight line through the two datasheet points, extended
    vavg = (vclamp + TVS["vbr"][1]) / 2.0
    t_dec = ll * i / (vavg - V_FULL)
    e_l = 0.5 * ll * i * i
    p_rated = TVS["ppk"] * math.sqrt(1e-3 / max(t_dec, 1e-6))                     # Figure 2 (smdj_littelfuse.pdf p.3) [curve]: 3 kW at 1 ms, slope -1/2, read down to 1 us
    return dict(opened=opened, ipk=ipk, t_neg=t_neg * 1e6, t_open=t * 1e6, i_off=i, e_l=e_l * 1000, i2t=i2t, t_low=t_low * 1e6 + t_dec * 1e6,
                src_vs=ipk * R_Q301 / 1000.0, vclamp=vclamp, t_dec=t_dec * 1e6, p_pk=i * vclamp, p_rated=p_rated, e_tvs=e_l * vavg / (vavg - V_FULL) * 1000,
                ib_ma=(lambda v: max(0.0, (-v - VBE_TRIP)) / R312)(V_FLOOR - i * r_a / 1000.0))


CASES = [("zero-ohm pack, shortest leads, ESR 0 (bound)", 0.0, R_PATH[0], 0.0),
         ("30 mohm pack (ASSUMED low end), shortest leads", 30.0, R_PATH[0], ESR_EFF),
         ("50 mohm pack (the repo's indication), longest leads", 50.0, R_PATH[1], ESR_EFF)]
EV = {}
for name, rp, rpath, esr in CASES:
    for l_uh in L_RANGE:
        EV[(name, l_uh)] = event(rp, rpath, esr, l_uh, HFE[0])
group("event model: the stage opens in every case", [(e["opened"], "%s %.2f uH" % (k[0][:12], k[1])) for k, e in EV.items()])
B("## 3. H1: a reversed A pack inside a D-017 window, with lead inductance and the stage's own parts")
B("")
B("The event (as `pack_isolation_a1.md` section 2): the stage's FETs are closed (window a, b or c of D-017), the charger rail is up, a reversed pack lands. The rail's %.0f uF discharges into the pack through Dc, PK_A1, Q302, Q301, the fuse and the leads; the rail is then held near %.1f V by D107 and the charger's body diodes (ASSUMED floor: no forward drop of the FSV12100V is on file above 12 A) "
  "while the pack keeps driving current; the stage's source node goes negative; Q304 discharges the gates; the stage opens with the lead current still flowing." % (C_CHG[2] * 1e6, V_FLOOR))
B("")
B("**Model** [calc, time-stepped in the script]: series R-L with the rail capacitor; base current of Q304 = (how far the source node is below -%.1f V) / R312 %.0f k, computed at every step (no fixed collector current is assumed any more); collector current = hFE %.0f x that (the minimum on file, at 50 mA; %.0f at 10 mA: `mmbt3904l.md`); "
  "the FETs are taken as fully on until all %.0f nC of gate charge is gone, then open. U301 is given no part in turning the gate off (its behaviour with VS negative is NOT ON FILE). **Lead inductance %.2f / %.1f / %.1f uH is the reviewer's estimate (two 305 mm 18 AWG leads 3 mm apart, plus the pack); the repo has no inductance figure for the leads or the pack.**"
  % (VBE_TRIP, R312, HFE[0], HFE[1], QG_STAGE, L_RANGE[0], L_RANGE[1], L_RANGE[2]))
B("")
B("### 3.1 The event [calc]")
B("")
erow = []
for (name, l_uh), e in EV.items():
    erow.append([name, "%.2f" % l_uh, "%.0f A" % e["ipk"], "%.1f us" % e["t_neg"], "%.1f us" % e["t_open"], "%.0f A" % e["i_off"], "%.1f mJ" % e["e_l"],
                 "%.2f mA" % e["ib_ma"], "%.0f us" % e["t_low"], "%.1f A2s (%.0f %%)" % (e["i2t"], e["i2t"] / I2T_FUSE * 100)])
S3L += table(["Case", "L, uH", "Peak current", "Source node below -%.1f V after" % VBE_TRIP, "Stage open after", "Current at that moment", "Energy in the leads", "Q304 base current at that moment",
              "CHG_BUS below -0.3 V for about", "I2t against the fuse's %.0f A2s" % I2T_FUSE], erow)
B("")
group("the event stays under half of F301's melting I2t in every case (largest %.1f A2s)" % max(e["i2t"] for e in EV.values()),
      [(e["i2t"] < 0.5 * I2T_FUSE, "%s %.2f uH" % (k[0][:12], k[1])) for k, e in EV.items()])
ipk_all = [e["ipk"] for e in EV.values()]
ioff_all = [e["i_off"] for e in EV.values()]
topen_all = [e["t_open"] for e in EV.values()]
B("- **The stage has to break %.0f to %.0f A itself**, %.0f to %.0f us after the pack lands. The first pass (no inductance, 50 mA assumed in Q304) said 6 to 19 us and did not look at what breaking that current does. The review's own run gave 128 to 672 A; this model, with the base drive computed, is of the same order."
  % (min(ioff_all), max(ioff_all), min(topen_all), max(topen_all)))
B("- The fuse does not open in any row: the stage ends the event, not the fuse.")
B("")
B("### 3.2 Each part against its limit, without and with the changes of this file [calc]")
B("")
lrow = []
ver = dict(q302_av=0, vs=0, src=0, dc=0, q301=0, tvs=0, vds80=0, n=0)
for (name, l_uh), e in EV.items():
    vs_no = (V_FLOOR - Q302_VBR[0] - 0.7, V_FLOOR - Q302_VBR[1] - 0.7)
    lrow.append([name.split(",")[0], "%.2f" % l_uh,
                 "%.0f A against %.0f A: **outside**" % (e["i_off"], Q302_IAV) if e["i_off"] > Q302_IAV else "inside",
                 "%.0f to %.0f V: %s" % (vs_no[0], vs_no[1], "**at or over**" if vs_no[1] <= U301_VS_MIN + 5 else "inside"),
                 "%.1f V (%.0f %% of %.0f V)" % (e["vclamp"], e["vclamp"] / FET["vds"] * 100, FET["vds"]),
                 "-%.1f V" % e["vclamp"],
                 "%.1f kW for %.1f us against %.0f kW: %.0f %%" % (e["p_pk"] / 1000, e["t_dec"], e["p_rated"] / 1000, e["p_pk"] / e["p_rated"] * 100),
                 "%.2f V: %s" % (e["src_vs"], "**EXCEEDED**" if e["src_vs"] > U301_SRC_OVER_VS else "inside"),
                 "%.0f A: %s" % (e["ipk"], "**EXCEEDED**" if e["ipk"] > FET["is_pulse"] else "inside"),
                 "%s" % ("**EXCEEDED**" if e["ipk"] > Q301_IDM else "inside")])
    ver["n"] += 1
    ver["q302_av"] += e["i_off"] > Q302_IAV
    ver["src"] += e["src_vs"] > U301_SRC_OVER_VS
    ver["dc"] += e["ipk"] > FET["is_pulse"]
    ver["q301"] += e["ipk"] > Q301_IDM
    ver["tvs"] += e["p_pk"] > e["p_rated"]
    ver["vds80"] += e["vclamp"] > 0.8 * 60.0
S3L += table(["Case", "L, uH", "NO pack-side clamp: Q302 avalanche current against its rated %.0f A (Diagram 13, p.10)" % Q302_IAV, "NO clamp: U301 VS (limit %.0f V, p.4)" % U301_VS_MIN,
              "WITH D306: clamp voltage = Q302 VDS", "WITH D306: U301 VS", "WITH D306: TVS peak power against Figure 2 (p.3)", "U301 SRC above VS during the pulse (limit %.1f V, p.4)" % U301_SRC_OVER_VS,
              "Dc pulse (rating %.0f A, 10 us, p.1)" % FET["is_pulse"], "Q301 pulse (rating %.0f A)" % Q301_IDM], lrow)
B("")
group("with D306: Q302 stays under its 60 V rating in every case (largest %.1f V)" % max(e["vclamp"] for e in EV.values()), [(e["vclamp"] < Q302_VBR[0], "%s %.2f uH" % (k[0][:12], k[1])) for k, e in EV.items()])
group("with D306: U301 VS stays inside -65 V in every case", [(-e["vclamp"] > U301_VS_MIN, "%s %.2f uH" % (k[0][:12], k[1])) for k, e in EV.items()])
check("D306 stand-off covers a full pack of either polarity", TVS["vrwm"] >= V_FULL, "%.1f V against %.1f V" % (TVS["vrwm"], V_FULL))
check("D306 minimum breakdown at -10 C is above a full pack", TVS["vbr"][0] * (1 - TVS["tc"] * 35) > V_FULL, "%.1f V" % (TVS["vbr"][0] * (1 - TVS["tc"] * 35)))
i2t_clamp = CLAMP["ifsm"] ** 2 * 8.3e-3 / 2
check("D107 (FSV12100V) surge I2t is 10 x the largest event I2t", i2t_clamp >= 10 * max(e["i2t"] for e in EV.values()), "%.0f A2s against %.1f A2s" % (i2t_clamp, max(e["i2t"] for e in EV.values())))


def r_needed(l_uh, limit_a):
    lo, hi = 0.0, 400.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if event(mid, R_PATH[0], ESR_EFF, l_uh, HFE[0])["ipk"] > limit_a:
            lo = mid
        else:
            hi = mid
    return hi


i_src_lim = U301_SRC_OVER_VS / (R_Q301 / 1000.0)
rneed = [r_needed(l_, i_src_lim) for l_ in L_RANGE]
tau_wait = 1.0 / (1.0 / R_BLEED + 1.0 / (249.0 + 32.0)) * 1e3 * C_CHG[2]          # s: bleed in parallel with the FB divider (hold leg), largest capacitance
t_wait = tau_wait * math.log(V_CHG_MAX / LM["por_fall"][0])
tau_220 = 1.0 / (1.0 / 220.0 + 1.0 / 281.0) * 1e3 * C_CHG[2]
t_wait_220 = tau_220 * math.log(V_CHG_MAX / LM["por_fall"][0])
WAIT_RULE = 30.0
check("the 30 s wait rule is at least 3 x the computed decay to the stage's power-on-reset minimum", WAIT_RULE >= 3 * t_wait, "%.1f s" % t_wait)
B("### 3.3 What makes each limit hold, and what does not")
B("")
frow = [
    ("Q302 avalanche (rated %.0f A; the leads deliver %.0f to %.0f A)" % (Q302_IAV, min(ioff_all), max(ioff_all)), "current outside its rating in %d of %d rows; the energy (%.1f to %.0f mJ) is under the %.0f mJ the datasheet gives at 50 A (p.3), but that figure is not valid at these currents" % (ver["q302_av"], ver["n"], min(e["e_l"] for e in EV.values()), max(e["e_l"] for e in EV.values()), 580.0),
     "**D306 / D326: SMDJ15CA from BATA_F to GND** (`battery_input_stage.md` 4.9 option 1; stand-off %.1f V either polarity, breakdown %.1f to %.1f V, %.1f V at %.0f A, 3 kW, 2 uA, `tvs_port_smdj15ca.md` p.1, p.2)" % (TVS["vrwm"], TVS["vbr"][0], TVS["vbr"][1], TVS["vc"], TVS["ipp"]),
     "the lead current goes into the TVS; Q302 never reaches its breakdown: %.0f to %.0f V on the straight-line clamp model, which is extended beyond the %.0f A test point (asserted under 60 V; over the 80 %% rule in %d of %d rows)" % (min(e["vclamp"] for e in EV.values()), max(e["vclamp"] for e in EV.values()), TVS["ipp"], ver["vds80"], ver["n"]),
     "**holds on paper**, on a clamp slope that is one datasheet point extended. Bench T8"),
    ("U301 VS >= %.0f V (p.4)" % U301_VS_MIN, "about %.0f to %.0f V" % (V_FLOOR - Q302_VBR[1] - 0.7, V_FLOOR - Q302_VBR[0] - 0.7), "the same D306", "-%.0f to -%.0f V" % (min(e["vclamp"] for e in EV.values()), max(e["vclamp"] for e in EV.values())), "**holds on paper**"),
    ("D306 itself", "-", "-", "peak %.0f to %.0f %% of the Figure 2 line [curve]; energy %.0f mJ at most against about 3 J at 1 ms" % (min(e["p_pk"] / e["p_rated"] for e in EV.values()) * 100, max(e["p_pk"] / e["p_rated"] for e in EV.values()) * 100, max(e["e_tvs"] for e in EV.values())),
     "holds on paper%s; the 3 kW part \"typically fails short\" (p.1): the fuse then opens, visibly" % ("" if not ver["tvs"] else " EXCEPT %d rows" % ver["tvs"])),
    ("C305 (47 nF 50 V) and C302", "C305 sees the clamp voltage: up to %.0f V" % max(e["vclamp"] for e in EV.values()), "C305 to a 100 V part (1.3); C302 is 100 V already", "at or under %.0f %% of 100 V" % max(e["vclamp"] for e in EV.values()), "holds once the part is chosen"),
    ("Q304 base drive", "first pass: 50 mA collector ASSUMED from a 1.3 mA base pulse that belongs to a -14.4 V node", "none needed", "computed: %.2f to %.2f mA of base current when the gates are empty; opening %.0f to %.0f us after the node passes -%.1f V" % (min(e["ib_ma"] for e in EV.values()), max(e["ib_ma"] for e in EV.values()), min(e["t_open"] - e["t_neg"] for e in EV.values()), max(e["t_open"] - e["t_neg"] for e in EV.values()), VBE_TRIP),
     "computed on hFE %.0f; the clamp is still \"my addition, not from a reference design\" (`B03_hub.yaml`): bench B1 / B2" % HFE[0]),
    ("U301 SRC <= VS + %.1f V (p.4)" % U301_SRC_OVER_VS, "I x RDS(on) of Q301 (%.2f mohm): over in %d of %d rows" % (R_Q301, ver["src"], ver["n"]),
     "**no part fixes it**: the limit holds only under %.0f A, i.e. with a pack of %.0f / %.0f / %.0f mohm or more on the shortest leads at %.2f / %.1f / %.1f uH" % (i_src_lim, rneed[0], rneed[1], rneed[2], L_RANGE[0], L_RANGE[1], L_RANGE[2]),
     "unchanged", "**NOT HELD on paper unless the pack's resistance is known.** LF-H internal resistance is NOT ON FILE. Owner's exception or pack data"),
    ("Dc pulse current (%.0f A for 10 us) and Q301 (%.0f A)" % (FET["is_pulse"], Q301_IDM), "Dc over in %d rows, Q301 in %d" % (ver["dc"], ver["q301"]), "no part; same pack-resistance condition", "unchanged", "**NOT HELD at the bound**"),
    ("BQ25756 SRN, SRP >= -0.3 V; SRP to SRN <= 0.3 V (SLUSEN5A p.6)", "rail at about %.1f V for the times in 3.1" % V_FLOOR, "no diode on file drops under 0.6 V at these currents (`pack_isolation_a1.md` 2.5). D107 takes the current off the charger's FETs and R102; it does not bring the pins inside", "about %.1f V behind 10 ohm" % V_FLOOR,
     "**CANNOT be made safe on paper.** Exception + bench on a sacrificial EVM"),
    ("Polymers C127, C137, C128, C138: reverse voltage", "about %.1f V for tens of microseconds" % V_FLOOR, "-", "-", "rating NOT ON FILE"),
    ("D107 if the stage does NOT open and the fuse must clear", "51 to 102 %% of its surge I2t (`pack_isolation_a1.md` 2.5; %.0f A2s against %.0f A2s melting)" % (i2t_clamp, I2T_FUSE), "none here", "unchanged", "**not shown to survive that second fault**; if it fails short nothing charges"),
]
S3L += table(["Limit", "Without the change", "Change", "With it", "Verdict"], [list(x) for x in frow])
B("")
B("### 3.4 Exception text the owner would sign (names every part that can die)")
B("")
B("> With the solar input connected, an A pack plugged in reversed inside one of the three D-017 windows can damage: the charger U101 (sense pins outside their ratings for tens of microseconds, not preventable by any part), the charge diode FET of that pack and the pack-side FET Q301 (pulse current above their ratings if the pack's resistance is under about %.0f mohm), "
  "the stage controller U301 (SRC above VS by more than 0.3 V on the same condition), and the rail's polymer capacitors (reverse rating unknown). The pack-side TVS (D306 / D326) keeps Q302 and U301's supply pin inside their ratings on paper. The fuse does not open; a damaged stage is NOT visible afterwards and leaves that connector without reverse protection: run bench tests B1 / B2 on that connector after any such event. "
  "**Rule: unplug the PV connector and wait %.0f s before changing an A pack.**" % (max(rneed), WAIT_RULE))
B("")
B("### 3.5 The wait time [calc]")
B("")
B("- After the PV plug is pulled the rail keeps the stage alive until U301's supply is under its power-on-reset (falling threshold %.1f V minimum, `lm74502.md` p.5). Counting only the loads that are guaranteed (the bleed R143 and the FB divider 249 k + 32 k; controller and capacitor currents have typicals only), from %.2f V with the largest capacitance %.0f uF: "
  "**%.1f s with the %.0f k bleed of this file; %.0f s with the 220 k of the first pass.** The rule is written as %.0f s." % (LM["por_fall"][0], V_CHG_MAX, C_CHG[2] * 1e6, t_wait, R_BLEED, t_wait_220, WAIT_RULE))
B("- Once the rail is dead the windows are gone: window (a) closes by itself in about 0.23 s and (b), (c) cannot exist (`pack_isolation_a1.md` 2.1, at 25 C leakage maxima).")
B("- Bleed cost: %.2f mA and %.1f mW from the charger by day, nothing from the packs at night. Its load on a rail starting from 0 V is in section 5." % (V_ABS / R_BLEED, V_ABS ** 2 / R_BLEED))
B("")
B("**Bench only for H1:** T8 with a real pack on its real leads and sacrificial parts (a bench supply hides the edge), scope on BATA_F, the source node, CHG_BUS and SRN; the clamp voltage of D306 at hundreds of amps for microseconds; what U301 does with VS negative; lead and pack inductance and the pack's resistance and protection timing (all NOT ON FILE).")
B("")

# =================================================================== 4. H4 fallback levels and the external charger
S4L = []
B = S4L.append
win = V_HOLD * (1 - 0.976)
vbd_idle = (0.70 - 0.09 * math.log10(1 / 0.0013), 0.70 - 0.06 * math.log10(1 / 0.05))
check("review H4 holds: the body-diode drop at idle is larger than the recharge window", vbd_idle[0] > win, "%.2f V against %.2f V" % (vbd_idle[0], win))
i_fb = V_HOLD / (249.0 + 32.0) * 1000
BQ_PINS = (17.0, 34.0)
POLY = (0.0, 1092.0)
i_bleed_night = V_FULL / R_BLEED * 1000
byp = (LM["vreg"][0] / (1.0 + 1.0), LM["vreg"][0] / (1.0 + 1.0 / 4))     # A: one pack takes all / four packs share (R501 1 mohm + the pack's own link 1 mohm)
B("## 4. H4: the fallback levels, redefined so that each row is true, and the external charger (REL-007)")
B("")
B("### 4.1 The review's three numbers, re-derived [calc]")
B("")
B("- **Recharge window against a body diode.** Recharge starts 2.4 %% under the target (p.23): %.3f V at the %.3f V hold level. A Dd in shutdown (loads off: EN is VLOAD) holds the rail at the pack minus %.2f to %.2f V (1.3 mA to 50 mA, `pack_isolation_a1.md` 1.7). "
  "So the first pass's Level 1 (one link CHG_BUS to VBAT_SYS) does NOT put a battery inside the charger's window with the loads off: the restart cycle stays. Confirmed." % (win, V_HOLD, vbd_idle[0], vbd_idle[1]))
B("- **Night current with the charger rail alive.** Per enabled Dc controller %.0f / %.0f uA (p.6); the FB divider %.0f uA; the charger's pins %.0f / %.0f uA; the polymers up to %.0f uA; D107 leakage %.0f to %.0f uA (25 C / 75 C typical [curve]); the bleed R143 %.0f uA if left fitted. Table 4.2 adds them per level."
  % (LM["iq"][0], LM["iq"][1], i_fb, BQ_PINS[0], BQ_PINS[1], POLY[1], CLAMP["leak"][0], CLAMP["leak"][1], i_bleed_night))
B("- **Shunt bypass.** With every Dd shorted by its link and CHG_BUS linked to VBAT_SYS, each Dc lies across R501 (1 mohm) plus that pack's link (1 mohm). It starts to conduct when that drop passes its %.0f mV regulation threshold (minimum, p.6): at %.1f A of net charge if one pack takes it all, %.1f A if four share. Above that the INA228 under-reads charge. Confirmed; cured below by taking the Dc controllers out (EN resistor removed)."
  % (LM["vreg"][0], byp[0], byp[1]))
B("")
B("### 4.2 The levels")
B("")


def lvlA(n):
    lo = (n - 1) * (LM["iq"][0] + LM["ien"][0]) + LM["ishdn"][0] + i_fb + BQ_PINS[0] + POLY[0] + CLAMP["leak"][0]
    hi = (n - 1) * (LM["iq"][1] + LM["ien"][1]) + LM["ishdn"][1] + i_fb + BQ_PINS[1] + POLY[1] + CLAMP["leak"][1]
    return lo, hi


def lvlB(n):
    return (BQ_PINS[0] + POLY[0] + CLAMP["leak"][0], BQ_PINS[1] + POLY[1] + CLAMP["leak"][1])


la4, la3, lb4 = lvlA(4), lvlA(3), lvlB(4)
vrow = [
    ("0: as built", "JP101 fitted; JP103, JP104, JP302, JP322, JP401, JP431 open", "A1: no pack can charge another. The charger works on a rail with no battery (section 5: unproven)", "section 6", "meets D-026"),
    ("**A: one pack anchors the charger rail**", "fit JP103 (CHG_BUS to PK_A1). Remove R143 (bleed) and R316 (EN of A1's Dc, now shorted). 1 strip on, 2 resistors off",
     "PK_A1 IS the charger rail: the charger has pack A1 on SRN and FB at all times, as in its Figure 7-1 (behind the D-017 stage, as today). The restart cycle and the dead-rail start are gone while A1 is present. "
     "**A1 can charge every other pack through their Dc** (limited by nothing but the pack protections and, on the docks, the port trip); no other pack can charge A1 or each other. The reversed-pack event at A1 is today's (charger straight on the node)",
     "level 0 + %.0f / %.0f uA (V4), + %.0f / %.0f uA (V3): the other packs' Dc controllers stay enabled all night, plus the charger pins, FB divider, D107 leakage and, on the worst column, the polymers" % (la4[0], la4[1], la3[0], la3[1]),
     "**D-026 broken in one direction.** INA228 as level 0. Firmware: the 0.2 V arm rule is a safety rule again for the docks"),
    ("**B: today's circuit electrically**", "fit JP104 (CHG_BUS to VBAT_SYS) and the link across each Dd pair (JP302, JP322, JP401, JP431). Remove the EN resistors of every Dc (R316, R336, R423, R453) and of every Dd (R314, R315, R334, R335, R421, R422, R451, R452), and R143. V4: 5 strips on, 13 resistors off; V3: 4 and 10",
     "every pack node is BAT_BANK; the charger is on VBAT_SYS; R501 carries the net bank current both ways as today. All twelve (nine) controllers are in shutdown (EN floating, p.15) and every diode FET is either shorted by a link (Dd) or cannot reach its body-diode voltage across 2 mohm (Dc: that would take more than 200 A). "
     "Differences from today's netlist that remain: the dock controllers take their supply from the port side (1.4), D302 is on PK_A1, D306 / D107 are fitted",
     "today's figure + %.0f / %.0f uA (charger pins, D107 leakage, polymers on the worst column: all of which today's circuit also has, except D107) + the controllers in shutdown (%.1f / %.1f uA each)" % (lb4[0], lb4[1], LM["ishdn"][0], LM["ishdn"][1]),
     "**D-026 not met** (packs in parallel). 0.2 V arm rule required"),
]
S4L += table(["Level", "Rework", "What the board then is", "Night current against level 0 (typ / worst)", "D-026, firmware"], [list(x) for x in vrow])
B("")
B("- The first pass's Level 1 (CHG_BUS linked to VBAT_SYS with all diodes working) is dropped: it did not do what its row said (4.1), it kept four controllers on the battery all night, and two LM74700 stages back to back on every pack have no figure on file.")
B("- Level A is new and has no bench result: it goes on the EVM rig (section 5, step 7).")
B("- Each level needs its own firmware settings (arm rule, current rule of `pack_isolation_a1.md` 4.2). Which build runs is a strap or a stored flag: stated, not designed.")
B("")
B("### 4.3 The external-charger landing (REL-007) under A1")
B("")
B("- `B01_charger.yaml` as it stands tonight has the landing pad pair TP112 on VBAT_SYS (another worker's proposal for today's circuit). **Under A1 that pad would not charge anything**: VBAT_SYS is behind R501 on BAT_BANK, and every Dd blocks BAT_BANK to the packs. "
  "In this list TP112.1 follows JP101.2 onto **CHG_BUS** (1.3)%s." % ("" if HAS_TP112 else "; the pad pair is added here because the block did not have it when the script ran"))
B("- Why CHG_BUS is the safe place: (1) it is the only node from which every pack can be charged, each through its own Dc, lowest pack first, and nothing can flow back out of a pack into the external charger or into another pack; (2) a reversed external source is caught by D107 (12 A Schottky to GND) instead of the BQ25756; "
  "(3) with JP101 out the BQ25756 is off the rail altogether (the REL-006 link); with JP101 in, the charger sees what it sees every night today (voltage on SRN, no input: reverse mode is off by default, EN_REV = 0, p.45).")
B("- What the external source must be: a current-limited CC / CV supply set to no more than %.2f V and **%.2f A** (all of it can enter one LF-H: there is no per-pack limit without firmware). A charger that wants to see a battery before it starts will see none on CHG_BUS: for such a charger fit JP103 first (level A): it then sees pack A1."
  % (V_ABS, I_CHG_LFH))
B("")

# =================================================================== 5. H3 charger on a rail with no battery
S5L = []
B = S5L.append
load3 = (3.0 / R_BLEED * 1000 + 3.0 / 281.0 * 1000, 3.0 / R_BLEED * 1000 + 3.0 / 281.0 * 1000 + CLAMP["leak"][1] + POLY[1])
rate = ((LM["iq"][0] * 4 + i_fb + V_HOLD / R_BLEED * 1000) / (C_CHG[2] * 1e6), (LM["iq"][1] * 4 + i_fb + V_HOLD / R_BLEED * 1000 + POLY[1] + CLAMP["leak"][1]) / (C_CHG[0] * 1e6))   # V/s
t_rech = (win / rate[1] * 1000, win / rate[0] * 1000)
cyc = (t_rech[0] + 200 + 40 + 220, t_rech[1] + 200 + 40 + 220)
check("charger output capacitance after derating >= 80 uF (BQ25756 p.7)", C_CHG[0] * 1e6 >= 80.0, "%.0f uF" % (C_CHG[0] * 1e6))
B("## 5. H3: the charger on a rail that has no battery on it")
B("")
B("### 5.1 What is known (page) and what is not")
B("")
krow = [
    ("Capacitor-only load", "documented for supercapacitors: charge current flows while FB is under target; settings EN_PRECHG = 0, EN_TERM = 0, EN_CHG_TMR = 0", "SLUSEN5A p.23, p.24", "known"),
    ("Output capacitance", "80 uF minimum after derating; the board has %.0f uF minimum" % (C_CHG[0] * 1e6), "p.7", "known, met"),
    ("Battery removed while charging", "BAT_OVP: converter stops within a cycle, 16 mA load on SRN until FB is back under the release level", "p.33, p.11, p.12", "known"),
    ("Start below 3 V at SRN", "\"trickle charge\" below VBAT_SHORT (2.8 / 3.0 / 3.2 V rising, 2.2 / 2.4 / 2.6 V falling)", "p.9, p.23", "mode known"),
    ("Trickle current", "named IBAT_SHORT in Figure 6-3 only; **no value anywhere**", "p.25", "**NOT ON FILE**"),
    ("Power-on defaults", "termination on (ITERM = lower of 2 A and 10 % of the ICHG pin), recharge at 97.6 %, PFM on, 12 h timer, MPPT off, charging enabled with CE low", "p.23, p.42 to p.45; `bq25756.md` 6", "known"),
    ("Reset", "a power-on reset happens when VAC or SRN rises above its OK level while the other is below: with the rail dead at night, every dawn", "p.20", "known"),
    ("Battery detection, behaviour with no battery", "no such feature described", "`bq25756.md` NOT FOUND list", "**NOT ON FILE**"),
    ("EVM guide", "\"When testing without a real battery, connect 2000 uF of capacitance across the input\" of the load standing in for the battery: a bench recipe beside an electronic load, not a rating. CE is strapped low on the EVM by JP13", "SLUUCT7D p.9; `bq25756evm.md` section 2", "known"),
    ("Restart cycle with termination on and no battery on the rail", "recharge window %.2f V; the rail's own load takes it there in %.0f to %.0f ms; with the 200 ms and 220 ms deglitch times and about 40 ms of start: one restart every %.2f to %.2f s" % (win, t_rech[0], t_rech[1], cyc[0] / 1000, cyc[1] / 1000), "p.23, p.14; [calc]", "computed; **whether it is harmless is NOT ON FILE**"),
    ("TI E2E threads on start-up without a battery", "titles found by the reviewer; pages return HTTP 403", "-", "**NOT VERIFIED**"),
]
S5L += table(["Subject", "What is said", "Where", "Status"], [list(x) for x in krow])
B("")
B("### 5.2 Measures on the board that work without firmware")
B("")
mrow = [
    ("R143, %.0f k from CHG_BUS to GND" % R_BLEED, "the rail is at 0 V within about %.0f s of dusk, so SRN is under its OK level every night and **every dawn is a clean power-on reset: a start that failed yesterday is retried from defaults today**" % (tau_wait * math.log(V_CHG_MAX / 0.5)),
     "its own load on a start from 0 V: %.0f uA at 3 V; with the FB divider %.0f uA; up to %.0f uA if the polymers and D107 leaked at their limits. The unknown trickle current has to exceed that" % (3.0 / R_BLEED * 1000, load3[0], load3[1])),
    ("Capacitance on the rail", "%.0f uF minimum against TI's 80 uF: the converter always has its minimum load capacitance, pack or no pack" % (C_CHG[0] * 1e6), "more bulk does not cure the restart cycle (`pack_isolation_a1.md` 3.3 a)"),
    ("CE strap", "U101.7 is pulled low through the block's existing strap pair and link (`B01_charger.yaml` CHG_CE_N / CHG_CE_PIN): charging is enabled with a blank MCU", "another worker's lines; unchanged here"),
    ("ICHG pin", "the no-firmware current is %.2f A at most with 22.6 k: under one LF-H's %.2f A whichever pack takes it" % (ICHG_NOFW["22.6 k (proposed, charger_bq25756.md 7.4)"], I_CHG_LFH), "R114 is another worker's change"),
    ("Upward clamp", "any pack below the rail conducts through its Dc at once (body diode, then FET after %.1f to %.1f us): the rail cannot overshoot a pack by more than a diode" % LM["tfwd"], "p.7"),
    ("JP103 footprint (level A)", "if the charger will not start or will not regulate on the empty rail: one strip, on site, puts pack A1 on the rail", "breaks D-026 one way (4.2)"),
    ("TP111, TP112", "dummy load and external source on either side of JP101 for bring-up", "existing / re-netted"),
]
S5L += table(["Measure", "What it guarantees", "Limit"], [list(x) for x in mrow])
B("")
B("- **What no part on the board can do:** make the charger hold a rail steady with no battery if its loop does not like it, or stop the restart cycle with no firmware (that needs EN_TERM = 0, a register). With firmware down the board relies on the restart cycle being harmless. If the bench says it is not, the board ships at level A.")
B("")
B("### 5.3 Bench test on a BQ25756EVM: one afternoon")
B("")
B("**Equipment.** BQ25756EVM (BMS042A) with its FB divider changed to the board's (249 k / 32.0 k, 523 k switched) and ICHG to 22.6 k, JP13 fitted (CE low); a 60 V 8 A supply with current limit as the panel; two LM74700QDBVRQ1 + NTMFS5C670NLT1G stages on a small board (Figure 10-1 values of 1.3) from the EVM output to two LF-H packs through 10 A fuses; "
  "a 22 k bleed on the EVM output; the EVM's own output capacitors trimmed to about 196 uF; NO 2000 uF capacitor; an electronic load; a 4-channel scope with a current probe; a USB-to-I2C adapter (register reads); a switch in each pack lead.")
B("")
steps = [
    ("1", "Both pack leads open, rail at 0 V, no I2C. Apply 36 V.", "rail leaves 0 V and reaches the hold level within 5 s; record the trickle current into the bleed (the missing datasheet value); no fault bit"),
    ("2", "As 1 but with both packs connected and in protection (or replaced by open-circuit BMS boards): the \"every pack cut off\" start.", "rail rises, packs wake, charge current reaches the pin default within 60 s"),
    ("3", "Both packs full, no I2C, 10 minutes.", "count restarts per second (prediction %.2f to %.2f s apart); no fault state; no current above the pin default; SW1 / SW2 clean at each start" % (cyc[0] / 1000, cyc[1] / 1000)),
    ("4", "Write the settings of `pack_isolation_a1.md` 3.3 (b) PLUS EN_PRECHG = 0 (TI's capacitor-load list, p.24). Both diodes blocked, then one pack taking 10 mA, 100 mA, 1 A (electronic load on the pack).", "rail ripple under 100 mV peak to peak; no BAT_OVP flag; no oscillation of either diode gate (this is also T12)"),
    ("5", "Remove the input for 60 s and restore, 20 times.", "rail at 0 V before each restore; registers at defaults after each; charging resumes every time"),
    ("6", "Step from absorb to hold with a full pack.", "BAT_OVP clears by itself; no latch-off"),
    ("7", "Link the rail to pack 1's node (level A). Repeat 3 and 5.", "no restart cycle; charging as on the unmodified EVM"),
    ("8", "One diode's EN held low at 2.3 A and 3.45 A for 10 minutes, thermocouple on the FET (section 2 for Dc).", "record case temperature against table 2.1"),
]
S5L += table(["Step", "Do", "Pass"], [list(x) for x in steps])
B("")
B("- 1, 2 and 3 failing with 4 passing: A1 needs firmware to charge at all: owner's decision. 4 failing: level A. 7 failing: level B.")
B("")

# =================================================================== 6. idle, loss, heat
S6L = []
B = S6L.append
BASE = {"V4": {"A. INA228 continuous, ports off": (541.0, 1089.0), "B. INA228 continuous, both ports on": (715.0, 1331.0)},      # two_pack_a.md 5.4, "with a second stage"
        "V3": {"A. INA228 continuous, ports off": (472.0, 984.0), "B. INA228 continuous, both ports on": (646.0, 1226.0)}}       # two_pack_a.md 5.4, "today"
MLCC = (0.0, 1.2)       # uA, ASSUMED (pack_isolation_a1.py)
TVS_LEAK = (1.0, TVS["ir"])      # uA: maximum p.2; typical ASSUMED at half the "less than 2 uA" statement
SCH_LEAK = (1.0, 7.0)   # uA per reverse-biased PMEG10010ELR: 1 uA typ at 85 C (B03_hub.yaml D305 note), 7 uA hot maximum ASSUMED as in two_pack_a.md 5.4


def idle(variant, case, pair=True):
    n_a = 2 if variant == "V4" else 1
    n_dd = 2 if pair else 1
    bt, bw = BASE[variant][case]
    on = case.startswith("B")
    a = (n_dd * LM["ishdn"][0] + (n_dd + 1) * LM["icath"][0] + FET["idss_typ"] + TVS_LEAK[0], n_dd * LM["ishdn"][1] + (n_dd + 1) * LM["icath"][1] + FET["idss25"] + TVS_LEAK[1])
    w_on = (n_dd * LM["ishdn"][0] + (n_dd + 1) * LM["icath"][0] + FET["idss_typ"] + SCH_LEAK[0], n_dd * LM["ishdn"][1] + (n_dd + 1) * LM["icath"][1] + FET["idss25"] + SCH_LEAK[1])
    w_off = (n_dd * (LM["icath"][0] + FET["idss_typ"]), n_dd * (LM["icath"][1] + FET["idss25"]))
    w = w_on if on else w_off
    extra_stage2_d322 = 0.0
    return (bt - BQ_PINS[0] + n_a * a[0] + 2 * w[0] + MLCC[0] + extra_stage2_d322, bw - BQ_PINS[1] + n_a * a[1] + 2 * w[1] + MLCC[1] + extra_stage2_d322)


B("## 6. Idle current, loss and heat")
B("")
B("### 6.1 Idle current against the 1 mA requirement (PWR-010) [calc]")
B("")
B("Method of `idle_budget.md` as `two_pack_a.md` 5.4 and `pack_isolation_a1.md` section 7 use it (that calc is being edited by another worker tonight; the base figures here are the ones printed in `two_pack_a.md` 5.4: with one stage for V3, with two for V4). "
  "Taken off the battery at night: the charger's pins (%.0f / %.0f uA) and, on the last column, the four polymers (up to %.0f uA). Added per A pack: two Dd controllers in shutdown, three CATHODE pins, the blocking Dc FET's leakage, the pack-side TVS. Per dock: the same with the port on; with the port off two CATHODE pins and two blocking Dd FETs."
  % (BQ_PINS[0], BQ_PINS[1], POLY[1]))
B("")
irow = []
IDLE = {}
for variant in ("V4", "V3"):
    for case in BASE[variant]:
        bt, bw = BASE[variant][case]
        t, w = idle(variant, case)
        t1, w1 = idle(variant, case, pair=False)
        IDLE[(variant, case[0])] = (t, w, bt, bw)
        irow.append([variant, case, "%.0f / %.0f" % (bt, bw), "%.0f" % t, "%.0f: %s" % (w, "inside" if w <= 1000 else "**OVER**"), "%+.0f / %+.0f" % (t - bt, w - bw),
                     "%.0f / %.0f" % (t1, w1), "%.0f (today %.0f)" % (w, bw + POLY[1])])
S6L += table(["Variant", "Case", "Today's circuit, typ / worst, uA", "A1 typ, uA", "A1 worst, uA, against 1000", "Change, typ / worst", "With single Dd, typ / worst", "Worst with the polymers at their limit"], irow)
B("")
n_over = sum(1 for v in IDLE.values() if v[1] > 1000)
n_over_today = sum(1 for v in IDLE.values() if v[3] > 1000)
newly = ["%s case %s (%.0f -> %.0f uA)" % (k[0], k[1], v[3], v[1]) for k, v in IDLE.items() if v[1] > 1000 >= v[3]]
B("- **PWR-010 is NOT met on the worst column in %d of the %d rows (today: %d). A1 makes that column %+.0f to %+.0f uA worse**%s. Most of it is the NTMFS5C670NL's 10 uA leakage maximum at each blocking FET (typical about 0.1 uA [curve]); the second Dd per pack is part of it (next column)."
  % (n_over, len(IDLE), n_over_today, min(v[1] - v[3] for v in IDLE.values()), max(v[1] - v[3] for v in IDLE.values()), (" and takes one row over the line that is inside it today: " + "; ".join(newly)) if newly else ""))
B("- Typical column: %s." % "; ".join("%s case %s %.0f uA" % (k[0], k[1], v[0]) for k, v in IDLE.items()))
B("- What A1 gives back: the polymers' leakage (no typical on file, maximum %.0f uA) is no longer on the battery at night. On that column A1 is better than today by about that amount." % POLY[1])
B("- These are verdicts, not assertions: the script does not gate on a limit of its own choosing here (review M2). Fallback levels: 4.2. Nothing is measured: bench T11.")
B("- All figures at 25 C maxima. Hot leakage (250 uA per FET at 125 C, p.2; nothing between) is NOT ON FILE for 45 to 70 C.")
B("")
B("### 6.2 Loss and junction temperature at 7 A and 10 A [calc]")
B("")
lo7, hi7 = LM["vreg"][1] / I_LFH, LM["vfull"][1] / I_LFH
lo10, hi10 = LM["vreg"][1] / I_DOCK, LM["vfull"][1] / I_DOCK
pair_r = (FET["r10"][0] / 2, FET["r10"][1] / 2)
check("R5 (p.17): the Dd pair's 25 C maximum is not above the 7 A window", pair_r[1] <= hi7, "%.2f mohm against %.2f to %.2f" % (pair_r[1], lo7, hi7))
check("R5 (p.17): the Dd pair is inside the 10 A window", lo10 <= pair_r[1] <= hi10 and pair_r[0] <= hi10, "%.2f / %.2f mohm against %.2f to %.2f" % (pair_r[0], pair_r[1], lo10, hi10))
check("R6 (p.17): Vth maximum <= 2.5 V", FET["vth_max"] <= LM["vth_max_rule"])
check("R2 (p.5): VGS rating >= 15 V", FET["vgs"] >= LM["vgs_rating_min"])
check("R1: reversed pack against the bank at its 26 V clamp is inside 80 % of the FET rating", V_FULL + V_CLAMP <= 0.8 * FET["vds"], "%.1f V of %.0f V" % (V_FULL + V_CLAMP, FET["vds"]))
c_eff = 0.47 * 0.90 * 0.85 * 0.38
check("R7 (p.5, p.17): VCAP effective >= 0.1 uF and >= 10 x Ciss", c_eff >= 0.1 and c_eff >= 10 * FET["ciss_max"] / 1e6, "%.3f uF against %.3f uF" % (c_eff, 10 * FET["ciss_max"] / 1e6))
trow = []
for what, i, n in (("Dd pair, A pack, both working", I_LFH, 2), ("Dd pair, dock, both working", I_DOCK, 2), ("Dd, one drive open (survivor)", I_LFH, 1), ("Dd, one drive open (survivor)", I_DOCK, 1),
                   ("Dc, LF-H maximum charge", I_CHG_LFH, 1), ("Dc, a product 266 on a dock (6.6 A; D-018 / D-021 say the wings are LF-H)", 6.6, 1), ("Dc, 8 A state into one pack", I_CHG_8A, 1)):
    a_ = tj_on(i / n, LM["vreg"][2], T_AIR)
    h_ = tj_on(i / n, LM["vreg"][2], T_AIR_HI)
    typ_drop = max(LM["vreg"][1], i / n * FET["r10"][0])
    trow.append([what, "%.2f A" % i, "%.0f mV, %.0f mW" % (typ_drop, typ_drop * i), "%.1f mV, %.0f mW" % (a_[1], a_[1] * i), "%.0f C" % a_[0], "%.0f C: %s" % (h_[0], "inside" if h_[0] <= FET["tjmax"] - 20 else "**over the 20 C rule**")])
    check("R8: %s at %.2f A is 20 C under the maximum in %.0f C air" % (what, i, T_AIR), a_[0] <= FET["tjmax"] - 20, "%.0f C" % a_[0])
S6L += table(["Position", "Current", "Drop and total loss, typical (25 C)", "Worst (29 mV regulation, maximum RDS(on) hot)", "Tj per FET, %.0f C air, %.0f K/W" % (T_AIR, RTH_BOARD), "Tj in %.0f C air" % T_AIR_HI], trow)
B("")
B("- Every temperature rests on %.0f K/W, ASSUMED (the datasheet's %.0f K/W needs 650 mm2 of 2 oz copper per FET), and on %.0f C air (ground truth 16.5; D-020 item 5 says the box sheds about 11 W at 70 C inside while the loads put in 34 to 40 W). The %.0f C column is the sensitivity the review asked for: a computed verdict, not an assertion." % (RTH_BOARD, RTH_DS, T_AIR, T_AIR_HI))
B("- The R5 window of p.17 is applied to the PAIR (%.2f / %.2f mohm): at 7 A the pair's typical is under the window (%.2f to %.2f mohm), the benign side (it regulates at 20 mV); at 10 A it is inside (%.2f to %.2f)." % (pair_r[0], pair_r[1], lo7, hi7, lo10, hi10))
B("")
B("### 6.3 Where A1 is worse than today's circuit (collected)")
B("")
stage_loss = (132.0, 204.0)
wr = [
    ("Discharge path loss per pack at 7 A", "stage pair alone: %.0f to %.0f mW (`pack_isolation_a1.md` section 5)" % stage_loss, "+ %.0f to %.0f mW in the Dd pair: about double" % (LM["vreg"][1] * I_LFH, LM["vreg"][2] * I_LFH)),
    ("Voltage the loads see", "pack minus path drop", "a further %.0f to %.0f mV with the loads on" % (LM["vreg"][0], LM["vreg"][2])),
    ("End of charge", "pack reaches the target", "pack stops %.0f to %.0f mV under it" % (LM["vreg"][0], LM["vreg"][2])),
    ("Loads off: bank voltage reading and the always-on supply", "bank = pack", "bank = highest pack minus %.2f to %.2f V; the always-on rail can drop out up to 0.45 V before the pack does (`pack_isolation_a1.md` 1.7)" % (vbd_idle[0], vbd_idle[1])),
    ("Idle current, worst column", "%.0f to %.0f uA" % (min(v[3] for v in IDLE.values()), max(v[3] for v in IDLE.values())), "%.0f to %.0f uA" % (min(v[1] for v in IDLE.values()), max(v[1] for v in IDLE.values()))),
    ("Charger", "always has a battery on its sense node (Figure 7-1)", "works on a rail with no battery; restart every %.2f to %.2f s with firmware down (section 5)" % (cyc[0] / 1000, cyc[1] / 1000)),
    ("Silent single faults", "no gate drive = pack offline", "an open gate drive at a Dc = %.0f to %.0f C at %.2f A (2.1); at a Dd covered by the pair" % (BD["Dc, LF-H maximum charge"][0][0], BD["Dc, LF-H maximum charge"][1][0], I_CHG_LFH)),
    ("A-pack charge current", "INA228 minus ports", "charger IBAT minus ports, held to 2.82 A for the pair (`pack_isolation_a1.md` 4.2): about 44 W ceiling without wings"),
    ("Parts and area", "-", "+%d placements, +%.0f mm2 of courtyard (V4); +%d, +%.0f (V3)" % (N4, M4, N3, M3)),
    ("Power nets on the battery strip", "BAT_BANK", "BAT_BANK, CHG_BUS and one PK node per pack (`layer_count.md` not re-run)"),
]
S6L += table(["Item", "Today", "A1 as listed here"], [list(x) for x in wr])
B("")
B("Where it is better: no pack can charge another (D-026); a short on a dock is no longer fed by the bank (1.4); no D-017 window with the charger rail dead; the polymers and the charger are off the battery at night; a wing of any voltage can be armed (no 0.2 V rule).")
B("")

# =================================================================== 7. status, 8. owner, bench
S7L = []
B = S7L.append
STATUS = [
    ("H1 reversed-pack event with inductance", "**NARROWED**", "3.1 to 3.5: event with 0.05 to 0.6 uH, base drive computed, every stage part in the table, wait time, exception text. Q302 and U301 VS held on paper by D306. **Not held:** U301 SRC, Dc and Q301 pulse current unless the pack is above about %.0f mohm; BQ25756 sense pins in any case" % max(rneed)),
    ("H2 open gate drive, body diode", "**NARROWED**", "2.1, 2.2: closed on paper for a single open at any Dd (second FET and controller) subject to bench T12; **open for Dc** (%.0f to %.0f C at %.2f A, owner chooses M3 or acceptance)" % (BD["Dc, LF-H maximum charge"][0][0], BD["Dc, LF-H maximum charge"][1][0], I_CHG_LFH)),
    ("H3 charger on a rail with no battery", "**OPEN**", "5.1 to 5.3: known / unknown by page, board measures, one-afternoon bench procedure. The trickle current and the behaviour with no battery are not in the datasheet: nothing here closes it"),
    ("H4 fallback links", "**NARROWED**", "4.1 to 4.3: the three review numbers re-derived; levels A and B redefined with their rework lists and night currents; REL-007 landing on CHG_BUS. Level A has no bench result; two firmware builds stated, not designed"),
    ("H5 change list", "**NARROWED**", "1.2 to 1.5: pin-numbered, by block, both variants; dock controller net chosen with reason; stage 2 defined; EN of Dc; D302 moved; BATA_F clamp; one FET part. **Still open inside H5:** `port_switch.md` not re-run for VS on the port (1.4); D107 at a fuse-clearing fault; `_shared.yaml`, `derating.md` not written; wing pack type still as D-018 / D-021 say"),
    ("H6 area", "**OPEN**", "1.6: %.0f mm2 of courtyard (V4), %.0f (V3): MORE than the first pass, on a board that does not pack. No module packed" % (M4, M3)),
    ("H7 schedule", "**OPEN**", "not addressed here (D-025 is the proposal on file)"),
    ("M1 thermal assumptions", "**NARROWED**", "6.2: 85 C air column and the 8.44 A Dc row added. 60 K/W is still ASSUMED"),
    ("M2 idle budget", "**OPEN**", "6.1: PWR-010 not met on the worst column; verdicts, no author's limits; fallback levels in 4.2"),
    ("M3 bank reads low with the loads off", "**OPEN**", "1.1 states it and the firmware rule; `low_voltage.md` 3.3 not re-run"),
    ("M4 current sensing", "**OPEN**", "unchanged from the first pass (firmware rule on an ADC whose accuracy is NOT ON FILE)"),
    ("M5 BAT_BANK bulk", "**NARROWED**", "C503 to C506 in the list; `battery_side.md` section 6 not re-run; no damping part"),
    ("M6 hand-over, silent shorted FET", "**OPEN**", "bench T7; a shorted Dd or Dc on an A pack is still invisible, and the pair doubles the number of FETs that can short (2.2)"),
    ("M7 residual current hot and wet", "**OPEN**", "nothing new on file for 45 to 70 C or humidity; DBV pins 4 / 5 at 0.95 mm; coating not specified"),
    ("M8 requirement ID and pack types", "**OPEN**", "D-026 fixes the class; `requirements.json` still has no entry or acceptance figure"),
    ("M9 FET selection reservations", "**NARROWED**", "(a) closed on paper: the hot figure is %.0f mV for a healthy pair at 7 A, under the %.0f mV threshold (6.2); (b) light-load stability, now also of two controllers in parallel, is bench T12" % (pair_h7[1], LM["vfull"][2])),
    ("M10 layer count", "**OPEN**", "not addressed: BAT_BANK, CHG_BUS and four PK nodes on the battery strip, no widths or crossings given"),
    ("M11 sourcing", "**NARROWED**", "one FET and one controller part number; BSC027N06LS5 dropped. Stock not re-checked: %d LM74700QDBVRQ1 and %d NTMFS5C670NLT1G per board (V4)" % (sum(1 for c in COMP if c[3] == "lm"), sum(1 for c in COMP if c[3] == "fet"))),
    ("M12 dawn defaults", "**NARROWED**", "5.2: the bleed makes every dawn a power-on reset in hardware; the register writes are still firmware"),
]
B("## 7. Status of each review finding (strict: \"closed\" only where a reader can verify it from this file and the cited pages)")
B("")
S7L += table(["Finding", "Status", "Section, and what is left"], [list(x) for x in STATUS])
B("")
B("No finding is CLOSED as a whole. Closed sub-items: M9 (a); the dock FET footprint question (part dropped); the 0 ohm gate links (removed); the pin numbers (1.2).")
B("")
S8L = []
B = S8L.append
B("## 8. What the owner has to decide, and what only a bench can answer")
B("")
B("### What the owner has to decide")
B("")
B("1. Four packs or three: V4 adds %d parts and %.0f mm2 of courtyard for isolation plus the second A stage (%d parts, %.0f mm2); V3 adds %d parts and %.0f mm2. Neither is shown to fit." % (N4, M4, STAGE2_PARTS, STAGE2_MM2, N3, M3))
B("2. Sign the reversed-pack exception of 3.4 (\"unplug the panel and wait %.0f s before changing an A pack\"; the charger can die if the rule is broken), or ask for a different A-pack stage." % WAIT_RULE)
B("3. Double the charge diodes as well (%d more parts, V4), or accept that one open joint there can run a FET at about %.0f C." % (E4, BD["Dc, LF-H maximum charge"][1][0]))
B("4. May the netlist wait for the one-afternoon EVM test of 5.3, and if the charger misbehaves, is level A (pack A1 can then charge the others) an acceptable way to ship?")
B("5. Accept the idle current: worst case %.0f to %.0f uA against the 1 mA requirement (today %.0f to %.0f)." % (min(v[1] for v in IDLE.values()), max(v[1] for v in IDLE.values()), min(v[3] for v in IDLE.values()), max(v[3] for v in IDLE.values())))
B("")
B("### Bench only")
B("")
for x in [
    "Charger on the empty rail: start from 0 V, every-pack-cut-off start, restart cycle, regulation with the diodes blocked, level A (5.3 steps 1 to 7).",
    "T12: gate stability of Dd and Dc from 1 mA to 1 A, and of two controllers sharing a Dd pair (which one conducts, whether they hunt).",
    "T8: reversed pack in a window with the rail up, real pack, real leads, sacrificial charger: BATA_F against the D306 clamp model, source node, CHG_BUS, SRN.",
    "T13 on every board: each of the twelve (nine) controllers switched off in turn at its EN pad under current; drop across the position; thermocouple run of 5.3 step 8.",
    "T10: arming a low wing in daylight (rail into the wing through the ramping port FETs); port short with the controller supplied from the port (1.4).",
    "T1 at 70 C and after humidity soak: pack-to-pack leakage; T7: hand-over when a lone pack trips; T11: night current.",
    "B1 / B2 / B10 of `battery_input_stage.md` with D306 fitted and D302 on PK_A1.",
    "Pack data NOT ON FILE: LF-H internal resistance, lead and pack inductance, protection delay and release.",
]:
    B("- " + x)
B("")

# =================================================================== assemble
HEAD = []
B = HEAD.append
B("# Pack isolation, class A1, second pass: the circuit taken to a pin-level change list (D-026) (calculation and proposal only)")
B("")
B("Generated by `state/calcs/pack_isolation_a2.py`. Do not edit by hand. New file, night of 1 to 2 Dec 2026 (overnight branch). Works through `state/CRITIC/2026-12-02_pack_isolation_a1.md` (H1 to H7, M1 to M12) for the class D-026 fixed. "
  "**Nothing in `state/intent/`, `SPEC.md`, `requirements.json`, the netlist or any other calc is changed by this file.** The three block files are read by the script (references, present nets, part numbers). "
  "[calc] = arithmetic here. [curve] = read from a rendered datasheet figure. ASSUMED = not on file. NOT ON FILE = searched in the repo and the datasheet, not found. Nothing is measured. The script stops if a rule it relies on is broken (section 9).")
B("")
B("Pages read for this file: LM74700-Q1 SNOSD17G p.3, 5, 6, 7, 13, 15, 16, 17, 23 through `lm74700-q1.md`; LM74502 SNOSDE5A p.3, 4, 5 through `lm74502.md`; BQ25756 SLUSEN5A through `bq25756.md` and `pack_isolation_a1.md` (pages given where used); NTMFS5C670NL p.1, 2 (text of the PDF: avalanche and body-diode rows); "
  "BSC014N06NS p.10 rendered (Diagram 13 avalanche, Diagram 15 breakdown); Littelfuse SMDJ p.3 rendered (Figure 2 pulse rating); the repo notes for the TVS, Schottky, fuse, MMBT3904 and SQJA36EP figures. Figures carried over from `pack_isolation_a1.md` are named as such and were not re-derived.")
B("")
B("## Status at stop (written by the script)")
B("")
HEAD += table(["Finding", "Status"], [[s[0], s[1]] for s in STATUS])
B("")
B("**Is the change list of section 1 ready to be applied to the block files on a review branch? As a reviewable proposal: yes for B03 and B01; B04 only together with a re-run of `port_switch.md` (1.4). As a netlist to capture: no.** Missing: the EVM result (5.3); the owner's answers (section 8); `port_switch.md` sections 0, 5, 6, 7, 8, 9 for VS on the port; a part for C305 at 100 V; `_shared.yaml` and `derating.md`; the second A stage's B01 side (NTC input); a packed module.")
B("")
B("Figures NOT backed by a datasheet page or a repo file, collected (each is marked where it is used):")
B("")
for x in [
    "**Lead and pack inductance: 0.05 to 0.6 uH is the reviewer's estimate.** Pack internal resistance (0 / 30 / 50 mohm used), pack protection timing: NOT ON FILE. They decide every verdict of section 3 that is not held by D306.",
    "CHG_BUS floor during the event: %.1f V ASSUMED (the FSV12100V has no forward-drop figure above 12 A; the first pass used -2.2 V from two body diodes)." % V_FLOOR,
    "D306 clamp voltage above its %.0f A test point: a straight line through the two datasheet points, extended (as `port_switch.md` does). Its pulse rating under 1 ms: Figure 2 [curve]." % TVS["ipp"],
    "Q304: hFE %.0f is the datasheet minimum at 50 mA and VCE 1 V; in the event it works at a few tenths of a milliamp of base current and a collector voltage of volts: an indication. The FETs are modelled as fully on until the whole gate charge is gone." % HFE[0],
    "Board thermal resistance %.0f K/W (ASSUMED) and air %.0f C: every junction temperature in sections 2 and 6." % (RTH_BOARD, T_AIR),
    "Body-diode drop: Figure 10 typical curve; temperature coefficient %.1f to %.1f mV/K from one table row and one curve; no maximum except 1.2 V at 35 A." % (K_VF[0] * 1000, K_VF[1] * 1000),
    "BQ25756: trickle current, behaviour with no battery, IBAT ADC accuracy: not in the datasheet. Polymer reverse rating and typical leakage: not on file.",
    "LM74502: what GATE does when VS collapses or goes negative; current into SRC with VS negative. LM74700: two controllers in parallel on one FET pair's job; light-load stability.",
    "Leakage of the NTMFS5C670NL between 25 and 125 C; typical %.1f uA is one curve point. TVS typical leakage %.1f uA and Schottky leakage %.0f / %.0f uA in 6.1 are ASSUMED." % (FET["idss_typ"], TVS_LEAK[0], SCH_LEAK[0], SCH_LEAK[1]),
    "VCAP capacitor DC-bias factor 0.38 (borrowed, as in the first pass). Gate charge maximum 26 nC (1.3 x typical).",
    "Placement factors %.2f and %.1f; the second-stage figures (%d parts, %.0f mm2) are `two_pack_a.md`'s." % (PLACE[0], PLACE[1], STAGE2_PARTS, STAGE2_MM2),
    "A 47 nF 100 V 0603 part for C305 and 0.1 % resistors: no part chosen. The detector option M4 (2.2) uses E96 values that were not checked for stock; it is not in the change list.",
    "Idle base figures are those printed in `two_pack_a.md` 5.4; `idle_budget.md` was being edited while this ran.",
]:
    B("- " + x)
B("")
S9L = ["## 9. Checks the script enforces (it exits with an error and writes nothing if one fails)", ""]
S9L += table(["Check", "Result", "Figures"], [[n, "pass" if ok else "FAIL", d] for n, ok, d in CHECKS])
S9L += ["", "Computed verdicts that are NOT assertions, because the limit is exceeded and reported as such: U301 SRC, Dc and Q301 pulse current and the BQ25756 sense pins in section 3; Q302 against the 80 % rule with D306; a single Dc on its body diode (2.1); idle current against 1 mA (6.1); the 85 C air column (6.2). "
        "Status strings in section 7 are written by hand in the script; the numbers inside them are computed.", ""]

DOC = HEAD + S1L + S2L + S3L + S4L + S5L + S6L + S7L + S8L + S9L
with open(OUT, "w") as f:
    f.write("\n".join(DOC) + "\n")
print("wrote %s: %d lines, %d checks" % (OUT, len(DOC), len(CHECKS)))
print("V4: %d placements (%d fitted), %.0f mm2; V3: %d (%d), %.0f mm2; pair extra V4 %d parts %.0f mm2" % (N4, F4, M4, N3, F3, M3, E4, EM4))
for k, e in EV.items():
    print(k[0][:22], k[1], "ipk %.0f ioff %.0f topen %.1f src-vs %.2f vcl %.1f tvs %.0f%%" % (e["ipk"], e["i_off"], e["t_open"], e["src_vs"], e["vclamp"], e["p_pk"] / e["p_rated"] * 100))
print("rneed", ["%.0f" % r for r in rneed], "wait %.1f s" % t_wait, "idle", {k: "%.0f/%.0f" % (v[0], v[1]) for k, v in IDLE.items()})
print("Dc BD 3.45A", ["%.0f" % x[0] for x in BD["Dc, LF-H maximum charge"]], "one7 %.0f one10 %.0f 85C: %.0f %.0f" % (one7[0], one10[0], one7h[0], one10h[0]))
