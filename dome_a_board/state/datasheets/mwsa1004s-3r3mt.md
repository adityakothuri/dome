# MWSA1004S-3R3MT (Sunlord, LCSC C408483) : block B10, buck inductor L1001 for the 5 V Pi rail (TPS56837)

Source: `refs/datasheets/mwsa1004s.pdf`, Shenzhen Sunlord Electronics "Molded SMD Power Inductors - MWSA-S Series" catalogue section, "Revised 2023/09/13", 31 pages. Already in the repo. **The PDF is image-only: `refs/datasheets/txt/mwsa1004s.txt` is empty (pdftotext returns nothing).** Every value below was read from rendered page images: p.1, p.2 (dimension row at 200 dpi), p.8 (table rows at 200 dpi), p.11 (notes at 190 dpi), p.24 (3R3MT curve at 200 dpi).
A part-specific Sunlord specification sheet was looked for (LCSC datasheet link for C408483: none attached on 2026-11-29) and not found. Every page of the catalogue carries: "All information and data presented in this Catalog are for information only. You are requested to approve our product specification before your ordering." (p.2, p.8).
Every fact carries its page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye.

Stock (JLC assembly lookup, 2026-11-29): `C408483 | MWSA1004S-3R3MT | Sunlord | SMD,11x10mm | Extended | stock 1657 | 1+ $0.2697`

## 1. Package and ordering
- Moulded SMD power inductor; "Metal material for large current and low DCR"; "Closed magnetic circuit design reduces leakage flux"; halogen free, RoHS (p.1).
- Part number build (p.1): MWSA + size code 1004S (external dimensions L x W x H 10.0 x 11.0 x 3.8 mm) + 3R3 (3.3 uH) + M (+/-20 %) + T (tape and reel) + optional design code (blank = standard).
- Dimensions, row MWSA1004S (p.2, mm): A 10.0 +/- 0.3; B 11.0 +/- 0.5; **C (height) 3.8 +/- 0.2, so 4.0 mm maximum**; D (terminal length) 2.0 +/- 0.5; E (terminal width) 3.0 +/- 0.5.
- **Recommended land pattern, row MWSA1004S (p.2, mm, all "Typ."): I 4.1, J 5.4, H 4.1.** On the drawing I is the pad dimension along the part, J the gap between the two pads, H the pad dimension across the part. Overall span I + J + I = 13.6 [calc].
- AEC-Q200: not stated in this catalogue section.

## 2. Pin table
| Pin | Name | Datasheet function (p.2) | Planned connection on Dome A |
|---|---|---|---|
| 1 | (none) | Terminal; the drawing shows two identical terminals and a top marking "XXX" with no polarity or dot | TPS56837 SW |
| 2 | (none) | Terminal | Buck output (C1002 side) |

No polarity. The terminals are not numbered.

## 3. Absolute maximum ratings
- **"Absolute maximum voltage 30 VDC"** (note 7, p.11).
- Operating temperature **-40 C to +125 C (including self-heating)** (p.1).
- Storage temperature: NOT FOUND in the pages read.

## 4. Recommended operating conditions
"Rated current: Isat or Irms, whichever is smaller" (note 2, p.11). For this part that is 9.50 A.

## 5. Key electrical values we design with (p.8, row MWSA1004S-3R3MT; columns confirmed on the 200 dpi crop)
| Parameter | Value |
|---|---|
| Inductance at 100 kHz, 1 V | 3.3 uH +/-20 % |
| DC resistance | **11.8 mohm max** (the only DCR column is "Max.") |
| Saturation current Isat | **12.8 A in the "Max." column, 16.0 A in the "Typ." column** |
| Heat rating current Irms | **9.50 A in the "Max." column, 11.0 A in the "Typ." column** |

Definitions (notes, p.11):
1. All test data referenced to 20 C ambient.
3. Isat(Typ): DC current at which the inductance drops approximately 30 % from its value without current.
4. Isat(Max): the same wording, "drops approximate 30 %". The catalogue does not say how the Max and Typ figures differ; the Max column holds the smaller number, so it reads as the guaranteed (worst part) figure.
5. Irms(Typ): DC current that causes a temperature rise of 40 C from 20 C ambient.
6. Irms(Max): DC current that causes a temperature rise of 20 C from 20 C ambient.

**Saturation curve for this exact value (p.24, "MWSA1004S-3R3MT", typical) [curve]:**
| DC bias (A) | Inductance (uH) | Change | Temperature rise (C) |
|---|---|---|---|
| 0 | 3.3 | 0 | 0 |
| 6 | about 3.1 | -6 % | about 10 |
| 9 | about 2.9 | -12 % | about 22 |
| 11 | about 2.75 | -17 % | about 29 |
| 12.8 | about 2.65 | -20 % | about 36 |
| 16 | about 2.35 | -29 % | about 52 |
| 21 | about 1.95 | -41 % | about 80 |
| 27 | about 1.4 | -58 % | off scale (over 100) |

The roll-off is gradual (soft saturation): there is no knee. The 16 A point agrees with the Typ. Isat definition (30 % drop). The curve's temperature rise at 9.5 A (about 23 C) and 11 A (about 29 C) is close to, but not the same as, the 20 C / 40 C of notes 5 and 6.

## 6 / 7. Default state, I2C
Not applicable.

## 8. Reference schematic
None.

## 9. Layout
Land pattern only (p.2).

## 10. Thermal
Loss at 5 A DC = 5^2 x 11.8 mohm = 0.30 W maximum at 20 C copper [calc]; the curve gives a rise of under 10 C at 5 A (p.24) [curve]. At 45 C ambient the part is near 55 C against the 125 C limit that includes self-heating (p.1).

## 11. CONCERNS for Dome A
1. **This is catalogue data, and the catalogue says so.** "For information only. You are requested to approve our product specification before your ordering" (p.2, p.8). No part-level specification sheet could be fetched (none on LCSC, Sunlord's site not tried beyond that). The numbers below are the best available, not a guaranteed specification.
2. **Inductance at the operating current is already down.** At the 5 A load plus ripple (normal worst peak 6.27 A, pi_rail.md) the typical curve shows about -6 % (p.24) [curve]; with the -20 % tolerance the worst-case inductance at peak is about 2.5 uH [calc: 3.3 x 0.8 x 0.94]. The ripple calculation in pi_rail.md uses -20 % only.
3. **Fault peak 11.0 A (pi_rail.md) against Isat 12.8 A "Max." is 86 %, over the 80 % rule.** At 11 A the typical curve shows about -17 % inductance (p.24) [curve], so the inductor does not collapse, but the ripple grows by about 20 % and the real peak is a little above 11.0 A. Against the Typ. figure (16.0 A) it is 69 %.
4. **Continuous current rating is 9.50 A for a 20 C rise (p.8, note 6 p.11).** The 5 A load is 53 % of that [calc]; the buck's valley limit (up to 8.5 A, so up to 9.8 A load before limiting, pi_rail.md line 145) can hold the inductor just above 9.5 A continuously in an overload. Rise would then be about 23 to 29 C (p.24) [curve]: hot but inside 125 C at 45 C ambient.
5. Voltage: absolute maximum 30 VDC (note 7, p.11) against 14.6 V battery maximum: 49 %.
6. **Temperature range starts at exactly -40 C** and includes self-heating (p.1). Meets -40 to +85 C with no margin at the cold end.
7. Height 4.0 mm maximum (p.2).
8. The recommended pads are large: 4.1 x 4.1 mm each with a 5.4 mm gap (p.2). A generic "10 x 10 mm inductor" footprint will not match.
9. **Stock 1657 on 2026-11-29**, Extended class. Enough for the order, but a single-source moulded inductor with no second maker read.
10. Whether the part is AEC-Q200 qualified: NOT FOUND.

## 12. NOT FOUND
- A part-specific specification sheet (the catalogue asks for one to be approved).
- Storage temperature; AEC-Q200; self-resonant frequency.
- How "Isat (Max.)" differs from "Isat (Typ.)" (both notes use the same 30 % wording).
- Inductance or Isat against temperature (all data at 20 C).
- Core loss data.
- Terminal numbering (none; no polarity).
