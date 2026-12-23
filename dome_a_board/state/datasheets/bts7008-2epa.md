# BTS7008-2EPA (Infineon) : candidate substitute for TPS2HB16-Q1 in block B13, two spare switched 12 V outputs with current sense to the MCU ADC

Source: `refs/datasheets/bts7008-2epa.pdf`, "Infineon-BTS7008-2EPA-DS-v01_21-EN", Data Sheet Rev. 1.21, 2024-07-29, document reference Z8F65709415, 65 pages (text: `refs/datasheets/txt/bts7008-2epa.txt`)
Downloaded from: https://www.infineon.com/assets/row/public/documents/10/49/infineon-bts7008-2epa-datasheet-en.pdf
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. Lines marked "our arithmetic" are calculations done here from datasheet values, not datasheet statements. "Planned connection" entries are proposals for a part that is NOT yet approved: this file is input to the swap decision, not the decision.

Pages rendered and checked by eye: p.5 (pinout), p.12 (thermal graphs), p.54 (application diagram), p.57 (package outline and land pattern).

## 1. Package and ordering
- Package: **PG-TSDSO-14** ("Thin (Slim) Dual Small Outline 14 pins"), marking 7008-2A (p.1, p.57). Earlier revisions called the same package PG-TSDSO-14-22 (p.60).
- 14 leads plus an **exposed pad on the bottom, and the exposed pad is VS (battery supply), not ground** (p.5, p.6).
- Dimensions from the rendered outline (p.57): body 4.9 +/-0.1 mm x 3.9 +/-0.1 mm, lead span 6 +/-0.2 mm, **pitch 0.65 mm**, lead width 0.25 +/-0.05 mm, height 1.15 mm max, exposed pad 4 +/-0.1 mm x 2.65 +/-0.1 mm.
- Land pattern (p.57, Figure 45): lead pads 0.45 mm x 1.31 mm on 0.65 mm pitch, pad rows 2.85 mm either side of the package centre (as dimensioned), exposed pad copper 4 mm x 2.65 mm, stencil for the pad split into two apertures. Same drawing as the BTS7008-1EPP.
- One device, one package in this datasheet. No variants.
- Qualification: "Qualified for automotive applications. Product validation according to AEC-Q100 Grade 1" (p.2). Green / RoHS, Pb-free (p.58).
- Temperature: junction -40 to +150 C (p.7, p.10). Storage -55 to +150 C (p.7).
- Orderable part number: see section 12 (not in the datasheet).

## 2. Pin table (every pin, no gaps)
Pin functions are from Table 2 "Pin Definition" (p.6). That table lumps the outputs as "8-10, 12-14 OUTn" and does not say which pins are which channel; the split below is from the pin assignment figure on p.5, rendered and read by eye.

| Pin | Name | Type | Datasheet function (short, p.N) | Datasheet requirement (cap / resistor / pull / "do not float" / NC rule) | Planned connection on Dome A |
|---|---|---|---|---|---|
| 1 | GND | G | "Ground. Signal ground" (p.6) | RGND = 47 ohm to module ground (p.54, p.55). Resistive path to module ground required for ReverseON (p.37). Abs max +/-50 mA (p.7). Optional CVSGND 47 nF from VS to this pin, PCB placeholder recommended (p.55) | 47 ohm to board GND. Footprint for 47 nF to VS |
| 2 | IN0 | I | "Input Channel n. Digital signal to switch ON channel n ('high' active)" (p.6); channel 0 (p.5) | "If not used: connect with a 10 kOhm resistor either to GND pin or to module ground" (p.6). Series RIN 4.7 k (p.55). Threshold 0.8 / 1.3 / 2.0 V; internal sink 2 / 10 / 25 uA (p.14). Abs max is a current: -1 to +2 mA (p.7) | MCU GPIO through 4.7 k, plus external pull-down so default is OFF |
| 3 | DEN | I | "Diagnostic Enable... to enable device diagnosis ('high' active) and to clear the protection counter of channel selected with DSEL pin" (p.6) | "If not used: connect with a 10 kOhm resistor either to GND pin or to module ground" (p.6). Series RDEN 4.7 k (p.55). Same input structure as IN (p.14) | MCU GPIO through 4.7 k, plus external pull-down. Keep LOW except when reading IS |
| 4 | IS | O | "SENSE current output. Analog/digital signal for diagnosis" (p.6). One pin shared by both channels (p.43) | "If not used: left open" (p.6). RSENSE to module ground, higher than 820 ohm (or 400 ohm with central reverse-battery protection); typical 1.2 k (p.42). RC filter, time constant at least 1 us (p.44). Abs max -1.5 V to VS (p.7). IS can rise to within 0.5 to 1 V of VS (p.50) | RSENSE to GND, then series resistor + clamp to 3.3 V + RC into one MCU ADC pin |
| 5 | DSEL | I | "Diagnosis Selection. Digital signal to select one channel to perform ON and OFF state diagnosis ('high' active)" (p.6). Low = channel 0, high = channel 1 (p.43) | "If not used: connect with a 10 kOhm resistor either to GND pin or to module ground" (p.6). Series RDSEL 4.7 k (p.55). Same input structure as IN (p.14) | MCU GPIO through 4.7 k, plus external pull-down |
| 6 | IN1 | I | Input channel 1, high active (p.5, p.6) | same as pin 2 | MCU GPIO through 4.7 k, plus external pull-down |
| 7 | n.c. | - | "Not connected, internally not bonded" (p.6) | No rule given beyond that (p.6) | Leave unconnected (solder pad only) |
| 8 | OUT1 | P | "Output n. Protected high-side power output channel n" (p.6); channel 1 (p.5) | "All output pins of the channel must be connected together on the PCB... PCB traces have to be designed to withstand the maximum current which can flow" (p.6). COUT1 10 nF to GND (p.54, p.55) | Spare output 2 |
| 9 | OUT1 | P | same, channel 1 (p.5, p.6) | same | joined to pin 8 |
| 10 | OUT1 | P | same, channel 1 (p.5, p.6) | same | joined to pin 8 |
| 11 | n.c. | - | "Not connected, internally not bonded" (p.6) | No rule given (p.6). Sits between OUT1 (pin 10) and OUT0 (pin 12) (p.5) | Leave unconnected. Do not bridge the two outputs across it |
| 12 | OUT0 | P | Output channel 0 (p.5, p.6) | same as pin 8. COUT0 10 nF to GND (p.54, p.55) | Spare output 1 |
| 13 | OUT0 | P | same, channel 0 (p.5, p.6) | same | joined to pin 12 |
| 14 | OUT0 | P | same, channel 0 (p.5, p.6) | same | joined to pin 12 |
| EP | VS | P | "Supply Voltage. Battery voltage" (exposed pad) (p.6) | CVS 100 nF from VS to module ground (p.54, p.55). The pad is the only VS connection and the thermal path (p.5, p.10) | VBAT copper pour with thermal vias. **Must not touch the GND pour** |

Counts: OUT0 on 12, 13, 14; OUT1 on 8, 9, 10; n.c. on 7 and 11; GND, IN0, DEN, IS, DSEL, IN1; plus EP = VS. 14 + pad, no gaps.

Footprint note: same package as the BTS7008-1EPP, but pins 5 and 6 are DSEL and IN1 here and n.c. there, and the six OUT pins are one net there and two nets here.

## 3. Absolute maximum ratings (p.7, p.8, p.9)
TJ = -40 to +150 C, voltages with respect to ground. All "not subject to production test - specified by design" (p.8).

| Item | Min | Max | Note |
|---|---|---|---|
| VS supply voltage | -0.3 V | 28 V | (p.7) |
| Load dump VBAT(LD) | | 35 V | suppressed load dump per ISO 16750-2 (2010), Ri = 2 ohm (p.7) |
| Supply voltage for short circuit protection VBAT(SC) | 0 | 24 V | AEC-Q100-012 setup (p.7) |
| Reverse polarity -VBAT(REV) | | 16 V | t <= 2 min, TA = 25 C, setup of chapter 10; load considered: H9 65 W lamp per output (p.7, p.54) |
| GND pin current | -50 mA | 50 mA | (p.7) |
| INn, DEN, DSEL pin current | -1 mA | 2 mA | "Maximum VDI to be considered for Latch-Up tests: 5.5 V" (p.7, p.8) |
| INn, DEN, DSEL pin current, reverse battery | -1 mA | 10 mA | t <= 2 min (p.7) |
| IS pin voltage | -1.5 V | VS | at IIS = 10 uA (p.7) |
| IS pin current | -25 mA | IIS(SAT),MAX | (p.7) |
| Junction temperature | -40 C | 150 C | (p.7) |
| Storage temperature | -55 C | 150 C | (p.7) |
| ESD HBM all pins | -2 kV | 2 kV | OUTn vs GND and VS connected: +/-4 kV (p.8) |
| ESD CDM | -500 V | 500 V | corner pins 1, 7, 8, 14: +/-750 V (p.8) |
| Single pulse energy EAS | | 75 mJ | IL = 2 x IL(NOM), TJ(0) = 150 C, VS = 28 V (p.9) |
| Repetitive energy EAR | | 25 mJ | IL = IL(NOM), TJ(0) = 85 C, VS = 13.5 V, 1M cycles (p.9) |
| Load current |IL| | | IL(OVL),MAX | i.e. the overload trip level, 99 A (p.9, p.40) |

"Protection functions are not designed for continuous repetitive operation" (p.8).

## 4. Recommended operating conditions (p.9, p.10)
| Item | Min | Typ | Max | Note |
|---|---|---|---|---|
| VS(NOR), normal operation | 6 V | 13.5 V | 18 V | (p.9). All electrical tables are specified for VS = 6 to 18 V (p.14, p.18, p.26, p.39, p.50) |
| VS(EXT,LOW), lower extended | 3.1 V | | 6 V | "parameter deviations possible", protection still operative. Min 3.1 V with VS falling, 4.1 V with VS rising (p.9, p.10) |
| VS(EXT,UP), upper extended | 18 V | | 28 V | "parameter deviations possible", protection still operative (p.10) |
| TJ | -40 C | | 150 C | (p.10) |

Our bus, 9.2 to 14.6 V, sits wholly inside the 6 to 18 V full-specification range.

## 5. Key electrical values we design with
Conditions unless noted: VS = 6 to 18 V, TJ = -40 to +150 C, typical at VS = 13.5 V, 25 C, test load 3.3 ohm per output (p.18, p.26).

**Supply and undervoltage**
- Undervoltage shutdown VS(UV), VS falling: 1.8 / 2.3 / 3.1 V. Minimum operating voltage VS(OP), VS rising: 2.0 / 3.0 / 4.1 V. Hysteresis 0.7 V typ (p.18).
- After an undervoltage, channels whose input is still high switch back ON by themselves, delayed by tDELAY(UV) = 2.5 / 5 / 7.5 ms (p.17, p.18).
- Sleep current IVS(SLEEP), IN = DEN = low, VS = 18 V, VOUT = 0: 0.03 typ / 0.6 uA max at TJ <= 85 C; 5 typ / 20 uA max at 150 C (p.19). **Sleep mode needs all digital inputs low: INn, DEN and DSEL** (p.16). It is entered only if the protection counter is 0 (p.16).
- Active mode (any IN high), IGND(ACTIVE): 3 typ / 4 mA max with all channels ON and DEN high (p.19).
- Stand-by (IN low, DEN high), IGND(STBY): 1.2 typ / 1.8 mA max (p.19).

**Power stage (each channel)**
- RDS(ON): 9 mOhm typ at 25 C (by design); 16 mOhm max at 150 C; 20 mOhm max in cranking (VS = 3.1 V, 2 A, 150 C) (p.27).
- Nominal load current per channel, all channels active, IL(NOM): 7.5 A typ, at TA = 85 C, TJ <= 150 C, by design (p.28). Front page: "Driving capability suitable for 7.5 A loads and high inrush current loads such as H9 65W / Xenon 65W lamps" (p.1).
- Output leakage, OFF, VOUT = 0 V: 0.01 typ / 0.5 uA max at <= 85 C; 2.5 typ / 8 uA max at 150 C (p.28).
- Clamp VDS(CLAMP): 33 / 36.5 / 42 V at -40 C; 35 / 38 / 44 V at >= 25 C (p.26).
- Switching (VS = 13.5 V, resistive load): switch-on delay 10 / 35 / 60 us; switch-off delay 10 / 25 / 50 us; tON 30 / 60 / 110 us; tOFF 15 / 50 / 100 us (p.26). **Slew rate, on and off: 0.3 / 0.6 / 0.9 V/us** (p.27). Switch-on energy 0.40 mJ typ, switch-off 0.51 mJ typ at VS = 18 V (p.29).
- "It is not recommended to use the device with channels in parallel" (p.25).
- Harness inductance up to 10 uH at IL(NOM); above that an external suppressor diode is recommended (p.38).

**Overcurrent / short circuit: FIXED trip, not adjustable, no current limiting**
- Feature list: "Overcurrent protection (tripping) with Intelligent Restart Control" (p.2). No pin or resistor sets the level (p.6). When IL >= IL(OVL) "the channel is switched OFF" (p.33).
- Overload detection current IL(OVL0), applies when VDS < 13 V, measured at dI/dt = 0.4 A/us (p.32, p.40):

| TJ | Min | Typ | Max |
|---|---|---|---|
| -40 C | 77 A | 88 A | 99 A |
| 25 C | 77 A | 88 A | 99 A |
| 150 C | 65 A | 75 A | 85 A |

- IL(OVL1), applies when VDS > 22 V: 54 A typ. Jump-start level IL(OVL_JS) 54 A typ, only when VS >= VS(JS) = 20.5 / 22.5 / 24.5 V (p.32, p.33, p.39, p.41).
- **Retry strategy (differs from the BTS7008-1EPP, which latches at once).** Per channel: the channel may switch ON nRETRY(CR) = 5 times, then waits tRETRY = 40 / 70 / 100 ms, then nRETRY(NT) = 1 more attempt per "retry cycle", for nRETRY(CYC) = 2 cycles, then it **latches OFF** (p.34, p.39, p.40). The counter tops out at nRETRY(CR) + nRETRY(CYC) x nRETRY(NT) (p.45). Our arithmetic: 5 + 2 x 1 = 7 turn-ons into a persistent short before the latch.
- Restart between attempts needs IL < 50 mA and temperature back inside limits (p.34).
- How to clear: (1) hold IN low for longer than tDELAY(CR) = 40 / 70 / 100 ms; IN high during that time restarts the timer (p.34, p.40). (2) Or, with IN low, pulse DEN high then low for longer than tDEN(CR) = 50 / 100 / 150 us, with DSEL selecting that channel and held steady through both DEN edges (p.37, p.40).
- Overtemperature, per channel: absolute shutdown TJ(ABS) 150 / 175 / 200 C, hysteresis 30 K typ; dynamic TJ(DYN) 80 K typ (p.30, p.39).
- When protection is NOT active: "No Overtemperature or Overload protection mechanism is active when the device is in Sleep mode" (p.16); none during applied inverse currents (p.24).

**Logic inputs IN0, IN1, DEN, DSEL**
- "The input circuitry is compatible with 3.3V and 5V microcontroller" (p.13).
- Threshold VDI(TH): 0.8 / 1.3 / 2.0 V, hysteresis 0.25 V typ (p.14).
- Input current, into the pin: 2 / 10 / 25 uA at VDI = 2 V, and 2 / 10 / 25 uA at VDI = 0.8 V (p.14). Drawn as a current source from pin to GND (p.13). No pull-down resistance value is given.
- Input clamp: 7 V typ at 1 mA; 6.5 / 7.5 / 8.5 V at 2 mA (p.14).

**Current sense (IS) and the DEN / DSEL multiplexer**
- Truth table (p.43): DEN low: IS high impedance, DSEL irrelevant. DEN high + DSEL low: sense of channel 0. DEN high + DSEL high: sense of channel 1.
- kILIS = IL / IIS (p.44). Sense resistor equation (our arithmetic from that definition): VIS = RSENSE x IL / kILIS.
- kILIS and accuracy across the range (p.53):

| IL | kILIS typ | Tolerance |
|---|---|---|
| 20 mA | 5400 | +/-35.0% |
| 100 mA | 5400 | +/-30.0% |
| 250 mA | 5400 | +/-29.5% |
| 1 A | 5400 | +/-13.5% |
| 2.8 A | 5400 | +/-5.8% |
| 5.5 A | 5450 | +/-4.0% |
| 10 A | 5450 | +/-3.9% (by design) |

- After a one-point calibration at 25 C: +/-4% over 2.8 to 10 A (calibrated at 5.5 A); +/-16% over 20 to 250 mA (calibrated at 100 mA) (p.44, p.53).
- Sense saturation current IIS(SAT): 4.4 mA min (VS 8 to 18 V) or 4.1 mA min (VS 6 to 18 V), 15 mA max, with RSENSE = 1.2 k (p.50).
- **Fault current on IS, IIS(FAULT): 4.4 / 5.5 / 10 mA** (p.51). Given when DEN is high, the affected channel is selected and its counter is not in reset. After a restart it persists for tIS(FAULT)_D = 500 us typ and then IS returns to IL / kILIS; once fully latched it persists until the counter is reset (p.45).
- Open-load-in-OFF current IIS(OLOFF): 1.9 / 2.5 / 3.5 mA, when the selected channel is OFF, DEN high and VDS <= VDS(OLOFF) = 1.3 / 1.8 / 2.3 V (p.47, p.51).
- IS headroom: VS - VIS saturation 0.5 typ / 1 V max (p.50).
- IS leakage: 0.01 typ / 0.5 uA max with DEN low; 0.2 typ / 1 uA max enabled with no load (p.50).
- Timing: settling after DEN rises 5 typ / 20 us max (60 us max at small load current); after a DSEL channel change 5 typ / 20 us max (60 us max at small load); disable 5 / 20 us; settling after a load change to small current 250 typ / 400 us max (p.51, p.52).
- Do not share one RSENSE between devices supplied from different battery feeds (p.42).

**Reverse / inverse behaviour**
- OUT above VS, channel OFF: current flows through the body diode "generating high power losses"; "This may lead to a switch OFF of unaffected channels due to Overtemperature" (p.23). Body diode |VDS(DIODE)|: 550 typ / 700 mV max at -190 mA, 150 C (p.28).
- OUT above VS, channel ON: RDS(INV) 10 mOhm typ at 25 C, 20 mOhm max at 150 C (p.28). Inverse current capability IL(INV): 7.5 A typ, by design (p.28). The neighbour channel is not influenced (p.23).
- Reverse battery: ReverseON turns the output stages ON; RDS(REV) 10 mOhm typ at 25 C, 33 mOhm max at 150 C. "The reverse current through the output stages must be limited by the connected loads" (p.28, p.37). Limit 16 V, <= 2 min, 25 C (p.7).
- Loss of ground: series resistors on every digital input are recommended "to ensure a channel switch OFF"; a digital input pulled to ground gives a parasitic ground path that could keep the device operational (p.38).

## 6. Default state at power-up / with enable low or floating
- INn is active high: IN low = channel OFF (p.6). All inputs low = Sleep mode, all outputs OFF (p.16).
- State diagram (p.15): Unsupplied, then Power-up, then Sleep once VS > VS(OP) with inputs low. Below the undervoltage threshold channels are OFF in every mode (p.16).
- With an IN already high when VS rises above VS(OP), that channel switches ON immediately, no tDELAY(UV) wait (p.17).
- Internal pull: each of IN0, IN1, DEN, DSEL sinks 2 / 10 / 25 uA to GND (p.13 figure, p.14). No resistance is given and the datasheet does **not** say in words that a floating input reads low. Its only instruction is for unused pins: 10 k to GND (p.6, p.13).
- MCU pin floating or MCU unpowered: nothing drives the pins high and the weak internal sink (min 2 uA) pulls toward GND. Fit an external pull-down on all four inputs to guarantee OFF and Sleep (our recommendation).
- Our arithmetic for a pull-down on the IC side of the 4.7 k series resistor: it must be above 7.3 k to keep more than 2.0 V at the pin from a 3.3 V GPIO; 47 k gives 3.0 V, 100 k gives 3.15 V.

## 7. I2C (if any)
None. Control by IN0, IN1, DEN, DSEL; read-back by the analogue IS pin (p.6).

## 8. Reference schematic and design procedure
Typical application: Figure 43 (p.54), same as Figure 1 (p.1). Component values, Table 24 (p.55):

| Ref | Value | Where (rendered p.54) | Purpose (p.55) |
|---|---|---|---|
| RIN (x2) | 4.7 k | series, MCU GPIO to IN0 / IN1 | protects MCU in overvoltage / reverse polarity; "necessary to switch OFF... output during Loss of Ground" |
| RDEN | 4.7 k | series, MCU GPIO to DEN | same |
| RDSEL | 4.7 k | series, MCU GPIO to DSEL | same |
| RGND | 47 ohm | device GND pin to module ground | protection in overvoltage and loss of battery with inductive loads |
| CVS | 100 nF | VS to module ground | filters spikes on the battery line |
| CVSGND | 47 nF (optional) | VS to device GND pin | buffer for fast transients, see P_4.3.0.7 (p.9). "A placeholder on PCB layout is recommended" |
| COUT0, COUT1 | 10 nF each | each OUT to ground | ESD and BCI protection |
| RSENSE | 1.2 k | IS to ground | sense resistor |
| RIS_PROT | 4.7 k (optional) | series from IS toward the ADC | protection; "to be tuned according to microcontroller specifications" |
| DZ1 | 7 V Zener (optional) | ADC-side node to ground | protects the MCU during overvoltage |
| RADC | 4.7 k | series into the ADC pin | protects the ADC input |
| CSENSE | 220 pF | ADC pin to ground | filtering; RADC x CSENSE longer than 1 us recommended |
| DZ2 | 33 V TVS | VBAT to ground at the supply entry | overvoltage, and loss of battery with inductive load |
| CVS2 | no value given | at the VBAT connector | filter / buffer |
| RPD | 47 k (optional) | OUT to ground | pull-down for open-load / short-to-VS diagnosis in OFF |
| ROL + T1 | 1.5 k + BC807 (optional) | switched pull-up, VS to OUT | open load in OFF diagnosis |

Design equations the datasheet gives:
- kILIS = IL / IIS (p.44). RSENSE higher than 820 ohm (or 400 ohm with central reverse-battery protection) (p.42).
- Inductive turn-off energy: Equation 7.1 (p.22), limits EAS / EAR in section 3.
- No capacitive-inrush equation and no power-dissipation equation (see section 12).

Our arithmetic for Dome A (not datasheet statements):
- IS with RSENSE = 1.2 k: 3 A gives 3 / 5400 = 0.556 mA, 0.67 V, about +/-5.8%. 1 A gives 0.22 V, +/-13.5%. 250 mA gives 0.056 V, +/-29.5%. 100 mA gives 0.022 V, +/-30%.
- IS in fault with RSENSE = 1.2 k: 4.4 to 10 mA would be 5.3 to 12 V, capped only by VS minus 0.5 to 1 V. With the minimum allowed 820 ohm: 3.6 to 8.2 V.
- Inrush into a load's input capacitance C, taking the resistive-load slew rate as dV/dt: I = C x dV/dt. 47 uF: 14 / 28 / 42 A (min / typ / max slew). 100 uF: 30 / 60 / 90 A. Trip-free limit against the 65 A hot minimum trip at 0.9 V/us: about 72 uF.

## 9. Layout guidelines (in the maker's priority order)
The datasheet has no layout chapter. What it does state:
1. All OUT pins of a channel must be joined on the PCB, traces sized for "the maximum current which can flow" (p.6).
2. The exposed pad is VS (p.6). The thermal figures assume a thermal via array under the pad into the first inner copper layer (p.10, p.11).
3. CVSGND: leave a PCB placeholder (p.55).
4. Land pattern and stencil: Figure 45 (p.57).

## 10. Thermal (p.10, p.12)
- RthJA 30.9 K/W typ on a JEDEC 2s2p board (76.2 x 114.3 x 1.5 mm, vias under the pad), simulated at TA = 105 C with 1 W (p.10).
- RthJC 0.8 typ / 1.4 K/W max at the exposed pad. PsiJTOP 1.7 typ / 2.9 K/W max (p.10).
- On a single-layer (1s0p) board, read from the graph on p.12: about 114 K/W with footprint only, about 49 K/W with 300 mm2 of cooling copper, about 40 K/W with 600 mm2.
- The datasheet gives no dissipation formula. Our arithmetic, P = sum of IL^2 x RDS(ON) plus VS x IGND:
  - 3 A on both channels, 16 mOhm (150 C max): 2 x 0.144 = 0.29 W. Plus 14.6 V x 4 mA = 0.058 W. Total 0.35 W, rise 11 K on 30.9 K/W, TJ about 56 C at 45 C ambient.
  - 6 A on both channels (80% of 7.5 A), 16 mOhm: 1.15 W + 0.058 W = 1.21 W, rise 37 K, TJ about 82 C at 45 C ambient. 68 K below the 150 C limit (rule: at least 20 K).
  - Same 1.21 W on footprint-only copper (about 114 K/W): 138 K rise. Fails. The VS pad needs real copper.
  - Voltage drop at 3 A: 27 mV typ, 48 mV worst case.

## 11. CONCERNS for Dome A
1. **Overcurrent trip is fixed at 65 to 99 A (77 / 88 / 99 A at 25 C) and it is a trip, not a limit** (p.33, p.40). That is 4.3 to 6.6 times the 15 A bus fuse and battery-side copper rating, for outputs meant to carry "a few amps". A shorted camera lead that draws less than 65 A is not switched off by the overcurrent function; only thermal shutdown (150 C min, or an 80 K swing, p.39) or the bus fuse acts. The trip cannot be lowered. No trip response time is given (section 12).
2. **Automatic retries into a short.** Up to 7 turn-ons (5, then 1 + 1 at 40 to 100 ms spacing) before the channel latches (p.34, p.39, p.40). Each one can pull up to the trip current from a bus that also feeds the MCU and the Pi, so one shorted spare output can disturb the whole bus several times before it gives up. Firmware should drop IN on the first IIS(FAULT).
3. **IS fault signal overdrives a 3.3 V ADC.** 4.4 to 10 mA (p.51) through any permitted RSENSE (above 820 ohm, p.42) is at least 3.6 V, and IS can rise to VS minus 0.5 to 1 V, about 14 V on our bus (p.50). The suggested 7 V Zener (p.55) is for 5 V logic. A series resistor and a clamp to 3.3 V are needed.
4. **Exposed pad is VS, not GND** (p.6). Tying it to the ground pour is a dead short across the battery. The heat-spreading copper must be a VBAT island.
5. **Current sense is poor at small loads.** +/-30% at 100 mA, +/-29.5% at 250 mA, +/-13.5% at 1 A, +/-5.8% at 2.8 A (p.53). A camera or fan drawing a few hundred mA is measured to about +/-30% unless calibrated (+/-16% after calibration, 20 to 250 mA, p.53). With RSENSE = 1.2 k, 100 mA is only 22 mV at the ADC.
6. **Default OFF relies on a weak internal sink**, 2 uA min (p.14), with no written statement that a floating input means OFF. Four external pull-downs are needed (IN0, IN1, DEN, DSEL). DSEL matters too: Sleep mode needs all four low (p.16).
7. **Quiescent current against the 1 mA idle budget.** Sleep: 0.6 uA max at <= 85 C (p.19), fine. DEN left high with both channels OFF: 1.2 typ / 1.8 mA max (p.19), over budget by itself. Any channel ON: 3 typ / 4 mA max (p.19).
8. **Capacitive loads can trip it.** Slew rate up to 0.9 V/us (p.27), more than twice the BTS7008-1EPP. Our arithmetic: a load with more than about 72 uF of input capacitance can reach the 65 A hot minimum trip at turn-on; 100 uF gives 60 A typ, 90 A max. The slew figure is for a 3.3 ohm resistive load (p.26); capacitive-load behaviour is not characterised.
9. **One IS pin for two channels.** Readings are taken one channel at a time through DSEL (p.43), with up to 60 us settling after a channel change at small current and up to 400 us after a load change (p.52). Clearing a latched channel with DEN also needs DSEL pointing at that channel and held steady (p.37).
10. **Undervoltage auto-restart.** If VS dips below 1.8 to 3.1 V and recovers with IN high, the channel comes back ON after 2.5 to 7.5 ms (p.17, p.18). Far below our bus cut-off, so unlikely.
11. A load that back-feeds an OFF output (OUT above VS) conducts through the body diode, unprotected, and can heat the other channel into shutdown (p.23, p.24). Not expected with a camera, IR light or fan, but the outputs cannot be used as inputs.
12. Channels must not be paralleled (p.25).
13. Checked and inside limits: bus 14.6 V against 28 V abs max is 52% (rule 80%); 9.2 to 14.6 V is inside the 6 to 18 V full-spec range (p.9); "a few amps" against 7.5 A nominal per channel, 80% is 6 A (p.28); TJ about 82 C with 6 A on both channels on a 2s2p-like board (section 10); AEC-Q100 Grade 1, TJ -40 to 150 C (p.2, p.10); 3.3 V logic, high threshold 2.0 V max (p.14).
14. Unclear in the datasheet: Table 2 does not say which OUT pins belong to which channel; only the figure on p.5 does (12 to 14 = OUT0, 8 to 10 = OUT1). IL(NOM), IL(INV), the 25 C RDS(ON) and the 25 C / 150 C trip levels are "specified by design", not production tested (p.28, p.40). No ambient temperature range is stated, only TJ and the nominal current at TA = 85 C.

## 12. NOT FOUND
- Orderable part number, tape and reel quantity, MSL. Not in the datasheet. (LCSC C534830 is from the task, not the datasheet.)
- Operating ambient temperature range as such. Only TJ -40 to 150 C (p.10) and "AEC-Q100 Grade 1" (p.2).
- Overcurrent trip response time, and the time between the first 5 automatic retries.
- Any current-limit (as opposed to trip) value, or any way to adjust the trip.
- A power dissipation equation. Section 10 uses our own I^2 x R arithmetic.
- Capacitive-load switching data: maximum capacitance, inrush charts, slew rate into a capacitor.
- Pull-down resistance on the logic pins, and an explicit statement of the output state with a floating input. Only the 2 / 10 / 25 uA input current is given (p.14).
- Body diode forward voltage at amps-level current (only at 190 mA, 150 C, p.28).
- A layout guideline chapter, and any rule for the n.c. pins beyond "internally not bonded" (p.6).
- I2C: not applicable.
