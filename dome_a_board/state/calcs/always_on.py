#!/usr/bin/env python3
"""B7 always-on 3.3 V rail: LM5163 fed by a diode-OR of the battery bus and the protected PV node.
Every constant cites its datasheet file and page (state/datasheets/<part>.md carries the same pages;
new parts cite refs/datasheets/<file>.pdf directly). Output: state/calcs/always_on.md

Everything here is a PROPOSAL for Gate 1 (DECISIONS D-008 row "B7 always-on 3.3 V").
Requirements touched: PWR-010, PWR-011, PWR-012, MCU-008 (and PRT-005, REL-010).
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from eseries import nearest, fmt

out = []
P = out.append

# ---------------------------------------------------------------- LM5163 (state/datasheets/lm5163.md)
VIN_ABS, VIN_MIN_OP = 100.0, 6.0      # p.4 (absolute max = recommended max)
VREF = (1.181, 1.200, 1.218)          # p.5  [column confirmed on rendered p.5]
EN_RISE = (1.45, 1.50, 1.55)          # p.5  [rendered p.5]
EN_FALL = (1.35, 1.40, 1.44)          # p.5  [rendered p.5]
SD_RISE_MAX, SD_FALL_MIN = 1.1, 0.45  # p.5  [rendered p.5]
IQ_SLEEP = (10.5e-6, 25e-6)           # p.5 typ, max at VIN 24 V  [rendered p.5]
IQ_SLEEP_12V = 10e-6                  # Figure 5-4 (p.7) [curve]: about 10 uA at 12 V, 14.5 uA at 50 V
IQ_SLEEP_50V = 14.5e-6
IQ_ACTIVE = (600e-6, 880e-6)          # p.5 typ, max  [rendered p.5]
T_SLEEP_ENTRY, T_WAKE = 15e-6, 9e-6   # p.15 (section 6.4.3)
TSS = (1.75e-3, 3.0e-3, 4.75e-3)      # p.6  [rendered p.6]
I_PEAK = (0.63, 0.75, 0.87)           # p.6  [rendered p.6]
I_VALLEY = (0.50, 0.60, 0.72)         # p.6  [rendered p.6]
I_RATED = 0.5                         # p.1, p.4
RDS_HS, RDS_LS = 0.725, 0.33          # p.5 typ
TON_MIN = 50e-9                       # p.12
CBST_ABS = (1.5e-9, 2.5e-9)           # p.4 absolute maximum table
RTH_JA = 43.4                         # p.5
PG_ABS = 14.0                         # p.4
FB_RIPPLE_NOM, FB_RIPPLE_MIN = 20e-3, 12e-3   # p.10, p.19

# ---------------------------------------------------------------- Schottky Nexperia PMEG10010ELR (refs/datasheets/pmeg10010elr.pdf)
D_VR, D_IF, D_IFSM = 100.0, 1.0, 50.0  # p.2
D_VF_100MA = (0.505, 0.565)           # p.5 typ, max at 0.1 A, 25 C (table prints '-' in empty columns)
D_VF_500MA = (0.640, 0.710)           # p.5
D_IR_10V, D_IR_60V = 4e-9, 12e-9      # p.5 typ, 25 C
D_IR_100V_25 = (40e-9, 150e-9)        # p.5 typ, max
D_IR_100V_125 = (70e-6, 500e-6)       # p.5 typ, max
# Figure 5 (p.6) [curve], typical, read from a 170 dpi render: 25 C and 85 C lines
D_IR_CURVE = {(15, 25): 5e-9, (52, 25): 9e-9, (15, 85): 1.2e-6, (52, 85): 2.0e-6}
D_VF_LOW = {1e-4: 0.29, 1e-3: 0.36, 1e-2: 0.43}   # Figure 4 (p.6) [curve], 25 C, +/-30 mV
D_RTH_JA = 220.0                      # p.3
D_TJ_MAX = 175.0                      # p.2
# comparison part: Diodes Inc B1100 (refs/datasheets/b1100.pdf p.2): IR 0.5 mA max at 100 V 25 C, 5 mA at 100 C
B1100_IR = (0.5e-3, 5e-3)

# ---------------------------------------------------------------- TVS Diodes Inc SMBJ58A-13-F (refs/datasheets/smbj_diodes.pdf)
T_VRWM, T_VBR, T_VC, T_IPP, T_IR = 58.0, (64.4, 74.6), 93.6, 6.4, 5e-6   # p.3 table (min and max columns printed)
T_PPK = 600.0                         # p.2
T_TC = 0.001                          # ASSUMED 0.1 %/C breakdown coefficient (Littelfuse's figure, as used in calcs/pv_input.py)
T54_VBR, T54_VC, T54_IPP = (60.0, 69.0), 87.1, 6.9   # p.3, SMBJ54A row, for comparison

# ---------------------------------------------------------------- inductor Bourns SRN6045TA-470M (refs/datasheets/srn6045ta.pdf)
L_NOM, L_TOL, L_DCR, L_IRMS, L_ISAT = 47e-6, 0.20, 0.200, 1.60, 2.00   # p.1 (DCR +/-20 %, Irms 40 C rise, Isat 30 % drop)  [rendered p.1]
L_H_MAX = 4.5                         # p.1 drawing: 4.2 +/- 0.3 mm

# ---------------------------------------------------------------- other parts
CIN_NOM, CIN_BIAS = 2.2e-6, {40: 0.55, 52: 0.45, 58: 0.40, 60: 0.38, 100: 0.20}   # HMK325B7225KN-T, bulk_caps.md A2 [curve], fraction remaining
COUT_NOM, COUT_EFF = 22e-6, 17.5e-6   # GRM32ER71E226KE15L; 17.5 uF each at 5 V bias per tps56837.md (p.20). At 3.3 V it is no lower
RTC_SLEW = (0.1, 1.0)                 # rv-3028-c7.md (p.101): VDD rising slew at initial power-on, V/ms  [rendered p.101]
RTC_VPOR = (0.75, 0.85)               # rv-3028-c7.md (p.98)
RTC_SLEW_GENERAL_MAX = 2.5            # rv-3028-c7.md (p.100): VDDR max, 1.1 to 3.6 V
RTC_I2C_IDD_MAX = 40e-6               # refs/datasheets/txt/rv-3028-c7.txt (p.97): I2C burst at 400 kHz, max
SUP_VIT = (2.955, 3.000, 3.045)       # tps3840.md: DL30, +/-1.5 % (p.6)  [rendered p.6]
SUP_HYS = (0.075, 0.100, 0.125)       # tps3840.md (p.6)  [rendered p.6]
SUP_TD = (0.118, 0.204, 0.289)        # tps3840.md [calc] for CT = 0.33 uF (p.18, p.26)
MCU_V = (3.135, 3.63)                 # rp2350a.md: VREG_AVDD / USB_OTP_VDD min, max (DS p.1341 table in that file)
MCU_I_RUN = 15.5e-3                   # rp2350a.md concern 6 (DS p.1345)
MCU_I_RESET = 355e-6                  # rp2350a.md concern 7 (RUN held low, 1170 uW)

# ---------------------------------------------------------------- system inputs
VBAT = (9.2, 12.8, 14.6)              # SPEC 1.1
PV_STEADY, PV_CLAMP = 52.0, 87.1      # calcs/pv_cold_voc.md; calcs/pv_input.md (5.0SMDJ54CA at full pulse current)
I_LOAD = (0.1e-3, 150e-3)             # sleep; peak ASSUMED until the idle budget exists (task statement)
T_BOARD = 60.0
DERATE_V = 0.8 * VIN_ABS
PV_BULK = 80e-6                       # bulk_caps.md: >= 80 uF effective on the charger input (the protected PV node)
VOUT = 3.3

P("# B7 always-on 3.3 V rail: LM5163 and the battery / solar diode-OR\n")
P("Generated by `state/calcs/always_on.py`. Requirements: PWR-010, PWR-011, PWR-012, MCU-008 (also PRT-005, REL-010). "
  "Status: PROPOSED for Gate 1. Nothing here is approved.\n")
P("Sources: `state/datasheets/lm5163.md`, `tps3840.md`, `rv-3028-c7.md`, `rp2350a.md` / `rp2350b.md`, `bulk_caps.md`, `calcs/pv_input.md` section 5; "
  "new this iteration `refs/datasheets/pmeg10010elr.pdf` (Nexperia PMEG10010ELR), `b1100.pdf` (Diodes Inc B170 to B1100), "
  "`smbj_diodes.pdf` (Diodes Inc SMBJ5.0A to SMBJ200A), `srn6045ta.pdf` (Bourns SRN6045TA), each with page-marked text in `refs/datasheets/txt/`. "
  "Page numbers are in the script comments. [calc] = arithmetic here, [curve] = read by eye from a figure, ASSUMED = not in any repo file.\n")
P("**Electrical-table values whose min/typ/max column was confirmed on a rendered page:** LM5163 p.5 (VREF 1.181 / 1.2 / 1.218 V, enable rising 1.45 / 1.5 / 1.55 V, "
  "enable falling 1.35 / 1.4 / 1.44 V, shutdown 1.1 V max rising and 0.45 V min falling, sleep current 10.5 typ / 25 max uA, active 600 typ / 880 max uA), "
  "p.6 (soft start 1.75 / 3 / 4.75 ms, peak limit 0.63 / 0.75 / 0.87 A, valley 0.5 / 0.6 / 0.72 A); TPS3840 p.6 (threshold accuracy -1.5 / +1.5 %, "
  "hysteresis 75 / 100 / 125 mV, supply current 300 typ / 700 max nA); RV-3028-C7 p.101 (VDDR1 0.1 min / 1 max V/ms); "
  "SRN6045TA-470M p.1 (200 mohm, 1.60 A, 2.00 A). The PMEG10010ELR and SMBJ tables print a dash or a value in every column, so their columns are unambiguous in the text.\n")

# ---------------------------------------------------------------- 1. diode-OR
P("## 1. Diode-OR and input clamp (PWR-011, PWR-012)\n")
P("Circuit (the idea in `calcs/pv_input.md` section 5, kept, with real parts and one value changed):\n")
P("```\nVBAT (battery side of the load disconnect) --|>|-- D_BAT ------------------+---- LM5163 VIN (OR node)\n"
  "protected PV node (charger input) ---------|>|-- D_PV --- R_PV 47 ohm ----+---- C_IN, TVS 58 V to GND, UVLO divider\n```\n")
R_PV = 47.0
R_PV_OLD = 100.0


def clamp(vbr, vc, ipp, r, vpv=PV_CLAMP, vf=0.6):
    """Voltage at the OR node with the PV node held at vpv: worst of the two breakdown corners."""
    res = []
    for b in vbr:
        rd = (vc - b) / ipp
        i = max(0.0, (vpv - vf - b) / (r + rd))
        res.append((b + rd * i, i))
    return res


c58 = clamp(T_VBR, T_VC, T_IPP, R_PV)
c58_old = clamp(T_VBR, T_VC, T_IPP, R_PV_OLD)
c54 = clamp(T54_VBR, T54_VC, T54_IPP, R_PV)
v_cl_25 = max(c[0] for c in c58)
i_tvs_max = max(c[1] for c in c58)
P("**Parts**")
P(f"- **D_BAT, D_PV: Nexperia PMEG10010ELR** (LCSC C179426 `PMEG10010ELRX`, JLC Extended, assembly stock 29,530 on 2026-11-29, about $0.11; AEC version "
  f"C5361358, stock 13,951). 100 V, 1 A, SOD123W, surge {D_IFSM:.0f} A, junction to {D_TJ_MAX:.0f} C (p.1, p.2).")
P(f"- **TVS: Diodes Inc SMBJ58A-13-F**, unidirectional (C135085, stock 31,207). Stand-off {T_VRWM:.0f} V, breakdown {T_VBR[0]} to {T_VBR[1]} V at 1 mA, "
  f"clamp {T_VC} V at {T_IPP} A, leakage {T_IR*1e6:.0f} uA max at stand-off, {T_PPK:.0f} W (p.2, p.3).")
P(f"- **R_PV: {R_PV:.0f} ohm**, 1206 pulse-withstanding thick film (part to be chosen with its pulse curve; see concern 9).\n")
P("**Forward drop** (25 C)")
vf150 = [D_VF_100MA[k] + (D_VF_500MA[k] - D_VF_100MA[k]) * math.log(1.5) / math.log(5) for k in (0, 1)]
P(f"- At 150 mA: {vf150[0]:.2f} V typ, {vf150[1]:.2f} V max [interpolated on a log-current scale between the table rows at 0.1 A "
  f"({D_VF_100MA[0]*1e3:.0f} / {D_VF_100MA[1]*1e3:.0f} mV) and 0.5 A ({D_VF_500MA[0]*1e3:.0f} / {D_VF_500MA[1]*1e3:.0f} mV), p.5]. The diode never sees 150 mA here: "
  f"a 150 mA load is {0.15*VOUT/(0.85*8.6)*1e3:.0f} mA at the regulator input even at the lowest battery voltage.")
P(f"- At the real idle currents [curve, Figure 4, p.6, +/-30 mV]: about {D_VF_LOW[1e-4]:.2f} V at 0.1 mA, {D_VF_LOW[1e-3]:.2f} V at 1 mA, {D_VF_LOW[1e-2]:.2f} V at 10 mA. "
  f"So the battery leg costs about {D_VF_LOW[1e-3]/VBAT[1]*100:.1f} % of the input power at idle.\n")
P("**Reverse leakage** (typical, Figure 5 on p.6 [curve]; the 60 C column is interpolated between the 25 C and 85 C lines on a log scale)\n")


def ir60(v):
    a, b = math.log10(D_IR_CURVE[(v, 25)]), math.log10(D_IR_CURVE[(v, 85)])
    return 10 ** (a + (b - a) * (60 - 25) / (85 - 25))


WC = D_IR_100V_125[1] / D_IR_100V_125[0]
P("| Reverse voltage | 25 C typ | 60 C typ | 85 C typ | 60 C, typ x 7 (the max / typ ratio of the 125 C table row; ASSUMED to hold at 60 C) | When it matters |\n|---|---|---|---|---|---|")
P(f"| 15 V | {D_IR_CURVE[(15,25)]*1e9:.0f} nA | {ir60(15)*1e6:.2f} uA | {D_IR_CURVE[(15,85)]*1e6:.1f} uA | {ir60(15)*WC*1e6:.1f} uA | D_PV at night: battery (through the OR node) leaks back into the dark PV node. **Counts against the 1 mA idle budget** |")
P(f"| 52 V | {D_IR_CURVE[(52,25)]*1e9:.0f} nA | {ir60(52)*1e6:.2f} uA | {D_IR_CURVE[(52,85)]*1e6:.1f} uA | {ir60(52)*WC*1e6:.1f} uA | D_BAT by day: the PV-fed OR node leaks into the battery bus. Harmless (it is counted by the INA228 like any charge) |")
P("")
P(f"- Table anchors (p.5): {D_IR_10V*1e9:.0f} nA typ at 10 V, {D_IR_60V*1e9:.0f} nA typ at 60 V, {D_IR_100V_25[0]*1e9:.0f} typ / {D_IR_100V_25[1]*1e9:.0f} max nA at 100 V, all 25 C; "
  f"{D_IR_100V_125[0]*1e6:.0f} typ / {D_IR_100V_125[1]*1e6:.0f} max uA at 100 V, 125 C. No maximum is given below 100 V or at 60 C.")
P(f"- Why this part and not a generic 100 V Schottky: the Diodes Inc B1100 (C110106, stock 20,099) is specified at {B1100_IR[0]*1e3:.1f} mA max at rated voltage at 25 C and "
  f"{B1100_IR[1]*1e3:.0f} mA at 100 C (`b1100.pdf` p.2), over 3,000 times the PMEG's 150 nA. Its sheet gives no figure at 15 V, so on the night-time path the only bound would be 0.5 mA, half of the idle budget.")
P("- A silicon diode (BAS21 class, 250 V) on the PV leg was considered for even lower leakage; with the PMEG at well under 1 uA it is not needed, and one part number serves both legs.\n")
P("**Worst-case clamp at the LM5163 VIN (PWR-012)**\n")
P(f"The PV node is held at up to {PV_CLAMP} V by the main PV TVS at its full pulse current (`calcs/pv_input.md`). Then R_PV and the small TVS divide: "
  "I = (V_PV - VF - VBR) / (R_PV + Rd), V = VBR + Rd x I, with Rd = (VC - VBR) / IPP from the table [calc]. Both breakdown corners are evaluated.\n")
P("| TVS | R_PV | Corner | TVS current (A) | OR node at 25 C (V) | at 60 C (V) | at 85 C (V) | % of 100 V at 60 C | <= 80 V? |\n|---|---|---|---|---|---|---|---|---|")
for name, cc, r in (("SMBJ58A", c58, R_PV), ("SMBJ58A", c58_old, R_PV_OLD), ("SMBJ54A (comparison)", c54, R_PV)):
    for corner, (v, i) in zip(("VBR min", "VBR max"), cc):
        v60, v85 = v * (1 + T_TC * 35), v * (1 + T_TC * 60)
        P(f"| {name} | {r:.0f} ohm | {corner} | {i:.2f} | {v:.1f} | {v60:.1f} | {v85:.1f} | {v60/VIN_ABS*100:.0f} % | {'yes' if v85 <= DERATE_V else ('yes at 60 C, NO at 85 C' if v60 <= DERATE_V else 'NO')} |")
P("")
v_cl_60, v_cl_85 = v_cl_25 * (1 + T_TC * 35), v_cl_25 * (1 + T_TC * 60)
P(f"- **Worst case with the chosen parts: {v_cl_25:.1f} V at 25 C, {v_cl_60:.1f} V at 60 C, {v_cl_85:.1f} V at 85 C, against 80 V (80 % of the LM5163's 100 V).** "
  f"It passes, by {DERATE_V-v_cl_60:.1f} V at a 60 C board. The margin is set by the TVS's own upper breakdown limit ({T_VBR[1]} V), not by the resistor; "
  "the temperature coefficient is ASSUMED (0.1 %/C).")
P(f"- Without the resistor and small TVS the regulator would see the full {PV_CLAMP} V ({PV_CLAMP/VIN_ABS*100:.0f} %): fail. The stage is needed.")
P(f"- Why 47 ohm instead of the 100 ohm first proposed: the clamp voltage is the same within {abs(max(c[0] for c in c58_old)-v_cl_25):.1f} V, the TVS current is still tiny "
  f"({i_tvs_max:.2f} A against {T_IPP} A rated), and halving the resistor halves the voltage it drops when the solar leg has to start the rail alone at dawn (section 11).")
p_r_pk = max(((PV_CLAMP - 0.6 - b) / (R_PV + (T_VC - b) / T_IPP)) ** 2 * R_PV for b in T_VBR)
P(f"- R_PV pulse load: up to {p_r_pk:.0f} W for the length of the surge (about 1 ms for a 10/1000 us wave, so about {p_r_pk*1.4:.0f} mJ) [calc]; "
  f"continuous load {0.02**2*R_PV*1e3:.0f} mW at 20 mA. TVS pulse power {i_tvs_max*v_cl_25:.0f} W against {T_PPK:.0f} W.")
P(f"- A 54 V stand-off part would clamp about {v_cl_25 - max(c[0] for c in c54):.0f} V lower, but Diodes Inc SMBJ54A-13-F has only 399 in stock (under the 500 floor); other makers' "
  "SMBJ54A are stocked (2,000 to 3,400) with datasheets not read. Stand-off check for the 58 V part: OR node steady maximum is the cold string voltage minus a diode, "
  f"{PV_STEADY-0.3:.1f} V = {(PV_STEADY-0.3)/T_VRWM*100:.0f} % of {T_VRWM:.0f} V; lowest breakdown at -10 C is {T_VBR[0]*(1-T_TC*35):.1f} V.")
P(f"- Diode ratings: D_BAT blocks up to {v_cl_85:.0f} - {VBAT[0]} = {v_cl_85-VBAT[0]:.0f} V in a surge ({(v_cl_85-VBAT[0])/D_VR*100:.0f} % of 100 V) and "
  f"{PV_STEADY-VBAT[0]:.0f} V steady ({(PV_STEADY-VBAT[0])/D_VR*100:.0f} %). D_PV blocks at most the battery voltage, {VBAT[2]} V ({VBAT[2]/D_VR*100:.0f} %), "
  f"or the battery-bus TVS clamp of 26 V. Surge current in D_PV {i_tvs_max:.2f} A against {D_IFSM:.0f} A. All inside 80 %.")
P(f"- TVS leakage: {T_IR*1e6:.0f} uA max is specified at {T_VRWM:.0f} V. At night the node is at about 12.5 V, where the leakage is far lower but is not specified: "
  f"carried in the idle budget as an upper bound of {T_IR*1e6:.0f} uA.\n")

# ---------------------------------------------------------------- 2. frequency
P("## 2. Switching frequency and RON\n")
FSW_T = 300e3
RRON = nearest(VOUT * 2500 / (FSW_T / 1e3) * 1e3, 96)
FSW = VOUT * 2500 / (RRON / 1e3) * 1e3


def ton(vin):
    return RRON / 1e3 / (vin * 2.5) * 1e-6


P(f"- RRON (kohm) = VOUT x 2500 / fSW (kHz) (p.12). 300 kHz (TI's example frequency) gives {VOUT*2500/300:.1f} k: **RRON = {fmt(RRON)} 1 %, {FSW/1e3:.0f} kHz**. "
  "RRON right at the pin, under 20 pF of stray capacitance, no test point (p.25).")
P("- On-time tON (us) = RRON (kohm) / (2.5 x VIN) (Equation 11, p.12):\n")
P("| VIN at the regulator (V) | Where | tON (ns) | Duty (%) |\n|---|---|---|---|")
for v, w in ((7.0, "UVLO turn-off"), (8.6, "9.2 V battery less the diode"), (12.4, "12.8 V battery less the diode"), (36.0, "PV at Vmp"),
             (PV_STEADY, "cold open-circuit PV"), (DERATE_V, "clamp limit")):
    P(f"| {v:.1f} | {w} | {ton(v)*1e9:.0f} | {VOUT/v*100:.1f} |")
P("")
P(f"- Shortest on-time {ton(DERATE_V)*1e9:.0f} ns at 80 V: {ton(DERATE_V)/TON_MIN:.1f} x the 50 ns minimum (p.12) and above the 100 ns point below which the "
  "back-up current-limit comparator takes over (p.13). 500 kHz would fall under 100 ns at the clamp; 300 kHz is kept.\n")

# ---------------------------------------------------------------- 3. inductor
P("## 3. Inductor\n")


def dil(vin, L=L_NOM):
    return VOUT / (FSW * L) * (1 - VOUT / vin)


P("Equations 18 to 20 (p.18): ripple = VOUT / (fSW x L) x (1 - VOUT / VIN), chosen at 30 to 50 % of the 0.5 A rating; saturation current \"well above the current limit\".\n")
P("| VIN (V) | Ripple p-p, 47 uH (A) | % of 0.5 A | Ripple, L -20 % (A) | Peak at 150 mA, L -20 % (A) |\n|---|---|---|---|---|")
for v in (8.6, 12.4, 36.0, PV_STEADY, DERATE_V):
    P(f"| {v:.1f} | {dil(v):.3f} | {dil(v)/I_RATED*100:.0f} | {dil(v, L_NOM*0.8):.3f} | {I_LOAD[1] + dil(v, L_NOM*0.8)/2:.2f} |")
P("")
P(f"- **Part: Bourns SRN6045TA-470M** (LCSC C5151734, JLC Extended, assembly stock 3,931 on 2026-11-29, about $0.36). 47 uH +/-20 %, DCR {L_DCR*1e3:.0f} mohm +/-20 %, "
  f"Irms {L_IRMS:.2f} A (40 C rise), Isat {L_ISAT:.2f} A (30 % inductance drop), both typ; 6.0 x 6.0 mm, {L_H_MAX:.1f} mm max high; -55 to +125 C including self-heating; "
  "AEC-Q200; ferrite core, semi-shielded (p.1).")
P(f"- Saturation: the highest current the IC allows is its peak limit, {I_PEAK[2]} A maximum (p.6) = {I_PEAK[2]/L_ISAT*100:.0f} % of {L_ISAT:.1f} A. "
  f"Normal peak at a 150 mA load is {I_LOAD[1] + dil(DERATE_V, L_NOM*0.8)/2:.2f} A ({(I_LOAD[1] + dil(DERATE_V, L_NOM*0.8)/2)/L_ISAT*100:.0f} %). "
  f"RMS {I_LOAD[1]:.2f} A against {L_IRMS} A. Copper loss at 150 mA: {I_LOAD[1]**2*L_DCR*1.2*1e3:.0f} mW.")
P(f"- Loads below about {dil(12.4)/2*1e3:.0f} mA run discontinuous / pulse-skipping (half the ripple), which is where this rail lives.")
P("- Semi-shielded: keep it away from the INA228 shunt traces and the RTC crystal; a fully shielded moulded 47 uH part is the alternative if the layout review asks (none read; Bourns SRN8040TA-470M, C3224219, stock 1,216, is the same semi-shielded family one size up).\n")

# ---------------------------------------------------------------- 4. feedback
P("## 4. Feedback divider and output accuracy\n")
RFB1, RFB2 = 357e3, 204e3
gain = 1 + RFB1 / RFB2
rpar = RFB1 * RFB2 / (RFB1 + RFB2)
i_fb = VOUT / (RFB1 + RFB2)


def vo(vref, tol):
    return vref * (1 + RFB1 * (1 + tol) / (RFB2 * (1 - tol)))


P(f"- Equation 10 (p.12): RFB2 = 1.2 / (VOUT - 1.2) x RFB1; RFB1 between 100 k and 1 M. **RFB1 = {fmt(RFB1)}, RFB2 = {fmt(RFB2)}, 0.1 %** (both E96 values): "
  f"1.2 x (1 + 357 / 204) = {1.2*gain:.3f} V. Divider current {i_fb*1e6:.1f} uA, a permanent load on the 3.3 V rail. "
  "A 1 M top resistor would save 3.8 uA at the output (about 1.3 uA at the battery) at the price of a node three times more sensitive to leakage under the coating: not taken.")
P("- The comparator regulates the **valley** of the FB ripple at VREF, so the injected ripple (section 5) lifts the average output by about half its amplitude times the divider gain (p.19).\n")
P("| Case | VREF (V) | Divider only (V) | With ripple-injection offset (V) |\n|---|---|---|---|")
acc_rows = []
for nm, vr, tol in (("minimum (0.1 % resistors)", VREF[0], -0.001), ("typical", VREF[1], 0.0), ("maximum (0.1 % resistors)", VREF[2], 0.001),
                    ("minimum (1 % resistors)", VREF[0], -0.01), ("maximum (1 % resistors)", VREF[2], 0.01)):
    acc_rows.append((nm, vr, vo(vr, tol)))
# ---------------------------------------------------------------- 5 (computed before printing section 4's table)
CA = 3.3e-9
VIN_NOM = 12.4
ra_lim = (VIN_NOM - VOUT) * ton(VIN_NOM) / FB_RIPPLE_NOM / CA
RA = [v for v in (nearest(ra_lim, 96), nearest(ra_lim * 0.977, 96)) if v <= ra_lim][0]


def fbr(vin):
    return (vin - VOUT) * ton(vin) / (RA * CA)


rip = {v: fbr(v) for v in (7.0, 8.6, 12.4, 36.0, PV_STEADY, DERATE_V)}
off_lo, off_typ, off_hi = rip[7.0] / 2 * gain, rip[12.4] / 2 * gain, rip[DERATE_V] / 2 * gain
for nm, vr, v in acc_rows:
    o = off_lo if "min" in nm else (off_hi if "max" in nm else off_typ)
    P(f"| {nm} | {vr} | {v:.3f} | {v + o:.3f} |")
P("")
v_rail_min = acc_rows[0][2]            # divider only: no credit taken for the injection offset at the low end
v_rail_max = acc_rows[2][2] + off_hi
P(f"- **Rail DC range with 0.1 % resistors: {v_rail_min:.2f} to {v_rail_max:.2f} V** (ripple and load transients not included). RP2350 VREG_AVDD / USB_OTP_VDD need "
  f"{MCU_V[0]} to {MCU_V[1]} V (`rp2350a.md`): {v_rail_min-MCU_V[0]:.2f} V of margin below, {MCU_V[1]-v_rail_max:.2f} V above. "
  f"With 1 % resistors the low end is {acc_rows[3][2]:.2f} V: use 0.1 %. The low end takes no credit for the injection offset.")
P(f"- Supervisor TPS3840DL30 (`tps3840.md`): releases at {SUP_VIT[2]+SUP_HYS[2]:.3f} V at the latest, {v_rail_min-(SUP_VIT[2]+SUP_HYS[2]):.2f} V under the rail minimum, so it can never "
  f"hold the MCU in reset on a healthy rail; it trips at {SUP_VIT[0]} to {SUP_VIT[2]} V, leaving at least {v_rail_min-SUP_VIT[2]:.2f} V for ripple and load steps.\n")

P("## 5. Ripple-injection network (Type 3)\n")
ca_min = 10 / (FSW * rpar)
CB = 100e-12
cb_min = 75e-6 / (3 * RFB1)
P("Constant-on-time control needs FB ripple in phase with the inductor current: 20 mV recommended, 12 mV minimum at minimum input (p.10, p.19). With ceramic output "
  "capacitors that is the Type 3 network: RA from SW to a node, CA from that node to VOUT, CB from the node to FB (Table 6-1, p.11). The datasheet has no 3.3 V example; "
  "the values below come from its Equations 24 to 26 (p.19, p.20).\n")
P(f"- Equation 24: CA >= 10 / (fSW x (RFB1 || RFB2)) = 10 / ({FSW/1e3:.0f} kHz x {rpar/1e3:.1f} k) = {ca_min*1e12:.0f} pF. **CA = 3.3 nF** (TI's value), "
  f"{CA/ca_min:.0f} x the minimum. C0G or X7R, 50 V (it sees almost no DC: both ends sit at VOUT on average).")
P(f"- Equation 25: RA x CA <= (VIN(nom) - VOUT) x tON(nom) / 20 mV. With VIN(nom) = {VIN_NOM} V (12.8 V battery less the diode): "
  f"({VIN_NOM} - 3.3) x {ton(VIN_NOM)*1e9:.0f} ns / 20 mV = {ra_lim*CA*1e6:.0f} us, so RA <= {ra_lim/1e3:.0f} k. **RA = {fmt(RA)} 1 %** "
  "(inside the 100 k to 1 M range the datasheet asks for).")
P(f"- Equation 26: CB >= settling time / (3 x RFB1) = 75 us / (3 x 357 k) = {cb_min*1e12:.0f} pF (75 us is TI's own figure). **CB = 100 pF C0G** (the datasheet asks for C0G / NP0).")
P("- Resulting FB ripple = (VIN - VOUT) x tON / (RA x CA) [calc from Equation 25]:\n")
P("| VIN (V) | FB ripple (mV p-p) | Against | Output offset = ripple / 2 x divider gain (mV) |\n|---|---|---|---|")
for v, r in rip.items():
    tag = "12 mV minimum" if v <= 8.6 else ("20 mV target" if v == 12.4 else "-")
    P(f"| {v:.1f} | {r*1e3:.1f} | {tag} | {r/2*gain*1e3:.0f} |")
P("")
P(f"- **Margins:** {rip[7.0]*1e3:.1f} mV at the 7.0 V turn-off point and {rip[8.6]*1e3:.1f} mV at the lowest battery voltage, against the 12 mV floor "
  f"({(rip[7.0]/FB_RIPPLE_MIN-1)*100:.0f} % and {(rip[8.6]/FB_RIPPLE_MIN-1)*100:.0f} % over). The ripple can never exceed {VOUT*0+RRON/1e3/2.5*1e-6/(RA*CA)*1e3:.1f} mV "
  "however high the input goes, because on-time falls as input rises.")
P("- **Datasheet inconsistency to know about:** TI's own 12 V example (RA 226 k, CA 3.3 nF, 48 V in) gives 40 mV by Equation 25, while the text says the values "
  "\"provide a 20-mV ripple\" (p.19). So either the equation or the example is off by two. The values here follow the equation (the conservative reading: if the equation "
  "overstates, real ripple is 10 mV at nominal and under the 12 mV floor at low input). **The first board must be checked on a scope** for the burst pattern the datasheet "
  f"warns of (p.11); the fix is then a smaller RA ({fmt(nearest(RA/2, 96))} doubles the ripple and adds about {off_typ*1e3:.0f} mV to the output). Run TI's LM5163 quickstart calculator before the schematic.")
P("- RA sees the full switch-node swing (up to the clamp voltage): use an 0805 or larger and check its working-voltage rating (not in the repo).\n")

# ---------------------------------------------------------------- 6. bootstrap
P("## 6. Bootstrap capacitor\n")
P(f"- **2.2 nF, 50 V, between BST and SW, nothing else** (p.3). The value is in the absolute-maximum table: {CBST_ABS[0]*1e9} nF minimum, {CBST_ABS[1]*1e9} nF maximum (p.4); "
  "more \"stresses the internal VCC regulator and damages the device\" (p.12).")
P(f"- Tolerance check [calc]: a +/-10 % X7R part is {2.2*0.9:.2f} to {2.2*1.1:.2f} nF at 25 C and as low as {2.2*0.9*0.85:.2f} nF with the X7R temperature band (-15 %), inside "
  f"the window with {2.2*0.9*0.85-1.5:.2f} nF and {2.5-2.2*1.1:.2f} nF to spare. **Specify +/-5 % or better** (X7R as the datasheet names, or C0G), and mark the BOM line "
  "\"do not substitute\": a habitual 100 nF here destroys the part.\n")

# ---------------------------------------------------------------- 7. UVLO
P("## 7. EN / UVLO divider: the rail comes up by itself (MCU-008, PWR-011)\n")
RUV1 = 2 * 499e3
RUV2 = nearest(RUV1 / (7.5 / EN_RISE[1] - 1), 96)
k = 1 + RUV1 / RUV2
on = [EN_RISE[0] * (1 + RUV1 * 0.99 / (RUV2 * 1.01)), EN_RISE[1] * k, EN_RISE[2] * (1 + RUV1 * 1.01 / (RUV2 * 0.99))]
off = [EN_FALL[0] * (1 + RUV1 * 0.99 / (RUV2 * 1.01)), EN_FALL[1] * k, EN_FALL[2] * (1 + RUV1 * 1.01 / (RUV2 * 0.99))]
P("This block is the one thing that must be ON with a blank MCU: it powers the MCU. EN/UVLO has no stated internal pull (`lm5163.md` section 6), so it is never left open and "
  "never MCU-driven. Equations 13 and 14 (p.14): VIN(on) = 1.5 V x (1 + RUV1 / RUV2), VIN(off) = 1.4 V x (1 + RUV1 / RUV2).\n")
P(f"- **RUV1 = 2 x 499 k in series ({fmt(RUV1)}), RUV2 = {fmt(RUV2)}, 1 %.** The datasheet suggests RUV1 \"in the range of 1 Mohm\" (p.14); two resistors in series halve the voltage "
  "across each and the effect of a leakage path.")
P("| Threshold at the OR node | Min (V) | Typ (V) | Max (V) |\n|---|---|---|---|")
P(f"| Turn-on (rising) | {on[0]:.2f} | {on[1]:.2f} | {on[2]:.2f} |\n| Turn-off (falling) | {off[0]:.2f} | {off[1]:.2f} | {off[2]:.2f} |")
P("")
vin_bat_min = VBAT[0] - vf150[1]
P(f"- Why about 7.5 V: it must be below the lowest battery voltage seen at the regulator, {VBAT[0]} V - {vf150[1]:.2f} V = {vin_bat_min:.2f} V "
  f"(turn-on maximum {on[2]:.2f} V: {vin_bat_min-on[2]:.2f} V clear), and the turn-off minimum ({off[0]:.2f} V) must stay above the regulator's 6 V minimum input "
  f"({off[0]-VIN_MIN_OP:.2f} V clear). A lower threshold also rides through deeper battery-bus dips.")
P(f"- Hysteresis is only the ratio 1.5 / 1.4: {on[1]-off[1]:.2f} V typ at the node, and with the threshold limits as printed (rising minimum {EN_RISE[0]} V, falling maximum "
  f"{EN_FALL[2]} V) it could be as little as {(EN_RISE[0]-EN_FALL[2])*k*1e3:.0f} mV. See section 11.")
i_uv_bat = (VBAT[1] - D_VF_LOW[1e-4]) / (RUV1 + RUV2)
P(f"- **Divider current: {i_uv_bat*1e6:.1f} uA from the battery at 12.8 V** ({(VBAT[2]-0.3)/(RUV1+RUV2)*1e6:.1f} uA at 14.6 V); "
  f"{PV_STEADY/(RUV1+RUV2)*1e6:.0f} uA from the panel at {PV_STEADY:.0f} V. It is {i_uv_bat/1e-3*100:.1f} % of the 1 mA idle budget.")
P(f"- Pin voltage at the 80 V clamp: {DERATE_V/k:.1f} V (pin rated 100 V, p.4). Each 499 k sees {DERATE_V*(499e3/(RUV1+RUV2)):.0f} V in a surge, {PV_STEADY*(499e3/(RUV1+RUV2)):.0f} V steady: 0805 parts.\n")

# ---------------------------------------------------------------- 8. capacitors
P("## 8. Input and output capacitors\n")
N_CIN = 3
P(f"**Input: {N_CIN} x 2.2 uF 100 V X7R 1210 (Taiyo Yuden HMK325B7225KN-T, C92775, stock 29,654) at pins 2 and 1.** The datasheet asks for 2.2 uF or more of X7R / X7S "
  "and lists two 2.2 uF 100 V parts (p.19, Table 7-1 p.17).")
P("| OR node voltage | Fraction of capacitance left [curve, `bulk_caps.md` A2] | Effective, 3 parts (uF) |\n|---|---|---|")
for v in (40, 52, 60):
    P(f"| {v} V | {CIN_BIAS[v]*100:.0f} % | {N_CIN*CIN_NOM*CIN_BIAS[v]*1e6:.1f} |")
P("")
d124 = VOUT / 12.4
P(f"- Three parts keep the effective value at or above 2.2 uF up to about 60 V (two would give {2*CIN_NOM*CIN_BIAS[52]*1e6:.1f} uF at 52 V). The curve has no point at 12 V; nominal "
  f"{N_CIN*CIN_NOM*1e6:.1f} uF is the upper bound there.")
P(f"- Rating: 100 V against {v_cl_85:.0f} V worst clamp ({v_cl_85:.0f} %). Ceramic 50 % rule: {PV_STEADY:.0f} V steady is 52 %, two points over, the same exception already logged for "
  "the charger input capacitors (`bulk_caps.md` concern 4). On battery alone it is 15 %. TI's \"twice the maximum input voltage\" (p.19) is met for the steady 52 V only by this same 4 % shortfall.")
P(f"- Input ripple at 150 mA, 12.4 V (Equation 22, p.19): {I_LOAD[1]*d124*(1-d124)/(FSW*N_CIN*CIN_NOM*0.9)*1e3:.0f} mV p-p. Not a constraint.")
P("- These capacitors also sit across the small TVS and behind R_PV, which damps the input (the datasheet's concern about long input leads, p.24, applies to the battery leg only).\n")
q_p = {}
for v in (12.4, PV_STEADY, DERATE_V):
    ipk = (v - VOUT) * ton(v) / L_NOM
    tf = ipk * L_NOM / VOUT
    q_p[v] = (ipk, 0.5 * ipk * (ton(v) + tf), ton(v) + tf)
cout_min = dil(DERATE_V) / (8 * FSW * 0.005 * VOUT)
P(f"**Output: 1 x 22 uF 25 V X7R 1210 (Murata GRM32ER71E226KE15L, C21397, stock 83,929) at the inductor**, plus the rail's distributed decoupling.")
P(f"- Equation 21 (p.18) for 0.5 % ripple in continuous mode: >= {cout_min*1e6:.1f} uF. TI fits 22 uF for a 3.1 uF requirement (p.18).")
P(f"- Effective value: no bias curve for this part is in the repo; TI's TPS56837 sheet states {COUT_EFF*1e6:.1f} uF each at 5 V bias (`tps56837.md`, p.20). At 3.3 V it is no lower. Voltage use 13 % of 25 V.")
P("- Light-load (pulse-skip) ripple [calc]: each pulse delivers charge Q = 1/2 x Ipk x (tON + fall time), Ipk = (VIN - VOUT) x tON / L:\n")
P("| VIN (V) | Peak (A) | Charge per pulse (uC) | Ripple on 17.5 uF (mV p-p) | Pulses per second at 0.1 mA / 1 mA load |\n|---|---|---|---|---|")
for v, (ipk, q, tp) in q_p.items():
    P(f"| {v:.1f} | {ipk:.3f} | {q*1e6:.3f} | {q/COUT_EFF*1e3:.0f} | {(1e-4+i_fb)/q:.0f} / {(1e-3+i_fb)/q:.0f} |")
P("")
P(f"- About {q_p[12.4][1]/COUT_EFF*1e3:.0f} to {q_p[DERATE_V][1]/COUT_EFF*1e3:.0f} mV p-p in sleep, if the part issues single pulses (the datasheet does not say how many pulses a burst has; "
  f"its 12 V example shows 20 mV-class no-load ripple, Figure 7-14, p.23). Against the supervisor that leaves {v_rail_min-SUP_VIT[2]:.2f} V. If the ADC reference needs less, add a second 22 uF.")
P("- Keep the total rail capacitance (this part plus all decoupling) under about 47 uF nominal: every extra microfarad lengthens nothing (soft start is fixed) but raises the start-up current (section 11).\n")

# ---------------------------------------------------------------- 9. soft start vs RTC
P("## 9. Soft start against the RTC's supply-ramp limit\n")
slew = [VOUT / t / 1e3 for t in (TSS[2], TSS[1], TSS[0])]
P(f"- LM5163 soft start is internal and fixed: {TSS[0]*1e3} / {TSS[1]*1e3:.0f} / {TSS[2]*1e3} ms (p.6). The 3.3 V rail therefore rises at "
  f"**{slew[0]:.2f} / {slew[1]:.2f} / {slew[2]:.2f} V/ms** (slowest / typical / fastest) [calc].")
P(f"- RV-3028-C7: VDD rising slew at initial power-on must be **{RTC_SLEW[0]} to {RTC_SLEW[1]:.0f} V/ms** (VDDR1, p.101). "
  f"**The typical and the fast soft start are over the 1 V/ms maximum.** (The general limit for later ramps, 2.5 V/ms, p.100, is met.)")
R_RTC, C_RTC = 1000.0, 4.7e-6
tau = R_RTC * C_RTC


def rc_ramp(tss):
    dt, v, t, vin = 1e-6, 0.0, 0.0, 0.0
    smax, s_por = 0.0, []
    while t < 0.06:
        vin = min(VOUT, VOUT * t / tss)
        dv = (vin - v) / tau * dt
        s = dv / dt / 1e3
        smax = max(smax, s)
        if RTC_VPOR[0] <= v <= RTC_VPOR[1]:
            s_por.append(s)
        v += dv
        t += dt
    return smax, min(s_por), max(s_por)


P(f"- **Fix (a requirement on block B9): feed the RTC's VDD pin through {R_RTC/1e3:.0f} k with {C_RTC*1e6:.1f} uF to ground at the pin** "
  f"(time constant {tau*1e3:.1f} ms), plus its 100 nF. Simulated against the three soft-start corners [calc, 1 us steps]:\n")
P("| Soft start | Rail slew (V/ms) | RTC VDD slew while crossing VPOR 0.75 to 0.85 V (V/ms) | Highest RTC VDD slew anywhere (V/ms) | Inside 0.1 to 1? |\n|---|---|---|---|---|")
for nm, t in (("fastest 1.75 ms", TSS[0]), ("typical 3 ms", TSS[1]), ("slowest 4.75 ms", TSS[2])):
    smax, a, b = rc_ramp(t)
    P(f"| {nm} | {VOUT/t/1e3:.2f} | {a:.2f} to {b:.2f} | {smax:.2f} | {'yes' if smax <= RTC_SLEW[1] and a >= RTC_SLEW[0] else 'NO'} |")
P("")
P(f"- The RC tail is exponential, so the slew falls under 0.1 V/ms once the RTC pin is within {RTC_SLEW[0]*tau*1e3:.2f} V of the rail (above about {VOUT-RTC_SLEW[0]*tau*1e3:.2f} V). "
  "The manual draws VDDR1 at the VPOR crossing (figure on p.101) and does not say over what voltage span it applies: a question for Micro Crystal if this must be airtight.")
P(f"- Cost of the resistor: {RTC_I2C_IDD_MAX*R_RTC*1e3:.0f} mV drop at the 40 uA maximum I2C burst current (p.97), nothing at the 45 nA timekeeping current.")
P("- Side effect to settle in B9: during the first milliseconds the I2C pull-ups (on the rail) are up to about 2.7 V above the RTC's lagging VDD, beyond its \"VDD + 0.3 V\" "
  "input limit (`rv-3028-c7.md` section 3); the pull-up resistors limit the current to a fraction of a milliamp. See concern 5.\n")

# ---------------------------------------------------------------- 10. idle current
P("## 10. Input current from the battery at 12.8 V (PWR-010)\n")
P("The datasheet has **no efficiency data for a 3.3 V output, none for a 12 V input and none below 1 mA** (`lm5163.md` concern 1). What it does give: sleep current, "
  "active current, the 15 us sleep-entry and 9 us wake-up times (p.15), and switch resistances. The estimate below is built from those and is **an estimate, not evidence**.\n")
P("Model per switching pulse at light load [calc]: energy delivered = 3.3 V x Q; input charge for the power stage = that energy / (stage efficiency x VIN); "
  "plus the active current flowing while the part is awake for the pulse.\n")
vin_b = VBAT[1] - D_VF_LOW[1e-3]
ipk = (vin_b - VOUT) * ton(vin_b) / L_NOM
tfall = ipk * L_NOM / VOUT
qp = 0.5 * ipk * (ton(vin_b) + tfall)
e_out = VOUT * qp
e_cond = ipk ** 2 / 3 * ((RDS_HS + L_DCR) * ton(vin_b) + (RDS_LS + L_DCR) * tfall)
ETA_STAGE = (0.90, 0.80)               # ASSUMED typ / pessimistic: conduction is calculated, switching and gate-drive losses are not in the datasheet
t_awake = (ton(vin_b) + tfall + T_SLEEP_ENTRY, ton(vin_b) + tfall + T_SLEEP_ENTRY + T_WAKE)
q_in = [e_out / (ETA_STAGE[i] * vin_b) + IQ_ACTIVE[i] * t_awake[i] for i in (0, 1)]
eta_eff = [e_out / (q * vin_b) for q in q_in]
P(f"- At VIN = {vin_b:.2f} V: peak {ipk*1e3:.0f} mA, charge to the output {qp*1e6:.3f} uC, energy {e_out*1e6:.2f} uJ per pulse. Conduction loss from the typ switch and inductor "
  f"resistances: {e_cond*1e9:.0f} nJ ({e_cond/e_out*100:.1f} %).")
P(f"- Stage efficiency **ASSUMED {ETA_STAGE[0]*100:.0f} % (typical) / {ETA_STAGE[1]*100:.0f} % (pessimistic)** to cover switching and gate-drive loss, which the datasheet does not give.")
P(f"- Awake time per pulse {t_awake[0]*1e6:.0f} to {t_awake[1]*1e6:.0f} us at {IQ_ACTIVE[0]*1e6:.0f} uA typ / {IQ_ACTIVE[1]*1e6:.0f} uA max: {IQ_ACTIVE[0]*t_awake[0]*1e9:.0f} to "
  f"{IQ_ACTIVE[1]*t_awake[1]*1e9:.0f} nC, against {e_out/(ETA_STAGE[0]*vin_b)*1e9:.0f} nC for the power stage. This overhead is why a COT part's light-load efficiency flattens.")
P(f"- Resulting conversion efficiency (excluding sleep current): **{eta_eff[0]*100:.0f} % typical, {eta_eff[1]*100:.0f} % pessimistic**. Cross-check: the datasheet's 12 V-output curve "
  "reads 78 % at 1 mA and 83 % at 10 mA from 15 V (`lm5163.md` section 5), the same range.\n")
fixed_typ = IQ_SLEEP_12V + i_uv_bat + ir60(15) + 0.1e-6
fixed_max = IQ_SLEEP[1] + (VBAT[1]) / (RUV1 + RUV2) + ir60(15) * WC + T_IR
P("| 3.3 V load | Battery current, typical (uA) | Battery current, pessimistic (uA) | Share of the 1 mA budget (typ) |\n|---|---|---|---|")
est = {}
for il in (0.1e-3, 0.3e-3, 1e-3, 10e-3):
    t = fixed_typ + (il + i_fb) * VOUT / (eta_eff[0] * vin_b)
    w = fixed_max + (il + i_fb) * VOUT / (eta_eff[1] * vin_b)
    est[il] = (t, w)
    P(f"| {il*1e3:g} mA | {t*1e6:.0f} | {w*1e6:.0f} | {t/1e-3*100:.0f} % |")
P("")
P(f"- Fixed part, typical: sleep current {IQ_SLEEP_12V*1e6:.0f} uA (Figure 5-4, p.7 [curve]) + UVLO divider {i_uv_bat*1e6:.1f} uA + D_PV leakage {ir60(15)*1e6:.2f} uA at 60 C + TVS (taken as 0.1 uA) "
  f"= {fixed_typ*1e6:.0f} uA. Pessimistic: sleep current {IQ_SLEEP[1]*1e6:.0f} uA (table maximum, at 24 V) + divider + diode leakage x 7 + TVS at its {T_IR*1e6:.0f} uA limit = {fixed_max*1e6:.0f} uA.")
P(f"- The feedback divider's {i_fb*1e6:.1f} uA is included as a load on the output.")
slope = VOUT / (eta_eff[0] * vin_b)
P(f"- **Rule of thumb from this: every 1 mA drawn from the 3.3 V rail costs about {slope:.2f} mA at the battery, on top of about {fixed_typ*1e6:.0f} uA fixed.** "
  f"For the whole board to idle under 1 mA, everything on the 3.3 V rail together must stay under roughly {(1e-3-fixed_typ)/slope*1e3:.1f} mA (typical) or "
  f"{(1e-3-fixed_max)/(VOUT/(eta_eff[1]*vin_b))*1e3:.1f} mA (pessimistic), before any other battery-side leakage is counted.")
P("- **What is estimate and what needs the bench:** datasheet-backed: sleep current, active current, wake timings, thresholds. Estimated: stage efficiency, awake time per pulse, "
  "single-pulse operation, leakage at 60 C. **PWR-010 cannot be marked passing from this file.** Measure battery current at 12.8 V with 0.1, 0.3, 1 and 10 mA loads on the first board, "
  "at 25 C and hot, and replace this table.\n")

# ---------------------------------------------------------------- 11. dawn
P("## 11. Dead battery at dawn: PV rises slowly from 0 V\n")
c_rail = 22e-6 + 10e-6                # 22 uF + ASSUMED 10 uF of distributed decoupling
i_ss_out = [c_rail * VOUT / t for t in (TSS[1], TSS[0])]
i_ss_in = [i * VOUT / (0.8 * on[1]) for i in i_ss_out]
i_reset_in = MCU_I_RESET * VOUT / (0.75 * on[1]) + IQ_SLEEP_12V + on[1] / (RUV1 + RUV2)
i_run_in = MCU_I_RUN * VOUT / (0.75 * off[1]) + on[1] / (RUV1 + RUV2)
P("The battery leg is at 0 V (BMS open), so only D_PV and R_PV feed the OR node.\n")
P(f"1. **Below turn-on.** The regulator is in shutdown or standby; the node follows the PV voltage less about 0.3 V. Load on the panel: the UVLO divider "
  f"({7.0/(RUV1+RUV2)*1e6:.0f} uA) plus shutdown current (3 typ / 15 max uA, p.5). EN/UVLO between 1.1 and 1.5 V is standby (bias on, not switching, p.14).")
P(f"2. **Turn-on at {on[1]:.2f} V ({on[0]:.2f} to {on[2]:.2f} V) at the node**, i.e. about {on[1]+0.3:.1f} V at the PV node. Soft start then charges the rail capacitance "
  f"(22 uF + about 10 uF of decoupling, ASSUMED): {i_ss_out[0]*1e3:.0f} mA typ, {i_ss_out[1]*1e3:.0f} mA with the fastest soft start, which peaks at "
  f"{i_ss_in[0]*1e3:.0f} to {i_ss_in[1]*1e3:.0f} mA at the input at the end of the 2 to 3 ms ramp (80 % efficiency ASSUMED).")
P(f"3. **Hiccup risk, stated plainly.** That peak current drops {i_ss_in[0]*R_PV:.2f} to {i_ss_in[1]*R_PV:.2f} V across R_PV (it would be {i_ss_in[0]*R_PV_OLD:.2f} to {i_ss_in[1]*R_PV_OLD:.2f} V "
  f"with 100 ohm), against a turn-off threshold only {on[1]-off[1]:.2f} V typ below turn-on. The 3 x 2.2 uF at the node hold {N_CIN*CIN_NOM*1e6:.1f} uF x {on[1]-off[1]:.2f} V = "
  f"{N_CIN*CIN_NOM*(on[1]-off[1])*1e6:.1f} uC, the soft start needs about {0.5*i_ss_in[0]*TSS[1]*1e6:.0f} uC. **So the first start attempts near the threshold will drop out and retry** "
  f"until the PV node is about {off[1]+0.3+i_ss_in[1]*R_PV:.1f} V or more. The PV node itself is stiff over milliseconds (>= {PV_BULK*1e6:.0f} uF of charger input capacitance, "
  "`bulk_caps.md`). Each retry starts into the partly charged output (monotonic pre-biased start, p.9), so the attempts ratchet up rather than repeat.")
P(f"4. **Rail up, MCU held in reset.** Load about {MCU_I_RESET*1e6:.0f} uA at 3.3 V (RUN low, `rp2350a.md` concern 7), about {i_reset_in*1e6:.0f} uA at the input: any dawn light holds this.")
P(f"5. **Supervisor.** TPS3840DL30 releases RUN {SUP_TD[0]*1e3:.0f} / {SUP_TD[1]*1e3:.0f} / {SUP_TD[2]*1e3:.0f} ms (0.33 uF on CT) after the rail passes "
  f"{SUP_VIT[0]+SUP_HYS[0]:.2f} to {SUP_VIT[2]+SUP_HYS[2]:.2f} V. Below its own 1.5 V minimum supply the output is only weakly defined (`tps3840.md` concerns 3, 4); "
  "RUN's pull-up is the same rail, so RUN cannot be high while the rail is low.")
P(f"6. **MCU boots: about {MCU_I_RUN*1e3:.1f} mA at 3.3 V** (`rp2350a.md`), i.e. about {i_run_in*1e3:.1f} mA from a {off[1]:.0f} V node (75 % ASSUMED), dropping {i_run_in*R_PV:.2f} V in R_PV. "
  f"If the panel cannot yet supply that ({i_run_in*off[1]*1e3:.0f} mW; a string with 6 A short-circuit current reaches {i_run_in*1e3:.0f} mA at roughly "
  f"{i_run_in/6*100:.1f} % of full sun, ASSUMED proportional), the PV node sags, the regulator drops out at {off[1]:.2f} V, the rail collapses, the supervisor resets the MCU at "
  f"{SUP_VIT[0]} to {SUP_VIT[2]} V, the load vanishes, the node recovers, and the cycle repeats about every {SUP_TD[1]*1e3+50:.0f} ms. "
  "**This boot-brown-out loop is expected for some minutes at first light and is harmless only if firmware makes it so**: no flash or RTC-EEPROM writes and no load enables "
  "until the MCU has seen stable input voltage for some seconds.")
P("7. **The charger does not compete at this stage**: its input-regulation floor is about 15 V (`calcs/charger_bq25756.md` section 4), so below that the always-on rail has the panel to itself.")
P(f"8. **RTC.** Each restart is a new rail ramp; with the RC of section 9 the RTC pin sees {tau*1e3:.1f} ms-filtered ramps. If its VDD falls below VPOR between attempts each "
  "one is a fresh power-on reset (PORF set); with a backup cell and switchover enabled it rides through. Firmware must treat PORF as \"time invalid\".")
P(f"9. **Battery-bus dips with a live battery (PRT-005).** D_BAT blocks back-discharge, so in a bus dip the rail runs from the node capacitors: "
  f"{N_CIN*CIN_NOM*1e6:.1f} uF from 12.4 V down to the {off[1]:.1f} V turn-off is at most {N_CIN*CIN_NOM*(12.4-off[1])*1e6:.0f} uC (nominal capacitance), i.e. "
  f"{N_CIN*CIN_NOM*(12.4-off[1])/(MCU_I_RUN*VOUT/(0.75*10))*1e3:.0f} ms with the MCU running, "
  f"{N_CIN*CIN_NOM*(12.4-off[1])/est[1e-4][0]:.1f} s asleep [calc]. A shorted output must be cut by its switch within that time, or the MCU resets (it restarts by itself).\n")

# ---------------------------------------------------------------- 12. thermal / derating
P("## 12. Thermal and derating summary\n")
p_ic = I_LOAD[1] * VOUT * (1 / 0.75 - 1)
P("| Part | Stress | Rating | Use | Result |\n|---|---|---|---|---|")
P(f"| LM5163 VIN | {v_cl_60:.1f} V clamp at 60 C; {PV_STEADY:.0f} V steady | 100 V | {v_cl_60:.0f} % / {PV_STEADY:.0f} % | pass (<= 80 %), {DERATE_V-v_cl_60:.1f} V margin |")
P(f"| LM5163 load | 150 mA peak (ASSUMED) | 0.5 A | 30 % | pass |")
P(f"| LM5163 junction | {p_ic*1e3:.0f} mW at 150 mA and 75 % (ASSUMED), 43.4 C/W | 150 C | {T_BOARD + p_ic*RTH_JA:.0f} C from a 60 C board | pass |")
P(f"| PMEG10010ELR | {(v_cl_85-VBAT[0]):.0f} V surge, 67 mA, {0.067*vf150[1]*1e3:.0f} mW | 100 V, 1 A, 175 C | {(v_cl_85-VBAT[0]):.0f} %, 7 %, {T_BOARD+0.067*vf150[1]*D_RTH_JA:.0f} C | pass |")
P(f"| SMBJ58A | {i_tvs_max*v_cl_25:.0f} W pulse; {PV_STEADY-0.3:.1f} V steady | 600 W; 58 V stand-off | {i_tvs_max*v_cl_25/T_PPK*100:.0f} %; {(PV_STEADY-0.3)/T_VRWM*100:.0f} % | pass |")
P(f"| SRN6045TA-470M | {I_PEAK[2]} A worst peak; 0.15 A RMS | 2.0 A sat; 1.6 A | {I_PEAK[2]/L_ISAT*100:.0f} %; 9 % | pass |")
P(f"| C_IN 100 V X7R | {PV_STEADY:.0f} V steady, {v_cl_85:.0f} V surge | 100 V (ceramic rule 50 %) | 52 % steady | 2 points over the ceramic rule (logged exception) |")
P(f"| C_OUT 25 V X7R | {v_rail_max:.2f} V | 25 V | 14 % | pass |")
P(f"| PGOOD pull-up to 3.3 V | 3.4 V | 14 V | 24 % | pass |")
P("")

# ---------------------------------------------------------------- concerns
P("## CONCERNS\n")
C = []
C.append(f"**Idle current is an estimate (PWR-010 stays open).** Typical {est[1e-4][0]*1e6:.0f} / {est[3e-4][0]*1e6:.0f} / {est[1e-3][0]*1e6:.0f} / {est[1e-2][0]*1e6:.0f} uA from the battery "
         f"for 0.1 / 0.3 / 1 / 10 mA loads (pessimistic {est[1e-4][1]*1e6:.0f} / {est[3e-4][1]*1e6:.0f} / {est[1e-3][1]*1e6:.0f} / {est[1e-2][1]*1e6:.0f} uA). The datasheet has no 3.3 V, "
         f"no 12 V-input and no sub-1 mA efficiency data; stage efficiency ({ETA_STAGE[0]*100:.0f} %) is ASSUMED. Each 1 mA on the 3.3 V rail costs about {slope:.2f} mA at the battery. Bench measurement required.")
C.append(f"**Clamp margin is thin: {v_cl_60:.1f} V at 60 C, {v_cl_85:.1f} V at 85 C, limit 80 V.** It is set by the SMBJ58A's {T_VBR[1]} V maximum breakdown and an ASSUMED 0.1 %/C coefficient. "
         f"A 54 V part would give about {max(c[0] for c in c54)*(1+T_TC*35):.0f} V but the one with a read datasheet has 399 in stock. The main PV TVS figure ({PV_CLAMP} V) is itself for an undefined surge (`pv_input.md` open item 1).")
C.append(f"**Ripple network is derived, not copied.** No 3.3 V example exists and TI's 12 V example disagrees with its own Equation 25 by a factor of two. Chosen RA {fmt(RA)} / CA 3.3 nF / CB 100 pF give "
         f"{rip[7.0]*1e3:.1f} to {rip[DERATE_V]*1e3:.1f} mV by the equation; if the example is the truth it is half that and under the 12 mV floor at low input. Scope check on the first board; fallback RA {fmt(nearest(RA/2, 96))}.")
C.append(f"**Expected hiccup at dawn with a dead battery.** UVLO hysteresis is {on[1]-off[1]:.2f} V typ (possibly {(EN_RISE[0]-EN_FALL[2])*k*1e3:.0f} mV at the printed limits); soft-start current drops "
         f"{i_ss_in[0]*R_PV:.2f} to {i_ss_in[1]*R_PV:.2f} V in R_PV and MCU boot needs about {i_run_in*1e3:.1f} mA. The rail will start, drop and retry (about every {SUP_TD[1]*1e3+50:.0f} ms once the supervisor is involved) "
         "until the panel can hold the MCU. Safe only with firmware that does nothing irreversible in the first seconds. Needs a slow-ramp, current-limited bench test.")
C.append(f"**RTC ramp limit is broken by the bare rail.** Rail slew {slew[0]:.2f} to {slew[2]:.2f} V/ms against the RV-3028's 0.1 to 1 V/ms at power-on. Needs 1 k + 4.7 uF on the RTC VDD pin (B9), "
         "which in turn puts the I2C pins up to about 2.7 V above the RTC's VDD for a few milliseconds (limit VDD + 0.3 V, current limited by the pull-ups). Unresolved detail for B9.")
C.append(f"**Output accuracy {v_rail_min:.2f} to {v_rail_max:.2f} V** (VREF +/-1.6 %, 0.1 % resistors, +{off_lo*1e3:.0f} to +{off_hi*1e3:.0f} mV from ripple injection). "
         f"Inside the RP2350's {MCU_V[0]} to {MCU_V[1]} V; pulse-skip ripple of about {q_p[12.4][1]/COUT_EFF*1e3:.0f} to {q_p[DERATE_V][1]/COUT_EFF*1e3:.0f} mV p-p rides on it (estimate). 1 % resistors are not acceptable ({acc_rows[3][2]:.2f} V low end).")
C.append("**Bootstrap capacitor is an absolute-maximum item**: 2.2 nF, window 1.5 to 2.5 nF. Specify +/-5 % and lock the BOM line; a +/-10 % X7R part has only "
         f"{2.2*0.9*0.85-1.5:.2f} nF of margin at the cold/hot end.")
C.append(f"**High-impedance nodes in a humid box**: FB ({rpar/1e3:.0f} k), RA ({fmt(RA)}), UVLO divider (1 M), RON (20 pF limit). 1 uA of surface leakage moves the UVLO point by about "
         f"{1e-6*RUV1*RUV2/(RUV1+RUV2)*k:.1f} V and the output by about {1e-6*rpar*gain*1e3:.0f} mV. All must be inside the conformal coat, away from the 52 V pin 2, with no test points on FB, RON or EN/UVLO.")
C.append(f"**R_PV pulse rating not verified.** {p_r_pk:.0f} W for about 1 ms in a full surge; no resistor datasheet is in the repo. Choose a pulse-rated 1206 (or 2010) part and read its single-pulse curve before the schematic.")
C.append(f"**Leakage figures are typical curves.** D_PV night leakage {ir60(15)*1e6:.2f} uA at 60 C (curve), taken as {ir60(15)*WC*1e6:.1f} uA worst; TVS bounded at {T_IR*1e6:.0f} uA; "
         "no maximum exists below 100 V for the Schottky. Small against 1 mA either way, but unproven.")
C.append(f"**The solar leg alone cannot feed heavy loads at low PV voltage**: R_PV drops {0.067*R_PV:.1f} V at the 67 mA a 150 mA load needs from an 8.6 V source. With the battery present this never matters; "
         "with the battery dead the firmware must keep the 3.3 V load small until the PV node is well above 15 V.")
C.append("**150 mA peak load is ASSUMED** (no idle/peak budget exists yet). The design has room to 0.5 A, so only the dawn and hold-up numbers move if it grows.")
C.append("**Semi-shielded ferrite inductor** (hard saturation, some stray field). Margin to saturation is large (44 % of Isat at the IC's maximum limit); placement relative to the shunt and crystal needs care.")
C.append(f"**Hold-up in a battery-bus dip is short with the MCU awake** (about {N_CIN*CIN_NOM*(12.4-off[1])/(MCU_I_RUN*VOUT/(0.75*10))*1e3:.0f} ms from {N_CIN*CIN_NOM*1e6:.1f} uF). PRT-005 for the other blocks depends on their switches clearing a short faster than that, or on accepting an MCU reset.")
for i, c in enumerate(C, 1):
    P(f"{i}. {c}")
P("")

# ---------------------------------------------------------------- BOM
P("## BOM of chosen values (B7)\n")
P("| Ref (working name) | Value | Part / rating | LCSC, stock 2026-11-29 | Note |\n|---|---|---|---|---|")
bom = [
    ("U (buck)", "LM5163DDAR", "100 V, 0.5 A, SO PowerPAD-8", "C2873264, 5,097 (2026-11-28)", "pad to GND; pin 1 is the ground"),
    ("D_BAT, D_PV", "PMEG10010ELR", "100 V 1 A Schottky, SOD123W", "C179426, 29,530", "low-leakage type; do not substitute a generic SS110 / B1100"),
    ("R_PV", f"{R_PV:.0f} ohm", "1206 pulse-withstanding, 1 %", "to choose", "between D_PV and the OR node; concern 9"),
    ("TVS (OR node)", "SMBJ58A-13-F", "58 V unidirectional, 600 W, SMB", "C135085, 31,207", "cathode to the OR node"),
    ("C in", "3 x 2.2 uF", "100 V X7R 1210 HMK325B7225KN-T", "C92775, 29,654", "at pins 2 / 1"),
    ("R RON", fmt(RRON), "1 %, 0402", "generic", f"{FSW/1e3:.0f} kHz"),
    ("L", "47 uH", "Bourns SRN6045TA-470M, 2.0 A sat, 200 mohm, 4.5 mm", "C5151734, 3,931", ""),
    ("C boot", "2.2 nF", "50 V, +/-5 %, X7R or C0G, 0402", "to choose", "ABS MAX 1.5 to 2.5 nF: do not substitute"),
    ("RFB1 / RFB2", f"{fmt(RFB1)} / {fmt(RFB2)}", "0.1 %, 0603", "generic", f"{1.2*gain:.3f} V before the injection offset"),
    ("RA", fmt(RA), "1 %, 0805", "generic", "SW to the ripple node"),
    ("CA", "3.3 nF", "50 V C0G or X7R, 0402 / 0603", "generic", "ripple node to VOUT"),
    ("CB", "100 pF", "50 V C0G, 0402", "generic", "ripple node to FB"),
    ("RUV1", "2 x 499 k", "1 %, 0805", "generic", "OR node to EN/UVLO"),
    ("RUV2", fmt(RUV2), "1 %, 0603", "generic", f"on {on[1]:.2f} V, off {off[1]:.2f} V"),
    ("C out", "22 uF", "25 V X7R 1210 GRM32ER71E226KE15L", "C21397, 83,929", "second footprint optional"),
    ("R PGOOD", "100 k", "1 %", "generic", "to +3V3_AON, test point (optional use)"),
    ("B9 addition", "1 k + 4.7 uF", "at the RV-3028 VDD pin", "generic", "section 9"),
    ("B8 supervisor", "TPS3840DL30DBVR + 0.33 uF on CT", "", "C2862542, 2,085 (2026-11-28)", "per `tps3840.md`"),
]
for r in bom:
    P("| " + " | ".join(r) + " |")
P("")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
