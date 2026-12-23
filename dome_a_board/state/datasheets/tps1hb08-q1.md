# TPS1HB08-Q1 (Texas Instruments) : blocks B4 and B12, 8 mOhm smart high-side switch

- B4: one switch per B-pack side port (<= 7 A), between the battery bus and a second battery pack.
- B12: input switch ahead of the 30 V Starlink boost (about 6.5 to 7 A at 10.5 V bus).

Source: `refs/datasheets/tps1hb08-q1.pdf`, document SLVSE16E, May 2019, revised September 2026 (p.1) (text: `refs/datasheets/txt/tps1hb08-q1.txt`)
Every fact below carries its datasheet page as (p.N). Nothing here is from memory.
Lines marked **[calc]** are my arithmetic on datasheet numbers, not datasheet statements.
All 54 PDF pages were read. Pages 4, 7, 8, 20 and 50 were also rendered and checked by eye (pin table, thermal table, electrical tables, block diagram, package view).

## 0. Device versions (Table 4-1, p.3) and which one to use

| Version | Part number | Orderable (p.46) | Current limit | Range | ILIM pin open / GND / out of range | Pin 5 | Overcurrent behaviour | Foldback | TJ sense on SNS |
|---|---|---|---|---|---|---|---|---|---|
| A | TPS1HB08A-Q1 | TPS1HB08AQPWPRQ1 | Resistor programmable | 6.4 A to 32 A (p.3) | 42 A typ, no min/max given (p.8) | ILIM (p.4) | Disable switch immediately (p.3) | No (p.21) | Yes (p.8, p.32) |
| B | TPS1HB08B-Q1 | TPS1HB08BQPWPRQ1 | Resistor programmable | 14 A to 70 A (p.3) | 104 A typ, no min/max given (p.8) | ILIM (p.4) | Disable switch immediately (p.3) | Yes: after 7 consecutive fault shutdowns the limit halves (p.21) | Yes (p.8, p.32) |
| F | TPS1HB08F-Q1 | TPS1HB08FQPWPRQ1 | Internally set | 94 A typ: 80/94/105 A at TJ -40 to 60 C, 68/77/86.1 A at 150 C (p.8) | no ILIM pin (p.4, p.22) | FLT open-drain fault output (p.4) | Disable switch immediately (p.3) | Yes (p.21) | No. SEL1 has no function, tie to GND through RPROT (p.4, p.30, p.32) |

Facts that apply to every version:
- There is no version that regulates (holds) current. All three switch OFF at the threshold: "When IOUT reaches the current limit threshold, ICL, the channel switches off immediately" (p.21).
- Latch versus auto-retry is not a version difference. It is chosen on every version with the LATCH pin (p.4, p.21, p.26, p.27).
- There are no C, D or E versions in this datasheet (p.3).
- Thermal shutdown behaviour is described the same for all versions (p.21). The only thermal difference stated is that version F's current limit is flat from -40 to 60 C and then falls linearly to 150 C (p.21).
- Foldback on B and F resets when the device goes to standby, or the switch turns on and off once with no fault (p.21).

**Recommendation: version A (TPS1HB08AQPWPRQ1) for both blocks, if this part is used at all.**
- Only version A can set a limit near our 7 A. Its lowest guaranteed point is RILIM = 25 kOhm: 4.7 / 6.4 / 8.1 A (p.8). Version B's lowest is 9.9 / 14 / 17.8 A at 25 kOhm (p.8), and its fallback with a broken RILIM is 104 A typ against A's 42 A typ (p.8). Version F is 94 A fixed, useless as protection for 20 AWG pack leads.
- Version A has no foldback (p.21), so repeated retries do not halve the limit under us.
- B4: version A is the right version, but the part itself fails the B4 job. See CONCERNS 1 to 4.
- B12: version A, but the inrush into the boost's capacitance is unresolved. See CONCERN 5.

## 1. Package and ordering
- Package: HTSSOP (16), TI code PWP, package size 5.00 mm x 4.40 mm nominal (p.1). Outline drawing PWP0016M, "PowerPAD TSSOP", 1.2 mm max height, 0.65 mm pitch (14X 0.65), body 4.9 to 5.1 mm long x 4.3 to 4.5 mm wide, 6.2 to 6.6 mm across the leads, lead width 0.19 to 0.30 mm (p.51).
- Pin count 16 plus exposed thermal pad. The pad is numbered 17 on the outline and land pattern (p.51, p.52). Pad size on the package: 2.20 to 2.78 mm x 2.48 to 3.37 mm (p.51).
- **The exposed pad is VBB (the supply input), not ground** (p.4).
- Land pattern example: 16X pads 1.5 x 0.45 mm, 5.8 mm row centre to centre, thermal pad 2.78 x 3.37 mm solder-mask defined inside a 3.4 x 5 mm metal area, vias 0.2 mm on a 1.2 mm grid (p.52). Stencil at 0.125 mm thick: 2.78 x 3.37 mm pad opening (p.53).
- Orderables: TPS1HB08AQPWPRQ1, TPS1HB08BQPWPRQ1, TPS1HB08FQPWPRQ1, all Active, 3000 per large reel, NiPdAu finish, MSL Level-3-260C-168HRS, RoHS Exempt, marking 1HB08A / 1HB08B / 1HB08F (p.46).
- Temperature: operating -40 to 125 C in the orderable table (p.46). AEC-Q100 grade 1, -40 to 125 C (p.1). Electrical tables are specified for TJ -40 to 150 C (p.7).

## 2. Pin table (every pin, no gaps). Version A (same pin numbers for version B, p.4)

Pin numbers are from Table 5-1 "Pin Functions" (p.4), checked against a render of p.4.

| Pin | Name | Type | Datasheet function (short, p.N) | Datasheet requirement (cap / resistor / pull / "do not float" / NC rule) | Planned connection on Dome A |
|---|---|---|---|---|---|
| 1 | GND | - | Device ground (p.4) | Either straight to module ground, or through the ground protection network DGND (BAS21) in parallel with RGND (4.7 kOhm typ) if reverse battery must be survived without a series blocking device (p.24, p.35, p.36). With the network, device ground is offset from MCU ground by the diode drop (p.35, p.36). Abs max reverse ground current -50 mA with VBB < 0 (p.6) | B4 and B12: board GND. Whether the DGND/RGND network is fitted depends on where reverse-polarity blocking sits upstream. See CONCERN 9 |
| 2 | SNS | O | Sense output: current proportional to load current, or to device temperature, or the fault level ISNSFH (p.4, p.30, p.32) | RSNS to **microcontroller ground**, 1 kOhm typ in TI's 5 V example (p.30, p.35, p.36). CSNS 100 pF to 10 nF low-pass (p.35). RPROT 15 kOhm in series to the ADC (p.35). If unused: ground through 1 kOhm (p.5). Abs max -1 to 18 V, recommended -1 to 7 V (p.6). External clamp needed if the fault current times RSNS can exceed the ADC limit (p.36) | Both blocks: RSNS to GND sized for a 3.3 V ADC (about 560 Ohm, see section 5.5), CSNS, RPROT, then an RP2350 ADC input. One RSNS can be shared by several switches using their DIA_EN pins (p.32) |
| 3 | LATCH | I | Sets fault handling: latched or auto-retry (p.4) | High = stay off after a fault until LATCH is taken low. Low = auto-retry after tRETRY (p.21, p.26, p.27). Internal pulldown 0.5 / 1 / 2 MOhm (p.9). If unused: float or ground through RPROT, device then auto-retries (p.5). RPROT 15 kOhm in series to the MCU (p.35). Abs max -1 to 7 V, recommended -1 to 5.5 V (p.6) | Both blocks: MCU GPIO through RPROT, driven HIGH (latched) in normal use so a fault stays off until firmware decides. With the MCU blank it floats low = auto-retry, but EN is also low then, so the switch is off anyway |
| 4 | EN | I | Control input, active high (p.4) | Internal pulldown 0.5 / 1 / 2 MOhm (p.9). RPROT 15 kOhm in series (p.35). Hold low until VBB is above UVLO if VBB ramps slower than 1 V/ms (p.22). Abs max -1 to 7 V, recommended -1 to 5.5 V (p.6) | Both blocks: MCU GPIO through RPROT, plus an external pulldown on the MCU side of RPROT. Default OFF with the MCU blank |
| 5 | ILIM (version A/B). FLT on version F | O | "Connect resistor to set current-limit threshold" (p.4) | **RILIM goes from ILIM to VBB, not to ground** (p.21, Figure 9-1 p.35). Range 5 kOhm to 25 kOhm (p.22). "An RILIM resistor is required" (p.22). Floating, grounded or out of range = internal default limit (42 A typ version A) and "the device cannot assure complete short-circuit protection" (p.22, p.8). Less than 5 pF to GND on this node, RILIM next to the pin with short traces (p.22). Table 5-2 says "Float" is allowed if unused, giving the default limit (p.5) | Both blocks: RILIM from pin 5 to the VBB pour, placed at the pin. Value per section 5.3 |
| 6 | VOUT | O | Channel output (p.4) | COUT 220 nF typ for transient filtering (p.36) | B4: port-side net (to the B-port Mini-Fit Jr, with the port ADC divider). B12: boost converter input |
| 7 | VOUT | O | Channel output (p.4) | Same net as pin 6 | Same as pin 6 |
| 8 | VOUT | O | Channel output (p.4) | Same net as pin 6 | Same as pin 6 |
| 9 | VOUT | O | Channel output (p.4) | Same net as pin 6 | Same as pin 6 |
| 10 | VOUT | O | Channel output (p.4) | Same net as pin 6 | Same as pin 6 |
| 11 | VOUT | O | Channel output (p.4) | Same net as pin 6 | Same as pin 6 |
| 12 | NC | I | No Connect (p.4) | "leave floating" (p.4) | Unconnected pad |
| 13 | NC | I | No Connect (p.4) | "leave floating" (p.4) | Unconnected pad |
| 14 | SEL1 | I | Diagnostics select: low = load current (and fault level) on SNS, high = device temperature on SNS (p.4, p.30, p.32) | Internal pulldown 0.5 / 1 / 2 MOhm (p.9). If unused "must be grounded through a resistor to engage FET turn-on during reverse battery" (p.5, p.24). RPROT 15 kOhm in series (p.35). Abs max -1 to 7 V, recommended -1 to 5.5 V (p.6) | Both blocks: MCU GPIO through RPROT (lets firmware read FET temperature), or GND through RPROT if GPIOs run short |
| 15 | NC | I | No Connect (p.4) | "leave floating" (p.4) | Unconnected pad |
| 16 | DIA_EN | I | Diagnostic enable, active high (p.4) | Internal pulldown 0.5 / 1 / 2 MOhm (p.9). If unused: float or ground through RPROT, then no analog sense, open-load or short-to-battery diagnostics (p.5). RPROT 15 kOhm in series (p.35). Abs max -1 to 7 V, recommended -1 to 5.5 V (p.6) | Both blocks: MCU GPIO through RPROT. Keep LOW except while reading SNS, because DIA_EN high costs 3 mA typ / 6 mA max even with the switch off (p.7) |
| Exposed pad (17) | VBB | I | Power supply input (p.4) | CVBB1 4.7 nF to device GND, CVBB2 220 nF to module GND (p.36). 1 uF on VBB is needed for ISO7637 pulse 2a level III (p.37). Large copper pour plus a VBB plane on an inner or bottom layer joined by vias (p.43). Keep VBB above 3 V during an output short, usually with bulk capacitance (p.22) | B4: battery bus (VBAT) side. B12: battery bus after the load disconnect. The pad is a live VBAT net: its thermal vias must land on VBAT copper, never on the GND plane |

Pin count check: 1, 2, 3, 4, 5, 6 to 11 (six pins), 12, 13, 14, 15, 16, plus exposed pad = 16 pins plus pad, all covered.

This part has **no SEL2 pin**. It is single-channel and has only SEL1 (p.4).

## 3. Absolute maximum ratings (p.6)

| Parameter | Min | Max | Unit |
|---|---|---|---|
| Maximum continuous supply voltage, VBB | | 36 | V |
| Load dump voltage VLD (ISO16750-2:2010(E)) | | 40 | V |
| Reverse battery voltage VRev, t <= 3 minutes | -18 | | V |
| Enable pin voltage VEN | -1 | 7 | V |
| LATCH pin voltage | -1 | 7 | V |
| Diagnostic Enable pin voltage VDIA_EN | -1 | 7 | V |
| Sense pin voltage VSNS | -1 | 18 | V |
| Select pin voltage VSEL | -1 | 7 | V |
| Reverse ground current IGND, VBB < 0 V | | -50 | mA |
| Energy dissipation during turnoff ETOFF, single pulse, LOUT = 5 mH, TJ,start = 125 C | | 95 | mJ |
| Energy dissipation during turnoff ETOFF, repetitive pulse, LOUT = 5 mH, TJ,start = 125 C | | 56 | mJ |
| Maximum junction temperature TJ | | 150 | C |
| Storage temperature | -65 | 150 | C |

ESD: HBM +/-2000 V all pins except VBB and VOUT, +/-4000 V on VBB and VOUT. CDM +/-750 V all pins (p.6).

The table has no rating for the VOUT pin (neither VOUT above VBB nor VOUT below GND) and no rating for the ILIM pin (p.6).

## 4. Recommended operating conditions (p.6)

| Parameter | Min | Max | Unit |
|---|---|---|---|
| VBB nominal supply voltage (with respect to device GND) | 6 | 18 | V |
| VBB extended lower supply voltage | 3 | 6 | V |
| VBB extended higher supply voltage (all parameters remain valid, short-circuit protection only to VSC) | 18 | 28 | V |
| VEN | -1 | 5.5 | V |
| VLATCH | -1 | 5.5 | V |
| VDIA_EN | -1 | 5.5 | V |
| VSEL1 | -1 | 5.5 | V |
| VSNS | -1 | 7 | V |

Operating voltage ranges (Table 9-8, p.42, p.43): 3 to 6 V functional, some parametrics not guaranteed. 6 to 18 V nominal, all parametric specs apply, fully short-circuit protected up to 125 C. 18 to 40 V transients only (jump start, load dump), functional.
Dome A bus 9.2 to 14.6 V sits inside the 6 to 18 V nominal range (p.6, p.43).

## 5. Key electrical values we design with

Table conditions: VBB = 6 to 18 V, TJ = -40 to 150 C unless noted (p.7).

### 5.1 Supply, UVLO, quiescent and leakage (p.7)

| Parameter | Condition | Min | Typ | Max | Unit |
|---|---|---|---|---|---|
| VUVLOF, UVLO falling | w.r.t. device GND | 2.0 | | 3 | V |
| VUVLOR, UVLO rising | w.r.t. device GND | 2.2 | | 3 | V |
| ISB standby current (total device leakage including MOSFET) | VBB 13.5 V, TJ 25 C, EN = DIA_EN = 0 V, VOUT = 0 V | | | 0.1 | uA |
| ISB | same, TJ 85 C | | | 0.5 | uA |
| IOUT(standby) output leakage | VBB 13.5 V, TJ 25 C, EN = DIA_EN = 0 V, VOUT = 0 V | | 0.01 | 0.5 | uA |
| IOUT(standby) | same, TJ 125 C | | | 3 | uA |
| IDIA, diagnostic mode current | VBB 13.5 V, ISNS = 0, EN = 0 V, DIA_EN = 5 V, VOUT = 0 V | | 3 | 6 | mA |
| IQ, quiescent current (switch ON) | VBB 13.5 V, EN = DIA_EN = 5 V, IOUT = 0 A | | 3 | 6 | mA |
| tSTBY, delay before standby | EN = DIA_EN = 0 V | 12 | 17 | 22 | ms |
| VDSCLAMP, VBB-to-VOUT clamp | | 40 | | 46 | V |
| VBBCLAMP, VBB-to-GND clamp | | 58 | | 76 | V |

- UVLO: output stage shuts down when VBB falls to VUVLOF and turns back on at VUVLOR (p.22). At our 9.2 V minimum there is 6.2 V of margin over the 3 V maximum threshold **[calc]**.
- Standby is entered only with EN and DIA_EN both low for tSTBY (p.33, p.34). Diagnostics are not available in standby (p.33).
- The quiescent current with EN high and DIA_EN low is not given as its own line. The only on-state figure is IQ with both at 5 V (p.7). Figure 6-4 (IQ versus temperature, EN = DIA_EN = 5 V) runs about 3.6 to 4.35 mA on its axis (p.12).

### 5.2 On-resistance and current rating (p.7)

| Parameter | Condition | Min | Typ | Max | Unit |
|---|---|---|---|---|---|
| RON (MOSFET plus package) | TJ 25 C, 6 V <= VBB <= 28 V | | 8 | | mOhm |
| RON | TJ 150 C, 6 V <= VBB <= 28 V | | | 16 | mOhm |
| RON | TJ 25 C, 3 V <= VBB <= 6 V | | | 12 | mOhm |
| RON(REV), reverse polarity | TJ 25 C, -18 V <= VBB <= -8 V | | 8 | | mOhm |
| RON(REV) | TJ 105 C, -18 V <= VBB <= -8 V | | | 16 | mOhm |
| ILNOM, continuous load current | TAMB = 70 C | | 11 | | A |

- No maximum RON is given at 25 C for 6 to 28 V, only the 8 mOhm typical. The only guaranteed maximum in our voltage range is 16 mOhm at TJ = 150 C (p.7).
- ILNOM 11 A is in the TYP column, at 70 C ambient, with no board stated on that line (p.7).

### 5.3 Current limit (p.8, p.21, p.22)

Equation 1 (p.22): **ICL = KCL / RILIM**, RILIM in kOhm, resistor from ILIM to VBB (p.21). RILIM range 5 kOhm to 25 kOhm (p.22).

| Parameter | Condition | Min | Typ | Max | Unit |
|---|---|---|---|---|---|
| KCL, version A | | 120 | 160 | 208 | A x kOhm |
| KCL, version B | | 245 | 350 | 437.5 | A x kOhm |
| ICL version A | RILIM = GND, open, or out of range | | 42 | | A |
| ICL version A | RILIM = 5 kOhm | 27.2 | 32 | 36.8 | A |
| ICL version A | RILIM = 25 kOhm | 4.7 | 6.4 | 8.1 | A |
| ICL version B | RILIM = GND, open, or out of range | | 104 | | A |
| ICL version B | RILIM = 5 kOhm | 47.1 | 70 | 84.2 | A |
| ICL version B | RILIM = 25 kOhm | 9.9 | 14 | 17.8 | A |
| ICL version F | TJ -40 to 60 C | 80 | 94 | 105 | A |
| ICL version F | TJ 150 C | 68 | 77 | 86.1 | A |
| VSC, short-circuit maximum supply voltage | versions A, B, F | | | 18 | V |

- Behaviour at the threshold: the channel switches off immediately (p.21). It does not hold the current at ICL.
- The measured peak can exceed ICL because of a 3 us deglitch filter plus turn-off time, and ICL varies with current slew rate (p.21).
- ILIM floating, grounded or out of range: limit defaults to the internal level (42 A typ on A, 104 A typ on B) and the device "cannot assure complete short-circuit protection" (p.22, p.8).
- Capacitance on ILIM can push it out of range during a short. Keep under 5 pF to GND (p.22).
- TI's worked example: version A, 12 A wanted, RILIM = 160 / 12 = 13.3 kOhm (p.40).

**[calc]** Version A trip point against RILIM, from KCL min / typ / max (120 / 160 / 208). The two table-guaranteed rows (5 k and 25 k) are tighter than KCL/R at some corners, so the table wins where it exists:

| RILIM | ICL min | ICL typ | ICL max |
|---|---|---|---|
| 25 kOhm (table, p.8) | 4.7 A | 6.4 A | 8.1 A |
| 20 kOhm | 6.0 A | 8.0 A | 10.4 A |
| 15 kOhm | 8.0 A | 10.7 A | 13.9 A |
| 12 kOhm | 10.0 A | 13.3 A | 17.3 A |
| 10 kOhm | 12.0 A | 16.0 A | 20.8 A |
| 5 kOhm (table, p.8) | 27.2 A | 32 A | 36.8 A |

For a 7 A continuous load the minimum trip must clear 7 A, so RILIM must be 15 kOhm or lower (min trip 8.0 A). 25 kOhm and 20 kOhm can nuisance-trip at 7 A.

### 5.4 Logic inputs: EN, DIA_EN, SEL1, LATCH (p.9)

All four pins have the same numbers:

| Parameter | Condition | Min | Typ | Max | Unit |
|---|---|---|---|---|---|
| VIL | no GND network diode | | | 0.8 | V |
| VIH | no GND network diode | 2.0 | | | V |
| VIHYS | | | 350 | | mV |
| Internal pulldown resistor (REN, RDIA_EN, RSEL1, RLATCH) | | 0.5 | 1 | 2 | MOhm |
| IIL | pin at 0.8 V | | 0.8 | | uA |
| IIH | pin at 5 V | | 5.0 | | uA |

- 3.3 V logic: VIH 2.0 V min is met by a 3.3 V output when there is no GND diode. With DGND fitted the requirement becomes VOH > VIH + VF of the diode (p.36). VF is not given in this datasheet.
- **[calc]** RPROT 15 kOhm with IIH 5 uA drops 75 mV, negligible.
- Typical curves measured with a 3.3 V EN swing: VIH about 1.6 to 2.0 V axis, VIL about 1.39 to 1.64 V axis (p.14, p.15).

### 5.5 SNS output (p.7, p.8, p.30, p.32)

Transfer functions (Table 8-1, p.30):
- Load current: **ISNSI = IOUT / KSNS = IOUT / 5000**. KSNS = 5000 typ at IOUT = 1 A (p.7).
- Device temperature: **ISNST = (TJ - 25 C) x dISNST/dT + 0.85** mA, dISNST/dT = 0.0112 mA/C typ (p.30, p.8).
- Fault: ISNS goes to ISNSFH (p.30).

Current sense accuracy, EN = DIA_EN = 5 V, SEL1 = 0 V (p.8):

| IOUT | ISNSI typ | Error min | Error max |
|---|---|---|---|
| 10 A | 2.000 mA | -5 % | +5.3 % |
| 3 A | 0.6 mA | -5 % | +5.3 % |
| 1 A | 0.2 mA | -5 % | +5.3 % |
| 300 mA | 0.06043 mA | -4.6 % | +6.2 % |
| 100 mA | 0.0206 mA | -13.6 % | +15.1 % |
| 50 mA | 0.0106 mA | -28.3 % | +30.3 % |
| 20 mA | 0.0046 mA | -56 % | +57.3 % |

Temperature sense current, versions A/B, DIA_EN = 5 V, SEL1 = 5 V (p.8):

| TJ | Min | Typ | Max | Unit |
|---|---|---|---|---|
| -40 C | 0.01 | 0.12 | 0.38 | mA |
| 25 C | 0.72 | 0.85 | 0.98 | mA |
| 85 C | 1.25 | 1.52 | 1.79 | mA |
| 125 C | 1.61 | 1.96 | 2.31 | mA |
| 150 C | 1.80 | 2.25 | 2.70 | mA |

Other SNS values: ISNSFH fault high level 4 / 4.5 / 5.3 mA (DIA_EN = 5 V, SEL1 = 0 V) (p.8). ISNSleak 1 uA max with DIA_EN = 0 V (p.8). Open-load detection voltage VOL 2 / 3 / 4 V (EN = 0 V, DIA_EN = 5 V, SEL1 = 0 V) (p.8).

SNS mux truth table, versions A/B (Table 8-2, p.32). There is no SEL2:

| DIA_EN | SEL1 | Fault detected | SNS output |
|---|---|---|---|
| 0 | X | X | High-Z |
| 1 | 0 | 0 | Output (load) current |
| 1 | 1 | 0 | Device temperature |
| 1 | 0 | 1 | ISNSFH |
| 1 | 1 | 1 | Device temperature (the fault is NOT shown) |

"Fault detect" covers: switch shutdown and waiting for retry, and open load / short to battery (p.32).

What SNS reports (p.31):
- Switch shutdown from thermal shutdown or current limit.
- Open load and VOUT shorted to battery, only while the switch is OFF with DIA_EN high and SEL1 low (p.29). An internal comparator checks VOUT against VOL. An internal 1 MOhm pull-up in series with an internal switch pulls VOUT up for this test (p.28, p.29).
- While the switch is ON, open load / short to battery are not flagged. They only show as a lower sense current than expected. So a fault level while ON means overcurrent or overtemperature (p.31).
- Faults are only shown with SEL1 low. With SEL1 high the pin shows FET temperature regardless (p.31, p.32).
- After a retry the fault level stays until VOUT has risen to VBB - 1.8 V (p.27).

SNS timing (p.10): current sense settles within 40 us of DIA_EN rising (switch already on), 200 us of EN and DIA_EN rising together, 165 us of EN rising, 20 us of a load step (all max, RSNS 1 kOhm). Temperature sense 40 us / 70 us. Mux change 60 us. Fault shutdown indication 50 us max (p.9). Open-load indication 300 / 500 / 700 us from EN falling, 2 / 20 / 50 us from DIA_EN rising or VOUT rising (p.9).

RSNS sizing rule from TI: largest diagnosable current at about 95 % of ADC full scale, smallest at more than 1 LSB. TI's example is a 5 V ADC with 1.2 kOhm (p.40, p.41). TI recommends an RC filter or taking the median of several ADC samples (p.31).

**[calc]** For our 3.3 V ADC: ISNSFH max 5.3 mA x RSNS must stay at or under 3.3 V, so RSNS <= 622 Ohm. With 560 Ohm: 7 A gives 1.4 mA = 0.78 V. Fault level = 2.24 V (4 mA) to 2.97 V (5.3 mA). Temperature at 85 C = 0.70 to 1.00 V. TI's "typical" 1 kOhm would put the fault level at 4.0 to 5.3 V, above a 3.3 V ADC pin, which is the case p.36 warns needs a clamp.

### 5.6 Fault handling, LATCH, thermal shutdown, retry (p.9, p.20, p.21, p.26, p.27, p.34)

| Parameter | Min | Typ | Max | Unit |
|---|---|---|---|---|
| TABS, thermal shutdown | 150 | | | C |
| THYS, thermal shutdown hysteresis | 20 | 25 | 30 | C |
| tRETRY, time from fault shutdown until re-enable (thermal shutdown or current limit) | 1 | 2 | 3 | ms |
| tFAULT, shutdown to ISNS settling at ISNSFH (DIA_EN = 5 V) | | | 50 | us |

- Two things disable the switch automatically: thermal shutdown and current limit. Either puts the device in the FAULT state (p.20).
- The switch is released and the fault indication reset only when all of these hold: LATCH pin low, tRETRY expired, all faults cleared (p.20, p.21, state diagram p.34).
- LATCH high: the switch "remains latched off until the LATCH pin is low" (p.25, Figure 8-5 p.26: "uC resets the latch"). LATCH low or unused: auto-retry after tRETRY (p.5, p.27). After leaving FAULT the switch follows EN (p.34).
- Thermal shutdown has two triggers: TJ,FET > TABS, or (TJ,FET - TJ,controller) > TREL (the thermal swing / relative shutdown). An absolute trip clears after the FET cools by THYS. A relative trip clears after tRETRY (p.21).
- With a persistent short and LATCH low, the SNS fault level stays indefinitely because VOUT never reaches VBB - 1.8 V (p.27).
- One MCU output can drive the LATCH pins of several switches (p.5).

### 5.7 Switching (p.10, p.11). VBB = 13.5 V, RL = 2.6 Ohm resistive

| Parameter | Min | Typ | Max | Unit |
|---|---|---|---|---|
| tDR turn-on delay (50 % EN to 10 % VOUT) | 20 | 60 | 100 | us |
| tDF turn-off delay (50 % EN to 90 % VOUT) | 20 | 60 | 100 | us |
| SRR VOUT rising slew rate (20 to 80 %) | 0.1 | 0.4 | 0.7 | V/us |
| SRF VOUT falling slew rate (80 to 20 %) | 0.1 | 0.4 | 0.7 | V/us |
| tON (50 % EN to 80 % VOUT) | 39 | 94 | 235 | us |
| tOFF (50 % EN to 20 % VOUT) | 39 | 94 | 235 | us |
| tON - tOFF matching (200 us pulse) | -85 | 0 | 85 | us |
| EON switching energy at turn-on | | 0.8 | | mJ |
| EOFF switching energy at turn-off | | 0.8 | | mJ |

### 5.8 Reverse current and reverse battery (p.24, p.25, p.36, p.37). The deciding facts for B4

Section 9.1.4 "Inverse Current", quoted (p.36, p.37):
- "Inverse current occurs when 0V < VBB < VOUT. In this case, current can flow from VOUT to VBB." (p.36)
- "The TPS1HB08-Q1 does not detect inverse current. When the switch is enabled, inverse current passes through the switch. When the switch is disabled, inverse current can pass through the MOSFET body diode. The device continues operating in the normal manner during an inverse current event." (p.37)

What that means, case by case:
- **Switch OFF, VOUT (port) higher than VBB (bus):** the body diode conducts from VOUT to VBB (p.37). The datasheet states no current limit, no detection and no protection in that direction. It gives no body-diode forward voltage and no body-diode current rating.
- **Switch ON, VOUT higher than VBB:** current flows backwards through the FET channel (p.37). The device "does not detect inverse current" (p.37). The current limit is defined only for IOUT reaching ICL (p.21). Nothing says the limit or the SNS output works for current flowing VOUT to VBB.
- **Switch OFF, VBB higher than VOUT:** this is the normal off state. Leakage 0.5 uA max at 25 C, 3 uA max at 125 C with VOUT = 0 V (p.7).
- So the part blocks in ONE direction only (VBB to VOUT). **It cannot sit between two batteries and block both ways.**

Reverse battery (negative VBB) (p.24, p.25):
- "In the reverse battery condition, the switch automatically enables regardless of the state of EN to prevent excess power dissipation inside the MOSFET body diode." Full load current can flow during reverse battery (p.24).
- For that automatic turn-on, SEL1 must have a path to ground, from the MCU or through RPROT (p.24, p.5).
- RON(REV) 8 mOhm typ at 25 C, 16 mOhm max at 105 C, for -18 V <= VBB <= -8 V (p.7). Abs max -18 V for 3 minutes or less (p.6).
- Two ways to block reverse current: option 1, a blocking FET or diode in series with the battery supply, which blocks all paths. Option 2, a diode in series with the device GND pin, which protects the controller (path 2) but does not stop current through the load (path 3). One diode can serve several switches (p.24). Path 1 (through the logic pins) is blocked inside the device (p.24).
- GND network parts: DGND = BAS21 diode, RGND = 4.7 kOhm in parallel when driving inductive loads, optional CGND shown in Figure 9-1 with no value (p.35, p.36). Minimum RGND from the -50 mA rating: RGND >= VBB / IGND, 270 Ohm at -13.5 V, dissipating 0.675 W, so TI says use a larger value (p.36).
- With the network fitted, device ground sits above MCU ground. EN needs VOH > VIH + VF, and RSNS must still return to MCU ground (p.36).
- RPROT (15 kOhm) on every logic pin protects the MCU pins during reverse battery and ISO pulses (p.36).
- Loss of ground: the switch is disabled, and normal operation resumes when ground returns (p.37).

### 5.9 Inductive and capacitive loads (p.6, p.22, p.23, p.36)

- Inductive turn-off: the VBB-to-VOUT clamp (40 V min, 46 V max, p.7) limits the voltage across the FET. With 5 mH the device takes one pulse of 95 mJ at 125 C, or 56 mJ for one million pulses at 10 Hz. Above that a freewheeling diode is needed (p.23, p.6). Ratings are given only at 5 mH.
- Capacitive loads: the datasheet has no capacitive-load section, no maximum load capacitance and no inrush curve for versions A/B. It only names capacitive loads as a cause of inverse current (p.36) and points to the application note "How To Drive Inductive, Capacitive, and Lighting Loads With Smart High Side Switches" (p.24, p.44), which is not in this PDF.
- The only inrush example is a 65 W bulb on version F, chosen because its 94 A fixed limit lets the inrush pass "without limitation" (p.42).
- During any charging event the limit does not regulate. Reaching ICL turns the switch off (p.21), followed by retry after 1 to 3 ms if LATCH is low (p.9).
- The relative thermal shutdown (TJ,FET - TJ,controller > TREL) also turns the switch off during fast heating (p.21). TREL has no number in this datasheet.
- VBB should stay above 3 V during an output short, normally by bulk capacitance on VBB (p.22).

## 6. Default state at power-up / with enable low or floating

- EN is active high (p.4) with an internal pulldown of 0.5 / 1 / 2 MOhm to device GND (p.9). EN floating or MCU blank = switch OFF.
- DIA_EN, SEL1 and LATCH each have the same 0.5 / 1 / 2 MOhm internal pulldown (p.9). Floating: diagnostics off, SNS high-Z (p.32), auto-retry mode (p.5).
- With EN and DIA_EN low for tSTBY (12 / 17 / 22 ms) the device is in standby: 0.1 uA max at 25 C, 0.5 uA max at 85 C total, with VOUT = 0 V (p.7, p.33).
- State diagram: VBB below UVLO = OFF from any state. VBB above UVLO goes to STANDBY. EN high goes to ACTIVE whatever DIA_EN is (p.34).
- Power-up rule: if VBB ramps from 0 V slower than 1 V/ms, EN must be held low until VBB is above UVLO. TI says confirm VBB is above UVLO before setting EN high (p.22).
- Exceptions where the FET conducts with EN low: (a) reverse battery, automatic turn-on (p.24). (b) VOUT higher than VBB, body diode conducts (p.37).
- Load dump up to 40 V: an enabled switch stays enabled and a disabled one stays disabled (p.23).

## 7. I2C (if any)
None. The part has no I2C or other serial interface. Control is by four logic pins (EN, DIA_EN, SEL1, LATCH) and one analog output (SNS) (p.4).

## 8. Reference schematic and design procedure

Typical application: Figure 9-1 "System Diagram", for versions A and B (p.35). Recommended external components, Table 9-1 (p.35, p.36):

| Part | TI typical value | Purpose | Where |
|---|---|---|---|
| RPROT | 15 kOhm | Protect MCU and device I/O pins | In series with DIA_EN, SEL1, EN, LATCH, and between SNS and the ADC (p.35) |
| RSNS | 1 kOhm | Sense current to voltage | SNS to MCU ground (p.35, p.36) |
| CSNS | 100 pF to 10 nF | ADC low-pass | At the ADC input (p.35) |
| RGND | 4.7 kOhm | Stabilise GND potential during inductive turn-off | Device GND to module GND, in parallel with DGND (p.35, p.36) |
| DGND | BAS21 diode | Protect the device during reverse battery | Device GND to module GND (p.35) |
| CGND | optional, no value given | | Across the GND network (p.35) |
| RILIM | 5 kOhm to 25 kOhm | Set the current limit | ILIM to VBB (p.35, p.21) |
| CVBB1 | 4.7 nF to device GND | Transients (ESD, ISO7637-2), emissions | VBB (p.36) |
| CVBB2 | 220 nF to module GND | Stabilise the supply, low-frequency noise | VBB (p.36) |
| COUT | 220 nF | Transients (ESD, ISO7637-2) | VOUT (p.36) |

Version F only: FLT needs a 10 kOhm pull-up to a 5 V rail (p.35).

Design equations with TI's numbers:
- ICL = KCL / RILIM (p.22). Example: 160 / 12 A = 13.3 kOhm on version A (p.40).
- PFET = I^2 x RON, with RON taken as 16 mOhm "because this is the maximum specification at high temperature" (p.40). Example: 9.6 A gives 1.47 W.
- TJ = TA + RthetaJA x PFET. Example: 70 C + 32.6 x 1.47 = 117.9 C (p.40).
- RGND >= VBB / IGND, and PRGND = VBB^2 / RGND (p.36).
- RSNS: put the largest diagnosable current at about 95 % of ADC full scale (p.41).

Other application rules:
- Several switches can share one RSNS and one ADC pin, each selected by its own DIA_EN (p.32).
- All pins need stable voltages. Supply noise or injected RF beyond the automotive test levels can cause malfunction, and the designer must verify this (p.38).
- Section 9 is "not part of the TI component specification" and TI does not warrant it (p.35). The inverse-current text in 9.1.4 falls under that note.

## 9. Layout guidelines (in the maker's priority order) (p.43)
1. Connect the exposed pad (VBB) to a large copper pour. On the top layer the pour can extend beyond the package (p.43).
2. Also provide a VBB plane on an internal layer or the bottom layer, joined to the top pour with vias (p.43). Figure 9-6 shows "Via to VBB plane" at the pad (p.43).
3. Place all external components close to the pins (p.43).
4. RILIM in particular: current limiting "can be harmed if the RILIM is far from the pins and extra parasitics are introduced" (p.43). Under 5 pF from ILIM to GND, short traces (p.22).
5. From the package pages: the package is designed to be soldered to a thermal pad on the board. Vias under paste should be filled, plugged or tented (p.52).

Note for Dome A: our stack is Signal / solid GND / Power / Signal. The pad is VBAT, so its heat-spreading vias go to VBAT copper on the power layer and bottom, and must be cleared from the GND plane.

## 10. Thermal (p.7, p.38, p.40)

Thermal information, PWP 16 pins, on a 4-layer JESD51-5 / JESD51-7 board (p.7):

| Metric | Value | Unit |
|---|---|---|
| RthetaJA | 32.6 | C/W |
| RthetaJC(top) | 25.3 | C/W |
| RthetaJB | 9.2 | C/W |
| PsiJT | 2.3 | C/W |
| PsiJB | 9.3 | C/W |
| RthetaJC(bot) | 1.0 | C/W |

Transient thermal impedance curves: Figure 6-1 (p.12) and Figure 9-2 (p.38), for a JEDEC 2s2p board with thermal vias. Maximum junction 150 C (p.6). TI's example calls RthetaJA "32.6 C/W (depending on PCB)" (p.39).

**[calc]** Dome A operating point, using TI's own method (p.40) with the maximum hot RON of 16 mOhm (p.7), RthetaJA 32.6 C/W (p.7) and 45 C ambient:

| Current | PFET = I^2 x 16 mOhm | Rise = P x 32.6 | TJ at 45 C ambient | Margin to 150 C |
|---|---|---|---|---|
| 7.0 A | 0.784 W | 25.6 C | 70.6 C | 79.4 C |
| 6.5 A | 0.676 W | 22.0 C | 67.0 C | 83.0 C |
| 5.6 A (B pack max charge) | 0.502 W | 16.4 C | 61.4 C | 88.6 C |

- Junction rule (>= 20 C below max): passes with about 79 C to spare at 7 A, on a JEDEC-like board.
- Current rule (<= 80 % of rating): 80 % of ILNOM 11 A = 8.8 A. 7 A is 64 % of 11 A. Passes. Note ILNOM is a typical-column figure at 70 C ambient (p.7).
- Voltage rule (<= 80 % of rating): 80 % of 36 V = 28.8 V. Bus maximum 14.6 V is 41 %. Passes (p.6).
- Voltage drop at 7 A and 16 mOhm: 112 mV.
- The 16 mOhm figure is the TJ = 150 C limit, so at a real junction near 70 C the dissipation will be lower. The datasheet gives no maximum for that temperature.

## 11. CONCERNS for Dome A

1. **B4 fails its main job: the part blocks one way only.** With the switch OFF and the port (VOUT) above the bus (VBB), "inverse current can pass through the MOSFET body diode", and the device "does not detect inverse current" (p.36, p.37). A B pack that sits higher than the bus (for example 14.6 V pack onto a 9.2 V bus) feeds the bus through the body diode with EN low and the MCU blank, with no current limit from this part. The SPEC's "connect only when within ~0.2 V" cannot be enforced in that direction. One TPS1HB08 per port is not enough. B4 needs a back-to-back (bidirectional blocking) switch, or a second blocking element in series.
2. **B4: no current limit and no current sense for discharge current.** Discharge runs pack to bus, which is VOUT to VBB, the inverse direction. The limit is defined only for IOUT reaching ICL (p.21) and the device does not detect inverse current (p.37). So a short on the bus side fed from a B pack, and pack-to-pack equalising current into the bus, are not limited or reported by this part. Only charge current (bus to pack) is limited and sensed. The datasheet does not say what SNS outputs with reverse current.
3. **B4: orientation is forced, and it only covers one of the two requirements.** VBB must be the bus and VOUT the port, otherwise the body diode makes an empty port live. In that orientation an empty port is dead (0.5 uA max at 25 C, 3 uA max at 125 C, p.7), but concern 1 follows directly. The body diode's forward voltage and current rating are not in the datasheet, so its heating while conducting up to 7.3 A cannot be calculated from it.
4. **B4: three always-on switches cost 9 to 18 mA.** IQ with the switch on is 3 mA typ, 6 mA max each (p.7). A B pack is connected all day and night, so three ports draw 9 mA typ / 18 mA max continuously, against a whole-board idle budget of under 1 mA. Off-state is fine: 0.5 uA max at 85 C per switch (p.7). Reading diagnostics with the switch off also costs 3 / 6 mA while DIA_EN is high (p.7).
5. **B12: the limit trips, it does not regulate, and the boost has large input capacitance.** All versions "disable switch immediately" at ICL (p.3, p.21). The datasheet has no capacitive-load guidance or maximum capacitance (see NOT FOUND). **[calc]** using the output slew rate of 0.1 / 0.4 / 0.7 V/us (p.10, specified with a 2.6 Ohm resistive load): charging current is about 0.1 / 0.4 / 0.7 A per uF. Version A at its highest setting (27.2 A min at 5 kOhm, p.8) would then trip above roughly 39 uF at the fast corner, and a setting near 10 A trips above roughly 14 uF. A boost input bank plus the output bank charged through the inductor and rectifier will be far more than that. Expect trip and retry every 1 to 3 ms (p.9) or a latch-off at turn-on. This needs the TI application note, a bench test, or a different inrush method (pre-charge path or a switch with regulated limiting) before the part is accepted for B12.
6. **B12 and B4: the low settings can nuisance-trip at 7 A.** Version A at 25 kOhm trips anywhere from 4.7 to 8.1 A (p.8). For 7 A continuous RILIM must be 15 kOhm or less **[calc]** (min 8.0 A, typ 10.7 A, max 13.9 A from KCL 120 / 160 / 208, p.8). So the real protection level is about 8 to 14 A, not 7 A. For B4, 13.9 A is nearly double the pack's 7.3 A discharge polyswitch and well above its 5.6 A maximum charge current (SPEC 1.1), on 20 AWG leads.
7. **A missing or open RILIM is a silent hazard.** Open, grounded or out-of-range RILIM gives 42 A typ on version A (104 A on B) and TI "cannot assure complete short-circuit protection" (p.22, p.8). RILIM connects to VBB, not ground (p.21), which is easy to draw wrong. Keep ILIM node capacitance under 5 pF (p.22).
8. **SNS fault level overdrives a 3.3 V ADC with TI's 1 kOhm.** ISNSFH is 4 / 4.5 / 5.3 mA (p.8), so 1 kOhm gives 4.0 to 5.3 V. TI warns a clamp is needed in that case (p.36). **[calc]** Use RSNS of 622 Ohm or less (560 Ohm gives 2.97 V worst case, and 0.78 V at 7 A). The MCU's ADC pin limit must be checked in the RP2350 datasheet.
9. **Reverse battery turns the switch ON by itself.** With negative VBB the FET enables regardless of EN (p.24), so a reversed main pack would be connected straight through to the B ports and to the boost input unless something upstream blocks it. Limit is -18 V for 3 minutes (p.6). Without a series blocking device the datasheet requires the GND network (BAS21 plus 4.7 kOhm) to keep reverse ground current under 50 mA (p.6, p.24, p.36). If the network is fitted, EN needs VOH > 2.0 V + VF (p.36), and VF is not in this datasheet, so the 3.3 V margin must be checked against the BAS21 datasheet. Decide where reverse-polarity blocking sits relative to B4 and B12 before choosing.
10. **A reversed B pack on a port is not covered.** That puts VOUT below GND with VBB positive. The datasheet has no VOUT pin rating at all (p.6) and discusses negative VOUT only for inductive turn-off (p.23). Do not assume the part survives it.
11. **The off-state diagnostic pulls an open port up.** With EN low and DIA_EN high an internal 1 MOhm pull-up is switched from VBB to VOUT (p.28, p.29), so an empty port is no longer at 0 V and reads as "open load" (SNS at fault level) whenever VOUT is above VOL of 2 to 4 V (p.8). Current is tiny (about 15 uA at 14.6 V **[calc]**), but the port ADC divider must be sized knowing this, and DIA_EN should stay low on empty ports.
12. **A fault is hidden when SEL1 is high.** With SEL1 high SNS shows temperature even during a fault (Table 8-2, p.32). Firmware must return SEL1 low to see faults. With LATCH low or floating the part retries a short every 1 to 3 ms indefinitely (p.9, p.27). Drive LATCH high in normal use.
13. **Thermal numbers assume a JEDEC 4-layer board, and the pad is VBAT.** 32.6 C/W is "depending on PCB" (p.7, p.39). The exposed pad is VBB (p.4), so it cannot dump heat into our solid GND plane. It needs its own VBAT copper area and vias. The 79 C margin at 7 A (section 10) is large enough to absorb a much worse board, but the copper must exist.
14. **Thermal swing shutdown has no number.** TREL is named (p.21) but has no value in the electrical tables, so the temperature-swing trip during inrush or a short cannot be predicted from this datasheet.
15. **RON maximum is only given at 150 C.** 8 mOhm at 25 C is typical only (p.7). All dissipation numbers here use the 16 mOhm hot limit, which is conservative.
16. **Application text is not guaranteed.** The inverse-current statements (p.36, p.37) sit in section 9, which TI says is not part of the component specification (p.35). They are still the only statement on VOUT above VBB, and they say it does not block.
17. **Checked and fine:** bus 9.2 to 14.6 V is inside the 6 to 18 V nominal range (p.6). UVLO is 3 V max (p.7). 14.6 V is 41 % of the 36 V rating (p.6). 7 A is 64 % of ILNOM 11 A (p.7). Junction 70.6 C at 7 A and 45 C ambient. EN defaults OFF through a 0.5 to 2 MOhm internal pulldown (p.9). VIH 2.0 V suits 3.3 V logic with no GND diode (p.9). Operating temperature -40 to 125 C (p.46). Off-state current 0.5 uA max at 85 C (p.7). Short-circuit protection is specified up to VBB = 18 V (p.8).

## 12. NOT FOUND
- Any statement that the part blocks current from VOUT to VBB. The opposite is stated (p.37).
- Body diode forward voltage, body diode continuous or pulse current rating.
- Behaviour of the current limit and of the SNS output with reverse (VOUT to VBB) current through an enabled switch, beyond "does not detect inverse current" (p.37).
- Absolute maximum or recommended ratings for the VOUT pin (VOUT above VBB, VOUT below GND) and for the ILIM pin.
- Behaviour with VBB at 0 V or unpowered while VOUT is held up by another battery, other than the body-diode statement.
- TREL value (relative thermal shutdown threshold).
- Maximum load capacitance, inrush or capacitive-charging behaviour for versions A/B, and any current-limit behaviour during capacitor charging. Only an external application note is referenced (p.24, p.44).
- Inductive energy limits at inductances other than 5 mH.
- Min and max for the default current limit with ILIM open or grounded (only 42 A / 104 A typical, p.8).
- Maximum RON at 25 C, and RON at intermediate temperatures as a guaranteed number (only Figure 6-5 typical curves, p.12).
- Quiescent current with EN high and DIA_EN low as a specified line.
- Standby and leakage current with VOUT held at battery voltage (all standby specs are at VOUT = 0 V, p.7).
- Min and max for KSNS (only 5000 typ, with accuracy given as percentages, p.7, p.8). SNS output voltage headroom or saturation level.
- Whether toggling EN clears a latched fault. The state diagram shows only one exit from FAULT: no fault, LATCH low and tRETRY expired (p.34).
- Forward voltage of DGND (BAS21) and a value for CGND.
- A SEL2 pin or a second diagnostic select. The part has only SEL1 (p.4).
- Any I2C interface (section 7).
- Board copper area versus RthetaJA curve, and an RthetaJA for a board other than JEDEC 4-layer.
- LCSC part number or stock (not a datasheet item).
- PDF page 50 is a generic package picture with no data (rendered and checked). The text file has no page 50 marker for that reason.
