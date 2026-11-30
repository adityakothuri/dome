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
I_CEILING = 8.0                    # SPEC 1.5 / PWR-003
PV_ISC, PV_FUSE = 6.0, 10.0        # D-004 (old repo connectors.md:121); SPEC B2
VOC_COLD = 52.0                    # calcs/pv_cold_voc.md
VBAT_RANGE = (9.2, 14.6)
NTC_R25, NTC_B = 10e3, 3380.0      # old BOM "10 k B3380 NTC on a lead" (dome_cad/bom/bom.json:1626). ASSUMED part.
T_COLD, T_HOT = 0.0, 45.0          # SPEC 1.5: no charge below 0 C or above 45 C

P("# B1 charger (BQ25756) programming resistors\n")
P("Constants are from `state/datasheets/bq25756.md` (section and datasheet page in the script comments). "
  "Choices marked PROPOSAL go to Gate 1.\n")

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
P("PROPOSAL (needs approval, changes PWR-003): a fixed resistor sets a one-pack ceiling that is safe with no firmware; "
  "the MCU switches a second resistor in parallel to reach the SPEC's 8 A when more packs are docked.\n")
r1 = nearest(K_ICHG[1] / I_ONE_PACK * 1e3, 96)
r_par_ideal = 1 / (1 / (K_ICHG[1] / I_CEILING * 1e3) - 1 / r1)
r2 = nearest(r_par_ideal, 96)
rboth = 1 / (1 / r1 + 1 / r2)
P("| State | Resistor | Ceiling min / typ / max (A), IC tolerance and 1% resistor |\n|---|---|---|")
for name, r in ((f"default, RICHG1 = {fmt(r1)}", r1), (f"MCU FET on, RICHG1 parallel RICHG2 = {fmt(r2)} ({fmt(rboth)})", rboth)):
    P(f"| {name} | {fmt(r)} | {K_ICHG[0]/(r*1.01)*1e3:.2f} / {K_ICHG[1]/r*1e3:.2f} / {K_ICHG[2]/(r*0.99)*1e3:.2f} |")
r8 = nearest(K_ICHG[1] / I_CEILING * 1e3, 96)
P(f"| SPEC as written, single {fmt(r8)} | {fmt(r8)} | {K_ICHG[0]/(r8*1.01)*1e3:.2f} / {K_ICHG[1]/r8*1e3:.2f} / {K_ICHG[2]/(r8*0.99)*1e3:.2f} |")
P("")
P(f"- Default ceiling worst case {K_ICHG[2]/(r1*0.99)*1e3:.2f} A against the A pack's 3.3 A maximum charge "
  f"(PR-CU-R567, DECISIONS D-018; vendor page, not measured): {'inside, by ' + format((3.3 - K_ICHG[2]/(r1*0.99)*1e3)/3.3*100, '.0f') + ' %' if K_ICHG[2]/(r1*0.99)*1e3 <= 3.3 else 'OVER'}; "
  "it is 2.3 times that pack's 1.32 A standard rate. Wing packs (LF-H): 2.25 A standard, 3.45 A maximum. "
  "With all three packs connected the sum of the maxima is 10.2 A, with A alone 3.3 A, with A and one wing 6.75 A: "
  "the 8 A firmware ceiling is only allowed with all three packs; firmware must set the ceiling from the packs it detects. "
  "Option for Adi: lower the no-firmware default to about 1.3 A (A's standard rate).")
P(f"- RBAT_SNS dissipation at 8 A: {8**2*5e-3:.2f} W; at the over-current comparator's 24 A minimum trip it is {24**2*5e-3:.1f} W briefly. "
  "A 2512 1 W part is at 32% at 8 A (rule is 50% for sense parts, SNS-005 style).")
P("- Both options allowed by RICHG's recommended range, 0 to 100 kohm.\n")

# ---------------------------------------------------------------- 3. input current limit
P("## 3. Input current limit: ILIM_HIZ pin (PWR-014)\n")
k = [x * 2e-3 / RAC_SNS for x in K_ILIM_2M]
P(f"With RAC_SNS = 5 mohm, KILIM scales to {k[0]:.1f} / {k[1]:.1f} / {k[2]:.1f} A x kohm (datasheet p.29). ILIM = KILIM / RILIM.\n")
i_target = 7.0
rl = nearest(k[1] / i_target * 1e3, 96)
lim = (k[0] / (rl * 1.01) * 1e3, k[1] / rl * 1e3, k[2] / (rl * 0.99) * 1e3)
P(f"Target about {i_target:.0f} A: above the string's short-circuit current ({PV_ISC:.0f} A) so it never fights MPPT, and at or "
  f"below 80% of the {PV_FUSE:.0f} A PV fuse ({0.8*PV_FUSE:.0f} A).\n")
P(f"- RILIM = {fmt(rl)} 1% gives {lim[0]:.2f} / {lim[1]:.2f} / {lim[2]:.2f} A. "
  f"Max {lim[2]:.2f} A vs 8 A: {'OK' if lim[2] <= 8 else 'OVER'}. Min {lim[0]:.2f} A vs Isc {PV_ISC:.0f} A: {'OK' if lim[0] >= PV_ISC else 'LIMITS THE PANEL'}.")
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
P("\n### 4b. Variant if the 54 V PV TVS is approved (D-011): ACOV must sit between cold Voc and 54 V\n")
P("PWR-001 wants ACOV above the cold Voc (51.64 V, design 52 V) and below the TVS stand-off. With a 54 V part the window is 2.4 V wide, "
  "so the divider needs 0.1 % resistors from the E192 series and the target is 53.0 V.\n")
ACOV_B = 53.04  # centres the window between 51.64 V and 54 V given the reference spread
r3b = nearest(S * VREF_ACOV[1] / ACOV_B, 192)
r2b = nearest(S * VREF_ACUV[1] / acuv_t - r3b, 192)
Sb = RAC1 + r2b + r3b
P("| Resistor | Value |\n|---|---|")
P(f"| R1 (VAC to ACUV) | {fmt(RAC1)} 0.1% |\n| R2 (ACUV to ACOV) | {fmt(r2b)} 0.1% |\n| R3 (ACOV to PGND) | {fmt(r3b)} 0.1% |\n")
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
P("- `state/intent/B01_charger.yaml` currently carries the section 4 values (64.9 k / 22.6 k). It takes these values if D-011 is approved.\n")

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
P("| VAC (V) | VBAT (V) | fSW (kHz) | Ripple p-p (A) | Inductor DC (A) | Peak (A) |\n|---|---|---|---|---|---|")
worst = 0
for vac, vb in ((36, 13.0), (VOC_COLD, 14.6), (58, 14.6), (29.2, 14.6), (15, 9.2), (15, 14.6), (13.6, 14.6)):
    for f in (FSW_TOL[0],):
        if vac > vb:
            rip = vb * (1 - vb / vac) / (f * L); idc = I_CEILING
        else:
            rip = vac * (1 - vac / vb) / (f * L); idc = I_CEILING * vb / vac   # boost: inductor carries input current
        idc = min(idc, 99)
        pk = idc + rip / 2
        worst = max(worst, pk)
        P(f"| {vac:.0f} | {vb:.1f} | {f/1e3:.0f} (slowest) | {rip:.2f} | {idc:.2f} | {pk:.2f} |")
P("")
P(f"- Rows span the whole operating window: from the ACUV cut-off (13.6 V, boost mode) to the ACOV cut-off (58 V). "
  f"Worst peak {worst:.1f} A at the slowest switching frequency. Required saturation current at 1.25 x: **{1.25*worst:.1f} A** (PWR-015).")
P("- In boost mode the inductor carries the input current, which the 7 A input limit caps below the figure shown.")
P(f"- L/DCR window for 10 uH: DCR between {L*1e6/L_OVER_DCR[1]:.1f} and {min(L*1e6/L_OVER_DCR[0], 60):.0f} mohm.")
P("- Candidate from the EVM family in stock: IHLP6767GZER100M11 (listing: 10 uH, 8.89 mohm, 17 A / 19 A). Its datasheet "
  "file is still to be written; listing numbers are not evidence. 8.89 mohm gives L/DCR = 1.12, inside the window.")
P("- Part height for this 17 mm inductor family must be checked against the 8.0 mm limit agreed with CAD.\n")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
