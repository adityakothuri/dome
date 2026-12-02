#!/usr/bin/env python3
"""Protection coordination for the Dome A core board (requirement PRT-020).

Calculation and PROPOSAL only. Writes state/calcs/protection_coordination.md and nothing else.
No intent file, netlist, SPEC, requirement or decision is changed.
Every constant names the repo file (and the datasheet page) it comes from. ASSUMED = not on file,
carried with a range. NOT ON FILE = searched for in the repo, not found. [calc] = arithmetic here.
[curve] = read from a rendered datasheet figure.

The script reads the block files (read-only) and stops if a value this calc is built on has moved.
It asserts its own arithmetic (section 9 of the output) and stops, writing nothing, if a check fails.
The coordination findings themselves (section 10) are results, not stops: several of them FAIL today.

Run: .venv/bin/python state/calcs/protection_coordination.py     (needs PyYAML, as scripts/intent_lib.py)
"""
import math
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = pathlib.Path(__file__).with_suffix(".md")
INTENT = ROOT / "state" / "intent"
sys.path.insert(0, str(ROOT / "scripts"))
import eseries  # noqa: E402  (scripts/eseries.py, the E96 helper every calc uses)

L = []
P = L.append
CHECKS = []      # (id, text, ok): arithmetic and input checks; any False stops the script
FINDINGS = []    # coordination rows for PRT-020: results, written to the table and the YAML block


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


def check(cid, text, ok):
    CHECKS.append((cid, text, bool(ok)))


def near(a, b, tol):
    return abs(a - b) <= tol


# =====================================================================================================
# 1. INPUTS ON FILE
# =====================================================================================================
# ---- box air temperatures: state/calcs/thermal.md section 3.3 (table "Results at 45 C and 35 C outside")
T_BENCH = 25.0          # C, room; the fuse sheet's 100 % point (LPM p.2 curve: 100.25 % at 25 C)
T_TYP35 = 55.0          # C, (iii) typical day, nominal, 35 C outside
T_TYP = 64.0            # C, (iii) typical day, nominal coefficients, 45 C outside  -> "typical day"
T_DESIGN = 70.0         # C, design-to inside air (thermal.md 3.3 last bullets; PROPOSAL there)
T_BOARD = 85.0          # C, design-to board temperature at board-cooled parts (same place)
T_WORST = 88.0          # C, (iii) typical day, worst column, 45 C outside                -> "worst column"
T_FULL_WORST = 120.0    # C, (i) midday with the Pi at 5 W, worst column (the hottest row thermal.md does not call unreal)
TEMPS = [T_BENCH, T_TYP35, T_TYP, T_DESIGN, T_BOARD, T_WORST, T_FULL_WORST]

# ---- F301: Littelfuse Low Profile MINI 0891 (refs/datasheets/littelfuse_lpmini_0891.pdf, REV07272021; "LPM")
# Opening-time table, LPM p.1 "Time-Current Characteristics": % of rating -> (min s, max s)
LPM_ROWS = [(110, 360000.0, math.inf), (135, 0.75, 120.0), (200, 0.15, 5.0), (350, 0.08, 0.25), (600, 0.03, 0.1)]
LPM_I2T = {10: 102.0, 15: 198.0}       # A2s typical, LPM p.1 "Ratings" table
LPM_RCOLD = {10: 7.59, 15: 4.70}       # mohm typical cold, LPM p.1
LPM_T_MAX = 125.0                      # C, "Recommended Environmental Temperature -40 to +125 C", LPM p.1
LPM_SERIES = [2, 5, 7.5, 10, 15, 20, 25, 30]   # A, LPM p.1 "Ratings" table


def rerate_lpm(t):
    """LPM p.2 'Temperature Rerating Curve' [curve]: a straight line, 110 % at -40 C, 95 % at 60 C, about 85.5 % at 123 C
    (state/datasheets/fuses_lowprofile.md section 2 read the same three points; re-read on the rendered page 2 Dec 2026)."""
    return 1.10 - 0.0015 * (t + 40.0)


# LPM p.1 "Time-Current Characteristic Curves" [curve]: the drawn line of the 10 A and the 15 A fuse, traced on the page
# rendered at 500 dpi (frame 1 A to 1000 A over 954 px, 1000 s to 0.01 s over 1628 px; centre of the coloured line; the
# line is 1.8 % of current wide). The sheet does not say whether the line is an average, a minimum or a maximum, nor at
# what temperature it was taken: taken here as TYPICAL at room temperature (ASSUMED). The chart stops at 1000 s.
# (seconds, % of rating)
LPM_CURVE = {
    10: [(900, 116.8), (300, 117.3), (120, 118.1), (60, 119.4), (30, 121.2), (10, 127.5), (5, 136.5), (2, 154.4), (1, 175.3),
         (0.5, 208.5), (0.2, 294.1), (0.1, 388.7), (0.05, 519.3), (0.02, 762.2)],
    15: [(900, 116.0), (300, 120.3), (120, 124.7), (60, 127.5), (30, 131.2), (10, 136.1), (5, 141.1), (2, 155.0), (1, 172.7),
         (0.5, 205.5), (0.2, 280.6), (0.1, 374.9), (0.05, 521.2), (0.02, 819.5)],
}
# Holder: Keystone 3557-2, UL 30 A, -50 to +145 C (fuses_lowprofile.md section 2, Keystone catalog p.42); no temperature-rise figure.
HOLDER_A = 30.0

# ---- F201: Littelfuse NANO2 0451010.MRL (refs/datasheets/littelfuse_451_453.pdf, revised 06/15/17; "F451")
F451_ROWS = "100 %: 4 hours minimum; 200 %: 5 s maximum (ratings up to 10 A)"   # F451 p.1 "Electrical Characteristics for Series"
F451_CONT = 0.75    # F451 p.3 note 1: "Rerating depicted in this curve is in addition to the standard derating of 25% for continuous operation"


def rerate_451(t):
    """F451 p.3 'Temperature Re-rating Curve' [curve]: about 108 % at -60 C, 100 % at 25 C, about 91 % at 125 C
    (fuses_lowprofile.md section 4; re-read on the rendered page 2 Dec 2026)."""
    return 1.00 - 0.0009 * (t - 25.0)


# ---- LM74910-Q1 Starlink switch (state/datasheets/lm74910-q1.md sections 5 and 8; constants as state/calcs/starlink_direct.py)
OCP = (1.08, 1.22, 1.32)                 # V, breaker comparator, p.7; eq. 3 (p.19) / eq. 11 (p.32) use 1.2 V
OFFSET = 2.1e-3                          # V, sense offset, p.7
ISCP_BIAS = (9.5e-6, 10.5e-6, 12e-6)     # A, p.7
SCP_BASE = (17.86e-3, 20e-3, 22.77e-3)   # V, p.8
TMR_I = (65e-6, 82.3e-6, 97e-6)          # A, p.8 (82.3 uA is the figure inside eq. 4, p.20)
TMR_V = (1.1, 1.2, 1.4)                  # V, p.8
RSENSE_TOL = 0.013                       # 1 % + 0.3 % TCR (boost_lm5123.md section 12, as starlink_direct.py)
T_HARD_SHORT_US = (3.0, 5.5)             # us typ / max, p.10 (starlink_direct.md 3.3)
RETRY_S = 1.54                           # s, B12 C1205 role line and starlink_direct.md 3.2
IMON_MV_PER_A = 184.0                    # B12 R1205 role line (5.11 k)
LADDER_OPEN = (8.77, 9.23, 9.79)         # V falling, R1208 6.34 k, starlink_direct.md 3.4
LADDER_DROP = 0.15                       # V, starlink_direct.md 3.4 table header ("less 0.15 V of drop")


def breaker(rilim, rs, rset=49.9):
    """R(ILIM) = 12 x RSET / (RSENSE x ILIM), lm74910-q1.md section 8 (p.19 eq. 3, p.32 eq. 11); spread as starlink_direct.py."""
    vt = 12.0 * rset / rilim
    lo = (vt * OCP[0] / 1.2 * 0.99 / 1.01 - OFFSET) / (rs * (1 + RSENSE_TOL))
    hi = (vt * OCP[2] / 1.2 * 1.01 / 0.99 + OFFSET) / (rs * (1 - RSENSE_TOL))
    return lo, vt / rs, hi


def fast_trip(riscp, rs):
    """(I(ISCP) x RISCP) + 20 mV over RSENSE, p.22 eq. 6; spread as starlink_direct.py."""
    lo = (SCP_BASE[0] + ISCP_BIAS[0] * riscp * 0.99) / (rs * (1 + RSENSE_TOL))
    ty = (SCP_BASE[1] + ISCP_BIAS[1] * riscp) / rs
    hi = (SCP_BASE[2] + ISCP_BIAS[2] * riscp * 1.01) / (rs * (1 - RSENSE_TOL))
    return lo, ty, hi


# ---- Pi rail, TPS56837 (state/datasheets/tps56837.md; state/calcs/pi_rail.md)
PI_VOUT = 5.16                    # V set point, pi_rail.md section 3 (B10 status line)
PI_I = 5.0                        # A, SPEC; _shared.yaml +5V_PI i = 5
PI_EFF = 0.96                     # Figure 7-2 (p.21) at 12 V in, 5 A: pi_rail.md section 11
PI_VALLEY = (6.0, 7.2, 8.5)       # A, ILIM-1, tps56837 p.5 (R1001 10 k, Table 6-1 p.13)
PI_RIPPLE = 2.53                  # A p-p in the limit, pi_rail.md section 4 ("valley limit maximum 8.5 A + ripple 2.53 A")
PI_ONSET = (6.6, 9.8)             # A of load at which the valley limit starts to act, pi_rail.md section 10
PI_EFF_EDGE = (0.85, 0.90, 0.96)  # ASSUMED: no efficiency figure on file at 9.8 A out; pi_rail.md section 10 uses 0.9
PI_HICCUP = "below 65 % of the set point for 256 us: off 49 ms, retry for ever, about 2.9 A rms into a dead short (pi_rail.md section 10; tps56837 p.6, p.15)"
PI_IDLE_W = 5.0                   # W, the "Pi 5 W" of thermal.md section 2 cases

# ---- AudioMoth switch, TPS2553 (state/datasheets/tps2553.md section 8; equations datasheet p.16, p.17; B14 header comment)
R1401_K = 52.3

# ---- Spare outputs, TPS16630 (state/datasheets/tps1663.md; state/calcs/spares.md sections 1 and 5)
SP_ACC = 0.08                     # +/-8 % ASSUMED between the 2 A and 4.5 A rows (spares.md section 1; datasheet p.8)
SP_HOLD_MS = (129.0, 162.0, 202.0)   # ms in limit before latch-off, p.10 (spares.md section 5)
SP_LOAD_ASSUMED = 3.0             # A: the SPEC gives no spare-output current (B13 R1301 note); 3.0 A is what 5.36 k always carries

# ---- Pack ports (state/calcs/port_switch.md section 3 and section 5)
PORT_TRIP_CHG = (9.35, 10.01, 10.72)    # A, bus to pack
PORT_TRIP_DIS = (9.42, 10.01, 10.65)    # A, pack to bus
PORT_OFF_US = (3.0, 6.2)                # us, gate off after the fault starts (section 5 table, rows 0.25 to 1.5 uH)

# ---- Charger BQ25756 (state/datasheets/bq25756.md 5.2: ICHG_MAX = KICHG / RICHG, p.8, p.24; state/calcs/charger_bq25756.md)
KICHG = (48.0, 50.0, 52.0)        # A x kohm
CHG_IN_LIMIT = (6.62, 6.97, 7.32)  # A, input current limit with RILIM 2.87 k, charger_bq25756.md section 3

# ---- Always-on supply input: B07 nets AON_VIN / AON_PV_K i = 0.07 A (state/intent/B07_always_on.yaml)
I_AON = 0.07

# ---- Dish (state/calcs/starlink_direct.md section 0: Starlink Mini specification sheet as recorded in
#      ~/dome/dome_cad/v2/refs/connectors/PARTS.md section 11)
P_DISH_MAX, P_DISH_TYPDAY = 60.0, 30.0   # W; 30 W is thermal.md case (iii)
V_DISH_MIN = 12.0                         # V, sheet minimum and the firmware dish-off level of SPEC 1.5
DISH_LEAD = ("18 AWG", 0.25)              # ~/dome/dome_cad/bom/bom.json:93-94 as cited by starlink_direct.md section 0

# ---- Bank and packs (state/calcs/two_pack_a.md section 0: vendor-page record, no pack datasheet file)
V_FULL, V_NOM = 14.6, 12.8
PACK_LIMIT = 7.0                          # A, "7 A protection + 7 A polyswitch" (DECISIONS D-018; CAD_SYNC exchange 13)
PACK_LEAD = ("18 AWG", 0.152)             # CAD_SYNC exchange 13
A_PATH = (16.2, 41.5)                     # mohm, pack terminals to BAT_BANK, two_pack_a.md section 0
W_PATH = (28.7, 108.7)                    # mohm, wing pack to BAT_BANK, two_pack_a.md section 0
R_PACK = 50.0                             # mohm ASSUMED (thermal.md line 39); NOT ON FILE
TWO_A_SHARE = {"equal": 0.50, "no contact spread": 0.57, "full spread, 0 ohm packs": 0.72, "full spread, 50 mohm packs": 0.58}  # two_pack_a.md 2.1
PV_ISC = 6.0                              # A, "about 6 A" (pv_input.md section 0, DECISIONS D-004); no panel datasheet on file

# ---- Connector figures (state/datasheets/connectors.md; pages are the maker documents')
# HCS-PS = refs/datasheets/molex_ps-45750-001-001_minifit_plus_hcs.pdf rev D2, p.9 "4.3 MAXIMUM CURRENT RATING", wire-to-board, dual row
HCS_WTB = {("16 AWG", 2): 12.5, ("16 AWG", 4): 11.5, ("16 AWG", 6): 10.0,
           ("18 AWG", 2): 10.5, ("18 AWG", 4): 9.5, ("18 AWG", 6): 8.5,
           ("20 AWG", 2): 9.0, ("20 AWG", 4): 8.0, ("20 AWG", 6): 7.0}
HCS_TLIM = 105.0      # C including the 30 C rise, HCS tin, HCS-PS p.12 (connectors.md 1.3)
MF_FORMED_TLIM = 80.0  # C including the rise, Mini-Fit Jr "formed brass" terminals, MF-PS p.9; whether the 39-30-10xx header pins
#                        are formed or solid is NOT stated on the drawing (connectors.md concern 3)
# UF3-PS = refs/datasheets/molex_ps-43045-001_microfit.pdf rev R, p.8 (wire-to-board, tin), temperature p.11
UF3_2CKT_20AWG, UF3_24CKT_20AWG, UF3_TLIM = 7.0, 4.5, 105.0
# GH = refs/datasheets/jst_gh.pdf p.1
GH_A, GH_TLIM = 1.0, 105.0
# MEGA-PS = refs/datasheets/molex_ps-76823-100-001_megafit.pdf p.7 (wire-to-board, 2 circuits, tinned wire), wire range p.6
MEGA_2CKT = {"12 AWG": 23.0, "14 AWG": 21.0, "16 AWG": 17.0}
# Dock: Mill-Max Maxnetic, per pin, DECISIONS D-018 record (no datasheet in this repo); 80 C maximum per thermal.md concern 12
DOCK_PIN_A, DOCK_PIN_DERATED, DOCK_TLIM = 9.0, 7.2, 80.0
DOCK_PIN_R = (10.0, 25.0)   # mohm: 10 ASSUMED minimum, 25 maximum (port_switch.md 3a)
RISE_C = 30.0               # C, the temperature rise every Molex / JST figure above is given for (HCS-PS p.9, UF3-PS p.8, GH p.1)
RULE = 0.80                 # ground truth 16.1 and 1.3; INT-003

# ---- Wire (physical constants, FLAGGED as computed, as battery_side.md 1.3 and starlink_direct.md section 0)
RHO20, ALPHA = 1.724e-8, 0.00393


def awg_area(n):
    d = 0.127e-3 * 92 ** ((36 - n) / 39.0)     # AWG definition
    return math.pi * d * d / 4


def wire_mohm_per_m(awg, t=20.0):
    return RHO20 * (1 + ALPHA * (t - 20.0)) / awg_area(int(awg.split()[0])) * 1e3


# ---- Copper widths: state/calcs/trace_widths.py (IPC-2221B, 20 C rise, outer 1 oz 0.035 mm); the formula is copied and checked
def width_mm(i, t_mm=0.035, outer=True, dt=20.0):
    k = 0.048 if outer else 0.024
    a_mil2 = (i / (k * dt ** 0.44)) ** (1 / 0.725)
    return a_mil2 / (t_mm / 0.0254) * 0.0254


def wfmt(x):
    return f"{x:.2f} mm" if x < 1 else f"{x:.1f} mm"


# =====================================================================================================
# 2. READ THE BLOCK FILES (read-only) AND STOP IF THE BASIS HAS MOVED
# =====================================================================================================
def blk(name):
    return yaml.safe_load((INTENT / name).read_text())


B = {n: blk(f"{n}.yaml") for n in ("B01_charger", "B02_pv_input", "B03_hub", "B04_ports", "B10_pi", "B12_starlink", "B13_spares", "B14_audiomoth")}
SHARED = blk("_shared.yaml")["shared"]


def comp(block, ref):
    return B[block]["components"][ref]


def lead_num(s, unit):
    m = re.match(r"\s*([0-9.]+)\s*" + unit, str(s))
    return float(m.group(1)) if m else None


EXPECT = [  # (block, ref, field, text that must be in it, what the calc uses it for)
    ("B03_hub", "F301", "part", "0891010.NXS", "main battery fuse 10 A, LP MINI"),
    ("B03_hub", "F301", "part", "3557-2", "fuse holder"),
    ("B03_hub", "J301", "part", "39-30-1040", "battery header, Mini-Fit 4 circuits"),
    ("B04_ports", "J401", "part", "39-30-1020", "dock port 1 header"),
    ("B04_ports", "J431", "part", "39-30-1020", "dock port 2 header"),
    ("B02_pv_input", "F201", "part", "0451010.MRL", "PV fuse 10 A NANO2"),
    ("B02_pv_input", "J201", "part", "39-30-1060", "PV header, Mini-Fit 2x3"),
    ("B12_starlink", "J1201", "part", "39-30-1020", "Starlink header"),
    ("B12_starlink", "R1201", "value", "2 mohm", "RSENSE"),
    ("B12_starlink", "R1202", "value", "49.9R", "RSET"),
    ("B12_starlink", "R1203", "value", "499R", "RISCP"),
    ("B12_starlink", "R1204", "value", "36.5k", "RILIM"),
    ("B12_starlink", "C1205", "value", "68 nF", "CTMR"),
    ("B12_starlink", "R1208", "value", "6.34k", "undervoltage ladder"),
    ("B10_pi", "R1001", "value", "10k", "MODE resistor: ILIM-1"),
    ("B10_pi", "J1001", "part", "43045-1401", "Pi harness header"),
    ("B13_spares", "R1301", "value", "5.36k", "spare 1 limit"),
    ("B13_spares", "R1311", "value", "5.36k", "spare 2 limit"),
    ("B13_spares", "J1301", "part", "43045-0200", "spare header"),
    ("B14_audiomoth", "R1401", "value", "52.3k", "AudioMoth limit"),
    ("B14_audiomoth", "J1401", "part", "BM05B-GHS", "AudioMoth header"),
    ("B01_charger", "R114", "value", "16.5k", "charge ceiling, default"),
    ("B01_charger", "R115", "value", "10k", "charge ceiling, second resistor"),
]
for block, ref, field, want, why in EXPECT:
    got = str(comp(block, ref).get(field, ""))
    check("A5", f"`{block}.yaml` {ref} {field} still contains '{want}' ({why}); read: '{got[:48]}'", want in got)

FUSE_A = 10.0                                   # F301 as netlisted (the EXPECT line above pins 0891010)
RSENSE = lead_num(comp("B12_starlink", "R1201")["value"], "mohm") * 1e-3
RSET = lead_num(comp("B12_starlink", "R1202")["value"], "R")
RISCP = lead_num(comp("B12_starlink", "R1203")["value"], "R")
RILIM = lead_num(comp("B12_starlink", "R1204")["value"], "k") * 1e3
CTMR = lead_num(comp("B12_starlink", "C1205")["value"], "nF") * 1e-9
R1301_K = lead_num(comp("B13_spares", "R1301")["value"], "k")
R114_K = lead_num(comp("B01_charger", "R114")["value"], "k")
R115_K = lead_num(comp("B01_charger", "R115")["value"], "k")
NET_I = {"VLOAD": SHARED["VLOAD"]["i"], "BAT_BANK": SHARED["BAT_BANK"]["i"], "+5V_PI": SHARED["+5V_PI"]["i"],
         "BATA_P": B["B03_hub"]["nets"]["BATA_P"]["i"], "BATA_F": B["B03_hub"]["nets"]["BATA_F"]["i"],
         "HUB_LD_SRC": B["B03_hub"]["nets"]["HUB_LD_SRC"]["i"], "SL_OUT": B["B12_starlink"]["nets"]["SL_OUT"]["i"],
         "P1_PORT": B["B04_ports"]["nets"]["P1_PORT"]["i"], "SP1_OUT": B["B13_spares"]["nets"]["SP1_OUT"]["i"],
         "AM_VBUS": B["B14_audiomoth"]["nets"]["AM_VBUS"]["i"], "PV_CONN_P": B["B02_pv_input"]["nets"]["PV_CONN_P"]["i"]}

# =====================================================================================================
# 3. DERIVED LEVELS
# =====================================================================================================
BRK = breaker(RILIM, RSENSE, RSET)
FAST = fast_trip(RISCP, RSENSE)
BRK_T_MS = (CTMR * 0.9 * TMR_V[0] / TMR_I[2] * 1e3, CTMR * TMR_V[1] / TMR_I[1] * 1e3, CTMR * 1.1 * TMR_V[2] / TMR_I[0] * 1e3)
check("A3", f"breaker window recomputed from `B12_starlink.yaml` values = {BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A; `starlink_direct.md` 3.2 row 36.5 k says 6.11 / 8.20 / 10.39",
      near(BRK[0], 6.11, 0.01) and near(BRK[1], 8.20, 0.01) and near(BRK[2], 10.39, 0.01))
check("A3", f"fast trip recomputed = {FAST[0]:.2f} / {FAST[1]:.2f} / {FAST[2]:.2f} A; `starlink_direct.md` 3.2 row 499R says 11.13 / 12.62 / 14.60",
      near(FAST[0], 11.13, 0.01) and near(FAST[1], 12.62, 0.01) and near(FAST[2], 14.60, 0.01))
check("A4", f"breaker time recomputed = {BRK_T_MS[0]:.2f} / {BRK_T_MS[1]:.2f} / {BRK_T_MS[2]:.2f} ms; B12 C1205 says 0.69 / 0.99 / 1.61",
      near(BRK_T_MS[0], 0.69, 0.01) and near(BRK_T_MS[1], 0.99, 0.01) and near(BRK_T_MS[2], 1.61, 0.01))
check("A8", f"fast-trip minimum {FAST[0]:.2f} A is above the breaker maximum {BRK[2]:.2f} A (the timed breaker acts first on an overload)", FAST[0] > BRK[2])

SP_TYP = 18.0 / R1301_K                                  # I(OL) = 18 / R(ILIM), tps1663 p.20 eq. 6
SP = (SP_TYP * (1 - SP_ACC) / 1.01, SP_TYP, SP_TYP * (1 + SP_ACC) / 0.99)
check("A11", f"spare limit recomputed = {SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A; `spares.md` section 1 says 3.06 / 3.36 / 3.66",
      near(SP[0], 3.06, 0.01) and near(SP[1], 3.36, 0.01) and near(SP[2], 3.66, 0.01))

AM = (25230 / (R1401_K * 1.01) ** 1.016, 23950 / R1401_K ** 0.977, 22980 / (R1401_K * 0.99) ** 0.94)   # mA
check("A12", f"AudioMoth limit recomputed = {AM[0]:.1f} / {AM[1]:.1f} / {AM[2]:.1f} mA; B14 header says 448.3 / 501.6 / 562.4",
      near(AM[0], 448.3, 0.3) and near(AM[1], 501.6, 0.3) and near(AM[2], 562.4, 0.3))

R_PAR = R114_K * R115_K / (R114_K + R115_K)
ICHG_DEF = (KICHG[0] / (R114_K * 1.01), KICHG[1] / R114_K, KICHG[2] / (R114_K * 0.99))
ICHG_HI = (KICHG[0] / (R_PAR * 1.01), KICHG[1] / R_PAR, KICHG[2] / (R_PAR * 0.99))
check("A13", f"charge ceiling recomputed: default {ICHG_DEF[0]:.2f} / {ICHG_DEF[1]:.2f} / {ICHG_DEF[2]:.2f} A, with CHG_ICHG_HI {ICHG_HI[2]:.2f} A max; B01 says 3.03 A default, 8.44 A worst case",
      near(ICHG_DEF[1], 3.03, 0.01) and near(ICHG_HI[2], 8.44, 0.01))

P_PI_IN = PI_VOUT * PI_I / PI_EFF                       # W at the bus at 5 A (starlink_direct.py P_PI_IN; pi_rail.md section 11)
P_AM_IN = PI_VOUT * AM[2] / 1e3 / PI_EFF                # W at the bus for the AudioMoth switch at its IOS maximum
P_PI_IDLE = PI_IDLE_W / PI_EFF                          # W at the bus; light-load efficiency NOT ON FILE, 0.96 kept (indication)
P_PI_EDGE = tuple(PI_VOUT * PI_ONSET[1] / e for e in PI_EFF_EDGE)   # W at the bus, output still in regulation at the limit's onset
check("A14", f"Pi input at 5 A = {P_PI_IN:.1f} W (`starlink_direct.md` 7.4 says 26.9 W); limit onset {PI_VALLEY[2] + PI_RIPPLE / 2:.2f} A (`pi_rail.md` section 10 says 9.8 A)",
      near(P_PI_IN, 26.9, 0.05) and near(PI_VALLEY[2] + PI_RIPPLE / 2, PI_ONSET[1], 0.05))

check("A1", f"fuse re-rating line gives {rerate_lpm(-40) * 100:.1f} % at -40 C, {rerate_lpm(60) * 100:.1f} % at 60 C, {rerate_lpm(123) * 100:.1f} % at 123 C (LPM p.2 curve: 110, 95, about 85.5)",
      near(rerate_lpm(-40), 1.10, 1e-9) and near(rerate_lpm(60), 0.95, 1e-9) and near(rerate_lpm(123), 0.855, 0.001))
check("A2", f"same line gives {rerate_lpm(70) * 100:.1f} % at 70 C and {rerate_lpm(85) * 100:.1f} % at 85 C (`fuses_lowprofile.md` section 2: about 93.5 and about 91; `battery_side.md` 1.1: 93.5, 91.2)",
      near(rerate_lpm(70), 0.935, 0.001) and near(rerate_lpm(85), 0.912, 0.002))
check("A2", f"PV fuse line gives {rerate_451(70) * 100:.1f} % at 70 C and {rerate_451(125) * 100:.1f} % at 125 C (`fuses_lowprofile.md` section 4: about 96 and about 91)",
      near(rerate_451(70), 0.96, 0.002) and near(rerate_451(125), 0.91, 0.002))


def curve_time(rating, pct):
    """Opening time on the drawn line [curve], log-log between traced points. None = left of the line (longer than the chart's 1000 s)."""
    pts = sorted(LPM_CURVE[rating], key=lambda p: p[1])
    if pct < pts[0][1]:
        return None
    if pct >= pts[-1][1]:
        return pts[-1][0]
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if p0 <= pct <= p1:
            f = (math.log(pct) - math.log(p0)) / (math.log(p1) - math.log(p0))
            return math.exp(math.log(t0) + f * (math.log(t1) - math.log(t0)))
    return None


for rating in (10, 15):
    ok = all(lo <= curve_time(rating, pct) <= hi for pct, lo, hi in LPM_ROWS[1:])
    ts = ", ".join(f"{pct} %: {curve_time(rating, pct):.3g} s" for pct, _, _ in LPM_ROWS[1:])
    check("A10", f"traced {rating} A line lies inside the sheet's own min / max rows at 135, 200, 350 and 600 % ({ts})", ok)
    pts = sorted(LPM_CURVE[rating], key=lambda p: p[1])
    check("A10", f"traced {rating} A line is monotonic (more current, less time)", all(a[0] > b[0] for a, b in zip(pts, pts[1:])))


def tfmt(t):
    if t is None:
        return "over 1000 s (left of the drawn line)"
    if t >= 100:
        return f"about {t:.0f} s"
    if t >= 10:
        return f"about {t:.0f} s"
    return f"about {t:.1f} s"


def fuse_eval(i, rating, t):
    """% of the re-rated rating, the sheet's guaranteed band, and the drawn-line time."""
    pct = i / (rating * rerate_lpm(t)) * 100
    ct = curve_time(int(rating), pct)
    if pct <= RULE * 100:
        band, word = "holds; inside the 80 % rule", "ok"
    elif pct <= 100:
        band, word = "holds; over the 80 % rule", "rule"
    elif pct <= 110:
        band, word = "over the re-rated rating; must still hold 360,000 s (100 h), no longer is promised", "hold"
    elif pct < 135:
        band, word = "MAY OPEN: no hold time and no opening time is promised between the 110 % and 135 % rows", "may"
    elif pct < 200:
        band, word = "OPENS in 0.75 to 120 s", "opens"
    elif pct < 350:
        band, word = "OPENS in 0.15 to 5 s", "opens"
    elif pct < 600:
        band, word = "OPENS in 0.08 to 0.25 s", "opens"
    else:
        band, word = "OPENS in 0.03 to 0.1 s", "opens"
    return pct, band, word, ct


def pfmt(pct):
    """One decimal when the figure is within 1 of a boundary of the sheet or of the rule, so a rounded number never contradicts its verdict."""
    return f"{pct:.1f} %" if any(abs(pct - b) < 1.0 for b in (80, 100, 110, 135, 200, 350)) else f"{pct:.0f} %"


def fuse_cell(i, rating, t):
    pct, band, word, ct = fuse_eval(i, rating, t)
    short = {"ok": "holds", "rule": "holds, over 80 % rule", "hold": "holds 100 h", "may": "**MAY OPEN**", "opens": "**OPENS**"}[word]
    if word in ("may", "opens"):
        rng = " " + band.split("OPENS in ")[1] + ";" if word == "opens" else ""
        return f"{pfmt(pct)}: {short};{rng} drawn line {tfmt(ct)}"
    return f"{pfmt(pct)}: {short}"


# ---- bus currents
def i_dish(v, p=P_DISH_MAX):
    return p / v


def i_w(p, v):
    return p / v


def others_n1(v):
    """Pi at 5 A + AudioMoth at its limit + always-on input: everything on the fuse except the dish, in normal full use."""
    return i_w(P_PI_IN, v) + i_w(P_AM_IN, v) + I_AON


CASES = []


def case(cid, text, v, parts, credible):
    tot = sum(x for _, x in parts)
    CASES.append({"id": cid, "text": text, "v": v, "parts": parts, "total": tot, "credible": credible})
    check("A9", f"case {cid}: total {tot:.2f} A equals the sum of its {len(parts)} parts", near(tot, sum(p[1] for p in parts), 1e-9))
    return tot


V12 = V_DISH_MIN
V_LAD = LADDER_OPEN[0]
I_DISH_LAD = P_DISH_MAX / (V_LAD - LADDER_DROP)
case("N0", "typical day of `thermal.md` (iii): dish 30 W, Pi 5 W", V_NOM,
     [("dish 30 W", i_dish(V_NOM, P_DISH_TYPDAY)), ("Pi 5 W", i_w(P_PI_IDLE, V_NOM)), ("always-on", I_AON)], "normal")
case("N1", "design maximum: dish 60 W at its 12.0 V minimum, Pi at 5 A, AudioMoth at its limit", V12,
     [("dish 60 W", i_dish(V12)), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "normal (R-009: more than one 7 A pack can give)")
case("N1f", "same loads, bank full", V_FULL,
     [("dish 60 W", i_dish(V_FULL)), ("Pi 5 A", i_w(P_PI_IN, V_FULL)), ("AudioMoth", i_w(P_AM_IN, V_FULL)), ("always-on", I_AON)], "normal")
case("N2", "N1 plus both spare outputs at 3.0 A (ASSUMED load)", V12,
     [("N1", CASES[1]["total"]), ("two spares", 2 * SP_LOAD_ASSUMED)], "normal if the spares are kept and used (D-025 proposes to cut them)")
case("N3", "blank MCU, force-on jumpers JP601 + JP1203 + JP1001 fitted, bank at the ladder's lowest opening voltage: dish 60 W, Pi at 5 A", V_LAD,
     [("dish 60 W", I_DISH_LAD), ("Pi 5 A", i_w(P_PI_IN, V_LAD)), ("always-on", I_AON)], "normal for the fallback state (ports, spares and AudioMoth are off with a blank MCU)")
F1 = case("F1", "dish branch held just under the breaker MAXIMUM (resistive fault at the plug, high-window part); Pi at 5 A, AudioMoth, always-on", V12,
          [("dish branch", BRK[2]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible: one fault, loads as designed")
case("F1t", "same on a TYPICAL part", V12,
     [("dish branch", BRK[1]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible")
case("F1m", "same on a MINIMUM part", V12,
     [("dish branch", BRK[0]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible")
case("F2", "dish branch just under the breaker maximum, Pi idle at 5 W (the interlock of section 6.3 in force)", V12,
     [("dish branch", BRK[2]), ("Pi 5 W", i_w(P_PI_IDLE, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible")
case("F2b", "dish branch just under the breaker maximum, Pi off", V12,
     [("dish branch", BRK[2]), ("always-on", I_AON)], "credible")
case("F3", "Pi rail held at the onset of its limit (9.8 A out, efficiency 0.90 ASSUMED), dish 60 W", V12,
     [("Pi rail at the limit", i_w(P_PI_EDGE[1], V12)), ("dish 60 W", i_dish(V12)), ("always-on", I_AON)], "credible: one fault (overload on the Pi harness or a hung peripheral)")
case("F4", "one spare output held just under its limit maximum, N1 loads", V12,
     [("spare", SP[2]), ("N1", CASES[1]["total"])], "credible only if the spares are kept")
case("F5", "blank MCU and force-on jumpers, dish branch just under the breaker maximum, Pi at 5 A, bank at 12.0 V", V12,
     [("dish branch", BRK[2]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("always-on", I_AON)], "credible: one fault in the fallback state")
case("F5l", "same with the bank at the ladder's lowest opening voltage", V_LAD,
     [("dish branch", BRK[2]), ("Pi 5 A", i_w(P_PI_IN, V_LAD)), ("always-on", I_AON)], "credible, bound")
case("F6", "dish branch at the breaker maximum AND the Pi rail at its limit", V12,
     [("dish branch", BRK[2]), ("Pi rail at the limit", i_w(P_PI_EDGE[1], V12)), ("always-on", I_AON)], "NOT credible as a design case: two independent faults")
case("F7", "every load-side limiter at its maximum at once (dish, Pi rail, both spares)", V12,
     [("dish branch", BRK[2]), ("Pi rail at the limit", i_w(P_PI_EDGE[1], V12)), ("two spares", 2 * SP[2]), ("always-on", I_AON)], "NOT credible: four faults; a bound for the VLOAD copper only")
case("F8", "as netlisted only: pack A pushing current into a wing pack through a closed port, held just under the port's trip maximum; no other load", V12,
     [("port, bus to pack", PORT_TRIP_CHG[2]), ("always-on", I_AON)], "needs a port closed onto a low wing pack (firmware against PWR-028) or a wing cell failing while docked; the ideal-diode class of D-026 removes the path")
CASE = {c["id"]: c for c in CASES}


# ---- how much of the bank current passes F301
def share_a(n_wings, r_pack, worst=True):
    ra = (A_PATH[0] if worst else A_PATH[1]) + r_pack
    rw = (W_PATH[1] if worst else W_PATH[0]) + r_pack
    return (1 / ra) / (1 / ra + n_wings / rw)


SHARES = [
    ("pack A alone on the bus (no wing docked, or ports open: every port is open with a blank MCU)", 1.0, "as netlisted"),
    ("A + one wing, worst split, 0 ohm packs (bound)", share_a(1, 0.0), "as netlisted"),
    ("A + two wings, worst split, 0 ohm packs (bound)", share_a(2, 0.0), "as netlisted"),
    ("A + two wings, worst split, 50 mohm packs (ASSUMED)", share_a(2, R_PACK), "as netlisted"),
    ("A + two wings, best split for A, 0 ohm packs", share_a(2, 0.0, worst=False), "as netlisted"),
    ("two A packs, one fuse each, worst split, 0 ohm packs (`two_pack_a.md` 2.1)", TWO_A_SHARE["full spread, 0 ohm packs"], "second input, NOT netlisted"),
    ("two A packs, one fuse each, equal split", TWO_A_SHARE["equal"], "second input, NOT netlisted"),
]
check("A16", "every share of the bank current through F301 is between 0 and 1, and 'A alone' is the largest", all(0 < s <= 1 for _, s, _ in SHARES) and max(s for _, s, _ in SHARES) == 1.0)
for c in CASES:
    p = [fuse_eval(c["total"], FUSE_A, t)[0] for t in (T_BENCH, T_TYP, T_WORST)]
    check("A9", f"case {c['id']}: per cent of the re-rated fuse rises with air temperature ({p[0]:.0f} / {p[1]:.0f} / {p[2]:.0f} %)", p[0] < p[1] < p[2])


# ---- contacts
def derate(t, tlim):
    """Share of the maker's 30 C-rise figure that keeps air + rise at or under the terminal's limit, rise taken as proportional to I^2
    [calc; the model is ASSUMED: no maker curve of current against ambient is on file]."""
    return min(1.0, math.sqrt(max(0.0, tlim - t) / RISE_C))


def contact_temp(i, full, t):
    return t + RISE_C * (i / full) ** 2


def ct_phrase(i, full, tlim=105.0):
    """Contact temperature at current i in the typical-day and worst-column air, with the verdict against the terminal's limit."""
    a, b = contact_temp(i, full, T_TYP), contact_temp(i, full, T_WORST)
    va = "inside" if a <= tlim else f"**{a - tlim:.0f} C over**"
    vb = "inside" if b <= tlim else f"**{b - tlim:.0f} C over**"
    return f"{a:.0f} C in {T_TYP:.0f} C air ({va} the {tlim:.0f} C limit), {b:.0f} C in {T_WORST:.0f} C air ({vb})"


check("A17", "a 105 C terminal needs no temperature derating at the ground truth's 45 C (so 0.8 x the maker figure is the INT-003 limit there)",
      derate(45.0, HCS_TLIM) == 1.0 and derate(45.0, UF3_TLIM) == 1.0)

# ---- copper rows: read state/calcs/trace_widths.md and check the copied formula against it
TW = {}
for line in (HERE / "trace_widths.md").read_text().splitlines():
    m = re.match(r"\| (.+?) \| ([0-9.]+) A \| .*? \| ([0-9.]+ mm) \| ([0-9.]+ mm) \| ([0-9.]+ mm) \|", line)
    if m:
        TW[m.group(1)] = (float(m.group(2)), m.group(3))
for amps in (5.0, 7.3, 10.0, 10.4, 12.0, 15.0):
    rows = [w for (a, w) in TW.values() if a == amps]
    check("A7", f"copied IPC-2221B formula gives {wfmt(width_mm(amps))} at {amps:g} A; `trace_widths.md` says {rows[0] if rows else 'NO ROW'}", bool(rows) and rows[0] == wfmt(width_mm(amps)))


def tw_row(prefix):
    for k, v in TW.items():
        if k.startswith(prefix):
            return v
    raise SystemExit(f"trace_widths.md has no row starting '{prefix}'")


ROW_BATA_P = tw_row("Battery A lead, pack + to the fuse")
ROW_BATA_F = tw_row("Battery A after the fuse")
ROW_BUS = tw_row("VBAT bus, hub to ports")
ROW_VLOAD = tw_row("Load bus after the load disconnect")
ROW_SL_C = tw_row("Starlink path, continuous")
ROW_SL_B = tw_row("Starlink path, breaker maximum")
ROW_PI_IN = tw_row("Load bus to Pi buck")
ROW_PI_5V = tw_row("Pi 5.1 V rail")
ROW_SP = tw_row("Spare output, each")
ROW_PORT = tw_row("B port, each: P1")
ROW_PORT_HI = tw_row("B port, each (earlier upper bound)")
ROW_PV = tw_row("PV input")
ROW_CHG = tw_row("Charger output: CHG_OUT")
ROW_AM = tw_row("AudioMoth USB supply")
check("A6", f"net `i` fields agree with the copper rows used: BATA_F {NET_I['BATA_F']} = {ROW_BATA_F[0]:g}, VLOAD {NET_I['VLOAD']} = {ROW_VLOAD[0]:g}, SL_OUT {NET_I['SL_OUT']} = {ROW_SL_B[0]:g}, BAT_BANK {NET_I['BAT_BANK']} = {ROW_BUS[0]:g}",
      NET_I["BATA_F"] == ROW_BATA_F[0] and NET_I["VLOAD"] == ROW_VLOAD[0] and NET_I["SL_OUT"] == ROW_SL_B[0] and NET_I["BAT_BANK"] == ROW_BUS[0])
check("A6", f"B12 SL_OUT i = {NET_I['SL_OUT']} A covers the breaker maximum {BRK[2]:.2f} A to the first decimal", NET_I["SL_OUT"] >= round(BRK[2], 1))
check("A6", f"B03 BATA_F i = {NET_I['BATA_F']} A is the fuse rating {FUSE_A:g} A", NET_I["BATA_F"] == FUSE_A)


def finding(fid, item, lhs, rhs, text, source, basis="maker figure on file"):
    ok = lhs <= rhs
    FINDINGS.append({"id": fid, "item": item, "lhs_A": round(lhs, 2), "rhs_A": round(rhs, 2), "pass": ok, "rule": text, "source": source, "basis": basis})
    return ok


# =====================================================================================================
# 4. OUTPUT
# =====================================================================================================
P("# Protection coordination: fuses, breakers, current limits, contacts, wire and copper on every power path (PRT-020)")
P("")
P("Generated by `state/calcs/protection_coordination.py`. Do not edit by hand. New file, 2 Dec 2026 (branch `overnight/2026-12-01`). **Calculation and proposal only: no intent file, netlist, SPEC, "
  "requirement or decision is changed, and PRT-020 is not marked passing.** [calc] = arithmetic in the script. [curve] = read from a rendered datasheet figure. ASSUMED = not on file, carried with a range. "
  "NOT ON FILE = searched for in the repo, not found. Nothing is measured. The script reads the block files and stops if a value it is built on has moved (section 9).")
P("")
P("Why this file exists: `state/CRITIC/2026-12-02_b12_direct_and_pv_surge.md` C1 and `state/CRITIC/2026-12-02_fallbacks_b12r2_checks.md` H1 found that the Starlink breaker's maximum plus the Pi can exceed "
  "the hot 10 A main fuse, and requirement PRT-020 (`state/requirements.json`) asks for the table. Open decision it feeds: `state/DECISIONS.md` D-012 item 2 (10 A or 15 A).")
P("")
f_typ, f_wst = rerate_lpm(T_TYP), rerate_lpm(T_WORST)
e_typ, e_wst = fuse_eval(F1, FUSE_A, T_TYP), fuse_eval(F1, FUSE_A, T_WORST)
P("## The short answer")
P("")
P(f"- **The review's finding is confirmed and is wider than stated.** With one pack carrying the bus, a dish-side fault held just under the breaker maximum ({BRK[2]:.2f} A) with the Pi at 5 A puts "
  f"**{F1:.2f} A** through F301: **{e_typ[0]:.0f} %** of the 10 A fuse at {T_TYP:.0f} C air and **{e_wst[0]:.0f} %** at {T_WORST:.0f} C. Both are at or above the sheet's 135 % row: the fuse opens in 0.75 to 120 s "
  f"(drawn line: {tfmt(e_typ[3])}), while the breaker never acts. The station is then dead until a person changes a fuse.")
e2 = fuse_eval(CASE["F2b"]["total"], FUSE_A, T_TYP)
e2w = fuse_eval(CASE["F2b"]["total"], FUSE_A, T_WORST)
P(f"- **The dish branch alone, with the Pi off, is already at {e2[0]:.0f} % of the hot fuse ({T_TYP:.0f} C) and {e2w[0]:.0f} % at {T_WORST:.0f} C** on a high-window part: at the edge of, and in the worst column inside, "
  "the band where the sheet promises neither holding nor opening. An interlock on the Pi does not by itself close the finding.")
e3 = fuse_eval(CASE["N3"]["total"], FUSE_A, T_TYP)
P(f"- **The fallback state has no fault margin at all.** Blank MCU, three force-on jumpers, bank low: the normal load is {CASE['N3']['total']:.2f} A = {e3[0]:.0f} % of the hot fuse ({fuse_eval(CASE['N3']['total'], FUSE_A, T_WORST)[0]:.0f} % in the worst column) and "
  f"{CASE['N3']['total'] / PACK_LIMIT * 100:.0f} % of the one pack that is then on the bus (the ports stay open with a blank MCU).")
P(f"- **The fuse does not protect its own header by rating, at either value.** J301 is {HCS_WTB[('18 AWG', 4)]:g} A (18 AWG, 4 circuits). A 10 A fuse may pass up to {1.35 * 10 * rerate_lpm(T_BENCH):.1f} A at room temperature without "
  f"being obliged to open; a 15 A fuse up to {1.35 * 15 * rerate_lpm(T_BENCH):.1f} A.")
P(f"- **Three more limiters sit above what they feed:** the Pi buck's limit ({PI_ONSET[1]:g} A out) against the two +5 V circuits of J1001 ({PI_ONSET[1] / 2:.1f} A each on {UF3_24CKT_20AWG:g} A contacts); a pack port's trip "
  f"({PORT_TRIP_CHG[2]:.2f} A) against a single dock pin if its twin is open ({DOCK_PIN_A:g} A); and the Starlink breaker against J1201 once the air is above about "
  f"{HCS_TLIM - RISE_C * (BRK[2] / HCS_WTB[('18 AWG', 2)]) ** 2:.0f} C (contact limit {HCS_TLIM:.0f} C including its own rise).")
P("- **No single change on file coordinates everything.** Section 6 gives the options with numbers; section 7 says which one I would take and what the owner has to rule on.")
P("")

# ----------------------------------------------------------------------------------------------------- inputs
P("## 0. Inputs and where they come from")
P("")
table(["Input", "Value", "Source"], [
    ["Box air, typical day", f"{T_TYP:.0f} C nominal, **{T_WORST:.0f} C worst column** (45 C outside); {T_TYP35:.0f} C at 35 C outside", "`thermal.md` section 3.3, row (iii)"],
    ["Box air, design-to", f"{T_DESIGN:.0f} C air, {T_BOARD:.0f} C board (a proposal there)", "`thermal.md` section 3.3, last bullets"],
    ["Box air, full board load with the Pi at 5 W", f"78 C nominal, {T_FULL_WORST:.0f} C worst column", "`thermal.md` section 3.3, row '(i) with the Pi at 5 W'. The rows with the Pi at 25 W (121 to 224 C) are called not real there and are not used"],
    ["F301 fuse", "Littelfuse 0891010, 10 A, 58 V DC, 1000 A; 7.59 mohm cold; I2t 102 A2s typ. 15 A part 0891015: 4.70 mohm, 198 A2s. Series: 2, 5, 7.5, 10, 15, 20, 25, 30 A", "`B03_hub.yaml` F301; `littelfuse_lpmini_0891.pdf` p.1 (Ratings table)"],
    ["F301 opening times", "110 %: 360,000 s minimum, no maximum; 135 %: 0.75 to 120 s; 200 %: 0.15 to 5 s; 350 %: 0.08 to 0.25 s; 600 %: 0.03 to 0.1 s", "same sheet p.1, 'Time-Current Characteristics' table"],
    ["F301 re-rating", "straight line, 110 % at -40 C, 95 % at 60 C, about 85.5 % at 123 C; recommended -40 to +125 C", "same sheet p.2 'Temperature Rerating Curve' [curve]; p.1"],
    ["F301 drawn time-current line", "10 A: 117 % at 900 s, 121 % at 30 s, 128 % at 10 s, 137 % at 5 s, 175 % at 1 s. 15 A: 116 % at 900 s, 125 % at 120 s, 131 % at 30 s, 136 % at 10 s, 173 % at 1 s", "same sheet p.1 'Time-Current Characteristic Curves' [curve], traced at 500 dpi; line width 1.8 % of current; taken as typical at room temperature (ASSUMED: the sheet does not say)"],
    ["F301 holder", f"Keystone 3557-2, UL {HOLDER_A:g} A, -50 to +145 C; no temperature-rise figure", "`fuses_lowprofile.md` section 2 (Keystone catalog p.42)"],
    ["F201 fuse", f"Littelfuse 0451010.MRL, 10 A, 125 V; {F451_ROWS}; re-rating 100 % at 25 C to about 91 % at 125 C, 'in addition to the standard derating of 25% for continuous operation'", "`B02_pv_input.yaml` F201; `littelfuse_451_453.pdf` p.1, p.3 [curve]"],
    ["Starlink switch", f"R1201 {RSENSE * 1e3:g} mohm, R1202 {RSET:g} R, R1204 {RILIM / 1e3:g} k, R1203 {RISCP:g} R, C1205 {CTMR * 1e9:g} nF. Breaker **{BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A** for {BRK_T_MS[0]:.2f} / {BRK_T_MS[1]:.2f} / {BRK_T_MS[2]:.2f} ms, retry {RETRY_S} s; fast trip {FAST[0]:.2f} / {FAST[1]:.2f} / {FAST[2]:.2f} A in {T_HARD_SHORT_US[0]:g} us typ / {T_HARD_SHORT_US[1]:g} us max. A breaker, not a limiter",
     "`B12_starlink.yaml`; `lm74910-q1.md` sections 5, 8 (datasheet p.7, p.8, p.10, p.19 eq. 3, p.20 eq. 4, p.22 eq. 6); `starlink_direct.md` 3.2"],
    ["Pi buck", f"TPS56837, MODE 10 k: valley limit {PI_VALLEY[0]:g} / {PI_VALLEY[1]:g} / {PI_VALLEY[2]:g} A; acts at {PI_ONSET[0]:g} to {PI_ONSET[1]:g} A of load; peak limit 12.75 / 15 / 17.25 A. {PI_HICCUP}", "`B10_pi.yaml` R1001; `tps56837.md` (datasheet p.5, p.6, p.13, p.15); `pi_rail.md` sections 4, 10"],
    ["Pi rail power at the bus", f"{P_PI_IN:.1f} W at 5 A ({PI_VOUT} V, 96 %); at the limit's onset {P_PI_EDGE[1]:.1f} W with 0.90 ASSUMED ({P_PI_EDGE[2]:.1f} to {P_PI_EDGE[0]:.1f} W for 0.96 to 0.85)", "`pi_rail.md` section 11 (Figure 7-2, p.21); efficiency at 9.8 A NOT ON FILE"],
    ["Spare outputs", f"TPS16630, R(ILIM) {R1301_K:g} k: limit {SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A held {SP_HOLD_MS[0]:g} / {SP_HOLD_MS[1]:g} / {SP_HOLD_MS[2]:g} ms, then latched off; fast trip at twice the limit", "`B13_spares.yaml`; `spares.md` sections 1, 5 (tps1663 p.8, p.10, p.20 eq. 6)"],
    ["AudioMoth switch", f"TPS2553, R1401 {R1401_K:g} k: {AM[0]:.0f} / {AM[1]:.0f} / {AM[2]:.0f} mA, constant current; fed from +5V_PI", "`B14_audiomoth.yaml` header (tps2553 p.16, p.17, p.20)"],
    ["Pack ports", f"hardware trip, latched: bus to pack {PORT_TRIP_CHG[0]} / {PORT_TRIP_CHG[1]} / {PORT_TRIP_CHG[2]} A, pack to bus {PORT_TRIP_DIS[0]} / {PORT_TRIP_DIS[1]} / {PORT_TRIP_DIS[2]} A; gate off {PORT_OFF_US[0]:g} to {PORT_OFF_US[1]:g} us after the fault starts (loop ASSUMED there)", "`port_switch.md` sections 3, 5"],
    ["Reverse-battery stage U301 and load disconnect U601", "LM74502: **no current limit, no current sense, no short-circuit protection**", "`lm74502.md` concern 1 (datasheet p.19)"],
    ["Charger", f"charge ceiling {ICHG_DEF[0]:.2f} / {ICHG_DEF[1]:.2f} / {ICHG_DEF[2]:.2f} A by default, {ICHG_HI[1]:.2f} typ / {ICHG_HI[2]:.2f} A max with CHG_ICHG_HI; input limit {CHG_IN_LIMIT[0]} / {CHG_IN_LIMIT[1]} / {CHG_IN_LIMIT[2]} A", "`B01_charger.yaml` R114, R115; `bq25756.md` 5.2 (p.8, p.24); `charger_bq25756.md` sections 2, 3"],
    ["Packs", f"LF-H1P6S4R2WRH-V1: {PACK_LIMIT:g} A protection + 7 A polyswitch, 18 AWG leads 152 mm, cut-off 'set at >= 8 V'. Thresholds, delays, reset behaviour, short-circuit current: NOT ON FILE", "`two_pack_a.md` section 0 (DECISIONS D-018, D-021, D-022 item 5; CAD_SYNC exchange 13); no pack datasheet"],
    ["Dish", f"12 to 48 V, {P_DISH_MAX:g} W maximum, 25 to 40 W average; design current {P_DISH_MAX / V_DISH_MIN:.2f} A. Start-up current, behaviour under 12 V, plug and cable rating: NOT ON FILE", "`starlink_direct.md` sections 0, 2, 9"],
    ["Path resistances", f"pack A to BAT_BANK {A_PATH[0]} to {A_PATH[1]} mohm; wing pack to BAT_BANK {W_PATH[0]} to {W_PATH[1]} mohm; pack internal resistance {R_PACK:g} mohm ASSUMED", "`two_pack_a.md` section 0; `thermal.md` line 39"],
    ["Connector figures", "per contact, 30 C rise over room ambient, all circuits powered; 'PCB trace design may greatly affect temperature rise'; 'appropriate de-rating is required' for higher ambient, with no curve given", "Molex PS-45750-001 rev D2 p.9; PS-43045-001 p.8; JST GH p.1 (through `connectors.md`)"],
    ["Derating rule", "connectors, fuses, inductors and FETs at or under 80 % of rated current at 45 C inside the box; terminals at or under 80 % of the maker's derated figure for the wire gauge", "ground truth 16.1, 1.3; INT-003"],
    ["Copper widths", "IPC-2221B, 20 C rise, outer 1 oz", "`trace_widths.md` (formula copied here and checked against its rows)"],
])
P("Inputs that disagree with each other, found while reading (reported, not fixed here):")
P("")
P(f"- `B03_hub.yaml` net BATA_P says '20 AWG, pack limit 7.3 A' (the D-015 pack); the J301 line of the same file says two 18 AWG leads (the D-018 pack); `two_pack_a.md` section 0 has the present LF-H pack at 7 A on 18 AWG. "
  f"This file uses 7 A and 18 AWG. On 20 AWG the J301 figure would be {HCS_WTB[('20 AWG', 4)]:g} A, not {HCS_WTB[('18 AWG', 4)]:g} A.")
P(f"- `pi_rail.md` section 10 puts the most the buck can take from the bus at 36 W (3.4 V x 9.8 A / 0.9). At the onset of the limit the output is still in regulation at {PI_VOUT} V, so the figure is "
  f"{PI_VOUT} x {PI_ONSET[1]} / 0.9 = **{P_PI_EDGE[1]:.1f} W** [calc]. This file uses the higher figure.")
P(f"- `B12_starlink.yaml` R1204 note compares the breaker with the fuse's 135 % point as 13.5 A. That is the cold figure; hot it is {1.35 * FUSE_A * f_typ:.1f} A ({T_TYP:.0f} C) to {1.35 * FUSE_A * f_wst:.1f} A ({T_WORST:.0f} C).")
P("- `battery_side.md` 1.1 and 1.2 are for the PR-CU-R567 pack and the removed boost (66 W, 17.6 A fast trip). Its fuse rows are superseded by section 2 here for the Starlink path; its bus-side fault table still stands.")
P(f"- `_shared.yaml` VLOAD i = {NET_I['VLOAD']} A is below case F1 ({F1 - I_AON:.1f} A on VLOAD), as the net's own note and review M3 say.")
P("")

# ----------------------------------------------------------------------------------------------------- 1. tree
P("## 1. Power paths as netlisted today")
P("")
P("One battery input (J301 / F301). The wing packs come in through the two ports. The loads hang on VLOAD behind the load disconnect. Width = outer 1 oz row of `trace_widths.md`.")
P("")
P("```")
P(f"PACK A  LF-H, {PACK_LIMIT:g} A protection + 7 A polyswitch (thresholds NOT ON FILE)")
P(f" |  leads {PACK_LEAD[0]}, {PACK_LEAD[1] * 1e3:.0f} mm each")
P(f" J301  Mini-Fit 39-30-1040, circuits 3 (+) and 1 (-): {HCS_WTB[('18 AWG', 4)]:g} A per contact (HCS, 18 AWG, 4 circuits)")
P(f" |  BATA_P                          copper row {ROW_BATA_P[0]:g} A, {ROW_BATA_P[1]}")
P(f" F301  0891010 10 A in Keystone 3557-2 ({HOLDER_A:g} A)        <-- the only fuse on the battery side of the board")
P(f" |  BATA_F, HUB_RB_SRC              copper row {ROW_BATA_F[0]:g} A, {ROW_BATA_F[1]}")
P(" U301 + Q301 / Q302  reverse-battery stage: NO current limit")
P(f" |  BAT_BANK ======================= copper row {ROW_BUS[0]:g} A, {ROW_BUS[1]}")
P(f" |    |-- PORT 1: R401, Q401/Q402, trip +/-{PORT_TRIP_CHG[1]} A ({PORT_TRIP_DIS[0]} to {PORT_TRIP_CHG[2]}), latched, microseconds; copper row {ROW_PORT[0]:g} A, {ROW_PORT[1]}")
P(f" |    |      J401 Mini-Fit 39-30-1020: {HCS_WTB[('16 AWG', 2)]:g} A (HCS, 16 AWG) -- harness 16 AWG 0.3 m -- dock, 2 pins per pole, {DOCK_PIN_A:g} A per pin")
P(f" |    |      -- WING PACK 1 ({PACK_LIMIT:g} A + polyswitch; an inline fuse inside the wing is the enclosure side's plan, rating not decided on file)")
P(" |    |-- PORT 2: the same (R431, Q431/Q432, J431) -- WING PACK 2")
P(" |  R501 1 mohm (INA228)")
P(f" VBAT_SYS ========================== copper row {ROW_BUS[0]:g} A, {ROW_BUS[1]}")
P(f" |    |-- CHARGER OUTPUT (a source): ceiling {ICHG_DEF[1]:.2f} A default, {ICHG_HI[2]:.2f} A max; copper row {ROW_CHG[0]:g} A, {ROW_CHG[1]}")
P(f" |    |      fed by PV: J201 Mini-Fit 39-30-1060 ({HCS_WTB[('16 AWG', 6)]:g} A, HCS 16 AWG) -- F201 0451010 10 A -- PV_POS; string about {PV_ISC:g} A; copper row {ROW_PV[0]:g} A, {ROW_PV[1]}")
P(f" |    |-- ALWAYS-ON SUPPLY input, {I_AON} A (also fed from PV)")
P(" U601 + Q601 / Q602  load disconnect: NO current limit")
P(f" |  VLOAD ========================== copper row {ROW_VLOAD[0]:g} A, {ROW_VLOAD[1]}     <-- no fuse and no limit of its own")
P(f" |    |-- STARLINK: U1201 breaker {BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A for {BRK_T_MS[0]:.2f} to {BRK_T_MS[2]:.2f} ms, fast trip {FAST[0]:.1f} to {FAST[2]:.1f} A; copper rows {ROW_SL_C[0]:g} A {ROW_SL_C[1]} / {ROW_SL_B[0]:g} A {ROW_SL_B[1]}")
P(f" |    |      JP1201 link -- J1201 Mini-Fit 39-30-1020: {HCS_WTB[('18 AWG', 2)]:g} A (HCS, 18 AWG) -- lead {DISH_LEAD[0]} -- barrel plug (rating NOT ON FILE) -- dish, {P_DISH_MAX / V_DISH_MIN:.2f} A design")
P(f" |    |-- PI BUCK U1001: valley limit {PI_VALLEY[0]:g} / {PI_VALLEY[1]:g} / {PI_VALLEY[2]:g} A, acts at {PI_ONSET[0]:g} to {PI_ONSET[1]:g} A out, hiccup on a short; input copper row {ROW_PI_IN[0]:g} A, {ROW_PI_IN[1]}")
P(f" |    |      JP1002 link -- ideal diode -- +5V_PI (row {ROW_PI_5V[0]:g} A, {ROW_PI_5V[1]}) -- J1001 Micro-Fit 14 circuits: 2 x +5 V, 3 x GND, {UF3_24CKT_20AWG:g} A per contact (20 AWG) -- Pi")
P(f" |    |      |-- AUDIOMOTH U1401: {AM[0]:.0f} / {AM[1]:.0f} / {AM[2]:.0f} mA -- J1401 JST GH, {GH_A:g} A (AWG 26); copper row {ROW_AM[0]:g} A, {ROW_AM[1]}")
P(f" |    |-- SPARE 1 U1301: limit {SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A for up to {SP_HOLD_MS[2]:g} ms, then latched off -- J1301 Micro-Fit 2 circuits, {UF3_2CKT_20AWG:g} A (20 AWG); copper row {ROW_SP[0]:g} A, {ROW_SP[1]}")
P(" |    |-- SPARE 2 U1302: the same -- J1302")
P("```")
P("")
rows = [
    ["Pack A", "pack protection + polyswitch (off the board)", f"{PACK_LIMIT:g} A / NOT ON FILE / NOT ON FILE", "NOT ON FILE", "its own 18 AWG leads; J301", "see J301", "-"],
    ["F301", "blade fuse 10 A", f"holds {1.10 * FUSE_A * f_wst:.1f} A hot ({T_WORST:.0f} C) to {1.10 * FUSE_A * rerate_lpm(T_BENCH):.1f} A cold for 100 h; must open from {1.35 * FUSE_A * f_wst:.1f} A hot to {1.35 * FUSE_A * rerate_lpm(T_BENCH):.1f} A cold",
     "0.75 to 120 s at 135 %; 0.15 to 5 s at 200 %", f"J301 contacts, pack leads, BATA_P, BATA_F", f"J301 {HCS_WTB[('18 AWG', 4)]:g} A full, {RULE * HCS_WTB[('18 AWG', 4)]:.1f} A rule", f"{ROW_BATA_P[0]:g} A {ROW_BATA_P[1]}; {ROW_BATA_F[0]:g} A {ROW_BATA_F[1]}"],
    ["Port 1 / 2", "comparator + latch on a 2 mohm shunt", f"{PORT_TRIP_DIS[0]} / {PORT_TRIP_CHG[1]} / {PORT_TRIP_CHG[2]} A", f"{PORT_OFF_US[0]:g} to {PORT_OFF_US[1]:g} us, latched",
     "J401 / J431, harness 16 AWG, dock pins, wing pack leads", f"J401 {HCS_WTB[('16 AWG', 2)]:g} A full, {RULE * HCS_WTB[('16 AWG', 2)]:.1f} A rule; dock pin {DOCK_PIN_A:g} A, {DOCK_PIN_DERATED:g} A derated", f"{ROW_PORT[0]:g} A {ROW_PORT[1]} (trip level needs the {ROW_PORT_HI[0]:g} A row, {ROW_PORT_HI[1]})"],
    ["F201", "SMD fuse 10 A (PV)", "holds 10 A x re-rating for 4 h; continuous allowance 75 % of that", "5 s maximum at 200 %", "J201, PV copper; the string is the source", f"J201 {HCS_WTB[('16 AWG', 6)]:g} A full, {RULE * HCS_WTB[('16 AWG', 6)]:.1f} A rule", f"{ROW_PV[0]:g} A {ROW_PV[1]}"],
    ["Charger U101", "regulated source", f"{ICHG_DEF[0]:.2f} / {ICHG_DEF[1]:.2f} / {ICHG_DEF[2]:.2f} A default; {ICHG_HI[2]:.2f} A max ceiling", "continuous", "CHG_OUT, VBAT_SYS, the pack leads in charge", "-", f"{ROW_CHG[0]:g} A {ROW_CHG[1]}"],
    ["U301, U601", "none", "no limit", "-", "nothing", "-", f"{ROW_BUS[0]:g} A {ROW_BUS[1]}; {ROW_VLOAD[0]:g} A {ROW_VLOAD[1]}"],
    ["U1201 Starlink", "timed breaker + fast trip, auto retry", f"{BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A; fast {FAST[0]:.2f} / {FAST[1]:.2f} / {FAST[2]:.2f} A", f"{BRK_T_MS[0]:.2f} / {BRK_T_MS[1]:.2f} / {BRK_T_MS[2]:.2f} ms; fast {T_HARD_SHORT_US[0]:g} us typ, {T_HARD_SHORT_US[1]:g} us max; retry {RETRY_S} s",
     "J1201, 18 AWG lead, barrel plug, dish", f"J1201 {HCS_WTB[('18 AWG', 2)]:g} A full, {RULE * HCS_WTB[('18 AWG', 2)]:.1f} A rule", f"{ROW_SL_C[0]:g} A {ROW_SL_C[1]}; {ROW_SL_B[0]:g} A {ROW_SL_B[1]}"],
    ["U1001 Pi buck", "cycle-by-cycle valley limit, hiccup under 65 %", f"{PI_ONSET[0]:g} A (min part) to {PI_ONSET[1]:g} A (max part) of load", "256 us to hiccup, 49 ms off, retries for ever",
     "J1001 +5 V and GND circuits, harness, Pi", f"J1001 {UF3_24CKT_20AWG:g} A per contact, {RULE * UF3_24CKT_20AWG:.1f} A rule", f"{ROW_PI_5V[0]:g} A {ROW_PI_5V[1]}"],
    ["U1401 AudioMoth", "constant-current switch", f"{AM[0]:.0f} / {AM[1]:.0f} / {AM[2]:.0f} mA", "2 us typ; thermal shutdown in limit", "J1401, AWG 26 lead", f"{GH_A:g} A full, {RULE * GH_A:.1f} A rule", f"{ROW_AM[0]:g} A {ROW_AM[1]}"],
    ["U1301 / U1302 spares", "current limit, then latch-off", f"{SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A", f"{SP_HOLD_MS[0]:g} / {SP_HOLD_MS[1]:g} / {SP_HOLD_MS[2]:g} ms in limit; fast trip 2.2 to 4.5 us", "J1301 / J1302, 20 AWG lead", f"{UF3_2CKT_20AWG:g} A full, {RULE * UF3_2CKT_20AWG:.1f} A rule", f"{ROW_SP[0]:g} A {ROW_SP[1]}"],
]
table(["Protector", "Kind", "Level min / typ / max", "Time", "What it protects", "Contact figure: full, 80 % rule at 45 C", "Copper row"], rows)
P("Where the undecided changes would alter this tree:")
P("")
P(f"- **Second battery A input** (`two_pack_a.md` option (i); D-021 item 4, D-022 item 5): a second J3xx header, a second 10 A fuse and a second stage. Each fuse then sees its pack's share of the bank current "
  f"({TWO_A_SHARE['equal'] * 100:.0f} % equal, up to {TWO_A_SHARE['full spread, 0 ohm packs'] * 100:.0f} % on the worst split) instead of all of it. With one A pack absent, cut out or tripped it is this file again.")
P("- **Pack isolation, class A1** (D-026 item 2; `pack_isolation_a2.md` section 1): every pack reaches the load bus through its own ideal diode and is charged through another. Current can then no longer flow from the bus "
  "back into a pack lead except from the charger, so case F8 and the bus-side fault rows of `battery_side.md` 1.1 go away. The discharge direction is the same picture with the same fuses (F301, F321 = 0891010 in that proposal): "
  "sections 2 to 4 stand, except that the split of 2.3 gets the diode FETs' resistance added to every path (not re-run here).")
P("- **The boost, if it returns** (D-026 item 1): the Starlink branch current and its breaker have to be derived again; this file is then void for B12.")
P("- **Spares cut** (D-025 cut 1): the two spare rows and cases N2 and F4 disappear.")
P("")

# ----------------------------------------------------------------------------------------------------- 2. fuses
P("## 2. F301 against what its downstream limiters let through")
P("")
P("### 2.1 The fuse, re-rated for the box air")
P("")
P("Method [calc]: every row of the sheet's opening table is applied to the re-rated current (rating x curve), as `battery_side.md` 1.1 did. The sheet does not say this in words; it is the usual reading of a re-rating curve.")
P("")
rows = []
for t in TEMPS:
    f = rerate_lpm(t)
    note = {T_BENCH: "bench", T_TYP35: "typical day, 35 C outside", T_TYP: "**typical day, nominal**", T_DESIGN: "design-to air", T_BOARD: "design-to board", T_WORST: "**typical day, worst column**",
            T_FULL_WORST: "full board load, Pi 5 W, worst column"}[t]
    rows.append([f"{t:.0f} C ({note})", f"{f * 100:.1f} %"] + [f"{r * f * k:.2f}" for r in (10, 15) for k in (RULE, 1.0, 1.10, 1.35)])
table(["Air at the fuse", "Re-rating", "10 A: 80 % rule (A)", "10 A: 100 % (A)", "10 A: 110 %, holds 100 h (A)", "10 A: 135 %, opens in 0.75 to 120 s (A)",
       "15 A: 80 % rule (A)", "15 A: 100 % (A)", "15 A: 110 % (A)", "15 A: 135 % (A)"], rows)
P(f"- The fuse sits on the board, in its own heat ({LPM_RCOLD[10]} mohm cold: {7.0 ** 2 * LPM_RCOLD[10] / 1e3:.2f} W at 7 A, more hot). The air at the fuse is at least the box air; how much warmer is NOT ON FILE (no layout). "
  f"The {T_BOARD:.0f} C row is the board figure `fuses_lowprofile.md` designs to.")
P("- Between the 110 % and 135 % rows the sheet promises nothing in either direction. Below 110 % it promises 100 hours, not for ever. 'Hot holding current' in this file means the 110 % column; the continuous design limit is the 80 % column (ground truth 16.1).")
P(f"- The drawn 10 A line runs out to the left at about 115 to 117 % (it is vertical there at 1000 s, the end of the chart): a typical 10 A fuse carries about {1.16 * FUSE_A * f_typ:.1f} A at {T_TYP:.0f} C for more than a quarter of an hour, and not much more.")
P("")
P("### 2.2 What the limiters let through, case by case, with pack A alone on the bus")
P("")
P("Why 'A alone': it is the worst case for F301, it is every case in which the wings are away, empty or tripped, and it is always the case with a blank MCU, because a port closes only on a firmware arm pulse (`port_switch.md` section 4). "
  "Loads are constant power; the dish below 12 V is ASSUMED to stay at 60 W (`starlink_direct.md` section 2). A branch 'held just under' its breaker is a resistive or partial fault that the breaker carries for ever; nothing else in hardware ends it.")
P("")
rows = []
for c in CASES:
    parts = " + ".join(f"{x:.2f}" for _, x in c["parts"])
    rows.append([c["id"], c["text"], f"{c['v']:.2f}", parts, f"**{c['total']:.2f}**", f"{c['total'] / PACK_LIMIT * 100:.0f} %",
                 fuse_cell(c["total"], FUSE_A, T_BENCH), fuse_cell(c["total"], FUSE_A, T_TYP), fuse_cell(c["total"], FUSE_A, T_WORST), c["credible"]])
table(["Case", "What", "Bank (V)", "Parts (A)", "Total through F301 (A)", f"Of one pack's {PACK_LIMIT:g} A", f"10 A fuse at {T_BENCH:.0f} C", f"at {T_TYP:.0f} C", f"at {T_WORST:.0f} C", "Credible?"], rows)
P("Reading it:")
P("")
n1 = CASE["N1"]["total"]
P(f"- **Normal use (N1), one pack: {n1:.2f} A is {fuse_eval(n1, FUSE_A, T_TYP)[0]:.0f} % of the hot fuse at {T_TYP:.0f} C and {fuse_eval(n1, FUSE_A, T_WORST)[0]:.0f} % at {T_WORST:.0f} C: at and over the 80 % rule**, and "
  f"{n1 / PACK_LIMIT * 100:.0f} % of the pack's {PACK_LIMIT:g} A. This is RISK R-009 seen from the fuse. With the bank full (N1f) it is {CASE['N1f']['total']:.2f} A.")
P(f"- **F1 is the review's case and it is worse hot than cold:** {F1:.2f} A. A typical part (F1t, {CASE['F1t']['total']:.2f} A) is in the band where nothing is promised; only a minimum part (F1m, {CASE['F1m']['total']:.2f} A) is inside the re-rated rating.")
P(f"- **F2 and F2b: holding the Pi down does not rescue a high-window part.** {CASE['F2']['total']:.2f} A with an idle Pi, {CASE['F2b']['total']:.2f} A with the Pi off.")
P(f"- **F3: the Pi branch is the second limiter above the fuse's rule**, {CASE['F3']['total']:.2f} A with the dish at 60 W. With the efficiency range of section 0 it is "
  f"{i_w(P_PI_EDGE[2], V12) + i_dish(V12) + I_AON:.2f} to {i_w(P_PI_EDGE[0], V12) + i_dish(V12) + I_AON:.2f} A.")
P(f"- **N3 / F5 / F5l, the fallback state:** the normal load at the bottom of the ladder is already {CASE['N3']['total']:.2f} A (the dish alone, {I_DISH_LAD:.2f} A, is above the breaker minimum {BRK[0]:.2f} A, so a low-window part cycles first). "
  f"With a fault on top, a maximum part is at {fuse_eval(CASE['F5']['total'], FUSE_A, T_TYP)[0]:.1f} to {fuse_eval(CASE['F5l']['total'], FUSE_A, T_WORST)[0]:.0f} % of the hot fuse; a typical part "
  f"({BRK[1] + i_w(P_PI_IN, V12) + I_AON:.2f} A at 12.0 V, {BRK[1] + i_w(P_PI_IN, V_LAD) + I_AON:.2f} A at {V_LAD} V) is at {fuse_eval(BRK[1] + i_w(P_PI_IN, V12) + I_AON, FUSE_A, T_TYP)[0]:.0f} to "
  f"{fuse_eval(BRK[1] + i_w(P_PI_IN, V_LAD) + I_AON, FUSE_A, T_WORST)[0]:.0f} %, in the band where nothing is promised.")
P(f"- Whether the fuse really sees these currents from ONE pack depends on that pack: every row above {PACK_LIMIT:g} A is above its protection figure. Its trip threshold, delay and reset behaviour are NOT ON FILE, and so is the polyswitch's trip time. "
  "Three devices can end F1: the pack's protection (may or may not come back by itself), the polyswitch (resets when it cools), the fuse (needs a person). Nothing on file says which is first. The fuse must be assumed.")
P(f"- Millisecond let-through is not the problem: the fast-trip maximum for the longest breaker time is {FAST[2] ** 2 * BRK_T_MS[2] / 1e3:.2f} A2s, {FAST[2] ** 2 * BRK_T_MS[2] / 1e3 / LPM_I2T[10] * 100:.1f} % of the 10 A fuse's {LPM_I2T[10]:g} A2s (typical), as `starlink_direct.md` 3.3 found.")
P("")
P("### 2.3 The same fault with more than one pack on the bus")
P("")
P(f"Case F1 ({F1:.2f} A at the bank) and N1 ({n1:.2f} A), split by path resistance (`two_pack_a.md` section 0 and 2.1). The split decides what each fuse and each pack sees.")
P("")
rows = []
for name, s, basis in SHARES:
    i1, i0 = F1 * s, n1 * s
    rows.append([name, basis, f"{s * 100:.0f} %", f"{i0:.2f}", f"{i1:.2f}", f"{i1 / PACK_LIMIT * 100:.0f} %", fuse_cell(i1, FUSE_A, T_TYP), fuse_cell(i1, FUSE_A, T_WORST)])
table(["Bank", "Basis", "Share through one A fuse", "N1 through it (A)", "F1 through it (A)", f"F1 against that pack's {PACK_LIMIT:g} A", f"10 A fuse, F1, {T_TYP:.0f} C", f"F1, {T_WORST:.0f} C"], rows)
s2 = share_a(2, 0.0)
P(f"- With both wings docked the fuse holds on the bound ({F1 * s2:.2f} A, {fuse_eval(F1 * s2, FUSE_A, T_WORST)[0]:.0f} % at {T_WORST:.0f} C), but pack A is then asked for {F1 * s2 / PACK_LIMIT * 100:.0f} % of its figure. "
  "If a pack's protection drops it out, the others take its share, and the last one left is 'A alone' again. A held fault of this size is therefore not survivable on pack ratings unless the bank can give "
  f"{F1:.1f} A inside {PACK_LIMIT:g} A per pack: two packs sharing within {PACK_LIMIT / F1 * 100:.0f} % / {100 - PACK_LIMIT / F1 * 100:.0f} %, or three or more.")
P("- The wing packs are not behind F301: a fault current they feed passes the port (trip 9.4 to 10.7 A) and their own protection, not this fuse.")
P("")
P("### 2.4 Each limiter's maximum plus the other loads (the PRT-020 sentence, row by row)")
P("")
P(f"'Other loads' = case N1 without the branch in question, at {V12:g} V, pack A alone. Fuse columns: the 10 A fuse at the worst-column air ({T_WORST:.0f} C): 100 % = {FUSE_A * f_wst:.2f} A, 110 % = {1.10 * FUSE_A * f_wst:.2f} A.")
P("")
oth = others_n1(V12)
lim_rows = [
    ("U1201 Starlink breaker", BRK[2], oth, "F1"),
    ("U1001 Pi buck limit (bus current at its onset)", i_w(P_PI_EDGE[1], V12), i_dish(V12) + I_AON, "F3"),
    ("U1301 or U1302 spare limit", SP[2], n1, "F4"),
    ("U1401 AudioMoth limit (inside the Pi rail: 5 A + 0.56 A is under the buck's 6.6 A minimum onset)", i_w(P_AM_IN, V12), i_dish(V12) + i_w(P_PI_IN, V12) + I_AON, "N1"),
    ("Port 1 or 2 trip, bus to pack (as netlisted)", PORT_TRIP_CHG[2], n1, "F8 + N1"),
]
rows = []
for name, lim, other, cid in lim_rows:
    tot = lim + other
    ok100 = finding(f"C-F301-{cid.split()[0]}-100", f"F301 10 A at {T_WORST:.0f} C, 100 %", tot, FUSE_A * f_wst, f"{name}: maximum + other loads inside the fuse's re-rated rating at the worst-column air", "PRT-020; section 2.4")
    ok110 = finding(f"C-F301-{cid.split()[0]}-110", f"F301 10 A at {T_WORST:.0f} C, 110 %", tot, 1.10 * FUSE_A * f_wst, f"{name}: maximum + other loads inside the fuse's 110 % (100 h) point at the worst-column air", "review H1 closing condition; section 2.4")
    rows.append([name, f"{lim:.2f}", f"{other:.2f}", f"**{tot:.2f}**", "inside" if ok100 else "**OVER**", "inside" if ok110 else "**OVER**", fuse_cell(tot, FUSE_A, T_TYP), fuse_cell(tot, 15.0, T_WORST)])
table(["Limiter", "Its maximum at the bus (A)", "Other loads (A)", "Sum (A)", "10 A fuse, 100 % hot", "10 A fuse, 110 % hot", f"10 A fuse at {T_TYP:.0f} C", f"15 A fuse at {T_WORST:.0f} C"], rows)
P("- Three limiters can each, alone, with the other loads normal, take the 10 A fuse past its 110 % point: the Starlink breaker, a spare output and (as netlisted) a port. The Pi buck's limit stays under the 110 % point and over the rating.")
P(f"- The charge direction passes the same fuse: the default ceiling ({ICHG_DEF[2]:.2f} A max) is {ICHG_DEF[2] / (FUSE_A * f_wst) * 100:.0f} % of the hot fuse; the high ceiling ({ICHG_HI[2]:.2f} A max) into pack A alone would be "
  f"{ICHG_HI[2] / (FUSE_A * f_wst) * 100:.0f} % (over the 80 % rule, and {ICHG_HI[2] / 3.45 * 100:.0f} % of the pack's 3.45 A maximum charge current: `two_pack_a.md` section 0). Firmware sets that ceiling; hardware does not stop it.")
finding("C-F301-CHG-80", f"F301 10 A at {T_WORST:.0f} C, 80 % rule", ICHG_HI[2], RULE * FUSE_A * f_wst, "charger's high ceiling into pack A alone inside the fuse's 80 % rule", "ground truth 16.1; section 2.4")
finding("C-F301-N1-80", f"F301 10 A at {T_WORST:.0f} C, 80 % rule", n1, RULE * FUSE_A * f_wst, "normal design maximum N1 from pack A alone inside the fuse's 80 % rule", "ground truth 16.1; section 2.2")
P("")
P("### 2.5 F201, the PV fuse")
P("")
f451t, f451w = rerate_451(T_TYP), rerate_451(T_WORST)
P(f"- 0451010.MRL, 10 A. Re-rated: {10 * f451t:.2f} A at {T_TYP:.0f} C, {10 * f451w:.2f} A at {T_WORST:.0f} C. Littelfuse asks for a further 25 % for continuous operation (p.3 note 1): **{10 * f451t * F451_CONT:.2f} A and {10 * f451w * F451_CONT:.2f} A**.")
P(f"- Downstream limiter: the charger's input current limit, {CHG_IN_LIMIT[0]} / {CHG_IN_LIMIT[1]} / {CHG_IN_LIMIT[2]} A. Its maximum is {CHG_IN_LIMIT[2] / (10 * f451w * F451_CONT) * 100:.0f} % of the fuse's hot continuous allowance: "
  f"a limiter above its fuse on paper. The string cannot deliver it: about {PV_ISC:g} A short-circuit (a record; no panel datasheet on file), which is {PV_ISC / (10 * f451w * F451_CONT) * 100:.0f} % of the maker's hot continuous allowance and "
  f"{PV_ISC / (10 * f451w) * 100:.0f} % of the re-rated rating (inside the project's 80 % rule). The fuse never opens on string current (200 % = 20 A).")
P("- What F201 is for is a battery fed fault on the PV side; `B02_pv_input.yaml` F201 notes that its 50 A interrupting rating at 125 V DC does not cover that. Not a coordination matter; left with that note.")
finding("C-F201-ISC-CONT", f"F201 continuous allowance at {T_WORST:.0f} C", PV_ISC, 10 * f451w * F451_CONT, "string short-circuit current (record, about 6 A) inside the maker's continuous allowance", "F451 p.3 note 1")
finding("C-F201-ILIM-CONT", f"F201 continuous allowance at {T_WORST:.0f} C", CHG_IN_LIMIT[2], 10 * f451w * F451_CONT, "charger input limit maximum inside the maker's continuous allowance (the string cannot deliver it)", "F451 p.3 note 1; charger_bq25756.md section 3")
P("")

# ----------------------------------------------------------------------------------------------------- 3. contacts
P("## 3. Contacts and wire: normal load against the rule, let-through against the full figure")
P("")
P("Full figure = the maker's table (30 C rise over room ambient). Rule at 45 C = 0.8 x full (the ground truth's wording; a 105 C terminal needs no temperature derating at 45 C). "
  f"The box is not at 45 C, so two more columns derate the figure for the typical-day air ({T_TYP:.0f} C) and the worst column ({T_WORST:.0f} C) [calc: air + 30 C x (I / full)^2 kept at or under the terminal's limit; the I^2 model is ASSUMED, "
  "the maker gives no curve]. Let-through = the most the upstream protector carries without acting.")
P("")
CONTACTS = []


def contact(ref, what, full, tlim, normal, let, protector, wire, src):
    d_t, d_w = derate(T_TYP, tlim), derate(T_WORST, tlim)
    firm = "record in DECISIONS D-018, no datasheet" if ref.startswith("DOCK") else "maker figure on file"
    hot = "ASSUMED hot-air derating model" + ("; record, no datasheet" if ref.startswith("DOCK") else "")
    CONTACTS.append(dict(ref=ref, what=what, full=full, tlim=tlim, normal=normal, let=let, protector=protector, wire=wire, src=src, d_typ=d_t, d_wst=d_w))
    finding(f"C-{ref}-NORMAL-45", f"{ref} rule at 45 C", normal, RULE * full, f"{what}: normal load inside 80 % of the maker figure (INT-003)", src, firm)
    finding(f"C-{ref}-NORMAL-HOT", f"{ref} rule at {T_WORST:.0f} C", normal, RULE * full * d_w, f"{what}: normal load inside 80 % of the figure derated to {T_WORST:.0f} C air", src, hot)
    finding(f"C-{ref}-LET-FULL", f"{ref} full figure", let, full, f"{what}: let-through of {protector} inside the full figure (PRT-020)", src, firm)
    finding(f"C-{ref}-LET-HOT", f"{ref} figure at {T_WORST:.0f} C", let, full * d_w, f"{what}: let-through of {protector} inside the figure derated to {T_WORST:.0f} C air", src, hot)


F301_LET_10 = 1.35 * 10 * rerate_lpm(T_BENCH)     # just under this a cool 10 A fuse need not open
contact("J301", "battery A header, + and - (18 AWG, 4 circuits)", HCS_WTB[("18 AWG", 4)], HCS_TLIM, PACK_LIMIT, F301_LET_10, "F301 10 A: its 135 % point, cool, below which it need not open",
        f"pack leads {PACK_LEAD[0]}, {PACK_LEAD[1] * 1e3:.0f} mm", "HCS-PS p.9, p.12")
contact("J401", "dock port header, each (16 AWG, 2 circuits)", HCS_WTB[("16 AWG", 2)], HCS_TLIM, PACK_LIMIT, PORT_TRIP_CHG[2], "the port trip maximum", "harness 16 AWG, 0.3 m", "HCS-PS p.9, p.12")
split = DOCK_PIN_R[1] / (DOCK_PIN_R[0] + DOCK_PIN_R[1])
contact("DOCK-PIN", "dock pin, worst split of two (10 / 25 mohm ASSUMED)", DOCK_PIN_A, DOCK_TLIM, PACK_LIMIT * split, PORT_TRIP_CHG[2] * split, "the port trip maximum", "-", "DECISIONS D-018 record (no datasheet); port_switch.md 3a")
contact("DOCK-PIN-1", "dock pin with its twin open (single fault)", DOCK_PIN_A, DOCK_TLIM, PACK_LIMIT, PORT_TRIP_CHG[2], "the port trip maximum", "-", "DECISIONS D-018 record (no datasheet); port_switch.md 3a")
contact("J201", "PV header, + and - (16 AWG, 2x3)", HCS_WTB[("16 AWG", 6)], HCS_TLIM, PV_ISC, CHG_IN_LIMIT[2], "the charger's input limit maximum (the string gives about 6 A)", "16 AWG (D-014)", "HCS-PS p.9, p.12")
contact("J1201", "Starlink header (18 AWG, 2 circuits)", HCS_WTB[("18 AWG", 2)], HCS_TLIM, P_DISH_MAX / V_DISH_MIN, BRK[2], "the Starlink breaker maximum", f"lead {DISH_LEAD[0]}, {DISH_LEAD[1]:g} m in the old parts list", "HCS-PS p.9, p.12")
contact("J1001-5V", "Pi header, each of two +5 V circuits (20 AWG, 14 circuits)", UF3_24CKT_20AWG, UF3_TLIM, PI_I / 2, PI_ONSET[1] / 2, "the Pi buck's limit onset, maximum part", "20 AWG harness", "UF3-PS p.8 (24-circuit column), p.11")
contact("J1001-5V-1", "Pi header, one +5 V circuit with its twin open (single fault)", UF3_24CKT_20AWG, UF3_TLIM, PI_I, PI_ONSET[1], "the Pi buck's limit onset, maximum part", "20 AWG harness", "UF3-PS p.8, p.11")
contact("J1001-GND", "Pi header, each of three GND circuits", UF3_24CKT_20AWG, UF3_TLIM, PI_I / 3, PI_ONSET[1] / 3, "the Pi buck's limit onset, maximum part", "20 AWG harness", "UF3-PS p.8, p.11")
contact("J1301", "spare output header, each (20 AWG, 2 circuits)", UF3_2CKT_20AWG, UF3_TLIM, SP_LOAD_ASSUMED, SP[2], "the spare limit maximum", "20 AWG", "UF3-PS p.8, p.11")
contact("J1401", "AudioMoth header, VBUS (AWG 26)", GH_A, GH_TLIM, AM[1] / 1e3, AM[2] / 1e3, "the TPS2553 limit maximum", "AWG 26", "JST GH p.1")
rows = []
for c in CONTACTS:
    full, n, lt = c["full"], c["normal"], c["let"]
    hot_full = full * c["d_wst"]
    pc_hot = lambda x, lim: (f"{x / lim * 100:.0f} %" if lim > 0 else "no figure: the air is above the contact's limit") + (" **OVER**" if x > lim else "")
    rows.append([c["ref"], c["what"], f"{full:g}", f"{c['tlim']:.0f}", f"{RULE * full:.2f}", f"{RULE * full * c['d_typ']:.2f}", f"{RULE * hot_full:.2f}",
                 f"{n:.2f} = {n / (RULE * full) * 100:.0f} % / " + pc_hot(n, RULE * hot_full),
                 f"{lt:.2f} ({c['protector']})",
                 f"{lt / full * 100:.0f} %" + (" **OVER**" if lt > full else ""),
                 pc_hot(lt, hot_full),
                 f"{contact_temp(lt, full, T_TYP):.0f} / {contact_temp(lt, full, T_WORST):.0f} C",
                 c["src"]])
table(["Contact", "What", "Full (A)", "Limit incl. rise (C)", "Rule at 45 C (A)", f"Rule at {T_TYP:.0f} C (A)", f"Rule at {T_WORST:.0f} C (A)", f"Normal load (A): of the rule at 45 C / at {T_WORST:.0f} C",
       "Let-through (A)", "Of full", f"Of the figure at {T_WORST:.0f} C", f"Contact at the let-through, {T_TYP:.0f} / {T_WORST:.0f} C air", "Source"], rows)
P("Reading it:")
P("")
j12 = HCS_WTB[("18 AWG", 2)]
P(f"- **J1201:** normal load passes ({P_DISH_MAX / V_DISH_MIN:.2f} A against {RULE * j12:.1f} A). The breaker maximum is {BRK[2] / j12 * 100:.0f} % of the full figure: inside, by {j12 - BRK[2]:.2f} A, at room ambient. In {T_TYP:.0f} C air the contact held there is at "
  f"{contact_temp(BRK[2], j12, T_TYP):.0f} C; in {T_WORST:.0f} C air {contact_temp(BRK[2], j12, T_WORST):.0f} C against the {HCS_TLIM:.0f} C limit: **over**. On 16 AWG ({HCS_WTB[('16 AWG', 2)]:g} A) the same fault is {BRK[2] / HCS_WTB[('16 AWG', 2)] * 100:.0f} % and "
  f"{contact_temp(BRK[2], HCS_WTB[('16 AWG', 2)], T_WORST):.0f} C in {T_WORST:.0f} C air.")
P(f"- **J301:** the pack's {PACK_LIMIT:g} A is {PACK_LIMIT / (RULE * HCS_WTB[('18 AWG', 4)]) * 100:.0f} % of the rule at 45 C: inside. In {T_WORST:.0f} C air the same model puts it over. The fuse above it is rated higher than the contact "
  f"({FUSE_A:g} A against {HCS_WTB[('18 AWG', 4)]:g} A) and need not open below {F301_LET_10:.1f} A: between {HCS_WTB[('18 AWG', 4)]:g} A and that, only the pack's own protection stands in front of the contact (discharge), "
  f"or the port trips and the charger ceiling (current fed back from the bus, as netlisted: `battery_side.md` 1.1).")
P(f"- **J1001:** normal passes. The buck's limit lets {PI_ONSET[1] / 2:.1f} A through each +5 V contact for ever ({PI_ONSET[1] / 2 / UF3_24CKT_20AWG * 100:.0f} % of full), {PI_ONSET[1]:.1f} A through one if its twin is open, as `pi_rail.md` section 10 says. "
  "The Pi end of the harness (2.54 mm sockets on the header pins) has no rating on file.")
P(f"- **Dock pins:** inside on an even or the assumed worst split; with one pin open the port trip maximum is {PORT_TRIP_CHG[2] / DOCK_PIN_A * 100:.0f} % of a pin and the pin's limit is {DOCK_TLIM:.0f} C, below the worst-column air. "
  "Figures are a record, not a datasheet.")
P(f"- **If the Mini-Fit header pins are the 'formed brass' type** (limit {MF_FORMED_TLIM:.0f} C including the rise, MF-PS p.9; the drawing does not say, `connectors.md` concern 3) the figure at {T_TYP:.0f} C air falls to "
  f"{derate(T_TYP, MF_FORMED_TLIM) * 100:.0f} % of full ({j12 * derate(T_TYP, MF_FORMED_TLIM):.1f} A for J1201, {HCS_WTB[('18 AWG', 4)] * derate(T_TYP, MF_FORMED_TLIM):.1f} A for J301) and to nothing at {T_WORST:.0f} C. "
  "The table uses the HCS specification's 105 C. This needs the maker's answer.")
P("")
P("Wire. An ampacity for any of these leads is NOT ON FILE (no wire datasheet, no insulation temperature); the maker's contact figure is given per gauge 'with tinned copper stranded wire' and is the only gauge-related limit in the repo. "
  "Resistance and loss are from copper constants [calc].")
P("")
rows = []
for name, awg, length, normal, let, prot in [
    ("pack A leads (2)", PACK_LEAD[0], PACK_LEAD[1], PACK_LIMIT, F301_LET_10, "F301 135 % point, cool"),
    ("dock harness (2)", "16 AWG", 0.3, PACK_LIMIT, PORT_TRIP_CHG[2], "port trip maximum"),
    ("Starlink lead (2)", DISH_LEAD[0], DISH_LEAD[1], P_DISH_MAX / V_DISH_MIN, BRK[2], "breaker maximum"),
    ("Pi harness, one +5 V wire of two", "20 AWG", 0.1, PI_I / 2, PI_ONSET[1] / 2, "buck limit onset"),
    ("spare lead (2)", "20 AWG", 0.3, SP_LOAD_ASSUMED, SP[2], "spare limit maximum"),
    ("AudioMoth lead, VBUS", "26 AWG", 0.3, AM[1] / 1e3, AM[2] / 1e3, "TPS2553 maximum"),
]:
    r70 = wire_mohm_per_m(awg, 70.0)
    rows.append([name, awg, f"{length * 1e3:.0f} mm" + (" (ASSUMED)" if name.startswith(("Pi", "spare", "Audio")) else ""), f"{r70:.1f}", f"{normal:.2f}", f"{normal ** 2 * r70 / 1e3:.2f}", f"{let:.2f} ({prot})", f"{let ** 2 * r70 / 1e3:.2f}", "NOT ON FILE"])
table(["Wire", "Gauge", "Length each", "mohm per m at 70 C", "Normal (A)", "Loss, W per m of conductor", "Let-through (A)", "Loss at the let-through, W per m", "Ampacity"], rows)
P(f"- The dish's own barrel plug, socket and cable carry the same {BRK[2]:.1f} A in the held fault. **Their rating is NOT ON FILE** (`starlink_direct.md` section 9, Q3). That is the weakest known unknown on this path.")
P("")
P("Copper. Rows of `trace_widths.md` against the let-through (same formula for the widths that have no row):")
P("")
vload_f1 = F1 - I_AON
rows = [
    ["BATA_F, HUB_RB_SRC", f"{ROW_BATA_F[0]:g} A, {ROW_BATA_F[1]}", f"{1.10 * 10 * rerate_lpm(T_BENCH):.1f} A (10 A fuse, 110 % cool) / {F301_LET_10:.1f} A (135 %)", f"{wfmt(width_mm(1.10 * 10 * rerate_lpm(T_BENCH)))} / {wfmt(width_mm(F301_LET_10))}", "row is the fuse rating, not what the fuse holds"],
    ["VLOAD, HUB_LD_SRC", f"{ROW_VLOAD[0]:g} A, {ROW_VLOAD[1]}", f"{vload_f1:.1f} A (F1) / {CASE['F6']['total'] - I_AON:.1f} A (F6) / {CASE['F7']['total'] - I_AON:.1f} A (F7, bound)", f"{wfmt(width_mm(vload_f1))} / {wfmt(width_mm(CASE['F6']['total'] - I_AON))} / {wfmt(width_mm(CASE['F7']['total'] - I_AON))}", "**row below the single-fault case F1** (review M3)"],
    ["Starlink path", f"{ROW_SL_B[0]:g} A, {ROW_SL_B[1]}", f"{BRK[2]:.2f} A", wfmt(width_mm(BRK[2])), "row covers it"],
    ["Port, each", f"{ROW_PORT[0]:g} A, {ROW_PORT[1]}", f"{PORT_TRIP_CHG[2]:.2f} A", wfmt(width_mm(PORT_TRIP_CHG[2])), f"the {ROW_PORT_HI[0]:g} A row ({ROW_PORT_HI[1]}) covers it; the {ROW_PORT[0]:g} A row does not"],
    ["+5V_PI", f"{ROW_PI_5V[0]:g} A, {ROW_PI_5V[1]}", f"{PI_ONSET[1]:g} A", wfmt(width_mm(PI_ONSET[1])), "row is the load, not the limit"],
    ["Load bus to the Pi buck", f"{ROW_PI_IN[0]:g} A, {ROW_PI_IN[1]}", f"{i_w(P_PI_EDGE[1], V12):.1f} A at 12 V, {i_w(P_PI_EDGE[1], V_LAD):.1f} A at {V_LAD} V", f"{wfmt(width_mm(i_w(P_PI_EDGE[1], V12)))} / {wfmt(width_mm(i_w(P_PI_EDGE[1], V_LAD)))}", "row is the load, not the limit"],
    ["Spare output", f"{ROW_SP[0]:g} A, {ROW_SP[1]}", f"{SP[2]:.2f} A", wfmt(width_mm(SP[2])), "row covers it"],
    ["BAT_BANK, VBAT_SYS", f"{ROW_BUS[0]:g} A, {ROW_BUS[1]}", f"{F1:.1f} A (F1); two ports at their trip + charger ceiling {2 * PORT_TRIP_DIS[2] + ICHG_HI[2]:.1f} A (bound, `battery_side.md` 1.1)", f"{wfmt(width_mm(F1))} / {wfmt(width_mm(2 * PORT_TRIP_DIS[2] + ICHG_HI[2]))}", "row covers the single-fault case"],
]
table(["Net", "Row today", "Let-through", "Width for it, outer 1 oz", "Verdict"], rows)
finding("C-VLOAD-COPPER", "VLOAD copper row", vload_f1, ROW_VLOAD[0], "single-fault case F1 inside the VLOAD design current of trace_widths.md", "trace_widths.md; _shared.yaml VLOAD")
finding("C-BATAF-COPPER", "BATA_F copper row", 1.10 * 10 * rerate_lpm(T_BENCH), ROW_BATA_F[0], "what the 10 A fuse holds for 100 h (110 %, cool) inside the BATA_F design current", "trace_widths.md; B03 BATA_F")
finding("C-5VPI-COPPER", "+5V_PI copper row", PI_ONSET[1], ROW_PI_5V[0], "Pi buck limit onset inside the +5V_PI design current", "trace_widths.md; _shared.yaml +5V_PI")
finding("C-PORT-COPPER", "port copper row (7 A)", PORT_TRIP_CHG[2], ROW_PORT[0], "port trip maximum inside the port nets' design current", "trace_widths.md; B04 P1_PORT")
P("")

# ----------------------------------------------------------------------------------------------------- 4. list of non-coordination
P("## 4. Every place where a limiter does not coordinate with its fuse, contact, wire or copper")
P("")
bad = [f for f in FINDINGS if not f["pass"]]
table(["Check", "Rule", "Is (A)", "Limit (A)", "Against", "Limit rests on"], [[f["id"], f["rule"], f"{f['lhs_A']:.2f}", f"{f['rhs_A']:.2f}", f["item"], f["basis"]] for f in bad])
firm_bad = [f for f in bad if f["basis"] == "maker figure on file"]
P(f"{len(bad)} of {len(FINDINGS)} coordination checks fail: {len(firm_bad)} against figures on file (fuse sheet, maker's contact table, `trace_widths.md` rows) and {len(bad) - len(firm_bad)} that rest on the ASSUMED hot-air derating of the contacts or on the dock-pin record. "
  f"The ones that pass are in section 10. Not checkable from the files, and so neither pass nor fail: every wire ampacity; the dish plug, socket and cable; the Pi end of the harness; "
  "the fuse holder's temperature rise; the wing packs' inline fuse (rating not decided on file).")
P("")

# ----------------------------------------------------------------------------------------------------- 5/6. options
P("## 5. What would have to be true for the 10 A fuse to coordinate")
P("")
tgt_typ, tgt_wst = 1.10 * FUSE_A * f_typ - oth, 1.10 * FUSE_A * f_wst - oth
P(f"For the breaker to act before the fuse may, on any part, with the Pi at 5 A from one pack: breaker maximum <= 110 % of the hot fuse less the other loads ({oth:.2f} A at 12 V) = "
  f"**{tgt_typ:.2f} A at {T_TYP:.0f} C, {tgt_wst:.2f} A at {T_WORST:.0f} C**. With the Pi off: {1.10 * FUSE_A * f_typ - I_AON:.2f} and {1.10 * FUSE_A * f_wst - I_AON:.2f} A. Today: {BRK[2]:.2f} A.")
P("")

P("## 6. Options, with numbers")
P("")
P("### 6.1 Main fuse: 10 A against 15 A (D-012 item 2)")
P("")
rows = []
for cid in ("N1", "N3", "F1t", "F1", "F2b", "F3", "F4", "F5", "F5l"):
    c = CASE[cid]
    rows.append([cid, f"{c['total']:.2f}", fuse_cell(c["total"], 10.0, T_TYP), fuse_cell(c["total"], 10.0, T_WORST), fuse_cell(c["total"], 15.0, T_TYP), fuse_cell(c["total"], 15.0, T_WORST)])
table(["Case (pack A alone)", "A", f"10 A at {T_TYP:.0f} C", f"10 A at {T_WORST:.0f} C", f"15 A at {T_TYP:.0f} C", f"15 A at {T_WORST:.0f} C"], rows)
j3 = HCS_WTB[("18 AWG", 4)]
rows = []
for r in (10.0, 15.0):
    cool = rerate_lpm(T_BENCH)
    rows.append([f"{r:g} A (0891{int(r):03d})", f"{LPM_I2T[int(r)]:g}", f"{1.10 * r * cool:.1f}", f"{1.35 * r * cool:.1f}",
                 f"{j3:g} A: fuse rating is {r / j3 * 100:.0f} % of it; not obliged to open between {j3:g} and {1.35 * r * cool:.1f} A",
                 f"{r / RULE:.2f} A",
                 f"{1.35 * r * cool:.1f} A"])
table(["Fuse", "I2t typ (A2s)", "Holds 100 h up to (A), cool", "Must open from (A), cool", "Against J301 as netlisted (18 AWG, 4 circuits)", "Contact figure needed for the fuse to be at 80 % of it", "Contact figure needed to cover everything the fuse may hold"], rows)
P("What each then protects, from the files:")
P("")
P(f"- **10 A.** Carries the pack's {PACK_LIMIT:g} A at {PACK_LIMIT / (FUSE_A * f_typ) * 100:.0f} % ({T_TYP:.0f} C) and {PACK_LIMIT / (FUSE_A * f_wst) * 100:.0f} % ({T_WORST:.0f} C): inside the 80 % rule. Leaves J301 uncovered between {j3:g} and {1.35 * 10 * rerate_lpm(T_BENCH):.1f} A. "
  f"To be at 80 % of its contact it needs a {10 / RULE:.1f} A contact: the HCS 2-circuit header on 16 AWG ({HCS_WTB[('16 AWG', 2)]:g} A) is the only Mini-Fit row on file that reaches it, and J301 needs 4 circuits for the plug loop (D-017: {HCS_WTB[('16 AWG', 4)]:g} A on 16 AWG) "
  "and the pack's leads are 18 AWG as bought. So even 10 A is an exception to 'fuse at or under what it feeds', by 0.5 A.")
P(f"- **15 A.** Holds through every single-fault case above ({CASE['F1']['total']:.2f} A is {fuse_eval(CASE['F1']['total'], 15.0, T_WORST)[0]:.0f} % at {T_WORST:.0f} C; the fallback fault F5l, {CASE['F5l']['total']:.2f} A, is {fuse_eval(CASE['F5l']['total'], 15.0, T_WORST)[0]:.0f} %: "
  f"inside its re-rated rating, over the 80 % rule). It leaves J301 and the 18 AWG pack leads uncovered between {j3:g} and {1.35 * 15 * rerate_lpm(T_BENCH):.1f} A. To be at 80 % of its contact it needs {15 / RULE:.2f} A; to cover everything it may hold, "
  f"{1.35 * 15 * rerate_lpm(T_BENCH):.1f} A. On file only Mega-Fit reaches that: 2 circuits, wire-to-board, 14 AWG {MEGA_2CKT['14 AWG']:g} A, 12 AWG {MEGA_2CKT['12 AWG']:g} A (16 AWG {MEGA_2CKT['16 AWG']:g} A is short of {15 / RULE:.2f} A). "
  "Mega-Fit takes 16, 14 and 12 AWG only (MEGA-PS p.6), so the pack's own 18 AWG leads cannot be crimped into it: **no contact and gauge on file lets a 15 A fuse protect this pack's leads by rating.** "
  f"What stands in front of them instead is the pack's own {PACK_LIMIT:g} A protection and polyswitch (from the pack side) and, from the bus side, the port trips and the charger "
  f"(as netlisted: one port + charger = {PORT_TRIP_DIS[2] + ICHG_HI[2]:.1f} A, which a 15 A fuse is not obliged to open; with the ideal-diode class of D-026 only the charger, {ICHG_HI[2]:.2f} A, under the contact's {j3:g} A).")
P(f"- **7.5 A** exists in the series and would cover J301 (must open from {1.35 * 7.5 * rerate_lpm(T_BENCH):.1f} A cool), but the pack's {PACK_LIMIT:g} A is {PACK_LIMIT / (7.5 * f_typ) * 100:.0f} % of it hot: it would open in normal use. Not an option.")
P(f"- Either fuse clears a hard short on the lead: `battery_side.md` 1.3 bounds it at 717 to 835 A against 1000 A.")
P("")
P("### 6.2 A lower Starlink breaker")
P("")
P(f"RILIM alone, sense resistor as netlisted ({RSENSE * 1e3:g} mohm). Other loads {oth:.2f} A (Pi at 5 A, AudioMoth, always-on, 12 V). Dish design load {P_DISH_MAX / V_DISH_MIN:.2f} A; 60 W at 10 V is 6.00 A.")
P("")
rows = []
for rk in (24.9, 30.1, 33.2, 36.5, 40.2, 44.2, 48.7, 53.6, 59.0):
    b = breaker(rk * 1e3, RSENSE, RSET)
    tot = b[2] + oth
    tag = " (as netlisted)" if near(rk * 1e3, RILIM, 1) else ""
    rows.append([f"{rk:g} k{tag}", f"{b[0]:.2f} / {b[1]:.2f} / {b[2]:.2f}", f"{b[0] / (P_DISH_MAX / V_DISH_MIN):.2f} x" + (" **trips on the design load**" if b[0] < P_DISH_MAX / V_DISH_MIN else ""),
                 f"{tot:.2f}", fuse_cell(tot, 10.0, T_TYP), fuse_cell(tot, 10.0, T_WORST), fuse_cell(b[2] + I_AON, 10.0, T_WORST), f"{b[2] / j12 * 100:.0f} %"])
table(["RILIM", "Breaker min / typ / max (A)", "Min over 5.00 A", "Max + other loads (A)", f"10 A fuse at {T_TYP:.0f} C", f"10 A fuse at {T_WORST:.0f} C", f"Dish alone (Pi off), {T_WORST:.0f} C", "Max of J1201 full"], rows)
P(f"- **RILIM alone cannot do it.** The window is wide because the sense offset (+/-{OFFSET * 1e3:g} mV, p.7) is +/-{OFFSET / RSENSE:.2f} A on {RSENSE * 1e3:g} mohm. By the time the maximum is under {tgt_typ:.1f} A the minimum is under the dish's {P_DISH_MAX / V_DISH_MIN:.2f} A.")
P("- The dish's start-up current is NOT ON FILE (bench test B3 of `starlink_direct.md`). Every row below 36.5 k is a guess until it is measured: a start-up peak above the breaker minimum for longer than "
  f"{BRK_T_MS[0]:.2f} ms trips and retries every {RETRY_S} s. A breaker trip is recoverable (it retries by itself); a fuse is not. That asymmetry favours erring low once B3 is in.")
P("")
P("Narrowing the window with a larger sense resistor [calc with the same equations; the parts' fit to the LM74910's ranges, the current-monitor scale and the fast-trip resistor are NOT re-derived here, and the 1.3 % resistor tolerance is carried over]. "
  f"For each value: the E96 RILIM with the lowest maximum whose minimum is still at least 1.10 x {P_DISH_MAX / V_DISH_MIN:.2f} A = {1.10 * P_DISH_MAX / V_DISH_MIN:.2f} A (the 1.10 is ASSUMED: start-up unknown).")
P("")
E96 = [v * d for d in (1e3, 1e4) for v in eseries.series(96)]
rows = []
NARROW = {}
for rs_m in (2.0, 3.0, 4.0, 5.0, 10.0):
    rs = rs_m * 1e-3
    cands = [(breaker(r, rs, RSET), r) for r in E96]
    cands = [(b, r) for b, r in cands if b[0] >= 1.10 * P_DISH_MAX / V_DISH_MIN]
    b, r = min(cands, key=lambda x: x[0][2])
    NARROW[rs_m] = (b, r)
    tot = b[2] + oth
    rows.append([f"{rs_m:g} mohm", f"{r / 1e3:.3g} k", f"{b[0]:.2f} / {b[1]:.2f} / {b[2]:.2f}", f"{12.0 * RSET / r * 1e3:.1f} mV", f"{(P_DISH_MAX / V_DISH_MIN) ** 2 * rs * 1e3:.0f} mW / {(P_DISH_MAX / V_DISH_MIN) * rs * 1e3:.0f} mV",
                 f"{tot:.2f}", fuse_cell(tot, 10.0, T_TYP), fuse_cell(tot, 10.0, T_WORST), fuse_cell(b[2] + I_AON, 10.0, T_WORST), f"{b[2] / j12 * 100:.0f} %"])
table(["RSENSE", "RILIM", "Breaker min / typ / max (A)", "Sense voltage at typ", "Loss / drop at 5 A", "Max + other loads (A)", f"10 A fuse at {T_TYP:.0f} C", f"10 A fuse at {T_WORST:.0f} C", f"Dish alone, {T_WORST:.0f} C", "Max of J1201 full"], rows)
b5 = NARROW[5.0][0]
b10 = NARROW[10.0][0]
P(f"- 5 mohm (a 3 W 2512 part of that value is on file: `wslp25125l000fea.md`) brings the window to {b5[0]:.2f} / {b5[1]:.2f} / {b5[2]:.2f} A: the maximum falls by {BRK[2] - b5[2]:.1f} A, J1201 is then at {b5[2] / j12 * 100:.0f} % of full in a held fault "
  f"({ct_phrase(b5[2], j12)}; on 16 AWG, {HCS_WTB[('16 AWG', 2)]:g} A: {ct_phrase(b5[2], HCS_WTB[('16 AWG', 2)])}), and the dish branch alone is inside the hot fuse's re-rated rating. With the Pi at 5 A from one pack the sum is still above the 110 % point.")
P(f"- 10 mohm reaches {b10[0]:.2f} / {b10[1]:.2f} / {b10[2]:.2f} A, which with the Pi at 5 A is {fuse_eval(b10[2] + oth, 10.0, T_TYP)[0]:.0f} % of the hot fuse at {T_TYP:.0f} C and {fuse_eval(b10[2] + oth, 10.0, T_WORST)[0]:.0f} % at {T_WORST:.0f} C, "
  f"at a cost of {(P_DISH_MAX / V_DISH_MIN) ** 2 * 10:.0f} mW and {(P_DISH_MAX / V_DISH_MIN) * 10:.0f} mV at 5 A and a breaker only 10 % above a load whose start-up is unknown.")
P(f"- **No breaker setting on file coordinates a 10 A fuse with the dish at 60 W and the Pi at 5 A from one pack in the worst-column air**: the loads themselves ({n1:.2f} A) are {fuse_eval(n1, FUSE_A, T_WORST)[0]:.0f} % of the hot fuse before any tolerance is added.")
P("")
P("### 6.3 Firmware interlock and soft trip")
P("")
i_room = PACK_LIMIT - i_dish(V12) - I_AON
P(f"- **Interlock:** never the dish at full power with a busy Pi from one pack. From one {PACK_LIMIT:g} A pack at 12.0 V the dish at 60 W leaves {i_room:.2f} A = {i_room * V12:.0f} W at the bus for everything else, "
  f"about {i_room * V12 * PI_EFF / PI_VOUT:.1f} A of Pi current. Firmware can tell whether a wing is docked (port sense) but not how many A packs are present (`two_pack_a.md` 3.3).")
P(f"- **What the interlock does to the fault case:** F2, {CASE['F2']['total']:.2f} A = {fuse_eval(CASE['F2']['total'], FUSE_A, T_TYP)[0]:.0f} % of the hot fuse at {T_TYP:.0f} C: still in the band where nothing is promised "
  f"(drawn line: {tfmt(fuse_eval(CASE['F2']['total'], FUSE_A, T_TYP)[3])}). The interlock alone does not coordinate a high-window part.")
P(f"- **Soft trip:** firmware opens SL_SW_EN when the dish current stays above a level below the hardware breaker. Two readings exist: SL_IMON ({IMON_MV_PER_A:g} mV per amp, the same amplifier and the same +/-{OFFSET / RSENSE:.2f} A offset as the breaker, "
  "so it is no tighter unless its zero is calibrated with the dish unplugged) and the bank current on the INA228 (1 mohm, 1 %: accurate, but it is the sum of every load and of every pack). "
  f"To beat the fuse in every case it has to act inside the 135 % row's minimum, 0.75 s, once the bank current passes {1.35 * FUSE_A * f_wst:.1f} A; on the drawn line there are {tfmt(e_typ[3])} at F1. "
  "A threshold of about 6.5 A on the dish for 1 s (above 60 W at 10 V, 6.00 A) would do; the number waits for bench tests B1 and B3.")
P("- **What holds with a blank MCU and the force-on jumpers fitted (JP601, JP1203, JP1001):** none of the above. The ports are open, so the bank is pack A alone. The dish and the Pi are both forced on with no low-battery cut except the ladder "
  f"({LADDER_OPEN[0]} to {LADDER_OPEN[2]} V). In hardware there are: the breaker ({BRK[0]:.2f} to {BRK[2]:.2f} A), the Pi buck's limit, the pack's protection and polyswitch, and F301. "
  f"Normal load {CASE['F5']['total'] - BRK[2] + i_dish(V12):.2f} A at 12.0 V rising to {CASE['N3']['total']:.2f} A at {V_LAD} V; fault F5 {CASE['F5']['total']:.2f} A to F5l {CASE['F5l']['total']:.2f} A. "
  f"At {T_TYP:.0f} C, 10 A fuse: F5 {fuse_cell(CASE['F5']['total'], 10.0, T_TYP)}; F5l {fuse_cell(CASE['F5l']['total'], 10.0, T_TYP)}. 15 A fuse: F5 {fuse_cell(CASE['F5']['total'], 15.0, T_TYP)}; F5l {fuse_cell(CASE['F5l']['total'], 15.0, T_TYP)}.")
P("")
P("### 6.4 The options side by side")
P("")
table(["Option", "Fuse opens before the breaker? (F1, one pack, hot)", "Holds with a blank MCU?", "J1201 in a held fault", "J301 and pack leads", "Needs", "Costs"], [
    ["As netlisted: 10 A, 36.5 k, 2 mohm", f"yes: {e_typ[0]:.0f} to {e_wst[0]:.0f} %", "no", f"{BRK[2] / j12 * 100:.0f} % of full; {ct_phrase(BRK[2], j12)}", f"uncovered {j3:g} to {1.35 * 10 * rerate_lpm(T_BENCH):.1f} A", "-", "-"],
    ["A. 15 A fuse", f"no: {fuse_eval(F1, 15.0, T_TYP)[0]:.0f} to {fuse_eval(F1, 15.0, T_WORST)[0]:.0f} %", "yes for the fuse; the fault is still carried for ever", "unchanged", f"uncovered {j3:g} to {1.35 * 15 * rerate_lpm(T_BENCH):.1f} A; no contact or gauge on file closes it",
     "owner's ruling (D-012); a pack protection test; sensible only with the ideal-diode class of D-026", "the lead and header rest on the pack's own protection"],
    ["B. Lower breaker, RILIM only (40.2 k: 5.45 / 7.45 / 9.53 A)", f"may: {fuse_eval(breaker(40.2e3, RSENSE, RSET)[2] + oth, 10.0, T_TYP)[0]:.0f} to {fuse_eval(breaker(40.2e3, RSENSE, RSET)[2] + oth, 10.0, T_WORST)[0]:.0f} %, and no lower setting still carries 5 A", "partly",
     f"{breaker(40.2e3, RSENSE, RSET)[2] / j12 * 100:.0f} % of full", "as netlisted", "bench test B3", "minimum only 1.09 x the design load: nuisance trips likely"],
    [f"C. Narrower and lower breaker: RSENSE 5 mohm, RILIM {NARROW[5.0][1] / 1e3:.3g} k ({b5[0]:.1f} / {b5[1]:.1f} / {b5[2]:.1f} A)", f"with the Pi at 5 A: {fuse_eval(b5[2] + oth, 10.0, T_TYP)[0]:.0f} to {fuse_eval(b5[2] + oth, 10.0, T_WORST)[0]:.0f} % (may open); dish alone {fuse_eval(b5[2] + I_AON, 10.0, T_TYP)[0]:.0f} to {fuse_eval(b5[2] + I_AON, 10.0, T_WORST)[0]:.0f} % (holds)",
     "yes, as far as it goes: it is hardware", f"{b5[2] / j12 * 100:.0f} % of full; {ct_phrase(b5[2], j12)}", "as netlisted", "bench tests B1, B3; re-derive RISCP and RIMON; datasheet check of the ranges", f"{(P_DISH_MAX / V_DISH_MIN) ** 2 * 5:.0f} mW and {(P_DISH_MAX / V_DISH_MIN) * 5:.0f} mV at 5 A; a 2512 part change"],
    ["D. Firmware interlock + soft trip", "no while firmware runs and acts within 0.75 s", "**no**", "ended by firmware in about a second", "as netlisted", "firmware; a requirement to hold it; test on the bench", "nothing on the board"],
    ["C + D, 10 A kept", "no while firmware runs; with a blank MCU only if the Pi is light or a second pack shares", "partly", f"{b5[2] / j12 * 100:.0f} % of full, ended by firmware while it runs", "as netlisted", "all of the above", "as C"],
])

# ----------------------------------------------------------------------------------------------------- 7. recommendation
P("## 7. What I would choose, and why")
P("")
P("**Keep the 10 A fuse; bring the Starlink breaker down and narrow it (option C) once bench test B3 gives the dish's start-up current; add the firmware interlock and soft trip (option D); and state plainly, as an accepted limit, that "
  "one pack with a blank MCU and all force-on jumpers fitted is a service state that a held dish fault can end at the fuse.** PROPOSAL: nothing is applied.")
P("")
P("Why this and not the 15 A fuse:")
P("")
P(f"1. The thing that is wrong is the breaker, not the fuse. A branch whose protection passes {BRK[2]:.1f} A for ever sits on a bank of {PACK_LIMIT:g} A packs and feeds a {j12:g} A contact and a plug of unknown rating. A 15 A fuse stops the fuse opening and leaves that fault running: "
  f"J1201 at {BRK[2] / j12 * 100:.0f} % of its figure and above its temperature limit in the worst-column air, the pack or packs above their {PACK_LIMIT:g} A.")
P(f"2. A fuse belongs at or under what it feeds. 10 A is already 0.5 A above J301's {j3:g} A; 15 A is {15 - j3:.1f} A above it, and nothing on file (no pack datasheet, no test) shows that the pack's own protection covers the gap up to {1.35 * 15 * rerate_lpm(T_BENCH):.0f} A.")
P(f"3. The fuse-first event needs one pack to deliver {F1:.1f} A, {F1 / PACK_LIMIT * 100:.0f} % of its protection figure, for seconds. With the breaker at {b5[2]:.1f} A maximum the same event is {b5[2] + oth:.1f} A; with a second pack sharing even at the worst split on file "
  f"({TWO_A_SHARE['full spread, 0 ohm packs'] * 100:.0f} %) each fuse sees {(b5[2] + oth) * TWO_A_SHARE['full spread, 0 ohm packs']:.1f} A = {fuse_eval((b5[2] + oth) * TWO_A_SHARE['full spread, 0 ohm packs'], 10.0, T_WORST)[0]:.0f} % at {T_WORST:.0f} C.")
P("4. A breaker that trips too early recovers by itself every 1.54 s and tells the MCU; a fuse that opens too early needs a visit. Erring low on the breaker is the cheap direction.")
P("")
P("Where this recommendation is weak, so the owner can overrule it with open eyes:")
P("")
P(f"- It does not make PRT-020 pass as worded. With the Pi at 5 A from one pack, option C still leaves {b5[2] + oth:.1f} A = {fuse_eval(b5[2] + oth, 10.0, T_TYP)[0]:.0f} to {fuse_eval(b5[2] + oth, 10.0, T_WORST)[0]:.0f} % of the hot fuse; only firmware closes that. "
  "If the rule is 'hardware alone, any MCU state, one pack', the only answer on file is the 15 A fuse with its uncovered lead, or a rule that one pack never carries both loads (which a blank MCU cannot keep).")
P("- It rests on bench test B3. If the dish needs more than about 5.5 A for longer than 0.7 ms at start-up, option C does not exist and the choice is between 15 A and living with firmware as the only line.")
P("- If the ideal-diode class of D-026 goes into the netlist, the bus can no longer feed a pack lead, the 10 A fuse loses its main job (`battery_side.md` 1.1) and the case for 15 A gets stronger. A pack test (below) would then decide it.")
P("")
P("What the owner has to rule on:")
P("")
for s in (
    "**D-012 item 2: 10 A or 15 A.** With 15 A: accept in writing that the pack leads and J301 are protected by the pack's own protection only, between 9.5 and about 20 A.",
    "**Must the station survive a held dish fault with one pack on the bus and no firmware, without a visit?** Yes means 15 A (or no dish in the fallback state). No means this recommendation.",
    "**Starlink breaker window:** approve changing R1201 (2 mohm to 5 mohm) and R1204, R1203, R1205 with it, after bench tests B1 and B3 on the real dish; until then 36.5 k stays.",
    "**Firmware requirements to add** (the agent may not write them into `requirements.json` as passing or reword existing ones): dish soft trip; no dish at full power with a busy Pi unless a second pack is seen; load shed on bank current.",
    "**Force-on jumpers:** is 'dish and Pi forced on from one pack' an allowed state? If yes it needs a label and a line in the bring-up notes; the review's M7 (shunt against solder link) is still open.",
    "**Spare outputs:** keep or cut (D-025 cut 1). Kept, each adds up to 3.66 A of let-through on the same fuse (case F4).",
    "**J1201 lead gauge:** 16 AWG made-up lead (12.5 A contact) instead of the dish's own 18 AWG (10.5 A) takes the held fault from 99 % to 83 % of the contact figure. Costs a made lead.",
    "**Pi harness:** accept that the buck's limit passes 4.9 A per +5 V contact (108 %) for ever, or ask for a limit near 5.5 A (the removed eFuse did that).",
    f"**Header pin type:** ask Molex whether 39-30-10xx header pins are the 80 C or the 105 C class. At 80 C the figures in {T_TYP:.0f} C air fall to {derate(T_TYP, MF_FORMED_TLIM) * 100:.0f} % (J301: {HCS_WTB[('18 AWG', 4)] * derate(T_TYP, MF_FORMED_TLIM):.1f} A, under the pack's {PACK_LIMIT:g} A) and there is no figure at all in air above 80 C.",
):
    P(f"- {s}")
P("")
P("Two tests that need no board and decide this: (1) bench test B3 of `starlink_direct.md` (dish start-up current on a scope); (2) one LF-H pack into an electronic load at 8, 10 and 13 A: which of protection, polyswitch acts, after how long, and whether the pack comes back by itself.")
P("")

# ----------------------------------------------------------------------------------------------------- 8. assumed / not on file
P("## 8. ASSUMED and NOT ON FILE inputs, in one list")
P("")
table(["#", "Input", "Status", "Value or range used", "What it decides"], [
    [1, "Dish start-up current and its length; current below 12 V", "NOT ON FILE", "constant 60 W ASSUMED", "how low the breaker can go (6.2); option C"],
    [2, "Dish barrel plug, socket and cable current rating", "NOT ON FILE", "-", "whether any breaker level above 5 A protects the dish's own lead"],
    [3, "Pack protection: trip threshold, delay, reset; polyswitch trip time; short-circuit current", "NOT ON FILE", f"{PACK_LIMIT:g} A as the vendor's one-line figure", "whether the pack or the fuse ends F1; the whole case for 15 A"],
    [4, "Pack internal resistance", "ASSUMED", f"0 (bound) and {R_PACK:g} mohm", "current split in 2.3"],
    [5, "Temperature and meaning (average, minimum, maximum) of the fuse's drawn time-current line", "ASSUMED", "typical, room temperature; applied to the re-rated current", "the 'drawn line' times; the min / max rows do not depend on it"],
    [6, "That the opening-time rows apply to the re-rated current", "ASSUMED (usual reading)", "-", "every hot percentage in section 2"],
    [7, "Air at the fuse above the box air (self-heating, neighbours)", "NOT ON FILE", f"box air {T_TYP:.0f} / {T_WORST:.0f} C used; {T_BOARD:.0f} C row shown", "a few per cent of fuse rating"],
    [8, "Connector current against ambient", "NOT ON FILE (maker: 'appropriate de-rating is required')", "I^2 model to the 105 C limit, ASSUMED", f"the '{T_WORST:.0f} C' columns of section 3"],
    [9, "Mini-Fit header pin type (80 C or 105 C)", "NOT ON FILE", "105 C used; 80 C shown", "whether J301, J401, J201, J1201 meet any figure in a hot box"],
    [10, "Wire ampacity and insulation rating, every lead", "NOT ON FILE", "-", "the wire half of PRT-020 cannot be closed"],
    [11, "Pi buck efficiency at 9.8 A out", "ASSUMED", "0.90 (0.85 to 0.96)", "case F3: 9.5 to 10.0 A"],
    [12, "Pi light-load input power", "ASSUMED", "5 W / 0.96", "cases N0, F2 (small)"],
    [13, "Spare output load", "NOT ON FILE (SPEC gives none)", f"{SP_LOAD_ASSUMED:g} A ASSUMED", "case N2"],
    [14, "Spare limit accuracy between the 2 A and 4.5 A rows", "ASSUMED (`spares.md`)", "+/-8 %", "3.66 A maximum"],
    [15, "Dock pin figures and minimum contact resistance", "record, no datasheet; minimum ASSUMED", "9 A, 7.2 A, 25 mohm; 10 mohm", "dock rows of section 3"],
    [16, "String short-circuit current", "record ('about 6 A'), no panel datasheet", f"{PV_ISC:g} A", "section 2.5"],
    [17, "LM74910 breaker tolerance in amps", "NOT ON FILE (built from the quantified terms)", "-", "the breaker window everywhere"],
    [18, "Sense resistor tolerance for the 3 to 10 mohm rows; LM74910 limits on RILIM and sense voltage", "ASSUMED / not checked", "1.3 % carried over", "option C's exact numbers"],
    [19, "Margin of the breaker minimum over the dish load", "ASSUMED", "1.10 x", "option C's RILIM"],
    [20, "Wing pack inline fuse rating", "NOT ON FILE as a decision (7.5 A or 10 A discussed in the enclosure repo)", "-", "wing path, off this board"],
    [21, "Lengths of the Pi, spare and AudioMoth leads", "ASSUMED", "0.1 / 0.3 / 0.3 m", "loss per metre only"],
    [22, "IPC-2152 widths", "OWED (`trace_widths.md`)", "IPC-2221B used", "copper rows"],
])

# ----------------------------------------------------------------------------------------------------- 9. checks
P("## 9. Checks the script enforces (it exits with an error and writes nothing if one fails)")
P("")
table(["Check", "What", "Result"], [[cid, text, "ok" if ok else "**BROKEN**"] for cid, text, ok in CHECKS])

# ----------------------------------------------------------------------------------------------------- 10. machine table
P("## 10. Coordination table for machines (PRT-020)")
P("")
P("Every row: `is <= limit`. `pass: false` rows are the findings of section 4. The YAML block below carries the same rows and the limits, between two marker lines, so that `scripts/intent_rules.py` can read the limits from this calc "
  "(a rule there would load the block with `yaml.safe_load`, compare `basis` with the block files, and fail on any `pass: false` not accepted by the owner). Nothing reads it yet.")
P("")
table(["Check", "Rule", "Is (A)", "Limit (A)", "Result"], [[f["id"], f["rule"], f"{f['lhs_A']:.2f}", f"{f['rhs_A']:.2f}", "PASS" if f["pass"] else "**FAIL**"] for f in FINDINGS])


def r3(x):
    return round(float(x), 3)


DATA = {
    "protection_coordination": {
        "schema": 1,
        "requirement": "PRT-020",
        "status": "FAIL" if bad else "PASS",
        "failed": len(bad),
        "checked": len(FINDINGS),
        "air_C": {"typical": T_TYP, "worst": T_WORST, "source": "state/calcs/thermal.md section 3.3 row (iii)"},
        "basis": [{"block": b, "ref": r, "field": f, "contains": w} for b, r, f, w, _ in EXPECT],
        "fuses": {
            "F301": {"part": "Littelfuse 0891010.NXS", "rating_A": FUSE_A, "rerating": {"typical": r3(f_typ), "worst": r3(f_wst)},
                     "rule_80_A": {"typical": r3(RULE * FUSE_A * f_typ), "worst": r3(RULE * FUSE_A * f_wst)},
                     "rated_100_A": {"typical": r3(FUSE_A * f_typ), "worst": r3(FUSE_A * f_wst)},
                     "hold_110_A": {"typical": r3(1.10 * FUSE_A * f_typ), "worst": r3(1.10 * FUSE_A * f_wst)},
                     "open_135_A": {"typical": r3(1.35 * FUSE_A * f_typ), "worst": r3(1.35 * FUSE_A * f_wst), "cool_25C": r3(F301_LET_10)},
                     "open_135_s": [0.75, 120.0], "source": "refs/datasheets/littelfuse_lpmini_0891.pdf p.1, p.2"},
            "F201": {"part": "Littelfuse 0451010.MRL", "rating_A": 10.0, "continuous_A": {"typical": r3(10 * f451t * F451_CONT), "worst": r3(10 * f451w * F451_CONT)},
                     "source": "refs/datasheets/littelfuse_451_453.pdf p.1, p.3"},
        },
        "limiters": {
            "U1201": {"net": "SL_OUT", "kind": "breaker", "min_A": r3(BRK[0]), "typ_A": r3(BRK[1]), "max_A": r3(BRK[2]), "time_ms": [r3(x) for x in BRK_T_MS],
                      "fast_trip_A": [r3(x) for x in FAST], "upstream": "F301", "feeds": ["J1201"]},
            "U1001": {"net": "+5V_PI", "kind": "valley limit", "min_A": PI_ONSET[0], "max_A": PI_ONSET[1], "bus_A_at_12V_max": r3(i_w(P_PI_EDGE[1], V12)), "upstream": "F301", "feeds": ["J1001"]},
            "U1301": {"net": "SP1_OUT", "kind": "limit then latch", "min_A": r3(SP[0]), "typ_A": r3(SP[1]), "max_A": r3(SP[2]), "time_ms": list(SP_HOLD_MS), "upstream": "F301", "feeds": ["J1301"]},
            "U1302": {"net": "SP2_OUT", "kind": "limit then latch", "min_A": r3(SP[0]), "typ_A": r3(SP[1]), "max_A": r3(SP[2]), "time_ms": list(SP_HOLD_MS), "upstream": "F301", "feeds": ["J1302"]},
            "U1401": {"net": "AM_VBUS", "kind": "constant current", "min_A": r3(AM[0] / 1e3), "typ_A": r3(AM[1] / 1e3), "max_A": r3(AM[2] / 1e3), "upstream": "U1001", "feeds": ["J1401"]},
            "PORT1": {"net": "P1_PORT", "kind": "latched trip", "min_A": PORT_TRIP_DIS[0], "typ_A": PORT_TRIP_CHG[1], "max_A": PORT_TRIP_CHG[2], "feeds": ["J401"]},
            "PORT2": {"net": "P2_PORT", "kind": "latched trip", "min_A": PORT_TRIP_DIS[0], "typ_A": PORT_TRIP_CHG[1], "max_A": PORT_TRIP_CHG[2], "feeds": ["J431"]},
            "U101": {"net": "CHG_BAT", "kind": "charge ceiling", "default_max_A": r3(ICHG_DEF[2]), "max_A": r3(ICHG_HI[2])},
        },
        "contacts": {c["ref"]: {"full_A": c["full"], "limit_C": c["tlim"], "rule_45C_A": r3(RULE * c["full"]), "rule_worst_A": r3(RULE * c["full"] * c["d_wst"]),
                                "normal_A": r3(c["normal"]), "let_through_A": r3(c["let"]), "source": c["src"]} for c in CONTACTS},
        "cases_A": {c["id"]: r3(c["total"]) for c in CASES},
        "other_loads_A_at_12V": r3(oth),
        "checks": [{"id": f["id"], "is_A": f["lhs_A"], "limit_A": f["rhs_A"], "pass": f["pass"]} for f in FINDINGS],
    }
}
BLOCK = yaml.safe_dump(DATA, sort_keys=False, width=220, allow_unicode=False, default_flow_style=None)
back = yaml.safe_load(BLOCK)
check("A15", "the YAML block parses back to the same data", back == DATA)
check("A15", f"every coordination row carries a unique id ({len(FINDINGS)} rows)", len({f['id'] for f in FINDINGS}) == len(FINDINGS))
check("A15", "status is FAIL exactly when a row fails; PRT-020 is not marked passing by this file", (DATA["protection_coordination"]["status"] == "FAIL") == bool(bad))
P("<!-- protection_coordination:begin -->")
P("```yaml")
P(BLOCK.rstrip())
P("```")
P("<!-- protection_coordination:end -->")
P("")
P("Checks A15 (the block parses back, unique ids, status) run after this table is built; a failure there also stops the script before anything is written.")

broken = [c for c in CHECKS if not c[2]]
if broken:
    print("STOPPED: a check failed; nothing written.")
    for cid, text, _ in broken:
        print(f"  {cid}: {text}")
    sys.exit(1)

OUT.write_text("\n".join(L) + "\n")
print(f"wrote {OUT} ({len(L)} lines); arithmetic checks {len(CHECKS)} ok; coordination rows {len(FINDINGS)}, failing {len(bad)}")
