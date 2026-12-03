#!/usr/bin/env python3
"""Trace width for every power net at 20 C rise, and what each net's sources can deliver. Writes trace_widths.md.

Formula: IPC-2221B, I = k * dT^0.44 * A^0.725 (A in mil^2; k = 0.048 outer, 0.024 inner).
The requirement names IPC-2152. I do not have the IPC-2152 charts (paid standard), so this file STILL uses
the older IPC-2221 formula, which is the more conservative of the two for inner layers and for
boards with copper planes. Stated in the .md; the IPC-2152 chart check is OWED (open item).

Revision 2 Dec 2026, V6d (netlist after D-029 / D-030: no MCU, no port switches, no LM74910 breaker, no always-on
rail, no recovery timer; four 10 A fuses F301 / F321 / F401 / F431, BTG7016A on the dish, Pi buck TPS56837):
- every design current is READ from state/intent_netlist.yaml (the `i` field of each net); no typed copy;
- every fuse rating is READ from the netlist value field (F301, F321, F401, F431) and checked against rules.yaml `fuses`;
- what the sources can deliver: the four pack fuses' holding current (Littelfuse LPM p.1, p.2 through
  state/datasheets/fuses_lowprofile.md section 2), the charger's three states (R114 READ from the netlist; the Pi's
  register ceiling READ from energy_v6.md), the BTG7016A I2t and OCT levels READ from starlink_hss.md, the Pi buck's
  current-limit load READ from pi_rail.md, the AudioMoth switch limit READ from the AM_VBUS net note;
- rows for the removed blocks (port switches P*_SH / P*_SRC, LM74910 SL_CD / SL_SNS, always-on AON_*, MCU_*, BATA*_F,
  HUB*_RB_SRC) are gone; the script stops if one of those nets comes back without a row.
Revision 3 Dec 2026, V6f: the project's typing rule (section 2.0 of the .md): a net's continuous design current is what its
sources and loads drive in operation, each load up to its own limiter (BTG7016A curve 3, the Pi buck limit referred to the
bus at the UV-cut minimum, TPS2553 inside the Pi rail, the charger at the Pi ceiling); pack nodes max of charge in / pack
alone / pack + charger together, the pack share capped at its fuse hold. Bolted shorts: fuse I2t (2.5). The fuse-held
resistive bus fault (V6e's typing) is now the residual-risk table (2.6). The script stops if the bank / GND / pack nets
are not typed at these figures rounded up to 0.1 A.
Copper thickness: from the board file's stack-up (kicad/dome-a-core/dome-a-core.kicad_pcb):
outer 0.035 mm, inner 0.0152 mm. 2 oz outer (0.070 mm) shown as an option.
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
NETS_NL, COMP = NL["nets"], NL["components"]
DT = 20.0
CHECKS = []


def stop(msg):
    print("STOP:", msg)
    sys.exit(1)


def check(text, ok):
    CHECKS.append((text, ok))
    if not ok:
        stop(text)


def width_mm(i, t_mm, outer):
    k = 0.048 if outer else 0.024
    a_mil2 = (i / (k * DT ** 0.44)) ** (1 / 0.725)
    return a_mil2 / (t_mm / 0.0254) * 0.0254


def ni(net):
    if net not in NETS_NL:
        stop(f"net {net} not in the netlist")
    v = NETS_NL[net].get("i")
    if v is None:
        stop(f"net {net} has no i field")
    return float(v)


def group_i(nets):
    vals = {ni(n) for n in nets}
    check(f"nets {', '.join(nets)} carry one design current in the netlist ({sorted(vals)})", len(vals) == 1)
    return vals.pop()


def grab(path, pattern, what):
    txt = (ROOT / path).read_text()
    m = re.search(pattern, txt)
    if not m:
        stop(f"{path}: no line for {what} (pattern {pattern!r})")
    return m


# ---------------------------------------------------------------- inputs read from the netlist and the owning calcs
# Pack fuses. Rating READ from the netlist value; family Littelfuse 0891 (LPM): fuses_lowprofile.md section 2 (LPM p.1, p.2)
FUSE_REFS = ("F301", "F321", "F401", "F431")
for r in FUSE_REFS:
    check(f"{r} is in the netlist", r in COMP)
    check(f"{r} is the 0891010 family in rules.yaml fuses", str(RULES["fuses"][r]["part"]) == "0891010")
FUSE_A = {float(re.match(r"\s*([0-9.]+) A", COMP[r]["value"]).group(1)) for r in FUSE_REFS}
check(f"F301, F321, F401, F431 have one rating ({FUSE_A})", len(FUSE_A) == 1)
FUSE_A = FUSE_A.pop()
HOLD = 1.10     # 110 %: 360,000 s minimum, no maximum (LPM p.1): the highest current the sheet says it HOLDS
OPEN135 = 1.35  # 135 %: opens in 0.75 to 120 s (LPM p.1)
grab("state/datasheets/fuses_lowprofile.md", r"110 %: 360,000 s / no limit; 135 %: 0\.75 / 120 s", "the 110 % / 135 % rows")


def rerate(t):
    # LPM p.2 [curve]: straight line, 110 % at -40 C, 95 % at 60 C (fuses_lowprofile.md section 2: 'about 93.5 % at 70 C')
    return 1.10 - 0.0015 * (t + 40.0)


check("re-rating line gives 93.5 % at 70 C, as fuses_lowprofile.md section 2 states", abs(rerate(70.0) - 0.935) < 1e-9)
TEMPS = (25.0, 45.0, 70.0)   # bench; ground truth 16.5 box air; thermal.md design-to inside air (section 3.3 PROPOSAL)
FUSE_HOLD = {t: FUSE_A * rerate(t) * HOLD for t in TEMPS}
FUSE_OPEN = {t: FUSE_A * rerate(t) * OPEN135 for t in TEMPS}

# Pack protections: records only (no pack datasheet). A packs: BATA1_P note; wing packs: F401 note (D-018)
PACK_A_PROT = float(grab("state/intent_netlist.yaml", r"pack limit [0-9.]+ A, ([0-9.]+) A polyswitch", "A pack polyswitch").group(1))
WING_PROT = float(re.search(r"Wing LF-H pack ([0-9.]+) A protection", COMP["F401"].get("note", "")).group(1))

# Charger (B01). ICHG pin: R114 READ from the netlist; KICHG 48 / 50 / 52 A kohm (bq25756.md 5.2, SLUSEN5A p.8), 1 % resistor.
r114 = float(re.match(r"([0-9.]+)k", COMP["R114"]["value"]).group(1))
ICHG_PIN = (48.0 / (r114 * 1.01), 50.0 / r114, 52.0 / (r114 * 0.99))
check("Q106 and R115 (the 8 A pin state) are not fitted", COMP["Q106"].get("dnp") is True and COMP["R115"].get("dnp") is True)
ICHG_FW = float(grab("state/calcs/energy_v6.md", r"\| Charge ceiling \| ([0-9.]+) A with the Pi's register writes", "the Pi's charge ceiling").group(1))
ICHG_REG_MAX = 20.0   # A, ICHG_REG range 0.4 to 20 A with 5 mohm RBAT_SNS, POR 20 A (bq25756.md 5.2, p.8, p.39)
IIN_MAX = float(grab("state/calcs/charger_bq25756.md", r"RILIM = 2\.87 k 1% gives [0-9.]+ / [0-9.]+ / ([0-9.]+) A", "input limit max").group(1))
VMP = 36.0            # V, string Vmp, record (pv_config.md section 0: two 100 W panels in series, no panel datasheet)
EFF = 0.95            # ASSUMED converter efficiency at this point (no datasheet curve at 20 A)
VBAT_LO = 12.0        # V, battery for the bound
ICHG_DEFECT = min(ICHG_REG_MAX, IIN_MAX * VMP * EFF / VBAT_LO)   # firmware defect: EN_ICHG_PIN cleared, register high, watchdog kicked

# Starlink switch BTG7016A (B12): starlink_hss.md section 3 (I2t curve 1) and section 2 (OCT with 30.1 k)
SL_FOREVER = float(grab("state/calcs/starlink_hss.md", r"carries at most ([0-9.]+) A for ever", "I2t curve-1 ceiling").group(1))
m = grab("state/calcs/starlink_hss.md", r"trips between \*\*([0-9.]+) A \(hot die, worst part\) and ([0-9.]+) A \(cold die", "OCT window")
SL_OCT = (float(m.group(1)), float(m.group(2)))
m = grab("state/calcs/starlink_hss.md", r"\*\*Chosen RI2t = ([0-9.]+) k 1 % \(curve ([0-9])\)\*\*", "chosen I2t curve")
SL_RI2T, SL_CURVE = m.group(1), int(m.group(2))
check(f"R1205 is the curve-{SL_CURVE} resistor {SL_RI2T}k and R1204 the 30.1k OCT resistor that starlink_hss.md sizes",
      COMP["R1205"]["value"].startswith(SL_RI2T + "k") and COMP["R1204"]["value"].startswith("30.1k"))

# Pi buck TPS56837 (B10): load at which the valley limit starts to act, pi_rail.md (p.5, p.15 of the TI sheet)
m = grab("state/calcs/pi_rail.md", r"\*\*([0-9.]+) A at the least, ([0-9.]+) A at the most\*\*", "Pi buck limit load")
PI_LIM = (float(m.group(1)), float(m.group(2)))
check("R1001 is the 10 k MODE resistor (ILIM-1) that pi_rail.md assumes", COMP["R1001"]["value"].startswith("10k"))
PI_SW_FAULT = float(grab("state/intent_netlist.yaml", r"([0-9.]+) A in a fault\. 26\.0 V = battery TVS clamp", "PI_SW fault peak").group(1))

# AudioMoth switch TPS2553: the AM_VBUS net note gives IOSmax with resistor tolerance
AM_IOS = float(re.search(r"\(([0-9]+) mA\)", NETS_NL["AM_VBUS"]["note"]).group(1)) / 1000.0

# ---------------------------------------------------------------- V6f: the load limiters referred to the bus (section 2 rule)
# Pi buck input at its current limit: P_out at the limit / (efficiency x the lowest bus the UV cut lets the buck run at).
PI_VOUT_MAX = float(grab("state/calcs/pi_rail.md", r"Buck output ([0-9.]+) to ([0-9.]+) V\.", "Pi buck output band").group(2))   # option D, 0.1 % parts
PI_VBUS_MIN = float(grab("state/calcs/pi_uv_cut.md", r"Stop \(falling\): typical \*\*[0-9.]+ V\*\*; spread ([0-9.]+) to ([0-9.]+) V", "buck EN stop spread").group(1))
# Efficiency: tps56837.md section 8 (Figure 7-2, p.21) has 96 % at 12 V / 5 A (+/-1 % read), 97 % at 8 V / 5 A, 95 % at 12 V / 8 A,
# 91 % at 10 mA and 81 % at 1 mA. Nothing at 9.8 A (the curve stops at 8 A) or at 9.4 V. Used: the lowest HEAVY-LOAD figure on file
# (95 % at 8 A) less the 1 % read tolerance = 94 %. The light-load figures (91 / 81 %) describe a 10 mA / 1 mA load and are not used;
# the sensitivity at 81 % is printed in section 2.2.
PI_EFF_8A = float(grab("state/datasheets/tps56837.md", r"VIN = 12 V at 8 A: about ([0-9]+)%", "efficiency at 8 A").group(1)) / 100.0
PI_EFF_LOW = float(grab("state/datasheets/tps56837.md", r"about [0-9]+% at 10 mA, about ([0-9]+)% at 1 mA", "lowest efficiency on file").group(1)) / 100.0
PI_EFF = PI_EFF_8A - 0.01
PI_IN_LIM = PI_LIM[1] * PI_VOUT_MAX / (PI_EFF * PI_VBUS_MIN)
PI_IN_LIM_LOWEFF = PI_LIM[1] * PI_VOUT_MAX / (PI_EFF_LOW * PI_VBUS_MIN)
# Small loads on BAT_BANK / VBAT_SYS / VLOAD: eight 10 k EN feeds (R314, R315, R334, R335, R421, R422, R451, R452) at the 26.0 V clamp = 21 mA,
# R1023 (97.6 k) 0.27 mA, IC supply currents (U501, U601, the eight Dd controllers' cathode pins): ASSUMED 0.05 A for all of them together.
SMALL_LOADS = 0.05
LOAD_SUM = SL_FOREVER + PI_IN_LIM + SMALL_LOADS     # every load at its own limiter at once; AudioMoth is inside the Pi buck (+5V_PI)


def up(x):
    return math.ceil(x * 10.0 - 1e-6) / 10.0

# ---------------------------------------------------------------- section 1: width per net group (design current = netlist i)
GROUPS = [  # label, nets, where the netlist figure comes from
    ("Battery bank and system side of the shunt: BAT_BANK, VBAT_SYS", ["BAT_BANK", "VBAT_SYS"], "netlist i (V6f: every load at its own limiter, section 2.2; V6e 52.2 A, V6d 15 A)"),
    ("Ground", ["GND"], "netlist i (V6f: return of the bank load sum, the largest current it returns, section 2.2; V6e 52.2 A, V6d 15 A)"),
    ("Load bus after the load disconnect: VLOAD, HUB_LD_SRC", ["VLOAD", "HUB_LD_SRC"], "netlist i (V6f: as BAT_BANK, every load at its own limiter; V6e 52.2 A, V6d 12 A)"),
    ("A pack lead, pack + to the fuse: BATA1_P, BATA2_P", ["BATA1_P", "BATA2_P"], "netlist i (V6f: the load sum capped at the fuse's 110 % hold, 25 C, section 2.2; V6e 11.1 A, V6d 7.3 A)"),
    ("A pack nodes behind the fuse: PK_A1, PK_A2", ["PK_A1", "PK_A2"], "netlist i (V6f: pack and charger feeding the loads at once, section 2.2; V6e 19.1 A, V6d 10 A)"),
    ("Dock header to fuse: P1_PORT, P2_PORT", ["P1_PORT", "P2_PORT"], "netlist i (V6f: as BATA1_P; V6e 11.1 A, V6d 7 A)"),
    ("Dock pack nodes: P1_PK, P2_PK", ["P1_PK", "P2_PK"], "netlist i (V6f: as PK_A1; V6e 19.1 A, V6d 7 A)"),
    ("Charger rail to the charge diodes: CHG_BUS", ["CHG_BUS"], "netlist i (8.44 A: the removed 8 A pin state)"),
    ("Charger output: CHG_OUT, CHG_BAT", ["CHG_OUT", "CHG_BAT"], "netlist i (8.44 A)"),
    ("Charger switch nodes: CHG_SW1, CHG_SW2 (rms)", ["CHG_SW1", "CHG_SW2"], "netlist i (8.14 A rms at the 8 A state, srp1265a.md section 8)"),
    ("PV input: PV_CONN_P, PV_POS, PV_NEG, CHG_VIN", ["PV_CONN_P", "PV_POS", "PV_NEG", "CHG_VIN"], "netlist i (input limit maximum 7.32 A, rounded up in V6e)"),
    ("Starlink path: SL_VIN, SL_OUT", ["SL_VIN", "SL_OUT"], f"netlist i = the BTG7016A I2t curve-{SL_CURVE} ceiling it lets through for ever (starlink_hss.md section 3; V6e, was 8.3 A with curve 1)"),
    ("Pi buck switch node: PI_SW (DC at the buck limit)", ["PI_SW"], "netlist i (V6e: 9.8 A DC at the valley-limit edge; 6.27 A normal worst peak, 11.0 A peak in a fault)"),
    ("Pi 5.1 V rail: PI_5V_BUCK, PI_5V_ANODE, +5V_PI", ["PI_5V_BUCK", "PI_5V_ANODE", "+5V_PI"], "netlist i (V6e: the buck limit 9.8 A; was 5 A)"),
    ("AudioMoth USB supply: AM_VBUS", ["AM_VBUS"], "netlist i (IOS maximum)"),
    ("Charger input damper: CHG_VIN_DAMP (DNP)", ["CHG_VIN_DAMP"], "netlist i"),
    ("Small supplies: CHG_REGN, CHG_DRV_SUP", ["CHG_REGN", "CHG_DRV_SUP"], "netlist i"),
    ("The Pi's own 3.3 V (an input): PI_3V3", ["PI_3V3"], "netlist i (0.05 A ASSUMED, critic M10)"),
]
BRANCHES = [  # rows that are a branch of a net, not a net of their own (no `i` field)
    ("Starlink feed, continuous (branch of VLOAD to U1201 VS)", SL_FOREVER, f"the switch's I2t curve-{SL_CURVE} ceiling (as SL_VIN): the VS pad and its copper carry the same current"),
    ("Load bus to Pi buck (branch of VLOAD to U1001)", up(PI_IN_LIM), f"V6f: the buck's limit {PI_LIM[1]:g} A x {PI_VOUT_MAX:g} V / ({PI_EFF * 100:.0f} % x {PI_VBUS_MIN:g} V), rounded up [calc] (section 2.1; was 2.7 A, the 5 A Pi load)"),
]
grouped = {n for _, ns, _ in GROUPS for n in ns}
missing = [n for n, v in NETS_NL.items() if isinstance(v, dict) and v.get("i") is not None and float(v["i"]) > 0.01 and n not in grouped]
check(f"every netlist net with i > 0.01 A has a row (missing: {missing})", not missing)
for gone in ("SP1_OUT", "SP2_OUT", "ENV_3V3", "P1_SH", "P1_SRC", "P2_SH", "P2_SRC", "SL_CD", "SL_SNS", "AON_SW", "+3V3_AON",
             "MCU_DVDD", "BATA1_F", "BATA2_F", "HUB1_RB_SRC", "HUB2_RB_SRC", "PI_TMR_3V3"):
    check(f"removed-block net {gone} is not in the netlist", gone not in NETS_NL)


RHO_CU = 1.72e-8   # ohm m, copper at 20 C (physical constant)
CV_CU = 3.45e6     # J/(m3 K), copper volumetric heat capacity (8.96 g/cm3 x 0.385 J/(g K), physical constants)
I2T_FUSE = float(grab("state/datasheets/fuses_lowprofile.md", r"10 A \(0891010\): typical drop / cold resistance / typical I2t \| [0-9]+ mV / [0-9.]+ mohm / ([0-9]+) A2s", "10 A typical I2t").group(1))


def adiabatic_dt(i2t, width):
    a = width * 1e-3 * 0.035e-3
    return i2t * RHO_CU / (a * a * CV_CU)


def i2t_width(i2t, dt=100.0, layers=1):
    # 1 oz strip width (mm per layer) at which the adiabatic rise of the pulse is dt
    return math.sqrt(i2t * RHO_CU / (dt * CV_CU)) / 0.035e-3 * 1e3 / layers


I2T_W_SIDE = i2t_width(16 * I2T_FUSE, 100.0, 2)   # bank strip, four packs into one bolted short, top + bottom


def w(x):
    return f"{x:.2f} mm" if x < 1 else (f"{x:.1f} mm" if x < 10 else f"{x:.0f} mm")


def how(i):
    return "poured shapes on the top layer, doubled on the bottom layer with via stitching" if i >= 7 else ("pour or wide track on an outer layer" if i >= 2 else "0.3 mm track or wider")


rows = []
for label, nets, src in GROUPS:
    rows.append((label, group_i(nets), src))
for label, i, src in BRANCHES:
    rows.append((label, i, src))

# ---------------------------------------------------------------- section 2: what the sources can deliver
H25, H45, H70 = FUSE_HOLD[25.0], FUSE_HOLD[45.0], FUSE_HOLD[70.0]
BANK_NIGHT = {t: 4 * FUSE_HOLD[t] for t in TEMPS}          # four packs, each held just under its own fuse's holding current
BANK_PACKPROT = 2 * PACK_A_PROT + 2 * WING_PROT
CHG_SHARE = max(ICHG_PIN[2], ICHG_FW)   # V6e: the charger share in a bus fault = the larger of its two DESIGN states (no-firmware pin, Pi register ceiling); the firmware defect is section 2.3 / protection_coordination.md C10
CHG_STATES = [("no firmware (ICHG pin, R114)", ICHG_PIN[2]), ("Pi firmware ceiling (register writes)", ICHG_FW), ("firmware defect (ICHG_REG high, pin disabled)", ICHG_DEFECT)]
BANK_DAY = BANK_NIGHT[25.0] + CHG_SHARE   # V6f: the residual-risk figure (section 2.6), no longer a design current

# V6f design currents by the project's rule (section 2): what the connected sources and loads drive in operation, each load up to its own limiter
GND_DESIGN = max(LOAD_SUM, ICHG_FW, IIN_MAX)   # the largest current any power path returns through GND
PACK_LEAD = {"a": ICHG_FW, "b": min(LOAD_SUM, H25)}                                   # pack + to the fuse: charge in, or the pack alone feeding the loads
PACK_NODE = {"a": ICHG_FW, "b": min(LOAD_SUM, H25), "c": min(LOAD_SUM, H25 + ICHG_FW)}  # behind the fuse: (c) pack through the fuse + charger through Dc, out through Dd
PACK_LEAD_I, PACK_NODE_I = max(PACK_LEAD.values()), max(PACK_NODE.values())
DESIGN_GROUPS = [  # nets whose `i` V6f sets from this rule, and the figure (rounded up to 0.1 A)
    (("BAT_BANK", "VBAT_SYS", "VLOAD", "HUB_LD_SRC"), LOAD_SUM),
    (("GND",), GND_DESIGN),
    (("BATA1_P", "BATA2_P", "P1_PORT", "P2_PORT"), PACK_LEAD_I),
    (("PK_A1", "PK_A2", "P1_PK", "P2_PK"), PACK_NODE_I),
]
for nets, fig in DESIGN_GROUPS:
    check(f"nets {', '.join(nets)} are typed at the section 2.2 figure {fig:.2f} A rounded up ({up(fig):g} A)", all(abs(ni(n) - up(fig)) < 1e-9 for n in nets))

# per net: (deliverable A, case, what bounds it)
DELIV = {
    "BAT_BANK": (LOAD_SUM, "every load at its own limiter at once, bus at the lowest the UV cut allows", "the load limiters (BTG7016A curve 3, TPS56837 valley limit, TPS2553 inside the Pi rail); the sources do not add to it"),
    "VBAT_SYS": (LOAD_SUM, "same", "fed only from BAT_BANK through R501"),
    "GND": (GND_DESIGN, "the largest of the load sum, the charger output and the PV input", "same limiters; the charger's own loop by its regulation"),
    "VLOAD": (LOAD_SUM, "same as BAT_BANK", "same"),
    "HUB_LD_SRC": (LOAD_SUM, "same", "same"),
    "BATA1_P": (PACK_LEAD_I, "the pack alone feeding every load, capped at the fuse's 110 % hold (25 C)", "the loads' limiters; F301 above its hold"),
    "BATA2_P": (PACK_LEAD_I, "same", "F321, same"),
    "PK_A1": (PACK_NODE_I, "(c) pack through F301 and charger through Dc together feeding every load through Dd", "the loads' limiters (the sum is under fuse hold + charger)"),
    "PK_A2": (PACK_NODE_I, "same", "same with F321"),
    "P1_PORT": (PACK_LEAD_I, "the dock pack alone feeding every load, capped at the fuse's hold", "the loads' limiters; F401 above its hold"),
    "P2_PORT": (PACK_LEAD_I, "same", "F431"),
    "P1_PK": (PACK_NODE_I, "(c) as PK_A1 with F401", "the loads' limiters"),
    "P2_PK": (PACK_NODE_I, "same", "same with F431"),
    "CHG_BUS": (ICHG_DEFECT, "firmware defect", "ICHG_REG range and the input limit; with no firmware the pin: see 2.3"),
    "CHG_OUT": (ICHG_DEFECT, "firmware defect", "same"),
    "CHG_BAT": (ICHG_DEFECT, "firmware defect", "same"),
    "PV_CONN_P": (IIN_MAX, "input limit at its maximum", "charger input limit"),
    "PV_POS": (IIN_MAX, "same", "same"), "PV_NEG": (IIN_MAX, "same", "same"), "CHG_VIN": (IIN_MAX, "same", "same"),
    "SL_VIN": (SL_FOREVER, f"dish overload held just under the I2t curve-{SL_CURVE} ceiling, for ever", f"BTG7016A I2t curve {SL_CURVE}; above it the I2t trip (seconds) and the OCT ({SL_OCT[0]:g} to {SL_OCT[1]:g} A, microseconds)"),
    "SL_OUT": (SL_FOREVER, "same", "same"),
    "PI_SW": (PI_LIM[1], "Pi overload held at the edge of the buck's valley limit (DC through the inductor and switch node)", f"TPS56837 valley limit (ILIM-1): load {PI_LIM[0]:g} to {PI_LIM[1]:g} A; peak {PI_SW_FAULT:g} A"),
    "PI_5V_BUCK": (PI_LIM[1], "Pi-side overload held at the edge of the buck's valley limit", f"TPS56837 valley limit: {PI_LIM[0]:g} to {PI_LIM[1]:g} A of load (pi_rail.md)"),
    "PI_5V_ANODE": (PI_LIM[1], "same", "same"),
    "+5V_PI": (PI_LIM[1], "same", "same (the ideal diode does not limit)"),
    "AM_VBUS": (AM_IOS, "AudioMoth short held at the switch's limit", "TPS2553 IOS maximum"),
}
check("fuse holding current at 25 C is above its rating (110 % row x re-rating 1.0)", H25 > FUSE_A)
check("no-firmware charge ceiling read from R114 is 2.0 to 2.5 A", 2.0 < ICHG_PIN[2] < 2.5)
check("BTG7016A continuous ceiling is under its lowest OCT trip (the I2t curve acts below the fast trip)", SL_FOREVER < SL_OCT[0])
check("Pi buck limit window ordered and above the 5 A design load", 5.0 < PI_LIM[0] < PI_LIM[1])

flagged = []
for n, (dv, case, bound) in DELIV.items():
    t = ni(n)
    if t < dv - 1e-9:
        flagged.append((n, t, dv, case, bound))

# ---------------------------------------------------------------- write
L = ["# Trace widths for power nets, 20 C rise, and what each net's sources can deliver\n",
     "Generated by `state/calcs/trace_widths.py`. Do not edit by hand. Formula IPC-2221B (I = k x dT^0.44 x A^0.725). "
     "**The requirement asks for IPC-2152; I do not have its charts, so these are STILL IPC-2221 widths, which are wider (more conservative) for inner layers. The IPC-2152 check is OWED.** "
     "Copper thickness from the board file's stack-up: outer 0.035 mm, inner 0.0152 mm.\n",
     "**Re-run 3 Dec 2026 against netlist V6f.** Every design current below is READ from the `i` field of `state/intent_netlist.yaml`; "
     "fuse ratings from the netlist value fields; the charger pin ceiling from R114; the Pi's charge ceiling from `energy_v6.md`; the BTG7016A levels from `starlink_hss.md` sections 2 and 3; the Pi buck limit and output band from `pi_rail.md`; the lowest running bus from `pi_uv_cut.md`; the buck efficiency from `tps56837.md` section 8. "
     "**No requirement is marked passing.** "
     "**V6f (3 Dec 2026) changes the typing method** (section 2, the project's rule): V6e typed the bank and the pack nodes at what the four fuses let through with a resistive fault on the bus copper (52.2 A / 19.1 A); that treats a sustained fault on the copper itself as a design load. "
     "V6f types every net at what its sources and loads drive in operation, each load up to its own limiter; bolted shorts on the copper are cleared by the fuses and checked by I2t (section 2.5); the high-resistance fault below the fuses' trip is a stated residual risk (section 2.6).\n",
     "**Headline:** BAT_BANK, VBAT_SYS, VLOAD and HUB_LD_SRC are typed "
     f"**{ni('BAT_BANK'):g} A** (V6e 52.2 A, V6d 15 / 12 A): the dish switch at its curve-{SL_CURVE} ceiling {SL_FOREVER:g} A + the Pi buck at its current limit referred to the bus, {PI_IN_LIM:.2f} A + small loads {SMALL_LOADS:g} A. "
     f"Pack nodes {ni('PK_A1'):g} A, pack leads {ni('BATA1_P'):g} A, GND {ni('GND'):g} A. Bank copper at 1 oz: {w(width_mm(ni('BAT_BANK') / 2, 0.035, True))} per side doubled (continuous); the I2t of a four-pack bolted short asks {w(I2T_W_SIDE)} per side (section 2.5). "
     f"**{len(flagged)} power nets are typed below what their sources can deliver** (section 2.4).\n",
     "## 1. Width per net at its netlist design current\n",
     "| Net | Design current (netlist `i`) | Source | Outer 1 oz | Outer 2 oz | Inner 0.0152 mm | How it will be built |", "|---|---|---|---|---|---|---|"]
for name, i, src in rows:
    L.append(f"| {name} | {i:g} A | {src} | {w(width_mm(i, 0.035, True))} | {w(width_mm(i, 0.070, True))} | {w(width_mm(i, 0.0152, False))} | {how(i)} |")
L += ["", "Nets of 0.01 A or less (PI_FORCE, AM_PI_VBUS): 0.3 mm track or wider.", ""]

L += ["## 2. The design current of a net: the project's rule, and what the sources and loads drive\n",
      "### 2.0 The rule (V6f, 3 Dec 2026; set by the owner's session brief, applies to every power net)\n",
      "- **Continuous design current of a net** = the largest current the connected sources and loads can drive through it in operation, including any LOAD overload up to that load's own limiter. "
      f"The limiters: BTG7016A I2t curve {SL_CURVE} ceiling {SL_FOREVER:g} A (`starlink_hss.md` section 3); the Pi buck's current limit referred to its input at the lowest bus voltage the UV cut allows, at the buck's efficiency on file (`pi_rail.md`, `pi_uv_cut.md`, `tps56837.md`); TPS2553 for the AudioMoth (inside the Pi rail); the charger at the Pi register ceiling ({ICHG_FW:g} A) where charge current flows. "
      "For a pack node: the larger of (a) the charge current into it, (b) the load sum it can carry alone, (c) both at once if the topology allows (shown below), capped by what its fuse holds.",
      "- **Bolted shorts and faults on the copper itself** are cleared by the fuses: covered by the I2t check (section 2.5), not by continuous width.",
      f"- **Residual risk (owner exception):** a high-resistance fault on the bank copper between a fuse and a load limiter is not protected below the fuses' trip: up to {BANK_NIGHT[25.0]:.1f} A at night / {BANK_DAY:.1f} A in daylight can flow with no part obliged to open, against copper typed {ni('BAT_BANK'):g} A (section 2.6).\n",
      "### 2.1 The limiters and sources, each referred to the net it feeds\n",
      "| Item | Limiter | Figure used | Source |",
      "|---|---|---|---|",
      f"| Starlink dish (load) | BTG7016A I2t curve {SL_CURVE} ({SL_RI2T} k): the most it carries for ever | **{SL_FOREVER:g} A** on VLOAD | `starlink_hss.md` section 3 (btg7016a-1epw p.55) |",
      f"| Pi 5 (load), AudioMoth inside it | TPS56837 valley limit (ILIM-1): load {PI_LIM[0]:g} to **{PI_LIM[1]:g} A** at the most; output at most {PI_VOUT_MAX:g} V | input = {PI_LIM[1]:g} x {PI_VOUT_MAX:g} / ({PI_EFF:.2f} x {PI_VBUS_MIN:g} V) = **{PI_IN_LIM:.2f} A** on VLOAD | `pi_rail.md` (TPS56837 p.5, p.15; option D band); bus {PI_VBUS_MIN:g} V = the buck EN stop at its worst low (`pi_uv_cut.md`, p.5); efficiency below |",
      f"| AudioMoth (load) | TPS2553 IOS max {AM_IOS:.2f} A | inside the Pi buck's {PI_LIM[1]:g} A (fed from +5V_PI) | AM_VBUS note |",
      f"| Small loads on the bank and load bus | none: EN feeds (8 x 10 k at 26 V = 21 mA), R1023, IC supplies | **{SMALL_LOADS:g} A** ASSUMED | [calc] + ASSUMED |",
      f"| Charger (source) | ICHG at the Pi's register ceiling | **{ICHG_FW:g} A** into one pack node through its Dc pair; {ICHG_PIN[2]:.2f} A with no firmware; firmware defect {ICHG_DEFECT:.1f} A (not a design state, section 2.3) | `energy_v6.md`; bq25756.md p.8, p.39 |",
      f"| Each pack (source) | its own {FUSE_A:g} A 0891010 fuse: 110 % 'holds 100 h minimum' (LPM p.1), re-rated (p.2 [curve]) | caps a pack's share at **{H25:.2f} A** (25 C; {H45:.2f} A at 45 C, {H70:.2f} A at 70 C) | `fuses_lowprofile.md` section 2. Pack protections {PACK_A_PROT:g} / {WING_PROT:g} A are records, NOT ON FILE |",
      "",
      f"- **Buck efficiency, stated plainly:** `tps56837.md` section 8 (Figure 7-2, p.21) has 96 % at 12 V / 5 A (+/-1 % read), 97 % at 8 V / 5 A, {PI_EFF_8A * 100:.0f} % at 12 V / 8 A; the curve stops at 8 A and has no 9.4 V line. **NOT ON FILE at {PI_LIM[1]:g} A and {PI_VBUS_MIN:g} V.** Used: the lowest heavy-load figure on file ({PI_EFF_8A * 100:.0f} % at 8 A) less the 1 % read tolerance = **{PI_EFF * 100:.0f} %**. "
      f"The lowest figure on file at any load is {PI_EFF_LOW * 100:.0f} % (at 1 mA, light-load switching): at that figure the Pi input would be {PI_IN_LIM_LOWEFF:.2f} A and the bank {SL_FOREVER + PI_IN_LIM_LOWEFF + SMALL_LOADS:.1f} A; not used, because it describes a 1 mA load, not a 9.8 A one (owner may rule otherwise).",
      "",
      "### 2.2 Design current per net [calc]\n",
      "| Net(s) | Case | Figure (A) | Typed `i` (A, rounded up) |",
      "|---|---|---|---|",
      f"| BAT_BANK, VBAT_SYS, VLOAD, HUB_LD_SRC | every load at its limiter at once: {SL_FOREVER:g} + {PI_IN_LIM:.2f} + {SMALL_LOADS:g}. The sources do not add: charge current reaches the packs through Dc and the fuses, never through BAT_BANK (JP104 not fitted; the Dd pairs block BAT_BANK to a pack node) | {LOAD_SUM:.2f} | {ni('BAT_BANK'):g} |",
      f"| GND | the largest current a power path returns: max(load sum {LOAD_SUM:.2f}, charger output {ICHG_FW:g}, PV input limit {IIN_MAX}). The charger's input and output returns meet at its own PGND (a layout matter, not a bus current) | {GND_DESIGN:.2f} | {ni('GND'):g} |",
      f"| BATA1_P, BATA2_P, P1_PORT, P2_PORT (pack + to the fuse) | max of (a) charge in, {PACK_LEAD['a']:g}; (b) the pack alone feeding every load, min(load sum {LOAD_SUM:.2f}, fuse hold {H25:.2f}) = {PACK_LEAD['b']:.2f}. (c) does not exist here: charge in and discharge out cannot flow in the lead at once | {PACK_LEAD_I:.2f} | {ni('BATA1_P'):g} |",
      f"| PK_A1, PK_A2, P1_PK, P2_PK (pack node behind the fuse) | max of (a) charge in, {PACK_NODE['a']:g}; (b) the pack alone, {PACK_NODE['b']:.2f}; (c) **both at once**: the loads hold the bus below the charge voltage, the charger sits at its {ICHG_FW:g} A ceiling into this node through Dc, the pack adds the rest through its fuse, and both leave through Dd to the loads: min(load sum {LOAD_SUM:.2f}, fuse hold {H25:.2f} + charger {ICHG_FW:g}) = {PACK_NODE['c']:.2f}. The fuse caps only the pack's share ({LOAD_SUM - ICHG_FW:.2f} A here, under its hold) | {PACK_NODE_I:.2f} | {ni('PK_A1'):g} |",
      "",
      f"- In (b) the load sum ({LOAD_SUM:.2f} A) is above the fuse's hold ({H25:.2f} A): one pack alone cannot be relied on to carry every load at its limiter, the fuse may open between 110 % and 135 %; the pack lead is typed at the hold, as the rule says.",
      "",
      ]
L += [
      "### 2.3 Charger rail: the three states\n",
      "| State | Into CHG_BUS (A) | Into ONE pack (the lowest takes all) | Against CHG_BUS `i` " + f"{ni('CHG_BUS'):g} A |",
      "|---|---|---|---|",
      ]
for lab, ic in CHG_STATES:
    L.append(f"| {lab} | {ic:.2f} | {min(ic, H25):.2f} A (its fuse holds to {H25:.2f} A) | {'inside' if ic <= ni('CHG_BUS') else '**OVER**'} ({ic / ni('CHG_BUS') * 100:.0f} %) |")
L += ["",
      f"- The typed 8.5 A is the removed 8 A pin state (Q106 / R115 not fitted). With no firmware the rail carries at most {ICHG_PIN[2]:.2f} A (NOT VERIFIED); with the Pi's register writes {ICHG_FW:g} A. A firmware defect that clears EN_ICHG_PIN and leaves ICHG_REG high while kicking the watchdog is bounded only by the register range and the input power: {ICHG_DEFECT:.1f} A ({VMP:g} V string Vmp is a record, {EFF} efficiency ASSUMED). Whether it is a design case is an owner question.",
      "",
      "### 2.4 Every net whose typed `i` is below what its sources can deliver\n",
      "| Net | Typed `i` (netlist) | Sources can deliver | Ratio | Case | What bounds it |",
      "|---|---|---|---|---|---|",
      ]
for n, t, dv, case, bound in flagged:
    L.append(f"| {n} | {t:g} A | {dv:.2f} A | **{dv / t:.3f} x: BELOW** | {case} | {bound} |")
L += ["",
      f"**{len(flagged)} nets flagged** (plus CHG_SW1 / CHG_SW2, {ni('CHG_SW1'):g} A rms typed: they carry about the output current in buck mode, so the firmware-defect case puts them over as well; not counted, no rms figure computed here). "
      f"Not flagged: SL_VIN / SL_OUT (typed at the switch's curve-{SL_CURVE} for-ever ceiling {SL_FOREVER:g} A; above it the I2t trip ends the overload in seconds and the OCT at {SL_OCT[0]:g} to {SL_OCT[1]:g} A in microseconds), AM_VBUS (typed at its limit), the small rails.",
      "",
      "### 2.5 Bolted shorts: fuse I2t against the copper typed above [calc]\n",
      "A short that draws far more than a fuse's holding current lasts only until the fuse opens; the copper then sees an energy pulse, not a current. Under the section 2.0 rule this is the check that covers faults on the copper itself. Adiabatic heating of a copper strip (no heat lost in the pulse; conservative): dT = I2t x rho / (A^2 x c_v), "
      f"rho = {RHO_CU * 1e8:.2f}e-8 ohm m and c_v = {CV_CU / 1e6:.2f} J/(cm3 K) (physical constants of copper at 20 C, not part ratings). Fuse I2t = the LPM typical melting I2t, {I2T_FUSE:g} A2s for the 10 A part (LPM p.1: 'average value ... melting time before the arcing occurs'); "
      "the clearing (total) I2t is NOT ON FILE, so the multiple columns say how many times larger it could be before the strip rises 100 K (ASSUMED limit, no laminate figure on file). Copper = the 1 oz outer width of section 1 at the net's typed `i`; one layer, and doubled (top + bottom, as section 1 says every net of 7 A or more is built). "
      "A bank fault fed by all four packs: each fuse lets through its own I2t, so the bank strip sees (4 x I)^2 t = 16 x the single-fuse figure (upper bound: all four melt together).\n",
      "| Net | Typed `i` (A) | Strip (1 oz, per layer) | Let-through I2t (A2s) | dT, one layer (K) | dT, doubled (K) | Multiple for +100 K, doubled | 1 oz width per layer for +100 K, doubled |",
      "|---|---|---|---|---|---|---|---|",
      ] + [f"| {n} | {ni(n):g} | {w(width_mm(ni(n), 0.035, True))} | {k * I2T_FUSE:g} | {adiabatic_dt(k * I2T_FUSE, width_mm(ni(n), 0.035, True)):.0f}{' **(over 100 K)**' if adiabatic_dt(k * I2T_FUSE, width_mm(ni(n), 0.035, True)) > 100 else ''} | {adiabatic_dt(k * I2T_FUSE, 2 * width_mm(ni(n), 0.035, True)):.0f} | {100.0 / adiabatic_dt(k * I2T_FUSE, 2 * width_mm(ni(n), 0.035, True)):.1f} x | {w(i2t_width(k * I2T_FUSE, 100.0, 2))} |"
           for n, k in (("BATA1_P", 1), ("P1_PORT", 1), ("PK_A1", 1), ("P1_PK", 1), ("BAT_BANK", 16), ("VLOAD", 16))] + [
      "",
      f"- **The bank and load bus are the only strips the short sets:** at their continuous width ({w(width_mm(ni('BAT_BANK'), 0.035, True))} on one layer) a four-pack bolted short heats one layer {adiabatic_dt(16 * I2T_FUSE, width_mm(ni('BAT_BANK'), 0.035, True)):.0f} K; built doubled as section 1 says, {adiabatic_dt(16 * I2T_FUSE, 2 * width_mm(ni('BAT_BANK'), 0.035, True)):.0f} K. "
      f"**Bank copper rule (V6f): at least max({w(width_mm(ni('BAT_BANK') / 2, 0.035, True))} continuous, {w(I2T_W_SIDE)} I2t) = {w(max(width_mm(ni('BAT_BANK') / 2, 0.035, True), I2T_W_SIDE))} per side at 1 oz, top and bottom, via-stitched** "
      f"(1 oz single layer: {w(max(width_mm(ni('BAT_BANK'), 0.035, True), i2t_width(16 * I2T_FUSE)))}; 2 oz doubled: {w(max(width_mm(ni('BAT_BANK') / 2, 0.070, True), I2T_W_SIDE / 2))}). The clearing I2t is NOT ON FILE: the margin column is how much larger it may be.",
      "- The pack-side strips (one fuse each) rise little in the pulse; their width is set by the continuous case.",
      "",
      "### 2.6 Residual risk: a resistive fault on the bus copper (not a design load under section 2.0) [calc]\n",
      "Nothing between BAT_BANK and the load limiters limits current: R501 is a 1 mohm sense strip, U601 (LM74502) has no current limit (`lm74502.md` concern 1). A high-resistance fault on BAT_BANK, VBAT_SYS, VLOAD or a bulk capacitor there (before U1201 / U1001) that keeps each source below the point at which its protector is OBLIGED to act is bounded only by the fuses' hold (and by the packs' own protections, NOT ON FILE). V6e typed the copper for it; V6f does not, and states it here.\n",
      "| Case | each of the four packs | Charger | **Into BAT_BANK** | Against the typed `i` (" + f"{ni('BAT_BANK'):g} A) |",
      "|---|---|---|---|---|",
      f"| Pack protections act at their record figures (NOT ON FILE), night | {PACK_A_PROT:g} / {PACK_A_PROT:g} / {WING_PROT:g} / {WING_PROT:g} | 0 | **{BANK_PACKPROT:.1f} A** | {BANK_PACKPROT / ni('BAT_BANK') * 100:.0f} % |",
      ] + [f"| Fault on the bus, night, every pack held under its fuse, {t:.0f} C | {FUSE_HOLD[t]:.2f} | 0 | **{BANK_NIGHT[t]:.1f} A** | {BANK_NIGHT[t] / ni('BAT_BANK') * 100:.0f} % |" for t in (70.0, 45.0, 25.0)] + [
      f"| the same, 25 C, daylight, charger {lab} | {H25:.2f} | {ic:.2f} | **{BANK_NIGHT[25.0] + ic:.1f} A** | {(BANK_NIGHT[25.0] + ic) / ni('BAT_BANK') * 100:.0f} % |" for lab, ic in CHG_STATES] + [
      "",
      f"- **Residual risk, one line (owner exception):** a high-resistance fault on the bank copper between a fuse and a load limiter is not protected below the fuses' trip ({BANK_NIGHT[25.0]:.1f} A at night, {BANK_DAY:.1f} A in daylight, 25 C), and the copper is typed for {ni('BAT_BANK'):g} A; the only cure in hardware is a limiter in the bus (a fuse or eFuse between BAT_BANK and the loads), a new part. **Owner / PRT-020.**",
      "",
      "## 3. What this says",
      f"- **V6f: BAT_BANK, VBAT_SYS, VLOAD and HUB_LD_SRC are typed {ni('BAT_BANK'):g} A, GND {ni('GND'):g} A** (V6e 52.2 A, V6d 15 / 12 A): every load at its own limiter at once (dish {SL_FOREVER:g} A, Pi buck input {PI_IN_LIM:.2f} A, small {SMALL_LOADS:g} A). Bank copper {w(max(width_mm(ni('BAT_BANK') / 2, 0.035, True), I2T_W_SIDE))} per side at 1 oz, doubled (section 2.5); was 18 mm per side at 52.2 A.",
      f"- **Pack-side nets:** BATA*_P and P*_PORT typed {ni('BATA1_P'):g} A (the load sum capped at the fuse's {H25:.2f} A hold); PK_A* and P*_PK typed {ni('PK_A1'):g} A (pack and charger feeding the loads together; V6e 19.1 A).",
      f"- **Pi 5.1 V rail and switch node typed {ni('+5V_PI'):g} A**, the buck's valley-limit maximum ({PI_LIM[0]:g} A at the least): the lowest ILIM setting is already fitted (R1001 10 k, tps56837.md Table 6-1, p.13), so no setting resistor lowers it. Its input on the bus: {PI_IN_LIM:.2f} A at {PI_VBUS_MIN:g} V (efficiency at 9.8 A NOT ON FILE, section 2.1).",
      f"- **Charger rails stay {ni('CHG_BUS'):g} A** (the Pi's register ceiling {ICHG_FW:g} A is inside); the {ICHG_DEFECT:.0f} A firmware-defect case is the one flag left on them (owner: firmware rule or a hardware ceiling).",
      f"- **Residual risk:** the resistive bus fault of section 2.6 ({BANK_NIGHT[25.0]:.1f} / {BANK_DAY:.1f} A) is not protected below the fuses' trip: owner exception.",
      "- **The thin inner layers of the standard 4-layer stack cannot carry any of these:** 7 A needs about " + f"{width_mm(7, 0.0152, False):.0f} mm on an inner layer. High-current nets stay on the outer layers (`layer_count.md`).",
      "- 2 oz outer copper roughly halves every outer width. It is a fab option to price at Gate 1.",
      "- Vias: current per via is not calculated here; it needs the finished-hole plating thickness from JLCPCB's capability page (not on disk). Rule until then: at least one 0.3 mm via per ampere on any layer change of a power net.",
      "",
      "## 4. Requirements touched (none marked passing)",
      "- PRT-020 (coordination: the bus has no limiter of its own; V6f types the copper for the loads at their limiters, covers bolted shorts by I2t and states the resistive-fault residual risk), REL-002 / INT-003 (derating: copper rows are a project rule, not a maker figure), PLC-005 (layer count). INT-005 ('one field-replaceable fuse on the main battery path') does not describe the board: four fuses, no fuse on BAT_BANK; for the owner, not reworded here.",
      "",
      "## 5. Checks the script enforces (it stops and writes nothing if one fails)",
      ]
L += [f"- {t}: {'ok' if ok else 'FAIL'}" for t, ok in CHECKS]
(HERE / "trace_widths.md").write_text("\n".join(L) + "\n")
print(f"V6f load sum {LOAD_SUM:.2f} A (Pi in {PI_IN_LIM:.2f}), pack lead {PACK_LEAD_I:.2f}, pack node {PACK_NODE_I:.2f}, GND {GND_DESIGN:.2f}; residual bank {BANK_NIGHT[25.0]:.1f} A night 25 C ({BANK_NIGHT[70.0]:.1f} A at 70 C), {BANK_DAY:.1f} A daylight, charger at the Pi ceiling; "
      f"charger {ICHG_PIN[2]:.2f} / {ICHG_FW} / {ICHG_DEFECT:.1f} A; flagged {len(flagged)}: {[f[0] for f in flagged]}")
