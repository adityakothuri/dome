# 1440-PV-48-D (Bourns) : external DC surge arrester at the PV cable entry (candidate, not chosen)

Source: `refs/datasheets/bourns_1440.pdf`, Bourns "1440 Series - IEC Class II DC Surge Protective Device", REV. 06/25 (p.4), disclaimer page K2540 05/26R (p.5), 5 pages. Downloaded 4 Dec 2026 from https://www.bourns.com/docs/Product-Datasheets/1440.pdf (maker site). No text dump made.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [inference] marks a reading the datasheet does not state in words.

## 1. Package and ordering
- DIN-rail module, 35 mm symmetrical rail (p.3); replaceable (plug-in) modular design (p.1); thermoplastic UL 94V0 enclosure (p.3).
- Ordering code 1440-PV-xxxx-x: PV = photovoltaic application code; 48 = 48 VDC network; P = single protection, D = V configuration, Y = Y configuration (p.3). The 48 V rating is offered as -P and -D only, no -Y (p.1).
- **For Dome A: 1440-PV-48-D** (V configuration: two protection elements, + to PE and - to PE, drawing p.4). V-configuration body 36 mm wide, 90 mm tall, 69 mm deep [read from the dimension drawing, p.4].
- Title on pages 1, 2, 3 says "IEC Class II" but the feature list and table say "IEC/EN 61643-31 compliant Class I + Class II / T1+T2" (p.1). Treated as Class II at minimum.

## 2. Terminals (no pins)
| Terminal | Datasheet | Planned connection |
|---|---|---|
| + | V-config drawing (p.4) | PV+ conductor at the cable entry |
| - | same | PV- conductor at the cable entry |
| PE | same | box earth / earth electrode (the board has no earth) |
| C / NO / NC | remote signalling contact, 250 V / 0.5 A AC, 125 V / 0.2 A DC (p.3) | optional, not planned |
Screw terminals: single strand #2 AWG or 35 mm2; multi-strand #4 AWG or 25 mm2 (p.3). Minimum conductor size: NOT IN DATASHEET.

## 3. Ratings (1440-PV-48-x column, p.1)
| Parameter | Value |
|---|---|
| Network voltage Un DC | 48 VDC |
| Max. operating voltage Uc DC | **85 VDC** |
| Ucpv (separately named) | NOT IN DATASHEET (the series is PV-coded; only "Uc DC" is given) |
| Protection mode, 48 V model | **Single CM** (Note 1: CM = +/PE or -/PE; CM/DM is offered only on 100 V and 200 V models) |
| Nominal discharge current In, 8/20 us | **20 kA** |
| Max. discharge current Imax, 1 impulse 8/20 us | **50 kA** |
| Impulse discharge current Iimp, 10/350 us | 7.5 kA |
| Protection level Up | **<= 0.6 kV** (both rows of the 48 V column, P and D) |
| Short-circuit current rating Iscpv | 25 kA |
| Leakage current at Uc | < 100 uA |
| Follow current | None |
| Technology | High energy MOV with advanced thermal disconnector (TD+) (p.1) |

## 4. Operating conditions (p.3)
Operating temperature -40 to +85 C; altitude <= 4000 m; **IP 20** (needs an enclosure).

## 5. Values for the coordination calc
- Up <= 0.6 kV per mode (+/PE or -/PE) (p.1). **Line to line (+ to -) protection level: NOT IN DATASHEET.** With the V configuration a + to - surge passes through both elements in series [inference from the p.4 drawing], so up to about 2 x 0.6 = 1.2 kV [calc, not a datasheet figure].
- Uc 85 V DC per element with leakage < 100 uA (p.1): at 85 V per element, so at least 170 V line to line [calc], this arrester carries only leakage.
- Residual voltage at lower currents (1 kA, 5 kA), V-I curve: NOT IN DATASHEET.
- Response time: NOT IN DATASHEET.

## 6-8. Default state, I2C, reference schematic
Not applicable. No installation diagram beyond the terminal drawings (p.4).

## 9. Installation guidance
Lead length, PE conductor size, backup fuse: NOT IN DATASHEET.

## 10. Thermal
Not applicable (leakage < 100 uA at Uc, p.1).

## 11. CONCERNS for Dome A
1. Up <= 0.6 kV to PE and an unstated (about 1.2 kV [calc]) line-to-line level, against the BQ25756's 85 V: this arrester protects the box wiring and the board TVS's insulation, not the charger. See `calcs/pv_spd_candidates.md`.
2. No differential-mode element on the 48 V model (p.1): a + to - surge sees two CM elements in series.
3. IP 20 (p.3): must sit inside the sealed box or in its own enclosure.
4. Uc 85 V (p.1) is 1.63 x the 52 V cold Voc [calc] and above the 59.1 V hot-plug ring (`calcs/pv_cable.md` 2): no false conduction.
5. Header title "Class II" vs table "Class I + Class II" (p.1 to p.3): ask Bourns if it matters.

## 12. NOT IN DATASHEET
Ucpv as a named figure; line-to-line Up; residual voltage at 1 kA / 5 kA; V-I curve; response time; lead length guidance; PE conductor size; backup fuse; price; stock. Price and stock were not checked.
