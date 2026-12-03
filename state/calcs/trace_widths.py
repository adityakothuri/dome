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
Copper thickness: from the board file's stack-up (kicad/dome-a-core/dome-a-core.kicad_pcb):
outer 0.035 mm, inner 0.0152 mm. 2 oz outer (0.070 mm) shown as an option.
"""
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
check("R1205 is the curve-1 resistor 9.76k and R1204 the 30.1k OCT resistor that starlink_hss.md sizes",
      COMP["R1205"]["value"].startswith("9.76k") and COMP["R1204"]["value"].startswith("30.1k"))

# Pi buck TPS56837 (B10): load at which the valley limit starts to act, pi_rail.md (p.5, p.15 of the TI sheet)
m = grab("state/calcs/pi_rail.md", r"\*\*([0-9.]+) A at the least, ([0-9.]+) A at the most\*\*", "Pi buck limit load")
PI_LIM = (float(m.group(1)), float(m.group(2)))
check("R1001 is the 10 k MODE resistor (ILIM-1) that pi_rail.md assumes", COMP["R1001"]["value"].startswith("10k"))
PI_SW_FAULT = float(grab("state/intent_netlist.yaml", r"([0-9.]+) A in a fault\. 26\.0 V = battery TVS clamp", "PI_SW fault peak").group(1))

# AudioMoth switch TPS2553: the AM_VBUS net note gives IOSmax with resistor tolerance
AM_IOS = float(re.search(r"\(([0-9]+) mA\)", NETS_NL["AM_VBUS"]["note"]).group(1)) / 1000.0

# ---------------------------------------------------------------- section 1: width per net group (design current = netlist i)
GROUPS = [  # label, nets, where the netlist figure comes from
    ("Battery bank and system side of the shunt: BAT_BANK, VBAT_SYS", ["BAT_BANK", "VBAT_SYS"], "netlist i ('the figure of the old shared bus', not re-derived)"),
    ("Ground", ["GND"], "netlist i"),
    ("Load bus after the load disconnect: VLOAD, HUB_LD_SRC", ["VLOAD", "HUB_LD_SRC"], "netlist i"),
    ("A pack lead, pack + to the fuse: BATA1_P, BATA2_P", ["BATA1_P", "BATA2_P"], "netlist i: pack limit 7.3 A, 7 A polyswitch (D-015; record, no datasheet)"),
    ("A pack nodes behind the fuse: PK_A1, PK_A2", ["PK_A1", "PK_A2"], "netlist i (fuse rating)"),
    ("Dock header to fuse and dock pack nodes: P1_PORT, P1_PK, P2_PORT, P2_PK", ["P1_PORT", "P1_PK", "P2_PORT", "P2_PK"], "netlist i (wing pack limit 7 A, D-018)"),
    ("Charger rail to the charge diodes: CHG_BUS", ["CHG_BUS"], "netlist i (8.44 A: the removed 8 A pin state)"),
    ("Charger output: CHG_OUT, CHG_BAT", ["CHG_OUT", "CHG_BAT"], "netlist i (8.44 A)"),
    ("Charger switch nodes: CHG_SW1, CHG_SW2 (rms)", ["CHG_SW1", "CHG_SW2"], "netlist i (8.14 A rms at the 8 A state, srp1265a.md section 8)"),
    ("PV input: PV_CONN_P, PV_POS, PV_NEG, CHG_VIN", ["PV_CONN_P", "PV_POS", "PV_NEG", "CHG_VIN"], "netlist i (input limit)"),
    ("Starlink path: SL_VIN, SL_OUT", ["SL_VIN", "SL_OUT"], "netlist i = the BTG7016A I2t curve-1 ceiling it lets through for ever (starlink_hss.md section 3)"),
    ("Pi buck switch node: PI_SW (peak)", ["PI_SW"], "netlist i (6.27 A normal worst peak; 11.0 A in a fault)"),
    ("Pi 5.1 V rail: PI_5V_BUCK, PI_5V_ANODE, +5V_PI", ["PI_5V_BUCK", "PI_5V_ANODE", "+5V_PI"], "netlist i"),
    ("AudioMoth USB supply: AM_VBUS", ["AM_VBUS"], "netlist i (IOS maximum)"),
    ("Charger input damper: CHG_VIN_DAMP (DNP)", ["CHG_VIN_DAMP"], "netlist i"),
    ("Small supplies: CHG_REGN, CHG_DRV_SUP", ["CHG_REGN", "CHG_DRV_SUP"], "netlist i"),
    ("The Pi's own 3.3 V (an input): PI_3V3", ["PI_3V3"], "netlist i (0.05 A ASSUMED, critic M10)"),
]
BRANCHES = [  # rows that are a branch of a net, not a net of their own (no `i` field)
    ("Starlink feed, continuous (branch of VLOAD to U1201 VS)", SL_FOREVER, "the switch's I2t ceiling (as SL_VIN): the VS pad and its copper carry the same current"),
    ("Load bus to Pi buck (branch of VLOAD to U1001)", 2.7, "25.5 W / 0.94 / 10.5 V, rounded up [calc] (previous issue; pi_rail.md section 11 load)"),
]
grouped = {n for _, ns, _ in GROUPS for n in ns}
missing = [n for n, v in NETS_NL.items() if isinstance(v, dict) and v.get("i") is not None and float(v["i"]) > 0.01 and n not in grouped]
check(f"every netlist net with i > 0.01 A has a row (missing: {missing})", not missing)
for gone in ("SP1_OUT", "SP2_OUT", "ENV_3V3", "P1_SH", "P1_SRC", "P2_SH", "P2_SRC", "SL_CD", "SL_SNS", "AON_SW", "+3V3_AON",
             "MCU_DVDD", "BATA1_F", "BATA2_F", "HUB1_RB_SRC", "HUB2_RB_SRC", "PI_TMR_3V3"):
    check(f"removed-block net {gone} is not in the netlist", gone not in NETS_NL)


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
CHG_STATES = [("no firmware (ICHG pin, R114)", ICHG_PIN[2]), ("Pi firmware ceiling (register writes)", ICHG_FW), ("firmware defect (ICHG_REG high, pin disabled)", ICHG_DEFECT)]
BANK_DAY = BANK_NIGHT[25.0] + ICHG_PIN[2]

# per net: (deliverable A, case, what bounds it)
DELIV = {
    "BAT_BANK": (BANK_DAY, "fault on the bus, daylight, no firmware, 25 C", "nothing on BAT_BANK itself: four pack fuses held at 110 % + the charger through a Dc / Dd pair"),
    "VBAT_SYS": (BANK_DAY, "same", "fed only from BAT_BANK through R501, a 1 mohm sense strip, not a protector"),
    "GND": (BANK_DAY, "same", "return of the same current"),
    "VLOAD": (BANK_DAY, "fault on VLOAD before a load limiter", "U601 (LM74502) has no current limit (lm74502.md concern 1)"),
    "HUB_LD_SRC": (BANK_DAY, "same", "same"),
    "BATA1_P": (H25, "pack or bus fault, F301 not obliged to open", "F301 holds 110 % for 100 h; only the pack's own protection (7 A, NOT ON FILE) is below"),
    "BATA2_P": (H25, "same", "F321, same"),
    "PK_A1": (H25 + ICHG_PIN[2], "bus fault in daylight: pack share through F301 plus the charger entering through Dc and leaving through Dd", "F301 for the pack share; nothing for the charger share"),
    "PK_A2": (H25 + ICHG_PIN[2], "same", "same with F321"),
    "P1_PORT": (H25, "dock pack or bus fault, F401 not obliged to open", "F401 holds 110 %; the wing pack's own protection (7 A, record) is below"),
    "P2_PORT": (H25, "same", "F431"),
    "P1_PK": (H25 + ICHG_PIN[2], "bus fault in daylight: dock share through F401 plus the charger through Dc / Dd", "F401 for the dock share; nothing for the charger share"),
    "P2_PK": (H25 + ICHG_PIN[2], "same", "same with F431"),
    "CHG_BUS": (ICHG_DEFECT, "firmware defect", "ICHG_REG range and the input limit; with no firmware the pin: see 2.3"),
    "CHG_OUT": (ICHG_DEFECT, "firmware defect", "same"),
    "CHG_BAT": (ICHG_DEFECT, "firmware defect", "same"),
    "PV_CONN_P": (IIN_MAX, "input limit at its maximum", "charger input limit"),
    "PV_POS": (IIN_MAX, "same", "same"), "PV_NEG": (IIN_MAX, "same", "same"), "CHG_VIN": (IIN_MAX, "same", "same"),
    "SL_VIN": (SL_FOREVER, "dish overload held just under the I2t curve-1 ceiling, for ever", f"BTG7016A I2t curve 1; above it the I2t trip (seconds) and the OCT ({SL_OCT[0]:g} to {SL_OCT[1]:g} A, microseconds)"),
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
     "**Re-run 2 Dec 2026 against netlist V6d** (D-029 / D-030 cuts; recovery timer removed). Every design current below is READ from the `i` field of `state/intent_netlist.yaml`; "
     "fuse ratings from the netlist value fields; the charger pin ceiling from R114; the Pi's charge ceiling from `energy_v6.md`; the BTG7016A levels from `starlink_hss.md` sections 2 and 3; the Pi buck limit from `pi_rail.md`. "
     "Removed since the previous issue: the port-switch, LM74910 breaker, always-on, MCU, A-stage (BATA*_F, HUB*_RB_SRC) rows (their nets are gone; the script stops if they come back without a row). "
     "**No requirement is marked passing. The typed `i` fields are not changed here (block files are not this calc's).**\n",
     "**Headline:** the worst simultaneous current into BAT_BANK that no protector on the board is obliged to stop is "
     f"**{BANK_NIGHT[25.0]:.1f} A at night and {BANK_DAY:.1f} A in daylight** (four 10 A fuses at their 110 % holding current, plus the charger with no firmware), against the 15 A the bank is typed and sized for. "
     f"**{len(flagged)} power nets are typed below what their sources can deliver** (section 2.4).\n",
     "## 1. Width per net at its netlist design current\n",
     "| Net | Design current (netlist `i`) | Source | Outer 1 oz | Outer 2 oz | Inner 0.0152 mm | How it will be built |", "|---|---|---|---|---|---|---|"]
for name, i, src in rows:
    L.append(f"| {name} | {i:g} A | {src} | {w(width_mm(i, 0.035, True))} | {w(width_mm(i, 0.070, True))} | {w(width_mm(i, 0.0152, False))} | {how(i)} |")
L += ["", "Nets of 0.01 A or less (PI_FORCE, AM_PI_VBUS): 0.3 mm track or wider.", ""]

L += ["## 2. What the sources can deliver, and the worst simultaneous current into BAT_BANK\n",
      "BAT_BANK is fed by four sources (A1, A2, dock 1, dock 2), each through its own 10 A fuse and pair of discharge ideal diodes, and in daylight by the charger through a pack node (CHG_BUS -> Dc -> pack node -> Dd -> BAT_BANK). "
      "Nothing between BAT_BANK and the load limiters limits current: R501 is a 1 mohm sense strip, U601 (LM74502) has no current limit (`lm74502.md` concern 1). "
      "So a fault on BAT_BANK, VBAT_SYS, VLOAD or a bulk capacitor there (before U1201 / U1001) is bounded only by what limits each source. "
      "'Held just under' = a resistive fault that keeps each source below the point at which its protector is OBLIGED to act; that is the current the copper must carry without any part being required to open.\n",
      "### 2.1 Each source and what bounds it\n",
      "| Source | Bounded by | Current it can hold with no protector obliged to act | Above that | Status of the figure |",
      "|---|---|---|---|---|",
      f"| Pack A1 (J301), A2 (J321), dock 1 (J401), dock 2 (J431), each | its own {FUSE_A:g} A Littelfuse 0891010 (F301, F321, F401, F431): 110 % row 'holds 100 h minimum', re-rated (LPM p.1, p.2 [curve]) | **{H25:.2f} A at 25 C**, {H45:.2f} A at 45 C, {H70:.2f} A at 70 C | opens in 0.75 to 120 s from {FUSE_OPEN[25.0]:.1f} A (25 C) / {FUSE_OPEN[70.0]:.1f} A (70 C); between 110 % and 135 % nothing is promised | fuse: datasheet. Pack protections {PACK_A_PROT:g} A (A, D-015) and {WING_PROT:g} A (wing, D-018) are records: **thresholds and timing NOT ON FILE** |",
      f"| Charger through a pack node (daylight) | ICHG pin with no firmware; the Pi's register ceiling; ICHG_REG | **{ICHG_PIN[2]:.2f} A** no firmware (R114 = {r114:g} k; NOT VERIFIED: KICHG not specified at this value); {ICHG_FW:g} A with the Pi's writes (`energy_v6.md`); **{ICHG_DEFECT:.1f} A** firmware defect | the charger has no output protection that acts below its regulation current | defect bound = min(ICHG_REG maximum {ICHG_REG_MAX:g} A, p.8 / p.39; input limit {IIN_MAX} A x Vmp {VMP:g} V (record) x {EFF} (ASSUMED) / {VBAT_LO:g} V) |",
      "",
      "### 2.2 Worst simultaneous current into BAT_BANK [calc]\n",
      "| Case | each of the four packs | Charger | **BAT_BANK / VBAT_SYS / GND** | Against the netlist `i` (" + f"{ni('BAT_BANK'):g} A) |",
      "|---|---|---|---|---|",
      f"| Pack protections act at their record figures (NOT ON FILE), night | {PACK_A_PROT:g} / {PACK_A_PROT:g} / {WING_PROT:g} / {WING_PROT:g} | 0 | **{BANK_PACKPROT:.1f} A** | **OVER ({BANK_PACKPROT / ni('BAT_BANK') * 100:.0f} %)** |",
      ]
for t in (70.0, 45.0, 25.0):
    L.append(f"| Fault on the bus, night, every pack held under its fuse, {t:.0f} C | {FUSE_HOLD[t]:.2f} | 0 | **{BANK_NIGHT[t]:.1f} A** | **OVER ({BANK_NIGHT[t] / ni('BAT_BANK') * 100:.0f} %)** |")
for lab, ic in CHG_STATES:
    L.append(f"| the same, 25 C, daylight, charger {lab} | {H25:.2f} | {ic:.2f} | **{BANK_NIGHT[25.0] + ic:.1f} A** | **OVER ({(BANK_NIGHT[25.0] + ic) / ni('BAT_BANK') * 100:.0f} %)** |")
L += ["",
      f"- **Stated plainly: the worst simultaneous current into BAT_BANK that no protector on the board is obliged to stop is {BANK_NIGHT[25.0]:.1f} A at night and {BANK_DAY:.1f} A in daylight with no firmware ({BANK_NIGHT[70.0]:.1f} A at night in 70 C box air).** "
      f"It is {BANK_NIGHT[25.0] / ni('BAT_BANK'):.1f} times the 15 A the net is typed and sized for. With the Pi's charge ceiling it is {BANK_NIGHT[25.0] + ICHG_FW:.1f} A; with a charger firmware defect {BANK_NIGHT[25.0] + ICHG_DEFECT:.1f} A.",
      f"- **What limits it:** the four pack protections and polyswitches (thresholds and times NOT ON FILE); the four fuses (0.75 to 120 s at 135 % = {FUSE_OPEN[25.0]:.1f} A each cold, nothing promised between {H25:.1f} and {FUSE_OPEN[25.0]:.1f} A). Nothing on BAT_BANK, VBAT_SYS or VLOAD itself. The charger share has no limiter below its regulation current. "
      "V6 removed the two dock port trips that used to bound the dock share in microseconds: the dock share is now bounded by its fuse, as the A packs are.",
      f"- **Only if every pack's own protection holds it at its record figure** is the bank bounded at {BANK_PACKPROT:.0f} A at night: still {BANK_PACKPROT / ni('BAT_BANK') * 100:.0f} % of the typed 15 A.",
      f"- For a hard short the copper sees the fuse I2t (102 A2s typical per fuse, LPM p.1), not a continuous current. **Whether the bank copper is sized for {BANK_NIGHT[25.0]:.0f} A continuous or for a stated fault duration is a decision, not a calculation: open, for the owner / PRT-020.**",
      f"- Copper for {BANK_NIGHT[25.0]:.0f} A by this formula: {w(width_mm(BANK_NIGHT[25.0], 0.035, True))} on one outer 1 oz layer, {w(width_mm(BANK_NIGHT[25.0] / 2, 0.035, True))} on each of top and bottom; 2 oz: {w(width_mm(BANK_NIGHT[25.0] / 2, 0.070, True))} each. For {BANK_PACKPROT:.0f} A: {w(width_mm(BANK_PACKPROT / 2, 0.035, True))} each side at 1 oz.",
      "",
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
      f"The PV rows are under by the rounding of {IIN_MAX} A to 7.3 A only. Not flagged: SL_VIN / SL_OUT (typed at the switch's for-ever ceiling {SL_FOREVER:g} A; above it the I2t trip ends the overload in seconds and the OCT at {SL_OCT[0]:g} to {SL_OCT[1]:g} A in microseconds), AM_VBUS (typed at its limit), the small rails.",
      "",
      "## 3. What this says",
      f"- **BAT_BANK, VBAT_SYS, VLOAD, HUB_LD_SRC and GND are typed at the old one-bus figure and are below their sources by about 3 times** ({BANK_NIGHT[25.0]:.0f} A held without any obliged protector; {BANK_PACKPROT:.0f} A even if every pack protection acts at its record figure). The copper for {BANK_NIGHT[25.0]:.0f} A is {w(width_mm(BANK_NIGHT[25.0] / 2, 0.035, True))} per side at 1 oz ({w(width_mm(BANK_NIGHT[25.0] / 2, 0.070, True))} at 2 oz): not shown to fit (no layout). The alternative is a limiter in the bus (a fuse between BAT_BANK and the loads) so that the copper is sized by it. **Owner / PRT-020 decision; nothing changed here.**",
      f"- **Every pack-side net (BATA*_P, PK_A*, P*_PORT, P*_PK) is typed below its own fuse's holding current** ({H25:.2f} A at 25 C). PK_A* and P*_PK also carry the charger share in a bus fault: {H25 + ICHG_PIN[2]:.1f} A. The dock nets are typed at the wing pack's 7 A; with the port switches gone the F401 / F431 fuse is what bounds them.",
      f"- **The Pi 5.1 V rail is typed at 5 A, but the buck delivers up to {PI_LIM[1]:g} A before its valley limit acts** ({PI_LIM[0]:g} A at the least): PI_5V_BUCK, PI_5V_ANODE and +5V_PI copper (and PI_SW) must carry {PI_LIM[1]:g} A for as long as an overload lasts, or the rail needs a lower limit.",
      "- **The thin inner layers of the standard 4-layer stack cannot carry any of these:** 7 A needs about " + f"{width_mm(7, 0.0152, False):.0f} mm on an inner layer. High-current nets stay on the outer layers (`layer_count.md`).",
      "- 2 oz outer copper roughly halves every outer width. It is a fab option to price at Gate 1.",
      "- Vias: current per via is not calculated here; it needs the finished-hole plating thickness from JLCPCB's capability page (not on disk). Rule until then: at least one 0.3 mm via per ampere on any layer change of a power net.",
      "",
      "## 4. Requirements touched (none marked passing)",
      "- PRT-020 (coordination: the bus has no limiter of its own; the typed currents are below the sources), REL-002 / INT-003 (derating: copper rows are a project rule, not a maker figure), PLC-005 (layer count). INT-005 ('one field-replaceable fuse on the main battery path') does not describe the board: four fuses, no fuse on BAT_BANK; for the owner, not reworded here.",
      "",
      "## 5. Checks the script enforces (it stops and writes nothing if one fails)",
      ]
L += [f"- {t}: {'ok' if ok else 'FAIL'}" for t, ok in CHECKS]
(HERE / "trace_widths.md").write_text("\n".join(L) + "\n")
print(f"bank {BANK_NIGHT[25.0]:.1f} A night 25 C ({BANK_NIGHT[70.0]:.1f} A at 70 C), {BANK_DAY:.1f} A daylight no firmware; "
      f"charger {ICHG_PIN[2]:.2f} / {ICHG_FW} / {ICHG_DEFECT:.1f} A; flagged {len(flagged)}: {[f[0] for f in flagged]}")
