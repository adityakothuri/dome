# CRCW120647R0FKEAHP (Vishay Draloric, LCSC C3008836) : block B7, R701 (R_PV, 47 ohm between the solar diode and the OR node)

Source: `refs/datasheets/crcw-hp.pdf`, Vishay "CRCW-HP e3 Pulse Proof, High Power Thick Film Chip Resistors", document 20043, revision 08-Sep-2021, 10 pages (text: `refs/datasheets/txt/crcw-hp.txt`). From the supplier link for C3008836, 2026-11-30.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure. PROPOSED part (state/OPEN_PARTS.md), not yet approved by the owner.
Page 5 (single-pulse and continuous-pulse curves) was read on a rendered image on 2026-11-30; pages 6 and 9 in the second pass the same day.

Stock (JLC assembly lookup, 2026-11-30): `C3008836 | CRCW120647R0FKEAHP | Vishay Intertech | 1206 | Extended | stock 4303 | 1+ $0.1192`

## 1. Package and ordering
1206 (RR3216M), double-side printed resistor element (p.1). Part number: CRCW1206 + 47R0 + F (1 %) + K (100 ppm/K) + EA + HP (pulse proof, high power) (p.3). Dimensions (p.9, confirmed on the rendered page p.9): L 3.1 +/- 0.20, W 1.6 +/- 0.15, H 0.5 +/- 0.15, terminations T1 0.5 +/- 0.20 (bottom) and T2 0.45 +/- 0.20 (top) mm, 10 mg. **Recommended solder pads, reflow (p.9): gap G 1.50, pad length Y 1.05, pad width X 1.8, overall Z 3.60 mm** (wave: 1.40 / 1.40 / 1.95 / 4.20). Compare with the standard 1206 footprint assumed in `footprints.md`.

## 2. Pin table
Two terminals, no polarity: 1 = AON_PV_K (D702 cathode), 2 = AON_VIN.

## 3. Ratings, CRCW1206-HP (p.1)
| Parameter | Value |
|---|---|
| Rated dissipation P70 | 0.75 W (needs a board thermal resistance <= 110 K/W, note 3) |
| Operating voltage Umax, AC rms / DC | 200 V |
| Insulation voltage, 1 min | 300 V |
| Operating temperature | -55 to +155 C; film temperature 155 C max |
| Resistance range, tolerance, TCR | 1 ohm to 1 Mohm; 1 %; +/-100 ppm/K |
| Drift at P70 | <= 2 % after 1000 h, <= 4 % after 8000 h |
| Qualification | AEC-Q200 |

## 5. Pulse load (p.5)
- Single pulse, CRCW1206-HP [curve, read by eye from the log-log plot, treat as +/-40 %]: about 300 W at 100 us, **about 80 W at 1 ms**, about 25 W at 10 ms. Condition: fewer than 1000 pulses, mean power near zero, peak voltage within the limit of p.6.
- Pulse voltage limit, CRCW1206-HP line (p.6, confirmed on the rendered page p.6) [curve, by eye]: about 700 V flat up to about 0.5 ms, about 650 V at 1 ms, about 400 V at 10 ms, falling to about 200 V at 1 s and longer; the continuous limit is 200 V.
- Derating (p.6, same page): 0.75 W up to 70 C ambient, straight line to zero at 155 C; 0.62 W at 85 C [calc].

## 6. Default state / 7. I2C / 8. Reference schematic
Not applicable to this part.

## 11. CONCERNS for Dome A
1. **Surge: 9 W for about 1 ms (12 mJ, `always_on.md` section 1) against about 80 W at 1 ms = about 11 %** [curve]; even at the low end of the reading error (48 W) it is 19 %. Pass. Peak voltage across it sqrt(9 W x 47 ohm) = 20.6 V [calc], 3 % of the about 650 V pulse limit at 1 ms (p.6).
2. Continuous: 19 mW at 20 mA = 2.5 % of 0.75 W. Pass.
3. Thick film, not stated as anti-sulfur in the text read (REL-004 asks for anti-sulfur parts in sense, feedback and divider paths; R701 is a series power resistor, not one of those).
4. Stock 4,303, Extended.

## 12. NOT FOUND
Sulfur test statement.
