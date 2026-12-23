"""Sheet 09 round 2 [calc] for notes 1, 3, 8 (critic r1 L4, L14; 9 Dec 2026). NOMINAL values only, no tolerance stack.
Values: state/intent/B01_charger.yaml (R144 9.09 k, R145 + R154 226.2 k, R146 26.7 k, R147 37.4 k, R148 34.8 k,
R150 / R155 / R158 / R176 47 k, R156 / R157 / R168 6.8 M). REGN 5.0 V; enable high 4.9 V (note 7), low 0.05 V (52 uA x VOL,
assumed). Comparator inputs draw no DC current (CMOS, tlv7022.md). NTC: 10 k at 25 C, beta 3380 or 3435 (part NOT ON FILE, R-018).
Full nodal solve: cold tap loaded by BOTH feedbacks (A2: R158 + R156, A1: R176 + R168); hot tap unloaded (pins 6 only);
NTC node loaded by R155 + R157 to A2_CHG_EN."""
import math

REGN, EN_H, EN_L = 5.0, 4.9, 0.05
R1, RT2 = 9.09e3, 226.2e3
RS_T, RS_M, RS_B = 26.7e3, 37.4e3, 34.8e3
RSER, RFB = 47e3, 6.8e6


def ntc(t, b):
    return 10e3 * math.exp(b * (1 / (t + 273.15) - 1 / 298.15))


def cold_tap(en2, en1):
    """Cold tap voltage with both feedback paths loading it (Thevenin of the string at the cold tap)."""
    vth = REGN * (RS_M + RS_B) / (RS_T + RS_M + RS_B)
    rth = RS_T * (RS_M + RS_B) / (RS_T + RS_M + RS_B)
    rf = RSER + RFB
    g = 1 / rth + 2 / rf
    return (vth / rth + en2 / rf + en1 / rf) / g, rth


def hot_tap():
    return REGN * RS_B / (RS_T + RS_M + RS_B)


def node(t, b, en2):
    rp = RT2 * ntc(t, b) / (RT2 + ntc(t, b))
    rf = RSER + RFB
    g = 1 / R1 + 1 / rp + 1 / rf
    return (REGN / R1 + en2 / rf) / g


def pin3(en2, en1):
    vt, _ = cold_tap(en2, en1)
    return vt + (en2 - vt) * RSER / (RSER + RFB)


def pin5(t, b, en2):
    n = node(t, b, en2)
    return n + (en2 - n) * RSER / (RSER + RFB)


def solve(f, lo, hi):
    for _ in range(80):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


vt0, rth = cold_tap(0, 0)
print(f"string Thevenin at the cold tap {rth/1e3:.2f} k; R158 + that = {(RSER+rth)/1e3:.1f} k source for R156")
print(f"cold tap unloaded {100*(REGN*(RS_M+RS_B)/(RS_T+RS_M+RS_B))/REGN:.2f} %, hot tap {100*hot_tap()/REGN:.2f} %")
i25 = REGN / (R1 + RT2 * 10e3 / (RT2 + 10e3))
print(f"node divider current at 25 C: {i25*1e3:.3f} mA; node shorted: {REGN/R1*1e3:.3f} mA (5.2 V: {5.2/R1*1e3:.3f} mA)")
# hysteresis step at pin 3 / pin 5 (dV = (V_EN - V_x) x Rs / (Rs + 6.8 M))
for en1 in (EN_H, EN_L):
    d3 = pin3(EN_H, en1) - pin3(EN_L, en1)
    print(f"pin 3 step EN 4.9 -> 0.05 V (A1 EN {en1} V): {d3*1e3:.1f} mV")
rs_hot = RSER + 1 / (1 / R1 + 1 / (RT2 * ntc(44.6, 3380) / (RT2 + ntc(44.6, 3380))))
print(f"hot source R155 + node Thevenin at 44.6 C = {rs_hot/1e3:.1f} k; pin 5 step {1e3*(pin5(44.6,3380,EN_H)-pin5(44.6,3380,EN_L)):.1f} mV")
print("trip / release, deg C (cold: node rises above pin 3; hot: pin 5 falls below the hot tap)")
for b in (3380, 3435):
    for en1, s in ((EN_H, "A1 enabled"), (EN_L, "A1 tripped")):
        ct = solve(lambda t: node(t, b, EN_H) - pin3(EN_H, en1), -20, 20)
        cr = solve(lambda t: node(t, b, EN_L) - pin3(EN_L, en1), -20, 20)
        ht = solve(lambda t: pin5(t, b, EN_H) - hot_tap(), 30, 60)
        hr = solve(lambda t: pin5(t, b, EN_L) - hot_tap(), 30, 60)
        print(f"B{b} {s:10s}: cold trip {ct:5.2f} release {cr:5.2f}; hot trip {ht:5.2f} release {hr:5.2f}")
# cross-shift: how much A1's state moves A2's cold trip
for b in (3380, 3435):
    a = solve(lambda t: node(t, b, EN_H) - pin3(EN_H, EN_H), -20, 20)
    c = solve(lambda t: node(t, b, EN_H) - pin3(EN_H, EN_L), -20, 20)
    print(f"B{b}: A1 state moves A2's cold trip by {a-c:.2f} C (A1 enabled {a:.2f}, tripped {c:.2f})")
# acceptance substitutes in J102 (M1): node % and expected window state
cold_pct = 100 * pin3(EN_H, EN_H) / REGN
hot_pct = 100 * hot_tap() / REGN
for r in (10e3, 33e3, 4.3e3, None, 0.0):
    if r is None:
        rp, name = RT2, "open"
    elif r == 0:
        rp, name = 0.0, "short"
    else:
        rp, name = RT2 * r / (RT2 + r), f"{r/1e3:g} k"
    pct = 100 * rp / (R1 + rp)
    state = "HIGH (in window)" if hot_pct < pct < cold_pct else "LOW"
    print(f"J102 {name:6s}: CHG_TS2 {pct:5.1f} % = {pct*0.05:.2f} V at 5.0 V -> A2_CHG_EN {state}")
