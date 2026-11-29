# TPS2HB16-Q1 (Texas Instruments) : block B13, dual high-side switch for the two spare switched 12 V outputs

Source: `refs/datasheets/tps2hb16-q1.pdf`, document SLVSDV7C, February 2018, revised February 2020 (p.1). Package addendum dated 6-Feb-2026 (p.50). (text: `refs/datasheets/txt/tps2hb16-q1.txt`)
Every fact below carries its datasheet page as (p.N). Nothing here is from memory.
Lines marked **[calc]** are my arithmetic on datasheet numbers; the inputs are cited, the result is not a datasheet statement.
Pages rendered and read as images to check tables and figures: 4, 13, 19, 24, 28, 35, 54.

## 0. Device versions and which one to buy

Table 1 (p.3) lists three versions. All three are the same 16-pin HTSSOP (p.4, p.50).

| Version | Orderable (p.50) | Current limit | Range / typ value | Overcurrent behaviour (p.3) | Other differences |
|---|---|---|---|---|---|
| A | TPS2HB16AQPWPRQ1 | Resistor programmable (p.3) | 4.1 A to 22 A (p.3). KCL = 102 A·kΩ (p.8) | Disable switch immediately | ILIM1 on pin 5, ILIM2 on pin 12 (p.4). Temperature sense on SNS (p.8). NO current-limit foldback (p.22) |
| B | TPS2HB16BQPWPRQ1 | Resistor programmable (p.3) | 10.3 A to 48.5 A (p.3). KCL = 258 A·kΩ (p.8) | Disable switch immediately | Same pins as A (p.4). Foldback: after 7 consecutive fault shutdowns the limit halves (p.22) |
| F | TPS2HB16FQPWPRQ1 | Internally set (p.3) | 60 A (p.3); 51.65 / 60 / 76.32 A at TJ -40 to 60 °C, 42.16 / 48.00 / 57.60 A at 150 °C (p.8) | Disable switch immediately | No ILIM pins. Pin 5 = FLT1, pin 12 = FLT2, open-drain fault outputs (p.4). SEL1 has no function, tie to device ground through 10 kΩ (p.4). No temperature sense (p.30). Has foldback (p.22) |

There is no version letter that selects "latch" versus "auto-retry". On every version that choice is made by the LATCH pin (pin 3) (p.4, p.21). There is no version that regulates (holds) current at the limit: all three switch the channel off when the threshold is reached (p.3, p.21).

**Recommendation: version A, TPS2HB16AQPWPRQ1.** Reasons:
1. It has the lowest limit range. Its lowest setting (RILIM = 25 kΩ) is 2.66 / 4.1 / 5.46 A min/typ/max (p.8). Version B cannot go below 8.1 / 10.3 / 13.7 A (p.8), and F is fixed near 60 A (p.8). The outputs leave the board on a Micro-Fit 3.0 2-pin and small-gauge wire, so the lowest fault current wins.
2. If RILIM goes open, is shorted to GND or is out of range, A defaults to 29.1 A typ; B defaults to 67.5 A typ (p.8).
3. A keeps the temperature read-out on SNS (p.8, p.31), which F does not have (p.30).
4. TI's own design example for a low-current resistive load uses version A (p.42).

Pin table below is for version A/B.

## 1. Package and ordering

- Package: HTSSOP (16), TI code PWP, body 5.00 mm × 4.40 mm nominal (p.1). Outline drawing PWP0016M, "PowerPAD TSSOP, 1.2 mm max height" (p.55).
- Body length 4.9 to 5.1 mm, body width 4.3 to 4.5 mm, overall width across leads 6.2 to 6.6 mm, pitch 0.65 mm (14X 0.65), lead width 0.19 to 0.30 mm, height 1.2 mm max (p.55).
- Exposed thermal pad: YES, on the bottom, numbered pad 17 in the drawing; size 2.20 to 2.78 mm × 2.48 to 3.37 mm (p.55). **The exposed pad is VBB (the supply), not ground** (p.4).
- Example land pattern: 16 pads 1.5 mm × 0.45 mm on 0.65 mm pitch, 5.8 mm between pad-row centres, centre pad 2.78 mm × 3.37 mm (solder-mask-defined, metal may be extended to 3.4 mm × 5 mm), thermal vias Ø0.2 mm on 1.2 mm grid (p.56). Stencil opening for the pad 2.78 × 3.37 mm at 0.125 mm stencil (p.57). Vias under paste should be filled, plugged or tented (p.56).
- Orderable part numbers, all Active, reel of 3000, lead finish NiPdAu, MSL 3 / 260 °C / 168 h, "RoHS Exempt", operating temp -40 to 125 °C (p.50):
  - TPS2HB16AQPWPRQ1, marking 2HB16AQ (p.50)
  - TPS2HB16BQPWPRQ1, marking 2HB16BQ (p.50)
  - TPS2HB16FQPWPRQ1, marking 2HB16FQ (p.50)
- AEC-Q100 grade 1, TA = -40 to 125 °C (p.1).
- Part number decoding: TPS / 2 = number of channels / H = 12 V high-side switch / B = generation / 16 = RON in mΩ / X = version / Q = AEC temp grade / PWPR = packaging / Q1 (p.19).

## 2. Pin table (every pin, no gaps), version A/B

Pin numbers from the Pin Functions table on p.4, checked against the rendered package drawing on p.4.

| Pin | Name | Type | Datasheet function (short, p.N) | Datasheet requirement (cap / resistor / pull / "do not float" / NC rule) | Planned connection on Dome A |
|---|---|---|---|---|---|
| 1 | GND | - | Device ground (p.4) | Either straight to module ground, or through the ground protection network DGND (BAS21) in parallel with RGND (4.7 kΩ typ) (p.35, p.36). Abs max reverse ground current -50 mA when VBB < 0 (p.6). CVBB 4.7 nF goes from VBB to this pin (p.36) | Board GND. Whether through DGND ∥ RGND or direct is an open decision, see CONCERNS 9 |
| 2 | SNS | O | Sense output: one analog current output, multiplexed for CH1 current, CH2 current, temperature and fault level (p.4, p.31) | RSNS (1 kΩ typ) from SNS to microcontroller ground; RPROT (15 kΩ typ) in series to the ADC; CSNS 100 pF to 10 nF at the ADC (p.35, p.36). If unused: ground through 1 kΩ (p.5). Abs max -1 to 18 V, recommended -1 to 7 V (p.6) | RSNS to MCU ground, then RPROT + CSNS to one RP2350A ADC pin. RSNS value and clamp: see section 8 and CONCERNS 4 |
| 3 | LATCH | I | Sets fault handling: latched or auto-retry (p.4) | Internal pull-down 0.5 / 1 / 2 MΩ (p.9). If unused: float or ground through RPROT, and the device then auto-retries (p.5). Series RPROT 15 kΩ to the MCU (p.35) | MCU GPIO through RPROT. See CONCERNS 5 |
| 4 | EN1 | I | Channel 1 control input, active high (p.4) | Internal pull-down 0.5 / 1 / 2 MΩ (p.9). Series RPROT 15 kΩ to the MCU (p.35). Abs max -1 to 7 V, recommended -1 to 5.5 V (p.6) | MCU GPIO through RPROT, plus an external pull-down to board GND (SPEC 1.5) |
| 5 | ILIM1 | O | "Connect pull-up resistor to VBB to set current-limit threshold on CH1" (p.4) | RILIM 5 kΩ to 25 kΩ **from ILIM1 to VBB**, not to ground (p.22, p.35, p.36). Less than 5 pF to GND on this pin, resistor close to the pin with short traces (p.22). Floating, grounded or out of range gives the internal default limit (p.5, p.22) | RILIM1 to the VBB pad copper, placed against the pin |
| 6 | VOUT1 | O | Channel 1 output (p.4) | COUT 220 nF from output to module ground (p.35, p.36) | Spare output 1 Micro-Fit pin +, pins 6, 7, 8 tied together |
| 7 | VOUT1 | O | Channel 1 output (p.4) | as pin 6 | as pin 6 |
| 8 | VOUT1 | O | Channel 1 output (p.4) | as pin 6 | as pin 6 |
| 9 | VOUT2 | O | Channel 2 output (p.4) | COUT 220 nF from output to module ground (p.35, p.36) | Spare output 2 Micro-Fit pin +, pins 9, 10, 11 tied together |
| 10 | VOUT2 | O | Channel 2 output (p.4) | as pin 9 | as pin 9 |
| 11 | VOUT2 | O | Channel 2 output (p.4) | as pin 9 | as pin 9 |
| 12 | ILIM2 | O | "Connect pull-up resistor to VBB to set current-limit threshold on CH2" (p.4) | Same as ILIM1: RILIM 5 to 25 kΩ to VBB, under 5 pF to GND (p.22, p.36) | RILIM2 to the VBB pad copper, placed against the pin |
| 13 | EN2 | I | Channel 2 control input, active high (p.4) | Internal pull-down 0.5 / 1 / 2 MΩ (p.9). Series RPROT (p.35) | MCU GPIO through RPROT, plus external pull-down |
| 14 | SEL1 | I | Diagnostics select 1 (p.4). SEL1 selects the TJ sensing feature (p.5) | Internal pull-down 0.5 / 1 / 2 MΩ (p.9). If unused: float or ground through RPROT; then only CH1/CH2 current sense and open-load detection are available (p.5) | MCU GPIO through RPROT if the temperature read-out is wanted, else to GND through RPROT |
| 15 | SEL2 | I | Diagnostics select 2 (p.4). SEL2 = 0 reads CH1, SEL2 = 1 reads CH2 (p.31) | Internal pull-down 0.5 / 1 / 2 MΩ (p.9). If unused: ground through RPROT, and CH2 sensing is then not available (p.5). SEL2 must have a path to module ground for the reverse-battery automatic switch-on to work (p.23) | MCU GPIO through RPROT (needed to read both channels) |
| 16 | DIA_EN | I | Diagnostic enable, active high (p.4) | Internal pull-down 0.5 / 1 / 2 MΩ (p.9). If unused: float or ground through RPROT; then analog sense, open-load and short-to-battery diagnostics are not available (p.5) | MCU GPIO through RPROT. Must be LOW whenever the board is idle, see CONCERNS 7 |
| Exposed pad (17) | VBB | I | Power supply input (p.4) | Connect to a large copper pour; VBB plane on an inner or bottom layer joined by vias (p.48). CVBB: 4.7 nF to device GND plus 220 nF to module GND (p.36). 1 µF needed to pass ISO 7637 pulse 2a level III (p.37) | Battery bus (9.2 to 14.6 V), downstream of the B6 load disconnect. The pad is the ONLY supply connection: there is no VBB pin on the leads |

Coverage: pins 1 to 16 plus the exposed pad, 17 of 17. The datasheet lists no NC pins (p.4).

## 3. Absolute maximum ratings (p.6)

| Parameter | Min | Max | Unit |
|---|---|---|---|
| Maximum continuous supply voltage, VBB | | 36 | V |
| Load dump voltage, VLD (ISO16750-2:2010(E)) | | 40 | V |
| Reverse battery voltage, VRev, t ≤ 3 minutes | -18 | | V |
| Enable pin voltage, VEN1 and VEN2 | -1 | 7 | V |
| LATCH pin voltage | -1 | 7 | V |
| Diagnostic enable pin voltage, VDIA_EN | -1 | 7 | V |
| Sense pin voltage, VSNS | -1 | 18 | V |
| Select pin voltage, VSEL1 and VSEL2 | -1 | 7 | V |
| Reverse ground current, IGND, with VBB < 0 V | | -50 | mA |
| Energy dissipation during turn-off, ETOFF, single pulse, one channel, LOUT = 5 mH, TJ,start = 125 °C | | 50 | mJ |
| Energy dissipation during turn-off, ETOFF, repetitive pulse, one channel, LOUT = 5 mH, TJ,start = 125 °C | | 13 | mJ |
| Maximum junction temperature, TJ | | 150 | °C |
| Storage temperature | -65 | 150 | °C |

ESD (p.6): HBM ±2000 V on all pins except VBB and VOUTx; HBM ±4000 V on VBB and VOUTx; CDM ±750 V on all pins.

## 4. Recommended operating conditions (p.6)

| Parameter | Min | Max | Unit |
|---|---|---|---|
| VBB nominal supply voltage (all parametric specs apply, p.47) | 6 | 18 | V |
| VBB extended supply voltage (device functions, some parametric values might not apply) | 3 | 28 | V |
| VEN1, VEN2 | -1 | 5.5 | V |
| VLATCH | -1 | 5.5 | V |
| VDIA_EN | -1 | 5.5 | V |
| VSEL1, VSEL2 | -1 | 5.5 | V |
| VSNS | -1 | 7 | V |
| TA | -40 | 125 | °C |

All voltages are measured with respect to device GND (p.6).
Operating ranges (p.46, p.47): 3 to 6 V functional, some parametrics may not apply, fully short-circuit protected up to 125 °C; 6 to 18 V nominal, all parametrics apply, fully short-circuit protected up to 125 °C; 18 to 40 V transients such as jump start and load dump, functional but some parametrics may not apply.

## 5. Key electrical values we design with

Table conditions: VBB = 6 to 18 V, TJ = -40 to 150 °C unless noted (p.7).

### 5.1 Supply, UVLO, idle currents

| Parameter | Conditions | Min | Typ | Max | Unit | Page |
|---|---|---|---|---|---|---|
| VUVLOF, undervoltage lockout falling | w.r.t. device GND | 2.0 | | 3 | V | p.7 |
| VUVLOR, undervoltage lockout rising | w.r.t. device GND | 2.2 | | 3 | V | p.7 |
| ISB, standby current, whole device including both FET channels | VBB = 13.5 V, TJ = 25 °C, VENx = VDIA_EN = 0 V, VOUT = 0 V | | | 0.5 | µA | p.7 |
| ISB | same, TJ = 125 °C | | | 4 | µA | p.7 |
| IOUT(standby), output leakage per channel | VBB = 13.5 V, TJ = 25 °C, VENx = VDIA_EN = 0 V, VOUT = 0 V | | 0.01 | 0.5 | µA | p.7 |
| IOUT(standby) | same, TJ = 125 °C | | | 1.5 | µA | p.7 |
| IDIA, current in diagnostic mode | VBB = 13.5 V, ISNS = 0 mA, VENx = 0 V, VDIA_EN = 5 V, VOUT = 0 V | | 3 | 6 | mA | p.7 |
| IQ, quiescent current | VBB = 13.5 V, VENx = VDIA_EN = 5 V, IOUTx = 0 A | | 3 | 6 | mA | p.7 |
| tSTBY, standby mode delay | VENx = VDIA_EN = 0 V to standby | 12 | 17 | 22 | ms | p.7 |
| ISNSleak, SNS leakage | VDIA_EN = 0 V | | | 1 | µA | p.8 |
| VDSCLAMP, VDS clamp voltage | | 40 | | 46 | V | p.7 |
| VBBCLAMP, VBB clamp voltage | | 58 | | 76 | V | p.7 |

- UVLO behaviour: when VBB falls to VUVLOF the output stage shuts down; when it rises to VUVLOR the device turns back on (p.22). At 9.2 V the part is 6.2 V above the worst-case UVLO of 3 V **[calc]** and inside the 6 to 18 V range where every parametric spec applies (p.47).
- If VBB ramps from 0 V slower than 1 V/ms, EN has to be held low until VBB is above UVLO; "for best operation, ensure that VBB has risen above UVLO before setting the VEN pin to high" (p.22).
- Standby is entered only when EN1, EN2 AND DIA_EN are all low, after tSTBY (p.33, p.34). Diagnostics are not available in standby (p.33).
- Figure 6 (p.13, typical curves): ISB stays below about 0.5 µA up to about 100 °C and rises steeply above 120 °C. Figure 7 (p.13): output leakage, both channels, is near 0 up to about 60 °C and about 0.05 µA at 80 °C.
- Figure 8 (p.13, typical): IQ about 4.2 to 5.0 mA from -40 to 150 °C with one or both channels on and DIA_EN high.

### 5.2 On-resistance and continuous current

| Parameter | Conditions | Min | Typ | Max | Unit | Page |
|---|---|---|---|---|---|---|
| RON (FET plus package) | TJ = 25 °C, 6 V ≤ VBB ≤ 28 V, IOUT1 = IOUT2 > 1 A | | 16 | | mΩ | p.7 |
| RON | TJ = 150 °C, 6 V ≤ VBB ≤ 28 V | | | 40 | mΩ | p.7 |
| RON | TJ = 25 °C, 3 V ≤ VBB ≤ 6 V | | | 30 | mΩ | p.7 |
| RON(REV), reverse polarity | TJ = 25 °C, -18 V ≤ VBB ≤ -8 V | | 16 | | mΩ | p.7 |
| RON(REV) | TJ = 105 °C, -18 V ≤ VBB ≤ -8 V | | | 40 | mΩ | p.7 |
| ILNOM, continuous load current per channel | Two channels enabled, TAMB = 70 °C | | 5 | | A | p.7 |
| ILNOM | One channel enabled, TAMB = 70 °C | | 7 | | A | p.7 |

RON is per channel. There is no max RON given at 25 °C, only the 16 mΩ typ (p.7). Figure 9 (p.14, typical): RON rises from about 13 mΩ at -40 °C to about 27 mΩ at 140 °C. Figure 10 (p.14): RON is flat with VBB above about 6 V.

### 5.3 Current limit (version A and the others)

| Parameter | Conditions | Min | Typ | Max | Unit | Page |
|---|---|---|---|---|---|---|
| ICL, version A | RILIM = GND, open, or out of range | | 29.1 | | A | p.8 |
| ICL, version A | RILIM = 5 kΩ | 17.4 | 22 | 29.3 | A | p.8 |
| ICL, version A | RILIM = 25 kΩ | 2.66 | 4.1 | 5.46 | A | p.8 |
| ICL, version B | RILIM = GND, open, or out of range | | 67.5 | | A | p.8 |
| ICL, version B | RILIM = 5 kΩ | 38 | 48.5 | 65 | A | p.8 |
| ICL, version B | RILIM = 25 kΩ | 8.1 | 10.3 | 13.7 | A | p.8 |
| ICL, version F | TJ = -40 to 60 °C | 51.65 | 60 | 76.32 | A | p.8 |
| ICL, version F | TJ = 150 °C | 42.16 | 48.00 | 57.60 | A | p.8 |
| KCL, version A | | | 102 | | A·kΩ | p.8 |
| KCL, version B | | | 258 | | A·kΩ | p.8 |

- Equation 1: ICL = KCL / RILIM, RILIM in kΩ (p.22). Rearranged, RILIM = KCL / ICL (p.43). TI's example: 102 / 6 A = 17 kΩ for version A (p.43).
- RILIM range is 5 kΩ to 25 kΩ, and the resistor goes **from ILIMx to VBB** (p.22).
- One ILIM pin per channel: ILIM1 (pin 5) sets CH1, ILIM2 (pin 12) sets CH2 (p.4). They are not shared, so the two outputs can have different limits.
- "An RILIM resistor is required; however, in the fault case where the pin is floating, grounded, or outside of this range the current limit will default to an internal level" (p.22). For version A that level is 29.1 A typ (p.8). The unused-pin table also allows ILIM1/ILIM2 to float, giving the default internal threshold (p.5).
- Capacitance on ILIM can push ILIM out of range during a short circuit; keep under 5 pF to GND, resistor near the device, short traces (p.22).
- This is a trip, not a regulator: "When IOUT reaches the current limit threshold, ICL, the channel will switch off immediately" (p.21). The measured peak can exceed ICL because of the deglitch filter and turn-off time; the deglitch filter is 3 µs (p.21). ICL varies with slew rate, and a fast current rise in a powered-on short can go above the specified value (p.21).
- The ICL numbers are specified for the part being enabled into a short with 5 µH on input and output, input resistance under 10 mΩ, output impedance under 100 mΩ (p.21).
- Foldback (B and F only): after seven consecutive fault shutdowns the limit is halved, and it reverts when the device goes to standby or the switch turns on and off without a fault. Version A has no foldback (p.22).
- TI recommends a lower limit wherever possible: smaller traces and connectors, less supply disturbance, better load protection (p.22).

### 5.4 Logic inputs (EN1, EN2, DIA_EN, SEL1, SEL2, LATCH)

The same numbers apply to all six inputs, each listed separately on p.9. Conditions: VBB = 3 to 28 V (p.9).

| Parameter | Conditions | Min | Typ | Max | Unit | Page |
|---|---|---|---|---|---|---|
| VIL, input low | No GND network diode | | | 0.8 | V | p.9 |
| VIH, input high | No GND network diode | 2.0 | | | V | p.9 |
| VIHYS, hysteresis | | | 350 | | mV | p.9 |
| Internal pull-down resistor (RENx, RDIA_EN, RSELx, RLATCH) | | 0.5 | 1 | 2 | MΩ | p.9 |
| IIL, input current low | V = 0.8 V | | 0.8 | | µA | p.9 |
| IIH, input current high | V = 5 V | | 5 | | µA | p.9 |

- Typical thresholds measured with a 3.3 V swing: VIL about 1.45 to 1.6 V and VIH about 1.75 to 1.85 V over temperature (Figures 21 and 22, p.16). These are typical curves, not limits.
- With the ground network diode fitted, the MCU output high must satisfy VOH > VIH + VF, where VF is the forward voltage of DGND; without it, VOH > VIH (p.36). With a 3.3 V MCU and VIH = 2.0 V the room left for VF is 1.3 V **[calc]**.

### 5.5 SNS output

| Parameter | Conditions | Min | Typ | Max | Unit | Page |
|---|---|---|---|---|---|---|
| KSNS = IOUTx / ISNS | IOUTx = 1 A | | 3000 | | | p.7 |
| ISNSI at IOUT = 6 A | VEN = VDIA_EN = 5 V, VSEL1 = 0 V | -5 % | 2.000 mA | +5.3 % | | p.8 |
| ISNSI at IOUT = 3 A | same | -5 % | 1.000 mA | +5.3 % | | p.8 |
| ISNSI at IOUT = 1 A | same | -5 % | 0.333 mA | +5.3 % | | p.8 |
| ISNSI at IOUT = 300 mA | same | -6 % | 0.1 mA | +6.3 % | | p.8 |
| ISNSI at IOUT = 100 mA | same | -9 % | 0.0322 mA | +9.6 % | | p.8 |
| ISNSI at IOUT = 50 mA | same | -19.5 % | 0.0154 mA | +18.7 % | | p.8 |
| ISNSI at IOUT = 20 mA | same | -59.3 % | 0.0054 mA | +53.1 % | | p.8 |
| ISNST, temperature sense current, TJ = -40 °C | VDIA_EN = 5 V, VSEL1 = 5 V, VSEL2 = 0 V, version A/B | 0.00 | 0.12 | 0.29 | mA | p.8 |
| ISNST, TJ = 25 °C | same | 0.68 | 0.85 | 1.02 | mA | p.8 |
| ISNST, TJ = 85 °C | same | 1.25 | 1.52 | 1.79 | mA | p.8 |
| ISNST, TJ = 125 °C | same | 1.61 | 1.96 | 2.31 | mA | p.8 |
| ISNST, TJ = 150 °C | same | 1.80 | 2.25 | 2.70 | mA | p.8 |
| dISNST/dT | | | 0.011 | | mA/°C | p.8 |
| ISNSFH, fault high level | VDIA_EN = 5 V, VSEL1 = 0 V | 4 | 4.5 | 5.3 | mA | p.8 |
| VOL, open-load detection voltage | VENx = 0 V, VDIA_EN = 5 V | 2 | 3 | 4 | V | p.8 |
| tOL1, OL/short-to-battery indication time from ENx falling | IOUT = 0, VOUTx = 4 V | 300 | 500 | 700 | µs | p.8 |
| tOL2, indication time from DIA_EN rising | | | | 50 | µs | p.8 |
| tOL3, indication time from VOUT rising | | | | 50 | µs | p.8 |

Transfer functions (Table 3, p.29): load current ISNSI = IOUT / KSNS (3000). Device temperature ISNST = (TJ - 25 °C) × dISNST/dT + 0.85 (mA).

**There is ONE SNS pin (pin 2) for both channels** (p.4). Version A/B mux, Table 4 (p.31):

| DIA_EN | SEL1 | SEL2 | Fault detect | SNS output |
|---|---|---|---|---|
| 0 | X | X | X | High-Z |
| 1 | 0 | 0 | 0 | CH1 current |
| 1 | 0 | 1 | 0 | CH2 current |
| 1 | 1 | 0 | 0 | Device temperature |
| 1 | 1 | 1 | 0 | N/A |
| 1 | 0 | 0 | 1 | ISNSFH |
| 1 | 0 | 1 | 1 | ISNSFH |
| 1 | 1 | 0 | 1 | Device temperature |
| 1 | 1 | 1 | 1 | N/A |

"Fault detect" covers (a) switch shut down and waiting for retry, and (b) open-load and short-to-battery (p.31).

What SNS reports, in full:
- Load current of the selected channel (p.29).
- Device temperature: the hotter of the two channels (p.30).
- Fault level ISNSFH for thermal shutdown or current-limit shutdown (p.30).
- Fault level ISNSFH for open-load or output-shorted-to-battery, **only while the switch is off and DIA_EN is high** (p.28, p.30). VOUT above VOL gives the fault level; VOUT below VOL gives no indication (p.28).
- SNS shows a fault only when the SEL pins are selecting that channel (p.30). With SEL1 = 1 (temperature) a fault is NOT shown; the pin keeps reporting temperature (Table 4, p.31).
- Open-load and short-to-battery are not flagged while the switch is on; they show up only as a load current lower than expected. So a fault level on an enabled channel means overcurrent or overtemperature (p.27, p.30).
- After a retry, the fault level stays until VOUT has risen to VBB - 1.8 V; with a short to ground it stays indefinitely (p.26).
- The fault indication is reset on the falling edge of DIA_EN or the rising edge of EN (p.28).

Off-state detection uses an internal 1 MΩ pull-up from VBB to VOUT in series with an internal MOSFET switch; it is active only with DIA_EN high and EN low (p.28).

SNS timing (p.9, p.10), all max values with RSNS = 1 kΩ: settle from DIA_EN rising with EN already high 40 µs; from EN and DIA_EN rising together 165 µs; from EN rising with DIA_EN high 165 µs; from DIA_EN falling 20 µs; load-step settle 20 µs; temperature settle 40 µs (EN high) or 70 µs (EN low); mux CH1 to CH2 20 µs; temperature to current or current to temperature 60 µs.

### 5.6 Fault and thermal protection

| Parameter | Conditions | Min | Typ | Max | Unit | Page |
|---|---|---|---|---|---|---|
| TABS, thermal shutdown | | 150 | | | °C | p.9 |
| TREL, relative thermal shutdown (FET minus controller) | | | 50 | | °C | p.9 |
| THYS, thermal shutdown hysteresis | | | 28 | | °C | p.9 |
| tFAULT, shutdown to ISNS at ISNSFH | VDIA_EN = 5 V | | | 50 | µs | p.9 |
| tRETRY, fault shutdown to re-enable | thermal shutdown or current limit | 1 | 2 | 3 | ms | p.9 |

- Two protections switch a channel off: thermal shutdown and current limit (p.21).
- Thermal shutdown trips when TJ,FET > TABS or when (TJ,FET - TJ,controller) > TREL. Each FET has its own sensor and the channels trip independently (p.21). A TABS trip clears when the FET cools by THYS; a TREL trip clears after tRETRY (p.21).
- The switch is released and the fault indication reset when ALL of these hold: LATCH pin low, tRETRY expired, all faults cleared (p.21). Then the switch follows ENx: back on if ENx is high, off if low (p.33).
- LATCH high: the switch stays latched off until LATCH goes low (Figure 38, p.24, p.25). LATCH low or floating: auto-retry after tRETRY (Figure 39, p.25, p.26; p.5).
- LATCH is one pin for both channels (p.4). One MCU output can drive the LATCH of several high-side switches (p.5).
- CH1 and CH2 operate independently; a fault on one does not affect the other (p.21, p.34).
- Thermal shutdown is not available during a reverse battery event (p.23).
- AEC-Q100-012 short-circuit reliability results are given only for version F (100 k cycles, 100 hours, 30 units, 0 fails) (p.37, p.38).

### 5.7 Switching (VBB = 13.5 V, RL ≤ 4 Ω) (p.10)

| Parameter | Min | Typ | Max | Unit |
|---|---|---|---|---|
| tDR, turn-on delay | 20 | 60 | 100 | µs |
| tDF, turn-off delay | 20 | 60 | 100 | µs |
| SRR, VOUT rising slew rate | 0.1 | 0.4 | 0.7 | V/µs |
| SRF, VOUT falling slew rate | 0.1 | 0.4 | 0.7 | V/µs |
| tON, turn-on time | 39 | 87 | 145 | µs |
| tOFF, turn-off time | 39 | 87 | 147 | µs |
| EON, EOFF switching energy | | 0.4 | | mJ |

## 6. Default state at power-up / with enable low or floating

- EN1 and EN2 are active high (p.4), each with an internal pull-down of 0.5 MΩ min, 1 MΩ typ, 2 MΩ max to device ground (p.9). A floating EN pin is therefore pulled low and the channel is OFF. The datasheet gives the resistor value; it does not print a sentence saying "floating EN = off".
- DIA_EN, SEL1, SEL2 and LATCH have the same 0.5 / 1 / 2 MΩ pull-downs (p.9). With a blank MCU and all six pins floating, the device goes to STANDBY after tSTBY (12 / 17 / 22 ms) (p.7, p.33, p.34): both outputs off, SNS High-Z (p.31), supply current 0.5 µA max at 25 °C (p.7).
- LATCH floating = auto-retry (p.5).
- Below UVLO the output stage is shut down (p.22). State diagram: VBB < UVLO from any state goes to OFF (p.34).
- Loss of ground: both switches are disabled; they stay disabled if already off; normal operation resumes when ground returns (p.37).
- **Exception to "default off": reverse battery.** With VBB negative the switch is turned ON automatically regardless of EN1/EN2, to keep power out of the body diode (p.23). See section 8.4.
- **Second exception: an output held above VBB.** With the switch off, current can flow from VOUT to VBB through the FET body diode (p.37). The output being "off" does not isolate the connector from the bus in that direction.

## 7. I2C (if any)

None. The part has no serial interface. Control is six logic inputs and one analog output (p.4).

## 8. Reference schematic and design procedure

### 8.1 Typical application figure and TI's component values

Figure 46 "System Diagram" (p.35) is the full schematic, drawn for version A. Read from the rendered page:
- VBB: CVBB capacitors from VBB to module GND and to device GND (p.35).
- GND pin: RGND in parallel with DGND to module ground (p.35).
- VOUT1 and VOUT2: each to its load, each with COUT to module ground (p.35).
- DIA_EN, SEL1, SEL2, EN1, EN2, LATCH: each through its own series RPROT to the microcontroller (p.35).
- ILIM1 and ILIM2: each through its own RILIM up to VBB (p.35).
- SNS: RSNS to ground at the pin, then series RPROT to the ADC, with CSNS at the ADC (p.35).

Table 6, recommended external components (p.35, p.36):

| Component | Typical value | Purpose |
|---|---|---|
| RPROT | 15 kΩ | Protect the microcontroller and device I/O pins |
| RSNS | 1 kΩ | Translate the sense current into sense voltage |
| CSNS | 100 pF to 10 nF | Low-pass filter for the ADC input |
| RGND | 4.7 kΩ | Stabilize GND potential during turn-off of inductive load |
| DGND | BAS21 diode | Protect the device during reverse battery |
| RILIM | 5 kΩ to 25 kΩ | Set the current limit threshold |
| CVBB | 4.7 nF to device GND | Filters voltage transients (ESD, ISO7637-2) and improves emissions |
| CVBB | 220 nF to module GND | Stabilize the input supply and filter low-frequency noise |
| COUT | 220 nF | Filters voltage transients (ESD, ISO7637-2) |

Also: 1 µF on CVBB is required to pass ISO 7637-2 pulse 2a at level III (p.37). Bulk capacitance on the supply is recommended so VBB stays above 3 V during an output short to ground (p.22).

### 8.2 Current limit resistor

RILIM = KCL / ICL, in kΩ, version A KCL = 102 A·kΩ (p.43, p.8).

**[calc]** Typical trip current for version A:

| RILIM | ICL typ = 102 / RILIM | Datasheet min / max |
|---|---|---|
| 25 kΩ (top of range) | 4.08 A | 2.66 / 5.46 A (p.8) |
| 24.3 kΩ | 4.20 A | not given |
| 20 kΩ | 5.10 A | not given |
| 17 kΩ (TI example, p.43) | 6.0 A | not given |
| 10 kΩ | 10.2 A | not given |
| 5 kΩ (bottom of range) | 20.4 A (table says 22 A typ) | 17.4 / 29.3 A (p.8) |

The datasheet gives min and max only at the two ends. At 25 kΩ the spread is -35 % / +33 % of typ; at 5 kΩ it is -21 % / +33 % **[calc from p.8]**. The 5 kΩ typ of 22 A in the table does not equal 102 / 5 = 20.4 A, so the equation is approximate.

### 8.3 RSNS and ADC protection

TI's method (p.43, p.44): pick RSNS so the largest load current to be diagnosed puts VSNS at about 95 % of ADC full scale, treat anything above 95 % as a fault, and check that the smallest current to be diagnosed is above 1 LSB. TI's example is a 5 V, 10-bit ADC, 60 mA to 12 A, RSNS = 1.2 kΩ (p.43, p.44).

RSNS must be terminated to the microcontroller ground, not the device ground, so the ADC reads correctly even when the ground network offsets device ground (p.36).

"The SNS pin voltage can exceed the ADC input pin maximum voltage if the fault or saturation current causes a high enough voltage drop across the sense resistor. If that can occur in the design ... then an appropriate external clamp has to be designed" (p.36).

**[calc]** for a 3.3 V ADC:

| RSNS | V at fault level (4 / 4.5 / 5.3 mA, p.8) | V at 3 A (1.000 mA, p.8) | V at 1 A (0.333 mA) | V at 100 mA (0.0322 mA) | V at TJ = 150 °C max (2.70 mA) |
|---|---|---|---|---|---|
| 1 kΩ (TI typical) | 4.0 / 4.5 / 5.3 V | 1.000 V | 0.333 V | 32 mV | 2.70 V |
| 560 Ω | 2.24 / 2.52 / 2.97 V | 0.560 V | 0.187 V | 18 mV | 1.51 V |
| 620 Ω | 2.48 / 2.79 / 3.29 V | 0.620 V | 0.207 V | 20 mV | 1.67 V |

- With TI's 1 kΩ the fault level is 4.0 to 5.3 V, above a 3.3 V ADC. Keeping the fault level at or below 3.3 V needs RSNS ≤ 3.3 V / 5.3 mA = 622 Ω.
- With 560 Ω, the lowest fault voltage (2.24 V) equals a load current of 4 mA × 3000 = 12 A, far above any load the limit allows, so "fault" and "current" cannot be confused.
- ADC protection parts TI calls for: series RPROT 15 kΩ between SNS and the ADC, CSNS 100 pF to 10 nF at the ADC (p.35), and a clamp if the pin can exceed the ADC maximum (p.36). The datasheet does not specify the clamp part.
- Filtering: RC low-pass, or take several ADC readings and use the median (p.30).
- Several switches can share one RSNS and one ADC pin, selecting by DIA_EN (Figure 43, p.31, p.32).

### 8.4 Reverse battery, reverse current, ground network

**Reverse battery (VBB negative):**
- The switch turns ON automatically regardless of EN1/EN2 (p.23). For this to work SEL2 must have a path to module ground, either through the MCU pin or through RPROT (p.23).
- The full load current may flow in reverse through the load (p.23). RON(REV) is 16 mΩ typ at 25 °C and 40 mΩ max at 105 °C for VBB between -18 V and -8 V (p.7).
- Thermal shutdown and the other protections are not available (p.23).
- Rating: -18 V for 3 minutes or less (p.6).
- Two ways to block reverse current (p.23): Option 1, a blocking FET or diode in series with the battery supply, which blocks all paths. Option 2, a blocking diode in series with the GND pin; this protects the controller (path 2) but does NOT stop current through the load (path 3). The GND diode can be shared by several high-side switches (p.23).
- Path 1 (through the logic pins) is blocked inside the device (p.24), and RPROT protects the pins from excess current during reverse battery (p.5).

**Ground network values (p.36):**
- DGND = BAS21, RGND = 4.7 kΩ typ, RGND in parallel with DGND when the switch drives an inductive load. The network may be shared among several switches.
- RGND minimum: RGND ≥ VBB / IGND = -13.5 V / -50 mA = 270 Ω (Equation 2), dissipating 13.5² / 270 = 0.675 W (Equation 3); choose a larger value if the resistor cannot take that power.
- **[calc]** for Dome A's 14.6 V maximum: RGND ≥ 14.6 / 0.050 = 292 Ω; at TI's 4.7 kΩ the reverse ground current is 14.6 / 4700 = 3.1 mA and the resistor dissipates 45 mW.
- Side effect: device ground sits a diode drop above MCU ground, so logic thresholds shift (VOH > VIH + VF) (p.36).

**Inverse current (output higher than VBB, VBB positive) (p.36, p.37):**
- Defined as 0 V < VBB < VOUTx; current may flow from VOUTx to VBB.
- "The TPS2HB16-Q1 will not detect inverse current."
- Switch ON: inverse current passes through the switch.
- Switch OFF: inverse current may pass through the MOSFET body diode.
- The device keeps operating normally during the event.
- There is no reverse-current blocking and no reverse-current limit stated anywhere in the document.

**Short-to-battery detection (the only tool for spotting a back-fed output):** with the switch off and DIA_EN high, VOUT above VOL (2 / 3 / 4 V) puts SNS at the fault level (p.8, p.28).

### 8.5 Inductive and capacitive loads

- A VBB-to-VOUT clamp limits the voltage across the FET when an inductive load is switched off; the inductor may pull the output negative (p.23). VDSCLAMP = 40 V min, 46 V max (p.7).
- Energy limits, one channel, LOUT = 5 mH, TJ,start = 125 °C: 50 mJ single pulse, 13 mJ repetitive (p.6). "The maximum acceptable load inductance is a function of the device robustness" (p.23). For the sizing method the datasheet points to a separate TI application report, "How To Drive Inductive, Capacitive, and Lighting Loads with Smart High Side Switches" (p.23, p.49), which is not in `refs/`.
- **[calc]** output voltage during demagnetisation = VBB - VDSCLAMP: at 14.6 V bus, -25.4 V to -31.4 V; at 9.2 V bus, -30.8 V to -36.8 V. This negative voltage appears on the Micro-Fit output pin and on COUT.
- **[calc, physics not datasheet]** stored energy ½·L·I²: 5 mH at 2.28 A = 13 mJ; 5 mH at 4.1 A = 42 mJ; 5 mH at 5.46 A = 75 mJ. The energy the switch actually absorbs is not given by a formula in this datasheet.
- RGND is there to "stabilize GND potential during turn-off of inductive load" (p.35).
- Capacitive loads: the datasheet says only that the device is for "General Resistive, Capacitive, Inductive Loads" (p.1) and that a capacitive load can cause inverse current when VBB droops (p.36). It gives no maximum load capacitance and no inrush behaviour for versions A/B. The only inrush example is version F with bulbs (p.39 to p.41).
- **[calc]** rough inrush check from the slew rate (0.1 / 0.4 / 0.7 V/µs with RL ≤ 4 Ω, p.10), I = C × dV/dt: 10 µF at 0.4 V/µs = 4 A; 10 µF at 0.7 V/µs = 7 A; 100 µF at 0.4 V/µs = 40 A. Against a 25 kΩ limit of 2.66 A min / 4.1 A typ (p.8), a load with more than about 3.8 µF (worst case) to 10 µF (typical) of input capacitance can reach the trip threshold at turn-on. See CONCERNS 3.

### 8.6 TI design example for version A (p.42 to p.44)

Dual 55 W heater loads at 13.5 V, about 4.1 A per channel, 70 °C ambient, ILIM 6 A, RILIM 17 kΩ, RθJA taken as 32.5 °C/W "depending on PCB", RON taken as 40 mΩ: PFET = 4.1² × 0.040 = 0.67 W per channel, 1.34 W total, TJ = 70 + 32.5 × 1.34 = 113.5 °C (p.43).

## 9. Layout guidelines (in the maker's priority order) (p.48)

1. Connect the exposed pad to a large copper pour for thermal performance. On the top layer the pour may extend beyond the package (p.48). The pad is VBB (p.4).
2. Have a VBB plane on an internal layer or on the bottom layer, with vias joining it to the top VBB pour (p.48).
3. Place all external components close to the pins (p.48).
4. RILIM in particular: current-limit performance is harmed if RILIM is far from the pins and adds parasitics (p.48). Under 5 pF to GND on ILIM, short traces (p.22).
5. Layout example Figure 58 (p.48): pins 1 to 5 and 12 to 16 route out to the MCU side, VBB pour in the centre under the part, VOUT1 on pins 6 to 8 and VOUT2 on pins 9 to 11 at the opposite end.
6. Package drawing notes: solder the package to a thermal pad on the board; thermal vias Ø0.2 mm on a 1.2 mm grid in the land example; vias under paste filled, plugged or tented (p.56).

## 10. Thermal (p.7)

| Metric | Value | Unit |
|---|---|---|
| RθJA, junction to ambient | 32.9 | °C/W |
| RθJC(top) | 30.8 | °C/W |
| RθJB, junction to board | 9.0 | °C/W |
| ψJT | 1.8 | °C/W |
| ψJB | 9.2 | °C/W |
| RθJC(bot), junction to case bottom | 2.0 | °C/W |

- These are for a 4-layer JESD51-5 / JESD51-7 board (p.7), a JEDEC 2s2p test PCB with thermal vias (p.38). RθJA varies with whether the heat is in one channel or spread over both (p.38).
- Figure 5 (p.13), RθJA versus copper area, read from the rendered curve: about 105 °C/W at 0 mm², about 70 at 75 mm², about 59 at 150 mm², about 50 at 300 mm², about 45 at 450 mm², about 42 at 600 mm². The figure does not state the board build behind this curve.
- Formulas TI gives: PFET = I² × RON (Equation 4) and TJ = TA + RθJA × PFET (Equation 6), using RON = 40 mΩ as the worst case (p.43).
- Max junction temperature 150 °C (p.6). Thermal shutdown TABS 150 °C min (p.9).

**[calc]** Dome A, 45 °C ambient, both channels carrying the same current, P = 2 × I² × RON:

| Current per channel | P at 16 mΩ typ (25 °C) | P at 40 mΩ max (150 °C) | Rise at 32.9 °C/W, 40 mΩ | TJ at 45 °C ambient | Rise if RθJA = 60 °C/W (about 150 mm² copper, Fig. 5) | TJ |
|---|---|---|---|---|---|---|
| 1 A | 0.032 W | 0.080 W | 2.6 °C | 47.6 °C | 4.8 °C | 49.8 °C |
| 2 A | 0.128 W | 0.320 W | 10.5 °C | 55.5 °C | 19.2 °C | 64.2 °C |
| 3 A | 0.288 W | 0.720 W | 23.7 °C | 68.7 °C | 43.2 °C | 88.2 °C |
| 4 A | 0.512 W | 1.280 W | 42.1 °C | 87.1 °C | 76.8 °C | 121.8 °C |
| 5 A | 0.800 W | 2.000 W | 65.8 °C | 110.8 °C | 120 °C | 165 °C (over) |

- One channel only at 7 A: 49 × 0.040 = 1.96 W, rise 64.5 °C, TJ 109.5 °C at 32.9 °C/W.
- Add the controller's own draw when on: IQ 6 mA max (p.7) × 14.6 V = 88 mW, about 2.9 °C at 32.9 °C/W.
- Dome A rule "junction at least 20 °C below max" gives a ceiling of 130 °C, so 85 °C of rise. At 32.9 °C/W that is 2.58 W, which with both channels at 40 mΩ is 5.7 A per channel. At 60 °C/W it is 1.42 W, or 4.2 A per channel.
- 80 % of the datasheet ILNOM (5 A per channel with both on, p.7) is 4.0 A per channel.
- Voltage drop across the switch: 3 A × 40 mΩ = 120 mV worst case, 48 mV typical.

## 11. CONCERNS for Dome A

1. **The current limit trips, it does not regulate, and its lowest setting is loose.** Version A at RILIM = 25 kΩ trips anywhere from 2.66 A to 5.46 A (4.1 A typ) (p.8), and the peak can go higher because of the 3 µs deglitch and turn-off time (p.21). So a spare output can only be promised about 2.6 A continuous without nuisance trips (about 2.1 A at the 80 % rule), while the connector, wire and fuse-less path must survive at least 5.46 A plus overshoot. The Micro-Fit 3.0 terminal and wire rating must be checked against 5.46 A, not against the load current. No version of this part can set a limit below this.

2. **A bad RILIM joint silently raises the limit to 29.1 A.** ILIM floating, grounded or out of the 5 to 25 kΩ range defaults version A to 29.1 A typ (p.8, p.22). A 25 kΩ part is at the very top of the range; a 24.9 kΩ 1 % resistor can be 25.15 kΩ, outside it, and the datasheet does not say how far outside trips the default. Use a value clearly inside the range (for example 24.3 kΩ, 4.2 A typ) and treat RILIM as a part to inspect. Also note the resistor goes to **VBB**, not to ground (p.22); wiring it to ground gives the 29.1 A default.

3. **Capacitive loads may not start, and the datasheet does not say.** There is no maximum load capacitance and no description of inrush handling for versions A/B. From the 0.1 to 0.7 V/µs output slew rate (p.10), a load with more than roughly 4 to 10 µF of input capacitance can reach a 25 kΩ trip threshold at turn-on; the channel then shuts off and retries every 1 to 3 ms (p.9) or latches. A camera or a fan controller with a 100 µF input capacitor is a normal thing to plug in. This needs a bench test or the TI application report (p.23, p.49, not in `refs/`) before the limit value is frozen. Raising the limit to start capacitive loads makes concern 1 worse.

4. **TI's RSNS = 1 kΩ overdrives a 3.3 V ADC.** The fault level is 4 to 5.3 mA (p.8), which is 4.0 to 5.3 V across 1 kΩ. RSNS must be 622 Ω or less to keep the fault level at or under 3.3 V (560 Ω gives 2.24 to 2.97 V). Even then the SNS pin is rated to 18 V abs max and 7 V recommended (p.6), is sourced from the VBB side, and TI says a clamp must be designed if the ADC maximum can be exceeded (p.36): fit series RPROT 15 kΩ and a clamp at the ADC pin, and treat an open RSNS as a case that puts bus voltage on SNS. The clamp part is not specified by TI. The maximum SNS voltage with RSNS open is not stated.

5. **Auto-retry into a short is the default, and version A has no foldback.** LATCH floating or low means retry every 1 / 2 / 3 ms (p.9) for as long as EN is high, at up to 5.46 A per attempt, with no reduction over time on version A (p.22). To get latch-off, LATCH must be held high, and it must go low again to clear (p.21, p.25), so LATCH needs its own MCU pin; tying it permanently high risks a channel that cannot be cleared, because the datasheet does not say that toggling EN clears a latched fault. LATCH is shared by both channels (p.4).

6. **A back-fed output is not blocked.** With the switch off, an output held above VBB conducts into the battery bus through the body diode; with the switch on, it conducts through the FET; the part does not detect either (p.36, p.37). No body-diode current rating, forward voltage, or VOUT absolute maximum is given. If a user plugs a powered source into a spare output it will feed the load bus with no current limit and no current-sense reading. The only detection is the off-state check (DIA_EN high, EN low, VOUT > 2 to 4 V gives the fault level, p.8, p.28), which firmware should run before enabling a channel. Real blocking needs an external series element; this part cannot do it.

7. **DIA_EN high costs 3 to 6 mA, six times the whole 1 mA idle budget.** IDIA is 3 mA typ, 6 mA max with both switches off (p.7). The 0.5 µA standby figure (p.7) applies only when EN1, EN2 and DIA_EN are all low for more than 12 to 22 ms (p.7, p.33). Firmware must pulse DIA_EN only while sampling. Any time an output is on, the part itself draws 3 to 6 mA (IQ, p.7); IQ with an output on and DIA_EN low is not given separately. In standby the part is fine for the budget: 0.5 µA max at 25 °C, 4 µA max at 125 °C (p.7). Current drawn by the RILIM resistors from VBB in standby is not stated.

8. **Off-state diagnosis is ambiguous for a spare port, and it injects current.** With nothing plugged in, the internal 1 MΩ pull-up (active only with DIA_EN high and EN low, p.28) lifts VOUT above VOL and SNS shows the fault level: "open load" and "back-fed" look identical (p.28, p.30). A load capacitor still holding charge reads the same way. Firmware cannot tell these apart from SNS alone. The pull-up sources up to 14.6 V / 1 MΩ = 14.6 µA **[calc]** into the output while DIA_EN is high.

9. **Ground network: a decision is needed, and both choices cost something.** With DGND fitted, device ground sits a diode drop above MCU ground and the logic-high requirement becomes VOH > 2.0 V + VF (p.9, p.36); a 3.3 V MCU leaves 1.3 V for VF, which is workable but must be checked against the RP2350A's VOH under load through 15 kΩ RPROT and any external pull-down divider. Without DGND, the controller is unprotected if VBB ever goes negative (abs max -50 mA ground current, p.6), so the design then relies entirely on B6 for reverse polarity. If DGND is fitted and a fan is a possible load, RGND (4.7 kΩ) must be fitted in parallel (p.35, p.36).

10. **Reverse battery turns the outputs ON.** If VBB at this part ever goes negative, both channels switch on regardless of EN, with no thermal protection (p.23). This directly contradicts "all loads default off" for that fault. It is acceptable only if B13 sits behind the B6 reverse-polarity block so VBB here can never be negative. The GND-pin diode does not prevent it (p.23).

11. **Inductive turn-off puts about -25 V to -37 V on the output connector** (VBB minus the 40 to 46 V clamp, p.7), and the energy limit is small: 13 mJ repetitive, 50 mJ single pulse, per channel, at 5 mH (p.6). An unknown fan or relay coil can exceed this. COUT and any output TVS must tolerate the negative swing, or a freewheel diode at each output must take the energy instead; the datasheet shows no such diode and the calculation method is in an application report that is not in `refs/`.

12. **The exposed pad is VBB, not ground, and it is the only supply connection** (p.4). The thermal vias under the part must go to VBB copper. Dome A's stack is Signal / solid GND / Power / Signal: the pad cannot be stitched to the L2 ground plane for heat, so the heat has to spread in top-layer and L3/bottom VBB copper. A footprint or symbol that assumes "EP = GND" shorts the battery bus to ground.

13. **The 32.9 °C/W figure needs a lot of copper.** It is for a JEDEC 2s2p board with thermal vias (p.7, p.38). Figure 5 shows 59 °C/W at about 150 mm² and 50 °C/W at about 300 mm² of copper (p.13). At 3 A per channel on both channels the worst-case junction is 69 °C with 32.9 °C/W but 88 °C with 60 °C/W; at 4 A per channel it is 87 °C versus 122 °C; 5 A per channel at 60 °C/W exceeds 150 °C. Up to about 3 A per channel the part is comfortable at 45 °C ambient either way. Concern 1 already caps the useful load near 2.6 A, so thermal is not the binding limit.

14. **ESD on the output pins is component-level only.** VOUTx is rated ±4 kV HBM, the logic pins ±2 kV HBM, ±750 V CDM (p.6). No IEC 61000-4-2 or cable-discharge rating is given, and the outputs go to user-accessible connectors on cables. TI's only output part is COUT 220 nF (p.36). External protection on each output is a design decision this datasheet does not cover.

15. **MCU pin count.** Full use needs EN1, EN2, DIA_EN, SEL2, LATCH (5 GPIO), SEL1 if temperature is wanted (6), plus one ADC input (p.4, p.31). SEL2 cannot be strapped if both channel currents are to be read (p.5).

16. **Voltage ratings are fine.** 36 V abs max continuous (p.6) against 14.6 V is 41 % of rating; 14.6 V is inside the 6 to 18 V fully specified range and 9.2 V is 6.2 V above the 3 V worst-case UVLO (p.6, p.7). Logic pins are rated to 7 V abs max and 5.5 V recommended (p.6), fine for 3.3 V. VIH 2.0 V max threshold and VIL 0.8 V (p.9) are met by a 3.3 V MCU when no ground diode is used. Temperature grade -40 to 125 °C (p.50) exceeds the -40 to +85 °C requirement.

17. **Datasheet inconsistencies to be aware of.** The design example uses RθJA = 32.5 °C/W (p.42, p.43) while the table says 32.9 °C/W (p.7). Section 10.2 calls the part "TPS1HB16-Q1" (p.38). The 5 kΩ version A limit is 22 A typ in the table (p.8) but 102 / 5 = 20.4 A by Equation 1 (p.22). Table 1 prints the orderable as "TPS2HB16AQPWPR Q1" (p.3) while the addendum has TPS2HB16AQPWPRQ1 (p.50). ILNOM (5 A / 7 A) is printed as a single value with no min/max (p.7).

## 12. NOT FOUND

- A sentence stating the output state with EN floating. Only the pull-down value (0.5 / 1 / 2 MΩ, p.9) and the active-high polarity (p.4) are given.
- Absolute maximum rating for the VOUT pins (positive or negative voltage with respect to GND).
- Body diode forward voltage and any rating for inverse (VOUT to VBB) current, continuous or pulsed.
- Whether the current sense reads anything during inverse current.
- Maximum load capacitance, or any description of capacitive inrush behaviour, for versions A/B.
- A formula or curve for maximum inductance versus current, or for demagnetisation energy. The datasheet defers to a TI application report (p.23).
- The ILIM out-of-range detection thresholds (how far below 5 kΩ or above 25 kΩ triggers the default), and ICL min/max for RILIM values between 5 kΩ and 25 kΩ.
- Min and max for the default (ILIM open or grounded) current limit; only typ 29.1 A / 67.5 A is given (p.8).
- Current drawn by ILIM1/ILIM2 or their resistors in standby.
- IQ with a channel on and DIA_EN low. IQ is specified only with VENx = VDIA_EN = 5 V (p.7).
- Max RON at 25 °C (only typ 16 mΩ, and max 40 mΩ at 150 °C, p.7).
- Whether toggling ENx clears a latched fault while LATCH stays high.
- SNS pin maximum output (compliance) voltage, and the SNS voltage if RSNS is open.
- The clamp part or circuit for the ADC input (p.36 says one "has to be designed").
- KSNS min/max as a ratio (accuracy is given as a percentage of ISNSI at each load current, p.8), and current-sense accuracy above 6 A.
- Temperature-sense accuracy other than the min/max currents at five temperatures (p.8).
- Short-circuit reliability (AEC-Q100-012) results for versions A and B; only F is listed (p.38).
- IEC 61000-4-2 or other system-level ESD rating.
- The board construction behind Figure 5 (RθJA versus copper area, p.13).
- Readable numbers for Figures 26 to 33 and 49 to 57 (oscilloscope captures); no values were taken from them.
- Lead-frame or pad dimension tolerances beyond those on p.55, and a recommended number of thermal vias.
- LCSC stock or part number (not a datasheet item).
- I2C: not applicable, the part has none.
- Text extraction note: the text file has no `=== PAGE 54 ===` marker. PDF page 54 was rendered and is only a generic PWP 16 package picture with no data.
