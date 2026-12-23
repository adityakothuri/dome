# LM5123EVM-BST (Texas Instruments) : block B12, TI's reference design for the LM5123-Q1 synchronous boost (the worked example the IC datasheet does not contain)

Source: `refs/datasheets/lm5123evm_ug.pdf`, "LM5123EVM-BST Evaluation Module" User's Guide, SNVU737A, December 2020, revised December 2021, 22 pages (text: `refs/datasheets/txt/lm5123evm_ug.txt`)
Every fact below carries its page as (p.N), where N is the `=== PAGE N ===` marker in that text file. Nothing here is from memory.

Marks used:
- **[calc]** = my arithmetic, not a statement in any TI document.
- (IC p.N) = page N of the LM5123-Q1 datasheet, `refs/datasheets/txt/lm5123-q1.txt`, as already extracted in `state/datasheets/lm5123-q1.md`.
- (QS cell) = a cell of TI's quick-start spreadsheet (section 9). It has no pages, so the sheet and cell are given.
- (PcbDoc) = a text field read out of TI's Altium board file in the EVM design-file archive SNVR528 (section 7). It has no pages. That archive was read in a scratch directory and is NOT saved in the repo.

This is a reference design, not an IC, so the template sections are adapted the same way as `bq25756evm.md`: 1 board, 2 U1 pin-to-net table, 3 ratings, 4 jumpers and set-up, 5 schematic as a component list, 6 bill of materials, 7 stack-up and layout, 8 performance curves, 9 quick-start calculator, 10 distance from Dome A's operating point, 11 JLCPCB stock, 12 CONCERNS, 13 NOT FOUND.

**How this was read.** The schematic (p.16) does not survive text extraction. Page 16 was rendered at 150 dpi for the overview and at 400 dpi as twelve overlapping tiles; every designator and value below was read from those tiles and then checked against the BOM text (p.17 to p.20), which extracts cleanly. The layout figures (p.14, p.15) were rendered at 300 to 400 dpi per figure. The efficiency, regulation and thermal figures (p.9, p.10) and the scope shots (p.11 to p.13) were rendered at 110 to 250 dpi.

## 1. The board
- PCB number BMC069, rev B (silkscreen "BMC069 B", Figure 5-1, p.14). Fitted controller LM5123QRGRRQ1, VQFN20 (p.19).
- "The standard configuration is designed to provide a regulated output of 24-V at 200-W, from an input voltage of 8-V to 18-V and switching at 440 kHz. The output voltage can be dynamically up to 33-V using the TRK pin" (p.1).
- "The EVM operates over an input voltage range of 8-V to 18-V and can handle input transients up to 42-V" (p.3).
- Schematic notes: "VIN = 8V-18VDC (440kHz) 30A MAX" at the input terminals and "VOUT = 24VDC @ 8.3A" at the output terminals (p.16). Same text on the silkscreen (p.14).
- "CAUTION Prolonged operation with low input at full power will cause heating of Q3 and Q2. Board surface is hot" (p.4).
- Layer count: 4. The guide never says so in words; it shows four copper figures: Top Layer, Signal Layer 1, Signal Layer 2, Bottom Layer (Figures 5-2 to 5-5, p.14, p.15).
- Copper weight, board size and board thickness are not in the guide. See section 7 for what TI's board file says.

## 2. U1 LM5123QRGRRQ1: pin to net on the EVM (p.16)
Pin numbers as printed on the U1 symbol. They agree with the IC datasheet pin table (IC p.4, p.5).

| Pin | Name on symbol | EVM net | What is on that net (p.16) |
|---|---|---|---|
| 1 | CSP | CSP | R5 0 ohm from the VIN side of R2 / R3. C27 100 pF to CSN. C28 100 nF to AGND is DNP |
| 2 | CSN | CSN | R6 100 ohm from the inductor side of R2 / R3. C27 100 pF to CSP. C29 100 nF to AGND is DNP |
| 3 | VOUT/SENSE | (via R12) VOUT | R12 0 ohm to VOUT, labelled "Injection Resistors". C34 0.1 uF to PGND is **DNP** |
| 4 | PGOOD | PGOOD | R14 100 k pull-up to VAUX (fitted). R13 100 k pull-up to VCC is DNP. J8 pin 3 |
| 5 | HO | HO | R9 0 ohm to Q2 gate, R10 0 ohm to Q1 gate |
| 6 | SW | SW | Q1 / Q2 sources, Q3 / Q4 drains, inductor, C36, TP3 |
| 7 | HB | HB | C36 100 nF to SW |
| 8 | BIAS | BIAS-IC | R11 0 ohm from net BIAS. C35 100 nF to PGND. J8 pin 1 |
| 9 | VCC | VCC | C44 4.7 uF to PGND. J8 pin 2. Also feeds J7 pin 1, J13 pin 3, J14 pin 1 |
| 10 | PGND | PGND | joined to AGND by net-tie NT1 at the IC |
| 11 | LO | LO | R7 0 ohm to Q3 gate, R8 0 ohm to Q4 gate |
| 12 | MODE | MODE | J14 pin 2 |
| 13 | UVLO/EN | UVLO | R16 0 ohm from the divider node of R15 86.6 k (to VIN) and R21 18.7 k (to PGND), C37 100 pF across R21. J8 pin 4 |
| 14 | SYNC/DITHER/VH/CP | SYNC | C41 6800 pF to AGND. J10 shorts it to AGND (default fitted). R17 1.00 k to J7 pin 2 |
| 15 | RT | RT | R22 49.9 k to AGND |
| 16 | VREF/RANGE | VREF | C45 470 pF to AGND. R24 21.0 k to TRK. R25 24.9 k to AGND is DNP |
| 17 | SS | SS | C38 0.33 uF to AGND. J8 pin 6 |
| 18 | TRK | TRKB | R24 21.0 k from VREF, R26 14.0 k to AGND. TP8. R18 80.6 k (DNP) to the J9 PWM filter |
| 19 | AGND | AGND | NT1 to PGND |
| 20 | COMP | COMP | C43 47 pF to AGND. R23 54.9 k in series with C42 6800 pF to AGND. J8 pin 5 |
| 21 | EP | PGND / AGND | tied to pins 10 and 19 at NT1 |

## 3. EVM characteristics (Table 2-1, p.5)
| Parameter | Test condition | Min | Typ | Max | Unit |
|---|---|---|---|---|---|
| Input voltage range | Operation | 8 | 14 | 36 | V |
| UVLO, turn-off | | | 6 | | V |
| UVLO, turn-on | | | 7 | | V |
| Input current, no load | VIN = 13.5 V, VOUT = 24 V, J14 open (skip), UVLO = BIAS, R21 open | | | 35 | uA |
| Output voltage | VTRK = 400 mV | | 24 | | V |
| Output voltage | VTRK = 550 mV | | 33 | | V |
| Output power | | | | 200 | W |
| Switching frequency | | | 440 | | kHz |
| Full load efficiency | VIN = 14 V, VOUT = 24 V | | 97.6 | | % |

- The input range is stated three ways: 8 to 18 V (p.1, p.3, p.16), maximum 36 V in Table 2-1 (p.5), and "transients up to 42-V" (p.3). The 200 W rating applies to 8 to 18 V.
- Output current at 200 W and 24 V is 8.3 A (p.16). No current rating is given for the 33 V setting; the tracking plots are at POUT = 200 W, VOUT 14 V to 33 V, VIN = 14 V (p.13).
- Features list: clock synchronisation "up or down by 20%", bypass operation when VIN is above VOUT, selectable FPWM / skip / diode emulation, cycle-by-cycle peak current limit, optional dithering, PGOOD, programmable soft start and UVLO (p.3).
- "Full-load efficiency of greater then 97% at VIN = 14-V, VOUT = 24-V, POUT = 200-W" (p.3).

## 4. Connectors, jumpers, set-up

Power connections (Table 2-2, p.5; pin names as on the schematic, p.16): J1 VIN+, J4 VIN-, J2 VOUT+, J3 VOUT- (the table lists J4 as "GND, negative output" and J5 as "VIN-"; the schematic and silkscreen show J4 = VIN-, J3 = VOUT-, and J5 / J6 as PGND slotted test points, p.14, p.16).

Jumpers (Table 2-3, p.5, p.6; defaults confirmed on the schematic, p.16):
| Jumper | Position | Function | Default |
|---|---|---|---|
| J7 | 1-2 | SYNC/DITHER/VH/CP pulled to VCC through 1 k (R17): turns on the charge pump / VCC hold. Not together with J10 | |
| J7 | 2-3 | pin pulled to AGND through 1 k | |
| J7 | open | use when an external clock is applied at J10 | **open** |
| J9 | | "VTRK_D": PWM input through a two-stage RC filter (R20 / C40, R19 / C39, 80.6 k and 0.22 uF each) to TRK. R18 must be fitted | open |
| J10 | 1-2 | SYNC pin to ground: no dither, no charge pump, no VCC hold | **fitted** |
| J10 | open | dither on (C41 6800 pF). Table says "To synchronize to an external clock C33 should be removed" (see CONCERN 6) | |
| J11 | 1-2 | bypasses D1 so VIN or VOUT goes straight to BIAS | **fitted** |
| J11 | open | BIAS fed through D1 (60 V 1 A Schottky) | |
| J12 | 1-2 | VIN to BIAS | **fitted** |
| J12 | 2-3 | VOUT to BIAS | |
| J13 | 1-2 | auxiliary supply (VAUX, TP6) to BIAS; J11 must then be open | |
| J13 | 2-3 | table text: "Connect the VCC and VIN pin"; on the schematic pins 2-3 join BIAS and VCC | **open** |
| J14 | 1-2 | MODE to VCC: FPWM | **fitted** |
| J14 | 2-3 | MODE to AGND: diode emulation | |
| J14 | open | skip | |

Four shunts ship on the board (SH-J1 to SH-J4, p.19), matching the four fitted positions J10, J11, J12, J14 **[calc]**.

So the EVM as shipped runs: fixed 24 V, FPWM, no dither, BIAS from VIN, UVLO from VIN through the divider. There is no enable input; the converter starts whenever VIN is above the UVLO turn-on level.

Probe points (Table 2-4, p.6): TP1 VIN+, TP2 VOUT+, TP3 SW, TP4 output GND, TP5 VIN-, TP6 / TP7 VAUX and its ground, TP8 / TP9 TRK and its ground, J3 / J6 PGND. J8 is a control-signal header. Table 2-4 lists six pins (1 BIAS, 2 PGOOD, 3 UVLO, 4 COMP, 5 SS, 6 AGND); the 7-pin header on the schematic and the silkscreen legend beside it show seven signals, in silkscreen order from pin 1: BIAS, VCC, PGOOD, UVLO, COMP, SS, AGND (p.14, p.16). So the table's numbers are one low from PGOOD onward.

Output voltage set-up (p.7): fixed 24 V uses the divider RVREFT = R24, RVREFB = R26 from VREF to TRK. For a variable output, R24 and R26 are removed, RSET = R25 (24.9 k, VREF to AGND, which keeps the range selection valid) is fitted and TRK is driven directly; 400 mV gives 24 V and 550 mV gives 33 V (p.7).

Test set-up (Figure 3-1 and section 3.1, p.8):
- Supply: variable, "should source 7-V to 36-V and be able to supply more than 30-A".
- Electronic load able to dissipate 200 W at 24 V.
- Voltmeters on VIN (to 18 V) and VOUT (24 V). Input ammeter capable of 30 A DC ("a shunt resistor may also be used"), output ammeter at least 10 A.
- Oscilloscope of at least 20 MHz bandwidth with 10x probes.
- The guide gives no step-by-step power-up procedure and no pass/fail numbers beyond Table 2-1.

## 5. Schematic as a component list (Figure 6-1, p.16; part data from the BOM, p.17 to p.20)

### 5.1 Power stage, input to output
Current path: J1 VIN+ -> input capacitor bank -> R2 parallel R3 -> L1 -> SW node -> Q1 parallel Q2 (high side) -> VOUT -> J2. Q3 parallel Q4 from SW to PGND (low side).

| Ref | Value / part | Connection | Fitted? |
|---|---|---|---|
| R2, R3 | 0.003 ohm each, 1%, 3 W, 2512 wide, Susumu KRL6432E-M-R003-F-T1 (p.18) | in parallel between VIN and the inductor. **1.5 mohm net [calc]** | yes |
| R5 | 0 ohm | VIN side of R2 / R3 to CSP | yes |
| R6 | 100 ohm | inductor side of R2 / R3 to CSN | yes |
| C27 | 100 pF, 50 V, C0G | CSP to CSN, at the IC | yes |
| C28, C29 | 100 nF, 100 V | CSP to AGND, CSN to AGND | **DNP** |
| L1 | 2.6 uH, Wurth 7443556260, WE-Superflux200 shielded drum core, "31.5 A, 0.0016 ohm", 18.3 x 8.9 x 18.2 mm (p.18) | R2 / R3 to SW | yes |
| L2 | 2 uH, Coilcraft XAL1580-202MEB, "39.9 A, 0.001909 ohm", 15.2 x 8 x 16.2 mm (p.19) | second footprint in parallel with L1 | **DNP** |
| Q3, Q4 | NTMFS5C670NLT1G, "N-CH, 60 V, 71 A, SO-8FL", ON Semiconductor (p.18) | low side, in parallel: drains SW, sources PGND. Gates from LO through R7 (Q3) and R8 (Q4) | yes |
| Q1, Q2 | NTMFS5C670NLT1G | high side, in parallel: sources SW, drains VOUT. Gates from HO through R10 (Q1) and R9 (Q2) | yes |
| R7, R8, R9, R10 | 0 ohm, 0603 | gate resistors, one per FET | yes |
| C1 + R1 | 2200 pF 100 V X7R + 2.00 ohm 0.5 W 1210 | series RC snubber from SW to VOUT, that is across the high-side FETs | **DNP** |
| TP3 | SMT test point | SW | yes |

There is no snubber footprint across the low-side FETs and no Schottky footprint across either FET position (p.16).

### 5.2 Input capacitors (VIN to PGND)
| Ref | Count | Value | Rating / type | Part (page) |
|---|---|---|---|---|
| C9, C10, C11, C12, C13, C15, C16, C17, C18 | 9 | 10 uF | 50 V, X7R, 1210 | Murata GRM32ER71H106KA12L (p.17) |
| C2 (in series with R4, 0 ohm) | 1 | 120 uF | 50 V aluminium polymer, 8 x 12 mm, "0.025 Ohm 2100mA 4000h 135C Automotive" | Nichicon PCH1H121MCL2GS (p.17) |
| C7 | 1 | 0.1 uF | 50 V, X7R, 0603 | TDK C1608X7R1H104K080AA (p.17) |
| C8, C14 | 2 | 0.01 uF | 100 V, X7R, 0603 | Wurth; part number printed as "8.85012E+11" (p.17) |
| C6 | 1 | 1000 pF | 50 V, X7R, 0603 | Kemet C0603X102K5RACTU (p.17) |

Total **[calc]**: 90 uF ceramic (nominal, before DC bias) plus 120 uF polymer.

### 5.3 Output capacitors (VOUT to PGND)
| Ref | Count | Value | Rating / type | Part (page) |
|---|---|---|---|---|
| C3, C4, C5, C30, C31, C32 | 6 | 150 uF | 50 V aluminium polymer (hybrid series name not stated), "17mOhm 4000 hrs @ 125 C" | Panasonic EEH-ZS1H151P (p.17) |
| C24, C25, C26, C33 | 4 | 4.7 uF | 100 V, X7S, 1210, AEC-Q200 | TDK CGA6M3X7S2A475K200AB (p.17) |
| C19, C20, C21, C22, C23 | 5 | 100 nF | 100 V, X7R, 0603, AEC-Q200 | Murata GCJ188R72A104KA01D (p.17) |

Total **[calc]**: 900 uF polymer, 18.8 uF ceramic, 0.5 uF high-frequency ceramic. Six polymers in parallel are about 17 / 6 = 2.8 mohm ESR.
C3 and C4 are on the top side; C5, C30, C31, C32 are on the bottom side (silkscreens, p.14, p.15).

### 5.4 Controller support parts
| Function | Ref | Value | Connection | Fitted? |
|---|---|---|---|---|
| Compensation, RCOMP | R23 | 54.9 k, 1% | COMP to C42 | yes |
| Compensation, CCOMP | C42 | 6800 pF, 50 V, C0G, 5% | R23 to AGND | yes |
| Compensation, CHF | C43 | 47 pF, 100 V, C0G | COMP to AGND | yes |
| VREF capacitor | C45 | 470 pF, 50 V, C0G | VREF to AGND | yes |
| TRK divider top, RVREFT | R24 | 21.0 k, 1% | VREF to TRK | yes |
| TRK divider bottom, RVREFB | R26 | 14.0 k, 0.5% | TRK to AGND | yes |
| RSET for external TRK drive | R25 | 24.9 k, 0.1% | VREF to AGND | DNP |
| TRK PWM filter | R19, R20 / C39, C40 | 80.6 k / 0.22 uF, two stages | J9 to TRK through R18 | R18 80.6 k DNP, the rest fitted |
| UVLO top | R15 | 86.6 k, 1% | VIN to divider node | yes |
| UVLO bottom | R21 | 18.7 k, 1% | divider node to PGND | yes |
| UVLO capacitor | C37 | 100 pF, 50 V, C0G, 1% | across R21 | yes |
| UVLO series | R16 | 0 ohm | divider node to pin 13 | yes |
| RT | R22 | 49.9 k, 1% | RT to AGND | yes |
| Soft start | C38 | 0.33 uF, 10 V, X5R | SS to AGND | yes |
| VCC | C44 | 4.7 uF, 16 V, X6S, 0603 | VCC to PGND | yes |
| BIAS | R11, C35 | 0 ohm, 100 nF 100 V | BIAS net to pin 8, pin 8 to PGND | yes |
| BIAS source select | J12, J11, D1, J13 | D1 PMEG6010CEGWX 60 V 1 A Schottky | section 4 | |
| Bootstrap | C36 | 100 nF, 100 V | HB to SW. No external boot diode (the IC's is internal, IC p.4) | yes |
| VOUT sense | R12 | 0 ohm | VOUT to pin 3 | yes |
| VOUT sense capacitor | C34 | 0.1 uF, 50 V | pin 3 to PGND | **DNP** |
| PGOOD pull-up | R14 | 100 k | to VAUX | yes |
| PGOOD pull-up, alternative | R13 | 100 k | to VCC | DNP |
| Dither capacitor | C41 | 6800 pF, 50 V, C0G | SYNC pin to AGND (shorted by J10 by default) | yes |
| SYNC series | R17 | 1.00 k | J7 pin 2 to SYNC pin | yes |
| Ground join | NT1 | net-tie | PGND to AGND at the IC | |

Cross-checks of these values against the IC datasheet equations **[calc]**:
- R22 49.9 k: 2.21e10 / (49900 + 955) = 434.6 kHz (IC p.21, eq. 6). The guide rounds this to 440 kHz (p.5).
- R24 / R26: TRK = 14.0 / 35.0 = 0.400 V, VOUT = 60 x 0.400 = 24.0 V (IC p.20, eq. 5). Sum = 35.0 k, the top end of the 20 k to 35 k window for the upper range (IC p.18).
- R2 parallel R3 = 1.5 mohm: peak limit 36 / 40 / 44 A from 54 / 60 / 66 mV (IC p.26, eq. 12; IC p.10).
- R15 / R21 with the datasheet's hysteresis model (10 uA sink while below threshold, IC p.18): on at 1.1 + 86.6 k x (1.1 / 18.7 k + 10 uA) = 7.06 V, off at 1.075 x 105.3 / 18.7 = 6.05 V. Agrees with Table 2-1 (7 V, 6 V, p.5).
- C38 0.33 uF: tSS = 0.4 x 0.33 uF / 20 uA x (1 - 8 / 24) = 4.4 ms at 8 V in, 2.75 ms at 14 V in (IC p.24, eq. 10).
- C41 6800 pF: fMOD = 20 uA / (6800 pF x 0.29 V) = 10.1 kHz (IC p.23, eq. 9), the datasheet's suggested 9 to 10 kHz.
- Slope compensation with 2.6 uH and 1.5 mohm at 8 V in, margin 1.7: needs LM > 0.5 x (24 - 8) x 0.0015 x 1.7 / (0.045 x 434.6 kHz) = 1.04 uH. Passes (IC p.25, eq. 11).

EVM operating point at its own rating **[calc]** (efficiency taken as 95.5% at 8 V and 97.6% at 14 V, see section 8):
| Case | Duty | Average input current | Ripple p-p | Peak inductor current | Output capacitor RMS current |
|---|---|---|---|---|---|
| 8 V in, 24 V, 8.33 A | 0.667 | 26.2 A | 4.7 A (18%) | 28.5 A | 11.8 A |
| 14 V in, 24 V, 8.33 A | 0.417 | 14.6 A | 5.2 A (35%) | 17.2 A | 7.1 A |
(Ripple = VIN x D / (L x fSW); output capacitor RMS = sqrt(IOUT^2 x D / (1 - D) + (1 - D) x ripple^2 / 12). Standard boost relations, not from a TI document.)

## 6. Bill of materials (Table 7-1, p.17 to p.20)
Quantity 0 means the footprint exists and is not populated.

### 6.1 Fitted parts
| Designator | Qty | Value | Part number | Manufacturer | Description as given | Package | Page |
|---|---|---|---|---|---|---|---|
| C2 | 1 | 120 uF | PCH1H121MCL2GS | Nichicon | aluminium polymer, 50 V, 20%, 8 x 12 mm SMD, 0.025 ohm, 2100 mA, 4000 h, 135 C, automotive | RADIAL | p.17 |
| C3, C4, C5, C30, C31, C32 | 6 | 150 uF | EEH-ZS1H151P | Panasonic | 50 V aluminium-polymer, 17 mohm, 4000 h at 125 C | RADIAL | p.17 |
| C6 | 1 | 1000 pF | C0603X102K5RACTU | Kemet | 50 V, 10%, X7R | 0603 | p.17 |
| C7 | 1 | 0.1 uF | C1608X7R1H104K080AA | TDK | 50 V, 10%, X7R | 0603 | p.17 |
| C8, C14 | 2 | 0.01 uF | printed as "8.85012E+11" | Wurth Elektronik | 100 V, 10%, X7R | 0603 | p.17 |
| C9, C10, C11, C12, C13, C15, C16, C17, C18 | 9 | 10 uF | GRM32ER71H106KA12L | Murata | 50 V, 10%, X7R | 1210 | p.17 |
| C19, C20, C21, C22, C23, C35, C36 | 7 | 0.1 uF | GCJ188R72A104KA01D | Murata | 100 V, 10%, X7R, AEC-Q200 grade 1 | 0603 | p.17 |
| "C20, C21, C22" (second line, see CONCERN 6) | 3 | 4.7 uF | CGA6M3X7S2A475K200AB | TDK | 100 V, 10%, X7S, AEC-Q200 grade 1 | 1210 | p.17 |
| C24, C25, C26, C33 | 4 | 4.7 uF | CGA6M3X7S2A475K200AB | TDK | 100 V, 10%, X7S, AEC-Q200 grade 1 | 1210 | p.17 |
| C27 | 1 | 100 pF | CGA3E2NP01H101J080AA | TDK | 50 V, 5%, C0G, AEC-Q200 grade 0 | 0603 | p.17 |
| C37 | 1 | 100 pF | C0603C101F5GACTU | Kemet | 50 V, 1%, C0G | 0603 | p.17 |
| C38 | 1 | 0.33 uF | C0603C334K8PACTU | Kemet | 10 V, 10%, X5R | 0603 | p.17 |
| C39, C40 | 2 | 0.22 uF | CGA3E3X7R1H224K080AB | TDK | 50 V, 10%, X7R, AEC-Q200 grade 1 | 0603 | p.17 |
| C41, C42 | 2 | 6800 pF | GRM1885C1H682JA01D | Murata | 50 V, 5%, C0G | 0603 | p.17 |
| C43 | 1 | 47 pF | C0603C470J1GACAUTO | Kemet | 100 V, 5%, C0G, AEC-Q200 grade 1 | 0603 | p.18 |
| C44 | 1 | 4.7 uF | C1608X6S1C475K080AC | TDK | 16 V, 10%, X6S | 0603 | p.18 |
| C45 | 1 | 470 pF | 06035A471JAT2A | AVX | 50 V, 5%, C0G | 0603 | p.18 |
| D1 | 1 | | PMEG6010CEGWX | Nexperia | Schottky 60 V 1 A | SOD-123 | p.18 |
| J1, J2, J3, J4 | 4 | | 8199 | Keystone | screw terminal, PC, 30 A, through hole | 12.9 x 6.3 x 7.9 mm | p.18 |
| J5, J6 | 2 | | 1040 | Keystone | slotted test point 0.118 in, through hole | | p.18 |
| J7, J12, J13, J14 | 4 | | 61300311121 | Wurth Elektronik | header 2.54 mm, 3 x 1 | | p.18 |
| J8 | 1 | | TSW-107-07-G-S | Samtec | header 100 mil, 7 x 1 | | p.18 |
| J9, J10, J11 | 3 | | 61300211121 | Wurth Elektronik | header 2.54 mm, 2 x 1 | | p.18 |
| L1 | 1 | 2.6 uH | 7443556260 | Wurth Elektronik | shielded drum core, WE-Superflux200, 31.5 A, 0.0016 ohm | 18.3 x 8.9 x 18.2 mm | p.18 |
| Q1, Q2, Q3, Q4 | 4 | 60 V | NTMFS5C670NLT1G | ON Semiconductor | MOSFET, N-channel, 60 V, 71 A | SO-8FL | p.18 |
| R2, R3 | 2 | 0.003 ohm | KRL6432E-M-R003-F-T1 | Susumu | 1%, 3 W, AEC-Q200 grade 0 | 2512 wide | p.18 |
| R4, R5, R7, R8, R9, R10, R11, R16 | "7" (8 designators listed) | 0 ohm | ERJ-3GEY0R00V | Panasonic | 5%, 0.1 W, AEC-Q200 grade 0 | 0603 | p.18 |
| R6 | 1 | 100 ohm | RC0603FR-07100RL | Yageo | 1%, 0.1 W | 0603 | p.18 |
| R12 | 1 | 0 ohm | RC0603JR-070RL | Yageo | 5%, 0.1 W | 0603 | p.18 |
| R14 | 1 | 100 k | CRCW0603100KFKEA | Vishay-Dale | 1%, 0.1 W, AEC-Q200 grade 0 | 0603 | p.18 |
| R15 | 1 | 86.6 k | RC0603FR-0786K6L | Yageo | 1%, 0.1 W | 0603 | p.18 |
| R17 | 1 | 1.00 k | CRCW06031K00FKEA | Vishay-Dale | 1%, 0.1 W, AEC-Q200 grade 0 | 0603 | p.18 |
| R19, R20 | 2 | 80.6 k | CRCW060380K6FKEA | Vishay-Dale | 1%, 0.1 W, AEC-Q200 grade 0 | 0603 | p.19 |
| R21 | 1 | 18.7 k | RC0603FR-0718K7L | Yageo | 1%, 0.1 W | 0603 | p.19 |
| R22 | 1 | 49.9 k | ERJ-3EKF4992V | Panasonic | 1%, 0.1 W, AEC-Q200 grade 0 | 0603 | p.19 |
| R23 | 1 | 54.9 k | CRCW060354K9FKEA | Vishay-Dale | 1%, 0.1 W, AEC-Q200 grade 0 | 0603 | p.19 |
| R24 | 1 | 21.0 k | CRCW060321K0FKEA | Vishay-Dale | 1%, 0.1 W, AEC-Q200 grade 0 | 0603 | p.19 |
| R26 | 1 | 14.0 k | RT0603DRE0714KL | Yageo America | 0.5%, 0.1 W | 0603 | p.19 |
| SH-J1 to SH-J4 | 4 | | M7582-05 | Harwin | 2.54 mm jumper socket | | p.19 |
| TP1, TP2, TP6, TP8 | 4 | | 5000 | Keystone | test point, miniature, red, through hole | | p.19 |
| TP3 | 1 | | 5015 | Keystone | test point, miniature, SMT | | p.19 |
| TP4, TP5, TP7, TP9 | 4 | | 5001 | Keystone | test point, miniature, black, through hole | | p.19 |
| U1 | 1 | | LM5123QRGRRQ1 | Texas Instruments | "2.2-MHz Wide VIN Low-IQ Synchronous Boost Controller with Tracking" | VQFN20 | p.19 |
| H1 to H4 | 4 | | NY PMS 440 0025 PH | B&F Fastener Supply | nylon screw #4-40 x 1/4 | | p.18 |
| H5 to H8 | 4 | | 1902D | Keystone | nylon hex standoff #4-40, 0.750 in | | p.18 |

### 6.2 Not populated (quantity 0)
| Designator | Value | Part number | Manufacturer | Description | Package | Page |
|---|---|---|---|---|---|---|
| C1 | 2200 pF | GRM188R72A222KA01D | Murata | 100 V, 10%, X7R (snubber) | 0603 | p.19 |
| C28, C29 | 0.1 uF | GCJ188R72A104KA01D | Murata | 100 V, X7R (CSP / CSN to AGND) | 0603 | p.19 |
| C34 | 0.1 uF | C1608X7R1H104K080AA | TDK | 50 V, X7R (VOUT/SENSE pin capacitor) | 0603 | p.19 |
| L2 | 2 uH | XAL1580-202MEB | Coilcraft | shielded composite, 39.9 A, 0.001909 ohm | 15.2 x 8 x 16.2 mm | p.19 |
| R1 | 2.00 ohm | ERJ-14BQF2R0U | Panasonic | 1%, 0.5 W (snubber) | 1210 | p.19 |
| R13 | 100 k | CRCW0603100KFKEA | Vishay-Dale | PGOOD pull-up to VCC | 0603 | p.19 |
| R18 | 80.6 k | CRCW060380K6FKEA | Vishay-Dale | TRK filter series resistor | 0603 | p.20 |
| R25 | 24.9 k | RT0603BRD0724K9L | Yageo America | 0.1% (RSET) | 0603 | p.20 |
| FID1 to FID6 | | | | fiducials | | p.19 |

The schematic and the BOM agree on every value I could read except the duplicated "C20, C21, C22" line (CONCERN 6).

## 7. PCB stack-up and layout

### 7.1 What the guide states
Only the six figures on p.14 and p.15, with these captions: Top Silk Screen, Top Layer, Signal Layer 1, Signal Layer 2, Bottom Layer, Bottom Silk Screen. No layer count in words, no copper weight, no thickness, no board dimensions, no scale and no net names on the figures, and no written layout guidance (those are in the IC datasheet, IC p.37).

### 7.2 What TI's board file says (PcbDoc, not a paginated source, not in the repo)
Read as plain text fields from `BMC069B.PcbDoc` inside TI's design-file archive SNVR528 (linked on the tool page as "SNVR528.ZIP (1353 KB)"), opened in a scratch directory. Nothing was executed.
| Layer (PcbDoc name) | Copper | Dielectric below it |
|---|---|---|
| Top Layer | 2.8 mil (2 oz **[calc]**) | 6 mil, "FR-4 High Tg" |
| Signal Layer 1 | 1.417 mil (1 oz **[calc]**) | 40 mil, "FR-4 High Tg" |
| Signal Layer 2 | 1.417 mil (1 oz **[calc]**) | 6 mil, "FR-4 High Tg" |
| Bottom Layer | 2.8 mil (2 oz **[calc]**) | |
- Total about 60 mil = 1.5 mm **[calc]** (2.8 + 6 + 1.417 + 40 + 1.417 + 6 + 2.8 mil, plus 0.4 mil solder resist each side).
- Board size: the largest polygon outline in the file spans 3710 x 3100 mil = 94.2 x 78.7 mm **[calc]**. This is the extent of the board-wide copper pour, so the board is at least this size; the figure proportions on p.14 (1.20 : 1) match 3710 : 3100.

### 7.3 The figures, one by one
Orientation as printed: VIN terminals on the left edge, VOUT terminals on the right edge, input ceramics along the top edge, control and jumpers along the bottom.

**Figure 5-1, Top Silk Screen (p.14).** All four FETs, the inductor, both sense resistors, the IC and all nine 10 uF input ceramics are on the top side.
- Input: J1 VIN+ upper left, J4 VIN- lower left. C6, C8, C7, C9 and C14 beside the terminals. Bulk polymer C2 (with R4) between the terminals and the inductor. The other eight 10 uF ceramics sit in a row along the top edge (C12, C11, C10, C18, C15, C17) with C13 and C16 at the right end of that row.
- Sense resistors R3 and R2 lie side by side directly under that ceramic row, between the ceramics and the inductor.
- Inductor L1 (L2 footprint overlaid) is the large square in the upper centre.
- FETs directly below the inductor in a 2 x 2 block: Q3 and Q4 (low side) on the left, Q2 and Q1 (high side) on the right, SW test point TP3 in the middle. A hot-surface symbol is printed beside Q3.
- Output high-frequency capacitors C21, C22, C23, C19 (100 nF) form a column immediately to the right of Q2 / Q1. Next column to the right: C25, C26, C24, C33 (4.7 uF). Polymers C3 and C4 are further right and up, then J2 VOUT+ and J3 VOUT- on the right edge. C20 sits at the terminals.
- U1 is directly below the FET block. C35 (BIAS), C44 (VCC) and C36 (bootstrap) are between U1 and the FETs, touching the IC. C27, R6, R5 (current-sense filter) are on the right of U1. C43, C42, R23 (compensation), R24, R26, C45 (VREF / TRK), C38 (soft start), R22 (RT) and C41 are packed around the bottom and left of U1. The UVLO parts R15, R21, C37, R16 are to the left of U1.
- J8 header, the BIAS jumpers J11 / J12 / J13, D1 and R11 are lower left; J14, J7, J10, J9 and the TRK filter (R18 to R20, C39, C40) are along the bottom.

**Figure 5-2, Top Layer copper (p.14).** Four large shapes in a ground flood:
- VIN: a wide strip from J1 on the left edge running diagonally up to the top centre, where the input ceramics and the supply end of the sense resistors are.
- A separate rectangle at the top centre between the sense resistors and the inductor (the RS-to-inductor node).
- SW: a block in the centre from the inductor's other pad down through the FET area. It is kept to the footprint of the inductor pad and FETs.
- VOUT: from the right side of the FET block out to J2 on the right edge.
- Everything else is ground flood. Two rows of small vias run along the top edge at the input ceramics' ground pads; a block of about twenty vias sits to the left of the SW shape at the low-side FET sources; smaller via groups sit in the VOUT and ground copper around the output capacitors.
- Two small vias sit exactly in the gap between the VIN strip and the RS-to-inductor rectangle, at the inner ends of the sense resistor pads. These are the Kelvin take-off points.
- Around U1 the top layer has only short traces to the adjacent 0603 parts.

**Figure 5-3, Signal Layer 1 (layer 2) (p.14).** A solid plane. Nothing but via and hole clearances: no traces, no splits, including under the FETs and the inductor. Four 3 x 3 via arrays are visible under the FET block and two more under the output capacitor area.

**Figure 5-4, Signal Layer 2 (layer 3) (p.14).** A plane with a handful of traces:
- A tightly spaced parallel pair starts at the two Kelvin vias at the top centre, runs right and then straight down the board to the IC. This is the only route from the sense resistors to the IC, so it is the CSP / CSN pair (inferred from position; the figure has no net names).
- Two pairs of short traces run vertically between the IC and the FET block (gate drive and switch-node returns, inferred).
- A few longer traces go from the IC area to the header and jumpers at lower left, and one to the VIN side at left (the UVLO / BIAS feed, inferred).
- The same 3 x 3 via arrays pass through.

**Figure 5-5, Bottom Layer (p.15).** Ground flood over most of the board, plus a VOUT shape on the right that mirrors the top-layer VOUT shape (the four bottom-side polymers C5, C30, C31, C32 sit on it). A fan of signal traces runs from the J8 header and the jumpers at lower left to the IC area. Small pads near the FETs carry the bottom-side gate resistors.

**Figure 5-6, Bottom Silk Screen (p.15).** Bottom-side parts: polymers C5, C30, C31, C32; the DNP snubber C1 / R1; gate resistors R7, R8, R9, R10; R12, R13, R14, R17; DNP capacitors C28, C29, C34. "For evaluation only; not FCC approved for resale."

### 7.4 What the layout shows (my reading of the figures; the guide has no text on this)
1. **Hot loop** (high-side FET drain, output capacitor, low-side FET source): closed on the top layer by the four 100 nF 0603 capacitors placed against the high-side FETs, then the 4.7 uF 1210 column, then the polymers. Layer 2, 6 mil below (PcbDoc), is unbroken ground under the whole loop.
2. **Sense resistors** are outside the hot loop, in the DC path between the input capacitors and the inductor. They are Kelvin-sensed from the inner ends of their pads through two vias and brought to the IC as a tight pair on layer 3, with the solid layer-2 plane between that pair and the top-side switching copper. The filter parts (R5, R6, C27) are at the IC end, not at the resistor end.
3. **SW copper** is small: inductor pad plus FET pads only, top layer only.
4. **Thermal vias**: 3 x 3 arrays under the FET block and under the output capacitors, plus rows at the capacitor grounds. The SW and VOUT top shapes are not duplicated on the inner layers; only VOUT is repeated on the bottom.
5. **Gate resistors are on the bottom side**, so each gate path goes IC to via to bottom to via to FET.
6. The controller sits within a few millimetres of the FETs with its VCC, BIAS and HB capacitors between it and the FETs.

## 8. Performance data in the guide (all at VOUT = 24 V)

**Efficiency against load, FPWM (Figure 4-1, p.9).** Curves for VIN = 18, 14, 12, 10 and 8 V, IOUT 0 to 8 A, y axis 50 to 100%. The only number TI states is 97.6% at 14 V in, 24 V, full load (p.5). Read off the rendered figure, about +/-1 point: at 8 A the curves sit near 98% (18 V), 97.5% (14 V), 97% (12 V), 96.5% (10 V) and 95.5% (8 V); near 2.4 A all five curves are between 95% and 96.5%; all are above 90% from about 1 A. The curves are ordered by input voltage: higher input, higher efficiency.

**Light-load efficiency (Figure 4-2, p.9).** IOUT 1 mA to 100 mA. Skip mode is flat at about 80 to 84%. FPWM rises from near 0% at about 10 mA to about 50% at 100 mA. The input voltage for this plot is not stated.

**Load regulation (Figure 4-3, p.10).** VIN = 18, 14, 12, 10, 8 V, 0 to 8 A. All traces stay on the 24.0 V line; the axis grid is 0.1 V per division from 23.6 to 24.4 V.

**Thermal image (Figure 4-4, p.10).** VIN = 8 V, VOUT = 24 V, POUT = 200 W, no forced airflow. Markers: Q3 58.0 C, Q4 59.6 C (low side), Q2 49.0 C, Q1 48.8 C (high side), L1 44.3 C. Colour scale 28.9 C to 59.6 C. Ambient temperature and soak time are not stated.

**Start-up (Figures 4-5 to 4-8, p.11).** VIN = 8, 10, 14, 18 V, each at 24 V and 200 W. Traces VOUT, VIN, PGOOD, SS. The supply is switched on: VOUT first follows VIN up (through the high-side path), then ramps to 24 V as SS rises; PGOOD goes high during the ramp. The scope scale text is too small to read reliably at the PDF's resolution.

**Steady state (Figures 4-9 to 4-12, p.11, p.12).** SW and AC-coupled VOUT at 8, 10, 14, 18 V in, 200 W. Clean rectangular SW with visible duty change across input voltage; VOUT ripple with a narrow spike at each edge. No numbers are given.

**Load transient (Figures 4-13 to 4-16, p.12).** IOUT stepping 4 A to 8 A at VIN = 8, 10, 14, 18 V. Single overshoot / undershoot with a monotonic recovery, no ringing. The deviation is largest at 8 V in and smallest at 18 V in. No numbers are given.

**Tracking (Figures 4-17, 4-18, p.13).** Triangle and sine drive on TRK, VIN = 14 V, 200 W, VOUT swinging 14 V to 33 V. This is the only evidence in the guide of the board running above 24 V, and it is dynamic, not a steady 30 V point.

## 9. LM5123-Q1 quick-start calculator (found, saved, not executed)
- TI name "LM5123-Q1 Boost Controller Quickstart Design Tool", literature number SLVRBJ1, tool page `/tool/LM5123-Q1-DESIGNCALC`. It is listed on both the LM5123-Q1 product page and the EVM tool page. Direct file link on the tool page; downloaded to `refs/datasheets/lm5123_quickstart_calc_slvrbj1.zip` (3,995,566 bytes).
- Contents: one file, `LM5123_Excel_Quickstart_Calculator_for_Boost_Controller_Design.xlsx`, marked "Rev 0.2, December-2021" (QS 'Design Converter'!O5, P5). It is a plain .xlsx: no VBA project. It embeds three Visio drawings and one OLE object (pictures). It was unzipped in a scratch directory and its sheet XML read as text; it was never opened in a spreadsheet program.
- Sheets: Design Converter (the user page), Variable_Management (all the formulas), Eff_vs_IOUT, Loop_Modeling, Constants, two plot-management sheets, Lists.
- What it computes, step by step (QS 'Design Converter' rows 6 to 90, formulas in 'Variable_Management'):
  1. Specs: VSUPPLY min / typ / max, VLOAD, ILOAD, mode (SKIP / DEM / FPWM), fSW. Gives RT from the datasheet equation, ideal duty and the IC's maximum duty.
  2. Inductor: from a chosen ripple ratio (default 60%) at the worst-ripple input voltage: L = VIN x D / (IIN x ratio x fSW) (B36). Then ripple and peak current at min / typ / max input (B58, B59).
  3. Sense resistor: peak current with a margin (default 30%) and 95% efficiency (B80), RS = 60 mV / that peak (B84), and an upper bound on RS from the 45 mV slope compensation (B83). Recommends inductor saturation current = 1.15 x the resulting current limit (B97).
  4. Output capacitor: minimum capacitance for a chosen load-step deviation, COUT = (0.5 x ILOAD) / (dV x 2 pi fCO) (B108), and the capacitor RMS current (B109, B112).
  5. UVLO divider from on / off voltages (B127, B129).
  6. Soft-start capacitor: a minimum from COUT (B117) and a value from a wanted time (B119).
  7. Loop compensation: picks the range (KFB = 20 or 60) and the VREF divider limits (B143, B144), sets the crossover at one fifth of the right-half-plane zero or one tenth of fSW, whichever is lower (B179), then RCOMP, CCOMP, CHF (B188 to B190) from a peak-current-mode plant model with load pole, ESR zero, RHP zero and sampling double pole (B154 to B177; 'Loop_Modeling' columns P to AE). Plots gain and phase.
  8. Efficiency and loss table against load: FET conduction, switching, dead-time and reverse-recovery losses, inductor DCR and core, sense resistor, gate drive, IQ ('Eff_vs_IOUT' columns R to AW).
- Its shipped example is 9 to 18 V in, 24 V, 100 W, 440 kHz, DEM, 4.7 uH, 3 mohm, 220 uF, RCOMP 35.6 k, CCOMP 3.3 nF, CHF 100 pF, FET RDS(on) 8.8 mohm and QG 10 nC ('Design Converter' H7 to H90). That is not the EVM's build.
- Constants it uses ('Constants'): current limit 60 mV, slope 45 mV, current-sense gain 10, gm 1 mA/V, VREF 1 V, KFB 20 / 60, range windows 75 to 100 k and 20 to 35 k, ISS 20 uA, UVLO 1.1 / 1.075 V and 10 uA. These match the IC datasheet values in `lm5123-q1.md`.
- Two of its formulas disagree with the IC datasheet (CONCERN 12).

## 10. Distance from Dome A's operating point

Dome A (brief and SPEC B12): 10.5 to 14.6 V in, 30 V at 2.2 A out = 66 W. All numbers in this section are **[calc]** unless a page is cited. Efficiency is taken as 90%, the same assumption as `lm5123-q1.md`; the EVM's 24 V curves (section 8) suggest the real figure is higher, which makes these currents conservative.

### 10.1 The two operating points side by side
| Quantity | EVM at its rating (8 V, 24 V, 8.33 A) | Dome A (10.5 V, 30 V, 2.2 A) | Ratio |
|---|---|---|---|
| Output power | 200 W (p.5) | 66 W | 0.33 |
| Duty, 1 - VIN / VOUT | 0.667 | 0.650 (0.513 at 14.6 V) | same region |
| Average input current | 26.2 A | 6.98 A | 0.27 |
| Output voltage | 24 V, shown to 33 V on TRK (p.5, p.13) | 30 V | inside the shown range |
| Switch-node plateau | 24 V | 30 V | |
| Output capacitor RMS current | 11.8 A | 3.0 A | 0.26 |

The EVM is a three-times-larger converter at the same duty cycle. Its topology, controller wiring and frequency carry over; everything sized by current is three to four times too big, and three items are simply wrong for us (sense resistor, TRK divider, UVLO divider).

### 10.2 Item by item
| Item | EVM value (page) | Dome A requirement, with the numbers | Verdict |
|---|---|---|---|
| Switching frequency / RT | R22 49.9 k, 434.6 kHz (p.19; IC p.21 eq. 6) | No reason to move. Duty 0.513 to 0.650 is far below the worst-case DMAX (IC p.10) | **Copy** |
| Sense resistor | 2 x 3 mohm in parallel = 1.5 mohm (p.18). Limit 36 / 40 / 44 A (IC p.26 eq. 12, IC p.10) | Our peak is 8.14 A at 10.5 V with 6.8 uH. A 36 A minimum limit is 4.4 times that: no protection at all. 5 mohm gives 10.8 / 12.0 / 13.2 A, margin 1.33 at the minimum threshold. Dissipation 7.0^2 x 5 mohm = 0.25 W normal, 0.87 W at 13.2 A. The quick-start method gives the same answer: peak with 30% margin 10.1 A, RS = 5.94 mohm, pick 5 (QS B80, B84) | **Change to 5 mohm**, 1%, 2512, >= 2 W, Kelvin |
| Sense filter | R5 0 ohm (CSP), R6 100 ohm (CSN), C27 100 pF (p.16) | Independent of power level. Keep the 100 ohm on CSN only: CSP draws 110 uA (IC p.10), which across 100 ohm would be 11 mV, 18% of the 60 mV threshold; CSN draws 1 uA max (IC p.10) | **Copy exactly, do not mirror** |
| Inductor value | 2.6 uH (p.18) | At our point 2.6 uH gives 6.0 A p-p on 6.98 A average (86%), peak 10.0 A. With 5 mohm it also fails slope compensation: eq. 11 with margin 1.7 needs L > 4.2 uH at 10.5 V and > 4.5 uH at 9.2 V (IC p.25). Quick-start ripple method at 14.6 V: 6.4 uH for 60% ripple, 9.5 uH for 40% (QS B36). 6.8 uH gives 2.31 A p-p (33%) at 10.5 V and 2.54 A (50%) at 14.6 V; 10 uH gives 1.57 A and 1.72 A | **Change to 6.8 uH** (10 uH also works) |
| Inductor saturation current | 31.5 A (p.18) | Must not saturate below the 13.2 A maximum limit. With the 80% rule: >= 16.5 A. (QS B97 asks for 1.15 x the typical limit = 13.8 A.) RMS current 7.0 A at 10.5 V, 8.0 A at 9.2 V | **New part**, Isat >= 16.5 A, Irms >= 10 A |
| FET voltage rating | 60 V (p.18) | Plateau 30 V = 50% of 60 V. Maximum overvoltage threshold 33.3 V (`lm5123-q1.md`, IC p.10) = 56%. 80% of 60 V is 48 V, leaving 18 V for ringing | **60 V class is right. Copy** |
| FET RDS(on), count | 2 in parallel per position, NTMFS5C670NL (p.18). RDS(on) is not in the guide; TI's calculator default and the JLC listing both say 8.8 mohm at 4.5 V (QS H75; section 11) | One FET per position. RMS currents at 10.5 V: low side 5.66 A, high side 4.15 A. Conduction loss at 8.8 mohm: 0.28 W and 0.15 W (0.39 W low side at 9.2 V). For comparison each EVM low-side FET carries 10.7 A RMS, about 1.0 W conduction, and reads 58 to 60 C (p.10). Gate current for two FETs at 10 nC: 2 x 10 nC x 434.6 kHz = 8.7 mA against the 100 mA VCC limit (IC p.17 eq. 1). Switching loss not calculated: needs the FET datasheet | **Same part, one per position** (pending its own datasheet file) |
| Gate resistors | 0 ohm x 4 (p.18) | Keep footprints, start at 0 ohm | Copy |
| Snubber | C1 2200 pF + R1 2 ohm across the high-side FET, DNP (p.19) | Keep the footprint, leave empty, decide after measuring SW | Copy (as DNP) |
| Output capacitor voltage | polymers 50 V, ceramics 100 V (p.17) | 30 V on 50 V = 60%; 33.3 V = 67%. Passes the 80% rule (40 V). 100 V ceramics at 30% | **Ratings can be copied** |
| Output capacitor amount and ripple current | 6 x 150 uF + 4 x 4.7 uF + 5 x 100 nF (p.17) | RMS current 3.0 A at 10.5 V, 3.3 A at 9.2 V, 2.3 A at 14.6 V (the calculator's own formula gives 3.1 A, QS B109). Minimum capacitance for a 1% (300 mV) deviation on a half-load step: 75 uF (QS B108 with crossover 7.8 kHz). Two 150 uF polymers = 300 uF share about 1.5 A each before the ceramics take any. The ripple rating of EEH-ZS1H151P is not in the guide | **Reduce to 2 x 150 uF 50 V polymer + 2 to 4 x 4.7 uF 100 V + the 100 nF group**, after checking the polymer's ripple rating in its own datasheet |
| Input capacitors | 9 x 10 uF 50 V + 120 uF 50 V polymer (p.17) | Input ripple RMS = ripple / sqrt(12) = 0.67 A with 6.8 uH, against 1.4 A on the EVM. 50 V parts at 14.6 V = 29% | Types and ratings copy; count can drop (4 x 10 uF + one bulk is proportionate) |
| TRK divider for 30 V | R24 21.0 k, R26 14.0 k: 0.400 V, 24 V (p.19) | 30 V needs TRK = 0.500 V, so RVREFT = RVREFB (IC p.20 eq. 5). The sum must stay inside 20 to 35 k (IC p.18). The EVM's sum is exactly 35.0 k; its own tolerances (1% and 0.5%, p.19) allow 34.72 to 35.28 k. Use 15.0 k + 15.0 k 0.1% = 30.0 k, 33 uA from VREF (limit 50 uA, IC p.6), as already proposed in `lm5123-q1.md` | **Change both resistors** |
| VREF capacitor | C45 470 pF (p.18) | Datasheet value (IC p.20) | Copy |
| Compensation | R23 54.9 k, C42 6.8 nF, C43 47 pF (p.17 to p.19), designed for 2.6 uH, 1.5 mohm, about 919 uF | See 10.3 | **Recalculate; starting values in 10.3** |
| Soft start | C38 0.33 uF (p.17) | tSS = 0.5 x 0.33 uF / 20 uA x (1 - VIN / 30) = 5.4 ms at 10.5 V, 4.2 ms at 14.6 V (IC p.24 eq. 10). Quick-start minimum for 300 uF: 82 nF (QS B117) | Copy |
| UVLO divider | R15 86.6 k / R21 18.7 k: on 7.06 V, off 6.05 V (p.5, p.19) | Below our 9.2 V bus floor; at 7 V in, 66 W would pull 10.5 A. If a hardware UVLO is kept: on 10.0 V / off 9.5 V gives 27.9 k / 3.56 k (IC p.18 eq. 2, 3, worked in `lm5123-q1.md`). Dome A also needs MCU control of this pin, which the EVM does not have | **Change** |
| VCC, bootstrap | C44 4.7 uF 16 V, C36 100 nF 100 V (p.17, p.18) | Datasheet values (IC p.16, p.27) | Copy |
| BIAS capacitor | C35 100 nF (p.17) | Datasheet asks for 1 uF (IC p.4, p.16) | **Do not copy; fit 1 uF** |
| VOUT/SENSE capacitor | C34 DNP (p.19) | Datasheet asks for 0.1 uF at the pin (IC p.4, p.21) | **Do not copy; fit 0.1 uF** |
| MODE | J14 to VCC, FPWM (p.6) | `lm5123-q1.md` proposes AGND (diode emulation). The guide has no data for that mode | Our choice, not the EVM's |
| SYNC pin | J10 fitted: AGND (p.5) | Same as planned | Copy (hard tie, no jumper) |
| PGOOD pull-up | R14 100 k to an external VAUX; VCC option R13 DNP (p.19) | Use the VCC option, for the reason in `lm5123-q1.md` CONCERN 4 | Use R13's position, not R14's |
| Layer count | 4 (p.14, p.15) | Matches the SPEC's 4-layer board | Placement can be copied |
| Copper | 2 oz outer, 1 oz inner (PcbDoc) | A stack-up decision for Dome A; our currents are a quarter of the EVM's | Decide, do not assume |

### 10.3 Compensation
The guide gives only the fitted values, no procedure (p.16). The procedure is in the quick-start spreadsheet (section 9, step 7). I re-implemented those formulas outside the spreadsheet and checked the re-implementation against the spreadsheet's own stored example: it returns 35.65 k / 3.34 nF / 58.5 pF, identical to the stored results (QS 'Design Converter' F68 to F70). Everything below is **[calc]** with that model.

| Case | Load pole | RHP zero | Calculator crossover | Calculator RCOMP / CCOMP / CHF | With the EVM's fitted 54.9 k / 6.8 nF / 47 pF |
|---|---|---|---|---|---|
| EVM itself, 8 V in, 24 V, 8.33 A, 2.6 uH, 1.5 mohm, 900 uF | 150 Hz | 19.6 kHz | 3.9 kHz | 58.4 k / 3.6 nF / 42 pF | crosses at 3.7 kHz, phase margin 71 deg |
| Dome A, 10.5 V in, 6.8 uH, 5 mohm, 300 uF (8.5 mohm ESR) | 101 Hz | 39.1 kHz | 7.8 kHz | 124 k / 1.44 nF / 14 pF | crosses at 3.4 kHz, margin 77 deg |
| Dome A, 14.6 V in, same parts | 126 Hz | 75.6 kHz | (set at 10.5 V) | | crosses at 4.7 kHz, margin 79 deg |
| Dome A, 10.5 V in, 6.8 uH, 5 mohm, 150 uF (17 mohm ESR) | 202 Hz | 39.1 kHz | 7.8 kHz | 61.9 k / 2.0 nF / 28 pF | crosses at 6.9 kHz, margin 74 deg |
| Dome A, 10.5 V in, 10 uH, 5 mohm, 300 uF | 100 Hz | 26.6 kHz | 5.3 kHz | 84.5 k / 2.6 nF / 25 pF | crosses at 3.4 kHz, margin 74 deg |

Reading of this:
- TI's fitted RCOMP (54.9 k) and CHF (47 pF) are what the calculator gives for the EVM (58.4 k, 42 pF). TI fitted about twice the calculated CCOMP (6.8 nF against 3.6 nF).
- The EVM's network placed unchanged on a Dome A power stage (6.8 uH, 5 mohm, 300 uF) models as stable, crossing at 3.4 to 4.7 kHz, one eleventh to one sixteenth of the RHP zero. It is conservative, not optimal.
- The calculator's own answer for Dome A with 300 uF is 124 k / 1.5 nF / 15 pF (E-series), crossing at 7.8 to 10.8 kHz across 10.5 to 14.6 V and 0.5 to 2.2 A with 70 to 79 deg modelled margin.
- **Suggested starting point: fit the EVM values (54.9 k, 6.8 nF, 47 pF), which are the lower-bandwidth of the two and are TI-proven on hardware at this duty cycle, and tune on the bench.** The model is small-signal, ideal, at one ESR; it does not prove a 30 V build.

### 10.4 Summary
- **Copy as they are:** controller pin wiring, RT 49.9 k, C45 470 pF, C44 4.7 uF, C36 100 nF, C38 0.33 uF, the asymmetric sense filter (0 ohm / 100 ohm / 100 pF), 0 ohm gate resistors, the DNP snubber footprint, the FET type (60 V), capacitor types and voltage ratings (50 V polymer, 100 V and 50 V ceramic), the 4-layer placement pattern, and the compensation values as a first fit.
- **Must change:** sense resistor (1.5 to 5 mohm), inductor (2.6 to 6.8 uH, new part), TRK divider (21.0 k / 14.0 k to 15.0 k / 15.0 k), UVLO divider or its replacement by MCU drive, FET count (4 to 2), output polymer count (6 to 2), input ceramic count, BIAS capacitor (100 nF to 1 uF), VOUT/SENSE capacitor (fit it), MODE strap, PGOOD pull-up source.

## 11. JLCPCB assembly stock, checked 2026-11-28
Tool: `python3 scripts/copper_call.py call parts_search '{"query":"<mpn>","limit":8}'`. Source line returned each time: "jlc: ok (live assembly stock)". Requirement: >= 500.

| EVM part | MPN searched | Result | Stock | Pass (>= 500)? |
|---|---|---|---|---|
| Q1 to Q4 | NTMFS5C670NLT1G | LCSC C179626, onsemi, SO-8FL, Extended. Listing text: "60V 71A 8.8mohm@4.5V 20nC@10V" | 10037 | **yes** |
| Q1 to Q4, other reel | NTMFS5C670NLT3G (found by searching NTMFS5C670NL) | LCSC C184922, onsemi, Extended. Listing text: "6.1mohm@10V" | 4991 | yes |
| (clones returned by the same search, not the onsemi part) | "NTMFS5C670NLT1G(ES)" C42434112, "-HXY" C49420414, "-VB" C53285034 | different makers | 560 / 295 / 50 | not candidates |
| L1 | 7443556260 | no rows at all | none | **no** |
| L2 (DNP alternative) | XAL1580-202MEB | no rows at all | none | no |
| R2, R3 | KRL6432E-M-R003-F-T1 | LCSC C2073728, Susumu, 2512, 3 W, 3 mohm, Extended, "out of JLC assembly stock" | 0 | **no** |

The FET parameters quoted in the listing text come from JLC / LCSC, not from the guide and not from an onsemi datasheet in `refs/`. The inductor and the sense resistor both have to change value for Dome A anyway (section 10), so their absence costs nothing; their replacements need their own stock check and datasheet files.

## 12. CONCERNS for Dome A

1. **The EVM's current limit is useless at our power.** R2 parallel R3 = 1.5 mohm (p.18) sets the limit at 36 / 40 / 44 A (IC p.26, p.10). Dome A's peak is 8.14 A at 10.5 V **[calc]**. Copying the sense resistor would leave the inductor and FETs with no protection up to 4.4 times normal current. It must become 5 mohm (10.8 / 12.0 / 13.2 A).
2. **The EVM's inductor is wrong for us in value, and unavailable.** 2.6 uH (p.18) gives 6.0 A p-p ripple on 6.98 A average at 10.5 V (86%) **[calc]**, and with a 5 mohm sense resistor it fails the slope-compensation rule, which needs more than 4.2 to 4.5 uH (IC p.25 eq. 11) **[calc]**. JLC has no listing for 7443556260 (2026-11-28). A 6.8 uH part with Isat >= 16.5 A is needed and is not yet chosen.
3. **Do not copy the TRK divider, and do not copy its total either.** 21.0 k + 14.0 k (p.19) gives 24 V and sums to exactly 35.0 k, the top edge of the 20 to 35 k range window (IC p.18). With the BOM's own 1% and 0.5% tolerances the sum can be 35.28 k **[calc]**, outside the window, where the datasheet does not define the range. For 30 V use 15.0 k + 15.0 k (30.0 k).
4. **The EVM leaves out two capacitors the IC datasheet requires.** C34, the 0.1 uF at VOUT/SENSE, is DNP (p.19), and the BIAS capacitor C35 is 100 nF (p.17) where the datasheet says 1 uF (IC p.4, p.16, p.21). Follow the datasheet on Dome A, not the EVM.
5. **No compensation procedure in the guide, and no 30 V validation.** Fitted values are 54.9 k / 6.8 nF / 47 pF (p.17 to p.19) for 2.6 uH, 1.5 mohm, 900 uF. The spreadsheet method gives 124 k / 1.5 nF / 15 pF for a 6.8 uH, 5 mohm, 300 uF Dome A stage; the EVM values on that stage model as stable at 3.4 to 4.7 kHz with about 77 deg margin **[calc]**. Both are model results. TI itself fitted twice the calculated CCOMP on the EVM. A load-step or loop measurement on the first board is required before the values are frozen.
6. **The guide contains errors, so it cannot be treated as ground truth.** (a) The BOM lists C20, C21, C22 twice: as 0.1 uF 100 V and as 4.7 uF 100 V (p.17); the schematic shows 100 nF (p.16). (b) BOM quantity 7 for eight 0 ohm designators (p.18). (c) Table 2-3 says to remove C33 for external sync (p.5); C33 is a 4.7 uF output capacitor, and the capacitor on the SYNC pin is C41 (p.16). (d) Table 2-4 lists six pins on the 7-pin J8 and omits VCC (p.6, p.16). (e) Table 2-2 mislabels J4 / J5 (p.5, p.16). (f) J13 pins 2-3 are described as "VCC and VIN" but join VCC and BIAS (p.6, p.16). (g) The Wurth part number for C8 / C14 is printed as "8.85012E+11" (p.17). (h) Input range is 8 to 18 V in the text and 36 V maximum in the table (p.3, p.5).
7. **Thermal evidence does not transfer.** The only thermal data is one image at 8 V, 200 W, no airflow: low-side FETs 58.0 and 59.6 C, high-side 49.0 and 48.8 C, inductor 44.3 C (p.10), ambient not stated, on a board of about 94 x 79 mm with 2 oz outer copper (PcbDoc) and two FETs per position. TI still warns "Prolonged operation with low input at full power will cause heating" (p.4). Dome A has one FET per position at about 0.28 W low-side conduction against about 1.0 W per EVM FET **[calc]**, but sits in a sealed box at 45 C on a smaller copper area with a stack-up not yet chosen. The 20 C junction margin has to be shown from the FET datasheet, which is not in `refs/`.
8. **Efficiency is still unproven at 30 V.** All curves are at 24 V out in FPWM (p.9). Stated: 97.6% at 14 V, 200 W (p.5). Read from the figure: about 95 to 96.5% near 2.4 A for 8 to 18 V in. That supports the 90% assumption in `lm5123-q1.md` as conservative, but there is no 30 V, no diode-emulation and no 66 W point. SPEC B12's "efficiency" check remains open until measured.
9. **The EVM's default mode is not ours.** It ships in FPWM (J14 1-2, p.6). `lm5123-q1.md` proposes diode emulation. The guide shows FPWM light-load efficiency collapsing below 50% under 100 mA while skip holds about 80% (p.9); diode emulation is not plotted. Every waveform in the guide (p.11 to p.13) is FPWM at 200 W, so none of them shows what our mode does at light load.
10. **UVLO values would let Dome A run far below its bus floor.** 86.6 k / 18.7 k turns on at 7 V and off at 6 V (p.5). At 7 V in, 66 W is about 10.5 A of input current **[calc]**, close to the 10.8 A minimum limit of a 5 mohm sense resistor. The EVM also has no enable control at all: UVLO is hard-wired to VIN (p.16), so it starts whenever power is applied. Dome A's default-off requirement and the EN-pin precautions in `lm5123-q1.md` (CONCERNS 5 and 6) get no help from this design.
11. **PGOOD is pulled up to an external bench supply on the EVM** (R14 to VAUX, p.16), with the VCC option R13 unpopulated (p.19). Dome A has no VAUX. Use the VCC pull-up position; do not pull up to the always-on 3.3 V rail (`lm5123-q1.md` CONCERN 4).
12. **TI's quick-start spreadsheet disagrees with TI's datasheet in two places.** (a) UVLO: for 8 V on / 7 V off it gives 81.8 k and 12.85 k (QS B127, B129); datasheet equations 2 and 3 give 83.7 k and 15.2 k (IC p.18) **[calc]**. With the spreadsheet's values and the datasheet's stated behaviour (10 uA sink while below threshold, IC p.18) the real thresholds would be about 8.8 V on / 7.8 V off **[calc]**. The EVM's own divider matches the datasheet equations, not the spreadsheet. (b) Soft start: the spreadsheet divides by VREF = 1 V (QS B119) where datasheet equation 10 uses VTRK (IC p.24), a factor of 2 at TRK = 0.5 V. The file is marked "Rev 0.2". Use it for the inductor, sense resistor, output capacitor and compensation steps only, and take UVLO and soft start from the datasheet.
13. **JLC stock (2026-11-28): only the FET passes.** NTMFS5C670NLT1G C179626: 10037, Extended. Inductor 7443556260: not listed. Sense resistor KRL6432E-M-R003-F-T1 C2073728: 0. Three same-named clone listings from other makers also came back for the FET search; only C179626 (onsemi) is the EVM part.
14. **Output polymer capacitors: ripple rating and life are not established.** The guide gives only "17mOhm 4000 hrs @ 125 C" for EEH-ZS1H151P (p.17); no ripple-current rating. Dome A needs about 3.0 to 3.3 A RMS from the output bank **[calc]**. With two polymers that is up to 1.5 A each. The 80% rule on ripple current and a life estimate at 45 C ambient need the Panasonic datasheet, which is not in `refs/`. The can size is also not given (the BOM says only "RADIAL"), and four of the EVM's six are on the bottom side (p.15), which Dome A may not be able to do.
15. **Stack-up and copper weight are not in the user's guide.** The 2 oz / 1 oz / 1 oz / 2 oz, 6 / 40 / 6 mil stack in section 7.2 comes from TI's Altium file, read in a scratch directory and not stored in the repo. If Dome A relies on it (for example to justify 1 oz outer copper at a quarter of the EVM's current), the SNVR528 archive should be added to `refs/` so the source is reproducible.
16. **FET data is second-hand.** The guide gives only "60 V, 71 A, SO-8FL" (p.18). The 8.8 mohm at 4.5 V and gate-charge figures used above come from the calculator's default cell and a JLC listing line, not from an onsemi datasheet. The gate-drive check (logic-level at 4.5 V, IC p.27), switching loss, thermal resistance and SOA all need the FET's own datasheet file before it goes on the schematic. SW ringing must stay under 48 V (80% of 60 V); the only snubber footprint on the EVM is across the high-side FET and is empty (p.16, p.19).
17. **Gate resistors on the bottom side.** R7 to R10 are on the bottom (p.15), so each gate drive passes through two vias. That is acceptable on a 60 mil board with a ground plane 6 mil under the top layer (PcbDoc); on Dome A place them on the top side beside the gates if the layout allows.
18. **The EVM has nothing upstream or downstream of the boost.** No input switch, fuse, TVS or reverse protection; no output switch (p.16). Its start-up plots show VOUT following VIN up before boosting (p.11), which is the body-diode pass-through the SPEC puts a high-side switch in front of. The guide gives no data on inrush into the output capacitors (900 uF on the EVM, 300 uF proposed here) when an upstream switch closes, which is the case `lm5123-q1.md` CONCERN 3 leaves to the upstream switch's current limit.

Checked and found fine: 30 V is inside the range the EVM was exercised over (14 to 33 V on TRK, p.13); duty at our point (0.51 to 0.65) is the same region as the EVM's rated point (0.667 at 8 V); 60 V FETs, 50 V polymers and 100 V ceramics all pass the 80% voltage rule at 30 V and at the 33.3 V maximum overvoltage threshold; RT, VREF, VCC, bootstrap and soft-start values agree with the IC datasheet equations; the board is 4-layer like Dome A.

## 13. NOT FOUND
- Layer count in words, copper weight, board dimensions, board thickness, dielectric stack-up, via sizes (the figures only; section 7.2 is from the board file).
- Any written layout guidance, scale or net names on the layout figures.
- Any compensation design procedure, inductor or capacitor selection reasoning, or loss breakdown.
- Efficiency, thermal or waveform data at 30 V out, in diode emulation, or at any power other than 200 W (apart from the efficiency-against-load curves at 24 V).
- Numeric efficiency other than 97.6% at 14 V in, 24 V, full load.
- Ambient temperature, soak time and emissivity for the thermal image.
- The input voltage used for the light-load efficiency figure.
- Loop gain / phase (Bode) measurements, output ripple in mV, load-transient deviation in mV, soft-start time in ms.
- Current rating at the 33 V setting.
- FET RDS(on), gate charge, threshold, thermal resistance.
- Inductor saturation curve, and whether "31.5 A" is saturation or heating current.
- Ripple-current rating of the EEH-ZS1H151P polymers; body size of those parts.
- A step-by-step power-up or test procedure, and any pass/fail limits.
- The correct Wurth part number for C8 / C14.
- Any guidance on driving UVLO/EN from a logic signal, on an upstream switch, input protection, or output short-circuit behaviour.
- A statement of the EVM's operating ambient range.

## Source URLs
- https://www.ti.com/lit/pdf/SNVU737 (user's guide; link taken from the tool page https://www.ti.com/tool/LM5123EVM-BST; PDF metadata title "LM5123EVM-BST Evaluation Module (Rev. A)", keyword SNVU737A, 22 pages)
- https://www.ti.com/tool/LM5123-Q1-DESIGNCALC (quick-start calculator SLVRBJ1; direct file https://dr-download.ti.com/design-tools-simulation/calculation-tool/MD-bed1tYHoU2/01.00.00.00/slvrbj1.zip)
- https://www.ti.com/lit/zip/SNVR528 (EVM design files: BMC069B.PcbDoc, .SchDoc, .PrjPCB; read in a scratch directory only)
