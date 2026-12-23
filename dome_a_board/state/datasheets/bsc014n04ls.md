# BSC014N04LS (Infineon, LCSC C2760081) : block B10, ideal-diode FET Q1001 on the 5 V Pi rail (driven by the LM74700-Q1)

Source: `refs/datasheets/bsc014n04ls.pdf`, Infineon "BSC014N04LS OptiMOS Power-MOSFET, 40 V", Final Data Sheet Rev. 2.7, 2020-05-15, 13 pages (text: `refs/datasheets/txt/bsc014n04ls.txt`). Already in the repo.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a diagram on the rendered p.8. The pin drawing was read on a rendered image of p.1; the min / typ / max columns are as in the text tables (pp.3 to 5), which extract cleanly.

Stock (JLC assembly lookup, 2026-11-29): `C2760081 | BSC014N04LS | Infineon Technologies | TDSON-8FL | Extended | stock 7554 | 1+ $0.3068`. Other rows in the same lookup are different parts: BSC014N04LSI (C2934854), BSC014N04LSTATMA1 (C2998682, listed as TDSON-8 5.2x5.5), and a JSMSEMI part.

## 1. Package and ordering
- Package "TDSON-8 FL (enlarged source interconnection)" (p.1); type / ordering code BSC014N04LS, marking 014N04LS (p.1). The outline is headed PG-TDSON-8-FL (p.11).
- N-channel, logic level, 100 % avalanche tested, qualified to JEDEC (J-STD20, JESD22) for target applications, Pb-free, halogen-free (p.1). Not stated as AEC-Q101.
- Outline, mm, min / max (p.10): **A (height) 0.90 / 1.20**; A1 0.15 / 0.35; b 0.26 / 0.54; D 4.80 / 5.35; D1 3.70 / 4.40; D2 0.02 / 0.23; E 5.70 / 6.10; E1 5.90 / 6.42; E2 3.88 / 4.42; e 1.27; L 0.69 / 0.90; M 0.45 / 0.69.
- Recommended board pads and stencil apertures: Figure 2, p.11. The drawing shows one large drain pad with four tabs at 1.27 mm pitch, **one merged copper pad for the three source leads**, and a separate gate pad. The dimension text on the rendered page is too small to read reliably at the resolution used: take the footprint from the figure at high zoom, not from this summary.

## 2. Pin table (p.1: package drawing and internal circuit)
| Pin | Name | Datasheet function (p.1) | Planned connection on Dome A |
|---|---|---|---|
| 1 | S | Source ("S 1") | Buck output (LM74700 ANODE side) |
| 2 | S | Source ("S 2") | Buck output |
| 3 | S | Source ("S 3") | Buck output |
| 4 | G | Gate ("G 4") | LM74700 GATE |
| 5 | D | Drain ("5 D") | +5V_PI (LM74700 CATHODE side) |
| 6 | D | Drain ("6 D") | +5V_PI |
| 7 | D | Drain ("7 D") | +5V_PI |
| 8 | D | Drain ("8 D") | +5V_PI |
| Bottom pad | D | The bottom view shows the large exposed pad as one piece with leads 5 to 8 (p.1); the board-pad figure makes it one copper area with the drain tabs (p.11) | +5V_PI |

Body diode: anode at source, cathode at drain (symbol, p.1). With source = buck output and drain = +5V_PI the body diode conducts from the buck to the Pi and blocks reverse current from the Pi side, which is the ideal-diode orientation.

## 3. Maximum ratings (Table 2, p.3, TA = 25 C)
| Parameter | Max | Condition |
|---|---|---|
| Continuous drain current | 198 A / 125 A | VGS = 10 V, TC = 25 / 100 C |
| Continuous drain current | 170 A / 107 A | VGS = 4.5 V, TC = 25 / 100 C |
| Continuous drain current | **32 A** | VGS = 10 V, TA = 25 C, RthJA = 50 K/W |
| Pulsed drain current | 792 A | TC = 25 C |
| Avalanche current / energy, single pulse | 50 A / 170 mJ | |
| **Gate-source voltage VGS** | **-20 V to +20 V** | |
| Power dissipation | 96 W / 2.5 W | TC = 25 C / TA = 25 C at 50 K/W |
| Operating and storage temperature | -55 to +150 C | |

V(BR)DSS 40 V minimum (p.4).

## 4. Recommended operating conditions
None given separately.

## 5. Key electrical values we design with (Tj = 25 C)
| Parameter | Conditions | Min | Typ | Max | Page |
|---|---|---|---|---|---|
| Drain-source breakdown V(BR)DSS | VGS = 0, ID = 1 mA | 40 V | | | p.4 |
| **Gate threshold VGS(th)** | VDS = VGS, ID = 250 uA | **1.2 V** | | **2 V** | p.4 |
| Zero-gate-voltage drain current IDSS | VDS = 40 V, 25 C | | 0.1 uA | 1 uA | p.4 |
| IDSS | VDS = 40 V, 125 C | | 10 uA | 100 uA | p.4 |
| Gate-source leakage IGSS | VGS = 20 V | | 10 nA | 100 nA | p.4 |
| **RDS(on)** | **VGS = 4.5 V, ID = 50 A** | | **1.5 mohm** | **1.9 mohm** | p.4 |
| **RDS(on)** | **VGS = 10 V, ID = 50 A** | | **1.1 mohm** | **1.4 mohm** | p.4 |
| Gate resistance RG | | 0.45 ohm | 0.9 ohm | 1.8 ohm | p.4 |
| Ciss | VDS = 20 V, 1 MHz | | 4300 pF | 6020 pF | p.4 |
| Coss | | | 1200 pF | 1680 pF | p.4 |
| Crss | | | 100 pF | 200 pF | p.4 |
| **Total gate charge Qg** | VGS 0 to 10 V, VDD 20 V, 50 A | | **61 nC** | **85 nC** | p.4 |
| Total gate charge Qg | VGS 0 to 4.5 V | | 31 nC | 44 nC | p.4 |
| Qg(sync) | VDS = 0.1 V, VGS 0 to 4.5 V | | 24 nC | | p.4 |
| Qgs / Qgd | | | 11 / 9.8 nC | - / 14 nC | p.4 |
| Gate plateau voltage | | | 2.5 V | | p.4 |
| **Body diode forward voltage VSD** | VGS = 0, IF = 50 A | | **0.82 V** | **1 V** | p.5 |
| Diode continuous forward current | TC = 25 C | | | 96 A | p.5 |
| Reverse recovery time / charge | 20 V, 50 A, 400 A/us | | 32 ns / 44 nC | 64 ns / - | p.5 |

Diagrams (p.8) [curve]:
- Diagram 9, RDS(on) against Tj at VGS = 10 V, 50 A: max line about 1.0 mohm at -55 C, 1.4 at 25 C, about 1.75 at 85 C, about 2.4 at 150 C. No such diagram is given for VGS = 4.5 V; scaling the 4.5 V maximum by the same ratio gives about 2.4 mohm at 85 C [calc: 1.9 x 1.75 / 1.4].
- Diagram 10, typical VGS(th) at 250 uA: about 1.65 V at -55 C, about 1.6 V at -40 C, about 1.45 V at 25 C, about 1.2 V at 85 C.
- Diagram 12, body diode at low current: at 5 A about 0.72 V typical and about 0.85 V on the "25 C, max" curve; at 150 C about 0.55 V typical.

## 6. Default state at power-up
A discrete FET. With the gate at source potential it is off and only the body diode conducts (source to drain), so the Pi rail still comes up through the diode at about 0.7 to 0.85 V below the buck output until the LM74700 enhances the gate.

## 7. I2C
Not applicable.

## 8. Reference schematic
None in this datasheet.

## 9. Layout
Board pads and stencil apertures in Figure 2 (p.11). Thermal figures assume 6 cm2 of 70 um copper on the drain (note 2, p.3).

## 10. Thermal (Table 3, p.3)
- **RthJC bottom: 0.8 K/W typical, 1.3 K/W maximum.** RthJC top: 20 K/W maximum. RthJA: 50 K/W maximum on 6 cm2 cooling area (40 x 40 x 1.5 mm FR4, one layer 70 um, vertical, still air).
- At 5 A fully enhanced: 5^2 x 2.4 mohm = 0.06 W at 85 C junction [calc]. In the LM74700's forward-regulation mode (about 20 mV across the FET, lm74700-q1.md) it is 5 A x 20 mV = 0.10 W [calc]. Rise at 50 K/W: about 5 C.
- If the gate is never driven (controller fault), the body diode carries 5 A at about 0.72 to 0.85 V: **3.6 to 4.3 W [calc], which is above the 2.5 W rating at 25 C ambient on 6 cm2 (p.3).**

## 11. CONCERNS for Dome A
1. **Pin numbering: 1, 2, 3 = source; 4 = gate; 5, 6, 7, 8 and the bottom pad = drain (p.1).** The intent lists pins [D, G, S]; the symbol must map S to pads 1 to 3, G to pad 4 and D to pads 5 to 8 plus the exposed pad.
2. **The "FL" package is not the plain TDSON-8.** The recommended board pads merge the three source leads into one copper pad (p.11). A generic TDSON-8 / PowerPAK SO-8 footprint with three separate source pads may still solder, but it is not Infineon's recommended pattern; the JLC listing also shows a different-package sibling (BSC014N04LSTATMA1, "TDSON-8 5.2x5.5") that must not be confused with this part.
3. **RDS(on) is very low for an ideal-diode controller:** 1.9 mohm max at 4.5 V, 1.4 mohm max at 10 V (p.4). At 5 A that is 7 to 9.5 mV [calc], under the LM74700's forward regulation voltage, so the controller holds the gate partly on at all loads (already noted in B10_pi.yaml). The FET then works at a low, regulated gate voltage near threshold, where the datasheet gives no RDS(on) figure; VGS(th) is 1.2 to 2 V at 250 uA (p.4).
4. **Body-diode-only operation at 5 A dissipates 3.6 to 4.3 W** (p.8 [curve], [calc]), above the 2.5 W free-air figure (p.3). If the LM74700 fails to enhance the gate, or during the start-up interval before its charge pump is up, the FET heats quickly at full load. Drop is then 0.72 to 0.85 V, which also takes the Pi rail under its minimum.
5. Gate voltage: +/-20 V maximum (p.3). The LM74700 gate drive level is in lm74700-q1.md; it must stay under 20 V gate to source (the part runs from a 5 V rail, so this is expected to be met; not checked here).
6. Gate charge 85 nC max at 10 V, Ciss 6020 pF max (p.4). The intent sizes the charge-pump capacitor as at least 10 x Ciss = 60 nF: consistent with the 6020 pF maximum.
7. Voltage: 40 V rating against 5.2 V in normal use and at most the 14.6 V battery if the buck's high-side switch fails short: 37 % at worst. Passes the 80 % rule.
8. Current: 5 A against the 32 A free-air rating (p.3): 16 %.
9. Leakage when off (reverse blocking, Pi side powered, buck off): IDSS 1 uA max at 40 V, 25 C; 100 uA max at 125 C (p.4). At 5 V and 45 to 85 C: not given.
10. Temperature range -55 to +150 C (p.3): covers -40 to +85 C. Height 1.20 mm max (p.10).
11. Stock 7554 on 2026-11-29.

## 12. NOT FOUND
- RDS(on) at VGS below 4.5 V; RDS(on) against temperature at 4.5 V.
- Leakage at low VDS.
- AEC-Q101 qualification (datasheet says JEDEC for target applications).
- Footprint dimensions in text (figure only, p.11).
- Maximum body diode forward voltage at 5 A as a table value (curve only).
