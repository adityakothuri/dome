# BTS7008-1EPP (Infineon) : candidate substitute for TPS1HB08-Q1 in block B4 (B-pack port switch, one per port) and block B12 (input switch ahead of the 30 V Starlink boost)

Source: `refs/datasheets/bts7008-1epp.pdf`, "Infineon-BTS7008-1EPP-DS-v01_11-EN", Data Sheet Rev. 1.11, 2024-07-29, document reference Z8F65710205, 58 pages (text: `refs/datasheets/txt/bts7008-1epp.txt`)
Downloaded from: https://www.infineon.com/assets/row/public/documents/10/49/infineon-bts7008-1epp-datasheet-en.pdf
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. Lines marked "our arithmetic" are calculations done here from datasheet values, not datasheet statements. "Planned connection" entries are proposals for a part that is NOT yet approved: this file is input to the swap decision, not the decision.

Pages rendered and checked by eye: p.5 (pinout), p.12 (thermal graphs), p.32 and p.33 (overload threshold graphs), p.50 (application diagram), p.52 (package outline and land pattern).

## 1. Package and ordering
- Package: **PG-TSDSO-14** ("Thin (Slim) Dual Small Outline 14 pins"), marking 7008-1P (p.1, p.52). Earlier revisions called the same package PG-TSDSO-14-22 (p.55).
- 14 leads plus an **exposed pad on the bottom, and the exposed pad is VS (battery supply), not ground** (p.5, p.6).
- Dimensions from the rendered outline (p.52): body 4.9 +/-0.1 mm x 3.9 +/-0.1 mm, lead span 6 +/-0.2 mm, **pitch 0.65 mm**, lead width 0.25 +/-0.05 mm, height 1.15 mm max, standoff 0.05 +/-0.05 mm, exposed pad 4 +/-0.1 mm x 2.65 +/-0.1 mm.
- Land pattern (p.52, Figure 39): lead pads 0.45 mm x 1.31 mm on 0.65 mm pitch, pad rows 2.85 mm either side of the package centre (as dimensioned), exposed pad copper 4 mm x 2.65 mm, stencil for the pad split into two apertures (1.85 mm and 1.075 mm dimensions shown). Take the footprint from this figure.
- One device, one package in this datasheet. No variants.
- Qualification: "Qualified for automotive applications. Product validation according to AEC-Q100 Grade 1" (p.2). Green / RoHS, Pb-free (p.53).
- Temperature: junction -40 to +150 C, functional range and abs max (p.7, p.10). Storage -55 to +150 C (p.7).
- Orderable part number / tape and reel code: see section 12 (not in the datasheet).

## 2. Pin table (every pin, no gaps)
Pin numbers are from Table 2 "Pin Definition" (p.6), checked against the rendered pinout (p.5).

| Pin | Name | Type | Datasheet function (short, p.N) | Datasheet requirement (cap / resistor / pull / "do not float" / NC rule) | Planned connection on Dome A |
|---|---|---|---|---|---|
| 1 | GND | G | "Ground. Signal ground" (p.6) | RGND = 47 ohm between this pin and module ground (p.50, p.51). A resistive path to module ground is required for ReverseON to work (p.37). Abs max current +/-50 mA (p.7). Optional CVSGND 47 nF from VS to this pin, PCB placeholder recommended (p.51) | 47 ohm to board GND. Footprint for 47 nF to VS |
| 2 | IN | I | "Input Channel. Digital signal to switch ON the channel ('high' active)" (p.6) | "If not used: connect to GND pin or to module ground with resistor RIN = 4.7 kOhm" (p.6). Series RIN 4.7 k to the MCU (p.51). Threshold 0.8 / 1.3 / 2.0 V (p.14). Internal current sink 2 / 10 / 25 uA (p.14). Abs max is a current: -1 to +2 mA (p.7) | MCU GPIO through 4.7 k, plus an external pull-down to GND so the default is OFF (see section 6) |
| 3 | DEN | I | "Diagnostic Enable. Digital signal to enable device diagnosis ('high' active) and to clear the protection latch of channel" (p.6) | "If not used: connect to GND pin or to module ground with resistor RDEN = 4.7 kOhm" (p.6). Series RDEN 4.7 k (p.51). Same input structure and thresholds as IN (p.14) | MCU GPIO through 4.7 k, plus external pull-down. Keep LOW except when reading IS (DEN high costs 1.2 to 3 mA, section 5) |
| 4 | IS | O | "SENSE current output. Analog/digital signal for diagnosis" (p.6) | "If not used: left open" (p.6). RSENSE to module ground, must be higher than 820 ohm (or 400 ohm with central reverse-battery protection); typical 1.2 k (p.41). RC filter to the ADC, time constant at least 1 us (p.43). Abs max voltage -1.5 V to VS (p.7). **IS can rise to within 0.5 to 1 V of VS** (p.47) | RSENSE to GND, then series resistor + clamp to 3.3 V + RC into an MCU ADC pin (see concern 6) |
| 5 | n.c. | - | "Not connected, internally not bonded" (p.6) | No rule given beyond that (p.6) | Leave unconnected (solder pad only) |
| 6 | n.c. | - | "Not connected, internally not bonded" (p.6) | same | Leave unconnected |
| 7 | n.c. | - | "Not connected, internally not bonded" (p.6) | same | Leave unconnected |
| 8 | OUT | P | "Output. Protected high-side power output channel" (p.6) | "All output pins of the channel must be connected together on the PCB... PCB traces have to be designed to withstand the maximum current which can flow" (p.6). COUT 10 nF to GND for ESD (p.51) | Switched output: B4 port contact, or B12 boost input |
| 9 | OUT | P | same as pin 8 (p.6) | same | joined to pin 8 |
| 10 | OUT | P | same as pin 8 (p.6) | same | joined to pin 8 |
| 11 | n.c. | - | "Not connected, internally not bonded" (p.6) | No rule given (p.6). Sits between OUT pins 10 and 12 (p.5) | Leave unconnected |
| 12 | OUT | P | same as pin 8 (p.6) | same | joined to pin 8 |
| 13 | OUT | P | same as pin 8 (p.6) | same | joined to pin 8 |
| 14 | OUT | P | same as pin 8 (p.6) | same | joined to pin 8 |
| EP | VS | P | "Supply Voltage. Battery voltage" (exposed pad) (p.6) | CVS 100 nF from VS to module ground (p.50, p.51). The pad is the only VS connection and the thermal path (p.5, p.10) | VBAT copper pour with thermal vias. **Must not touch the GND pour** |

Counts: 6 OUT pins (8, 9, 10, 12, 13, 14), 4 n.c. (5, 6, 7, 11), GND, IN, DEN, IS, plus EP = VS. 14 + pad, no gaps.

## 3. Absolute maximum ratings (p.7, p.8, p.9)
TJ = -40 to +150 C, voltages with respect to ground. All "not subject to production test - specified by design" (p.8).

| Item | Min | Max | Note |
|---|---|---|---|
| VS supply voltage | -0.3 V | 28 V | (p.7) |
| Load dump VBAT(LD) | | 35 V | suppressed load dump per ISO 16750-2 (2010), Ri = 2 ohm (p.7) |
| Supply voltage for short circuit protection VBAT(SC) | 0 | 24 V | AEC-Q100-012 setup (p.7) |
| Reverse polarity -VBAT(REV) | | 16 V | t <= 2 min, TA = 25 C, setup of chapter 10 (p.7) |
| GND pin current | -50 mA | 50 mA | with RGND per chapter 10 (p.7) |
| IN, DEN pin current | -1 mA | 2 mA | "Maximum VDI to be considered for Latch-Up tests: 5.5 V" (p.7, p.8) |
| IN, DEN pin current, reverse battery | -1 mA | 10 mA | t <= 2 min (p.7) |
| IS pin voltage | -1.5 V | VS | at IIS = 10 uA (p.7) |
| IS pin current | -25 mA | IIS(SAT),MAX | (p.7) |
| Junction temperature | -40 C | 150 C | (p.7) |
| Storage temperature | -55 C | 150 C | (p.7) |
| ESD HBM all pins | -2 kV | 2 kV | OUT vs GND and VS connected: +/-4 kV (p.8) |
| ESD CDM | -500 V | 500 V | corner pins 1, 7, 8, 14: +/-750 V (p.8) |
| Single pulse energy EAS | | 70 mJ | IL = 2 x IL(NOM), TJ(0) = 150 C, VS = 28 V (p.9) |
| Repetitive energy EAR | | 17 mJ | IL = IL(NOM), TJ(0) = 85 C, VS = 13.5 V, 1M cycles (p.9) |
| Load current |IL| | | IL(OVL0),MAX | i.e. the overload trip level, 95 A (p.9, p.40) |

"Protection functions are not designed for continuous repetitive operation" (p.8).

## 4. Recommended operating conditions (p.9, p.10)
| Item | Min | Typ | Max | Note |
|---|---|---|---|---|
| VS(NOR), normal operation | 6 V | 13.5 V | 18 V | (p.9). All electrical tables are specified for VS = 6 to 18 V (p.14, p.18, p.26, p.39, p.47) |
| VS(EXT,LOW), lower extended | 3.1 V | | 6 V | "parameter deviations possible", protection still operative. Min is 3.1 V with VS falling, 4.1 V with VS rising (p.9, p.10) |
| VS(EXT,UP), upper extended | 18 V | | 28 V | "parameter deviations possible", protection still operative (p.10) |
| TJ | -40 C | | 150 C | (p.10) |

Our bus, 9.2 to 14.6 V, sits wholly inside the 6 to 18 V full-specification range.

## 5. Key electrical values we design with
Conditions unless noted: VS = 6 to 18 V, TJ = -40 to +150 C, typical at VS = 13.5 V, 25 C, test load 2.1 ohm (p.18, p.26).

**Supply and undervoltage**
- Undervoltage shutdown VS(UV), VS falling: 1.8 / 2.3 / 3.1 V (p.18). Minimum operating voltage VS(OP), VS rising: 2.0 / 3.0 / 4.1 V (p.18). Hysteresis 0.7 V typ (p.18).
- After an undervoltage, restart is delayed by tDELAY(UV) = 2.5 / 5 / 7.5 ms (p.17, p.18). The channel comes back ON by itself when VS recovers and IN is still high (p.17).
- Off-mode supply current IVS(OFF), IN = DEN = low, VS = 18 V, VOUT = 0: 0.01 typ / 0.3 uA max at TJ <= 85 C; 1 typ / 8 uA max at 150 C (p.19).
- Operating current, channel ON with DEN high, IGND(ON_D): 2 typ / 3 mA max (p.19). In ON mode with DEN low the consumption is specified as "IGND(ON_D) + IIS(OFF)" (p.16).
- Operating current, channel OFF with DEN high, IGND(OFF_D): 1.2 typ / 1.8 mA max (p.19).

**Power stage**
- RDS(ON): 8.8 mOhm typ at 25 C (by design); 16 mOhm max at 150 C; 20 mOhm max at 150 C in cranking (VS = 3.1 V) (p.27).
- Nominal load current IL(NOM): 11 A typ, at TA = 85 C, TJ <= 150 C, specified by design (p.28). Front page: "Suitable for driving 11 A resistive, inductive and capacitive loads" (p.1).
- Output leakage, OFF, VOUT = 0 V: 0.01 typ / 0.3 uA max at <= 85 C; 8 uA max at 150 C (p.28).
- Clamp VDS(CLAMP): 33 / 36.5 / 42 V at -40 C; 35 / 38 / 44 V at >= 25 C (p.26). VS(CLAMP) has the same numbers (p.39).
- Switching (VS = 13.5 V, resistive load): switch-on delay 10 / 70 / 130 us; switch-off delay 10 / 50 / 160 us; tON 50 / 130 / 210 us; tOFF 30 / 100 / 220 us (p.26). **Slew rate, on and off: 0.16 / 0.27 / 0.39 V/us** (p.27). Switch-on energy 1.5 mJ typ, switch-off 1.65 mJ typ at VS = 18 V (p.29).
- Harness inductance: handles up to 10 uH at IL(NOM); above that an external suppressor diode (DZ2) is recommended (p.38).

**Overcurrent / short circuit: FIXED trip, not adjustable, no current limiting**
- Feature list: "Overcurrent protection (tripping) with Intelligent Latch" (p.2). There is no pin or resistor to set the level (p.6). When IL >= IL(OVL) "the channel is switched OFF" (p.33).
- Overload detection current IL(OVL0), applies when VDS < 13 V, measured at dI/dt = 0.4 A/us (p.32, p.40):

| TJ | Min | Typ | Max |
|---|---|---|---|
| -40 C | 69 A | 78.5 A | 95 A |
| 25 C | 67 A | 77.5 A | 95 A |
| 150 C | 57 A | 67 A | 85 A |

- IL(OVL1), applies when VDS > 22 V: 49 A typ (p.32, p.40). Between 13 V and 22 V the threshold slides between the two (graph, p.32: flat at 1.0 up to about 15 V, falling to 0.6 at 20 V). Jump-start level IL(OVL_JS) 49 A typ applies only when VS >= VS(JS) = 20.5 / 22.5 / 24.5 V (p.33, p.39, p.40).
- Typical IL(OVL0) is about constant up to TJ = +75 C, then falls to about 0.85 of the -40 C value at 150 C (p.32, graph p.33).
- **Latch strategy: no automatic retry.** "In case of fault condition the output stage latches OFF" (p.34). Any overtemperature or overload event switches the channel OFF and sets the internal latch to 1 (p.34).
- How to clear: (1) hold IN low for longer than tDELAY(LR) = 40 / 70 / 100 ms; setting IN high during that time restarts the timer (p.34, p.39). (2) Or, with IN low, pulse DEN high then low for longer than tDEN(LR) = 50 / 100 / 150 us (p.34, p.39). The channel restarts only if IL < 50 mA and temperature is back inside limits (p.34).
- Overtemperature: absolute shutdown TJ(ABS) 150 / 175 / 200 C, hysteresis 30 K typ; dynamic (temperature swing) TJ(DYN) 80 K typ (p.39).
- **When protection is NOT active:** in OFF mode "No Overtemperature, Overload protection mechanism and no diagnosis function is active" (p.16). Overtemperature and overload protections work in ON or ON_Diag mode "but not during InverseON and ReverseON function" (p.30). "No protection mechanism like Overtemperature or Overload protection is active during applied Inverse Currents" (p.24).

**Logic inputs IN, DEN**
- "The input circuitry is compatible with 3.3V and 5V microcontroller" (p.13).
- Threshold VDI(TH): 0.8 / 1.3 / 2.0 V, hysteresis 0.25 V typ (p.14). So low is guaranteed below 0.8 V and high above 2.0 V.
- Input current, into the pin: 2 / 10 / 25 uA at VDI = 2 V, and 2 / 10 / 25 uA at VDI = 0.8 V (p.14). Figure 11 draws this as a current source from the pin to GND (p.13). No pull-down resistance value is given, only this current.
- Input clamp: 7 V typ at 1 mA; 6.5 / 7.5 / 8.5 V at 2 mA (p.14).

**Current sense (IS)**
- kILIS = IL / IIS (p.42). Sense resistor equation (our arithmetic from that definition): VIS = RSENSE x IL / kILIS.
- kILIS and accuracy across the range (p.49):

| IL | kILIS typ | Tolerance |
|---|---|---|
| 20 mA | 15400 | +/-46.5% |
| 100 mA | 15400 | +/-25.5% |
| 250 mA | 15400 | +/-16.5% |
| 1 A | 14800 | +/-12.5% |
| 2.8 A | 14800 | +/-5.3% |
| 5.5 A | 14800 | +/-4.7% |
| 10 A | 14800 | +/-4.3% (by design) |

- After a one-point calibration at 25 C: +/-4% over 2.8 to 10 A (calibrated at 5.5 A); +/-20% over 20 to 250 mA (calibrated at 100 mA) (p.43, p.49).
- Sense saturation current IIS(SAT): 4.4 mA min, 15 mA max, with VS - VIS >= 2 V (p.47).
- **Fault current on IS, IIS(FAULT): 4.4 / 5.5 / 10 mA** (p.48). Present whenever the latch is set and DEN is high, in ON or OFF state (p.44).
- Open-load-in-OFF current IIS(OLOFF): 1.8 / 2.5 / 3.5 mA, given when the channel is OFF, DEN is high and VDS <= VDS(OLOFF) = 1.3 / 1.8 / 2.3 V (p.44, p.48). Needs settling time tIS(OLOFF)_D 70 / 185 / 300 us after IN falls (p.48).
- IS headroom: VS - VIS saturation 0.5 typ / 1 V max (p.47). So IS can sit up to within 0.5 V of VS.
- IS leakage: 0.01 typ / 0.5 uA max with DEN low; 0.2 typ / 1 uA max with DEN high and no load (p.47). With DEN low IS is high impedance (p.41).
- Sense settling after DEN rises: 5 typ / 40 us max; disable time 5 / 20 us (p.48).
- IS during inverse current (VOUT > VS): channel ON gives IIS = IIS(EN), i.e. no current reading; channel OFF with DEN high gives IIS(OLOFF) (p.42).
- Do not share one RSENSE between devices supplied from different battery feeds (p.41).

**Reverse / inverse behaviour**
- OUT above VS, channel OFF: "the current flows through the intrinsic body diode generating high power losses therefore an increase of overall device temperature" (p.23). Body diode voltage |VDS(DIODE)|: 550 typ / 700 mV max at IL = -190 mA, TJ = 150 C (p.28).
- OUT above VS, channel ON: conducts backwards through the FET, RDS(INV) 8.9 mOhm typ at 25 C, 20 mOhm max at 150 C (at IL = -4 A, DEN low) (p.28). Inverse current capability IL(INV): -11 A typ, by design (p.28). "The channel remains in ON or OFF state as long as |IL| < |IL(INV)|" and InverseON lets it be switched ON during inverse current under the same condition (p.23).
- Reverse battery (VS negative with respect to GND): ReverseON switches the output stage ON to cut dissipation; RDS(REV) 19 mOhm typ at 25 C, 32 mOhm max at 150 C (p.28, p.37). "The reverse current through the output stage must be limited by the connected load." Logic-pin current must be limited by the external resistors (p.37). Limit: 16 V for <= 2 min at 25 C (p.7). GND-to-VS breakdown in reverse battery: 16 V min, 30 V max at 7 mA (p.18).
- Loss of ground: "it is recommended to have a resistor connected between any Digital Input pin and the microcontroller to ensure a channel switch OFF". Note: a digital input pulled to ground gives "a parasitic ground path... which could keep the device operational during loss of device ground" (p.38).
- Loss of battery / loss of load: no effect on robustness with resistive load and harness (p.38).

## 6. Default state at power-up / with enable low or floating
- IN is active high: IN low = channel OFF (p.6, truth table p.15). IN = DEN = low is OFF mode, lowest current (p.15, p.16).
- VS below VS(OP): the undervoltage circuit "prevents the activation of the power output stage" (p.15).
- With IN already high when VS rises above VS(OP), the channel switches ON immediately, with no tDELAY(UV) wait (p.17). So the output state at power-up is whatever IN is.
- Internal pull: IN and DEN each sink 2 / 10 / 25 uA to GND (p.13 figure, p.14). The datasheet gives no resistance and does **not** say in words that a floating input is read as low. Its only instruction is for unused pins: tie to GND through 4.7 k (p.6, p.13).
- MCU pin floating or MCU unpowered: nothing drives the pin high, the internal sink (min 2 uA) pulls toward GND. That is weak. Fit an external pull-down on each input to guarantee OFF (our recommendation; the datasheet's own "not used" value is 4.7 k, p.6).
- Our arithmetic for the pull-down value with the 4.7 k series resistor: the divider must still give more than 2.0 V at the pin from a 3.3 V GPIO. A pull-down on the IC side must be above 7.3 k; 47 k gives 3.0 V, 100 k gives 3.15 V. Placing the pull-down on the MCU side of the 4.7 k avoids the divider altogether.

## 7. I2C (if any)
None. Control is by the IN and DEN logic pins, read-back by the analogue IS pin (p.6).

## 8. Reference schematic and design procedure
Typical application: Figure 37 (p.50), same as Figure 1 (p.1). Component values, Table 22 (p.51):

| Ref | Value | Where (rendered p.50) | Purpose (p.51) |
|---|---|---|---|
| RIN | 4.7 k | series, MCU GPIO to IN | protects MCU in overvoltage / reverse polarity; "necessary to switch OFF... output during Loss of Ground" |
| RDEN | 4.7 k | series, MCU GPIO to DEN | same |
| RGND | 47 ohm | device GND pin to module ground | protection in overvoltage and loss of battery with inductive loads |
| CVS | 100 nF | VS to module ground | filters spikes on the battery line |
| CVSGND | 47 nF (optional) | VS to device GND pin | buffer for fast transients; needed if retries after an overload-induced VS undervoltage misbehave (P_4.3.0.7, p.9). "A placeholder on PCB layout is recommended" |
| COUT | 10 nF | OUT to ground | ESD and BCI protection of the output |
| RSENSE | 1.2 k | IS to ground | sense resistor |
| RIS_PROT | 4.7 k (optional) | series from IS toward the ADC | protection in overvoltage, reverse polarity, loss of ground; "to be tuned according to microcontroller specifications" |
| DZ1 | 7 V Zener (optional) | ADC-side node to ground | protects the MCU during overvoltage |
| RADC | 4.7 k | series into the ADC pin | protects the ADC input |
| CSENSE | 220 pF | ADC pin to ground | filtering; (RADC + RIS_PROT) x CSENSE longer than 1 us recommended |
| DZ2 | 33 V TVS | VBAT to ground at the supply entry | overvoltage, and loss of battery with inductive load |
| CVS2 | no value given | at the VBAT connector | filter / buffer |
| RPD | 47 k (optional) | OUT to ground | output pull-down for open-load / short-to-VS diagnosis in OFF |
| ROL + T1 | 1.5 k + BC807 (optional) | switched pull-up, VS to OUT | open load in OFF diagnosis |

Design equations the datasheet gives:
- Current sense: kILIS = IL / IIS (p.42). RSENSE must be higher than 820 ohm (or 400 ohm with central reverse-battery protection) (p.41).
- Inductive turn-off energy: Equation 7.1 (p.22), limits EAS / EAR in section 3.
- No equation for capacitive-load inrush, and no power-dissipation equation (see section 12).

Our arithmetic for Dome A (not datasheet statements):
- IS at 7 A with RSENSE = 1.2 k: 7 / 14800 = 0.473 mA, so 0.57 V, tolerance about +/-4.7% (5.5 A row). At 1 A: 0.081 V, +/-12.5%.
- IS in fault with RSENSE = 1.2 k: 4.4 to 10 mA would be 5.3 to 12 V, capped only by VS minus 0.5 to 1 V. With the minimum allowed 820 ohm: 3.6 to 8.2 V.
- Inrush when switching into capacitance C, taking the resistive-load slew rate as the dV/dt: I = C x dV/dt. 47 uF: 7.5 A min-slew, 12.7 A typ, 18.3 A max. 100 uF: 16 / 27 / 39 A. Trip-free limit against the 57 A hot minimum trip: about 146 uF at the 0.39 V/us maximum slew.

## 9. Layout guidelines (in the maker's priority order)
The datasheet has no layout chapter. What it does state:
1. All OUT pins must be joined on the PCB, and the traces sized for "the maximum current which can flow" (p.6).
2. The exposed pad is VS (p.6). The thermal figures assume a thermal via array under the exposed pad into the first inner copper layer (p.10, p.11).
3. CVSGND: leave a PCB placeholder (p.51).
4. Land pattern and stencil: Figure 39 (p.52).

## 10. Thermal (p.10, p.12)
- RthJA 33.7 K/W typ on a JEDEC 2s2p board (76.2 x 114.3 x 1.5 mm, 70 um outer / 35 um inner copper, vias under the pad), simulated at TA = 105 C with 1 W (p.10).
- RthJC 2.6 typ / 4.4 K/W max, at the exposed pad. PsiJTOP 3 typ / 5 K/W max (p.10).
- On a single-layer (1s0p) board, read from the graph on p.12: about 121 K/W with footprint only, about 51 K/W with 300 mm2 of cooling copper, about 42 K/W with 600 mm2.
- The datasheet gives no dissipation formula. Our arithmetic, conduction loss P = IL^2 x RDS(ON) plus VS x IGND:
  - 7 A, 16 mOhm (150 C max): 0.784 W. Plus 14.6 V x 3 mA = 0.044 W. Total 0.83 W.
  - 7 A, 8.8 mOhm (25 C typ): 0.43 W.
  - Rise at 0.83 W on 33.7 K/W: 28 K, so TJ about 73 C at 45 C ambient. That is 77 K below the 150 C limit (rule: at least 20 K).
  - Same 0.83 W on footprint-only copper (about 121 K/W): 100 K rise, TJ about 145 C. Fails the rule. The VS pad needs real copper.
  - Voltage drop at 7 A: 62 mV typ, 112 mV worst case.
  - 80% current rule: 0.8 x 11 A = 8.8 A, above our 7 A.

## 11. CONCERNS for Dome A
1. **B4: one device cannot block pack-to-bus current when OFF.** With VS on the bus and OUT on the port, a pack higher than the bus conducts through the body diode with the switch OFF (p.23); diode drop 0.55 typ / 0.7 V max at only 190 mA, 150 C (p.28). The SPEC wants connection only within about 0.2 V; this part cannot enforce that in the pack-higher direction. A full pack (14.6 V) on a low bus (say 10.5 V) will drive current the switch cannot stop. Pack lower than bus is blocked (leakage 0.3 uA max at <= 85 C, p.28).
2. **B4: that body-diode current is unprotected and hot.** In OFF mode no overtemperature or overload protection is active (p.16), and none is active during inverse current (p.24). Our arithmetic: 7 A x at least 0.55 V = at least 3.9 W, about 130 K rise on 33.7 K/W, so the junction passes 150 C at 45 C ambient. The diode voltage at 7 A is not specified.
3. **B4: "contacts dead when off" holds in only one orientation, and that orientation has concern 1.** VS = bus, OUT = contact: contact is dead with no pack (leakage 0.3 uA max, p.28), provided the optional ROL / T1 pull-up is not fitted (p.51). Flipped (VS = contact, OUT = bus), the body diode feeds bus voltage minus about 0.6 V to the contact (p.23). So a single BTS7008-1EPP gives dead contacts or reverse blocking, not both. Back-to-back use of two devices is not described in the datasheet.
4. **B4: the normal direction of use (pack discharging into the bus) is "inverse current" for this part.** Capability -11 A typ, by design only (p.28); our 7 A is 64% of that. In that direction there is no overload or overtemperature protection (p.24, p.30) and no current reading (IIS = IIS(EN), at most 1 uA, p.42, p.47). Current sense and protection only work for bus-to-pack (charging) current.
5. **Overcurrent trip is fixed at 57 to 95 A (67 / 77.5 / 95 A at 25 C) and it is a trip, not a limit** (p.33, p.40). That is 3.8 to 6.3 times our 15 A fuse and battery-side copper rating, and 8 to 13 times the 7.3 A B-pack polyswitch. The SPEC line for B4, "Current-limits a short", is not met. Below 57 A the switch does nothing until thermal shutdown (150 C min, or an 80 K swing, p.39). If the pack BMS or fuse limits the fault below 57 A the switch never trips. The datasheet gives no trip response time (see section 12).
6. **IS fault signal overdrives a 3.3 V ADC.** Fault current 4.4 to 10 mA (p.48) through any permitted RSENSE (above 820 ohm, p.41) is at least 3.6 V, and IS can rise to VS minus 0.5 to 1 V, so about 14 V on our bus (p.47). The suggested 7 V Zener (p.51) is for 5 V logic. A series resistor and a clamp to 3.3 V are needed.
7. **Exposed pad is VS, not GND** (p.6). Tying it to the ground pour, the usual habit, is a dead short across the battery. The heat-spreading copper must be a VBAT island.
8. **Default OFF relies on a weak internal sink.** 2 uA min, 25 uA max (p.14); no resistor value and no written statement that floating means OFF. External pull-downs on IN and DEN are needed, sized so the 4.7 k series resistor still gives more than 2.0 V at the pin (section 6).
9. **After a trip the part stays latched** until IN is low for more than 100 ms (max) or DEN is pulsed for more than 150 us (max) with IN low (p.34, p.39). Firmware must handle this. There is no automatic retry.
10. **Quiescent current against the 1 mA idle budget.** OFF: 0.3 uA max at <= 85 C per device (p.19), fine. ON: 2 typ / 3 mA max each (p.16, p.19). DEN high with channel OFF: 1.2 typ / 1.8 mA max (p.19), which alone exceeds the 1 mA budget if DEN is left high in idle.
11. **B12: inrush into the boost input capacitance has no limiter other than the slew rate** (0.16 to 0.39 V/us, p.27). Our arithmetic: 18 A peak worst case for 47 uF, 39 A for 100 uF; tripping risk begins around 146 uF. The slew figure is for a 2.1 ohm resistive load (p.26); behaviour with a capacitive load is not characterised in the datasheet. An OFF boost also passes VBAT to its output capacitors (SPEC B12), so that capacitance charges through the inductor too.
12. **B12: undervoltage auto-restart.** If the bus dips below 1.8 to 3.1 V and recovers with IN high, the channel turns back ON by itself after 2.5 to 7.5 ms (p.17, p.18). Our bus cut-off is far above this, so unlikely, but the behaviour is not a latch.
13. Checked and inside limits: bus 14.6 V against 28 V abs max is 52% (rule 80%); 9.2 to 14.6 V is inside the 6 to 18 V full-spec range (p.9); 7 A is 64% of the 11 A nominal (rule 80%); TJ about 73 C at 7 A on a 2s2p-like board (section 10); AEC-Q100 Grade 1 and TJ -40 to 150 C (p.2, p.10); 3.3 V logic, high threshold 2.0 V max (p.14).
14. Unclear in the datasheet: IL(NOM), IL(INV), the 25 C RDS(ON) and the 25 C / 150 C trip levels are "specified by design", not production tested (p.28, p.40). No ambient temperature range is stated, only TJ and the nominal current at TA = 85 C.

## 12. NOT FOUND
- Orderable part number, tape and reel quantity, MSL. Not in the datasheet. (LCSC C534828 is from the task, not the datasheet.)
- Operating ambient temperature range as such. Only TJ -40 to 150 C (p.10) and "AEC-Q100 Grade 1" (p.2).
- Overcurrent trip response time (delay from IL >= IL(OVL) to switch-off).
- Any current-limit (as opposed to trip) value, or any way to adjust the trip.
- A power dissipation equation. Section 10 uses our own I^2 x R arithmetic.
- Capacitive-load switching data: maximum capacitance, inrush charts, slew rate into a capacitor.
- Pull-down resistance on IN / DEN, and an explicit statement of the output state with a floating input. Only the 2 / 10 / 25 uA input current is given (p.14).
- Body diode forward voltage at amps-level current (only at 190 mA, 150 C, p.28), and any continuous rating for body-diode conduction.
- Behaviour when inverse current exceeds |IL(INV)|.
- Abs max for OUT below ground in DC (for example a reversed pack on the port); only the VDS clamp is given (p.26).
- A layout guideline chapter, and any rule for the n.c. pins beyond "internally not bonded" (p.6).
- I2C: not applicable.
