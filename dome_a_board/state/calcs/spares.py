#!/usr/bin/env python3
"""B13 spare 12 V outputs (x2): TPS16630 eFuse current limit, current monitor through a TLV8802 follower into the
RP2350B ADC (common-mode range, settling, supply cases), fault latch, inductive turn-off, dissipation.
Every constant cites a file in state/datasheets/ (which carries the datasheet page) or is marked ASSUMED.
Output: state/calcs/spares.md

Everything here is a PROPOSAL for Gate 1, not an approved design. The intent block state/intent/B13_spares.yaml is
read-only input; where this calc disagrees with it, the difference is listed under CONCERNS and nothing is edited.
Requirements touched: PWR-025, PRT-017, PRT-005, SNS-009, MCU-008.
"""
import math
import pathlib

out = []
P = out.append

# ---------------------------------------------------------------- system inputs
VBUS = (9.2, 12.8, 14.6)            # _BRIEF.md: 4S LiFePO4 bus min / nom / max
V_TVS = 26.0                        # tvs_bat_smdj16a.md: battery-bus clamp, as used in B13_spares.yaml
V3 = (3.135, 3.3, 3.47)             # +3V3_AON envelope used here: 3.135 V = RP2350 supply minimum, 3.47 V = highest figure in the block files.
V3_CALC = (3.24, 3.39)              # the rail as calculated: calcs/always_on.md section 3 and concern 6 (0.1 % resistors, no ripple)
I_TARGET = 3.4                      # DECISIONS.md connector table ("Spares x2 ... 3.4 A vs 5.6 A") and B13_spares.yaml item 2
T_AMB, T_BOARD = 45.0, 85.0         # _BRIEF.md design ambient; 85 C board is the case the task asks for

# ---------------------------------------------------------------- TPS16630 (state/datasheets/tps1663.md)
K_ILIM = 18.0                       # I(OL) = 18 / R(ILIM), A and kohm (p.20 eq.6)
ILIM_ROWS = {30.0: (0.54, 0.6, 0.66), 9.0: (1.84, 2.0, 2.16), 4.02: (4.185, 4.5, 4.815), 3.0: (5.58, 6.0, 6.42)}  # p.8
ILIM_ACC = (0.08, 0.07)             # +/-8 % (2 A row) and +/-7 % (4.5 A row); no row at 3 to 4 A, so 8 % is ASSUMED there
R_ILIM_RANGE = (3.0e3, 30.0e3)      # p.7
GAIN_HI = (26.22e-6, 27.9e-6, 29.58e-6)   # A/A, 2 A <= IOUT <= 6 A (p.9)
GAIN_LO = (25.66e-6, 27.9e-6, 30.14e-6)   # 0.6 A <= IOUT < 2 A (p.9); unspecified below 0.6 A (p.9, p.12)
IMON_USABLE, IMON_CLAMP, IMON_ABS = 4.0, 5.0, 5.5   # p.24; block diagram p.16; p.7
R_IMON_MIN = 1.0e3                  # p.7
T_CL = (0.129, 0.162, 0.202)        # s, max time in current limiting (p.10)
T_FLT = (1.09e-3, 1.3e-3, 1.6e-3)   # s, FLT delay in current limiting (p.10)
T_FAST = (2.2e-6, 3.2e-6, 4.5e-6)   # s, fast-trip response (p.10)
I_SCP = 45.0                        # A typ short-circuit protect level (p.8)
T_RETRY = (0.5, 0.648, 0.8)         # s, retry delay with MODE = GND (p.10); not used with MODE open
T_SD = (0.8e-6, 1e-6, 1.5e-6)       # s, SHDN low to FET off (p.10)
RON_25 = (26e-3, 30.44e-3, 34.5e-3)  # p.8
RON_85 = (33e-3, None, 45e-3)       # p.8, TJ = 85 C, no typ
RON_FULL = (19e-3, 30.44e-3, 53e-3)  # p.9, -40 to 125 C
IQ_ON, IQ_OFF = (1.38e-3, 1.7e-3), (21e-6, 60e-6)   # typ, max (p.8)
RTH_JA, PSI_JB = 32.2, 9.9          # HTSSOP-20 PWP (p.7, p.8)
TJ_REC, TJ_TSD = 125.0, 165.0       # p.7; p.9 typ
OUT_ABS_MIN = -0.3                  # V, no pulse allowance (p.7)
# SHDN pin (tps1663.md section 5 "SHDN (pin 13)": p.9, p.16, p.25)
SHDN_OFF, SHDN_ON = 0.8, 2.0        # V: shutdown below 0.8 V (V(SHUTF), MIN column, p.9; text p.25); enabled at 2 V or more (V(SHUTR), MAX column, p.9, p.25)
SHDN_ISRC = 10e-6                   # A sourced by the pin at 0 V (I(SHDN) -10 uA, MIN column, p.9; "sinking capability of at least 10 uA", p.25)
SHDN_RPU, SHDN_VOC_MAX = 1000e3, 3.3   # internal pull-up 1000 k to 2.7 V (block diagram p.16); open-circuit voltage 3.3 V max (p.9)
SHDN_REC_MAX = 5.0                  # V recommended maximum on SHDN (tps1663.md section 4 table)
# RP2350 (rp2350a.md section 5, DS p.1337, p.1338; 6a, DS p.1359, p.1360)
MCU_VOH_MIN = 2.62                  # V at a 3.3 V supply, as used in calcs/pi_rail.md section 7 (rp2350a.md Table 1683)
E9_LEAK, E9_RMAX = 120e-6, 8.2e3    # "typically around 120 uA"; "an external pull-down of 8.2 k or less"
V3_AON_MAX = 3.47                   # V, highest +3V3_AON used in the block files (B13_spares.yaml arithmetic item 1)

# ---------------------------------------------------------------- RP2350B ADC (state/datasheets/rp2350b.md 3.1, rp2350a.md section 5)
ADC_RIN_MIN = 100e3                 # "input impedance 100 k min" (DS p.1339, Table 1685)
ADC_CS = 1e-12                      # "about 1pF" when sampling (DS p.968, quoted in rp2350b.md section 12)
ADC_FS = 500e3                      # 500 kS/s on a 48 MHz clock (DS p.964, p.968)
ADC_BITS, ADC_ENOB = 12, 9.0        # 12 bits, ENOB 9 min (DS p.1339)
PAD_IIN = 1e-6                      # digital IO input leakage max (rp2350a.md section 5, DS p.1337); no figure for the analogue pads

# ---------------------------------------------------------------- intent values (state/intent/B13_spares.yaml, read-only, as it stands after F-36 / F-40)
R_ILIM = 5.36e3                     # R1301 / R1311
R_IMON = 20.0e3                     # R1302 / R1312 (F-36; was 26.7 k)
R_IN = 10.0e3                       # R1303 / R1313, IMON pin to the follower input (F-36; was 1 k to the ADC)
C_FILT = 100e-9                     # C1303 / C1313, at the follower input
R_OUT = 1.0e3                       # R1305 / R1315, follower output to the ADC pin; no capacitor at the pad
R_SHDN_PD = 4.7e3                   # R1304 / R1314, SHDN pull-down: B13_spares.yaml after F-40 (10 k -> 8.2 k in F-39 -> 4.7 k)
R_SHDN_PD_OLD = (10.0e3, 8.2e3)
RTOL = 0.01
R_IMON_PRE, R_SER_PRE = 26.7e3, 1.0e3   # the circuit before F-36 (kept only for the one-line record in section 3)

# ---------------------------------------------------------------- follower U1303 TLV8802 (state/datasheets/tlv8802.md; refs/datasheets/txt/tlv8802.txt, pages rendered where marked)
OPA_VCM_HEADROOM = 0.9              # "Common-mode voltage range, VS = 5 V: 0 to 4.1 V" (p.5 table, rendered); "(V-) to (V+) - 0.9 V" (p.12, 7.4.1; CMRR condition p.5)
OPA_VOS = 4.5e-3                    # +/- max at VS = 1.8, 3.3 and 5 V, both at VCM = V- and at VCM = (V+) - 0.9 V (p.5 table, rendered)
OPA_CMRR_DB = 80.0                  # min, TLV8802, V- to V+ - 0.9 V, stated at VS = 5 V (p.5)
OPA_IQ = (320e-9, 650e-9)           # per channel, typ / max at 3.3 V (p.5)
OPA_GBW = 6e3                       # Hz typ, CL 20 pF, VS 5 V (p.5); "6 kHz typical gain bandwidth" (p.13)
OPA_SR = 1.4e3                      # V/s rising, typ, G = 1 (p.5)
OPA_ZO_1K = 90e3                    # ohm, open-loop output impedance at 1 kHz, typ (p.5)
OPA_ZO_CURVE = ((2, 0.35e3), (12, 1e3), (100, 10e3), (1.2e3, 100e3), (10e3, 200e3))   # Fig. 32 (p.11, rendered) [curve], VS 5 V, 25 C
OPA_VOL = 10e-3                     # V max, swing from the negative rail, VS 1.8 V, RL 100 k to V+/2 (p.5); typ 2.5 mV
OPA_CL_MAX, OPA_RISO = 50e-12, (30e3, 50e3)   # "heavy (>50pF) capacitive loads" need RISO; "recommended value for RISO is 30-50 k" (p.13)
OPA_IN_CLAMP_GUIDE, OPA_IN_ABS = 1e-3, 10e-3  # "Limit the current to 1mA or less" (p.17); input pin current abs max 10 mA (p.4)
OPA_IB_85 = 20e-12                  # A, about 20 pA at 85 C, Fig. 6 (p.6, rendered) [curve]; 100 fA typ at 25 C (p.5); no maximum
# ADC conversion (state/datasheets/rp2350b.md 3.1; RP2350 datasheet p.968 read in refs/datasheets/rp2350_datasheet.pdf)
ADC_T_CONV = 2e-6                   # "Capturing a sample takes 96 clock cycles (96 x 1/48 MHz) = 2 us per sample" (DS p.968)
ADC_PAD_OVER = 0.5                  # V, standard pad abs max IOVDD + 0.5 V (rp2350a.md section 3, DS p.1336)
CN_ASSUMED = (5e-12, 10e-12, 15e-12)   # ASSUMED: capacitance of the ADC pad, the trace, R1305's pads and the op-amp output pin. NOT FOUND in any repo file
C_PAD_REC = 33e-12                  # recommended C0G at the ADC pin (section 3.2)

# ---------------------------------------------------------------- freewheel diode candidate with a datasheet file (state/datasheets/fsv12100v.md)
FSV_VF_5A, FSV_VF_1A = 0.485, 0.33  # typ at 5 A (table p.2); about 0.33 V at 1 A, 25 C (Fig. 4) [curve]
FSV_IFSM, FSV_VR = 220.0, 100.0     # p.1
# ---------------------------------------------------------------- freewheel diodes D1301 / D1302 = SS54, MDD, C22452 (state/datasheets/ss54.md; PROPOSED 2026-11-30, OPEN_PARTS.md section 2)
SS_VR, SS_IF, SS_IFSM, SS_T_IFSM = 40.0, 5.0, 120.0, 8.3e-3   # section 3 (p.1): VRRM, average forward current, surge (8.3 ms single half sine)
SS_VF_5A = 0.55                     # section 5 (p.1): maximum instantaneous forward voltage at 5.0 A (25 C). No other maximum
# Typical curves, MDD sheet p.2, confirmed on the rendered page 2026-11-30 (read from the curve paths of the page):
SS_VF_TYP = {0.5: 0.245, 1.0: 0.307, 2.0: 0.387, 3.0: 0.445, 3.66: 0.477, 5.0: 0.535}   # Fig. 3, SS52 to SS55 curve, V at A; no temperature printed on the figure
SS_IR_TYP = {25: 4e-6, 75: 233e-6, 100: 3.0e-3}   # Fig. 2 at 36.5 % of rated voltage (14.6 V of 40 V), A at Tj in C; at 65 % (26 V): 5 uA / 290 uA / 4.0 mA
SS_IR = (1e-3, 50e-3)               # section 5 (p.1): maximum DC reverse current at rated voltage (40 V), TA 25 C / TA 100 C. No maximum at 14.6 V or 85 C


def ss_vf_typ(i):
    """Typical SS54 forward voltage at i amps, straight line between the Fig. 3 points."""
    pts = sorted(SS_VF_TYP.items())
    for (i1, v1), (i2, v2) in zip(pts, pts[1:]):
        if i <= i2:
            return v1 + (v2 - v1) * (i - i1) / (i2 - i1)
    return pts[-1][1]


ss_ir_85 = SS_IR_TYP[75] * (SS_IR_TYP[100] / SS_IR_TYP[75]) ** ((85 - 75) / 25)   # [calc] log interpolation between the 75 and 100 C curves
SS_TJ, SS_RTH = 125.0, 60.0         # section 3 (p.1): junction -55 to +125 C; section 5: 60 C/W junction to ambient on 5 x 5 cm copper pads, typical


def e96(x):
    vals = sorted({round(10 ** (i / 96), 2) for i in range(96)})
    dec = 10 ** math.floor(math.log10(x))
    return min((v * d for d in (dec / 10, dec, dec * 10) for v in vals), key=lambda c: abs(c - x))


def kfmt(r):
    return f"{r/1e3:.4g} k" if r >= 1e3 else f"{r:.4g} ohm"


def ilim(r, acc=ILIM_ACC[0]):
    typ = K_ILIM / (r / 1e3)
    return K_ILIM / (r * (1 + RTOL) / 1e3) * (1 - acc), typ, K_ILIM / (r * (1 - RTOL) / 1e3) * (1 + acc)


def e96_floor(x):
    """Largest E96 value not above x."""
    vals = sorted({round(10 ** (i / 96), 2) for i in range(96)})
    dec = 10 ** math.floor(math.log10(x))
    return max(v * d for d in (dec / 10, dec) for v in vals if v * d <= x * (1 + 1e-9))


P("# B13 spare 12 V outputs: TPS16630 current limit, current monitor, fault latch, inductive turn-off, dissipation\n")
P("Generated by `state/calcs/spares.py`. Requirements: PWR-025, PRT-017, PRT-005, SNS-009, MCU-008. Status: PROPOSED for Gate 1. Nothing here is approved.\n")
P("Sources: `state/intent/B13_spares.yaml` (read-only; component values as drawn), `state/datasheets/tps1663.md`, `rp2350b.md` (3.1) and `rp2350a.md` (section 5), "
  "`tlv8802.md` (with `refs/datasheets/txt/tlv8802.txt` p.4 to p.6, p.11 to p.13, p.17), `fsv12100v.md`, `calcs/always_on.md`, `PHASE1_FINDINGS.md` F-28, F-36, F-40, `CRITIC/2026-11-29_intent_revision.md` M7. Page numbers are in the script comments and repeated where a figure decides something. "
  "[calc] = arithmetic here, [curve] = read by eye from a figure in the datasheet file, ASSUMED = not in any repo file.\n")
CHANGES_AT = len(out)
P(f"Where the {I_TARGET} A comes from: the connector table in `DECISIONS.md` (\"Spares x2 ... 20 AWG, 3.4 A vs 5.6 A\") and `B13_spares.yaml` item 2 (\"target about 3.4 A\"). "
  "**`SPEC.md` gives no current figure for the spare outputs** (its only 3.4 A is the old A pack's charge limit), so which of \"carry\", \"typical\" or \"never exceed\" is meant is open (concern 1).\n")

# ---------------------------------------------------------------- 1. current limit
P("## 1. Current-limit resistor (PWR-025, PRT-017)\n")
P(f"I(OL) = 18 / R(ILIM), A and kohm (`tps1663.md`, p.20 eq.6); R(ILIM) allowed {R_ILIM_RANGE[0]/1e3:.0f} k to {R_ILIM_RANGE[1]/1e3:.0f} k (p.7). "
  "Accuracy rows (p.8): +/-8 % at 2 A (9 k), +/-7 % at 4.5 A (4.02 k). **There is no row between 2 A and 4.5 A**; +/-8 % is used here (ASSUMED, the worse neighbour), plus a 1 % resistor.\n")
r_never = e96(K_ILIM * (1 + ILIM_ACC[0]) / (I_TARGET * (1 - RTOL)) * 1e3)
while ilim(r_never)[2] > I_TARGET:
    r_never = e96(r_never * 1.02)
r_carry = e96(K_ILIM * (1 - ILIM_ACC[0]) / (I_TARGET * (1 + RTOL)) * 1e3)
while ilim(r_carry)[0] < I_TARGET:
    r_carry = e96(r_carry / 1.02)
P(f"| R(ILIM), 1 % | Limit min / typ / max (A) | with +/-7 % instead (A) | Fast trip, 2 x typ (A) | Reading of \"{I_TARGET} A\" it satisfies |\n|---|---|---|---|---|")
lim = {}
for r, why in ((r_never, f"the limit never exceeds {I_TARGET} A"), (R_ILIM, "as drawn: typical limit about 3.4 A"), (r_carry, f"a {I_TARGET} A load is always carried")):
    a, b = ilim(r), ilim(r, ILIM_ACC[1])
    lim[r] = a
    P(f"| {kfmt(r)}{' (as drawn)' if r == R_ILIM else ''} | {a[0]:.2f} / {a[1]:.2f} / {a[2]:.2f} | {b[0]:.2f} / {b[1]:.2f} / {b[2]:.2f} | {2*a[1]:.1f} | {why} |")
L0 = lim[R_ILIM]
P("")
P(f"- **As drawn (5.36 k): {L0[0]:.2f} / {L0[1]:.2f} / {L0[2]:.2f} A.** The typical value is {(1-L0[1]/I_TARGET)*100:.1f} % under {I_TARGET} A. "
  f"**A steady {I_TARGET} A load is not guaranteed to be carried**: a low-tolerance part limits at {L0[0]:.2f} A, holds that for {T_CL[0]*1e3:.0f} to {T_CL[2]*1e3:.0f} ms and latches off (section 5). "
  f"What it does guarantee is 3.0 A carried ({L0[0]:.2f} A minimum) and never more than {L0[2]:.2f} A.")
P(f"- If {I_TARGET} A must be carried: {kfmt(r_carry)} ({lim[r_carry][0]:.2f} / {lim[r_carry][1]:.2f} / {lim[r_carry][2]:.2f} A); the wire, header and bus fusing are then sized for {lim[r_carry][2]:.2f} A. "
  f"If {I_TARGET} A must never be exceeded: {kfmt(r_never)} ({lim[r_never][0]:.2f} / {lim[r_never][1]:.2f} / {lim[r_never][2]:.2f} A), which only guarantees a {lim[r_never][0]:.1f} A load.")
P(f"- Connector check against `DECISIONS.md` (Micro-Fit 2-circuit, 20 AWG, 5.6 A): the highest limit as drawn, {L0[2]:.2f} A, is {L0[2]/5.6*100:.0f} % of 5.6 A (rule <= 80 %: pass); "
  f"with {kfmt(r_carry)} it is {lim[r_carry][2]/5.6*100:.0f} %.")
P("- ILIM open or shorted to GND turns the FET off (p.21): a missing resistor fails safe.\n")
I_MAX = L0[2]

# ---------------------------------------------------------------- 2. IMON as drawn
P("## 2. Current monitor as now drawn: R(IMON), the follower's input range (SNS-009; CRITIC M7 a)\n")
P("Circuit in `B13_spares.yaml` (per output; channel A = output 1, channel B = output 2 of U1303):\n")
P("```")
P(f" TPS16630 IMON --+--[R1303 {kfmt(R_IN)}]--+-- +IN  U1303 (TLV8802, V+ = +3V3_AON)  OUT --+--[R1305 {kfmt(R_OUT)}]-- SPn_IMON (ADC pad GPIO46 / 47)")
P(f"                 |                 |            -IN <------------------------------+")
P(f"          [R1302 {kfmt(R_IMON)}]     [C1303 {C_FILT*1e9:.0f} nF]")
P(f"                 |                 |")
P(f"                GND               GND          no clamp diodes; no capacitor at the ADC pad")
P("```\n")
P(f"V(IMON) = I(OUT) x GAIN x R(IMON) (`tps1663.md`, p.24 eq.9). GAIN {GAIN_HI[0]*1e6:.2f} / {GAIN_HI[1]*1e6:.1f} / {GAIN_HI[2]*1e6:.2f} uA/A from 2 to 6 A (+/-6 %), "
  f"{GAIN_LO[0]*1e6:.2f} / {GAIN_LO[1]*1e6:.1f} / {GAIN_LO[2]*1e6:.2f} uA/A from 0.6 to 2 A (+/-8 %), **not specified below 0.6 A** (p.9, p.12). "
  f"Pin: usable to {IMON_USABLE:.0f} V (p.24), internal clamp about {IMON_CLAMP:.0f} V (block diagram, p.16), abs max {IMON_ABS} V, R(IMON) >= 1 k (p.7), no capacitor on the pin (p.25): "
  f"the {C_FILT*1e9:.0f} nF sits behind R1303. Scale with {kfmt(R_IMON)}: **{GAIN_HI[1]*R_IMON:.3f} V/A typical**.\n")
VCM_LO, VCM_CALC, VCM_HI = V3[0] - OPA_VCM_HEADROOM, V3_CALC[0] - OPA_VCM_HEADROOM, V3[2] - OPA_VCM_HEADROOM
P(f"**Follower input range.** The TLV8802's common-mode range runs from V- to V+ - {OPA_VCM_HEADROOM} V. Evidence: the range row is given at VS = 5 V only (0 to 4.1 V, p.5); the text gives \"(V-) to (V+) - 0.9 V\" with no supply condition (p.12, 7.4.1); "
  f"the offset maximum (+/-{OPA_VOS*1e3:.1f} mV) is specified at VS = 1.8, 3.3 and 5 V with VCM = (V+) - 0.9 V (p.5, rendered); and Fig. 4 (p.6, rendered) shows the typical offset at VS = 3.3 V flat from 0 to 2.4 V at -40, 25 and 125 C, where the plot ends [curve]. "
  f"So V+ - 0.9 V at 3.3 V rests on one specified point and a typical curve. Supply used: {V3[0]} to {V3[2]} V (the RP2350's own minimum and the block files' maximum); `calcs/always_on.md` calculates the rail at {V3_CALC[0]} to {V3_CALC[1]} V. "
  f"Upper end of the range: **{VCM_LO:.3f} V at {V3[0]} V**, {VCM_CALC:.2f} V at {V3_CALC[0]} V, {VCM_HI:.2f} V at {V3[2]} V [calc]. Above it the output does not reverse (\"No Output Reversals\", p.1, p.12): the reading is wrong, not inverted, and nothing is damaged.\n")
L0c = ilim(R_ILIM)
r_carry_s2 = r_carry
Lc = ilim(r_carry_s2)
v_fs = L0c[2] * GAIN_HI[2] * R_IMON * (1 + RTOL)
v_fs_carry = Lc[2] * GAIN_HI[2] * R_IMON * (1 + RTOL)
tau_in = (R_IMON + R_IN) * C_FILT          # IMON is a current source: the capacitor charges through R(IMON) + R1303
v_fast_eq = 2 * L0c[2] * GAIN_HI[2] * R_IMON * (1 + RTOL)
dv_fast = (IMON_CLAMP - v_fs) * T_FAST[2] / (R_IN * C_FILT)     # pin at its 5 V clamp for the fast-trip time, capacitor behind R1303 only
P(f"| Case | V(IMON) at the pin, min / typ / max (V) | At the follower input | Against {VCM_LO:.3f} V (rail {V3[0]} V) | Against {VCM_CALC:.2f} V (rail {V3_CALC[0]} V) | Result |\n|---|---|---|---|---|---|")
rows2 = [("0.6 A", 0.6, GAIN_LO), ("1 A", 1.0, GAIN_LO), ("3.0 A", 3.0, GAIN_HI), (f"{I_TARGET} A", I_TARGET, GAIN_HI),
         (f"**current limit, highest value {L0c[2]:.2f} A** (R(ILIM) {kfmt(R_ILIM)}; held up to {T_CL[2]*1e3:.0f} ms, {T_CL[2]/tau_in:.0f} x the input filter)", L0c[2], GAIN_HI),
         (f"current limit if R(ILIM) becomes {kfmt(r_carry_s2)} (open decision, section 1): {Lc[2]:.2f} A", Lc[2], GAIN_HI)]
for name, i, g in rows2:
    v = (i * g[0] * R_IMON * (1 - RTOL), i * g[1] * R_IMON, i * g[2] * R_IMON * (1 + RTOL))
    m1, m2 = VCM_LO - v[2], VCM_CALC - v[2]
    P(f"| {name} | {v[0]:.2f} / {v[1]:.2f} / {v[2]:.2f} | same (settled) | {'inside by ' + f'{m1*1e3:.0f} mV ({m1/VCM_LO*100:.1f} %)' if m1 > 0 else '**OUTSIDE by ' + f'{-m1*1e3:.0f} mV**'} | "
      f"{'inside by ' + f'{m2*1e3:.0f} mV' if m2 > 0 else '**OUTSIDE by ' + f'{-m2*1e3:.0f} mV**'} | {'reading valid' if m1 > 0 else 'reading not valid while it lasts; no damage'} |")
P(f"| fast trip, 2 x I(OL) = {2*L0c[1]:.1f} A typ, up to {2*L0c[2]:.1f} A, for {T_FAST[1]*1e6:.1f} us typ / {T_FAST[2]*1e6:.1f} us max (p.8, p.10) | equation gives {v_fast_eq:.1f} V: the pin goes to its {IMON_CLAMP:.0f} V clamp | "
  f"moves by at most ({IMON_CLAMP:.0f} - {v_fs:.2f}) V x {T_FAST[2]*1e6:.1f} us / ({kfmt(R_IN)} x {C_FILT*1e9:.0f} nF) = {dv_fast*1e3:.0f} mV [calc] | not reached by the pulse | not reached | filtered out; FLT reports the event |")
i_clamp_fault = (IMON_CLAMP - V3[0] - 0.0) / R_IN
P(f"| short circuit, {I_SCP:.0f} A typ level, about 1 us (p.8, p.10) | pin at its clamp | under {(IMON_CLAMP)*1e-6/(R_IN*C_FILT)*1e3:.1f} mV | not reached | not reached | filtered out |")
P(f"| failed eFuse or open R1302 holding IMON at its {IMON_CLAMP:.0f} V clamp | {IMON_CLAMP:.0f} | held at V+ + one diode by the op-amp's input clamp; ({IMON_CLAMP:.0f} - {V3[0]}) V / {kfmt(R_IN)} = {i_clamp_fault*1e3:.2f} mA at most into +3V3_AON | **outside** | **outside** | "
  f"reading saturates near the rail; clamp current under the {OPA_IN_CLAMP_GUIDE*1e3:.0f} mA guidance (p.17) and the {OPA_IN_ABS*1e3:.0f} mA abs max (p.4) |")
P("")
m_fs = VCM_LO - v_fs
P(f"- **Full scale as drawn ({kfmt(R_IMON)}): {v_fs:.3f} V worst case in current limit, {m_fs*1e3:.0f} mV ({m_fs/VCM_LO*100:.1f} %) inside the range at a {V3[0]} V rail**, {(VCM_CALC - v_fs)*1e3:.0f} mV inside at the calculated rail minimum. "
  f"The critic's 45 mV [calc] is confirmed. It is inside, but by less than the evidence for the range at 3.3 V supports (one specified point and a typical curve), and the {L0c[2]:.2f} A itself uses an interpolated limit accuracy (section 1).")
P(f"- **If the open R(ILIM) decision goes to {kfmt(r_carry_s2)} ({I_TARGET} A always carried), {kfmt(R_IMON)} is not enough: {v_fs_carry:.2f} V in current limit, {(v_fs_carry - VCM_LO)*1e3:.0f} mV outside the range.**")
MARG = 0.10
r_rec = e96_floor((1 - MARG) * VCM_LO / (L0c[2] * GAIN_HI[2] * (1 + RTOL)))
r_rec_carry = e96_floor((1 - MARG) * VCM_LO / (Lc[2] * GAIN_HI[2] * (1 + RTOL)))
P(f"- **Is a lower R(IMON) needed? Not to be inside on paper; yes to have margin.** Rule used here: full scale in current limit at most {(1-MARG)*100:.0f} % of the range at the {V3[0]} V rail (ASSUMED rule; the datasheet gives no margin figure).\n")
P(f"| R(IMON), 1 % (E96) | For R(ILIM) | Full scale in current limit, worst (V) | Margin to {VCM_LO:.3f} V | Scale (V/A typ) | V at {I_TARGET} A typ | Op-amp offset as current | 1 LSB / 9 effective bits (mA) |\n|---|---|---|---|---|---|---|---|")
for r, lset, tag in ((R_IMON, L0c, f"{kfmt(R_ILIM)} (as drawn)"), (r_rec, L0c, f"{kfmt(R_ILIM)}: **recommended**"), (R_IMON, Lc, f"{kfmt(r_carry_s2)}"), (r_rec_carry, Lc, f"{kfmt(r_carry_s2)}: recommended if that limit is chosen")):
    vfs_ = lset[2] * GAIN_HI[2] * r * (1 + RTOL)
    sc = GAIN_HI[1] * r
    P(f"| {kfmt(r)}{' (as drawn)' if r == R_IMON else ''} | {tag} | {vfs_:.3f} | {'%.0f mV (%.1f %%)' % ((VCM_LO - vfs_)*1e3, (VCM_LO - vfs_)/VCM_LO*100) if vfs_ < VCM_LO else '**outside by %.0f mV**' % ((vfs_ - VCM_LO)*1e3)} | "
      f"{sc:.3f} | {I_TARGET*sc:.2f} | +/-{OPA_VOS/sc*1e3:.1f} mA | {3.3/2**ADC_BITS/sc*1e3:.1f} / {3.3/2**ADC_ENOB/sc*1e3:.0f} |")
P("")
P(f"- The cost of {kfmt(r_rec)} against {kfmt(R_IMON)} is {(1 - r_rec/R_IMON)*100:.0f} % of signal: the offset term grows from +/-{OPA_VOS/(GAIN_HI[1]*R_IMON)*1e3:.1f} to +/-{OPA_VOS/(GAIN_HI[1]*r_rec)*1e3:.1f} mA. Nothing else changes; the input filter becomes {(r_rec + R_IN)*C_FILT*1e3:.1f} ms.")
P(f"- ADC side: the follower output cannot exceed its own rail, which is the ADC's IOVDD (same net, +3V3_AON), so the pad limit (\"must not exceed IOVDD\", `rp2350b.md` 3.1, DS p.402, p.966) holds in every case of the table.\n")

# ---------------------------------------------------------------- 3. follower into the ADC
P("## 3. The follower into the ADC: static error, settling, supply cases (CRITIC M7 b, c; F-28)\n")
P(f"Record of what this replaced: before F-36 the IMON resistor ({kfmt(R_IMON_PRE)}) fed the ADC through {kfmt(R_SER_PRE)}, and the reading could be up to "
  f"{(R_IMON_PRE+R_SER_PRE)/(R_IMON_PRE+R_SER_PRE+ADC_RIN_MIN)*100:.1f} % low against the ADC's 100 k minimum input impedance (DS p.1339), by an unknown amount (F-28). The follower removes that term from R(IMON).\n")
P("### 3.1 Static error of the chain as drawn\n")
scale = GAIN_HI[1] * R_IMON
v34 = I_TARGET * scale
e_adc = R_OUT / (R_OUT + ADC_RIN_MIN)
e_cmrr = v_fs / 10 ** (OPA_CMRR_DB / 20)
P(f"| Term | Size | As current at {scale:.3f} V/A | At {I_TARGET} A ({v34:.2f} V typ) | Basis |\n|---|---|---|---|---|")
P(f"| R1305 {kfmt(R_OUT)} into the ADC input, if that is a resistance of 100 k (the datasheet minimum) | 0 to -{e_adc*100:.2f} % of reading | 0 to -{e_adc*I_TARGET*1e3:.0f} mA at {I_TARGET} A | 0 to -{e_adc*100:.2f} % | DS p.1339 \"100 k min\"; the true value is unknown between that and much higher (section 3.2) |")
P(f"| Op-amp offset | +/-{OPA_VOS*1e3:.1f} mV | +/-{OPA_VOS/scale*1e3:.1f} mA | +/-{OPA_VOS/v34*100:.2f} % | `tlv8802.md` section 5 (p.5), max at 3.3 V; drift 1 uV/C typ |")
P(f"| Common-mode rejection over 0 to {v_fs:.2f} V | {e_cmrr*1e3:.2f} mV | {e_cmrr/scale*1e3:.1f} mA | {e_cmrr/v34*100:.3f} % | {OPA_CMRR_DB:.0f} dB min (p.5, stated at 5 V) |")
P(f"| Input bias current through R1302 + R1303 ({(R_IMON+R_IN)/1e3:.0f} k) | {OPA_IB_85*(R_IMON+R_IN)*1e6:.2f} uV at 85 C | {OPA_IB_85/GAIN_HI[1]*1e6:.1f} uA | nil | about 20 pA at 85 C, Fig. 6 (p.6) [curve]; no maximum given |")
P(f"| Output cannot reach 0 V | up to {OPA_VOL*1e3:.0f} mV (+ offset {OPA_VOS*1e3:.1f} mV) | reads up to {(OPA_VOL+OPA_VOS)/scale*1e3:.0f} mA with the output off | only near zero | swing from the negative rail {OPA_VOL*1e3:.0f} mV max, given at VS = 1.8 V with 100 k (p.5) |")
P(f"| R1302 tolerance | +/-{RTOL*100:.0f} % | | +/-{RTOL*100:.0f} % | block file |")
P(f"| eFuse gain (not part of the buffer) | +/-6 % from 2 A, +/-8 % from 0.6 A | | +/-{0.06*I_TARGET*1e3:.0f} mA | `tps1663.md` p.9 |")
P("")
stat_lo = -(e_adc + OPA_VOS / v34 + e_cmrr / v34)
stat_hi = OPA_VOS / v34 + e_cmrr / v34
P(f"- **Static worst case of the buffer chain at {I_TARGET} A: {stat_lo*100:.1f} % / +{stat_hi*100:.1f} %** (ADC loading + offset + CMRR; resistor tolerance and eFuse gain come on top). "
  f"This is where the \"-1.0 %\" in `B13_spares.yaml` comes from. It treats the op-amp as a zero-ohm source, which is right at DC only: section 3.2.\n")

P("### 3.2 Settling into the ADC's sampling capacitor through R1305\n")
tau_cl = 1 / (2 * math.pi * OPA_GBW)
frac = 1 - math.exp(-ADC_T_CONV / tau_cl)
L_eq = OPA_ZO_CURVE[2][1] / (2 * math.pi * OPA_ZO_CURVE[2][0])
P(f"- **ADC sample time used: {ADC_T_CONV*1e6:.0f} us**, the whole conversion (\"Capturing a sample takes 96 clock cycles (96 x 1/48 MHz) = 2 us per sample\", `rp2350b.md` 3.1, DS p.968). "
  "How much of the 96 cycles the sampling switch is closed is NOT FOUND; taking all of it is the most favourable assumption for settling. \"Switching AINSEL requires no settling time\" (DS p.968) is about the multiplexer, not about the source.")
P(f"- What the ADC takes: \"When sampling, the ADC places about 1pF across the input ... The effective impedance, even when sampling at 500 kS/s, is over 100 k\" (DS p.968). "
  f"From the second statement the charge per conversion is at most V x {ADC_T_CONV*1e6:.0f} us / 100 k = V x {ADC_T_CONV/ADC_RIN_MIN*1e12:.0f} pF [calc]; from the first, about V x {ADC_CS*1e12:.0f} pF. "
  "Whether the sampling capacitor starts each conversion empty, or holds the previous sample, is NOT FOUND.")
P(f"- What the op-amp can deliver in that time: closed-loop time constant of a follower = 1 / (2 pi x {OPA_GBW/1e3:.0f} kHz) = **{tau_cl*1e6:.1f} us** [calc from the gain-bandwidth, p.5]; slew {OPA_SR/1e3:.1f} V/ms x {ADC_T_CONV*1e6:.0f} us = {OPA_SR*ADC_T_CONV*1e3:.1f} mV. "
  f"In {ADC_T_CONV*1e6:.0f} us it corrects {frac*100:.0f} % of a disturbance. Its open-loop output impedance is {OPA_ZO_1K/1e3:.0f} k at 1 kHz (p.5) and about {OPA_ZO_CURVE[4][1]/1e3:.0f} k from 10 kHz up (Fig. 32, p.11 [curve]): "
  f"for anything as fast as the conversion the output is a {OPA_ZO_CURVE[4][1]/1e3:.0f} k source, and R1305's {kfmt(R_OUT)} is small beside it. "
  f"**So during a conversion the sampling charge does not come from the op-amp. It comes from the capacitance already on the node** (pad, trace, R1305 pads, op-amp output pin), through {kfmt(R_OUT)} x a few pF = nanoseconds.")
P("- The pad voltage therefore drops at the sampling instant by V x Cs / (Cs + Cn), Cn being that node capacitance, and has recovered by only "
  f"{frac*100:.0f} % when the conversion ends. Cn is NOT FOUND (no pad capacitance in `rp2350b.md`, no layout); with no capacitor fitted it can only be a few pF.\n")
P(f"| Node capacitance Cn | Cs = {ADC_CS*1e12:.0f} pF (\"about 1 pF\") | Cs = {ADC_T_CONV/ADC_RIN_MIN*1e12:.0f} pF (the \"over 100 k\" bound) | Note |\n|---|---|---|---|")
cs_hi = ADC_T_CONV / ADC_RIN_MIN
def dip(cs, cn):
    return cs / (cs + cn) * (1 - frac)
for cn in CN_ASSUMED:
    P(f"| {cn*1e12:.0f} pF (ASSUMED, no capacitor fitted: as drawn) | -{dip(ADC_CS, cn)*100:.1f} % | -{dip(cs_hi, cn)*100:.0f} % | sampling capacitor empty at the start of the conversion |")
for cn in (CN_ASSUMED[0], CN_ASSUMED[2]):
    P(f"| {(cn + C_PAD_REC)*1e12:.0f} pF ({C_PAD_REC*1e12:.0f} pF C0G fitted at the pad + {cn*1e12:.0f} pF ASSUMED stray) | -{dip(ADC_CS, cn + C_PAD_REC)*100:.1f} % | -{dip(cs_hi, cn + C_PAD_REC)*100:.0f} % | total {'inside' if cn + C_PAD_REC <= OPA_CL_MAX else 'OVER'} the op-amp's {OPA_CL_MAX*1e12:.0f} pF limit (p.13) |")
P("")
d_lo, d_hi = dip(ADC_CS, CN_ASSUMED[2]), dip(ADC_CS, CN_ASSUMED[0])
d_rec = dip(ADC_CS, CN_ASSUMED[0] + C_PAD_REC)
P(f"- **As drawn the reading can be a further {d_lo*100:.0f} to {d_hi*100:.0f} % low** on the datasheet's own \"about 1 pF\" (and far more on its \"over 100 k\" bound), if the sampling capacitor starts each conversion empty. "
  "If it keeps the previous sample of the same channel the error is nil. The repo cannot decide between the two: **the critic's M7 (b) stands, the \"-1.0 %\" is the DC figure only.** "
  "The error is proportional to the reading (a gain error) when the capacitor always starts from the same state, so it could be calibrated per board, but not if it depends on which channel was converted before.")
P(f"- Between conversions the op-amp restores the node in about 5 time constants = {5*tau_cl*1e3:.2f} ms [calc]. Firmware rule either way: one conversion of each IMON channel at a time, at least 1 ms apart "
  f"({1e-3/tau_cl:.0f} time constants), never back-to-back at {ADC_FS/1e3:.0f} kS/s. Averaging does not remove this error; it is not noise.")
r_damp_100n, r_damp_10n = math.sqrt(L_eq / 100e-9), math.sqrt(L_eq / 10e-9)
P(f"- **Why not simply put the 100 nF back at the pad:** the TLV8802 needs an isolation resistor for loads over {OPA_CL_MAX*1e12:.0f} pF, \"the recommended value for RISO is 30-50 k\" (p.13). "
  f"Its output impedance rises with frequency (about {OPA_ZO_CURVE[1][1]/1e3:.0f} k at {OPA_ZO_CURVE[1][0]} Hz, {OPA_ZO_CURVE[2][1]/1e3:.0f} k at {OPA_ZO_CURVE[2][0]} Hz, {OPA_ZO_CURVE[3][1]/1e3:.0f} k at {OPA_ZO_CURVE[3][0]/1e3:.1f} kHz, Fig. 32 [curve]), "
  f"i.e. it looks like about {L_eq:.0f} H [calc]; with a capacitor that resonates, and the series resistance needed to damp it is about sqrt(L / C) = {r_damp_100n/1e3:.0f} k for 100 nF, {r_damp_10n/1e3:.0f} k for 10 nF [calc], which is TI's 30 to 50 k. "
  f"A reservoir capacitor behind {kfmt(R_OUT)} is therefore not supported by the datasheet, and behind 33 k the static error against a 100 k input would be {33e3/(33e3+ADC_RIN_MIN)*100:.0f} %: the problem the follower was added to remove.")
P(f"- **Recommended: keep R1305 / R1315 at {kfmt(R_OUT)} and add {C_PAD_REC*1e12:.0f} pF C0G from each ADC pin to GND** (new parts). With the strays that stays inside the op-amp's {OPA_CL_MAX*1e12:.0f} pF limit, "
  f"and the sampling dip falls to {dip(ADC_CS, CN_ASSUMED[2] + C_PAD_REC)*100:.1f} to {d_rec*100:.1f} % for a 1 pF sampling capacitor. It is a bound for the datasheet's \"about 1 pF\"; against the \"over 100 k\" figure nothing short of a different buffer gives a bound. "
  "Alternative if the bench shows the ADC's static input current is small: 33 k + 10 nF at the pad (dip under 0.2 % even at 20 pF) and sampling at 1 kS/s or slower. The same finding applies to the B4 port-voltage follower, which is the same circuit (`calcs/port_switch.md` section 8).")
P("- Bench check that settles it: a steady 3 A load, read IMON with a DMM at the op-amp output and with the ADC; repeat with the other channel at 0 A and at 3 A, and with the conversions 1 ms and 2 us apart.\n")

P("### 3.3 Supply cases: what the ADC pad sees\n")
i_mon_max = L0c[2] * GAIN_HI[2]
i_d_norm = i_mon_max * R_IMON / (R_IMON + R_IN)          # diode drop taken as zero: upper bound
i_d_fault = IMON_CLAMP / R_IN
P("| Case | Follower input | Follower output / ADC pad | Limit | Verdict |\n|---|---|---|---|---|")
P(f"| Both up (normal) | 0 to {v_fs:.2f} V | follows; at most V+ - 3.5 mV typ (p.5) | IOVDD (same rail) | inside |")
P(f"| **Op-amp rail (+3V3_AON) dead, 12 V bus (VLOAD) up, output loaded** | IMON is a current source of up to {i_mon_max*1e6:.0f} uA; it divides between R1302 and R1303 + the op-amp's input diode into the dead rail: "
  f"at most {i_mon_max*1e6:.0f} uA x {R_IMON/1e3:.0f} / {(R_IMON+R_IN)/1e3:.0f} = {i_d_norm*1e6:.0f} uA per channel [calc, diode drop taken as 0] | **NOT FOUND**: the output state with V+ at 0 V is not specified (`tlv8802.md` section 12). "
  f"Bound: the only current that can reach the op-amp is that {i_d_norm*1e6:.0f} uA, and it enters the rail that is also IOVDD | pad abs max IOVDD + {ADC_PAD_OVER} V = {ADC_PAD_OVER} V with the rail at 0 V (`rp2350a.md` section 3, DS p.1336); "
  f"input current {OPA_IN_ABS*1e3:.0f} mA abs (p.4), {OPA_IN_CLAMP_GUIDE*1e3:.0f} mA guidance (p.17) | op-amp input: inside ({i_d_norm/OPA_IN_CLAMP_GUIDE*100:.0f} % of the guidance). Pad: not provable from the datasheet; see below |")
P(f"| Same, with IMON held at its {IMON_CLAMP:.0f} V clamp (fault) | {IMON_CLAMP:.0f} V / {kfmt(R_IN)} = {i_d_fault*1e3:.2f} mA at most | as above | as above | op-amp input inside ({i_d_fault/OPA_IN_CLAMP_GUIDE*100:.0f} % of the guidance) |")
P(f"| **Op-amp rail up, 12 V bus off** (load disconnect open or eFuse unpowered) | 0 V through R1302 (the op-amp input takes about 100 fA, p.5: nothing flows into the unpowered eFuse's IMON pin); 0 V is inside the range (it includes V-, p.5, p.12) | "
  f"0 V to {OPA_VOL*1e3:.0f} mV (swing from the negative rail, p.5) + offset: reads 0 to {(OPA_VOL+OPA_VOS)/scale*1e3:.0f} mA | IOVDD | inside; firmware treats readings under about {(OPA_VOL+OPA_VOS)/scale*1e3:.0f} mA as zero (the critic's 26 mA is confirmed) |")
P(f"| Both down | 0 V | 0 V | {ADC_PAD_OVER} V | inside |")
P("")
P("- **Rail dead with the bus up is not a standing state on this board.** VLOAD exists only while LOAD_EN is high, and LOAD_EN is driven by the MCU or by the force-on jumper JP601, both fed from +3V3_AON, with R601 pulling it low (`B03_hub.yaml` nets LOAD_EN, HUB_FORCE, +3V3_AON). "
  "If +3V3_AON fails, LOAD_EN falls with it, U601 opens and IMON goes to 0 V. The case lasts for the collapse of the rail only. That argument, not a datasheet figure, is what covers the ADC pad.")
P("- During that collapse the op-amp output cannot be driven above its own V+ by its output stage, and V+ is the ADC's IOVDD, so pad and IOVDD fall together; that is the reason the follower is on this rail (`tlv8802.md`, header). "
  f"What an unpowered TLV8802 output does with its input held high is NOT FOUND; R1305 limits anything it could pass to the pad to the {i_d_norm*1e6:.0f} uA ({i_d_fault*1e3:.2f} mA in the fault case) that enters the op-amp at all.")
P(f"- The current into the dead rail (two channels: {2*i_d_norm*1e6:.0f} uA, {2*i_d_fault*1e3:.1f} mA in a double fault) cannot back-power the MCU (about 15 mA awake, `rp2350b.md` concern 14).\n")

P("### 3.4 Worst-case reading error and recommended values\n")
sc_rec = GAIN_HI[1] * r_rec
v34r = I_TARGET * sc_rec
stat_lo_r = -(e_adc + OPA_VOS / v34r + e_cmrr / v34r)
stat_hi_r = OPA_VOS / v34r + e_cmrr / v34r
P(f"| Circuit | Static, buffer chain, at {I_TARGET} A | Sampling term (section 3.2, Cs 1 pF) | Buffer chain total | With the eFuse gain +/-6 % and R(IMON) +/-1 % | In current limit |\n|---|---|---|---|---|---|")
P(f"| As drawn: R(IMON) {kfmt(R_IMON)}, R1305 {kfmt(R_OUT)}, nothing at the pad | {stat_lo*100:.1f} / +{stat_hi*100:.1f} % | 0 to -{d_hi*100:.0f} % (Cn 5 pF ASSUMED; unknown) | **{(stat_lo - d_hi)*100:.0f} / +{stat_hi*100:.1f} %** | {(stat_lo - d_hi - 0.07)*100:.0f} / +{(stat_hi + 0.07)*100:.0f} % | valid, {m_fs*1e3:.0f} mV inside the range |")
P(f"| Recommended: R(IMON) {kfmt(r_rec)}, R1305 {kfmt(R_OUT)}, {C_PAD_REC*1e12:.0f} pF at the pad | {stat_lo_r*100:.1f} / +{stat_hi_r*100:.1f} % | 0 to -{d_rec*100:.1f} % | **{(stat_lo_r - d_rec)*100:.1f} / +{stat_hi_r*100:.1f} %** | {(stat_lo_r - d_rec - 0.07)*100:.0f} / +{(stat_hi_r + 0.07)*100:.0f} % | valid, {(VCM_LO - L0c[2]*GAIN_HI[2]*r_rec*(1+RTOL))*1e3:.0f} mV inside the range |")
P("")
P(f"- **Worst-case reading error of the buffer chain: as drawn about {(stat_lo - d_hi)*100:.0f} % / +{stat_hi*100:.1f} % at {I_TARGET} A, of which only {stat_lo*100:.1f} % is established; with the recommended values {(stat_lo_r - d_rec)*100:.1f} % / +{stat_hi_r*100:.1f} %.** "
  f"Below about {(OPA_VOL+OPA_VOS)/scale*1e3:.0f} mA the reading is not usable, and below 0.6 A the eFuse's own gain is unspecified.")
P("- **Recommended resistor values, and the changes `B13_spares.yaml` needs (not edited here):**")
P(f"  1. R1302, R1312 (R(IMON)): {kfmt(R_IMON)} -> **{kfmt(r_rec)} 1 %** ({(VCM_LO - L0c[2]*GAIN_HI[2]*r_rec*(1+RTOL))/VCM_LO*100:.0f} % range margin at a {V3[0]} V rail instead of {m_fs/VCM_LO*100:.0f} %). "
  f"If R1301 / R1311 go to {kfmt(r_carry_s2)}: **{kfmt(r_rec_carry)}** instead.")
P(f"  2. R1303, R1313 ({kfmt(R_IN)}) and C1303, C1313 ({C_FILT*1e9:.0f} nF): keep.")
P(f"  3. R1305, R1315 ({kfmt(R_OUT)}): keep. **Add {C_PAD_REC*1e12:.0f} pF C0G 0402 from SP1_IMON and from SP2_IMON to GND at the MCU pins** (two new parts, e.g. C1305 / C1315; the references are free in the block file).")
P(f"  4. Text in the block file to correct: the \"-1.0 % worst case\" notes on R1305 and in arithmetic item 3 (static only); \"V+ - 0.9 V = 2.30 V at a 3.2 V rail\" ({VCM_LO:.3f} V at {V3[0]} V); "
  "the status line and arithmetic item 1, which still say the SHDN pull-downs are 8.2 k (the component rows say 4.7 k); the C1303 role \"3 ms with R1302 + R1303\" follows R1302.")
P("  5. R1304, R1314 (4.7 k SHDN pull-downs): keep (section 5a).")
P("- Firmware: one conversion per IMON channel at a time, at least 1 ms apart; treat readings under the zero floor as zero.\n")

# ---------------------------------------------------------------- 4. input network
P("## 4. Input network: filter, what replaced the clamp diodes, leakage (F-36)\n")
P(f"- **Filter.** IMON is a current output, so C1303 charges through R1302 + R1303: ({R_IMON/1e3:.0f} k + {R_IN/1e3:.0f} k) x {C_FILT*1e9:.0f} nF = **{tau_in*1e3:.1f} ms** [calc] ({1/(2*math.pi*tau_in):.0f} Hz). "
  f"A load step is read to 1 % after {4.6*tau_in*1e3:.0f} ms. The {T_CL[0]*1e3:.0f} ms minimum current-limit window is {T_CL[0]/tau_in:.0f} time constants: the limit value is fully visible to firmware (section 5 item 6). "
  f"Seen from the IMON pin the capacitor is behind {kfmt(R_IN)}: the datasheet forbids a bypass capacitor on the pin (p.25) and gives no figure for one behind a resistor (NOT FOUND).")
P(f"- **No clamp diodes (D1303 / D1313 removed in F-36).** They sat from the ADC net to +3V3_AON, and their leakage flowed into the IMON node, where it is read as load: "
  f"1 uA / {GAIN_HI[1]*1e6:.1f} uA/A = {1e-6/GAIN_HI[1]*1e3:.0f} mA per microamp, with the output off as well [calc]; a low-leakage Schottky is about 1 uA at 85 C with no stated maximum (`pmeg10010elr.md` section 5). "
  "What does their job now: the follower's output cannot exceed its own rail, and its input is clamped by the op-amp's internal diodes with the current limited by R1303 (section 2 last row, section 3.3).")
P(f"- **Leakage that is left on the IMON node:** the op-amp input, about {OPA_IB_85*1e12:.0f} pA at 85 C (Fig. 6 [curve]) = {OPA_IB_85/GAIN_HI[1]*1e6:.1f} uA of apparent load; C1303's insulation resistance and board leakage, NOT FOUND "
  f"(every nA reads as {1e-9/GAIN_HI[1]*1e6:.0f} uA of load, so even 100 nA is under 4 mA). The node is high impedance ({(R_IMON)/1e3:.0f} k): keep it short and away from the 12 V copper (`tlv8802.md` section 9).")
P(f"- **Input diode current is the price:** {i_clamp_fault*1e3:.2f} mA at most with IMON at its clamp and the rail at {V3[0]} V, {i_d_fault*1e3:.2f} mA with the rail dead, against {OPA_IN_CLAMP_GUIDE*1e3:.0f} mA guidance and {OPA_IN_ABS*1e3:.0f} mA abs max. "
  "TI's note asks for external Schottky clamps when the input can exceed the supply (p.17); here the current limit alone is relied on, as in B4 (`tlv8802.md` concern 2).\n")
rs = R_IMON + R_IN

# ---------------------------------------------------------------- 5. fault latch
P("## 5. Fault response and how the MCU resets it (PRT-017, PRT-005)\n")
p_lim = VBUS[2] * I_MAX
P("MODE is left open on both devices (`B13_spares.yaml` nc list): latch-off mode (Table 8-1, p.26).\n")
P(f"1. Overload above I(OL): the device regulates the current at the limit ({L0[0]:.2f} to {L0[2]:.2f} A) for at most {T_CL[0]*1e3:.0f} / {T_CL[1]*1e3:.0f} / {T_CL[2]*1e3:.0f} ms (p.10), "
  f"dissipating (VIN - VOUT) x I(OL): up to {VBUS[2]} V x {I_MAX:.2f} A = {p_lim:.0f} W into a dead short, {p_lim*T_CL[2]:.1f} J if the full {T_CL[2]*1e3:.0f} ms runs [calc]. "
  f"Thermal shutdown ({TJ_TSD:.0f} C typ, p.9) can end it sooner. FLT goes low {T_FLT[0]*1e3:.2f} / {T_FLT[1]*1e3:.1f} / {T_FLT[2]*1e3:.1f} ms after limiting starts (p.10).")
P(f"2. Above 2 x I(OL) ({2*L0[1]:.1f} A typ): fast trip in {T_FAST[0]*1e6:.1f} / {T_FAST[1]*1e6:.1f} / {T_FAST[2]*1e6:.1f} us; above {I_SCP:.0f} A typ: about 1 us (p.8, p.10).")
P("3. After the limiting time the FET turns off and **stays off**. \"Latch reset by toggling SHDN or UVLO low to high or power cycling IN\" (Table 8-1, p.26); \"Cycling SHDN pin voltage resets the device that has latched off\" (pin table, p.6).")
P("4. On Dome A, UVLO is tied to IN, so the only reset the MCU has is **SPn_EN low, then high**. The minimum low time is not given (NOT FOUND); the shutdown entry delay is "
  f"{T_SD[2]*1e6:.1f} us max (p.10). Firmware rule proposed: hold low >= 10 ms (ASSUMED, about 10,000 x the entry delay), then high; the output returns with the dVdT ramp (6.7 ms at 14.6 V with 22 nF, `tps1663.md` section 8).")
P(f"5. Retry policy belongs to firmware, since the hardware will not retry: each retry into a persisting short costs up to {p_lim*T_CL[2]:.1f} J in the package. "
  "Proposed: at most 3 retries, 10 s apart, then leave off and report. A blank or hung MCU leaves a latched output off, and the SHDN pull-down (R1304 / R1314) keeps it off: the safe direction (MCU-008).")
P("6. **Which output tripped:** SP_FLT_N is one wire-ORed line for both devices. During the limiting window the faulted channel's IMON reads the limit "
  f"(about {I_MAX*GAIN_HI[1]*R_IMON:.1f} V with {kfmt(R_IMON)}) for at least {T_CL[0]*1e3:.0f} ms, long against the {rs*C_FILT*1e3:.1f} ms input filter, so firmware that samples both IMON channels on the FLT edge can tell. "
  "A fast trip (step 2) leaves no such window. Whether FLT stays low while a device is latched, and whether SHDN low releases it, is not recorded in `tps1663.md` (NOT FOUND): "
  "the fallback of toggling one enable at a time and watching FLT has to be tried on the bench before firmware relies on it.")
P("7. MCU brown-out (PRT-005): the eFuse limits the fault current to the values above within microseconds, and the MCU rail is behind its own OR diode; the bus-side transient is in `calcs/battery_side.md`, not here.\n")

# ---------------------------------------------------------------- 5a. SHDN pull-down
P("## 5a. SHDN pull-down R1304 / R1314: OFF with a blank MCU (MCU-008, PWR-025)\n")
P(f"The pin floats ON: internal {SHDN_RPU/1e3:.0f} k to 2.7 V, open-circuit voltage up to {SHDN_VOC_MAX} V, sourcing up to {SHDN_ISRC*1e6:.0f} uA at 0 V (`tps1663.md`, p.9, p.16, p.25). "
  f"OFF needs the pin below {SHDN_OFF} V; ON needs {SHDN_ON:.0f} V or more (p.9, p.25). As drawn in `B13_spares.yaml` since F-40: **{kfmt(R_SHDN_PD)}** to GND at the pin (10 k at first, 8.2 k in F-39).\n")
P(f"| Pull-down | Pin voltage, device sourcing {SHDN_ISRC*1e6:.0f} uA | Resistor model ({SHDN_VOC_MAX} V behind {SHDN_RPU/1e3:.0f} k) | Largest value that holds OFF | If the RP2350 E9 leak (120 uA typ) also flowed | Against {SHDN_OFF} V | Leak it can carry before {SHDN_OFF} V | Current when driven ON at {V3_AON_MAX} V |\n|---|---|---|---|---|---|---|---|")
for r in R_SHDN_PD_OLD + (R_SHDN_PD,):
    v9 = (SHDN_ISRC + E9_LEAK) * r
    P(f"| {kfmt(r)}{' (as drawn, F-40)' if r == R_SHDN_PD else ' (F-39)' if r == 8.2e3 else ' (before F-39)'} | {SHDN_ISRC*r:.3f} V | {SHDN_VOC_MAX*r/(SHDN_RPU+r):.3f} V | "
      f"{SHDN_OFF/SHDN_ISRC/1e3:.0f} k | {v9:.2f} V | {'under by ' + f'{SHDN_OFF-v9:.2f} V' if v9 < SHDN_OFF else '**OVER by ' + f'{v9-SHDN_OFF:.2f} V**'} | "
      f"{(SHDN_OFF/r - SHDN_ISRC)*1e6:.0f} uA ({(SHDN_OFF/r - SHDN_ISRC)/E9_LEAK:.2f} x typ) | {V3_AON_MAX/r*1e3:.2f} mA |")
P("")
v9 = (SHDN_ISRC + E9_LEAK) * R_SHDN_PD
P(f"- **Without the erratum leak, {kfmt(R_SHDN_PD)} holds OFF with a margin of {SHDN_OFF/(SHDN_ISRC*R_SHDN_PD):.0f} x** ({SHDN_ISRC*R_SHDN_PD*1e3:.0f} mV against {SHDN_OFF} V). "
  "A blank MCU and an MCU in reset are in this row: the pad's input enable is clear after reset, so the leak is absent (`rp2350a.md` 6a, DS p.1359).")
P(f"- **With the erratum's 120 uA flowing as well: {v9:.2f} V, {SHDN_OFF-v9:.2f} V under the {SHDN_OFF} V OFF level** ({(SHDN_ISRC + E9_LEAK) * R_SHDN_PD * 1.01:.2f} V with the resistor at +1 %). "
  f"With 8.2 k it was {(SHDN_ISRC + E9_LEAK) * 8.2e3:.2f} V, over. The pull-down holds OFF up to a leak of {(SHDN_OFF/R_SHDN_PD - SHDN_ISRC)*1e6:.0f} uA, {(SHDN_OFF/R_SHDN_PD - SHDN_ISRC)/E9_LEAK:.2f} x the typical figure; the erratum gives no maximum "
  "and no pad voltage (it says 8.2 k or less \"will overcome\" the leak, which exists only while the pad is between VIL and VIH with its input buffer on). "
  f"This is still the enable with the least margin of those that pass: its OFF level ({SHDN_OFF} V) equals the pad's VIL. Bench check on an A2 part is still owed (F-40).")
P(f"- ON level: the MCU's VOH is {MCU_VOH_MIN} V minimum (`rp2350a.md` section 5, as used in `pi_rail.md` section 7), above the {SHDN_ON:.0f} V the pin needs, with nothing in series: no divider is formed by the pull-down. "
  f"{V3_AON_MAX} V is under the pin's {SHDN_REC_MAX:.0f} V recommended maximum.")
P(f"- Cost: {V3_AON_MAX/R_SHDN_PD*1e3:.2f} mA per output from the always-on rail while that output is ON ({3.3/R_SHDN_PD*1e3:.2f} mA at 3.3 V; it was {V3_AON_MAX/8.2e3*1e3:.2f} mA with 8.2 k, {V3_AON_MAX/10e3*1e3:.2f} mA with 10 k). "
  "Nothing when OFF: in the idle state SPn_EN rests low (`calcs/idle_budget.md`, section \"Enable pull-downs\").\n")

# ---------------------------------------------------------------- 6. inductive turn-off
P("## 6. Inductive load turn-off: what the freewheel diode takes (PRT-017)\n")
vf = FSV_VF_1A + (FSV_VF_5A - FSV_VF_1A) * (I_MAX - 1) / 4
P("OUT may not go below -0.3 V and has no pulse allowance (p.7); TI asks for a Schottky from OUT to GND close to the pins for inductive loads (p.31, p.32). "
  "**D1301 / D1302 = SS54 (MDD, C22452, SMA; `ss54.md`), PROPOSED 2026-11-30 in `B13_spares.yaml`: checked in section 6.1.** The energy and time figures below are unchanged.\n")
P(f"**Assumed load (nothing in the SPEC defines one): an inductance L carrying the highest limit current, {I_MAX:.2f} A, when the switch opens.** Energy = L x I^2 / 2. "
  "Upper bound for the diode: all of it, i.e. a load with no resistance of its own; a real load burns most of it in its own winding. "
  f"Decay time with only the diode drop opposing it: L x I / VF, with VF about {vf:.2f} V at {I_MAX:.2f} A (interpolated between the FSV12100V's 0.33 V at 1 A [curve] and 0.485 V at 5 A typ, `fsv12100v.md`).\n")
P("| Assumed load inductance | Example | Stored energy (mJ) | Decay time, diode only (ms) | Mean diode power during the decay (W) |\n|---|---|---|---|---|")
for L, ex in ((2e-6, "2 m of harness alone, about 1 uH/m (ASSUMED)"), (1e-3, "small fan or pump motor (ASSUMED)"), (5e-3, "**design case: solenoid or relay bank (ASSUMED)**"), (20e-3, "large solenoid (ASSUMED)")):
    e = 0.5 * L * I_MAX ** 2
    P(f"| {L*1e3:g} mH | {ex} | {e*1e3:.3g} | {L*I_MAX/vf*1e3:.3g} | {vf*I_MAX/2:.2f} |")
e_des = 0.5 * 5e-3 * I_MAX ** 2
e_scp = 0.5 * 2e-6 * I_SCP ** 2
P("")
P(f"- **Design case: 5 mH at {I_MAX:.2f} A = {e_des*1e3:.0f} mJ, a current pulse starting at {I_MAX:.2f} A and decaying over up to {5e-3*I_MAX/vf*1e3:.0f} ms.** "
  f"A hard short through 2 m of harness opened at the {I_SCP:.0f} A level stores {e_scp*1e3:.1f} mJ [calc].")
P(f"- Diode requirements: reverse voltage at least {V_TVS:.0f} V / 0.8 = {V_TVS/0.8:.1f} V (the bus TVS clamp, 80 % rule), so a 40 V part or higher; single-pulse forward current at least {I_MAX:.2f} A for tens of ms "
  "(any 3 A-class rectifier's surge rating covers it); forward drop as low as possible at that current.")
P(f"- The only power Schottky with a datasheet file is FSV12100V (C895434, stock 956, TO-277; `fsv12100v.md`): {FSV_VR:.0f} V, IFSM {FSV_IFSM:.0f} A, 1.2 mm high. It meets every line above with large margin. "
  "Its leakage (about 3 uA at 14.6 V and 25 C, 150 to 250 uA typ at 75 C [curve]) flows only while the output is on, from the switched output to ground: no idle cost, and it is upstream of nothing the monitor reads wrongly (it adds to the measured load).")
P(f"- **The -0.3 V limit is not met by any Schottky at this current.** About {vf:.2f} V typ at {I_MAX:.2f} A and 25 C, more when cold (0.42 V at 1 A and -55 C, `fsv12100v.md` Fig. 4 [curve]). "
  "TI recommends exactly this diode while giving -0.3 V with no pulse allowance (p.7, p.31): the datasheet does not reconcile the two. With the diode the pin sees about -0.4 to -0.5 V for milliseconds instead of tens of volts negative. "
  "Logged as a concern; a bench capture of OUT at turn-off with an inductive load is the check.")
P("- A reversed load plug conducts through this diode (`tps1663.md` concern 7): the eFuse then sees a short and limits, so the diode carries the limit current for up to 202 ms, inside the same ratings.\n")

P("### 6.1 The chosen diode: SS54 (D1301, D1302)\n")
t_dec = 5e-3 * I_MAX / vf                      # longest decay of the design case (low drop)
t_dec_ss = 5e-3 * I_MAX / SS_VF_5A             # with the SS54's maximum drop
i2t_pulse = I_MAX ** 2 * t_dec / 3             # linear decay from I_MAX to zero
i2t_rated = SS_IFSM ** 2 * SS_T_IFSM / 2       # half sine
p_leak = [VBUS[2] * i for i in SS_IR]
P(f"`ss54.md` (MDD sheet p.1): {SS_VR:.0f} V, {SS_IF:.0f} A average, surge {SS_IFSM:.0f} A (8.3 ms single half sine), forward voltage {SS_VF_5A} V maximum at {SS_IF:.0f} A, "
  f"reverse current {SS_IR[0]*1e3:.0f} mA maximum at 25 C and {SS_IR[1]*1e3:.0f} mA at 100 C, both at rated voltage; junction to {SS_TJ:.0f} C; {SS_RTH:.0f} C/W on 5 x 5 cm pads (typical).\n")
P("| Check | Stress (this calc) | SS54 figure | Ratio | Verdict |\n|---|---|---|---|---|")
P(f"| Reverse voltage | {VBUS[2]} V normal; {V_TVS:.0f} V bus TVS clamp; the requirement above is {V_TVS/0.8:.1f} V or more | {SS_VR:.0f} V | {VBUS[2]/SS_VR*100:.0f} % / {V_TVS/SS_VR*100:.0f} % | pass (80 %) |")
P(f"| **Forward voltage at the turn-off current against the OUT pin's {OUT_ABS_MIN} V** | {I_MAX:.2f} A at the instant of turn-off | {SS_VF_5A} V max at {SS_IF:.0f} A, 25 C: the bound for {I_MAX:.2f} A at 25 C. "
  f"Typical (Fig. 3, p.2, confirmed on the rendered page; no temperature is printed on the figure): **{ss_vf_typ(I_MAX):.2f} V at {I_MAX:.2f} A**, {SS_VF_TYP[1.0]} V at 1 A, {SS_VF_TYP[5.0]} V at 5 A. Cold: NOT FOUND (one curve only) | "
  f"max {SS_VF_5A/abs(OUT_ABS_MIN)*100:.0f} %, typ {ss_vf_typ(I_MAX)/abs(OUT_ABS_MIN)*100:.0f} % of 0.3 V | "
  f"**NOT met: OUT goes to about -{ss_vf_typ(I_MAX):.2f} V typical and -{SS_VF_5A} V at worst (25 C), {(ss_vf_typ(I_MAX)-abs(OUT_ABS_MIN))*1e3:.0f} to {(SS_VF_5A-abs(OUT_ABS_MIN))*1e3:.0f} mV beyond the limit**; more when cold. "
  f"The FSV12100V interpolation above gave -{vf:.2f} V typ: the SS54 is {(ss_vf_typ(I_MAX)-vf)*1e3:.0f} mV worse on typical curves. Same open point as before |")
P(f"| Pulse: peak current | {I_MAX:.2f} A, decaying | {SS_IF:.0f} A average rating; {SS_IFSM:.0f} A surge | {I_MAX/SS_IF*100:.0f} % of the average figure; {I_MAX/SS_IFSM*100:.0f} % of the surge | pass |")
P(f"| Pulse: duration and I2t, design case 5 mH | {t_dec_ss*1e3:.0f} ms at the maximum drop to {t_dec*1e3:.0f} ms at {vf:.2f} V; mean current {I_MAX/2:.2f} A; I2t {i2t_pulse:.2f} A2s [calc, linear decay] | {i2t_rated:.0f} A2s (120 A, 8.3 ms half sine) [calc] | {i2t_pulse/i2t_rated*100:.1f} % | pass. The pulse is longer than 8.3 ms but under the continuous rating throughout |")
P(f"| Pulse: energy, design case | {e_des*1e3:.0f} mJ, all of it taken as heat in the diode (upper bound); mean power {SS_VF_5A*I_MAX/2:.2f} W during the decay | no pulse-energy figure; continuous: {SS_IF:.0f} A x {SS_VF_5A} V = {SS_IF*SS_VF_5A:.2f} W is inside its ratings | {SS_VF_5A*I_MAX/2/(SS_IF*SS_VF_5A)*100:.0f} % of that power, for tens of ms | pass |")
P(f"| Pulse: 20 mH load | {0.5*20e-3*I_MAX**2*1e3:.0f} mJ over up to {20e-3*I_MAX/vf*1e3:.0f} ms | same | same current, longer | pass on current; not a single-pulse rating question |")
P(f"| Reversed plug | limit current {I_MAX:.2f} A for up to 202 ms | {SS_IF:.0f} A average | {I_MAX/SS_IF*100:.0f} % | pass |")
P(f"| **Leakage at {VBUS[2]} V, 85 C board (output ON)** | Maximum: **NOT FOUND at this voltage and temperature**; bound from the rated-voltage rows {SS_IR[0]*1e3:.0f} mA (25 C), {SS_IR[1]*1e3:.0f} mA (100 C). "
  f"Typical (Fig. 2, p.2): {SS_IR_TYP[25]*1e6:.0f} uA at 25 C, {SS_IR_TYP[75]*1e6:.0f} uA at 75 C, {SS_IR_TYP[100]*1e3:.1f} mA at 100 C | - | "
  f"bound {p_leak[0]*1e3:.0f} mW / {p_leak[1]*1e3:.0f} mW per diode; typical {VBUS[2]*SS_IR_TYP[75]*1e3:.1f} mW at 75 C, {VBUS[2]*SS_IR_TYP[100]*1e3:.0f} mW at 100 C [calc] | on-state loss, see below |")
P("")
P(f"- **Leakage is an on-state loss, not an idle one.** The diode sits from SPn_OUT to GND: with the output off there is no voltage across it and no current (the TPS16630's own off current is in section 7). "
  f"With the output on it leaks from the switched rail to ground. The table gives only maxima at 40 V: {SS_IR[0]*1e3:.0f} mA at 25 C and {SS_IR[1]*1e3:.0f} mA at 100 C. "
  f"Fig. 2 (typical, p.2, confirmed on the rendered page) at {VBUS[2]} V = 36.5 % of rated voltage: {SS_IR_TYP[25]*1e6:.0f} uA at 25 C, {SS_IR_TYP[75]*1e6:.0f} uA at 75 C, {SS_IR_TYP[100]*1e3:.1f} mA at 100 C; "
  "at 100 % of rated voltage the 25 C curve reads 11 uA and the 75 C curve 0.64 mA, and the 100 C curve leaves the plot above 80 % (4.9 mA there). The curves flatten below about 50 % of rated voltage, so 14.6 V buys little over 26 V.")
P(f"- At the bound: {p_leak[1]*1e3:.0f} mW per diode with the output on at 100 C, {2*p_leak[1]:.2f} W for both, against {I_TARGET**2*RON_FULL[2]:.2f} W of conduction loss in each switch (section 7). "
  f"Self-heating {p_leak[1]:.2f} W x {SS_RTH:.0f} C/W = {p_leak[1]*SS_RTH:.0f} C [calc]: from an 85 C board that is {85 + p_leak[1]*SS_RTH:.0f} C, **over the {SS_TJ:.0f} C junction rating, and leakage rises with temperature (thermal runaway is the failure mode of a hot Schottky)**. "
  f"With the 25 C figure it is {p_leak[0]*SS_RTH:.1f} C. **Typical, from Fig. 2 (p.2, confirmed on the rendered page): {SS_IR_TYP[100]*1e3:.1f} mA at 100 C and {VBUS[2]} V = {VBUS[2]*SS_IR_TYP[100]*1e3:.0f} mW, {VBUS[2]*SS_IR_TYP[100]*SS_RTH:.1f} C of self-heating; "
  f"about {ss_ir_85*1e3:.2f} mA at 85 C [calc, log interpolation between the 75 and 100 C curves].** A typical part is far from the runaway case; the maximum at {VBUS[2]} V and 85 C is still NOT FOUND, so this stays the one check the SS54 does not pass on guaranteed figures.")
P(f"- The leakage is read as load by IMON: {SS_IR[0]*1e3:.0f} to {SS_IR[1]*1e3:.0f} mA of indicated current at the bound ({SS_IR[1]/I_TARGET*100:.1f} % of {I_TARGET} A), and it counts against the current limit by the same amount.")
P(f"- For comparison the FSV12100V: about 3 uA at 14.6 V and 25 C, 150 to 250 uA typ at 75 C [curve] (`fsv12100v.md`), 0.485 V typ at 5 A; stock 956. The SS54 is a JLC Basic part with 1.4 million in stock.")
P(f"- The junction rating is {SS_TJ:.0f} C (SS52 to SS54 column): on an 85 C board that leaves {SS_TJ-85:.0f} C; our own rule of 105 C leaves {105-85:.0f} C, i.e. {20/SS_RTH*1e3:.0f} mW of continuous dissipation per diode on the sheet's pad area.\n")

# ---------------------------------------------------------------- 7. dissipation
P(f"## 7. Dissipation in each switch at {I_TARGET} A, 85 C board\n")
P(f"RON (IN to OUT): {RON_25[0]*1e3:.0f} / {RON_25[1]*1e3:.2f} / {RON_25[2]*1e3:.1f} mohm at 25 C; {RON_85[0]*1e3:.0f} min / **{RON_85[2]*1e3:.0f} max mohm at TJ = 85 C**; "
  f"{RON_FULL[0]*1e3:.0f} / {RON_FULL[1]*1e3:.2f} / **{RON_FULL[2]*1e3:.0f} mohm max over -40 to 125 C** (p.8, p.9). Supply current when on: {IQ_ON[0]*1e3:.2f} typ / {IQ_ON[1]*1e3:.1f} mA max (p.8). "
  f"Thermal, HTSSOP-20: RthJA {RTH_JA} C/W, PsiJB {PSI_JB} C/W (p.7, p.8); the board conditions behind RthJA are not stated. Recommended TJ max {TJ_REC:.0f} C; our rule 105 C.\n")
P("| Current | RON used | I^2 x RON (W) | + IQ x 14.6 V (W) | TJ from an 85 C board, PsiJB (C) | TJ from 45 C ambient, RthJA (C) | Drop IN to OUT (mV) | 105 C rule |\n|---|---|---|---|---|---|---|---|")
pd = {}
for name, i, ron in ((f"{I_TARGET} A", I_TARGET, RON_FULL[2]), (f"{I_TARGET} A", I_TARGET, RON_85[2]), ("3.0 A", 3.0, RON_FULL[2]),
                     (f"highest limit {I_MAX:.2f} A", I_MAX, RON_FULL[2])):
    p = i * i * ron
    pt = p + IQ_ON[1] * VBUS[2]
    tjb, tja = T_BOARD + PSI_JB * pt, T_AMB + RTH_JA * pt
    pd[(name, ron)] = pt
    P(f"| {name} | {ron*1e3:.0f} mohm max ({'-40 to 125 C' if ron == RON_FULL[2] else 'TJ = 85 C'}) | {p:.2f} | {pt:.2f} | {tjb:.0f} | {tja:.0f} | {i*ron*1e3:.0f} | {'pass' if max(tjb, tja) <= 105 else 'FAIL'} |")
p_main = pd[(f"{I_TARGET} A", RON_FULL[2])]
P("")
P(f"- **{I_TARGET} A, 85 C board, 53 mohm: {I_TARGET**2*RON_FULL[2]:.2f} W per switch ({p_main:.2f} W with its supply current), junction about {T_BOARD + PSI_JB*p_main:.0f} C.** "
  f"That is {105-(T_BOARD + PSI_JB*p_main):.0f} C inside the 105 C rule and {TJ_REC-(T_BOARD + PSI_JB*p_main):.0f} C under the 125 C recommended maximum. "
  f"With the 85 C-junction figure (45 mohm) it is {I_TARGET**2*RON_85[2]:.2f} W.")
P(f"- Both outputs at {I_TARGET} A put {2*p_main:.2f} W into the board next to each other; the PowerPAD must be soldered to the ground plane (p.6, p.32). `calcs/thermal.md` carries these parts at 3 A (0.27 / 0.48 W each); at {I_TARGET} A the maximum is {I_TARGET**2*RON_FULL[2]:.2f} W each.")
P(f"- An 85 C board is 40 C above the 45 C design ambient; at that board temperature the margin to the rule is the {105-(T_BOARD + PSI_JB*p_main):.0f} C above and nothing more.")
P(f"- Off state: {IQ_OFF[0]*1e6:.0f} uA typ / {IQ_OFF[1]*1e6:.0f} uA max each from VLOAD (p.8): {2*IQ_OFF[0]*1e6:.0f} / {2*IQ_OFF[1]*1e6:.0f} uA for the pair whenever VLOAD is live (`tps1663.md` concern 14).\n")

# ---------------------------------------------------------------- concerns
P("## CONCERNS\n")
C = [
    f"**\"{I_TARGET} A\" is not defined in the SPEC, and as drawn a steady {I_TARGET} A load can trip.** 5.36 k gives {L0[0]:.2f} / {L0[1]:.2f} / {L0[2]:.2f} A with an ASSUMED +/-8 % (no datasheet row between 2 A and 4.5 A, `tps1663.md` p.8). "
    f"To carry {I_TARGET} A: {kfmt(r_carry)} (max {lim[r_carry][2]:.2f} A). To never exceed it: {kfmt(r_never)} (min {lim[r_never][0]:.2f} A). Decision needed on what the number means.",
    f"**The follower's input range has thin margin as drawn: {v_fs:.2f} V in current limit against {VCM_LO:.3f} V at a {V3[0]} V rail ({m_fs*1e3:.0f} mV, {m_fs/VCM_LO*100:.0f} %), and the range at 3.3 V rests on one specified point and a typical curve** (section 2). "
    f"Fix: R1302 / R1312 {kfmt(R_IMON)} -> {kfmt(r_rec)} ({(VCM_LO - L0c[2]*GAIN_HI[2]*r_rec*(1+RTOL))/VCM_LO*100:.0f} % margin); {kfmt(r_rec_carry)} if R(ILIM) becomes {kfmt(r_carry)}, where {kfmt(R_IMON)} would be {(v_fs_carry - VCM_LO)*1e3:.0f} mV outside. A change for `B13_spares.yaml`.",
    f"**The \"-1.0 %\" reading error is the DC figure only.** The op-amp (6 kHz, {tau_cl*1e6:.0f} us closed-loop, 90 to 200 k open-loop output impedance) cannot recharge the ADC's sampling capacitor inside the {ADC_T_CONV*1e6:.0f} us conversion; "
    f"with nothing at the pad the reading can be a further {d_lo*100:.0f} to {d_hi*100:.0f} % low (1 pF into an ASSUMED 5 to 15 pF), or not at all, depending on ADC behaviour the datasheet does not give (section 3.2). "
    f"Fix: {C_PAD_REC*1e12:.0f} pF C0G at each ADC pin (inside the op-amp's 50 pF limit), which bounds it at {d_rec*100:.1f} %; firmware samples each channel singly, 1 ms apart; bench check with a DMM. The B4 port-voltage follower is the same circuit.",
    f"**With the op-amp rail dead and the bus up, the op-amp's output state is not specified** (section 3.3). The input current is bounded ({i_d_norm*1e6:.0f} uA, {i_d_fault*1e3:.2f} mA in a fault) and the state cannot stand, because VLOAD needs LOAD_EN, which is fed from the same rail. No datasheet figure covers the ADC pad in that moment.",
    f"**Latch-off needs firmware to reset it, and one FLT line serves both outputs.** Reset = SPn_EN low >= 10 ms (ASSUMED; minimum not in the datasheet summary) then high. Each retry into a short is up to {p_lim*T_CL[2]:.1f} J. "
    "Identifying the tripped output rests on sampling IMON inside the 129 ms window; FLT behaviour while latched is NOT FOUND and needs a bench check.",
    f"**OUT goes to as much as -{SS_VF_5A} V during inductive turn-off with the SS54 fitted** ({SS_VF_5A} V max at 5 A, 25 C; no figure at {I_MAX:.2f} A or cold), against an abs min of -0.3 V with no pulse allowance (p.7). This is TI's own recommended circuit (p.31); the datasheet does not resolve it. Bench capture needed.",
    f"**Freewheel diodes D1301 / D1302 = SS54 (PROPOSED): voltage and pulse pass, hot leakage does not pass on paper.** {V_TVS/SS_VR*100:.0f} % of 40 V; {I_MAX:.2f} A decaying against 5 A average and 120 A surge; {e_des*1e3:.0f} mJ for the assumed 5 mH load. "
    f"Leakage with the output on is given only at 40 V: 1 mA at 25 C, 50 mA at 100 C. At that bound a diode dissipates {VBUS[2]*SS_IR[1]:.2f} W and heats itself by {VBUS[2]*SS_IR[1]*SS_RTH:.0f} C, past its {SS_TJ:.0f} C junction rating from an 85 C board (section 6.1). "
    "Either the typical curve at 14.6 V is read and shows a safe figure, or the 85 C board case is ruled out for the spare outputs, or a lower-leakage part is used (FSV12100V: 150 to 250 uA typ at 75 C).",
    "**The inductive load is assumed.** No file says what will be plugged into the spare outputs; the 5 mH design case is mine. A larger inductance only lengthens the pulse (the current is capped by the limit).",
    f"**IMON below 0.6 A is unspecified** (p.9, p.12): a camera or fan drawing 0.1 to 0.5 A is read with unknown accuracy whatever is done about the ADC loading.",
    f"**Dissipation is fine: {p_main:.2f} W and about {T_BOARD + PSI_JB*p_main:.0f} C at {I_TARGET} A on an 85 C board**, but `calcs/thermal.md` counts them at 3 A (0.48 W max each); at {I_TARGET} A the pair is {2*p_main:.2f} W.",
    "**The 10 ms reset time, the harness inductance, the load inductances, the 5 to 15 pF node capacitance and the 90 % range rule are ASSUMED**; the limit accuracy at 3.4 A is interpolated. None of these is a datasheet figure.",
    f"**SHDN pull-down {kfmt(R_SHDN_PD)} (F-40): {SHDN_ISRC*R_SHDN_PD*1e3:.0f} mV with a blank MCU; {(SHDN_ISRC + E9_LEAK) * R_SHDN_PD:.2f} V against {SHDN_OFF} V if the RP2350 E9 leak flowed** ({SHDN_OFF - (SHDN_ISRC + E9_LEAK) * R_SHDN_PD:.2f} V of margin; 8.2 k gave {(SHDN_ISRC + E9_LEAK) * 8.2e3:.2f} V, over). "
    f"It passes on numbers for a leak up to {(SHDN_OFF/R_SHDN_PD - SHDN_ISRC)/E9_LEAK:.2f} x the typical 120 uA; no maximum exists. Bench check on an A2 part still owed (section 5a; F-40).",
]
for i, c in enumerate(C, 1):
    P(f"{i}. {c}")
P("")
P("## NOT FOUND\n")
for s in ("A current figure for the spare outputs in `SPEC.md`.",
          "TPS16630 current-limit accuracy between 2 A and 4.5 A (rows exist only at 0.6, 2, 4.5 and 6 A, p.8).",
          "Minimum SHDN low time to reset a latched fault; FLT state while latched and after SHDN goes low.",
          "What makes up the RP2350 ADC's \"100 k min\" input impedance; input leakage of the analogue pads; a sampling-capacitor value better than \"about 1 pF\"; how long the sampling switch is closed inside the 2 us conversion; whether the sampling capacitor is reset between conversions; the capacitance of an ADC pad.",
          "TLV8802: a common-mode range row at 3.3 V (the row is at 5 V; at 3.3 V there is the offset test point at V+ - 0.9 V and the typical curve of Fig. 4); maximum input bias current; forward drop of the input clamp diodes; output behaviour with V+ at 0 V and an input held high; closed-loop output impedance or settling time into a switched capacitor.",
          "Whether a capacitor behind a series resistor on the TPS16630 IMON pin is allowed (only \"no bypass capacitor on the pin\" is stated, p.25); insulation resistance of C1303 / C1313.",
          "Any pulse allowance on the TPS16630 OUT pin's -0.3 V limit.",
          "SS54: a MAXIMUM forward voltage at any current other than 5 A, and any forward voltage at a temperature other than the (unstated) one of the typical Fig. 3; a MAXIMUM leakage at any voltage other than 40 V or between 25 and 100 C; a surge rating for single pulses other than 8.3 ms (Fig. 5, confirmed on the rendered page p.2, is against the number of 60 Hz cycles: 120 A for 1, 60 A for 10, 37 A for 100; Fig. 6 gives the typical transient thermal impedance, 3.0 C/W at 10 ms and 6.6 C/W at 42 ms).",
          "The pad voltage an RP2350 A2 pin settles at with 4.7 k to ground and its input buffer on; a maximum for the E9 leak (120 uA is typical).",
          "The loads that will use the spare outputs (inductance, inrush, steady current)."):
    P(f"- {s}")
P("")

out[CHANGES_AT:CHANGES_AT] = [
    "## Changes in this revision (2026-11-30, freewheel diodes D1301 / D1302 = SS54)\n",
    f"1. **New section 6.1:** the SS54 (`ss54.md`) against the calc's own turn-off case. Reverse voltage {V_TVS/SS_VR*100:.0f} % of 40 V: pass. Pulse: {I_MAX:.2f} A decaying over up to {5e-3*I_MAX/vf*1e3:.0f} ms, {e_des*1e3:.0f} mJ, "
    f"{I_MAX/SS_IF*100:.0f} % of the 5 A average figure and {I_MAX**2*(5e-3*I_MAX/vf)/3/(SS_IFSM**2*SS_T_IFSM/2)*100:.1f} % of the surge I2t: pass.",
    f"2. **Forward voltage:** {SS_VF_5A} V maximum at 5 A, 25 C, against the TPS16630 OUT pin's -0.3 V: not met (was \"about -{vf:.2f} V\" from the FSV12100V typical curve). No figure at {I_MAX:.2f} A or cold.",
    f"3. **Leakage:** not an idle item (no voltage across the diode with the output off). With the output on, bound {SS_IR[0]*1e3:.0f} mA (25 C) to {SS_IR[1]*1e3:.0f} mA (100 C) from the 40 V rows: {VBUS[2]*SS_IR[0]*1e3:.0f} to {VBUS[2]*SS_IR[1]*1e3:.0f} mW per diode; "
    f"at the hot bound the self-heating ({VBUS[2]*SS_IR[1]*SS_RTH:.0f} C) passes the {SS_TJ:.0f} C junction rating from an 85 C board. Figure at 14.6 V and 85 C: NOT FOUND.",
    "4. CONCERNS 5 and 6 rewritten in place for the chosen part; one NOT FOUND line added. Nothing else is recalculated.",
    f"5. **Rendered-page confirmation (2026-11-30, `ss54.md`, MDD sheet p.2):** Fig. 3 (typical forward characteristic, SS52 to SS55 curve) gives {ss_vf_typ(I_MAX):.2f} V at {I_MAX:.2f} A and {SS_VF_TYP[5.0]} V at 5 A; Fig. 2 (typical reverse current) gives {SS_IR_TYP[25]*1e6:.0f} uA at 25 C, {SS_IR_TYP[75]*1e6:.0f} uA at 75 C and {SS_IR_TYP[100]*1e3:.1f} mA at 100 C at {VBUS[2]} V (36.5 % of rated voltage). Section 6.1: the forward-voltage and leakage rows now carry these typical figures beside the table maxima; the maxima and every verdict are unchanged. No maximum exists at {VBUS[2]} V, and the figures carry no cold curve.\n",
    "### Earlier revision (2026-11-29, after F-40; answers CRITIC intent revision M7), kept\n",
    "1. **Sections 2 to 4 rewritten for the circuit now in `B13_spares.yaml`:** R(IMON) 20.0 k, 10 k + 100 nF into the TLV8802 follower U1303, 1 k to the ADC, no clamp diodes. "
    "The option table (A / B / C) and the clamp-diode leakage table of the earlier issue are gone; one line in section 3 keeps the reason for the buffer.",
    f"2. **M7 (a), input range:** follower range {VCM_LO:.3f} V at a {V3[0]} V rail; full scale in current limit {v_fs:.3f} V, {m_fs*1e3:.0f} mV inside ({m_fs/VCM_LO*100:.1f} %). Fast trips are filtered out ({dv_fast*1e3:.0f} mV). "
    f"With R(ILIM) {kfmt(r_carry)} it would be {(v_fs_carry - VCM_LO)*1e3:.0f} mV outside. Recommended R(IMON) **{kfmt(r_rec)}** ({kfmt(r_rec_carry)} with R(ILIM) {kfmt(r_carry)}).",
    f"3. **M7 (b), settling:** ADC sample time {ADC_T_CONV*1e6:.0f} us (`rp2350b.md` 3.1); the follower's {tau_cl*1e6:.1f} us time constant cannot serve it, so the sampling charge comes from the node capacitance: "
    f"a further 0 to -{d_hi*100:.0f} % as drawn (unknown), 0 to -{d_rec*100:.1f} % with {C_PAD_REC*1e12:.0f} pF at the pad. The block file's \"-1.0 %\" is the DC figure.",
    f"4. **M7 (c), supply cases:** rail dead / bus up: {i_d_norm*1e6:.0f} uA per channel into the op-amp input diode ({i_d_fault*1e3:.2f} mA in a fault), output state NOT FOUND, state cannot stand (LOAD_EN is on the same rail). "
    f"Rail up / bus off: reads 0 to {(OPA_VOL+OPA_VOS)/(GAIN_HI[1]*R_IMON)*1e3:.0f} mA.",
    f"5. **Worst-case reading error of the buffer chain at {I_TARGET} A:** as drawn {stat_lo*100:.1f} % established, about {(stat_lo - d_hi)*100:.0f} % possible; recommended values {(stat_lo_r - d_rec)*100:.1f} % / +{stat_hi_r*100:.1f} % (section 3.4, with the list of block-file changes).",
    f"6. **SHDN pull-downs R1304 / R1314 are {kfmt(R_SHDN_PD)}** (F-40; were 8.2 k): section 5a recomputed, {(SHDN_ISRC + E9_LEAK) * R_SHDN_PD:.2f} V at the erratum's 120 uA against {SHDN_OFF} V (was {(SHDN_ISRC + E9_LEAK) * 8.2e3:.2f} V). "
    f"Rail taken as {V3[0]} to {V3[2]} V (was an assumed 3.2 to 3.4 V).",
    "7. Sections 1, 5, 6, 7 are unchanged in content.\n",
]
pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
