# Bulk capacitors for the charger: PV / input side and battery / output side (slot 7)

Parts covered: Panasonic OS-CON 100SXV15M and 80SXV27MX; Taiyo Yuden HMK325C7475KN-TE and HMK325B7225KN-T; Panasonic OS-CON 25SVPF100M, 25SVPF47M, 35SVPF39M; Murata GRM32ER71E226KE15L.

Sources (all downloaded from the LCSC copies):
- `refs/datasheets/oscon_sxv_100sxv15m.pdf`: Panasonic "Conductive Polymer Aluminum Solid Capacitors, Surface Mount Type, SXV series", dated 05-Mar-21 (p.1, p.2). Text: `refs/datasheets/txt/oscon_sxv_100sxv15m.txt`.
- `refs/datasheets/oscon_svpf_25svpf100m.pdf`: Panasonic OS-CON SVPF series, dated 01 Nov. 2015 (p.1, p.2). Text: `refs/datasheets/txt/oscon_svpf_25svpf100m.txt`.
- `refs/datasheets/hmk325c7475kn.pdf`: Taiyo Yuden spec sheet MSASH32NSC7475KTCA01 (previous PN HMK325C7475KN-TE), dated 2023.09.04 (p.1). Text: `refs/datasheets/txt/hmk325c7475kn.txt`.
- `refs/datasheets/hmk325b7225kn.pdf`: Taiyo Yuden spec sheet MSASH32NSB7225KTNA01 (previous PN HMK325B7225KN-T). Text: `refs/datasheets/txt/hmk325b7225kn.txt`.
- `refs/datasheets/grm32er71e226ke15.pdf`: Murata reference sheet GRM32ER71E226KE15. Text: `refs/datasheets/txt/grm32er71e226ke15.txt`.

Every fact carries its page as (p.N) in the file named. Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure. Stock and price are from the JLCPCB assembly lookup on 2026-11-28.

Requirement (from `bq25756.md` concern 10): at least 80 uF after DC-bias derating on the charger input and again on its output. Input side sees up to 58 V (ACOV), output side up to 14.6 V.

---

## A. PV / charger input side

### A1. Panasonic OS-CON SXV (100SXV15M, 80SXV27MX, 100SXV15MX)
What it is: Panasonic calls the series "Conductive Polymer Aluminum Solid Capacitors" (p.1, p.2). It is not a hybrid. See concern 2 for a wording problem in the same PDF.

Series (p.1): category temperature -55 to +125 C; rated voltage 63 to 100 V; tolerance +/-20 % (120 Hz, 20 C); endurance +125 C 1000 h at rated voltage, capacitance change within +/-20 %; damp heat +60 C, 90 to 95 % RH, 1000 h, within +/-20 %.

Case sizes (p.1), diameter D +/-0.5 mm, **height L +0.1 / -0.4 mm**, base W x H +/-0.2 mm:
| Size code | D | L (height) | Height max [calc] | Base W x H | C | P |
|---|---|---|---|---|---|---|
| E7 | 8.0 | 6.9 | 7.0 | 8.3 x 8.3 | 9.0 | 3.2 |
| F8 | 10.0 | 7.9 | **8.0** | 10.3 x 10.3 | 11.0 | 4.6 |
| E12 | 8.0 | 11.9 | **12.0** | 8.3 x 8.3 | 9.0 | 3.2 |
| F12 | 10.0 | 12.6 | 12.7 | 10.3 x 10.3 | 11.0 | 4.6 |

Ratings (p.2). Ripple is given two ways: for 105 C < Tx <= 125 C, and for Tx <= 105 C (note *1). ESR is at 100 to 300 kHz, 20 C (note *2). Leakage is "after 2 minutes" (note *4).
| Part | LCSC | Stock | V | C | Size | Height max | Ripple (125 C / 105 C) | ESR max | Leakage max | tan d |
|---|---|---|---|---|---|---|---|---|---|---|
| **100SXV15M** | C542593 | **1059** | 100 V | 15 uF | E12, 8.0 x 11.9 | **12.0 mm** | 730 / 2350 mA rms | 40 mohm | 75 uA | 0.12 |
| 80SXV27MX | C542598 | **297** | 80 V | 27 uF | F8, 10.0 x 7.9 | 8.0 mm | 660 / 2080 mA rms | 55 mohm | 108 uA | 0.12 |
| 100SXV15MX | C542588 | 6 | 100 V | 15 uF | F8, 10.0 x 7.9 | 8.0 mm | 630 / 2000 mA rms | 60 mohm | 75 uA | 0.12 |
| 80SXV56M (the EVM part) | C2161932 | 10 | 80 V | 56 uF | F12, 10.0 x 12.6 | 12.7 mm | 980 / 3100 mA rms | 28 mohm | 224 uA | 0.12 |

Effective capacitance: the datasheet gives no DC-bias derating for this type; the only stated spreads are the +/-20 % tolerance and a further +/-20 % allowed change over endurance (p.1).
| Part | Per part, nominal / at -20 % | Parts for 80 uF nominal | Parts for 80 uF at -20 % | Voltage use at 58 V |
|---|---|---|---|---|
| 100SXV15M | 15 / 12 uF | 6 (90 uF) | **7 (84 uF)** | 58 % |
| 80SXV27MX | 27 / 21.6 uF | 3 (81 uF) | 4 (86.4 uF) | 72.5 % |

### A2. 100 V MLCC in 1210 (Taiyo Yuden)
| | HMK325C7475KN-TE (now MSASH32NSC7475KTCA01) | HMK325B7225KN-T (now MSASH32NSB7225KTNA01) |
|---|---|---|
| LCSC / stock | C697607 / **46004** | C92775 / **29654** |
| Capacitance, tolerance | 4.7 uF +/-10 % (p.1) | 2.2 uF +/-10 % (p.1) |
| Rated voltage | 100 V (p.1) | 100 V (p.1) |
| Dielectric, range | X7S, -55 to +125 C (p.1) | X7R, -55 to +125 C (p.1) |
| Size | 1210: L 3.2 +/-0.30, W 2.5 +/-0.20, **T 1.9 +/-0.20 mm** (p.1); the chart page header says "t = 2.1 mm MAX" (p.2) | 1210: W 2.5 +/-0.2, **T 1.9 +/-0.2 mm** (p.1); "t = 2.1 mm MAX" (p.2) |
| DC-bias curve (p.2) [curve] | about -52 % at 40 V, **-64 % at 52 V**, -68 % at 58 V, -70 % at 60 V, -85 % at 100 V | about -45 % at 40 V, **-55 % at 52 V**, -60 % at 58 V, -62 % at 60 V, -80 % at 100 V |
| **Effective capacitance at 52 V** [calc] | **about 1.7 uF** | **about 1.0 uF** |
| Effective capacitance at 58 V [calc] | about 1.5 uF | about 0.9 uF |
| **Parts for 80 uF effective at 52 V / at 58 V** [calc] | **47 / 53** | **80 / 89** |
| Temperature curve (p.2) [curve] | about -8 % at -55 C, 0 near 25 to 45 C, about -10 % at 85 C, -20 % at 125 C | about -6 % at -55 C, 0 near 25 to 45 C, about -6 % at 85 C, -10 % at 125 C |
| Ripple-current heating at 100 kHz (p.2) [curve] | about 10 C rise at 2.2 A rms | about 10 C rise at 1.3 A rms |
| tan d max | 3.5 % (p.1) | not read |

Both spec sheets carry the notice "The data is reference only" (p.1, p.2): the DC-bias curve is typical, not guaranteed, and it does not include the +/-10 % tolerance or the temperature change.

No 100 V, 4.7 uF, true X7R part in 1210 or 1812 was found in stock (the stock search for "100V 4.7uF X7R 1210" and "... 1812" returned no major-maker rows). 1812 X7R 2.2 uF: Taiyo HMK432B7225KM-T (C319194, stock 1867) and TDK C4532X7R2A225KT0L0U (C329963, stock 528); their LCSC datasheets are general catalogues with no DC-bias curve, so no effective value can be given.

---

## B. Battery / charger output side

### B1. Panasonic OS-CON SVPF (25 V and 35 V)
What it is: "Conductive Polymer Aluminum Solid Capacitors" (p.1, p.2). Not a hybrid.

Series (p.1): category temperature -55 to +105 C; endurance +105 C 5000 h at rated voltage; tolerance +/-20 %; damp heat +60 C, 90 to 95 %, 1000 h. Case E7 = 8.0 mm diameter x 6.9 mm, base 8.3 x 8.3 mm; C6 = 6.3 x 5.9 mm, base 6.6 x 6.6 mm (p.1). Height tolerance: the text shows "L -0.4" with the upper figure not legible; the SXV sheet for the same cans gives +0.1 / -0.4.

Ratings (p.2). Ripple at 100 kHz, +105 C (note 1). Leakage after 2 minutes (note 4).
| Part | LCSC | Stock | V | C | Size, height | Ripple | ESR max | **Leakage max** | Voltage use at 14.6 V |
|---|---|---|---|---|---|---|---|---|---|
| **25SVPF100M** | C136279 | **1543** | 25 V | 100 uF | E7, 6.9 mm (about 7.0 max) | 3200 mA rms | 24 mohm | **500 uA** | 58 % |
| 25SVPF47M | C136280 | 2588 | 25 V | 47 uF | C6, 5.9 mm | 2800 mA rms | 30 mohm | 235 uA | 58 % |
| 35SVPF39M | C189474 | 1006 | 35 V | 39 uF | E7, 6.9 mm | 2800 mA rms | 30 mohm | 273 uA | 42 % |

| Part | Per part, nominal / at -20 % | Parts for 80 uF nominal | Parts for 80 uF at -20 % |
|---|---|---|---|
| 25SVPF100M | 100 / 80 uF | 1 | **1 exactly (80.0 uF, no margin); 2 for margin** |
| 25SVPF47M | 47 / 37.6 uF | 2 (94 uF) | 3 (112.8 uF) |
| 35SVPF39M | 39 / 31.2 uF | 3 (117 uF) | 3 (93.6 uF) |

### B2. 22 uF 25 V X7R 1210 MLCC
| Part | LCSC | Stock | What the datasheet gives |
|---|---|---|---|
| Murata GRM32ER71E226KE15L | C21397 | 83978 | 22 uF +/-10 %, DC 25 V, X7R (R7): -15 to +15 % over -55 to +125 C; 3.2 +/-0.3 x 2.5 +/-0.2 x **2.5 +/-0.2 mm thick** (p.1). **No DC-bias curve or value in this sheet.** |
| Samsung CL32B226KAJNNNE | C309062 | 84932 | The LCSC datasheet is Samsung's general catalogue; no DC-bias data for this part. Not usable as evidence. |
| Yageo CC1210KKX7R8BB226 | C5341638 | 57484 | Datasheet not read. |
| Taiyo Yuden TMK325B7226KM-PR | C337451 | 8684 | The LCSC datasheet is the general catalogue; no DC-bias curve. |

**Effective capacitance at 14.6 V for the 22 uF 25 V X7R 1210: NOT FOUND.** None of the datasheets I could download contains the curve, and the makers' own characteristic pages (Taiyo Yuden TYCOMPAS, TDK chart sheets) returned web pages, not documents. I will not quote a number from memory. The count of parts for 80 uF cannot be given until the curve is fetched (Murata SimSurfing or the Taiyo Yuden spec sheet for TMK325B7226KM-PR).

---

## CONCERNS for Dome A
1. **Input side: there is no polymer part that is at once rated 80 to 100 V, 8 mm tall or less, and in stock at 500 or more.** The in-stock part (100SXV15M, 1059) is 12.0 mm tall (p.2, sxv). The 8.0 mm parts are 80SXV27MX (stock 297) and 100SXV15MX (stock 6). Searches for other makers' 80 to 100 V SMD polymer parts found only 9.2 to 12.5 mm tall cans from Chinese makers (ChuangHui SV120M101E9R2R4Z00ZZ, C51026701, stock 550, 6.3 x 9.2 mm; jieerrui ML80V22M8X10, C55829077, stock 6352, 8 x 10 mm; jieerrui MA80V33M10X10, C54321632, stock 5613, 10 x 10.5 mm; none read). The choices are: (a) seven 100SXV15M at 12.0 mm, placed outside the 8 mm zone, about $18 of parts and about 7 x 8.3 x 8.3 mm of board; (b) four 80SXV27MX at 8.0 mm, with stock at 297 against the 500 floor; (c) ceramics only, 47 to 53 pieces of 4.7 uF. Option (a) meets every rule except height. This needs a decision with CAD.
2. **"No liquid electrolyte" cannot be confirmed from the Panasonic PDFs alone.** The series title says "Conductive Polymer Aluminum Solid Capacitors" (sxv p.1, p.2; svpf p.1, p.2), and nothing calls them hybrid. But the general caution pages bundled in the same SXV PDF say "Our products there is a product are using an electrolyte solution" (sxv p.4) and "Do not lick the electrolyte" (sxv p.5). That text is generic to Panasonic's capacitor notices and does not name the SXV series. Read strictly, the datasheet does not state "contains no liquid". If the no-liquid rule is hard, get a written statement from Panasonic.
3. **80SXV parts would run at 72.5 % of rating at the 58 V ACOV point** and would see the TVS clamp (up to 93.6 V) in a surge, over their 80 V rating. No surge-voltage rating was found in the SXV sheet. The 100 V parts are at 58 % and 94 %.
4. **Ceramic 50 % rule:** 100 V MLCCs at 52 V are at 52 %, two points over the rule (already logged in `calcs/pv_cold_voc.md`). The DC-bias loss is the larger problem: only 36 % (4.7 uF X7S) or 45 % (2.2 uF X7R) of nominal remains at 52 V [curve].
5. **Output side: OS-CON leakage is large against the 1 mA idle budget.** 25SVPF100M: 500 uA max each after 2 minutes (svpf p.2). 25SVPF47M: 235 uA. 35SVPF39M: 273 uA. These are maximum limits at rated voltage; the datasheet gives no typical value and no value at 14.6 V. Any polymer capacitor that sits on the battery bus all the time counts against the budget at its datasheet maximum unless measured. The charger's output capacitors are on the battery side of everything. This is the main reason to make as much of the output 80 uF as possible from ceramics, and it is blocked by concern 6.
6. **The 22 uF 25 V X7R DC-bias value at 14.6 V is not in any datasheet I could obtain** (section B2). The part count for the ceramic route is therefore open.
7. **25SVPF100M meets 80 uF only at exactly -20 % tolerance with nothing in hand** (100 uF x 0.8 = 80.0 uF), and the endurance limit allows a further 20 % change (svpf p.1). Use two, or one plus ceramics.
8. **SVPF category temperature is 105 C, not 125 C** (svpf p.1). Meets the -40 to +85 C minimum; does not meet the 125 C preference. Life is 5000 h at 105 C at rated voltage; the datasheet gives no life-versus-temperature formula in the pages read.
9. **Ripple current:** the charger input capacitors see the buck-mode input ripple. 100SXV15M is rated 2350 mA rms each at or below 105 C (sxv p.2); seven share the current, so this is comfortable. The MLCCs heat about 10 C at 2.2 A rms (4.7 uF) [curve].
10. **MLCC height is no issue** (2.1 mm max, 2.7 mm max for the Murata 22 uF); OS-CON E7 cans are about 7.0 mm.

## NOT FOUND
- DC-bias curve for any 22 uF 25 V X7R 1210 part.
- DC-bias curves for the 1812 100 V parts.
- Typical leakage current, or leakage at reduced voltage, for the OS-CON parts.
- Surge voltage rating for SXV and SVPF.
- An explicit "no liquid electrolyte" statement for SXV or SVPF.
- Life versus temperature formula for the OS-CON parts.

## Alternatives considered
All listed above with LCSC numbers and stock. Rejected outright: Panasonic 63SXV parts (63 V rating is 92 % used at 58 V; 63SXV68M C385883 stock 357, 63SXV100M C3274502 stock 111); KEMET A768 parts at 63 V and below (A768KE276M1JLAE054, C1883600, stock 159); every wet aluminium electrolytic the search returned (not allowed). Hybrid polymer parts were not searched for, as they are not allowed.
