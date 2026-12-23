# PV string cold Voc

Voc limit at 25 C: 46.0 V (approved, D-004). Temp coefficient -0.35 %/C (ASSUMED).

| Case | Cell temp (C) | Voc (V) |
|---|---|---|
| Salonga, cool dawn | 15 | 47.61 |
| Dallas burn-in, cold dawn | -10 | 51.64 |

**Design cold Voc = 52 V** (worst case 51.64 V rounded up).

What follows from it:
- TVS standoff must be >= 1.1 x 52 = 57.2 V (SPEC B2).
- A part at the 80% rule needs a rating >= 65.0 V for the steady cold Voc alone,
  and >= clamp voltage / 0.8 for the surge case (clamp voltage comes from the TVS datasheet: calcs/pv_tvs, next).
- Ceramic capacitors at the 50% rule need >= 104 V rating. A 100 V part sits at 52% in the Dallas cold case
  (2 points over the rule) and 48% at Salonga. Open choice for Gate 1: accept 100 V parts with that
  logged exception for the burn-in only, or buy 200/250 V parts for the PV-side ceramics.

D-045 (3 Dec 2026, owner: panels in SERIES again): this file is the netlist basis again (D-043 parallel figures are in git history). Panel figures still ASSUMED (R-002).
