#!/usr/bin/env python3
"""Calcs for audit block B5_starlink + switched outputs (harsh audit, 18 Dec 2026).

Every number printed carries its source. ASSUMED = not on file, carried as a range.
Datasheets: refs/datasheets/*.pdf (txt in refs/datasheets/txt). Starlink spec:
audit/datasheets/starlink_mini_spec_sheet.pdf (fetched 18 Dec 2026, page 3).
Run: python3 audit/tools/calcs_B5_starlink.py
"""
import math

out_n = [0]


def p(tag, text):
    out_n[0] += 1
    print(f"[{tag}] {text}")


def par(*rs):
    return 1.0 / sum(1.0 / r for r in rs)


print("=" * 100)
print("A. STARLINK MINI SUPPLY: voltage at the dish connector against the bank (BAT_BANK, read by INA237)")
print("=" * 100)
# Starlink Mini spec sheet p.3 (audit/datasheets/starlink_mini_spec_sheet.txt line 70): "Input Rating 12-48V 60W Max";
# line 68: "Power Consumption Average: 25-40W". The dish's real UVLO / brown-out voltage is NOT on file.
V_DISH_MIN = 12.0
P_DISH = {"avg_lo 25 W": 25.0, "avg_hi 40 W": 40.0, "max 60 W": 60.0}
p("A0", "Dish: input 12-48 V, 60 W max, 25-40 W average (starlink_mini_spec_sheet.pdf p.3). Brown-out V of the dish: NOT ON FILE")

# Path resistances, bank node to the dish input (series). Two cases: typ / worst.
R501 = 1.0e-3  # CSS2H-2512R-1L00F, BOM; BAT_BANK -> VBAT_SYS (carries dish + Pi current)
RDS_TYP = 18.0e-3  # BTG7016A RDS(ON)_25 typ (btg7016a p.35, PRQ-1010)
RDS_MAX = 33.0e-3  # BTG7016A RDS(ON)_150 max (p.36, PRQ-1011)
JP1201 = 1.0e-3  # CSS2H 1 mohm link (BOM)
PCB_TYP, PCB_MAX = 2.0e-3, 6.0e-3  # ASSUMED: SL copper + GND return, F.Cu only (layout: SL_OUT neck 1.35 mm at x=119.5)
VH_TYP, VH_MAX = 10e-3, 20e-3  # JST VH contact resistance: initial 10 mohm max, after test 20 mohm max (jst_vh p.1); x2 contacts
L_LEAD_TYP, L_LEAD_MAX = 0.3, 1.0  # m, ASSUMED: in-house 16 AWG lead, length NOT specified (HARNESS.md line 87)
rho20, alpha = 1.724e-8, 0.00393  # copper
A16 = math.pi * (1.291e-3 / 2) ** 2  # 16 AWG diameter 1.291 mm -> 1.309 mm2
r16_20 = rho20 / A16
r16_50 = r16_20 * (1 + alpha * 30)
BARREL_TYP, BARREL_MAX = 10e-3, 30e-3  # ASSUMED: 5.5/2.5 barrel plug+jack, both contacts; no rating on file (PARTS.md s.11)
p("A1", f"16 AWG: {r16_20*1e3:.2f} mohm/m at 20 C, {r16_50*1e3:.2f} mohm/m at 50 C (rho 1.724e-8, area {A16*1e6:.3f} mm2)")

R_dish_typ = RDS_TYP + JP1201 + PCB_TYP + 2 * VH_TYP + 2 * L_LEAD_TYP * r16_20 + BARREL_TYP
R_dish_max = RDS_MAX + JP1201 + PCB_MAX + 2 * VH_MAX + 2 * L_LEAD_MAX * r16_50 + BARREL_MAX
p("A2", f"Dish path VBAT_SYS -> dish (excl. R501): typ {R_dish_typ*1e3:.1f} mohm, worst {R_dish_max*1e3:.1f} mohm "
        f"= RDS(on) {RDS_TYP*1e3:.0f}/{RDS_MAX*1e3:.0f} + JP1201 1 + PCB {PCB_TYP*1e3:.0f}/{PCB_MAX*1e3:.0f} (ASSUMED) + "
        f"2xVH {2*VH_TYP*1e3:.0f}/{2*VH_MAX*1e3:.0f} + lead 2x{L_LEAD_TYP}/{L_LEAD_MAX} m + barrel {BARREL_TYP*1e3:.0f}/{BARREL_MAX*1e3:.0f} (ASSUMED)")

# Pi buck input current through R501 (shared): Pi rail 5.16 V; 1.5 A typ ASSUMED, 5 A design (ARCHITECTURE_V7 B10); eff 0.92 ASSUMED
def pi_in(vbus, i5):
    return 5.16 * i5 / 0.92 / vbus


def bank_for_dish(vd, P, R, i5):
    """Bank voltage needed so that the dish sees vd at power P."""
    idish = P / vd
    vsys = vd + idish * R
    # R501 carries dish + Pi current; iterate the Pi current on vsys
    vb = vsys + R501 * (idish + pi_in(vsys, i5))
    return vb, idish


def dish_at_bank(vb, P, R, i5):
    """Dish voltage at constant power P with bank vb (solve quadratic), None if it collapses."""
    vsys = vb
    for _ in range(50):
        disc = vsys ** 2 - 4 * R * P
        if disc < 0:
            return None, None
        vd = (vsys + math.sqrt(disc)) / 2
        idish = P / vd
        vsys = vb - R501 * (idish + pi_in(vsys, i5))
    return vd, idish


print("\nA3. Bank voltage at which the dish connector reaches its 12.0 V rated minimum:")
for name, P in P_DISH.items():
    for case, R, i5 in (("typ path, Pi 1.5 A", R_dish_typ, 1.5), ("worst path, Pi 5 A", R_dish_max, 5.0)):
        vb, idish = bank_for_dish(V_DISH_MIN, P, R, i5)
        p("A3", f"{name:12s} {case:20s}: dish {idish:.2f} A, drop {vb-V_DISH_MIN:.3f} V -> BAT_BANK must be >= {vb:.2f} V")

print("\nA4. Dish voltage at the firmware / hardware thresholds (constant power, worst path, Pi 5 A):")
thresholds = [("SPEC 1.5 dish-off / ARCH boot-refuse 12.0 V", 12.0),
              ("ARCH halt 11.0 V", 11.0),
              ("Pi buck EN stop, max 10.83 V (pi_uv_cut.md 2, designer calc)", 10.83),
              ("Pi buck EN stop, min 9.36 V (pi_uv_cut.md 2)", 9.36)]
for tname, vb in thresholds:
    for name, P in P_DISH.items():
        vd, i = dish_at_bank(vb, P, R_dish_max, 5.0)
        vdt, it = dish_at_bank(vb, P, R_dish_typ, 1.5)
        p("A4", f"bank {vb:5.2f} V ({tname}); {name:12s}: dish {vdt:.2f} V typ / {vd:.2f} V worst ({i:.2f} A) "
                f"{'< 12 V: OUT OF SPEC' if vd < 12 else 'ok'}")

# I2t curve 3 lower bound 5.5 A (btg p.55, PRQ-1032): a 60 W dish reaches it at
print("\nA5. Where the switch's own I2t curve-3 minimum (5.5 A DC, p.55) ends a 60 W dish:")
vd_i2t = 60.0 / 5.5
vb_i2t, _ = bank_for_dish(vd_i2t, 60.0, R_dish_max, 5.0)
p("A5", f"60 W draws 5.5 A at the dish at {vd_i2t:.2f} V -> bank {vb_i2t:.2f} V (worst path). Below that, curve 3 (min part) trips in tau 7-13 s")

print("\n" + "=" * 100)
print("B. BTG7016A U1201 settings")
print("=" * 100)
# OCT: IOCT = VOCT / ROCT (eq. 3 p.40), VOCT 0.46/0.50/0.54 V (p.21 PRQ-891); ROCT R1204 30.1 k 1 %
# eq. 2 p.40: IL(OCT)(TJ) = ((IOCT - 7.5 uA) * kOCT + IL(LOCT)_-40) * (1 - (TJ + 40) * kTJ * 1e-3)
# kOCT 0.729/0.835/0.941 (p.48 PRQ-1317), IL(LOCT)_-40 5.0/7.5/10.0 A (p.48 PRQ-1028), kTJ min/typ/max 0.731/0.857/0.947 (p.48)
# Check of the reading of eq.2 against Table 13: IOCT 50 uA, -40 C typ -> 43.0 A (PRQ-1022 typ 43.0)
chk = (50 - 7.5) * 0.835 + 7.5
chk150 = chk * (1 - 190 * 0.857e-3)
p("B0", f"eq.2 check: IOCT 50 uA -> {chk:.1f} A at -40 C (table 43.0 A), {chk150:.1f} A at 150 C (table 36.0 A): reading confirmed")
ROCT = 30.1e3
for case, voct, r, k, iloct, ktj in (("min", 0.46, ROCT * 1.01, 0.729, 5.0, 0.731),
                                       ("typ", 0.50, ROCT, 0.835, 7.5, 0.857),
                                       ("max", 0.54, ROCT * 0.99, 0.941, 10.0, 0.947)):
    ioct = voct / r * 1e6
    for tj in (-40, 25, 85, 150):
        il = ((ioct - 7.5) * k + iloct) * (1 - (tj + 40) * ktj * 1e-3)
        if tj in (-40, 150) or case == "typ":
            p("B1", f"OCT {case}: IOCT {ioct:.2f} uA, TJ {tj:4d} C -> IL(OCT) {il:.2f} A")
p("B1", "IOCT < 30 uA: no VDS / VS reduction of IL(OCT) (p.40, p.41); IOCT inside 6.5..55.6 uA adjustment range (p.48 PRQ-599): OK")

# I2t curve select: R1205 21.5 k 1 % vs window RI2t_3 20.74..22.46 k (p.55 PRQ-575)
r_lo, r_hi = 21.5e3 * 0.99, 21.5e3 * 1.01
p("B2", f"R1205 21.5 k 1 %: {r_lo/1e3:.3f}..{r_hi/1e3:.3f} k inside curve-3 window 20.74..22.46 k (p.55): OK -> IDC 5.5/6.1/6.7 A")
# Trip time eq.4 + eq.6 (p.50, p.51): t = tau*ln((IL^2 - ILI^2)/(IL^2 - ILx^2)) from sleep (S = S_I)
for il in (7.0, 8.0, 10.0, 12.0, 15.0, 20.0):
    slow = 13.0 * math.log((il ** 2 - 1.4 ** 2) / (il ** 2 - 6.7 ** 2))
    fast = 7.0 * math.log((il ** 2 - 2.0 ** 2) / (il ** 2 - 5.5 ** 2))
    p("B3", f"I2t curve 3 trip from cold at {il:4.1f} A: {fast:.2f} s (fast corner: tau 7 s, ILx 5.5 A, ILI 2.0 A) .. "
            f"{slow:.2f} s (slow corner: tau 13 s, ILx 6.7 A, ILI 1.4 A)")
p("B3", "Pack fuse F301/F321 10 A MINI (BOM); designer's own protection_coordination.md lists 8 FAIL rows: fuse can open "
        "before the switch at ~12 A on one pack (fuse curves not re-derived here)")

# Inductive energy at turn-off / trip, lead inductance ASSUMED 1 uH per metre of loop
for L_uH, I in ((1.0, 6.8), (1.0, 20.0), (10.0, 6.8), (15.0, 20.0)):
    E = 0.5 * L_uH * 1e-6 * I ** 2
    p("B4", f"Lead L {L_uH:4.1f} uH (ASSUMED), I {I:4.1f} A: E = {E*1e3:.3f} mJ vs EAS 26 mJ / EAR 7.3 mJ (p.11); "
            f"device rated for 10 uH at IL(NOM) without an external diode (p.45)")

# Inrush into dish capacitance C (NOT ON FILE): I = C dV/dt; normal 0.16/0.39 V/us (p.35), CLS 0.007/0.032 V/us (p.35)
for C in (2.4, 22, 100, 470, 1000):
    p("B5", f"C_out total {C:6.1f} uF (C1209 2.2 + C1203 0.1 + dish, dish NOT ON FILE): normal ON {C*0.16:.1f}..{C*0.39:.1f} A "
            f"(OCT min 8.6 A hot), CLS {C*0.007:.2f}..{C*0.032:.2f} A (limit IL(HOCT) 31 A min hot, p.47)")

# Thermal: RthJA 34.8 K/W is JEDEC 2s2p WITH vias to the first inner plane (p.12 note 2).
# Layout: EP vias (pad 15) reach only F.Cu VBAT_SYS (129 mm2); In1/In4 at the via points are GND (cleared) - see review.
for I in (3.3, 5.0, 6.0, 6.7):
    for rth in (34.8, 50.0, 60.0):
        P = I ** 2 * RDS_MAX
        tj = 70 + P * rth
        p("B6", f"I {I:.1f} A, RDS 33 mohm (150 C max), RthJA {rth:4.1f} K/W ({'datasheet 2s2p' if rth == 34.8 else 'ASSUMED, no inner-plane contact'}),"
                f" 70 C air: P {P:.2f} W, Tj {tj:.0f} C {'>= 150 C TJ(ABS) min: THERMAL SHUTDOWN possible' if tj >= 150 else ('> 130 C rule' if tj > 130 else 'ok')}")

print("\n" + "=" * 100)
print("C. IS current sense into ADS1115 AIN2 (U465)")
print("=" * 100)
R1207, R1208, R1212 = 1.00e3, 4.7e3, 1.30e3
Reff = par(R1207, R1208 + R1212)
Reff_min = par(R1207 * 0.99, (R1208 + R1212) * 0.99)
div = R1212 / (R1208 + R1212)
p("C1", f"IS load = R1207 || (R1208+R1212) = {Reff:.0f} ohm ({Reff_min:.0f} min) vs RSENSE > 820 ohm (p.57): {'OK' if Reff_min > 820 else 'FAIL'}")
k = 6900
for il, tol in ((1.5, 0.10), (3.0, 0.07), (5.0, 0.07), (6.7, 0.06), (20.0, 0.06)):
    iis = il / k
    v = iis * Reff * div
    p("C2", f"IL {il:4.1f} A: IIS {iis*1e3:.3f} mA (kILIS 6900 +/-{tol*100:.0f} %, p.73) -> SL_IMON {v*1e3:.1f} mV "
            f"({v*(1-tol)*1e3:.1f}..{v*(1+tol)*1e3:.1f})")
for name, iis in (("IIS(FAULT) min 4.4 mA", 4.4e-3), ("IIS(FAULT) max 10 mA", 10e-3), ("IIS(SAT) max 15 mA", 15e-3)):
    v = iis * Reff * div
    p("C3", f"{name} (p.69, p.71): SL_IMON {v:.3f} V vs firmware fault threshold 0.70 V and FSR 1.024 V")
# IS pin stuck at VS (internal fault) at 14.6 V and at the 26 V bus clamp: D1202 BAT54 clamps to PI_3V3
for vs in (14.6, 26.0):
    vopen = vs * (R1212 / (R1208 + R1212))
    if vopen > 3.3 + 0.24:
        i = (vs - 3.3 - 0.35) / R1208
        vclamp = 3.3 + 0.35  # VF ~0.35 V typ at 10 mA (bat54 p.2), 0.40 max
        p("C4", f"IS stuck at VS {vs} V: divider alone {vopen:.2f} V; BAT54 clamps, I {i*1e3:.1f} mA, AIN2 ~{vclamp:.2f}..{3.3+0.40:.2f} V "
                f"vs ADS1115 abs max VDD+0.3 = 3.6 V (ads1115 line 186): {'OVER' if 3.3+0.40 > 3.6 else 'ok'} (double fault only)")
    else:
        p("C4", f"IS stuck at VS {vs} V: AIN2 {vopen:.2f} V (< 3.6 V abs max)")
# D1202 leakage into SL_IMON (hot leakage NOT ON FILE; 2 uA max at 25 V, 25 C, bat54 p.2)
Rth_imon = par(R1212, R1208 + R1207)
for ileak in (2e-6, 10e-6, 30e-6):
    v = ileak * Rth_imon
    p("C5", f"D1202 reverse leakage {ileak*1e6:.0f} uA into {Rth_imon:.0f} ohm -> offset {v*1e3:.1f} mV = {v/(Reff*div/k):.2f} A apparent dish current")
p("C6", f"CSENSE C1204 10 nF x Thevenin {par(R1212, R1208 + par(R1207, 1e12))/1e3:.2f} k = "
        f"{10e-9*par(R1212, R1208 + R1207)*1e6:.1f} us >= 1 us recommended (p.63, p.78): OK")

print("\n" + "=" * 100)
print("D. DEN peak hold and IN levels at U1201 (referred to U1201 pin 1 = SL_DGND)")
print("=" * 100)
VOH = 2.9  # RP1 VOH min (docs_raspberry-pi_gpio-on-raspberry-pi.txt line 595)
IGND_MAX = 7.4e-3  # IGND(I2t_D) max, VS 20 V (p.28 PRQ-195)
lift = IGND_MAX * 47.0
i_d = (VOH - 0.25) / 22e3 + 25e-6
p("D0", f"GND-pin lift: IGND 7.4 mA max x R1206 47 ohm = {lift:.3f} V; D1205 current ~{i_d*1e3:.2f} mA -> VF <= 0.24..0.32 V (bat54 p.2: 0.24 max at 0.1 mA, 0.32 at 1 mA)")
for vf in (0.24, 0.32):
    vden = VOH - vf - 25e-6 * 4.7e3 - lift
    p("D1", f"DEN steady high (VOH 2.9, VF {vf}, 25 uA x 4.7 k, lift): {vden:.2f} V vs VDI(TH) max 2.0 V (p.19): margin {vden-2.0:+.2f} V")
vin = VOH - 25e-6 * 4.7e3 - lift
p("D2", f"IN high (VOH 2.9 V, IIN(H) 25 uA x R1201 4.7 k, lift): {vin:.2f} V vs 2.0 V max threshold: margin {vin-2.0:+.2f} V")
tau = 22e3 * 22e-9
for v0 in (2.33, 2.65):
    for vth in (2.0, 1.3, 0.8):
        p("D3", f"Hold node from {v0} V falls to DEN threshold {vth} V in {tau*math.log(v0/vth)*1e6:.0f} us after SL_SW_EN falls "
                f"(tau {tau*1e6:.0f} us; ignores the DEN pin current which only speeds it)")
p("D3", "tDEN(LR) 50..150 us (p.47): the hold makes a DEN fall after IN falls, never a DEN rise while IN is low -> no forced "
        "latch reset; reset relies on IN low > tDELAY(LR) 40..100 ms (p.42, p.47)")

print("\n" + "=" * 100)
print("E. Every Pi-driven enable during Pi boot: pad pull-up worst case (default pull per GPIO NOT ON FILE)")
print("=" * 100)
RPU_MIN = 37e3  # RP1 R_PU min (gpio doc line 667)
V33 = 3.3 * 1.05  # ASSUMED +5 % on the 3.3 V rail
lines = [
    # name, GPIO, pull-down, series R to the input, input leak (worst, flowing OUT of the pin raises the node), threshold, part
    ("SL_SW_EN -> U1201 IN", "GPIO12", 4.7e3, 4.7e3, 25e-6, 0.8, "BTG VDI(TH) min 0.8 V (p.19); IIN 25 uA max (p.20)"),
    ("AM_EN -> U1401 EN", "GPIO23", 4.7e3, 0.0, 0.5e-6, 0.66, "TPS2553 VIL 0.66 V (p.5); IEN +/-0.5 uA (p.6)"),
    ("P1_CHG_EN -> Q115 gate / Q110 gate (1 M)", "GPIO17", 2.7e3, 0.0, 0.0, 0.5, "NX138BK VGSth min 0.5 V at 25 C (nx138bk p.7 line 331); hot min NOT ON FILE"),
    ("P1_CHG_EN -> U407 EN/UVLO (33.2 k)", "GPIO17", 2.7e3, 33.2e3, 200e-9, 1.091, "LM74800 V(UVLOF) min 1.091 V, I(EN) 200 nA max (lm7480 p.5 lines 299-305)"),
    ("P2_CHG_EN -> Q116 gate / U437 EN", "GPIO27", 2.7e3, 33.2e3, 200e-9, 0.5, "as P1"),
    ("ICHG_A_EN -> Q117 gate / Q114 gate (1 M)", "GPIO22", 2.7e3, 0.0, 0.0, 0.5, "NX138BK VGSth min 0.5 V at 25 C"),
    ("CHG_VABS -> Q105 gate", "GPIO24", 2.2e3, 0.0, 0.0, 0.5, "NX138BK VGSth min 0.5 V at 25 C"),
]
for name, g, rpd, rser, ileak, vth, src in lines:
    vth_node = V33 * rpd / (rpd + RPU_MIN)
    rth = par(rpd, RPU_MIN)
    vin = vth_node + ileak * (rth + rser)
    p("E1", f"{name:44s} {g}: pull-down {rpd/1e3:.1f} k -> line {vth_node:.3f} V, input {vin:.3f} V vs off threshold {vth} V "
            f"margin {vth-vin:+.3f} V  [{src}]")
p("E2", "Pi off: PI_3V3 off, pads source nothing; every line held at 0 V by its pull-down. Pi driving high: VOH >= 2.9 V")
for name, rpd in (("SL_SW_EN", 4.7e3), ("AM_EN", 4.7e3), ("P1/P2_CHG_EN", 2.7e3), ("ICHG_A_EN", 2.7e3), ("CHG_VABS", 2.2e3)):
    p("E3", f"{name}: high-state load {3.3/rpd*1e3:.2f} mA in the pull-down vs RP1 IOH min 6.8 mA at default 4 mA drive (gpio doc line 643)")

print("\n" + "=" * 100)
print("F. TPS2553 U1401 (AudioMoth USB power)")
print("=" * 100)
for r in (52.3e3 * 0.99, 52.3e3, 52.3e3 * 1.01):
    rk = r / 1e3
    imax = 22980 / rk ** 0.94
    inom = 23950 / rk ** 0.977
    imin = 25230 / rk ** 1.016
    p("F1", f"RILIM {rk:.2f} k: IOS min {imin:.0f} / nom {inom:.0f} / max {imax:.0f} mA (eq. 1-3, tps2553 p.16-17); "
            f"inside 15..232 k (p.5): OK")
for iload in (0.0, 0.1):
    t = 150e-6 * 5.0 / (0.448 - iload)
    p("F2", f"C1403 150 uF charge to 5 V at IOS min 448 mA with {iload*1e3:.0f} mA load: {t*1e3:.2f} ms (auto-retry part; "
            f"FAULT deglitch 3..11 ms, p.7)")
p("F3", f"AM_VBUS drop at 0.45 A: rDS(on) 135 mohm max (p.6) -> {0.45*0.135*1e3:.0f} mV; +5V_PI 5.1..5.25 V (pi_rail.md) "
        f"-> AudioMoth >= {5.10-0.45*0.135:.2f} V before its cable")

print("\n" + "=" * 100)
print("G. D1201 SS54 leakage self-heating (reverse-biased at VBAT_SYS whenever the dish is on)")
print("=" * 100)
# ss54_mdd p.1: IR max 1.0 mA at 25 C and 50 mA at 100 C, both at rated 40 V; RthJA 60 C/W typ on 2"x2" copper.
# Exponential fit between the two datasheet points: IR(T) = 1 mA * 50^((T-25)/75) -> doubles every:
dbl = 75 * math.log(2) / math.log(50)
p("G0", f"IR(max) fit through (25 C, 1 mA) and (100 C, 50 mA) at 40 V: doubles every {dbl:.1f} C (ss54_mdd p.1)")
for vr_scale in (14.6 / 40, 1.0):
    for rth in (60.0, 100.0):
        for ta in (70.0, 85.0):
            tj = ta
            stable = True
            for _ in range(200):
                ir = 1e-3 * 50 ** ((tj - 25) / 75) * vr_scale
                tnew = ta + rth * 14.6 * ir
                if tnew > 200:
                    stable = False
                    break
                if abs(tnew - tj) < 1e-4:
                    break
                tj = tnew
            p("G1", f"VR 14.6 V, IR scaled x{vr_scale:.2f} from 40 V (ASSUMED), Rth {rth:.0f} C/W, local {ta:.0f} C: "
                    f"{'RUNAWAY' if not stable else f'Tj {tj:.0f} C, IR {ir*1e3:.1f} mA, {14.6*ir:.2f} W'} (Tj max 125 C, p.1)")

print("\n" + "=" * 100)
print("H. Bus sag seen by the Pi buck (U1001 EN on VBAT_SYS, C1018 1 uF) when the dish switches or faults")
print("=" * 100)
tau_en = par(97.6e3, 10.7e3) * 1.0e-6
p("H0", f"EN filter: (R1023 97.6 k || R1007 10.7 k) x C1018 1.0 uF = {tau_en*1e3:.2f} ms; EN stop 9.36..10.83 V (pi_uv_cut.md 2)")
# Source impedance: one A pack carries all (ideal-diode OR), pack internal 50 mohm ASSUMED (thermal.md), path 23.6..50.2 mohm (battery_side.md s.5)
for zname, z in (("2 packs sharing, low", par(0.05 + 0.0236, 0.05 + 0.0236) + R501), ("1 pack, high", 0.05 + 0.0502 + R501)):
    for iname, di in (("dish 60 W step at 12 V, 5 A", 5.0), ("OCT trip, hot min 8.6 A", 8.6), ("OCT trip, cold max 20 A", 20.0),
                      ("CLS into a short, IL(HOCT) 31..50 A peak", 50.0)):
        p("H1", f"Zsrc {z*1e3:5.1f} mohm ({zname}); {iname:40s}: sag {di*z:.2f} V; from a 12.0 V bank -> {12.0-di*z:.2f} V "
                f"{'(below EN stop max 10.83 V if it lasts >~ tau_en)' if 12.0-di*z < 10.83 else ''}")
p("H2", "OCT trip and CLS pulses are microsecond events (OCT) or a pulse train of unknown duty for <= 100 ms (CLS, p.31, p.35); "
        "the EN filter averages over ~10 ms: a single OCT trip cannot reach the EN stop; a 100 ms CLS burst into a short: duty NOT ON FILE")

print("\n" + "=" * 100)
print("I. J1201 JST VH and the dish lead")
print("=" * 100)
for I in (3.33, 5.0, 6.0, 6.7):
    p("I1", f"{I:.2f} A in one VH contact: {I/10*100:.0f} % of 10 A (AWG 16, standard header, incl. temperature rise, -40..105 C; jst_vh p.1)")
p("I2", f"Lead loss at 5 A, 1 m 16 AWG pair at 50 C: {5**2*2*r16_50:.2f} W, drop {5*2*r16_50*1e3:.0f} mV")
print(f"\n{out_n[0]} result lines.")
