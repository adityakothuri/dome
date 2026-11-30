#!/usr/bin/env python3
"""B4 pack ports (x2): bidirectional switch, current sense, latched hardware trip, port voltage sense.
Every constant cites a file in state/datasheets/ (which carries the datasheet page) or is marked ASSUMED.
Output: state/calcs/port_switch.md

Everything here is a PROPOSAL for Gate 1, not an approved design. Requirements touched: PRT-004, PRT-013,
PRT-015, PWR-028, PWR-029, MCU-008, MCU-009, PWR-010.
"""
import itertools
import math
import pathlib

out = []
P = out.append

# ---------------------------------------------------------------- system inputs
VBUS = (9.2, 12.8, 14.6)            # _BRIEF.md: 4S LiFePO4 bus min / nom / max
V3 = (3.2, 3.3, 3.4)                # ASSUMED +/-3 % always-on rail (the rail calc is not written yet)
I_PACK = 7.0                        # DECISIONS.md D-018: wing pack LF-H1P6S4R2WRH-V1, 7 A (was 7.3 A, SPEC 1.1 B pack); port continuous current
I_PACK_OLD = 7.3
I_CHG_MAX = 3.45                    # D-018: wing pack charge 2.25 A standard / 3.45 A maximum (was 5.6 A, SPEC 1.1)
V_CUT_WING = 8.0                    # D-018: wing pack cut-off "set at >= 8 V" (was 9.2 V)
# Dock connector (D-018): six-pin Mill-Max Maxnetic, 2 + 2 power pins and 2 pins for the wing pack's taped NTC. Per-pin figures are the
# enclosure session's notes as recorded in D-018, NOT a datasheet in this repo: 9 A at a 30 C rise, 7.2 A de-rated, 25 mohm maximum per pin;
# "no maker statement on paralleling pins". No minimum contact resistance is given.
DOCK_I30, DOCK_IDER, DOCK_RMAX = 9.0, 7.2, 25e-3
DOCK_RMIN_ASSUMED = 10e-3           # ASSUMED lowest contact resistance of a pin (no figure anywhere); 10 mohm reproduces D-018 item 7 ("about 5 A on one pin")
ETA_AON = (0.49, 0.69)              # ina181.md section 8 quoting F-18: LM5163 light-load efficiency range
DT = 60.0                           # +/- C around 25 C used for drift terms (covers -35 to +85 C)
T_BOX = 60.0                        # ASSUMED hottest part temperature inside the sealed box (45 C ambient + rise)

# ---------------------------------------------------------------- datasheet constants
# INA186A2IDDFR  (ina186.md, datasheet p.5)
G = 50.0
G_ERR, G_DRIFT = 0.01, 10e-6                 # +/-1 % max, 10 ppm/C max
VOS, VOS_DRIFT = 50e-6, 0.5e-6               # +/-50 uV max, 0.5 uV/C max
IB_INA = (0.5e-9, 3e-9)                      # typ, max per input
IQ_INA = (48e-6, 65e-6, 90e-6)               # typ, max 25 C, max -40..125 C (at VS 1.8 V)
BW_INA, SR_INA = 37e3, 0.3e6                 # A2: 37 kHz typ; 0.3 V/us typ (VS 5 V). No min for either.
VSP, VZL = 0.040, 0.010                      # swing to VS max; zero-current output max
CM_ABS, CM_REC = 42.0, 40.0                  # p.4
# for comparison only: INA181A2 (ina181.md, its p.8)
BW_181, SR_181 = 210e3, 2e6
# shunt WSL2512 2 mohm 1 % (shunt_wsl2512.md, p.1, p.2)
RSH, RSH_TOL, RSH_TCR, RSH_P = 2e-3, 0.01, 275e-6, 1.0
# references (ref33xx.md, p.6, p.7)
VR12, VR25, REF_ACC, REF_DRIFT = 1.25, 2.5, 0.0015, 30e-6
IQ_REF = (3.9e-6, 5e-6, 6.5e-6)              # typ, max 25 C, max -40..85 C
# TLV7022 (tlv7022.md, its p.8)
CMP_VOS, CMP_HYST, CMP_TPD = 8e-3, 15e-3, 0.31e-6      # max, max, typ (5 V, 100 mV overdrive; no max given)
IQ_CMP = (2 * 4.7e-6, 2 * 9e-6)              # two channels, typ / max (given at VS 1.8 V only)
# SN74LVC1G74 (sn74lvc1g74.md, p.6, p.7)
FF_TPD = 5.9e-9                              # CLR low to Q / Q-bar, max, 3.3 V, -40..85 C
FF_ICC = 10e-6                               # max; no typ in the datasheet
FF_VCC_MIN, FF_VOH_DROP = 1.65, 0.1          # operating min; VOH = VCC - 0.1 at 100 uA
# LM74502 (lm74502.md, p.5, p.6)
EN_R = (1.16, 1.24, 1.32)                    # EN/UVLO rising
EN_SHDN_MIN = 0.32                           # V(ENF) min: below this, 1 uA shutdown
EN_SINK = (3e-6, 5e-6)                       # typ, max (no min: 0 used for the other bound)
OV_R_MAX, OV_LEAK = 1.333, 110e-9
T_OV_OFF = 1e-6                              # OV rising to VGS < 1 V, MAX (4.7 nF load)
T_EN_OFF = 2e-6                              # EN falling, TYP only
IG = (40e-6, 60e-6, 77e-6)                   # gate source current, non-H
IQ_74502 = (0.9e-6, 1.5e-6, 45e-6, 65e-6)    # shutdown typ/max, operating typ/max (at VS 12 V)
T_DRV_EN = 75e-6 + 0.22e-6 * 6.5 / 300e-6    # p.11 formula, 0.22 uF VCAP
SRC_MIN_AT = lambda vs: -(70.0 - vs)         # abs max SRC with VS > 0 (p.4)
# SQJA36EP (sqja36ep.md, p.1, p.2; SOA read by eye, +/-40 %)
FET_VDS, FET_RON, FET_RON_HOT = 40.0, 1.24e-3, 1.90e-3
FET_CISS, FET_CRSS, FET_GFS, FET_VTH = 5309e-12, 138e-12, 95.0, (2.5, 3.0, 3.5)
FET_IDM, FET_IAS, FET_EAS, FET_IDSS = 600.0, 48.0, 0.115, 1e-6
SOA_1MS_146, SOA_10MS_146 = 30.0, 15.0       # A at VDS 14.6 V, TC 25 C [curve]
# port TVS: Littelfuse SMDJ15CA (tvs_port_smdj15ca.md, p.1, p.2)
TVS_VRWM, TVS_VBR, TVS_VC, TVS_IPP, TVS_IR = 15.0, (16.7, 18.5), 24.4, 123.0, 2e-6
# 5 kW alternative, Brightking 5.0SMDJ15CA (tvs_port_smdj15ca.md section "alternatives")
TVS5_VC, TVS5_IPP, TVS5_IR = 24.4, 205.0, 200e-6
# bus TVS SMDJ16A (tvs_bat_smdj16a.md)
BUS_TVS_VC = 26.0
# TLV8802 (tlv8802.md, p.4, p.5)
OP_VOS, OP_IQ, OP_VCM_HEAD, OP_IIN_MAX = 4.5e-3, (320e-9, 650e-9), 0.9, 1e-3
# TPS3840PL29 (tps3840.md section 5)
SUP_VIT = (2.857, 2.9, 2.944)
SUP_VIT_REL_MAX, SUP_VPOR, SUP_IDD = 3.069, 0.3, (0.3e-6, 0.7e-6)
SUP_TSTRT_MAX, SUP_TD_MAX, SUP_TPHL = 350e-6, 50e-6, (15e-6, 30e-6)
# RP2350B (rp2350b.md, rp2350a.md)
ADC_BITS, ADC_ENOB = 12, (9.0, 9.5)
PAD_LEAK, PAD_MAX_OVER, PAD_MIN = 1e-6, 0.5, -0.5

# ---------------------------------------------------------------- chosen values (PROPOSAL)
I_TRIP_NOM = 10.0
R_S1, R_S2, R_S3 = 100e3, 806e3, 100e3       # threshold string from the 2.5 V reference, 0.1 %
STR_TOL = 0.001
R_EN_T, R_EN_B = 100e3, 200e3                # Q -> EN/UVLO divider
R_OV_PD = 1e6
R_CLR_PU = 10e3
R_PD = 4.7e3                                 # R409 / R439 (PORTn_EN) and R410 / R440 (PORTn_ARM): B04_ports.yaml after F-40 (10 k -> 8.2 k in F-39 -> 4.7 k)
R_PD_F39 = 8.2e3
R_OC_SER = 10e3                              # R411 / R441, Q read-back series resistor: B04_ports.yaml, NOT changed in F-39 / F-40 (QUESTION there)
R_OC_REC = 2.2e3                             # value recommended here (section 4.5)
FF_VIL, FF_VIH = 0.8, 2.0                    # sn74lvc1g74.md section 4 (p.6), VCC 3 to 3.6 V
FF_VOL_100UA = 0.1                           # sn74lvc1g74.md section 5 (p.7): VOL max at 100 uA, VCC 1.65 to 5.5 V
# Rows the summary lacks, read from refs/datasheets/txt/sn74lvc1g74.txt section 6.5 (p.7) and checked on the rendered page:
FF_VOL_16MA, FF_VOL_24MA = 0.4, 0.55         # VOL max at IOL 16 mA / 24 mA, VCC = 3 V
FF_VOH_16MA = 2.4                            # VOH min at IOH -16 mA, VCC = 3 V (VCC - 0.1 V at -100 uA)
EN_RISE_MAX_LM, EN_SHDN_MIN_LM = 1.32, 0.32  # LM74502 EN/UVLO rising max, V(ENF) min (lm74502.md section 5, p.5)
E9_LEAK, E9_RMAX, PAD_VIL = 120e-6, 8.2e3, 0.8   # rp2350a.md 6a (DS p.1359: "typically around 120 uA", "8.2 k or less"); VIL max section 5 (DS p.1337)
R_DIV_T, R_DIV_B, DIV_TOL = 430e3, 66.5e3, 0.001   # port voltage divider (top = 2 x 215 k in series)
R_ADC_SER = 1e3
RF_IN, CF_IN = 10.0, 22e-9                   # INA186 input filter
# ASSUMED loop for a dead short at the dock end of the harness
AWG20_MOHM_M = 1.72e-8 / 0.518e-6 * 1e3      # copper resistivity / 20 AWG area: 33.2 mohm per metre (physical constants)
R_HARNESS = 0.6 * AWG20_MOHM_M * 1e-3        # 0.3 m out and back
R_CONTACT = 2 * 10e-3                        # ASSUMED 10 mohm per pogo contact
R_LOOP = R_HARNESS + R_CONTACT + 2 * FET_RON + RSH
L_CASES = (0.25e-6, 0.5e-6, 1.0e-6, 1.5e-6)  # ASSUMED; 0.5 uH is the working value, 1.5 = with a 1 uH series choke
L_NOM = 0.5e-6
C_BUS_MIN = 80e-6                            # bulk_caps.md: at least 80 uF effective on the battery bus
R_PACK = 60e-3                               # ASSUMED B pack internal + BMS resistance


def ua(x):
    return f"{x * 1e6:.1f}"


P("# B4 pack ports: switch, current sense, latched trip, voltage sense (per port, x2)\n")
P("Generated by `state/calcs/port_switch.py`. Constants come from the files in `state/datasheets/` named in the "
  "script comments (each carries its datasheet page). ASSUMED marks a number that is not from a datasheet. "
  "Everything is a PROPOSAL for Gate 1. Requirements: PRT-004, PRT-013, PRT-015, PWR-028, PWR-029, MCU-008, "
  "MCU-009, PWR-010.\n")
P("## Changes in this revision (2026-11-30, D-018: wing packs LF-H1P6S4R2WRH-V1, six-pin Maxnetic docks)\n")
P(f"1. **Port continuous current {I_PACK:.0f} A** (was {I_PACK_OLD} A); wing pack maximum charge {I_CHG_MAX} A (was 5.6 A); cut-off \"set at >= {V_CUT_WING:.0f} V\" (was 9.2 V). "
  "The trip window is unchanged; every ratio to the pack limit in sections 2, 3 and 6 is recomputed.")
P("2. **New section 3a: dock connector loading.** Two Maxnetic pins per pole: worst-case current split from the per-pin resistance spread, and one pin open. "
  "The sentence \"the port connector rating is NOT FOUND\" is replaced by the D-018 figures (enclosure notes, not a datasheet).")
P("3. The low-voltage corner (bus down to about 7.6 V) is in `low_voltage.md` section 2: nothing in this block depends on it. "
  "The two NTC pins of each dock are in `wing_ntc.md`.\n")
P("## Changes in the previous revision (2026-11-29, after F-40)\n")
P(f"1. **PORTn_EN and PORTn_ARM pull-downs are {R_PD / 1e3:g} k** (R409, R410, R439, R440 in `B04_ports.yaml` since F-40; 10 k, then {R_PD_F39 / 1e3:g} k in F-39). "
  f"Every place that said {R_PD_F39 / 1e3:g} k follows (sections 0, 4.3, 4.4, 4.5, CONCERN 9, BOM); the flip-flop input-level table in 4.5 is recomputed: "
  f"{E9_LEAK * R_PD:.2f} V at the erratum's 120 uA, {FF_VIL - E9_LEAK * R_PD:.2f} V under the flip-flop's {FF_VIL} V low level (it was {E9_LEAK * R_PD_F39:.2f} V, over).")
P(f"2. **Read-back resistor R411 / R441: {R_OC_REC / 1e3:g} k recommended** (block file still {R_OC_SER / 1e3:g} k). The flip-flop's output-low rows at 16 and 24 mA were read from the datasheet page "
  f"(`sn74lvc1g74.txt` p.7; the summary file has only the 100 uA row). Pad voltage with Q low and the leak flowing: {FF_VOL_100UA + E9_LEAK * R_OC_SER:.2f} V with {R_OC_SER / 1e3:g} k (over the pad's {PAD_VIL} V), "
  f"{FF_VOL_100UA + E9_LEAK * R_OC_REC:.2f} V with {R_OC_REC / 1e3:g} k. Section 4.5, CONCERN 9. The earlier 4.7 k proposal is replaced.")
P("3. Nothing else is recalculated: trip thresholds, response time, fault current, standing current and voltage sense do not depend on these resistors "
  "(the enable lines rest low, section 4.4).\n")

# ---------------------------------------------------------------- 0. circuit
P("## 0. The circuit in one page\n")
P("```")
P(" VBAT bus --+--[RSH 2 mohm]--+--D Q1 S--+--S Q2 D--+-- PORT+ (harness, 0.3 m, pogo dock)")
P("            |IN+         IN-|          |SRC       |")
P("            +---INA186A2----+   LM74502 (VS = bus, GATE to both gates)   +--[SMDJ15CA bidirectional]-- GND")
P("                  |OUT  REF = 1.25 V (REF3312)                           +--[215k+215k]--+--[66.5k]-- GND")
P("                  +--[1k]--+-- PORTn_ISENSE (ADC)                                         |  100 nF")
P("                  |      100nF                                                  TLV8802 follower --[1k]-- PORTn_VSENSE (ADC)")
P("        TLV7022 window: trips when OUT > 2.25 V or OUT < 0.25 V (string from REF3325 2.5 V)")
P("        OUTA + OUTB (open drain) --+-- CLR_N --[10k]-- RESET_N of TPS3840PL29 (push-pull, low below 2.9 V)")
P("                                   |")
P(f"        SN74LVC1G74:  D = PORTn_EN ({R_PD / 1e3:g}k to GND)   CLK = PORTn_ARM ({R_PD / 1e3:g}k to GND)   PRE_N = 3V3")
P("                      Q  --[100k]--+-- LM74502 EN/UVLO      Q also = PORTn_OC_N read-back (low = off / tripped)")
P("                                 [200k] to GND")
P("                      Q-bar ------- LM74502 OV (1 M to GND): high = gate off within 1 us max")
P("```")
P("Shared by both ports: REF3312 (1.25 V), REF3325 (2.5 V) + the 100 k / 806 k / 100 k string, TPS3840PL29, one TLV8802 (dual).")
P("The shunt is on the **bus side** of the FETs. The LM74502 EN divider and the OV pin are the only things the latch drives.\n")

# ---------------------------------------------------------------- 1. shunt position
P("## 1. Where the shunt sits\n")
P("| Position | Amplifier inputs see | Reversed pack (-14.6 V on the port) | Inductive kick | Standing drain | Verdict |")
P("|---|---|---|---|---|---|")
src_rev = -VBUS[2] + 0.7
P(f"| **Bus side of Q1 (chosen)** | the bus, {VBUS[0]} to {VBUS[2]} V, always | inputs stay at the bus voltage | inputs see only the "
  f"bus, clamped by the bus TVS at {BUS_TVS_VC} V = {BUS_TVS_VC / CM_ABS * 100:.0f} % of the {CM_ABS:.0f} V abs max | "
  f"2 x {IB_INA[1] * 1e9:.0f} nA max, port on or off | OK |")
P(f"| Between the FETs (SRC node) | SRC, which follows the lower drain | SRC goes to about {src_rev:.1f} V through Q2's body diode: "
  f"outside the -0.3 V limit | SRC follows the port negative | same | rejected |")
P(f"| Port side of Q2 | the port node | -14.6 V directly on the inputs: 14.3 V outside the -0.3 V abs min; the 5 mA note would "
  f"need {14.3 / 5e-3 / 1e3:.1f} k per input against TI's 1 k limit | sees the full port clamp voltage, both signs | zero from the bus when off | rejected |")
P("")
P(f"The earlier objection to the bus side (150 uA of INA181 bias from the bus, `ina181.md` CONCERN 1) does not apply to the INA186: "
  f"bias is {IB_INA[0] * 1e9:.1f} nA typ / {IB_INA[1] * 1e9:.0f} nA max per input.\n")

# ---------------------------------------------------------------- 2. sense scale
P("## 2. Current sense scale (MCU-009)\n")
scale = RSH * G
lin_pos = [(v - VSP - VR12) / scale for v in V3]
lin_neg = (VR12 - VZL) / scale
P("| Item | Value | Source |\n|---|---|---|")
P(f"| Shunt | {RSH * 1e3:.0f} mohm 1 %, 2512, {RSH_P:.0f} W at 70 C | `shunt_wsl2512.md` |")
P(f"| Gain | {G:.0f} V/V (INA186A2) | `ina186.md` |")
P(f"| Output scale | **{scale * 1e3:.0f} mV per A**, zero current = {VR12} V | calc |")
P(f"| Sign | IN+ on the bus end: bus to pack (charging the B pack) reads above {VR12} V | choice |")
P(f"| Linear range, charge direction | +{lin_pos[0]:.1f} A at a {V3[0]} V rail, +{lin_pos[1]:.1f} A at {V3[1]} V | swing to VS {VSP * 1e3:.0f} mV max |")
P(f"| Linear range, discharge direction | -{lin_neg:.1f} A | zero-current output {VZL * 1e3:.0f} mV max |")
for i in (I_CHG_MAX, I_PACK, I_TRIP_NOM, 10.6):
    P(f"| Shunt power at {i} A | {i * i * RSH * 1e3:.0f} mW ({i * i * RSH / RSH_P * 100:.0f} % of rating) | calc |")
lsb = V3[1] / 2 ** ADC_BITS
P(f"| ADC 12-bit LSB | {lsb * 1e3:.2f} mV = {lsb / scale * 1e3:.0f} mA | `rp2350b.md` |")
for e in ADC_ENOB:
    P(f"| Effective resolution at ENOB {e} | {V3[1] / 2 ** e * 1e3:.2f} mV = **{V3[1] / 2 ** e / scale * 1e3:.0f} mA** | `rp2350b.md` |")
off_a = (VOS + VOS_DRIFT * DT) / RSH
P(f"| Zero error of the amplifier | +/-{off_a * 1e3:.0f} mA (50 uV + 0.5 uV/C x {DT:.0f} C) | `ina186.md` |")
P(f"| Gain error at {I_PACK} A | +/-{(G_ERR + RSH_TOL + RSH_TCR * DT) * I_PACK * 1e3:.0f} mA (amp 1 %, shunt 1 % + 275 ppm/C) | calc |")
P(f"| ADC filter | 1 k + 100 nF after the comparator tap; pad leakage 1 uA x 1 k = 1 mV = {1e-3 / scale * 1e3:.0f} mA | `rp2350a.md` |")
P("")
P("The B-pack charge cut-off of 225 mA (SPEC 1.1) is 22.5 mV: readable with averaging, unlike with the INA181 (+/-0.25 A offset).\n")

# ---------------------------------------------------------------- 3. trip thresholds
P("## 3. Hardware trip thresholds, both directions (PRT-015)\n")
k_hi = (R_S2 + R_S3) / (R_S1 + R_S2 + R_S3)
k_lo = R_S3 / (R_S1 + R_S2 + R_S3)
vth_hi, vth_lo = VR25 * k_hi, VR25 * k_lo
P(f"Thresholds come from the 2.5 V reference through a {R_S1 / 1e3:.0f} k / {R_S2 / 1e3:.0f} k / {R_S3 / 1e3:.0f} k string "
  f"({VR25 / (R_S1 + R_S2 + R_S3) * 1e6:.1f} uA): VTH_HI = {vth_hi:.4f} V, VTH_LO = {vth_lo:.4f} V. The amplifier zero is the 1.25 V "
  f"reference. Neither depends on the 3.3 V rail.\n")
P(f"Nominal trip: **+{(vth_hi - VR12) / scale:.2f} A** (bus to pack) and **-{(VR12 - vth_lo) / scale:.2f} A** (pack to bus).\n")


def trip_range(sign):
    vals = []
    ref_e = REF_ACC + REF_DRIFT * DT
    for s in itertools.product((-1, 1), repeat=8):
        r1 = R_S1 * (1 + s[0] * STR_TOL)
        r2 = R_S2 * (1 - s[0] * STR_TOL * 0)          # middle resistor has almost no leverage; keep nominal
        r3 = R_S3 * (1 + s[1] * STR_TOL)
        k = (r2 + r3) / (r1 + r2 + r3) if sign > 0 else r3 / (r1 + r2 + r3)
        vth = VR25 * (1 + s[2] * ref_e) * k
        vref = VR12 * (1 + s[3] * ref_e)
        vcmp = s[4] * (CMP_VOS + CMP_HYST / 2)
        g = G * (1 + s[5] * (G_ERR + G_DRIFT * DT))
        rsh = RSH * (1 + s[6] * (RSH_TOL + RSH_TCR * DT))
        vos = s[7] * (VOS + VOS_DRIFT * DT)
        vals.append(sign * ((vth + vcmp - vref) / g - vos) / rsh)
    return min(vals), max(vals)


tr_pos, tr_neg = trip_range(+1), trip_range(-1)
P("| Direction | Nominal | Min | Max | Terms in the min/max |\n|---|---|---|---|---|")
P(f"| Bus to pack (charge) | {(vth_hi - VR12) / scale:.2f} A | {tr_pos[0]:.2f} A | {tr_pos[1]:.2f} A | references +/-0.15 % and 30 ppm/C, "
  f"string 0.1 %, comparator offset 8 mV + half of 15 mV hysteresis, gain 1 % + 10 ppm/C, shunt 1 % + 275 ppm/C, amp offset 50 uV + drift; "
  f"all at their worst together over +/-{DT:.0f} C |")
P(f"| Pack to bus (discharge) | {(VR12 - vth_lo) / scale:.2f} A | {tr_neg[0]:.2f} A | {tr_neg[1]:.2f} A | same |")
I_TRIP_MIN, I_TRIP_MAX = min(tr_pos[0], tr_neg[0]), max(tr_pos[1], tr_neg[1])
P("")
P("Why 10 A:")
P(f"- Above normal use: the lowest possible trip, {I_TRIP_MIN:.2f} A, is {I_TRIP_MIN / I_PACK:.2f} x the {I_PACK:.0f} A pack limit and "
  f"{I_TRIP_MIN / I_CHG_MAX:.2f} x the {I_CHG_MAX} A maximum charge current (D-018). Overloads between {I_PACK:.0f} and {I_TRIP_MIN:.1f} A are for "
  f"firmware (ADC) and the pack's own protection; the hardware trip is for shorts.")
P(f"- Below the main fuse: the highest possible trip, {I_TRIP_MAX:.2f} A, acts in microseconds (section 5). A 10 to 15 A blade fuse "
  f"needs seconds at these currents (fuse datasheet not in the repo yet: the time-current curve is NOT FOUND and must be checked when "
  f"the fuse is chosen). The discharge direction does not pass through the main fuse at all.")
P(f"- Parts: FET continuous rating 350 A; shunt at {I_TRIP_MAX:.1f} A is {I_TRIP_MAX ** 2 * RSH / RSH_P * 100:.0f} % of 1 W; "
  f"both linear-range ends ({lin_pos[0]:.1f} A, -{lin_neg:.1f} A) are beyond the trip, so the comparator always sees a valid signal. "
  "Dock connector: section 3a.\n")

# ---------------------------------------------------------------- 3a. dock connector loading (D-018)
P("## 3a. Dock connector loading: two pins per pole (D-018 item 7)\n")
P(f"Six-pin Mill-Max Maxnetic per dock: 2 pins for port +, 2 for GND, 2 for the wing pack's NTC. Per pin: {DOCK_I30:.0f} A at a 30 C rise, {DOCK_IDER} A de-rated, "
  f"{DOCK_RMAX * 1e3:.0f} mohm maximum. **These are the enclosure session's figures as recorded in DECISIONS.md D-018, not a datasheet in this repo; the maker makes no statement on paralleling pins.** "
  f"Rule used: 80 % of the de-rated figure = {0.8 * DOCK_IDER:.2f} A per pin.\n")
P("Model: the two pins of a pole are in parallel between two copper areas, so the current divides inversely to the two contact resistances [calc]. "
  f"**Assumption (stated, not sourced): a mated pin is anywhere between {DOCK_RMIN_ASSUMED * 1e3:.0f} mohm and the {DOCK_RMAX * 1e3:.0f} mohm maximum.** No minimum is given anywhere; "
  "the table shows what other minima would do. Wire and copper in series with each pin would even the split out; none is counted (worst case).\n")
rows = []
for rmin in (DOCK_RMAX, 15e-3, DOCK_RMIN_ASSUMED, 5e-3, 2.5e-3):
    for i in (I_PACK,):
        ihot = i * DOCK_RMAX / (DOCK_RMAX + rmin)
        rpar = DOCK_RMAX * rmin / (DOCK_RMAX + rmin)
        rows.append((rmin, ihot, rpar))
P(f"| Lower pin resistance (the other at {DOCK_RMAX * 1e3:.0f} mohm) | Current in the better pin at {I_PACK:.0f} A | Of {DOCK_IDER} A de-rated | Of {DOCK_I30:.0f} A (30 C rise) | 80 % rule ({0.8 * DOCK_IDER:.2f} A) | Loss in the pole (two poles carry the current) |")
P("|---|---|---|---|---|---|")
for rmin, ihot, rpar in rows:
    tag = " (both equal)" if rmin == DOCK_RMAX else (" **(ASSUMED spread)**" if rmin == DOCK_RMIN_ASSUMED else "")
    P(f"| {rmin * 1e3:g} mohm{tag} | {ihot:.2f} A | {ihot / DOCK_IDER * 100:.0f} % | {ihot / DOCK_I30 * 100:.0f} % | {'inside' if ihot <= 0.8 * DOCK_IDER else 'OVER'} | {I_PACK ** 2 * rpar * 1e3:.0f} mW |")
P(f"| **one pin open** (only a {DOCK_RMAX * 1e3:.0f} mohm pin left) | **{I_PACK:.2f} A** | **{I_PACK / DOCK_IDER * 100:.0f} %** | {I_PACK / DOCK_I30 * 100:.0f} % | **OVER** | {I_PACK ** 2 * DOCK_RMAX * 1e3:.0f} mW |")
P("")
i_split = I_PACK * DOCK_RMAX / (DOCK_RMAX + DOCK_RMIN_ASSUMED)
r_edge = DOCK_RMAX * (I_PACK / (0.8 * DOCK_IDER) - 1)
P(f"- **Worst-case split on the assumed spread: {i_split:.1f} A in one pin = {i_split / DOCK_IDER * 100:.0f} % of the de-rated figure, {i_split / DOCK_I30 * 100:.0f} % of the 30 C-rise figure: inside the 80 % rule.** "
  f"It stays inside as long as the better pin is not below {r_edge * 1e3:.1f} mohm while the other is at {DOCK_RMAX * 1e3:.0f} mohm [calc]; a pin can be that good, so the pass rests on the assumption.")
P(f"- **One pin open: {I_PACK:.0f} A in the remaining pin = {I_PACK / DOCK_IDER * 100:.0f} % of the de-rated figure** ({I_PACK / DOCK_I30 * 100:.0f} % of the 30 C-rise figure): under the rating, over the 80 % rule. "
  "Not destructive on these figures, but nothing on the board can see it: the port voltage sense and the shunt are both on the board side of the dock, "
  f"and the extra drop ({I_PACK * DOCK_RMAX * 1e3:.0f} mV per pole instead of {I_PACK * DOCK_RMAX * DOCK_RMIN_ASSUMED / (DOCK_RMAX + DOCK_RMIN_ASSUMED) * 1e3:.0f} mV) is on the pack side of it.")
P(f"- Charge direction: {I_CHG_MAX} A maximum is {I_CHG_MAX / DOCK_IDER * 100:.0f} % of one pin even with the other open.")
P(f"- Fault: up to {I_TRIP_MAX:.1f} A before the trip acts and the peak of section 5 for microseconds. A short-time rating for the pins is NOT FOUND.")
P("- **This is current sharing between parallel contacts, which the project's rules do not allow without an exception** (D-018 item 7: for Adi). "
  "The maker's silence on paralleling, the missing minimum resistance and magnetic (not latched) retention are the reasons it is an exception and not a pass.")
P(f"- Board side of the dock (J401 / J431, still \"TBD\" in `B04_ports.yaml`): whatever header takes the dock harness needs {I_PACK:.0f} A within 80 % of its rating per circuit, or two circuits per pole with the same caveat.\n")

# ---------------------------------------------------------------- 4. latch
P("## 4. The latch (PRT-015, MCU-008)\n")
P("SN74LVC1G74, function table from the datasheet (p.10), with PRE_N tied to 3V3:\n")
P("| CLR_N (trip or 3.3 V rail low) | PORTn_ARM (CLK) | PORTn_EN (D) | Q -> EN | Q-bar -> OV | Port |")
P("|---|---|---|---|---|---|")
P("| L | any | any | L | H | **OFF**, whatever the MCU does |")
P("| H | rising edge | H | H | L | ON |")
P("| H | rising edge | L | L | H | OFF |")
P("| H | low, high, or falling | any | holds | holds | no change |")
P("")
P("CLR_N is the wire-OR of the two comparator outputs, pulled up through 10 k to the RESET_N output of the TPS3840PL29 "
  "(push-pull). When the rail is below the supervisor threshold the pull-up source itself is low, so CLR_N is low.\n")

# EN divider numbers
rth = R_EN_T * R_EN_B / (R_EN_T + R_EN_B)


def v_en(vq, isink):
    return (vq / R_EN_T - isink) * rth


vq_cannot = EN_R[0] / (R_EN_B / (R_EN_T + R_EN_B))
P("### 4.1 EN divider (Q through 100 k, 200 k to GND)\n")
P("| Condition | EN/UVLO voltage | Limit | OK |\n|---|---|---|---|")
vq_lo = SUP_VIT[0] - FF_VOH_DROP
P(f"| Q high, rail at the lowest value the supervisor allows ({SUP_VIT[0]} V), EN sink 5 uA max | {v_en(vq_lo, EN_SINK[1]):.2f} V | "
  f">= {EN_R[2]} V (max rising threshold) | {'yes' if v_en(vq_lo, EN_SINK[1]) >= EN_R[2] else 'NO'} |")
P(f"| Q high, rail {V3[1]} V, sink 3 uA typ | {v_en(V3[1] - 0.0, EN_SINK[0]):.2f} V | >= {EN_R[2]} V | yes |")
P(f"| Q high but rail below {vq_cannot:.2f} V, sink taken as 0 | < {EN_R[0]} V | min rising threshold {EN_R[0]} V | port cannot turn on |")
P(f"| Q low | 0 V (200 k + the pin's own sink) | < {EN_SHDN_MIN} V for the 1 uA shutdown state | yes |")
i_en_on = (V3[1] - v_en(V3[1], EN_SINK[0])) / R_EN_T
i_en_on_max = (V3[2] - v_en(V3[2], EN_SINK[1])) / R_EN_T
P("")
P(f"Current from Q while the port is on: {ua(i_en_on)} uA typ, {ua(i_en_on_max)} uA max. The flip-flop works from "
  f"{FF_VCC_MIN} V and the port cannot turn on below {vq_cannot:.2f} V of rail, so there is no rail voltage at which an undefined "
  f"flip-flop could enable a port.\n")

P("### 4.2 Power-up of the 3.3 V rail, slow ramp\n")
P("| Rail voltage | What holds the port off | Source |\n|---|---|---|")
P(f"| 0 to {SUP_VPOR} V | nothing is powered; EN cannot exceed 0.67 x rail = {SUP_VPOR * 0.667:.2f} V | divider |")
P(f"| {SUP_VPOR} to {FF_VCC_MIN} V | supervisor output is valid and low from {SUP_VPOR} V (VPOR max, PL version); flip-flop not yet "
  f"guaranteed, but EN <= {FF_VCC_MIN * 0.667:.2f} V < {EN_R[0]} V | `tps3840.md`, 4.1 |")
P(f"| {FF_VCC_MIN} V to release | supervisor holds CLR_N low: Q = L, Q-bar = H (OV high as well) | `sn74lvc1g74.md` p.10 |")
P(f"| release: {SUP_VIT[0] + 0.075:.2f} to {SUP_VIT_REL_MAX} V, plus up to {(SUP_TSTRT_MAX + SUP_TD_MAX) * 1e6:.0f} us | CLR_N goes high. "
  f"Q stays L: only a rising edge on ARM with EN high can set it | function table |")
for sr in (0.1, 1.0):
    P(f"| ramp at {sr} V/ms | {SUP_VIT_REL_MAX / sr:.0f} ms from 0 V to release; the sequence above does not depend on the rate "
      f"(supervisor condition: slew <= 100 mV/us) | `tps3840.md` |")
P("")
P(f"Brown-out: if the rail falls below {SUP_VIT[0]} to {SUP_VIT[2]} V for longer than about 10 us, CLR_N goes low after "
  f"{SUP_TPHL[0] * 1e6:.0f} us typ / {SUP_TPHL[1] * 1e6:.0f} us max and both ports open. The references need 2.7 V (REF3325) and the "
  f"supervisor trips above that, so the trip thresholds are valid whenever a port can be on.\n")

P("### 4.3 Cases\n")
P("| Case | Result | Why |\n|---|---|---|")
P(f"| MCU blank or absent | OFF | POR clears Q; EN and ARM pads are high-impedance with {R_PD / 1e3:g} k to GND; no clock edge, D low. Pad input enable is clear after reset, so the E9 leak is absent (section 4.5) |")
P("| One GPIO floats or glitches: PORTn_EN | no change | D is only sampled on an ARM rising edge |")
P("| One GPIO floats or glitches: PORTn_ARM | port turns **OFF** (or stays off) | D rests low, so any stray clock edge loads a 0 |")
P(f"| One GPIO floats or glitches: PORTn_OC_N | no change | it is a read-back of Q through a series resistor ({R_OC_SER / 1e3:g} k as drawn, {R_OC_REC / 1e3:g} k recommended); a pad driven the wrong way cannot move Q or EN (section 4.5, CONCERN 9) |")
P("| MCU hangs with PORTn_EN high, then a short | OFF and stays off | trip clears Q; EN high alone cannot set it again; it would take a second fault (an ARM edge) |")
P("| MCU resets (watchdog, RUN low) while a port is on | port **stays ON** | pads go high-impedance, no clock edge. Deliberate: see CONCERN 8 |")
P("| Trip while the MCU is healthy | OFF, PORTn_OC_N reads low although firmware believes ON | firmware logs it and decides whether to re-arm |")
P("| 3.3 V rail dips below 2.9 V | both ports OFF | supervisor |")
P("")
P("### 4.4 Arm, re-arm and turn-off sequences (firmware)\n")
P("Arm / re-arm: (1) read PORTn_OC_N low; (2) read PORTn_ISENSE = zero +/- 0.1 A and PORTn_VSENSE inside the window of section 8; "
  "(3) PORTn_EN high; (4) PORTn_ARM high for >= 1 us (flip-flop needs 2.7 ns), then low; (5) PORTn_EN low; (6) wait 20 ms "
  f"(LM74502 start: {T_DRV_EN * 1e3:.1f} ms before the gate moves, then section 6); (7) read PORTn_OC_N high and the current. "
  "After a trip: wait >= 1 s, at most 3 attempts, then leave the port off and report.\n")
P(f"Turn off: PORTn_EN low (its resting state), pulse PORTn_ARM. Between operations both lines rest low, so the {R_PD / 1e3:g} k pull-downs "
  f"carry no standing current. While a line is driven high it takes {V3[1] / R_PD * 1e3:.2f} mA ({V3[2] / R_PD * 1e3:.2f} mA at the highest rail) [calc], for the microseconds of step (3) to (5).\n")
P("### 4.5 Pull-downs and the read-back resistor against RP2350 erratum E9\n")
P(f"`rp2350a.md` 6a (DS p.1359, p.1360): on stepping A2 a pad whose input buffer is on and whose voltage is between VIL and VIH sources \"typically around 120 uA\" "
  f"and holds itself at about 2.2 V; \"a low impedance source of {E9_RMAX / 1e3:g} k or less will overcome\" it. No maximum for the current and no resulting pad voltage are given. "
  f"The leak is absent after POR or a RUN reset (input enable clear). Flip-flop input levels at VCC 3 to 3.6 V: low below {FF_VIL} V, high above {FF_VIH} V (`sn74lvc1g74.md` section 4, p.6). "
  f"RP2350 pad VIL {PAD_VIL} V (`rp2350a.md` section 5, DS p.1337).\n")
P("**Flip-flop inputs D and CLK (pull-downs R409 / R439, R410 / R440)**\n")
P(f"| Pull-down | Meets \"{E9_RMAX / 1e3:g} k or less\" | Pad = D or CLK voltage if 120 uA flowed [calc] | Against the flip-flop's {FF_VIL} V low level | Leak the resistor can carry before {FF_VIL} V [calc] | Current while the MCU drives the line high (3.3 / {V3[2]} V) |\n|---|---|---|---|---|---|")
for r, tag in ((10e3, " (before F-39)"), (R_PD_F39, " (F-39)"), (R_PD, " (as drawn, F-40)")):
    v = E9_LEAK * r
    P(f"| {r / 1e3:g} k{tag} | {'yes' if r <= E9_RMAX else 'NO'} | {v:.2f} V | {'under by ' + f'{FF_VIL - v:.2f} V' if v < FF_VIL else '**over by ' + f'{v - FF_VIL:.2f} V**'} | "
      f"{FF_VIL / r * 1e6:.0f} uA ({FF_VIL / r / E9_LEAK:.2f} x the typical figure) | {V3[1] / r * 1e3:.2f} / {V3[2] / r * 1e3:.2f} mA |")
P("")
P(f"- **D and CLK with {R_PD / 1e3:g} k: {E9_LEAK * R_PD:.2f} V if the full 120 uA flowed, {FF_VIL - E9_LEAK * R_PD:.2f} V under the flip-flop's guaranteed low.** With 1 % on the resistor {E9_LEAK * R_PD * 1.01:.2f} V. "
  f"The pull-down holds the level up to a leak of {FF_VIL / R_PD * 1e6:.0f} uA; the erratum gives 120 uA as typical and no maximum, so the margin is {FF_VIL / R_PD / E9_LEAK:.2f} x on a typical-only figure. "
  f"With {R_PD_F39 / 1e3:g} k the pad sat at {E9_LEAK * R_PD_F39:.2f} V, inside the undefined band ({FF_VIL} to {FF_VIH} V).")
P("- What a level inside the band would do: on CLK it is a clock edge; with D resting low it loads a 0 and turns the port OFF (section 4.3), the safe direction. Both lines in the band at once could set the latch. "
  "The flip-flop's own input current (5 uA max, `sn74lvc1g74.md` p.7) adds "
  f"{5e-6 * R_PD * 1e3:.0f} mV at most.")
P(f"- Cost: {V3[1] / R_PD * 1e3:.2f} mA ({V3[2] / R_PD * 1e3:.2f} mA at the highest rail) while a line is driven high, which is only during the arm pulse (section 4.4); nothing at rest. "
  "Firmware measure that costs nothing: keep the input buffer off on these two output-only pins (`gpio_map.md` rule 1), which removes the leak on any stepping. Bench check on an A2 part is still owed (F-40).\n")
P("**Q read-back (series resistor R411 / R441 between Q and the MCU input PORTn_OC_N)**\n")
P(f"PORTn_OC_N is an MCU input: its buffer is on while it is read, so the leak can flow whenever Q is low (port off or tripped). The leak current runs through the series resistor into Q, "
  f"so the pad sits at VOL(Q) + 120 uA x R. Output-low figures of the SN74LVC1G74 (`refs/datasheets/txt/sn74lvc1g74.txt` section 6.5, p.7, MAX column, checked on the rendered page): "
  f"{FF_VOL_100UA} V at 100 uA (VCC 1.65 to 5.5 V), {FF_VOL_16MA} V at 16 mA and {FF_VOL_24MA} V at 24 mA (VCC = 3 V). Output-high: VCC - 0.1 V at -100 uA, {FF_VOH_16MA} V at -16 mA (VCC = 3 V). "
  f"Between the 100 uA and 16 mA rows there is no figure; a straight line gives {FF_VOL_100UA + (FF_VOL_16MA - FF_VOL_100UA) * (E9_LEAK - 100e-6) / (16e-3 - 100e-6):.3f} V at 120 uA [calc, interpolation], "
  f"so {FF_VOL_100UA} V is used and the 16 mA row is the bound for the wrong-drive case.\n")
P(f"| R411 / R441 | Pad with Q low, 120 uA flowing [calc] | Against the pad's {PAD_VIL} V VIL | Leak it tolerates before {PAD_VIL} V [calc] | Current if firmware wrongly drives the pad against Q ({V3[2]} V rail) |\n|---|---|---|---|---|")
for r, tag in ((R_OC_SER, " (as drawn)"), (E9_RMAX, ""), (4.7e3, " (earlier proposal)"), (R_OC_REC, " (**recommended**)"), (1.0e3, "")):
    v = FF_VOL_100UA + E9_LEAK * r
    i_tol = (PAD_VIL - FF_VOL_100UA) / r
    i_wrong = V3[2] / r
    en_lo = FF_VOL_16MA * R_EN_B / (R_EN_T + R_EN_B)
    en_hi = FF_VOH_16MA * R_EN_B / (R_EN_T + R_EN_B)
    P(f"| {r / 1e3:g} k{tag} | {v:.2f} V | {'under by ' + f'{PAD_VIL - v:.2f} V' if v < PAD_VIL else '**over by ' + f'{v - PAD_VIL:.2f} V**'} | {i_tol * 1e6:.0f} uA ({i_tol / E9_LEAK:.2f} x typ) | "
      f"{i_wrong * 1e3:.2f} mA |")
P("")
v_rec = FF_VOL_100UA + E9_LEAK * R_OC_REC
P(f"- **As drawn, {R_OC_SER / 1e3:g} k does not work on numbers: {FF_VOL_100UA + E9_LEAK * R_OC_SER:.2f} V with Q low, above the pad's {PAD_VIL} V.** The pad can stay in the leak region and a tripped port can read as still on. "
  f"{E9_RMAX / 1e3:g} k meets only the erratum's wording ({FF_VOL_100UA + E9_LEAK * E9_RMAX:.2f} V).")
P(f"- **Recommended: {R_OC_REC / 1e3:g} k 1 %.** Pad at {v_rec:.2f} V with Q low and 120 uA flowing, {PAD_VIL - v_rec:.2f} V under VIL; it still reads low with a leak of {(PAD_VIL - FF_VOL_100UA) / R_OC_REC * 1e6:.0f} uA, "
  f"{(PAD_VIL - FF_VOL_100UA) / R_OC_REC / E9_LEAK:.1f} times the typical figure (4.7 k: {(PAD_VIL - FF_VOL_100UA) / 4.7e3 * 1e6:.0f} uA, {(PAD_VIL - FF_VOL_100UA) / 4.7e3 / E9_LEAK:.2f} x). "
  "Since the erratum gives no maximum, the value with the larger factor is taken.")
P(f"- What the resistor is there for is kept: a pad wrongly configured as an output drives {V3[2] / R_OC_REC * 1e3:.2f} mA into or out of Q. That is a tenth of the 16 mA rows, "
  f"so Q stays below {FF_VOL_16MA} V or above {FF_VOH_16MA} V [datasheet bound at 16 mA, VCC 3 V] and the EN/UVLO divider keeps its state: at most {FF_VOL_16MA * R_EN_B / (R_EN_T + R_EN_B):.2f} V when Q is low "
  f"(LM74502 stays in shutdown below {EN_SHDN_MIN_LM} V, `lm74502.md` p.5), at least {FF_VOH_16MA * R_EN_B / (R_EN_T + R_EN_B):.2f} V when Q is high (on above {EN_RISE_MAX_LM} V). "
  f"The wrong drive cannot move the port either way; it only defeats the read-back, as before. 1 k would also pass ({V3[2] / 1e3 * 1e3:.1f} mA) but gains nothing that is needed.")
P(f"- Q high (port on): the pad is at VCC - 0.1 V or better through {R_OC_REC / 1e3:g} k with no DC load; the leak, if any, flows in the helping direction. No standing current in either state.")
P("- Still owed: a bench check on an A2 part that Q low reads low, and firmware that enables the pad's input buffer only for the read (the erratum's own workaround).\n")


# ---------------------------------------------------------------- 5. response time and fault current
P("## 5. Trip response time and the current reached (PRT-015)\n")
t_filter = 2 * RF_IN * CF_IN


def simulate(L, bw, sr, i0, i_trip, r=R_LOOP, v=VBUS[2], dt=5e-9):
    """Dead short applied at t=0 with the port on. Returns (t_detect, t_off, i_peak, charge)."""
    tau_a, tau_f = 1 / (2 * math.pi * bw), t_filter
    i, f, y, t, q = i0, i0 * scale, i0 * scale, 0.0, 0.0
    t_det = None
    t_after = CMP_TPD + FF_TPD + T_OV_OFF
    while True:
        i += (v - i * r) / L * dt
        f += (i * scale - f) / tau_f * dt
        dy = (f - y) / tau_a * dt
        dy = max(-sr * dt, min(sr * dt, dy))
        y += dy
        t += dt
        q += i * dt
        if t_det is None and y >= i_trip * scale:
            t_det = t
        if t_det is not None and t >= t_det + t_after:
            return t_det, t, i, q
        if t > 200e-6:
            return None, t, i, q


def tvs_v(i, vc=TVS_VC, ipp=TVS_IPP):
    return TVS_VBR[1] + (vc - TVS_VBR[1]) * i / ipp


P("Chain, typical unless marked: input filter 10 ohm + 22 nF (time constant "
  f"{t_filter * 1e6:.2f} us); INA186 modelled as one pole at {BW_INA / 1e3:.0f} kHz with a {SR_INA / 1e6:.1f} V/us slew limit "
  f"(both TYPICAL, no maximum in the datasheet); comparator {CMP_TPD * 1e6:.2f} us typ; flip-flop {FF_TPD * 1e9:.1f} ns max; "
  f"LM74502 OV pin to gate off {T_OV_OFF * 1e6:.0f} us MAX (the EN pin alone would be {T_EN_OFF * 1e6:.0f} us typ with no maximum, "
  "which is why Q-bar drives OV).\n")
P(f"ASSUMED fault: a dead short at the dock end of the harness while the port is ON, fed from a stiff {VBUS[2]} V bus. Loop resistance "
  f"{R_LOOP * 1e3:.0f} mohm = harness {R_HARNESS * 1e3:.0f} (0.6 m of 20 AWG at {AWG20_MOHM_M:.1f} mohm/m) + contacts "
  f"{R_CONTACT * 1e3:.0f} (ASSUMED) + FETs {2 * FET_RON * 1e3:.1f} + shunt {RSH * 1e3:.0f}. **Loop inductance ASSUMED 0.5 uH** "
  f"(two 20 AWG wires about 3 mm apart are about 0.8 uH/m; 0.3 m plus dock and board). Trip level taken at its maximum, {I_TRIP_MAX:.2f} A.\n")
P("| Loop L (ASSUMED) | Start current | Detect after | Gate off after | **Peak current** | Energy 0.5 L I^2 | Charge taken from the bus | "
  f"Bus sag on {C_BUS_MIN * 1e6:.0f} uF | Port TVS voltage at the peak | Q1 VDS = bus + clamp |")
P("|---|---|---|---|---|---|---|---|---|---|")
sim_nom = None
for L in L_CASES:
    for i0 in (0.0, I_PACK):
        td, toff, ipk, q = simulate(L, BW_INA, SR_INA, i0, I_TRIP_MAX)
        vt = tvs_v(ipk)
        note = "" if ipk <= TVS_IPP else " (beyond the 123 A test point: extrapolated)"
        if L == L_NOM and i0 == 0.0:
            sim_nom = (td, toff, ipk, q)
        P(f"| {L * 1e6:.2f} uH | {i0:.1f} A | {td * 1e6:.1f} us | {toff * 1e6:.1f} us | **{ipk:.0f} A** | {0.5 * L * ipk ** 2 * 1e3:.1f} mJ | "
          f"{q * 1e3:.2f} mC | {q / C_BUS_MIN:.1f} V | {vt:.1f} V{note} | {VBUS[2] + vt:.1f} V = {(VBUS[2] + vt) / FET_VDS * 100:.0f} % of 40 V |")
P("")
td181, toff181, ipk181, q181 = simulate(L_NOM, BW_181, SR_181, 0.0, I_TRIP_MAX)
P(f"For comparison, the same fault at 0.5 uH with the faster INA181A2 ({BW_181 / 1e3:.0f} kHz, {SR_181 / 1e6:.0f} V/us): gate off after "
  f"{toff181 * 1e6:.1f} us at {ipk181:.0f} A. The low-power amplifier costs about {sim_nom[2] / ipk181:.1f} x the peak current and saves "
  f"about 0.2 mA per port (section 9).\n")
P("TVS voltage model: straight line from VBR max (18.5 V at 1 mA) to VC (24.4 V at 123 A, 10/1000 us), extended beyond 123 A. "
  "The real pulse lasts microseconds, so the datasheet 10/1000 us clamp voltage is pessimistic for heating but the slope is all the "
  "datasheet gives.\n")
P(f"Limits these peaks are compared with: FET pulsed drain current {FET_IDM:.0f} A; FET avalanche rating {FET_IAS:.0f} A / "
  f"{FET_EAS * 1e3:.0f} mJ (one point, at 0.1 mH); FET VDS {FET_VDS:.0f} V; shunt pulse: {sim_nom[2]:.0f} A for {sim_nom[1] * 1e6:.0f} us is "
  f"{sim_nom[2] ** 2 * RSH * sim_nom[1] * 1e3 / 2:.1f} mJ.\n")

P("### 5.1 What clamps what when the FETs open on a fault\n")
P("| Fault direction | Node that kicks | Clamp | Stress | Limit | Margin |\n|---|---|---|---|---|---|")
vt_nom = tvs_v(sim_nom[2])
P(f"| Bus to port (short on the port or harness) | port node goes **negative** (harness inductance keeps the current flowing) | port TVS, "
  f"bidirectional, conducts at -{TVS_VBR[0]} to -{TVS_VBR[1]} V | port about -{vt_nom:.1f} V at {sim_nom[2]:.0f} A; SRC follows through "
  f"Q2's body diode; **Q1 VDS = {VBUS[2] + vt_nom:.1f} V** | Q1 {FET_VDS:.0f} V abs max; LM74502 SRC {SRC_MIN_AT(VBUS[2]):.1f} V | "
  f"Q1: **{(1 - (VBUS[2] + vt_nom) / FET_VDS) * 100:.0f} %** (rule asks 20 %); SRC: ample |")
P(f"| same | bus node | bus bulk capacitance (>= {C_BUS_MIN * 1e6:.0f} uF) and the bus TVS | bus sags, then recovers; no overshoot unless "
  f"the battery harness was carrying the fault current | INA186 inputs {CM_REC:.0f} V | bus TVS clamp {BUS_TVS_VC} V = {BUS_TVS_VC / CM_REC * 100:.0f} % |")
i_rev = VBUS[2] / (R_PACK + R_HARNESS + R_CONTACT + 2 * FET_RON + RSH)
P(f"| Port to bus (pack feeding a shorted bus) | port node goes **positive** above the pack voltage | port TVS at +{TVS_VBR[0]} to "
  f"+{TVS_VC} V | Q2 VDS <= {TVS_VC} V (bus near 0 V); prospective current {i_rev:.0f} A with an ASSUMED {R_PACK * 1e3:.0f} mohm pack | Q2 "
  f"{FET_VDS:.0f} V | {(1 - TVS_VC / FET_VDS) * 100:.0f} % |")
P("")
P("**Is a port TVS needed? Yes, and it must be bidirectional.** A reversed pack puts -14.6 V on the port; a unidirectional TVS or "
  "any diode to ground would conduct the pack's short-circuit current until the polyswitch opens. So the negative clamp cannot be lower "
  f"than about 16.7 V, and Q1 must stand the bus voltage plus that clamp. With a reversed pack sitting on an OFF port, Q1 sees "
  f"{2 * VBUS[2]:.1f} V = {2 * VBUS[2] / FET_VDS * 100:.0f} % of 40 V, no current flows, and the TVS (stand-off {TVS_VRWM} V) does not conduct.\n")
P(f"Chosen: **Littelfuse SMDJ15CA** (3 kW, VRWM 15 V, VBR 16.7 to 18.5 V, VC 24.4 V at 123 A, leakage 2 uA max). The 5 kW "
  f"5.0SMDJ15CA clamps the same 24.4 V at 205 A but its leakage limit is {TVS5_IR * 1e6:.0f} uA (100 uA, doubled for bidirectional "
  f"parts of 18 V and less), which is a fifth of the whole idle budget per port on paper.\n")
P("The amplifier never sees the port node (bus-side shunt), so the port clamp voltage does not have to respect the INA186's 42 V / -0.3 V limits.\n")

# ---------------------------------------------------------------- 6. turn-on SOA
P("## 6. FET stress during the LM74502's slow turn-on\n")
cg = 2 * FET_CISS
t_vth = [FET_VTH[1] * cg / i for i in IG]
dvg = [i / cg for i in IG]                           # V/s on the gate before the Miller region
di_dt_short = [FET_GFS * d for d in dvg]             # A/s into a shorted port
amp_lag = 1 / (2 * math.pi * BW_INA) + t_filter + CMP_TPD + T_OV_OFF
i_over = [I_TRIP_MAX + d * amp_lag for d in di_dt_short]
t_lin = [I_TRIP_MAX / d + amp_lag for d in di_dt_short]
P(f"Gate drive {IG[0] * 1e6:.0f} / {IG[1] * 1e6:.0f} / {IG[2] * 1e6:.0f} uA into 2 x {FET_CISS * 1e12:.0f} pF: gate ramp "
  f"{dvg[0] / 1e3:.1f} to {dvg[2] / 1e3:.1f} V/ms; threshold ({FET_VTH[1]} V typ) reached {t_vth[1] * 1e3:.2f} ms after the "
  f"{T_DRV_EN * 1e3:.1f} ms charge-pump delay.\n")
P("| Case | Current | VDS on Q1 | Time in linear mode | Energy | SOA figure at 14.6 V (25 C case, +/-40 %) | Verdict |")
P("|---|---|---|---|---|---|---|")
e_short = 0.5 * VBUS[2] * i_over[2] * t_lin[2]
soa_derated = SOA_1MS_146 * 0.6 * 0.6
P(f"| Turn-on into a **shorted port** | ramps at gfs x dVg/dt = {di_dt_short[0] / 1e6:.2f} to {di_dt_short[2] / 1e6:.2f} A/us; trip at "
  f"{I_TRIP_MAX:.1f} A + {amp_lag * 1e6:.1f} us of lag = **{i_over[0]:.1f} to {i_over[2]:.1f} A** | {VBUS[2]} V | {t_lin[2] * 1e6:.0f} to "
  f"{t_lin[0] * 1e6:.0f} us | about {e_short * 1e3:.1f} mJ | {SOA_1MS_146:.0f} A for 1 ms; {soa_derated:.0f} A after -40 % reading error "
  f"and 60 % for an 85 C case | inside on energy: {e_short * 1e3:.1f} mJ in under {t_lin[0] * 1e6:.0f} us against "
  f"{soa_derated * VBUS[2] * 1e-3 * 1e3:.0f} mJ for the derated 1 ms point (the 100 us line lies above the 1 ms line, `sqja36ep.md`). "
  f"Latched off, so no repetition |")
c_port = 1e-6
dvdt = [i / FET_CRSS for i in IG]
P(f"| Turn-on into the port capacitance, ASSUMED <= {c_port * 1e6:.0f} uF (TVS + filter caps; a B pack has no capacitor, SPEC 1.1) | "
  f"C x dV/dt, dV/dt <= Ig / Crss = {dvdt[2] / 1e6:.2f} V/us: <= {c_port * dvdt[2]:.2f} A | falls from {VBUS[2]} V | "
  f"{VBUS[2] / dvdt[2] * 1e6:.0f} us | {0.5 * c_port * VBUS[2] ** 2 * 1e3:.2f} mJ | as above | trivial |")
c_max = I_TRIP_MIN / dvdt[2]
P(f"| Turn-on into a foreign capacitive load | reaches the trip if C > about {c_max * 1e6:.0f} uF | | | | | trips and latches: the FET is "
  f"protected, the load is refused. Crss rises at low VDS, so the real limit is higher (bench) |")
for dv in (0.2, 1.0, VBUS[2] - VBUS[0]):
    r_eq = R_PACK + R_HARNESS + R_CONTACT + 2 * FET_RON + RSH
    i_eq = dv / r_eq
    res = ("below the trip" if i_eq < I_TRIP_MIN else
           "may trip (inside the trip tolerance band)" if i_eq < I_TRIP_MAX else "TRIPS during the gate ramp")
    P(f"| Closing onto a pack {dv:.1f} V away from the bus (ASSUMED {r_eq * 1e3:.0f} mohm loop) | {i_eq:.1f} A final | <= {dv:.1f} V | "
      f"tens of us | < 1 mJ | as above | {res} |")
P("")
P("A hard short applied while the port is already ON does not stress the SOA (the FETs are fully on, VDS = I x 1.24 mohm); "
  "its problem is the turn-off kick of section 5.\n")

# ---------------------------------------------------------------- 7. reverse behaviour
P("## 7. Reverse current and reversed pack (PWR-029, PRT-004)\n")
P("- Port ON: the LM74502 \"does not have reverse current blocking\" (`lm74502.md`, its p.1). Current flows either way; that is the "
  "intended charge-by-day, discharge-by-night path. Both directions are measured and both have a hardware trip (section 3).")
P("- Port OFF: the back-to-back FETs block both ways. Port above bus (pack 14.6 V, bus 9.2 V or dead): Q2 blocks, SRC stays at or "
  "below VS as the LM74502 requires. Bus above port: Q1 blocks.")
P("- A B pack alone cannot start a dead board: the LM74502 VS pin is on the bus side, and the latch needs the 3.3 V rail.")
P(f"- Reversed pack on an OFF port: port at -14.6 V, TVS not conducting, Q1 at {2 * VBUS[2]:.1f} V, LM74502 SRC at about -14 V "
  f"(limit {SRC_MIN_AT(VBUS[2]):.1f} V), divider current -{VBUS[2] / (R_DIV_T + R_DIV_B) * 1e6:.0f} uA, VSENSE reads 0 (section 8). "
  "Firmware sees \"no pack\" and never arms the port.")
P("- Reversed pack and firmware arms anyway (double fault): 29 V around the loop, the trip opens the FETs within microseconds, and the "
  "kick takes the port below -14.6 V with Q1 already at 73 % of its rating: Q1 is likely to avalanche. Not covered. See CONCERN 1.\n")

# ---------------------------------------------------------------- 8. voltage sense
P("## 8. Port-side voltage sense (PWR-028, PRT-013)\n")
ratio = (R_DIV_T + R_DIV_B) / R_DIV_B
i_div = [v / (R_DIV_T + R_DIV_B) for v in VBUS]
rth_div = R_DIV_T * R_DIV_B / (R_DIV_T + R_DIV_B)
v_tap_max = VBUS[2] / ratio
P("| Item | Value | Limit / note |\n|---|---|---|")
P(f"| Divider | 215 k + 215 k (two parts in series) over 66.5 k, 0.1 % | ratio {ratio:.3f}, Thevenin {rth_div / 1e3:.1f} k |")
P(f"| Tap at 14.6 V | {v_tap_max:.3f} V | TLV8802 input range ends at V+ - 0.9 V = {V3[0] - OP_VCM_HEAD:.2f} V at a {V3[0]} V rail: "
  f"{(1 - v_tap_max / (V3[0] - OP_VCM_HEAD)) * 100:.0f} % headroom |")
P(f"| Buffer | TLV8802 follower (one half per port), 1 k series to the ADC pad, 100 nF at the tap | output cannot exceed its own 3.3 V supply |")
P(f"| Divider current from an attached pack | {ua(i_div[0])} / {ua(i_div[1])} / {ua(i_div[2])} uA at {VBUS[0]} / {VBUS[1]} / {VBUS[2]} V | "
  f"{i_div[1] * 8760:.2f} Ah per year from a 4.5 Ah pack |")
for e in ADC_ENOB:
    P(f"| Resolution at the port, ENOB {e} | {V3[1] / 2 ** e * ratio * 1e3:.0f} mV | requirement: resolve 0.2 V |")
P(f"| 12-bit LSB at the port | {lsb * ratio * 1e3:.1f} mV | 64-sample average recommended |")
P("")
P("Rail down (the 3.3 V rail absent while a pack or the bus is live):\n")
i_inj = VBUS[2] / R_DIV_T
P("| Node | Voltage | Limit | OK |\n|---|---|---|---|")
P(f"| ADC pad (behind the buffer) | 0 V: an unpowered TLV8802 cannot drive above its supply | 0.5 V (IOVDD + 0.5 V) | yes |")
P(f"| TLV8802 input | clamped by its input diode to the dead rail; current {ua(i_inj)} uA | 10 mA abs max; TI advises <= 1 mA "
  f"(\"1 k per volt\") | yes, {OP_IIN_MAX / i_inj:.0f} x inside |")
P(f"| Reversed pack, rail up or down | input diode to GND carries {ua(i_inj)} uA, input at about -0.3 to -0.6 V; buffer output stays "
  f"at >= 0 V (\"no output reversals\", `tlv8802.md`) | pad -0.3 V (task) / -0.5 V (datasheet) | yes at the pad; the op-amp input relies on "
  f"its current-limited-input note |")
P("")
P("Why a buffer and not a divider with clamp diodes straight onto the pad: the pad's leakage limit is 1 uA (`rp2350a.md`), which is "
  f"{PAD_LEAK * rth_div * 1e3:.0f} mV across the {rth_div / 1e3:.1f} k divider = {PAD_LEAK * rth_div * ratio:.2f} V at the port, twice the "
  "0.2 V to be resolved; and a Schottky clamp to the rail adds its own leakage in the same place. The buffer input is 100 fA.\n")
P("Error budget for \"is the pack within 0.2 V of the bus\" (the bus itself is read by the INA228, a different instrument):\n")
e_div = 2 * DIV_TOL * (1 - 1 / ratio) * VBUS[2]
e_os = OP_VOS * ratio
e_q = V3[1] / 2 ** ADC_ENOB[0] / 2 * ratio
e_rail = 0.03 * VBUS[2]
P("| Term | Error at the port, 14.6 V | Removed by self-calibration |\n|---|---|---|")
P(f"| ADC reference = the 3.3 V rail, ASSUMED +/-3 % | +/-{e_rail * 1e3:.0f} mV | yes |")
P(f"| Divider, 0.1 % parts | +/-{e_div * 1e3:.0f} mV | yes |")
P(f"| Buffer offset 4.5 mV max x {ratio:.2f} | +/-{e_os * 1e3:.0f} mV | yes (as an offset at one voltage) |")
P(f"| ADC, half an effective LSB at ENOB 9 | +/-{e_q * 1e3:.0f} mV | no; averaging helps only the noise part |")
P(f"| ADC gain, offset and INL | NOT FOUND in `rp2350b.md` beyond ENOB | gain and offset yes; INL no |")
P(f"| **Uncalibrated worst case** | **+/-{(e_rail + e_div + e_os + e_q) * 1e3:.0f} mV: fails 0.2 V** | |")
P(f"| After calibration (residual: quantisation, drift since the last calibration) | about +/-{(e_q + 0.002 * VBUS[2]) * 1e3:.0f} mV "
  f"with 0.2 % allowed for rail drift | meets 0.2 V |")
P("")
P("Self-calibration: whenever a port is ON with |I| < 0.2 A, port voltage = bus voltage to within 1 mV, so firmware stores "
  "k = INA228 bus reading / PORTn_VSENSE reading. The first calibration is done once on the bench with the port closed onto nothing. "
  "A wrong reading is not dangerous: the equalising current is limited by the hardware trip (section 6).\n")
P("Pack detection (\"fully seated\"), with what this hardware gives:")
p_det_lo = 8.0
i_leak_false = p_det_lo / (R_DIV_T + R_DIV_B)
i_leak_02 = (VBUS[2] - 0.2) / (R_DIV_T + R_DIV_B)
P(f"1. Port OFF, no pack: the divider ({(R_DIV_T + R_DIV_B) / 1e3:.0f} k) pulls the port to 0 V. FET leakage lifts it: it would take "
  f"{i_leak_false * 1e6:.0f} uA to read {p_det_lo:.0f} V and {i_leak_02 * 1e6:.0f} uA to sit within 0.2 V of a 14.6 V bus. The FET's leakage "
  f"limit is 1 uA at 25 C and 50 uA at 125 C, both at 40 V, with nothing stated at 14.6 V and {T_BOX:.0f} C. See CONCERN 7.")
P(f"2. Pack present: {p_det_lo:.0f} V < port < 15 V, stable within 50 mV for 2 s (20 readings). A pack in BMS cut-off reads 0 V and is not detected.")
P("3. Within 0.2 V of the bus (calibrated): arm. After arming, the current must become non-zero within 10 minutes or the port is "
  "opened again (a port closed onto nothing carries exactly zero).")
P("4. This cannot tell one mated contact from three. A Kelvin sense pin in the dock (one of the three positive pins wired to the "
  "divider instead of the power net) would let firmware measure contact + harness resistance as (sense - bus) / current. That is a "
  "connector pin-out decision and it would make the sense line an external line needing its own series resistor and ESD part. "
  "Not assumed here.\n")
P("ESD and surge on the sense path (PRT-013): the divider taps the port power node on the board, so the only off-board conductor is the "
  "port itself. It has the SMDJ15CA (IEC 61000-4-2 30 kV air and contact per its datasheet, clamp 24.4 V) at the connector, then "
  f"430 k in two series resistors and 100 nF ({rth_div * 100e-9 * 1e3:.1f} ms) before the buffer input, whose diodes then carry "
  f"{TVS_VC / R_DIV_T * 1e6:.0f} uA at the clamp voltage. No separate ESD part is needed unless the Kelvin pin of item 4 is adopted.\n")

# ---------------------------------------------------------------- 9. standing current
P("## 9. Standing current per port (PWR-010)\n")
k_bat = [V3[1] / VBUS[1] / e for e in ETA_AON]      # 3.3 V current -> battery current, best / worst efficiency
rows = [
    # name, 3V3 typ off, 3V3 max off, 3V3 typ on, 3V3 max on, bus typ off, bus max off, bus typ on, bus max on, pack typ (off, attached)
    ("INA186 supply", IQ_INA[0], IQ_INA[2], IQ_INA[0], IQ_INA[2], 0, 0, 0, 0, 0),
    ("INA186 input bias x2", 0, 0, 0, 0, 2 * IB_INA[0], 2 * IB_INA[1], 2 * IB_INA[0], 2 * IB_INA[1], 0),
    ("TLV7022, two channels", IQ_CMP[0], IQ_CMP[1], IQ_CMP[0], IQ_CMP[1], 0, 0, 0, 0, 0),
    ("SN74LVC1G74 (no typ given: max used)", FF_ICC, FF_ICC, FF_ICC, FF_ICC, 0, 0, 0, 0, 0),
    ("EN divider + EN pin sink", 0, 0, i_en_on, i_en_on_max, 0, 0, 0, 0, 0),
    ("OV pull-down 1 M + OV leakage (Q-bar high when off)", V3[1] / R_OV_PD, V3[2] / R_OV_PD + OV_LEAK, 0, 0, 0, 0, 0, 0, 0),
    ("TLV8802, one channel", OP_IQ[0], OP_IQ[1], OP_IQ[0], OP_IQ[1], 0, 0, 0, 0, 0),
    ("LM74502", 0, 0, 0, 0, IQ_74502[0], IQ_74502[1], IQ_74502[2], IQ_74502[3], 0),
    ("Q1 leakage (25 C limit; hot value not stated)", 0, 0, 0, 0, 0, FET_IDSS, 0, 0, 0),
    ("Voltage divider", 0, 0, 0, 0, 0, 0, i_div[1], i_div[2], i_div[1]),
    ("Port TVS leakage (max 2 uA; typ not stated)", 0, 0, 0, 0, 0, 0, 0, TVS_IR, TVS_IR),
]
P("| Item | 3.3 V rail, OFF typ / max (uA) | 3.3 V rail, ON typ / max (uA) | From the bus, OFF typ / max (uA) | From the bus, ON typ / max (uA) | From the attached pack while OFF (uA) |")
P("|---|---|---|---|---|---|")
tot = [0.0] * 9
for r in rows:
    for j in range(9):
        tot[j] += r[1 + j]
    P(f"| {r[0]} | {ua(r[1])} / {ua(r[2])} | {ua(r[3])} / {ua(r[4])} | {ua(r[5])} / {ua(r[6])} | {ua(r[7])} / {ua(r[8])} | {ua(r[9])} |")
P(f"| **Sum** | **{ua(tot[0])} / {ua(tot[1])}** | **{ua(tot[2])} / {ua(tot[3])}** | **{ua(tot[4])} / {ua(tot[5])}** | **{ua(tot[6])} / {ua(tot[7])}** | **{ua(tot[8])}** |")
P("")
P(f"Referred to the battery: 3.3 V current x 3.3 / 12.8 / efficiency, efficiency {ETA_AON[1]} (best) to {ETA_AON[0]} (worst) "
  f"(`ina181.md` section 8, F-18), i.e. x {k_bat[1]:.2f} to x {k_bat[0]:.2f}.\n")
P("| State | Battery current, typical (best to worst efficiency) | Battery current, every maximum at once | From the B pack itself |")
P("|---|---|---|---|")
off_typ = (tot[0] * k_bat[1] + tot[4], tot[0] * k_bat[0] + tot[4])
off_max = tot[1] * k_bat[0] + tot[5]
on_typ = (tot[2] * k_bat[1] + tot[6], tot[2] * k_bat[0] + tot[6])
on_max = tot[3] * k_bat[0] + tot[7]
P(f"| OFF, no pack | {ua(off_typ[0])} to {ua(off_typ[1])} uA | {ua(off_max)} uA | - |")
P(f"| OFF, pack attached | {ua(off_typ[0])} to {ua(off_typ[1])} uA | {ua(off_max)} uA | {ua(tot[8])} uA (divider + TVS limit) |")
P(f"| ON (bus and pack are one node) | **{ua(on_typ[0])} to {ua(on_typ[1])} uA** | **{ua(on_max)} uA** | shared with the bus |")
shared_typ = IQ_REF[0] * 2 + VR25 / (R_S1 + R_S2 + R_S3) + SUP_IDD[0]
shared_max = IQ_REF[2] * 2 + VR25 / (R_S1 + R_S2 + R_S3) + SUP_IDD[1]
P(f"| Shared, once per board (two references, string, supervisor) | {ua(shared_typ * k_bat[1])} to {ua(shared_typ * k_bat[0])} uA "
  f"({ua(shared_typ)} uA at 3.3 V) | {ua(shared_max * k_bat[0])} uA | - |")
both_typ = 2 * on_typ[1] + shared_typ * k_bat[0]
both_max = 2 * on_max + shared_max * k_bat[0]
P("")
P(f"**Two ports ON plus the shared parts: {both_typ * 1e6:.0f} uA typical at the worst efficiency, {both_max * 1e6:.0f} uA with every "
  f"maximum at once: {both_typ / 1e-3 * 100:.0f} % and {both_max / 1e-3 * 100:.0f} % of the 1 mA budget.** The INA181 proposal was about "
  f"500 uA typical for two ports, plus 2 x 330 uA through the 10 k enable pull-downs while the ports were on (`gpio_map.md` rule 1); "
  "here the enable lines rest low.\n")
P("The INA186 has an ENABLE pin (10 nA when off). Tying it to Q would save 48 uA on an OFF port, but its output goes high-impedance "
  "when disabled and its enable transient is not specified; a glitch into the window comparator would clear the latch as it is being "
  "set. It is tied to VS here. Bench test 9 decides whether the saving can be taken later.\n")

# ---------------------------------------------------------------- 10. concerns
P("## 10. CONCERNS\n")
vt_025 = tvs_v(simulate(0.25e-6, BW_INA, SR_INA, 0.0, I_TRIP_MAX)[2])
ipk_025 = simulate(0.25e-6, BW_INA, SR_INA, 0.0, I_TRIP_MAX)[2]
ipk_15 = simulate(1.5e-6, BW_INA, SR_INA, 0.0, I_TRIP_MAX)[2]
C = []
C.append(f"**The 40 V FET has no margin against the turn-off kick, because the port clamp has to be bidirectional.** A reversed pack "
         f"forbids any clamp below about 16.7 V, so Q1 sees bus + clamp: {VBUS[2] + vt_nom:.1f} V at the {sim_nom[2]:.0f} A reached with an "
         f"ASSUMED 0.5 uH loop ({(VBUS[2] + vt_nom) / FET_VDS * 100:.0f} % of 40 V), and {VBUS[2] + vt_025:.1f} V at {ipk_025:.0f} A if the loop is "
         f"0.25 uH, which is over the rating and beyond the TVS's 123 A test point. Past 40 V Q1 avalanches at a current above its "
         f"{FET_IAS:.0f} A avalanche rating. The 80 % rule (32 V) cannot be met by any TVS that also stands off 14.6 V. Fixes, one of: "
         f"(a) a 60 V FET for the port pairs: bus + clamp is then about {(VBUS[2] + 28) / 60 * 100:.0f} % of rating. Stock leads, listing text "
         f"only, no datasheet read: SQJA60EP-T1_GE3 (C727567, 2,992, same PowerPAK SO-8L family), BSC014N06NS (C113391, 29,816), "
         f"NTMFS5C612NLT1G (C348543, 33,601); the SOA of section 6 must be re-read for the new part. (b) a 1 uH series choke in each port "
         f"(SRP1265A-1R0M, C1332092, stock 559, 1.0 uH, saturation column 48 A in its datasheet table, not extracted): peak falls to about "
         f"{ipk_15:.0f} A. (c) the faster INA181 ({ipk181:.0f} A at 0.5 uH) at +0.2 mA per port. I recommend (a). This is a part change and needs a decision; "
         f"I have not changed `sqja36ep.md`.")
C.append(f"**Every speed figure of the amplifier is typical and the loop inductance is assumed.** INA186: 37 kHz, 0.3 V/us (given at "
         f"VS = 5 V), no minimum; its 1 V step in the datasheet figure takes about 10 us. The table in section 5 spans {ipk_15:.0f} to "
         f"{ipk_025:.0f} A for 1.5 to 0.25 uH. The real number must be measured before Gate 3 (bench test 1).")
C.append(f"**A port short dips the whole bus.** The fault takes {sim_nom[3] * 1e3:.2f} mC in {sim_nom[1] * 1e6:.0f} us; on the "
         f"{C_BUS_MIN * 1e6:.0f} uF minimum bus capacitance that is a {sim_nom[3] / C_BUS_MIN:.1f} V dip (battery harness inductance stops the "
         f"battery helping at this speed). The Pi buck, the boost and the always-on rail must ride through a dip of that size for 10 us; "
         f"if the 3.3 V rail itself dips below 2.9 V both ports open. Not analysed here: depends on blocks B6, B10, B12.")
C.append("**A latched trip with a hung or absent MCU leaves that B pack disconnected until someone intervenes.** That is the "
         "requested behaviour, but a false trip now costs a pack. Sources of false trips: the INA186's capacitive input stage can "
         "amplify shunt transients of 10 mV (5 A) lasting hundreds of nanoseconds even beyond its bandwidth (`ina186.md`), and its "
         "common-mode step figure shows output spikes; the shunt's own inductance (up to 5 nH, `shunt_wsl2512.md`) makes any current edge "
         "of 4 A/us or faster look like more than 10 A for as long as it lasts. The 10 ohm + 22 nF input filter and the 10 A (1 V) threshold are the defence; "
         "TI's own example filter (100 ohm, 22 nF) would be quieter and add 4.4 us, about 60 A more peak current at 0.5 uH. Bench test 3.")
C.append(f"**Uncalibrated, the port voltage reading cannot prove 0.2 V** (+/-{(e_rail + e_div + e_os + e_q) * 1e3:.0f} mV worst case, "
         f"dominated by the 3.3 V rail as ADC reference, ASSUMED +/-3 %). PWR-028 is met only with the firmware self-calibration of "
         f"section 8 and a one-time bench calibration. All 8 ADC inputs are used, so the bus cannot be read through a matching channel.")
C.append("**There is no path that brings a pack to within 0.2 V of the bus.** If a pack arrives at 11 V and the bus is at 13.5 V the "
         "port simply waits until the bus passes through the pack's voltage. Closing with more than about "
         f"{I_TRIP_MIN * (R_PACK + R_HARNESS + R_CONTACT + 2 * FET_RON + RSH):.1f} V of difference trips (ASSUMED "
         f"{(R_PACK + R_HARNESS + R_CONTACT + 2 * FET_RON + RSH) * 1e3:.0f} mohm loop, pack resistance not in any datasheet here). A system "
         "decision (charger set-point, or a pre-balance resistor path) is needed; not designed.")
C.append(f"**\"Contacts dead when unmated\" rests on FET leakage that the datasheet does not state at our conditions.** The OFF port is "
         f"held at 0 V by {(R_DIV_T + R_DIV_B) / 1e3:.0f} k. Leakage of {i_leak_false * 1e6:.0f} uA would read as a pack ({p_det_lo:.0f} V); "
         f"the FET limit is 1 uA at 25 C and 50 uA at 125 C at 40 V. Even then the node is a {(R_DIV_T + R_DIV_B) / 1e3:.0f} k source "
         f"(under {VBUS[2] / (R_DIV_T + R_DIV_B) * 1e6:.0f} uA into a short), so the contacts are safe to bridge, but pack detection could be "
         f"fooled; the zero-current check of section 8 then opens the port within 10 minutes. Bench test 6.")
C.append("**A port that is ON stays ON through an MCU reset or hang.** The latch only opens on a trip, a rail brown-out or a firmware "
         "command. Over-discharge of a wing pack with a hung MCU is then stopped only by the pack's own protection (cut-off \"set at >= 8 V\", D-018; 9.2 V before), "
         "or by the 3.3 V rail's undervoltage clearing the latch (`low_voltage.md` section 3.3). "
         "If \"MCU in reset = ports off\" is wanted, tie the TPS3840 MR pin to the MCU RUN net (not done: it couples this block to B8).")
C.append("**This uses both spare GPIOs** (GPIO31 and GPIO39 as PORT1_ARM and PORT2_ARM), and changes the meaning of PORTn_EN (now the "
         "D input, resting low) and PORTn_OC_N (now a read-back of Q through a series resistor; it must be an input, firmware must never drive it: a "
         "pad driven high through that resistor against Q low cannot lift EN, but it does defeat the read-back). `gpio_map.md` carries both ARM lines. "
         f"**The {R_OC_SER / 1e3:g} k read-back resistor (R411 / R441) does not meet RP2350 erratum E9: with Q low and the leak flowing the pad is at {FF_VOL_100UA + E9_LEAK * R_OC_SER:.2f} V, above its {PAD_VIL} V VIL, so a tripped port may read as still on. "
         f"{R_OC_REC / 1e3:g} k recommended ({FF_VOL_100UA + E9_LEAK * R_OC_REC:.2f} V), section 4.5: a change for `B04_ports.yaml`.** "
         f"The EN and ARM pull-downs are {R_PD / 1e3:g} k since F-40: {E9_LEAK * R_PD:.2f} V at 120 uA against the flip-flop's {FF_VIL} V low level (section 4.5). A shared ARM line would save one GPIO but then every arm pulse re-clocks the other port, so both EN lines would "
         "have to rest at their true level (33 uA each through 100 k, and a hung MCU with EN high could be re-armed by one glitch).")
C.append("**CLR_N rises slower than the flip-flop's recommended input edge** (10 ns/V at 3.3 V): 10 k and about 25 pF give roughly "
         "80 ns/V when a comparator releases. A slow edge on CLR can only delay the release; it cannot set Q, which needs D high and a "
         "clock edge. The falling (trip) edge is driven hard by the comparator (5 ns). Accepted; bench test 4 looks for extra supply "
         "current or output chatter at release.")
C.append(f"**With the 3.3 V rail down and a pack or the bus live, each divider pushes {ua(i_inj)} uA through the buffer's input diode "
         f"into the dead rail** ({ua(2 * i_inj)} uA for two ports). Inside the TLV8802's limits, but the rail will sit wherever its loads "
         "absorb that current. The supervisor is valid from 0.3 V and a port cannot enable below 1.74 V of rail, so the ports stay off; "
         "what the RP2350 does on a rail held at a few hundred millivolts is not in its datasheet file. Bench test 8.")
C.append("**Supply currents are specified at other voltages than ours.** INA186 IQ is given at VS = 1.8 V, TLV7022 at 1.8 V, the "
         "flip-flop has only a 10 uA maximum. The typical column of section 9 is therefore soft; the maximum column is the safe one. "
         "The INA186 REF pin's input current or resistance is NOT FOUND; both references can source and sink 5 mA, so it is not a risk, "
         "but it is not in the sum.")
C.append("**New parts not yet in any other file:** TLV8802 (HBM only 1 kV, CDM 250 V: handle as ESD-sensitive at assembly), "
         "TPS3840PL29 (push-pull variant; the repo file recommends the DL30 for the MCU, and a DL part cannot be used here), WSL2512 shunt, "
         "SMDJ15CA. The dock connector (Mill-Max Maxnetic) has no datasheet in the repo: section 3a uses the enclosure session's figures (D-018). "
         "The board-side port header J401 / J431 is still not chosen.")
for n, c in enumerate(C, 1):
    P(f"{n}. {c}")
P("")

# ---------------------------------------------------------------- 11. BOM
P("## 11. BOM (per port unless marked shared; stock from the live JLC lookup on 2026-11-29)\n")
P("| Ref | Part | LCSC | Stock | Qty per board | Datasheet file | Note |\n|---|---|---|---|---|---|---|")
bom = [
    ("U_SW", "LM74502DDFR", "(as decided)", "", 2, "lm74502.md", "VS = bus, 0.1 uF VS-GND, 0.22 uF VCAP-VS, OV from Q-bar"),
    ("Q1, Q2", "SQJA36EP-T1_GE3 (40 V) **or a 60 V part, CONCERN 1**", "C2761031", "2,461", 4, "sqja36ep.md", "common source"),
    ("RSH", "WSL25122L000FEA, 2 mohm 1 % 2512", "C844899", "6,391", 2, "shunt_wsl2512.md", "Kelvin; bus side. WSL25122L000FEA18 (C844691, 9,243) is the same value"),
    ("U_CS", "INA186A2IDDFR", "C2869854", "26,477", 2, "ina186.md", "ENABLE to VS; 0.1 uF; 10 ohm + 10 ohm + 22 nF input filter"),
    ("U_CMP", "TLV7022DDFR", "C2862588", "3,733 (2026-11-28)", 2, "tlv7022.md", "window, outputs wire-ORed onto CLR_N"),
    ("U_FF", "SN74LVC1G74DCUR", "C70285", "7,691", 2, "sn74lvc1g74.md", "PRE_N to 3V3; 0.1 uF"),
    ("D_TVS", "SMDJ15CA (Littelfuse)", "C224065", "2,328", 2, "tvs_port_smdj15ca.md", "bidirectional, at the port connector"),
    ("U_REF1 (shared)", "REF3312AIDBZR, 1.25 V", "C183104", "26,038", 1, "ref33xx.md", "1 uF in, 1 uF out; feeds both REF pins"),
    ("U_REF2 (shared)", "REF3325AIDBZR, 2.5 V", "C69039", "12,101", 1, "ref33xx.md", "1 uF in, 1 uF out; feeds the threshold string"),
    ("U_SUP (shared)", "TPS3840PL29DBVR", "C1852117", "2,668", 1, "tps3840.md", "push-pull; CT open; MR open; RESET_N feeds both CLR_N pull-ups"),
    ("U_BUF (shared)", "TLV8802DGKR (dual)", "C469854", "16,822", 1, "tlv8802.md", "one follower per port"),
    ("R string (shared)", "100 k, 806 k, 100 k, 0.1 %", "", "", 3, "", "2.5 V to GND; 100 nF on each tap"),
    ("R divider", "215 k, 215 k, 66.5 k, 0.1 %", "", "", 6, "", "0805 for the two 215 k (voltage and ESD withstand)"),
    ("R", f"100 k + 200 k (EN), 1 M (OV), 10 k (CLR_N pull-up), {R_PD / 1e3:g} k x2 (EN, ARM pull-downs; were 10 k, then 8.2 k), {R_OC_SER / 1e3:g} k (OC_N series; {R_OC_REC / 1e3:g} k recommended, section 4.5), 1 k x2 (ADC)", "", "", 18, "", "1 %"),
]
for b in bom:
    P(f"| {b[0]} | {b[1]} | {b[2]} | {b[3]} | {b[4]} | {('`' + b[5] + '`') if b[5] else ''} | {b[6]} |")
P("")
P("GPIO use per port: PORTn_EN (D), PORTn_ARM (CLK, new), PORTn_OC_N (reads Q), PORTn_ISENSE, PORTn_VSENSE.\n")

# ---------------------------------------------------------------- 12. bench tests
P("## 12. Bench tests this design depends on\n")
tests = [
    "Dead short at the dock end of a real 0.3 m harness with the port ON, 14.6 V bus, current probe and port-node probe: peak current, "
    "time to gate off, port and Q1 voltages, bus dip. Both ports. Repeat with the short applied through a pack (reverse direction).",
    "Arm each port into a shorted dock: peak current and time in linear mode against section 6; confirm it latches and PORTn_OC_N reads low.",
    "False-trip hunt: switch the Starlink boost, the Pi buck and the charger at full load with both ports ON for 24 h; count latch clears. "
    "Then with the input filter changed to 100 ohm / 22 nF.",
    "Latch at power-up: ramp the 3.3 V rail at 0.1 and 1 V/ms with the MCU held in reset, EN and ARM floating, then tied high one at a "
    "time; the port must stay off. On an RP2350 of stepping A2, with the input buffers of PORTn_EN, PORTn_ARM and PORTn_OC_N enabled: measure the three pad voltages "
    "with the lines released and with Q low (section 4.5). Watch Q, CLR_N and the 3.3 V current while a comparator releases CLR_N.",
    "MCU hung with EN high: trip the port, confirm it stays off for 1 h; confirm an ARM pulse with EN low turns an ON port off.",
    "OFF-port float voltage with no pack at 25 C and 60 C board temperature (FET leakage against the 497 k divider).",
    "Voltage-sense calibration: port closed onto nothing, compare PORTn_VSENSE with the INA228 over 9.2 to 14.6 V and -10 to 60 C.",
    "3.3 V rail removed with a 14.6 V pack on each port: measure the rail voltage, the ADC pad voltages (must be below 0.5 V) and that "
    "the ports stay off. Repeat with a reversed pack (pad must stay above -0.3 V).",
    "INA186 ENABLE toggled with the comparators connected: does the output glitch through the window? (Decides whether ENABLE can follow Q.)",
    "Standing current of one port in each of the three states of section 9, at 12.8 V, against the typical column.",
    "Reversed pack on an OFF port for 1 h: no current, no heating, VSENSE reads zero, port cannot be armed by firmware rules.",
]
for n, t in enumerate(tests, 1):
    P(f"{n}. {t}")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("wrote", pathlib.Path(__file__).with_suffix(".md"))
