#!/usr/bin/env python3
"""Protection coordination for the Dome A core board (requirement PRT-020), netlist V6d.

Calculation and PROPOSAL only. Writes state/calcs/protection_coordination.md and nothing else.
No intent file, netlist, SPEC, requirement or decision is changed.
Every constant names the repo file (and the datasheet page) it comes from. ASSUMED = not on file,
carried with a range. NOT ON FILE = searched for in the repo, not found. [calc] = arithmetic here.
[curve] = read from a rendered datasheet figure.

V6d rewrite (2 Dec 2026). The netlist this file describes: four 10 A pack fuses (F301 / F321 for the A packs, F401 / F431
for the docks), each feeding its own pack node and pair of discharge ideal diodes into BAT_BANK; the bank shunt R501; the
always-on load disconnect U601 (no current limit); the BTG7016A-1EPW smart switch on the dish (OCT fast trip and I2t
curve 1); the TPS56837 Pi buck (valley current limit); the TPS2553 AudioMoth switch; the PV fuse F201 and the charger's
input limit. Rows of the removed blocks (port switches and their trips, the LM74910 breaker, the always-on supply, the
spare outputs, the MCU force-on fallback, the A-pack input stage) are gone; the previous issue is in git (a91b361).

Inputs are READ from the netlist (state/intent_netlist.yaml: fuse values, net `i`, part numbers), rules.yaml (connector
ratings), and the calcs that own them (starlink_hss.md sections 2, 3, 7; pi_rail.md; energy_v6.md; charger_bq25756.md).
The script stops, writing nothing, if a value it is built on is missing or a self-check fails (section 5 of the output).
Every coordination row ends as one of PASS, FAIL, UNVERIFIED (inside the limit, but an input or the limit has no datasheet
on file, or the verdict rests on a typical curve) or NO RATING ON FILE (there is no limit to compare with).

V7 calcs (3 Dec 2026): netlist V7. Load disconnect U601 / Q601 / Q602 cut (D-033): VLOAD and HUB_LD_SRC are VBAT_SYS now; the dish
switch and the Pi buck sit on VBAT_SYS. Dock charge paths are LM74800 + back-to-back NTMFS5C670NL pairs Q405 / Q408, Q435 / Q438 (D-032):
new rows C12 (pair current against the FET rating and its copper). The Pi buck set point (D-037) does not change a row here.

Run: .venv/bin/python state/calcs/protection_coordination.py
"""
import math
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
NL = yaml.safe_load((ROOT / "state/intent_netlist.yaml").read_text())
RULES = yaml.safe_load((ROOT / "state/intent/rules.yaml").read_text())
NETS, COMP = NL["nets"], NL["components"]
CHECKS = []
OUT = ROOT / "state/calcs/protection_coordination.md"


def stop(msg):
    print("STOP:", msg)
    sys.exit(1)


def check(text, ok):
    CHECKS.append((text, ok))
    if not ok:
        stop(text)


def grab(path, pattern, what):
    txt = (ROOT / path).read_text()
    m = re.search(pattern, txt)
    if not m:
        stop(f"{path}: no line for {what}")
    return m


def ni(net):
    if net not in NETS or NETS[net].get("i") is None:
        stop(f"net {net} missing or without i")
    return float(NETS[net]["i"])


# ---------------------------------------------------------------- environments
T_GT, T_DES = 45.0, 70.0   # ground truth 16.5 'at 45 C ambient inside a sealed box'; thermal.md design-to inside air (section 3.3 PROPOSAL)
TEMPS = (T_GT, T_DES)
DERATE = float(RULES["current_derating"])   # 0.8, ground truth 16.1 / INT-003

# ---------------------------------------------------------------- fuses
PACK_FUSES = ("F301", "F321", "F401", "F431")
for r in PACK_FUSES:
    check(f"{r} in the netlist and the 0891010 row of rules.yaml fuses", r in COMP and str(RULES["fuses"][r]["part"]) == "0891010")
FA = {float(re.match(r"\s*([0-9.]+) A", COMP[r]["value"]).group(1)) for r in PACK_FUSES}
check(f"the four pack fuses have one rating ({FA})", len(FA) == 1)
FA = FA.pop()
grab("state/datasheets/fuses_lowprofile.md", r"110 %: 360,000 s / no limit; 135 %: 0\.75 / 120 s; 200 %: 0\.15 / 5 s", "LPM opening rows")
OPEN_MIN = {1.35: 0.75, 2.00: 0.15, 3.50: 0.08, 6.00: 0.03}   # s, minimum opening time at % of rating (LPM p.1)


def rerate_lpm(t):
    """LPM p.2 'Temperature Rerating Curve' [curve]: straight line, 110 % at -40 C, 95 % at 60 C (fuses_lowprofile.md section 2)."""
    return 1.10 - 0.0015 * (t + 40.0)


# LPM p.1 'Time-Current Characteristic Curves' [curve], the drawn 10 A line traced at 500 dpi (previous issue of this file,
# git a91b361): (seconds, % of rating). The sheet does not say whether the line is average, minimum or maximum, nor its
# temperature: taken as TYPICAL at room temperature (ASSUMED). Used only to class rows UNVERIFIED / FAIL inside the
# 110 to 135 % band where the sheet promises nothing.
LPM_CURVE_10 = [(900, 116.8), (300, 117.3), (120, 118.1), (60, 119.4), (30, 121.2), (10, 127.5), (5, 136.5), (2, 154.4), (1, 175.3),
                (0.5, 208.5), (0.2, 294.1), (0.1, 388.7), (0.05, 519.3), (0.02, 762.2)]


def lpm_typ_time(pct):
    """Typical opening time at pct % of the (re-rated) rating, log-time interpolation on the traced line; None above 900 s."""
    pts = sorted(LPM_CURVE_10, key=lambda x: x[1])
    if pct < pts[0][1]:
        return None
    for (t1, p1), (t2, p2) in zip(pts, pts[1:]):
        if p1 <= pct <= p2:
            return math.exp(math.log(t1) + (math.log(t2) - math.log(t1)) * (pct - p1) / (p2 - p1))
    return pts[-1][0]


check("LPM re-rating line: 93.5 % at 70 C (fuses_lowprofile.md section 2)", abs(rerate_lpm(70.0) - 0.935) < 1e-9)
check("LPM traced line is monotonic (time falls as current rises)", all(a[0] > b[0] and a[1] < b[1] for a, b in zip(LPM_CURVE_10, LPM_CURVE_10[1:])))
HOLD = {t: FA * rerate_lpm(t) * 1.10 for t in TEMPS}
OPEN135 = {t: FA * rerate_lpm(t) * 1.35 for t in TEMPS}

# F201 PV fuse: Littelfuse NANO2 0451010.MRL (B02_pv_input.yaml), refs/datasheets/littelfuse_451_453.pdf p.1, p.3
check("F201 is the 0451010 row of rules.yaml fuses", str(RULES["fuses"]["F201"]["part"]) == "0451010" and COMP["F201"]["part"].startswith("0451010"))
F451_CONT = 0.75   # F451 p.3 note 1: 'in addition to the standard derating of 25% for continuous operation'


def rerate_451(t):
    """F451 p.3 'Temperature Re-rating Curve' [curve]: about 100 % at 25 C, about 91 % at 125 C (fuses_lowprofile.md section 4)."""
    return 1.00 - 0.0009 * (t - 25.0)


# ---------------------------------------------------------------- connectors (per-circuit ratings)
CR = RULES["connector_ratings"]
for ref in ("J1201", "J401", "J431", "J1001", "J1401"):
    check(f"{ref} part in the netlist is the one rules.yaml connector_ratings rates ({CR[ref]['part']})", CR[ref]["part"] in str(COMP[ref].get("part", "")))
# Mini-Fit Plus HCS wire-to-board, dual row (refs/datasheets/molex_ps-45750-001-001_minifit_plus_hcs.pdf p.9 '4.3 MAXIMUM CURRENT
# RATING', via connectors.md): 18 AWG 4 circuits 9.5 A; 16 AWG 6 circuits 10.0 A. The gauge is READ from the block role text.
HCS = {("18 AWG", 4): 9.5, ("16 AWG", 6): 10.0}
check("J301 / J321 are Mini-Fit 39-30-1040 with 18 AWG pack leads (role text)",
      all("39-30-1040" in COMP[r]["part"] and "18 AWG" in COMP[r]["role"] for r in ("J301", "J321")))
check("J201 is Mini-Fit 39-30-1060 with HCS 16 AWG terminals (value text)", "39-30-1060" in COMP["J201"]["part"] and "HCS 16 AWG" in COMP["J201"]["value"])
J301_A = HCS[("18 AWG", 4)]
J201_A = HCS[("16 AWG", 6)]

# ---------------------------------------------------------------- limiters
# V6e: BATA1_P's i is now the fuse-held copper current; the pack limit is READ from its note: 'pack limit 7 A, 7 A polyswitch (record, D-018 line 184)'
PACK_A_LIMIT = float(re.search(r"pack limit ([0-9.]+) A, [0-9.]+ A polyswitch", NETS["BATA1_P"]["note"]).group(1))
_WING_RE = r"Dock pack BatterySpace product 266 \(.*?\): ([0-9.]+) A continuous rating"
_wl = {f: re.search(_WING_RE, COMP[f]["note"]) for f in ("F401", "F431")}
check("F401 and F431 notes both state the dock pack protection, and the two figures agree (critic 2026-12-06 M3)",
      all(_wl.values()) and len({m.group(1) for m in _wl.values() if m}) == 1)
WING_LIMIT = float(_wl["F401"].group(1))
# BTG7016A (starlink_hss.md): I2t curve-1 ceiling, OCT window, the trip-time table, the Pi + board share on the same fuse
SL_FOREVER = float(grab("state/calcs/starlink_hss.md", r"carries at most ([0-9.]+) A for ever", "I2t ceiling").group(1))
m = grab("state/calcs/starlink_hss.md", r"\*\*Chosen RI2t = ([0-9.]+) k 1 % \(curve ([0-9])\)\*\*", "chosen I2t curve")
SL_RI2T, SL_CURVE = m.group(1), int(m.group(2))
m = grab("state/calcs/starlink_hss.md", r"trips between \*\*([0-9.]+) A \(hot die, worst part\) and ([0-9.]+) A \(cold die", "OCT window")
SL_OCT = (float(m.group(1)), float(m.group(2)))
SL_OTHER = float(grab("state/calcs/starlink_hss.md", r"with the Pi and board on the same fuse \(([0-9.]+) A ASSUMED", "Pi + board share").group(1))
SL_DESIGN = 5.0     # A, 60 W at 12.0 V (starlink_direct.md section 2), the dish design load
SL_ROWS = []
for mm in re.finditer(r"^\| ([0-9.]+) \| (yes, I2t acts|depends on die temperature|no: OCT trips in microseconds) \| ([0-9.]+) \| (never|[0-9.]+) \| ([0-9.]+) \|",
                      (ROOT / "state/calcs/starlink_hss.md").read_text(), flags=re.M):
    SL_ROWS.append((float(mm.group(1)), mm.group(2), float(mm.group(3)), None if mm.group(4) == "never" else float(mm.group(4)), float(mm.group(5))))
check(f"starlink_hss.md section 3 trip table read ({len(SL_ROWS)} rows) and each total = dish + the Pi / board share",
      len(SL_ROWS) >= 8 and all(abs(r[4] - (r[0] + SL_OTHER)) < 0.051 for r in SL_ROWS))
check(f"R1204 30.1k / R1205 {SL_RI2T}k are the OCT / I2t (curve {SL_CURVE}) resistors starlink_hss.md sized", COMP["R1204"]["value"].startswith("30.1k") and COMP["R1205"]["value"].startswith(SL_RI2T + "k"))
# BTG7016A heat at the for-ever ceiling: RDS(ON) 33 mohm max at 150 C (btg7016a-1epw.md, p.36); RthJA 34.8 K/W JEDEC 2s2p (p.12); TJ max 150 C (p.10)
BTG_R, BTG_RJA, BTG_TJ = 33e-3, 34.8, 150.0
# Pi buck: load at which the valley limit acts (pi_rail.md, TPS56837 p.5, p.15)
m = grab("state/calcs/pi_rail.md", r"\*\*([0-9.]+) A at the least, ([0-9.]+) A at the most\*\*", "Pi buck limit")
PI_LIM = (float(m.group(1)), float(m.group(2)))
PI_DESIGN = 5.0   # A, the Pi's design load (SPEC 1.3; pi_rail.md section 2.1). V6e: +5V_PI's i is now the buck-limit figure, not the load
PI_TYPED = ni("+5V_PI")
N_5V = sum(1 for p in NETS["+5V_PI"]["pins"] if str(p).startswith("J1001."))
N_GND_J1001 = sum(1 for p in NETS["GND"]["pins"] if str(p).startswith("J1001."))
check("J1001 carries +5 V on 2 circuits and GND on 6 (V7 calcs D-038: six GND for the Pi drop; V6g 2 and 4, V6e 4 and 4, V6d 2 and 3)", N_5V == 2 and N_GND_J1001 == 6)
# AudioMoth: TPS2553 IOS max with resistor tolerance (AM_VBUS note)
AM_IOS = float(re.search(r"\(([0-9]+) mA\)", NETS["AM_VBUS"]["note"]).group(1)) / 1000.0
# Charger: pin ceiling from R114 (bq25756.md KICHG 48 / 50 / 52, p.8), Pi register ceiling (energy_v6.md), defect bound, input limit
r114 = float(re.match(r"([0-9.]+)k", COMP["R114"]["value"]).group(1))
# Critic 2026-12-06 H3: the pin sees R181 in series (D-068); the ceilings are READ from ichg_hw_ceiling.md (d062_calcs.py), max column.
ICHG_PIN = float(grab("state/calcs/ichg_hw_ceiling.md", r"\| no line high[^|]*\| [0-9.]+ \| [0-9.]+ / [0-9.]+ / ([0-9.]+) \|", "no-line pin ceiling").group(1))
ICHG_DOCK_TOP = float(grab("state/calcs/ichg_hw_ceiling.md", r"\| any dock line high[^|]*\| [0-9.]+ \| [0-9.]+ / [0-9.]+ / ([0-9.]+) \|", "dock-line pin ceiling").group(1))
ICHG_FW = float(grab("state/calcs/energy_v6.md", r"\| Charge ceiling \| ([0-9.]+) A with the Pi's register writes", "charge ceiling").group(1))
ICHG_FW = max(ICHG_FW, ICHG_DOCK_TOP)   # H3: the worst Pi-on state is the dock-line pin ceiling, max (as thermal.py)
IIN_MAX = float(grab("state/calcs/charger_bq25756.md", r"RILIM = 2\.87 k 1% gives [0-9.]+ / [0-9.]+ / ([0-9.]+) A", "input limit").group(1))
ICHG_DEFECT = min(20.0, IIN_MAX * 36.0 * 0.95 / 12.0)   # ICHG_REG max 20 A (bq25756.md p.8, p.39); 36 V Vmp record, 0.95 ASSUMED, 12 V
WING_CHG_MAX = float(grab("state/datasheets/batteryspace_266.md", r"\| Max charge \| \"Max charging current ([0-9.]+)A\"", "product 266 max charge").group(1))   # D-082
PV_ISC = float(grab("state/calcs/pv_input.md", r"String short-circuit current \| about ([0-9.]+) A", "string Isc").group(1))
# Bank shunt R501 CSS2H-2512R-1L00F: 5 W at a 70 C terminal, straight line to 0 at 170 C (css2h-2512r-1l00f.md, Bourns p.1, p.3)
R501_R, R501_P70 = 1e-3, 5.0
check("R501 is the CSS2H-2512R-1L00F 1 mohm part", "CSS2H-2512R-1L00F" in str(COMP["R501"]["part"]))


def css2h_p(t_term):
    return R501_P70 * min(1.0, max(0.0, (170.0 - t_term) / 100.0))


# ---------------------------------------------------------------- rows
ROWS = []   # (id, limiter, protected, case, current A, limit A, limit text, status, basis)


def row(rid, lim, prot, case, cur, limit, ltxt, status, basis):
    ROWS.append((rid, lim, prot, case, cur, limit, ltxt, status, basis))


def ratio(a, b):
    return f"{a / b * 100:.0f} %"


# C1: pack fuses against their headers
for t in TEMPS:
    row(f"C1-{t:.0f}", "F301 / F321 (A packs)", "J301 / J321 contact (HCS 18 AWG, 4 circuits)", f"fault held at the fuse's 110 % holding current, {t:.0f} C",
        HOLD[t], J301_A, f"{J301_A:g} A full rating", "FAIL" if HOLD[t] > J301_A else "PASS", "fuse LPM p.1, p.2 [curve]; HCS-PS p.9")
row("C1-n", "pack's own protection (record)", "J301 / J321 contact", "normal: A pack limit", PACK_A_LIMIT, DERATE * J301_A, f"{DERATE * J301_A:.1f} A (80 % rule)",
    "UNVERIFIED" if PACK_A_LIMIT <= DERATE * J301_A else "FAIL", "pack limit is a record (LF-H, D-018 line 184), no pack datasheet")
for t in TEMPS:
    a = float(CR["J401"]["amps"])
    row(f"C2-{t:.0f}", "F401 / F431 (docks)", "J401 / J431 contact (HCS 16 AWG, 2 circuits)", f"fault held at 110 %, {t:.0f} C", HOLD[t], a, f"{a:g} A full rating",
        "FAIL" if HOLD[t] > a else "PASS", "fuse LPM p.1, p.2; rules.yaml connector_ratings J401")
a = float(CR["J401"]["amps"])
row("C2-n", "wing pack protection (record)", "J401 / J431 contact", "normal: wing pack continuous rating (PCM trips at 90 to 110 A)", WING_LIMIT, DERATE * a, f"{DERATE * a:.1f} A (80 % rule)",
    "UNVERIFIED" if WING_LIMIT <= DERATE * a else "FAIL", f"wing {WING_LIMIT:g} A is the pack's continuous rating; its PCM trips only at 90 to 110 A (batteryspace_266.md, D-082): nothing on the dock path limits current below the fuse's 135 % point")

# C3 / C4, V6f (3 Dec 2026): the copper is typed by the project's rule (trace_widths.md section 2.0): what the sources and loads
# drive in operation, each load up to its own limiter; bolted shorts are the fuse I2t check (trace_widths.md 2.5); the fuse-held
# resistive bus fault is a stated residual risk (trace_widths.md 2.6), not a copper rating. The figures are READ from trace_widths.md 2.2.
# V6e: the charger share is the larger of its two design states (no-firmware pin ceiling, Pi register ceiling); the firmware defect is C10
CHG_SHARE = max(ICHG_PIN, ICHG_FW)
HOLD25 = FA * rerate_lpm(25.0) * 1.10   # the most the fuse holds (25 C)
TW = (ROOT / "state/calcs/trace_widths.md").read_text()


def tw_fig(row_start, what):
    mm = re.search(r"^\| " + re.escape(row_start) + r" \|.*\| ([0-9.]+) \| ([0-9.]+) \|$", TW, flags=re.M)
    if not mm:
        stop(f"trace_widths.md 2.2: no row for {what}")
    return float(mm.group(1))


LOAD_SUM = tw_fig("BAT_BANK, VBAT_SYS", "the bank load sum")
PACK_LEAD = tw_fig("BATA1_P, BATA2_P (A pack + to the fuse)", "the A pack lead")
DOCK_LEAD = tw_fig("P1_PORT, P2_PORT (dock + to the fuse)", "the dock lead")
PACK_NODE = tw_fig("PK_A1, PK_A2, P1_PK, P2_PK (pack node behind the fuse)", "the pack node")
check(f"trace_widths.md 2.2 read: load sum {LOAD_SUM:g} A, pack lead {PACK_LEAD:g} A, pack node {PACK_NODE:g} A; pack lead = min(load sum, 25 C hold) or the charge current",
      abs(PACK_LEAD - max(ICHG_FW, min(LOAD_SUM, HOLD25))) < 0.011)
for net, cur, lab, case in (("BATA1_P", PACK_LEAD, "A pack lead (BATA1_P / BATA2_P)", "the pack alone feeding every load at its limiter, capped at the fuse hold (25 C)"),
                            ("PK_A1", PACK_NODE, "A pack node (PK_A1 / PK_A2)", "pack through the fuse + charger at the Pi ceiling through Dc, feeding every load through Dd"),
                            ("P1_PORT", DOCK_LEAD, "dock header node (P1_PORT / P2_PORT)", "the dock pack alone feeding every load, up to the fuse's 135 % point (wing PCM trips only at 90 to 110 A)"),
                            ("P1_PK", PACK_NODE, "dock pack node (P1_PK / P2_PK)", "as PK_A1")):
    row(f"C3-{net}", "the loads' own limiters (BTG7016A curve 3, TPS56837 limit); the fuse hold for the pack share", f"{lab} copper", case, cur, ni(net),
        f"{ni(net):g} A typed `i` (copper sized for it)", "FAIL" if cur > ni(net) + 1e-9 else "PASS", "trace_widths.md 2.0, 2.2 (V6f rule)")
# C2-band (6 Dec 2026, critic D-082 H1): J401 / J431 at the dock lead figure (trace_widths.md 2.2), read here, after the 2.2 figures
_aj = float(CR["J401"]["amps"])
row("C2-band", "F401 / F431 (docks): no opening promised below 135 % (LPM p.1); wing PCM trips at 90 to 110 A", "J401 / J431 contact (HCS 16 AWG, 2 circuits)",
    "one dock feeding every load at its limiter (trace_widths.md 2.2 dock lead)", DOCK_LEAD, _aj, f"{_aj:g} A full rating",
    "FAIL" if DOCK_LEAD > _aj else "PASS", "critic 2026-12-06 H1; rules.yaml connector_ratings J401")

# C4: the bus has no limiter of its own; its copper is typed for the loads at their limiters (V6f)
bank = 4 * HOLD[T_GT]
bank_day = 4 * HOLD25 + CHG_SHARE      # V6f: residual-risk figure (resistive bus fault held under the fuses), trace_widths.md 2.6
check("VLOAD, HUB_LD_SRC and the load disconnect are cut (V7, D-033)", "VLOAD" not in NETS and "HUB_LD_SRC" not in NETS and "U601" not in COMP)
for net in ("BAT_BANK", "VBAT_SYS"):
    row(f"C4-{net}", "the loads' own limiters (dish I2t curve 3, Pi buck limit at the UV-cut bus minimum)", f"{net} copper (and GND)", "every load at its limiter at once", LOAD_SUM, ni(net),
        f"{ni(net):g} A typed `i`", "FAIL" if LOAD_SUM > ni(net) + 1e-9 else "PASS", "trace_widths.md 2.0, 2.2 (V6f rule); bolted shorts: 2.5 (I2t); resistive fault: 2.6 (residual risk)")
p = bank ** 2 * R501_R
row("C4-R501", "four fuses at 110 %", "bank shunt R501 (1 mohm, 5 W at a 70 C terminal)", "bus fault, night, 45 C, terminal at 85 C (board design-to)", p, css2h_p(85.0) * DERATE,
    f"{css2h_p(85.0):.2f} W at 85 C x 0.8 = {css2h_p(85.0) * DERATE:.2f} W (watts, not amps)", "PASS" if p <= css2h_p(85.0) * DERATE else "FAIL", "css2h-2512r-1l00f.md p.1, p.3 [curve]")

# C5: BTG7016A against J1201, SL_OUT copper and itself
vh = float(CR["J1201"]["amps"])
row("C5-n", "BTG7016A (design load)", "J1201 JST VH contact (16 AWG)", "dish design load, 60 W at 12 V", SL_DESIGN, DERATE * vh, f"{DERATE * vh:.1f} A (80 % rule)",
    "PASS" if SL_DESIGN <= DERATE * vh else "FAIL", "VH p.1; starlink_direct.md section 2")
row("C5-cont", f"BTG7016A I2t curve {SL_CURVE} (no trip below its ceiling)", "J1201 JST VH contact (16 AWG)", "overload held just under the I2t ceiling: for ever", SL_FOREVER, DERATE * vh,
    f"{DERATE * vh:.1f} A (80 % rule; the current has no time limit, so the continuous rule applies); full rating {vh:g} A = {ratio(SL_FOREVER, vh)}",
    "FAIL" if SL_FOREVER > DERATE * vh else "PASS", "starlink_hss.md section 3; VH p.1; V6e: curve 3 (was curve 1, 8.3 A = 104 %: DECISIONS D-027 V6b line as corrected in V6d)")
row("C5-cu", f"BTG7016A I2t curve {SL_CURVE}", "SL_VIN / SL_OUT copper", "same", SL_FOREVER, ni("SL_OUT"), f"{ni('SL_OUT'):g} A typed `i`", "PASS" if SL_FOREVER <= ni("SL_OUT") else "FAIL", "netlist")
tj = T_DES + SL_FOREVER ** 2 * BTG_R * BTG_RJA
row("C5-tj", f"BTG7016A I2t curve {SL_CURVE}", "the switch itself (junction)", f"same, {T_DES:.0f} C box air, RDS(ON) 33 mohm max, RthJA 34.8 K/W", tj, BTG_TJ - 20.0,
    f"Tj {tj:.0f} C against {BTG_TJ:.0f} - 20 = {BTG_TJ - 20:.0f} C (ground truth 16.5; temperatures, not amps); thermal shutdown 150 to 200 C (p.46) may end it first",
    "FAIL" if tj > BTG_TJ - 20.0 else "PASS", "btg7016a-1epw.md p.10, p.12, p.36, p.46; thermal.md")

# C6: BTG7016A against the pack fuse (one A pack carries the dish, the Pi and the board), per starlink_hss.md section 3 row
for t in TEMPS:
    for dish, mode, fast, slow, tot in SL_ROWS:
        pct = tot / (FA * rerate_lpm(t)) * 100.0
        sw = 0.0 if mode.startswith("no: OCT") else slow      # OCT acts in microseconds; else the I2t slow corner (None = never)
        if tot <= HOLD[t]:
            st, why = "PASS", f"fuse holds ({pct:.0f} % of its re-rated rating, under 110 %): only the switch acts" + ("; the switch never trips (C5 owns the contact)" if sw is None else "")
        elif tot < OPEN135[t]:
            ft = lpm_typ_time(pct)
            if ft is None:
                st, why = "UNVERIFIED", f"{pct:.0f} %: fuse not obliged to open; the traced typical line starts at 900 s ({LPM_CURVE_10[0][1]} %); switch slow corner {'never' if sw is None else f'{sw:g} s'}"
            elif sw is not None and sw < ft:
                st, why = "UNVERIFIED", f"{pct:.0f} %: fuse not obliged to open; switch slow corner {sw:g} s under the typical fuse line {ft:.1f} s (typical, not a minimum)"
            else:
                st, why = "FAIL", f"{pct:.0f} %: switch slow corner {'never' if sw is None else f'{sw:g} s'} against a typical fuse time of {ft:.1f} s: a typical fuse opens first"
        else:
            fmin = OPEN_MIN[1.35] if pct < 200.0 else OPEN_MIN[2.00]
            st = "PASS" if (sw is not None and sw <= fmin) else "FAIL"
            why = f"{pct:.0f} %: fuse minimum opening {fmin:g} s; switch {'in microseconds (OCT)' if sw == 0.0 else ('never' if sw is None else f'slow corner {sw:g} s')}"
        row(f"C6-{t:.0f}-{dish:g}", "BTG7016A (I2t / OCT)", "the A pack fuse it sits behind (F301 or F321)", f"dish {dish:g} A + Pi / board {SL_OTHER:g} A on one pack, {t:.0f} C",
            tot, HOLD[t], why, st, "starlink_hss.md section 3 table; LPM p.1, p.2")

# C7: Pi buck limit against J1001 +5 V circuits, +5V_PI copper
j1001 = float(CR["J1001"]["amps"])
row("C7-n", "Pi buck (design load)", f"J1001 +5 V circuits ({N_5V})", "Pi 5 A", PI_DESIGN / N_5V, DERATE * j1001, f"{DERATE * j1001:.1f} A per circuit (80 % rule)",
    "PASS" if PI_DESIGN / N_5V <= DERATE * j1001 else "FAIL", "rules.yaml connector_ratings J1001 (UF3-PS p.8)")
row("C7-lim", "TPS56837 valley limit", f"J1001 +5 V circuits ({N_5V})", "Pi-side overload at the edge of the limit (most)", PI_LIM[1] / N_5V, j1001,
    f"{j1001:g} A per circuit, full rating", "FAIL" if PI_LIM[1] / N_5V > j1001 else "PASS", "pi_rail.md (TPS56837 p.5, p.15)")
row("C7-gnd", "TPS56837 valley limit", f"J1001 GND circuits ({N_GND_J1001})", "same", PI_LIM[1] / N_GND_J1001, DERATE * j1001, f"{DERATE * j1001:.1f} A (80 % rule)",
    "PASS" if PI_LIM[1] / N_GND_J1001 <= DERATE * j1001 else "FAIL", "same")
row("C7-cu", "TPS56837 valley limit", "PI_5V_BUCK / PI_5V_ANODE / +5V_PI copper", "same", PI_LIM[1], PI_TYPED, f"{PI_TYPED:g} A typed `i`",
    "FAIL" if PI_LIM[1] > PI_TYPED else "PASS", "trace_widths.md 2.4")

# C8: AudioMoth switch
gh = float(CR["J1401"]["amps"])
row("C8", "TPS2553 IOS max", "J1401 JST GH contact", "AudioMoth short held at the switch limit", AM_IOS, DERATE * gh, f"{DERATE * gh:.1f} A (80 % rule)",
    "PASS" if AM_IOS <= DERATE * gh else "FAIL", "AM_VBUS note; GH p.1")

# C9: PV side
for t in TEMPS:
    allow = 10.0 * rerate_451(t) * F451_CONT
    row(f"C9-lim-{t:.0f}", "charger input limit (max)", "F201 PV fuse (continuous allowance)", f"input limit at its maximum, {t:.0f} C", IIN_MAX, allow,
        f"10 A x {rerate_451(t):.3f} x 0.75 = {allow:.2f} A", "FAIL" if IIN_MAX > allow else "PASS", "charger_bq25756.md section 3; F451 p.3 [curve], note 1")
    row(f"C9-isc-{t:.0f}", "the PV string (Isc, record)", "F201 PV fuse (continuous allowance)", f"string short-circuit current, {t:.0f} C", PV_ISC, allow,
        f"{allow:.2f} A", "UNVERIFIED" if PV_ISC <= allow else "FAIL", "pv_input.md (Isc 'about 6 A', D-004: no panel datasheet)")
row("C9-j201", "charger input limit (max)", "J201 contact (HCS 16 AWG, 6 circuits)", "input limit at its maximum", IIN_MAX, DERATE * J201_A, f"{DERATE * J201_A:.1f} A (80 % rule)",
    "PASS" if IIN_MAX <= DERATE * J201_A else "FAIL", "HCS-PS p.9")

# C10: charger output
for lab, ic, st_override in (("no firmware (pin ceiling)", ICHG_PIN, None), ("Pi register ceiling", ICHG_FW, None), ("firmware defect", ICHG_DEFECT, None)):
    row(f"C10-{lab.split()[0]}", f"charger regulation, {lab}", "CHG_BUS / CHG_OUT / CHG_BAT copper", lab, ic, ni("CHG_BUS"), f"{ni('CHG_BUS'):g} A typed `i`",
        "PASS" if ic <= ni("CHG_BUS") else "FAIL", "bq25756.md p.8, p.39; energy_v6.md")
for lab, ic in (("no firmware (pin ceiling)", ICHG_PIN), ("Pi register ceiling, one pack takes all", ICHG_FW)):
    row(f"C11-{lab.split()[0]}", f"charger regulation, {lab}", "one wing pack's charge rating (product 266, D-082)", "the lowest pack takes all the charge current", ic, WING_CHG_MAX,
        f"{WING_CHG_MAX:g} A maximum charge (batteryspace_266.md, vendor page)", "UNVERIFIED" if ic <= WING_CHG_MAX else "FAIL", "firmware must set ICHG from the packs it detects (charger_bq25756.md)")

# C12 (V7, D-032): dock charge pair Q405 / Q408 (Q435 / Q438) NTMFS5C670NL against its rating and copper. ID 12 A steady at TA 100 C on the
# RthJA basis (ntmfs5c670nl.md p.1, as thermal.py); 80 % rule. Docks charge only with the Pi on, so the cases are the Pi ceiling and the firmware defect.
NT_ID100 = 12.0
for ref in ("Q405", "Q408", "Q435", "Q438"):
    check(f"{ref} is NTMFS5C670NL (V7 dock charge pair)", "NTMFS5C670NL" in str(COMP[ref].get("part", "")))
for lab, ic in (("Pi register ceiling, one dock takes all", ICHG_FW), ("firmware defect", ICHG_DEFECT)):
    row(f"C12-fet-{lab.split()[0]}", f"charger regulation, {lab}", "dock charge pair FETs Q405 / Q408, Q435 / Q438 (each carries the whole current)", lab, ic, DERATE * NT_ID100,
        f"{DERATE * NT_ID100:.1f} A (80 % of ID 12 A at TA 100 C, ntmfs5c670nl.md p.1)", "PASS" if ic <= DERATE * NT_ID100 else "FAIL", "lm7480.md section 6; thermal.md dock charge rows")
    row(f"C12-cu-{lab.split()[0]}", f"charger regulation, {lab}", "P1_DC_MID / P2_DC_MID copper", lab, ic, ni("P1_DC_MID"), f"{ni('P1_DC_MID'):g} A typed `i`",
        "PASS" if ic <= ni("P1_DC_MID") else "FAIL", "netlist; trace_widths.md 1")

STATUSES = ("PASS", "FAIL", "UNVERIFIED", "NO RATING ON FILE")
check("every row has one of the four status classes", all(r[7] in STATUSES for r in ROWS))
check("row ids are unique", len({r[0] for r in ROWS}) == len(ROWS))
COUNT = {s: sum(1 for r in ROWS if r[7] == s) for s in STATUSES}
FAILS = [r for r in ROWS if r[7] == "FAIL"]

# ---------------------------------------------------------------- write
P = []
P.append("# Protection coordination: fuses, the dish switch, current limits, contacts and copper on every power path (PRT-020), netlist V7\n")
P.append("Generated by `state/calcs/protection_coordination.py`. Do not edit by hand. Calculation and PROPOSAL only: nothing in the netlist, SPEC, requirements or decisions is changed, and no requirement is marked passing. "
         "**V7 calcs (3 Dec 2026): re-run on netlist V7** (load disconnect cut, VLOAD merged into VBAT_SYS; dock charge pairs LM74800 + Q405 / Q408, Q435 / Q438 with new rows C12; Pi set point D-037 changes no row). Earlier: **re-run 3 Dec 2026 on netlist V6f** (V6e plus the project's net-typing rule, trace_widths.md section 2.0: copper typed for the loads at their own limiters; the V6e rows C3 / C4 that typed it for the fuse-held bus fault are withdrawn). V6e: J1001 four +5 V circuits, BTG7016A I2t curve 3. V6d (D-029 / D-030 cuts, recovery timer removed): rows for the removed blocks (port switches and their trips, LM74910 breaker, always-on supply and D701, spare outputs, MCU force-on fallback, the A-pack input stage) are gone; the previous issue is in git (a91b361). "
         f"Environments: {T_GT:.0f} C box air (ground truth 16.5) and {T_DES:.0f} C (the inside-air design-to of `thermal.md` section 3.3). Status classes: PASS, FAIL, UNVERIFIED (inside the limit but an input or the limit is not on file, or the verdict rests on a typical curve), NO RATING ON FILE.\n")
P.append("## The short answer\n")
P.append(f"- **{len(ROWS)} rows: {COUNT['PASS']} PASS, {COUNT['FAIL']} FAIL, {COUNT['UNVERIFIED']} UNVERIFIED, {COUNT['NO RATING ON FILE']} NO RATING ON FILE.**")
P.append(f"- **V6e (3 Dec 2026) changes:** J1001 carries +5 V on {N_5V} circuits and GND on {N_GND_J1001} (was 2 and 3); the dish switch's I2t curve is {SL_CURVE} ({SL_RI2T} k; was curve 1, 9.76 k); fuses unchanged at {FA:g} A (section 4a says why).")
P.append(f"- **V6f: the bus copper is typed for the loads at their own limiters** ({LOAD_SUM:g} A: dish curve 3 + Pi buck limit referred to the bus; typed {ni('BAT_BANK'):g} A; pack nodes {ni('PK_A1'):g} A, pack leads {ni('BATA1_P'):g} A); bolted shorts are the fuse I2t check (trace_widths.md 2.5); the bank shunt R501 survives four fuses at their 45 C hold ({p:.2f} W).")
P.append(f"- **Residual risk (owner exception):** the bus still has no limiter of its own: a high-resistance fault on the bank copper between a fuse and a load limiter is not protected below the fuses' trip ({4 * HOLD25:.1f} A at night, {bank_day:.1f} A in daylight, 25 C) against copper typed {ni('BAT_BANK'):g} A (trace_widths.md 2.6). The hardware cure is a limiter in the bus, a new part. Owner / PRT-020.")
P.append(f"- **J301 / J321 (A pack headers, {J301_A:g} A, HCS 18 AWG, 4 circuits) are below what their fuse holds** ({HOLD[T_GT]:.2f} A at 45 C, {HOLD[T_DES]:.2f} A at 70 C). A lower fuse of the same family does not fix it without breaking the 80 % fuse rule (section 4a). The dock headers J401 / J431 ({CR['J401']['amps']:g} A) hold it.")
P.append(f"- **The dish switch holds {SL_FOREVER:g} A for ever** (I2t curve {SL_CURVE}): {ratio(SL_FOREVER, DERATE * vh)} of the JST VH's derated {DERATE * vh:.1f} A, {ratio(SL_FOREVER, vh)} of its full {vh:g} A; junction about {tj:.0f} C in {T_DES:.0f} C air (limit 130 C).")
c6f = [r for r in FAILS if r[0].startswith("C6-")]
P.append(f"- **Dish overload against the A pack fuse:** {len(c6f)} FAIL rows of {sum(1 for r in ROWS if r[0].startswith('C6-'))} (both temperatures): " + (f"between about {min((r[4] - SL_OTHER) for r in c6f):g} A and the cold OCT maximum the fuse can open before the switch's slow I2t corner (`starlink_hss.md` section 3)." if c6f else "none."))
P.append(f"- **Pi buck limit ({PI_LIM[0]:g} to {PI_LIM[1]:g} A) over J1001's {N_5V} +5 V circuits:** {PI_LIM[1] / N_5V:.2f} A each against {j1001:g} A full / {DERATE * j1001:.1f} A derated; Pi-rail copper typed {PI_TYPED:g} A.")
P.append(f"- **The charger's Pi ceiling ({ICHG_FW:g} A) into one wing pack is over its {WING_CHG_MAX:g} A maximum charge (record)**: firmware must set ICHG from the packs it detects; a firmware defect ({ICHG_DEFECT:.0f} A) is over the {ni('CHG_BUS'):g} A CHG_BUS copper.")
P.append(f"- PV: the charger's input limit maximum ({IIN_MAX} A) is over F201's hot continuous allowance at 70 C (on paper; the string's ~{PV_ISC:g} A Isc, a record, is inside).\n")

P.append("## 1. Power paths as netlisted (V7)\n")
P.append("```")
P.append("PV  J201 -- F201 (0451010 10 A) -- PV_POS -- charger BQ25756 (input limit) -- CHG_BAT -- JP101 -- CHG_BUS -- Dc x2 (LM74700) -- PK_A1, PK_A2")
P.append("                                                                              CHG_BUS -- LM74800 + Q405 / Q408 (Q435 / Q438), EN from the Pi -- P1_PK, P2_PK (V7)")
P.append("A1  J301 -- F301 (0891010 10 A) -- PK_A1 -- Dd pair --+")
P.append("A2  J321 -- F321 (0891010 10 A) -- PK_A2 -- Dd pair --+-- BAT_BANK -- R501 (1 mohm) -- VBAT_SYS (V7: no load disconnect)")
P.append("D1  J401 -- F401 (0891010 10 A) -- P1_PK -- Dd pair --+")
P.append("D2  J431 -- F431 (0891010 10 A) -- P2_PK -- Dd pair --+")
P.append(f"VBAT_SYS -- BTG7016A (OCT {SL_OCT[0]:g} to {SL_OCT[1]:g} A, I2t curve {SL_CURVE} <= {SL_FOREVER:g} A) -- SL_VIN -- JP1201 -- SL_OUT -- J1201 (JST VH 10 A) -- dish")
P.append(f"VBAT_SYS -- TPS56837 (valley limit, {PI_LIM[0]:g} to {PI_LIM[1]:g} A load) -- JP1002 -- LM74700 / Q1001 -- +5V_PI -- J1001 x{N_5V} circuits -- Pi 5")
P.append(f"+5V_PI -- TPS2553 (IOS <= {AM_IOS:.2f} A) -- AM_VBUS -- J1401 -- AudioMoth")
P.append("```\n")
P.append("## 2. Inputs\n")
P.append(f"| Input | Value | Source |\n|---|---|---|")
P.append(f"| Pack fuses F301 / F321 / F401 / F431 | {FA:g} A Littelfuse 0891010; holds 110 % (360,000 s min), opens 0.75 to 120 s at 135 %, 0.15 to 5 s at 200 %; re-rated {rerate_lpm(T_GT)*100:.1f} % at 45 C, {rerate_lpm(T_DES)*100:.1f} % at 70 C: holds {HOLD[T_GT]:.2f} / {HOLD[T_DES]:.2f} A, 135 % = {OPEN135[T_GT]:.2f} / {OPEN135[T_DES]:.2f} A | netlist values; `fuses_lowprofile.md` section 2 (LPM p.1, p.2 [curve]); typical time line traced from LPM p.1 (ASSUMED typical, room temperature) |")
P.append(f"| F201 | 0451010.MRL 10 A; re-rated {rerate_451(T_GT)*100:.1f} / {rerate_451(T_DES)*100:.1f} %, x 0.75 for continuous use | F451 p.1, p.3 [curve], note 1 |")
P.append(f"| BTG7016A | OCT {SL_OCT[0]:g} to {SL_OCT[1]:g} A; I2t curve {SL_CURVE} ({SL_RI2T} k) carries at most {SL_FOREVER:g} A for ever; trip-time table (section 3); Pi + board on the same fuse {SL_OTHER:g} A ASSUMED | `starlink_hss.md` sections 2, 3; btg7016a-1epw.md p.47, p.48, p.55 |")
P.append(f"| Pi buck | valley limit ILIM-1: load {PI_LIM[0]:g} to {PI_LIM[1]:g} A | `pi_rail.md` (TPS56837 p.5, p.15) |")
P.append(f"| AudioMoth | TPS2553 IOS {AM_IOS:.3f} A max | AM_VBUS net note |")
P.append(f"| Charger | pin ceiling {ICHG_PIN:.2f} A (no line high, R181 + R114, ichg_hw_ceiling.md max; KICHG NOT VERIFIED at this value); Pi register ceiling {ICHG_FW:g} A; defect bound {ICHG_DEFECT:.1f} A; input limit max {IIN_MAX} A | bq25756.md p.8, p.24, p.39; `energy_v6.md`; `charger_bq25756.md` section 3 |")
P.append(f"| Contacts | J301 / J321 {J301_A:g} A (HCS 18 AWG, 4 circuits); J401 / J431 {CR['J401']['amps']:g} A; J1201 {vh:g} A (JST VH, 16 AWG); J1001 {j1001:g} A per circuit; J1401 {gh:g} A; J201 {J201_A:g} A (HCS 16 AWG, 6 circuits); 80 % rule (ground truth 16.1, INT-003) | `rules.yaml` connector_ratings; HCS-PS p.9 |")
P.append(f"| Pack limits | A pack (LF-H) {PACK_A_LIMIT:g} A (D-018 line 184), wing {WING_LIMIT:g} A and max charge {WING_CHG_MAX:g} A (product 266 vendor page, `batteryspace_266.md`, D-082); A pack: **record, no pack datasheet** | netlist notes; `charger_bq25756.md` line 48 |")
P.append(f"| String Isc | about {PV_ISC:g} A: record (D-004), no panel datasheet | `pv_input.md` |")
P.append("")
P.append("## 3. Coordination table\n")
P.append("| ID | Limiter | Protected item | Case | Current (A; C5-tj in C, C4-R501 in W) | Limit | Status | Basis |")
P.append("|---|---|---|---|---|---|---|---|")
for rid, lim, prot, case, cur, limit, ltxt, st, basis in ROWS:
    stx = f"**{st}**" if st == "FAIL" else st
    P.append(f"| {rid} | {lim} | {prot} | {case} | {cur:.2f} | {ltxt} | {stx} | {basis} |")
P.append("")
P.append("## 4. Every FAIL, as distinct problems\n")
fid = {r[0] for r in FAILS}
items = []
if fid & {"C1-45", "C1-70"}:
    items.append(f"**A header below its fuse** (C1-45, C1-70): J301 / J321 are {J301_A:g} A, the fuse holds {HOLD[T_GT]:.2f} / {HOLD[T_DES]:.2f} A. Stays for the owner: between {J301_A:g} A and the fuse's holding current only the LF-H pack's own protection (7 A, a record; thresholds NOT ON FILE) protects the contact. The same-family 7.5 A fuse would protect it but breaks the 80 % fuse rule at the pack limit (section 4a). Other fixes are not 'simple': 16 AWG pack leads with HCS 16 AWG terminals (11.5 A in 4 circuits, connectors.md 3.3) need a pack-lead change.")
if any(x.startswith("C3-") or x.startswith("C4-") for x in fid):
    items.append("**Copper typed below the loads at their limiters** (C3, C4): " + ", ".join(sorted(x for x in fid if x[:3] in ("C3-", "C4-"))) + ".")
if fid & {"C5-cont", "C5-tj"}:
    items.append("**Dish contact / switch junction at the I2t ceiling** (C5).")
if c6f:
    items.append(f"**Dish overload against the A pack fuse** ({len(c6f)} C6 rows): the fuse's minimum opening time (0.75 s at 135 %) is shorter than the switch's slow I2t corner for dish faults between the I2t ceiling and the cold OCT maximum. Stays for the owner: closing it needs a lower OCT (costs start-up margin; the dish start-up is NOT ON FILE) or a Pi software trip on IS. Typical fuses open far later than their minimum (C6 rows class against the traced typical line).")
if fid & {"C7-lim", "C7-gnd", "C7-cu"}:
    items.append("**Pi buck limit against J1001 / Pi-rail copper** (C7).")
if fid & {"C10-firmware", "C11-Pi", "C12-fet-firmware", "C12-cu-firmware"}:
    items.append(f"**Charger into one pack and on its own rail** (C10 / C12 firmware defect {ICHG_DEFECT:.0f} A, also through one dock's charge pair; C11 Pi ceiling {ICHG_FW:g} A into one {WING_CHG_MAX:g} A wing): firmware rules (set ICHG from the detected packs; never leave ICHG_REG high with EN_ICHG_PIN cleared). The rails stay typed {ni('CHG_BUS'):g} A, the designed firmware's ceiling: the owner signs the firmware rule, or a hardware ceiling is added (not a value change).")
if "C9-lim-70" in fid:
    items.append("**PV input limit over F201's hot continuous allowance** (C9-lim-70): on paper only while the string's Isc (a record) is lower; settles with the panel datasheet.")
for i, t in enumerate(items, 1):
    P.append(f"{i}. {t}")
P.append("")
P.append("## 4a. A lower pack-fuse rating in the same family (Littelfuse 0891 LP MINI), checked 3 Dec 2026\n")
f75 = 7.5
r75 = float(grab("state/datasheets/fuses_lowprofile.md", r"7\.5 A \(089107\.5, as printed in the Ratings table\): same; test cable \| [0-9]+ mV / ([0-9.]+) mohm / ([0-9]+) A2s", "7.5 A row").group(2))
grab("state/datasheets/fuses_lowprofile.md", r"Ratings available \| 2, 5, 7\.5, 10, 15", "LPM ratings list")
LOAD_ONE = SL_DESIGN + SL_OTHER   # dish design + Pi / board on one A pack (starlink_hss.md section 3)
P.append("Ratings available: 2, 5, 7.5, 10, 15, 20, 25, 30 A (LPM p.1; `fuses_lowprofile.md` section 2). The next rating down is 7.5 A (I2t " + f"{r75:g}" + " A2s typical, LPM p.1). Same holder, same re-rating line. The question: does it carry the worst real pack current and protect J301 / J321 and the pack-side copper?\n")
P.append("| Check | 7.5 A at 45 C | 7.5 A at 70 C | 10 A at 45 C (fitted) | Rule | 7.5 A verdict |")
P.append("|---|---|---|---|---|---|")
def hold(fa, t): return fa * rerate_lpm(t) * 1.10
P.append(f"| holding current (110 % re-rated) against J301 / J321 {J301_A:g} A | {hold(f75, T_GT):.2f} A | {hold(f75, T_DES):.2f} A | {hold(FA, T_GT):.2f} A | contact full rating | protects the contact |")
P.append(f"| pack limit {PACK_A_LIMIT:g} A (LF-H protection, record) as % of the re-rated rating | {PACK_A_LIMIT / (f75 * rerate_lpm(T_GT)) * 100:.0f} % | {PACK_A_LIMIT / (f75 * rerate_lpm(T_DES)) * 100:.0f} % | {PACK_A_LIMIT / (FA * rerate_lpm(T_GT)) * 100:.0f} % | ground truth 16.1: fuses at <= 80 % of rated current at 45 C | **FAIL** (10 A passes) |")
P.append(f"| one A pack carrying the dish design load + Pi / board ({LOAD_ONE:g} A, starlink_hss.md section 3; the pack's 7 A protection may or may not act first: NOT ON FILE) | {LOAD_ONE / (f75 * rerate_lpm(T_GT)) * 100:.0f} % | {LOAD_ONE / (f75 * rerate_lpm(T_DES)) * 100:.0f} % | {LOAD_ONE / (FA * rerate_lpm(T_GT)) * 100:.0f} % | inside 110 % the fuse holds; above it the sheet promises nothing | 7.5 A sits at its 110 % hold line at 70 C: a nuisance-open risk in a normal state |")
P.append(f"| A pack lead / pack-node copper | typed {ni('BATA1_P'):g} / {ni('PK_A1'):g} A (V6f: the pack lead is capped at the 10 A fuse's hold; the node by the loads) | | | trace_widths.md 2.2 | would cap the pack lead at {f75 * rerate_lpm(25.0) * 1.10:.2f} A; the node unchanged |")
P.append("")
P.append(f"**Verdict: keep 10 A (0891010) for F301, F321, F401, F431.** The 7.5 A fuse would protect J301 / J321 ({hold(f75, T_GT):.2f} A hold at 45 C against {J301_A:g} A), but it carries the LF-H pack's own {PACK_A_LIMIT:g} A limit at {PACK_A_LIMIT / (f75 * rerate_lpm(T_GT)) * 100:.0f} % of its 45 C rating (rule: 80 %) and the one-pack dish + Pi load at its 110 % holding line in 70 C air, so it could open in a normal operating state of an unattended station. 10 A is the smallest rating in the family that keeps the pack limit under 80 % at 45 C ({PACK_A_LIMIT / (FA * rerate_lpm(T_GT)) * 100:.0f} %). C1 stays a FAIL for the owner (section 4 item 1).\n")
P.append("## 5. Checks the script enforces (it stops and writes nothing if one fails)\n")
P += [f"- {t}: {'ok' if ok else 'FAIL'}" for t, ok in CHECKS]
OUT.write_text("\n".join(P) + "\n")
print(f"rows {len(ROWS)}: " + ", ".join(f"{k} {v}" for k, v in COUNT.items()) + "; FAIL: " + ", ".join(r[0] for r in FAILS))
