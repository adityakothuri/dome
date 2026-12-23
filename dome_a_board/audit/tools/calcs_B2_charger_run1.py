#!/usr/bin/env python3
"""B2_charger run 1 calculations (independent audit of U101 BQ25756 block, sheets 04-10).

Every calc prints: ID, inputs, equation with its source (file + page), result.
Datasheet text files: refs/datasheets/txt/<part>.txt ("=== PAGE N ===" = PDF page N).
Design values: audit/blocks/B2_charger.txt (netlist from audit/raw/netlist.xml).
Nothing here is taken from the designer's calcs; where a number is not on file it is
printed as ASSUMED or UNVERIFIED.
Run: python3 audit/tools/calcs_B2_charger_run1.py
"""
import math

def hdr(cid, title):
    print()
    print("=" * 100)
    print(f"{cid}  {title}")
    print("=" * 100)

def par(*rs):
    return 1.0 / sum(1.0 / r for r in rs)

# ---------------------------------------------------------------- datasheet constants
VFB_NOM = 1.536             # bq25756.pdf p.8, VFB_REG POR 1.536 V (also p.39 REG0x00)
VFB_TOL_0_85 = 0.005        # bq25756.pdf p.8, +/-0.5 % 0..85 C
VFB_TOL_FULL = 0.007        # bq25756.pdf p.8, +/-0.7 % -40..125 C
RFBG_TYP, RFBG_MAX = 33.0, 55.0   # bq25756.pdf p.8 (min not given: 0 used)
KICHG = (48.0, 50.0, 52.0)  # A*kohm, bq25756.pdf p.8 (5 mohm RBAT_SNS, specified at 10k/5k/3.33k only)
KILIM = (48.0, 50.0, 52.0)  # A*kohm, bq25756.pdf p.9 (2 mohm RAC_SNS)
VREF_ACUV = (1.095, 1.100, 1.106)   # bq25756.pdf p.10
VREF_ACOV = (1.184, 1.200, 1.206)   # bq25756.pdf p.10
VACUV_DPM = (1.198, 1.210, 1.222)   # bq25756.pdf p.10
VBAT_OV = (1.025, 1.04, 1.055)      # x VFB_REG, bq25756.pdf p.11
FSW_133K = (212e3, 250e3, 288e3)    # bq25756.pdf p.12 line "RFSW_SYNC = 133kohm 212 250 288 kHz"
VREGN = (4.8, 5.0, 5.2)             # bq25756.pdf p.9
TS_T2_PCT, TS_T3_PCT = (68.25, 66.95), (44.75, 46.05)  # bq25756.pdf p.11 (rise, fall)
R_DRV_ON, R_DRV_OFF = 3.4, 1.0      # gate driver pull-up / pull-down, bq25756.pdf p.13
T_DEAD = 45e-9                      # bq25756.pdf p.13 / p.64 eq.34 text
VAC_ABSMAX = 85.0                   # bq25756.pdf p.6 (VAC, ACP, ACN, SW, SRP, SRN)
RTHJA_U101 = 29.4                   # bq25756.pdf p.7

# BSC070N10LS5 (bsc070n10ls5.pdf)
BSC_RDS_45 = 8.5e-3     # max at VGS 4.5 V, ID 20 A, 25 C, p.4
BSC_QSW = 9e-9          # typ, p.4 (no max given)
BSC_QG = 20e-9          # max 0..4.5 V, p.4
BSC_QOSS = 54e-9        # max at 50 V, p.4
BSC_QRR = 24e-9         # max, VR 50 V, IF 40 A, p.5
BSC_VPLT = 3.2          # typ, p.4
BSC_RG = 1.5            # max, p.4
BSC_VSD = 1.1           # max at 40 A, p.5 (conservative at 8 A)
BSC_RTHJA = 50.0        # 6 cm2 one-layer 70 um copper, p.3
BSC_COSS = 440e-12      # max at 50 V, p.4
BSC_KT_125 = 1.45       # Diagram 9 p.8, read from the graph at 125 C: UNVERIFIED reading (curve is an image)
BSC_KT_100 = 1.30       # Diagram 9 p.8 graph reading at 100 C: UNVERIFIED reading

# SRP1265A-100M (srp1265a.pdf p.1)
L_NOM, L_TOL = 10e-6, 0.20
L_DCR_TYP, L_DCR_MAX = 13.2e-3, 16.5e-3
L_IRMS, L_ISAT = 10.0, 15.5   # Irms: 40 C rise; Isat: L drops 20 % (p.1 general specs)

# ---------------------------------------------------------------- design values (B2_charger.txt)
R110, R111, R112 = 249e3, 32.0e3, 523e3
R110_T, R111_T, R112_T = 0.001, 0.001, 0.01
Q105_RDS = (0.0, 5.0)        # NX138BKVL 5 ohm max at 2.5 V gate (part description in netlist)
R181, R114, R179 = 6.81, 15.8, 1.82    # kohm, 0.1 %
R_ICHG_T = 0.001
NX_RDS = (0.0, 5e-3)                  # kohm, 0..5 ohm per FET
R117 = 7.15                           # kohm 0.1 %
R107, R108, R109 = 1000e3, 130e3, 26.1e3   # 0.1 %
R171, R172 = 10.0e3, 12.7e3           # 1 %
R119, R120 = 9.09e3, 226e3            # 1 %
R144, R145, R154 = 9.09e3, 182e3, 44.2e3
R141, R152 = 2.2e3, 22.0
R146, R147, R148 = 16.2e3, 16.9e3, 26.7e3  # 0.1 %
R_IN, R_HYST, R_PU = 47e3, 6.8e6, 100e3
R142, R159, R122 = 1.0e6, 280e3, 4.7e3
R164, R165 = 124e3, 10.0e3            # 0.1 %
LM_OVR = (1.195, 1.231, 1.267)        # lm7480-q1.pdf p.5 V(OVR)
LM_OVF = (1.091, 1.13, 1.159)         # lm7480-q1.pdf p.5 V(OVF)
R101_SNS, R102_SNS = 2e-3, 5e-3
JP101_R, Q_BARRIER_RDS = 1e-3, 7e-3   # CSS2H 1 mohm; BSC070 7.0 mohm max at 10 V (p.4)

# pack limits
LFH_MAX, LFH_STD = 3.45, 2.25   # FACTS F1 (owner figure; no LF-H datasheet on file)
WING_MAX_D082 = 6.6             # sheet 07 note / D-082 (BatterySpace 266)
WING_MAX_FACTS = 3.3            # FACTS F2 (PR-CU-R567)
WING_OV_CELL = (3.875, 3.90, 3.925)  # batteryspace_pcm_5175.pdf p.1: 3.90 +/- 0.025 V
PV_VMP, PV_VOC, PV_VOC_COLD = 36.0, 44.0, 52.0  # FACTS F4, ASSUMED values
TVS_VC = 87.1                   # D206 5.0SMDJ54A netlist value field: VC 87.1 V at 57.5 A

# ================================================================ C01 FB divider
hdr("C01", "Charge voltage: FB divider, hold (Q105 off) and absorb (Q105 on)")
print("Inputs: R110 249k 0.1 %, R111 32.0k 0.1 % (to FBG), R112 523k 1 % (to GND via Q105 0..5 ohm),")
print("        VFB 1.536 V +/-0.5 % (0..85 C) / +/-0.7 % (full), RFBG 0..55 ohm (bq25756.pdf p.8)")
print("Equation: VBAT = VFB * (1 + RTOP / RBOT_eff), RBOT_eff = (R111 + RFBG) [|| (R112 + Rds)] ;")
print("          rearranged from bq25756.pdf p.60 eq.10 RBOT = RTOP*VFB/(VBAT-VFB) - RFBG")
def vbat(vfb, rtop, rbot):
    return vfb * (1 + rtop / rbot)
res = {}
for mode in ("hold", "absorb"):
    vals = []
    for vt in (-1, 1):
        for t1 in (-1, 1):
            for t2 in (-1, 1):
                for t3 in (-1, 1):
                    for rfbg in (0.0, RFBG_MAX):
                        for rds in Q105_RDS:
                            for vtol in (VFB_TOL_0_85, VFB_TOL_FULL):
                                rtop = R110 * (1 + t1 * R110_T)
                                rb = R111 * (1 + t2 * R111_T) + rfbg
                                if mode == "absorb":
                                    rb = par(rb, R112 * (1 + t3 * R112_T) + rds)
                                vals.append((vtol, vbat(VFB_NOM * (1 + vt * vtol), rtop, rb)))
    rb_nom = R111 + RFBG_TYP if mode == "hold" else par(R111 + RFBG_TYP, R112)
    nom = vbat(VFB_NOM, R110, rb_nom)
    v085 = [v for t, v in vals if t == VFB_TOL_0_85]
    vfull = [v for t, v in vals if t == VFB_TOL_FULL]
    res[mode] = (min(v085), nom, max(v085), min(vfull), max(vfull))
    print(f"  {mode:6s}: nominal {nom:.3f} V ({nom/4:.3f} V/cell 4S); worst 0..85 C {min(v085):.3f}..{max(v085):.3f} V;"
          f" worst full temp {min(vfull):.3f}..{max(vfull):.3f} V")
print("Compare: wing pack PCM cell OV 3.875..3.925 V -> 4S {:.2f}..{:.2f} V (batteryspace_pcm_5175.pdf p.1);".format(
    4 * WING_OV_CELL[0], 4 * WING_OV_CELL[2]))
print("         wing pack over-charge 15.6 V (D-082 / BatterySpace 266, designer summary; pack datasheet = the 5175 PCM);")
print("         LF-H (A pack) BMS OV: UNVERIFIED (no LF-H datasheet on file, FACTS 'LF-H pack' row points at the wing files).")
print(f"Result: absorb worst high {res['absorb'][4]:.3f} V = margin {4*WING_OV_CELL[0]-res['absorb'][4]:.2f} V to the lowest wing PCM trip.")

hdr("C02", "Battery over-voltage comparator VBAT_OV (charger stops switching)")
print("Inputs: VBAT_OV 102.5/104/105.5 % of VFB_REG (bq25756.pdf p.11), C01 results")
for mode in ("hold", "absorb"):
    lo, nom, hi = res[mode][0], res[mode][1], res[mode][2]
    print(f"  {mode}: VBAT_OV trip {lo*VBAT_OV[0]:.2f} .. {nom*VBAT_OV[1]:.2f} .. {hi*VBAT_OV[2]:.2f} V")
print(f"  Step absorb -> hold with the pack at absorb voltage: pack {res['absorb'][1]:.2f} V vs hold-mode trip "
      f"{res['hold'][1]*VBAT_OV[1]:.2f} V nominal -> {'TRIPS BAT_OVP' if res['absorb'][1] > res['hold'][1]*VBAT_OV[1] else 'no trip'}")

# ================================================================ C03 ICHG ceilings
hdr("C03", "ICHG pin ceiling: ICHG = KICHG / RICHG (bq25756.pdf p.4 pin 9, p.23 Table 6-3, p.24)")
print("Inputs: R181 6.81k, R114 15.8k, R179 1.82k (0.1 %); NX138BKVL 0..5 ohm each; KICHG 48/50/52 A*kohm (p.8)")
def ichg_states():
    out = {}
    for name in ("no line (Pi dead)", "A pair (A1,A2,ICHG_A_EN)", "dock line (P1 or P2)"):
        rs = []
        for t in (-1, 1):
            for rds in NX_RDS:
                a = R181 * (1 + t * R_ICHG_T)
                b = R114 * (1 + t * R_ICHG_T)
                c = R179 * (1 + t * R_ICHG_T)
                if name.startswith("no line"):
                    r = a + b
                elif name.startswith("A pair"):
                    r = a + par(b, c + 4 * rds)
                else:
                    r = a + par(b, 2 * rds) if rds > 0 else a
                rs.append(r)
        out[name] = (min(rs), max(rs))
    return out
st = ichg_states()
ceil = {}
for name, (rmin, rmax) in st.items():
    imin, inom, imax = KICHG[0] / rmax, KICHG[1] / ((rmin + rmax) / 2), KICHG[2] / rmin
    ceil[name] = (imin, inom, imax)
    print(f"  {name:28s}: RICHG {rmin:.3f}..{rmax:.3f} k -> ICHG {imin:.2f} / {inom:.2f} / {imax:.2f} A;"
          f" precharge 20 % = {0.2*inom:.2f} A, ITERM 10 % = {0.1*inom:.3f} A (p.23 Table 6-3, p.26)")
print("  KICHG is characterised only at RICHG 10k / 5k / 3.33k (p.8): 22.6k and 8.44k are extrapolations (UNVERIFIED accuracy).")
dock = ceil["dock line (P1 or P2)"][2]
apair = ceil["A pair (A1,A2,ICHG_A_EN)"][2]
print(f"Ratios at the dock-line ceiling {dock:.2f} A: LF-H max 3.45 A -> {dock/LFH_MAX*100:.0f} %; wing 6.6 A (D-082) ->"
      f" {dock/WING_MAX_D082*100:.0f} %; wing 3.3 A (FACTS F2) -> {dock/WING_MAX_FACTS*100:.0f} %")
print(f"Ratios at the A-pair ceiling {apair:.2f} A into ONE A pack (other A path NTC-gated off is impossible: chain needs both;"
      f" but one A pack full/at CV): {apair/LFH_MAX*100:.0f} % of 3.45 A")
nol = ceil["no line (Pi dead)"][2]
print(f"Pi-dead ceiling {nol:.2f} A shared by A1+A2: if one A pack is already full -> {nol/LFH_MAX*100:.0f} % of 3.45 A, "
      f"{nol/LFH_STD*100:.0f} % of 2.25 A standard")

hdr("C04", "Pin RC filters: ICHG (none fitted) vs ILIM_HIZ (R138 + C135)")
print("Inputs: EVM fits 1.8k 5 % + 100 nF directly on ICHG and ILIM_HIZ (bq25756evm_ug.pdf p.17 R201/C201, R200/C202);")
print("        TI E2E 1451199: 'RC filter in parallel with the ILIM_HIZ and ICHG resistors when these resistors are greater than 5kohm'")
tau = 1.8e3 * 100e-9
print(f"  RC branch time constant 1.8k x 100 nF = {tau*1e6:.0f} us, corner {1/(2*math.pi*tau):.0f} Hz")
for name, (rmin, rmax) in st.items():
    print(f"  ICHG pin resistance {name}: {rmin:.2f}..{rmax:.2f} k  -> > 5 k: {'YES, RC recommended' if rmin > 5 else 'no'}")
print(f"  ILIM_HIZ: R117 {R117} k > 5 k -> RC recommended; R138 1.8k + C135 100 nF fitted on the pin: OK")
print("  R137/C134 (DNP) sit on CHG_ICHG_N behind R181 6.81k, not on pin 9: even fitted they do not reproduce the EVM pin RC.")

hdr("C05", "Input current limit ILIM_HIZ: IAC_MAX = KILIM / RILIM (bq25756.pdf p.29, KILIM p.9, RAC_SNS 2 mohm)")
lo, nom, hi = KILIM[0] / (R117 * 1.001), KILIM[1] / R117, KILIM[2] / (R117 * 0.999)
print(f"Inputs: R117 7.15k 0.1 %, R101 2 mohm. Result: {lo:.2f} / {nom:.2f} / {hi:.2f} A input;"
      f" at Vmp 36 V (ASSUMED) = {nom*PV_VMP:.0f} W > 200 W panel pair: limit only on fault")
print(f"  R101 dissipation at {hi:.2f} A: {hi**2*R101_SNS:.3f} W of 1 W rating")

hdr("C06", "ACUV / ACOV divider (R107 1M / R108 130k / R109 26.1k, 0.1 %), thresholds p.10")
def div_ratio(t1, t2, t3, node):
    a, b, c = R107 * (1 + t1 * 1e-3), R108 * (1 + t2 * 1e-3), R109 * (1 + t3 * 1e-3)
    return (b + c) / (a + b + c) if node == "uv" else c / (a + b + c)
for name, vref, node in (("ACUV (VAC_UV)", VREF_ACUV, "uv"), ("VACUV_DPM (MPPT floor)", VACUV_DPM, "uv"), ("ACOV (VAC_OV)", VREF_ACOV, "ov")):
    rs = [div_ratio(a, b, c, node) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    vlo, vhi = vref[0] / max(rs), vref[2] / min(rs)
    vn = vref[1] / div_ratio(0, 0, 0, node)
    print(f"  {name:24s}: {vlo:.2f} / {vn:.2f} / {vhi:.2f} V at VAC")
acov_lo = VREF_ACOV[0] / max(div_ratio(a, b, c, "ov") for a in (-1, 1) for b in (-1, 1) for c in (-1, 1))
print(f"Compare: cold Voc 52 V (ASSUMED, FACTS F4): margin to ACOV min = {acov_lo - PV_VOC_COLD:.2f} V;"
      f" above ACOV the converter does not start (open-circuit sun-up on a cold morning)")
print(f"  VAC abs max 85 V (p.6) vs cold Voc 52 V: {PV_VOC_COLD/VAC_ABSMAX*100:.0f} %; vs D206 TVS clamp VC 87.1 V: {TVS_VC/VAC_ABSMAX*100:.0f} %"
      " (VAC pin itself behind R182 10 ohm + C113 1 uF; ACP/ACN/SW1/Q101 are not filtered)")

hdr("C07", "Switching frequency (R118 133k 1 %)")
print(f"  bq25756.pdf p.12: RFSW 133k -> {FSW_133K[0]/1e3:.0f} / {FSW_133K[1]/1e3:.0f} / {FSW_133K[2]/1e3:.0f} kHz; ROC 200..600 kHz (p.7): OK")

# ================================================================ inductor
hdr("C08", "Inductor ripple and peak, buck mode: dI = VIN*D*(1-D)/(fsw*L) (bq25756.pdf p.60 eq.12), Ipk = IL + dI/2 (eq.11)")
print("Inputs: L 10 uH -20 % tol, further x0.8 at Isat (srp1265a.pdf p.1: 'Inductance drops 20 % at Isat'),")
print("        fsw min 212 kHz, VOUT 13.48 / 14.21 V (C01), IL = ICHG ceiling 7.64 A (C03), VIN = Vmp 36 V .. ACOV 53.5 V")
worst_pk = 0
for vin in (20.0, 36.0, 44.0, 53.5):
    for vout in (13.48, 14.21):
        d = vout / vin
        for lname, l in (("L-20%", L_NOM * 0.8), ("L-20% & sat-20%", L_NOM * 0.64)):
            di = vin * d * (1 - d) / (FSW_133K[0] * l)
            pk = dock + di / 2
            worst_pk = max(worst_pk, pk)
            if vout == 14.21:
                print(f"  VIN {vin:5.1f} V VOUT {vout:5.2f} D {d:.3f} {lname:16s}: dI {di:5.2f} A pp, Ipk {pk:5.2f} A, ripple ratio {di/dock*100:4.0f} %")
print(f"Result: worst Ipk {worst_pk:.2f} A vs Isat 15.5 A (25 C rating) -> margin {L_ISAT/worst_pk:.2f}x")
hdr("C09", "Inductor ripple, boost mode (VIN < VBAT): IL = IIN <= ILIM; dI = VIN*(1-VIN/VOUT)/(fsw*L)")
for vin in (9.0, 12.0):
    di = vin * (1 - vin / 14.21) / (FSW_133K[0] * L_NOM * 0.8)
    print(f"  VIN {vin:4.1f} V: IL = ILIM max {hi:.2f} A, dI {di:.2f} A pp, Ipk {hi+di/2:.2f} A")
hdr("C10", "Inductor time constant window and copper loss")
print("  bq25756.pdf p.60: L/DCR must be 0.05..1.26 uH/mohm")
for l, dcr in ((L_NOM * 0.8, L_DCR_MAX), (L_NOM, L_DCR_TYP), (L_NOM * 1.2, L_DCR_TYP)):
    print(f"    L {l*1e6:4.1f} uH / DCR {dcr*1e3:4.1f} mohm = {l*1e6/(dcr*1e3):.2f} uH/mohm -> {'OK' if 0.05 <= l*1e6/(dcr*1e3) <= 1.26 else 'OUT'}")
vin, vout = 53.5, 14.21
d = vout / vin
di = vin * d * (1 - d) / (FSW_133K[0] * L_NOM * 0.8)
irms = math.sqrt(dock**2 + di**2 / 12)
for tcoil in (25, 100):
    dcr = L_DCR_MAX * (1 + 0.00393 * (tcoil - 25))
    print(f"  Irms {irms:.2f} A (eq.20 p.63), DCR max at {tcoil} C {dcr*1e3:.1f} mohm (Cu tempco 0.393 %/C, textbook) -> P_cu {irms**2*dcr:.2f} W")
rise = 40 * (irms / L_IRMS) ** 2
print(f"  Temperature rise scaled from 'Irms 10 A = 40 C rise' (p.1): {rise:.0f} C -> {45+rise:.0f} C at 45 C ambient (core loss NOT included: UNVERIFIED, no core-loss data on file)")

# ================================================================ FETs
hdr("C11", "Q101..Q104 BSC070N10LS5 losses, buck mode (bq25756.pdf p.63-64 eq.18-34), Tj at 45 C ambient")
print("Inputs: Rds 8.5 mohm max @4.5 V (p.4) x temp factor; Qsw 9 nC typ; Qoss 54 nC max; Qrr 24 nC max; Vplt 3.2 V; RG 1.5 ohm max;")
print("        driver 3.4 ohm on / 1.0 ohm off (bq25756 p.13); VREGN 5.0 V; tdead 45 ns; VSD 1.1 V max; RthJA 50 C/W (6 cm2 1-layer, p.3)")
ion = (VREGN[1] - BSC_VPLT) / (R_DRV_ON + BSC_RG)
ioff = BSC_VPLT / (R_DRV_OFF + BSC_RG)
ton, toff = BSC_QSW / ion, BSC_QSW / ioff
print(f"  eq.27: Ion {ion:.3f} A, Ioff {ioff:.3f} A; eq.25: ton {ton*1e9:.1f} ns, toff {toff*1e9:.1f} ns")
for vin in (36.0, 44.0, 53.5):
    for ichg in (dock, ceil['no line (Pi dead)'][2]):
        for fsw in (FSW_133K[1], FSW_133K[2]):
            vout = 13.48
            d = vout / vin
            di = vin * d * (1 - d) / (fsw * L_NOM)
            iv, ip = ichg - di / 2, ichg + di / 2
            irms2 = ichg**2 + di**2 / 12
            kt = BSC_KT_125
            rds = BSC_RDS_45 * kt
            pcon_t = d * irms2 * rds
            piv = 0.5 * vin * max(iv, 0) * ton * fsw + 0.5 * vin * ip * toff * fsw
            pqoss = 0.5 * vin * BSC_QOSS * fsw
            ptop = pcon_t + piv + pqoss
            pcon_b = (1 - d) * irms2 * rds
            prr = vin * BSC_QRR * fsw
            pdead = BSC_VSD * max(iv, 0) * fsw * T_DEAD + BSC_VSD * ip * fsw * T_DEAD
            pbot = pcon_b + prr + pdead
            pq4 = ichg**2 * rds
            print(f"  VIN {vin:4.1f} ICHG {ichg:4.2f} fsw {fsw/1e3:3.0f}k: Q101 con {pcon_t:.2f}+IV {piv:.2f}+Qoss {pqoss:.2f} = {ptop:.2f} W"
                  f" -> Tj {45+ptop*BSC_RTHJA:.0f} C | Q102 con {pcon_b:.2f}+RR {prr:.2f}+dead {pdead:.2f} = {pbot:.2f} W -> Tj {45+pbot*BSC_RTHJA:.0f} C"
                  f" | Q104 (on, buck) {pq4:.2f} W -> Tj {45+pq4*BSC_RTHJA:.0f} C")
print("  NOTE: Qrr of the Q102 body diode is dissipated in Q101 in practice (eq.33 books it to the bottom FET); Tj uses RthJA 50 C/W,")
print("  the only figure on file; the 6-layer board's real RthJA is UNKNOWN (no thermal sim / IR image on file).")
print(f"  Vds: Q101/Q102 see VIN: cold Voc 52 V = {52/100*100:.0f} % of 100 V; TVS clamp 87.1 V = 87 %; Q103/Q104 see VOUT <= 15 V.")

hdr("C12", "Switch-node capacitance rule CSW < 160 / VIN nF (bq25756.pdf p.63)")
csw = 2 * BSC_COSS
print(f"  2 x Coss max 440 pF @50 V (bsc p.4) = {csw*1e9:.2f} nF (+ inductor winding C UNVERIFIED, snubbers DNP);"
      f" limit at 53.5 V = {160/53.5:.2f} nF -> {'OK' if csw*1e9 < 160/53.5 else 'FAIL'}")

hdr("C13", "Gate supply: REGN LDO power P = (VAC - VREGN) * (Qg * fsw * n + I_loads), SOA 1 W (bq25756.pdf p.21)")
iload = 5.0 / (R171 + R172) + 5.0 / (R146 + R147 + R148) + 2 * 5.0 / (R119 + 4e3) + 2 * 5.0 / 10e3 + 2 * 5.0 / R_PU
for n, vac in ((2, 53.5), (4, 16.0)):
    ig = BSC_QG * FSW_133K[2] * n
    p = (vac - VREGN[0]) * (ig + iload)
    print(f"  {n} FETs switching (buck at 53.5 V / buck-boost near 16 V), Qg 20 nC max @ 288 kHz: Igate {ig*1e3:.1f} mA + REGN loads {iload*1e3:.1f} mA"
          f" (TS divider, comparator string, NTC dividers at ~4k NTC, I2C pull-ups low, R177/R178) at VAC {vac} V -> {p:.2f} W")
print("  IREGN limit >= 70 mA (p.9): OK. U101 Tj rise at 0.7 W x RthJA 29.4 = {:.0f} C (plus driver losses)".format(0.7 * RTHJA_U101))

hdr("C14", "Bootstrap and decoupling")
print(f"  BTST droop per cycle Qg/Cbst = 20 nC / 100 nF = {20e-9/100e-9:.2f} V (C118/C119 100 nF, EVM 100 nF p.15)")
print("  C118/C119 CC0603KRX7R9BB104 = Yageo 50 V code '9' (netlist Spec field '100 nF 50 V'); Value field says 25 V: data mismatch only.")
print("  DRV_SUP C121 / REGN C120 4.7 uF 25 V X7R 0805 at 5 V: DC-bias derating UNVERIFIED (no curve on file); requirement 4.7 uF (p.7)")
print("  VAC C113 1 uF 100 V 1206 at 36..53 V: DC-bias derating UNVERIFIED; requirement CVAC >= 1 uF (p.7)")

hdr("C15", "Bulk capacitance after derating, CIN / COUT >= 80 uF (bq25756.pdf p.7) and ripple current")
cin_poly = 8 * 15e-6 * 0.8
cin_cer = 8 * 2.2e-6 * 0.5
print(f"  CIN: 8 x 100SXV15M 15 uF -20 % = {cin_poly*1e6:.0f} uF (polymer: no DC bias) + 8 x 2.2 uF X7R at 50 % (ASSUMED) = {cin_cer*1e6:.1f} uF"
      f" -> {(cin_poly+cin_cer)*1e6:.0f} uF; 4 of the 8 polymers sit on PV_POS, upstream of R101 (TI p.61: split equally: OK)")
cout = 4 * 39e-6 * 0.8 + 4 * 3.8e-6
print(f"  COUT: 4 x 35SVPF39M 39 uF -20 % + 4 x 3.8 uF (netlist value field at 14.6 V) = {cout*1e6:.0f} uF (2 polymers each side of R102)")
for vin in (36.0, 53.5):
    d = 13.48 / vin
    icin = dock * math.sqrt(d * (1 - d))
    print(f"  ICIN rms at VIN {vin} V, {dock:.2f} A (eq.13 p.61) = {icin:.2f} A; 100SXV15M rating 2.35 A each (oscon_sxv p.1 line 'E12 730 2350')")
vin = 9.0
d = 1 - vin / 14.21
iout = hi * vin / 14.21
icout = iout * math.sqrt(d / (1 - d))
print(f"  Boost VIN 9 V, IIN {hi:.2f} A: IOUT {iout:.2f} A, ICOUT rms {icout:.2f} A vs 35SVPF39M 2.8 A each (oscon_svpf p.1)")
print("  Q101+Q104 short fault: CHG_OUT/CHG_BAT -> VIN up to 52 V: 35 V polymers C127/C137/C128/C138 at 149 %; 50 V X7R C122..C125 at 104 %")

hdr("C16", "Shunts and barrier: dissipation and drop at the dock-line ceiling")
print(f"  R102 5 mohm at {dock:.2f} A: {dock**2*R102_SNS:.2f} W of 1 W; R101 2 mohm at {hi:.2f} A: {hi**2*R101_SNS:.2f} W")
rbar = JP101_R + 2 * Q_BARRIER_RDS * BSC_KT_100
print(f"  JP101 + Q108 + Q109 ({rbar*1e3:.1f} mohm hot) at {dock:.2f} A: drop {dock*rbar*1e3:.0f} mV, loss {dock**2*rbar:.2f} W;"
      " FB senses CHG_BAT upstream of this drop (packs see less: safe side)")

# ================================================================ TS
hdr("C17", "TS pin fixed divider R171 10.0k / R172 12.7k (1 %) vs JEITA thresholds (bq25756.pdf p.11)")
rs = [R172 * (1 + b * 0.01) / (R171 * (1 + a * 0.01) + R172 * (1 + b * 0.01)) * 100 for a in (-1, 1) for b in (-1, 1)]
print(f"  TS = {min(rs):.2f} .. {R172/(R171+R172)*100:.2f} .. {max(rs):.2f} % of REGN; T2 (cool) 66.95..68.25 %, T3 (warm) 44.75..46.05 %"
      " -> always in the normal band; the charger's own TS protection never acts")

# ================================================================ NTC windows
hdr("C18", "A-pack NTC windows U104 (A1) / U102 (A2): trip temperatures")
print("Inputs: REGN-ratiometric; node = REGN*Rb/(Rt+Rb), Rt 9.09k 1 %, Rb = Rpar || (2.2k + NTC + 22R), Rpar 226k (A1) / 182k+44.2k (A2);")
print("        string R146 16.2k / R147 16.9k / R148 26.7k 0.1 %; input 47k, hysteresis 6.8M from EN (pull-up R177/R178 100k);")
print("        TLV7022 VIO +/-8 mV max, VHYS 2..15 mV (tlv7022.pdf p.8); NTC 10k at 25 C, B UNVERIFIED (pack thermistor not on file):")
def ntc(tc, b):
    return 10e3 * math.exp(b * (1 / (tc + 273.15) - 1 / 298.15))
def solve_t(target_ratio, rt, rpar, b, rising_ratio_when_cold=True):
    lo, hi_ = -40.0, 100.0
    for _ in range(80):
        mid = (lo + hi_) / 2
        rb = par(rpar, R141 + ntc(mid, b) + R152)
        r = rb / (rt + rb)
        if r > target_ratio:
            lo = mid
        else:
            hi_ = mid
    return (lo + hi_) / 2
s = R146 + R147 + R148
cold_tap = (R147 + R148) / s
hot_tap = R148 / s
rth_cold = par(R146, R147 + R148)
rth_hot = par(R146 + R147, R148)
print(f"  string taps: cold {cold_tap*100:.3f} %, hot {hot_tap*100:.3f} % of REGN; tap source impedance {rth_cold/1e3:.1f}k / {rth_hot/1e3:.1f}k")
for b in (3380, 3435, 3950):
    rows = []
    for rt_t in (-1, 0, 1):
        for rp_t in (-1, 0, 1):
            for vio in (-8e-3, 0, 8e-3):
                for regn in (VREGN[0], VREGN[2]):
                    rt = R119 * (1 + rt_t * 0.01)
                    rp = R120 * (1 + rp_t * 0.01)
                    # cold comparator, output high (enabled): COLDF raised by hysteresis
                    rs_c = R_IN + rth_cold
                    v_coldf_en = cold_tap * regn + (regn - cold_tap * regn) * rs_c / (rs_c + R_HYST + R_PU)
                    cold_trip = (v_coldf_en + vio) / regn
                    # hot comparator, output high: INB = node + (regn-node)*47k/(47k+6.8M+100k) ~ node*(1-k)+regn*k
                    k = R_IN / (R_IN + R_HYST + R_PU)
                    hot_trip = (hot_tap - k + vio / regn) / (1 - k)
                    tc = solve_t(cold_trip, rt, rp, b)
                    th = solve_t(hot_trip, rt, rp, b)
                    rows.append((tc, th))
    tcs = [r[0] for r in rows]
    ths = [r[1] for r in rows]
    nom_c = solve_t(cold_tap, R119, R120, b)
    nom_h = solve_t(hot_tap, R119, R120, b)
    print(f"  B{b}: cold cut nominal {nom_c:5.1f} C (worst {min(tcs):5.1f}..{max(tcs):5.1f}); hot cut nominal {nom_h:5.1f} C (worst {min(ths):5.1f}..{max(ths):5.1f})")
ratio_open = R120 / (R119 + R120)
rb_short = par(R120, R141 + R152)
print(f"  Open NTC lead: node {ratio_open*100:.1f} % (> cold tap: charging OFF = fail-safe); shorted NTC: node {rb_short/(R119+rb_short)*100:.1f} % (< hot tap: OFF)")
print("  Window requirement: LiFePO4 charge 0..45 C (pack datasheets, designer summary; LF-H UNVERIFIED). Leakage of D105/D106"
      " (2 uA max each at 25 C, bzt52c p.2 / bat54 p.2) x node impedance ~4.6k = ~18 mV = ~0.4 % of REGN: shifts the trips ~1 C.")

# ================================================================ CE
hdr("C19", "CE pin (pin 7): VIL 0.4 V / VIH 1.3 V (bq25756.pdf p.13), abs max 6 V (p.6)")
for vbs in (10.0, 13.3, 15.6):
    v_fit = vbs * par(R159, R122) / (R142 + par(R159, R122))
    v_out = vbs * R159 / (R142 + R159)
    print(f"  VBAT_SYS {vbs:4.1f} V: JP102 fitted CE = {v_fit:.3f} V (charge enabled); JP102 out CE = {v_out:.2f} V (disabled)")

# ================================================================ OV barrier
hdr("C20", "OV barrier U105 LM74800: trip = V(OVR) * (R164 + R165) / R165 (lm7480-q1.pdf p.5)")
rr = [((R164 * (1 + a * 1e-3)) + R165 * (1 + b * 1e-3)) / (R165 * (1 + b * 1e-3)) for a in (-1, 1) for b in (-1, 1)]
print(f"  trip {LM_OVR[0]*min(rr):.2f} / {LM_OVR[1]*(R164+R165)/R165:.2f} / {LM_OVR[2]*max(rr):.2f} V;"
      f" release {LM_OVF[0]*min(rr):.2f} / {LM_OVF[1]*(R164+R165)/R165:.2f} / {LM_OVF[2]*max(rr):.2f} V")
print(f"  vs absorb worst high {res['absorb'][4]:.2f} V (C01): no nuisance trip if release min > absorb max: "
      f"{'OK' if LM_OVF[0]*min(rr) > res['absorb'][4] else 'CONFLICT'}; vs wing PCM 15.5 V: trip min {LM_OVR[0]*min(rr):.2f} V is ABOVE the lowest PCM trip"
      f" ({4*WING_OV_CELL[0]:.2f} V) -> the barrier is a backstop for a runaway charger, not a pack-OV guard")

# ================================================================ I2C
hdr("C21", "I2C addresses on I2C_A (one bus through U106)")
print("  BQ25756 0x6B (bq25756.pdf p.35); ADS1115 ADDR=GND 0x48 (ads1115.pdf p.20); INA237 A1=A0=GND 0x40 (ina237.pdf p.18 Table 7-2);")
print("  PAC1954 ADDRSEL=GND 0x10 (pac195x.pdf DS page 33 Table 6-1). No collision.")
print("  A-side pull-ups R174/R175 10k to REGN 5 V: 0.5 mA sink; BQ25756 VIH 1.3 V; TCA9517A A-side VCCA 0.9..5.5 V (tca9517a.pdf p.5)")

# ================================================================ C22 Kelvin error on ACN
hdr("C22", "ACN sense trace shares input current (layout, kicad/dome-a-core/dome-a-core.kicad_pcb, read-only parse)")
print("Facts from the board file: R104.1 sense runs In2.Cu to via (193.61, 55.45); from that via F.Cu 0.25 mm x 2.60 mm to the inner")
print("  edge of R101.2 (196.21, 55.45) AND F.Cu 0.30 mm x 1.40 mm to Q101 pad 8 (192.21, 55.45), which sits in CHG_VIN F.Cu zone 1.")
print("  The main current R101.2 -> Q101 drain flows in the pour; the trace pair is a parallel path. Outer copper 2 oz = 70 um (FACTS F11).")
rho, t = 1.72e-8, 70e-6
r1 = rho * 2.60e-3 / (0.25e-3 * t)
r2 = rho * 1.40e-3 / (0.30e-3 * t)
print(f"  R(segment to R101.2) = {r1*1e3:.2f} mohm, R(segment to Q101.8) = {r2*1e3:.2f} mohm (rho 1.72e-8 ohm m, textbook)")
for rpour in (0.3e-3, 1.0e-3):
    frac = rpour / (rpour + r1 + r2)
    err = frac * r1 / R101_SNS
    print(f"  pour R101.2->Q101.8 {rpour*1e3:.1f} mohm (UNKNOWN, assumed): trace carries {frac*100:.0f} % of IIN; ACN reads low by"
          f" IIN*{frac*r1*1e3:.2f} mohm = {err*100:.0f} % of the 2 mohm sense signal -> input limit acts {err*100:.0f} % early")
