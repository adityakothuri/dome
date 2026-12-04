#!/usr/bin/env python3
"""B1 charger (BQ25756) resistor programming. Every constant cites state/datasheets/bq25756.md
(which carries the datasheet page). Output: state/calcs/charger_bq25756.md

Design choices made here are PROPOSALS for Gate 1 (DECISIONS D-009), not approved values.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from eseries import nearest, fmt

out = []
P = out.append

# ---------------------------------------------------------------- datasheet constants
VFB_NOM, VFB_MIN_CODE, VFB_MAX_CODE = 1.536, 1.504, 1.566   # 5.1 (p.8, p.39): POR code, lowest, highest
VFB_ACC = 0.005                                             # 5.1 (p.8): +/-0.5% for TJ 0..85 C
R_FBG = 33.0                                                # 5.1 (p.8, p.61): FBG switch, typ (55 max)
RTOP = 249e3                                                # 5.1 (p.60): TI's choice
K_ICHG = (48.0, 50.0, 52.0)                                 # 5.2 (p.8): A*kohm with 5 mohm RBAT_SNS
K_ILIM_2M = (48.0, 50.0, 52.0)                              # 5.4 (p.9): A*kohm with 2 mohm RAC_SNS
RAC_SNS = 5e-3                                              # 5.4 (p.59, p.62): TI's solar reference value
VREF_ACUV = (1.095, 1.100, 1.106)                           # 5.5 (p.8)
VREF_ACOV = (1.184, 1.200, 1.206)                           # 5.5 (p.8)
VACUV_DPM = (1.198, 1.210, 1.222)                           # 5.5 (p.10): input-regulation level at the ACUV pin
VAC_INT_OV_MIN = 72.0                                       # 5.5 (p.8)
RAC1 = 1000e3                                               # 5.5 (p.60): TI's choice
VT1, VT5 = 0.7325, 0.34375                                  # 5.7 (p.10, p.11): cold / hot suspend, fraction of REGN
VT2, VT3 = 0.6825, 0.4475                                   # 5.7: cool / warm JEITA points
RFSW, FSW = 133e3, 250e3                                    # 5.10 Table 6-2 (p.22)
FSW_TOL = (212e3, 288e3)                                    # 5.10 (p.12)
L_RANGE, L_OVER_DCR = (2.2e-6, 15e-6), (0.05, 1.26)         # 8.3 (p.7, p.61): uH and uH/mohm

# ---------------------------------------------------------------- system inputs
V_HOLD, V_ABSORB = 13.5, 14.2      # SPEC 1.5: hold about 13.5 V; charge to 14.2 to 14.4 V
I_ONE_PACK = 3.0                   # proposal; A pack is PR-CU-R567 since D-018: 1.32 A standard, 3.3 A max charge; wings LF-H: 2.25 / 3.45 A
PACKS = {"A": dict(name="A, PR-CU-R567", ah=6.6, std=1.32, mx=3.3), "W": dict(name="wing, LF-H1P6S4R2WRH-V1", ah=57.6 / 12.8, std=2.25, mx=3.45)}   # D-018 (vendor pages); wing Ah = 57.6 Wh / 12.8 V [calc]
I_CEILING = 8.0                    # SPEC 1.5 / PWR-003
PV_ISC, PV_FUSE = 6.0, 10.0        # D-004 (old repo connectors.md:121); SPEC B2
VOC_COLD = 52.0                    # calcs/pv_cold_voc.md
VBAT_RANGE = (9.2, 14.6)
# D-043 (3 Dec 2026, owner instruction): two 100 W '12 V' panels in PARALLEL. Owner's figures, ASSUMED (no panel datasheet):
VOC_COLD_PAR = 25.82               # V, calcs/pv_cold_voc.md (23 V panel at -10 C)
VMP_PAR, ISC_PAR = 18.0, 12.0      # V, A: about 18 V Vmp, about 12 A Isc for the pair
VMP_HOT_PAR = (14.0, 15.8)         # V, hot Vmp range, pv_config.md section 1 (coefficient and cell temperature ASSUMED)
TVS_VRWM_PAR = 33.0                # V, D201 5.0SMDJ33CA stand-off (5.0smdj_brightking p.3; calcs/pv_input.md section 2)
I_CEIL_TOP = 7.80                  # A, D-044: the 7.50 A firmware total ceiling at the top of tolerance (charge_sense.md section 4; was 3.18 A, D-039)
VMP_SER, IMP_SER, ISC_SER = 36.0, 5.5, 6.0   # D-045: series string, owner's round figures, ASSUMED (pv_config.md section 0)
ETA_BUCK_A, ETA_BOOST_A = 0.93, 0.90   # ASSUMED charger efficiency at 3 A (thermal.md has 95.2 / 93.5 % at 18 V, 8 A; nothing for boost)
NTC_R25, NTC_B = 10e3, 3380.0      # old BOM "10 k B3380 NTC on a lead" (dome_cad/bom/bom.json:1626). ASSUMED part.
T_COLD, T_HOT = 0.0, 45.0          # SPEC 1.5: no charge below 0 C or above 45 C

P("# B1 charger (BQ25756) programming resistors\n")
P("Constants are from `state/datasheets/bq25756.md` (section and datasheet page in the script comments). "
  "Choices marked PROPOSAL go to Gate 1.\n")
P("## Changes in this revision (2026-12-03, D-045: panels back in SERIES)\n")
P("1. **Owner, 3 Dec 2026: the panels are wired in SERIES** (they hang in trees with a long 10 AWG run to the box). Section 4b is the netlist again (R108 63.4 k, R109 24.3 k + R161 300 R, 0.1 %); 4c (parallel) is history. Section 3 and section 6 re-run for the series string (36 V Vmp, 52 V cold Voc, 6 A Isc, ASSUMED) at the D-044 ceiling (7.50 A, top 7.80 A). Cable: `calcs/pv_cable.md`.\n")
P("## Earlier revision (2026-12-03, D-044: per-pack charge sense)\n")
P("1. **Section 2:** the D-039 3.00 A total rule is SUPERSEDED. Each pack charge path now has a 5 mohm shunt read by a PAC1954 (U502); the Pi holds every pack at its own limit by measurement and may raise ICHG_REG to **7.50 A** (top 7.80 A, under the 8.03 A rows every part is already checked at). Safe total with no measurement 2.80 A. Numbers: `calcs/charge_sense.md`. "
  "2. **Pack identities (owner, 3 Dec 2026):** A1 / A2 are LF-H1P6S4R2WRH-V1 (2.25 A standard / 3.45 A maximum), the docks are PR-CU-R567 (1.32 / 3.3 A). Section 7 was written with the names the other way round; its tables are kept as history and its conclusion (the 2.2 A pin is under both maxima even with all of it in one pack) holds either way. Nothing else changed.\n")
P("## Earlier revision (2026-12-03, D-043: panels in parallel)\n")
P("1. **Section 4c (new): ACUV / ACOV for the parallel array, now the netlist values** (R108 66.5 k, R109 45.3 k, R161 removed); 4b is history. Section 3: input limit kept, checked against the 3.00 A ceiling. Section 6: inductor table re-run for 10.9 to 29.7 V. Nothing else changed.\n")
P("## Earlier revision (2026-11-30, D-018)\n")
P("1. **New section 7:** three no-firmware defaults for the ICHG resistor (about 3.0 A, 2.2 A, 1.3 A) against pack A alone, A + one wing and all three packs, with the PV power at each and a recommendation. "
  "No value in sections 1 to 6 is changed and the intent block is not touched.")
P("2. Section 2 text already carries the D-018 pack limits (previous revision). The 9.2 V row of the section 6 ripple table is the old pack's cut-off; with the 8 V cut-off the same row gives a lower peak than the worst row, "
  "so the inductor requirement stands (`low_voltage.md` section 2).\n")

# ---------------------------------------------------------------- 1. charge voltage
P("## 1. Charge voltage: FB divider with an MCU-switched leg (PWR-002, PWR-017)\n")
P("Problem (F-10): the VFB_REG register only spans 1.504 to 1.566 V (3.96%), so 14.2 to 14.4 V and a 13.5 V hold "
  "cannot both be reached by register. PROPOSAL: the fixed divider gives the **13.5 V hold** at the POR code, so a blank "
  "or hung MCU can never overcharge; the MCU turns on a small N-FET that adds a resistor in parallel with RBOT to raise "
  "the target to the 14.2 V absorb level, then trims with VFB_REG.\n")
P("Formula (datasheet eq. 10): RBOT = RTOP x VFB / (VBAT - VFB) - RFBG, so VBAT = VFB x (1 + RTOP / (RBOT + RFBG)).\n")


def vbat(vfb, rbot):
    return vfb * (1 + RTOP / (rbot + R_FBG))


rbot_hold_ideal = RTOP * VFB_NOM / (V_HOLD - VFB_NOM) - R_FBG
rbot_hold = nearest(rbot_hold_ideal, 192)
rbot_abs_ideal = RTOP * VFB_NOM / (V_ABSORB - VFB_NOM) - R_FBG
rsw_ideal = 1 / (1 / rbot_abs_ideal - 1 / rbot_hold)
rsw = nearest(rsw_ideal, 96)
rbot_abs = 1 / (1 / rbot_hold + 1 / rsw)
P("| Item | Ideal | Chosen | Result |\n|---|---|---|---|")
P(f"| RTOP | | {fmt(RTOP)} 0.1% | TI's value |")
P(f"| RBOT (always fitted) | {fmt(rbot_hold_ideal)} | {fmt(rbot_hold)} 0.1% | hold = {vbat(VFB_NOM, rbot_hold):.3f} V at POR code |")
P(f"| RSW (in parallel when the MCU FET is on) | {fmt(rsw_ideal)} | {fmt(rsw)} 1% | absorb = {vbat(VFB_NOM, rbot_abs):.3f} V at POR code |")
P("")
P("| State | VFB_REG code | Target (V) | Worst case, +/-0.5% VFB and +/-0.1% resistors (V) |\n|---|---|---|---|")
for name, rb in (("hold (FET off, default)", rbot_hold), ("absorb (FET on)", rbot_abs)):
    for code, v in (("min 1.504", VFB_MIN_CODE), ("POR 1.536", VFB_NOM), ("max 1.566", VFB_MAX_CODE)):
        nom = vbat(v, rb)
        lo = (v * (1 - VFB_ACC)) * (1 + RTOP * 0.999 / (rb * 1.001 + R_FBG))
        hi = (v * (1 + VFB_ACC)) * (1 + RTOP * 1.001 / (rb * 0.999 + 0))   # RFBG best case 0
        P(f"| {name} | {code} | {nom:.3f} | {lo:.3f} to {hi:.3f} |")
top = vbat(VFB_MAX_CODE * (1 + VFB_ACC), rbot_abs * 0.999) 
P("")
P(f"- Absorb range by register with the FET on: {vbat(VFB_MIN_CODE, rbot_abs):.2f} to {vbat(VFB_MAX_CODE, rbot_abs):.2f} V, "
  "which covers the SPEC's 14.2 to 14.4 V.")
P(f"- Highest voltage any register value can command: about {top:.2f} V. The B pack's CC/CV limit is 14.6 V (SPEC 1.1): "
  f"{'inside' if top <= 14.6 else 'OVER'} it. Firmware must still cap VFB_REG.")
P("- PWR-002 asks for +/-0.5%: the IC alone is +/-0.5% (0 to 85 C junction), so the total with 0.1% resistors is about "
  "+/-0.7%. The requirement cannot be met as worded by any divider; flagged for Gate 1 (it can be trimmed per board "
  "with VFB_REG in 2 mV steps = 0.13%).")
P("- The FET's leakage when off pulls the hold voltage up slightly; with a 2N7002-class part (leakage to be taken from "
  "its datasheet) this is far below 0.1%. The FET gate has a pull-down (MCU-008).\n")

# ---------------------------------------------------------------- 2. charge current
P("## 2. Charge current ceiling: ICHG pin (PWR-003, F-09)\n")
P("Formula (eq. 4): ICHG_MAX = KICHG / RICHG, KICHG = 48 / 50 / 52 A x kohm with the required 5 mohm RBAT_SNS. "
  "The pin also sets precharge (20%) and termination (10%) maxima.\n")
P("**D-044 (3 Dec 2026, owner instruction 'i need these to just charge properly'): the 3.00 A total of D-039 below is SUPERSEDED.** Each of the four charge paths has its own 5 mohm shunt (R317, R337, R423, R453) read by U502 (PAC1954, 0x10). The Pi holds each path reading at or under 3.00 A (A packs) / 2.85 A (docks), i.e. at most 89.7 % / 89.1 % of 3.45 / 3.3 A worst case over a 2.44 % + 20 mA accuracy budget, and raises ICHG_REG up to **7.50 A** total (top 7.50 x 1.03 x 1.01 = 7.80 A, under the 8.03 A at which every charger, FET and copper row is already checked). Safe total whenever the loop cannot measure: ICHG_REG 2.80 A (top 2.97 A = 86 % / 90 % of the A / dock maximum). Loop, load steps and the hung-Pi case: `calcs/charge_sense.md` sections 4, 5.\n")
P("**History, D-039 (final fixes, critic 2026-12-04 H2): the firmware ceiling is 3.00 A total, not 8 A.** With the packs on file one pack can take the whole output (`two_pack_a.md` 3.2), so ICHG_REG <= 3000 mA (top 3.18 A) and EN_ICHG_PIN cleared only after it is written; the 2.2 A pin ceiling below is safe on its own. The 8 A figures in this file are the charger's capability and the bound for a firmware that breaks the rule, not an allowed state.\n")
P("**V7 (3 Dec 2026, critic 2026-12-03 M1 / M5; DECISIONS D-033):** the netlist value is **R114 = 22.6 k** (pack_isolation_a3.md revision 2, "
  "the about-2.2 A option of section 7), and the GPIO-switched second resistor (Q106, R115, R116) is REMOVED. The 8 A ceiling of PWR-003 is reached only by "
  "the Pi writing the ICHG register with EN_ICHG_PIN = 0 (owner exception on the charger ceiling); there is no hardware 8 A ceiling any more. "
  "This section was 16.5 k / 3.03 A until V7 (git history).\n")
r1 = 22.6e3
P("| State | Resistor | Ceiling min / typ / max (A), IC tolerance and 1% resistor |\n|---|---|---|")
P(f"| no firmware (the only hardware state), RICHG = R114 | {fmt(r1)} | {K_ICHG[0]/(r1*1.01)*1e3:.2f} / {K_ICHG[1]/r1*1e3:.3f} / {K_ICHG[2]/(r1*0.99)*1e3:.2f} |")
r8 = nearest(K_ICHG[1] / I_CEILING * 1e3, 96)
P(f"| for reference, SPEC as written, single {fmt(r8)} (not fitted) | {fmt(r8)} | {K_ICHG[0]/(r8*1.01)*1e3:.2f} / {K_ICHG[1]/r8*1e3:.2f} / {K_ICHG[2]/(r8*0.99)*1e3:.2f} |")
P("")
P(f"- No-firmware ceiling worst case {K_ICHG[2]/(r1*0.99)*1e3:.2f} A, all of it in one pack: {K_ICHG[2]/(r1*0.99)*1e3/3.45:.0%} of an A pack's 3.45 A maximum (LF-H, owner 3 Dec 2026) and {K_ICHG[2]/(r1*0.99)*1e3/3.3:.0%} of a dock's 3.3 A (PR-CU-R567): inside both (D-044 check). A charger watchdog expiry returns ICHG_REG to 20 A and EN_ICHG_PIN to 1 (bq25756.md p.39, p.44), so a hung Pi falls back to this pin ceiling within 40 s (p.42); the docks are cut by the Pi watchdog and the EN pull-downs. "
  "KICHG at 22.6 k is NOT VERIFIED: TI tests it at 10 k, 5 k and 3.33 k only (bq25756.md 5.2, p.8): bench step (EVM). "
  f"LF-H: {PACKS['W']['std']:g} A standard, {PACKS['W']['mx']:g} A maximum (D-018 vendor pages, records; the PACKS table of section 7, where it is still called the wing pack).")
P(f"- RBAT_SNS dissipation at 8 A: {8**2*5e-3:.2f} W; at the over-current comparator's 24 A minimum trip it is {24**2*5e-3:.1f} W briefly. "
  "A 2512 1 W part is at 32% at 8 A (rule is 50% for sense parts, SNS-005 style).")
P("- 22.6 k is inside RICHG's recommended range, 0 to 100 kohm (p.7).\n")

# ---------------------------------------------------------------- D-043 divider (used in sections 3 and 4c)
R2_PAR, R3_PAR = 66.5e3, 45.3e3    # 0.1 %, B01_charger.yaml R108 / R109 (D-043)
S_PAR = RAC1 + R2_PAR + R3_PAR
FLOOR_MIN = VACUV_DPM[0] * S_PAR / (R2_PAR + R3_PAR) * (1 - 0.002)
I_IN_FLOOR = I_CEIL_TOP * VBAT_RANGE[1] / (FLOOR_MIN * ETA_BOOST_A)

# ---------------------------------------------------------------- 3. input current limit
P("## 3. Input current limit: ILIM_HIZ pin (PWR-014)\n")
k = [x * 2e-3 / RAC_SNS for x in K_ILIM_2M]
P(f"With RAC_SNS = 5 mohm, KILIM scales to {k[0]:.1f} / {k[1]:.1f} / {k[2]:.1f} A x kohm (datasheet p.29). ILIM = KILIM / RILIM.\n")
i_target = 7.0
rl = nearest(k[1] / i_target * 1e3, 96)
lim = (k[0] / (rl * 1.01) * 1e3, k[1] / rl * 1e3, k[2] / (rl * 0.99) * 1e3)
P(f"Target about {i_target:.0f} A, at or below 80% of the {PV_FUSE:.0f} A PV fuse ({0.8*PV_FUSE:.0f} A) and of the PV header's derated 8 A.\n")
P(f"- RILIM = {fmt(rl)} 1% gives {lim[0]:.2f} / {lim[1]:.2f} / {lim[2]:.2f} A. "
  f"Max {lim[2]:.2f} A vs 8 A: {'OK' if lim[2] <= 8 else 'OVER'}.")
i_in_vmp = I_CEIL_TOP * VBAT_RANGE[1] / (VMP_SER * ETA_BUCK_A)
P(f"- **D-045, series string (Isc about {ISC_SER:.0f} A, ASSUMED):** min {lim[0]:.2f} A is above the string's Isc, so the limit never fights MPPT: {'OK' if lim[0] >= ISC_SER else 'LIMITS THE PANEL'}. "
  f"At the D-044 ceiling (7.50 A, top {I_CEIL_TOP} A) the input needs {i_in_vmp:.2f} A at the {VMP_SER:.0f} V Vmp into 14.6 V (buck, {ETA_BUCK_A:.0%} ASSUMED) [calc]: the sun, not the limit, is what binds. "
  "The limit can bind only near the input-regulation floor of section 4b (15 V, a half-shaded string), where the string cannot give more than its Isc anyway. Window for the rule check: the string Isc 6.0 to 8.0 A (restored). Kept at 2.87 k (agent's pick).")
P(f"- RAC_SNS dissipation at {lim[2]:.1f} A: {lim[2]**2*RAC_SNS:.2f} W.")
P("- Never pull this pin above 3.7 V: that forces HIZ (datasheet p.10).\n")

# ---------------------------------------------------------------- 4. ACUV / ACOV
P("## 4. Input window: ACUV / ACOV divider (PWR-001, PWR-013)\n")
P("Formulas (eq. 1, 2): VACOV = VREF_ACOV x (R1 + R2 + R3) / R3; VACUV = VREF_ACUV x (R1 + R2 + R3) / (R2 + R3). "
  "The input-regulation floor with no firmware is the ACUV pin at VACUV_DPM (1.21 V), i.e. 1.21 / 1.10 x VACUV.\n")
ACOV_T, FLOOR_T = 57.0, 15.0
acuv_t = FLOOR_T * VREF_ACUV[1] / VACUV_DPM[1]
S = RAC1 / (1 - VREF_ACUV[1] / acuv_t)
r3 = nearest(S * VREF_ACOV[1] / ACOV_T, 96)
r2a = nearest(S * VREF_ACUV[1] / acuv_t - r3, 96)
Sa = RAC1 + r2a + r3
ov = [v * Sa / r3 for v in VREF_ACOV]
uv = [v * Sa / (r2a + r3) for v in VREF_ACUV]
dpm = [v * Sa / (r2a + r3) for v in VACUV_DPM]
P(f"PROPOSAL: ACOV about {ACOV_T:.0f} V (above the {VOC_COLD:.0f} V cold Voc so a cold dawn does not lock the charger out, well under the "
  f"internal 72 V OVP and under 80% of 80 V parts = 64 V). Input-regulation floor about {FLOOR_T:.0f} V, so the charger keeps "
  "working when one panel is fully shaded and bypassed (string Vmp halves to about 15 to 18 V), which is the normal case under canopy.\n")
P("| Resistor | Value |\n|---|---|")
P(f"| R1 (VAC to ACUV) | {fmt(RAC1)} 1% |\n| R2 (ACUV to ACOV) | {fmt(r2a)} 1% |\n| R3 (ACOV to PGND) | {fmt(r3)} 1% |")
P("")
P("| Threshold | Min | Typ | Max (IC reference spread only) |\n|---|---|---|---|")
P(f"| ACOV, charging stops above (V) | {ov[0]:.1f} | {ov[1]:.1f} | {ov[2]:.1f} |")
P(f"| ACUV, charging stops below (V) | {uv[0]:.2f} | {uv[1]:.2f} | {uv[2]:.2f} |")
P(f"| Input-regulation floor, no firmware (V) | {dpm[0]:.2f} | {dpm[1]:.2f} | {dpm[2]:.2f} |")
P("")
P(f"- ACOV min {ov[0]:.1f} V vs cold Voc {VOC_COLD:.0f} V: {'clear' if ov[0] > VOC_COLD else 'TOO LOW'} by {ov[0]-VOC_COLD:.1f} V "
  "(1% resistors move it about +/-2%, still clear).")
P(f"- Divider current at 36 V: {36/Sa*1e6:.0f} uA from the panel, none from the battery.")
P("- Trade-off to decide at Gate 1: with no firmware (EN_MPPT = 0 at power-up, F-10) the charger pulls the string down to "
  f"this {dpm[1]:.0f} V floor, far below its 36 V maximum-power point, so fallback harvest is roughly 40% of full. A 30 V floor "
  "would give near-full fallback harvest but would stop the charger tracking a half-shaded string. Recommended: the low floor, "
  "because firmware MPPT is the normal mode and shade is the normal condition.\n")

# ---------------------------------------------------------------- 4b. ACOV if the 54 V TVS is approved
P("\n### 4b. HISTORY since D-064 (4 Dec 2026, see 4d): variant if the 54 V PV TVS is approved (D-011): ACOV must sit between cold Voc and 54 V\n")
P("PWR-001 wants ACOV above the cold Voc (51.64 V, design 52 V) and below the TVS stand-off. With a 54 V part the window is 2.4 V wide, "
  "so the divider needs 0.1 % resistors from the E192 series and the target is 53.0 V.\n")
ACOV_B = 53.04  # centres the window between 51.64 V and 54 V given the reference spread
r3b = nearest(S * VREF_ACOV[1] / ACOV_B, 192)
r2b = nearest(S * VREF_ACUV[1] / acuv_t - r3b, 192)
Sb = RAC1 + r2b + r3b
# V7 calcs (3 Dec 2026): the single 24.6 k 0.1 % part (RT0603BRD0724K6L, C861250) has 15 in stock at JLC (live lookup 3 Dec 2026).
# R3 is built as a series pair of stocked 0.1 % parts: R109 24.3 k (RT0603BRD0724K3L, C136968, stock 23715) + R161 300 R (RT0603BRD07300RL,
# C705763, stock 6169). Pair tolerance: both at +0.1 % gives +0.1 % on the sum (and -0.1 % both low), so the 0.1 % column below is unchanged [calc].
R3_PAIR = (24.3e3, 300.0)
check_pair = abs(sum(R3_PAIR) - r3b) < 0.5
if not check_pair:
    print("STOP: the R109 + R161 pair does not sum to the 4b R3 value", sum(R3_PAIR), r3b); sys.exit(1)
P("| Resistor | Value |\n|---|---|")
P(f"| R1 (VAC to ACUV) | {fmt(RAC1)} 0.1% |\n| R2 (ACUV to ACOV) | {fmt(r2b)} 0.1% |\n| R3 (ACOV to PGND) | {fmt(r3b)} 0.1%, built as R109 {fmt(R3_PAIR[0])} + R161 {fmt(R3_PAIR[1])} in series, both 0.1 % (V7 calcs) |\n")
P("| Threshold | Min | Typ | Max |\n|---|---|---|---|")
for tol, lab in ((0.0, "IC reference spread only"), (0.002, "plus 0.1 % resistors, worst case"), (0.02, "plus 1 % resistors, worst case")):
    lo = VREF_ACOV[0] * Sb / r3b * (1 - tol)
    hi = VREF_ACOV[2] * Sb / r3b * (1 + tol)
    P(f"| ACOV, {lab} (V) | {lo:.2f} | {VREF_ACOV[1] * Sb / r3b:.2f} | {hi:.2f} |")
uvb = [v * Sb / (r2b + r3b) for v in VREF_ACUV]
dpb = [v * Sb / (r2b + r3b) for v in VACUV_DPM]
P(f"| ACUV, charging stops below (V) | {uvb[0]:.2f} | {uvb[1]:.2f} | {uvb[2]:.2f} |")
P(f"| Input-regulation floor, no firmware (V) | {dpb[0]:.2f} | {dpb[1]:.2f} | {dpb[2]:.2f} |")
P("\n- With 0.1 % resistors the ACOV minimum stays above the 51.64 V cold Voc and the maximum under 54 V. With 1 % resistors it does not: the minimum falls below the cold Voc, which would lock the charger out on the coldest mornings.")
P("- The margin between cold Voc and the ACOV minimum is about 0.5 V. If the real panel's temperature coefficient is worse than the assumed -0.35 %/C the charger stops at dawn on the coldest days until the string voltage sags under load. This is the price of the lower TVS; it only bites in the Dallas burn-in case, not at Salonga (47.6 V).")
P("- `state/intent/B01_charger.yaml` carries these values since D-016 F4 (R107 1 M, R108 63.4 k, R3 = R109 + R161); D-043 replaced them for parallel panels and **D-045 (3 Dec 2026, owner: series) restores them**: these are the netlist values again. Re-checked for D-045: cold Voc 51.64 V (design 52 V, `pv_cold_voc.md`) against the ACOV minimum 52.26 V, the TVS stand-off 54 V against the maximum 53.45 V: PASS, with the 0.5 V margin above.")
P(f"- **V7 calcs (3 Dec 2026): R3 as a stocked pair.** The single 24.6 k 0.1 % part has 15 in stock at JLC (live lookup 3 Dec 2026); no other 24.6 k 0.1 % part is stocked (TNPW060324K6BEEA listed, no stock). "
  f"R3 = {fmt(R3_PAIR[0])} (RT0603BRD0724K3L, C136968, stock 23715) + {fmt(R3_PAIR[1])} (RT0603BRD07300RL, C705763, stock 6169), both 0.1 %: sum {fmt(sum(R3_PAIR))}, exactly the E192 value. "
  "Worst case both parts +0.1 % (or both -0.1 %) moves the sum by +/-0.1 %, the figure the 0.1 % row above already carries, so the ACOV window is unchanged. "
  "Rejected: a single stocked E192 value for R3 with R2 re-cut (24.3 k or 24.9 k): R1 stays 1 M, so moving R3 moves ACUV by about 2 V either way (15.8 V or 11.9 V instead of 13.6 V) to keep ACOV centred.\n")

# ---------------------------------------------------------------- 4d. D-064: the netlist values since 4 Dec 2026 (solar audit H1)
import itertools as _it
R1D, R2D, R3D, TOLD = 1000e3, 130e3, 26.1e3, 0.001
def _ext(f):
    v = [f(R1D * (1 + a * TOLD), R2D * (1 + b * TOLD), R3D * (1 + c * TOLD)) for a, b, c in _it.product((-1, 1), repeat=3)]
    return min(v), max(v)
_ov = _ext(lambda a, b, c: (a + b + c) / c)
_uv = _ext(lambda a, b, c: (a + b + c) / (b + c))
_SD = R1D + R2D + R3D
ACOV_D = (VREF_ACOV[0] * _ov[0], VREF_ACOV[1] * _SD / R3D, VREF_ACOV[2] * _ov[1])
ACUV_D = (VREF_ACUV[0] * _uv[0], VREF_ACUV[1] * _SD / (R2D + R3D), VREF_ACUV[2] * _uv[1])
DPM_D = (VACUV_DPM[0] * _uv[0], VACUV_DPM[1] * _SD / (R2D + R3D), VACUV_DPM[2] * _uv[1])
HYS = 0.050    # V, VREF_ACOV_HYS falling and VREF_ACUV_HYS rising (bq25756.txt p.8, lines 459 to 474)
REL_D = ((VREF_ACOV[0] - HYS) * _ov[0], (VREF_ACOV[1] - HYS) * _SD / R3D, (VREF_ACOV[2] - HYS) * _ov[1])
RST_D = ((VREF_ACUV[0] + HYS) * _uv[0], (VREF_ACUV[1] + HYS) * _SD / (R2D + R3D), (VREF_ACUV[2] + HYS) * _uv[1])
COLD_VOC, TVS_VRWM, TVS_BR_COLD = 51.64, 54.0, 60.0 * (1 - 0.001 * 35)
# one panel bypassed, the lit panel hot, at the box (pv_config.md section 1 table: Vmp hot 14.0 to 15.8 V, ASSUMED; pv_cable.md section 1: loop 0.576 ohm at 80 m)
VMP1_HOT, VBYP, RLOOP80, IMP = 14.0, 0.7, 0.576, 5.5
V_BOX_SHADE80 = VMP1_HOT - VBYP - RLOOP80 * IMP
VAC_DPM_REG = math.floor(DPM_D[0] / 0.020) * 0.020    # REG0x08 LSB 20 mV (POR 0xD2 = 4200 mV, bq25756.txt Table 6-12)
P("\n### 4d. THE NETLIST SINCE D-064 (4 Dec 2026, solar audit H1): ACUV low enough for one shaded panel at 80 m, ACOV unchanged in place\n")
P(f"R1 = R107 {fmt(R1D)} (kept), R2 = R108 **{fmt(R2D)}** (TNPW0603130KBEEA, C2089521), R3 = R109 **{fmt(R3D)}** (RT0603BRD0726K1L, C728586; R161 removed), all 0.1 %. Worst case over the reference spread and all eight resistor corners [calc]:\n")
P("| Threshold | Min | Typ | Max |\n|---|---|---|---|")
for lab, t in (("ACOV, charging stops above (V)", ACOV_D), ("ACOV release (VREF_ACOV - 50 mV) (V)", REL_D), ("ACUV, charging stops below (V)", ACUV_D),
               ("ACUV restart (VREF_ACUV + 50 mV) (V)", RST_D), ("Input-regulation floor, no firmware / hardware floor (V)", DPM_D)):
    P(f"| {lab} | {t[0]:.2f} | {t[1]:.2f} | {t[2]:.2f} |")
P(f"\n- **Shading (H1):** one panel bypassed, the lit panel hot (Vmp {VMP1_HOT} V, `pv_config.md` 1, ASSUMED), bypass diode {VBYP} V (ASSUMED: no panel datasheet), 80 m of 10 AWG at Imp {IMP} A ({RLOOP80 * IMP:.2f} V, `pv_cable.md` 1): **{V_BOX_SHADE80:.2f} V at the box**, above the floor maximum {DPM_D[2]:.2f} V by {V_BOX_SHADE80 - DPM_D[2]:.2f} V and above the ACUV maximum {ACUV_D[2]:.2f} V. Was: ACUV 13.54 to 13.67 V, floor 14.81 to 15.11 V, so this case gave zero.")
P(f"- **TVS ordering:** ACOV minimum {ACOV_D[0]:.2f} V > cold Voc {COLD_VOC} V (margin {ACOV_D[0] - COLD_VOC:.2f} V, was 0.62 V); ACOV maximum {ACOV_D[2]:.2f} V < {TVS_VRWM} V stand-off (PWR-001) and < {TVS_BR_COLD:.1f} V, the TVS breakdown minimum at -10 C (0.1 %/C ASSUMED). Rule R29 holds it.")
P(f"- **Cold-morning hysteresis (M1):** a string that trips ACOV restarts only below the release point, {REL_D[0]:.2f} to {REL_D[2]:.2f} V: {(1 - (VREF_ACOV[1] - HYS) / VREF_ACOV[1]) * 100:.1f} % under the trip, set by the IC's 50 mV on 1.2 V, not by the divider. An open string's Voc falls that far after about {(1 - (VREF_ACOV[1] - HYS) / VREF_ACOV[1]) / 0.0035:.0f} C of cell warming (-0.35 %/C ASSUMED). The design string (51.64 V at -10 C) never reaches the trip.")
P(f"- **Firmware:** REG0x08 VAC_DPM = **{VAC_DPM_REG:.2f} V** (LSB 20 mV), at or under the floor minimum {DPM_D[0]:.2f} V, so the sweep's lower window never sits above the hardware floor (bq25756.txt Table 6-12: 'the Full Sweep method uses this limit as the lower search window'; p.20: the device regulates to the higher of VAC_DPM and the pin). Was 24.0 V.")
P(f"- Surge on the pins: ACUV {87.1 * (R2D + R3D) / _SD:.2f} V and ACOV {87.1 * R3D / _SD:.2f} V at the 87.1 V clamp, under the 85 V absolute maximum.")
P("- Q201 gate at a 9 V box voltage: 0.91 x 9 = 8.2 V (R201 / R202 divider, under the 12 V zener): on.")
P("- **Bypass diodes (critic 2026-12-04_D062_D067 L5):** the case above takes one 0.7 V bypass diode. A 100 W panel often has 2 or 3 in series across a full shadow: 1.4 to 2.1 V, so the box sees about 8.7 to 9.4 V at Imp on 80 m when hot. That can sit at or under the 9.07 V floor maximum: the charger then holds the floor on the lit panel's current-source side and loses part of its power, but does not stop (ACUV 8.10 to 8.21 V; TCR included 8.05 to 8.25 V). The panel datasheet (R-002) settles it.")
P("- No firmware (EN_MPPT = 0): the charger pulls the string to this floor only when the light is too weak for the 2.2 A pin ceiling; fallback harvest in weak light is lower than with the 15 V floor. With MPPT running it does not matter.\n")

# ---------------------------------------------------------------- 4c. panels in parallel (D-043): the netlist values
P("### 4c. HISTORY: panels in parallel (D-043, superseded by D-045 on 3 Dec 2026; not the netlist)\n")
P(f"Owner instruction: the two panels are wired in parallel. Window for ACOV (PWR-001): above the cold Voc {VOC_COLD_PAR} V (`pv_cold_voc.md`, 23 V panel ASSUMED) and below the new TVS stand-off {TVS_VRWM_PAR:.0f} V (`pv_input.md` section 2). "
  "Target for ACUV: low enough that the input-regulation floor (1.1 x ACUV) sits under a hot panel's Vmp. R1 stays 1 M 0.1 %; R2 and R3 are stocked 0.1 % Yageo RT parts (live JLC lookup 3 Dec 2026).\n")
P("| Resistor | Value | Part, stock |\n|---|---|---|")
P(f"| R1 = R107 (VAC to ACUV) | {fmt(RAC1)} 0.1% | RT1206BRD071ML C309662 (unchanged) |")
P(f"| R2 = R108 (ACUV to ACOV) | {fmt(R2_PAR)} 0.1% | RT0603BRD0766K5L C861515, 1192 |")
P(f"| R3 = R109 (ACOV to PGND) | {fmt(R3_PAR)} 0.1%, one part (R161 removed) | RT0603BRD0745K3L C861415, 23231 |\n")
P("| Threshold | Min | Typ | Max |\n|---|---|---|---|")
ovp = {}
for tol, lab in ((0.0, "IC reference spread only"), (0.002, "plus 0.1 % resistors, worst case"), (0.02, "plus 1 % resistors, worst case (for comparison)")):
    lo = VREF_ACOV[0] * S_PAR / R3_PAR * (1 - tol); hi = VREF_ACOV[2] * S_PAR / R3_PAR * (1 + tol)
    ovp[tol] = (lo, hi)
    P(f"| ACOV, {lab} (V) | {lo:.2f} | {VREF_ACOV[1] * S_PAR / R3_PAR:.2f} | {hi:.2f} |")
uvp = [v * S_PAR / (R2_PAR + R3_PAR) for v in VREF_ACUV]
dpp = [v * S_PAR / (R2_PAR + R3_PAR) for v in VACUV_DPM]
P(f"| ACUV, charging stops below (V) | {uvp[0]:.2f} | {uvp[1]:.2f} | {uvp[2]:.2f} |")
P(f"| Input-regulation floor, no firmware (V) | {dpp[0]:.2f} | {dpp[1]:.2f} | {dpp[2]:.2f} |\n")
lo1, hi1 = ovp[0.002]
P(f"- ACOV with 0.1 % parts: {lo1:.2f} to {hi1:.2f} V: {lo1 - VOC_COLD_PAR:.2f} V over the cold Voc, {TVS_VRWM_PAR - hi1:.2f} V under the stand-off: **{'PASS' if VOC_COLD_PAR < lo1 and hi1 < TVS_VRWM_PAR else 'FAIL'}** (PWR-001). Even 1 % parts would pass ({ovp[0.02][0]:.2f} to {ovp[0.02][1]:.2f} V); 0.1 % is kept because R107 is already 0.1 % and the parts are stocked.")
P(f"- **Was the 13.6 V ACUV still right? No.** Its floor (14.96 V typ, 4b) sits at or above a hot panel's Vmp ({VMP_HOT_PAR[0]} to {VMP_HOT_PAR[1]} V before cable drop, `pv_config.md` section 1, ASSUMED) and close to the 18 V Vmp at low light. "
  "The input limit is the higher of VAC_DPM and the ACUV-pin level (p.29), so with or without firmware the charger could not pull a hot panel down to its peak, and below 13.6 V it would stop altogether. "
  f"The new floor is {dpp[0]:.2f} to {dpp[2]:.2f} V: under the hot Vmp, so MPPT (sweep from Voc down to VAC_DPM, 4.2 to 65 V, p.40) has the whole knee to work with. Charging now stops below {uvp[0]:.2f} to {uvp[2]:.2f} V.")
P(f"- Below the battery the converter boosts (the same four FETs and inductor; boost equations p.61 to p.65). With no firmware (EN_MPPT = 0 at power-up) the panel is held near the {dpp[1]:.1f} V floor: about {dpp[1]/VMP_PAR*100:.0f} % of the 18 V Vmp and {dpp[1]/VMP_HOT_PAR[1]*100:.0f} to {min(dpp[1]/VMP_HOT_PAR[0],1)*100:.0f} % of a hot Vmp in voltage [calc]; with the series string the same fallback was about 40 %.")
P(f"- Divider current at the 26 V cold Voc: {26/S_PAR*1e6:.0f} uA from the panel, none from the battery. Pin voltages at the 53.3 V clamp: ACUV {53.3*(R2_PAR+R3_PAR)/S_PAR:.2f} V, ACOV {53.3*R3_PAR/S_PAR:.2f} V.")
P("- Boost-region efficiency and stability with a 12.8 V battery: NOT ON FILE (no datasheet curve; `pv_config.md` section 8). Bench test T1 of `pv_config.md` section 14 before deployment.\n")

# ---------------------------------------------------------------- 5. TS divider
P("## 5. Battery temperature window: TS divider for 0 to 45 C (PWR-006, F-11)\n")
P("The register options for the hot cut-off are 50 / 55 / 60 / 65 C only, and registers are lost on a watchdog reset. "
  "So the divider is re-biased to put the IC's default hot threshold (34.375% of REGN, 'T5') at 45 C and its default cold "
  "threshold (73.25%, 'T1') at 0 C. No firmware needed for the SPEC's window.\n")


def ntc(t):
    return NTC_R25 * math.exp(NTC_B * (1 / (t + 273.15) - 1 / 298.15))


rc, rh = ntc(T_COLD), ntc(T_HOT)
rt2_i = rc * rh * (1 / VT1 - 1 / VT5) / (rh * (1 / VT5 - 1) - rc * (1 / VT1 - 1))
rt1_i = (1 / VT1 - 1) / (1 / rt2_i + 1 / rc)
rt1, rt2 = nearest(rt1_i, 96), nearest(rt2_i, 96)


def temp_at(frac):
    # TS fraction = (RT2 || Rntc) / (RT1 + RT2 || Rntc)  ->  solve for Rntc, then temperature
    rpar = frac * rt1 / (1 - frac)
    rn = 1 / (1 / rpar - 1 / rt2)
    return 1 / (math.log(rn / NTC_R25) / NTC_B + 1 / 298.15) - 273.15


P(f"NTC: 10 k, B = {NTC_B:.0f} (ASSUMED: the old BOM's '10 k B3380 NTC on a lead'; resistance from the B equation, to be "
  f"replaced by the part's own table). R(0 C) = {rc/1e3:.2f} k, R(45 C) = {rh/1e3:.2f} k.\n")
P(f"Equations (6), (7): RT2 = {rt2_i/1e3:.2f} k, RT1 = {rt1_i/1e3:.3f} k. Chosen RT1 = {fmt(rt1)} 1% (REGN to TS), RT2 = {fmt(rt2)} 1% (TS to PGND).\n")
P("| IC threshold (default) | % of REGN | Lands at (C) |\n|---|---|---|")
for nm, f in (("T1 cold suspend", VT1), ("T2 cool (reduced current)", VT2), ("T3 warm (reduced voltage)", VT3), ("T5 hot suspend", VT5)):
    P(f"| {nm} | {f*100:.2f} | {temp_at(f):.1f} |")
P("")
P(f"- With this bias the JEITA 'cool' band starts at {temp_at(VT2):.0f} C and the 'warm' band at {temp_at(VT3):.0f} C. In Salonga's 25 to 35 C the pack "
  "would sit in or near the warm band, where the default cuts the charge voltage to 97.6%. Firmware should clear EN_JEITA "
  "(the 0 to 45 C suspend window stays active without it). With no firmware the pack still charges, slightly low: safe.")
P("- TS is biased from REGN, which is off without PV, so the divider draws nothing from the battery at night.")
P("- Open: only ONE TS input exists, so only one pack's temperature can gate charging. SNS-007 (which pack, which wire) "
  "is a Gate 1 question; proposal: the A pack, since it is inside the box and always present.\n")

# ---------------------------------------------------------------- 6. inductor and frequency
P("## 6. Switching frequency and inductor (PWR-015)\n")
P(f"RFSW = {fmt(RFSW)} 1% gives 250 kHz (212 to 288 kHz), the value in TI's solar reference and on the EVM.\n")
L = 10e-6
P("Buck-mode ripple (eq. 12): dI = VBAT x (1 - VBAT / VAC) / (fSW x L). Boost-mode (VAC below VBAT): dI = VAC x (1 - VAC / VBAT) / (fSW x L).\n")
P("**D-045 (series string again):** the window is the ACUV cut-off (13.54 V) to the ACOV maximum (53.45 V), section 4b; the parallel rows of D-043 are in git history. "
  f"Two output states: the D-044 firmware ceiling (7.50 A, top {I_CEIL_TOP} A) and the 8 A capability. In normal sun the converter only bucks (Vmp 36 V); it nears the battery only with one panel bypassed (Vmp about 18 V).\n")
P("| VAC (V) | VBAT (V) | Mode | Output (A) | fSW (kHz) | Ripple p-p (A) | Inductor DC (A) | Peak (A) |\n|---|---|---|---|---|---|---|---|")
worst = worst3 = 0
for vac, vb in ((53.45, 14.6), (VOC_COLD, 14.6), (VMP_SER, 13.0), (VMP_SER, 14.6), (18.0, 14.6), (15.0, 9.2), (14.81, 14.6), (13.54, 14.6)):
    for iout in (I_CEIL_TOP, I_CEILING):
        f = FSW_TOL[0]
        if vac > vb:
            rip = vb * (1 - vb / vac) / (f * L); idc = iout; mode = "buck"
        else:
            rip = vac * (1 - vac / vb) / (f * L); idc = min(iout * vb / vac, lim[2]); mode = "boost" + (" (input limit)" if iout * vb / vac > lim[2] else "")
        pk = idc + rip / 2
        worst = max(worst, pk)
        if iout == I_CEIL_TOP:
            worst3 = max(worst3, pk)
        P(f"| {vac:.2f} | {vb:.1f} | {mode} | {iout:.2f} | {f/1e3:.0f} (slowest) | {rip:.2f} | {idc:.2f} | {pk:.2f} |")
P("")
P(f"- Worst peak {worst:.1f} A (8 A capability) and {worst3:.1f} A at the D-044 ceiling, at the slowest switching frequency. Required saturation current at 1.25 x: **{1.25*worst:.1f} A** (PWR-015). "
  f"L101 SRP1265A-100M, Isat 15.5 A, Irms 10 A (`B01_charger.yaml`): {1.25*worst/15.5*100:.0f} % of Isat at the 1.25 x figure.")
i_in_ceiling = I_CEIL_TOP * VBAT_RANGE[1] / (VMP_SER * ETA_BUCK_A)
P(f"- FET current (buck): Q101 carries the input current, {i_in_ceiling:.2f} A at the ceiling and 36 V, {i_in_ceiling**2*0.0070*1.65*0.5:.2f} W conduction at 125 C RDS(on) and about 50 % duty [calc]; thermal.md's 36 V / 8.03 A rows (all 'ok') bound it. "
  "Gate-drive budget (`bsc070n10ls5.md` concern 1, PREGN = (VAC - 5 V) x QG x fSW, four FETs counted): at the 36 V Vmp, 288 kHz, max QG 80 nC "
  f"{(36-5)*80e-9*288e3:.2f} W against 1 W; at the 52 V cold Voc {(52-5)*80e-9*288e3:.2f} W and at the 53.45 V ACOV maximum {(53.45-5)*80e-9*288e3:.2f} W: **over by up to {((53.45-5)*80e-9*288e3-1)*100:.0f} % on the worst stack (max QG, max fSW, cold dawn)**, inside at typical QG ({(52-5)*64e-9*250e3:.2f} W at 52 V, 250 kHz). The series-string concern of `bsc070n10ls5.md` 11.1 is back with D-045 (it closed under D-043) [calc].")
P(f"- L/DCR window for 10 uH: DCR between {L*1e6/L_OVER_DCR[1]:.1f} and {min(L*1e6/L_OVER_DCR[0], 60):.0f} mohm.")
P("- Candidate from the EVM family in stock: IHLP6767GZER100M11 (listing: 10 uH, 8.89 mohm, 17 A / 19 A). Its datasheet "
  "file is still to be written; listing numbers are not evidence. 8.89 mohm gives L/DCR = 1.12, inside the window.")
P("- Part height for this 17 mm inductor family must be checked against the 8.0 mm limit agreed with CAD.\n")

# ---------------------------------------------------------------- 7. no-firmware ICHG default for the D-018 packs
P("## 7. No-firmware charge-current default (RICHG1) for the D-018 packs: three options\n")
P("Added 2026-11-30 for DECISIONS.md D-018 item 4. **D-044 status (3 Dec 2026): HISTORY for the pack names** (owner: A = two LF-H, docks = PR-CU-R567, the reverse of the labels below); the per-pack bounds are now held by measurement (section 2). **V7 status:** the about-2.2 A option (22.6 k) is in the netlist since revision 2 of pack_isolation_a3 (2 Dec); R115 / Q106 are removed in V7, so the R115 column below is history.\n")
OPTS = [("about 3.0 A (present)", 3.0), ("about 2.2 A", 2.2), ("about 1.3 A (pack A's standard rate)", 1.3)]
PV_MPP = 36.0 * 5.5        # SPEC 1.1: assumed 2 x 100 W panels in series, Vmp about 36 V, Imp about 5.5 A (OPEN there). D-043: in parallel 18 V x 11 A = 198 W, the same array power
RULE = 0.80                # mega prompt 16.1 current rule, used here as the yardstick against each pack's MAXIMUM charge current
P("What the ICHG pin sets (`bq25756.md` 5.2): ICHG_MAX = KICHG / RICHG, KICHG 48 / 50 / 52 A x kohm (p.8), with 1 % on the resistor. "
  "**The datasheet tests KICHG at RICHG = 10 k, 5 k and 3.33 k only (5, 10 and 15 A).** All three options below use a larger resistor, so the +/-4 % is the datasheet's figure applied outside the points it was tested at; "
  "the register path is given as +/-3 % at 5 A and +/-5 % at 2 A, and precharge as +/-10 % at 1 A (p.8, p.9), which suggests the error grows as the current falls. "
  "An accuracy figure for the pin at 1 to 3 A is NOT FOUND; the last column widens the band to +/-5 % (2.2 and 3.0 A) and +/-10 % (1.3 A) as an indication only.\n")
P("**What the current is.** RBAT_SNS (R102) sits between the converter and VBAT_SYS (`B01_charger.yaml`), so the ceiling is the charger's OUTPUT current: battery charge current plus whatever the loads take at that moment. "
  "With no firmware the loads are off (LOAD_EN pulled down) and the dock ports are open (PORTn_EN pulled down), so **the no-firmware case is all of the current into pack A alone**. "
  "The rows with wing packs apply when firmware has closed the ports and then stops setting ICHG_REG (a watchdog reset puts ICHG_REG back to its 20 A maximum, `bq25756.md` 5.2, so the pin is again the only limit).\n")
opt = []
for lab, tgt in OPTS:
    r = nearest(K_ICHG[1] / tgt * 1e3, 96)
    lo, ty, hi = K_ICHG[0] / (r * 1.01) * 1e3, K_ICHG[1] / r * 1e3, K_ICHG[2] / (r * 0.99) * 1e3
    r2_ideal = 1 / (1 / (K_ICHG[1] / I_CEILING * 1e3) - 1 / r)
    r2x = nearest(r2_ideal, 96)
    rb = 1 / (1 / r + 1 / r2x)
    wide = 0.10 if tgt < 2 else 0.05
    opt.append(dict(lab=lab, r=r, lo=lo, ty=ty, hi=hi, r2=r2x, rb=rb, hi8=K_ICHG[2] / (rb * 0.99) * 1e3, ty8=K_ICHG[1] / rb * 1e3, lo8=K_ICHG[0] / (rb * 1.01) * 1e3,
                    wlo=ty * (1 - wide) / 1.01, whi=ty * (1 + wide) / 0.99, wide=wide))
P("### 7.1 Resistor values (E96, 1 %)\n")
P("| Default | RICHG1 (R114) | Ceiling min / typ / max (A) | Indication with the wider band (A) | RICHG2 (R115) for the 8 A firmware ceiling | 8 A state min / typ / max (A) | Precharge (20 %) / termination (10 %) at typ (A) |\n|---|---|---|---|---|---|---|")
for o in opt:
    P(f"| {o['lab']} | **{fmt(o['r'])}** | {o['lo']:.2f} / {o['ty']:.2f} / {o['hi']:.2f} | {o['wlo']:.2f} to {o['whi']:.2f} (+/-{o['wide'] * 100:.0f} %) | {fmt(o['r2'])} (parallel {fmt(o['rb'])}) | "
      f"{o['lo8']:.2f} / {o['ty8']:.2f} / {o['hi8']:.2f} | {o['ty'] * 0.2:.2f} / {o['ty'] * 0.1:.2f} |")
P("")
P("- RICHG range allowed: 0 to 100 k (`bq25756.md` section 4, p.7): all three are inside.")
P("- Precharge and termination follow the pin (20 % and 10 % of ICHG_MAX, p.24). A lower default lowers both; the precharge figure matters for a pack coming out of its 8 V cut-off (`low_voltage.md` section 3.5).\n")

P("### 7.2 Against the packs\n")
P("Split between packs on the bus: **in proportion to capacity (ASSUMED)**. Reason: same chemistry and cell count on one bus, so at equal state of charge equal C-rate keeps the cell voltages equal. "
  "It is not guaranteed: a pack that is emptier than the others, or has less resistance in its path (battery A has no port switch and shunt), takes more. So each cell also shows the bound **all of it into that one pack**. "
  f"Figures are at the TOP of the tolerance band (max column of 7.1). Yardstick: {RULE * 100:.0f} % of the pack's maximum charge current (the 16.1 current rule applied to the pack; the vendor gives no derating of its own).\n")
confs = [("A alone (the no-firmware case)", ["A"]), ("A + one wing", ["A", "W"]), ("A + two wings", ["A", "W", "W"])]


def cell(i, pk):
    p = PACKS[pk]
    return f"{i:.2f} A = {i / p['mx'] * 100:.0f} % of max, {i / p['std']:.1f} x standard"


head = ["Default (top of tolerance)", "Packs on the bus", "Into pack A, split by capacity", "Into each wing, split by capacity", "Bound: all into pack A", "Bound: all into one wing", f"Inside {RULE * 100:.0f} % of every maximum even at the bound?"]
P("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
verdict = {}
for o in opt:
    ok_all = True
    for cn, pk in confs:
        tot = sum(PACKS[k]["ah"] for k in pk)
        ia = o["hi"] * PACKS["A"]["ah"] / tot
        iw = o["hi"] * PACKS["W"]["ah"] / tot if "W" in pk else None
        ok = o["hi"] <= RULE * PACKS["A"]["mx"] and (iw is None or o["hi"] <= RULE * PACKS["W"]["mx"])
        ok_all &= ok
        P(f"| {o['lab']}: {o['hi']:.2f} A | {cn} | {cell(ia, 'A')} | {cell(iw, 'W') if iw else '-'} | {cell(o['hi'], 'A')} | {cell(o['hi'], 'W') if iw else '-'} | {'yes' if ok else '**no**'} |")
    verdict[o["lab"]] = ok_all
P("")
r_edge = nearest(K_ICHG[2] / (RULE * PACKS["A"]["mx"] * 0.99) * 1e3, 96)
while K_ICHG[2] / (r_edge * 0.99) * 1e3 > RULE * PACKS["A"]["mx"]:
    r_edge = nearest(r_edge * 1.012, 96)
P(f"- **3.0 A:** inside pack A's 3.3 A maximum by {(1 - opt[0]['hi'] / 3.3) * 100:.0f} % at the top of tolerance ({(1 - opt[0]['whi'] / 3.3) * 100:.0f} % on the wider band), {opt[0]['ty'] / 1.32:.1f} times its standard rate, "
  "and that is the normal no-firmware state (A alone), not a corner. With all three packs and an even split it is close to A's standard rate.")
P(f"- **2.2 A:** {opt[1]['hi'] / 3.3 * 100:.0f} % of A's maximum at the top of tolerance ({opt[1]['whi'] / 3.3 * 100:.0f} % on the wider band), {opt[1]['ty'] / 1.32:.1f} times its standard rate; "
  f"{opt[1]['hi'] / 3.45 * 100:.0f} % of a wing's maximum and at a wing's standard rate (2.25 A) even if one wing took all of it.")
P(f"- **1.3 A:** at A's standard rate; a full charge of A alone takes {6.6 / opt[2]['ty']:.1f} h of full sun at the ceiling before taper, against {6.6 / opt[1]['ty']:.1f} h at 2.2 A and {6.6 / opt[0]['ty']:.1f} h at 3.0 A [calc: 6.6 Ah / ceiling].")
P(f"- Highest E96 value-step that still keeps the top of tolerance inside {RULE * 100:.0f} % of A's maximum ({RULE * 3.3:.2f} A): **{fmt(r_edge)}**, "
  f"{K_ICHG[0] / (r_edge * 1.01) * 1e3:.2f} / {K_ICHG[1] / r_edge * 1e3:.2f} / {K_ICHG[2] / (r_edge * 0.99) * 1e3:.2f} A. Named so the edge is known; it leaves no room for the wider band.")
P("- The 8 A state (CHG_ICHG_HI high) is unchanged in purpose by any of these: it is only allowed with all three packs (sum of maxima 10.2 A; A + one wing 6.75 A; A alone 3.3 A). "
  f"Even split by capacity at the 8 A state's top of tolerance ({opt[1]['hi8']:.2f} A): {opt[1]['hi8'] * 6.6 / 15.6:.2f} A into A ({opt[1]['hi8'] * 6.6 / 15.6 / 3.3 * 100:.0f} % of its maximum), "
  f"{opt[1]['hi8'] * 4.5 / 15.6:.2f} A into each wing ({opt[1]['hi8'] * 4.5 / 15.6 / 3.45 * 100:.0f} %): **over pack A's maximum on the assumed split**, so with these packs the 8 A state is for running loads from the charger, "
  "not for charging at 8 A; firmware must hold the battery share down with ICHG_REG. That is a finding for the SPEC's 8 A figure (PWR-003), whatever default is chosen.\n")

P("### 7.3 PV power the charger can take at each default\n")
P(f"Output power = battery voltage x ceiling. 14.2 V is the absorb target as asked; with no firmware the divider's default target is the 13.5 V hold level (section 1), shown as well. "
  f"Panel: {PV_MPP:.0f} W at its maximum-power point (SPEC 1.1, ASSUMED 2 x 100 W panels, OPEN there). With no firmware MPPT is off and the string is pulled to the {dpm[1]:.0f} V input-regulation floor (section 4), "
  "where it gives roughly 40 % of full; canopy shade takes more. Charger efficiency is not in this file (about 96 % at 3 A in `thermal.md` section 1).\n")
P(f"| Default | Ceiling min / typ / max (A) | Output power at 14.2 V, min / typ / max (W) | At the 13.5 V no-firmware hold level, typ (W) | Typ as a share of the {PV_MPP:.0f} W panel | Share of about 40 % of it ({0.4 * PV_MPP:.0f} W, no-firmware floor) |\n|---|---|---|---|---|---|")
for o in opt:
    P(f"| {o['lab']}, {fmt(o['r'])} | {o['lo']:.2f} / {o['ty']:.2f} / {o['hi']:.2f} | {o['lo'] * V_ABSORB:.0f} / {o['ty'] * V_ABSORB:.0f} / {o['hi'] * V_ABSORB:.0f} | {o['ty'] * V_HOLD:.0f} | "
      f"{o['ty'] * V_ABSORB / PV_MPP * 100:.0f} % | {o['ty'] * V_ABSORB / (0.4 * PV_MPP) * 100:.0f} % |")
P("")
P("- At every default the charger, not the panel, is the limit in full sun: the low ceiling leaves most of the panel unused until firmware raises it. How much sun reaches the panels under the canopy is NOT FOUND (no irradiance figure in the repo), "
  "so how often the panel is the limit instead cannot be said.")
P(f"- Because the ceiling includes the loads, a board running its Pi at 5 A (about {5.16 * 5 / 0.96:.0f} W at the bus, `pi_rail.md`) with no ICHG_REG control would take all of a 1.3 A ceiling ({opt[2]['ty'] * V_HOLD:.0f} W) and more: "
  f"the battery would discharge in sunlight. At 2.2 A ({opt[1]['ty'] * V_HOLD:.0f} W) it about breaks even; at 3.0 A ({opt[0]['ty'] * V_HOLD:.0f} W) about {opt[0]['ty'] * V_HOLD - 5.16 * 5 / 0.96:.0f} W is left for the battery. "
  "With firmware in charge this does not arise (it selects the 8 A state when loads run).\n")

P("### 7.4 Recommendation for Adi\n")
P(f"**{fmt(opt[1]['r'])} (about 2.2 A; {opt[1]['lo']:.2f} / {opt[1]['ty']:.2f} / {opt[1]['hi']:.2f} A), with R115 = {fmt(opt[1]['r2'])} for the 8 A state.** Reasons:\n")
P(f"1. The no-firmware state charges pack A alone. 3.0 A puts that pack at {opt[0]['hi'] / 3.3 * 100:.0f} % of its vendor maximum at the top of tolerance, every sunny hour, with an accuracy figure that the datasheet does not give at this current. "
  f"2.2 A is {opt[1]['hi'] / 3.3 * 100:.0f} %: inside the project's 80 % rule with room for the wider band, and inside it for a wing pack even if one pack took everything.")
P(f"2. 1.3 A is kindest to pack A but costs the fallback mode its usefulness: {opt[2]['ty'] * V_HOLD:.0f} W at the hold level, {6.6 / opt[2]['ty']:.1f} h of full sun for one charge of A, a precharge current of only {opt[2]['ty'] * 0.2:.2f} A for a pack coming out of cut-off, "
  "and less than the Pi alone can draw. It is also the option furthest outside the resistor range the datasheet tested.")
P(f"3. 2.2 A recharges A in about {6.6 / opt[1]['ty']:.1f} h of full sun at the ceiling and is 1.7 times the vendor's standard rate: between \"standard\" and \"maximum\", where the vendor publishes no life figure (NOT FOUND). "
  "If Adi wants the vendor's standard rate honoured strictly with no firmware, 38.3 k is the answer and the cost is item 2.")
P("4. Whichever is chosen, R115 has to change with it to keep the 8 A state (table 7.1), and R102 / JP101 / copper ratings do not change (they are sized for the 8 A state).\n")
P("Not decided here: whether the no-firmware default should be \"charge\" at all (CE pull direction, D-009 against PWR-030, D-016 F11).\n")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
