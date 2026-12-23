#!/usr/bin/env python3
"""PV string cold open-circuit voltage: the number every PV-side rating hangs on.

Inputs and where they come from:
  VOC_LIMIT_25C  46 V   approved design limit for the 2-panel series string at 25 C cell
                        temperature (state/DECISIONS.md D-004, from the old design's
                        prompt.md:258-259). Nameplate is about 44 V.
  TEMPCO         ASSUMED. No panel model is recorded, so no datasheet coefficient exists.
                        Crystalline-silicon Voc coefficients are usually quoted between
                        -0.25 and -0.35 %/C; the steeper (worse) end is used.
  T_MIN          ASSUMED per site. Salonga air is 25 to 35 C by SPEC 0.1; 15 C covers a
                        cool pre-dawn. The board is also burned in outdoors in Dallas from
                        Dec 19 to Jan 1 (SPEC section 15), where a clear dawn can be well
                        below freezing; -10 C is used.
Formula: Voc(T) = Voc(25) * (1 + TEMPCO * (T - 25)).  Dawn = cold cells at low light, which
is when Voc is highest relative to the operating point; irradiance correction is ignored
(conservative, it would lower Voc slightly).
"""
VOC_LIMIT_25C = 46.0
TEMPCO = -0.0035          # per C, ASSUMED worst-case end of the usual range
SITES = {"Salonga, cool dawn": 15.0, "Dallas burn-in, cold dawn": -10.0}

rows = []
for site, t in SITES.items():
    rows.append((site, t, VOC_LIMIT_25C * (1 + TEMPCO * (t - 25.0))))
worst = max(r[2] for r in rows)
design = float(int(worst) + 1)        # round up to the next whole volt

print("# PV string cold Voc\n")
print(f"Voc limit at 25 C: {VOC_LIMIT_25C:.1f} V (approved, D-004). Temp coefficient {TEMPCO*100:.2f} %/C (ASSUMED).\n")
print("| Case | Cell temp (C) | Voc (V) |\n|---|---|---|")
for site, t, v in rows:
    print(f"| {site} | {t:.0f} | {v:.2f} |")
print(f"\n**Design cold Voc = {design:.0f} V** (worst case {worst:.2f} V rounded up).\n")
print("What follows from it:")
print(f"- TVS standoff must be >= 1.1 x {design:.0f} = {1.1*design:.1f} V (SPEC B2).")
print(f"- A part at the 80% rule needs a rating >= {design/0.8:.1f} V for the steady cold Voc alone,")
print("  and >= clamp voltage / 0.8 for the surge case (clamp voltage comes from the TVS datasheet: calcs/pv_tvs, next).")
print(f"- Ceramic capacitors at the 50% rule need >= {2*design:.0f} V rating. A 100 V part sits at {design:.0f}% in the Dallas cold case")
print(f"  (2 points over the rule) and {rows[0][2]:.0f}% at Salonga. Open choice for Gate 1: accept 100 V parts with that")
print("  logged exception for the burn-in only, or buy 200/250 V parts for the PV-side ceramics.")
