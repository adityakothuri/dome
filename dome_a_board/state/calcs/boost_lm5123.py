#!/usr/bin/env python3
"""B12 Starlink 30 V rail: LM74910-Q1 input switch (2 back-to-back N-FETs + 2 mohm sense) followed by an
LM5123-Q1 synchronous boost, 30 V at 2.2 A (66 W) from a 10.5 to 14.6 V battery bus, survivable to 9.2 V.

Every constant cites the datasheet file in state/datasheets/ and the datasheet page (p.N). A value not from a
datasheet is marked ASSUMED; my arithmetic is marked [calc]; a value read by eye from a figure is marked [curve].
"QS <cell>" is a cell of TI's quick-start spreadsheet SLVRBJ1 (refs/datasheets/lm5123_quickstart_calc_slvrbj1.zip),
sheet Variable_Management unless another sheet is named.

Output: state/calcs/boost_lm5123.md. Values chosen here are PROPOSALS for Gate 1, not approved values.
"""
import cmath
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from eseries import nearest, fmt, series

out = []
P = out.append
PI = math.pi

# =====================================================================================================
# INPUTS
# =====================================================================================================
# ---- system (state/datasheets/_BRIEF.md, state/SPEC.md B12, state/requirements.json)
VOUT, IOUT = 30.0, 2.2
POUT = 66.0                      # 30 V x 2.2 A, the margin figure asked for (Starlink Mini about 60 W peak)
V_SURV, V_MIN, V_NOM, V_MAX = 9.2, 10.5, 12.8, 14.6
VINS = (V_SURV, V_MIN, V_NOM, V_MAX)
ETA_SIZING = 0.90                # ASSUMED for sizing currents; section 14 estimates the real figure
T_AMB, T_BOARD = 45.0, 60.0      # brief: 45 C ambient, 60 C board for worst case
FUSE_A = 15.0                    # main battery fuse (SPEC B3)
V33, V33_TOL = 3.3, 0.03         # always-on logic rail; +/-3 % ASSUMED (regulator calc not done yet)
TVS_CLAMP = 26.0                 # tvs_bat_smdj16a.md (p.2): SMDJ16A max clamp at 115.4 A

# ---- LM5123-Q1 (state/datasheets/lm5123-q1.md; columns confirmed on rendered pages 6, 8, 9, 10, 11)
VREF = (0.99, 1.0, 1.005)                    # p.9
VOUT_30 = (29.7, 30.0, 30.3)                 # p.9, divider makes TRK = 0.5 V, upper range
KFB_HIGH = 60.0                              # p.20 eq. 5
RANGE_HI = (20e3, 35e3)                      # p.18
IVREF_MAX = 50e-6                            # p.6
ITRK_MAX = 1e-6                              # p.9
FSW_TOL_100K = (85, 100, 115)                # p.10, RT = 220 k
FSW_TOL_2M2 = (1980, 2200, 2420)             # p.10, RT = 9.09 k
VCLTH = (54e-3, 60e-3, 66e-3)                # p.10, CSP = 3.0 V
VSLOPE = 45e-3                               # p.10, typ only
ACS = 10.0                                   # p.10, typ only
ICSN_MAX = 1e-6                              # p.10
ISS = (17e-6, 20e-6, 23e-6)                  # p.9
VEN_R = (0.45, 0.55, 0.65)                   # p.8
VEN_F = (0.35, 0.45, 0.55)                   # p.8
VUVLO_R = (1.05, 1.10, 1.15)                 # p.8
VUVLO_F = (1.025, 1.075, 1.125)              # p.8
IUVLO_HYS = (8e-6, 10e-6, 12e-6)             # p.8
REN_INT = 33e3                               # p.16, typ, text only
REN_SER_MIN = 5e3                            # p.18
VCC = (4.75, 5.0, 5.25)                      # p.8
IVCC_CL_MIN = 0.100                          # p.9
IBIAS_ACT_MAX = 1.5e-3                       # p.8
GM = 1e-3                                    # p.10, typ only
T_DHL, T_DLH = 20e-9, 22e-9                  # p.11, typ only
DRV_UP_MAX, DRV_DN_MAX = 0.17 / 0.1, 0.10 / 0.1   # p.11: LO driver drop at 100 mA, high state 0.17 V max, low state 0.1 V max -> ohms [calc]
RG_FET_ASSUMED = 1.0                         # ASSUMED: the onsemi datasheet gives no internal gate resistance
DMAX_MIN = 0.75                              # p.10: lowest DMAX in the table (2.2 MHz); 0.90 min at 100 kHz
OVP_R = (1.045, 1.08, 1.11)                  # p.10
UV_F = (0.895, 0.92, 0.955)                  # p.10 (PGOOD falling)
RTH_JA_IC = 43.3                             # p.7
TJ_IC_DERATE = 125.0                         # p.6: lifetime derated above 125 C

# ---- inductor SRP1265A-6R8M (state/datasheets/srp1265a.md, p.1 table confirmed on the rendered page)
L_NOM, L_TOL = 6.8e-6, 0.20
DCR = (9.5e-3, 11.5e-3)                      # typ, max at 25 C
L_IRMS, L_ISAT = 11.5, 18.0                  # 40 C rise; 20 % inductance drop. Not labelled min/typ/max
L_H_MAX = 6.5                                # mm
# [curve] p.3 chart "SRP1265A-6R8M", read from a 300 dpi crop: inductance (uH) against DC current (A)
L_CURVE = ((0, 6.80), (4, 6.75), (8, 6.45), (12, 5.95), (14.7, 5.44), (16, 5.25), (18, 4.85), (20, 4.35))
# [curve] same chart, temperature rise (C) against DC current (A)
L_RISE = ((0, 0), (4, 6), (8, 20), (12, 41), (16, 68), (20, 100))
K_CU_HOT = 1.2                               # ASSUMED copper resistance rise for a winding near 75 C

# ---- boost FETs NTMFS5C670NL (state/datasheets/ntmfs5c670nl.md, p.1 and p.2 confirmed on the rendered pages)
Q_VDS, Q_VGS = 60.0, 20.0
Q_RDS45 = (7.0e-3, 8.8e-3)                   # VGS 4.5 V, typ / max, 25 C
Q_K_HOT = 1.65                               # [curve] Figure 5 at 125 C
Q_VTH = (1.2, 2.0)
Q_GFS = 82.0                                 # typ
Q_COSS = 640e-12                             # typ at 25 V
Q_QG45, Q_QG10 = 9.0e-9, 20e-9               # typ
Q_QGS, Q_QGD = 4.5e-9, 2.0e-9                # typ
Q_VSD = (0.9, 1.2)                           # typ, max at 25 C
Q_QRR = 19e-9                                # typ
Q_RTH_JA, Q_RTH_JC = 41.0, 2.4               # 650 mm2 of 2 oz copper (Note 2)
Q_TJ = 175.0
Q_ID_TA100 = 12.0                            # steady state, TA 100 C
Q_H_MAX = 1.10
R_DRV = 5.0                                  # QS B242 "internal gate resistance of the driver"; TI's own note says "need to double check"

# ---- switch FETs SQJA36EP (state/datasheets/sqja36ep.md, p.1 and p.2 confirmed on the rendered pages)
S_VDS, S_VGS = 40.0, 20.0
S_RDS = (1.03e-3, 1.24e-3, 1.90e-3)          # typ 25 C, max 25 C, max 125 C at VGS 10 V
S_CISS_MAX = 6636e-12
S_GFS = 95.0                                 # typ
S_VTH = (2.5, 3.0, 3.5)
S_RTH_JA = 68.0                              # 1 inch square FR4
S_TJ = 175.0
S_VSD_MAX = 1.1
# [curve +/-40 %] SOA figure p.5, TC 25 C, at VDS = 14.6 V
S_SOA_1MS, S_SOA_10MS = 30.0, 15.0
S_SOA_HOT = 0.60                             # [calc] linear derating to zero at 175 C, 85 C case (assumption in sqja36ep.md)

# ---- LM74910-Q1 (state/datasheets/lm74910-q1.md; columns confirmed on rendered pages 7, 8, 9, 10)
EN_R_MAX, EN_F_MIN = 1.05, 0.41              # p.7
IEN_MAX = 200e-9                             # p.7
IQ_ON_MAX = 750e-6                           # p.7
V_OCP = (1.08, 1.22, 1.32)                   # p.7 ILIM comparator, rising
V_OFFSET = 2.1e-3                            # p.7 +/-, RSET 50 ohm, VSNS 6 to 30 mV
GE_SET = (82.0, 90.0, 97.0)                  # p.7, RSET 50 ohm, RIMON 5 k
I_SCP = (9.5e-6, 10.5e-6, 12e-6)             # p.7
V_SCP0 = (17.86e-3, 20e-3, 22.77e-3)         # p.8
T_SCP = (3e-6, 5.5e-6)                       # p.10 typ, max
I_TMR_CB = (65e-6, 85e-6, 97e-6)             # p.8
V_TMR_OC = (1.1, 1.2, 1.4)                   # p.8
V_AC_REG = (3.6e-3, 10.5e-3, 13.4e-3)        # p.8
I_HGATE = (39e-6, 55e-6, 75e-6)              # p.9
I_HGATE_SINK_MIN = 0.128                     # p.9
V_HGATE = (10.0, 11.1, 14.5)                 # p.9, 5 V < VS < 65 V
V_DGATE_MAX = 14.0                           # p.8
UV74_R = (0.585, 0.60, 0.63)                 # p.7
UV74_F = (0.533, 0.55, 0.573)                # p.7
I_UV74_MAX = 200e-9                          # p.7
R_SW = (10.0, 22.5, 46.0)                    # p.7
OUT_NEG_ABS = -1.0                           # p.5
IMON_ABS = 5.5                               # p.5
RSNS = 2e-3                                  # given for this block (PHASE1_FINDINGS F-17)
# ---- parts chosen 2026-11-30 (PROPOSED: state/OPEN_PARTS.md sections 2 and 3; B12_starlink.yaml)
DT_R = 40.0                                  # 25 +/- 40 C: the span both sense-resistor files use for their tolerance line (covers the 60 C board)
# R1201 = RSENSE: Bourns CSS2H-2512K-2L00F (css2h-2512k-2l00f.md section 3, p.1; section 1, p.2)
RSNS_TOL, RSNS_TCR, RSNS_P, RSNS_L = 0.01, 75e-6, 5.0, 5e-9      # 1 % (F); +/-75 ppm/C incl. terminals; 5 W at a 70 C terminal; < 5 nH (type K)
RSNS_ERR = RSNS_TOL + RSNS_TCR * DT_R        # 1.3 % [calc]
# R1212 = RS: Vishay WSLP25125L000FEA (wslp25125l000fea.md section 3, p.1, p.2)
RS_TCR, RS_P, RS_L = 110e-6, 3.0, (0.5e-9, 5e-9)                # +/-110 ppm/C component TCR for 5 to 6.9 mohm; P70 3.0 W; 0.5 to 5 nH
# D1201 = SS54, MDD (ss54.md sections 3 and 5, p.1)
D1_VR, D1_IF, D1_IFSM, D1_T_IFSM, D1_VF5, D1_TJ, D1_RTH = 40.0, 5.0, 120.0, 8.3e-3, 0.55, 125.0, 60.0
D1_IR = (1e-3, 50e-3)                        # max DC reverse current at rated voltage, TA 25 C / TA 100 C. Nothing at 14.6 V or between
# D1202, D1203 = BAT54HT1G, onsemi (bat54ht1g.md section 5, p.2; Figures 2 and 3, p.3 [curve])
BAT_VR, BAT_IR_MAX = 30.0, 2e-6              # 30 V; leakage 2 uA max at VR 25 V, 25 C (0.5 uA typ)
BAT_IR_33 = (2e-9, 0.25e-6, 25e-6)           # [curve, typical] at 3.3 V: 25 C / 85 C / 125 C
BAT_VF = {1e-3: 0.32, 10e-3: 0.40}           # max at 25 C
BAT_VF_COLD = 0.39                           # [curve, typical] at 3 mA, -40 C
PAD_OVER = 0.5                               # RP2350 pad limit IOVDD + 0.5 V (gpio_map.md rule 2)
# D1204 = 5.0SMDJ36A/TR13, Brightking (5.0smdj36a.md section 5, p.3; section 10)
D4_VRWM, D4_VBR, D4_VC, D4_IPP, D4_IR = 36.0, (40.0, 44.2), 58.1, 86.1, 2e-6
D4_DERATE_85 = 0.52                          # pulse power at 85 C, read in 5.0smdj54ca.md (F-34), quoted by 5.0smdj36a.md section 10
SW_ABS, VOUT_ABS = 60.0, 65.0                # lm5123-q1.md section 3 (p.6)

# ---- capacitors
# Taiyo Yuden HMK325C7475KN-TE, 4.7 uF 100 V X7S 1210 (state/datasheets/bulk_caps.md A2; hmk325c7475kn.pdf p.1, p.2)
CC_NOM, CC_TOL, CC_V = 4.7e-6, 0.10, 100.0
CC_BIAS = {0.0: 0.0, 14.6: -0.12, 30.0: -0.38, 33.3: -0.43}   # [curve] p.2 "DC Bias Char.", +/-5 points
CC_TEMP_HOT = -0.08                          # [curve] p.2, about 60 to 85 C
CC_ESR = 5e-3                                # [curve] p.2 ESR near 0.4 MHz, rough
CC_RIPPLE_10C = 2.2                          # [curve] p.2: about 10 C rise at 2.2 A rms, 100 kHz and 1 MHz
# Panasonic OS-CON 100SXV15M, 15 uF 100 V, 8 x 11.9 mm (bulk_caps.md A1; oscon_sxv p.2)
CP_NOM, CP_TOL, CP_V, CP_ESR, CP_RIPPLE, CP_H = 15e-6, 0.20, 100.0, 40e-3, 2.35, 12.0
# Panasonic OS-CON 35SVPF39M, 39 uF 35 V, 8 x 6.9 mm (bulk_caps.md B1; oscon_svpf p.2)
CI_NOM, CI_TOL, CI_V, CI_ESR, CI_RIPPLE, CI_H = 39e-6, 0.20, 35.0, 30e-3, 2.8, 7.0


def interp(tbl, x):
    for (x0, y0), (x1, y1) in zip(tbl, tbl[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return tbl[-1][1]


def kL(i):
    """Inductance at DC current i, as a fraction of the zero-current value [curve]."""
    return interp(L_CURVE, i) / L_CURVE[0][1]


def e96_at_most(x):
    v = nearest(x, 96)
    if v <= x:
        return v
    cands = sorted(c * 10 ** d for d in range(-1, 7) for c in series(96))
    return max(c for c in cands if c <= x)


def cfmt(c):
    if c >= 1e-6:
        return f"{c*1e6:.3g} uF"
    if c >= 1e-9:
        return f"{c*1e9:.3g} nF"
    return f"{c*1e12:.3g} pF"


E12 = (1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2)


def near_e12(c):
    dec = math.floor(math.log10(c))
    return min((v * 10 ** d for d in (dec - 1, dec, dec + 1) for v in E12), key=lambda x: abs(math.log(x / c)))


# =====================================================================================================
P("# B12 Starlink 30 V rail: LM74910-Q1 input switch + LM5123-Q1 boost. Design calculation\n")
P("Generated by `state/calcs/boost_lm5123.py`. Do not edit by hand; change the script and re-run.\n")
P("Requirements addressed: PWR-008, PWR-009, PWR-019, PWR-020, PWR-021, PWR-032, PWR-033, PRT-005, SNS-009. "
  "This file is the calc evidence only; no requirement is marked passing here.\n")
CHANGES_AT = len(out)                        # the "changes in this revision" list is spliced in here at the end of the script
P("Sources: `state/datasheets/lm5123-q1.md`, `lm5123evm.md`, `lm74910-q1.md`, `srp1265a.md`, `ntmfs5c670nl.md`, "
  "`sqja36ep.md`, `bulk_caps.md`, `tvs_bat_smdj16a.md`, `rp2350a.md`, each of which cites the datasheet page. "
  "(p.N) below is the page in that part's datasheet. ASSUMED = not from a datasheet. [calc] = my arithmetic. "
  "[curve] = read by eye from a datasheet figure. QS = TI quick-start spreadsheet SLVRBJ1.\n")
P("**Values confirmed on a rendered datasheet page (min / typ / max column position checked by eye, 110 dpi):**\n")
P("- LM5123-Q1 p.6 (absolute maximums): BIAS 50 V, UVLO BIAS + 0.3 V, CSP 50 V, VOUT 65 V, SW 60 V, PGOOD VOUT + 0.3 V, VCC 5.8 V, "
  "all in the MAX column; -0.3 V in the MIN column; note 4: VREF sources 50 uA maximum.")
P("- LM5123-Q1 p.8: EN rising 0.45 / 0.55 / 0.65 V, EN falling 0.35 / 0.45 / 0.55 V, UVLO rising 1.05 / 1.1 / 1.15 V, "
  "UVLO falling 1.025 / 1.075 / 1.125 V, UVLO hysteresis current 8 / 10 / 12 uA, VCC 4.75 / 5 / 5.25 V, "
  "BIAS active current 1.2 typ / 1.5 max mA.")
P("- LM5123-Q1 p.9: VREF 0.99 / 1 / 1.005 V, VOUT at TRK 0.5 V 29.7 / 30 / 30.3 V, TRK bias 1 uA in the MAX column, "
  "soft-start current 17 / 20 / 23 uA, VCC current limit 100 mA in the MIN column.")
P("- LM5123-Q1 p.10: current limit 54 / 60 / 66 mV, slope compensation 45 mV in the TYP column only, sense gain 10 TYP only, "
  "CSN bias 1 uA MAX, Gm 1 mA/V TYP only, fSW 85 / 100 / 115 kHz and 1980 / 2200 / 2420 kHz, DMAX 90 / 94 / 98 % and "
  "75 / 80 / 83 %, minimum off-time 70 / 95 / 115 ns, OVP rising 104.5 / 108 / 111 %, PGOOD falling 89.5 / 92 / 95.5 %.")
P("- LM5123-Q1 p.11: dead times 20 ns and 22 ns in the TYP column only; LO driver drop at 100 mA 0.08 typ / 0.17 max V (high state) and "
  "0.04 typ / 0.1 max V (low state); PGOOD switch 90 typ / 180 max ohm.")
P("- LM74910-Q1 p.7: EN rising 0.6 / 0.8 / 1.05 V, EN falling 0.41 / 0.7 / 0.98 V, EN current 200 nA MAX, IQ 630 typ / 750 max uA, "
  "UVLO rising 0.585 / 0.6 / 0.63 V, falling 0.533 / 0.55 / 0.573 V, SW switch 10 / 22.5 / 46 ohm, sense offset -2.1 / +2.1 mV, "
  "IMON scaling 82 / 90 / 97, ILIM comparator rising 1.08 / 1.22 / 1.32 V, ISCP bias 9.5 / 10.5 / 12 uA.")
P("- LM74910-Q1 p.8: short-circuit threshold 17.86 / 20 / 22.77 mV (31 mV typ with 1 k), IMON accuracy +/-12.5 % at 20 mV, "
  "TMR source 65 / 85 / 97 uA, TMR trip 1.1 / 1.2 / 1.4 V, forward regulation 3.6 / 10.5 / 13.4 mV, DGATE drive 9.2 / 11.5 / 14 V.")
P("- LM74910-Q1 p.9: HGATE drive 10 / 11.1 / 14.5 V, HGATE source 39 / 55 / 75 uA, HGATE sink 128 mA in the MIN column, "
  "UVLO turn-off deglitch 5 typ / 7 max us.")
P("- LM74910-Q1 p.10: short-circuit turn-off delay 3 typ / 5.5 max us; overcurrent and retry delays TYP only.")
P("- NTMFS5C670NL p.1, p.2: 60 V, VGS +/-20 V, RDS(on) at 4.5 V 7.0 typ / 8.8 max mohm, VGS(th) 1.2 min / 2.0 max V, "
  "gFS 82 S typ, QG 9.0 nC, QGS 4.5 nC, QGD 2.0 nC, Coss 640 pF, QRR 19 nC (all TYP column only), VSD 0.9 typ / 1.2 max V, "
  "RthJA 41 C/W, ID 12 A at TA 100 C.")
P("- SQJA36EP p.1, p.2: 40 V, VGS +/-20 V, RDS(on) 1.03 typ / 1.24 max mohm, 1.90 mohm max at 125 C, VGS(th) 2.5 / 3.0 / 3.5 V, "
  "Ciss 5309 typ / 6636 max pF, gFS 95 S typ, VSD 1.1 V max, RthJA 68 C/W.")
P("- SRP1265A p.1: 6.8 uH +/-20 %, DCR 9.5 typ / 11.5 max mohm, Irms 11.5 A, Isat 18 A, height 6.2 +/-0.3 mm. "
  "p.3: inductance and temperature-rise curves for the 6R8M (300 dpi crop).")
P("- HMK325C7475KN p.2: DC-bias, temperature, ESR and ripple-heating curves (130 dpi).\n")
P("NOT re-rendered by me (taken from the .md files as written there): LM5123 p.7 thermal table (single values, not min / max); "
  "LM74910 p.5 absolute maximums (`lm74910-q1.md` records that it was checked against the rendered page) and p.6 thermal table; "
  "OS-CON tables (each column is named in its header: ESR max, allowable ripple); TVS table (columns named in the header).\n")

# ---------------------------------------------------------------- 1. block and operating points
P("## 1. Block, nets and operating points\n")
P("`VBAT` (fused bus) -> Q1 (ideal diode FET, source on VBAT) -> RSNS 2 mohm -> Q2 (disconnect FET) -> `VSL_IN` "
  "-> CIN -> RS 5 mohm -> L 6.8 uH -> `SW` -> QH -> `VSL_30V` -> COUT -> Starlink connector. QL from SW to PGND. "
  "LM74910-Q1 drives Q1 / Q2; LM5123-Q1 drives QL / QH and takes BIAS and CSP from `VSL_IN`.\n")
P(f"Sizing power: {POUT:.0f} W out ({VOUT:.0f} V x {IOUT} A). Sizing efficiency {ETA_SIZING*100:.0f} % (ASSUMED, deliberately low; "
  "section 14 estimates the real figure). Duty D = 1 - VIN / VOUT (ideal).\n")
P("| VIN (V) | What it is | D | Input current at 66 W (A) |\n|---|---|---|---|")
for v, nm in zip(VINS, ("survival floor: must not be damaged", "design minimum (PWR-008)", "nominal", "full battery")):
    P(f"| {v} | {nm} | {1 - v/VOUT:.3f} | {POUT/(ETA_SIZING*v):.2f} |")
P("")
dmax_need = 1 - V_SURV / VOUT
P(f"- Duty needed is at most {dmax_need:.3f} (at {V_SURV} V). The lowest DMAX anywhere in the table is {DMAX_MIN*100:.0f} % "
  "(at 2.2 MHz; 90 % min at 100 kHz) (p.10). Passes at any frequency.")

# ---------------------------------------------------------------- 2. output voltage
P("\n## 2. Output voltage: VREF / TRK divider (PWR-008)\n")
RVT = RVB = 15.0e3
R_TOL_V = 0.001
P("The LM5123 has no feedback pin. VOUT = 60 x RVREFB / (RVREFT + RVREFB) in the upper range (p.20, eq. 5); the range is picked "
  "by the total VREF-to-AGND resistance, 20 k to 35 k for 15 to 57 V (p.18).\n")
ratio = RVB / (RVT + RVB)
r_lo = RVB * (1 - R_TOL_V) / (RVT * (1 + R_TOL_V) + RVB * (1 - R_TOL_V))
r_hi = RVB * (1 + R_TOL_V) / (RVT * (1 - R_TOL_V) + RVB * (1 + R_TOL_V))
vo = (VOUT_30[0] * r_lo / 0.5, VOUT_30[1] * ratio / 0.5, VOUT_30[2] * r_hi / 0.5)
P(f"Chosen: RVREFT = RVREFB = {fmt(RVT)} 0.1 %, CVREF = 470 pF (p.20).\n")
P("| Item | Min | Typ | Max | Limit | Source |\n|---|---|---|---|---|---|")
P(f"| TRK ratio | {r_lo:.5f} | {ratio:.5f} | {r_hi:.5f} | | [calc] 0.1 % resistors |")
P(f"| VOUT from the part alone, TRK = 0.5 V (V) | {VOUT_30[0]} | {VOUT_30[1]} | {VOUT_30[2]} | | p.9 |")
P(f"| **VOUT with resistor tolerance (V)** | **{vo[0]:.2f}** | **{vo[1]:.2f}** | **{vo[2]:.2f}** | Starlink accepts 12 to 48 V (SPEC) | [calc] |")
sum_lo, sum_hi = (RVT + RVB) * (1 - R_TOL_V), (RVT + RVB) * (1 + R_TOL_V)
P(f"| RVREFT + RVREFB (k) | {sum_lo/1e3:.2f} | {(RVT+RVB)/1e3:.2f} | {sum_hi/1e3:.2f} | 20 to 35 | p.18 |")
P(f"| VREF load (uA) | | {VREF[1]/(RVT+RVB)*1e6:.1f} | {VREF[2]/sum_lo*1e6:.1f} | 50 max | p.6 |")
P(f"| Overvoltage threshold (V) | {OVP_R[0]*vo[0]:.1f} | {OVP_R[1]*30:.1f} | {OVP_R[2]*vo[2]:.1f} | | p.10 x VOUT [calc] |")
P(f"| PGOOD falls below (V) | {UV_F[0]*vo[0]:.1f} | {UV_F[1]*30:.1f} | {UV_F[2]*vo[2]:.1f} | | p.10 x VOUT [calc] |")
P("")
P(f"- Result: {vo[0]:.2f} to {vo[2]:.2f} V, which is {((vo[0]/30)-1)*100:+.1f} % / {((vo[2]/30)-1)*100:+.1f} %.")
P(f"- TRK bias current is 1 uA max (p.9). The divider's source resistance is {RVT*RVB/(RVT+RVB)/1e3:.1f} k, lower than the "
  "8.75 k of TI's 35 k test divider, so the p.9 accuracy row covers it [calc].")
P("- Hazard for the schematic review: a divider total between 35 k and 75 k is undefined, and 75 k to 100 k silently selects the "
  "5 to 20 V range (p.18). Both resistors must be 15.0 k.")
VOVP_MAX = OVP_R[2] * vo[2]

# ---------------------------------------------------------------- 3. frequency
P("\n## 3. Switching frequency and RT\n")
RT = 49.9e3
fsw = 2.21e10 / (RT + 955)
FTOL = 0.15                       # ASSUMED: the wider of the two tested points (+/-15 % at 100 kHz, +/-10 % at 2.2 MHz)
f_lo = 2.21e10 / (RT * 1.01 + 955) * (1 - FTOL)
f_hi = 2.21e10 / (RT * 0.99 + 955) * (1 + FTOL)
P("RT = 2.21e10 / fSW - 955 (p.21, eq. 6).\n")
P(f"Chosen: RT = {fmt(RT)} 1 % (the EVM value, `lm5123evm.md` R22). fSW = {fsw/1e3:.1f} kHz typical.\n")
P("| | Min | Typ | Max | Basis |\n|---|---|---|---|---|")
P(f"| fSW (kHz) | {f_lo/1e3:.0f} | {fsw/1e3:.1f} | {f_hi/1e3:.0f} | ASSUMED +/-15 %: the datasheet tests only 100 kHz (+/-15 %) and 2.2 MHz (+/-10 %) (p.10); plus 1 % on RT [calc] |")
P("")
P(f"- Minimum off-time 115 ns max (p.10) is {115e-9*f_hi*100:.1f} % of the shortest period: no limit on the duty needed here [calc].")

# ---------------------------------------------------------------- 4. inductor
P("\n## 4. Inductor: SRP1265A-6R8M (PWR-019)\n")
P("Ripple dI = VIN x D / (L x fSW); peak = input current + dI / 2 (standard boost relations, the same as QS B58, B59). "
  f"Input current = {POUT:.0f} W / ({ETA_SIZING} x VIN).\n")
P("Inductance against current, read from the p.3 chart [curve]:\n")
P("| DC current (A) | " + " | ".join(f"{i:g}" for i, _ in L_CURVE) + " |\n|" + "---|" * (len(L_CURVE) + 1))
P("| L typical (uH) | " + " | ".join(f"{l:.2f}" for _, l in L_CURVE) + " |")
P("| Fraction of zero-current value | " + " | ".join(f"{l/L_CURVE[0][1]:.2f}" for _, l in L_CURVE) + " |")
P("")
P("**The chart and the table disagree.** The table rates Isat = 18 A for a 20 % drop (p.1). The typical curve on p.3 reaches "
  "a 20 % drop (5.44 uH) at about 14.7 A and is about 29 % down at 18 A [curve]. Both are used below; the curve is the harsher one.\n")


def op(vin, l0, f, eta=ETA_SIZING):
    d = 1 - vin / VOUT
    iin = POUT / (eta * vin)
    l = l0 * kL(iin)
    rip = vin * d / (l * f)
    return dict(vin=vin, d=d, iin=iin, l=l, rip=rip, pk=iin + rip / 2, val=iin - rip / 2,
                rms=math.sqrt(iin ** 2 + rip ** 2 / 12))


P("| VIN (V) | Case | L used (uH) | fSW (kHz) | Input current (A) | Ripple p-p (A) | Ripple / input | **Peak (A)** | RMS (A) |\n|---|---|---|---|---|---|---|---|---|")
OPS = {}
for v in VINS:
    for nm, l0, f in (("typical", L_NOM, fsw), ("worst: L -20 %, fSW min", L_NOM * (1 - L_TOL), f_lo)):
        o = op(v, l0, f)
        OPS[(v, nm[:5])] = o
        P(f"| {v} | {nm} | {o['l']*1e6:.2f} | {f/1e3:.0f} | {o['iin']:.2f} | {o['rip']:.2f} | {o['rip']/o['iin']*100:.0f} % | **{o['pk']:.2f}** | {o['rms']:.2f} |")
P("")
P("\"L used\" is the tolerance value times the [curve] fraction at the input current.\n")
pk105, pk92 = OPS[(V_MIN, "worst")]["pk"], OPS[(V_SURV, "worst")]["pk"]
ISAT_CURVE = 14.7
P("| Check | Value | Limit | Result |\n|---|---|---|---|")
P(f"| **PWR-019: Isat / peak at 10.5 V, worst case** (table Isat 18 A) | {L_ISAT/pk105:.2f} x | >= 1.25 x | {'pass' if L_ISAT/pk105 >= 1.25 else 'FAIL'} |")
P(f"| Same, using the curve's 20 % point (14.7 A) [curve] | {ISAT_CURVE/pk105:.2f} x | >= 1.25 x | {'pass' if ISAT_CURVE/pk105 >= 1.25 else 'FAIL'} |")
P(f"| Isat / peak at 9.2 V, worst case (table / curve) | {L_ISAT/pk92:.2f} x / {ISAT_CURVE/pk92:.2f} x | >= 1.25 x | {'pass' if ISAT_CURVE/pk92 >= 1.25 else 'FAIL'} |")
rms105, rms92 = OPS[(V_MIN, "worst")]["rms"], OPS[(V_SURV, "worst")]["rms"]
P(f"| RMS current / Irms at 10.5 V | {rms105:.2f} A / {L_IRMS} A = {rms105/L_IRMS*100:.0f} % | <= 80 % | {'pass' if rms105/L_IRMS <= 0.8 else 'FAIL'} |")
P(f"| RMS current / Irms at 9.2 V | {rms92:.2f} A / {L_IRMS} A = {rms92/L_IRMS*100:.0f} % | <= 80 % | {'pass' if rms92/L_IRMS <= 0.8 else 'FAIL'} |")
P(f"| Height | {L_H_MAX} mm max (p.1) | 8.0 mm under the heat spreader | pass |")
P("")
P("Isat and Irms carry no min / typ / max label in the Bourns table (p.1); treat them as typical.\n")

# ---------------------------------------------------------------- 5. sense resistor and current limit
P("## 5. Current-sense resistor and cycle-by-cycle limit\n")
RS, RS_TOL = 5e-3, 0.01
RS_ERR = RS_TOL + RS_TCR * DT_R              # 1.44 % [calc]: tolerance + TCR over 25 +/- 40 C (wslp25125l000fea.md section 5)
ilim = (VCLTH[0] / (RS * (1 + RS_ERR)), VCLTH[1] / RS, VCLTH[2] / (RS * (1 - RS_ERR)))
ilim_old = (VCLTH[0] / (RS * (1 + RS_TOL)), VCLTH[1] / RS, VCLTH[2] / (RS * (1 - RS_TOL)))   # previous issue: 1 % only, no TCR
P("IPEAK-CL = 60 mV / RS, constant over input and output voltage (p.26, eq. 12). Threshold 54 / 60 / 66 mV (p.10).\n")
P(f"Chosen: RS = R1212 = **WSLP25125L000FEA** ({RS*1e3:.0f} mohm 1 %, {RS_P:.0f} W at 70 C, component TCR +/-{RS_TCR*1e6:.0f} ppm/C including the terminals for 5 to 6.9 mohm, "
  f"inductance {RS_L[0]*1e9:.1f} to {RS_L[1]*1e9:.0f} nH; `wslp25125l000fea.md` section 3, p.1, p.2). The calc assumed 5 mohm 1 % with no temperature term: value and tolerance are confirmed, "
  f"and the TCR is now added over 25 +/- {DT_R:.0f} C: 1 % + {RS_TCR*DT_R*100:.2f} % = {RS_ERR*100:.2f} % [calc]. Kelvin sensed, between CIN and the inductor. Sense filter as the EVM: 0 ohm on CSP, "
  "100 ohm on CSN, 100 pF across the pins (`lm5123evm.md` R5, R6, C27). Do not mirror it: CSP draws 110 uA (p.10).\n")
P("| | Min | Typ | Max |\n|---|---|---|---|")
P(f"| **Cycle-by-cycle peak limit (A)** | **{ilim[0]:.2f}** | **{ilim[1]:.2f}** | **{ilim[2]:.2f}** |")
P(f"| before this revision (1 % only) | {ilim_old[0]:.2f} | {ilim_old[1]:.2f} | {ilim_old[2]:.2f} |")
P("")
P(f"- Error from the 100 ohm CSN resistor: 1 uA max x 100 ohm = 0.1 mV, {0.1e-3/VCLTH[1]*100:.2f} % of the threshold [calc].\n")
P("| Check | Value | Result |\n|---|---|---|")
P(f"| Limit min / needed peak at 10.5 V (worst case, {ETA_SIZING*100:.0f} % efficiency) | {ilim[0]:.2f} / {pk105:.2f} = {ilim[0]/pk105:.2f} | {'pass' if ilim[0] > pk105 else 'FAIL'} |")
P(f"| Limit min / needed peak at 9.2 V (worst case) | {ilim[0]:.2f} / {pk92:.2f} = {ilim[0]/pk92:.2f} | {'pass, thin' if ilim[0] > pk92 else 'FAIL'} |")
P(f"| Limit max / Isat, table 18 A | {ilim[2]:.2f} / 18 = {ilim[2]/L_ISAT*100:.0f} % | {'pass (<= 80 %)' if ilim[2]/L_ISAT <= 0.8 else 'pass (< 100 %), not <= 80 %'} |")
P(f"| Limit max / curve 20 % point 14.7 A [curve] | {ilim[2]:.2f} / 14.7 = {ilim[2]/ISAT_CURVE*100:.0f} % | below it; inductance at the limit is about {interp(L_CURVE, ilim[2]):.1f} uH typical |")
P(f"| QS recommendation: Isat >= 1.15 x typical limit (QS B96, B97) | {1.15*ilim[1]:.1f} A | table 18 A passes; curve 14.7 A passes |")
P("")
# lowest input voltage that still delivers 66 W under the minimum limit
vv = V_SURV
while vv > 6:
    o = op(vv, L_NOM * (1 - L_TOL), f_lo)
    if o["pk"] > ilim[0]:
        break
    vv -= 0.01
P(f"- With every tolerance against us the minimum limit is reached at about {vv:.1f} V input for 66 W out [calc]. Below that the "
  "output droops; nothing is damaged by the limit itself.")
P(f"- RS dissipation: {rms105**2*RS:.2f} W at 10.5 V, {rms92**2*RS:.2f} W at 9.2 V, {ilim[2]**2*RS:.2f} W if held at the maximum "
  f"limit [calc]. Against the WSLP2512's {RS_P:.0f} W (P70, p.1): {rms105**2*RS/RS_P*100:.0f} % / {rms92**2*RS/RS_P*100:.0f} % / {ilim[2]**2*RS/RS_P*100:.0f} %. "
  f"Derating (p.3, confirmed on the rendered page; `wslp25125l000fea.md` concern 2): full power up to 70 C ambient, then a straight line to zero at 170 C. At a 60 C board none applies; "
  f"at 85 C the rating is 85 % = {RS_P*0.85:.2f} W and the three figures are {rms105**2*RS/(RS_P*0.85)*100:.0f} % / {rms92**2*RS/(RS_P*0.85)*100:.0f} % / {ilim[2]**2*RS/(RS_P*0.85)*100:.0f} % of it [calc].")
P("\n**Slope compensation (p.25, eq. 11):** 0.5 x (VLOAD - VSUPPLY) / LM x RS x Margin < VSLOPE x fSW, Margin 1.5 to 1.7. "
  "VSLOPE = 45 mV is a typical-only figure (p.10).\n")
P("| VIN (V) | Case | L at the peak current (uH) | Left side at margin 1.0 (V/s) | Right side (V/s) | **Margin available** | TI asks |\n|---|---|---|---|---|---|---|")
slope_min = 9
for v in (V_SURV, V_MIN, V_MAX):
    for nm, l0, f in (("typical", L_NOM, fsw), ("worst", L_NOM * (1 - L_TOL), f_lo)):
        o = op(v, l0, f)
        lpk = l0 * kL(o["pk"])
        lhs = 0.5 * (VOUT - v) / lpk * RS * (1 + RS_ERR if nm == "worst" else 1)
        rhs = VSLOPE * f
        slope_min = min(slope_min, rhs / lhs)
        P(f"| {v} | {nm} | {lpk*1e6:.2f} | {lhs:.0f} | {rhs:.0f} | **{rhs/lhs:.2f}** | 1.5 to 1.7 |")
P("")
P(f"- Lowest margin {slope_min:.2f}, at 9.2 V with L -20 %, fSW at its assumed minimum and RS +{RS_ERR*100:.2f} % (tolerance and TCR) all at once. Every corner meets 1.5; "
  "every corner except that one meets 1.7. Theory needs 1.0. Check for sub-harmonic ripple on the bench at the lowest input voltage.")

# ---------------------------------------------------------------- 6. FETs
P("\n## 6. Boost FETs QL / QH: NTMFS5C670NL, one per position\n")
qg5 = Q_QG45 + (Q_QG10 - Q_QG45) * (5.0 - 4.5) / (10 - 4.5)
ig = 2 * qg5 * f_hi
P("Loss formulas are those of TI's calculator (QS sheet Eff_vs_IOUT, columns AF to AN), fed with the FET datasheet values:\n")
P("- Low-side RMS current = sqrt(D x (Ipk^2 + dI^2 / 3 - Ipk x dI)); conduction = Irms^2 x RDS(on) (QS AF, AG).")
P("- Switching = VOUT x IIN / 2 x fSW x (tr + tf), tr = (QGD + QGS / 2) x Rdrv / (VCC - Vsp), tf = (QGD + QGS / 2) x Rdrv / Vsp, "
  "Vsp = VTH + IIN / gFS (QS AH, B248 to B250). Rdrv = 5 ohm is TI's spreadsheet constant, flagged in the spreadsheet itself as unchecked (QS B242, H242).")
P("- Reverse recovery = (VOUT + VSD) x QRR x fSW (QS AM). The spreadsheet books it to the high side; I book it to the low-side FET, "
  "where the recovery current flows at turn-on. This is the harsher choice for the hotter part.")
P("- Dead time = VSD x fSW x (tDLH x Ipk + tDHL x Ivalley), body diode of QH (QS AN uses one interval; both are counted here).")
P("- Output-capacitance loss = 2 x 0.5 x Coss x VOUT^2 x fSW, both FETs, booked to the low side [calc; Coss taken constant at its 25 V value, "
  "ASSUMED; not in the TI spreadsheet].")
P(f"- RDS(on) = 8.8 mohm max at 4.5 V (p.2) x {Q_K_HOT} at 125 C [curve]. VCC is 4.75 V minimum (LM5123 p.8), above the 4.5 V rating point.")
P(f"- VTH = 2.0 V max, gFS = 82 S, QGS 4.5 nC, QGD 2.0 nC, QRR 19 nC, Coss 640 pF, VSD 1.2 V max (p.2). The dynamic values are typical only.\n")


def losses(vin, f=None, eta=ETA_SIZING):
    f = f or fsw
    o = op(vin, L_NOM, f, eta)
    d, iin, rip, pk, val = o["d"], o["iin"], o["rip"], o["pk"], o["val"]
    r = {"o": o}
    rds = Q_RDS45[1] * Q_K_HOT
    irms_ls = math.sqrt(d * (pk ** 2 + rip ** 2 / 3 - pk * rip))
    irms_hs = math.sqrt((1 - d) * (pk ** 2 + rip ** 2 / 3 - pk * rip))
    vsp = Q_VTH[1] + iin / Q_GFS
    tr = (Q_QGD + Q_QGS / 2) * R_DRV / (VCC[0] - vsp)
    tf = (Q_QGD + Q_QGS / 2) * R_DRV / vsp
    r["irms_ls"], r["irms_hs"], r["tr"], r["tf"] = irms_ls, irms_hs, tr, tf
    r["ls_cond"] = irms_ls ** 2 * rds
    r["ls_sw"] = VOUT * iin / 2 * f * (tr + tf)
    r["ls_qrr"] = (VOUT + Q_VSD[1]) * Q_QRR * f
    r["ls_coss"] = 2 * 0.5 * Q_COSS * VOUT ** 2 * f
    r["QL"] = r["ls_cond"] + r["ls_sw"] + r["ls_qrr"] + r["ls_coss"]
    r["hs_cond"] = irms_hs ** 2 * rds
    r["hs_dead"] = Q_VSD[1] * f * (T_DLH * pk + T_DHL * val)
    r["QH"] = r["hs_cond"] + r["hs_dead"]
    r["l_dcr"] = o["rms"] ** 2 * DCR[1] * K_CU_HOT
    r["l_core"] = abs(7.759e-3 * f ** 0.9458 * (0.00787 * rip) ** 2.304)      # QS Eff_vs_IOUT AR: TI's generic core-loss fit, not Bourns data
    r["L"] = r["l_dcr"] + r["l_core"]
    r["RS"] = o["rms"] ** 2 * RS
    r["U_boost"] = vin * (2 * qg5 * f + IBIAS_ACT_MAX)
    r["Q1"] = iin * max(V_AC_REG[2], iin * S_RDS[2])
    r["RSNS"] = iin ** 2 * RSNS
    r["Q2"] = iin ** 2 * S_RDS[2]
    r["U_sw"] = vin * IQ_ON_MAX
    return r


P("| VIN (V) | QL RMS (A) | QL conduction (W) | QL switching (W) | QL recovery (W) | QL Coss (W) | **QL total (W)** | QH RMS (A) | QH conduction (W) | QH dead time (W) | **QH total (W)** |\n|---|---|---|---|---|---|---|---|---|---|---|")
LOSS = {}
for v in VINS:
    r = losses(v)
    LOSS[v] = r
    P(f"| {v} | {r['irms_ls']:.2f} | {r['ls_cond']:.2f} | {r['ls_sw']:.2f} | {r['ls_qrr']:.2f} | {r['ls_coss']:.2f} | **{r['QL']:.2f}** | {r['irms_hs']:.2f} | {r['hs_cond']:.2f} | {r['hs_dead']:.2f} | **{r['QH']:.2f}** |")
P("")
r = LOSS[V_MIN]
P(f"Switch-node edge times from the same formulas: rise {r['tr']*1e9:.1f} ns, fall {r['tf']*1e9:.1f} ns at 10.5 V [calc].\n")
tj_lim = Q_TJ - 20
P(f"Junction temperature, Tj = reference + P x RthJA, RthJA = {Q_RTH_JA:.0f} C/W on 650 mm2 of 2 oz copper (p.1, Note 2). "
  f"Limit: Tj max {Q_TJ:.0f} C - 20 C = {tj_lim:.0f} C.\n")
P("| VIN (V) | QL Tj at 45 C ambient | QL Tj from a 60 C board | QH Tj at 45 C | QH Tj from 60 C | Limit | Largest RthJA that still passes for QL from 60 C |\n|---|---|---|---|---|---|---|")
for v in VINS:
    r = LOSS[v]
    P(f"| {v} | {T_AMB + r['QL']*Q_RTH_JA:.0f} C | {T_BOARD + r['QL']*Q_RTH_JA:.0f} C | {T_AMB + r['QH']*Q_RTH_JA:.0f} C | {T_BOARD + r['QH']*Q_RTH_JA:.0f} C | {tj_lim:.0f} C | {(tj_lim - T_BOARD)/r['QL']:.0f} C/W |")
P("")
r92 = LOSS[V_SURV]
P(f"- QL is the hot part: {LOSS[V_MIN]['QL']:.2f} W at 10.5 V and {r92['QL']:.2f} W at 9.2 V, mostly switching loss. It passes only if the board "
  f"gives it about {Q_RTH_JA:.0f} C/W, which onsemi ties to 650 mm2 of 2 oz copper. With {(tj_lim - T_BOARD)/LOSS[V_MIN]['QL']:.0f} C/W or worse it fails at 10.5 V from a 60 C board.")
P("- The switching term rests on TI's unchecked 5 ohm driver constant and on typical gate charges. Cross-reference: the EVM's low-side FETs "
  "(two of this part in parallel) read 58 to 60 C at 8 V in, 200 W, no airflow (`lm5123evm.md` section 8, p.10 of the guide), on a 94 x 79 mm "
  "four-layer board with 2 oz outer copper. That suggests the formula is pessimistic, but the EVM has far more copper than Dome A will.")
_o = LOSS[V_MIN]["o"]
_vsp = Q_VTH[1] + _o["iin"] / Q_GFS
_tr2 = (Q_QGD + Q_QGS / 2) * (DRV_UP_MAX + RG_FET_ASSUMED) / (VCC[0] - _vsp)
_tf2 = (Q_QGD + Q_QGS / 2) * (DRV_DN_MAX + RG_FET_ASSUMED) / _vsp
_psw2 = VOUT * _o["iin"] / 2 * fsw * (_tr2 + _tf2)
QL_ALT = LOSS[V_MIN]["QL"] - LOSS[V_MIN]["ls_sw"] + _psw2
P(f"- Second estimate of the switching term from the datasheet's own driver figures: LO drop at 100 mA is 0.17 V max high and 0.1 V max low (p.11), "
  f"that is {DRV_UP_MAX:.1f} ohm and {DRV_DN_MAX:.1f} ohm [calc], plus ASSUMED 1 ohm inside the FET. That gives {_psw2:.2f} W instead of {LOSS[V_MIN]['ls_sw']:.2f} W at 10.5 V, "
  f"QL total {QL_ALT:.2f} W, {T_BOARD + QL_ALT*Q_RTH_JA:.0f} C from a 60 C board. The table above keeps TI's harsher 5 ohm figure as the budget.")
P(f"- Voltage: 30 V is {30/Q_VDS*100:.0f} % of 60 V; the highest overvoltage threshold {VOVP_MAX:.1f} V is {VOVP_MAX/Q_VDS*100:.0f} % (limit 80 % = 48 V). "
  f"That leaves {0.8*Q_VDS - VOVP_MAX:.1f} V for switch-node ringing before the 80 % line.")
P(f"- Current: QL RMS {r92['irms_ls']:.2f} A at 9.2 V is {r92['irms_ls']/Q_ID_TA100*100:.0f} % of the 12 A rating at TA 100 C (p.1); limit 80 %.")
P(f"- Gate: VCC 5.25 V max is {VCC[2]/Q_VGS*100:.0f} % of +/-20 V. Driver current IG = 2 x QG(5 V) x fSW = 2 x {qg5*1e9:.0f} nC x {f_hi/1e3:.0f} kHz = "
  f"{ig*1e3:.1f} mA against the 100 mA minimum VCC limit (p.17 eq. 1, p.9). QG at 5 V is interpolated between the 4.5 V and 10 V figures [calc].")
P(f"- Height {Q_H_MAX} mm.")

# ---------------------------------------------------------------- 7. output capacitors
P("\n## 7. Output capacitors (PWR-020)\n")
N_CC_OUT, N_CP_OUT = 8, 2
cc30 = CC_NOM * (1 + CC_BIAS[30.0])
cc30_min = CC_NOM * (1 - CC_TOL) * (1 + CC_BIAS[30.0]) * (1 + CC_TEMP_HOT)
cc0_max = CC_NOM * (1 + CC_TOL)
co_typ = N_CC_OUT * cc30 + N_CP_OUT * CP_NOM
co_min = N_CC_OUT * cc30_min + N_CP_OUT * CP_NOM * (1 - CP_TOL)
co_max0 = N_CC_OUT * cc0_max + N_CP_OUT * CP_NOM * (1 + CP_TOL)      # at 0 V bias: what the inrush sees
co_max30 = N_CC_OUT * CC_NOM * (1 + CC_TOL) * (1 + CC_BIAS[30.0] + 0.05) + N_CP_OUT * CP_NOM * (1 + CP_TOL)
P(f"Chosen: {N_CC_OUT} x 4.7 uF 100 V X7S 1210 (Taiyo Yuden HMK325C7475KN-TE) + {N_CP_OUT} x 15 uF 100 V OS-CON (Panasonic 100SXV15M) "
  "+ 2 x 0.1 uF 100 V 0603 at the FETs + 0.1 uF 100 V at the VOUT/SENSE pin (p.21).\n")
P("| Item | Value | Source |\n|---|---|---|")
P(f"| Ceramic DC-bias loss at 30 V | {CC_BIAS[30.0]*100:.0f} % (about {CC_BIAS[33.3]*100:.0f} % at 33.3 V) | [curve] hmk325c7475kn p.2, +/-5 points, \"reference only\" data |")
P(f"| Ceramic effective, each | {cc30*1e6:.2f} uF typical at 30 V; {cc30_min*1e6:.2f} uF with -10 % tolerance and {CC_TEMP_HOT*100:.0f} % hot | [calc] |")
P(f"| OS-CON, each | 15 uF +/-20 %, ESR 40 mohm max, 2350 mA rms allowed at or below 105 C, 12.0 mm tall | oscon_sxv p.1, p.2 |")
P(f"| **Total effective at 30 V** | **{co_typ*1e6:.0f} uF typical, {co_min*1e6:.0f} uF minimum, {co_max30*1e6:.0f} uF maximum** | [calc] |")
P(f"| Total at 0 V bias (what the inrush charges) | {co_max0*1e6:.0f} uF maximum | [calc] |")
P(f"| **PWR-020: ceramic voltage use** | 30 V / 100 V = {30/CC_V*100:.0f} %; {VOVP_MAX:.1f} V / 100 V = {VOVP_MAX/CC_V*100:.0f} % (limit 50 %) | pass |")
P(f"| OS-CON voltage use | {30/CP_V*100:.0f} % (limit 80 %) | pass |")
P("")
P("PWR-020 reads \"at <= 50 % of rated voltage after DC-bias derating\": the voltage ratio passes at 30 %, and the capacitance used in "
  "every line below is the DC-bias-derated one.\n")


def cap_split(i_rms, f, n_c, c_c, n_p, c_p, esr_p):
    w = 2 * PI * f
    zc = CC_ESR / n_c + 1 / (1j * w * n_c * c_c)
    zp = esr_p / n_p + 1 / (1j * w * n_p * c_p)
    zpar = zc * zp / (zc + zp)
    return i_rms * abs(zp / (zc + zp)), i_rms * abs(zc / (zc + zp)), zpar


P("RMS current into the output bank: sqrt(IOUT^2 x D / (1 - D) + (1 - D) x dI^2 / 12) [calc, standard]; TI's form is "
  "sqrt((1 - D) x (IOUT^2 x D / (1 - D)^2 + dI^2 / 3)) (QS B109). Ripple voltage = IOUT x D / (fSW x C) plus peak current x the bank's resistive part.\n")
P("| VIN (V) | Bank RMS (A) | TI form (A) | Into the 8 ceramics (A), each (A) | Into the 2 OS-CON (A), each (A) | OS-CON use of 2.35 A | Ripple p-p at minimum C (mV) |\n|---|---|---|---|---|---|---|")
CAPL = {}
for v in VINS:
    o = LOSS[v]["o"]
    d = o["d"]
    irms = math.sqrt(IOUT ** 2 * d / (1 - d) + (1 - d) * o["rip"] ** 2 / 12)
    iti = math.sqrt((1 - d) * (IOUT ** 2 * d / (1 - d) ** 2 + o["rip"] ** 2 / 3))
    ic, ip, zpar = cap_split(irms, fsw, N_CC_OUT, cc30, N_CP_OUT, CP_NOM, CP_ESR)
    rip_v = IOUT * d / (f_lo * co_min) + o["pk"] * zpar.real
    CAPL[v] = (ic, ip, irms)
    P(f"| {v} | {irms:.2f} | {iti:.2f} | {ic:.2f}, {ic/N_CC_OUT:.2f} | {ip:.2f}, {ip/N_CP_OUT:.2f} | {ip/N_CP_OUT/CP_RIPPLE*100:.0f} % | {rip_v*1e3:.0f} |")
P("")
P(f"- Ceramics: about {CAPL[V_SURV][0]/N_CC_OUT:.2f} A rms each at worst; the part heats about 10 C at {CC_RIPPLE_10C} A rms [curve]. Negligible.")
P("- The split uses each bank's impedance at fSW (ceramic ESR 5 mohm [curve], OS-CON ESR at its 40 mohm maximum). If the ceramics were absent "
  f"the two OS-CON would carry {CAPL[V_SURV][2]/N_CP_OUT:.2f} A each, {CAPL[V_SURV][2]/N_CP_OUT/CP_RIPPLE*100:.0f} % of rating: still inside 80 %.")
wz_rhp_105 = (VOUT / IOUT) * (V_MIN / VOUT) ** 2 / L_NOM
dev = 0.5 * IOUT / (co_min * wz_rhp_105 / 5)
P(f"- Load-step estimate, TI's method (QS B104 to B108): deviation = 0.5 x IOUT / (C x 2 pi fc), fc = RHP zero / 5 = {wz_rhp_105/5/2/PI/1e3:.1f} kHz at 10.5 V. "
  f"With {co_min*1e6:.0f} uF: {dev:.2f} V ({dev/30*100:.1f} %) for a 1.1 A step. TI's default target of 1 % would need {0.5*IOUT/(0.3*wz_rhp_105/5)*1e6:.0f} uF. "
  f"PGOOD does not fall until -{(1-UV_F[2])*100:.1f} % ({(1-UV_F[2])*30:.2f} V) and OVP does not act until +{(OVP_R[0]-1)*100:.1f} %, so {dev/30*100:.1f} % is acceptable; "
  "the Starlink itself accepts 12 to 48 V.")
P("- Height: the OS-CON is 12.0 mm. It must sit outside the heat-spreader zone (8.0 mm limit) and inside the 15.6 mm zone.")

# ---------------------------------------------------------------- 8. input capacitors
P("\n## 8. Input capacitors on VSL_IN (after the switch)\n")
N_CC_IN, N_CI = 4, 1
cci = CC_NOM * (1 + CC_BIAS[14.6])
ci_typ = N_CC_IN * cci + N_CI * CI_NOM
ci_max0 = N_CC_IN * cc0_max + N_CI * CI_NOM * (1 + CI_TOL)
P(f"Chosen: {N_CC_IN} x 4.7 uF 100 V X7S 1210 (same part as the output) + {N_CI} x 39 uF 35 V OS-CON (Panasonic 35SVPF39M, 7.0 mm tall) "
  "+ 1 uF at BIAS (p.16) + 0.1 uF at the LM74910 OUT pin (lm74910 p.31).\n")
P("Input capacitor RMS current = inductor ripple / sqrt(12) (triangular) [calc].\n")
P("| VIN (V) | Case | Ripple p-p (A) | **RMS (A)** | Into the 4 ceramics, each (A) | Into the OS-CON (A) | OS-CON use of 2.8 A | Ripple on VSL_IN p-p (mV) |\n|---|---|---|---|---|---|---|---|")
for v in (V_SURV, V_MIN, V_MAX):
    for nm in ("typic", "worst"):
        o = OPS[(v, nm)]
        irms = o["rip"] / math.sqrt(12)
        ic, ip, zpar = cap_split(irms, fsw if nm == "typic" else f_lo, N_CC_IN, cci, N_CI, CI_NOM, CI_ESR)
        vr = o["rip"] / (8 * (fsw if nm == "typic" else f_lo) * N_CC_IN * cci * (0.9 if nm == "worst" else 1))
        P(f"| {v} | {'typical' if nm == 'typic' else 'worst'} | {o['rip']:.2f} | **{irms:.2f}** | {ic/N_CC_IN:.2f} | {ip:.2f} | {ip/CI_RIPPLE*100:.0f} % | {vr*1e3:.0f} |")
P("")
P(f"- Effective input capacitance about {ci_typ*1e6:.0f} uF ({cci*1e6:.1f} uF per ceramic at 14.6 V, {CC_BIAS[14.6]*100:.0f} % [curve]). "
  f"Up to {ci_max0*1e6:.0f} uF at 0 V for the inrush sum.")
P(f"- Voltage: ceramics 14.6 / 100 = 15 %. OS-CON 14.6 / 35 = {14.6/CI_V*100:.0f} % (limit 80 %); the battery TVS clamp of {TVS_CLAMP} V "
  f"(`tvs_bat_smdj16a.md` p.2) is {TVS_CLAMP/CI_V*100:.0f} % of its rating, so a surge does not overstress it. A 25 V part would be exceeded by the clamp.")
L_SRC = 0.5e-6        # ASSUMED battery harness + trace inductance
z0 = math.sqrt(L_SRC / (N_CC_IN * cci))
rneg = V_MIN ** 2 / (POUT / ETA_SIZING)
P(f"- Why the OS-CON is there: a boost under regulation looks like a negative resistance of -VIN^2 / PIN = -{rneg:.2f} ohm at 10.5 V [calc]. "
  f"Ceramics alone against ASSUMED {L_SRC*1e6:.1f} uH of source inductance form a tank with characteristic impedance {z0*1e3:.0f} mohm and very little damping. "
  f"The 39 uF / 30 mohm part damps it. This is the EVM's arrangement scaled down (120 uF polymer + 90 uF ceramic at 200 W, `lm5123evm.md` 5.2).")
P("- Its leakage (273 uA max at rated voltage, svpf p.2) does not count against the idle budget: it is behind the switch.")

# ---------------------------------------------------------------- 9. TI calculator cross-check + compensation
P("\n## 9. Compensation, following TI's quick-start calculator (PWR-032)\n")
P("The datasheet has no compensation procedure (p.24 describes the Type-2 network only; p.34 points to the calculator). "
  "TI's calculator `LM5123_Excel_Quickstart_Calculator_for_Boost_Controller_Design.xlsx` (\"Rev 0.2, December-2021\") was unzipped in "
  "`/tmp/boostcalc` and its cell formulas and stored values read straight from the sheet XML with Python's zipfile and ElementTree "
  "(openpyxl is not installed in this repo's Python; the XML holds the same formulas and cached results). The spreadsheet was not opened "
  "in a spreadsheet program, so its numbers for Dome A below come from my re-implementation of its formulas, proven against its own stored example.\n")


def qs(vmin, vmax, vout, iout, f, lm, rcs, cout, resr, ilrip=0.6, ipk_margin=0.3, vdev=0.3, fc_sel=None):
    """TI quick-start formulas. Cell references are sheet Variable_Management unless noted."""
    r = {}
    r["RT"] = 2.21e10 / f - 955                                              # B11
    dmax_rip = 0.33                                                          # B31
    d_hi, d_lo = 1 - vmin / vout, 1 - vmax / vout
    dc_rip = dmax_rip if (d_lo < dmax_rip <= d_hi) else (d_lo if d_lo > dmax_rip else (d_hi if d_hi < dmax_rip else 0.33))   # B32
    vin33 = vout * (1 - dc_rip)                                              # B33
    iin33 = vout * iout / vin33                                              # B35
    r["Lopt"] = vin33 * dc_rip / (iin33 * ilrip * f)                         # B36
    d = 1 - vmin / vout                                                      # B55
    ilavg = vout * iout / vmin                                               # B57
    rip = vmin * d / (lm * f)                                                # B58
    r["ILp"] = ilavg + rip / 2                                               # B59 (EFF_est = 1)
    r["Ipk_sel"] = (ilavg / 0.95 + rip / 2) * (1 + ipk_margin)               # B80
    r["Rcs_max"] = lm * VSLOPE * f / (0.666 * (vout - vmin)) if d >= 0.5 else 1000.0   # B83
    r["Rcs"] = 0.06 / r["Ipk_sel"]                                           # B84
    r["IL_sat"] = 1.15 * 0.06 / rcs                                          # B94 to B97
    wc_est = (vout / iout) * (vmin / vout) ** 2 / (lm * 5)                   # B104 (rad/s)
    r["Cout_min"] = (iout - 0.5 * iout) / (vdev * wc_est)                    # B107, B108
    r["Irms_cout"] = math.sqrt((1 - d) * (iout ** 2 * d / (1 - d) ** 2 + rip ** 2 / 3))   # B109
    r["Css_min"] = 20e-6 * vout * cout / (1.0 * iout)                        # B117
    kfb = 20.0 if vout <= 15 else 60.0                                       # B19, B139
    m = vmin / vout
    kex = (rcs * ACS / (2 * lm * f)) * (1 - m) * m                           # B154
    km = 1 / ((0.5 - (1 - m)) * (rcs * ACS / (lm * f)) + VSLOPE * ACS / vout)   # B155
    kd = 2 + (vout * m ** 2 / (iout * rcs * ACS)) * (1 / km + kex / m)       # B156
    adc = m * (vout / iout) / (kd * rcs * ACS)                               # B160
    wp = kd / (cout * (vout / iout))                                         # B162
    wz_esr = 1 / (cout * resr)                                               # B165
    wz_rhp = (vout / iout) * m ** 2 / lm                                     # B168
    se, sn = VSLOPE * f, rcs * vmin / lm                                     # B173, B174
    q = 1 / (PI * (m * (1 + se / sn) - 0.5))                                 # B177
    wn = PI * f                                                              # B176 / 2
    r.update(kd=kd, adc=adc, fp=wp / 2 / PI, fz_esr=wz_esr / 2 / PI, fz_rhp=wz_rhp / 2 / PI, q=q, kfb=kfb)

    def plant(fr):                                                           # Loop_Modeling P7 to AC7
        s = 2j * PI * fr
        return adc * (1 + s / wz_esr) * (1 - s / wz_rhp) / ((1 + s / wp) * (1 + s / (q * wn) + s ** 2 / wn ** 2))
    r["plant"] = plant
    fc_calc = min(r["fz_rhp"] / 5, f / 10)                                   # B170, B171, B179
    fc = fc_sel or fc_calc                                                   # B220 (the user's selection)
    r["fc_calc"], r["fc"] = fc_calc, fc
    fz_ea = math.sqrt(r["fp"] * fc)                                          # B181
    fp_ea = math.sqrt(r["fz_rhp"] * f / 2)                                   # B182
    gfc = 1 / abs(plant(fc))                                                 # B184 = 10^(-AD7/20)
    ae = math.sqrt(1 + (fc_calc / fp_ea) ** 2)                               # B185
    be = math.sqrt(1 + (fz_ea / fc_calc) ** 2)                               # B186
    r["Rcomp"] = fp_ea * gfc * kfb / ((fp_ea - fz_ea) * GM) * (ae / be)      # B188
    r["Ccomp"] = 1 / (2 * PI * fz_ea * r["Rcomp"])                           # B189
    r["Chf"] = (GM / (2 * PI * fp_ea * gfc * kfb)) * (be / ae)               # B190
    r["fz_ea"], r["fp_ea"] = fz_ea, fp_ea
    return r


def ea(fr, rc, cc, chf, kfb=KFB_HIGH):
    """Error amplifier, Loop_Modeling AS7 to BC7 without the sign: gm / Kfb x (1 + s Rc Cc) / (s (Cc + Chf) (1 + s Rc Cc Chf / (Cc + Chf)))."""
    s = 2j * PI * fr
    return (GM / kfb) * (1 + s * rc * cc) / (s * (cc + chf) * (1 + s * rc * cc * chf / (cc + chf)))


def margins(plant, rc, cc, chf, kfb=KFB_HIGH):
    """Crossover frequency, phase margin, gain margin from a log sweep."""
    fs = [10 ** (2 + i * 0.005) for i in range(int((math.log10(2.5e5) - 2) / 0.005))]
    prev = None
    fc = pm = gm_db = None
    ph_prev = None
    for fr in fs:
        t = plant(fr) * ea(fr, rc, cc, chf, kfb)
        mag = abs(t)
        ph = math.degrees(cmath.phase(t))
        if ph_prev is not None:
            while ph - ph_prev > 180:
                ph -= 360
            while ph - ph_prev < -180:
                ph += 360
        if prev is not None:
            if fc is None and prev[1] >= 1 > mag:
                fc, pm = fr, 180 + ph
            if gm_db is None and prev[2] > -180 >= ph:
                gm_db = -20 * math.log10(mag)
        prev, ph_prev = (fr, mag, ph), ph
    return fc, pm, gm_db


# --- proof of the re-implementation against the spreadsheet's stored example
EX = qs(9.0, 18.0, 24.0, 100.0 / 24.0, 440e3, 4.7e-6, 3e-3, 220e-6, 2e-3, vdev=0.24, fc_sel=5500.0)
STORED = (("RT (ohm)", "B11", EX["RT"], 49272.272727272728), ("Lopt (H)", "B36", EX["Lopt"], 3.2320799999999998e-6),
          ("Peak inductor current at VIN min (A)", "B59", EX["ILp"], 12.471120782290996),
          ("Selected peak with margin (A)", "B80", EX["Ipk_sel"], 16.972690935106947),
          ("RS upper bound from slope (ohm)", "B83", EX["Rcs_max"], 9.3153153153153149e-3),
          ("RS from current limit (ohm)", "B84", EX["Rcs"], 3.535090589312138e-3),
          ("COUT minimum (F)", "B108", EX["Cout_min"], 2.5184327846364886e-4),
          ("COUT RMS current (A)", "B109", EX["Irms_cout"], 5.4644302848546431),
          ("CSS minimum (F)", "B117", EX["Css_min"], 2.5343999999999992e-8),
          ("Plant DC gain", "B160", EX["adc"], 27.910324660718299), ("Load pole (Hz)", "B163", EX["fp"], 323.99818360353544),
          ("RHP zero (Hz)", "B169", EX["fz_rhp"], 27428.830617964941), ("Sampling Q", "B177", EX["q"], 0.27264230079982071),
          ("Crossover (Hz)", "B179", EX["fc_calc"], 5485.7661235929882),
          ("RCOMP (ohm)", "B188", EX["Rcomp"], 35646.22744020274), ("CCOMP (F)", "B189", EX["Ccomp"], 3.3446750104056493e-9),
          ("CHF (F)", "B190", EX["Chf"], 5.8481645928852071e-11))
t_ex = EX["plant"](5500.0) * ea(5500.0, 35600.0, 3.3e-9, 100e-12)
STORED += (("Loop gain at 5.5 kHz with 35.6 k / 3.3 nF / 100 pF (dB)", "Loop_Modeling BG7", 20 * math.log10(abs(t_ex)), -0.15392031654726201),
           ("Loop phase margin there (deg)", "Loop_Modeling BH7", 180 + math.degrees(cmath.phase(t_ex)), 57.01490322836365))
worst_err = 0.0
P("**Step 1: the re-implementation reproduces the spreadsheet's stored example** (9 to 18 V in, 24 V, 100 W, 440 kHz, 4.7 uH, 3 mohm, "
  "220 uF, 2 mohm ESR; `lm5123evm.md` section 9):\n")
P("| Quantity | Cell | Stored in the .xlsx | Re-computed here | Difference |\n|---|---|---|---|---|")
for nm, cell, mine, stored in STORED:
    err = abs(mine - stored) / abs(stored)
    worst_err = max(worst_err, err)
    P(f"| {nm} | {cell} | {stored:.6g} | {mine:.6g} | {err*100:.5f} % |")
P("")
assert worst_err < 1e-6, f"quick-start re-implementation does not match the stored example: {worst_err}"
P(f"All {len(STORED)} values agree to better than 0.0001 % (the script asserts this).\n")

# --- Dome A through the same formulas
ESR_EQ = CP_ESR / N_CP_OUT * (N_CP_OUT * CP_NOM / co_typ) ** 2
DA = qs(V_MIN, V_MAX, VOUT, IOUT, fsw, L_NOM, RS, co_typ, ESR_EQ)
DA92 = qs(V_SURV, V_MAX, VOUT, IOUT, fsw, L_NOM, RS, co_typ, ESR_EQ)
P("**Step 2: Dome A through the same formulas** (10.5 to 14.6 V, 30 V, 2.2 A, "
  f"{fsw/1e3:.1f} kHz, 6.8 uH, 5 mohm, {co_typ*1e6:.0f} uF; the two capacitor banks are entered as one capacitor with an equivalent ESR of "
  f"{ESR_EQ*1e3:.1f} mohm [calc approximation; the ESR zero is far above crossover either way]):\n")
P("| Item | TI calculator result | Chosen here | Agree? |\n|---|---|---|---|")
P(f"| RT for {fsw/1e3:.1f} kHz (B11) | {DA['RT']/1e3:.2f} k | 49.9 k | yes |")
P(f"| Inductor for 60 % ripple at the worst-ripple input (B36) | {DA['Lopt']*1e6:.1f} uH | 6.8 uH | yes (ripple {OPS[(V_MAX,'typic')]['rip']/OPS[(V_MAX,'typic')]['iin']*100:.0f} % at 14.6 V) |")
P(f"| Peak inductor current at 10.5 V, 100 % efficiency (B59) | {DA['ILp']:.2f} A | {OPS[(V_MIN,'typic')]['pk']:.2f} A typical at 90 %, {pk105:.2f} A worst | mine is higher (harsher) |")
P(f"| Peak with 30 % margin, 95 % efficiency (B80) | {DA['Ipk_sel']:.2f} A | limit {ilim[0]:.2f} / {ilim[1]:.2f} / {ilim[2]:.2f} A | yes |")
P(f"| RS from that peak (B84) | {DA['Rcs']*1e3:.2f} mohm | 5 mohm | chosen lower on purpose: 6 mohm gives a 9.0 A minimum limit, under the 9.2 V worst peak of {pk92:.2f} A |")
P(f"| RS upper bound from slope compensation (B83) | {DA['Rcs_max']*1e3:.1f} mohm ({DA92['Rcs_max']*1e3:.1f} at 9.2 V) | 5 mohm | yes |")
P(f"| Recommended inductor Isat, 1.15 x limit (B97) | {DA['IL_sat']:.1f} A | 18 A table, 14.7 A curve | yes |")
P(f"| COUT minimum for a 1 % dip on a half-load step (B108) | {DA['Cout_min']*1e6:.0f} uF | {co_min*1e6:.0f} to {co_typ*1e6:.0f} uF | NO: I accept a {dev/30*100:.1f} % dip, see section 7 |")
P(f"| COUT RMS current (B109) | {DA['Irms_cout']:.2f} A | {CAPL[V_MIN][2]:.2f} A (standard form) | yes |")
P(f"| CSS minimum (B117) | {DA['Css_min']*1e9:.0f} nF | 1 uF | yes (larger) |")
P(f"| Load pole / RHP zero / sampling Q at 10.5 V (B163, B169, B177) | {DA['fp']:.0f} Hz / {DA['fz_rhp']/1e3:.1f} kHz / {DA['q']:.2f} | | |")
P(f"| Crossover = RHP zero / 5 (B179) | {DA['fc_calc']/1e3:.1f} kHz | see below | |")
P(f"| RCOMP / CCOMP / CHF (B188 to B190) | {DA['Rcomp']/1e3:.1f} k / {DA['Ccomp']*1e9:.2f} nF / {DA['Chf']*1e12:.0f} pF | see below | |")
P("| UVLO divider (B127, B129) | not used | | TI's spreadsheet formula disagrees with datasheet eq. 2 and 3 (`lm5123evm.md` concern 12a) |")
P("| Soft-start time (B119) | not used | datasheet eq. 10 | the spreadsheet divides by VREF where eq. 10 uses VTRK (`lm5123evm.md` concern 12b) |")
P("")

# --- choose values: design the crossover at the slowest RHP zero (9.2 V, L +20 %), then check every corner
FC_TARGET = min(DA92["fz_rhp"] / (1 + L_TOL) / 5, 5000.0)
DES = qs(V_MIN, V_MAX, VOUT, IOUT, fsw, L_NOM, RS, co_typ, ESR_EQ, fc_sel=FC_TARGET)
RCOMP = nearest(DES["Rcomp"], 96)
CCOMP = near_e12(1 / (2 * PI * DES["fz_ea"] * RCOMP))
CHF = near_e12(DES["Chf"])
P("**Step 3: values chosen.** TI's rule puts the crossover at one fifth of the RHP zero at the minimum input. The RHP zero is lowest at "
  f"9.2 V with the inductor at +20 %: {DA92['fz_rhp']/(1+L_TOL)/1e3:.1f} kHz. I therefore enter a crossover of {FC_TARGET/1e3:.1f} kHz into the same "
  f"formulas (the calculator's own \"selected crossover\" input, QS B220) instead of {DA['fc_calc']/1e3:.1f} kHz. Result: "
  f"RCOMP {DES['Rcomp']/1e3:.1f} k, CCOMP {DES['Ccomp']*1e9:.2f} nF, CHF {DES['Chf']*1e12:.0f} pF.\n")
P(f"Chosen: **RCOMP = {fmt(RCOMP)} 1 %, CCOMP = {cfmt(CCOMP)} C0G / X7R 10 %, CHF = {cfmt(CHF)} C0G 5 %.**\n")


def corner_plant(vin, iout, l, cout, f, rs=RS):
    return qs(vin, V_MAX, VOUT, iout, f, l, rs, cout, ESR_EQ)["plant"]


def sweep(rc, cc, chf):
    rows = []
    for vin in VINS:
        for io in (2.2, 1.1, 0.7):
            for lf in (1 - L_TOL, 1.0, 1 + L_TOL):
                for co in (co_min, co_typ, co_max30):
                    for f in (f_lo, fsw, f_hi):
                        l = L_NOM * lf * kL(VOUT * io / vin)
                        fc, pm, gmd = margins(corner_plant(vin, io, l, co, f), rc, cc, chf)
                        rows.append((vin, io, lf, co, f, fc, pm, gmd))
    return rows


def summarize(rows):
    fcs = [r[5] for r in rows if r[5]]
    pmr = min(rows, key=lambda r: r[6] if r[6] is not None else 1e9)
    gmr = min(rows, key=lambda r: r[7] if r[7] is not None else 1e9)
    return min(fcs), max(fcs), pmr, gmr


P("Loop model (TI's: Loop_Modeling columns P to BH) swept over VIN 9.2 / 10.5 / 12.8 / 14.6 V, load 2.2 / 1.1 / 0.7 A (all continuous "
  "conduction), L -20 / 0 / +20 % with the [curve] droop, COUT minimum / typical / maximum, fSW minimum / typical / maximum: 324 corners.\n")
P("| Network | Crossover range (kHz) | Lowest phase margin (deg), where | Lowest gain margin (dB), where |\n|---|---|---|---|")
SW = {}
for nm, (rc, cc, chf) in (("**Chosen**: " + f"{fmt(RCOMP)} / {cfmt(CCOMP)} / {cfmt(CHF)}", (RCOMP, CCOMP, CHF)),
                          ("TI calculator at its own crossover: " + f"{fmt(nearest(DA['Rcomp']))} / {cfmt(near_e12(DA['Ccomp']))} / {cfmt(near_e12(DA['Chf']))}",
                           (nearest(DA["Rcomp"]), near_e12(DA["Ccomp"]), near_e12(DA["Chf"]))),
                          ("EVM as fitted: 54.9 k / 6.8 nF / 47 pF", (54.9e3, 6.8e-9, 47e-12))):
    lo, hi, pmr, gmr = summarize(sweep(rc, cc, chf))
    SW[nm[:6]] = (lo, hi, pmr, gmr)
    P(f"| {nm} | {lo/1e3:.1f} to {hi/1e3:.1f} | {pmr[6]:.0f} at {pmr[0]} V, {pmr[1]} A, L x{pmr[2]:.1f}, {pmr[3]*1e6:.0f} uF | "
      f"{gmr[7]:.0f} at {gmr[0]} V, {gmr[1]} A, L x{gmr[2]:.1f}, {gmr[3]*1e6:.0f} uF |")
P("")
CH = SW["**Chos"]
P(f"- Chosen network: phase margin at least {CH[2][6]:.0f} deg and gain margin at least {CH[3][7]:.0f} dB at every corner, crossover "
  f"{CH[0]/1e3:.1f} to {CH[1]/1e3:.1f} kHz. Targets used: 60 deg and 10 dB (ASSUMED common practice; TI gives no number).")
P("- This is a small-signal model with typical Gm (1 mA/V, typ only, p.10), typical slope compensation and an ideal capacitor model. "
  "It is evidence for a starting value, not proof of a 30 V build. A load-step measurement on the first board is required.")
P("- Below about 0.6 A the converter leaves continuous conduction (diode emulation, MODE = AGND); the RHP zero moves out and the loop is easier. Not modelled.")

# ---------------------------------------------------------------- 10. enable
P("\n## 10. LM5123 UVLO/EN: off by default, MCU enable, and where the low-battery cut-off goes (PWR-009)\n")
REN_SER, RPD = 10e3, 10e3
P("Datasheet facts: EN below 0.35 V (min falling) is shutdown with COMP, SS and PGOOD grounded; a 33 k internal pull-down holds EN low while in shutdown; "
  "above VEN the 33 k is removed and a 10 uA sink runs until the pin passes the 1.1 V UVLO threshold (p.8, p.16, p.18, p.29). "
  "UVLO/EN absolute maximum is BIAS + 0.3 V; drive it through at least 5 k if BIAS can be below the pin (p.6, p.18).\n")
P(f"**Chosen: logic drive.** `SL_BOOST_EN` (RP2350 GPIO, 3.3 V) -> {fmt(REN_SER)} series -> UVLO/EN pin, with {fmt(RPD)} from `SL_BOOST_EN` to GND at the MCU side "
  "(the pull-down already in `calcs/gpio_map.md`), and 100 pF from the pin to AGND at the IC.\n")
vpin_cfg = lambda voh: voh * REN_INT / (REN_INT + REN_SER)
vpin_run = lambda voh: voh - IUVLO_HYS[2] * REN_SER
P("| State | Pin voltage | Threshold | Result |\n|---|---|---|---|")
P(f"| MCU blank or in reset (GPIO high-impedance, `rp2350a.md` DS p.540) | 0 V through {fmt(RPD)} + {fmt(REN_SER)}, plus the internal 33 k | < 0.35 V | OFF, true shutdown |")
P(f"| `SL_BOOST_EN` driven low | VOL through {fmt(REN_SER)}; the pin only sinks | < 0.35 V | OFF. VOL at microamp load ASSUMED under 0.1 V (the table VOL of 0.5 V max is at 2 to 12 mA) |")
P(f"| Driven high, still in shutdown (33 k present) | 3.3 V: {vpin_cfg(3.3):.2f} V; at VOH min 2.62 V: {vpin_cfg(2.62):.2f} V | > 0.65 V (max EN rising) | wakes |")
P(f"| Driven high, enabled (33 k gone, 12 uA sink) | 3.3 V: {vpin_run(3.3):.2f} V; at VOH min: {vpin_run(2.62):.2f} V | > 1.15 V (max UVLO rising) | runs |")
P(f"| Driven high while the input switch is off (BIAS = 0 V) | pin is above BIAS + 0.3 V | abs max | allowed only because of the series resistor: {fmt(REN_SER)} >= 5 k (p.18); about {(3.3-0.3)/REN_SER*1e3:.2f} mA flows [calc]. Firmware rule: never raise `SL_BOOST_EN` with `SL_SW_EN` low |")
P("")
P("**Why not a battery divider on this pin (datasheet eq. 2, 3).** I worked it and rejected it for three reasons:\n")
ruv_t = (10.0 - (VUVLO_R[1] / VUVLO_F[1]) * 9.5) / IUVLO_HYS[1]
ruv_b = VUVLO_F[1] * ruv_t / (9.5 - VUVLO_F[1])
on_lo = VUVLO_R[0] * (1 + ruv_t * 0.99 / (ruv_b * 1.01)) + IUVLO_HYS[0] * ruv_t * 0.99
on_hi = VUVLO_R[2] * (1 + ruv_t * 1.01 / (ruv_b * 0.99)) + IUVLO_HYS[2] * ruv_t * 1.01
off_lo = VUVLO_F[0] * (1 + ruv_t * 0.99 / (ruv_b * 1.01))
off_hi = VUVLO_F[2] * (1 + ruv_t * 1.01 / (ruv_b * 0.99))
P(f"1. Stopping the boost does not unload the battery. The QH body diode still passes VSL_IN to the Starlink (p.26). At the QH diode drop of "
  f"{Q_VSD[0]} to {Q_VSD[1]} V and, say, 5 A, QH would dissipate {Q_VSD[0]*5:.1f} to {Q_VSD[1]*5:.1f} W [calc]: far more than its {LOSS[V_MIN]['QH']:.2f} W when running. "
  "A low-battery cut-off must open the input switch, not stop the boost.")
P(f"2. Tolerance. For on 10.0 V / off 9.5 V the equations give RUVLOT {ruv_t/1e3:.1f} k, RUVLOB {ruv_b/1e3:.2f} k. With the p.8 threshold spread and 1 % resistors "
  f"the real window is on {on_lo:.1f} to {on_hi:.1f} V, off {off_lo:.1f} to {off_hi:.1f} V [calc]: wider than the gap between the 9.2 V floor and the 10.5 V design minimum.")
P("3. A divider that only drops the pin below the 1.1 V UVLO level, not below the 0.35 V EN level, leaves the part enabled but idle. "
  "The datasheet says SS and COMP are grounded in shutdown (p.29); it does not say they are reset in that in-between state, so a restart could come without soft start.\n")
P("**Low-battery cut-off: LM74910 UVLO pin (true disconnect).** Ladder from the LM74910 SW pin: R1 from SW to UVLO, R2 from UVLO to GND "
  "(lm74910 p.23, p.32, eq. 14). SW is an internal switch to A that opens when EN is low (p.24), so the ladder draws nothing when the Starlink is off. "
  "Using SW as TI draws it also settles the SW tie-off question in `lm74910-q1.md` concern 12.\n")
R1_UV = 100e3
ON_MAX_ALLOWED = 10.95       # firmware turns loads on above 11.0 V (SPEC section 1.5); the hardware must already allow it


def uv74(r2, tol=0.01):
    k = lambda r1x, r2x: (r1x + r2x) / r2x
    typ = (UV74_F[1] * k(R1_UV, r2), UV74_R[1] * k(R1_UV, r2))
    lo = (UV74_F[0] * k(R1_UV * (1 - tol) + R_SW[0], r2 * (1 + tol)), UV74_R[0] * k(R1_UV * (1 - tol) + R_SW[0], r2 * (1 + tol)))
    hi_k = k(R1_UV * (1 + tol) + R_SW[2], r2 * (1 - tol))
    leak = I_UV74_MAX * (R1_UV * (1 + tol))            # pin current raises the bus voltage needed
    hi = (UV74_F[2] * hi_k + leak, UV74_R[2] * hi_k + leak)
    return lo, typ, hi


cands = sorted(c * 1e3 for c in series(96) if 4.0 <= c <= 9.0)
R2_UV = min(c for c in cands if uv74(c)[2][1] <= ON_MAX_ALLOWED)
lo, typ, hi = uv74(R2_UV)
P(f"Chosen: R1 = {fmt(R1_UV)} 1 %, R2 = {fmt(R2_UV)} 1 %, 0.1 uF across R2 (TI's CUV, p.33; time constant {R1_UV*R2_UV/(R1_UV+R2_UV)*0.1e-6*1e3:.2f} ms against a 5 us deglitch, p.9). "
  "OV pin to GND (p.24).\n")
P("| Bus voltage at the switch | Min | Typ | Max | Wanted |\n|---|---|---|---|---|")
P(f"| Switch opens (falling) (V) | {lo[0]:.2f} | {typ[0]:.2f} | {hi[0]:.2f} | max below the 10.5 V design minimum |")
P(f"| Switch may close (rising) (V) | {lo[1]:.2f} | {typ[1]:.2f} | {hi[1]:.2f} | max below the 11.0 V firmware load threshold |")
P("")
P(f"- R2 is the smallest E96 value that keeps the highest rising threshold at or under {ON_MAX_ALLOWED} V. Margin under 10.5 V on the falling side: {V_MIN - hi[0]:.2f} V. "
  f"Ladder current {V_NOM/(R1_UV+R2_UV)*1e6:.0f} uA at 12.8 V, only while on.")
P(f"- Hysteresis is fixed by the part at 0.6 / 0.55 (p.7): {typ[1]-typ[0]:.2f} V typical. A sag of that size at 8 A needs {(typ[1]-typ[0])/8*1e3:.0f} mohm of source resistance, "
  "so the switch should not chatter [calc].")
P("- This is a backstop. The working cut-off is firmware at 11.0 V (SPEC section 1.5). FLT goes low on UVLO as well as on overcurrent (p.4), so `SL_FLT_N` alone does not say which.")
P(f"- Consequence for the 9.2 V case: with this ladder the boost input is removed somewhere between {lo[0]:.1f} and {hi[0]:.1f} V, so it can meet 9.2 V only at the "
  "bottom of that window. The 9.2 V rows in this file are the stress case the hardware must survive, and it does.")

# ---------------------------------------------------------------- 11. soft start
P("\n## 11. Soft start\n")
CSS, CSS_TOL = 1.0e-6, 0.10
P("tSS = VTRK x CSS / ISS x (1 - VSUPPLY / VLOAD) (p.24, eq. 10); ISS 17 / 20 / 23 uA (p.9). The reference follows SS, so VOUT = 60 x V(SS) while "
  "SS is below TRK, and nothing switches until SS passes VIN / 60.\n")
P(f"Chosen: CSS = {cfmt(CSS)} X7R 10 %, 16 V or more.\n")
P("| VIN (V) | Delay before switching starts (ms) | Ramp time tSS, min / typ / max (ms) | Output slew, typ / max (V/ms) |\n|---|---|---|---|")
for v in (V_MIN, V_NOM, V_MAX):
    t = [0.5 * CSS * k / i * (1 - v / VOUT) * 1e3 for k, i in ((1 - CSS_TOL, ISS[2]), (1, ISS[1]), (1 + CSS_TOL, ISS[0]))]
    P(f"| {v} | {v/60*CSS/ISS[1]*1e3:.1f} | {t[0]:.1f} / {t[1]:.1f} / {t[2]:.1f} | {60*ISS[1]/CSS/1e3:.2f} / {60*ISS[2]/(CSS*(1-CSS_TOL))/1e3:.2f} |")
P("")
slew_max = 60 * ISS[2] / (CSS * (1 - CSS_TOL))
i_avail_in = min(ilim[0] - OPS[(V_MIN, "worst")]["rip"] / 2, 1e9)
P("How much capacitance the boost can charge during the ramp without reaching its own current limit, at 10.5 V in [calc]:\n")
i_out_avail = i_avail_in * V_MIN * ETA_SIZING / VOUT
P(f"- Average input current available under the minimum limit: {ilim[0]:.2f} - ripple / 2 = {i_avail_in:.2f} A, which is {i_out_avail:.2f} A at 30 V.")
for nm, iload in (("Starlink already drawing its full 2.2 A", IOUT), ("Starlink drawing 1 A during the ramp", 1.0), ("no load during the ramp", 0.0)):
    cmax = (i_out_avail - iload) / slew_max
    P(f"- {nm}: {i_out_avail - iload:.2f} A left for capacitors = {cmax*1e6:.0f} uF at the fastest slew. On board: {co_max30*1e6:.0f} uF. "
      f"Room for {max(cmax - co_max30, 0)*1e6:.0f} uF inside the Starlink and its cable.")
css_small = 0.33e-6
P(f"- With the EVM's 0.33 uF the slew would be three times faster and the first line would leave room for only "
  f"{max((i_out_avail - IOUT)/(60*ISS[2]/(css_small*0.9)) - co_max30, 0)*1e6:.0f} uF. Hence 1 uF.")
P("- The Starlink Mini's input capacitance and its current during the first tens of milliseconds are NOT known. If it exceeds the room above, the boost "
  "sits in current limit during start (harmless for the boost) and the input breaker timer of section 12 may run.")
P("- After 256 current-limited cycles the part clamps SS to 55 mV above FB (p.24), which stretches the ramp instead of failing it.")

# ---------------------------------------------------------------- 12. LM74910 switch
P("\n## 12. LM74910-Q1 input switch: thresholds, timer, current monitor (PWR-009, PWR-033, PRT-005, SNS-009)\n")
RSET = 49.9
I_CB_TARGET = 12.0
RILIM = nearest(12 * RSET / (RSNS * I_CB_TARGET), 96)
RISCP = 1.00e3
RTOL = 0.01
v_cb_nom = 12 * RSET / RILIM                      # eq. 3 rearranged: VSENSE at the trip
k_cb = (V_OCP[0] / 1.2, 1.0, V_OCP[2] / 1.2)      # [calc]: eq. 3's "12" is 1.2 V / 0.1, so the trip scales with the comparator threshold
v_cb = (v_cb_nom * k_cb[0] * (1 - RTOL) / (1 + RTOL) - V_OFFSET, v_cb_nom, v_cb_nom * k_cb[2] * (1 + RTOL) / (1 - RTOL) + V_OFFSET)
i_cb = (v_cb[0] / (RSNS * (1 + RSNS_ERR)), v_cb[1] / RSNS, v_cb[2] / (RSNS * (1 - RSNS_ERR)))
i_cb_old = (v_cb[0] / (RSNS * (1 + RTOL)), v_cb[1] / RSNS, v_cb[2] / (RSNS * (1 - RTOL)))      # previous issue: 1 % only
v_scp = (V_SCP0[0] + I_SCP[0] * RISCP * (1 - RTOL), V_SCP0[1] + I_SCP[1] * RISCP, V_SCP0[2] + I_SCP[2] * RISCP * (1 + RTOL))
i_scp = (v_scp[0] / (RSNS * (1 + RSNS_ERR)), v_scp[1] / RSNS, v_scp[2] / (RSNS * (1 - RSNS_ERR)))
i_scp_old = (v_scp[0] / (RSNS * (1 + RTOL)), v_scp[1] / RSNS, v_scp[2] / (RSNS * (1 - RTOL)))
P("Equations: circuit breaker R(ILIM) = 12 x RSET / (RSENSE x ILIM) (p.19 eq. 3); short circuit VSNS_SCP = 10.5 uA x RISCP + 20 mV (p.22 eq. 6); "
  "timer T(OC) = 1.2 x CTMR / 82.3 uA, retry = 22.7e6 x CTMR (p.20 eq. 4, 5); monitor VIMON = 0.9 x VSENSE x RIMON / RSET (p.23 eq. 7).\n")
P(f"RSENSE = R1201 = **CSS2H-2512K-2L00F** (2.0 mohm 1 %, {RSNS_P:.0f} W at a 70 C terminal, TCR +/-{RSNS_TCR*1e6:.0f} ppm/C including the copper terminals, type K alloy, inductance under {RSNS_L*1e9:.0f} nH; "
  f"`css2h-2512k-2l00f.md` section 3, p.1). The calc assumed 2 mohm 1 % with no temperature term: value and tolerance are confirmed; with the TCR over 25 +/- {DT_R:.0f} C the resistor term is "
  f"1 % + {RSNS_TCR*DT_R*100:.1f} % = {RSNS_ERR*100:.1f} % [calc], used below for RSENSE (RSET, RILIM, RISCP stay at 1 %).\n")
P(f"Chosen: RSENSE = 2 mohm 1 % (given), RSET = {RSET} ohm 1 % (TI: 50 to 100 ohm, p.31), RILIM = {fmt(RILIM)} 1 %, RISCP = {fmt(RISCP)} 1 %.\n")
P("| Level | Min | Typ | Max | How the spread is built |\n|---|---|---|---|---|")
P(f"| **Circuit breaker (timed) (A)** | **{i_cb[0]:.1f}** | **{i_cb[1]:.1f}** | **{i_cb[2]:.1f}** | comparator 1.08 / 1.22 / 1.32 V against the 1.2 V in eq. 3 [calc], +/-2.1 mV sense offset (p.7), 1 % on RSET and RILIM, {RSNS_ERR*100:.1f} % on RSENSE |")
P(f"| before this revision (RSENSE 1 % only) | {i_cb_old[0]:.2f} | {i_cb_old[1]:.2f} | {i_cb_old[2]:.2f} | now {i_cb[0]:.2f} / {i_cb[1]:.2f} / {i_cb[2]:.2f} |")
P(f"| Breaker sense voltage (mV) | {v_cb[0]*1e3:.1f} | {v_cb[1]*1e3:.1f} | {v_cb[2]*1e3:.1f} | |")
P(f"| **Short circuit (fast) (A)** | **{i_scp[0]:.1f}** | **{i_scp[1]:.1f}** | **{i_scp[2]:.1f}** | 17.86 / 20 / 22.77 mV base (p.8) + 9.5 / 10.5 / 12 uA x RISCP (p.7), 1 % on RISCP, {RSNS_ERR*100:.1f} % on RSENSE. TI's own typ for 1 k is 31 mV (p.8) |")
P(f"| before this revision (RSENSE 1 % only) | {i_scp_old[0]:.2f} | {i_scp_old[1]:.2f} | {i_scp_old[2]:.2f} | now {i_scp[0]:.2f} / {i_scp[1]:.2f} / {i_scp[2]:.2f} |")
P(f"| Short-circuit sense voltage (mV) | {v_scp[0]*1e3:.1f} | {v_scp[1]*1e3:.1f} | {v_scp[2]*1e3:.1f} | |")
P("")
iin105, iin92 = POUT / (ETA_SIZING * V_MIN), POUT / (ETA_SIZING * V_SURV)
i_boost_lim_avg = (ilim[0] - OPS[(V_MIN, "worst")]["rip"] / 2, ilim[2] - OPS[(V_MIN, "typic")]["rip"] / 2)
P("| Check | Numbers | Result |\n|---|---|---|")
P(f"| Breaker min above the boost input current at 10.5 V | {i_cb[0]:.1f} A against {iin105:.2f} A: {i_cb[0]/iin105:.2f} x | pass |")
P(f"| Breaker min above the boost input current at 9.2 V | {i_cb[0]:.1f} A against {iin92:.2f} A: {i_cb[0]/iin92:.2f} x | pass |")
P(f"| Short-circuit min above the boost's own peak limit max | {i_scp[0]:.1f} A against {ilim[2]:.2f} A | {('pass by only ' + format(i_scp[0] - ilim[2], '.1f') + ' A. The switch carries the average, not the inductor peak (CIN supplies the ripple), so the real gap is about ' + format(i_scp[0] - i_boost_lim_avg[1], '.1f') + ' A') if i_scp[0] > ilim[2] else 'FAIL'} |")
P(f"| Breaker max against the {FUSE_A:.0f} A fuse | {i_cb[2]:.1f} A | {'below the fuse rating' if i_cb[2] < FUSE_A else 'ABOVE the fuse rating'} by {FUSE_A - i_cb[2]:.1f} A; the fuse also carries every other load |")
P(f"| Short-circuit max against the {FUSE_A:.0f} A fuse | {i_scp[2]:.1f} A | ABOVE the fuse rating; lasts at most the breaker time below |")
P(f"| Boost held in its own current limit: average input | {i_boost_lim_avg[0]:.1f} to {i_boost_lim_avg[1]:.1f} A | overlaps the breaker window {i_cb[0]:.1f} to {i_cb[2]:.1f} A: the breaker may or may not trip in a sustained overload |")
P("")
P("- The datasheet gives no tolerance for the breaker in amps and none for the internal ratio behind the \"12\" in eq. 3 (`lm74910-q1.md` NOT FOUND). "
  "The breaker row above includes only what the datasheet quantifies. Treat it as optimistic by an unknown few percent.")
P(f"- Sense offset alone is +/-2.1 mV = +/-{V_OFFSET/RSNS:.2f} A on 2 mohm (p.7). That is why the breaker cannot be set closer to the load than this.")
CTMR, CTMR_TOL = 68e-9, 0.10
t_oc = (V_TMR_OC[0] * CTMR * (1 - CTMR_TOL) / I_TMR_CB[2], 1.2 * CTMR / 82.3e-6, V_TMR_OC[2] * CTMR * (1 + CTMR_TOL) / I_TMR_CB[0])
t_retry = 22.7e6 * CTMR
P(f"\n**Timer.** CTMR = {cfmt(CTMR)} X7R 10 % (TI's worked value, p.32). Breaker time {t_oc[0]*1e3:.2f} / {t_oc[1]*1e3:.2f} / {t_oc[2]*1e3:.2f} ms "
  f"(min / eq. 4 / max, from 65 to 97 uA and 1.1 to 1.4 V, p.8) [calc]. FLT warns at 0.9 of that (p.21). Auto-retry after {t_retry:.2f} s (eq. 5), with no limit on the "
  "number of retries stated. Short-circuit response 3 us typ / 5.5 us max (p.10).")
P(f"- Let-through of the worst timed overload, {i_scp[2]:.1f} A for {t_oc[2]*1e3:.2f} ms: I2t = {i_scp[2]**2*t_oc[2]:.2f} A2s [calc]. The fuse's melting I2t is not in the repo, "
  "so \"the fuse does not blow first\" is unproven.")
P("- During a timed overload the FETs stay fully on (p.20): no linear-mode stress, about "
  f"{i_scp[2]**2*S_RDS[2]*1e3:.0f} mW each at {i_scp[2]:.1f} A [calc].")

# IMON
V_ADC_MAX = V33 * (1 - V33_TOL)
rimon_lim = V_ADC_MAX / (0.9 * (GE_SET[2] / GE_SET[1]) * (v_scp[2] + V_OFFSET) * (1 + RTOL) / (RSET * (1 - RTOL)))
RIMON = e96_at_most(rimon_lim)
gain = 0.9 * RIMON / RSET
P(f"\n**Current monitor (SNS-009).** RIMON is the largest E96 value that keeps IMON at or under {V_ADC_MAX:.2f} V (3.3 V - 3 %) at the highest "
  f"short-circuit sense voltage ({v_scp[2]*1e3:.1f} mV) plus offset, with the scaling at its 97 / 90 maximum and resistor tolerances against us: "
  f"limit {rimon_lim:.0f} ohm, chosen **RIMON = {fmt(RIMON)} 1 %**. Gain {gain:.1f} V/V = {gain*RSNS*1e3:.0f} mV per amp.\n")


def vimon(i, which):
    vs = i * RSNS
    if which == "typ":
        return gain * vs
    if which == "min":
        return max(0.0, 0.9 * (GE_SET[0] / GE_SET[1]) * (vs * (1 - RSNS_ERR) - V_OFFSET) * RIMON * (1 - RTOL) / (RSET * (1 + RTOL)))
    return 0.9 * (GE_SET[2] / GE_SET[1]) * (vs * (1 + RSNS_ERR) + V_OFFSET) * RIMON * (1 + RTOL) / (RSET * (1 - RTOL))


P("| Current through the switch | IMON min (V) | IMON typ (V) | IMON max (V) | ADC counts typ (12 bit, 3.3 V) |\n|---|---|---|---|---|")
for nm, i in (("0 A", 0.0), ("7 A", 7.0), (f"{iin92:.2f} A (66 W at 9.2 V)", iin92), (f"{i_cb[1]:.1f} A (breaker, typ)", i_cb[1]),
              (f"{i_scp[1]:.1f} A (short circuit, typ)", i_scp[1]), (f"{i_scp[2]:.1f} A (short circuit, max)", i_scp[2])):
    P(f"| {nm} | {vimon(i,'min'):.2f} | {vimon(i,'typ'):.2f} | {vimon(i,'max'):.2f} | {vimon(i,'typ')/3.3*4095:.0f} |")
P("")
P(f"- Accuracy: scaling 82 / 90 / 97 (-9 % / +8 %) and +/-2.1 mV offset (p.7). At 7 A the reading is {vimon(7,'min'):.2f} to {vimon(7,'max'):.2f} V, "
  f"that is about {vimon(7,'min')/(gain*RSNS):.1f} to {vimon(7,'max')/(gain*RSNS):.1f} A indicated. Below about {V_OFFSET/RSNS:.1f} A a part with negative offset reads zero. "
  "Good enough to see \"Starlink on, drawing about the right power\"; not for energy accounting. A reading taken with the switch on and the boost off shows a positive offset and lets firmware subtract it; a negative offset cannot be seen.")
P("- Pad protection: the ADC pads are not fault tolerant (abs max IOVDD + 0.5 V, and the ADC input must not exceed IOVDD, `rp2350a.md` DS p.1336). "
  f"IMON is a current source rated to 5.5 V abs max (p.5). By sizing it stays at or under {vimon(i_scp[2],'max'):.2f} V for any current the switch passes for longer than 5.5 us. "
  f"For the microseconds of a hard short, fit 1 k in series and 100 nF at the ADC pin (time constant {(RIMON+1e3)*100e-9*1e3:.2f} ms): even with IMON at 6 V the pin moves "
  f"{(6.0-2.0)/1e3*T_SCP[1]/100e-9*1e3:.0f} mV in 5.5 us [calc]. Add a Schottky from the pin to +3V3_AON as the single-fault clamp `gpio_map.md` calls for.")
P(f"- ADC loading: source resistance {RIMON/1e3:.2f} k + 1 k against the ADC's 100 k minimum input (`rp2350a.md` DS p.1339) reads up to {(RIMON+1e3)/(100e3+RIMON+1e3)*100:.1f} % low [calc].")

# default off, FETs, PWR-033
P("\n**Default off (PWR-009).** The LM74910 states no internal pull on EN or SLEEP (`lm74910-q1.md` section 6). "
  f"`SL_SW_EN` -> EN and SLEEP tied together (p.25), {fmt(RPD)} to GND. EN input current 200 nA max (p.7) makes {IEN_MAX*RPD*1e3:.0f} mV; any stray current up to "
  f"{EN_F_MIN/RPD*1e6:.0f} uA still leaves EN under the 0.41 V minimum falling threshold [calc]. On needs more than 1.05 V: a 3.3 V GPIO, or its 2.62 V minimum VOH, clears it. "
  "RP2350 GPIOs reset to high-impedance, pulled low (`rp2350a.md` DS p.540). SLEEP must never be driven separately: SLEEP low with EN high connects the output "
  "through an internal 7 ohm switch (p.24).\n")
P("**Switch FETs Q1, Q2: SQJA36EP (PWR-033).**\n")
P("| Item | Value | Rating | Use | Limit |\n|---|---|---|---|---|")
P(f"| Current at 10.5 V bus | {iin105:.2f} A | FET 234 A at TC 125 C (p.1); sense resistor {RSNS_P:.0f} W = {math.sqrt(RSNS_P/RSNS):.0f} A by power [calc]; no current rating is stated (`css2h-2512k-2l00f.md` NOT FOUND) | {iin105/234*100:.0f} % / {iin105/math.sqrt(RSNS_P/RSNS)*100:.0f} % | 80 % |")
P(f"| Current at 9.2 V bus | {iin92:.2f} A | same | {iin92/234*100:.0f} % / {iin92/math.sqrt(RSNS_P/RSNS)*100:.0f} % | 80 % |")
P(f"| VDS | 14.6 V bus; {TVS_CLAMP} V TVS clamp | 40 V | {14.6/S_VDS*100:.0f} % / {TVS_CLAMP/S_VDS*100:.0f} % | 80 % |")
P(f"| VGS | HGATE-OUT 14.5 V max (p.9), DGATE-A 14 V max (p.8) | +/-20 V | {V_HGATE[2]/S_VGS*100:.0f} % / {V_DGATE_MAX/S_VGS*100:.0f} % | 80 %; TI asks for a 15 V rating minimum (p.33) |")
p_q1 = iin92 * max(V_AC_REG[2], iin92 * S_RDS[2])
p_q2 = iin92 ** 2 * S_RDS[2]
P(f"| Q1 dissipation at {iin92:.2f} A | {p_q1*1e3:.0f} mW | RthJA 68 C/W | Tj {T_BOARD + p_q1*S_RTH_JA:.0f} C from a 60 C board | {S_TJ - 20:.0f} C |")
P(f"| Q2 dissipation at {iin92:.2f} A | {p_q2*1e3:.0f} mW | RthJA 68 C/W | Tj {T_BOARD + p_q2*S_RTH_JA:.0f} C | {S_TJ - 20:.0f} C |")
P(f"| RSENSE dissipation at {iin92:.2f} A / at breaker max | {iin92**2*RSNS*1e3:.0f} mW / {i_cb[2]**2*RSNS*1e3:.0f} mW | {RSNS_P:.0f} W at a 70 C terminal (CSS2H-2512K-2L00F, p.1) | {iin92**2*RSNS/RSNS_P*100:.1f} % / {i_cb[2]**2*RSNS/RSNS_P*100:.1f} % (at the fast-trip maximum {i_scp[2]**2*RSNS*1e3:.0f} mW, {i_scp[2]**2*RSNS/RSNS_P*100:.0f} %) | 80 % |")
P(f"| Total drop bus to VSL_IN at {iin92:.2f} A | {(max(V_AC_REG[2], iin92*S_RDS[2]) + iin92*(RSNS + S_RDS[2]))*1e3:.0f} mV | | | |")
P("")
P(f"- Q1 is an ideal diode: the controller holds 10.5 mV typ (3.6 to 13.4 mV) across it while I x RDS(on) is smaller than that, which with 1.03 mohm is the case "
  f"below about {V_AC_REG[1]/S_RDS[0]:.0f} A (p.8, p.18). So Q1's loss is the larger of current x 13.4 mV and I2R at the hot 1.90 mohm; the table uses the larger. At light load its gate sits near threshold (2.5 to 3.5 V, p.2) "
  "by design; the LM74910 datasheet's FET-selection text sets no threshold limit (p.33).")
ccap_min = 10 * 2 * S_CISS_MAX
P(f"- Charge-pump capacitor: at least 10 x (Ciss Q1 + Ciss Q2) = {ccap_min*1e9:.0f} nF using the 6636 pF maximum (p.31, sqja36ep p.2). Chosen 0.47 uF 25 V X7R "
  "(the DC-bias loss of this small part at 13 V is not in the repo; 0.47 uF leaves a factor of 3.5).")
P("- Exposed pad RTN: solder to an isolated island with NO net (p.4). VS and C on the common-drain node, 0.1 uF VS to GND; 0.1 uF A to GND (p.4, p.6).")

# ---------------------------------------------------------------- 13. inrush, PWR-021, short
P("\n## 13. Turn-on inrush, off state, discharge and output short\n")
CDVDT, CDVDT_TOL, RG_DVDT = 33e-9, 0.10, 1.0e3
c_in_tot_typ = ci_typ + N_CC_OUT * CC_NOM + N_CP_OUT * CP_NOM
c_in_tot_max = ci_max0 + co_max0
P("**Inrush.** When the switch closes, VSL_IN rises and the boost output capacitors charge through the inductor and the QH body diode, so the switch sees "
  "CIN + COUT. The LM74910 offers gate slew control: a capacitor Cdvdt (with series RG) from HGATE to GND, C(dVdT) = COUT x I(HGATE) / IINRUSH, "
  "I(HGATE) 39 / 55 / 75 uA (p.19 eq. 2, p.9); TINRUSH = VIN x COUT / IINRUSH (p.34 eq. 17). The breaker timer is not involved unless the inrush exceeds the breaker level.\n")
P(f"Chosen: Cdvdt = {cfmt(CDVDT)} 50 V X7R 10 %, RG = {fmt(RG_DVDT)}.\n")
P("| Load capacitance behind the switch | Slew of VSL_IN (V/ms) | Inrush (A) | Time to 14.6 V (ms) | Breaker min / short-circuit min (A) | Trips? |\n|---|---|---|---|---|---|")
INR = {}
for nm, c, ih, cd in (("on-board, typical", c_in_tot_typ, I_HGATE[1], CDVDT),
                      ("on-board, maximum, fastest gate", c_in_tot_max, I_HGATE[2], CDVDT * (1 - CDVDT_TOL)),
                      ("on-board maximum + ASSUMED 470 uF in the Starlink, fastest gate", c_in_tot_max + 470e-6, I_HGATE[2], CDVDT * (1 - CDVDT_TOL)),
                      ("on-board typical, slowest gate", c_in_tot_typ, I_HGATE[0], CDVDT * (1 + CDVDT_TOL))):
    slew = ih / cd
    iin_r = c * slew
    INR[nm] = (slew, iin_r)
    P(f"| {nm}: {c*1e6:.0f} uF | {slew/1e3:.2f} | {iin_r:.2f} | {V_MAX/slew*1e3:.1f} | {i_cb[0]:.1f} / {i_scp[0]:.1f} | no |")
P("")
worst_inr = max(v[1] for v in INR.values())
t_full = (V_MAX + V_HGATE[1]) / (I_HGATE[0] / (CDVDT * (1 + CDVDT_TOL)))
e_inr = 0.5 * V_MAX * worst_inr * (V_MAX / (I_HGATE[2] / (CDVDT * (1 - CDVDT_TOL))))
P(f"- **The inrush does not trip the breaker**: at most {worst_inr:.1f} A against a {i_cb[0]:.1f} A minimum breaker level, even with 470 uF assumed in the load.")
P(f"- Q2 safe operating area during the ramp: at most {worst_inr:.1f} A while VDS falls from 14.6 V to 0, about {e_inr*1e3:.0f} mJ [calc]. The SOA figure allows about "
  f"{S_SOA_10MS:.0f} A for 10 ms at 14.6 V [curve, +/-40 %, 25 C case] (`sqja36ep.md`). Derated to 60 % for a hot case and by the 40 % reading error: "
  f"{S_SOA_10MS*S_SOA_HOT*0.6:.1f} A, {S_SOA_10MS*S_SOA_HOT*0.6/worst_inr:.1f} times the inrush.")
P(f"- The gate keeps rising after VSL_IN reaches the bus: full enhancement about {t_full*1e3:.0f} ms after EN at the slowest gate current [calc]. "
  "**Firmware sequence: raise `SL_SW_EN`, wait at least 60 ms, check `SL_FLT_N` is high, then raise `SL_BOOST_EN`.** "
  "Reverse order to turn off: `SL_BOOST_EN` low first, then `SL_SW_EN` low.")
P(f"- Between those two steps the Starlink sees bus voltage minus one diode drop through QH. If it starts to draw then, QH's diode carries it: "
  f"{Q_VSD[1]*5:.0f} W at 5 A for tens of milliseconds, acceptable as a transient, not as a state. Keep the wait short.")
P(f"- RG: the datasheet gives no value (p.19). {fmt(RG_DVDT)} is my choice so that on a fast turn-off the charged Cdvdt cannot load the HGATE pull-down: "
  f"about {(V_MAX+V_HGATE[1])/RG_DVDT*1e3:.0f} mA against a 128 mA minimum sink (p.9) [calc]. To be confirmed on the bench by a short-circuit test.")
P("- Initial gate-driver delay after EN: 175 us + C(CAP) x 6.6 V / 2.7 mA (p.17 eq. 1) = "
  f"{(175e-6 + 0.47e-6*6.6/2.7e-3)*1e3:.1f} ms with 0.47 uF [calc].")

R_SNS_TOP, R_SNS_BOT = 10e3, 1.0e3
tau = (R_SNS_TOP + R_SNS_BOT) * co_max0
P("\n**PWR-021: with the switch off the Starlink connector is at 0 V.**\n")
P("1. The only source for `VSL_30V` is the chain VBAT -> Q1 -> RSNS -> Q2 -> VSL_IN -> L -> QH. Nothing else on the board connects to VSL_IN or VSL_30V.")
P("2. With EN low the LM74910 ties DGATE to A and HGATE to OUT, so both FETs have VGS = 0 (p.18, p.19, p.24). Q2's body diode points from OUT toward the "
  "common-drain node, so it blocks VBAT -> VSL_IN; Q1's body diode blocks the other way (Figure 9-1, p.26). EN low is the default (above).")
P("3. SLEEP is hard-tied to EN, so the internal 7 ohm sleep path (p.24) can never be on by itself.")
P(f"4. What is left is leakage: Q2 IDSS 1 uA max at 25 C, 50 uA max at 125 C, at 40 V (sqja36ep p.2); the LM74910's own OUT-pin leakage in shutdown is not stated. "
  f"That leakage flows into the bleed resistor below: {R_SNS_TOP+R_SNS_BOT:.0f} ohm x 1 uA = {(R_SNS_TOP+R_SNS_BOT)*1e-6*1e3:.0f} mV, x 50 uA = {(R_SNS_TOP+R_SNS_BOT)*50e-6:.2f} V [calc]. "
  "Without a bleed path the node would float up on leakage; with it the connector sits at tens of millivolts at most.")
P("5. The MCU proves it at run time on `SL_VOUT_SENSE` (same resistor pair).\n")
P(f"**What discharges the output capacitors.** A {fmt(R_SNS_TOP)} + {fmt(R_SNS_BOT)} divider from `VSL_30V` to GND is both the bleed and the `SL_VOUT_SENSE` divider.\n")
P("| Item | Value |\n|---|---|")
P(f"| ADC voltage at 30 V / at the highest overvoltage threshold {VOVP_MAX:.1f} V | {30*R_SNS_BOT/(R_SNS_TOP+R_SNS_BOT):.2f} V / {VOVP_MAX*R_SNS_BOT/(R_SNS_TOP+R_SNS_BOT):.2f} V (must stay under 3.3 V) |")
P(f"| Source resistance at the ADC | {R_SNS_TOP*R_SNS_BOT/(R_SNS_TOP+R_SNS_BOT):.0f} ohm (ADC input 100 k min: {R_SNS_TOP*R_SNS_BOT/(R_SNS_TOP+R_SNS_BOT)/100e3*100:.1f} % error) |")
P(f"| Dissipation at 30 V | {30**2/(R_SNS_TOP+R_SNS_BOT)*1e3:.0f} mW total, {(30/(R_SNS_TOP+R_SNS_BOT))**2*R_SNS_TOP*1e3:.0f} mW in the 10 k: use 1206 (0.25 W class) |")
P(f"| Time constant with the most capacitance ({co_max0*1e6:.0f} uF) | {tau:.2f} s |")
P(f"| 30 V down to 1 V / to 0.3 V, no load connected | {tau*math.log(30):.1f} s / {tau*math.log(100):.1f} s |")
P("")
P("- With the Starlink plugged in it discharges the capacitors itself, much faster. The LM5123 VOUT pin adds 42 uA while active and 1 uA max in shutdown (p.8): negligible.")
P(f"- Resistor inductance (new): type K is \"< {RSNS_L*1e9:.0f} nH\" (`css2h-2512k-2l00f.md` section 3). A current edge of V / L = {V_MAX/L_NOM/1e6:.1f} A/us (the inductor's own limit on an output short, section 13) "
  f"adds up to {RSNS_L*V_MAX/L_NOM*1e3:.1f} mV = {RSNS_L*V_MAX/L_NOM/RSNS:.1f} A of apparent current while it lasts; an edge of {v_scp[0]/RSNS_L/1e6:.1f} A/us alone reaches the lowest fast-trip threshold ({v_scp[0]*1e3:.1f} mV) [calc]. "
  "The error is always toward an earlier trip. Whether a start-up edge can trip it falsely is a bench item; the inrush itself is slew-controlled (section 13).")
P("- When the input switch opens with the boost still enabled, the boost drains CIN in well under a millisecond and stops on its own VCC undervoltage; "
  "the output then decays through the bleed.")

# short circuit
P("\n**PRT-005: short on the Starlink output.**\n")
didt = V_MAX / (L_NOM * kL(20))
i_pk_sw = i_scp[2] + didt * T_SCP[1]
e_l = 0.5 * L_NOM * kL(20) * 40.0 ** 2
P("- The boost cannot limit a short: below VIN its current limit does not work (p.26). The short current runs VBAT -> switch -> L -> QH body diode -> short. "
  "The LM74910 is the only protection.")
P(f"- Rate of rise through the inductor: VIN / L = {V_MAX/(L_NOM)/1e6:.1f} A/us at 6.8 uH, about {didt/1e6:.1f} A/us once the inductor has drooped to "
  f"{L_NOM*kL(20)*1e6:.1f} uH at 20 A [curve]. From the highest fast-trip level {i_scp[2]:.1f} A, 5.5 us more adds {didt*T_SCP[1]:.0f} A: "
  f"about {i_pk_sw:.0f} A peak in the inductor before Q2 opens [calc]. CIN supplies part of this, so the battery-side peak is lower.")
P(f"- Bus disturbance: {i_pk_sw:.0f} A for a few microseconds, limited by the harness inductance, then zero. The bus dip is I x source resistance; with ASSUMED 50 mohm "
  f"that is {i_pk_sw*0.05:.1f} V for microseconds. The always-on 3.3 V buck works from 3.8 V up (SPEC B7), so on these numbers the MCU does not brown out. "
  "The source resistance and the always-on rail's hold-up are not established in this file.")
P(f"- **A clamp diode on VSL_IN is required.** After Q2 opens, the inductor current (up to about 40 A, {e_l*1e3:.1f} mJ) keeps flowing into the short and pulls "
  f"CIN ({ci_typ*1e6:.0f} uF) down and then NEGATIVE. With only the QH diode drop and loop resistance to stop it, VSL_IN would ring to roughly minus the bus voltage [calc, "
  f"lossless estimate]. Limits on that node: LM74910 OUT {OUT_NEG_ABS:.0f} V (p.5), LM5123 BIAS and CSP -0.3 V (lm5123 p.6), and the OS-CON is polarised. "
  "The LM74910 datasheet itself lists \"a Schottky diode across the output and GND to absorb negative spikes\" (p.38). "
  "Fit a Schottky from PGND (anode) to VSL_IN (cathode), 40 V or more, surge-rated for about 40 A over roughly 100 us. **D1201 = SS54 (PROPOSED 2026-11-30): checked in section 13a.**")
P(f"- After the trip the part retries every {t_retry:.2f} s for ever (p.20). Each retry into a dead short ramps Q2 through its linear region until the fast trip: "
  f"gate slew {I_HGATE[1]/(CDVDT+S_CISS_MAX)/1e3:.2f} V/ms, about {i_scp[2]/S_GFS*1e3:.0f} mV of gate travel from zero to {i_scp[2]:.1f} A (gFS 95 S typ), so about "
  f"{i_scp[2]/S_GFS/(I_HGATE[1]/(CDVDT+S_CISS_MAX))*1e6:.0f} us at up to {V_MAX*i_scp[2]:.0f} W, roughly {0.5*V_MAX*i_scp[2]*i_scp[2]/S_GFS/(I_HGATE[1]/(CDVDT+S_CISS_MAX))*1e3:.0f} mJ per retry [calc]. "
  f"The SOA figure allows about {S_SOA_1MS:.0f} A for 1 ms at 14.6 V [curve +/-40 %]. Firmware must pull `SL_SW_EN` low after a few `SL_FLT_N` events instead of letting it retry all season.")

# ---------------------------------------------------------------- 13a. clamp diodes
P("\n## 13a. Clamp diodes D1201 to D1204 (parts PROPOSED 2026-11-30, `state/OPEN_PARTS.md` section 2)\n")
P("Net names as in `B12_starlink.yaml`: SL_VIN = VSL_IN, SL_30V = VSL_30V, SL_OUT = the connector side of the selector JP1201.\n")
# ---- D1201
t_fw = L_NOM * i_pk_sw / (D1_VF5 + Q_VSD[0])
i2t_d1 = i_pk_sw ** 2 * t_fw / 3
i2t_rated = D1_IFSM ** 2 * D1_T_IFSM / 2
P("**D1201 = SS54 (MDD, C22452): Schottky from GND (anode) to SL_VIN (cathode).** `ss54.md` sections 3 and 5 (p.1).\n")
P("| Check | Stress | Rating | Ratio | Verdict |\n|---|---|---|---|---|")
P(f"| Reverse voltage, normal / battery TVS clamp | {V_MAX} V / {TVS_CLAMP} V | {D1_VR:.0f} V | {V_MAX/D1_VR*100:.0f} % / {TVS_CLAMP/D1_VR*100:.0f} % | pass (80 %) |")
P(f"| Surge, output short after Q2 opens | about {i_pk_sw:.0f} A falling to zero in about {t_fw*1e6:.0f} us (L x I / (VF + QH body diode {Q_VSD[0]} V) [calc]) | {D1_IFSM:.0f} A, 8.3 ms half sine, single | "
  f"{i_pk_sw/D1_IFSM*100:.0f} % of the peak; I2t {i2t_d1*1e3:.0f} mA2s against {i2t_rated:.0f} A2s = {i2t_d1/i2t_rated*100:.2f} % [calc] | pass on paper. Fig. 5 (confirmed on the rendered page p.2, `ss54.md` section 5a) is surge against the number of 60 Hz cycles (120 A for 1 cycle, 97 A for 2), not against pulse width: there is no rating for a pulse this short |")
P(f"| Energy the diode takes | about {0.5*D1_VF5*i_pk_sw*t_fw*1e3:.1f} mJ at {D1_VF5} V (more at the real drop) of the inductor's {e_l*1e3:.1f} mJ | no pulse-energy figure | - | small; the rest goes into the short and the QH diode |")
P(f"| **Forward voltage against the pin limits** | {D1_VF5} V max at {D1_IF:.0f} A, 25 C. Typical, Fig. 3 (confirmed on the rendered page p.2, `ss54.md` section 5a; no temperature printed): 0.54 V at 5 A, 0.70 V at 10 A, 1.00 V at 20 A, where the plot ends. **At {i_pk_sw:.0f} A: NOT FOUND, above the plot** | LM5123 BIAS and CSP -0.3 V (p.6); LM74910 OUT {OUT_NEG_ABS:.0f} V (p.5) | "
  f"{D1_VF5/0.3*100:.0f} % of 0.3 V already at 5 A; {D1_VF5/abs(OUT_NEG_ABS)*100:.0f} % of 1 V at 5 A | **-0.3 V is NOT met by this or any Schottky. -1 V is met at 5 A; the typical curve is already at 1.00 V at 20 A, so at {i_pk_sw:.0f} A the -1 V limit is NOT shown to be met and is probably exceeded for the first part of the pulse (was: unknown).** Bench capture of SL_VIN on an output short |")
P(f"| Leakage while the switch is on | at {V_MAX} V: **NOT FOUND**. Bound from the rated-voltage rows: {D1_IR[0]*1e3:.0f} mA (25 C), {D1_IR[1]*1e3:.0f} mA (100 C) | - | "
  f"{V_MAX*D1_IR[0]*1e3:.0f} mW / {V_MAX*D1_IR[1]*1e3:.0f} mW; x {D1_RTH:.0f} C/W = {V_MAX*D1_IR[0]*D1_RTH:.1f} / {V_MAX*D1_IR[1]*D1_RTH:.0f} C rise [calc] | on-state loss only (behind the switch: 0 V when off). At the 100 C bound the rise would pass the {D1_TJ:.0f} C junction limit; the figure at a 60 C board is not in the sheet |")
P(f"| Junction temperature | 60 C board | {D1_TJ:.0f} C | | lower than the 150 or 175 C of the parts around it |")
P("")
P(f"- The leakage, if it were at the bound, is read by the LM74910 monitor as load: {D1_IR[0]*1e3:.0f} to {D1_IR[1]*1e3:.0f} mA = {D1_IR[0]*gain*RSNS*1e3:.2f} to {D1_IR[1]*gain*RSNS*1e3:.1f} mV on SL_IMON, far below its offset.")
P("- Verdict: voltage and surge pass on paper; the negative excursion is the open point it always was (CONCERNS). The FSV12100V fallback (0.485 V typ at 5 A, `fsv12100v.md`) does not reach -0.3 V either.\n")
# ---- D1202 / D1203
r_imon_src = RIMON + 1e3
r_vs_src = R_SNS_TOP * R_SNS_BOT / (R_SNS_TOP + R_SNS_BOT)
k_vs = (R_SNS_TOP + R_SNS_BOT) / R_SNS_BOT
i_f_imon = (6.0 - V33 - 0.35) / 1e3
i_f_vs = (30.0 - V33 - 0.36) / R_SNS_TOP
P("**D1202 (SL_IMON) and D1203 (SL_VOUT_SENSE) = BAT54HT1G (onsemi, C21107): anode on the ADC line, cathode on +3V3_AON.** `bat54ht1g.md` section 5 (p.2) and Figures 2, 3 (p.3) [curve].\n")
P("Leakage error: in normal use each diode is reverse biased by 3.3 V minus the line voltage, and its leakage flows from +3V3_AON into the line, so the reading is HIGH by leakage x source resistance. "
  f"Guaranteed figure: {BAT_IR_MAX*1e6:.0f} uA max at VR 25 V, 25 C only. At 3.3 V the curve (typical) gives about {BAT_IR_33[0]*1e9:.0f} nA at 25 C, {BAT_IR_33[1]*1e6:.2f} uA at 85 C, {BAT_IR_33[2]*1e6:.0f} uA at 125 C. "
  "**No maximum above 25 C or below 25 V exists in the sheet.**\n")
P("| Line | Source resistance at the ADC node | Scale | Error, typ 25 C | Error, typ 85 C | Error at 2 uA (the 25 C, 25 V maximum, used as a bound) | Error at 25 uA (typ 125 C, not a Dome A temperature) |\n|---|---|---|---|---|---|---|")
for nm, rsrc, scale, unit in ((f"SL_IMON (D1202)", r_imon_src, 1 / (gain * RSNS), "A"), ("SL_VOUT_SENSE (D1203)", r_vs_src, k_vs, "V at SL_30V")):
    cells = []
    for il in (BAT_IR_33[0], BAT_IR_33[1], BAT_IR_MAX, BAT_IR_33[2]):
        dv = il * rsrc
        cells.append(f"{dv*1e3:.3f} mV = {dv*scale*1e3:.1f} m{unit}")
    src = f"RIMON {fmt(RIMON)} + R1206 1 k = {rsrc/1e3:.2f} k" if "IMON" in nm else f"{fmt(R_SNS_TOP)} parallel {fmt(R_SNS_BOT)} = {rsrc:.0f} ohm"
    sc = f"{gain*RSNS*1e3:.0f} mV per A" if "IMON" in nm else f"x {k_vs:.0f} to the rail"
    P(f"| {nm} | {src} | {sc} | " + " | ".join(cells) + " |")
P("")
e_imon_85 = BAT_IR_33[1] * r_imon_src
P(f"- **SL_IMON: {e_imon_85*1e3:.1f} mV = {e_imon_85/(gain*RSNS)*1e3:.0f} mA at 85 C typical, {BAT_IR_MAX*r_imon_src*1e3:.1f} mV = {BAT_IR_MAX*r_imon_src/(gain*RSNS)*1e3:.0f} mA at the 2 uA bound**, "
  f"against a monitor whose own offset is +/-{V_OFFSET/RSNS:.2f} A and whose 7 A reading spans {vimon(7,'min'):.2f} to {vimon(7,'max'):.2f} V. Not significant.")
P(f"- **SL_VOUT_SENSE: {BAT_IR_33[1]*r_vs_src*1e3:.2f} mV at the pin = {BAT_IR_33[1]*r_vs_src*k_vs*1e3:.1f} mV at the 30 V rail at 85 C typical; {BAT_IR_MAX*r_vs_src*k_vs*1e3:.0f} mV at the 2 uA bound** "
  f"({BAT_IR_MAX*r_vs_src*k_vs/30*100:.2f} % of 30 V; the 1 % divider resistors are +/-{2*0.01*(1-1/k_vs)*30*1e3:.0f} mV). Not significant.")
P(f"- With the switch off both lines sit at 0 V and each diode leaks from +3V3_AON through the line's resistance to ground: a load on the always-on rail of {BAT_IR_33[0]*1e9:.0f} nA typ at 25 C, "
  f"{BAT_IR_33[1]*1e6:.2f} uA typ at 85 C, at most {BAT_IR_MAX*1e6:.0f} uA at 25 C on the only guaranteed row, each (`idle_budget.md`).")
P(f"- Clamp level in the fault each is there for: D1202 with IMON at its 6 V internal clamp through R1206: about {i_f_imon*1e3:.1f} mA; D1203 with R1227 open: about {i_f_vs*1e3:.1f} mA through {fmt(R_SNS_TOP)} [calc]. "
  f"VF at 25 C: under {BAT_VF[10e-3]:.2f} V (the 10 mA maximum row), so the pad is at most IOVDD + {BAT_VF[10e-3]:.2f} V against IOVDD + {PAD_OVER} V: {(PAD_OVER-BAT_VF[10e-3])*1e3:.0f} mV in hand. "
  f"At -40 C the curve gives about {BAT_VF_COLD} V typical at 3 mA and no maximum: about {(PAD_OVER-BAT_VF_COLD)*1e3:.0f} mV in hand, typical only.")
P(f"- Reverse voltage in use: at most {V33*(1+0.05):.2f} V against {BAT_VR:.0f} V = {V33*1.05/BAT_VR*100:.0f} %. The clamp current returns into +3V3_AON: the rail needs at least {i_f_vs*1e3:.1f} mA of load at that moment or it is lifted (not analysed; a single-fault case with the boost running).\n")
# ---- D1204
d4_slope = (D4_VC - D4_VBR[1]) / D4_IPP
d4_v = lambda i: D4_VBR[1] + d4_slope * i
d4_i_at = lambda v: (v - D4_VBR[1]) / d4_slope
P("**D1204 = 5.0SMDJ36A/TR13 (Brightking, C522690): unidirectional TVS from SL_OUT (cathode) to GND at J1201.** `5.0smdj36a.md` section 5 (p.3, 25 C).\n")
P(f"Stand-off {D4_VRWM:.0f} V; breakdown {D4_VBR[0]:.1f} to {D4_VBR[1]:.1f} V at 1 mA; clamp {D4_VC} V at {D4_IPP} A (10/1000 us); leakage {D4_IR*1e6:.0f} uA at stand-off. "
  f"Clamp model [calc]: straight line from VBR max at 1 mA to VC at IPP, {d4_slope*1e3:.0f} mohm; the sheet gives no clamp voltage at any other current. "
  "With the link in the normal position SL_OUT is SL_30V, so the clamp voltage appears on the boost output: QH drain, the output capacitors, the LM5123 VOUT pin, and on SW / QL through QH (on, or its body diode).\n")
P(f"| Surge current in D1204 (10/1000 us shape) | Clamp voltage | LM5123 SW pin, {SW_ABS:.0f} V abs max (p.6) | QL / QH NTMFS5C670NL, {Q_VDS:.0f} V | LM5123 VOUT pin, {VOUT_ABS:.0f} V abs max (p.6) | Output capacitors, {CC_V:.0f} V ceramic and {CP_V:.0f} V OS-CON | Inside 80 %? |")
P("|---|---|---|---|---|---|---|")
i80_sw, i80_vout = d4_i_at(0.8 * SW_ABS), d4_i_at(0.8 * VOUT_ABS)
for i, tag in sorted(((1e-3, "1 mA (breakdown, max)"), (10.0, "10 A"), (20.0, "20 A (ASSUMED level, `battery_side.md` section 8)"), (i80_sw, f"**{i80_sw:.1f} A**"), (i80_vout, f"{i80_vout:.1f} A"),
               (50.0, "50 A (ASSUMED level, same)"), (D4_IPP * D4_DERATE_85, f"{D4_IPP*D4_DERATE_85:.0f} A (the rated pulse derated to {D4_DERATE_85*100:.0f} % at 85 C)"), (D4_IPP, f"{D4_IPP} A (rated IPP, 25 C)"))):
    v = d4_v(i)
    okc = lambda lim: f"{v/lim*100:.0f} %"
    verdict = "yes, all" if v <= 0.8 * SW_ABS + 1e-9 else ("SW and FETs over 80 %; VOUT pin and capacitors inside" if v <= 0.8 * VOUT_ABS + 1e-9 else "only the capacitors")
    P(f"| {tag} | {v:.1f} V | {okc(SW_ABS)} | {okc(Q_VDS)} | {okc(VOUT_ABS)} | {okc(CC_V)} | {verdict} |")
P("")
P(f"- **Everything stays inside the 80 % rule up to a surge current of {i80_sw:.1f} A** (clamp {0.8*SW_ABS:.0f} V = 80 % of the SW pin and of the 60 V FETs). "
  f"From {i80_sw:.1f} A to {i80_vout:.1f} A the SW pin and the FETs are over 80 % (the VOUT pin reaches its 80 % line, {0.8*VOUT_ABS:.0f} V, at {i80_vout:.1f} A). "
  f"At the rated {D4_IPP} A the clamp is {D4_VC} V: **{D4_VC/SW_ABS*100:.0f} % of the SW pin and FET ratings, {D4_VC/VOUT_ABS*100:.0f} % of the VOUT pin, {D4_VC/CC_V*100:.0f} % of the capacitors**: under every absolute maximum, by {SW_ABS-D4_VC:.1f} V at the tightest.")
P(f"- Breakdown alone (VBR max {D4_VBR[1]} V) is {D4_VBR[1]/SW_ABS*100:.0f} % of 60 V, so only {0.8*SW_ABS-D4_VBR[1]:.1f} V of clamp rise fits under the 80 % line: no 36 V part can hold 80 % at a large surge, "
  f"and the next part down (33 V, VBR from 36.7 V) would conduct at the {VOVP_MAX:.1f} V overvoltage threshold (`5.0smdj36a.md` section 11).")
P(f"- Output capacitors: the 80 % line ({0.8*CC_V:.0f} V) is never reached. Against the 50 % working-voltage limit this calc uses for the ceramics (section 7), the clamp passes 50 V at {d4_i_at(50.0):.0f} A: a transient, not a working voltage.")
P(f"- Normal operation: the highest overvoltage threshold {VOVP_MAX:.1f} V is {VOVP_MAX/D4_VRWM*100:.0f} % of the stand-off and {D4_VBR[0]-VOVP_MAX:.1f} V under the lowest breakdown; leakage {D4_IR*1e6:.0f} uA max, only while the output is on.")
P("- Not covered by the sheet: the rise of VBR with temperature (coefficient not read) and the clamp voltage between 1 mA and IPP. The surge the cable must survive is not defined anywhere in the repo: "
  f"**the decision needed is the surge level; {i80_sw:.1f} A (10/1000 us) is what this part supports inside the 80 % rule.**")
P("- Bypass position of JP1201 (bench only): D1204 sits on the battery bus and does nothing below 40 V; C1213 (35 V) and Q1201 / Q1202 (40 V) are then unprotected from a cable surge, as the block file already says.\n")

# ---------------------------------------------------------------- 14. efficiency
P("\n## 14. Loss budget and efficiency estimate\n")
P(f"All losses are computed at the input current for the {ETA_SIZING*100:.0f} % sizing efficiency, typical fSW, typical inductance, hot maximum resistances. "
  "Inductor core loss uses TI's generic fit (QS Eff_vs_IOUT column AR), not Bourns data (none exists in the datasheet, `srp1265a.md` NOT FOUND).\n")
hdr = "| Part | " + " | ".join(f"{v} V" for v in VINS) + " |"
P(hdr + "\n|" + "---|" * (len(VINS) + 1))
bleed = VOUT ** 2 / (R_SNS_TOP + R_SNS_BOT)
rows = (("QL low-side FET", lambda r, v: r["QL"]), ("QH high-side FET", lambda r, v: r["QH"]),
        ("L inductor: copper", lambda r, v: r["l_dcr"]), ("L inductor: core (TI generic fit)", lambda r, v: r["l_core"]),
        ("RS 5 mohm", lambda r, v: r["RS"]), ("U LM5123 (gate drive + bias)", lambda r, v: r["U_boost"]),
        ("COUT OS-CON ESR (2 parts)", lambda r, v: (CAPL[v][1] / N_CP_OUT) ** 2 * CP_ESR * N_CP_OUT),
        ("Bleed / sense divider", lambda r, v: bleed),
        ("Q1 ideal-diode FET", lambda r, v: r["Q1"]), ("RSENSE 2 mohm", lambda r, v: r["RSNS"]), ("Q2 disconnect FET", lambda r, v: r["Q2"]),
        ("U LM74910 (IQ)", lambda r, v: r["U_sw"]))
tot = {v: 0.0 for v in VINS}
for nm, fn in rows:
    vals = [fn(LOSS[v], v) for v in VINS]
    for v, x in zip(VINS, vals):
        tot[v] += x
    P(f"| {nm} (W) | " + " | ".join(f"{x:.2f}" for x in vals) + " |")
P("| **Total heat (W)** | " + " | ".join(f"**{tot[v]:.2f}**" for v in VINS) + " |")
P("| **Efficiency estimate, bus to 30 V** | " + " | ".join(f"**{POUT/(POUT+tot[v])*100:.1f} %**" for v in VINS) + " |")
P("| Input current at that efficiency (A) | " + " | ".join(f"{(POUT+tot[v])/v:.2f}" for v in VINS) + " |")
P("")
eta_est = POUT / (POUT + tot[V_MIN])
P(f"- The estimate is {eta_est*100:.1f} % at 10.5 V. The sizing figure of {ETA_SIZING*100:.0f} % used for every current above is therefore conservative by about "
  f"{(1/ETA_SIZING - 1/eta_est)*POUT/V_MIN:.2f} A at 10.5 V.")
P("- Reference point: the EVM measures about 95 to 96.5 % near 2.4 A at 24 V out for 8 to 18 V in (`lm5123evm.md` section 8, read from a figure). No 30 V data exists.")
r = LOSS[V_MIN]
irise = interp(L_RISE, r["o"]["rms"])
P(f"- Inductor temperature: {irise:.0f} C rise at {r['o']['rms']:.1f} A DC [curve p.3], plus the core loss: about {T_BOARD + irise + 5:.0f} C from a 60 C board (5 C ASSUMED for the core loss), "
  "against a 150 C limit that includes self-heating (p.1).")
p_ic = LOSS[V_MAX]["U_boost"]
P(f"- LM5123: {p_ic*1e3:.0f} mW at 14.6 V x 43.3 C/W (p.7) = {p_ic*RTH_JA_IC:.0f} C rise: {T_BOARD + p_ic*RTH_JA_IC:.0f} C from a 60 C board, against the 125 C derating point (p.6).")
P(f"- LM74910: {V_MAX*IQ_ON_MAX*1e3:.0f} mW. Junction at board temperature.")
P(f"- Heat to remove from this block: about {tot[V_MIN]:.1f} W at 10.5 V in, {tot[V_NOM]:.1f} W at 12.8 V, at the full 66 W. The Starlink's average is lower than its peak, so the average heat is lower.")

# ---------------------------------------------------------------- 15. minimum supply check
P("\n## 15. Remaining datasheet checks\n")
vsup_min = VOUT * (1 - DMAX_MIN) + iin92 * (DCR[1] * K_CU_HOT + RS + Q_RDS45[1] * Q_K_HOT)
P(f"- Minimum supply for 30 V (p.26, eq. 13): VLOAD x (1 - DMAX) + ISUPPLY x (RDCR + RS + RDS(on)) = {vsup_min:.1f} V with DMAX at the table's lowest 75 %. Below the 9.2 V floor.")
P("- MODE (pin 12) to AGND: diode emulation, a defined strap, no reverse current from the 30 V rail into the battery (p.17, p.30). Pin 14 to AGND (p.5).")
P("- CVCC 4.7 uF, CBIAS 1.0 uF (p.16), CHB 0.1 uF (p.27), CVOUT 0.1 uF (p.21), CVREF 470 pF (p.20). The EVM fits 100 nF at BIAS and leaves CVOUT empty; follow the datasheet (`lm5123evm.md` concern 4).")
P(f"- BIAS / CSP see VSL_IN: 14.6 V, or {TVS_CLAMP} V at the TVS clamp, against 50 V abs max (p.6): {TVS_CLAMP/50*100:.0f} %.")
RPG_T, RPG_B = 56e3, 100e3
P(f"- PGOOD: pull up to VCC, never to the always-on 3.3 V rail (pin limit VOUT + 0.3 V, p.6; `lm5123-q1.md` concern 4). {fmt(RPG_T)} from VCC to PGOOD and {fmt(RPG_B)} from PGOOD to GND "
  f"give {VCC[0]*RPG_B/(RPG_T+RPG_B):.2f} / {VCC[1]*RPG_B/(RPG_T+RPG_B):.2f} / {VCC[2]*RPG_B/(RPG_T+RPG_B):.2f} V at `SL_PG` [calc]; pull-up value inside TI's 5 k to 100 k (p.21). "
  "GPIO25 is a fault-tolerant pad (`calcs/gpio_map.md`); its limit with IOVDD present is 5.5 V (`rp2350a.md` DS p.1336).")
P("- Gate resistor footprints at 0 ohm and an unpopulated RC snubber footprint across QH, as on the EVM (`lm5123evm.md` 5.1).")

# ---------------------------------------------------------------- CONCERNS
P("\n## CONCERNS\n")
C = []
C.append(f"**QL junction temperature depends on copper that is not yet drawn.** {LOSS[V_MIN]['QL']:.2f} W at 10.5 V ({LOSS[V_SURV]['QL']:.2f} W at 9.2 V). From a 60 C board it "
         f"reaches {T_BOARD + LOSS[V_MIN]['QL']*Q_RTH_JA:.0f} C ({T_BOARD + LOSS[V_SURV]['QL']*Q_RTH_JA:.0f} C at 9.2 V) against a {tj_lim:.0f} C limit, and only if the layout achieves "
         f"{Q_RTH_JA:.0f} C/W (650 mm2 of 2 oz copper in onsemi's note). Above {(tj_lim - T_BOARD)/LOSS[V_MIN]['QL']:.0f} C/W it fails. The loss figure uses TI's unchecked 5 ohm driver "
         f"constant and typical-only gate charges; with the datasheet's own driver figures it is {QL_ALT:.2f} W and {T_BOARD + QL_ALT*Q_RTH_JA:.0f} C. Needs a thermal measurement at 10.5 V and 66 W; if hot, lower fSW (RT) or use two FETs in parallel as the EVM does.")
C.append(f"**The inductor's table and its curve disagree on saturation.** Table: 18 A for a 20 % drop. Curve on p.3: 20 % down at about 14.7 A, about 29 % down at 18 A. "
         f"PWR-019 passes either way ({L_ISAT/pk105:.2f} x or {ISAT_CURVE/pk105:.2f} x against 1.25 x), but the boost's maximum current limit of {ilim[2]:.2f} A is {ilim[2]/ISAT_CURVE*100:.0f} % of the "
         f"curve figure and {ilim[2]/L_ISAT*100:.0f} % of the table figure. Neither figure is labelled min or typ, and there is no data hot. The part is single-sourced (stock 1,721).")
C.append(f"**Current-limit margin at 9.2 V is thin.** Minimum limit {ilim[0]:.2f} A against a worst-case peak of {pk92:.2f} A ({ilim[0]/pk92:.2f} x), with L -20 %, the lowest assumed fSW and "
         f"90 % efficiency. At 10.5 V it is {ilim[0]/pk105:.2f} x. The hardware undervoltage ladder removes the input between {lo[0]:.1f} and {hi[0]:.1f} V, so 9.2 V is reachable only at the edge.")
C.append(f"**Slope-compensation margin is {slope_min:.2f} at the worst corner** (9.2 V, L -20 %, slow oscillator). TI recommends 1.5 to 1.7: it clears 1.5 and misses 1.7 at that one corner. "
         "The 45 mV ramp is typical-only. Look for sub-harmonic ripple at low input voltage on the bench.")
C.append("**The switching-frequency tolerance at 435 kHz is assumed (+/-15 %).** The datasheet tests only 100 kHz and 2.2 MHz. Ripple, peak current and slope margin all lean on it.")
C.append(f"**Compensation is a model result.** {fmt(RCOMP)} / {cfmt(CCOMP)} / {cfmt(CHF)} gives at least {CH[2][6]:.0f} deg and {CH[3][7]:.0f} dB over 324 corners in TI's own small-signal model, "
         "with typical Gm. TI fitted twice its own calculated CCOMP on the EVM. Not valid until a load-step or loop measurement is done at 30 V.")
C.append(f"**Output capacitance is below TI's default target.** {co_min*1e6:.0f} uF minimum effective against {DA['Cout_min']*1e6:.0f} uF for a 1 % dip; expected dip {dev:.2f} V ({dev/30*100:.1f} %) on a 1.1 A step. "
         "The ceramic DC-bias figure (-38 % at 30 V) is read from a \"reference only\" curve. More capacitance means more 8 x 12 mm cans or more 1210s.")
C.append("**The output OS-CON is 12.0 mm tall** (100SXV15M). It cannot go under the heat spreader (8.0 mm). The 8 mm alternatives have stock 297 and 6. Placement must be agreed with CAD.")
C.append(f"**An output overload that pulls VSL_30V below the bus is not limited by anything fast.** The boost cannot limit it (p.26) and the breaker only acts somewhere between {i_cb[0]:.1f} and {i_cb[2]:.1f} A. "
         f"A soft short of about 1 ohm draws 10 to 14 A through QH and may never trip the breaker. With the boost disabled that current is in the QH body diode: up to {Q_VSD[1]*i_cb[2]:.0f} W. "
         "Firmware must watch `SL_PG`, `SL_VOUT_SENSE` and `SL_IMON` and open the switch within tens of milliseconds. Not proven in hardware.")
C.append(f"**Breaker and fast-trip levels against the 15 A fuse.** Breaker {i_cb[0]:.1f} / {i_cb[1]:.1f} / {i_cb[2]:.1f} A; fast trip {i_scp[0]:.1f} / {i_scp[1]:.1f} / {i_scp[2]:.1f} A. The fast trip's maximum is above the fuse rating, "
         f"and the breaker's maximum plus the Pi's current is too. Worst timed let-through {i_scp[2]**2*t_oc[2]:.2f} A2s. The fuse's I2t curve is not in the repo, so selectivity is unproven.")
C.append("**The breaker tolerance is incomplete.** The datasheet gives no tolerance for the breaker in amps or for the ratio inside eq. 3. The window above uses only the comparator, "
         f"the +/-2.1 mV offset and 1 % resistors. The offset alone is +/-{V_OFFSET/RSNS:.2f} A on 2 mohm. A 3 mohm sense resistor would tighten everything by a third at {iin92**2*3e-3*1e3:.0f} mW; not adopted because 2 mohm was given.")
C.append(f"**The VSL_IN clamp is chosen (D1201 = SS54) and does not meet the -0.3 V pin limit.** On an output short the inductor (about {i_pk_sw:.0f} A) drives VSL_IN below ground after Q2 opens; "
         f"the SS54 passes on voltage ({TVS_CLAMP/D1_VR*100:.0f} % of 40 V) and surge ({i_pk_sw/D1_IFSM*100:.0f} % of 120 A), but its drop is {D1_VF5} V max at 5 A, typically 1.00 V at 20 A (Fig. 3, rendered page) and not given at {i_pk_sw:.0f} A (section 13a), so the LM74910's -1 V is probably exceeded as well for the first part of the pulse: "
         "LM5123 BIAS / CSP are rated to -0.3 V, LM74910 OUT to -1 V, and the input OS-CON is polarised. No Schottky reaches -0.3 V; whether the pins survive about one diode drop for about 100 us is a bench capture, "
         "or a question for TI. Leakage at 14.6 V and a 60 C board is NOT FOUND (1 mA at 25 C, 50 mA at 100 C at 40 V).")
C.append(f"**Auto-retry into a short runs for ever** at {t_retry:.2f} s intervals, each one a linear-mode pulse on Q2 of roughly "
         f"{0.5*V_MAX*i_scp[2]*i_scp[2]/S_GFS/(I_HGATE[1]/(CDVDT+S_CISS_MAX))*1e3:.0f} mJ by my estimate. The SOA numbers behind \"acceptable\" are eyeball readings, +/-40 %, at a 25 C case. "
         "Firmware must latch the switch off after a few faults. A short-circuit test on the first board is required (also to confirm RG = 1 k).")
C.append("**Starlink input capacitance and start-up current are unknown.** Soft start leaves room for a few hundred microfarads with the load already drawing (section 11); inrush "
         f"through the switch stays under {worst_inr:.1f} A even with 470 uF assumed. Measure the real unit.")
C.append("**Turn-on order is a firmware duty.** Switch first, 60 ms, then boost. With the switch on and the boost off the Starlink is fed bus voltage through the QH body diode "
         f"({Q_VSD[1]*5:.0f} W in QH at 5 A). With the boost enable high and the switch off, the UVLO/EN pin is above BIAS, tolerated only through the 10 k resistor (p.18).")
C.append(f"**IMON is coarse.** At 7 A it reads {vimon(7,'min'):.2f} to {vimon(7,'max'):.2f} V ({vimon(7,'typ'):.2f} V typ): about -{(1-vimon(7,'min')/vimon(7,'typ'))*100:.0f} % / +{(vimon(7,'max')/vimon(7,'typ')-1)*100:.0f} %. Below about "
         f"{V_OFFSET/RSNS:.1f} A it may read zero. It reaches {vimon(i_scp[2],'max'):.2f} V at the highest fast-trip level; the ADC pad still needs the RC and a clamp for a hard short.")
C.append(f"**Hardware low-battery window is wide.** The LM74910 ladder opens between {lo[0]:.2f} and {hi[0]:.2f} V and allows closing between {lo[1]:.2f} and {hi[1]:.2f} V. "
         f"Margin under the 10.5 V design minimum is {V_MIN - hi[0]:.2f} V at the switch pin, before any drop in the battery harness and fuse. Firmware at 11.0 V is the real cut-off.")
C.append("**No battery-proportional UVLO on the LM5123 itself.** I moved that function to the LM74910 for the three reasons in section 10. If the reviewer wants the datasheet divider as well, "
         f"it is {ruv_t/1e3:.1f} k / {ruv_b/1e3:.2f} k for 10.0 / 9.5 V with a real window of {off_lo:.1f} to {on_hi:.1f} V.")
C.append("**Sizing efficiency 90 % is assumed; the estimate is " + f"{eta_est*100:.1f} %" + " at 10.5 V.** No efficiency data exists at 30 V out, in diode emulation, or at 66 W. "
         "The core-loss term is TI's generic fit, not Bourns data. Measure efficiency at 10.5, 12.8 and 14.6 V.")
C.append(f"**Switch-node ringing.** 60 V FETs and the SW pin (60 V abs max) leave {0.8*Q_VDS - VOVP_MAX:.1f} V above the highest overvoltage threshold before the 80 % line. "
         f"Edge times are about {LOSS[V_MIN]['tr']*1e9:.0f} to {LOSS[V_MIN]['tf']*1e9:.0f} ns. Measure SW on the first board; the snubber footprint is there for this.")
C.append("**Parts with no datasheet file in the repo:** the small 100 V and 25 V ceramics. Their ratings in the BOM are requirements, not verified facts. "
         "(Both sense resistors, the VSL_IN clamp, the ADC clamps and the output TVS have files since 2026-11-30: `css2h-2512k-2l00f.md`, `wslp25125l000fea.md`, `ss54.md`, `bat54ht1g.md`, `5.0smdj36a.md`; all PROPOSED.)")
C.append("**Assumed inputs that belong to other blocks:** +3V3_AON at +/-3 %, GPIO VOL under 0.1 V at microamp load, battery source resistance 50 mohm and harness inductance 0.5 uH. "
         "The PRT-005 argument (MCU does not brown out) rests on the last two and on the always-on rail's hold-up, none of which is established here.")
C.append("**The TI calculator was read, not run.** Formulas and stored values were taken from the .xlsx XML; my re-implementation matches its stored example to 0.0001 % on 19 values. "
         "Two of its formulas (UVLO, soft-start time) disagree with the datasheet and were not used.")
for i, c in enumerate(C, 1):
    P(f"{i}. {c}")

C.append(f"**Output TVS D1204 (5.0SMDJ36A) holds the 80 % rule only up to {i80_sw:.1f} A of surge.** Its clamp reaches {D4_VC} V at {D4_IPP} A: {D4_VC/SW_ABS*100:.0f} % of the LM5123 SW pin and of the 60 V FETs "
         f"(under the absolute maximum by {SW_ABS-D4_VC:.1f} V), {D4_VC/VOUT_ABS*100:.0f} % of the VOUT pin, {D4_VC/CC_V*100:.0f} % of the output capacitors (section 13a). No 36 V part does better and a 33 V part would conduct in normal overvoltage. "
         "The surge level the Starlink cable must survive is not defined: a decision is needed (accept the 80 % rule being exceeded for a rare surge, define the surge at or below that current, or add series impedance).")
C.append(f"**Sense-resistor temperature terms are now in the limits.** R1212 +/-{RS_ERR*100:.2f} %, R1201 +/-{RSNS_ERR*100:.1f} % over 25 +/- {DT_R:.0f} C: peak limit {ilim[0]:.2f} / {ilim[1]:.2f} / {ilim[2]:.2f} A (was {ilim_old[0]:.2f} / {ilim_old[1]:.2f} / {ilim_old[2]:.2f}), "
         f"breaker {i_cb[0]:.2f} / {i_cb[1]:.2f} / {i_cb[2]:.2f} A (was {i_cb_old[0]:.2f} / {i_cb_old[1]:.2f} / {i_cb_old[2]:.2f}), fast trip {i_scp[0]:.2f} / {i_scp[1]:.2f} / {i_scp[2]:.2f} A (was {i_scp_old[0]:.2f} / {i_scp_old[1]:.2f} / {i_scp_old[2]:.2f}). "
         f"The 9.2 V current-limit margin is {ilim[0]/pk92:.3f} (was {ilim_old[0]/pk92:.3f}); the breaker maximum is {FUSE_A - i_cb[2]:.2f} A under the 15 A fuse rating (was {FUSE_A - i_cb_old[2]:.2f} A). "
         f"R1201's inductance (under {RSNS_L*1e9:.0f} nH) makes fast edges read high: earlier trips only.")
# ---------------------------------------------------------------- BOM
P("\n## BOM of chosen values (proposal)\n")
P("LCSC numbers appear only where a file in `state/datasheets/` already gives one. \"Rating\" for parts without a datasheet file is the requirement to buy against.\n")
P("| Ref (working name) | Qty | Value | Tolerance | Rating | Package suggestion | Part / LCSC | Height |\n|---|---|---|---|---|---|---|---|")
bom = (
    ("U (boost)", 1, "LM5123-Q1", "", "65 V VOUT, 50 V BIAS abs max", "VQFN-20 3.5 x 3.5", "LM5123QRGRRQ1, C3188675 (DECISIONS.md)", "1.0 mm"),
    ("U (switch)", 1, "LM74910-Q1", "", "70 V abs max", "VQFN-24 4 x 4, pad floating", "LM74910QRGERQ1, C22427891", "1.0 mm"),
    ("L", 1, "6.8 uH", "20 %", "Isat 18 A (table), Irms 11.5 A, DCR 11.5 mohm max", "13.5 x 12.5", "SRP1265A-6R8M, C2041326", "6.5 mm"),
    ("QL, QH", 2, "N-FET 60 V", "", "8.8 mohm max at 4.5 V, QG 9 nC", "SO-8FL 5 x 6", "NTMFS5C670NLT1G, C179626", "1.1 mm"),
    ("Q1, Q2", 2, "N-FET 40 V", "", "1.24 mohm max at 10 V, VGS +/-20 V", "PowerPAK SO-8L", "SQJA36EP-T1_GE3, C2761031", "1.1 mm"),
    ("RS (R1212)", 1, "5 mohm", "1 %, +/-110 ppm/C", "3 W at 70 C, Kelvin from the inner pad edges", "2512 (pads 2.11 x 3.68, gap 3.18)", "WSLP25125L000FEA, C844913 (PROPOSED 2026-11-30)", "0.89 mm"),
    ("RSENSE (R1201)", 1, "2 mohm", "1 %, +/-75 ppm/C", "5 W at a 70 C terminal, Kelvin from the inner pad edges", "2512 (pads 1.80 x 3.40, gap 3.40)", "CSS2H-2512K-2L00F, C2093761 (PROPOSED 2026-11-30)", "1.09 mm"),
    ("COUT ceramic", N_CC_OUT, "4.7 uF", "10 %", "100 V X7S", "1210", "HMK325C7475KN-TE, C697607", "2.1 mm"),
    ("COUT bulk", N_CP_OUT, "15 uF", "20 %", "100 V OS-CON, 40 mohm, 2.35 A rms", "8 x 11.9 can", "100SXV15M, C542593", "12.0 mm"),
    ("COUT HF, CVOUT", 3, "0.1 uF", "10 %", "100 V X7R", "0603", "no datasheet file", ""),
    ("CIN ceramic", N_CC_IN, "4.7 uF", "10 %", "100 V X7S", "1210", "HMK325C7475KN-TE, C697607", "2.1 mm"),
    ("CIN bulk", N_CI, "39 uF", "20 %", "35 V OS-CON, 30 mohm, 2.8 A rms", "8 x 6.9 can", "35SVPF39M, C189474", "7.0 mm"),
    ("D clamp (D1201, VSL_IN to PGND)", 1, "Schottky", "", "40 V, 5 A, IFSM 120 A, VF 0.55 V max at 5 A (needed: >= 40 V, about 40 A / 100 us)", "SMA", "SS54 MDD, C22452 (PROPOSED 2026-11-30)", "2.45 mm"),
    ("D TVS (D1204, SL_OUT to GND at J1201)", 1, "TVS 36 V unidirectional", "VBR 5 %", "5 kW, clamp 58.1 V at 86.1 A", "SMC", "5.0SMDJ36A/TR13 Brightking, C522690 (PROPOSED 2026-11-30)", "2.8 mm"),
    ("RVREFT, RVREFB", 2, fmt(RVT), "0.1 %", "", "0603", "", ""),
    ("CVREF", 1, "470 pF", "5 %", "C0G, 50 V", "0603", "", ""),
    ("RT", 1, fmt(RT), "1 %", "", "0603", "", ""),
    ("RCOMP", 1, fmt(RCOMP), "1 %", "", "0603", "", ""),
    ("CCOMP", 1, cfmt(CCOMP), "10 %", "C0G or X7R, 50 V", "0603", "", ""),
    ("CHF", 1, cfmt(CHF), "5 %", "C0G, 50 V", "0603", "", ""),
    ("CSS", 1, cfmt(CSS), "10 %", "X7R, >= 16 V", "0603", "", ""),
    ("CVCC", 1, "4.7 uF", "10 %", "X7R / X6S, >= 16 V", "0603 or 0805", "", ""),
    ("CBIAS", 1, "1 uF", "10 %", "X7R, 50 V", "0805", "", ""),
    ("CHB", 1, "0.1 uF", "10 %", "X7R, >= 25 V", "0603", "", ""),
    ("RCSN, CCS", 1, "100 ohm, 100 pF", "1 %, 5 %", "C0G 50 V; CSP side 0 ohm", "0603", "", ""),
    ("REN (boost), CEN", 1, f"{fmt(REN_SER)}, 100 pF", "1 %", "series to UVLO/EN; >= 5 k required", "0603", "", ""),
    ("RPD x2", 2, fmt(RPD), "1 %", "SL_SW_EN and SL_BOOST_EN to GND", "0603", "", ""),
    ("RPG top, bottom", 2, f"{fmt(RPG_T)}, {fmt(RPG_B)}", "1 %", "PGOOD from VCC", "0603", "", ""),
    ("Gate resistors", 2, "0 ohm", "", "footprints", "0603", "", ""),
    ("Snubber R, C (DNP)", 2, "2 ohm, 2.2 nF", "", "100 V C; not populated", "1210, 0603", "", ""),
    ("RSET", 1, f"{RSET} ohm", "1 %", "VS to CS+", "0603", "", ""),
    ("RILIM", 1, fmt(RILIM), "1 %", f"breaker {i_cb[1]:.1f} A", "0603", "", ""),
    ("RISCP", 1, fmt(RISCP), "1 %", f"fast trip {i_scp[1]:.1f} A", "0603", "", ""),
    ("RIMON", 1, fmt(RIMON), "1 %", f"{gain*RSNS*1e3:.0f} mV/A", "0603", "", ""),
    ("IMON filter + clamp (R1206, C1208, D1202)", 1, "1 k, 100 nF, Schottky to +3V3_AON", "", "diode 30 V 200 mA", "0603, SOD-323", "BAT54HT1G, C21107 (PROPOSED 2026-11-30)", "1.0 mm"),
    ("VOUT sense clamp (D1203)", 1, "Schottky to +3V3_AON", "", "30 V 200 mA", "SOD-323", "BAT54HT1G, C21107 (PROPOSED 2026-11-30)", "1.0 mm"),
    ("CTMR", 1, cfmt(CTMR), "10 %", "X7R, >= 16 V", "0603", "", ""),
    ("Cdvdt, RG", 1, f"{cfmt(CDVDT)}, {fmt(RG_DVDT)}", "10 %, 1 %", "X7R 50 V", "0603", "", ""),
    ("CCAP", 1, "0.47 uF", "10 %", "X7R, 25 V (CAP to VS)", "0603 or 0805", "", ""),
    ("CVS, CA, COUT pin", 3, "0.1 uF", "10 %", "X7R, 50 V", "0603", "", ""),
    ("R1, R2 (UVLO ladder), CUV", 1, f"{fmt(R1_UV)}, {fmt(R2_UV)}, 0.1 uF", "1 %", "from SW pin", "0603", "", ""),
    ("RFLT", 1, "10 k", "1 %", "FLT to +3V3_AON (p.26)", "0603", "", ""),
    ("R bleed / sense top, bottom", 2, f"{fmt(R_SNS_TOP)}, {fmt(R_SNS_BOT)}", "1 %", "top: 0.25 W, 200 V class", "1206, 0603", "", ""),
)
for row in bom:
    P("| " + " | ".join(str(x) for x in row) + " |")
P("")
P("Tied pins, no parts: LM5123 MODE and SYNC/DITHER/VH/CP to AGND; LM74910 SLEEP to EN, OV to GND, SLEEP_OV open, ISCP through RISCP to the common-drain node, pad RTN on an isolated island.")

out[CHANGES_AT:CHANGES_AT] = [
    "## Changes in this revision (2026-11-30, parts chosen: R1201, R1212, D1201 to D1204)\n",
    f"1. **R1212 = WSLP25125L000FEA (5 mohm).** Value and 1 % tolerance as assumed; component TCR +/-{RS_TCR*1e6:.0f} ppm/C added over 25 +/- {DT_R:.0f} C ({RS_ERR*100:.2f} % in all). "
    f"Cycle-by-cycle limit {ilim[0]:.2f} / {ilim[1]:.2f} / {ilim[2]:.2f} A (was {ilim_old[0]:.2f} / {ilim_old[1]:.2f} / {ilim_old[2]:.2f}). Rating 3 W (the calc asked for 2 W or more): {ilim[2]**2*RS/RS_P*100:.0f} % at the maximum limit. Section 5; slope-compensation worst corner follows.",
    f"2. **R1201 = CSS2H-2512K-2L00F (2 mohm).** Value and 1 % tolerance as assumed; TCR +/-{RSNS_TCR*1e6:.0f} ppm/C added ({RSNS_ERR*100:.1f} % in all). Breaker {i_cb[0]:.2f} / {i_cb[1]:.2f} / {i_cb[2]:.2f} A "
    f"(was {i_cb_old[0]:.2f} / {i_cb_old[1]:.2f} / {i_cb_old[2]:.2f}); fast trip {i_scp[0]:.2f} / {i_scp[1]:.2f} / {i_scp[2]:.2f} A (was {i_scp_old[0]:.2f} / {i_scp_old[1]:.2f} / {i_scp_old[2]:.2f}). "
    f"Rating 5 W at a 70 C terminal; inductance under {RSNS_L*1e9:.0f} nH noted. Section 12; the IMON table uses the same term. No resistor value changes (RILIM, RISCP, RIMON as before).",
    "3. **New section 13a: clamp diodes.** D1201 = SS54 (voltage, surge, forward drop against the -0.3 V / -1 V pin limits, leakage); D1202 / D1203 = BAT54HT1G (leakage error on SL_IMON and SL_VOUT_SENSE, clamp level); "
    f"D1204 = 5.0SMDJ36A (clamp against the LM5123 SW and VOUT pins, the 60 V FETs and the output capacitors, and the surge current that keeps all of them inside 80 %: {i80_sw:.1f} A).",
    "4. CONCERNS: the clamp concern and the \"no datasheet file\" concern are rewritten in place; two added at the end (D1204 surge level; sense-resistor temperature terms). BOM rows carry the parts.",
    "5. Not changed: the switch FETs Q1201 / Q1202 are still SQJA36EP in this calc and in the block file.\n",
]
pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
