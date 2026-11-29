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
# Harness (refs/pcb_envelope/harness_routes.json route "pi": 80 mm, "ribbon / 22"; MEC-001c limit 100 mm)
N_5V, N_GND = 2, 3                    # SPEC 1.3: "5.1 V on two circuits, GND on at least three circuits"
AWG22_MOHM_PER_M = 53.0               # ASSUMED: solid-copper figure for 22 AWG at 20 C; no repo file gives it
CU_TC = 0.00393                       # ASSUMED copper temperature coefficient per C
RC_BOARD = (5e-3, 10e-3)              # ASSUMED typ, max: board-end crimp contact (connector not chosen, no datasheet in repo)
RC_PI = (10e-3, 20e-3)                # ASSUMED typ, max: 2.54 mm crimp socket on the Pi header pin (no datasheet in repo)
R_PCB = (1e-3, 2e-3)                  # ASSUMED typ, max each way: board copper between buck, FET and connector
V_HDR_MIN = 5.0                       # SPEC 1.3 / MEC-001c: >= 5.0 V at the Pi header at 5 A
PI_V_RANGE = None                     # Pi 5 allowed 5 V input range: NOT FOUND in any repo file (hat_plus.md section 9)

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

# ---------------------------------------------------------------- 1. MODE, frequency
P("## 1. MODE resistor and switching frequency\n")
P(f"- MODE = **{fmt(MODE_R)} 1 %** to AGND selects **500 kHz and the lower valley current limit ILIM-1** "
  f"({ILIM1[0]:.0f} / {ILIM1[1]} / {ILIM1[2]} A) (Table 6-1, p.13). It is read once at start-up and latched until VIN or EN toggles.")
P("- Light-load mode is fixed by the part number: TPS56837 = Eco-mode (pulse skipping) (p.1).")
P(f"- Duty cycle 5.2 V / 9.2 V = {5.2/9.2*100:.0f} %, under the 62 % point where the part starts lowering its frequency (p.16), "
  "so it stays at 500 kHz over the whole battery range. No frequency tolerance is given (typ only, p.6).\n")

# ---------------------------------------------------------------- 2. harness drop budget (needed before the divider)
P("## 2. Voltage drop from the buck output to the Pi header at 5 A (PWR-018, MEC-001c)\n")


def harness(length_mm, temp, n5, ng, worst):
    rw = AWG22_MOHM_PER_M * 1e-3 * length_mm / 1000 * (1 + CU_TC * (temp - 20))
    k = 1 if worst else 0
    per = rw + RC_BOARD[k] + RC_PI[k]
    return rw, per, per / n5 + per / ng + 2 * R_PCB[k]


fet_ir_hot = I_PI * FET_RDS_45[1] * FET_HOT
P(f"Ideal-diode FET: at 5 A the BSC014N04LS drops only {I_PI*FET_RDS_45[1]*1e3:.1f} mV fully on at 25 C "
  f"({fet_ir_hot*1e3:.1f} mV at 125 C, hot factor ASSUMED), which is below the LM74700's {VAK_REG[1]*1e3:.0f} mV regulation point. "
  f"The controller therefore holds the drop at **{VAK_REG[0]*1e3:.0f} / {VAK_REG[1]*1e3:.0f} / {VAK_REG[2]*1e3:.0f} mV** (min / typ / max) "
  "at every load from 0 to 5 A [calc from p.6, p.15].\n")
P(f"Harness assumption (stated, to be confirmed in `out/HARNESS.md`): **{N_5V} x 5 V circuits and {N_GND} x GND circuits** "
  f"(SPEC 1.3), 22 AWG, {AWG22_MOHM_PER_M:.0f} mohm/m at 20 C (**ASSUMED**), 80 mm (`harness_routes.json`) and the 100 mm limit of MEC-001c. "
  f"Contact resistance **ASSUMED**: board end {RC_BOARD[0]*1e3:.0f} typ / {RC_BOARD[1]*1e3:.0f} max mohm, Pi-header crimp socket "
  f"{RC_PI[0]*1e3:.0f} typ / {RC_PI[1]*1e3:.0f} max mohm. Board copper **ASSUMED** {R_PCB[0]*1e3:.0f} typ / {R_PCB[1]*1e3:.0f} max mohm each way.\n")
P("| Case | Wire, one circuit (mohm) | One circuit with 2 contacts (mohm) | Loop resistance (mohm) | Harness + copper drop at 5 A (mV) | + FET (mV) | **Total (mV)** |\n|---|---|---|---|---|---|---|")
cases = {}
for name, L, T, n5, ng, worst in (("typical: 80 mm, 20 C, typ contacts", 80, 20, N_5V, N_GND, False),
                                  ("worst: 100 mm, 60 C, max contacts", 100, 60, N_5V, N_GND, True),
                                  ("worst, if 4 x 5 V and 4 x GND were possible", 100, 60, 4, 4, True)):
    rw, per, loop = harness(L, T, n5, ng, worst)
    vf = VAK_REG[2] if worst else VAK_REG[1]
    tot = I_PI * loop + vf
    cases[name] = tot
    P(f"| {name} | {rw*1e3:.2f} | {per*1e3:.1f} | {loop*1e3:.1f} | {I_PI*loop*1e3:.0f} | {vf*1e3:.0f} | **{tot*1e3:.0f}** |")
drop_typ, drop_max, drop_4x = list(cases.values())
P("")
P(f"- The drop is dominated by the **assumed contact resistances**, not by the wire ({harness(100,60,N_5V,N_GND,True)[0]*1e3:.1f} mohm of "
  f"wire against {(RC_BOARD[1]+RC_PI[1])*1e3:.0f} mohm of contacts per circuit in the worst row). The real connector datasheets decide this number.")
P(f"- Current per 5 V circuit: {I_PI/N_5V:.2f} A; per GND circuit: {I_PI/N_GND:.2f} A. The rating of the Pi-end crimp socket and of the Pi's "
  "header pins is NOT FOUND in any repo file (`hat_plus.md` section 9), so INT-003 (<= 80 % of terminal rating) cannot be checked yet.")
P("- The number of 5 V and GND pins on the Pi header is also NOT FOUND in the repo (`hat_plus.md` concern 6); the 4 + 4 row only shows what more circuits would buy.\n")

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
need_worst = (V_HDR_MIN + drop_max) / (1 - tol_low)
need_typ = (V_HDR_MIN + drop_typ) / (1 - tol_low)
opts = [("A: SPEC value 5.10 V", 75.0e3, R7), ("B: 5.2 V class", nearest(R7 * (5.2 / 0.6 - 1), 96), R7)]
r6c, r7c = best_pair(5.25)
opts.append(("C: nearest E96 pair to 5.25 V", r6c, r7c))
P("| Option | R6 / R7 (E96) | Buck output min / typ / max, 0.1 % resistors (V) | same with 1 % resistors (V) | Inside 5.1 V +/-2 % (5.00 to 5.20 V)? | Pi header at 5 A, worst drop / typical drop (V, at min output) | Pi header at 0 A, max (V) |\n|---|---|---|---|---|---|---|")
rows = {}
for name, r6, r7 in opts:
    a = vrange(r6, r7, 0.001)
    b = vrange(r6, r7, 0.01)
    ok = "yes" if (a[0] >= 5.1 * 0.98 and a[2] <= 5.1 * 1.02) else "NO"
    rows[name] = (r6, r7, a)
    P(f"| {name} | {fmt(r6)} / {fmt(r7)} | {a[0]:.3f} / {a[1]:.3f} / {a[2]:.3f} | {b[0]:.3f} / {b[1]:.3f} / {b[2]:.3f} | {ok} | "
      f"{a[0]-drop_max:.3f} / {a[0]-drop_typ:.3f} | {a[2]-VAK_REG[0]:.3f} |")
P("")
aA, aB, aC = (rows[o[0]][2] for o in opts)
P(f"- **PWR-007 and MEC-001c contradict each other with this harness.** 5.1 V +/-2 % at the buck output means it can be as low as "
  f"{aA[0]:.3f} V; minus {drop_typ*1e3:.0f} to {drop_max*1e3:.0f} mV that is **{aA[0]-drop_max:.2f} to {aA[0]-drop_typ:.2f} V at the Pi header at 5 A**, "
  f"below the {V_HDR_MIN:.1f} V that SPEC 1.3 and MEC-001c ask for.")
P(f"- Nominal setpoint needed for >= {V_HDR_MIN:.1f} V at the header at 5 A: **{need_typ:.2f} V** with the typical drop, **{need_worst:.2f} V** with the "
  f"worst-case drop [calc: (5.0 + drop) / (1 - {tol_low*100:.2f} %)].")
P("- **The Pi 5's allowed 5 V input range is NOT FOUND in any repo file.** `hat_plus.md` (section 9) records that the HAT+ spec gives "
  "\"5A at 5.1V\" with no tolerance, no minimum and no maximum. PWR-018 allows a raise only \"within the Pi 5 input limits (cited)\", so "
  "**no raise can be marked passing until that limit is fetched and cited.** The only related number on disk is a precedent, not a limit: "
  "the old design review records that the Witty Pi 5 (a Power HAT+) feeds the header at 5.25 V "
  "(`~/dome/dome_a_board/design/design_review.md` line 39, citing its manual).")
P(f"- **PROPOSAL: option B, R6 = {fmt(rows[opts[1][0]][0])} 0.1 %, R7 = {fmt(R7)} 0.1 % (nominal {aB[1]:.3f} V, a raise of {(aB[1]-5.1)*1e3:.0f} mV).** "
  f"Buck output {aB[0]:.3f} to {aB[2]:.3f} V. Header at 5 A: {aB[0]-drop_typ:.2f} V typical drop, {aB[0]-drop_max:.2f} V worst drop. "
  f"Header at no load: up to {aB[2]-VAK_REG[0]:.2f} V. This is {((aB[2]/5.1)-1)*100:.1f} % above 5.1 V at its top, so **PWR-007 as worded (+/-2 % of 5.1 V) "
  "fails at the high end and needs Adi's ruling**; option A passes PWR-007 and fails MEC-001c. Option C meets 5.0 V at the header in the "
  f"worst drop case only if the limit allows {aC[2]:.2f} V at no load.")
P("- Use 0.1 % resistors: 1 % parts widen the output by about +/-1.8 % of the ratio term (table), which costs more than the whole proposed raise.")
P("- Cheaper than raising the setpoint is lowering the drop: confirm the real contact resistances, use the heaviest wire the Pi-end terminal accepts, keep the harness at 80 mm.")
P("- Feed-forward branch across R6: 150 pF in series with 0 ohm, as TI's 5 V row (100 to 200 pF, Table 7-2, p.19). TI's 49.9 ohm loop-injection resistor above R6 (R5, p.17) is kept for bench loop measurement.")
P("- The divider top goes to the **buck output (ANODE side)** by its own trace (layout rule 9, p.23), not to the Pi side of the FET: sensing after the FET would put the Pi's USB-C voltage on FB.\n")
R6_SEL = rows[opts[1][0]][0]
VSET = aB

# ---------------------------------------------------------------- 4. inductor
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
  f"-40 to +{L_T_MAX:.0f} C including self-heating (p.1).")
P(f"  - Saturation: normal peak is {pk_norm/L_ISAT[0]*100:.0f} % of {L_ISAT[0]} A (rule <= 80 %: pass). Fault peak {pk_fault:.1f} A is "
  f"{pk_fault/L_ISAT[0]*100:.0f} % of {L_ISAT[0]} A and {pk_fault/L_ISAT[1]*100:.0f} % of the typical figure: it does not saturate in a short, with "
  f"{(L_ISAT[0]/pk_fault-1)*100:.0f} % in hand. A moulded core also saturates softly.")
P(f"  - Heating: {irms:.2f} A RMS is {irms/L_IRMS[0]*100:.0f} % of the {L_IRMS[0]} A rating (pass). Copper loss {irms**2*L_DCR_MAX:.2f} W at 25 C, "
  f"about {irms**2*L_DCR_MAX*(1+CU_TC*75):.2f} W at a 100 C winding (ASSUMED copper coefficient). Core loss: not in the catalogue.")
P("  - Not confirmed: the catalogue pages read do not define the inductance drop at Isat or the temperature rise at Irms, and it is a "
  "\"consumer grade\" listing (not AEC-Q200). See concern 10.")
P("- Alternatives looked at (live stock 2026-11-29): Vishay IHLP4040DZER3R3M01 (C845075, stock 509, datasheet not read); Bourns SRP7028A-3R3M "
  "(C913186, stock 815; listing says 12 A saturation, 6 A rated, 30 mohm: rated current too close to 5 A); TDK SPM6530T-3R3M (C76856, stock 8,158; not read); "
  "TI's own EVM part Wurth 744325330 is not stocked at JLC.\n")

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
N_IN, C_IN_NOM, C_IN_DER = 3, 10e-6, 0.5
cin_eff = N_IN * C_IN_NOM * C_IN_DER
P(f"**Input: {N_IN} x 10 uF 50 V X7R 1206 (Samsung CL31B106KBHNNNE, C89632, stock 455,617) + 0.1 uF 50 V X7R 0402 directly across pins 8 and 9.** "
  "TI asks for \"over 10 uF\" plus 0.1 uF (p.20); its EVM fits 2 x 10 uF (p.17).")
P(f"- 50 V parts because of the ceramic rule: 14.6 V is {14.6/25*100:.0f} % of a 25 V part (fails <= 50 %) and {14.6/50*100:.0f} % of a 50 V part (passes). "
  "The battery-bus TVS clamps at 26.0 V (`tvs_bat_smdj16a.md`), 52 % of 50 V, in a surge only.")
P(f"- DC-bias derating at 14.6 V for this part: NOT FOUND (the LCSC sheet is Samsung's general catalogue). **ASSUMED {C_IN_DER*100:.0f} % remaining**, "
  f"giving {cin_eff*1e6:.0f} uF effective, still above TI's 10 uF. To be replaced by the maker's curve.")
P("| VIN (V) | Input ripple, Equation 12 (mV p-p) | Input capacitor RMS current, Equation 13 (A) |\n|---|---|---|")
for vin in VBAT:
    d = VSET[1] / vin
    P(f"| {vin} | {I_PI*0.25/(cin_eff*FSW)*1e3:.0f} | {I_PI*math.sqrt(d*(1-d)):.2f} |")
P("")
P(f"- {I_PI*math.sqrt(0.5*0.5):.1f} A RMS worst case shared by {N_IN} parts is about {I_PI*0.5/N_IN:.2f} A each. The ripple-current rating of the 1206 part is NOT FOUND "
  "(same catalogue problem); the 1210 100 V part in `bulk_caps.md` heats about 10 C at 1.3 to 2.2 A, so this is expected to be fine but is not proven.")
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
for rpd in (10e3, 47e3, 100e3):
    P(f"| {fmt(rpd)} | {EN_IP*rpd*1e3:.0f} mV | {10*EN_IP*rpd*1e3:.0f} mV | {10*(EN_IP+EN_IH)*rpd*1e3:.0f} mV | {3.3/rpd*1e6:.0f} uA |")
P("")
P(f"- Largest pull-down that still holds OFF with a 10 x margin on the typ current: {EN_FALL_MIN/(10*EN_IP)/1e3:.0f} k [calc]. "
  f"**Chosen: 10.0 k** (as `calcs/gpio_map.md` GPIO7 `PI_5V_EN`): {EN_IP*10e3*1e3:.0f} mV typ, {10*(EN_IP+EN_IH)*10e3*1e3:.0f} mV even at 40 uA, "
  f"against {EN_FALL_MIN:.1f} V. Margin 25 x or more whatever the real maximum is.")
P(f"- MCU drive level: RP2350 VOH is 2.62 V minimum on a 3.3 V supply (`rp2350a.md`, DS p.1337, p.1338, Table 1683), above the {EN_RISE_MAX} V maximum rising threshold; "
  f"VOL is 0.5 V maximum, below the {EN_FALL_MIN:.1f} V minimum falling threshold. 3.3 V is under the 5.5 V recommended and 6 V absolute EN limits (p.4). "
  "The 10 k costs 0.33 mA from the always-on rail only while the Pi is on.")
P("- A blank, resetting or absent MCU leaves the pin high-impedance (RP2350 GPIOs reset to input with pull-down, `rp2350b.md` pin table), so the 10 k wins: rail OFF. "
  "The pull-down sits at the buck's AGND, not at the MCU.")
P("- Watchdog power-cycle (MCU-005): the MCU drives `PI_5V_EN` low; the buck stops and its 200 ohm SW discharge (p.15) empties the buck-side capacitors "
  f"(time constant {R_DISCH*c_buck*1e3:.0f} ms). **The ideal diode blocks that discharge from the Pi side**, so the Pi-side 22 uF and the Pi's own capacitors are "
  "emptied only by the Pi's load. Firmware should hold EN low for a fixed time (seconds) rather than rely on a voltage reading.")
P("- EN must never be tied to VBAT (14.6 V against a 6 V absolute maximum, p.4). The force-on jumper (REL-009) must lift EN from the always-on 3.3 V rail through a resistor.\n")

# ---------------------------------------------------------------- 8. PG
P("## 8. PG pull-up\n")
P(f"- Open drain, sinks {PG_SINK_MIN*1e3:.0f} mA minimum, pull-up to a rail below 5.5 V; TI recommends 100 k (p.15, p.6). "
  "**Chosen: 100 k to +3V3_AON** (TI's value).")
P(f"- `calcs/gpio_map.md` GPIO8 currently says 10 k. PG is LOW whenever EN is low and VIN is present (p.16), which is the normal state with the Pi off and the load "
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
P(f"- If the controller ever fails to enhance the FET, the body diode carries the load: up to {FET_VSD_MAX:.1f} V (p.4, at 50 A), about {I_PI*0.8:.0f} W at 5 A, "
  f"which the FET cannot shed on board copper ({I_PI*0.8*FET_RTHJA:.0f} C rise at 50 K/W). The Pi would brown out first (header about 4.3 V). Bring-up check: measure the FET drop.")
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
  f"each of the {N_5V} harness 5 V circuits can carry up to {oc_hi/N_5V:.1f} A continuously. The eFuse would have limited at a set value near 5.5 A.")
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
C.append(f"**PWR-007 and MEC-001c cannot both pass.** At 5.10 V +/-2 % the header gets {aA[0]-drop_max:.2f} to {aA[0]-drop_typ:.2f} V at 5 A (needs {V_HDR_MIN:.1f} V). "
         f"Meeting 5.0 V at the header needs a nominal setpoint of {need_typ:.2f} V (typical drop) to {need_worst:.2f} V (worst drop). Proposed {aB[1]:.3f} V "
         f"({aB[0]:.3f} to {aB[2]:.3f} V at the buck) still leaves {aB[0]-drop_max:.2f} V at the header in the worst case and breaks the +2 % side of PWR-007. Adi must rule.")
C.append("**The Pi 5's allowed 5 V range is NOT FOUND in any repo file.** PWR-018 cannot pass for any raised setpoint until it is fetched and cited. Only precedent on disk: Witty Pi 5 at 5.25 V (old design review).")
C.append(f"**The drop budget rests on assumed numbers**: 22 AWG at {AWG22_MOHM_PER_M:.0f} mohm/m, contact resistances of {RC_BOARD[1]*1e3:.0f} and {RC_PI[1]*1e3:.0f} mohm max, "
         f"{N_5V} x 5 V + {N_GND} x GND circuits. Contacts are {((RC_BOARD[1]+RC_PI[1])/harness(100,60,N_5V,N_GND,True)[1])*100:.0f} % of each circuit's resistance. The connector and terminal datasheets are not in the repo.")
C.append(f"**{I_PI/N_5V:.1f} A per 5 V circuit through the Pi header.** The header-pin and crimp-socket current ratings and the number of 5 V / GND header pins are NOT FOUND in the repo; INT-003 is unchecked and may fail.")
C.append(f"**No over-voltage protection for the Pi.** A shorted high-side FET in the buck puts up to 14.6 V on the Pi; the eFuse's OVLO is gone and the LM74700 has none. "
         "Options for Gate 1: accept, or add a 5 V crowbar / OVP stage after the diode (not designed here).")
C.append(f"**Overcurrent is loose.** Limiting starts between {oc_lo:.1f} and {oc_hi:.1f} A, not at 5 A; a partial short can run {oc_hi/N_5V:.1f} A per 5 V wire for ever. "
         f"A dead short hiccups at about {oc_hi*math.sqrt(duty_h):.1f} A RMS. No fault flag except PG.")
C.append(f"**FET is below TI's RDS(on) window** ({FET_RDS_45[1]*1e3} mohm against {20/I_PI:.0f} to {50/I_PI:.0f} mohm): the LM74700 runs in regulated mode at all loads. "
         f"Drop {VAK_REG[0]*1e3:.0f} to {VAK_REG[2]*1e3:.0f} mV, loss {p_fet[1]:.3f} W max: good numbers, but a use TI's selection rule does not describe. "
         "Check on the bench: FET drop at 0.1 A and 5 A, a 0 to 5 A load step, and USB-C plug-in while loaded. An in-window alternative would be a 4 to 8 mohm logic-level 30 or 40 V FET (none read).")
C.append(f"**Charge-pump voltage at a 5 V anode is not specified.** Guaranteed >= {CP_V_AT_3V2_MIN:.0f} V at 3.2 V and {CP_ON[0]} V at 12 V (p.7); nothing in between. "
         f"The margin over the {VCAP_UVLO_RISE[2]} V release threshold is {CP_V_AT_3V2_MIN-VCAP_UVLO_RISE[2]:.1f} V at the 3.2 V point. Measure VCAP - ANODE at 5.0 V in on the first board.")
C.append("**EN pull-up currents are typ only** (1 uA, 3 uA; no max, p.5). The 10 k pull-down has a 25 x margin against 40 uA, so the OFF default does not depend on the missing maximum.")
C.append(f"**Inductor data is thin.** Sunlord catalogue only: no definition of the inductance drop at Isat or the rise at Irms on the pages read, consumer grade, no core-loss data, "
         f"stock 1,657. Fault peak {pk_fault:.1f} A is {pk_fault/L_ISAT[0]*100:.0f} % of the {L_ISAT[0]} A figure. Get the part's own specification sheet before the schematic, or use the IHLP4040DZ (stock 509, unread).")
C.append("**Capacitor derating is not from the makers' curves.** Output: TI's statement (35 uF for two parts at 5 V). Input: 50 % ASSUMED for the 10 uF 50 V 1206 at 14.6 V. Ripple-current ratings NOT FOUND.")
C.append(f"**Thermal passes only with copper.** {tj['45 C ambient, JEDEC, 95 % efficiency']:.0f} C on a via-less JEDEC board at 95 % (limit 130 C), "
         f"{tj['45 C ambient, TI EVM copper (30 C/W)']:.0f} C on EVM-class copper, {tj['60 C board, PsiJB 17.2 C/W, 95 % efficiency']:.0f} C from a 60 C board. No efficiency data at 9.2 V or 14.6 V.")
C.append("**Ripple \"within Pi spec\" (PWR-007) cannot be closed**: the Pi's ripple limit is NOT FOUND in the repo and Eco-mode light-load ripple has no datasheet equation. Bench measurement.")
C.append(f"**PG pull-up conflict with `gpio_map.md`** (10 k there, 100 k here): 10 k costs {3.3/10e3*1e6:.0f} uA from the always-on rail whenever the Pi is off with the bus live.")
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
    ("R6 (FB top)", fmt(R6_SEL), "0.1 %, 0402 or 0603", "generic", f"{aB[1]:.3f} V; 75.0 k for 5.100 V"),
    ("R7 (FB bottom)", fmt(R7), "0.1 %", "generic", ""),
    ("C10 + R8 (feed-forward)", "150 pF + 0 ohm", "C0G 50 V", "generic", "TI 5 V row"),
    ("R5 (loop injection)", "49.9 ohm", "1 %", "generic", "TI EVM"),
    ("L1", "3.3 uH", "Sunlord MWSA1004S-3R3MT, 12.8 A sat, 11.8 mohm, 4.0 mm", "C408483, 1,657", "concern 10"),
    ("C out (buck side)", "3 x 22 uF", "25 V X7R 1210 GRM32ER71E226KE15L", "C21397, 83,929", ""),
    ("C out (Pi side of FET)", "22 uF + 0.1 uF", "25 V X7R 1210 + 50 V X7R 0402", "C21397", "LM74700 CATHODE cap"),
    ("C in", "3 x 10 uF + 0.1 uF", "50 V X7R 1206 CL31B106KBHNNNE + 50 V X7R 0402", "C89632, 455,617", "0.1 uF across pins 8 / 9"),
    ("C boot + R4", "0.1 uF + 0 ohm", "50 V X7R 0402", "generic", ""),
    ("C SS", "47 nF", "X7R 0402", "generic", f"{tss*1e3:.1f} ms"),
    ("R EN pull-down", "10.0 k", "1 %", "generic", "to AGND; MCU GPIO7 drives EN"),
    ("R PG pull-up", "100 k", "1 %", "generic", "to +3V3_AON (gpio_map says 10 k)"),
    ("U (ideal diode)", "LM74700QDBVRQ1", "SOT-23-6, EN tied to ANODE", "C2941042, 6,295", ""),
    ("Q (ideal diode)", "BSC014N04LS", "40 V, 1.9 mohm max at 4.5 V, TDSON-8", "C2760081, 7,554", "source = buck output"),
    ("C VCAP", "0.1 uF", "50 V X7R 0603", "generic", "VCAP to ANODE"),
    ("C ANODE", "from the buck output caps", ">= 22 nF required", "", "p.5"),
]
for r in bom:
    P("| " + " | ".join(r) + " |")
P("")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
