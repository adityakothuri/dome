#!/usr/bin/env python3
"""B13 spare 12 V outputs (x2): TPS16630 eFuse current limit, current monitor into the RP2350B ADC, clamp-diode
leakage, fault latch, inductive turn-off, dissipation.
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
V3 = (3.2, 3.3, 3.4)                # ASSUMED +/-3 % always-on rail, same assumption as calcs/port_switch.py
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

# ---------------------------------------------------------------- intent values (state/intent/B13_spares.yaml, read-only)
R_ILIM = 5.36e3                     # R1301 / R1311
R_IMON = 26.7e3                     # R1302 / R1312
R_SER = 1.0e3                       # R1303 / R1313
R_SHDN_PD = 8.2e3                   # R1304 / R1314, SHDN pull-down: B13_spares.yaml after F-39 (CRITIC revision M1; was 10 k)
R_SHDN_PD_OLD = 10.0e3
C_FILT = 100e-9                     # C1303 / C1313
RTOL = 0.01

# ---------------------------------------------------------------- clamp diode, if PMEG10010ELR is used (state/datasheets/pmeg10010elr.md)
PMEG_IR = {"25 C, table typ at 10 V (p.5)": 4e-9,
           "60 C, log interpolation of the figure (not a datasheet value)": 0.1e-6,
           "85 C, typ at 10 V, Fig. 5 (p.6) [curve]": 1e-6,
           "85 C, 7 x typ (the max / typ ratio the table shows at 125 C; no max is given at 85 C)": 7e-6}

# ---------------------------------------------------------------- buffer option (state/datasheets/tlv8802.md)
OPA_VCM_HEADROOM = 0.9              # common-mode range to V+ - 0.9 V (p.5, stated at 5 V)
OPA_VOS = 4.5e-3                    # +/- max (p.5)
OPA_IQ = (320e-9, 650e-9)           # per channel, typ / max at 3.3 V (p.5)
OPA_IN_CLAMP_GUIDE = 1e-3           # "Limit the current to 1mA or less" (p.17); 10 mA abs (p.4)

# ---------------------------------------------------------------- freewheel diode candidate with a datasheet file (state/datasheets/fsv12100v.md)
FSV_VF_5A, FSV_VF_1A = 0.485, 0.33  # typ at 5 A (table p.2); about 0.33 V at 1 A, 25 C (Fig. 4) [curve]
FSV_IFSM, FSV_VR = 220.0, 100.0     # p.1


def e96(x):
    vals = sorted({round(10 ** (i / 96), 2) for i in range(96)})
    dec = 10 ** math.floor(math.log10(x))
    return min((v * d for d in (dec / 10, dec, dec * 10) for v in vals), key=lambda c: abs(c - x))


def kfmt(r):
    return f"{r/1e3:.4g} k" if r >= 1e3 else f"{r:.4g} ohm"


def ilim(r, acc=ILIM_ACC[0]):
    typ = K_ILIM / (r / 1e3)
    return K_ILIM / (r * (1 + RTOL) / 1e3) * (1 - acc), typ, K_ILIM / (r * (1 - RTOL) / 1e3) * (1 + acc)


P("# B13 spare 12 V outputs: TPS16630 current limit, current monitor, fault latch, inductive turn-off, dissipation\n")
P("Generated by `state/calcs/spares.py`. Requirements: PWR-025, PRT-017, PRT-005, SNS-009, MCU-008. Status: PROPOSED for Gate 1. Nothing here is approved.\n")
P("Sources: `state/intent/B13_spares.yaml` (read-only; component values as drawn), `state/datasheets/tps1663.md`, `rp2350b.md` (3.1) and `rp2350a.md` (section 5), "
  "`pmeg10010elr.md`, `tlv8802.md`, `fsv12100v.md`, `PHASE1_FINDINGS.md` F-28. Page numbers are in the script comments and repeated where a figure decides something. "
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

# ---------------------------------------------------------------- 2. IMON
P("## 2. Current monitor: gain, resistor, voltage at the ADC (SNS-009)\n")
P(f"V(IMON) = I(OUT) x GAIN x R(IMON) (p.24 eq.9). GAIN {GAIN_HI[0]*1e6:.2f} / {GAIN_HI[1]*1e6:.1f} / {GAIN_HI[2]*1e6:.2f} uA/A from 2 to 6 A (+/-6 %), "
  f"{GAIN_LO[0]*1e6:.2f} / {GAIN_LO[1]*1e6:.1f} / {GAIN_LO[2]*1e6:.2f} uA/A from 0.6 to 2 A (+/-8 %), **not specified below 0.6 A** (p.9, p.12). "
  f"Pin: usable to {IMON_USABLE:.0f} V (p.24), internal clamp about {IMON_CLAMP:.0f} V (block diagram, p.16), abs max {IMON_ABS} V, R(IMON) >= 1 k (p.7), no capacitor on the pin (p.25).\n")
P(f"As drawn: R(IMON) = {kfmt(R_IMON)} 1 %, then {kfmt(R_SER)} in series and {C_FILT*1e9:.0f} nF at the ADC pin "
  f"(time constant {(R_IMON+R_SER)*C_FILT*1e3:.1f} ms). Scale {GAIN_HI[1]*R_IMON:.3f} V/A typical. Figures below are at the IMON pin with no loading by the ADC (section 3 adds that).\n")
P(f"| Load | V(IMON) min / typ / max (V) | % of the {V3[0]} V rail minimum, at max |\n|---|---|---|")
for name, i, g in (("0.6 A", 0.6, GAIN_LO), ("1 A", 1.0, GAIN_LO), ("3.0 A", 3.0, GAIN_HI), (f"{I_TARGET} A", I_TARGET, GAIN_HI),
                   (f"highest limit {I_MAX:.2f} A (held up to {T_CL[2]*1e3:.0f} ms)", I_MAX, GAIN_HI)):
    v = (i * g[0] * R_IMON * (1 - RTOL), i * g[1] * R_IMON, i * g[2] * R_IMON * (1 + RTOL))
    P(f"| {name} | {v[0]:.2f} / {v[1]:.2f} / {v[2]:.2f} | {v[2]/V3[0]*100:.0f} % |")
v_fs_max = I_MAX * GAIN_HI[2] * R_IMON * (1 + RTOL)
v_fast = 2 * L0[1] * GAIN_HI[2] * R_IMON * (1 + RTOL)
P("")
P(f"- **Full scale against the 3.3 V rail: {v_fs_max:.2f} V worst case at the highest limit, {V3[0]-v_fs_max:.2f} V under the lowest rail ({V3[0]} V, ASSUMED +/-3 %).** "
  "The ADC input must not exceed IOVDD (`rp2350b.md` 3.1, DS p.402, p.966): met in every steady state.")
P(f"- In a fast trip (2 x I(OL), {2*L0[1]:.1f} A typ, for {T_FAST[1]*1e6:.1f} us typ, p.8, p.10) the equation gives {v_fast:.1f} V, so the pin goes to its {IMON_CLAMP:.0f} V clamp. "
  f"The {kfmt(R_SER)} and {C_FILT*1e9:.0f} nF move the ADC pin by at most ({IMON_CLAMP:.0f} - 2.9) V x {T_FAST[2]*1e6:.1f} us / {R_SER*C_FILT*1e6:.0f} us = "
  f"{(IMON_CLAMP-2.9)*T_FAST[2]/(R_SER*C_FILT)*1e3:.0f} mV [calc]: the RC alone keeps the pad inside its limit for that event. The clamp diode only matters for a fault that holds IMON high (a failed device).")
P(f"- ADC resolution at this scale: 1 LSB = {3.3/2**ADC_BITS*1e3:.2f} mV = {3.3/2**ADC_BITS/(GAIN_HI[1]*R_IMON)*1e3:.1f} mA; at the guaranteed 9 effective bits "
  f"{3.3/2**ADC_ENOB*1e3:.1f} mV = {3.3/2**ADC_ENOB/(GAIN_HI[1]*R_IMON)*1e3:.0f} mA. The eFuse's own +/-6 to 8 % gain error ({0.06*I_TARGET*1e3:.0f} mA at {I_TARGET} A) is the larger term.\n")

# ---------------------------------------------------------------- 3. source resistance
P("## 3. Error from the IMON source resistance into the ADC (F-28)\n")
P("IMON is a current output: the ADC's input resistance sits in parallel with R(IMON) (through the series resistor), so the reading is low by "
  "(R(IMON) + Rseries) / (R(IMON) + Rseries + R(ADC)) [calc].\n")
rs = R_IMON + R_SER
err_floor = rs / (rs + ADC_RIN_MIN)
r_sc = 1 / (ADC_FS * ADC_CS)
P(f"- **Datasheet floor: \"input impedance 100 k min\" (DS p.1339).** With {rs/1e3:.1f} k of source resistance the reading is **{err_floor*100:.1f} % low in the worst case** "
  f"(F-28's \"about 22 %\" is confirmed). The true value is anywhere from 0 to that, so it cannot be calibrated out as a constant.")
P(f"- Sampling capacitor: \"about 1 pF\" (DS p.968). Against the {C_FILT*1e9:.0f} nF at the pin each conversion removes {ADC_CS/C_FILT*1e6:.0f} ppm of the charge: no settling error. "
  f"Sampled continuously at {ADC_FS/1e3:.0f} kS/s that capacitor looks like 1 / (fs x C) = {r_sc/1e6:.0f} Mohm, which would be {rs/(rs+r_sc)*100:.1f} % low; "
  f"at 1 kS/s it is {1/(1e3*ADC_CS)/1e9:.0f} Gohm and the error is {rs/(rs+1/(1e3*ADC_CS))*1e6:.0f} ppm [calc]. "
  "So the switched capacitor explains only a small part of the 100 k figure; what else is inside it (a static leakage path, the mux) is not stated in `rp2350b.md` (NOT FOUND, its section 12).")
P(f"- Pad leakage: the only figure is the digital-IO input leakage, {PAD_IIN*1e6:.0f} uA max (`rp2350a.md` section 5, DS p.1337); whether it applies to the analogue pads is not stated. "
  f"If it did: {PAD_IIN*1e6:.0f} uA x {rs/1e3:.1f} k = {PAD_IIN*rs*1e3:.0f} mV, i.e. {PAD_IIN/GAIN_HI[1]*1e3:.0f} mA of false current either way [calc].\n")
r_tot_2pct = 0.02 * ADC_RIN_MIN / (1 - 0.02)
P(f"For a worst-case error under 2 % without a buffer the total source resistance must be under 2 % x 100 k / 98 % = **{r_tot_2pct:.0f} ohm** [calc].\n")
opa_vin_max = V3[0] - OPA_VCM_HEADROOM
r_imon_buf = e96(opa_vin_max / (I_MAX * GAIN_HI[2] * (1 + RTOL)))
while I_MAX * GAIN_HI[2] * r_imon_buf * (1 + RTOL) > 0.97 * opa_vin_max:   # 3 % margin under the input range
    r_imon_buf = e96(r_imon_buf / 1.02)
R_BUF_IN, R_BUF_OUT = 10.0e3, 1.0e3
opts = [("A: as drawn, no buffer", R_IMON, R_SER, None),
        ("B: low resistance, no buffer", 1.5e3, 499.0, None),
        ("C: buffer (one TLV8802 half per output)", r_imon_buf, R_BUF_OUT, "buf")]
P(f"| Option | R(IMON) | Resistance seen by the ADC | Worst-case error from the ADC input | Scale (V/A typ) | V at {I_TARGET} A typ / at the highest limit, worst (V) | Resolution at 9 effective bits (mA) | Clamp diode on the ADC net needed? |\n|---|---|---|---|---|---|---|---|")
for name, ri, rser, kind in opts:
    seen = rser if kind else ri + rser
    err = seen / (seen + ADC_RIN_MIN)
    scale = GAIN_HI[1] * ri
    vmax = I_MAX * GAIN_HI[2] * ri * (1 + RTOL)
    vfast = min(IMON_CLAMP, 2 * L0[1] * GAIN_HI[2] * ri * (1 + RTOL))
    clamp = "no: op-amp output cannot exceed its own rail" if kind else ("yes" if vfast > V3[0] else f"no: {vfast:.2f} V even in a fast trip")
    P(f"| {name} | {kfmt(ri)} | {kfmt(seen)} | **-{err*100:.1f} %** | {scale:.3f} | {I_TARGET*scale:.2f} / {vmax:.2f} | {3.3/2**ADC_ENOB/scale*1e3:.0f} | {clamp} |")
P("")
vB = I_TARGET * GAIN_HI[1] * 1.5e3
P(f"- **Option B (two value changes, two diodes removed):** R(IMON) 1.50 k (the pin's minimum is 1 k, p.7) and 499 ohm in series, {(1.5e3+499)/1e3:.2f} k in total: "
  f"-{(1.5e3+499)/(1.5e3+499+ADC_RIN_MIN)*100:.1f} % worst case. The price is signal: {vB*1e3:.0f} mV at {I_TARGET} A, {vB/3.3*100:.0f} % of the ADC range, "
  f"so one conversion resolves about {3.3/2**ADC_ENOB/(GAIN_HI[1]*1.5e3)*1e3:.0f} mA at 9 effective bits; averaging 64 conversions brings that near "
  f"{3.3/2**ADC_ENOB/(GAIN_HI[1]*1.5e3)*1e3/8:.0f} mA if the noise is random (ASSUMED). The 100 nF then gives a {(1.5e3+499)*C_FILT*1e3:.1f} ms time constant; the pin can never approach 3.3 V, so D1303 / D1313 and their leakage error (section 4) go away.")
vC = I_MAX * GAIN_HI[2] * r_imon_buf * (1 + RTOL)
P(f"- **Option C (buffer):** one TLV8802DGKR (C469854, stock 16,822 on 2026-11-29, already on the board in B4; `tlv8802.md`) serves both outputs, one half each, powered from +3V3_AON with 0.1 uF. "
  f"Its input range ends {OPA_VCM_HEADROOM} V below its supply (p.5): {opa_vin_max:.2f} V at a {V3[0]} V rail, so R(IMON) drops to **{kfmt(r_imon_buf)}** ({vC:.2f} V worst case at the highest limit, 3 % inside the range). "
  f"IMON to the op-amp input through {kfmt(R_BUF_IN)} with the 100 nF after it (the pin itself stays capacitor-free, p.25); follower output through {kfmt(R_BUF_OUT)} to the ADC pin: "
  f"-{R_BUF_OUT/(R_BUF_OUT+ADC_RIN_MIN)*100:.1f} % worst case, plus the op-amp offset +/-{OPA_VOS*1e3:.1f} mV = +/-{OPA_VOS/(GAIN_HI[1]*r_imon_buf)*1e3:.0f} mA. "
  f"With IMON at its {IMON_CLAMP:.0f} V clamp the op-amp's input diode carries ({IMON_CLAMP:.0f} - {V3[0]} - 0.3) V / {kfmt(R_BUF_IN)} = {(IMON_CLAMP-V3[0]-0.3)/R_BUF_IN*1e3:.2f} mA, "
  f"under the {OPA_IN_CLAMP_GUIDE*1e3:.0f} mA guidance (p.17). Cost: one VSSOP-8, one 0.1 uF, R(IMON) and two resistor values changed, no clamp diodes; "
  f"{2*OPA_IQ[0]*1e6:.2f} uA typ / {2*OPA_IQ[1]*1e6:.1f} uA max from the always-on rail. The part is slow (6 kHz, `tlv8802.md` concern 5): fine for telemetry, and the trip itself is in the eFuse, not in firmware.")
P(f"- **Recommendation: option C** if the reading is to be worth its +/-6 to 8 % from 0.6 A up; option B if no part may be added and a {3.3/2**ADC_ENOB/(GAIN_HI[1]*1.5e3)*1e3:.0f} mA single-shot resolution is acceptable. "
  "Option A as drawn should not be built: its error is unknown between 0 and 22 %.")
P("- Whatever the option, firmware samples these two channels slowly (1 kS/s or less) so the sampling capacitor draws nothing measurable.\n")

# ---------------------------------------------------------------- 4. clamp diode leakage
P("## 4. Clamp diode leakage (D1303, D1313; option A only)\n")
P("The intent lists the clamp as a TBD small-signal Schottky from the ADC net (anode) to +3V3_AON (cathode). In normal operation it is reverse-biased by the rail minus V(IMON), 0.4 to 3.3 V, "
  "and its leakage flows **into** the IMON node, where it is indistinguishable from monitor current: "
  f"every 1 uA reads as 1 uA / {GAIN_HI[1]*1e6:.1f} uA/A = **{1e-6/GAIN_HI[1]*1e3:.0f} mA of load, as an offset present even with the output off** [calc]. This does not depend on R(IMON).\n")
P("If the part were PMEG10010ELR (`pmeg10010elr.md`; its leakage is given at 10 V and above, so these are upper estimates for 0.4 to 3.3 V):\n")
P(f"| Temperature, source | Leakage | Voltage on {rs/1e3:.1f} k (mV) | False current (mA) | % of {I_TARGET} A |\n|---|---|---|---|---|")
for k, i in PMEG_IR.items():
    P(f"| {k} | {i*1e9:.0f} nA | {i*rs*1e3:.2f} | {i/GAIN_HI[1]*1e3:.1f} | {i/GAIN_HI[1]/I_TARGET*100:.2f} % |")
P("")
P("- Negligible at 25 C, about 1 % of full scale typical at 85 C, and several percent if the unstated 85 C maximum is like the 125 C one. At light load it matters more: "
  f"a 0.6 A load would read {1e-6/GAIN_HI[1]/0.6*100:.0f} % high at 1 uA.")
P("- PMEG10010ELR is SOD-123W (`pmeg10010elr.md` section 1), not the SOD-323 the intent names, and pin 1 is its cathode. No SOD-323 small-signal Schottky has a datasheet file yet, so the leakage of the part the intent actually names is NOT FOUND; the table only shows the scale of the effect for a low-leakage part.")
P("- Options B and C need no diode on this net, which removes the term.\n")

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
  f"({I_MAX*GAIN_HI[1]*R_IMON:.1f} V class as drawn) for at least {T_CL[0]*1e3:.0f} ms, long against the {rs*C_FILT*1e3:.1f} ms filter, so firmware that samples both IMON channels on the FLT edge can tell. "
  "A fast trip (step 2) leaves no such window. Whether FLT stays low while a device is latched, and whether SHDN low releases it, is not recorded in `tps1663.md` (NOT FOUND): "
  "the fallback of toggling one enable at a time and watching FLT has to be tried on the bench before firmware relies on it.")
P("7. MCU brown-out (PRT-005): the eFuse limits the fault current to the values above within microseconds, and the MCU rail is behind its own OR diode; the bus-side transient is in `calcs/battery_side.md`, not here.\n")

# ---------------------------------------------------------------- 5a. SHDN pull-down
P("## 5a. SHDN pull-down R1304 / R1314: OFF with a blank MCU (MCU-008, PWR-025)\n")
P(f"The pin floats ON: internal {SHDN_RPU/1e3:.0f} k to 2.7 V, open-circuit voltage up to {SHDN_VOC_MAX} V, sourcing up to {SHDN_ISRC*1e6:.0f} uA at 0 V (`tps1663.md`, p.9, p.16, p.25). "
  f"OFF needs the pin below {SHDN_OFF} V; ON needs {SHDN_ON:.0f} V or more (p.9, p.25). As drawn in `B13_spares.yaml` since F-39: **{kfmt(R_SHDN_PD)}** to GND at the pin (was {kfmt(R_SHDN_PD_OLD)}).\n")
P(f"| Pull-down | Pin voltage, device sourcing {SHDN_ISRC*1e6:.0f} uA | Resistor model ({SHDN_VOC_MAX} V behind {SHDN_RPU/1e3:.0f} k) | Largest value that holds OFF | If the RP2350 E9 leak (120 uA typ) also flowed | Against {SHDN_OFF} V | Current when driven ON at {V3_AON_MAX} V |\n|---|---|---|---|---|---|---|")
for r in (R_SHDN_PD_OLD, R_SHDN_PD, 4.7e3):
    v9 = (SHDN_ISRC + E9_LEAK) * r
    P(f"| {kfmt(r)}{' (as drawn)' if r == R_SHDN_PD else ' (previous)' if r == R_SHDN_PD_OLD else ' (alternative)'} | {SHDN_ISRC*r:.3f} V | {SHDN_VOC_MAX*r/(SHDN_RPU+r):.3f} V | "
      f"{SHDN_OFF/SHDN_ISRC/1e3:.0f} k | {v9:.2f} V | {'under by ' + f'{SHDN_OFF-v9:.2f} V' if v9 < SHDN_OFF else '**OVER by ' + f'{v9-SHDN_OFF:.2f} V**'} | {V3_AON_MAX/r*1e3:.2f} mA |")
P("")
v9 = (SHDN_ISRC + E9_LEAK) * R_SHDN_PD
P(f"- **Without the erratum leak, {kfmt(R_SHDN_PD)} holds OFF with a margin of {SHDN_OFF/(SHDN_ISRC*R_SHDN_PD):.1f} x** ({SHDN_ISRC*R_SHDN_PD*1e3:.0f} mV against {SHDN_OFF} V; it was {SHDN_OFF/(SHDN_ISRC*R_SHDN_PD_OLD):.0f} x with {kfmt(R_SHDN_PD_OLD)}). "
  "A blank MCU and an MCU in reset are in this row: the pad's input enable is clear after reset, so the leak is absent (`rp2350a.md` 6a, DS p.1359).")
P(f"- **With the leak flowing, {kfmt(R_SHDN_PD)} is not enough on numbers: {v9:.2f} V, {v9-SHDN_OFF:.2f} V above the {SHDN_OFF} V OFF level.** The datasheet says 8.2 k or less \"will overcome\" the leak and gives no pad voltage; "
  f"the leak exists only while the pad is between VIL and VIH with its input buffer on. So the case is: firmware has the pin as an input (or has its input buffer on while it stops driving), on stepping A2. "
  f"Then this is the enable in the design with the least margin: its OFF level (0.8 V) is the same as the pad's VIL. **{kfmt(4.7e3)} gives {(SHDN_ISRC + E9_LEAK) * 4.7e3:.2f} V** and passes on numbers; "
  f"it costs {V3_AON_MAX/4.7e3*1e3:.2f} mA per output while ON instead of {V3_AON_MAX/R_SHDN_PD*1e3:.2f} mA. Decision or bench check on an A2 part (F-39 open point).")
P(f"- ON level: the MCU's VOH is {MCU_VOH_MIN} V minimum (`rp2350a.md` section 5, as used in `pi_rail.md` section 7), above the {SHDN_ON:.0f} V the pin needs, with nothing in series: no divider is formed by the pull-down. "
  f"{V3_AON_MAX} V is under the pin's {SHDN_REC_MAX:.0f} V recommended maximum.")
P(f"- Cost of the change from 10 k: {(V3_AON_MAX/R_SHDN_PD - V3_AON_MAX/R_SHDN_PD_OLD)*1e6:.0f} uA more from the always-on rail per output, only while that output is ON. Nothing when OFF.\n")

# ---------------------------------------------------------------- 6. inductive turn-off
P("## 6. Inductive load turn-off: what the freewheel diode takes (PRT-017)\n")
vf = FSV_VF_1A + (FSV_VF_5A - FSV_VF_1A) * (I_MAX - 1) / 4
P("OUT may not go below -0.3 V and has no pulse allowance (p.7); TI asks for a Schottky from OUT to GND close to the pins for inductive loads (p.31, p.32). D1301 / D1302 are TBD in the intent.\n")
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
    f"**IMON reading as drawn can be up to {err_floor*100:.1f} % low** ({rs/1e3:.1f} k into the ADC's 100 k minimum, DS p.1339), by an unknown amount. Fix: option C (TLV8802 follower, R(IMON) {kfmt(r_imon_buf)}, -1.0 % worst) "
    f"or option B (R(IMON) 1.50 k + 499 ohm, -2.0 % worst, {vB*1e3:.0f} mV full scale). Either one changes `B13_spares.yaml` (R1302 / R1312, R1303 / R1313, D1303 / D1313).",
    f"**A clamp diode on the ADC net adds a false current of {1e-6/GAIN_HI[1]*1e3:.0f} mA per uA of leakage**, present with the output off; with PMEG10010ELR about {PMEG_IR['85 C, typ at 10 V, Fig. 5 (p.6) [curve]']/GAIN_HI[1]*1e3:.0f} mA typical at 85 C and no stated maximum. Options B and C remove the diode.",
    f"**Latch-off needs firmware to reset it, and one FLT line serves both outputs.** Reset = SPn_EN low >= 10 ms (ASSUMED; minimum not in the datasheet summary) then high. Each retry into a short is up to {p_lim*T_CL[2]:.1f} J. "
    "Identifying the tripped output rests on sampling IMON inside the 129 ms window; FLT behaviour while latched is NOT FOUND and needs a bench check.",
    f"**OUT goes to about -{vf:.2f} V during inductive turn-off even with the Schottky fitted**, against an abs min of -0.3 V with no pulse allowance (p.7). This is TI's own recommended circuit (p.31); the datasheet does not resolve it. Bench capture needed.",
    f"**Freewheel diode part is still TBD.** Requirement: >= 40 V, {I_MAX:.2f} A decaying pulse, {e_des*1e3:.0f} mJ for the assumed 5 mH load. FSV12100V (stock 956) is the only candidate with a datasheet file; a cheaper 40 V 3 A-class part needs its datasheet read first.",
    "**The inductive load is assumed.** No file says what will be plugged into the spare outputs; the 5 mH design case is mine. A larger inductance only lengthens the pulse (the current is capped by the limit).",
    f"**IMON below 0.6 A is unspecified** (p.9, p.12): a camera or fan drawing 0.1 to 0.5 A is read with unknown accuracy whatever is done about the ADC loading.",
    f"**Dissipation is fine: {p_main:.2f} W and about {T_BOARD + PSI_JB*p_main:.0f} C at {I_TARGET} A on an 85 C board**, but `calcs/thermal.md` counts them at 3 A (0.48 W max each); at {I_TARGET} A the pair is {2*p_main:.2f} W.",
    "**The +/-3 % rail, the 10 ms reset time, the harness inductance and the load inductances are ASSUMED**; the accuracy at 3.4 A is interpolated. None of these is a datasheet figure.",
    f"**SHDN pull-down {kfmt(R_SHDN_PD)}: fine for a blank MCU ({SHDN_ISRC*R_SHDN_PD*1e3:.0f} mV), not provable against the RP2350 E9 leak ({(SHDN_ISRC + E9_LEAK) * R_SHDN_PD:.2f} V against {SHDN_OFF} V).** "
    f"The OFF level of this pin equals the pad's VIL, so it has the least margin of all the enables. {kfmt(4.7e3)} gives {(SHDN_ISRC + E9_LEAK) * 4.7e3:.2f} V. Decision or bench check on an A2 part (section 5a; F-39).",
]
for i, c in enumerate(C, 1):
    P(f"{i}. {c}")
P("")
P("## NOT FOUND\n")
for s in ("A current figure for the spare outputs in `SPEC.md`.",
          "TPS16630 current-limit accuracy between 2 A and 4.5 A (rows exist only at 0.6, 2, 4.5 and 6 A, p.8).",
          "Minimum SHDN low time to reset a latched fault; FLT state while latched and after SHDN goes low.",
          "What makes up the RP2350 ADC's \"100 k min\" input impedance; input leakage of the analogue pads; a sampling-capacitor value better than \"about 1 pF\".",
          "Clamp-diode leakage below 10 V reverse and its maximum at 60 to 85 C (PMEG10010ELR); a datasheet for any SOD-323 small-signal Schottky.",
          "TLV8802 common-mode range stated at 3.3 V (given as V+ - 0.9 V), and its maximum input bias current.",
          "Any pulse allowance on the TPS16630 OUT pin's -0.3 V limit.",
          "The pad voltage an RP2350 A2 pin settles at with 8.2 k to ground and its input buffer on; a maximum for the E9 leak (120 uA is typical).",
          "The loads that will use the spare outputs (inductance, inrush, steady current)."):
    P(f"- {s}")
P("")

out[CHANGES_AT:CHANGES_AT] = [
    "## Changes in this revision (2026-11-29, after F-39)\n",
    f"1. **SHDN pull-downs R1304 / R1314 are {kfmt(R_SHDN_PD)}** in `B13_spares.yaml` (were {kfmt(R_SHDN_PD_OLD)}; RP2350 erratum E9). New section 5a: {SHDN_ISRC*R_SHDN_PD*1e3:.0f} mV at the pin against the {SHDN_OFF} V OFF level "
    f"(was {SHDN_ISRC*R_SHDN_PD_OLD*1e3:.0f} mV); {(SHDN_ISRC + E9_LEAK) * R_SHDN_PD:.2f} V if the erratum's 120 uA still flowed, which is over {SHDN_OFF} V. CONCERN 11 added.",
    "2. No other number in this calc depends on the pull-down: current limit, monitor, fault latch, turn-off and dissipation are unchanged.",
    "3. **Read this file knowing that \"as drawn\" in sections 2 to 4 is the intent BEFORE F-36** (R(IMON) 26.7 k, 1 k series, clamp diodes D1303 / D1313). "
    "`B13_spares.yaml` now carries this calc's option C: R1302 / R1312 20.0 k, R1303 / R1313 10 k into the TLV8802 follower U1303, 1 k to the ADC, clamp diodes removed. "
    "Those sections are kept as the record of why; option C's row in section 3 is the circuit as it now stands.\n",
]
pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
