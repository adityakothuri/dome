#!/usr/bin/env python3
"""Calcs for audit block B1_pv_entry, run 2 (independent reviewer, 18 Dec 2026).

Every calc prints its inputs, the equation, the source and the result.
Datasheet values are quoted with file + PDF page. Values marked ASSUMED have no
document on file. Run:  python3 audit/tools/calcs_B1_pv_entry_run2.py
"""
import math

OUT = []


def p(tag, text):
    line = f"[{tag}] {text}"
    OUT.append(line)
    print(line)


def hdr(t):
    print()
    print("=" * 78)
    print(t)
    print("=" * 78)


# ---------------------------------------------------------------------------
hdr("C1  ACUV / ACOV window with tolerance (bq25756.pdf p.8 VREF_ACUV/ACOV, p.10 VACUV_DPM, p.20 eq.1/2)")
R1, R2, R3 = 1.0e6, 130e3, 26.1e3            # R107, R108, R109 (netlist, all 0.1 %)
tol = 0.001
VREF_ACOV = (1.184, 1.2, 1.206)               # p.8
VREF_ACUV = (1.095, 1.1, 1.106)               # p.8
VACUV_DPM = (1.198, 1.210, 1.222)             # p.10
HYS = 0.050                                    # p.8 typ only (both comparators)


def ov(v, a, b, c):
    return v * (a + b + c) / c


def uv(v, a, b, c):
    return v * (a + b + c) / (b + c)


corners = []
for s1 in (-1, 1):
    for s2 in (-1, 1):
        for s3 in (-1, 1):
            corners.append((R1 * (1 + s1 * tol), R2 * (1 + s2 * tol), R3 * (1 + s3 * tol)))
acov = [ov(v, *c) for v in (VREF_ACOV[0], VREF_ACOV[2]) for c in corners]
acuv = [uv(v, *c) for v in (VREF_ACUV[0], VREF_ACUV[2]) for c in corners]
dpm = [uv(v, *c) for v in (VACUV_DPM[0], VACUV_DPM[2]) for c in corners]
p("C1.1", f"ACOV trip  = VREF_ACOV*(R1+R2+R3)/R3 : nom {ov(1.2, R1, R2, R3):.2f} V, min {min(acov):.2f} V, max {max(acov):.2f} V")
p("C1.2", f"ACOV release (typ hys 50 mV) nom {ov(1.2-HYS, R1, R2, R3):.2f} V (hysteresis is typ only, no min on file)")
p("C1.3", f"ACUV trip  = VREF_ACUV*(R1+R2+R3)/(R2+R3): nom {uv(1.1, R1, R2, R3):.2f} V, min {min(acuv):.2f}, max {max(acuv):.2f} V")
p("C1.4", f"VDPM floor = VACUV_DPM*(R1+R2+R3)/(R2+R3): nom {uv(1.21, R1, R2, R3):.2f} V, min {min(dpm):.2f}, max {max(dpm):.2f} V")
Idiv = 52 / (R1 + R2 + R3)
p("C1.5", f"Divider current at 52 V = {Idiv*1e6:.1f} uA; R107 voltage at 52 V = {52*R1/(R1+R2+R3):.1f} V, at 87.1 V = {87.1*R1/(R1+R2+R3):.1f} V (TNPW1206 operating voltage 200 V, vishay_tnpw_e3.pdf p.1)")
p("C1.6", f"ACUV pin at 87.1 V = {87.1*(R2+R3)/(R1+R2+R3):.2f} V, ACOV pin = {87.1*R3/(R1+R2+R3):.2f} V (abs max 85 V, p.6): OK")
# VAC is sensed AFTER R182 (10 ohm). Pin current shifts the trip referred to PV_POS.
for i_vac in (1e-3, 11e-3, 21e-3):
    p("C1.7", f"R182 drop at I_VAC {i_vac*1e3:.0f} mA = {10*i_vac*1e3:.0f} mV -> thresholds referred to PV_POS shift up by that amount")
cold_voc = 51.64   # state/calcs/pv_cold_voc.md, ASSUMED panel data (no panel datasheet on file)
vmp_site, imp_over_isc = 36.0, 0.92   # Vmp from FACTS F4 (ASSUMED); Imp/Isc ratio ASSUMED (no panel datasheet)
ratio = max(dpm) / (vmp_site * imp_over_isc)
p("C1.10", f"No-firmware (EN_MPPT=0 at POR, p.45; VAC_DPM reg at minimum code, p.29) and panel Pmax below demand: input held at the ACUV floor {max(dpm):.2f} V on the current-source side; P(floor)/Pmp ~ Vfloor*Isc/(Vmp*Imp) = {ratio*100:.0f} % (panel shape ASSUMED)")
p("C1.8", f"ACOV min {min(acov):.2f} V - cold Voc {cold_voc} V (ASSUMED) = {min(acov)-cold_voc:.2f} V margin; rests on ASSUMED panel Voc and tempco")
# what per-panel STC Voc makes the string trip ACOV at a 20 C dawn (site never cold): tempco ASSUMED -0.35 %/C
for tc in (-0.0030, -0.0035):
    voc_panel_max = min(acov) / 2 / (1 + tc * (20 - 25))
    p("C1.9", f"At a 20 C panel and tempco {tc*100:.2f} %/C (ASSUMED), ACOV is reached if each panel's STC Voc > {voc_panel_max:.2f} V")

# ---------------------------------------------------------------------------
hdr("C2  Q201 gate network (bsc070n10ls5.pdf p.3 VGS +/-20 V, p.4 VGS(th) 1.1/1.7/2.3 V; bzt52c_jscj.pdf p.2 VZ 11.4-12.7 V @5 mA)")
R201, R202 = 100e3, 1e6
k = R202 / (R201 + R202)
p("C2.1", f"Gate/PV ratio below zener = R202/(R201+R202) = {k:.3f}; Vth max 2.3 V reached at PV = {2.3/k:.2f} V; 4.5 V at PV = {4.5/k:.2f} V")
for v in (36, 52, 87.1):
    iz = (v - 12.0) / R201 - 12.0 / R202
    p("C2.2", f"PV {v} V: zener current ~ (V-12)/R201 - 12/R202 = {iz*1e3:.2f} mA, P_zener = {iz*12*1e3:.1f} mW (500 mW rating p.1); VGS <= 12.7 V vs 20 V max")
p("C2.3", "Reverse string: gate = D202 forward drop below source (about -0.6 V, BZT52 forward VF not on file): Q201 off; VDS = string Voc <= 52 V vs 100 V (p.4)")

# ---------------------------------------------------------------------------
hdr("C3  Q201 dissipation: normal (channel) and the PV_POS-to-GND short fault (body diode)")
RthJA = 50.0   # bsc070n10ls5.pdf p.3, 6 cm2 cooling area
for i in (6.0, 7.32):
    for r, lab in ((7.0e-3, "VGS 10 V 25C max p.4"), (8.5e-3, "VGS 4.5 V 25C max p.4")):
        p("C3.1", f"I {i} A, RDS {r*1e3:.1f} mohm ({lab}): P = {i*i*r:.2f} W, rise at RthJA 50 C/W = {i*i*r*RthJA:.0f} C")
# Body-diode fault: VSD from datasheet p.5 is at 40 A (designer note: 0.9 typ / 1.1 max at 40 A). At 6 A use 0.8-1.1 V bounds.
for vsd in (0.8, 1.1):
    pw = 6.0 * vsd
    p("C3.2", f"PV_POS shorted to GND (D206/D207/polymer short): string Isc 6 A (ASSUMED) in Q201 body diode, VSD {vsd} V -> {pw:.1f} W, rise {pw*RthJA:.0f} C at RthJA 50 C/W -> Tj >> 150 C (p.3 Tj max)")
# Proposed fix: Schottky FSV12100V across Q201 (A=GND, K=PV_NEG): VF 0.485 V typ at 5 A (fsv12100v.pdf p.2)
p("C3.3", f"Fix check: FSV12100V across Q201 at 6 A, VF ~0.5 V typ (p.2, 5 A row 0.485 V) -> {6*0.5:.1f} W; RthJA 40 C/W max-land (p.2) -> rise {6*0.5*40:.0f} C; needs the max land pattern; bench-verify")

# ---------------------------------------------------------------------------
hdr("C4  PV TVS clamp vs BQ25756 85 V abs max (5.0smdj_brightking.pdf p.3: VRWM 54, VBR 60.0-66.3 @1 mA, VC 87.1 V @ IPP 57.5 A 10/1000; bq25756.pdf p.6: 85 V)")
VBRmin, VBRmax, VC, IPP = 60.0, 66.3, 87.1, 57.5
Rd = (VC - VBRmax) / IPP
p("C4.1", f"Rd (worst, from VBRmax) = (VC - VBRmax)/IPP = {Rd:.3f} ohm")
p("C4.2", f"One part at its rated IPP: VC = {VC} V = {VC/85*100:.1f} % of the 85 V abs max -> abs max EXCEEDED at the part's own rating")
i85_one = (85 - VBRmax) / Rd
p("C4.3", f"One part (VBRmax) reaches 85 V at I = (85-66.3)/Rd = {i85_one:.1f} A")
i85_two = 2 * i85_one
p("C4.4", f"D201 || D204 both at VBRmax, equal share: 85 V at {i85_two:.1f} A total (25 C, no layout inductance, no tempco)")
# Low-VBR part hogs current: limit by its own IPP
v_at_ipp_low = VBRmin + Rd * IPP
i_high = (v_at_ipp_low - VBRmax) / Rd
p("C4.5", f"Spread case (60.0 V + 66.3 V): low part hits its 57.5 A rating at {v_at_ipp_low:.1f} V while the high part carries {i_high:.1f} A -> {IPP+i_high:.1f} A total, part-rating-limited")
p("C4.6", "VBR tempco: NOT ON FILE in 5.0smdj_brightking.pdf (UNVERIFIED); IPP derates above 25 C per Fig.2 p.4 (curve, not tabulated)")
p("C4.7", f"Margins at the low end: VRWM 54 V vs cold Voc 52 V (ASSUMED) = {54-52:.1f} V; VBRmin 60 V vs BQ25756 VAC recommended max 70 V (p.7) and internal VAC_OVP 72-76 V (p.8)")
for n in (2, 3, 4):
    p("C4.9", f"{n} x 5.0SMDJ54CA in parallel, all at VBRmax, equal share: 85 V reached at {n*i85_one:.0f} A total (25 C; layout and tempco not modelled)")
p("C4.8", f"Ratio problem: 85 V abs max / 52 V cold Voc = {85/52:.2f}; this TVS family VC/VRWM = {VC/54:.2f} -> no single-stage TVS with VRWM > 52 V can hold 85 V at its own IPP")

# ---------------------------------------------------------------------------
hdr("C5  F201 surge I2t vs melting I2t (littelfuse_451_453.pdf p.2: 10 A nominal melting I2t 26.46 A2s @8 ms, interrupting 50 A @125 VDC, 400 A @32 VDC)")
tau = 1000e-6 / math.log(2)    # 10/1000 us tail: decays to 50 % at 1000 us
for ipk in (57.5, 98.0, 115.0):
    i2t = ipk**2 * tau / 2
    p("C5.1", f"10/1000 us pulse {ipk} A through F201: I2t ~ Ipk^2*tau/2 = {i2t:.2f} A2s = {i2t/26.46*100:.0f} % of nominal melting I2t")
p("C5.2", "Fuse cannot clear any PV-sourced fault: string Isc 6 A (ASSUMED) < 10 A rating; only a battery backfeed through a failed converter can open it (400 A @32 VDC rating covers a 14.6 V bank)")

# ---------------------------------------------------------------------------
hdr("C6  ACP Kelvin trace carries the VAC pin current (layout: kicad_pcb read-only parse)")
rho = 1.72e-8   # copper at 20 C, physical constant
t_in = 17.5e-6  # 0.5 oz inner (FACTS F11), nominal, ASSUMED finished thickness
t_out = 70e-6   # 2 oz outer (FACTS F11), nominal, ASSUMED finished thickness
w = 0.25e-3
# PV_POS sense path: F.Cu 196.35,54.23 -> 193.61,54.255 ; via ; In2 193.61,54.255->180.91,41.555->180.91,38.455->180.11,37.655 ; via ; F.Cu ->179.51,37.655
L_in = math.hypot(193.61-180.91, 54.255-41.555) + (41.555-38.455) + math.hypot(0.8, 0.8)
L_out = math.hypot(196.35-193.61, 54.23-54.255) + 0.6
R_in = rho * L_in * 1e-3 / (w * t_in)
R_out = rho * L_out * 1e-3 / (w * t_out)
R_via = 2 * 0.5e-3   # ASSUMED ~0.5 mohm per via
R_tr = R_in + R_out + R_via
p("C6.1", f"Sense trace PV_POS(R101 pad1 inner edge) -> R103.1/R182.1 island: In2 {L_in:.1f} mm, outer {L_out:.1f} mm, 0.25 mm wide -> R = {R_in*1e3:.1f} + {R_out*1e3:.1f} + vias {R_via*1e3:.1f} = {R_tr*1e3:.1f} mohm")
Qg = 20e-9      # bsc070n10ls5.pdf p.4 Qg max 0-4.5 V
fsw = 250e3     # R118 133 k -> 250 kHz per bq25756.pdf p.61 (7.2.1.2.3)
IQ = 1e-3       # IQ_VAC max not switching, bq25756.pdf p.8
cases = {"not switching": IQ, "buck (2 FETs)": IQ + 2*Qg*fsw, "buck-boost (4 FETs)": IQ + 4*Qg*fsw}
for lab, i in cases.items():
    dv = i * R_tr
    p("C6.2", f"I_VAC {lab}: {i*1e3:.1f} mA (+ REGN static loads, NOT counted) -> ACP low by {dv*1e3:.2f} mV = {dv/2e-3:.2f} A input-current error at 2 mohm")
p("C6.3", "Sign: V(ACP) reads low -> IAC reads low -> real input current exceeds the ILIM_HIZ / IAC_DPM setting; IAC ADC under-reports. TI p.72 asks for Kelvin traces from the pad centres")
p("C6.4", "Spec context: IIREG_DPM_ACC +/-4 % at 10 A, +/-7 % at 5 A (bq25756.pdf p.9) -> 0.35 A at 5 A; the layout error is of the same size or larger while switching")

# ---------------------------------------------------------------------------
hdr("C7  Leakage of D111/D112 as ACP-ACN offset (pmeg10010elr.pdf p.5 IR 150 nA max @100 V 25 C; 500 uA max @125 C per designer note, verify Table 7)")
for il in (150e-9, 50e-6, 500e-6):
    p("C7.1", f"Leakage mismatch {il*1e6:.2f} uA x 10 ohm = {il*10*1e3:.4f} mV -> {il*10/2e-3:.3f} A error")

# ---------------------------------------------------------------------------
hdr("C8  Input capacitance and ripple (bq25756.pdf p.7 CIN >= 80 uF after derating; p.61 eq.13; oscon_sxv_100sxv15m.pdf p.2: 15 uF, 2.35 A rms <=105 C, 40 mohm, LC 75 uA)")
Cpoly = 8 * 15e-6
p("C8.1", f"Polymer total {Cpoly*1e6:.0f} uF nominal, {Cpoly*0.8*1e6:.0f} uF at -20 % tolerance (polymer: no DC-bias loss) vs 80 uF min after derating: OK without the ceramics")
p("C8.2", "Only 4 of 8 polymers are on the converter side of R101 (60 uF nom, 48 uF at -20 %); TI p.61 recommends equal split -> as built")
for ich in (2.30, 7.64):
    irms = ich * 0.5
    p("C8.3", f"ICIN = ICHG*sqrt(D(1-D)) at D=0.5, ICHG {ich} A -> {irms:.2f} A rms total (eq.13 p.61); vs 4 converter-side polymers 4 x 2.35 = 9.4 A rms (ceramics on sheet 05 not counted)")
rush_lim = 10 * 2.35
p("C8.4", f"OS-CON rapid-charge limit: protection recommended above 10 x ripple = {rush_lim:.1f} A per part (p.5 s.1.4)")
for itot in (57.5, 98.0, 300.0):
    p("C8.5", f"Surge {itot} A shared crudely over 8 polymers before the TVS conducts: {itot/8:.1f} A per part (equal split ASSUMED; R101 and layout not modelled)")
# Failure-rate arithmetic at the datasheet's reference (no acceleration factors on file)
fr = 0.5e-2 / 1000.0   # 0.5 %/1000 h, oscon p.5 s.1.2
p("C8.6", f"OS-CON failure rate 0.5 %/1000 h (p.5, 60 % confidence, conditions not stated) x 8 parts x 8760 h = {fr*8*8760:.2f} failures/yr at that reference; derating factors NOT ON FILE")
p("C8.7", "Dominant OS-CON failure mode is SHORT; above ~0.5 A (dia. 8 mm) seal may lift, gas, worst case ignition (p.5 s.1.2-1) -> a short on PV_POS/CHG_VIN is fed 6 A all day; F201 never opens (C5.2)")

# ---------------------------------------------------------------------------
hdr("C9  Hot-plug and load-dump on the 80 m PV cable (lumped R-L-C, PV string model); cable data ASSUMED")
rho_c = 1.724e-8
A10 = 5.261e-6           # 10 AWG area, textbook
Rloop = rho_c * 160 / A10
mu0 = 4e-7 * math.pi
r_w = 1.295e-3
L_lo = (mu0 / math.pi) * math.log(5e-3 / r_w) * 80
L_hi = (mu0 / math.pi) * math.log(50e-3 / r_w) * 80
p("C9.1", f"Loop R 80 m 10 AWG = {Rloop:.3f} ohm; loop L = (mu0/pi) ln(D/r) x 80 m: {L_lo*1e6:.0f} uH (D 5 mm) to {L_hi*1e6:.0f} uH (D 50 mm) (spacing ASSUMED)")


def pv_v_of_i(i, voc, isc, a):
    """Simple PV curve: I = Isc (1 - exp((V - Voc)/a)). Above Isc the bypass diodes clamp V near -1.5 V."""
    if i >= isc * 0.999999:
        return -1.5
    return voc + a * math.log(1 - i / isc)


def find_a(voc, isc, vmp_target):
    best = None
    for k in range(1, 4000):
        a = k * 0.005
        # MPP for this a
        pm, vm = 0, 0
        for j in range(1, 2000):
            v = voc * j / 2000
            i = isc * (1 - math.exp((v - voc) / a))
            if v * i > pm:
                pm, vm = v * i, v
        if best is None or abs(vm - vmp_target) < abs(best[1] - vmp_target):
            best = (a, vm, pm)
    return best


def sim(voc, isc, a, L, C, R, vc0, il0, iload, tvs_vbr, t_end=3e-3, dt=2e-9):
    vc, il, vpk = vc0, il0, vc0
    t = 0.0
    while t < t_end:
        vs = pv_v_of_i(max(il, 0.0), voc, isc, a) if il >= 0 else voc
        dil = (vs - R * il - vc) / L
        itvs = max(0.0, (vc - tvs_vbr) / Rd) if vc > tvs_vbr else 0.0
        dvc = (il - iload - itvs) / C
        il += dil * dt
        vc += dvc * dt
        if vc > vpk:
            vpk = vc
        t += dt
    return vpk


voc_cold, isc = 52.0, 6.0          # ASSUMED (state/calcs/pv_cold_voc.md, FACTS F4)
a_fit = find_a(voc_cold, isc, voc_cold * 36 / 44)
p("C9.2", f"PV model I = Isc(1-exp((V-Voc)/a)), Voc {voc_cold} V, Isc {isc} A (ASSUMED), a = {a_fit[0]:.3f} V gives Vmp {a_fit[1]:.1f} V, Pmp {a_fit[2]:.0f} W")
for L in (L_lo, L_hi):
    for C in (96e-6, 140e-6):
        pk_hot = sim(voc_cold, isc, a_fit[0], L, C, Rloop, 0.0, 0.0, 0.0, 66.3, t_end=4e-3, dt=5e-9)
        vmp, imp = a_fit[1], a_fit[2] / a_fit[1]
        pk_dump = sim(voc_cold, isc, a_fit[0], L, C, Rloop, vmp, imp, 0.0, 66.3, t_end=4e-3, dt=5e-9)
        p("C9.3", f"L {L*1e6:.0f} uH, C {C*1e6:.0f} uF, R {Rloop:.2f} ohm: hot-plug peak {pk_hot:.1f} V; load-dump from MPP ({vmp:.1f} V, {imp:.2f} A) to 0 A peak {pk_dump:.1f} V")
p("C9.4", "Panel junction capacitance and cable distributed C are NOT modelled (no panel datasheet). Load dump = converter stops (ACOV, BAT_OVP when a pack PCM opens, HIZ, fault)")

# ---------------------------------------------------------------------------
hdr("C10 J201 current (molex_ps-45750-001-001_minifit_plus_hcs.pdf p.9: wire-to-board, dual row 6 ckt, 16 AWG = 10 A, all circuits powered, 30 C rise over room temp)")
for i in (6.0, 7.32):
    p("C10.1", f"{i} A per circuit = {i/10*100:.0f} % of 10 A (2 of 6 circuits powered: better than the table case); box ambient 35 C+ needs derating per p.9 note (no curve value read)")

# ---------------------------------------------------------------------------
hdr("C11 R101 shunt power and input-limit tolerance")
for i in (6.0, 7.47):
    p("C11.1", f"R101 2 mohm at {i} A: P = {i*i*2e-3*1e3:.0f} mW vs 1 W (WSL2512, wsl.pdf p.1); V = {i*2:.1f} mV (ACP-ACN abs max 300 mV, bq25756.pdf p.6)")

print()
print(f"{len(OUT)} result lines.")
