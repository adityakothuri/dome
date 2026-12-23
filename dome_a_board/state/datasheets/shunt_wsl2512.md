# WSL2512 2 mohm 1 % (Vishay Dale) : block B4, current-sense shunt in each pack port, bus side of the FETs

Source: `refs/datasheets/wsl.pdf`, Vishay document 30100, revision 20-Nov-2026 (text: `refs/datasheets/txt/wsl.txt`). Fetched from vishay.com/docs/30100/wsl.pdf.
Every fact carries its page as (p.N). Nothing here is from memory. **[calc]** marks my arithmetic.

## 1. Package and ordering
- WSL2512: 2512 size, metal strip, all-welded construction (p.1). Two terminals, Kelvin sensing is by PCB traces ("Typical sensing traces" in the dimension drawing, p.2).
- Part number structure (p.1): WSL2512 + value (2L000 = 0.002 ohm) + tolerance (F = 1 %) + packaging (EA = lead-free tape and reel). So **WSL25122L000FEA**. A trailing dash number such as "18" is a "special" code (p.1); what -18 means is not in this datasheet.
- Resistance range at 1 % for the 2512: 0.0005 to 0.5 ohm (p.1). Reel 2000 (p.3).
- JLCPCB assembly stock, live lookup 2026-11-29: WSL25122L000FEA C844899, **6,391**; WSL25122L000FEA18 C844691, 9,243.

## 2. Pin table
| Terminal | Planned connection on Dome A |
|---|---|
| 1 | Battery bus copper; Kelvin trace to INA186 IN+ (through 10 ohm) |
| 2 | Q1 drain copper; Kelvin trace to INA186 IN- (through 10 ohm) |

## 3. Ratings (p.1, p.2)
| Parameter | Value |
|---|---|
| Power rating at 70 C, WSL2512 | 1.0 W |
| Operating temperature | -65 to +170 C |
| Maximum working voltage | (P x R)^0.5 |

## 5. Key electrical values we design with
| Parameter | Value | Page |
|---|---|---|
| Tolerance | 1 % (F) | p.1 |
| Component TCR, WSL2512, 1 mohm to 2.9 mohm | +/-275 ppm/C (-55 to +155 C, including the copper terminals) | p.2 |
| Element TCR | under 20 ppm/C | p.2 |
| Inductance | 0.5 nH to 5 nH | p.1 |
| Thermal EMF | under 3 uV/C | p.1 |
| Qualification | AEC-Q200 | p.1 |

## 8. Design numbers for Dome A **[calc]**
- 7.3 A: 107 mW, 11 % of rating. 10.7 A (highest trip): 229 mW, 23 %. Inside the 80 % rule by a wide margin.
- Drop at 7.3 A: 14.6 mV.
- Tolerance over temperature: 1 % + 275 ppm/C x 60 C = 2.65 %.
- Fault pulse: 126 A rising over 5.4 us is about 0.1 mJ; 199 A, about 0.2 mJ.
- Inductance: 5 nH at the 29 A/us of a dead short adds 146 mV across the shunt, more than the 20 mV resistive trip level. It makes the trip earlier, not later; it also means a fast, harmless current edge of 4 A/us or more reads as an overcurrent for as long as the edge lasts. The INA186 input filter (0.44 us) and its 37 kHz bandwidth are what keep that from reaching the comparator.

## 9. Layout
Kelvin traces from the inner edges of the pads, routed as a pair to the INA186 (`ina186.md` section 9). Solder pad dimensions are on p.2 (2512 row not extracted here).

## 11. CONCERNS for Dome A
1. **TCR of a 2 mohm part is +/-275 ppm/C**, far worse than the under-20 ppm/C element figure, because of the copper terminals (p.2). It contributes 1.65 % over +/-60 C, the largest single term in the trip tolerance.
2. **Parasitic inductance up to 5 nH** (p.1): at 5 nH a current edge of 4 A/us or faster produces more voltage than the 20 mV trip level by itself (section 8), so fast edges are over-read. Good for short-circuit detection, a possible source of false trips, and the reason for the input filter.
3. **The "-18" suffix is not explained in this datasheet.** Order the plain WSL25122L000FEA (C844899) unless the special code is identified.
4. Checked, no issue: 1 W at 70 C against 0.23 W worst case; -65 to 170 C; AEC-Q200.

## 12. NOT FOUND
- Power derating above 70 C as numbers (curve on p.3 not read).
- Pulse or surge rating as numbers (a "PULSE CAPABILITY" figure is on p.3, not read).
- Land pattern values for the 2512 (table row not extracted).
- Meaning of the "-18" special code.
