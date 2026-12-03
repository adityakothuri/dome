#!/usr/bin/env python3
"""B10 Pi 5 V rail: TPS56837 buck + LM74700-Q1 ideal diode + harness to the Pi header.
Every constant cites its datasheet file and page (state/datasheets/<part>.md carries the same pages;
new parts cite refs/datasheets/<file>.pdf directly). Output: state/calcs/pi_rail.md

Everything here is a PROPOSAL for Gate 1 (DECISIONS D-008 rows "B10 Pi buck" and "B10 Pi reverse blocking").
Requirements touched: PWR-007, PWR-018, PRT-005, PRT-006, MCU-005, MCU-008, INT-008 (and MEC-001c, REL-010).
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from eseries import nearest, series, fmt

out = []
P = out.append

# ---------------------------------------------------------------- TPS56837 (state/datasheets/tps56837.md)
VFB_FULL = (0.591, 0.600, 0.609)      # p.5, -40..150 C  [column confirmed on rendered p.5]
VFB_25 = (0.594, 0.600, 0.606)        # p.5, 25 C        [rendered p.5]
ILIM1 = (6.0, 7.2, 8.5)               # p.5 low-side valley limit, ILIM-1 option  [rendered p.5]
ILIM_HI = (8.0, 9.6, 11.1)            # p.5 "ILIM" option  [rendered p.5]
IHS = (12.75, 15.0, 17.25)            # p.6 high-side peak limit  [rendered p.6]
EN_IP, EN_IH = 1e-6, 3e-6             # p.5 pull-up / hysteresis current, TYP ONLY (no min, no max)  [rendered p.5]
EN_RISE_TYP, EN_RISE_MAX = 1.18, 1.26  # p.5  [rendered p.5]
EN_FALL_MIN, EN_FALL_TYP = 1.00, 1.07  # p.5  [rendered p.5]
EN_ABS, EN_REC = 6.0, 5.5             # p.4
FSW = 500e3                           # p.6 typ at the 500 kHz MODE setting; no tolerance given
ISS, TSS_INT = 6e-6, 1.8e-3           # p.6 typ only
UVP, UVP_WAIT, HICCUP_X = 0.65, 256e-6, 10.5   # p.6
OVP = 1.25                            # p.6
RDS_HS, RDS_LS = 20.4e-3, 9.5e-3      # p.5 typ, 25 C
RTH_JEDEC, RTH_EVM, PSI_JB = 68.1, 30.0, 17.2  # p.5
TJ_MAX_IC = 150.0                     # p.4
EFF_12V_5A = (0.95, 0.96, 0.97)       # Figure 7-2 (p.21), 12 V in, 5.0 V out, 5 A, read +/-1 %; includes TI's EVM inductor
R_DISCH = 200.0                       # p.6 SW discharge when disabled
PG_SINK_MIN = 10e-3                   # p.6
IQ_NSW, I_SHDN = 45e-6, 3e-6          # p.5 typ
COUT_EFF_EACH = 35e-6 / 2             # p.20: two GRM32ER71E226KE15L "give 35 uF effective at 5 V bias"
R_EN_PD = 4.7e3                       # R1007, EN pull-down to AGND: B10_pi.yaml after F-40 (10 k -> 8.2 k in F-39, CRITIC revision M1 -> 4.7 k)
R_EN_PD_F39 = 8.2e3
V3_LO, V3_HI = 3.135, 3.47            # +3V3_AON envelope: RP2350 supply minimum (always_on.md section 3 and concern 6: calculated rail 3.24 to 3.39 V) / highest figure in the block files
R_FORCE = 2.2e3                       # R1022, force-on series resistor from JP1001: B10_pi.yaml (D-016 F9)
R_SHDN_PD, R_SHDN_SER = 4.7e3, 1.0e3  # R1019 (Q1002 gate pull-down, MCU side) and R1015 (gate series): B10_pi.yaml after F-40 (R1019 was 10 k, then 8.2 k)
NX_VTH_MIN_25, NX_VTH_MIN_85 = 0.5, 0.33   # NX138BK threshold minimum at 25 C (nx138bk.md section 5, p.7) and about 0.33 V at 85 C (Fig. 12, p.9 [curve])
E9_LEAK = 120e-6                      # rp2350a.md 6a (DS p.1359): "typically around 120 uA"; no maximum
MODE_R = 10.0e3                       # Table 6-1 (p.13): 10 k = 500 kHz + ILIM-1
R7 = 10.0e3                           # Table 7-2 (p.19): TI's bottom resistor
CSS = 47e-9                           # Figure 7-1 (p.17): TI's EVM value

# ---------------------------------------------------------------- LM74700-Q1 (state/datasheets/lm74700-q1.md)
A_OP_MIN, A_POR_RISE_MAX = 4.0, 3.9   # p.6  [rendered p.6]
A_POR_FALL = (2.2, 2.8, 3.1)          # p.6  [rendered p.6]
VAK_REG = (13e-3, 20e-3, 29e-3)       # p.6  [rendered p.6]
VAK_FULL = (34e-3, 50e-3, 57e-3)      # p.6  [rendered p.6]
VAK_REV = (-17e-3, -11e-3, -2e-3)     # p.6  [rendered p.6]
T_REV = (0.45e-6, 0.75e-6)            # p.7 typ, max  [rendered p.7]
I_GATE_SRC = (3e-3, 11e-3)            # p.6 min, typ  [rendered p.6]
I_GATE_SINK_TYP = 2.37                # p.6 typ only
CP_SRC_12V = (162e-6, 300e-6, 600e-6)  # p.7 at VCAP-ANODE = 7 V, ANODE 12 V  [rendered p.7]
CP_V_AT_3V2_MIN = 8.0                 # p.7 charge pump voltage at ANODE = 3.2 V, load <= 30 uA  [rendered p.7]
CP_ON = (10.8, 12.1, 12.9)            # p.7 at ANODE 12 V  [rendered p.7]
CP_OFF = (11.6, 13.0, 13.9)           # p.7  [rendered p.7]
VCAP_UVLO_RISE = (5.8, 6.6, 7.7)      # p.7  [rendered p.7]
I_CATH_MAX = 2.2e-6                   # p.7 CATHODE sink, VAK = -100 mV (1.2 typ)  [rendered p.7]
IQ_LM = (80e-6, 130e-6)               # p.6 typ, max at ANODE 12 V  [rendered p.6]
CP_I_5V1 = 250e-6                     # Figure 7-5 (p.8) [curve]: about 250 uA at ANODE 5.1 V, 25 C, VCAP 6 V (300 uA at >= 6 V)
GATE_ABS = 15.0                       # p.5 GATE to ANODE abs max

# ---------------------------------------------------------------- FET BSC014N04LS (refs/datasheets/bsc014n04ls.pdf, Rev 2.7)
FET_RDS_45 = (1.5e-3, 1.9e-3)         # p.4 typ, max at VGS 4.5 V, 25 C  [rendered p.4]
FET_RDS_10 = (1.1e-3, 1.4e-3)         # p.4  [rendered p.4]
FET_VTH = (1.2, 2.0)                  # p.4 min, max  [rendered p.4]
FET_IDSS_25, FET_IDSS_125 = 1e-6, 100e-6   # p.4 max at VDS 40 V  [rendered p.4]
FET_CISS = (4300e-12, 6020e-12)       # p.4 typ, max  [rendered p.4]
FET_VSD_MAX = 1.0                     # p.4 body diode at 50 A, 25 C (0.82 typ)
FET_RTHJA, FET_RTHJC = 50.0, 1.3      # p.3 max, 6 cm2 copper / case
FET_TJ_MAX, FET_VGS_ABS, FET_VDS = 150.0, 20.0, 40.0   # p.3, p.1
FET_HOT = 1.6                         # ASSUMED RDS(on) rise at 125 C (figure not read; 1.65 is the BSC070N10LS5 figure)

# ---------------------------------------------------------------- inductor Sunlord MWSA1004S-3R3MT (refs/datasheets/mwsa1004s.pdf)
L_NOM, L_TOL = 3.3e-6, 0.20           # p.8 table  [rendered p.8]
L_DCR_MAX = 11.8e-3                   # p.8  [rendered p.8]
L_ISAT = (12.8, 16.0)                 # p.8 columns "Max." and "Typ."; the lower one is used as the rating  [rendered p.8]
L_IRMS = (9.5, 11.0)                  # p.8 "Heat Rating Current"  [rendered p.8]
L_H_MAX = 3.8 + 0.2                   # p.2 dimension C = 3.8 +/- 0.2 mm  [rendered p.2]
L_T_MAX = 125.0                       # p.1 "-40 to +125 C (including self-heating)"

# ---------------------------------------------------------------- system inputs
VBAT = (9.2, 12.8, 14.6)              # SPEC 1.1
I_PI = 5.0                            # SPEC 1.1
T_AMB, T_BOARD = 45.0, 60.0           # task / SPEC 16.5
V_USB_C = 5.25                        # task statement (the Pi's own supply present, our rail off)
HEIGHT_LIMIT = 8.0                    # mm under the heat spreader (15.6 mm elsewhere), CAD_SYNC.md
# Harness (refs/pcb_envelope/harness_routes.json route "pi": 80 mm, "ribbon / 22"; MEC-001c limit 100 mm).
# Wire gauge is 20 AWG: DECISIONS.md D-014 connector table, Pi harness row ("2 x +5 V, 3 x GND, 20 AWG"); B10_pi.yaml J1001. Was 22 AWG here.
# J1001 circuit table, DECISIONS.md D-016 F1 rev 3 (as in B10_pi.yaml nets +5V_PI and GND): +5 V on circuits 13, 14; GND on 4, 5, 12.
N_5V, N_GND = 2, 3                    # SPEC 1.3: "5.1 V on two circuits, GND on at least three circuits"; D-016 F1 rev 3
J1001_5V, J1001_GND = (13, 14), (4, 5, 12)
HARNESS_AWG = 20
# PHYSICAL CONSTANT, the same construction as calcs/battery_side.md section 1.3 (IACS annealed copper 1.7241e-8 ohm m at 20 C, AWG diameter
# rule): 20 AWG = 0.812 mm, 33.3 mohm/m solid; stranding adds to it. 22 AWG by the same rule is 53.0 mohm/m, the figure used before.
AWG_MOHM_PER_M = 1.7241e-8 / (math.pi * (0.127e-3 * 92 ** ((36 - HARNESS_AWG) / 39)) ** 2 / 4) * 1e3
AWG22_OLD = 53.0
CU_TC = 0.00393                       # copper temperature coefficient per C (physical constant, as battery_side.py)
# J1001 Molex 43045-1401 current per circuit, wire-to-board, 20 AWG: 12-circuit column 5 A, 24-circuit column 4.5 A; no 14-circuit column
# (state/datasheets/connectors.md slot 6; refs/datasheets/txt/molex_ps-43045-001_microfit.txt p.8, "CURRENT DERATING REFERENCE INFORMATION":
# reference only, 30 C rise, all circuits powered; the 12-circuit figure is marked interpolated). 22 AWG: 4 A / 3.5 A.
J1001_A_24, J1001_A_12, J1001_A_24_22AWG = 4.5, 5.0, 3.5
# Micro-Fit specification limits (same text file p.12, section 6.1 items 1 and 2): contact resistance 10 mohm maximum initial,
# wire termination (crimp) 5 mohm maximum initial. Used for a sensitivity row only; the baseline keeps the earlier ASSUMED figures.
UF3_RC_MAX, UF3_CRIMP_MAX = 10e-3, 5e-3
RC_BOARD = (5e-3, 10e-3)              # ASSUMED typ, max: board-end crimp contact (connector not chosen, no datasheet in repo)
RC_PI = (10e-3, 20e-3)                # ASSUMED typ, max: 2.54 mm crimp socket on the Pi header pin (no datasheet in repo)
R_PCB = (1e-3, 2e-3)                  # ASSUMED typ, max each way: board copper between buck, FET and connector
# Isolation link JP1002 = Bourns CSS2H-2512R-1L00F used as a link (B10_pi.yaml, PROPOSED 2026-11-30; state/OPEN_PARTS.md section 4).
# state/datasheets/css2h-2512r-1l00f.md section 3 (p.1): 1.0 mohm, +/-1 %, 5 W at a 70 C terminal; section 5 (p.1): TCR including terminals +/-75 ppm/C.
# It sits between PI_5V_BUCK (where FB is taken) and PI_5V_ANODE, so its drop is outside the regulation loop.
JP_R, JP_TOL, JP_TCR, JP_P = 1.0e-3, 0.01, 75e-6, 5.0
R_LINK = (JP_R, JP_R * (1 + JP_TOL + JP_TCR * (T_BOARD - 25)))   # typ, max at a 60 C board [calc]; solder joints are inside the ASSUMED R_PCB
L_FOOTPRINT = "dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm"      # state/footprints.json, part MWSA1004S-3R3MT (drawn 2026-11-30, verdict PASS)
L_FOOTPRINT_OLD = "copper-lcsc:IND-SMD_L11.5-W10.0_FXL1040"       # same entry, "previous": imported, verdict FAIL
OLD_DROP = (0.104, 0.190, 0.211)      # typ / worst / sensitivity drop of the previous issue (state/calcs/pi_rail.md before this revision), V
V_HDR_MIN = 5.0                       # SPEC 1.3 / MEC-001c: >= 5.0 V at the Pi header at 5 A
# Pi 5 limits at the header (state/datasheets/rpi5.md section 2 items 4 and 6, concerns 2 and 3)
PI_UV_NOM, PI_UV_TOL = 4.63, 0.05     # [DOC-PSU] / [DOC-CFG]: low-voltage detection "below 4.63 V (+/-5%)": cores and GPU throttled
PI_FLOOR = PI_UV_NOM * (1 + PI_UV_TOL)  # 4.86 V: highest voltage at which a worst-case Pi may still flag under-voltage [calc]
PI_ADVICE = 4.8                       # [DOC-CFG]: "essential to keep the supply voltage above 4.8 V"
PI_CEIL = 5.25                        # NOT a Pi 5 figure: sister CM5 "4.75 V to 5.25 V" ([CM5] p.20); rpi5.md concern 2 working ceiling
# Input capacitor CL31B106KBHNNNE (state/datasheets/cl31b106kbhnnne.md, Samsung web library "DCBias", typical, 25 C)
CIN_BIAS = {9.2: 0.579, 12.8: 0.435, 14.6: 0.376}   # fraction of nominal left: -42.1 %, -56.5 %, -62.4 %
CIN_TOL = 0.10                        # +/-10 % (K)
CIN_AC = 0.19                         # about -19 % at 0.1 V rms against the 1 V measurement level (web library "ACVolt")
CIN_MIN_TI = 10e-6                    # tps56837.md p.20: ceramic "over 10 uF" plus 0.1 uF
VIN_RIPPLE_TARGET = 0.200             # ASSUMED target, V p-p at the buck VIN pins; no requirement or datasheet gives one
# Inductor saturation curve, MWSA1004S-3R3MT (state/datasheets/mwsa1004s-3r3mt.md, catalogue p.24, typical) [curve]: (A, uH)
SAT_CURVE = [(0, 3.3), (6, 3.1), (9, 2.9), (11, 2.75), (12.8, 2.65), (16, 2.35), (21, 1.95), (27, 1.4)]
# Alternative inductor Vishay IHLP4040DZER3R3M01 (refs/datasheets/ihlp4040dz-01.pdf, doc 34193 rev 27-Aug-2021, p.1 rendered)
IHLP_DCR = (13.70e-3, 14.40e-3)       # typ, max at 25 C
IHLP_IHEAT, IHLP_ISAT = 10.0, 18.6    # both "DC TYP.": 40 C rise / L0 drops approximately 20 %
IHLP_H_MAX = 4.0                      # mm max
# BSC014N04LS body diode at 5 A (state/datasheets/bsc014n04ls.md Diagram 12, p.8) [curve]
FET_VSD_5A = (0.72, 0.85)             # typical / "25 C, max" curve
FET_VSD_5A_150C = 0.55                # typical at 150 C
FET_PTOT_TA = 2.5                     # p.3: power dissipation at TA = 25 C, RthJA 50 K/W
CTH_BOARD = 2.2                       # ASSUMED J/K: 6 cm2 of 1.6 mm FR4 (about 1.9) + 2 x 70 um copper (0.3) + package; not from any datasheet

P("# B10 Pi 5 V rail: TPS56837 buck, LM74700-Q1 ideal diode, harness drop\n")
P("Generated by `state/calcs/pi_rail.py`. Requirements: PWR-007, PWR-018, PRT-005, PRT-006, MCU-005, MCU-008, INT-008 "
  "(also MEC-001c, REL-010). Status: PROPOSED for Gate 1. Nothing here is approved.\n")
P("Sources: `state/datasheets/tps56837.md`, `lm74700-q1.md`, `hat_plus.md`, `sqja36ep.md` (alternatives table), "
  "`tps25947.md`, `bulk_caps.md`; `refs/datasheets/bsc014n04ls.pdf`; new this iteration "
  "`refs/datasheets/mwsa1004s.pdf` (Sunlord MWSA-S catalogue, image-only PDF, read from rendered pages 2 and 8). "
  "Page numbers are in the script comments. [calc] = arithmetic here, [curve] = read by eye from a figure, "
  "ASSUMED = not in any repo file.\n")
P("**Electrical-table values whose min/typ/max column was confirmed on a rendered page:** TPS56837 p.5 (VFB 0.591 / 0.6 / 0.609 "
  "and 0.594 / 0.606, valley limit 6 / 7.2 / 8.5 A and 8 / 9.6 / 11.1 A, EN rising 1.18 typ / 1.26 max, EN falling 1.0 min / 1.07 typ, "
  "EN currents typ only, UVLO 4.0 / 4.2 / 4.4 V), p.6 (peak limit 12.75 / 15 / 17.25 A, PG sink 10 mA min, soft-start and UVP rows typ only); "
  "LM74700-Q1 p.6 (operating 4 V min, POR rising 3.9 V max, V(AK) regulation 13 / 20 / 29 mV, reverse threshold -17 / -11 / -2 mV, "
  "gate source 3 mA min / 11 typ, IQ 80 typ / 130 max uA), p.7 (charge pump 8 V min at 3.2 V, turn-on 10.8 / 12.1 / 12.9 V, turn-off 11.6 / 13 / 13.9 V, "
  "VCAP UVLO rising 5.8 / 6.6 / 7.7 V, CATHODE sink 2.2 uA max, reverse turn-off 0.45 typ / 0.75 us max); "
  "BSC014N04LS p.4 (VGS(th) 1.2 min / 2 max, RDS(on) 1.5 typ / 1.9 max at 4.5 V, IDSS 1 uA / 100 uA max, Ciss 4300 typ / 6020 max); "
  "MWSA1004S-3R3MT p.8 (DCR 11.8 mohm max, Isat 12.8 / 16.0 A, Irms 9.5 / 11.0 A).\n")

CHANGES_AT = len(out)                 # the "changes in this revision" list is spliced in here at the end of the script

# ---------------------------------------------------------------- 1. MODE, frequency
P("## 1. MODE resistor and switching frequency\n")
P(f"- MODE = **{fmt(MODE_R)} 1 %** to AGND selects **500 kHz and the lower valley current limit ILIM-1** "
  f"({ILIM1[0]:.0f} / {ILIM1[1]} / {ILIM1[2]} A) (Table 6-1, p.13). It is read once at start-up and latched until VIN or EN toggles.")
P("- Light-load mode is fixed by the part number: TPS56837 = Eco-mode (pulse skipping) (p.1).")
P(f"- Duty cycle 5.2 V / 9.2 V = {5.2/9.2*100:.0f} %, under the 62 % point where the part starts lowering its frequency (p.16), "
  "so it stays at 500 kHz over the whole battery range. No frequency tolerance is given (typ only, p.6).\n")

# ---------------------------------------------------------------- 2. harness drop budget (needed before the divider)
P("## 2. Voltage drop from the buck output to the Pi header at 5 A (PWR-018, MEC-001c)\n")


def harness(length_mm, temp, n5, ng, worst, rc_board_max=None):
    rw = AWG_MOHM_PER_M * 1e-3 * length_mm / 1000 * (1 + CU_TC * (temp - 20))
    k = 1 if worst else 0
    per = rw + (rc_board_max if (worst and rc_board_max) else RC_BOARD[k]) + RC_PI[k]
    return rw, per, per / n5 + per / ng + 2 * R_PCB[k]


fet_ir_hot = I_PI * FET_RDS_45[1] * FET_HOT
P(f"Ideal-diode FET: at 5 A the BSC014N04LS drops only {I_PI*FET_RDS_45[1]*1e3:.1f} mV fully on at 25 C "
  f"({fet_ir_hot*1e3:.1f} mV at 125 C, hot factor ASSUMED), which is below the LM74700's {VAK_REG[1]*1e3:.0f} mV regulation point. "
  f"The controller therefore holds the drop at **{VAK_REG[0]*1e3:.0f} / {VAK_REG[1]*1e3:.0f} / {VAK_REG[2]*1e3:.0f} mV** (min / typ / max) "
  "at every load from 0 to 5 A [calc from p.6, p.15].\n")
P(f"Harness assumption (stated, to be confirmed in `out/HARNESS.md`): **{N_5V} x 5 V circuits and {N_GND} x GND circuits** "
  f"(SPEC 1.3; J1001 circuits {J1001_5V[0]}, {J1001_5V[1]} and {J1001_GND[0]}, {J1001_GND[1]}, {J1001_GND[2]}, D-016 F1 rev 3), **{HARNESS_AWG} AWG (D-014)**, {AWG_MOHM_PER_M:.1f} mohm/m at 20 C "
  f"(physical constant, solid copper, as `battery_side.md` section 1.3; the previous issue used 22 AWG, {AWG22_OLD:.0f} mohm/m), 80 mm (`harness_routes.json`) and the 100 mm limit of MEC-001c. "
  f"Contact resistance **ASSUMED**: board end {RC_BOARD[0]*1e3:.0f} typ / {RC_BOARD[1]*1e3:.0f} max mohm, Pi-header crimp socket "
  f"{RC_PI[0]*1e3:.0f} typ / {RC_PI[1]*1e3:.0f} max mohm. Board copper **ASSUMED** {R_PCB[0]*1e3:.0f} typ / {R_PCB[1]*1e3:.0f} max mohm each way.\n")
P(f"Isolation link JP1002 (new in this revision): CSS2H-2512R-1L00F, {JP_R*1e3:.1f} mohm +/-{JP_TOL*100:.0f} %, +/-{JP_TCR*1e6:.0f} ppm/C including terminals (`css2h-2512r-1l00f.md` sections 3 and 5, p.1), in series between the buck output "
  f"(PI_5V_BUCK, where the feedback divider is taken) and the ideal-diode FET (PI_5V_ANODE), so the loop does not correct its drop: {I_PI*R_LINK[0]*1e3:.1f} mV typical, "
  f"{I_PI*R_LINK[1]*1e3:.2f} mV at +1 % and a {T_BOARD:.0f} C board, at 5 A; nothing at no load [calc].\n")
P("| Case | Wire, one circuit (mohm) | One circuit with 2 contacts (mohm) | Loop resistance (mohm) | Harness + copper drop at 5 A (mV) | + link JP1002 (mV) | + FET (mV) | **Total (mV)** |\n|---|---|---|---|---|---|---|---|")
cases = {}
for name, L, T, n5, ng, worst in (("typical: 80 mm, 20 C, typ contacts", 80, 20, N_5V, N_GND, False),
                                  ("worst: 100 mm, 60 C, max contacts", 100, 60, N_5V, N_GND, True),
                                  ("worst, if 4 x 5 V and 4 x GND were possible", 100, 60, 4, 4, True),
                                  ("sensitivity: worst, with the Micro-Fit specification limits at the board end (10 mohm contact + 5 mohm crimp, UF3-PS p.12) in place of the ASSUMED 10 mohm",
                                   100, 60, N_5V, N_GND, "spec")):
    rw, per, loop = harness(L, T, n5, ng, bool(worst), (UF3_RC_MAX + UF3_CRIMP_MAX) if worst == "spec" else None)
    vf = VAK_REG[2] if worst else VAK_REG[1]
    v_link = I_PI * R_LINK[1 if worst else 0]
    tot = I_PI * loop + v_link + vf
    cases[name] = tot
    P(f"| {name} | {rw*1e3:.2f} | {per*1e3:.1f} | {loop*1e3:.1f} | {I_PI*loop*1e3:.0f} | {v_link*1e3:.1f} | {vf*1e3:.0f} | **{tot*1e3:.0f}** |")
drop_typ, drop_max, drop_4x, drop_spec = list(cases.values())
P("")
P(f"- **JP1002 adds {I_PI*R_LINK[0]*1e3:.1f} to {I_PI*R_LINK[1]*1e3:.1f} mV at 5 A**: totals {drop_typ*1e3:.0f} mV typical and {drop_max*1e3:.0f} mV worst (were {OLD_DROP[0]*1e3:.0f} and {OLD_DROP[1]*1e3:.0f} without the link). "
  f"Loss in the link {I_PI**2*R_LINK[1]*1e3:.0f} mW at 5 A = {I_PI**2*R_LINK[1]/JP_P*100:.1f} % of its {JP_P:.0f} W (terminal at or below 70 C; about 4.25 W at an 85 C terminal [curve], same file section 4). "
  f"The intent asks for >= 6.3 A and <= 2 mohm: {JP_R*1e3:.0f} mohm meets the second; the sheet gives no current rating, only power (sqrt(5 W / 1 mohm) = 70.7 A is arithmetic, `css2h-2512r-1l00f.md` section 3).")
P(f"- The drop is dominated by the **assumed contact resistances**, not by the wire ({harness(100,60,N_5V,N_GND,True)[0]*1e3:.1f} mohm of "
  f"wire against {(RC_BOARD[1]+RC_PI[1])*1e3:.0f} mohm of contacts per circuit in the worst row). The real connector datasheets decide this number.")
P(f"- With {HARNESS_AWG} AWG the wire is {harness(100,60,N_5V,N_GND,True)[0]*1e3:.2f} mohm per circuit in the worst row against {AWG22_OLD*1e-3*0.1*(1+CU_TC*40)*1e3:.2f} mohm with 22 AWG: "
  f"the loop falls by {(AWG22_OLD-AWG_MOHM_PER_M)*1e-3*0.1*(1+CU_TC*40)*(1/N_5V+1/N_GND)*1e3:.1f} mohm, {I_PI*(AWG22_OLD-AWG_MOHM_PER_M)*1e-3*0.1*(1+CU_TC*40)*(1/N_5V+1/N_GND)*1e3:.0f} mV at 5 A.")
P(f"- The sensitivity row is not the baseline: it shows that the board-end connector's own specification limits (contact 10 mohm + crimp 5 mohm, maximum initial, "
  f"`refs/datasheets/txt/molex_ps-43045-001_microfit.txt` p.12) are above the 10 mohm assumed for that end, and would add {(drop_spec-drop_max)*1e3:.0f} mV. Section 3 shows what that does to the header voltage.")
P("- The number of 5 V and GND pins on the Pi header is NOT FOUND in the repo (`hat_plus.md` concern 6); the 4 + 4 row only shows what more circuits would buy.\n")

P("### 2.1 Current per connector circuit, J1001 (INT-003, CON-006)\n")
P(f"J1001 = Molex 43045-1401, table of DECISIONS.md D-016 F1 rev 3 as carried by `B10_pi.yaml`: +5 V on circuits {J1001_5V[0]} and {J1001_5V[1]} (top row), GND on circuits "
  f"{J1001_GND[0]}, {J1001_GND[1]} (bottom row) and {J1001_GND[2]} (top row, the only row neighbour of +5 V); 6 and 7 empty; the rest are signals. "
  f"Rating per circuit at {HARNESS_AWG} AWG, wire-to-board: {J1001_A_24} A (24-circuit column) and {J1001_A_12:.0f} A (12-circuit column, interpolated); no 14-circuit column exists, the 24-circuit figure is used "
  "(`connectors.md` slot 6; Micro-Fit specification p.8: reference only, 30 C rise, all circuits powered).\n")
P(f"| Case | Circuits | Current per circuit | Of {J1001_A_24} A | 80 % rule (SPEC 1.3) |\n|---|---|---|---|---|")
oc_hi_fwd = None   # filled in section 10; the fault row is written there
for name, circ, i in ((f"+5 V, {I_PI:.0f} A shared equally", f"{J1001_5V[0]}, {J1001_5V[1]}", I_PI / N_5V),
                      (f"GND, {I_PI:.0f} A shared equally", f"{J1001_GND[0]}, {J1001_GND[1]}, {J1001_GND[2]}", I_PI / N_GND),
                      ("+5 V, one circuit open: the other carries all of it", f"{J1001_5V[0]} or {J1001_5V[1]}", I_PI),
                      ("GND, one circuit open: two carry it", "two of three", I_PI / (N_GND - 1)),
                      ("GND, two circuits open", "one of three", I_PI)):
    P(f"| {name} | {circ} | {i:.2f} A | {i/J1001_A_24*100:.0f} % | {'pass' if i <= 0.8*J1001_A_24 else 'FAIL'} |")
P("")
P(f"- **Normal use passes: {I_PI/N_5V:.2f} A per +5 V circuit is {I_PI/N_5V/J1001_A_24*100:.0f} % of {J1001_A_24} A, {I_PI/N_GND:.2f} A per GND circuit is {I_PI/N_GND/J1001_A_24*100:.0f} %.** "
  f"With 22 AWG, as this calc assumed before, the +5 V circuits were at {I_PI/N_5V/J1001_A_24_22AWG*100:.0f} % of {J1001_A_24_22AWG} A.")
P(f"- Sharing is not guaranteed by the maker (`connectors.md` slot 6: no current-sharing statement found). One open +5 V circuit puts {I_PI:.0f} A on the other, {I_PI/J1001_A_24*100:.0f} % of the "
  f"30 C-rise figure: over the rule, not destructive. The two +5 V wires must be the same length (B10_pi.yaml J1001 note). The third GND circuit means one open ground still leaves {I_PI/(N_GND-1):.2f} A per circuit ({I_PI/(N_GND-1)/J1001_A_24*100:.0f} %).")
P("- The table is for all circuits powered; here 5 of 14 carry power current, which is on the safe side (`connectors.md` slot 6).")
P("- Above 5 A nothing limits the current until the buck's valley limit acts (section 10): the per-circuit figure for that case is given there.")
P("- **The Pi end is still open:** the rating of the 2.54 mm crimp socket on the Pi's header pins and of the header pins themselves is NOT FOUND in any repo file (`hat_plus.md` section 9), "
  "so INT-003 can be checked for the board end only.\n")

# ---------------------------------------------------------------- 3. FB divider
P("## 3. Feedback divider and output voltage (PWR-007, PWR-018)\n")
P("Equation 6 (p.18): VOUT = 0.6 V x (1 + R6 / R7), R7 = 10.0 k (Table 7-2, p.19). Tolerance = VFB (0.591 to 0.609 V over -40 to 150 C, "
  "+/-1.5 %) and the resistor ratio. Load and line regulation are plotted (Figures 7-3, 7-4, p.21) but not read numerically, so they are not included.\n")


def vout(vfb, r6, r7):
    return vfb * (1 + r6 / r7)


def vrange(r6, r7, rtol):
    lo = vout(VFB_FULL[0], r6 * (1 - rtol), r7 * (1 + rtol))
    hi = vout(VFB_FULL[2], r6 * (1 + rtol), r7 * (1 - rtol))
    return lo, vout(0.6, r6, r7), hi


def best_pair(target):
    best = None
    for b in [v * 1e4 for v in series(96) if 1.0 <= v <= 1.5]:
        r6 = nearest(b * (target / 0.6 - 1), 96)
        e = abs(vout(0.6, r6, b) - target)
        if best is None or e < best[0] - 1e-6:
            best = (e, r6, b)
    return best[1], best[2]


tol_low = 1 - vrange(75.0e3, R7, 0.001)[0] / 5.1          # fractional low-side error, 0.1 % resistors
tol_high = vrange(75.0e3, R7, 0.001)[2] / 5.1 - 1
need_worst = (V_HDR_MIN + drop_max) / (1 - tol_low)
need_typ = (V_HDR_MIN + drop_typ) / (1 - tol_low)
nom_min_floor = (PI_FLOOR + drop_max) / (1 - tol_low)     # lowest nominal that keeps the header above 4.86 V at 5 A, worst drop
nom_max_ceil = (PI_CEIL + VAK_REG[0]) / (1 + tol_high)    # highest nominal that keeps the header under 5.25 V at no load


def margins(r6, r7):
    a = vrange(r6, r7, 0.001)
    return a[0] - drop_max - PI_FLOOR, PI_CEIL - (a[2] - VAK_REG[0])


def best_single_pair():
    """Single E96 pair, R7 10 k to 20 k, with the largest smaller-margin against floor and ceiling."""
    best = None
    r7s = [v * 1e4 for v in series(96) if 1.0 <= v <= 2.0]
    r6s = [v * m for m in (1e4, 1e5) for v in series(96) if 60e3 <= v * m <= 200e3]
    for r7 in r7s:
        for r6 in r6s:
            m = min(margins(r6, r7))
            if best is None or m > best[0] + 1e-9:
                best = (m, r6, r7)
    return best[1], best[2]


P(f"**The Pi's real limits at the header (`rpi5.md` section 2, concerns 2 and 3).** Floor: the Pi 5 flags under-voltage and throttles \"below {PI_UV_NOM} V (+/-5%)\" "
  f"([DOC-PSU], [DOC-CFG]), so a worst-case board can do so at up to **{PI_FLOOR:.2f} V** [calc]; Raspberry Pi also says \"essential to keep the supply voltage above {PI_ADVICE} V\" ([DOC-CFG]). "
  f"Ceiling: **no Pi 5 maximum is published**; the only official window is the sister Compute Module 5's \"4.75 V to 5.25 V\" ([CM5] p.20), taken as the working ceiling "
  f"of **{PI_CEIL} V** (`rpi5.md` concern 2). The SPEC's own target is >= {V_HDR_MIN:.1f} V at the header at 5 A (SPEC 1.3, MEC-001c).\n")
P(f"What is included: VFB {VFB_FULL[0]} to {VFB_FULL[2]} V over -40 to 150 C (`tps56837.md` p.5), 0.1 % resistors both ways, the ideal-diode FET drop "
  f"({VAK_REG[0]*1e3:.0f} mV minimum at no load, {VAK_REG[2]*1e3:.0f} mV maximum at 5 A, section 2), and the harness assumption of section 2 "
  f"(loop {harness(80,20,N_5V,N_GND,False)[2]*1e3:.1f} mohm typical, {harness(100,60,N_5V,N_GND,True)[2]*1e3:.1f} mohm worst, ASSUMED contacts): "
  f"{drop_typ*1e3:.0f} mV typical and {drop_max*1e3:.0f} mV worst at 5 A including the FET and the isolation link JP1002 ({I_PI*R_LINK[1]*1e3:.1f} mV worst). "
  "Not included, because no number has been read: output ripple, load-step overshoot and undershoot, the Eco-mode light-load offset, line and load regulation (Figures 7-3, 7-4, p.21).\n")
r6e, r7e = best_single_pair()
opts = [("A: SPEC value 5.10 V", 75.0e3, R7, "75 k"),
        ("B: previous proposal", nearest(R7 * (5.2 / 0.6 - 1), 96), R7, None),
        ("C: nearest E96 pair to 5.25 V", *best_pair(5.25), None),
        ("D: 75.0 k + 1.00 k in series", 76.0e3, R7, "75 k + 1 k"),
        ("E: best single E96 pair", r6e, r7e, None)]
P("| Option | R6 / R7 | Buck output min / typ / max (V) | Header at 5 A, worst drop, min output (V) | Header at 5 A, typical drop, min output / nominal output (V) | Header at no load, max output (V) | "
  f"Margin to the {PI_FLOOR:.2f} V floor (mV) | Margin to the {PI_CEIL} V ceiling (mV) | SPEC >= {V_HDR_MIN:.1f} V at 5 A, all corners? | Verdict |\n|---|---|---|---|---|---|---|---|---|---|")
rows = {}
for name, r6, r7, label in opts:
    a = vrange(r6, r7, 0.001)
    mf, mc = margins(r6, r7)
    rows[name] = (r6, r7, a)
    spec = "yes" if a[0] - drop_max >= V_HDR_MIN else ("typical drop only" if a[0] - drop_typ >= V_HDR_MIN else "no")
    verdict = "fits the window" if (mf >= 0 and mc >= 0) else ("under the floor at 5 A" if mf < 0 else "over the ceiling at no load")
    P(f"| {name} | {label or fmt(r6)} / {fmt(r7)} | {a[0]:.3f} / {a[1]:.3f} / {a[2]:.3f} | {a[0]-drop_max:.3f} | {a[0]-drop_typ:.3f} / {a[1]-drop_typ:.3f} | {a[2]-VAK_REG[0]:.3f} | "
      f"{mf*1e3:+.0f} | {mc*1e3:+.0f} | {spec} | **{verdict}** |")
P("")
aA, aB, aC, aD, aE = (rows[o[0]][2] for o in opts)
window = PI_CEIL + VAK_REG[0] - PI_FLOOR
band = (tol_low + tol_high) * 5.16
P(f"- **The window is {(PI_CEIL-PI_FLOOR)*1e3:.0f} mV wide and this design uses almost all of it**: regulator tolerance band {band*1e3:.0f} mV "
  f"(-{tol_low*100:.2f} % / +{tol_high*100:.2f} %) plus {(drop_max-VAK_REG[0])*1e3:.0f} mV of load-dependent drop. A nominal set point passes both limits only between "
  f"**{nom_min_floor:.3f} V and {nom_max_ceil:.3f} V** [calc].")
P(f"- Option A (5.10 V) can put the header at {aA[0]-drop_max:.2f} V at 5 A with the worst harness: under the {PI_FLOOR:.2f} V under-voltage corner. "
  f"Options B and C (the previous proposal and above) can reach {aB[2]-VAK_REG[0]:.2f} / {aC[2]-VAK_REG[0]:.2f} V at no load: over the {PI_CEIL} V working ceiling.")
P(f"- **The SPEC's \"{V_HDR_MIN:.1f} V at the header at 5 A\" cannot be guaranteed under a {PI_CEIL} V ceiling with this harness assumption.** It needs a nominal of {need_typ:.2f} V "
  f"(typical drop) to {need_worst:.2f} V (worst drop), against a ceiling-limited maximum of {nom_max_ceil:.3f} V. To guarantee it at {nom_max_ceil:.3f} V the total drop at 5 A "
  f"must be under {(nom_max_ceil*(1-tol_low)-V_HDR_MIN)*1e3:.0f} mV, i.e. a loop resistance under "
  f"{((nom_max_ceil*(1-tol_low)-V_HDR_MIN-VAK_REG[2])/I_PI-R_LINK[1])*1e3:.0f} mohm after the FET's {VAK_REG[2]*1e3:.0f} mV and the link's {R_LINK[1]*1e3:.2f} mohm [calc]; the assumption here is "
  f"{harness(80,20,N_5V,N_GND,False)[2]*1e3:.0f} to {harness(100,60,N_5V,N_GND,True)[2]*1e3:.0f} mohm. Either the SPEC line becomes \"above the Pi's under-voltage threshold\", "
  "or the harness is made lower-resistance (more 5 V and GND circuits, measured contacts), or a ceiling above 5.25 V is accepted on evidence. Decision for Adi.")
P(f"- **RECOMMENDED: option D, R6 = 75.0 k + 1.00 k in series (76.0 k), R7 = {fmt(R7)}, all 0.1 %: nominal {aD[1]:.3f} V.** Buck output {aD[0]:.3f} to {aD[2]:.3f} V. "
  f"Header at 5 A: {aD[0]-drop_max:.3f} V in the worst corner ({(aD[0]-drop_max-PI_FLOOR)*1e3:.0f} mV above the floor), {aD[1]-drop_typ:.3f} V with nominal parts and the typical drop. "
  f"Header at no load: {aD[2]-VAK_REG[0]:.3f} V at most ({(PI_CEIL-aD[2]+VAK_REG[0])*1e3:.0f} mV under the ceiling). It is the only option in the table inside both limits; "
  f"two standard E96 values in series are used because no single E96 pair lands in the {(nom_max_ceil-nom_min_floor)*1e3:.0f} mV-wide slot "
  f"(the best single pair, option E, {fmt(r6e)} / {fmt(r7e)}, gives {aE[1]:.3f} V and misses one limit by {abs(min(margins(r6e, r7e)))*1e3:.0f} mV).")
P(f"- PWR-007 as worded (5.1 V +/-2 %, 5.00 to 5.20 V at the buck): option D's output band is {aD[0]:.3f} to {aD[2]:.3f} V, so it is over the +2 % side by "
  f"{(aD[2]-5.2)*1e3:.0f} mV in the worst corner. The requirement wording needs the same ruling as before.")
aV7 = vrange(75.1e3, R7, 0.001)
mfV7, mcV7 = margins(75.1e3, R7)
P(f"- **V7 (3 Dec 2026, critic 2026-12-03 M7; DECISIONS D-034): the netlist takes PWR-007 as worded. R1020 = 100 R (1 %, its tolerance moves the output by 0.001 %), "
  f"R6 = 75.0 k + 100 R = 75.1 k, R7 = {fmt(R7)}: nominal {aV7[1]:.3f} V, buck output {aV7[0]:.3f} to {aV7[2]:.3f} V, inside 4.998 to 5.202 V.** "
  f"Cost: header at 5 A in the worst corner {aV7[0]-drop_max:.3f} V, **{abs(mfV7)*1e3:.0f} mV {'above' if mfV7 >= 0 else 'UNDER'} the {PI_FLOOR:.2f} V worst-case under-voltage flag** "
  f"(typical parts and drop: {aV7[1]-drop_typ:.3f} V); at no load {aV7[2]-VAK_REG[0]:.3f} V ({mcV7*1e3:.0f} mV under the {PI_CEIL} V ceiling). "
  "So in the worst corner a Pi at its full 5 A may report under-voltage; the owner exception on the Pi rail records it. Option D above is the alternative (inside the Pi limits, outside PWR-007 by 47 mV).")
P(f"- The margins are {(aD[0]-drop_max-PI_FLOOR)*1e3:.0f} and {(PI_CEIL-aD[2]+VAK_REG[0])*1e3:.0f} mV, smaller than a plausible ripple or load-step excursion. They are margins on a calculation whose "
  "largest term (contact resistance) is assumed. Measure the header voltage at 0 A and 5 A on the first board.")
P(f"- **Sensitivity to the board-end connector's specification limits** (section 2, last row: 10 mohm contact + 5 mohm crimp, maximum initial): worst drop {drop_spec*1e3:.0f} mV instead of {drop_max*1e3:.0f} mV; "
  f"option D's header at 5 A in the worst corner would be {aD[0]-drop_spec:.3f} V, {abs(aD[0]-drop_spec-PI_FLOOR)*1e3:.0f} mV {'above' if aD[0]-drop_spec >= PI_FLOOR else '**UNDER**'} the {PI_FLOOR:.2f} V floor. "
  "The baseline assumption (10 mohm maximum at that end) is therefore not covered by the maker's own limit; the set point is NOT changed here.")
sp_rows = []
for r20 in sorted([v * 1e2 for v in series(96) if 9.0 <= v < 10.0] + [v * 1e3 for v in series(96) if 1.0 <= v <= 1.16]):
    mf_, mc_ = margins(75.0e3 + r20, R7)
    sp_rows.append((r20, vout(0.6, 75.0e3 + r20, R7), mf_, mc_))
best_sp = max(sp_rows, key=lambda r: min(r[2], r[3]))
mfD, mcD = margins(76.0e3, R7)
P(f"- **Does {aD[1]:.3f} V still stand with JP1002 in the path? Yes.** The link takes {I_PI*R_LINK[1]*1e3:.0f} mV from the floor margin only (it carries no current at no load): "
  f"**{mfD*1e3:.0f} mV above the {PI_FLOOR:.2f} V floor (was 22 mV), {mcD*1e3:.0f} mV under the {PI_CEIL} V ceiling (unchanged)**. The slot for the nominal is now {nom_min_floor:.3f} to {nom_max_ceil:.3f} V "
  f"({(nom_max_ceil-nom_min_floor)*1e3:.0f} mV wide; its middle is {(nom_min_floor+nom_max_ceil)/2:.4f} V). The two margins are now within {abs(mfD-mcD)*1e3:.1f} mV of each other, so no move helps:\n")
P("| R1020 (E96, 0.1 %, in series with R1002 75.0 k) | Nominal (V) | Margin to the floor (mV) | Margin to the ceiling (mV) | Smaller margin (mV) |\n|---|---|---|---|---|")
for r20, vn, mf_, mc_ in sp_rows:
    if abs(r20 - 1000) <= 80:
        tag = " (**as drawn**)" if abs(r20 - 1000) < 1 else (" (best)" if r20 == best_sp[0] else "")
        P(f"| {fmt(r20)}{tag} | {vn:.4f} | {mf_*1e3:+.1f} | {mc_*1e3:+.1f} | {min(mf_, mc_)*1e3:+.1f} |")
P("")
P(f"- The best E96 value for R1020 on these numbers is **{fmt(best_sp[0])}** (smaller margin {min(best_sp[2], best_sp[3])*1e3:.1f} mV)"
  + (": the value in `B10_pi.yaml`. **No resistor change is proposed; the intent block is untouched.**" if abs(best_sp[0] - 1000) < 1 else
     f" against {min(mfD, mcD)*1e3:.1f} mV as drawn: R1020 1.00 k -> {fmt(best_sp[0])} 0.1 % would be the change. **Not applied: the intent block is untouched.**")
  + f" One E96 step either way moves the nominal by about {abs(sp_rows[[r[0] for r in sp_rows].index(1000.0) + 1][1] - aD[1])*1e3:.1f} mV, more than the imbalance.")
P("- Use 0.1 % resistors: 1 % parts widen the output by about +/-1.8 % of the ratio term, more than the whole slot.")
P("- Cheaper than moving the set point is lowering the drop: confirm the real contact resistances, use the heaviest wire the Pi-end terminal accepts, keep the harness at 80 mm.")
P("- Feed-forward branch across R6: 150 pF in series with 0 ohm, as TI's 5 V row (100 to 200 pF, Table 7-2, p.19). TI's 49.9 ohm loop-injection resistor above R6 (R5, p.17) is kept for bench loop measurement.")
P("- The divider top goes to the **buck output (ANODE side)** by its own trace (layout rule 9, p.23), not to the Pi side of the FET: sensing after the FET would put the Pi's USB-C voltage on FB.\n")
R6_SEL = rows[opts[3][0]][0]
VSET = aD

# ---------------------------------------------------------------- 4. inductor
# ================================================================ 3a. V7 calcs (3 Dec 2026): the 4.86 V flag, closed
# Sections 2 and 3 above keep the V6 harness model (20 AWG, 3 GND circuits, board end 10 mohm ASSUMED, R6 without R1004) as history.
# This section re-reads the harness from the netlist and re-picks R1020. Owner's brief (3 Dec): worst case at the Pi's pins >= 4.86 V at 5 A,
# inside the Pi's maximum input; simplest option.
import re as _re
import yaml as _yaml
_NL = _yaml.safe_load((pathlib.Path(__file__).resolve().parents[2] / "state/intent_netlist.yaml").read_text())
_C, _N = _NL["components"], _NL["nets"]
N5_V7 = sum(1 for q in _N["+5V_PI"]["pins"] if str(q).startswith("J1001."))
NG_V7 = sum(1 for q in _N["GND"]["pins"] if str(q).startswith("J1001."))
AWG_V7 = int(_re.search(r"([0-9]+) AWG", _C["J1001"]["value"]).group(1))      # J1001 value: 22 AWG (the largest the Pi-end C-Grid III terminal takes, V6g)
OHM_PER_M_V7 = 1.7241e-8 / (math.pi * (0.127e-3 * 92 ** ((36 - AWG_V7) / 39)) ** 2 / 4) * 1e3   # same physical rule as section 2
if (N5_V7, NG_V7, AWG_V7) != (2, 4, 22):
    print("STOP: section 3a expects the V7 harness (2 x +5 V, 4 x GND, 22 AWG) from the netlist; got", N5_V7, NG_V7, AWG_V7); sys.exit(1)
# Board end, Micro-Fit 3.0: low-level contact resistance 10 mohm maximum initial (wire not included) + wire termination 5 mohm maximum initial
# (refs/datasheets/txt/molex_ps-43045-001_microfit.txt, section 6.1 items 1 and 2, p.12). V7 calcs uses the DATASHEET maximum (15 mohm) as the
# worst case; section 2 used 10 mohm ASSUMED and showed 15 mohm only as a sensitivity row.
RCB_V7 = (5e-3, UF3_RC_MAX + UF3_CRIMP_MAX)
RCP_V7 = RC_PI                                   # Pi-end 2.54 mm crimp socket: 10 / 20 mohm ASSUMED (no Molex C-Grid III sheet on file): UNVERIFIED
RPCB_V7 = R_PCB                                  # 1 / 2 mohm each way ASSUMED (layout not drawn)
R1002_V, R1003_V = 75.0e3, 10.0e3                # 0.1 % (B10_pi.yaml)
R1004_V = float(_re.match(r"([0-9.]+)R", _C["R1004"]["value"]).group(1))   # 49.9 R 1 %, R5 of TI's EVM, in the divider chain (rules.yaml R4 legs)
if not (_C["R1002"]["value"].startswith("75.0k 0.1%") and _C["R1003"]["value"].startswith("10.0k 0.1%")):
    print("STOP: section 3a expects R1002 75.0k 0.1 % and R1003 10.0k 0.1 %"); sys.exit(1)


def harness_v7(length_mm, temp, n5, ng, k):
    rw = OHM_PER_M_V7 * 1e-3 * length_mm / 1000 * (1 + CU_TC * (temp - 20))
    per = rw + RCB_V7[k] + RCP_V7[k]
    return rw, per, per / n5 + per / ng + 2 * RPCB_V7[k]


def drop_v7(n5, ng, k):
    L, T = ((80, 20), (100, 60))[k]
    return I_PI * harness_v7(L, T, n5, ng, k)[2] + I_PI * R_LINK[k] + (VAK_REG[1], VAK_REG[2])[k]


def band_v7(r1020):
    """Buck output min / nom / max: VFB -40..150 C (p.5); R1002, R1003 0.1 %; R1004, R1020 1 %."""
    top = lambda d1, d2: R1002_V * (1 + d1) + (R1004_V + r1020) * (1 + d2)
    lo = VFB_FULL[0] * (1 + top(-0.001, -0.01) / (R1003_V * 1.001))
    hi = VFB_FULL[2] * (1 + top(0.001, 0.01) / (R1003_V * 0.999))
    return lo, VFB_FULL[1] * (1 + top(0, 0) / R1003_V), hi


PWR007 = (5.1 * 0.98, 5.1 * 1.02)
E96 = sorted({round(v * m, 6) for v in series(96) for m in (10.0, 100.0, 1000.0)})
dw4, dt4 = drop_v7(N5_V7, NG_V7, 1), drop_v7(N5_V7, NG_V7, 0)
dw6 = drop_v7(N5_V7, 6, 1)
r_top = max(r for r in E96 if band_v7(r)[2] <= PWR007[1])                       # top of PWR-007
def _bal(dw):
    """E96 R1020 (100 R to 2 k) with the largest smaller margin to the 4.86 V floor at 5 A (worst) and the 5.25 V ceiling at no load."""
    return max((r for r in E96 if 100.0 <= r <= 2000.0), key=lambda r: min(band_v7(r)[0] - dw - PI_FLOOR, PI_CEIL - band_v7(r)[2] + VAK_REG[0]))


r_pick = _bal(dw4)        # netlist harness
r_pick6 = _bal(dw6)       # six GND circuits
r_min = min(r for r in E96 if band_v7(r)[0] - dw4 >= PI_FLOOR)                   # smallest raise that clears 4.86 V
OPT_V7 = [("V7 as drawn (D-034): R1020 100 R", 100.0, dw4, "netlist harness: 2 x +5 V, 4 x GND"),
          (f"1. set point at the top of PWR-007: R1020 {fmt(r_top)}", r_top, dw4, "netlist harness"),
          (f"3. six GND circuits (+5 V on 10 / 20, GND on 9 / 19) and R1020 {fmt(r_top)}", r_top, dw6, "re-pinned harness: 2 x +5 V, 6 x GND"),
          (f"smallest raise that clears 4.86 V: R1020 {fmt(r_min)}", r_min, dw4, "netlist harness"),
          (f"PICK: set point raised, margins balanced: R1020 {fmt(r_pick)}", r_pick, dw4, "netlist harness"),
          (f"3 + raise, margins balanced: six GND circuits and R1020 {fmt(r_pick6)}", r_pick6, dw6, "re-pinned harness")]
P("### 3a. V7 calcs (3 Dec 2026): the Pi's 4.86 V flag at 5 A, closed by the set point (DECISIONS D-037, agent's pick)\n")
P("Sections 2 and 3 keep the V6 harness model as history (20 AWG, 3 GND circuits, board-end contact 10 mohm ASSUMED, R6 without R1004). "
  f"**This section is current.** Harness READ from the netlist: J1001 carries +5 V on {N5_V7} circuits and GND on {NG_V7}, {AWG_V7} AWG ({OHM_PER_M_V7:.1f} mohm/m, the section 2 rule). "
  f"Board-end contact = the Micro-Fit maximum initial, 10 mohm contact + 5 mohm wire termination (molex_ps-43045-001_microfit.txt section 6.1 items 1, 2, p.12): **{RCB_V7[1]*1e3:.0f} mohm**, not the 10 mohm ASSUMED before. "
  f"Pi-end socket {RCP_V7[1]*1e3:.0f} mohm max **ASSUMED (no C-Grid III sheet on file: UNVERIFIED)**; board copper {RPCB_V7[1]*1e3:.0f} mohm each way ASSUMED; JP1002 {R_LINK[1]*1e3:.2f} mohm; ideal-diode drop {VAK_REG[2]*1e3:.0f} mV max (LM74700 p.6). "
  f"Divider: R1002 75.0 k + R1004 {R1004_V:g} R (in the chain, rules.yaml R4) + R1020 over R1003 10.0 k; VFB {VFB_FULL[0]} to {VFB_FULL[2]} V (p.5).\n")
P(f"Drop at 5 A, worst (100 mm, 60 C, maximum contacts): **{dw4*1e3:.0f} mV** with the netlist harness (typical {dt4*1e3:.0f} mV); {dw6*1e3:.0f} mV with six GND circuits.\n")
P("**What each option of the owner's brief can do:**\n")
P(f"- **1. Raise within PWR-007 with a tighter divider: cannot reach 4.86 V.** The divider is already 0.1 % (R1020 1 % moves the output by about 0.01 %); the band is set by VFB, +/-1.5 % over temperature (tps56837.md p.5), which no resistor tightens. "
  f"The highest set point inside 5.1 V +2 % (5.202 V) is R1020 = {fmt(r_top)}: header {band_v7(r_top)[0]-dw4:.3f} V worst at 5 A.")
P("- **2. Remote sense: the TPS56837 has none.** Its only feedback input is FB (pin 2, tps56837.md pin table, p.3); a sense wire to the divider top through the harness would put the output under the control of one crimp: a sense line shorted to its GND neighbour drives FB to 0 V and the buck to full duty (Pi at the battery voltage). Rejected.")
P(f"- **3. Fewer contacts' worth of drop through J1001:** the +5 V count cannot rise: the Pi end has two 5 V header pins (rpi5.md section 1: pins 2 and 4) and one wire per terminal (ARCHITECTURE_V6.md, V6g). "
  f"The GND count can go from {NG_V7} to 6 by putting +5 V on 10 and 20 (one column, nothing but +5 V above or below it, D-016 F1) and GND on 9 and 19. That saves {(dw4-dw6)*1e3:.0f} mV; with the top-of-PWR-007 set point the header is still {band_v7(r_top)[0]-dw6:.3f} V.")
P("")
P("| Option | Harness | R6 = R1002 + R1004 + R1020 | Buck output min / nom / max (V) | Inside PWR-007 (4.998 to 5.202 V)? | **Pi pins at 5 A, worst (V)** | Pi pins at 5 A, typical parts and drop (V) | Pi pins at no load, max (V) | Margin to 4.86 V (mV) | Margin to the 5.25 V ceiling (mV) |")
P("|---|---|---|---|---|---|---|---|---|---|")
for name, r20, dw, hz in OPT_V7:
    lo, nom, hi = band_v7(r20)
    dt = dt4 if dw == dw4 else drop_v7(N5_V7, 6, 0)
    P(f"| {name} | {hz} | {fmt(R1002_V + R1004_V + r20)} | {lo:.3f} / {nom:.3f} / {hi:.3f} | {'yes' if PWR007[0] <= lo and hi <= PWR007[1] else f'no: {(hi-PWR007[1])*1e3:+.0f} mV at the top'} | "
      f"**{lo-dw:.3f}** | {nom-dt:.3f} | {hi-VAK_REG[0]:.3f} | {(lo-dw-PI_FLOOR)*1e3:+.1f} | {(PI_CEIL-hi+VAK_REG[0])*1e3:+.1f} |")
P("")
lo_p, nom_p, hi_p = band_v7(r_pick)
P(f"- **Pick: R1020 {fmt(r_pick)} 1 % (was 100 R), nothing else changes.** Nominal {nom_p:.3f} V; buck output {lo_p:.3f} to {hi_p:.3f} V. "
  f"Pi pins at 5 A in the worst corner **{lo_p-dw4:.3f} V ({(lo_p-dw4-PI_FLOOR)*1e3:+.1f} mV on the 4.86 V flag)**; at no load at most **{hi_p-VAK_REG[0]:.3f} V ({(PI_CEIL-hi_p+VAK_REG[0])*1e3:.0f} mV under the 5.25 V working ceiling**, the CM5's figure: the Pi 5 publishes no maximum, rpi5.md concern 2). "
  f"One resistor value: the simplest option that meets the brief. The value balances the two margins (the smallest raise that clears the flag, {fmt(r_min)}, leaves {(band_v7(r_min)[0]-dw4-PI_FLOOR)*1e3:.1f} mV on the floor).")
P(f"- **Cost: PWR-007's +2 % (5.202 V) is passed by {(hi_p-PWR007[1])*1e3:.0f} mV at the buck in the top corner.** PWR-018 allows the set point to be raised for harness drop within the Pi 5 input limits; the band itself is +/-{(hi_p/nom_p-1)*100:.2f} % around the raised point, inside +/-2 %. "
  "rules.yaml R4 keeps PWR-007's absolute window (not weakened), so it reports this divider as one open finding.")
P(f"- **Rejected alternative: re-pin J1001 to six GND circuits and R1020 {fmt(r_pick6)}**: {(band_v7(r_pick6)[2]-PWR007[1])*1e3:.0f} mV over PWR-007 instead of {(hi_p-PWR007[1])*1e3:.0f}, ceiling margin {(PI_CEIL-band_v7(r_pick6)[2]+VAK_REG[0])*1e3:.0f} mV instead of {(PI_CEIL-hi_p+VAK_REG[0])*1e3:.0f}; "
  "it needs a new harness pin table, two more harness wires and re-targeted seeds, and still exceeds PWR-007. Not the simplest; kept here for the owner.")
P("- **No option meets 4.86 V and PWR-007 together on this harness**: rows 1 and 3 above are the best each can do. Only a regulation point past the link, the diode and the harness would (remote sense), which this buck does not have.")
P(f"- Not included (no number read): ripple (9.6 to 15 mV p-p, section 6), load-step undershoot and overshoot, Eco-mode offset. The ceiling margin ({(PI_CEIL-hi_p+VAK_REG[0])*1e3:.0f} mV) covers the ripple figure; the floor margin does not cover a load-step dip at 5 A. Bench: header at 0 A and 5 A on the first board.")
P(f"- For the other calcs (trace_widths.py, thermal.py read this line): **V7 calcs pick: buck output {lo_p:.3f} to {hi_p:.3f} V.**")
if lo_p - dw4 < PI_FLOOR or hi_p - VAK_REG[0] > PI_CEIL:
    print("STOP: section 3a pick fails the floor or the ceiling"); sys.exit(1)
P("")

P("## 4. Inductor (PWR-007, REL-002)\n")
P("Equations 8 to 10 (p.20): ripple = VOUT / VIN x (VIN - VOUT) / (L x fSW); peak = IOUT + ripple / 2; RMS = sqrt(IOUT^2 + ripple^2 / 12). "
  "Table 7-2 (p.19) gives 3.3 uH for 5 V at 500 kHz; 5.2 V is not a listed rail (its note 1 would point at the 9 V row, 4.7 uH; "
  "3.3 uH is kept because 5.2 V is 4 % from 5 V and 73 % from 9 V: a judgement, logged as `tps56837.md` concern 6).\n")


def ripple(vin, L, vo=None):
    vo = vo or VSET[1]
    return vo / vin * (vin - vo) / (L * FSW)


P("| VIN (V) | Ripple p-p, L nominal (A) | Ripple p-p, L -20 % (A) | Peak at 5 A, L -20 % (A) | Valley at 5 A, L nominal (A) | RMS (A) | Eco-mode entry load (A) |\n|---|---|---|---|---|---|---|")
for vin in VBAT:
    r, rl = ripple(vin, L_NOM), ripple(vin, L_NOM * (1 - L_TOL))
    P(f"| {vin} | {r:.2f} | {rl:.2f} | {I_PI + rl/2:.2f} | {I_PI - r/2:.2f} | {math.sqrt(I_PI**2 + rl**2/12):.2f} | {r/2:.2f} |")
r_max = ripple(VBAT[2], L_NOM * (1 - L_TOL))
pk_norm = I_PI + r_max / 2
pk_fault = ILIM1[2] + r_max
irms = math.sqrt(I_PI ** 2 + r_max ** 2 / 12)
P("")
P(f"- Normal worst peak: **{pk_norm:.2f} A** (14.6 V in, inductance at -20 %).")
P(f"- Peak in an overload or short: valley limit maximum {ILIM1[2]} A + ripple {r_max:.2f} A = **{pk_fault:.1f} A** [calc, p.5, p.15]. "
  f"With the higher ILIM setting it would be {ILIM_HI[2] + r_max:.1f} A, which is why MODE = 10 k is chosen.")
P(f"- **Part: Sunlord MWSA1004S-3R3MT** (LCSC C408483, JLC Extended, assembly stock 1,657 on 2026-11-29, about $0.27). Moulded metal-alloy, "
  f"3.3 uH +/-20 %, DCR {L_DCR_MAX*1e3:.1f} mohm max, saturation current {L_ISAT[0]} A (\"Max.\" column) / {L_ISAT[1]} A typ, heat-rating current "
  f"{L_IRMS[0]} A / {L_IRMS[1]} A (p.8); 10.0 +/-0.3 x 11.0 +/-0.5 x 3.8 +/-0.2 mm, so {L_H_MAX:.1f} mm max against the {HEIGHT_LIMIT:.1f} mm limit (p.2); "
  f"-40 to +{L_T_MAX:.0f} C including self-heating (p.1). "
  f"Footprint: `{L_FOOTPRINT}` (`state/footprints.json`, drawn 2026-11-30 from the Sunlord land table, two pads 4.1 x 4.1 mm with a 5.4 mm gap, verdict PASS); "
  f"it replaces the imported `{L_FOOTPRINT_OLD}`, which failed the footprint check and must not be used.")
P(f"  - Heating: {irms:.2f} A RMS is {irms/L_IRMS[0]*100:.0f} % of the {L_IRMS[0]} A rating (pass). Copper loss {irms**2*L_DCR_MAX:.2f} W at 25 C, "
  f"about {irms**2*L_DCR_MAX*(1+CU_TC*75):.2f} W at a 100 C winding (ASSUMED copper coefficient). Core loss: not in the catalogue.")
P("")


def l_at(i, scale=1.0):
    """Inductance (H) from the typical curve; scale < 1 compresses the current axis for a worst part."""
    x = i / scale
    for (i0, l0), (i1, l1) in zip(SAT_CURVE, SAT_CURVE[1:]):
        if x <= i1:
            return (l0 + (l1 - l0) * (x - i0) / (i1 - i0)) * 1e-6
    return SAT_CURVE[-1][1] * 1e-6


def peak_with_curve(base, half, tol, scale):
    """Peak current with the inductance taken at the peak itself (conservative). half=True: load + ripple/2; False: valley + ripple."""
    pk = base
    for _ in range(60):
        L = l_at(pk, scale) * (1 - tol)
        r = ripple(VBAT[2], L)
        pk = base + (r / 2 if half else r)
    return L, r, pk


WORST_SCALE = L_ISAT[0] / L_ISAT[1]
P("**Saturation, using the part's own curve** (`mwsa1004s-3r3mt.md`, catalogue p.24, typical [curve]: 3.1 uH at 6 A, 2.9 at 9 A, 2.75 at 11 A, 2.65 at 12.8 A, 2.35 at 16 A). "
  f"Both Isat columns are defined as an inductance drop of about 30 % (notes 3 and 4, p.11); the typical curve reaches that at 16 A, so the \"Max.\" figure of {L_ISAT[0]} A is read as the worst part. "
  f"A worst part is modelled by compressing the curve's current axis by {L_ISAT[0]} / {L_ISAT[1]} = {WORST_SCALE:.2f} (ASSUMED model). The inductance is taken at the peak current, 14.6 V in.\n")
P(f"| Case | Inductance at the peak (uH) | Ripple p-p (A) | Peak (A) | % of {L_ISAT[0]} A | % of {L_ISAT[1]} A |\n|---|---|---|---|---|---|")
sat = {}
for name, base, half, tol, sc in (("normal 5 A, nominal part, typical curve", I_PI, True, 0.0, 1.0),
                                  ("normal 5 A, -20 % part, worst-part curve", I_PI, True, L_TOL, WORST_SCALE),
                                  (f"fault, valley limit {ILIM1[1]} A typ, nominal part", ILIM1[1], False, 0.0, 1.0),
                                  (f"fault, valley limit {ILIM1[2]} A max, -20 % part, typical curve", ILIM1[2], False, L_TOL, 1.0),
                                  (f"fault, valley limit {ILIM1[2]} A max, -20 % part, worst-part curve", ILIM1[2], False, L_TOL, WORST_SCALE)):
    L, r, pk = peak_with_curve(base, half, tol, sc)
    sat[name] = (L, r, pk)
    P(f"| {name} | {L*1e6:.2f} | {r:.2f} | **{pk:.1f}** | {pk/L_ISAT[0]*100:.0f} % | {pk/L_ISAT[1]*100:.0f} % |")
pk_norm_c = list(sat.values())[1][2]
pk_fault_c = list(sat.values())[4][2]
pk_fault_t = list(sat.values())[3][2]
P("")
P(f"- Normal operation: worst peak {pk_norm_c:.1f} A = {pk_norm_c/L_ISAT[0]*100:.0f} % of {L_ISAT[0]} A. **Passes the 80 % rule.**")
P(f"- **Fault peak: {pk_fault_t:.1f} to {pk_fault_c:.1f} A with the roll-off included** (it was {pk_fault:.1f} A with a fixed -20 % inductance). That is "
  f"**{pk_fault_c/L_ISAT[0]*100:.0f} % of the {L_ISAT[0]} A figure: margin {(L_ISAT[0]/pk_fault_c-1)*100:.0f} %, against the 20 % the rule asks for. Fails the 80 % rule.** "
  f"The rule needs a guaranteed saturation current of {pk_fault_c/0.8:.1f} A or more. The part does not collapse there: the curve is soft, the inductance at that peak is still "
  f"{list(sat.values())[4][0]*1e6:.1f} uH, and the buck's high-side peak limit ({IHS[0]} A minimum, p.6) sits above it as a backstop. The fault state is a hiccup with a "
  "low on-fraction (section 10), not continuous.")
P(f"- In an overload held just under the valley limit the inductor carries up to about {ILIM1[2] + sat[list(sat)[4]][1]/2:.1f} A DC continuously, against the {L_IRMS[0]} A heat rating "
  "(20 C rise): about 23 to 29 C rise on the curve, inside 125 C at a 60 C board.")
r_ihlp = ripple(VBAT[2], L_NOM * (1 - L_TOL) * 0.8)
pk_ihlp = ILIM1[2] + r_ihlp
P(f"- **In-stock alternative that passes the 80 % rule: Vishay IHLP4040DZER3R3M01** (LCSC C845075, JLC Extended, assembly stock 509 on 2026-11-29, about $1.00). "
  f"Datasheet read: `refs/datasheets/ihlp4040dz-01.pdf`, document 34193 rev 27-Aug-2021, table on rendered p.1: 3.3 uH +/-20 %, DCR {IHLP_DCR[0]*1e3:.2f} typ / {IHLP_DCR[1]*1e3:.2f} max mohm, "
  f"heat rating {IHLP_IHEAT:.1f} A (40 C rise, typ), **saturation {IHLP_ISAT} A (inductance down about 20 %, typ)**, 10.16 x 10.16 mm body, {IHLP_H_MAX:.1f} mm max, -55 to +125 C, 75 V across the part. "
  f"Fault peak with a -20 % part taken at a full 20 % roll-off: {ILIM1[2]} + {r_ihlp:.2f} = {pk_ihlp:.1f} A = **{pk_ihlp/IHLP_ISAT*100:.0f} % of {IHLP_ISAT} A: passes.** "
  f"RMS {irms:.2f} A is {irms/IHLP_IHEAT*100:.0f} % of its heat rating. Cost: copper loss {irms**2*IHLP_DCR[1]:.2f} W against {irms**2*L_DCR_MAX:.2f} W, a different pad pattern "
  f"(\"Typical Pad Layout\", p.1) from `{L_FOOTPRINT}`, and a stock of 509, only just over the 500 floor. Both of its current figures are typical, not guaranteed; its saturation curve (p.2 onward) was not read.")
P("- Other in-stock 3.3 uH parts of the same 10 x 10 x 4 mm class (cjiang FXL1040-3R3-M, C167229, stock 1,622; Sunltech SLO1040H3R3MTT, C207850, stock 1,721) are listed by JLC at "
  "16 A saturation, the same class as the Sunlord part's typical figure; their datasheets were downloaded but not read, so they are not offered as passing. "
  "Bourns SRP7028A-3R3M (C913186): 12 A saturation, 6 A rated, too close to 5 A. TDK SPM6530T-3R3M (C76856): not read. Sunlord MWSA1205S-3R3MT: stock 85. TI's own EVM part Wurth 744325330 is not stocked at JLC.\n")

# ---------------------------------------------------------------- 5. capacitors
P("## 5. Output and input capacitors\n")
N_OUT_BUCK, N_OUT_CONN = 3, 1
c_buck = N_OUT_BUCK * COUT_EFF_EACH
c_tot = (N_OUT_BUCK + N_OUT_CONN) * COUT_EFF_EACH
vr = ripple(VBAT[2], L_NOM) / (8 * FSW * c_buck)
vr_w = r_max / (8 * FSW * c_buck * 0.8)
ico = VSET[1] * (VBAT[2] - VSET[1]) / (math.sqrt(12) * VBAT[2] * L_NOM * FSW)
fp = 1 / (2 * math.pi * math.sqrt(L_NOM * c_tot))
fp_evm = 1 / (2 * math.pi * math.sqrt(3.3e-6 * 35e-6))
P(f"**Output: {N_OUT_BUCK} x 22 uF 25 V X7R 1210 (Murata GRM32ER71E226KE15L, C21397, stock 83,929) at the inductor, plus {N_OUT_CONN} x 22 uF and 0.1 uF "
  "on the Pi side of the FET at the harness connector** (the LM74700 needs >= 0.1 uF on CATHODE, p.5, p.17).")
P(f"- DC-bias derating: the Murata sheet in the repo has no bias curve (`bulk_caps.md` B2). The only cited figure is TI's: two of this exact part "
  f"\"give 35 uF effective at 5 V bias\" (`tps56837.md`, p.20), i.e. {COUT_EFF_EACH*1e6:.1f} uF each, 80 % of nominal. Used here; at 5.2 V it is marginally lower.")
P(f"- Effective capacitance {c_buck*1e6:.0f} uF at the buck, {c_tot*1e6:.0f} uF in total, inside TI's allowed window of 1 to 10 of these parts "
  f"({COUT_EFF_EACH*1e6:.1f} to {10*COUT_EFF_EACH*1e6:.0f} uF, Table 7-2, p.19; typ 2).")
P(f"- LC double pole (Equation 7, p.18): {fp/1e3:.1f} kHz with {c_tot*1e6:.0f} uF, against {fp_evm/1e3:.1f} kHz for TI's EVM values. The Pi adds its own "
  "input capacitance through the harness (value NOT FOUND in the repo).")
P(f"- Ripple at 5 A, 14.6 V in [calc, capacitive part = ripple current / (8 x fSW x C)]: {vr*1e3:.1f} mV p-p nominal, {vr_w*1e3:.1f} mV with the inductor "
  "at -20 % and the capacitors a further 20 % down. ESR adds a few mV (ESR not in the Murata sheet). In Eco-mode at light load the ripple is larger and "
  "is not given by any equation in the datasheet: bench measurement. **The Pi's ripple limit is NOT FOUND in the repo**, so \"ripple within Pi spec\" (PWR-007) cannot be closed on paper.")
P(f"- Capacitor RMS current (Equation 11, p.20): {ico:.2f} A shared by {N_OUT_BUCK} parts.")
P(f"- Voltage: {VSET[2]:.2f} V on 25 V parts = {VSET[2]/25*100:.0f} % (ceramic rule <= 50 %: pass). Height 2.7 mm max.\n")
N_IN_OLD, C_IN_NOM = 3, 10e-6


def cin_each(vin, tol=True, ac=False):
    return C_IN_NOM * CIN_BIAS[vin] * ((1 - CIN_TOL) if tol else 1) * ((1 - CIN_AC) if ac else 1)


def n_needed(ac):
    for n in range(1, 20):
        c = n * cin_each(14.6, True, ac)
        if c > CIN_MIN_TI and I_PI * 0.25 / (c * FSW) <= VIN_RIPPLE_TARGET:
            return n


N_IN = n_needed(True)
cin_eff = N_IN * cin_each(14.6, True, True)
P(f"**Input: {N_IN} x 10 uF 50 V X7R 1206 (Samsung CL31B106KBHNNNE, C89632) + 0.1 uF 50 V X7R 0402 directly across pins 8 and 9** (it was {N_IN_OLD}). "
  "TI asks for \"over 10 uF\" plus 0.1 uF (p.20); its EVM fits 2 x 10 uF (p.17). TI's figure is read here as effective capacitance, as its output-capacitor note does (note 3, p.19, p.20).")
P(f"- 50 V parts because of the ceramic rule: 14.6 V is {14.6/25*100:.0f} % of a 25 V part (fails <= 50 %) and {14.6/50*100:.0f} % of a 50 V part (passes). "
  "The battery-bus TVS clamps at 26.0 V (`tvs_bat_smdj16a.md`), 52 % of 50 V, in a surge only.")
P(f"- **DC-bias derating, from the maker's data** (`cl31b106kbhnnne.md`, Samsung web library, typical, 25 C): {CIN_BIAS[9.2]*100:.1f} % of nominal left at 9.2 V, "
  f"{CIN_BIAS[12.8]*100:.1f} % at 12.8 V, **{CIN_BIAS[14.6]*100:.1f} % at 14.6 V**. On top: the -{CIN_TOL*100:.0f} % tolerance, and about -{CIN_AC*100:.0f} % because a small ripple voltage sees less "
  "capacitance than the 1 V measurement level. Under bias the temperature effect is small (same file). Samsung gives no guaranteed minimum under bias.")
P(f"- Ripple target: **{VIN_RIPPLE_TARGET*1e3:.0f} mV p-p at the VIN pins, ASSUMED** (no requirement and no datasheet sets one; TI's EVM with 2 x 10 uF implies it accepts more). "
  "Equation 12 (p.20): ripple = IOUT x 0.25 / (CIN x fSW), the worst case over duty cycle.\n")
P("| Parts | Effective at 14.6 V: bias only / + tolerance / + small-signal (uF) | Over TI's 10 uF with all three? | Ripple at 14.6 V: bias + tolerance / all three (mV p-p) | Ripple at 9.2 V, all three (mV p-p) | "
  f"Meets {VIN_RIPPLE_TARGET*1e3:.0f} mV with all three? |\n|---|---|---|---|---|---|")
for n in range(2, 8):
    c1, c2, c3 = n * cin_each(14.6, False), n * cin_each(14.6), n * cin_each(14.6, True, True)
    c9 = n * cin_each(9.2, True, True)
    rp2, rp3, rp9 = (I_PI * 0.25 / (c * FSW) for c in (c2, c3, c9))
    mark = " **(chosen)**" if n == N_IN else (" (was)" if n == N_IN_OLD else "")
    P(f"| {n}{mark} | {c1*1e6:.1f} / {c2*1e6:.1f} / {c3*1e6:.1f} | {'yes' if c3 > CIN_MIN_TI else 'NO'} | {rp2*1e3:.0f} / {rp3*1e3:.0f} | {rp9*1e3:.0f} | "
      f"{'yes' if rp3 <= VIN_RIPPLE_TARGET else 'NO'} |")
P("")
P(f"- **{N_IN_OLD} parts give {N_IN_OLD*cin_each(14.6)*1e6:.1f} uF at 14.6 V with tolerance ({N_IN_OLD*cin_each(14.6, True, True)*1e6:.1f} uF small-signal): at or under TI's floor, "
  f"and {I_PI*0.25/(N_IN_OLD*cin_each(14.6, True, True)*FSW)*1e3:.0f} mV of ripple.** {n_needed(False)} parts meet both the 10 uF floor and the ripple target on bias and tolerance alone; "
  f"**{N_IN} parts** meet both with the small-signal loss included, and that is the number proposed ({cin_eff*1e6:.1f} uF effective at 14.6 V, "
  f"{N_IN*cin_each(9.2, True, True)*1e6:.1f} uF at 9.2 V).")
P("- A larger single part instead: none can be named. The 22 uF 25 V 1210 parts break the 50 % ceramic rule at 14.6 V and have no bias curve on file (`bulk_caps.md` B2); "
  "the 100 V 1210 parts (4.7 uF X7S, 2.2 uF X7R, `bulk_caps.md` A2) have curves read only at 40 V and above and start from less capacitance. "
  "No 22 uF 50 V part with a maker's bias curve has been read. The battery-bus bulk capacitance upstream also helps but is not counted here.")
P("")
P("| VIN (V) | Effective input capacitance, all three deratings (uF) | Input ripple, Equation 12 (mV p-p) | Input capacitor RMS current, Equation 13 (A) |\n|---|---|---|---|")
for vin in VBAT:
    d = VSET[1] / vin
    c = N_IN * cin_each(vin, True, True)
    P(f"| {vin} | {c*1e6:.1f} | {I_PI*0.25/(c*FSW)*1e3:.0f} | {I_PI*math.sqrt(d*(1-d)):.2f} |")
P("")
P(f"- {I_PI*math.sqrt(0.5*0.5):.1f} A RMS worst case shared by {N_IN} parts is about {I_PI*0.5/N_IN:.2f} A each. The maker's ripple-current data starts at 1.93 A for a 4.9 C rise "
  "(`cl31b106kbhnnne.md`), so the self-heating is under 5 C typical with equal sharing, and 5 to 9 C if one part took all of it (same file).")
P("- Bootstrap: 0.1 uF, X5R or better, >= 10 V (p.21): 0.1 uF 50 V X7R 0402, with TI's 0 ohm series footprint (R4, p.17).\n")

# ---------------------------------------------------------------- 6. soft start
P("## 6. Soft start\n")
tss = CSS * 0.6 / ISS
i_inrush = c_tot * VSET[1] / tss
P(f"- Equation 1 (p.13): tSS = CSS x 0.6 V / 6 uA. **CSS = 47 nF (TI's EVM value, p.17) gives {tss*1e3:.1f} ms** (1.8 ms with the pin open). "
  "The 6 uA is typ only, so treat the time as +/-30 % (ASSUMED spread).")
P(f"- Capacitor charging current during the ramp: {c_tot*1e6:.0f} uF x {VSET[1]:.2f} V / {tss*1e3:.1f} ms = {i_inrush*1e3:.0f} mA, plus whatever the Pi's input "
  "capacitors add: negligible against the 6 A limit, so the buck does not hit current limit at start.")
P(f"- The hiccup off-time after a fault is 10.5 x tSS = {HICCUP_X*tss*1e3:.0f} ms (p.6, p.15). SS trace away from SW (layout rule 8, p.23).")
P("- Until the buck output passes the LM74700's 3.9 V power-on threshold the FET is off and the Pi is fed through the FET body diode (section 9).\n")

# ---------------------------------------------------------------- 7. EN
P("## 7. EN: default OFF with a blank MCU (MCU-008, MCU-005)\n")
P(f"The TPS56837's EN floats ON: internal pull-up current {EN_IP*1e6:.0f} uA typ below the threshold plus {EN_IH*1e6:.0f} uA more above it "
  f"(p.5, p.14). **Both are typ-only values: the datasheet gives no minimum and no maximum.** OFF is guaranteed below the falling threshold minimum, "
  f"{EN_FALL_MIN:.1f} V; ON is guaranteed above the rising threshold maximum, {EN_RISE_MAX} V (p.5).\n")
P("| Pull-down to AGND | EN voltage, typ 1 uA | EN voltage if the pull-up were 10 x typ (10 uA, ASSUMED margin) | EN voltage at 40 uA (10 x of pull-up + hysteresis) | Load on the MCU pin at 3.3 V |\n|---|---|---|---|---|")
for rpd in (R_EN_PD, R_EN_PD_F39, 10e3, 47e3, 100e3):
    P(f"| {fmt(rpd)}{' (R1007, as drawn)' if rpd == R_EN_PD else ' (F-39)' if rpd == R_EN_PD_F39 else ' (before F-39)' if rpd == 10e3 else ''} | {EN_IP*rpd*1e3:.0f} mV | {10*EN_IP*rpd*1e3:.0f} mV | {10*(EN_IP+EN_IH)*rpd*1e3:.0f} mV | {3.3/rpd*1e6:.0f} uA |")
P("")
v_e9 = (E9_LEAK + EN_IP) * R_EN_PD
P(f"- Largest pull-down that still holds OFF with a 10 x margin on the typ current: {EN_FALL_MIN/(10*EN_IP)/1e3:.0f} k [calc]. "
  f"**R1007 = {fmt(R_EN_PD)}** (`B10_pi.yaml` since F-40; 10.0 k, then {fmt(R_EN_PD_F39)} in F-39): {EN_IP*R_EN_PD*1e3:.1f} mV typ, {10*(EN_IP+EN_IH)*R_EN_PD*1e3:.0f} mV even at 40 uA, "
  f"against {EN_FALL_MIN:.1f} V. Margin {EN_FALL_MIN/(10*(EN_IP+EN_IH)*R_EN_PD):.1f} x at 40 uA, whatever the real maximum is ({EN_FALL_MIN/(10*(EN_IP+EN_IH)*10e3):.1f} x with 10 k; an earlier issue printed 25 x, a slip).")
v_e9_old = (E9_LEAK + EN_IP) * R_EN_PD_F39
P(f"- **RP2350 erratum E9** (`rp2350a.md` 6a, DS p.1359, p.1360: a pad with its input buffer on sources \"typically around 120 uA\" while it sits between VIL and VIH; "
  f"\"8.2 k or less will overcome\" it): if that current still flowed through R1007, EN would sit at (120 + {EN_IP*1e6:.0f}) uA x {fmt(R_EN_PD)} = **{v_e9:.3f} V against the {EN_FALL_MIN:.2f} V guaranteed-off level: "
  f"{(EN_FALL_MIN-v_e9)*1e3:.0f} mV of margin** ({(E9_LEAK + EN_IP) * R_EN_PD * 1.01:.3f} V with the resistor at +1 %). The pull-down holds EN under {EN_FALL_MIN:.1f} V up to a leak of "
  f"{(EN_FALL_MIN / R_EN_PD - EN_IP) * 1e6:.0f} uA, {(EN_FALL_MIN / R_EN_PD - EN_IP) / E9_LEAK:.2f} x the erratum's typical figure (no maximum is given). "
  f"With {fmt(R_EN_PD_F39)} it was {v_e9_old:.3f} V, {(EN_FALL_MIN - v_e9_old)*1e3:.0f} mV of margin; with 10 k {(E9_LEAK + EN_IP) * 10e3:.2f} V (over). "
  f"The rising threshold is {EN_RISE_TYP} V typ / {EN_RISE_MAX} V max. The leak is absent after reset (input enable clear), so a blank MCU is not affected. Bench check on an A2 part is still owed (F-40).")
P(f"- MCU drive level: RP2350 VOH is 2.62 V minimum on a 3.3 V supply (`rp2350a.md`, DS p.1337, p.1338, Table 1683), above the {EN_RISE_MAX} V maximum rising threshold; "
  f"VOL is 0.5 V maximum, below the {EN_FALL_MIN:.1f} V minimum falling threshold. 3.3 V is under the 5.5 V recommended and 6 V absolute EN limits (p.4). "
  f"R1007 costs {3.3/R_EN_PD*1e3:.2f} mA ({V3_HI/R_EN_PD*1e3:.2f} mA at {V3_HI} V) from the always-on rail only while the Pi is on (0.33 mA with 10 k, {3.3/R_EN_PD_F39*1e3:.2f} mA with {fmt(R_EN_PD_F39)}); nothing in the idle state, where PI_5V_EN rests low.")
P(f"- A blank, resetting or absent MCU leaves the pin high-impedance (RP2350 GPIOs reset to input with pull-down, `rp2350b.md` pin table), so the {fmt(R_EN_PD)} wins: rail OFF. "
  "The pull-down sits at the buck's AGND, not at the MCU.")
fo = [V3_F * R_EN_PD * (1 + a_) / (R_EN_PD * (1 + a_) + R_FORCE * (1 + b_)) for V3_F, a_, b_ in ((V3_HI, 0, 0), (3.30, 0, 0), (V3_LO, -0.01, 0.01))]
fo_old = [V3_F * R_EN_PD_F39 * (1 + a_) / (R_EN_PD_F39 * (1 + a_) + R_FORCE * (1 + b_)) for V3_F, a_, b_ in ((V3_HI, 0, 0), (3.30, 0, 0), (V3_LO, -0.01, 0.01))]
# the pin's own pull-up current (1 + 3 uA typ) sources into the node and helps: left out, the worst case is without it
P(f"- **Force-on jumper JP1001 (REL-009, D-016 F9): +3V3_AON through R1022 {fmt(R_FORCE)} against R1007 {fmt(R_EN_PD)}.** EN = {fo[0]:.2f} V at a {V3_HI} V rail, {fo[1]:.2f} V at 3.30 V, "
  f"**{fo[2]:.2f} V at {V3_LO} V with both resistors 1 % the wrong way** [calc]; with {fmt(R_EN_PD_F39)} it was {fo_old[0]:.2f} / {fo_old[1]:.2f} / {fo_old[2]:.2f} V. "
  f"Against the {EN_RISE_MAX} V maximum rising threshold (p.5): {fo[2]/EN_RISE_MAX:.2f} x, {(fo[2]-EN_RISE_MAX)*1e3:.0f} mV of margin (it was {fo_old[2]/EN_RISE_MAX:.2f} x); under the 5.5 V recommended maximum (p.4). "
  f"The divider would stop turning the rail on only below a rail of {EN_RISE_MAX * (R_EN_PD * 0.99 + R_FORCE * 1.01) / (R_EN_PD * 0.99):.2f} V. "
  f"The jumper takes {V3_HI/(R_EN_PD+R_FORCE)*1e3:.2f} mA from the always-on rail while fitted (it was {V3_HI/(R_EN_PD_F39+R_FORCE)*1e3:.2f} mA). "
  f"It works only while the MCU pin is high-impedance: a pin driving low wins, sinking {V3_HI/R_FORCE*1e3:.1f} mA through R1022.")
v_g = E9_LEAK * R_SHDN_PD
P(f"- **Shutdown-request stage (R1019 {fmt(R_SHDN_PD)} on PI_SHDN_REQ, MCU side of the {fmt(R_SHDN_SER)} gate resistor of Q1002, NX138BK):** no divider is formed, the gate follows the pad. "
  f"If the 120 uA flowed the gate would be at {v_g:.2f} V (it was {E9_LEAK * 8.2e3:.2f} V with 8.2 k). The NX138BK's threshold minimum is {NX_VTH_MIN_25} V at 25 C (`nx138bk.md` section 5, p.7) and about {NX_VTH_MIN_85} V at 85 C "
  f"(Fig. 12, p.9 [curve]), defined at 250 uA of drain current: **{v_g:.2f} V is still {(v_g - NX_VTH_MIN_25)*1e3:.0f} mV above the 25 C minimum**, so a low-threshold part could pull the Pi's shutdown line. "
  f"A value that passes on numbers at 85 C would be {NX_VTH_MIN_85 / E9_LEAK / 1e3:.2f} k or less (2.2 k gives {E9_LEAK * 2.2e3:.2f} V). Not a pass on paper: decision or bench check (CONCERNS).")
P("- EN must never be tied to VBAT (14.6 V against a 6 V absolute maximum, p.4): the force-on jumper lifts EN from the always-on 3.3 V rail through R1022, as above.\n")

# ---------------------------------------------------------------- 8. PG
P("## 8. PG pull-up\n")
P(f"- Open drain, sinks {PG_SINK_MIN*1e3:.0f} mA minimum, pull-up to a rail below 5.5 V; TI recommends 100 k (p.15, p.6). "
  "**Chosen: 100 k to +3V3_AON** (TI's value).")
P(f"- `calcs/gpio_map.md` GPIO8 says 100 k as well (R1008). PG is LOW whenever EN is low and VIN is present (p.16), which is the normal state with the Pi off and the load "
  f"disconnect closed: 10 k would burn {3.3/10e3*1e6:.0f} uA of the always-on rail there, 100 k burns {3.3/100e3*1e6:.0f} uA. Both count against the 1 mA idle budget (PWR-010). "
  "Zero-cost option: no external resistor, MCU internal pull-up enabled only while reading.")
P("- PG is high-impedance (reads \"good\") when the buck's VIN is below 2 V (Table 6-2, p.16): firmware must qualify PG with EN and the load-disconnect state (`tps56837.md` concern 9).\n")

# ---------------------------------------------------------------- 9. ideal diode
P("## 9. Ideal diode on the 5 V rail: LM74700-Q1 + BSC014N04LS (PRT-006)\n")
P("Topology as the datasheet's Figure 10-1 (p.16): buck output to FET source and ANODE; FET drain and CATHODE to the harness connector; GATE to the gate; "
  "0.1 uF VCAP to ANODE; EN tied to ANODE. Stocked package: LM74700QDBVRQ1, SOT-23-6 (C2941042, stock 6,295); the DDF package is not stocked. "
  "The DBV's 0.95 mm pin spacing is no concern at 5 V.\n")
P("**Does it work at a 5.2 V anode?**")
P(f"- Minimum operating voltage: operating range starts at {A_OP_MIN:.0f} V, power-on threshold {A_POR_RISE_MAX} V maximum rising, "
  f"{A_POR_FALL[0]} to {A_POR_FALL[2]} V falling (p.6). Lowest buck output {VSET[0]:.2f} V: {VSET[0]-A_OP_MIN:.2f} V above the operating minimum, "
  f"{VSET[0]-A_POR_FALL[2]:.2f} V above the highest turn-off point. Pass.")
P(f"- Gate drive: the charge pump regulates VCAP - ANODE to {CP_ON[0]} to {CP_OFF[2]} V with a 12 V anode and is guaranteed >= {CP_V_AT_3V2_MIN:.0f} V at a 3.2 V "
  f"anode (p.7). At 5.2 V it lies between: **at least {CP_V_AT_3V2_MIN:.0f} V** [the datasheet has no row at 5 V]. Its release threshold is {VCAP_UVLO_RISE[2]} V maximum, so the "
  f"guaranteed margin is only {CP_V_AT_3V2_MIN-VCAP_UVLO_RISE[2]:.1f} V at 3.2 V and more at 5.2 V. Figure 7-5 (p.8) [curve] shows the pump current at about "
  f"{CP_I_5V1*1e6:.0f} uA at 5.1 V, 80 % of its full value.")
P(f"- FET threshold: BSC014N04LS VGS(th) {FET_VTH[0]} to {FET_VTH[1]} V, RDS(on) specified at 4.5 V ({FET_RDS_45[0]*1e3} typ / {FET_RDS_45[1]*1e3} max mohm) and 10 V "
  f"({FET_RDS_10[0]*1e3} / {FET_RDS_10[1]*1e3} mohm) (p.4). >= 8 V of drive is 4 x the maximum threshold and above both test points. TI asks for a threshold of "
  "2 to 2.5 V maximum (p.17): met. The SQJA36EP (2.5 to 3.5 V threshold, RDS(on) only at 10 V) is not used here.")
P(f"- Gate rating: +/-{FET_VGS_ABS:.0f} V against {CP_OFF[2]} V maximum drive = {CP_OFF[2]/FET_VGS_ABS*100:.0f} % (pass). VDS {FET_VDS:.0f} V against 5.3 V.")
P(f"- VCAP capacitor: >= 0.1 uF and >= 10 x Ciss (p.17). 10 x {FET_CISS[1]*1e12:.0f} pF = {10*FET_CISS[1]*1e9:.0f} nF, so **0.1 uF 50 V X7R** meets both. "
  f"Gate-driver enable delay after the anode passes its threshold (p.13 formula, scaled to the 5.1 V pump current): "
  f"75 us + 0.1 uF x {VCAP_UVLO_RISE[1]} V / {CP_I_5V1*1e6:.0f} uA = {(75e-6 + 0.1e-6*VCAP_UVLO_RISE[1]/CP_I_5V1)*1e3:.1f} ms typ; "
  f"with the minimum pump current scaled the same way ({CP_SRC_12V[0]*CP_I_5V1/CP_SRC_12V[1]*1e6:.0f} uA) and the {VCAP_UVLO_RISE[2]} V maximum threshold "
  f"{(75e-6 + 0.1e-6*VCAP_UVLO_RISE[2]/(CP_SRC_12V[0]*CP_I_5V1/CP_SRC_12V[1]))*1e3:.1f} ms [calc].")
P("")
P("**Forward drop and loss**")
p_fet = (VAK_REG[1] * I_PI, VAK_REG[2] * I_PI)
P(f"- TI's rule 5 (p.17) asks for 20 mV / I <= RDS(on) <= 50 mV / I, i.e. {20/I_PI:.0f} to {50/I_PI:.0f} mohm at 5 A. The BSC014N04LS is below that window "
  f"({FET_RDS_45[1]*1e3} mohm max), so the controller never reaches full-conduction mode: it throttles the gate to hold {VAK_REG[1]*1e3:.0f} mV "
  f"({VAK_REG[0]*1e3:.0f} to {VAK_REG[2]*1e3:.0f} mV) up to {VAK_REG[1]/FET_RDS_45[1]:.1f} A. **This is outside TI's stated selection rule and is a judgement**: "
  "the drop is then load-independent and lower than any in-window FET would give (20 to 50 mV); the datasheet says the higher RDS(on) of an in-window part "
  "\"gives better reverse current detection\" (p.17). See concern 7.")
P(f"- FET loss at 5 A: {p_fet[0]:.2f} W typ, **{p_fet[1]:.3f} W max** (regulated drop x current). Compare the TPS25947 eFuse it replaces: 28.2 mohm typ / 45 mohm max, "
  f"{I_PI**2*28.2e-3:.2f} / {I_PI**2*45e-3:.2f} W and {I_PI*28.2:.0f} / {I_PI*45:.0f} mV (`tps25947.md`, p.9).")
P("")
P("**Body-diode case: the controller is not enhancing the FET** (`bsc014n04ls.md` concern 4, F-34)")
p_bd = (FET_VSD_5A[0] * I_PI, FET_VSD_5A[1] * I_PI)
t_en_typ = 75e-6 + 0.1e-6 * VCAP_UVLO_RISE[1] / CP_I_5V1
t_en_max = 75e-6 + 0.1e-6 * VCAP_UVLO_RISE[2] / (CP_SRC_12V[0] * CP_I_5V1 / CP_SRC_12V[1])
tj_ss = T_AMB + FET_RTHJA * p_bd[1]
tj_ss_hot = T_AMB + FET_RTHJA * FET_VSD_5A_150C * I_PI
p_allow = (FET_TJ_MAX - 20 - T_AMB) / FET_RTHJA
tau = FET_RTHJA * CTH_BOARD


def t_to_limit(t_start):
    rise_final = FET_RTHJA * p_bd[1]
    rise_allowed = FET_TJ_MAX - 20 - FET_RTHJC * p_bd[1] - t_start
    return -tau * math.log(1 - rise_allowed / rise_final)


P(f"- When it happens: (a) every start, from the anode passing its power-on threshold until the charge pump is up, {t_en_typ*1e3:.1f} ms typ / {t_en_max*1e3:.1f} ms worst [calc above]; "
  "(b) for as long as a fault lasts: EN open or low (an internal 3 uA sink disables the part, `lm74700-q1.md` p.15), VCAP capacitor missing or shorted, VCAP below its UVLO, "
  "or a dead controller. In all of these GATE is tied to ANODE and \"forward current ... is conducted through the MOSFET's body diode\" (p.15).")
P(f"- Diode drop at 5 A: {FET_VSD_5A[0]} V typical, {FET_VSD_5A[1]} V on the \"25 C, max\" curve, {FET_VSD_5A_150C} V typical at 150 C (Diagram 12, p.8 [curve]). "
  f"**Dissipation {p_bd[0]:.1f} to {p_bd[1]:.2f} W**, against {p_fet[1]:.3f} W when enhanced and against the FET's {FET_PTOT_TA} W rating at 25 C ambient on 6 cm2 (p.3).")
P(f"- Steady state at 45 C ambient and {FET_RTHJA:.0f} K/W: {tj_ss:.0f} C with the 25 C diode drop, about {tj_ss_hot:.0f} C even allowing for the drop falling as it heats: "
  f"**above the {FET_TJ_MAX:.0f} C maximum either way. The state cannot be continuous at 5 A.** For the 130 C limit the FET may dissipate {p_allow:.1f} W, "
  f"i.e. about {p_allow/FET_VSD_5A[1]:.1f} A through the diode (at the 5 A drop; the drop at lower current was not read), or it needs {((FET_TJ_MAX-20-T_AMB)/p_bd[1]):.0f} K/W or better to ambient.")
P(f"- **How long it can last at 5 A:** case (a), {t_en_max*1e3:.1f} ms, deposits {p_bd[1]*t_en_max*1e3:.0f} mJ; the junction rises at most RthJC x P = {FET_RTHJC*p_bd[1]:.1f} C above the case. No concern. "
  f"Case (b): the junction follows the board copper. With an ASSUMED lumped heat capacity of {CTH_BOARD} J/K for the FET's 6 cm2 of board (FR4 and copper, not from any datasheet) the time constant is "
  f"{tau:.0f} s and the junction reaches 130 C after about **{t_to_limit(T_AMB):.0f} s from a 45 C start, {t_to_limit(T_BOARD):.0f} s from a 60 C board** [calc, first-order]. "
  "Treat it as tens of seconds, and design for the state to be ended within 10 s.")
P(f"- What the Pi sees meanwhile: buck output minus {FET_VSD_5A[0]} to {FET_VSD_5A[1]} V minus the harness, about {VSET[0]-FET_VSD_5A[1]-(drop_max-VAK_REG[2]):.2f} to "
  f"{VSET[1]-FET_VSD_5A[0]-(drop_typ-VAK_REG[1]):.2f} V at the header at 5 A: under the {PI_FLOOR:.2f} V under-voltage level, so the Pi throttles or resets and its current falls, which eases the FET.")
P("- **The MCU cannot see this state with the present nets**: the 5 V sense divider is on the ANODE side (section 9, last bullets), which still reads a normal buck voltage, and PG stays high. "
  "Ways to end it within 10 s: (1) a second, megohm-range sense divider on +5V_PI (it would draw a few uA from the Pi's own USB-C supply when our rail is off); "
  "(2) firmware treats a lost Pi heartbeat while PG is good as this fault and drops `PI_5V_EN`; (3) accept and rely on the bring-up check below. Decision needed.")
P(f"- Bring-up check: measure ANODE to CATHODE at 0.1 A and 5 A; it must read {VAK_REG[0]*1e3:.0f} to {VAK_REG[2]*1e3:.0f} mV, not 0.7 V.")
P("")
P("**Reverse blocking: Pi powered from its own USB-C at 5.25 V**")
i_rev_25 = I_CATH_MAX + FET_IDSS_25
P(f"- Our rail OFF (buck disabled, anode near 0 V): the LM74700 is unpowered (it is supplied from ANODE, p.13), GATE is held at ANODE, the FET is off and its body diode "
  f"is reverse-biased by {V_USB_C} V. Current taken from the Pi's 5 V rail: CATHODE pin {I_CATH_MAX*1e6:.1f} uA max (p.7) + FET IDSS (<= {FET_IDSS_25*1e6:.0f} uA at 25 C, "
  f"<= {FET_IDSS_125*1e6:.0f} uA at 125 C, both specified at 40 V, p.4) = **about {i_rev_25*1e6:.1f} uA at 25 C, bounded by {(I_CATH_MAX+FET_IDSS_125)*1e6:.0f} uA at 125 C**; "
  "no figure is given at 60 C and 5 V, where it will be a few uA. The eFuse it replaces: 4.86 uA typ unpowered (`tps25947.md`, p.10).")
P(f"- That leakage flows into the anode node and to ground through the disabled buck's {R_DISCH:.0f} ohm SW discharge (via the inductor): the anode sits at "
  f"{(I_CATH_MAX+FET_IDSS_125)*R_DISCH*1e3:.0f} mV or less, so nothing on our side is back-powered. This is why the diode is needed at all: without it the Pi's USB-C would "
  f"push {V_USB_C/R_DISCH*1e3:.0f} mA into that discharge path (`tps56837.md` concern 10).")
P(f"- Our rail ON but lower than the Pi's USB-C voltage: once ANODE - CATHODE falls below {VAK_REV[1]*1e3:.0f} mV ({VAK_REV[0]*1e3:.0f} to {VAK_REV[2]*1e3:.0f} mV, p.6) "
  "the gate is tied to the anode and the FET blocks; in the regulated mode before that point the datasheet states \"zero DC reverse current\" (p.15). "
  "The buck then idles in Eco-mode with no load. HAT+ rule \"must only source current and tolerate accidental use while connected to USB-C power\" (`hat_plus.md`, p.10): met in both cases.")
P(f"- Turn-off speed: {T_REV[0]*1e6:.2f} us typ, {T_REV[1]*1e6:.2f} us max from reverse detection to gate off, {I_GATE_SINK_TYP:.2f} A typ gate sink (typ only) (p.6, p.7). "
  f"Worst transient reverse current before the comparator trips, if the anode collapsed suddenly while the FET was carrying 5 A (buck output shorted, Pi also on USB-C): the FET is being held at "
  f"{VAK_REG[1]*1e3:.0f} mV / load, e.g. {VAK_REG[1]/I_PI*1e3:.0f} mohm at 5 A, so {abs(VAK_REV[0])*1e3:.0f} mV corresponds to "
  f"{abs(VAK_REV[0])/(VAK_REG[1]/I_PI):.1f} A for under a microsecond [calc].")
P("- Anything on the Pi side of the FET (indicator LED, bleed resistor, divider) would load the Pi's USB-C supply when our rail is off: put the 5 V rail LED and the MCU's 5 V sense divider on the ANODE side.")
P("- EN tied to ANODE (allowed, p.3, p.15). With EN low the FET would still conduct through its body diode, so EN is not an off switch; the buck's EN is the only off control.\n")

# ---------------------------------------------------------------- 10. overcurrent
P("## 10. Overcurrent behaviour without the eFuse (PRT-005)\n")
oc_lo = ILIM1[0] + ripple(VBAT[0], L_NOM * (1 + L_TOL)) / 2
oc_hi = ILIM1[2] + ripple(VBAT[2], L_NOM * (1 - L_TOL)) / 2
duty_h = tss / (tss + HICCUP_X * tss)
p_bus_lim = UVP * VSET[1] * oc_hi / 0.9
P(f"- The only current limit left is the buck's valley limit, {ILIM1[0]:.0f} / {ILIM1[1]} / {ILIM1[2]} A (p.5). The load current at which it starts to act is the valley "
  f"limit plus half the ripple (p.15): **{oc_lo:.1f} A at the least, {oc_hi:.1f} A at the most** [calc]. Between 5 A and that, nothing limits: "
  f"each of the {N_5V} harness 5 V circuits (J1001 {J1001_5V[0]}, {J1001_5V[1]}) can carry up to {oc_hi/N_5V:.1f} A continuously, **{oc_hi/N_5V/J1001_A_24*100:.0f} % of the {J1001_A_24} A connector figure** "
  f"({HARNESS_AWG} AWG, 24-circuit column, section 2.1), and each of the {N_GND} GND circuits {oc_hi/N_GND:.1f} A ({oc_hi/N_GND/J1001_A_24*100:.0f} %). The eFuse would have limited at a set value near 5.5 A.")
P(f"- Hard short on the harness: the output falls below {UVP*100:.0f} % and after {UVP_WAIT*1e6:.0f} us the buck stops, waits 10.5 x tSS = {HICCUP_X*tss*1e3:.0f} ms and retries "
  f"with a {tss*1e3:.1f} ms soft start (p.6, p.15), for ever (non-latching). During each retry the inductor peak is at most {pk_fault:.1f} A. On-fraction about "
  f"{duty_h*100:.0f} %, so the short carries roughly {oc_hi*duty_h:.1f} A average and {oc_hi*math.sqrt(duty_h):.1f} A RMS [calc]: the wiring and the FET survive it indefinitely.")
P(f"- Does the battery bus sag? No. A buck is a current-limited source: the most it can take from the bus is at the edge of the limit, "
  f"{UVP*VSET[1]:.1f} V x {oc_hi:.1f} A / 0.9 = {p_bus_lim:.0f} W, i.e. {p_bus_lim/VBAT[0]:.1f} A at 9.2 V, against {VSET[1]*I_PI/0.96/VBAT[0]:.1f} A at normal full load. "
  "Into a dead short the output power, and with it the bus current, is far lower. The MCU's supply is behind its own OR diode and input capacitors "
  "(`calcs/always_on.md`). **PRT-005 is met for this block on paper**; a bench short test is still needed.")
P(f"- What is lost with the eFuse, plainly: (a) an adjustable limit close to 5 A; (b) a FLT pin that reported overcurrent and reverse blocking; (c) "
  f"**over-voltage cut-off**: if the buck's high-side FET fails short the Pi sees battery voltage; the buck's own OVP ({OVP*100:.0f} %, p.6) only stops switching and cannot help. "
  "The TPS25947 had an OVLO pin for this (`tps25947.md` concerns 6, 7). The LM74700 has none. See concern 5.")
P("- MCU can still detect a fault: PG goes low in hiccup (p.15), and the 5 V sense ADC reads low.\n")

# ---------------------------------------------------------------- 11. thermal and efficiency
P("## 11. Efficiency and temperatures at 5 A (REL-010)\n")
pout = VSET[1] * I_PI
P(f"Output {pout:.1f} W at {VSET[1]:.2f} V. Buck efficiency from Figure 7-2 (p.21): 96 % (+/-1 %) at 12 V in, 5.0 V, 5 A, on TI's EVM with its inductor; "
  "97 % on the 8 V curve; no curve at 9.2 V or 14.6 V.\n")
P("| Part | Loss at 5 A (W) | Basis |\n|---|---|---|")
loss = [pout * (1 / e - 1) for e in EFF_12V_5A]
p_l = irms ** 2 * L_DCR_MAX
d = VSET[1] / VBAT[1]
p_cond = irms ** 2 * (d * RDS_HS + (1 - d) * RDS_LS)
P(f"| Buck IC + inductor together | {loss[2]:.2f} / {loss[1]:.2f} / {loss[0]:.2f} (97 / 96 / 95 %) | efficiency curve, p.21 |")
P(f"| of which our inductor, copper only | {p_l:.2f} (25 C) to {p_l*(1+CU_TC*75):.2f} (100 C) | DCR max x RMS^2; TI's EVM inductor loss is not given, so the split is an estimate |")
P(f"| of which IC conduction, 25 C typ RDS(on) | {p_cond:.2f} | {RDS_HS*1e3:.1f} / {RDS_LS*1e3:.1f} mohm, duty {d:.2f} (p.5); rises with temperature |")
P(f"| Ideal-diode FET | {p_fet[0]:.2f} typ / {p_fet[1]:.3f} max | section 9 |")
P(f"| LM74700 | {IQ_LM[1]*VSET[2]*1e3:.1f} mW | IQ 130 uA max at 12 V (p.6); Figure 7-2 (p.8) [curve] shows a peak of several hundred uA near a 4 to 5 V anode, still under 4 mW |")
r_loop_t, r_loop_w = harness(80, 20, N_5V, N_GND, False)[2], harness(100, 60, N_5V, N_GND, True)[2]
P(f"| Harness and contacts | {I_PI**2*r_loop_t:.2f} typ / {I_PI**2*r_loop_w:.2f} worst | section 2 (ASSUMED resistances); outside the board |")
P("")
tot_typ = loss[1] + p_fet[0]
P(f"Battery current at 5 A and 96 %: {pout/0.96/VBAT[0]:.2f} A at 9.2 V, {pout/0.96/VBAT[1]:.2f} A at 12.8 V, {pout/0.96/VBAT[2]:.2f} A at 14.6 V. "
  f"Board loss in this block about {tot_typ:.2f} W; battery-to-header efficiency about {(pout - I_PI**2*r_loop_t)/(pout/0.96 + p_fet[0])*100:.0f} % typical.\n")
P("| Part | Junction / part temperature | Limit (20 C below max) | Result |\n|---|---|---|---|")
pic_w = loss[0]
tj = {"45 C ambient, TI EVM copper (30 C/W)": T_AMB + RTH_EVM * loss[1],
      "45 C ambient, JEDEC board without vias (68.1 C/W)": T_AMB + RTH_JEDEC * loss[1],
      "45 C ambient, JEDEC, 95 % efficiency": T_AMB + RTH_JEDEC * pic_w,
      "60 C board, PsiJB 17.2 C/W, 95 % efficiency": T_BOARD + PSI_JB * pic_w}
for k, v in tj.items():
    P(f"| TPS56837, {k} (all of the loss counted in the IC) | {v:.0f} C | {TJ_MAX_IC-20:.0f} C | {'pass' if v <= TJ_MAX_IC-20 else 'FAIL'} |")
t_fet_a = T_AMB + FET_RTHJA * p_fet[1]
t_fet_b = T_BOARD + FET_RTHJC * p_fet[1]
P(f"| BSC014N04LS, 45 C ambient, 50 K/W | {t_fet_a:.0f} C | {FET_TJ_MAX-20:.0f} C | pass |")
P(f"| BSC014N04LS, 60 C board (drain pad), RthJC 1.3 K/W | {t_fet_b:.1f} C | {FET_TJ_MAX-20:.0f} C | pass |")
dt_l = 40 * (irms / L_IRMS[0]) ** 2
P(f"| Inductor, 60 C board, rise scaled from the heat rating (ASSUMED 40 C rise at {L_IRMS[0]} A) | {T_BOARD+dt_l:.0f} C | {L_T_MAX-20:.0f} C | pass |")
P(f"| LM74700 | under {T_BOARD + 189.8*IQ_LM[1]*VSET[2] + 1:.0f} C | 130 C | pass |")
P("")
P("- The buck has no thermal pad: the heat leaves through the VIN, PGND and SW pads (`tps56837.md` section 10). The real board will sit between the "
  "30 and 68.1 C/W figures; it fails the 130 C limit only on a via-less JEDEC board at 95 %, so the PGND via array and wide pours at pins 8 and 9 are mandatory layout items. "
  "The 60 C-board figure is the one to trust once the board temperature is known.\n")

# ---------------------------------------------------------------- 12. INT-008
P("## 12. INT-008: letting the Pi draw 5 A\n")
P("Nothing in this calc changes the finding in `hat_plus.md` (section 4.6, concern 1): the HAT+ spec never mentions `PSU_MAX_CURRENT`; a MODE1 Power HAT+ EEPROM "
  "makes the firmware set `usb_max_current_enable=1`, and an overlay can declare `hat_current_supply = <5000>` (p.10). Electrically this rail supports 5 A "
  f"(buck at {I_PI/8*100:.1f} % of its 8 A rating, limit {oc_lo:.1f} A minimum). The software path must be tested on a real Pi 5 and written into BRINGUP.md; it cannot be passed from this file.\n")

# ---------------------------------------------------------------- concerns
P("## CONCERNS\n")
C = []
C.append(f"**Set point re-chosen against the Pi's limits: {aD[1]:.3f} V (75.0 k + 1.00 k over 10.0 k, 0.1 %).** Header {aD[0]-drop_max:.3f} V worst at 5 A (floor {PI_FLOOR:.2f} V), "
         f"{aD[2]-VAK_REG[0]:.3f} V at no load (ceiling {PI_CEIL} V): margins of {(aD[0]-drop_max-PI_FLOOR)*1e3:.0f} and {(PI_CEIL-aD[2]+VAK_REG[0])*1e3:.0f} mV, with ripple and transients not included. "
         f"The previous {aB[1]:.3f} V proposal could reach {aB[2]-VAK_REG[0]:.2f} V at no load. **The SPEC's {V_HDR_MIN:.1f} V at the header at 5 A is not guaranteed** "
         f"({aD[0]-drop_typ:.2f} V in the min-output corner with the typical drop); it needs a nominal of {need_typ:.2f} to {need_worst:.2f} V, above what the ceiling allows ({nom_max_ceil:.3f} V). "
         f"PWR-007's +2 % side is exceeded by {(aD[2]-5.2)*1e3:.0f} mV. Adi must rule on the SPEC line, the ceiling, or the harness.")
C.append(f"**The {PI_CEIL} V ceiling is the Compute Module 5's figure, not a Pi 5 figure** (`rpi5.md` concern 2); no Pi 5 maximum is published. The floor ({PI_FLOOR:.2f} V) is the top of the "
         f"under-voltage warning band, not a reset voltage. PWR-018's \"within the Pi 5 input limits (cited)\" can only be cited against those two numbers.")
C.append(f"**The drop budget rests on assumed contact resistances**: {RC_BOARD[1]*1e3:.0f} mohm max at the board end and {RC_PI[1]*1e3:.0f} mohm max at the Pi end, "
         f"{N_5V} x 5 V + {N_GND} x GND circuits of {HARNESS_AWG} AWG ({AWG_MOHM_PER_M:.1f} mohm/m). Contacts are {((RC_BOARD[1]+RC_PI[1])/harness(100,60,N_5V,N_GND,True)[1])*100:.0f} % of each circuit's resistance. "
         f"The Micro-Fit specification allows 10 mohm contact + 5 mohm crimp at the board end (p.12): with that the worst-corner header voltage is {aD[0]-drop_spec:.3f} V, "
         f"{'above' if aD[0]-drop_spec >= PI_FLOOR else 'UNDER'} the {PI_FLOOR:.2f} V floor by {abs(aD[0]-drop_spec-PI_FLOOR)*1e3:.0f} mV (section 3). The Pi-end socket has no datasheet in the repo.")
C.append(f"**Connector loading, board end: {I_PI/N_5V:.1f} A per +5 V circuit is {I_PI/N_5V/J1001_A_24*100:.0f} % of {J1001_A_24} A and passes; one open +5 V circuit is {I_PI/J1001_A_24*100:.0f} %, "
         f"and a partial short just under the buck's limit is {oc_hi/N_5V:.1f} A per circuit, {oc_hi/N_5V/J1001_A_24*100:.0f} %** (sections 2.1, 10). "
         "Pi end: the header-pin and crimp-socket current ratings and the number of 5 V / GND header pins are NOT FOUND in the repo; INT-003 is unchecked there and may fail.")
C.append(f"**No over-voltage protection for the Pi.** A shorted high-side FET in the buck puts up to 14.6 V on the Pi; the eFuse's OVLO is gone and the LM74700 has none. "
         "Options for Gate 1: accept, or add a 5 V crowbar / OVP stage after the diode (not designed here).")
C.append(f"**Overcurrent is loose.** Limiting starts between {oc_lo:.1f} and {oc_hi:.1f} A, not at 5 A; a partial short can run {oc_hi/N_5V:.1f} A per 5 V wire for ever. "
         f"A dead short hiccups at about {oc_hi*math.sqrt(duty_h):.1f} A RMS. No fault flag except PG.")
C.append(f"**FET is below TI's RDS(on) window** ({FET_RDS_45[1]*1e3} mohm against {20/I_PI:.0f} to {50/I_PI:.0f} mohm): the LM74700 runs in regulated mode at all loads. "
         f"Drop {VAK_REG[0]*1e3:.0f} to {VAK_REG[2]*1e3:.0f} mV, loss {p_fet[1]:.3f} W max: good numbers, but a use TI's selection rule does not describe. "
         "Check on the bench: FET drop at 0.1 A and 5 A, a 0 to 5 A load step, and USB-C plug-in while loaded. An in-window alternative would be a 4 to 8 mohm logic-level 30 or 40 V FET (none read).")
C.append(f"**Charge-pump voltage at a 5 V anode is not specified.** Guaranteed >= {CP_V_AT_3V2_MIN:.0f} V at 3.2 V and {CP_ON[0]} V at 12 V (p.7); nothing in between. "
         f"The margin over the {VCAP_UVLO_RISE[2]} V release threshold is {CP_V_AT_3V2_MIN-VCAP_UVLO_RISE[2]:.1f} V at the 3.2 V point. Measure VCAP - ANODE at 5.0 V in on the first board.")
C.append(f"**EN pull-up currents are typ only** (1 uA, 3 uA; no max, p.5). The {fmt(R_EN_PD)} pull-down has a {EN_FALL_MIN/(10*(EN_IP+EN_IH)*R_EN_PD):.0f} x margin against 40 uA, so the OFF default with a blank MCU does not depend on the missing maximum. "
         f"**Against the RP2350 E9 leak the margin is {(EN_FALL_MIN-(E9_LEAK + EN_IP) * R_EN_PD)*1e3:.0f} mV** ({(E9_LEAK + EN_IP) * R_EN_PD:.3f} V against {EN_FALL_MIN:.2f} V with R1007 {fmt(R_EN_PD)}, typical leak figure; it was {(EN_FALL_MIN-(E9_LEAK + EN_IP) * R_EN_PD_F39)*1e3:.0f} mV with 8.2 k). "
         f"The same leak on PI_SHDN_REQ leaves the Q1002 gate at {E9_LEAK * R_SHDN_PD:.2f} V against the NX138BK's {NX_VTH_MIN_25} V minimum threshold: not met on numbers (section 7).")
C.append(f"**Inductor fails the 80 % rule in a fault.** With the part's own roll-off curve the fault peak is {pk_fault_t:.1f} to {pk_fault_c:.1f} A, {pk_fault_c/L_ISAT[0]*100:.0f} % of the {L_ISAT[0]} A figure "
         f"(margin {(L_ISAT[0]/pk_fault_c-1)*100:.0f} %); normal operation is {pk_norm_c/L_ISAT[0]*100:.0f} %. Soft saturation and the {IHS[0]} A peak limit bound it, so it is a derating failure, not a collapse. "
         f"Vishay IHLP4040DZER3R3M01 (C845075, stock 509, {IHLP_ISAT} A typ) passes at {pk_ihlp/IHLP_ISAT*100:.0f} % but is 4 x the price, {IHLP_DCR[1]*1e3:.1f} mohm, a different footprint and barely in stock. "
         "Choose: accept the Sunlord part with the fault-only excursion logged, or change part. Sunlord data is catalogue-only, consumer grade, no core-loss data.")
C.append(f"**Input capacitors go from {N_IN_OLD} to {N_IN}.** The 10 uF 50 V 1206 keeps {CIN_BIAS[14.6]*100:.0f} % at 14.6 V (maker's typical curve): {N_IN_OLD} parts are "
         f"{N_IN_OLD*cin_each(14.6)*1e6:.1f} uF with tolerance, at TI's 10 uF floor. {N_IN} parts give {cin_eff*1e6:.1f} uF with every derating and "
         f"{I_PI*0.25/(cin_eff*FSW)*1e3:.0f} mV of input ripple against an ASSUMED {VIN_RIPPLE_TARGET*1e3:.0f} mV target. Output capacitors still rest on TI's statement (35 uF for two parts at 5 V), not a maker's curve.")
C.append(f"**Body-diode state of the ideal-diode FET: {p_bd[0]:.1f} to {p_bd[1]:.2f} W at 5 A, sustainable for tens of seconds only** (about {t_to_limit(T_BOARD):.0f} to {t_to_limit(T_AMB):.0f} s on an assumed heat capacity; "
         f"steady state would be {tj_ss:.0f} C). Harmless for the {t_en_max*1e3:.1f} ms of each start. The MCU cannot detect it with the present nets (sense divider on the ANODE side). "
         "Pick a detection route (section 9) or accept.")
C.append(f"**Thermal passes only with copper.** {tj['45 C ambient, JEDEC, 95 % efficiency']:.0f} C on a via-less JEDEC board at 95 % (limit 130 C), "
         f"{tj['45 C ambient, TI EVM copper (30 C/W)']:.0f} C on EVM-class copper, {tj['60 C board, PsiJB 17.2 C/W, 95 % efficiency']:.0f} C from a 60 C board. No efficiency data at 9.2 V or 14.6 V.")
C.append("**Ripple \"within Pi spec\" (PWR-007) cannot be closed**: the Pi's ripple limit is NOT FOUND in the repo and Eco-mode light-load ripple has no datasheet equation. Bench measurement.")
C.append(f"PG pull-up: `gpio_map.md` and `B10_pi.yaml` (R1008) now both say 100 k, as here; the earlier conflict (10 k in the map, {3.3/10e3*1e6:.0f} uA) is closed. 100 k costs {3.3/100e3*1e6:.0f} uA whenever the Pi is off with the bus live.")
C.append("**The ideal diode stops the buck's discharge resistor from emptying the Pi side**, so a watchdog power-cycle must be timed, not voltage-sensed; and any load placed on the Pi side of the FET drains the Pi's USB-C supply.")
C.append("**INT-008 is a software item** (EEPROM class / overlay / bootloader setting) that this calc cannot pass; `hat_plus.md` concern 1 stands.")
for i, c in enumerate(C, 1):
    P(f"{i}. {c}")
P("")

# ---------------------------------------------------------------- BOM
P("## BOM of chosen values (B10)\n")
P("| Ref (working name) | Value | Part / rating | LCSC, stock 2026-11-29 | Note |\n|---|---|---|---|---|")
bom = [
    ("U (buck)", "TPS56837RPAR", "8 A, VQFN-HR 10", "C22428366, 9,634 (2026-11-28)", "MODE 10 k"),
    ("R MODE", fmt(MODE_R), "1 %, 0402", "generic", "500 kHz, ILIM-1"),
    ("R6 (FB top), two parts in series", "75.0 k + 1.00 k", "0.1 %, 0402 or 0603", "generic", f"{aD[1]:.3f} V (section 3 option D)"),
    ("R7 (FB bottom)", fmt(R7), "0.1 %", "generic", ""),
    ("C10 + R8 (feed-forward)", "150 pF + 0 ohm", "C0G 50 V", "generic", "TI 5 V row"),
    ("R5 (loop injection)", "49.9 ohm", "1 %", "generic", "TI EVM"),
    ("L1", "3.3 uH", f"Sunlord MWSA1004S-3R3MT, 12.8 A sat, 11.8 mohm, 4.0 mm; footprint `{L_FOOTPRINT}`", "C408483, 1,657", "fails the 80 % rule in a fault (section 4); alternative IHLP4040DZER3R3M01, C845075, 509"),
    ("C out (buck side)", "3 x 22 uF", "25 V X7R 1210 GRM32ER71E226KE15L", "C21397, 83,929", ""),
    ("C out (Pi side of FET)", "22 uF + 0.1 uF", "25 V X7R 1210 + 50 V X7R 0402", "C21397", "LM74700 CATHODE cap"),
    ("C in", f"{N_IN} x 10 uF + 0.1 uF", "50 V X7R 1206 CL31B106KBHNNNE + 50 V X7R 0402", "C89632, 455,617", f"was {N_IN_OLD}; 0.1 uF across pins 8 / 9"),
    ("C boot + R4", "0.1 uF + 0 ohm", "50 V X7R 0402", "generic", ""),
    ("C SS", "47 nF", "X7R 0402", "generic", f"{tss*1e3:.1f} ms"),
    ("R EN pull-down (R1007)", fmt(R_EN_PD), "1 %", "generic", "to AGND; MCU GPIO7 drives EN. Was 10.0 k, then 8.2 k (F-39, F-40)"),
    ("R force-on (R1022) + JP1001", fmt(R_FORCE), "1 %", "generic", "+3V3_AON to EN through a normally open jumper (D-016 F9)"),
    ("R PG pull-up (R1008)", "100 k", "1 %", "generic", "to +3V3_AON"),
    ("J1001", "Molex 43045-1401", f"14 circuits, {J1001_A_24} A per circuit at {HARNESS_AWG} AWG (24-circuit column)", "C587604, 845 (connectors.md slot 6)", f"+5 V on {J1001_5V[0]}, {J1001_5V[1]}; GND on {J1001_GND[0]}, {J1001_GND[1]}, {J1001_GND[2]} (D-016 F1 rev 3)"),
    ("U (ideal diode)", "LM74700QDBVRQ1", "SOT-23-6, EN tied to ANODE", "C2941042, 6,295", ""),
    ("Q (ideal diode)", "BSC014N04LS", "40 V, 1.9 mohm max at 4.5 V, TDSON-8", "C2760081, 7,554", "source = buck output"),
    ("C VCAP", "0.1 uF", "50 V X7R 0603", "generic", "VCAP to ANODE"),
    ("C ANODE", "from the buck output caps", ">= 22 nF required", "", "p.5"),
    ("JP1002 (isolation link)", "1.0 mohm 1 %", "Bourns CSS2H-2512R-1L00F, 2512 metal strip, 5 W; footprint `dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin` (`footprints.json`)", "C4175647, 2,288 (2026-11-30, `OPEN_PARTS.md`)", f"PI_5V_BUCK to PI_5V_ANODE; {I_PI*R_LINK[1]*1e3:.1f} mV at 5 A (section 2)"),
]
for r in bom:
    P("| " + " | ".join(r) + " |")
P("")

out[CHANGES_AT:CHANGES_AT] = [
    "## Changes in this revision (2026-11-30, isolation link JP1002 and inductor footprint)\n",
    f"1. **JP1002 (CSS2H-2512R-1L00F, {JP_R*1e3:.0f} mohm, `css2h-2512r-1l00f.md`) is in the drop from the buck to the header** (section 2, new column): +{I_PI*R_LINK[0]*1e3:.1f} mV typical, +{I_PI*R_LINK[1]*1e3:.2f} mV worst at 5 A. "
    f"Totals {drop_typ*1e3:.0f} / {drop_max*1e3:.0f} mV (were {OLD_DROP[0]*1e3:.0f} / {OLD_DROP[1]*1e3:.0f}); sensitivity row {drop_spec*1e3:.0f} mV (was {OLD_DROP[2]*1e3:.0f}).",
    f"2. **Header-voltage table and margins recomputed** (section 3): option D, {aD[1]:.3f} V: header {aD[0]-drop_max:.3f} V worst at 5 A (was 4.884), margin to the {PI_FLOOR:.2f} V floor {(aD[0]-drop_max-PI_FLOOR)*1e3:.0f} mV (was 22), "
    f"margin to the {PI_CEIL} V ceiling {(PI_CEIL-aD[2]+VAK_REG[0])*1e3:.0f} mV (unchanged: the link carries nothing at no load).",
    f"2a. **The sensitivity case changes sign:** with the Micro-Fit specification limits at the board end the worst-corner header is {aD[0]-drop_spec:.3f} V, {abs(aD[0]-drop_spec-PI_FLOOR)*1e3:.0f} mV {'above' if aD[0]-drop_spec >= PI_FLOOR else 'UNDER'} the {PI_FLOOR:.2f} V floor (it was 4.863 V, 1 mV above). Still a sensitivity row, not the baseline.",
    f"3. **The {aD[1]:.3f} V set point stands**; a table of the neighbouring E96 values for R1020 shows no value with a larger smaller-margin (section 3). No resistor change, `B10_pi.yaml` untouched.",
    f"4. **Inductor footprint named from `state/footprints.json`:** `{L_FOOTPRINT}` (section 4, BOM). BOM row added for JP1002.",
    "5. Nothing else is recalculated; later sections that quote the header voltage follow the new drop automatically.\n",
    "### Earlier revision (2026-11-29, after D-014, D-016 F1 rev 3, F-39, F-40), kept\n",
    f"0. **F-40: EN pull-down R1007 and shutdown-stage pull-down R1019 are {fmt(R_EN_PD)}** (were {fmt(R_EN_PD_F39)}). Section 7 recomputed: EN at the erratum's 120 uA {(E9_LEAK + EN_IP) * R_EN_PD:.3f} V "
    f"({(EN_FALL_MIN-(E9_LEAK + EN_IP) * R_EN_PD)*1e3:.0f} mV under the {EN_FALL_MIN:.2f} V off level; was {(EN_FALL_MIN-(E9_LEAK + EN_IP) * R_EN_PD_F39)*1e3:.0f} mV); force-on divider R1022 / R1007 {fo[0]:.2f} V at {V3_HI} V, {fo[2]:.2f} V worst at a {V3_LO} V rail "
    f"against the {EN_RISE_MAX} V threshold maximum ({fo[2]/EN_RISE_MAX:.2f} x; was {fo_old[2]/EN_RISE_MAX:.2f} x); R1007 load {3.3/R_EN_PD*1e3:.2f} mA while the Pi is on. New line on the Q1002 gate: {E9_LEAK * R_SHDN_PD:.2f} V against the NX138BK's {NX_VTH_MIN_25} V minimum threshold, not met on numbers. "
    "`B10_pi.yaml` JP1001 note still quotes the 8.2 k divider figures (2.74 V): stale wording there, not edited.",
    f"1. **Harness wire is {HARNESS_AWG} AWG (D-014)**, {AWG_MOHM_PER_M:.1f} mohm/m, where this calc had 22 AWG at {AWG22_OLD:.0f} mohm/m. Section 2 and everything that follows from the drop are recalculated: "
    f"worst drop {drop_max*1e3:.0f} mV (was 200), typical {drop_typ*1e3:.0f} mV (was 110); harness loss at 5 A {I_PI**2*harness(80,20,N_5V,N_GND,False)[2]:.2f} / {I_PI**2*harness(100,60,N_5V,N_GND,True)[2]:.2f} W (was 0.45 / 0.85). The set point stays {aD[1]:.3f} V: header {aD[0]-drop_max:.3f} V worst at 5 A (was 4.874), "
    f"{aD[2]-VAK_REG[0]:.3f} V at no load (unchanged).",
    f"2. **Per-circuit connector loading with the final J1001 table** (new section 2.1): +5 V on circuits {J1001_5V[0]}, {J1001_5V[1]}, GND on {J1001_GND[0]}, {J1001_GND[1]}, {J1001_GND[2]}; "
    f"{I_PI/N_5V:.1f} A per +5 V circuit = {I_PI/N_5V/J1001_A_24*100:.0f} % of {J1001_A_24} A at {HARNESS_AWG} AWG (it was {I_PI/N_5V/J1001_A_24_22AWG*100:.0f} % of {J1001_A_24_22AWG} A at 22 AWG).",
    f"3. (F-39) EN pull-down R1007 went from 10.0 k to 8.2 k: section 7 table, the force-on divider with R1022 and the margin against the RP2350 E9 leak were added. Superseded by item 0.",
    f"4. Sensitivity row added: the Micro-Fit specification's own contact and crimp limits at the board end give {drop_spec*1e3:.0f} mV worst and a header of {aD[0]-drop_spec:.3f} V. Baseline unchanged.",
    "5. PG pull-up note: the conflict with `gpio_map.md` is closed (both 100 k). BOM table: R1007, R1022, R1008, J1001 rows.\n",
    "### Earlier revision (2026-11-29, after F-34), kept\n",
    f"1. **Set point re-chosen against the Pi's limits** (section 3): {aD[1]:.3f} V nominal (R6 = 75.0 k + 1.00 k, R7 = 10.0 k, 0.1 %) replaces {aB[1]:.3f} V. "
    f"Limits used: {PI_FLOOR:.2f} V under-voltage corner and {PI_CEIL} V working ceiling at the header (`rpi5.md`). Options are shown side by side.",
    f"2. **Input capacitors use the maker's DC-bias data** (section 5): {CIN_BIAS[14.6]*100:.0f} % of nominal at 14.6 V; the count goes from {N_IN_OLD} to {N_IN} x 10 uF 50 V 1206.",
    f"3. **Inductor saturation uses the part's own curve** (section 4): fault peak {pk_fault_t:.1f} to {pk_fault_c:.1f} A, {pk_fault_c/L_ISAT[0]*100:.0f} % of {L_ISAT[0]} A (80 % rule fails in a fault only); "
    "in-stock alternative named after reading its datasheet: Vishay IHLP4040DZER3R3M01.",
    f"4. **Ideal-diode FET body-diode case added** (section 9): {p_bd[0]:.1f} to {p_bd[1]:.2f} W at 5 A, tens of seconds at most, not visible to the MCU with the present nets.",
    "5. Every later number that depends on the set point (ripple, losses, temperatures, limits) is recalculated at the new value; nothing else is changed. "
    "CONCERNS 1, 2, 10, 11 rewritten and 12 added to match; the rest are as before (renumbered by one from 12 on).\n",
]
pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
