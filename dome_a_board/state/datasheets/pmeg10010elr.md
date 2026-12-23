# PMEG10010ELR (Nexperia, LCSC C179426 as PMEG10010ELRX) : block B7, diode-OR Schottkys D701 (battery leg) and D702 (PV leg)

Source: `refs/datasheets/pmeg10010elr.pdf`, Nexperia "PMEG10010ELR 100 V, 1 A low leakage current Schottky barrier rectifier", product data sheet, 1 January 2023, 14 pages (text: `refs/datasheets/txt/pmeg10010elr.txt`). Already in the repo.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a typical-values figure on the rendered p.6 (log axes: treat as good to about a factor of 1.5).

Stock (JLC assembly lookup, 2026-11-29): `C179426 | PMEG10010ELRX | Nexperia | SOD-123W | Extended | stock 29525 | 1+ $0.1132`. Also listed: `C5361358 | PMEG10010ELR-QX | Nexperia | SOD-123W | Extended | stock 13951 | 1+ $0.1969`. Parts with suffixes -JSM, -GK, -MS in the same lookup are other makers in SOD-123FL, not this part.

## 1. Package and ordering
- Package CFP3, version SOD123W: "plastic, surface mounted package; 2 terminals; 2.6 mm x 1.7 mm x 1 mm body" (p.2). Clip-bonded (p.1).
- Type number PMEG10010ELR; marking code "K7" (p.2). The "X" in the LCSC order code PMEG10010ELRX is not explained in this datasheet: NOT FOUND.
- Outline drawing, mm (Fig. 16, p.9; max / min pairs as printed, attribution to features from the text positions, page not rendered): 1.9 / 1.5 and 1.1 / 0.9 (the second is consistent with the 1 mm body height of p.2); 3.7 / 3.3 and 2.8 / 2.4 (overall length over leads and body length); 1.05 / 0.75; 0.6 / 0.3; 0.22 / 0.10. **Height: 1.1 mm max.**
- Reflow footprint (Fig. 17, p.10): dimensions printed 4.4, 2.9, 2.8, 2.1, 1.6, 1.1, 1.2, 1.4; stencil 0.1 mm. Which number belongs to land, paste, resist and occupied area is on the drawing: take the footprint from the rendered Fig. 17, not from this list.

## 2. Pin table (Table 2, p.1)
| Pin | Symbol | Description (p.1) | Planned connection on Dome A |
|---|---|---|---|
| 1 | K | cathode. "The marking bar indicates the cathode." | D701: AON OR node. D702: R701 (which leads to the OR node) |
| 2 | A | anode | D701: VBAT_SYS. D702: PV_POS |

**Pin 1 is the cathode.** The intent files name the pins [A, K]; the symbol-to-footprint mapping must put K on pad 1.

## 3. Limiting values (Table 5, p.2)
| Parameter | Conditions | Max |
|---|---|---|
| Reverse voltage VR | Tj = 25 C | 100 V |
| Forward current IF | DC, solder point 165 C | 1.4 A |
| Average forward current IF(AV) | square wave, 50 %, 20 kHz, Tamb <= 135 C (ceramic PCB) or Tsp <= 170 C | 1 A |
| Non-repetitive peak forward current IFSM | 8.3 ms half sine, Tj(init) 25 C | 50 A |
| Total power Ptot, Tamb <= 25 C | FR4 standard footprint / FR4 with 1 cm2 cathode pad / ceramic | 680 mW / 1.15 W / 2.14 W |
| Junction temperature | | 175 C |
| Ambient temperature | | -55 to +175 C |
| Storage temperature | | -65 to +175 C |

## 4. Recommended operating conditions
None given separately.

## 5. Key electrical values we design with (Table 7, p.5; pulsed, tp <= 300 us)
| Parameter | Conditions | Min | Typ | Max |
|---|---|---|---|---|
| Reverse breakdown V(BR)R | IR = 1 mA, 25 C | 100 V | | |
| VF | 0.1 A, 25 C | | 505 mV | 565 mV |
| VF | 0.5 A, 25 C | | 640 mV | 710 mV |
| VF | 0.7 A, 25 C | | 675 mV | 740 mV |
| VF | 1 A, 25 C | | 710 mV | 770 mV |
| VF | 1 A, 125 C | | 575 mV | 680 mV |
| IR | VR = 10 V, 25 C | | 4 nA | not given |
| IR | VR = 60 V, 25 C | | 12 nA | not given |
| IR | VR = 100 V, 25 C | | 40 nA | **150 nA** |
| IR | VR = 100 V, 125 C | | 70 uA | **500 uA** |
| Cd | VR = 1 V / 4 V / 10 V, 1 MHz | | 70 / 42 / 28 pF | |
| trr | IF 0.5 A, IR 1 A, measured at 0.25 A | | 3.7 ns | |
| VFRM | IF 0.5 A, 20 A/us | | 690 mV | |

**Reverse current against temperature, typical (Fig. 5, p.6) [curve]:**
| Tj | at VR about 10 to 15 V | at VR about 60 V | at VR = 100 V |
|---|---|---|---|
| -40 C | about 0.05 nA | about 0.1 nA | about 0.2 nA |
| 25 C | about 4 nA | about 12 nA | about 40 nA (table) |
| 85 C | **about 1 uA** | **about 2 uA** | **about 3 uA** |
| 125 C | about 40 uA | about 50 uA | about 70 uA (table) |

There is no 60 C curve. A log interpolation between the 25 C and 85 C curves gives roughly 0.1 uA at 60 C and 10 to 15 V [calc on curve values; an estimate, not a datasheet figure]. No maximum is given at 85 C; the only hot maximum is 500 uA at 125 C, 100 V, which is about 7 times its typical (p.5). At 25 C the maximum is 3.75 times typical [calc].

Forward voltage at low current, typical (Fig. 4, p.6) [curve, coarse]: at 1 mA about 0.35 V at 25 C and about 0.45 V at -40 C; at 10 mA about 0.42 V at 25 C.

## 6 / 7. Default state, I2C
Not applicable.

## 8. Reference schematic
None.

## 9. Layout
Footprints for reflow (Fig. 17, p.10) and wave (Fig. 18, p.11). Thermal figures assume the cathode tab as the heat path ("Soldering point of cathode tab", p.3).

## 10. Thermal (Table 6, p.3)
- Rth(j-a) max: 220 K/W (FR4, standard footprint), 130 K/W (FR4, 1 cm2 cathode pad), 70 K/W (ceramic). Rth(j-sp) max 18 K/W.
- Note [1] (p.3): "For Schottky barrier diodes thermal runaway has to be considered, as in some applications the reverse power losses PR are a significant part of the total power losses."
- At the always-on load (under 1 mA average, tens of mA peaks) forward dissipation is under 1 mW [calc]; reverse dissipation at 85 C is about 3 uA x 87 V = 0.26 mW worst typical [calc]. No runaway risk at these levels.

## 11. CONCERNS for Dome A
1. **Leakage at 85 C is about 1 uA typical at 10 to 15 V, with no stated maximum (Fig. 5, p.6) [curve].** At night D702 is reverse biased by the battery (up to 14.6 V) and its leakage flows from the battery into the dark PV input. Against the 1 mA idle budget that is 0.1 % typical; if the unstated maximum is 7 times typical (the ratio at 125 C, p.5) it is about 7 uA, still under 1 %. At 60 C it is roughly 0.1 uA typical (interpolated). The "40 nA" headline (p.1) is a 25 C, 100 V typical.
2. **D701 blocks the PV-side voltage when the sun is up:** up to 87.1 V in a surge minus the battery voltage, about 78 V worst [calc: 87.1 - 9.2], against 100 V. That is 78 % of rating in the surge and about 43 % at a steady 51.7 V node [calc]. The 100 V limit is given at Tj = 25 C only (p.2); V(BR)R at -40 C is not given.
3. **D702 reverse voltage is small** (battery voltage, at most 14.6 V, when PV is dark; more only if PV_POS goes negative on a reversed string, which pv_input.md handles elsewhere).
4. **Forward drop at the real load current is not in the table.** The lowest table point is 0.1 A (505 mV typical, 565 mV max, 25 C; p.5). At about 1 mA the figure gives roughly 0.35 V at 25 C and 0.45 V at -40 C (p.6) [curve]. The LM5163 input sees battery minus this drop.
5. **Pin 1 = cathode, pin 2 = anode (p.1).** A footprint or symbol that assumes pin 1 = anode reverses both diodes; with D701 reversed the always-on rail has no battery feed.
6. As the possible substitute for the bootstrap diode V1FM10 (B01 note): 100 V, 1 A, trr 3.7 ns typical, Cd 28 pF at 10 V (p.5). See v1fm10.md for the comparison.
7. Temperature range Tamb -55 to +175 C (p.2): covers -40 to +85 C.
8. Height 1.1 mm max (p.9). Stock 29525 on 2026-11-29.
9. The order code suffix "X" (PMEG10010ELRX) is not defined in this datasheet. NOT FOUND.

## 12. NOT FOUND
- Maximum leakage at 60 C or 85 C; maximum leakage at 10 V and 60 V at 25 C.
- Reverse voltage rating at temperatures other than 25 C.
- Meaning of the "X" order suffix; packing quantities.
- Pad-by-pad footprint dimensions in text (drawing only).
- AEC qualification for this type (the -Q part is a separate listing).
