#!/usr/bin/env python3
"""Calcs for the harsh audit, block B1_pv_entry, run 1 (independent reviewer, 18 Dec 2026).

Every input names its source. Datasheet paths are relative to ~/dome-a-pcb/refs/datasheets/.
Values marked UNVERIFIED have no datasheet on file. Run: python3 audit/tools/calcs_B1_pv_entry_run1.py
Each printed line starts with a tag [Cn] that the review cites.
"""
import math

def p(tag, msg):
    print(f"[{tag}] {msg}")

# ---------------------------------------------------------------- C1 string Voc
# Voc at 25 C: FACTS F4 says ~44 V (owner round figure); state/calcs/pv_cold_voc.md says 46.0 V (D-004).
# Temperature coefficient: -0.35 %/C, UNVERIFIED (no panel datasheet on file; R-002).
TC = -0.0035
p("C1", "Voc(T) = Voc25 * (1 + TC*(T-25)), TC = -0.35 %/C UNVERIFIED (no panel datasheet)")
for voc25 in (44.0, 46.0):
    for T in (25, 18, 15, -10):
        p("C1", f"  Voc25={voc25:.1f} V, cell T={T:>3} C -> Voc = {voc25*(1+TC*(T-25)):.2f} V")
VOC_DESIGN = 52.0
VOC_SALONGA = 46.0*(1+TC*(18-25))   # worst of the two bases at the 18 C site minimum
p("C1", f"Design cold Voc (FACTS F4) = {VOC_DESIGN} V; Salonga 18 C worst basis = {VOC_SALONGA:.2f} V")

# ---------------------------------------------------------------- C2 TVS model
# 5.0smdj_brightking.pdf p.3: 5.0SMDJ54A/CA VRWM 54 V, VBR 60.0-66.3 V @1 mA, VC 87.1 V @ IPP 57.5 A, IR 2 uA @VRWM.
# p.4 Fig.2: IPP derates linearly 100 % at 25 C -> 0 % at 150 C.
VRWM, VBRmin, VBRmax, VC, IPP = 54.0, 60.0, 66.3, 87.1, 57.5
Rd = (VC - VBRmax)/IPP      # linear model, worst part (max VBR reaches VC at IPP)
p("C2", f"5.0SMDJ54: Rd = (VC - VBRmax)/IPP = ({VC}-{VBRmax})/{IPP} = {Rd:.4f} ohm (linear model, p.3 single point)")
p("C2", f"Stand-off margin at design Voc 52 V: {VRWM-VOC_DESIGN:.2f} V; at Salonga {VOC_SALONGA:.2f} V: {VRWM-VOC_SALONGA:.2f} V")
p("C2", f"VC/VRWM = {VC/VRWM:.3f}; VC at full IPP = {VC} V vs BQ25756 VAC/ACP/ACN abs max 85 V (bq25756.pdf p.6): over by {VC-85:.1f} V ({100*VC/85:.1f} %)")
def ipp_derate(Ta):
    return max(0.0, 1 - (Ta-25)/125.0) if Ta > 25 else 1.0
for Ta in (25, 50, 60, 85):
    p("C2", f"  IPP derated at Ta={Ta} C (Fig.2 p.4) = {IPP*ipp_derate(Ta):.1f} A per part")
# one part: current at which V reaches a limit (worst part, VBRmax)
for lim, who in ((85.0, "BQ25756 VAC/ACP/ACN abs max"), (100.0, "Q201 VDS / D207 VR / D110-112 VR / polymer rated V")):
    p("C2", f"  one part, VBRmax: I at {lim} V ({who}) = {(lim-VBRmax)/Rd:.1f} A")
# two parts in parallel, worst spread (one VBRmin, one VBRmax, same Rd)
I_lo_rating = IPP                  # low part hits its own IPP first
V_at = VBRmin + Rd*I_lo_rating
I_hi = (V_at - VBRmax)/Rd
p("C2", f"  D201||D204 worst spread: low part at its {IPP} A rating when V = {V_at:.1f} V, high part {I_hi:.1f} A, total {IPP+I_hi:.1f} A")
I85_both_max = 2*(85-VBRmax)/Rd
p("C2", f"  D201||D204 both at VBRmax: total I at 85 V = {I85_both_max:.1f} A ({I85_both_max/2:.1f} A each, under {IPP} A)")
for Ta in (50, 60, 85):
    ipp_t = IPP*ipp_derate(Ta)
    V_t = VBRmin + Rd*ipp_t; I_hi_t = max(0,(V_t-VBRmax)/Rd)
    p("C2", f"  same pair at Ta={Ta} C (IPP {ipp_t:.1f} A, VBR tempco NOT ON FILE, ignored): rating-limited total {ipp_t+I_hi_t:.1f} A at {V_t:.1f} V")
# surge energy into the bulk before the TVS conducts (C101-C107, C160 = 8 x 15 uF, p.2 of oscon_sxv: 15 uF +/-20 %)
Cbulk = 8*15e-6*0.8
for v0 in (36.0, 44.0, 52.0):
    q = Cbulk*(VBRmin - v0)
    p("C2", f"  bulk {Cbulk*1e6:.0f} uF (min) from {v0} V to VBRmin {VBRmin} V absorbs {q*1e3:.2f} mC (= a {q/1e-3:.2f} A x 1 ms pulse)")
# per-cap share when the TVS is clamping is not computable (needs ESR/ESL + layout); rapid-charge limit 10 x 2.35 A = 23.5 A (oscon_sxv p.2, p.5 1.4)
for Isurge in (57.5, 100, 200):
    p("C2", f"  surge {Isurge} A spread equally over 8 polymers before clamp = {Isurge/8:.1f} A each vs OS-CON rapid-charge limit 23.5 A")

# ---------------------------------------------------------------- C3 part stress on the PV node
p("C3", "Part stress at design Voc 52 V and at the 87.1 V clamp (ratings from the cited datasheets)")
gate_clamp = 12.7  # BZT52C12 VZ max at 5 mA, bzt52c_jscj.pdf p.2
rows = [
    ("U101 VAC/ACP/ACN (abs max)", 85.0, 1.0, "bq25756.pdf p.6"),
    ("U101 VAC (rec. operating max)", 70.0, 1.0, "bq25756.pdf p.7"),
    ("C101-C107, C160 100SXV15M", 100.0, 1.0, "oscon_sxv p.2 (no surge V above rated: p.4)"),
    ("C113/C114/C116/C117 GCJ 100 V", 100.0, 1.0, "murata_GCJ_series p.? rated 100 Vdc"),
    ("D207 FSV12100V VR", 100.0, 1.0, "fsv12100v.pdf p.1"),
    ("D110-D112 PMEG10010ELR VR", 100.0, 1.0, "pmeg10010elr.pdf p.1"),
    ("D203 BAS21 VR (K at PV_POS, A at gate)", 200.0, None, "bas21.pdf p.3"),
    ("R201 CRCW1206-HP Umax (PV - gate)", 200.0, None, "crcw-hp.pdf p.1"),
    ("R107 TNPW1206 Umax", 200.0, 1000/1156.1, "vishay_tnpw_e3.pdf p.1"),
    ("Q201 VDS (night/reverse, via D205)", 100.0, 1.0, "bsc070n10ls5.pdf p.4"),
]
for name, rating, frac, src in rows:
    for V in (52.0, 87.1):
        if name.startswith("D203") or name.startswith("R201"):
            v = V - 11.0 if name.startswith("R201") else V - 12.0
        else:
            v = V*frac
        p("C3", f"  {name:42s} at {V:5.1f} V node: {v:6.2f} V = {100*v/rating:5.1f} % of {rating} V ({src})")
p("C3", f"  Q201 VGS max = D202 VZ max {gate_clamp} V vs +/-20 V (bsc070n10ls5 p.3) = {100*gate_clamp/20:.0f} %")
p("C3", f"  ACUV pin at 87.1 V = {87.1*156.1/1156.1:.2f} V; ACOV pin = {87.1*26.1/1156.1:.2f} V (abs max 85 V)")

# ---------------------------------------------------------------- C4 F201
# littelfuse_451_453.pdf p.2: 10 A, 125 V, interrupting 50 A @125 VDC / 400 A @32 VDC, melting I2t 26.46 A2s (at 8 ms)
# p.3: 'standard derating of 25 % for continuous operation' + temperature re-rating curve (read from the graph: ~110 % at -60 C,
# ~100 % at 25 C, ~91 % at 125 C; straight line, READ FROM GRAPH)
def rerate(T):
    return 1.0 + (-0.19/185.0)*(T-25)
for T in (25, 40, 50, 60):
    p("C4", f"F201 continuous limit at {T} C = 10 A x 0.75 x {rerate(T):.3f} = {10*0.75*rerate(T):.2f} A")
for I, why in ((6.0, "Isc ASSUMED (F4)"), (7.5, "Isc x 1.25 irradiance factor (UNVERIFIED rule of thumb)"), (7.47, "ILIM max with R101 tol (sheet 04 note 3)")):
    p("C4", f"  through-current {I} A ({why}) = {100*I/(10*0.75*rerate(50)):.0f} % of the 50 C continuous limit")
tau = 1e-3/math.log(2)
for I in (57.5, 98.0, 120.0):
    i2t = I*I*tau/2
    p("C4", f"  10/1000 us pulse {I} A: I2t = I^2*tau/2, tau = 1 ms/ln2 = {tau*1e3:.3f} ms -> {i2t:.2f} A2s = {100*i2t/26.46:.0f} % of melting I2t 26.46")
p("C4", "  PV-sourced fault current is capped at Isc (~6 A) < 10 A rating: F201 cannot open on ANY PV-fed short (physics, not a calc)")

# ---------------------------------------------------------------- C5 ACUV / ACOV
# bq25756.pdf p.20 eq.1, eq.2; p.8: VREF_ACOV 1.184/1.2/1.206 V rising; VREF_ACUV 1.095/1.1/1.106 V falling; hyst 50 mV typ;
# p.10: VACUV_DPM 1.198/1.210/1.222 V. R107 1M, R108 130k, R109 26.1k, all 0.1 %. TCR: TNPW +/-25 ppm/K (vishay_tnpw_e3 p.1);
# RT0603 ...BRD...: TCR code not decoded from the file -> +/-50 ppm/K assumed (yageo_rt_2004 Table 3 lists +/-25 and +/-50).
R1, R2, R3 = 1000e3, 130e3, 26.1e3
def acov(r1, r2, r3, vref): return vref*(r1+r2+r3)/r3
def acuv(r1, r2, r3, vref): return vref*(r1+r2+r3)/(r2+r3)
import itertools
def corners(tol_t):
    res_ov, res_uv, res_dpm = [], [], []
    for s1, s2, s3 in itertools.product((-1, 1), repeat=3):
        r1 = R1*(1+s1*(0.001+tol_t)); r2 = R2*(1+s2*(0.001+tol_t)); r3 = R3*(1+s3*(0.001+tol_t))
        for v in (1.184, 1.206): res_ov.append(acov(r1, r2, r3, v))
        for v in (1.095, 1.106): res_uv.append(acuv(r1, r2, r3, v))
        for v in (1.198, 1.222): res_dpm.append(acuv(r1, r2, r3, v))
    return res_ov, res_uv, res_dpm
p("C5", f"Nominal: ACOV = 1.2*(R1+R2+R3)/R3 = {acov(R1,R2,R3,1.2):.2f} V; ACUV = 1.1*(R1+R2+R3)/(R2+R3) = {acuv(R1,R2,R3,1.1):.2f} V; "
         f"floor (VACUV_DPM 1.21) = {acuv(R1,R2,R3,1.21):.2f} V")
for label, tt in (("0.1 % only", 0.0), ("0.1 % + 50 ppm/K x 60 K", 50e-6*60)):
    ov, uv, dpm = corners(tt)
    p("C5", f"  {label}: ACOV trip {min(ov):.2f}..{max(ov):.2f} V; release (x1.15/1.2, typ hyst) {min(ov)*1.15/1.2:.2f}..{max(ov)*1.15/1.2:.2f} V; "
             f"ACUV trip {min(uv):.2f}..{max(uv):.2f} V; floor {min(dpm):.2f}..{max(dpm):.2f} V")
ov, uv, dpm = corners(50e-6*60)
p("C5", f"  ACOV min {min(ov):.2f} V minus design cold Voc {VOC_DESIGN} V = {min(ov)-VOC_DESIGN:+.2f} V; minus 51.64 V = {min(ov)-51.64:+.2f} V; "
         f"minus Salonga {VOC_SALONGA:.2f} V = {min(ov)-VOC_SALONGA:+.2f} V")
p("C5", f"  ACOV max {max(ov):.2f} V vs TVS VRWM 54 V: {54-max(ov):+.2f} V; vs VBRmin 60 V: {60-max(ov):+.2f} V; vs abs max 85 V: {85-max(ov):+.2f} V")
p("C5", "  R182 drop shifts the PV_POS-referred thresholds up by I_VAC x 10 ohm: 1 mA (IQ_VAC max p.8) -> +0.01 V; 24 mA switching (designer figure) -> +0.24 V")
p("C5", f"  Divider current at 52 V = {52/(R1+R2+R3)*1e6:.1f} uA")

# ---------------------------------------------------------------- C6 Q201 with PV_POS shorted to GND
# bsc070n10ls5.pdf p.8 Diagram 12: VSD at IF = 6 A READ FROM GRAPH: ~0.77 V typ / ~0.88 V max at 25 C, ~0.62 / ~0.73 V at 150 C.
# p.3 Table 3: RthJA 50 K/W (6 cm2, one layer 70 um). Tj max 150 C (p.3).
for I in (6.0, 7.5):
    for vsd, lab in ((0.62, "150C typ"), (0.77, "25C typ"), (0.88, "25C max")):
        P = I*vsd
        for rth in (50.0, 30.0):
            p("C6", f"Q201 body diode, I={I} A, VSD={vsd} V ({lab}, graph) -> P = {P:.2f} W; RthJA {rth:.0f} K/W -> rise {P*rth:.0f} K; Tj at 45 C ambient = {45+P*rth:.0f} C (max 150)")
# channel on, normal running (p.4 RDS(on) 8.5 mohm max @4.5 V; Diagram 9 x ~1.65 at 125 C read by designer; 1.65 not re-read)
for I in (6.0, 7.47):
    p("C6", f"Q201 channel at {I} A: {I*I*8.5e-3:.2f} W (8.5 mohm, 25 C) .. {I*I*14e-3:.2f} W (14 mohm hot)")

# ---------------------------------------------------------------- C7 proposed TVS change
# 5.0smdj_brightking.pdf p.3: 5.0SMDJ51A/CA VRWM 51 V, VBR 56.70-62.70 V, VC 82.4 V @ 60.7 A; 5.0SMDJ48A/CA VRWM 48, VBR 53.3-58.9, VC 77.4 @ 64.7 A
for name, vrwm, vbrmin, vbrmax, vc, ipp in (("5.0SMDJ51", 51.0, 56.7, 62.7, 82.4, 60.7), ("5.0SMDJ48", 48.0, 53.3, 58.9, 77.4, 64.7)):
    rd = (vc-vbrmax)/ipp
    I85 = (85-vbrmax)/rd
    lowV = vbrmin + rd*ipp; I_hi = (lowV - vbrmax)/rd
    p("C7", f"{name}: VC {vc} V @ {ipp} A = {100*vc/85:.1f} % of 85 V; one part reaches 85 V at {I85:.1f} A; pair worst spread rating-limited at {ipp+I_hi:.1f} A, {lowV:.1f} V;"
             f" stand-off margin vs Salonga {VOC_SALONGA:.2f} V = {vrwm-VOC_SALONGA:+.2f} V, vs 51.64 V = {vrwm-51.64:+.2f} V; 100 V parts at clamp {100*vc/100:.0f} %")
# new ACOV divider for the 51 V part: target ACOV ~49.5 V nominal, ACUV ~8.15 V; R1 = 1 M fixed
for r2, r3 in ((127e3, 28.0e3), (130e3, 28.0e3), (127e3, 28.7e3)):
    def cc(tt=50e-6*60):
        o=[]; u=[]
        for s1, s2, s3 in itertools.product((-1, 1), repeat=3):
            a=R1*(1+s1*(0.001+tt)); b=r2*(1+s2*(0.001+tt)); c=r3*(1+s3*(0.001+tt))
            o += [acov(a,b,c,1.184), acov(a,b,c,1.206)]; u += [acuv(a,b,c,1.095), acuv(a,b,c,1.106)]
        return o, u
    o, u = cc()
    p("C7", f"  divider 1M / {r2/1e3:.0f}k / {r3/1e3:.1f}k: ACOV {min(o):.2f}..{max(o):.2f} V (needs > {VOC_SALONGA:.2f} and < 51.0), ACUV {min(u):.2f}..{max(u):.2f} V")

# ---------------------------------------------------------------- C8 ACP-ACN offset from D111/D112 leakage
# pmeg10010elr.pdf p.5: IR 150 nA max @100 V 25 C; 500 uA max @100 V 125 C. 85 C max NOT ON FILE.
for dI, lab in ((150e-9, "25 C max"), (500e-6, "125 C max, one diode, other zero")):
    dv = 10*dI
    p("C8", f"ACP-ACN offset = 10 ohm x dI = 10 x {dI:.1e} = {dv*1e3:.4f} mV -> {dv/2e-3:.3f} A input-current error at 2 mohm ({lab})")

# ---------------------------------------------------------------- C9 MPPT off (no Pi) at low irradiance
# p.20: below the ACUV DPM point the charger regulates VAC at the floor; floor 8.86..9.07 V (C5). Vmp ~36 V (F4, ASSUMED).
for vmp in (36.0,):
    p("C9", f"Operating at the ~9 V floor instead of Vmp {vmp} V: harvest ~ 9/{vmp} x (Isc(G)/Imp(G)) ~ {9/vmp/0.94:.2f} of MPP power (Imp/Isc ~0.94 UNVERIFIED)")

# ---------------------------------------------------------------- C10 J201
# molex_ps-45750-001-001_minifit_plus_hcs.pdf p.9: wire-to-board, dual row 6 circuits, 16 AWG: 10 A, all circuits powered, 30 C rise
for I in (6.0, 7.47, 7.5):
    p("C10", f"J201 at {I} A = {100*I/10:.0f} % of the 10 A W-T-B 6-circuit 16 AWG rating (only 2 of 6 circuits loaded: conservative)")

# ---------------------------------------------------------------- C11 hot plug overshoot bound (PV is a current source)
# Cable inductance UNVERIFIED: 0.6 uH/m loop assumed for 80 m paired 10 AWG = 48 uH. Bulk 120 uF nominal.
L, C = 0.6e-6*80, 120e-6
Z0 = math.sqrt(L/C)
for Isc in (6.0, 7.5):
    p("C11", f"Hot plug: inductor current <= Isc {Isc} A; overshoot <= Isc*Z0 = {Isc}*{Z0:.2f} = {Isc*Z0:.1f} V over Voc -> {52+Isc*Z0:.1f} V at 52 V Voc "
              f"(L ASSUMED 48 uH); ring half-period {math.pi*math.sqrt(L*C)*1e3:.2f} ms vs ACOV deglitch 0.1 ms (p.14)")
