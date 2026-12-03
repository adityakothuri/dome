#!/usr/bin/env python3
"""Starlink smart high-side switch (D-029 item 4): design values for BTG7016A-1EPW.

Writes state/calcs/starlink_hss.md. Run: .venv/bin/python state/calcs/starlink_hss.py
Datasheet figures: state/datasheets/btg7016a-1epw.md (Infineon BTG7016A-1EPW Rev. 1.11, pages given).
[calc] = arithmetic here. ASSUMED = not on file. Nothing is measured.
"""
import math
from pathlib import Path

OUT = Path(__file__).with_suffix(".md")
L = []
p = L.append

# --- datasheet values (btg7016a-1epw.md)
VOCT = (0.46, 0.50, 0.54)          # V, OCT pin reference (p.21)
IOCT_RANGE = (6.5, 55.6)            # uA, OCT adjustment current (p.48)
KOCT = (0.729, 0.835, 0.941)        # overcurrent threshold ratio at -40 C (p.48)
ILOCT_M40 = (5.0, 7.5, 10.0)        # A, lowest configurable threshold at -40 C, IOCT = 7.5 uA (p.48)
KTJ = {"min": 0.947, "typ": 0.857, "max": 0.731}  # 1e-3 /C; pairing that reproduces the 150 C table rows (p.48) [calc check below]
ILOCT_150 = (4.0, 6.5, 9.0)         # A, table check (p.48)
I2T = {1: (6.8, 7.5, 8.3), 2: (6.1, 6.8, 7.4), 3: (5.5, 6.1, 6.7), 4: (4.9, 5.5, 6.0), 5: (4.4, 4.9, 5.4), 6: (4.0, 4.4, 4.9)}  # A, IDC of I2t curves (p.55)
RI2T = {1: (9.31, 10.20), 2: (14.06, 15.30), 3: (20.74, 22.46), 4: (30.91, 33.66), 5: (44.39, 48.09), 6: (65.38, 70.82)}  # kohm windows min / max (p.55)
IIS_I2T_SET = {1: (2.57, 2.83, 3.09), 2: (1.95, 2.14, 2.33), 3: (1.43, 1.58, 1.74)}  # mA, I2t-setting readback, diagnosis address #2 (p.74)
IIS_I2T_100 = {1: (2.96, 3.41, 3.85), 2: (2.42, 2.79, 3.16), 3: (1.95, 2.24, 2.54)}  # mA, I2t status 100 %, address #3 (p.75)
E96 = [100, 102, 105, 107, 110, 113, 115, 118, 121, 124, 127, 130, 133, 137, 140, 143, 147, 150, 154, 158, 162, 165, 169, 174, 178, 182, 187, 191, 196,
       200, 205, 210, 215, 221, 226, 232, 237, 243, 249, 255, 261, 267, 274, 280, 287, 294, 301, 309, 316, 324, 332, 340, 348, 357, 365, 374, 383, 392,
       402, 412, 422, 432, 442, 453, 464, 475, 487, 499, 511, 523, 536, 549, 562, 576, 590, 604, 619, 634, 649, 665, 681, 698, 715, 732, 750, 768, 787,
       806, 825, 845, 866, 887, 909, 931, 953, 976]  # IEC 60063 E96 mantissas (standard series, not a part figure)
TAU = (7.0, 10.0, 13.0)             # s, I2t time constant (p.55)
IL_I2T_I = (1.4, 1.7, 2.0)          # A, initial current for I2t (p.56)
RDS_150 = 0.033                     # ohm max at 150 C (p.36); 18 mohm typ at 25 C (p.35)
RTHJA, RTHJC_MAX = 34.8, 6.3        # K/W (p.12)
KILIS = 6900; KILIS_TOL = {1.5: 0.10, 3.0: 0.07, 5.0: 0.07, 7.5: 0.06}  # (p.73)
IIS_FAULT = (4.4, 5.5, 10.0)        # mA (p.69)
IIS_SAT = (4.4, 15.0)               # mA (p.71)
SLEW_ON = (0.16, 0.27, 0.39)        # V/us normal (p.35)
SLEW_CLS = (0.007, 0.018, 0.032)    # V/us in CLS mode (p.35)
IHOCT = {"-40": (36.0, 43.0, 50.0), "25": (34.0, 40.5, 47.0), "150": (31.0, 36.0, 41.0)}  # A (p.47)
IIN_LATCH_MAX = 25e-6               # A, IN pull-up current when DEN low (p.20)
VDI_TH = (0.8, 1.3, 2.0)            # V (p.19)
IGND_ON_MAX = 7.4e-3                # A (p.28)

# --- system values
V_BUS = (10.0, 12.8, 14.6)          # V: battery range for this task; full 14.6 V (two_pack_a.md section 0)
I_DISH_DESIGN = 5.00                # A = 60 W / 12 V (starlink_direct.md section 0)
I_DISH_BOUND = 6.00                 # A = 60 W / 10 V (starlink_direct.md section 2)
I_J1201 = 10.0                      # A, J1201 = JST VH B2PS-VH, 16 AWG, standard header: 10 A (jst_vh.pdf p.1; connectors.md section 12 row VH;
                                    # rules.yaml connector_ratings J1201). Was 10.5 A here: the Mini-Fit HCS 18 AWG figure of the header that V6b withdrew.
DERATE = 0.8                        # ground truth 16.1: connectors at <= 80 % of rated current; INT-003
TJ_LIMIT = 150.0 - 20.0             # C: TJ max 150 C (p.10) less the 20 C margin of ground truth 16.5
FUSE = 10.0                         # A, 0891010 per A pack (fuses_lowprofile.md line 38, 40)
FUSE_MIN_OPEN = [(1.35, 0.75), (2.0, 0.15), (3.5, 0.08), (6.0, 0.03)]  # (x rating, min seconds) fuses_lowprofile.md line 40
I_OTHER = 2.1 + 0.3                 # A on the same pack fuse: Pi buck input 2.13 A at 5 A (starlink_direct.md 6.4) + board, ASSUMED 0.3 A
T_AIR = 70.0; T_BOARD = 85.0         # C design-to (thermal.md section 3.3)
VOH_PI_MIN = 2.9                    # V, RP1 GPIO VOH min (rpi5.md section 1.3)
RGND = 47.0                         # ohm, Infineon reference (p.78)

def ioct(r_k, tol=0.01):
    return (VOCT[0] / (r_k * (1 + tol)) * 1e3, VOCT[1] / r_k * 1e3, VOCT[2] / (r_k * (1 - tol)) * 1e3)

def iloct_at(i_uA, corner, tj):
    k = {"min": 0, "typ": 1, "max": 2}[corner]
    base = (i_uA - 7.5) * KOCT[k] + ILOCT_M40[k]          # eq. 2 (p.40)
    return base * (1 - (tj + 40) * KTJ[corner] * 1e-3)

def t_i2t(i, ix, tau, ii):
    """eq. 4 (p.50) with the status pre-loaded to IL(I2t_I)^2 / IL(I2t_x)^2 (eq. 6, p.51)."""
    if i <= ix:
        return math.inf
    return tau * math.log((i * i - ii * ii) / (i * i - ix * ix))

def fuse_min_open(i_total):
    x = i_total / FUSE
    t = math.inf
    for mult, tmin in FUSE_MIN_OPEN:
        if x >= mult:
            t = tmin
    return t

p("# Starlink smart high-side switch: design values (D-029 item 4)")
p("")
p("Generated by `state/calcs/starlink_hss.py`. Do not edit by hand. 2 Dec 2026; V6e 3 Dec 2026 (I2t curve re-chosen against the JST VH J1201 rating and the 130 C junction rule). Part: **Infineon BTG7016A-1EPW** (PROFET Wire Guard), chosen in `state/datasheets/btg7016a-1epw.md` section 0. Every datasheet figure is cited there with its page; pages repeated here. [calc] = arithmetic here. **Not applied to `state/intent/`** (another worker owns it). Nothing is measured.")
p("")
p("## 1. Check of the threshold equation against the table [calc]")
p("")
p("Eq. 2 (p.40): IL(OCT) = [(IOCT - 7.5 uA) x kOCT + IL(LOCT)_-40] x [1 - (TJ + 40 C) x kTJ x 1e-3]. The datasheet names the kTJ rows MAX 0.947 / TYP 0.857 / MIN 0.731 (p.48) without saying which pairs with which threshold corner; the pairing below reproduces the table rows, so it is used:")
p("")
p("| Corner | kTJ used | eq. 2 at IOCT 7.5 uA, 150 C | table IL(LOCT)_150 (p.48) | eq. 2 at IOCT 50 uA, -40 C | table IL(HOCT)_-40 (p.47) |")
p("|---|---|---|---|---|---|")
for c, k in (("min", 0), ("typ", 1), ("max", 2)):
    p(f"| {c} | {KTJ[c]} | {iloct_at(7.5, c, 150):.2f} A | {ILOCT_150[k]} A | {iloct_at(50, c, -40):.2f} A | {IHOCT['-40'][k]} A |")
p("")
p("Agreement within 0.4 A at 150 C (the min row gives 4.10 against the table's 4.0). Where they differ the table wins: every minimum below is eq. 2 less 0.1 A.")
p("")

p("## 2. Overcurrent threshold resistor ROCT (fast trip)")
p("")
p("Aim: lowest threshold (hot die, worst part) at least 1.4 x the most the dish can legitimately draw, 6.00 A (60 W at 10 V, `starlink_direct.md` section 2) = 8.4 A; highest threshold as low as that allows. IOCT under 30 uA keeps the threshold free of the VDS and VS reductions (p.40, p.41). ROCT range in the reference 10 to 68 k (p.77); IOCT range 6.5 to 55.6 uA (p.48).")
p("")
p("| ROCT (1 %) | IOCT min / typ / max (uA) | Threshold min at 150 C (A) | min at 85 C | min at 25 C | typ at 25 C | max at -40 C | min / 6.0 A |")
p("|---|---|---|---|---|---|---|---|")
choice = None
for r in (20.0, 24.9, 27.4, 30.1, 33.2, 36.5, 40.2):
    i = ioct(r)
    mn150 = iloct_at(i[0], "min", 150) - 0.1
    row = (r, i, mn150, iloct_at(i[0], "min", 85) - 0.1, iloct_at(i[0], "min", 25) - 0.1, iloct_at(i[1], "typ", 25), iloct_at(i[2], "max", -40))
    p(f"| {r} k | {i[0]:.1f} / {i[1]:.1f} / {i[2]:.1f} | {row[2]:.2f} | {row[3]:.2f} | {row[4]:.2f} | {row[5]:.2f} | {row[6]:.2f} | {row[2]/I_DISH_BOUND:.2f} x |")
    if choice is None and mn150 < 1.4 * I_DISH_BOUND:
        pass
    if mn150 >= 1.4 * I_DISH_BOUND:
        choice = row
p("")
R_OCT = 30.1
i = ioct(R_OCT)
oct_min150 = iloct_at(i[0], "min", 150) - 0.1
oct_min25 = iloct_at(i[0], "min", 25) - 0.1
oct_max = iloct_at(i[2], "max", -40)
p(f"**Chosen ROCT = {R_OCT} k 1 % (anti-sulfur thick film per REL-004)**: trips between **{oct_min150:.1f} A (hot die, worst part) and {oct_max:.1f} A (cold die, worst part)**, {iloct_at(i[1], 'typ', 25):.1f} A typical at 25 C [calc]. Lowest trip / 6.0 A = {oct_min150/I_DISH_BOUND:.2f}; / 5.0 A design = {oct_min150/I_DISH_DESIGN:.2f}. The trip latches the output off; reset by IN low for 40 to 100 ms or a DEN pulse with IN low (p.42, p.47). If ROCT opens or shorts the device goes to IL(HOCT) 31 to 50 A (p.18): a fault, readable at diagnosis address #4 (p.75).")
p("")

p("## 3. I2t curve (overload protection of J1201, the lead and the pack fuse)")
p("")
p("RI2t selects one of six curves (p.55). Curve 1 is also what the device takes with RI2t open or shorted (p.17). IDC = the current the curve carries for ever ('specified for times longer than 200 s', p.56 note 2): above IDC max the I2t trip ends any overload in seconds; below IDC min it never trips. "
  "**Rules (V6e, 3 Dec 2026):** (a) IDC min at or above the dish design load 5.00 A (60 W at the sheet's 12.0 V minimum, `starlink_direct.md` section 0), so the dish never trips in its sheet range; "
  f"(b) IDC max at or below the J1201 JST VH rating x 0.8 = {I_J1201 * DERATE:.1f} A ({I_J1201:g} A, 16 AWG, standard header, VH p.1; ground truth 16.1), because a current under IDC max may flow for ever; "
  f"(c) the switch junction at IDC max for ever, 33 mohm (150 C max, p.36) x RthJA 34.8 K/W (p.12) from {T_AIR:.0f} C air, at or below {TJ_LIMIT:.0f} C (ground truth 16.5). The chosen curve is the one that meets all three with the highest IDC min.")
p("")
p(f"| Curve | RI2t window (k, p.55) | E96 1 % value inside the window | IDC min / typ / max (A) | (a) min / 5.00 A | (b) max / {I_J1201 * DERATE:.1f} A | (c) Tj at IDC max, {T_AIR:.0f} C air (C) | meets (a), (b), (c)? |")
p("|---|---|---|---|---|---|---|---|")

def e96_inside(lo, hi):
    best = None
    for dec in (1, 10, 100):
        for m in E96:
            v = m * dec / 100.0
            if lo <= v * 0.99 and v * 1.01 <= hi:
                mid = (lo + hi) / 2
                if best is None or abs(v - mid) < abs(best - mid):
                    best = v
    return best

def tj_at(i):
    return T_AIR + i * i * RDS_150 * RTHJA

CURVE_OK = {}
for c in sorted(I2T):
    lo, hi = RI2T[c]
    v = e96_inside(lo, hi)
    ok = (I2T[c][0] >= I_DISH_DESIGN, I2T[c][2] <= I_J1201 * DERATE, tj_at(I2T[c][2]) <= TJ_LIMIT)
    CURVE_OK[c] = (v, ok)
    vs = f"{v:g} k ({v*0.99:.2f} to {v*1.01:.2f})" if v else "none"
    p(f"| {c} | {lo} to {hi} | {vs} | {I2T[c][0]} / {I2T[c][1]} / {I2T[c][2]} | {I2T[c][0]/I_DISH_DESIGN:.2f} x {'pass' if ok[0] else 'FAIL'} | {I2T[c][2]/(I_J1201*DERATE):.0%} {'pass' if ok[1] else 'FAIL'} | {tj_at(I2T[c][2]):.0f} {'pass' if ok[2] else 'FAIL'} | {'**yes**' if all(ok) else 'no'} |")
p("")
good = [c for c in sorted(I2T) if all(CURVE_OK[c][1]) and CURVE_OK[c][0]]
assert good, "no I2t curve meets the three rules"
CURVE = max(good, key=lambda c: I2T[c][0])
R_I2T = CURVE_OK[CURVE][0]
IDC = I2T[CURVE]
p(f"**Chosen RI2t = {R_I2T:g} k 1 % (curve {CURVE})**: never trips below {IDC[0]} A; carries at most {IDC[2]} A for ever = {IDC[2]/(I_J1201*DERATE):.0%} of J1201's derated {I_J1201*DERATE:.1f} A ({IDC[2]/I_J1201:.0%} of its {I_J1201:g} A), junction {tj_at(IDC[2]):.0f} C at that current in {T_AIR:.0f} C air. "
  f"V6e change (3 Dec 2026): was 9.76 k (curve 1, IDC 6.8 / 7.5 / 8.3 A), which held 8.3 A for ever = 104 % of the VH's derated 8.0 A and put the junction at {tj_at(8.3):.0f} C. "
  f"Curve 2 (14.7 k) meets (a) and (b) but its 7.4 A ceiling puts the junction at {tj_at(7.4):.0f} C, over {TJ_LIMIT:.0f} C. Curves 4 to 6 trip below the 5.00 A design load.")
p(f"- **What curve {CURVE} gives up:** the old 6.00 A bound (60 W at 10 V, `starlink_direct.md` section 2). A 60 W draw stays at or under IDC min {IDC[0]} A, so is carried for ever, at {60.0/IDC[0]:.1f} V or more at the dish; below that, in the worst part, a lasting 60 W draw may end in an I2t trip (6.00 A from cold: {t_i2t(6.0, IDC[0], TAU[0], IL_I2T_I[2]):.0f} s at the fastest corner; never at the typical IDC {IDC[1]} A). The dish's sheet minimum is 12.0 V (`starlink_direct.md` section 0); below it the dish's behaviour is not on file, and the bank node must be at 12.08 V or more for 12.0 V at the dish (`starlink_direct.md` 5.2). So the trade costs nothing inside the dish's sheet range.")
p(f"- Fail-safe: RI2t open or shorted gives curve 1 (p.17) and the IS readback IIS(I2t_SHORT) / IIS(I2t_OPEN) at address #2; a missing {R_I2T:g} k therefore falls back to the old 8.3 A ceiling, and the Pi can see it at diagnosis address #2 (section 6).")
p("")
p("Trip time from cold (status pre-loaded at IL(I2t_I), eq. 4 and 6, p.50, p.51) [calc], with the chosen curve, against the pack fuse it sits behind (0891010 10 A, minimum opening times `fuses_lowprofile.md` line 40) with the Pi and board on the same fuse (2.4 A ASSUMED: Pi buck input 2.13 A at 5 A out, `starlink_direct.md` 6.4, + 0.3 A board):")
p("")
p("| Dish-side current (A) | Below the OCT trip (8.6 to 20.0 A)? | I2t trip, fastest corner (s) | slowest corner (s) | Pack fuse total (A) | fuse minimum opening (s) | Switch first, slowest corner? |")
p("|---|---|---|---|---|---|---|")
for idish in (6.0, 7.0, 8.0, 8.5, 9.0, 10.0, 10.5, 12.0, 14.0, 17.0, 20.0):
    fast = t_i2t(idish, IDC[0], TAU[0], IL_I2T_I[2])
    slow = t_i2t(idish, IDC[2], TAU[2], IL_I2T_I[0])
    tot = idish + I_OTHER
    fmin = fuse_min_open(tot)
    below_oct = "yes, I2t acts" if idish < oct_min150 else ("depends on die temperature" if idish < oct_max else "no: OCT trips in microseconds")
    if idish >= oct_max:
        first = "yes (OCT)"
    elif fmin == math.inf:
        first = "fuse not obliged to open"
    else:
        first = "yes" if slow < fmin else "**NO**"
    fs = "inf" if fast == math.inf else f"{fast:.1f}"
    ss = "never" if slow == math.inf else f"{slow:.1f}"
    fm = "none (under 135 %)" if fmin == math.inf else f"{fmin}"
    p(f"| {idish} | {below_oct} | {fs} | {ss} | {tot:.1f} | {fm} | {first} |")
p("")
p("- **Coordination gap, stated plainly:** between about 11 A and the cold OCT maximum (21 A) on the dish branch, with the Pi running, the pack fuse's minimum opening time (0.75 s at 135 %, 0.15 s at 200 %) is shorter than the I2t trip (seconds) in the slow corner. Typical fuses open far later than their minimum, and a hot die trips by OCT from 8.6 A, so the gap is a corner, not the typical case; but it is not closed on paper. It is much narrower than with the LM74910 breaker it replaces, which let a dish fault held just under its 11.3 A maximum run for ever with F301 at 147 % (`protection_coordination.md`, 'The short answer'); here every dish overload above " + f"{IDC[2]:g}" + " A is cut within seconds (8.3 A with curve 1 before V6e). The fuse figure assumes one A pack carries the whole bus (the worst case of `protection_coordination.md` 2.2); with both A packs sharing, each fuse sees less. Closing it fully needs a lower OCT (costs start-up margin) or the Pi's own fast software trip on the IS reading.")
p("")

p("### 3.1 Start-up against the I2t curve")
p("")
t_cls_slow = V_BUS[2] / (SLEW_CLS[0] * 1e6)
p(f"- The capacitive start-up (CLS, section 5) ramps the output in {V_BUS[2]/(SLEW_CLS[2]*1e6)*1e3:.2f} to {t_cls_slow*1e3:.2f} ms (14.6 V at 0.032 / 0.007 V/us, p.35). Even 21 A (the cold OCT maximum) needs {t_i2t(21.0, IDC[0], TAU[0], IL_I2T_I[2]):.2f} s to reach an I2t trip at the fastest corner [calc]: the curve cannot act during the ramp, whatever the dish capacitance.")
p(f"- The dish's own boot surge after the ramp is NOT ON FILE (`starlink_direct.md` line 88: 'boot spikes above 40 W', history only). How long the switch carries a surge before an I2t trip, fastest corner (tau {TAU[0]:g} s, IDC {IDC[0]} A) [calc]:")
p("")
p("| Surge (A) | from cold (status at IL(I2t_I) 2.0 A) (s) | from 5.00 A steady (s) |")
p("|---|---|---|")
for isur in (6.0, 7.0, 8.0):
    p(f"| {isur} | {t_i2t(isur, IDC[0], TAU[0], IL_I2T_I[2]):.1f} | {t_i2t(isur, IDC[0], TAU[0], 5.0):.1f} |")
p("")
p("- A boot surge to 8 A carried for less than the time in the right-hand column passes. Longer or larger surges are bench item B3 (dish start-up current against time), as before.")
p("")

p("## 4. Logic interface to the Pi (default OFF)")
p("")
vin_off = IIN_LATCH_MAX * (4.7e3 + 10e3)
vgnd = IGND_ON_MAX * RGND
p(f"- IN: Pi GPIO -> 10 k pull-down to module ground at the GPIO side -> RIN 4.7 k (p.77) -> IN. Pi halted or absent: the IN latch's pull-up current (25 uA max with DEN low, p.20) through 14.7 k gives {vin_off:.2f} V, under VDI(TH) min 0.8 V (p.19): **OFF** [calc]. Pi high: 3.3 V less 25 uA x 4.7 k = 3.18 V at IN against 2.0 V max threshold + {vgnd:.2f} V ground lift from IGND 7.4 mA (p.28) in RGND 47 ohm = 2.35 V: ON with 0.8 V margin; at the RP1 VOH minimum 2.9 V (rpi5.md 1.3) margin 0.43 V [calc].")
p("- DEN: same network (10 k + 4.7 k). Firmware holds DEN high while the dish is on: with DEN low and load under IL(IDLE) 0.9 to 1.7 A the device enters idle mode, where overcurrent, I2t and temperature protection are OFF (p.25, p.38). Cost 5 / 7.4 mA from the bus (p.28) while on [calc: under 0.1 W].")
p("- Start-up: PWM on IN at 30 kHz (22 to 38 kHz), 30 to 70 % duty (p.35) enters CLS mode; then IN steady high within 100 ms (tCLS, p.35). Use a Pi hardware-PWM pin (GPIO12 / GPIO13, header pins 32 / 33, `rpi5.md` 1.2).")
p("- IDL: unused, left open (p.7). RGND 47 ohm and CVSGND 22 nF at the GND pin (p.78). CVS1 100 nF at VS (p.78).")
p("")

p("## 5. Capacitive start-up (dish inrush NOT ON FILE)")
p("")
p("The dish's input capacitance and start-up surge are not on file (`starlink_direct.md` 6.1 carries 100 to 2200 uF as ASSUMED). Charging current = C x dV/dt [calc]:")
p("")
p("| Dish capacitance (ASSUMED) | Normal turn-on, 0.16 / 0.39 V/us (A) | trips OCT (8.6 A min)? | CLS mode, 0.007 / 0.032 V/us (A) | under IL(HOCT) 31 A (the CLS limit, p.31, p.47)? |")
p("|---|---|---|---|---|")
for c_uF in (22, 100, 470, 1000, 2200):
    c = c_uF * 1e-6
    n_lo, n_hi = c * SLEW_ON[0] * 1e6, c * SLEW_ON[2] * 1e6
    s_lo, s_hi = c * SLEW_CLS[0] * 1e6, c * SLEW_CLS[2] * 1e6
    p(f"| {c_uF} uF | {n_lo:.1f} / {n_hi:.1f} | {'yes' if n_hi >= oct_min150 else 'no'} | {s_lo:.2f} / {s_hi:.2f} | {'yes' if s_hi + I_DISH_BOUND < IHOCT['150'][0] else 'NO'} (with 6 A of load on top) |")
p("")
p("- **Normal turn-on trips the switch for any dish capacitance above about " + f"{oct_min150/(SLEW_ON[2]*1e6)*1e6:.0f} uF" + " [calc]. CLS start-up is required, which means a firmware PWM burst at every dish start.** In CLS the threshold is IL(HOCT) and the device auto-restarts on a 30 K dynamic temperature rise (p.31, p.35): up to about 780 uF (fast corner, + 6 A of load: (31 - 6) A / 0.032 V/us) charges under the 31 A hot minimum.")
p("- Consequence for the force-on jumper (REL-009, JP1203 in D-027): tying IN high without PWM does not start a dish with more than about 22 uF of input capacitance. A force-on would need a 30 kHz oscillator, or is dropped. Owner's call; bench test B3 decides how much capacitance the dish has.")
p("- Energy into the switch while charging the capacitor (1/2 C V^2 at 14.6 V): 100 uF 11 mJ, 470 uF 50 mJ, 2200 uF 234 mJ [calc]; the EAS rating is 26 mJ for a single inductive pulse (p.11), not a capacitive rating. Whether CLS needs restarts for large C is NOT ON FILE (no Zth figure read): bench.")
p("")

p("## 6. Current sense into the ADS1115")
p("")
R_SENSE = 1000.0
p(f"- RSENSE = **1.00 k 1 %** from IS to module ground (must be above 820 ohm, p.57; Infineon's typical is 1.2 k). VIS = IL x RSENSE / kILIS, kILIS 6900 (p.73) [calc]:")
p("")
p("| Dish current (A) | VIS typ (V) | kILIS tolerance (p.73) | VIS band (V) |")
p("|---|---|---|---|")
for il in (1.5, 3.0, 5.0, 7.5):
    v = il * R_SENSE / KILIS
    t = KILIS_TOL[il]
    p(f"| {il} | {v:.3f} | +/-{t:.0%} | {v/(1+t):.3f} to {v/(1-t):.3f} |")
p("")
p(f"- {IDC[2]:g} A (I2t curve-{CURVE} maximum) reads {IDC[2]*R_SENSE/KILIS:.2f} V. Fault current 4.4 to 10 mA (p.69) and the saturation current up to 15 mA (p.71) would drive the IS node to 4.4 V and above: **clamped**. Read 'IS above 3.0 V' as FAULT.")
p(f"- Sequential diagnosis addresses (p.74, p.75) fit the 3.3 V window with 1.00 k: I2t setting curve {CURVE} (address #2) {IIS_I2T_SET[CURVE][0]} to {IIS_I2T_SET[CURVE][2]} mA = {IIS_I2T_SET[CURVE][0]:.2f} to {IIS_I2T_SET[CURVE][2]:.2f} V (curve 1, the fallback of an open or shorted RI2t, reads {IIS_I2T_SET[1][0]} to {IIS_I2T_SET[1][2]} V: the two bands do not overlap, so firmware can tell them apart); I2t status 100 % (address #3) {IIS_I2T_100[CURVE][0]} to {IIS_I2T_100[CURVE][2]} mA; OCT setting with ROCT 30.1 k between the LOCT (0.33 to 0.52 mA) and HOCT (2.45 to 2.99 mA) codes. With Infineon's 1.2 k the curve-1 readback would reach 3.7 V and clip: the reason for 1.00 k.")
p("- Chain (Figure 54, p.77): IS -> RSENSE 1.00 k to ground at the pin -> RIS_PROT 4.7 k (p.78) -> ADC node with CSENSE 10 nF to ground [calc: tau 47 us, above the 1 us minimum of p.78] and a BAT54 clamp to the ADS1115 supply (in place of Infineon's 7 V Zener DZ1, which is above a 3.3 V ADC). Worst clamp current: (14.6 - 3.3) V / 4.7 k = 2.4 mA [calc], only while DEN is high (IS is high impedance with DEN low, p.57). Check against the ADS1115 analog-input current limit in `ads1115.md` before capture.")
p("- ADS1115 at FSR +/-4.096 V: 125 uV per LSB = 0.86 mA of dish current [calc]. Accuracy is set by kILIS (+/-7 % at 3 to 5 A), not the ADC.")
p("")

p("## 7. Heat")
p("")
p("| Case | Current (A) | Loss at 33 mohm (150 C max, p.36) (W) | Tj, 70 C air, RthJA 34.8 K/W (p.12) (C) | Tj, 85 C board, RthJC 6.3 K/W max (p.12) (C) | Against 130 C (Tj max 150 - 20) |")
p("|---|---|---|---|---|---|")
for name, il in (("dish design, 60 W at 12 V", 5.0), ("60 W at 10 V", 6.0), (f"I2t curve-{CURVE} maximum, for ever (chosen)", IDC[2]), ("I2t curve-1 maximum, for ever (before V6e, for comparison)", 8.3)):
    pw = il * il * RDS_150
    p(f"| {name} | {il} | {pw:.2f} | {T_AIR + pw*RTHJA:.0f} | {T_BOARD + pw*RTHJC_MAX:.0f} | {'pass' if T_AIR + pw*RTHJA <= 130 else 'over: thermal shutdown (150 to 200 C, p.46) acts before the I2t trip'} |")
p("")
p("- Conservative: 33 mohm is the 150 C maximum (18 mohm typical at 25 C, p.35). The 70 C air column uses the JEDEC 2s2p RthJA, which assumes vias under the exposed pad (VS) into an inner plane (p.12, p.13).")
p("")

p("## 8. Part values to carry into B12 (PROPOSAL, not applied)")
p("")
p("| Ref (proposed) | Value | Purpose | Source |")
p("|---|---|---|---|")
rows = [
    ("U12xx", "BTG7016A-1EPW (LCSC C22394341)", "smart high-side switch, replaces LM74910 + Q1201 / Q1202 / R1201 and its timing parts", "btg7016a-1epw.md"),
    ("R OCT", "30.1 k 1 %", "fast trip 8.6 to 20.0 A", "section 2"),
    ("R I2t", f"{R_I2T:g} k 1 %", f"I2t curve {CURVE}, IDC {IDC[0]} to {IDC[2]} A (V6e; was 9.76 k, curve 1)", "section 3"),
    ("R IN, R DEN", "4.7 k each", "pin protection, loss-of-ground OFF", "p.77"),
    ("R PD (IN), R PD (DEN)", "10 k each, at the GPIO side", "default OFF with the Pi halted", "section 4"),
    ("R GND", "47 ohm", "ground resistor", "p.78"),
    ("C VSGND", "22 nF", "fast-transient buffer at GND", "p.78"),
    ("C VS1", "100 nF 50 V X7R at VS", "spike filter", "p.78"),
    ("C OUT", "100 nF 50 V X7R at OUT", "ESD / EMC; 100 nF when CLS is used", "p.78 note 1"),
    ("R SENSE", "1.00 k 1 %", "IS current to voltage", "section 6"),
    ("R IS_PROT", "4.7 k", "ADC protection", "p.78"),
    ("C SENSE", "10 nF", "sense filter, tau 47 us", "section 6"),
    ("D clamp", "BAT54HT1G to the ADS1115 supply", "replaces the 7 V Zener for a 3.3 V ADC", "section 6"),
    ("kept", "SMDJ16A TVS, SS54 at J1201; J1201 Mini-Fit 2-circuit", "output surge (D-029 item 4)", "starlink_direct.md 6.2"),
    ("not fitted", "DZ2 33 V, ROL / T1 / RPD 47 k (open load in OFF)", "the bus TVS covers DZ2's job; open-load-off not needed", "p.78"),
]
for r in rows:
    p(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |")
p("")
p("## 9. Open")
p("- Dish input capacitance and start-up surge: NOT ON FILE (bench B3). Decides whether CLS start-up suffices and whether ROCT can stay at 30.1 k.")
p("- The switch's response time from IL >= IL(OCT) to off, and its Zth curve: not read from the datasheet (figures only). Needed for the far-end-short case of `starlink_kick.md`.")
p("- Stock: 70 at JLC assembly on 2 Dec 2026, under the 500 of REL-011. Fallback on the same footprint: BTS7008-1EPP (section 0 of the part note).")

OUT.write_text("\n".join(L) + "\n")
print(f"wrote {OUT}; OCT {oct_min150:.2f}..{oct_max:.2f} A; I2t curve {CURVE} RI2t {R_I2T:g} k IDC {IDC}")
