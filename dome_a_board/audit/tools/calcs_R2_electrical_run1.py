#!/usr/bin/env python3
"""R2 electrical audit, run 1 (18 Dec 2026). Read-only calcs for leads L1..L7.
Every input prints with its source. Values marked ASSUMED / UNVERIFIED are not on file."""
import math, cmath

def h(t): print("\n=== " + t + " ===")
def p(k, v, src=""): print(f"{k}: {v}" + (f"   [{src}]" if src else ""))

# ---------------- L1: Pi GPIO enables vs board pull-downs ----------------
h("L1 Pi GPIO enable lines with RP1 pad pull-up enabled (worst case)")
V3 = 3.465   # ASSUMED 3.3 V + 5 % (no Pi 5 3V3 tolerance on file; designer uses the same)
RPU_MIN = 37e3  # refs/web/rpi/docs_raspberry-pi_gpio-on-raspberry-pi.txt line ~660 (RP1 table: RPU 37/55/86 k)
p("VDDIO assumed", V3, "ASSUMED")
p("RP1 pull-up min (ohm)", RPU_MIN, "gpio-on-raspberry-pi.txt RP1 table")
lines = [
 # name, Rpd, threshold that turns something on, source
 ("P1_CHG_EN  -> U407 EN/UVLO via R430 33.2k (V(UVLOR) min)", 2.7e3, 1.195, "lm7480-q1.txt l.337"),
 ("P1_CHG_EN  -> U407 leaves low-Iq shutdown (V(ENF) min)",  2.7e3, 0.30,  "lm7480-q1.txt l.340"),
 ("P1_CHG_EN  -> Q115/Q110 NX138BK VGSth min 25C",          2.7e3, 0.5,   "nx138bk.txt l.331"),
 ("P2_CHG_EN  (same as P1, R459 2.7k)",                     2.7e3, 0.30,  "lm7480-q1.txt l.340"),
 ("ICHG_A_EN  -> Q117 NX138BK VGSth min",                    2.7e3, 0.5,   "nx138bk.txt l.331"),
 ("CHG_VABS   -> Q105 NX138BK VGSth min",                    2.2e3, 0.5,   "nx138bk.txt l.331"),
 ("AM_EN      -> U1401 TPS2553 EN VIL max",                  4.7e3, 0.66,  "tps2553.txt l.241"),
 ("BTN_LED    -> Q1701 NX138BK VGSth min",                   2.2e3, 0.5,   "nx138bk.txt l.331"),
]
for n, rpd, th, s in lines:
    v = V3 * rpd / (RPU_MIN + rpd)
    p(n, f"line {v:.3f} V vs threshold {th} V -> margin {th-v:+.3f} V -> {'OK' if v < th else 'FAIL'}", s)
# BTG7016A IN: SL_SW_EN has R1211 4.7k to GND, R1201 4.7k series to IN; IN latch source up to 25 uA (DEN low)
Ilatch = 25e-6  # btg7016a-1epw.txt l.1078 IIN(H) DEN low: -25..-1 uA (sources out of IN)
Rpd, Rs = 4.7e3, 4.7e3
Rth = 1/(1/RPU_MIN + 1/Rpd)
vnode = (V3/RPU_MIN + Ilatch) * Rth
vin = vnode + Ilatch * Rs
p("SL_SW_EN node with Pi pull-up + IN latch current", f"{vnode:.3f} V", "R1211 4.7k, btg l.1078")
p("BTG7016A IN pin", f"{vin:.3f} V vs VDI(TH) min 0.8 V -> margin {0.8-vin:+.3f} V", "btg7016a-1epw.txt l.1043 p.19")
vin_nopu = Ilatch * (Rs + Rpd)
p("BTG7016A IN latch hold with Pi hi-Z, no pull-up", f"{vin_nopu:.3f} V < 0.8 V -> latch cannot hold IN high", "")

# ---------------- L2: polymer ripple current ----------------
h("L2 BQ25756 input / output polymer ripple current")
L_nom, L_tol = 10e-6, 0.20           # L101 SRP1265A-100M 10 uH 20 % (netlist ALL.txt)
fsw_min, fsw_typ = 212e3, 250e3      # bq25756.txt l.804 p.12, RFSW 133k (R118)
Lmin = L_nom*(1-L_tol)
I_hi = 7.80   # D-044 ceiling top (charger_bq25756.md l.52) ; datasheet eq13/14 p.61
VBAT = 14.6   # absorb max used by designer table
p("L min (H)", Lmin, "netlist L101 10 uH 20 %")
p("fsw min (Hz)", fsw_min, "bq25756.txt l.804 p.12")
def dI_buck(vin, vout, f=fsw_min, L=Lmin): return vout*(1-vout/vin)/(f*L)   # eq.12 p.61
def dI_boost(vin, vout, f=fsw_min, L=Lmin): return vin*(1-vin/vout)/(f*L)
# Ratings
R_SXV = 2.350; ESR_SXV = 0.040; C_SXV = 15e-6     # oscon_sxv_100sxv15m.txt l.99 (p.2): 2350 mA rms (Tx<=105C), 40 mohm, 100-500 kHz coeff 1.0 (l.114)
R_SVPF = 2.800; ESR_SVPF = 0.030; C_SVPF = 39e-6  # oscon_svpf_35svpf39m.txt l.95 (p.2): 2800 mA rms 105C, 30 mohm, coeff 1.0 (l.111)
p("100SXV15M rating A rms / ESR", f"{R_SXV} / {ESR_SXV}", "oscon_sxv_100sxv15m.txt l.99 p.2")
p("35SVPF39M rating A rms / ESR", f"{R_SVPF} / {ESR_SVPF}", "oscon_svpf_35svpf39m.txt l.95 p.2")
# Input cases
cases_in = []
for vin in (52.0, 2*VBAT, 36.0):
    D = VBAT/vin; dI = dI_buck(vin, VBAT)
    irms = math.sqrt(I_hi**2*D*(1-D) + D*dI**2/12)
    cases_in.append((f"buck VIN {vin:.1f} V D={D:.3f} (eq.13 + ripple term)", irms))
# Physical cap on Iout near VIN ~ VOUT: string Isc 6 A ASSUMED (FACTS F4)
ISC = 6.0
for vin in (13.0, 14.0, 15.0):
    iout = min(I_hi, ISC*vin/VBAT)
    cases_in.append((f"buck-boost VIN {vin} V, Iout {iout:.2f} A, BOUND simultaneous 4-switch D=0.5 (Icin = Iout)", iout))
for name, irms in cases_in:
    a = irms/4; b = irms/8
    p("IN  " + name, f"total {irms:.2f} A rms; per cap if only C104-C107 carry it {a:.2f} A ({a/R_SXV*100:.0f} % of 2.35 A); all 8 polymers {b:.2f} A; P/cap {a*a*ESR_SXV*1e3:.0f} mW")
# Output cases
cases_out = []
for vin in (53.45, 52.0, 36.0):
    dI = dI_buck(vin, VBAT); cases_out.append((f"buck VIN {vin} V dI {dI:.2f} A p-p (dI/sqrt12)", dI/math.sqrt(12)))
for vin in (8.86, 13.54):
    ibat = min(I_hi, ISC*vin/VBAT)  # input power limited by Isc, eta=1 (upper)
    i = ibat*math.sqrt(VBAT/vin-1)
    cases_out.append((f"boost VIN {vin} V Ibat {ibat:.2f} A eq.14 p.61", i))
for vin in (13.0, 14.0, 15.0):
    iout = min(I_hi, ISC*vin/VBAT)
    cases_out.append((f"buck-boost VIN {vin} V BOUND (Icout = Iout {iout:.2f} A)", iout))
# impedance sharing at fsw among CHG_OUT: 2 x SVPF + 4 x MLCC 3.8 uF ; CHG_BAT: 2 x SVPF behind R102 5 mohm
w = 2*math.pi*fsw_typ
Zp = complex(ESR_SVPF, -1/(w*C_SVPF)); Zm = complex(0.005, -1/(w*3.8e-6))  # MLCC ESR 5 mohm UNVERIFIED; 3.8 uF = netlist note C122
Z_out_p = Zp/2; Z_out_m = Zm/4; Z_bat = 0.005 + Zp/2
Y = 1/Z_out_p + 1/Z_out_m + 1/Z_bat
share_outp = abs((1/Z_out_p)/Y)/2; share_bat = abs((1/Z_bat)/Y)/2
p("Output sharing per CHG_OUT polymer (fraction of total)", f"{share_outp:.3f}", "fundamental only, ESL ignored")
p("Output sharing per CHG_BAT polymer", f"{share_bat:.3f}", "")
for name, irms in cases_out:
    a = irms/2; s = irms*share_outp
    p("OUT " + name, f"total {irms:.2f} A; only C127/C137 {a:.2f} A ({a/R_SVPF*100:.0f} %); shared {s:.2f} A ({s/R_SVPF*100:.0f} %)")

# ---------------- L3: termination / recharge cycling with all paths off ----------------
h("L3 BQ25756 with every charge path off: termination / recharge cycle (EN_TERM = 1, POR)")
C_out = 4*39e-6 + 4*3.8e-6 + 0.1e-6*3   # C127/C128/C137/C138 + C122-C125 eff + 100 nF parts (netlist)
I_load = 13.5/22e3 + 13.5/(249e3+32e3) + 413e-6  # R143 22k on CHG_BUS via U105, FB divider R110/R111, U105 Iq typ (lm7480-q1.txt l.328)
for vrechg in (0.976, 0.93):
    dV = 13.5*(1-vrechg)
    t = C_out*dV/I_load
    period = 0.220 + t + 0.200   # tTERM_DGL 220 ms, tRECHG_DGL 200 ms (bq25756.txt l.924-927 p.12)
    p(f"VRECHG {vrechg*100:.1f} %", f"C {C_out*1e6:.0f} uF, load {I_load*1e3:.2f} mA, decay {t*1e3:.0f} ms, period >= {period:.2f} s ({1/period:.1f} Hz)")
# MPPT sweep REGN drop: count per daylight
p("MPPT full sweeps per 12 h daylight at FULL_SWEEP_TMR 10 min", 12*60/10, "tFULL_SWEEP 8.5-11.5 min bq25756.txt l.935")

# ---------------- L4: USBLC6 back-feed into AM_VBUS ----------------
h("L4 AM_VBUS back-feed through D1401 upper diodes with AM_EN low")
VDRV = 3.6  # USB 2.0 FS VOH max, UNVERIFIED (USB 2.0 spec not on file)
VF = 0.6    # UNVERIFIED low-current VF; datasheet gives only 1.1 V max at 10 mA (usblc6-2.txt l.81)
R1404 = 4.7e3
v = VDRV - VF; i = v/R1404
p("AM_VBUS if a 3.6 V source drove D+ continuously", f"{v:.2f} V, {i*1e3:.2f} mA in R1404", "UNVERIFIED VDRV/VF")
duty = 32/12e6/1e-3   # one 32-bit SOF per 1 ms frame at 12 Mb/s, ASSUMED traffic floor
iavg = duty*(VDRV-VF)/45   # 45 ohm driver UNVERIFIED
p("Host SOF-only average back-feed (ASSUMED 32 bits/ms, 45 ohm)", f"{iavg*1e3:.3f} mA -> AM_VBUS ~ {iavg*R1404:.2f} V on R1404")
v_pu = (3.3-VF)*R1404/(1.5e3+R1404)
p("AudioMoth self-powered 1.5k D+ pull-up into AM_VBUS (if it exists)", f"{v_pu:.2f} V, {(v_pu/R1404)*1e3:.2f} mA continuous", "AudioMoth design NOT ON FILE")

# ---------------- L5: BTG7016A IS fault current into ADS1115 AIN2 ----------------
h("L5 U1201 IS fault current -> R1207 1k // R1208 4.7k -> SL_IMON, D1202 BAT54 to PI_3V3")
for name, iis in (("IIS(FAULT) max 10 mA", 10e-3), ("IIS(FAULT) typ 5.5 mA", 5.5e-3), ("IIS(SAT) max 15 mA (transient)", 15e-3)):
    for v3, vf in ((3.3, 0.32), (0.0, 0.32)):
        # node SL_IS: current source iis into R1207 to GND and R1208 to (v3+vf) clamp
        vc = v3 + vf
        vis = (iis + vc/4.7e3) / (1/1e3 + 1/4.7e3)
        iclamp = max(0.0, (vis - vc)/4.7e3)
        if iclamp == 0: vis = iis*1e3
        p(f"{name}, PI_3V3 {v3} V", f"V(SL_IS) {vis:.2f} V, clamp current {iclamp*1e3:.2f} mA, AIN2 ~ {vc:.2f} V vs abs max VDD+0.3 = {v3+0.3:.2f} V, P(R1207) {vis**2/1e3*1e3:.0f} mW")
p("VF BAT54HT1G at 1 mA max", 0.32, "bat54ht1g.txt l.83")
p("ADS1115 AIN abs max", "GND-0.3 .. VDD+0.3 V; 10 mA continuous", "ads1115.txt l.186-188 p.4")
p("IIS(FAULT) min/typ/max", "4.4/5.5/10 mA", "btg7016a-1epw.txt l.3950 p.69")
p("IIS(OFF) DEN low", "0.5 uA max", "btg7016a-1epw.txt l.4080 p.71")
tau = 22e-9*22e3
p("DEN hold after SL_SW_EN falls (C1212 22n, R1213 22k) 3.0 V -> 0.8 V", f"{tau*math.log(3.0/0.8)*1e3:.2f} ms", "VDI(TH) min 0.8 V btg l.1043")

# ---------------- L6: earth loop through Q201 ----------------
h("L6 PV+ conductor fault to earth with board GND earthed (dish minus bonded): loop through Q201")
for Rloop in (0.05, 0.2, 0.5, 1.0, 2.0, 5.0):
    i = ISC
    vpos = i*Rloop
    vg = min(12.0, vpos*1e6/(1e6+100e3))   # R201 100k / R202 1M, D202 12 V zener
    vsd = 1.1   # BSC070N10LS5 VSD max at 40 A (bsc070n10ls5.txt l.211); upper bound at 6 A
    if vg >= 4.5:
        pq = i*i*0.0085   # RDS(on) 8.5 mohm at 4.5 V (netlist note)
        mode = "channel on"
    else:
        pq = i*vsd
        mode = "off / linear: <= body diode"
    p(f"R_loop {Rloop} ohm", f"PV_POS {vpos:.2f} V, VGS {vg:.2f} V, Q201 {mode}, P(Q201) <= {pq:.2f} W, dTj at RthJA 50 K/W {pq*50:.0f} K", "bsc070n10ls5.txt l.113, l.211")

# ---------------- L7: partly shorted PV TVS ----------------
h("L7 PV TVS (D201/D204 PV_POS-PV_NEG, D206 PV_POS-GND) failed at 0.1..1 ohm, string Isc 6 A ASSUMED")
RJA, RJL, TJMAX, PMAV = 75.0, 15.0, 150.0, 6.5   # 5.0smdj_brightking.txt l.45-51 p.1
TA = 35.0
for R in (0.02, 0.043, 0.1, 0.18, 0.3, 0.5, 1.0):
    P = ISC**2*R
    p(f"R {R} ohm", f"V {ISC*R:.2f} V, P {P:.2f} W ({P/PMAV*100:.0f} % of PM(AV) 6.5 W), Tj @RthJA75 Ta35 = {TA+P*RJA:.0f} C, Tj-TL @RthJL15 = {P*RJL:.0f} K")
p("R at which Tj = 150 C with RthJA 75, Ta 35", f"{(TJMAX-TA)/RJA/ISC**2*1e3:.0f} mohm")
p("F201 0451010 10 A: 100 % rated -> 4 h minimum; string Isc 6 A = 60 %", "never opens", "littelfuse_451_453.txt l.43-46")
for R in (0.1, 0.3, 0.5, 1.0):
    vg = ISC*R*1e6/1.1e6
    p(f"D206 path at {R} ohm: Q201 VGS {vg:.2f} V", "Q201 adds <= 6.6 W (body diode)" if vg < 2.3 else ("Q201 partly on, <= 6.6 W" if vg < 4.5 else "Q201 on, 0.3 W"), "VGS(th) 1.1-2.3 V bsc070n10ls5.txt l.142")
