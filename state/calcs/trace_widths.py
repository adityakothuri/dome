#!/usr/bin/env python3
"""Trace width for every power net at 20 C rise, and what each net's sources can deliver. Writes trace_widths.md.

Formula: IPC-2221B, I = k * dT^0.44 * A^0.725 (A in mil^2; k = 0.048 outer, 0.024 inner).
The requirement names IPC-2152. I do not have the IPC-2152 charts (paid standard), so this file STILL uses
the older IPC-2221 formula, which is the more conservative of the two for inner layers and for
boards with copper planes. Stated in the .md; the IPC-2152 chart check is OWED (open item).

Revision 2 Dec 2026 (V5 re-run, netlist 9fdb0a2 = pack isolation V4 + a3):
- every design current is READ from state/intent_netlist.yaml (the `i` field of each net); no typed copy;
- rows for the V4 / a3 nets CHG_BUS, PK_A1, PK_A2, P1_PK, P2_PK, BATA1_* / BATA2_*, HUB1/2_RB_SRC;
- rows for the removed blocks B13 (SP1/SP2_OUT) and B16 (ENV_3V3) are gone (D-028 item 3d);
- new section: what each net's SOURCES can deliver (fuse holding current, port trips, charger states), the worst
  simultaneous current into BAT_BANK from its four sources, and every net whose typed `i` is below it.
The port trip window is READ from port_switch.md section 3; the load-side cases N1 / F1 are READ from
protection_coordination.md section 2.2 (those rows contain no part changed by V4: dish, Pi, AudioMoth, always-on).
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


# ---------------------------------------------------------------- inputs read from other files
# Port trip window, port_switch.md section 3 (table "Direction | Nominal | Min | Max")
PORT_MD = (HERE / "port_switch.md").read_text()


def port_row(label):
    m = re.search(r"\| " + re.escape(label) + r" \| ([0-9.]+) A \| ([0-9.]+) A \| ([0-9.]+) A \|", PORT_MD)
    if not m:
        stop(f"port_switch.md has no trip row '{label}'")
    typ, mn, mx = map(float, m.groups())
    return mn, typ, mx


TRIP_CHG = port_row("Bus to pack (charge)")       # A min / typ / max
TRIP_DIS = port_row("Pack to bus (discharge)")

# Load-side cases, protection_coordination.md section 2.2 (pack A alone; loads at 12.0 V)
PC_MD = (HERE / "protection_coordination.md").read_text()


def pc_case(cid):
    m = re.search(r"\n\| " + cid + r" \| [^|]*\| ([0-9.]+) \| [^|]*\| \*\*([0-9.]+)\*\* \|", PC_MD)
    if not m:
        stop(f"protection_coordination.md has no case row {cid}")
    return float(m.group(2))


N1 = pc_case("N1")    # design maximum: dish 60 W at 12.0 V, Pi 5 A, AudioMoth limit, always-on
F1 = pc_case("F1")    # dish branch held just under the breaker MAXIMUM, other loads at N1

# Fuses F301 / F321: rating read from the netlist value field; behaviour from Littelfuse LPM sheet
# (refs/datasheets/littelfuse_lpmini_0891.pdf p.1 opening table, p.2 re-rating curve, through
# state/datasheets/fuses_lowprofile.md section 2 lines 38 to 42).
FUSE_REFS = ("F301", "F321")
for r in FUSE_REFS:
    check(f"{r} is in the netlist", r in COMP)
FUSE_A = {float(re.match(r"\s*([0-9.]+) A", COMP[r]["value"]).group(1)) for r in FUSE_REFS}
check(f"F301 and F321 have one rating ({FUSE_A})", len(FUSE_A) == 1)
FUSE_A = FUSE_A.pop()
HOLD = 1.10     # 110 %: 360,000 s minimum, no maximum (LPM p.1): the highest current the sheet says it HOLDS
OPEN135 = 1.35  # 135 %: opens in 0.75 to 120 s (LPM p.1)


def rerate(t):
    # LPM p.2 [curve]: straight line, 110 % at -40 C, 95 % at 60 C (fuses_lowprofile.md section 2)
    return 1.10 - 0.0015 * (t + 40.0)


FUSE_HOLD = {t: FUSE_A * rerate(t) * HOLD for t in (25.0, 45.0)}
FUSE_OPEN = {t: FUSE_A * rerate(t) * OPEN135 for t in (25.0, 45.0)}

# Pack protection: record only (DECISIONS D-015 / D-018, no LF-H datasheet on file): READ from the BATA1_P note
m = re.search(r"([0-9.]+) A polyswitch", NETS_NL["BATA1_P"].get("note", ""))
check("BATA1_P note states the pack polyswitch figure", m is not None)
PACK_PROT = float(m.group(1))   # A, UNVERIFIED (no pack datasheet)

# Charger (B01). ICHG pin: R114 READ from the netlist; KICHG 48 / 50 / 52 A kohm (bq25756.md 5.2, SLUSEN5A p.8),
# 1 % resistor. KICHG is specified at 10 k, 5 k, 3.33 k only: at this value the figure is NOT VERIFIED (a3 4.4).
r114 = float(re.match(r"([0-9.]+)k", COMP["R114"]["value"]).group(1))
ICHG_PIN = (48.0 / (r114 * 1.01), 50.0 / r114, 52.0 / (r114 * 0.99))
check("Q106 and R115 (the 8 A state) are not fitted", COMP["Q106"].get("dnp") is True and COMP["R115"].get("dnp") is True)
ICHG_FW = 6.75        # A, firmware ceiling of the per-pack loop (pack_isolation_a3.md 4.3 item 4): PROPOSAL, firmware rule
ICHG_REG_MAX = 20.0   # A, ICHG_REG range 0.4 to 20 A with 5 mohm RBAT_SNS, POR 20 A (bq25756.md 5.2, p.8, p.39)
IIN_MAX = 7.32        # A, input limit maximum, RILIM 2.87 k (charger_bq25756.md section 3, line 58)
VMP = 36.0            # V, string Vmp, record (pv_config.md section 0: two 100 W panels in series, no panel datasheet)
EFF = 0.95            # ASSUMED converter efficiency at this point (no datasheet curve at 20 A)
VBAT_LO = 12.0        # V, battery for the bound
ICHG_DEFECT = min(ICHG_REG_MAX, IIN_MAX * VMP * EFF / VBAT_LO)   # firmware defect: EN_ICHG_PIN cleared, register high, watchdog kicked

# ---------------------------------------------------------------- section 1: width per net group (design current = netlist i)
GROUPS = [  # label, nets, where the netlist figure comes from (the net note), V4 / a3?
    ("Battery bank and system side of the shunt: BAT_BANK, VBAT_SYS", ["BAT_BANK", "VBAT_SYS"], "netlist i; `_shared.yaml` says 'the figure of the old shared bus, NOT re-derived for V4'", True),
    ("Ground", ["GND"], "netlist i", True),
    ("Load bus after the load disconnect: VLOAD, HUB_LD_SRC", ["VLOAD", "HUB_LD_SRC"], "netlist i (VLOAD note: not re-derived for the Starlink let-through)", False),
    ("A pack lead, pack + to the fuse: BATA1_P, BATA2_P", ["BATA1_P", "BATA2_P"], "netlist i: pack limit 7.3 A, 7 A polyswitch (D-015; record, no datasheet)", True),
    ("A pack after the fuse and inside the stage: BATA1_F, BATA2_F, HUB1_RB_SRC, HUB2_RB_SRC", ["BATA1_F", "BATA2_F", "HUB1_RB_SRC", "HUB2_RB_SRC"], "netlist i (fuse rating)", True),
    ("A pack nodes behind the stage: PK_A1, PK_A2", ["PK_A1", "PK_A2"], "netlist i", True),
    ("Dock pack nodes: P1_PK, P2_PK", ["P1_PK", "P2_PK"], "netlist i (wing pack limit, D-018)", True),
    ("Dock ports: P1 / P2 _PORT, _SH, _SRC", ["P1_PORT", "P1_SH", "P1_SRC", "P2_PORT", "P2_SH", "P2_SRC"], "netlist i (wing pack limit 7 A, D-018; trip 10.72 A max in the P1_SH note)", True),
    ("Charger rail to the charge diodes: CHG_BUS", ["CHG_BUS"], "netlist i (8.44 A: the removed 8 A state, see section 2)", True),
    ("Charger output: CHG_OUT, CHG_BAT", ["CHG_OUT", "CHG_BAT"], "netlist i (8.44 A: the removed 8 A state)", False),
    ("Charger switch nodes: CHG_SW1, CHG_SW2 (rms)", ["CHG_SW1", "CHG_SW2"], "netlist i (8.14 A rms at the 8 A state, srp1265a.md section 8)", False),
    ("PV input: PV_CONN_P, PV_POS, PV_NEG, CHG_VIN", ["PV_CONN_P", "PV_POS", "PV_NEG", "CHG_VIN"], "netlist i (input limit)", False),
    ("Starlink path, breaker maximum: SL_CD, SL_SNS, SL_VIN, SL_OUT", ["SL_CD", "SL_SNS", "SL_VIN", "SL_OUT"], "netlist i = breaker maximum 10.4 A (starlink_direct.md 3.2; 11.30 A with the scaling spread, protection_coordination.md)", False),
    ("Pi buck switch node: PI_SW (peak)", ["PI_SW"], "netlist i (6.27 A normal worst peak; 11.0 A in a fault)", False),
    ("Pi 5.1 V rail: PI_5V_BUCK, PI_5V_ANODE, +5V_PI", ["PI_5V_BUCK", "PI_5V_ANODE", "+5V_PI"], "netlist i", False),
    ("AudioMoth USB supply: AM_VBUS", ["AM_VBUS"], "netlist i (IOS maximum)", False),
    ("Always-on regulator switch node: AON_SW", ["AON_SW"], "netlist i (IC rating)", False),
    ("Charger input damper: CHG_VIN_DAMP (DNP)", ["CHG_VIN_DAMP"], "netlist i", False),
    ("MCU core: MCU_DVDD, MCU_VREG_LX", ["MCU_DVDD", "MCU_VREG_LX"], "netlist i (regulator maximum)", False),
    ("Always-on 3.3 V: +3V3_AON, AON_3V3_REG", ["+3V3_AON", "AON_3V3_REG"], "netlist i (ASSUMED peak)", False),
    ("Small supplies: CHG_REGN, CHG_DRV_SUP, AON_VIN, AON_PV_K", ["CHG_REGN", "CHG_DRV_SUP", "AON_VIN", "AON_PV_K"], "netlist i", False),
]
BRANCHES = [  # rows that are a branch of a net, not a net of their own (no `i` field)
    ("Starlink path, continuous (branch of VLOAD to U1201)", 5.0, "5.00 A continuous design load, 60 W at 12.0 V (calcs/starlink_direct.md 3.2)"),
    ("Load bus to Pi buck (branch of VLOAD to U1001)", 2.7, "25.5 W / 0.94 / 10.5 V, rounded up [calc]"),
]
# every net with an i field above 10 mA must be in a group (so a new power net cannot be missed)
grouped = {n for _, ns, _, _ in GROUPS for n in ns}
missing = [n for n, v in NETS_NL.items() if isinstance(v, dict) and v.get("i") not in (None,) and float(v["i"]) > 0.01 and n not in grouped]
check(f"every netlist net with i > 0.01 A has a row (missing: {missing})", not missing)
for gone in ("SP1_OUT", "SP2_OUT", "ENV_3V3"):
    check(f"removed-block net {gone} is not in the netlist", gone not in NETS_NL)


def w(x):
    return f"{x:.2f} mm" if x < 1 else (f"{x:.1f} mm" if x < 10 else f"{x:.0f} mm")


def how(i):
    return "poured shapes on the top layer, doubled on the bottom layer with via stitching" if i >= 7 else ("pour or wide track on an outer layer" if i >= 2 else "0.3 mm track or wider")


rows = []
for label, nets, src, v4 in GROUPS:
    i = group_i(nets)
    rows.append((label + (" **(V4 / a3)**" if v4 else ""), i, src))
for label, i, src in BRANCHES:
    rows.append((label, i, src))

# ---------------------------------------------------------------- section 2: what the sources can deliver
A_HOLD25, A_HOLD45 = FUSE_HOLD[25.0], FUSE_HOLD[45.0]
DOCK_DIS, DOCK_CHG = TRIP_DIS[2], TRIP_CHG[2]
# BAT_BANK: four sources, each held just under the protector that bounds it (no protector obliged to act)
BANK_NIGHT25 = 2 * A_HOLD25 + 2 * DOCK_DIS
BANK_NIGHT45 = 2 * A_HOLD45 + 2 * DOCK_DIS
BANK_PACKPROT = 4 * PACK_PROT
CHG_STATES = [("no firmware (ICHG pin, 22.6 k)", ICHG_PIN[2]), ("firmware rule ceiling (a3 4.3)", ICHG_FW), ("firmware defect (ICHG_REG high, pin disabled)", ICHG_DEFECT)]

# per net: (deliverable A, case class, what bounds it)
DELIV = {
    "BAT_BANK": (BANK_NIGHT25 + ICHG_PIN[2], "single fault on the bus, daylight, no firmware", "nothing on BAT_BANK itself: sum of F301 / F321 holding (110 %) + both port trips (max, pack to bus) + charger through a Dc / Dd pair"),
    "VBAT_SYS": (BANK_NIGHT25 + ICHG_PIN[2], "same", "fed only from BAT_BANK through R501; R501 is a sense part, not a protector"),
    "GND": (BANK_NIGHT25 + ICHG_PIN[2], "same", "return of the same current"),
    "VLOAD": (BANK_NIGHT25 + ICHG_PIN[2], "single fault on VLOAD before a load limiter", "U601 has no current limit (lm74502.md concern 1)"),
    "HUB_LD_SRC": (BANK_NIGHT25 + ICHG_PIN[2], "same", "same"),
    "BATA1_P": (A_HOLD25, "pack fault or bus fault, F301 not obliged to open", "F301 holds 110 % for 100 h; only the pack's own protection (7 A, NOT ON FILE) is below"),
    "BATA2_P": (A_HOLD25, "same", "F321, same"),
    "BATA1_F": (A_HOLD25, "same", "F301 holding current"),
    "BATA2_F": (A_HOLD25, "same", "F321 holding current"),
    "HUB1_RB_SRC": (A_HOLD25, "same", "F301 holding current"),
    "HUB2_RB_SRC": (A_HOLD25, "same", "F321 holding current"),
    "PK_A1": (A_HOLD25 + ICHG_PIN[2], "bus fault in daylight: pack discharge through F301 plus the charger entering through Dc and leaving through Dd", "F301 for the pack share; nothing for the charger share"),
    "PK_A2": (A_HOLD25 + ICHG_PIN[2], "same", "same with F321"),
    "P1_PK": (DOCK_DIS + ICHG_PIN[2], "bus fault in daylight: dock discharge held under the trip plus the charger through Dc / Dd", "port trip for the dock share; nothing for the charger share"),
    "P2_PK": (DOCK_DIS + ICHG_PIN[2], "same", "same"),
    "P1_PORT": (max(DOCK_DIS, DOCK_CHG), "port held just under its trip maximum", "port trip"),
    "P1_SH": (max(DOCK_DIS, DOCK_CHG), "same", "port trip"),
    "P1_SRC": (max(DOCK_DIS, DOCK_CHG), "same", "port trip"),
    "P2_PORT": (max(DOCK_DIS, DOCK_CHG), "same", "port trip"),
    "P2_SH": (max(DOCK_DIS, DOCK_CHG), "same", "port trip"),
    "P2_SRC": (max(DOCK_DIS, DOCK_CHG), "same", "port trip"),
    "CHG_BUS": (ICHG_DEFECT, "firmware defect", "ICHG_REG range and the input limit; with no firmware the pin: see the state table"),
    "CHG_OUT": (ICHG_DEFECT, "firmware defect", "same"),
    "CHG_BAT": (ICHG_DEFECT, "firmware defect", "same"),
    "PV_CONN_P": (IIN_MAX, "input limit at its maximum", "charger input limit"),
    "PV_POS": (IIN_MAX, "same", "same"), "PV_NEG": (IIN_MAX, "same", "same"), "CHG_VIN": (IIN_MAX, "same", "same"),
}
# the dock charge direction is bounded by the trip too: charger defect into one dock is min(defect, trip)
check("port trip rows ordered min < typ < max", TRIP_CHG[0] < TRIP_CHG[1] < TRIP_CHG[2] and TRIP_DIS[0] < TRIP_DIS[1] < TRIP_DIS[2])
check("fuse holding current at 25 C is above its rating (110 % row x re-rating 1.0)", A_HOLD25 > FUSE_A)
check("no-firmware charge ceiling read from R114 is 2.0 to 2.5 A (22.6 k by KICHG)", 2.0 < ICHG_PIN[2] < 2.5)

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
     "**Re-run 2 Dec 2026 against the netlist at 9fdb0a2 (pack isolation V4 + a3).** Every design current below is READ from the `i` field of `state/intent_netlist.yaml`; the port trip window from `port_switch.md` section 3; the load cases N1 / F1 from `protection_coordination.md` 2.2 (load-side rows, no V4 part in them; that file itself is STALE-bannered). "
     "Changed from the previous issue: rows for CHG_BUS, PK_A1 / PK_A2, P1_PK / P2_PK, BATA1_* / BATA2_*, HUB1 / HUB2_RB_SRC; the B13 spare-output and B16 env rows are gone (blocks removed, D-028 item 3d; the script stops if their nets come back without a row); section 2 is new. "
     "**No requirement is marked passing. The typed `i` fields are not changed here (block files are not this calc's).**\n",
     "## 1. Width per net at its netlist design current\n",
     "| Net | Design current (netlist `i`) | Source | Outer 1 oz | Outer 2 oz | Inner 0.0152 mm | How it will be built |", "|---|---|---|---|---|---|---|"]
for name, i, src in rows:
    L.append(f"| {name} | {i:g} A | {src} | {w(width_mm(i, 0.035, True))} | {w(width_mm(i, 0.070, True))} | {w(width_mm(i, 0.0152, False))} | {how(i)} |")
L += ["", "Nets of 0.01 A or less (PI_3V3, MCU_RTC_CELL, MCU_VREG_AVDD, MCU_ADC_AVDD, MCU_USB_VBUS, MCU_RTC_VBACKUP): 0.3 mm track or wider.", ""]

L += ["## 2. What the sources can deliver, and the worst simultaneous current into BAT_BANK\n",
      "Since V4 (D-026, D-028) BAT_BANK is fed by four sources, each through its own pair of discharge diodes, and in daylight by the charger through a pack node (CHG_BUS -> Dc -> PKn -> Dd -> BAT_BANK, `pack_isolation_a2.md` 1.1). "
      "Nothing between BAT_BANK and the load limiters limits current: R501 is a 1 mohm sense strip, U601 (LM74502) has no current limit, sense or short-circuit protection (`lm74502.md` concern 1, p.19). "
      "So a fault on BAT_BANK, VBAT_SYS, VLOAD or a bulk capacitor there (before U1201 / U1001) is bounded only by what limits each source. "
      "'Held just under' = a resistive fault that keeps each source below the point at which its protector is OBLIGED to act; that is the current the copper must carry without any part being required to open.\n",
      "### 2.1 Each source and what bounds it\n",
      "| Source | Bounded by | Current it can hold with no protector obliged to act | Above that | Status of the figure |",
      "|---|---|---|---|---|",
      f"| Pack A1 (J301) | F301 {FUSE_A:g} A blade fuse: 110 % row 'holds 100 h minimum', re-rated (LPM p.1, p.2 [curve]) | **{A_HOLD25:.2f} A at 25 C**, {A_HOLD45:.2f} A at 45 C | opens in 0.75 to 120 s from {FUSE_OPEN[25.0]:.1f} A (25 C) / {FUSE_OPEN[45.0]:.1f} A (45 C); between 110 % and 135 % nothing is promised | fuse: datasheet. The pack's own protection, {PACK_PROT:g} A + polyswitch, is a record (D-015 / D-018): **thresholds and timing NOT ON FILE** |",
      f"| Pack A2 (J321) | F321, the same part | **{A_HOLD25:.2f} A at 25 C**, {A_HOLD45:.2f} A at 45 C | same | same |",
      f"| Dock 1 (J401) | port trip, latched, pack to bus | **{DOCK_DIS:.2f} A** (trip maximum; minimum part trips at {TRIP_DIS[0]:.2f} A) | off in microseconds (`port_switch.md` 5) | `port_switch.md` section 3, worst over +/-60 C. Wing pack protection 7 A: record |",
      f"| Dock 2 (J431) | the same | **{DOCK_DIS:.2f} A** | same | same |",
      f"| Charger through a pack node (daylight) | ICHG pin with no firmware; firmware loop; ICHG_REG | **{ICHG_PIN[2]:.2f} A** no firmware (22.6 k, NOT VERIFIED: KICHG not specified at 22.6 k, a3 4.4); {ICHG_FW:g} A firmware ceiling (PROPOSAL, a3 4.3); **{ICHG_DEFECT:.1f} A** firmware defect | the charger has no output protection that acts below its regulation current | defect bound = min(ICHG_REG maximum {ICHG_REG_MAX:g} A, p.8 / p.39; input limit {IIN_MAX} A x Vmp {VMP:g} V (record) x {EFF} (ASSUMED) / {VBAT_LO:g} V) |",
      "",
      "### 2.2 Worst simultaneous current into BAT_BANK [calc]\n",
      "| Case | A1 | A2 | Dock 1 | Dock 2 | Charger | **BAT_BANK / VBAT_SYS / GND** | Against the netlist `i` (" + f"{ni('BAT_BANK'):g} A) |",
      "|---|---|---|---|---|---|---|---|",
      f"| Normal, design maximum N1 (loads decide; `protection_coordination.md` 2.2) | shared | | | | | **{N1:.2f} A** | inside ({N1 / ni('BAT_BANK') * 100:.0f} %) |",
      f"| One fault in a load, held under the Starlink breaker maximum (F1) | shared | | | | | **{F1:.2f} A** | inside ({F1 / ni('BAT_BANK') * 100:.0f} %) |",
      f"| Pack protections act at {PACK_PROT:g} A each (record, NOT ON FILE), night | {PACK_PROT:g} | {PACK_PROT:g} | {PACK_PROT:g} | {PACK_PROT:g} | 0 | **{BANK_PACKPROT:.1f} A** | **OVER ({BANK_PACKPROT / ni('BAT_BANK') * 100:.0f} %)** |",
      f"| Fault on the bus, night, every source held under its on-board protector, 45 C | {A_HOLD45:.2f} | {A_HOLD45:.2f} | {DOCK_DIS:.2f} | {DOCK_DIS:.2f} | 0 | **{BANK_NIGHT45:.1f} A** | **OVER ({BANK_NIGHT45 / ni('BAT_BANK') * 100:.0f} %)** |",
      f"| the same, 25 C | {A_HOLD25:.2f} | {A_HOLD25:.2f} | {DOCK_DIS:.2f} | {DOCK_DIS:.2f} | 0 | **{BANK_NIGHT25:.1f} A** | **OVER ({BANK_NIGHT25 / ni('BAT_BANK') * 100:.0f} %)** |",
      ]
for lab, ic in CHG_STATES:
    L.append(f"| the same, 25 C, daylight, charger {lab} | {A_HOLD25:.2f} | {A_HOLD25:.2f} | {DOCK_DIS:.2f} | {DOCK_DIS:.2f} | {ic:.2f} | **{BANK_NIGHT25 + ic:.1f} A** | **OVER ({(BANK_NIGHT25 + ic) / ni('BAT_BANK') * 100:.0f} %)** |")
L += ["",
      f"- **Stated honestly: the worst simultaneous current into BAT_BANK that no protector on the board is obliged to stop is {BANK_NIGHT25:.1f} A at night and {BANK_NIGHT25 + ICHG_PIN[2]:.1f} A in daylight with no firmware ({BANK_NIGHT45:.1f} A at night at 45 C).** It is {BANK_NIGHT25 / ni('BAT_BANK'):.1f} times the 15 A the net is typed and sized for. With the firmware ceiling it is {BANK_NIGHT25 + ICHG_FW:.1f} A; with a firmware defect on the charger {BANK_NIGHT25 + ICHG_DEFECT:.1f} A.",
      f"- **What limits it, in order of speed:** the two port trips (microseconds, above {TRIP_DIS[0]:.2f} to {TRIP_DIS[2]:.2f} A each); the two pack protections and polyswitches (thresholds and times NOT ON FILE); F301 / F321 (0.75 to 120 s at 135 % = {FUSE_OPEN[25.0]:.1f} A each cold, nothing promised between {A_HOLD25:.1f} and {FUSE_OPEN[25.0]:.1f} A). Nothing on BAT_BANK, VBAT_SYS or VLOAD itself. The charger share has no limiter at all below its regulation current.",
      f"- **Only if every pack's own protection holds it at {PACK_PROT:g} A** (record, no datasheet) is the bank bounded at {BANK_PACKPROT:.0f} A at night: still {BANK_PACKPROT / ni('BAT_BANK') * 100:.0f} % of the typed 15 A. So 15 A is below the bus's source capability on every basis except the load-decided ones (N1, F1).",
      f"- What loads can demand by design is unchanged by V4: N1 {N1:.2f} A, F1 {F1:.2f} A (load-side limiters). The gap between those and {BANK_NIGHT25:.0f} A is a fault ON the bus, which the copper must survive until a source protector acts; for a hard short that is the fuse I2t (102 A2s typical per fuse, LPM p.1) and the port trips, not a continuous current. **Which of the two the copper is sized for (continuous {BANK_NIGHT25:.0f} A, or a stated fault duration) is a decision, not a calculation: open, for the owner / PRT-020.**",
      f"- Copper for {BANK_NIGHT25:.0f} A by this formula: {w(width_mm(BANK_NIGHT25, 0.035, True))} on one outer 1 oz layer, {w(width_mm(BANK_NIGHT25 / 2, 0.035, True))} on each of top and bottom; 2 oz: {w(width_mm(BANK_NIGHT25 / 2, 0.070, True))} each. For {BANK_PACKPROT:.0f} A: {w(width_mm(BANK_PACKPROT / 2, 0.035, True))} each side at 1 oz.",
      "",
      "### 2.3 Charger rail: the three states\n",
      "| State | Into CHG_BUS (A) | Into ONE pack (the lowest takes all, a3 4.2) | Against CHG_BUS `i` " + f"{ni('CHG_BUS'):g} A |",
      "|---|---|---|---|",
      ]
for lab, ic in CHG_STATES:
    one_dock = min(ic, DOCK_CHG)
    one_a = min(ic, A_HOLD25)
    L.append(f"| {lab} | {ic:.2f} | A pack {one_a:.2f} A (F301 holds to {A_HOLD25:.2f}); dock {one_dock:.2f} A (trip {DOCK_CHG:.2f}) | {'inside' if ic <= ni('CHG_BUS') else '**OVER**'} ({ic / ni('CHG_BUS') * 100:.0f} %) |")
L += ["",
      f"- The typed 8.5 A is the removed 8 A state (Q106 / R115 not fitted, a3 change 4). With no firmware the rail carries at most {ICHG_PIN[2]:.2f} A (NOT VERIFIED); under the a3 firmware rule {ICHG_FW:g} A. A firmware defect that clears EN_ICHG_PIN and leaves ICHG_REG high while kicking the watchdog is bounded only by the register range and the input power: {ICHG_DEFECT:.1f} A ({VMP:g} V string Vmp is a record, {EFF} efficiency ASSUMED). The 8.5 A copper and the CHG_SW / CHG_OUT parts are not sized for that; whether it is a design case is an owner question (a3 4.4 OPEN: 'no hardware limit per pack').",
      "",
      "### 2.4 Every net whose typed `i` is below what its sources can deliver\n",
      "| Net | Typed `i` (netlist) | Sources can deliver | Ratio | Case | What bounds it |",
      "|---|---|---|---|---|---|",
      ]
for n, t, dv, case, bound in flagged:
    L.append(f"| {n} | {t:g} A | {dv:.2f} A | **{dv / t:.3f} x: BELOW** | {case} | {bound} |")
also = [n for n in ("CHG_SW1", "CHG_SW2") if ni(n) < ICHG_DEFECT]
L += ["",
      f"**{len(flagged)} nets flagged** (plus CHG_SW1 / CHG_SW2, {ni('CHG_SW1'):g} A rms typed: they carry about the output current in buck mode, so the firmware-defect case puts them over as well; not counted, no rms figure computed here). "
      f"The PV row is under by the rounding of 7.32 A to 7.3 A only. Nets NOT flagged: CHG_BUS / CHG_OUT / CHG_BAT in the no-firmware ({ICHG_PIN[2]:.2f} A) and firmware-rule ({ICHG_FW:g} A) states; the Starlink, Pi and small rails (their limiters are below their typed current, as before).",
      "",
      "## 3. What this says",
      f"- **BAT_BANK, VBAT_SYS, VLOAD and GND are typed at the old one-bus figure and are below their sources by 2 to 3 times** ({BANK_NIGHT25:.0f} A held without any obliged protector, 28 A even if every pack protection acts at its record 7 A). This is review finding H7 in numbers. The copper for 43 A is {w(width_mm(BANK_NIGHT25 / 2, 0.035, True))} per side at 1 oz ({w(width_mm(BANK_NIGHT25 / 2, 0.070, True))} at 2 oz), against the 20 mm hub region of the previous issue that now also holds twelve DFN-5 diode cells: not shown to fit (no layout); the alternative is to put a limiter in the bus (a fuse or an electronic breaker between BAT_BANK and the loads) so that the copper is sized by that limiter. **Owner / PRT-020 decision; nothing changed here.**",
      f"- **Every A-side net (BATA*_P, BATA*_F, HUB*_RB_SRC, PK_A*) is typed below its own fuse's holding current** ({A_HOLD25:.2f} A at 25 C). BATA*_P at 7.3 A rests on the pack's protection, which is a record with no datasheet. PK_A1 / PK_A2 also carry the charger share in a bus fault: {A_HOLD25 + ICHG_PIN[2]:.1f} A.",
      f"- **Dock nets are typed at the wing pack's 7 A, but the port holds up to {DOCK_CHG:.2f} A before it trips** (unchanged from the previous issue, which already said the trip level needs the 12 A row). P1_PK / P2_PK add the charger share.",
      "- **The thin inner layers of the standard 4-layer stack cannot carry any of these:** 7 A needs about " + f"{width_mm(7, 0.0152, False):.0f} mm on an inner layer. High-current nets stay on the outer layers. `layer_count.md` has a dated revision for the new nets.",
      "- 2 oz outer copper roughly halves every outer width. It is a fab option to price at Gate 1 (it also raises the minimum track and gap; check JLCPCB's 2 oz rules against the 0.4 mm pitch QFN-80 before choosing).",
      "- Vias: current per via is not calculated here; it needs the finished-hole plating thickness from JLCPCB's capability page (not on disk). Rule until then: at least one 0.3 mm via per ampere on any layer change of a power net.",
      "",
      "## 4. Requirements touched (none marked passing)",
      "- PRT-020 (coordination: the bus has no limiter of its own; the typed currents are below the sources), REL-002 / INT-003 (derating: copper rows are a project rule, not a maker figure), PLC-005 (layer count). INT-005 ('one field-replaceable fuse on the main battery path') no longer describes the board: two fuses, two ports, no fuse on BAT_BANK; for the owner, not reworded here.",
      "",
      "## 5. Checks the script enforces (it stops and writes nothing if one fails)",
      ]
L += [f"- {t}: {'ok' if ok else 'FAIL'}" for t, ok in CHECKS]
(HERE / "trace_widths.md").write_text("\n".join(L) + "\n")
print(f"bank {BANK_NIGHT25:.1f} A night 25 C, {BANK_NIGHT45:.1f} A 45 C, +chg {ICHG_PIN[2]:.2f}/{ICHG_FW}/{ICHG_DEFECT:.1f}; flagged {len(flagged)}: {[f[0] for f in flagged]}")
