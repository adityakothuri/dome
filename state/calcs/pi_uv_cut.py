#!/usr/bin/env python3
"""Pi 5 V buck (TPS56837, B10): hardware low-voltage cut on EN, and the force-on jumper, for netlist V6 (D-029).

Writes state/calcs/pi_uv_cut.md. Run: .venv/bin/python state/calcs/pi_uv_cut.py
Every datasheet figure is from state/datasheets/tps56837.md (SLVSGM3B) with its page; the equations are the
datasheet's own (Equations 2, 3, 4, p.14, read in refs/datasheets/txt/tps56837.txt lines 999 to 1023).
[calc] = arithmetic here. ASSUMED / NOT ON FILE = not in the repo.
"""
import itertools
import math
import pathlib

OUT = pathlib.Path(__file__).with_suffix(".md")

# ---- datasheet (tps56837.md section 4 table, p.5; section 6.3.4, p.14)
VENR_TYP, VENR_MAX = 1.18, 1.26        # EN rising threshold typ / max (p.5); NO minimum given
VENF_MIN, VENF_TYP = 1.00, 1.07        # EN falling threshold min / typ (p.5); NO maximum given
IP, IH = 1e-6, 3e-6                    # EN pull-up Ip (VEN = 1.1 V) and hysteresis current Ih (VEN = 1.3 V), typ only (p.5, p.14)
EN_REC_MAX, EN_ABS_MAX = 5.5, 6.0      # recommended max / absolute max on EN (p.4)
HYST_REC = 0.5                         # 'TI recommends setting the hysteresis at a value greater than 500mV' (p.14)

# ---- design inputs (repo files)
V_CLAMP = 26.0         # battery TVS clamp (calcs/battery_side.md line 106; rules.yaml rails VLOAD)
V_BUS_MIN = 7.65       # lowest board input with a pack at its 8 V cut-off and 7 A (calcs/low_voltage.md section 1)
V_HOLD_MIN = 13.38     # charger hold voltage worst-case low (rules.yaml R4 row 'charger hold voltage', 13.38 to 13.57 V)
V_FW_CUT = 11.0        # firmware load cut of the old SPEC 1.5 (calcs/low_voltage.md section 2 table)
TARGET_START, TARGET_STOP = 11.8, 10.4   # chosen here [design choice], see section 1

# ---- V6b (critic 2026-12-02_v6_netlist M1): RC filter on EN against the dish start-up dip
# Dish start in CLS mode (calcs/starlink_hss.md section 5; btg7016a-1epw.md p.35): the switch charges the dish input capacitance at
# 0.007 to 0.032 V/us; the dish capacitance is NOT ON FILE (22 to 780 uF is the range that section 5 shows CLS can start under the 31 A
# hot minimum). Charging current = C x dV/dt, duration = 14.6 V / (dV/dt).
DVDT = (0.007e6, 0.032e6)            # V/s, slow / fast corner (starlink_hss.md section 5)
C_DISH = (100e-6, 470e-6, 780e-6)    # F, ASSUMED range (starlink_hss.md section 5 table and its 780 uF CLS limit)
V_FULL = 14.6                        # V, full bank (charge to 14.6 V, D-018)
R_SRC = (0.040, 0.080, 0.120)        # ohm, bank source resistance seen by VLOAD: pack 30 to 100 mohm (NOT ON FILE, critic M1 range) + fuse 7.59 mohm
                                     # (fuses_lowprofile.md section 2) + lead and path: ASSUMED sweep. Only one pack may carry it (diode-OR)
C_EN_OPTIONS = (0.47e-6, 1.0e-6, 2.2e-6)   # E6 candidates for the EN capacitor
C_EN = 1.0e-6                        # chosen [design choice]: C1018 1.0 uF 25 V X7R 0603, PI_5V_EN to AGND
V_PACK_CUT = 8.0                     # V, pack cut-off (low_voltage.md section 1: vendor page, tolerance and delay NOT FOUND)

E96 = [1.00, 1.02, 1.05, 1.07, 1.10, 1.13, 1.15, 1.18, 1.21, 1.24, 1.27, 1.30, 1.33, 1.37, 1.40, 1.43, 1.47, 1.50, 1.54, 1.58,
       1.62, 1.65, 1.69, 1.74, 1.78, 1.82, 1.87, 1.91, 1.96, 2.00, 2.05, 2.10, 2.15, 2.21, 2.26, 2.32, 2.37, 2.43, 2.49, 2.55,
       2.61, 2.67, 2.74, 2.80, 2.87, 2.94, 3.01, 3.09, 3.16, 3.24, 3.32, 3.40, 3.48, 3.57, 3.65, 3.74, 3.83, 3.92, 4.02, 4.12,
       4.22, 4.32, 4.42, 4.53, 4.64, 4.75, 4.87, 4.99, 5.11, 5.23, 5.36, 5.49, 5.62, 5.76, 5.90, 6.04, 6.19, 6.34, 6.49, 6.65,
       6.81, 6.98, 7.15, 7.32, 7.50, 7.68, 7.87, 8.06, 8.25, 8.45, 8.66, 8.87, 9.09, 9.31, 9.53, 9.76]


def e96(x):
    dec = 10 ** int(f"{x:e}".split("e")[1])
    return min((m * dec for m in E96 + [10.0]), key=lambda v: abs(v - x))


def r1_r2(vstart, vstop, venr=VENR_TYP, venf=VENF_TYP, ip=IP, ih=IH):
    """Equations 2 and 3 (p.14)."""
    k = venf / venr
    r1 = (vstart * k - vstop) / (ip * (1 - k) + ih)
    r2 = r1 * venf / (vstop - venf + r1 * (ip + ih))
    return r1, r2


def v_start(r1, r2, venr, ip):
    """Rising: below the threshold only Ip flows out of EN. From Equation 4 with Ih = 0 [calc]."""
    return (venr * (r1 + r2) - r1 * r2 * ip) / r2


def v_stop(r1, r2, venf, ip, ih):
    """Falling: above the threshold Ip + Ih flow (p.14). Equation 4 solved for VIN [calc]."""
    return (venf * (r1 + r2) - r1 * r2 * (ip + ih)) / r2


def v_en(r1, r2, vin, ip, ih):
    """Equation 4 (p.14)."""
    return (r2 * vin + r1 * r2 * (ip + ih)) / (r1 + r2)


def spread(fn, r1, r2, tol=0.01, **ranges):
    vals = []
    for s1, s2 in itertools.product((1 - tol, 1 + tol), repeat=2):
        for combo in itertools.product(*ranges.values()):
            vals.append(fn(r1 * s1, r2 * s2, *combo))
    return min(vals), max(vals)


def main():
    L = []
    w = L.append
    r1c, r2c = r1_r2(TARGET_START, TARGET_STOP)
    R1, R2 = e96(r1c), e96(r2c)
    st_typ, sp_typ = v_start(R1, R2, VENR_TYP, IP), v_stop(R1, R2, VENF_TYP, IP, IH)
    # spreads: thresholds where the datasheet gives a bound; Ip / Ih typ only -> ASSUMED +/-50 % as a sensitivity
    st_lo, st_hi = spread(v_start, R1, R2, venr=(VENR_TYP, VENR_MAX), ip=(0.5 * IP, 1.5 * IP))
    sp_lo, sp_hi = spread(v_stop, R1, R2, venf=(VENF_MIN, VENF_TYP), ip=(0.5 * IP, 1.5 * IP), ih=(0.5 * IH, 1.5 * IH))
    en_clamp = max(v_en(R1 * a, R2 * b, V_CLAMP, 1.5 * IP, 1.5 * IH) for a in (0.99, 1.01) for b in (0.99, 1.01))
    hyst_typ = st_typ - sp_typ
    # force-on: R_F from VLOAD to EN in parallel with R1 (JP1001 fitted). Target divider ratio 0.19 [design choice]:
    k_t = 0.19
    rtop = R2 * (1 - k_t) / k_t
    RF = e96(1 / (1 / rtop - 1 / R1))
    rpar = 1 / (1 / R1 + 1 / RF)
    f_en_min = min((V_BUS_MIN * (R2 * b) / (rpar * a + R2 * b)) for a in (0.99, 1.01) for b in (0.99, 1.01))   # Ip helps: left out
    f_en_max = max(v_en(rpar * a, R2 * b, V_CLAMP, 1.5 * IP, 1.5 * IH) for a in (0.99, 1.01) for b in (0.99, 1.01))
    f_stop = max(v_stop(rpar * a, R2 * b, VENF_TYP, IP, IH) for a in (0.99, 1.01) for b in (0.99, 1.01))

    checks = [
        ("start, worst high, under the charger hold minimum (a full bank on hold must start the Pi)", st_hi < V_HOLD_MIN - 0.3, f"{st_hi:.2f} V < {V_HOLD_MIN - 0.3:.2f} V"),
        ("stop, worst low, above the lowest bus with a pack at its cut-off", sp_lo > V_BUS_MIN, f"{sp_lo:.2f} V > {V_BUS_MIN} V"),
        ("stop, worst high, at or under the firmware load-cut level (hardware acts after firmware)", sp_hi <= V_FW_CUT, f"{sp_hi:.2f} V <= {V_FW_CUT} V"),
        ("typical hysteresis above TI's 500 mV (p.14)", hyst_typ > HYST_REC, f"{hyst_typ:.2f} V > {HYST_REC} V"),
        ("EN at the 26 V clamp under the 5.5 V recommended maximum (p.4)", en_clamp < EN_REC_MAX, f"{en_clamp:.2f} V < {EN_REC_MAX} V"),
        ("force-on: EN above the rising maximum at the lowest bus", f_en_min > VENR_MAX, f"{f_en_min:.2f} V > {VENR_MAX} V"),
        ("force-on: EN at the 26 V clamp under 5.5 V", f_en_max < EN_REC_MAX, f"{f_en_max:.2f} V < {EN_REC_MAX} V"),
        ("force-on: stops only under the lowest bus (runs to the pack's own cut-off)", f_stop < V_BUS_MIN, f"{f_stop:.2f} V < {V_BUS_MIN} V"),
    ]

    w("# Pi 5 V buck: hardware low-voltage cut on EN, and the force-on jumper (netlist V6, D-029)\n")
    w("Generated by `state/calcs/pi_uv_cut.py`. Do not edit by hand. Paper only: nothing is measured.\n")
    w("Why: D-029 removes the supervisor MCU that drove `PI_5V_EN`. The Pi 5 V rail must come up without the Pi (the Pi cannot switch "
      "on its own supply) and must still go off before the packs are drained to their cut-off. The TPS56837 EN pin is a comparator with a "
      "switched pull-up current; TI gives the divider for an input under-voltage lockout (section 6.3.4, Figure 6-2, Equations 2 to 4, p.14).\n")
    w("## 0. Datasheet figures used (state/datasheets/tps56837.md)\n")
    w("| Figure | Value | Page |\n|---|---|---|")
    w(f"| EN rising threshold | typ {VENR_TYP} V, max {VENR_MAX} V, **no minimum given** | p.5 |")
    w(f"| EN falling threshold | min {VENF_MIN} V, typ {VENF_TYP} V, **no maximum given** | p.5 |")
    w(f"| Ip (pull-up below the threshold), Ih (added above it) | {IP*1e6:g} uA, {IH*1e6:g} uA, **typ only** | p.5, p.14 |")
    w(f"| EN recommended max / abs max | {EN_REC_MAX} V / {EN_ABS_MAX} V | p.4 |")
    w("| Equations 2, 3 (R1, R2 from VSTART, VSTOP), 4 (VEN) | as printed | p.14 |")
    w(f"| 'TI recommends setting the hysteresis at a value greater than 500mV' | | p.14 |\n")
    w("Design inputs: 26.0 V clamp (`battery_side.md`), lowest bus 7.65 V with a pack at its 8 V cut-off (`low_voltage.md` 1), "
      f"charger hold minimum {V_HOLD_MIN} V (rules.yaml R4 'charger hold voltage'), the old firmware load cut {V_FW_CUT} V (`low_voltage.md` 2).\n")
    w("## 1. Choice of the two levels [design choice]\n")
    w(f"- **Start {TARGET_START} V, stop {TARGET_STOP} V (typical targets).** Start must stay under the charger's hold level at its worst-case "
      "high threshold, or a full bank held at 13.4 V would never start the Pi (the rising threshold has a 6.8 % maximum over typical and no minimum). "
      "Stop sits under the old firmware cut (11.0 V) so the Pi, reading the INA228, can shut down cleanly first, and above the 8 V pack cut-off so the "
      "packs keep a reserve. A wide hysteresis keeps a nearly empty bank, which recovers 1 to 2 V when the load goes, from cycling the Pi quickly "
      "(LF-H rest voltage against state of charge: NOT ON FILE).")
    w("- Firmware (Pi) is still expected to halt at its own, higher level; this cut is the backstop for a hung or absent Pi.\n")
    w("## 2. Divider [calc]\n")
    w(f"- Equations 2 and 3 with the typical figures: R1 = {r1c/1e3:.1f} k, R2 = {r2c/1e3:.2f} k. Nearest E96, 1 %: **R1 = {R1/1e3:g} k "
      f"(VLOAD to EN, R1023), R2 = {R2/1e3:g} k (EN to AGND, R1007, value changed from 4.7 k)**.")
    w(f"- Start (rising): typical **{st_typ:.2f} V**; spread {st_lo:.2f} to {st_hi:.2f} V (rising threshold typ to max, 1 % resistors, Ip 0.5 to 1.5 x typ ASSUMED).")
    w(f"- Stop (falling): typical **{sp_typ:.2f} V**; spread {sp_lo:.2f} to {sp_hi:.2f} V (falling threshold min to typ, 1 % resistors, Ip and Ih 0.5 to 1.5 x typ ASSUMED).")
    w(f"- Hysteresis, typical: {hyst_typ:.2f} V.")
    w(f"- EN at the 26.0 V clamp, worst: {en_clamp:.2f} V.")
    w("- NOT COVERED: the rising threshold below typical and the falling threshold above typical (the datasheet gives neither); the spread of Ip and Ih "
      "(typical only). The bands above use typ as the missing bound: they are not datasheet guarantees.\n")
    w("## 3. Force-on jumper JP1001 (meaning kept: the Pi rail runs whatever the bus voltage) [calc]\n")
    w(f"- JP1001 (normally open) joins VLOAD to EN through **R1022 = {RF/1e3:g} k**, in parallel with R1. Fitted, the divider ratio is "
      f"{R2/(rpar+R2):.3f}: EN {f_en_min:.2f} V at the lowest bus 7.65 V (above the 1.26 V rising maximum) and {f_en_max:.2f} V at the 26.0 V clamp "
      f"(under 5.5 V). It then stops only below {f_stop:.2f} V, i.e. the rail runs until the pack's own protection cuts off.")
    w("- Before V6 the jumper lifted EN from the always-on 3.3 V rail, which is removed; the source is now VLOAD itself. No firmware is involved either way.\n")
    w("## 4. Checks (the script stops if one fails)\n")
    w("| Check | Result | Numbers |\n|---|---|---|")
    bad = []
    for name, ok, txt in checks:
        w(f"| {name} | {'PASS' if ok else 'FAIL'} | {txt} |")
        if not ok:
            bad.append(name)
    w("")
    # ---------------- section 6: EN filter (V6b)
    rth = R1 * R2 / (R1 + R2)
    tau = rth * C_EN
    w("## 5. Filter on EN against the dish start-up dip (V6b, critic 2026-12-02_v6_netlist M1) [calc]\n")
    w("The TPS56837 EN pin is a comparator with no deglitch stated (tps56837.md section 5, p.5, p.14). Without a filter, any dip of VLOAD below the stop "
      "level stops the buck at once and the Pi loses 5 V with no clean shutdown. A capacitor from EN to AGND makes the divider an RC low-pass: the dip "
      "that EN sees is the bus dip times (1 - exp(-t / tau)) for a dip of length t. TI says nothing for or against a capacitor on EN; it is a "
      "high-impedance input carrying only Ip / Ih (1 / 3 uA typ, p.5), so the capacitor's leakage must stay far below 1 uA (X7R leakage NOT ON FILE: "
      "bench).\n")
    w(f"- Divider source resistance R1 || R2 = {rth/1e3:.2f} k; with JP1001 fitted (R1022 in parallel with R1) {1/(1/R1+1/RF+1/R2)/1e3:.2f} k.")
    w(f"- Dish start transient (calcs/starlink_hss.md section 5, CLS mode): charging current C x dV/dt for 14.6 V / (dV/dt) = "
      f"{V_FULL/DVDT[1]*1e3:.2f} ms (fast corner) to {V_FULL/DVDT[0]*1e3:.2f} ms (slow corner); dish capacitance NOT ON FILE, swept "
      f"{', '.join(f'{c*1e6:.0f}' for c in C_DISH)} uF. Bus sag = current x source resistance (ASSUMED {', '.join(f'{r*1e3:.0f}' for r in R_SRC)} mohm). "
      "The dish's own start-up draw after its input is charged is NOT ON FILE (bench B3) and its running current is a real, lasting sag that no "
      "filter should hide.\n")
    w("| Dish C | Corner | Current (A) | Dip length (ms) | Bus sag at 40 / 80 / 120 mohm (V) | Seen at EN, no filter (V of bus) | 0.47 uF | **1.0 uF** | 2.2 uF |")
    w("|---|---|---|---|---|---|---|---|---|")
    worst = {c: 0.0 for c in C_EN_OPTIONS}
    worst_nf = 0.0
    for cd in C_DISH:
        for nm, dv in (("fast", DVDT[1]), ("slow", DVDT[0])):
            i = cd * dv
            tdip = V_FULL / dv
            sags = [i * r for r in R_SRC]
            seen = {c: sags[-1] * (1 - math.exp(-tdip / (rth * c))) for c in C_EN_OPTIONS}
            worst_nf = max(worst_nf, sags[-1])
            for c in C_EN_OPTIONS:
                worst[c] = max(worst[c], seen[c])
            w(f"| {cd*1e6:.0f} uF | {nm} | {i:.1f} | {tdip*1e3:.2f} | {' / '.join(f'{s:.2f}' for s in sags)} | {sags[-1]:.2f} | "
              + " | ".join(f"{seen[c]:.2f}" for c in C_EN_OPTIONS) + " |")
    w("")
    rest_nf = sp_hi + worst_nf
    rest_f = sp_hi + worst[C_EN]
    w(f"- 'Seen at EN' columns: the 120 mohm sag times (1 - exp(-t / tau)), in volts of bus (the divider ratio cancels). Worst row: no filter "
      f"{worst_nf:.2f} V, 0.47 uF {worst[C_EN_OPTIONS[0]]:.2f} V, 1.0 uF {worst[C_EN]:.2f} V, 2.2 uF {worst[C_EN_OPTIONS[2]]:.2f} V.")
    w(f"- **Chosen: C1018 = 1.0 uF 25 V X7R 0603 from PI_5V_EN to AGND, at the pin. tau = {rth/1e3:.2f} k x 1.0 uF = {tau*1e3:.1f} ms.** "
      f"The EN node is at most {en_clamp:.2f} V ({f_en_max:.2f} V with JP1001 fitted): {f_en_max/25*100:.0f} % of 25 V (ceramic 50 % rule, ground truth 16.1).")
    w(f"- Lowest resting bus from which a dish start does NOT stop the Pi (stop level at its worst high {sp_hi:.2f} V + the dip seen at EN): "
      f"**{rest_f:.2f} V with the filter, {rest_nf:.2f} V without** [calc]. Below that the dish start can still stop the Pi: firmware must not start "
      "the dish on a bank under that level (a rule for the Pi, put in ARCHITECTURE_V6.md).")
    # real under-voltage: cut delay
    k = R2 / (R1 + R2)
    def t_cross(v0, v1):
        """EN after a step of the bus from v0 to v1 (Ip + Ih flowing, the 'above threshold' state): time to reach the falling threshold (typ)."""
        e0 = v_en(R1, R2, v0, IP, IH)
        e1 = v_en(R1, R2, v1, IP, IH)
        if e1 >= VENF_TYP:
            return None
        return tau * math.log((e0 - e1) / (VENF_TYP - e1))
    steps = [(sp_typ + 0.3, sp_typ - 0.3), (sp_typ + 0.3, V_PACK_CUT), (sp_typ + 0.3, 0.0), (12.8, 0.0)]
    w("- **A real under-voltage still cuts.** A slow drain (a bank losing volts over minutes to hours) is followed by EN with a lag of tau "
      f"({tau*1e3:.0f} ms): at even 1 V per minute that is {1/60*tau*1e3:.2f} mV of bus [calc], nothing. A sudden step of the bus (a pack's own "
      "protection opening, a lead pulled) is cut after:")
    w("")
    w("| Bus step (V) | Time to the falling threshold (typ), ms |\n|---|---|")
    tmax = 0.0
    for v0, v1 in steps:
        tc = t_cross(v0, v1)
        tmax = max(tmax, tc or 0)
        w(f"| {v0:.2f} -> {v1:.2f} | {'no cut (stays above)' if tc is None else f'{tc*1e3:.1f}'} |")
    w("")
    w(f"- The longest of these is {tmax*1e3:.1f} ms. The pack's own under-voltage protection delay is NOT ON FILE (low_voltage.md section 1, D-018), "
      f"so a time race cannot be shown; what can be shown: the cut levels ({sp_lo:.2f} to {sp_hi:.2f} V) sit {sp_lo-V_PACK_CUT:.2f} V or more above the "
      f"{V_PACK_CUT} V pack cut-off, so in a drain the hardware cut acts long before any pack reaches its own protection, whatever that delay is; and "
      "in a step the Pi has lost its supply anyway (the filter only adds milliseconds to the buck's stop). The filter also delays the start by about "
      "the same few milliseconds (no effect).")
    checks6 = [("EN filter: worst dish-start dip seen at EN under the no-filter case", worst[C_EN] < worst_nf),
               ("EN filter: capacitor at or under 50 % of its 25 V rating with JP1001 fitted", f_en_max <= 12.5),
               ("EN filter: a step to 0 V cut within 50 ms", tmax < 0.050)]
    w("")
    w("| Check (section 5) | Result |\n|---|---|")
    for name, ok in checks6:
        w(f"| {name} | {'PASS' if ok else 'FAIL'} |")
        if not ok:
            bad.append(name)
    w("")
    w("## 6. What this changes in the netlist (B10)\n")
    w(f"- R1007: 4.7 k -> {R2/1e3:g} k 1 % (bottom of the divider, AGND island). New R1023 {R1/1e3:g} k 1 % from VLOAD to EN.")
    w(f"- JP1001 pin 1 from +3V3_AON to VLOAD; R1022 2.2 k -> {RF/1e3:g} k 1 %.")
    w("- PI_5V_EN is no longer a shared net (no MCU pin); PI_5V_PG keeps its 100 k pull-up, now to the buck's own output (PG may be pulled to any "
      "voltage under 5.5 V, tps56837.md pin 4 row, p.15), and gets test pad TP1004.")
    w("- Behaviour: with any pack above about 11.8 V on the bus the Pi gets 5 V without any software; the Pi decides for itself whether to boot "
      "(bootloader setting) and halts itself; below about 10.4 V the rail goes off and comes back above about 11.8 V.")
    w(f"- V6b: C1018 1.0 uF 25 V X7R 0603 from PI_5V_EN to AGND (section 5), tau {tau*1e3:.1f} ms.\n")
    OUT.write_text("\n".join(L) + "\n")
    if bad:
        raise SystemExit(f"check failed: {bad}")
    print(f"R1 {R1:g}  R2 {R2:g}  RF {RF:g}  start {st_typ:.2f} ({st_lo:.2f}..{st_hi:.2f})  stop {sp_typ:.2f} ({sp_lo:.2f}..{sp_hi:.2f})  "
          f"en26 {en_clamp:.2f}  force {f_en_min:.2f}..{f_en_max:.2f} stop {f_stop:.2f}")


if __name__ == "__main__":
    main()
