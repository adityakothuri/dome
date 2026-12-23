"""Sheet 09 node arithmetic quoted in the sheet notes [calc] (9 Dec 2026). Values from state/intent/B01_charger.yaml:
R144 9.09 k, R145 182 k, R154 44.2 k (sheet 08: R119 9.09 k, R120 226 k); taps 73.00 / 35.19 % of REGN (AG 2)."""
R1, R2, R3, R120 = 9.09, 182.0, 44.2, 226.0
RT2 = R2 + R3
def node(n, rt2=RT2):
    p = rt2 * n / (rt2 + n) if n else 0.0
    return p / (R1 + p)
def ntc_at(frac, rt2):
    rp = frac * R1 / (1 - frac)
    return 1 / (1 / rp - 1 / rt2)
for name, n in (("25 C, 10 k", 10.0), ("open / unplugged", 1e12), ("shorted", 0.0)):
    v = node(n)
    print(f"{name:18s} CHG_TS2 {100*v:6.2f} % of REGN = {5*v:.3f} V at 5.0 V; CHG_TS2_MID {5*v*R3/RT2:.3f} V")
for tap, f in (("cold", 0.7300), ("hot", 0.3519)):
    a, b = ntc_at(f, RT2), ntc_at(f, R120)
    print(f"{tap} tap {100*f:.2f} %: NTC at trip {a:.3f} k (A2, RT2 226.2 k) vs {b:.3f} k (A1, 226 k): {100*(a-b)/b:+.3f} %")
print(f"MID ratio {R3/RT2:.4f}; node divider current, open lead, 5.2 V: {1000*5.2/(R1+RT2):.1f} uA; "
      f"R144 dissipation max {5.2**2/R1:.2f} mW (node shorted)")
