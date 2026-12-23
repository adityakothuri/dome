#!/usr/bin/env python3
"""Harsh audit, block B2_charger, run 2: independent calcs.
Every block prints inputs, the equation with its datasheet source, and the result.
Run from the repo root:  python3 audit/tools/calcs_B2_charger_run2.py
Datasheets (refs/datasheets/):
  BQ  = bq25756.pdf (SLUSEN5A), page numbers are the PDF pages
  TLV = tlv7022.pdf, LM = lm7480.pdf, BSC = bsc070n10ls5.pdf, SRP = srp1265a.pdf
  SXV = oscon_sxv_100sxv15m.pdf, SVPF = oscon_svpf (35SVPF39M row, txt/oscon_svpf_35svpf39m.txt)
Values from audit/blocks/B2_charger.txt (netlist 18 Dec 2026).
"""
import math

def hdr(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)

def par(*r):
    return 1.0 / sum(1.0 / x for x in r)

# ---------------------------------------------------------------- C1 ACUV / ACOV window
hdr("C1  ACUV / ACOV window and input-regulation floor  (BQ p.20 eq.1/2, p.8 VREF_ACUV/ACOV, p.10 VACUV_DPM)")
R107, R108, R109 = 1000e3, 130e3, 26.1e3
tot = R107 + R108 + R109
for name, vref in [("VREF_ACUV falling min/typ/max", (1.095, 1.1, 1.106)),
                   ("VACUV_DPM (input regulation floor)", (1.198, 1.210, 1.222))]:
    v = [x * tot / (R108 + R109) for x in vref]
    print(f"{name}: Vpin {vref} -> VAC = {v[0]:.2f} / {v[1]:.2f} / {v[2]:.2f} V  [VAC = Vref*(R107+R108+R109)/(R108+R109)]")
print(f"ACUV release (VREF_ACUV + 50 mV hys typ, p.8): {(1.1+0.05)*tot/(R108+R109):.2f} V")
vov = [x * tot / R109 for x in (1.184, 1.2, 1.206)]
print(f"ACOV trip: VREF_ACOV 1.184/1.2/1.206 V -> VAC = {vov[0]:.2f} / {vov[1]:.2f} / {vov[2]:.2f} V  [Vref*(sum)/R109]")
print(f"Cold-Voc design 52 V (FACTS F4, ASSUMED): margin to ACOV min = {vov[0]-52:.2f} V")
print(f"Divider current at 52 V: {52/tot*1e6:.1f} uA")

# ---------------------------------------------------------------- C2 PV operating point with MPPT off (no Pi)
hdr("C2  No-Pi PV operating point: MPPT off at POR (BQ p.45 EN_MPPT=0), VAC_DPM POR 4.2 V (p.40) -> floor = ACUV pin 8.96 V (p.29)")
Vfloor = 1.21 * tot / (R108 + R109)
Pmp_stc, Isc_stc, Vmp = 200.0, 6.0, 36.0            # FACTS F4 ASSUMED
Vhold, Ichg_def, eta = 13.476, 50 / 22.61, 0.92     # C4 hold voltage, C3 default ceiling, eta ASSUMED
Pdemand = Vhold * Ichg_def / eta
print(f"Inputs: string Pmp {Pmp_stc} W, Isc {Isc_stc} A, Vmp {Vmp} V (ASSUMED, FACTS F4); eta {eta} ASSUMED")
print(f"Demand at the no-Pi ceiling: {Vhold:.2f} V x {Ichg_def:.2f} A / {eta} = {Pdemand:.1f} W input")
print("Model: Isc and Pmp scale with irradiance G; at VAC = floor (far below Vmp) I ~= Isc(G).")
G_collapse = Pdemand / (Pmp_stc * 0.85)   # 0.85 = field derate of Pmp ASSUMED
G_escape = Pdemand / (Vfloor * Isc_stc)
print(f"Collapse to floor when Pmp(G) < demand: G < {G_collapse:.2f} (Pmp derated x0.85)")
print(f"Leaves floor only when floor power Vfloor*Isc(G) > demand: G > {G_escape:.2f}")
for G in (0.1, 0.2, 0.3, 0.4, 0.5):
    avail = min(Pmp_stc * 0.85 * G, Pdemand)
    atfloor = min(Vfloor * Isc_stc * G, Pdemand)
    print(f"  G={G:.1f}: available up to {avail:5.1f} W, delivered if stuck at floor {atfloor:5.1f} W ({atfloor/avail*100:4.0f} %)")

# ---------------------------------------------------------------- C3 ICHG ceilings
hdr("C3  ICHG hardware ceiling (BQ p.24 eq.4 ICHG_MAX = KICHG/RICHG; KICHG 48/50/52 A*kohm p.8; RICHG <= 100 k p.7)")
R181, R114, R179 = 6.81, 15.8, 1.82   # kohm
states = {
    "no line high (Pi off, default)": R181 + R114,
    "A pair (A1_EN & A2_EN & ICHG_A_EN)": R181 + par(R114, R179),
    "any dock line (P1 or P2) high": R181 + 0.0,
}
LFH_max, wing_max = 3.45, 6.6   # FACTS F1 (LF-H), state/datasheets/batteryspace_266.md (wing, 6.6 A max)
for k, r in states.items():
    i = [K / r for K in (48, 50, 52)]
    print(f"{k:40s} R = {r:6.2f} k -> {i[0]:.2f} / {i[1]:.2f} / {i[2]:.2f} A; precharge 20% {0.2*i[2]:.2f} A, term 10% {0.1*i[2]:.2f} A (p.23)")
imax_dock = 52 / R181
print(f"Dock-line ceiling max {imax_dock:.2f} A vs one wing pack max charge {wing_max} A: {imax_dock/wing_max*100:.0f} %")
print(f"Dock-line ceiling max {imax_dock:.2f} A vs one LF-H pack max charge {LFH_max} A: {imax_dock/LFH_max*100:.0f} %")
print(f"A-pair ceiling max {52/states['A pair (A1_EN & A2_EN & ICHG_A_EN)']:.2f} A vs 2 x LF-H {2*LFH_max} A (equal sharing ASSUMED)")

# ---------------------------------------------------------------- C4 charge voltage
hdr("C4  Charge voltage: FB divider (BQ p.60 eq.10 incl. RFBG 33 ohm typ p.8; VFB_REG 1.504..1.566 V p.39; acc +/-0.5% 0-85C p.8)")
R110, R111, R112, RFBG = 249e3, 32.0e3, 523e3, 33.0
rb_off = R111 + RFBG
rb_on = par(R111 + RFBG, R112 + 5.0)
for lab, rb in (("Q105 OFF (hold, Pi off)", rb_off), ("Q105 ON (absorb)", rb_on)):
    g = 1 + R110 / rb
    print(f"{lab}: gain {g:.4f}; VFB 1.536 -> {1.536*g:.3f} V (+/-0.5% -> {1.536*g*0.995:.3f}..{1.536*g*1.005:.3f}); "
          f"reg range 1.504..1.566 -> {1.504*g:.2f}..{1.566*g:.2f} V; BAT_OVP 104% (102.5..105.5%, p.11) = {1.536*g*1.04:.2f} V "
          f"(max at top code {1.566*g*1.055:.2f} V)")
print(f"Per cell (4S): hold {1.536*(1+R110/rb_off)/4:.3f} V, absorb {1.536*(1+R110/rb_on)/4:.3f} V; pack peak 14.6 V, PCM OV 3.90 V/cell = 15.6 V (batteryspace_pcm_5175.pdf)")
vfb_step = 14.21 / 1.536 * 1.536
print(f"Absorb->hold switch with bank at 14.21 V: VFB = {14.21/(1+R110/rb_off):.4f} V = {14.21/(1+R110/rb_off)/1.536*100:.1f} % of 1.536 -> above BAT_OVP 102.5..105.5 % (p.11): converter stops, IBAT_LOAD 16 mA sinks SRN (p.12, p.33)")

# ---------------------------------------------------------------- C5 LM74800 OV barrier
hdr("C5  U105 LM74800 OV barrier (LM p.5 V(OVR) 1.195/1.231/1.267 V, V(OVF) 1.091/1.13/1.159 V; divider R164 124k / R165 10k)")
R164, R165 = 124e3, 10e3
k = (R164 + R165) / R165
print(f"OV rising {1.195*k:.2f} / {1.231*k:.2f} / {1.267*k:.2f} V; falling {1.091*k:.2f} / {1.13*k:.2f} / {1.159*k:.2f} V")
print(f"Ordering: charger BAT_OVP max at top VFB code with absorb {1.566*(1+R110/rb_on)*1.055:.2f} V < LM OV min {1.195*k:.2f} V -> charger trips first: OK")
print(f"LM OV min {1.195*k:.2f} V vs pack PCM OV 15.5..15.7 V: the barrier is above cell OV (it protects board parts, not cells)")
print(f"EN/UVLO pull-up R173 100k from VS, I(EN) 200 nA max (p.5): drop {200e-9*100e3*1e3:.0f} mV; EN rising 1.267 V max -> enabled once VS > POR 2.85 V max")
Rq = 7.0e-3  # BSC070N10LS5 RDS(on) max at VGS 10 V, 25 C (BSC p.4); gate drive 10..13 V (LM p.6)
for I in (2.30, 6.17, 7.64):
    print(f"  I = {I:.2f} A: Q108 + Q109 conduction {2*I*I*Rq:.2f} W at 25 C RDS max (x~1.8 hot ASSUMED -> {2*I*I*Rq*1.8:.2f} W); JP101 1 mohm {I*I*1e-3*1e3:.0f} mW")

# ---------------------------------------------------------------- C6 power stage: inductor
hdr("C6  L101 SRP1265A-100M: ripple, peak, rms (BQ p.61 eq.11/12; SRP p.1: L 10uH +/-20%, DCR 13.2/16.5 mohm, Irms 10 A, Isat 15.5 A at -20% L)")
fsw_min, fsw_typ = 212e3, 250e3          # BQ p.12 RFSW = 133 k
L_typ, L_min = 10e-6, 8e-6
Ichg = 52 / 6.81                         # design max 7.64 A (C3)
print(f"L/DCR = {10/16.5:.3f} uH/mohm (max DCR) .. {10/13.2:.3f} (typ): must be 0.05..1.26 (BQ p.61): OK")
for vin in (20.0, 28.4, 36.0, 44.0, 52.0):
    vout = 14.5
    if vin <= vout:
        continue
    D = vout / vin
    for L, f, lab in ((L_typ, fsw_typ, "typ"), (L_min, fsw_min, "worst")):
        dI = vin * D * (1 - D) / (f * L)
        ipk = Ichg + dI / 2
        irms = math.sqrt(Ichg ** 2 + dI ** 2 / 12)
        print(f"  VIN {vin:4.1f} V, VOUT {vout} V, D {D:.3f}, {lab:5s} (L {L*1e6:.0f} uH, f {f/1e3:.0f} k): dI {dI:.2f} A p-p "
              f"({dI/Ichg*100:.0f} % of {Ichg:.2f} A), Ipk {ipk:.2f} A, Irms {irms:.2f} A")
print("TI guidance ripple 20..40 % of max inductor current (BQ p.61). Isat 15.5 A is where L has already fallen 20 % (SRP p.1).")
print(f"Cu loss at 7.64 A rms, DCR max: {7.78**2*16.5e-3:.2f} W; Irms rating 10 A (SRP p.1, rise per maker note, ASSUMED 40 C at 10 A) -> rise ~{40*(7.78/10)**2:.0f} C")

# ---------------------------------------------------------------- C7 FET losses
hdr("C7  Q101/Q102 BSC070N10LS5 losses in buck (BQ p.63-64 eq.18-34; BSC p.4/5: RDS 8.5 mohm max @4.5 V, Qgd 8 max, Qgs 7, Qsw 9, Qg 20 max, Qoss 41/54, Qrr 12/24, Vplt 3.2 V)")
Rds_hot = 8.5e-3 * 1.6      # x1.6 at ~110 C, BSC Diagram 9 read by designer as ~14 mohm at 125 C; ASSUMED
Qsw, Qg, Qoss, Qrr, Vplt = 9e-9 + 0e-9, 20e-9, 54e-9, 24e-9, 3.2
Ron, Roff, Rg = 3.4, 1.0, 1.5             # BQ p.12 driver typ; BSC RG max
Vregn = 5.0
Ion = (Vregn - Vplt) / (Ron + Rg)
Ioff = Vplt / (Roff + Rg)
ton, toff = Qsw / Ion, Qsw / Ioff
print(f"Ion {Ion:.3f} A, Ioff {Ioff:.2f} A, ton {ton*1e9:.0f} ns, toff {toff*1e9:.0f} ns (eq.25/27)")
for vin in (36.0, 52.0):
    vout, f, I = 14.5, 288e3, Ichg
    D = vout / vin
    dI = vin * D * (1 - D) / (f * L_min)
    irms2 = I ** 2 + dI ** 2 / 12
    ivl, ipk = I - dI / 2, I + dI / 2
    pcon_t = D * irms2 * Rds_hot
    piv = 0.5 * vin * max(ivl, 0) * ton * f + 0.5 * vin * ipk * toff * f
    pqoss = 0.5 * vin * Qoss * f
    pgate = vin * Qg * f
    ptop = pcon_t + piv + pqoss
    pcon_b = (1 - D) * irms2 * Rds_hot
    prr = vin * Qrr * f
    pdead = 0.9 * max(ivl, 0) * f * 45e-9 + 0.9 * ipk * f * 45e-9
    pbot = pcon_b + prr + pdead
    pq4 = irms2 * Rds_hot
    print(f"  VIN {vin:.0f} V, {I:.2f} A, f {f/1e3:.0f} k, L 8 uH: TOP Pcon {pcon_t:.2f} + PIV {piv:.2f} + PQoss {pqoss:.2f} = {ptop:.2f} W; "
          f"BOT Pcon {pcon_b:.2f} + PRR {prr:.2f} + Pdead {pdead:.2f} = {pbot:.2f} W; Q104 (held on) {pq4:.2f} W; "
          f"gate power (2 FETs, via REGN LDO, eq.29) {2*pgate:.2f} W")
    print(f"    REGN LDO loss (BQ p.21: (VAC - VREGN) x QG_TOT x fSW, 1 W SOA): {(vin-5)*2*Qg*f:.2f} W (2 switching FETs, Qg max)")
csw = 2 * 0.44     # nF, 2 x Coss max at 50 V (BSC p.5)
print(f"Switch-node C: 2 x Coss max 0.44 nF = {csw:.2f} nF vs TI limit 160/VIN nF (BQ p.63): at 52 V {160/52:.2f} nF -> OK (DNP snubber/Schottky not counted)")
print(f"Vds stress: 52 V cold Voc / 100 V = 52 %; 87.1 V PV clamp (sheet 03) = 87 % (designer RISKS R-016)")

# ---------------------------------------------------------------- C8 capacitors
hdr("C8  Input / output capacitance and ripple (BQ p.7 CIN, COUT >= 80 uF after derating; p.61 eq.13/14)")
cin_conv = 4 * 15 * 0.8   # C104-C107 polymer -20 %
cin_panel = 4 * 15 * 0.8  # C101-C103, C160
print(f"Polymer input C: converter side {cin_conv:.0f} uF min, panel side {cin_panel:.0f} uF min, total {cin_conv+cin_panel:.0f} uF (+ 8 x 2.2 uF MLCC, DC-bias unknown)")
for vin in (28.4, 36.0):
    D = 14.2 / vin
    icin = Ichg * math.sqrt(D * (1 - D))
    print(f"  VIN {vin} V: ICIN rms = {Ichg:.2f} x sqrt(D(1-D)) = {icin:.2f} A; 100SXV15M ripple rating 2.35 A @100 kHz <=105 C (SXV row E12) x8 parts")
cout_poly = 4 * 39 * 0.8
cout_mlcc = 4 * 3.8 * 0.9   # 3.8 uF typ at 14.6 V per designer's DC-bias read (cl31b106kbhnnne); not re-verified
print(f"Output: 4 x 35SVPF39M {cout_poly:.0f} uF min + 4 x CL31 {cout_mlcc:.1f} uF = {cout_poly+cout_mlcc:.0f} uF; CHG_OUT side only {2*39*0.8+cout_mlcc:.0f} uF")
for vac, ib in ((9.0, 60*0.92/14.2), (12.0, 4.0)):
    icb = ib * math.sqrt(14.2 / vac - 1)
    print(f"  Boost VAC {vac} V, IBAT {ib:.2f} A: ICBAT rms = IBAT*sqrt(VBAT/VAC-1) = {icb:.2f} A vs 35SVPF39M 2.8 A each (2 on CHG_OUT)")
print(f"Battery-disconnect overshoot: E = 0.5 L Ipk^2 = {0.5*10e-6*10.8**2*1e3:.2f} mJ into {cout_poly+cout_mlcc:.0f} uF from 14.21 V -> "
      f"{math.sqrt(2*0.5*10e-6*10.8**2/((cout_poly+cout_mlcc)*1e-6)+14.21**2):.2f} V peak (vs LM OV min {1.195*k:.2f} V)")

# ---------------------------------------------------------------- C9 TS fixed divider + NTC windows
hdr("C9  U101 TS fixed divider (BQ p.10/11 thresholds) and A1/A2 NTC windows (TLV p.8: VHYS 2/7.2/15 mV, VIO +/-8 mV)")
R171, R172 = 10.0e3, 12.7e3
ts = R172 / (R171 + R172)
print(f"TS = {ts*100:.2f} % of REGN; normal band VT3_RISE 46.55 % max .. VT2_FALL 66.45 % min: margin {ts*100-46.55:.1f} / {66.45-ts*100:.1f} pts -> charger never suspends on TS")
R146, R147, R148 = 16.2e3, 16.9e3, 26.7e3
st = R146 + R147 + R148
kc, kh = (R147 + R148) / st, R148 / st
print(f"Cold tap {kc*100:.2f} %, hot tap {kh*100:.2f} % of REGN")
R119, R120, R141, R152 = 9.09e3, 226e3, 2.2e3, 22.0
B, R25, T25 = 3435.0, 10e3, 298.15      # 103AT (TI's recommended NTC, BQ p.4); pack NTC part NOT ON FILE
def ntc(Tc):
    return R25 * math.exp(B * (1 / (Tc + 273.15) - 1 / T25))
def ratio(Tc):
    rb = par(R120, R141 + R152 + ntc(Tc))
    return rb / (R119 + rb)
def solve(target):
    lo, hi = -40.0, 100.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if ratio(mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
Tc, Th = solve(kc), solve(kh)
print(f"NTC B={B:.0f} (ASSUMED): cold trip {Tc:.1f} C, hot trip {Th:.1f} C; at 25 C node {ratio(25)*100:.1f} %")
dvdt_h = (ratio(Th + 0.5) - ratio(Th - 0.5)) * 5.0
dvdt_c = (ratio(Tc + 0.5) - ratio(Tc - 0.5)) * 5.0
hys = 5.0 * 47e3 / (6.8e6 + 47e3)   # external feedback swing of output 0..5 V into 47k node
print(f"Slope at hot trip {dvdt_h*1e3:.1f} mV/C, at cold trip {dvdt_c*1e3:.1f} mV/C (REGN 5 V)")
print(f"External hysteresis (6.8M into 47k, output swing 5 V): {hys*1e3:.1f} mV = {hys/abs(dvdt_h):.1f} C hot, {hys/abs(dvdt_c):.1f} C cold (plus 2..15 mV internal)")
print(f"Open lead: {R120/(R119+R120)*100:.1f} % (> cold tap -> off); shorted lead: {par(R120,R141+R152)/(R119+par(R120,R141+R152))*100:.1f} % (< hot tap -> off)")
print(f"TLV7022 input range VEE-0.1 .. VCC+0.2 (TLV p.5): open-lead node {R120/(R119+R120)*5.2:.2f} V at REGN 5.2 V -> inside")

# ---------------------------------------------------------------- C10 CE strap, ILIM
hdr("C10 CE strap and ILIM (BQ p.13 CE VIL 0.4 / VIH 1.3 V; p.9 KILIM 48/50/52 A*kohm with 2 mohm)")
R142, R159, R122 = 1e6, 280e3, 4.7e3
for vb in (10.0, 14.6):
    lo = vb * par(R159, R122) / (R142 + par(R159, R122))
    hi = vb * R159 / (R142 + R159)
    print(f"  VBAT_SYS {vb} V: CE with JP102 fitted {lo:.3f} V (enable), JP102 removed {hi:.2f} V (disable, abs max 6 V p.6)")
R117 = 7.15
print(f"ILIM: {48/R117:.2f} / {50/R117:.2f} / {52/R117:.2f} A input limit (> Isc 6 A ASSUMED); RILIM <= 50 k (p.7): OK")

# ---------------------------------------------------------------- C11 REGN budget
hdr("C11 REGN load (BQ p.11: 4.8..5.2 V, IREGN limit 70 mA min)")
loads = {
    "DRV_SUP gate drive, buck, 2 x 20 nC x 288 kHz": 2 * 20e-9 * 288e3,
    "DRV_SUP gate drive, buck-boost, 4 x 20 nC x 288 kHz": 4 * 20e-9 * 288e3,
    "TS1 + TS2 dividers (9.09k + ~7.5k)": 2 * 5.2 / (9.09e3 + 7.5e3),
    "threshold string 59.8k": 5.2 / 59.8e3,
    "U101 TS divider 22.7k": 5.2 / 22.7e3,
    "I2C A-side pull-ups both low": 2 * 5.2 / 10e3,
    "A1/A2_EN pull-ups both low": 2 * 5.2 / 100e3,
    "TCA9517A ICC(VCCA) max": 1e-3,
    "2 x TLV7022 (2 ch x 9 uA)": 4 * 9e-6,
}
s = 0
for kk, v in loads.items():
    print(f"  {kk:55s} {v*1e3:6.2f} mA")
s = sum(v for kk, v in loads.items() if "buck-boost" not in kk)
print(f"  total (buck) {s*1e3:.1f} mA; with buck-boost drive instead {s*1e3 - 2*20e-9*288e3*1e3 + 4*20e-9*288e3*1e3:.1f} mA vs 70 mA limit")

# ---------------------------------------------------------------- C12 night decay of CHG_BAT (daily POR premise)
hdr("C12 CHG_BAT at night (BQ p.20: POR when one supply rises while the other is below VOK)")
C = (cout_poly + cout_mlcc) * 1e-6
I_leak = 4 * 273e-6 + 17e-6   # 35SVPF39M LC 273 uA after 2 min (SVPF table, max) + IQ_BAT 17 uA (BQ p.8)
print(f"C {C*1e6:.0f} uF, leakage up to {I_leak*1e3:.2f} mA -> 14 V to 3 V in about {C*11/I_leak:.1f} s (leakage is a max, real may be far lower; R143 22k is on CHG_BUS)")
print(f"CHG_BUS bleed R143 22 k: 14 V / 22 k = {14/22e3*1e3:.2f} mA")

# ---------------------------------------------------------------- C13 NTC lead faulted onto pack + (sheet 08/09 protection)
hdr("C13 NTC lead on pack + : R141 2.2k into D105 BZT52C5V1 (4.8..5.4 V at 5 mA, netlist value field) and R119 9.09k to REGN")
for vp in (14.6, 26.0):
    i = (vp - 5.4) / 2.2e3
    print(f"  lead at {vp} V: I(R141) <= {(vp-4.8)/2.2e3*1e3:.2f} mA, P(R141) {((vp-4.8)**2)/2.2e3*1e3:.0f} mW, P(D105) {5.4*(vp-4.8)/2.2e3*1e3:.0f} mW; "
          f"node <= 5.4 V (+ dynamic Zz, NOT ON FILE) vs TLV7022 input abs max 7 V (TLV p.5), BQ TS not on this node")
print(f"  back-feed into CHG_REGN through R119 with REGN off: <= {5.4/9.09e3*1e3:.2f} mA (BQ REGN pin behaviour when off: NOT IN DATASHEET)")

# ---------------------------------------------------------------- C14 TCA9517A B-side buffered low vs bus-A readers
hdr("C14 U106 B-side buffered low (TCA p.7: VOL 0.45/0.52/0.6 V) vs VIL max of the other bus-A devices")
readers = {"INA237 (ina237 p.~6 table, VIL max)": 0.4, "PAC1954 (pac195x VIL max)": 0.8,
           "ADS1115 0.3 x VDD at 3.3 V": 0.3 * 3.3, "Pi CM5/RP1 GPIO VIL at 3.3 V (rpi5_cm5_datasheet)": 0.8}
for k2, vil in readers.items():
    for vol in (0.45, 0.52, 0.6):
        pass
    print(f"  {k2:52s} VIL max {vil:.2f} V: B-side low 0.45..0.60 V -> {'NOT a guaranteed low' if 0.6 > vil else 'valid low'} (margin at 0.60 V {vil-0.6:+.2f} V)")
