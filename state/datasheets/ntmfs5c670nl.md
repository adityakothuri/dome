# NTMFS5C670NL (onsemi) : Starlink boost FETs, low side and synchronous high side on the LM5123 (slot 3)

Source: `refs/datasheets/ntmfs5c670nl.pdf`, onsemi NTMFS5C670NL/D, May 2019, Rev. 1 (p.1) (text: `refs/datasheets/txt/ntmfs5c670nl.txt`). Downloaded from the LCSC copy for C179626.
Every fact carries its page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure.
Stock and price are from the JLCPCB assembly lookup on 2026-11-28.

## 1. Package and ordering
- DFN5 5 x 6 mm (SO-8FL), case 488AA (p.1, p.6). Marking 5C670L (p.1).
- **HEIGHT: A = 0.90 min / 1.00 nom / 1.10 max mm** (p.6). Recommended solder footprint is drawn on p.6 (figure).
- LCSC C179626 = NTMFS5C670NLT1G, JLC Extended, **assembly stock 10037**, about $0.41. NTMFS5C670NLT3G (C184922) stock 4991.
- Qualification: none stated. The NTMFS prefix part is the non-automotive version; the datasheet makes no AEC claim (p.1).

## 2. Pin table (p.1)
| Pin | Name | Function | Planned connection on Dome A |
|---|---|---|---|
| 1, 2, 3 | S | Source | Low side: sense resistor / PGND. High side: switch node |
| 4 | G | Gate | LM5123 LO or HO, through a gate resistor footprint |
| 5 (bottom tab) | D | Drain | Low side: switch node. High side: 30 V output |

## 3. Absolute maximum ratings (TJ 25 C, p.1)
| Parameter | Value |
|---|---|
| VDSS | 60 V |
| VGS | +/-20 V |
| ID steady state, RthJC | 71 A at TC 25 C, 50 A at TC 100 C |
| ID steady state, RthJA | **17 A at TA 25 C, 12 A at TA 100 C** |
| PD | 61 W (TC 25 C); 3.6 W (TA 25 C) |
| TJ, Tstg | -55 to +175 C |

## 4. Recommended operating conditions
No separate table.

## 5. Key electrical values we design with (TJ 25 C, p.2)
| Parameter | Min | Typ | Max |
|---|---|---|---|
| V(BR)DSS at 250 uA | 60 V | | |
| VGS(th) at 53 uA | 1.2 V | | 2.0 V |
| VGS(th) temperature coefficient | | -4.7 mV/C | |
| RDS(on), VGS 10 V, 35 A | | 5.1 mohm | 6.1 mohm |
| **RDS(on), VGS 4.5 V, 35 A** | | **7.0 mohm** | **8.8 mohm** |
| RDS(on) factor with temperature (Figure 5, drawn at VGS 10 V) | | about 1.6 to 1.7 at 125 C, about 2.05 at 175 C [curve] | | 
| IDSS at 60 V, 25 C | | | 10 uA |
| Ciss / Coss / Crss at 25 V | | 1400 / 640 / 15 pF | |
| **QG(TOT) at VGS 4.5 V** (30 V, 35 A) | | **9.0 nC** | |
| QG(TOT) at VGS 10 V | | 20 nC | |
| QGS | | 4.5 nC | |
| QGD | | 2.0 nC | |
| Plateau voltage | | 3.1 V | |
| Body diode VSD | | 0.9 V | 1.2 V |
| Body diode tRR | | 34 ns | |
| **Body diode QRR** | | **19 nC** | |

Figure 3 (p.3) [curve]: RDS(on) is about 7 mohm at VGS 4.5 V and rises steeply below it, to about 10 mohm or more near 4.0 V. The LM5123 gate supply is 4.75 to 5.25 V (`lm5123-q1.md` concern 8), so the FET runs on the flat part.
Figure 4 (p.3) [curve]: at VGS 4.5 V, RDS(on) is about 7.0 mohm at 5 A, about 8 mohm at 75 A.

## 6. Default state / 7. I2C
Not applicable. Enhancement mode: off with VGS = 0.

## 8. Design numbers for Dome A (10.5 to 14.6 V in, 30 V 2.2 A out, about 435 kHz)
- Voltage: 30 V output is 50 % of 60 V. Inside the 80 % rule (48 V) with 18 V of room for switch-node ringing.
- Current: 8 A input, 9 A peak against 17 A (TA 25 C) and 12 A (TA 100 C): 47 % and 67 % on average current.
- Gate drive power [calc]: 2 FETs x about 10 nC at 5 V x 435 kHz = about 8.7 mA from VCC.
- Conduction loss, both FETs together carry the inductor current all the time [calc]: 8 A squared x 8.8 mohm = 0.56 W at 25 C max; about 0.93 W at 125 C (x 1.65). Split between the two by duty cycle (0.51 to 0.69, so roughly half each).

## 9. Layout
Footprint figure only (p.6).

## 10. Thermal (p.1)
- RthJC 2.4 C/W. RthJA 41 C/W, on FR4 with a 650 mm2, 2 oz copper pad (Note 2). The note warns the values "are not constants" and depend on the whole application.
- About 0.3 to 0.5 W per FET conduction plus switching loss (no formula in the datasheet): about 12 to 20 C of rise from conduction at 41 C/W [calc]. Dome A will not have 650 mm2 per FET, so expect more.

## 11. CONCERNS for Dome A
1. **QG and most dynamic values are typical only.** No maximum is given for QG, QGD or QRR (p.2). Margin to the LM5123's gate-drive capability must be taken from that part's VCC current rating with room for this.
2. **Not AEC-Q101.** The datasheet makes no automotive claim (p.1). The pin-compatible NVMFS5C670NL automotive version has stock 59 (C146709), below the 500 floor.
3. **Thermal figures assume 650 mm2 of 2 oz copper per FET** (p.1, Note 2). Plan the switch-node and output copper accordingly; the 41 C/W figure will not be met on a small pour.
4. **No SOA or avalanche energy was extracted.** Figure 11 "Maximum Rated Forward Biased Safe Operating Area" is on p.4 (not read; this is a switching application). Avalanche rating: NOT FOUND in the pages read.
5. Coss is 640 pF at 25 V (p.2), fairly high for the FET's size; it adds switching loss at 30 V that the datasheet gives no formula for. The CSD18534Q5A alternative is 167 pF typ at 30 V.

Checked and fine: logic level, RDS(on) specified at 4.5 V (p.2); VGS +/-20 V against 5.25 V drive (p.1); height 1.10 mm (p.6); TJ -55 to +175 C (p.1); stock 10037.

## 12. NOT FOUND
- Maximum QG, QGD, QRR.
- Qoss.
- Avalanche energy (not in the lines read).
- AEC qualification.

## Alternatives considered
| Part | LCSC | Stock | Key datasheet values | Verdict |
|---|---|---|---|---|
| TI CSD18534Q5A (`refs/datasheets/csd18534q5a.pdf`, SLPS389D, revised June 2015) | C115943 | 63906 | 60 V, VGS +/-20 V (p.1). RDS(on) at 4.5 V 9.9 typ / 12.4 max mohm; at 10 V 7.8 / 9.8 mohm (p.3). QG at 4.5 V 8.5 typ / 11.1 max nC; QGD 3.5 nC; QGS 3.2 nC; Coss 167 typ / 217 max pF at 30 V; VGS(th) 1.5 / 1.9 / 2.3 V (p.3). Typical RthJA 40 C/W on 1 in2 of 2 oz copper; max RthJC 2.0 C/W (p.1) | Very deep stock and maximum values are given. 41 % higher RDS(on) max (12.4 vs 8.8 mohm), much lower Coss. A sound second choice; same 5 x 6 mm class but check the land pattern before treating it as a drop-in |
| TI CSD18563Q5A | C77239 | 574 | not read | Stock barely above the floor |
| Infineon BSC0702LS | C501503 | 12209 | not read; listing shows 30 nC at 4.5 V | Gate charge about three times higher than needed |
| Infineon BSC028N06LS3 G | C534316 | 5204 | not read | Oversized (2.8 mohm class), high gate charge |
