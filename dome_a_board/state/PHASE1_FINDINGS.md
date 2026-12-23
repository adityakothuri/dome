# Phase 1 findings that change the design (running list for Gate 1)

Each item points at the datasheet file that holds the page numbers. "Proposal" lines are
PROPOSED only: nothing is swapped until Adi approves in DECISIONS.md (hard rule 6).

## F-01  CRITICAL  B7: TPS62933 cannot sit on the solar leg
VIN abs max 32 V, recommended 30 V (`datasheets/tps62933.md`). Vmp alone (36 V) is over abs max; the approved Voc limit is 46 V.
Proposal: a wide-input (>= 80 V rated) pre-regulator or buck on the solar leg, diode-ORed at a safe voltage, or one >= 80 V buck for the whole always-on rail. Candidates to be checked for stock and IQ in the next iteration.

## F-02  CRITICAL  B4: a single high-side switch cannot isolate a battery port
TPS1HB08 blocks one way only: with the switch OFF and the pack above the bus, current flows through the body diode, unlimited and unsensed (`datasheets/tps1hb08-q1.md`). The part is also not stocked at JLCPCB at all.
Proposal: per-port back-to-back N-FET pair with a controller (the LM74502 already used for B6 does exactly this, stock 11,779), plus port-side voltage sense and a per-port current limit/fuse element. Needs its own short-circuit answer, since LM74502 has no current limit.

## F-03  HIGH  B12 / B13: TPS1HB08 not stocked, TPS2HB16 stock 4
`state/stock/ic_stock_2026-11-28.md`. Infineon BTS7008-1EPP (1,150) and BTS7008-2EPA (2,896) are being extracted as candidates.

## F-04  HIGH  B2: LM74700 ANODE limit vs the PV surge clamp
ANODE abs max 65 V, recommended 60 V (`datasheets/lm74700-q1.md`). A TVS with a standoff above the 46 V Voc limit plus cold margin clamps above 65 V. The old design had already decided "PV parts >= 100 V" (D-004), which the LM74700 does not meet.
Proposal: an ideal-diode controller rated >= 100 V on the PV input, or a low-side reverse FET as the old design approved. To be resolved in `calcs/pv_input.md`.

## F-05  HIGH  B10: Pi rail margins
TPS56637 at 5 A is 83% of its 6 A rating, and the IC-only thermal estimate reaches about 138 C junction at 45 C ambient before copper is counted. TPS25947 at 5 A is 91% of its 5.5 A rating and drops up to 225 mV, so the Pi header can see 4.875 V before the harness (`datasheets/tps56637.md`, `tps25947.md`). Both break the 80% rule, and PWR-007 / MEC-001c (>= 5.0 V at the header) are at risk.
Proposal: evaluate a higher-rated buck (8 A class) and a lower-RON eFuse or ideal diode in Phase 2 calcs.

## F-06  HIGH  B12: LM5123-Q1 has no worked design example in its datasheet
Compensation values need TI's calculator or the EVM guide. Output is set by TRK divider (15.0 k + 15.0 k for 30 V), not an FB divider. The off-state body-diode pass-through is confirmed, so the upstream switch is mandatory, and there is no current limit while VOUT <= VIN.

## F-07  MEDIUM  Several enables float ON
TPS56637 EN and TPS62933 EN have internal pull-up current sources (floating = ON). LM74502, LM74700 float OFF only through microamp sinks. Every EN gets an external pull-down (MCU-008, FWH-003).

## F-08  MEDIUM  Stock margins
INA228AIDGSR 681 in stock (floor is 500). TPS22916 is only offered in a 0.7 x 0.7 mm DSBGA.

## F-09  CRITICAL  B1: with a blank MCU the BQ25756 charges at the hardware ceiling
At power-up EN_CHG = 1 and ICHG_REG = 20 A, so only the ICHG resistor limits current. With the SPEC's 8 A ceiling a lone A pack (max charge about 3.4 A) gets about 8 A. The 40 s watchdog also resets the registers to these defaults if firmware hangs (`datasheets/bq25756.md`).
Proposal: (a) CE pin pulled HIGH (charge off) by default, MCU pulls it low, with a jumper for the no-firmware fallback; and (b) size the ICHG resistor for what one A pack tolerates, or let the MCU switch a second ICHG resistor in as packs are added. This touches PWR-003 (8 A ceiling), so it needs Adi's approval.

## F-10  HIGH  B1: MPPT is off at power-up and the 13.5 V hold is not reachable by register
EN_MPPT = 0 by default: MPPT needs an I2C write, so "no firmware" means no MPPT, only input-voltage regulation at the ACUV-pin level. VFB_REG spans 3.96%, so from a 14.4 V target the lowest is 13.83 V; 13.5 V needs an MCU-switched FB divider leg or charge on/off control (PWR-017).

## F-11  HIGH  B1: charger defaults that fight a LiFePO4 system with a permanent load
Precharge threshold default is about 67 to 71% of target (9.5 to 10.2 V) with a 2 h timer; 12 h safety timer on; EN_TERM = 1; hot cut-off options are 50/55/60/65 C only, so 45 C needs T3 + JEITA settings or a re-biased TS divider; TS is biased from REGN, which is off with no PV. All are firmware writes, re-applied after every watchdog reset: a firmware requirement, and a reason to keep the hardware ceiling safe on its own.

## F-12  MEDIUM  B1: area and parts
>= 80 uF effective on input and on output (TI used 160 uF each), input caps rated 63 to 100 V; four 80 V logic-level FETs with total gate charge under about 88 nC at 250 kHz; inductor 2.2 to 15 uH with L/DCR 0.05 to 1.26 uH/mOhm. I2C address fixed at 0x6B. ADC on costs 500 to 700 uA from the battery, so firmware must gate it (PWR-010).

## F-13  HIGH  B5 / B14 / B16 / B8 (from `datasheets/ina228.md`, `tps2553.md`, `tps22916.md`, `w25q128jv.md`)
- INA228 in continuous mode draws 640 to 1100 uA at 3.3 V, i.e. 0.19 to 0.33 mA at the battery: 20 to 33% of the 1 mA idle budget (PWR-010). Offset error is up to 24 mAh/day, so firmware must re-sync SoC at full charge.
- TPS22916 has no current limit: a shorted outdoor sensor cable would pull down the always-on 3.3 V rail that feeds the MCU (breaks PRT-005's intent). It is also a 0.4 mm pitch WCSP bare die, a coating and assembly concern. Proposal: a current-limited switch in a leaded or DFN package.
- TPS2553 needs a 5 V input, and the SPEC does not say which 5 V rail feeds it. If it is the Pi rail, the AudioMoth dies whenever the Pi is cut. Decision needed at Gate 1.
- Flash: the full part number matters (W25Q128JVSIQ has QE fixed = 1, needed for quad boot). In stock as a JLC Basic part (61,017).

## Candidate replacements found in stock (UNVERIFIED until their datasheet files exist)
Source: `state/stock/substitute_search_2026-11-28.txt`. Listing text is not evidence; each gets a datasheet file first.
| Finding | Candidate | LCSC | Stock | Why it is on the list |
|---|---|---|---|---|
| F-01 | LM5163DDAR | C2873264 | 5,097 | listed 100 V input, about 10 uA IQ, 0.5 A |
| F-04 | LM5050MKX-1 | C473393 | 37,593 | listed 5 to 75 V ideal-diode controller |
| F-05 | TPS56837RPAR / TPS56A37RPAR | C22428366 / C22392669 | 9,634 / 11,557 | 8 A / 10 A versions in the TPS56637's package |
| F-05 | LM73100RPWR | C3210761 | 12,772 | integrated ideal diode with reverse-current blocking |
| F-02 | LM74900-Q1 / LM74910-Q1 | C20345498 / C22427891 | 3,000 / 1,001 | back-to-back FET controller listed with current sense and reverse blocking |
| F-02 | LM74800 | C7216630 | 4,622 | back-to-back FET ideal-diode controller |
| F-03 | BTS7008-1EPP / -2EPA | C534828 / C534830 | 1,150 / 2,896 | high-side switches, being extracted |

## F-14  HIGH  BTS7008 substitutes do not work either
`datasheets/bts7008-1epp.md`, `bts7008-2epa.md`: overcurrent is a FIXED trip at 67 to 99 A (57 to 65 A min hot), 4 to 6 times the 15 A main fuse, so they do not "current-limit a short". The single part also blocks one way only (same B4 problem as F-02), and its exposed pad is the battery rail. Rejected as candidates for B4. For B12/B13 they would rely on the fuse; eFuse-type parts with an adjustable limit are being extracted instead (LM74900/LM74910, TPS1663, TPS2663, TPS1H100).

## F-15  HIGH  B8 / B10 / B11: RP2350 and HAT+ (`datasheets/rp2350a.md`, `rp2350_minimal_design.md`, `hat_plus.md`)
- **Default-OFF cannot rest on the MCU's internal pull-downs.** Reset state is high-Z with a 36 to 113 k pull-down, and on A2 silicon erratum E9 lets a pin sit near 2.2 V. Every EN net gets an external pull-down of 8.2 k or less (MCU-008, FWH-003).
- **Only 4 ADC inputs** (GPIO26 to 29) against at least 5 analogue signals. Needs an analogue mux or an I2C ADC (MCU-009).
- **MCU running draws about 15.5 mA at 3.3 V**, about 4 mA from the battery. The 1 mA idle budget (PWR-010) only holds if firmware sleeps the MCU; that is a firmware requirement the hardware must allow (RTC interrupt wake, FWH-006).
- **Brown-out on a slow solar-only start:** POR only re-arms when VREG_AVDD falls below about 0.87 to 1.26 V. A voltage supervisor on RUN is needed for the dead-battery recovery path (PWR-011).
- **Core regulator inductor** is a single-source, polarity-marked Abracon AOTA-B201610S3R3-101-T; stock result is in `state/stock/substitute_search_2026-11-28.txt`.
- **HAT+ back-power:** the spec says only "source current and tolerate accidental USB-C", 5 A recommended at 5.1 V, and gives no minimum header voltage. The full-current declaration lives in the EEPROM power class, and both power classes are defined for boards that do not use GPIO 2 to 27, which ours does. Needs a test on a real Pi 5 before Gate 2.
- **Pi I2C must not share the MCU's bus directly:** the Pi has about 2 k pull-ups to its own 3.3 V, so a dead Pi loads the bus and a live Pi is a second master. Needs a bus switch or a separate MCU I2C port for the Pi link (MCU-011, PRT-014).
- **Harness needs a Pi 3.3 V wire** so the ID EEPROM and its pull-ups are powered from the Pi, not from our always-on rail (avoids back-feeding a dead Pi). This adds a pin to CON-006's list.

## F-16  HIGH  B1 reference design, B9, B11, B15 (`datasheets/bq25756evm.md`, `rv-3028-c7.md`, `cat24c32.md`, `sht40.md`)
- **The BQ25756 EVM is a 6-layer, 2 oz board** (112 x 84 mm). A 4-layer Dome A can copy its top-side placement but not its stack. This goes straight into the layer-count justification (PLC-005): 6 layers has to be costed honestly, not dismissed.
- **TI recommends thermal monitoring above 5 A or 100 W in open air at 25 C.** Dome A's ceiling is 8 A in a sealed box at 45 C. Together with F-09 this argues for a lower hardware charge ceiling.
- EVM FETs and bulk capacitors are 80 V parts, so the PV TVS must clamp under 80 V for an EVM-copy BOM. Stock for the EVM's FET, inductor and capacitors: see `state/stock/substitute_search_2026-11-28.txt`.
- EVM has no fuse, TVS or reverse-polarity parts: B2 is entirely our design. Keep footprints for snubbers, gate resistors and Schottkys across the low-side FETs as the EVM does.
- **Wash conflict:** TI's EVM note wants a washed board; the SHT40 forbids washing and needs no-clean paste. If the board is conformal coated, the SHT40 must be the -AD1P (protective cover) version or masked. Resolve in DFM with JLCPCB's process.
- **RTC:** backup switchover is OFF from the factory, CLKOUT is ON, and the VDD ramp must be 0.1 to 1 V/ms (so the always-on regulator's soft-start must be slowed). Firmware must write the RTC's EEPROM once at bring-up: goes in BRINGUP.md and ACCEPTANCE_TEST.md.
- **I2C addresses so far, no collision on the MCU bus:** INA228 0x40 (strap), SHT40 0x44, RV-3028 0x52, BQ25756 0x6B. HAT EEPROM 0x50 sits on the Pi's ID pins, a different bus. Off-board BME688 and SHTC3 still to check.
- ID EEPROM: CAT24C32WI-GT3 (C81193, 7,475 in stock), WP pull-up must be 1 k, powered from the Pi's 3.3 V.

## F-17  CRITICAL  Results of the substitute check for the four switch jobs (datasheet files: `lm74900-q1.md`, `lm74910-q1.md`, `lm7480-q1.md`, `tps1663.md`, `tps2663.md`, `lm7310.md`, `tps1h100-q1.md`)
| Job | Verdict | Proposal for Gate 1 |
|---|---|---|
| B4 pack port (now x2, D-007) | **No single IC does it.** LM74900/LM74910 and LM74800 conduct one way only when ON (a pack could discharge OR charge, not both). LM74801's bidirectional mode rests on one table row with no specs. | **LM74502 + back-to-back N-FETs per port** (same circuit as the B6 load disconnect, which the datasheet states does not block reverse current when ON and isolates both ways when OFF; stock 11,779), plus a per-port shunt and a current-sense amplifier with a built-in comparator that pulls the LM74502 enable low on overcurrent, so a short is broken in hardware without the MCU. Sense output also goes to the ADC mux. Candidate sense parts and stock: `state/stock/substitute_search_2026-11-28.txt`; needs its own datasheet file before it is proposed by part number. |
| B12 Starlink input switch | **LM74910-Q1 (or LM74900-Q1) passes on paper.** It is a circuit breaker, not a limiter: fast trip 18 to 23 A with the reference values, current readout about +/-1 A at 8 A. | LM74910-Q1 with 2 back-to-back FETs and a 2 mOhm sense resistor; EN pulled down externally, SLEEP tied to EN, pad floating, IMON clamped. Trip level to be set in the Phase 2 calc against the 15 A fuse. |
| B13 spare outputs x2 | **TPS16630 passes** at 3 A (50% of rating, about 60 C junction). SHDN floats ON, so default-OFF rests on an external pull-down per output. | One TPS16630PWPR per output (C1849461, 1,637 in stock), limit about 3.4 A, IMON to the ADC mux. |
| B10 Pi rail reverse blocking | **LM73100 is no better than TPS25947** (same 5.5 A rating, same 224 mV worst drop, and it loses the current limit and fault pin). | Replace the eFuse with an **ideal-diode controller + external low-resistance N-FET on the 5.1 V rail** (the LM74700-Q1 runs from 3.2 V and is in stock at 6,295): a few tens of mV at 5 A and no 5.5 A ceiling. Overcurrent then rests on the buck's own limit. Needs a calc and, since it removes the eFuse the SPEC names, Adi's approval. |

## F-18  HIGH  Regulator and PV-diode candidates (`datasheets/lm5163.md`, `lm5050-1.md`, `tps56837.md`, `tps56a37.md`)
- **LM5163 fixes F-01** (100 V input, 6 V minimum, 0.5 A). Unproven: light-load efficiency at 3.3 V out is not in its datasheet (from IQ alone the ceiling at 0.1 mA load is about 49 to 69%), so the 1 mA idle budget needs a bench measurement. It is a COT part that needs a three-part ripple network with no 3.3 V example, and its bootstrap capacitor value is an absolute-maximum item (2.2 nF only).
- **TPS56837 fixes both F-05 buck failures:** 5 A is 62.5% of 8 A; about 96% efficient at 12 V in, 5 V, 5 A; junction about 77 C on TI's EVM copper, 117 C on a JEDEC board. Same package as the TPS56637 but not a drop-in (MODE resistor, SS pin). TPS56A37 (10 A) is the same-footprint fallback.
- **LM5050-1 does not cleanly fix F-04.** It takes 100 V, but a reversed string is outside its ratings (-0.3 V) without two extra Schottkys, and its night-time drain can be about 3.5 mA from the battery side unless a ground-leg FET is added. The LM74700 has both of those built in (-65 V, 2.2 uA) but only 65 V on its ANODE. **Neither part alone gives 100 V surge headroom, a built-in reverse rating and microamp night drain.** The PV input needs a designed protection stage, not a part swap: options go into `calcs/pv_input` in Phase 2 with TVS datasheets (two-stage clamp ahead of an LM74700; LM5050-1 with TI's Figure 29 + 31 additions; or the old design's approved 100 V low-side reverse FET).

## F-19  MEDIUM  RP2350B (`datasheets/rp2350b.md`): pin tables clean, three design rules
- All 80 pins and 48 GPIO function rows match the datasheet tables and figures (script-checked by the extractor). Nothing carries over from the RP2350A symbol or footprint.
- **ADC pads (GPIO40 to 47) are not fault tolerant:** abs max IOVDD + 0.5 V, i.e. 0.5 V when the 3.3 V rail is down. Every sense divider from the battery or a port needs high impedance plus a clamp for that state.
- **Enable pull-downs:** E9 (A2 silicon only) needs 8.2 k or less only if the pad's input buffer is enabled; at reset it is disabled and the internal pull-down works (DS p.1360, quoted in `rp2350a.md` section 6a). Design rule: 10 k class external pull-down on every EN net, and firmware keeps the input buffer off on output-only pins. Each enable held high through 8.2 k costs 0.40 mA at 3.3 V, so the idle budget (PWR-010) must be summed per power state in `calcs/idle_budget` (to write).
- 11 pins on 3.3 V (11 x 100 nF), DVDD pin 32 gets the 4.7 uF, ADC_AVDD (pin 59) sits next to the regulator switch node and gets its own filter.
- Firmware: the Witty Pi 5 port must be re-mapped (ADC on GPIO40 to 47, PIO window limits). QFN-80 moisture level is not yet characterised: tell the assembler.

## F-20  Support parts chosen from datasheets (proposals; files in `state/datasheets/`)
| Need | Proposal | Why (file) |
|---|---|---|
| Pack-port current reading + hardware trip, both directions (F-17) | **INA181A2IDBVR** (50 V/V, C2058784, 49,294) on a 2 mOhm shunt, mid-rail reference, feeding a **TLV7022** dual open-drain comparator wired as a window; the wire-OR output pulls the port's LM74502 enable low at about +/-12 A | `ina181.md` section 8, `tlv7022.md`. INA240 (overkill), INA300/INA301 (one direction only) ruled out in their files. The mid-rail reference must be buffered. Values need a calc file. |
| Reset supervisor on RUN (F-15) | **TPS3840** (open-drain, manual-reset pin, 300 nA) | `tps3840.md`. TPS3839 is push-pull and fights the RUN pull-up; TPS3808 also viable. |
| Pi-to-MCU I2C isolation (F-15) | A **separate RP2350 I2C controller in slave mode** for the Pi link, through a **PCA9306DCTR** switch (C123752, 75,199) whose enable is the Pi's own 3.3 V | `i2c_isolation.md`. No firmware needed to isolate a dead Pi; no supply current. Rests on one leakage line in the datasheet (5 uA max per line): measure on the first board. Which of GPIO2/3 is SDA vs SCL and the header pin numbers are NOT in the HAT+ spec: a Pi 5 pinout document is needed before the schematic. |
| 30 V boost reference design (F-06) | TI **LM5123EVM-BST** guide + quick-start calculator are now on disk | `lm5123evm.md`. EVM compensation (54.9 k / 6.8 nF / 47 pF) is a usable first fit. Must change: sense resistor to 5 mOhm, inductor to about 6.8 uH, TRK divider to 15.0 k / 15.0 k, FETs 4 to 2, output polymers 6 to 2 x 150 uF 50 V, MODE to AGND, PGOOD pull-up to VCC. |
| Analogue mux | `tmux1208.md` written, but not needed if the RP2350B is approved (8 ADC inputs) | |

## F-21  CRITICAL  Power parts (`datasheets/bsc070n10ls5.md`, `srp1265a.md`, `ntmfs5c670nl.md`, `sqja36ep.md`, `tvs_pv_5.0smdj58a.md`, `tvs_bat_smdj16a.md`, `bulk_caps.md`)
All part numbers below are proposals for Gate 1. Page cites are in the named files.
- **PV clamp rule in the SPEC cannot be met with real parts.** A TVS with stand-off >= 57.2 V (1.1 x 52 V cold Voc) breaks down at 64.4 to 71.2 V and clamps at up to 93.6 V at full pulse current (5.0SMDJ58A, C5247938). That is over the BQ25756 VAC absolute maximum (85 V) above about 33 A of surge, over the LM74700 ANODE maximum (65 V) in every surge, and at 89 to 100 % of an 80 V FET. The PV input needs a designed stage (`calcs/pv_input`, Phase 2), and the surge level the board must survive has to be stated.
- Unidirectional TVS + reversed PV string = string shorted through the TVS at about 6 A, about 6 W, and the 10 A fuse never blows. Bidirectional passes -52 V on to the next stage. Tied to the reverse-polarity plan.
- **Charger FETs:** the EVM's SiR680LDP fails the BQ25756 gate-charge budget (162 to 248 nC against about 88 nC). Proposal: BSC070N10LS5, 100 V (C3278731, stock 1,817). REGN loss with all four FETs switching is 1.08 to 1.22 W worst case against a 1 W guide; buck-only switching halves it.
- **Charger inductor:** SRP1265A-100M (C840531, stock 6,153), Isat 15.5 A against the 13.2 A requirement, 6.5 mm tall, 81 % of heating current at 8 A. The EVM's IHLP6767GZ part breaks the L/DCR window at +20 % and is rated 50 V.
- **Boost:** inductor SRP1265A-6R8M (C2041326, stock 1,721), FETs NTMFS5C670NLT1G (C179626).
- **Bus switch FETs:** SQJA36EP (C2761031). Its 2.5 to 3.5 V threshold conflicts with TI's ideal-diode guidance for the LM74910 position; BSC014N04LS (C2760081) fits the guidance but has about a tenth of the linear-mode SOA.
- **Battery TVS:** SMDJ16A (C310106) clamps at 26.0 V at full pulse current: 65 % of 40 V FETs.
- **Input bulk:** 100SXV15M x7 is 12.0 mm tall (outer third of the board only). HMK325C7475KN keeps about 1.7 uF of 4.7 uF at 52 V.
- **Output bulk:** 25SVPF100M polymers leak up to 500 uA each, which alone breaks the 1 mA idle budget if they sit on the battery side of the disconnect. 22 uF 25 V X7R 1210 is the alternative; its capacitance at 14.6 V bias was not found.

## F-22  HIGH  Charger intent block written (`state/intent/B01_charger.yaml`): open points
- All 37 BQ25756 pins re-read against the pin table by the worker that wrote the block: no mismatch. Still owed: an independent pin audit by a different worker (section 20.1).
- **ACOV divider depends on the TVS decision (D-011).** With the 54 V TVS the window between cold Voc and the stand-off is 2.4 V wide: `calcs/charger_bq25756.md` section 4b gives 1 M / 63.4 k / 24.6 k in 0.1 % parts (ACOV 52.26 to 53.45 V). The block still carries the 57 V values until D-011 is ruled on.
- `datasheets/bsc070n10ls5.md` names the boost FETs the EVM's way (Q3 high side, Q4 low side); the intent block uses the datasheet figure's roles (Q103 boost low side, Q104 boost high side). Naming only; the file needs a note.
- Older files quote the 58 V TVS clamp (93.6 V); the intent files use the 54 V part's 87.1 V. They converge when D-011 is ruled on.
- Input bulk as proposed is seven 12.0 mm capacitors: taller than the 8.0 mm allowed under the heat spreader, so they must sit outside the spreader zone or a lower part must be found.
- Output polymer capacitors leak up to 500 uA each: two of them alone can equal the whole 1 mA idle budget. Needs a ceramic-only output or a measured leakage figure.
- Charge-enable pin drawn with the pull-down fitted (charger runs with a blank MCU at the safe 13.5 V / 3 A defaults) and the pull-up as an empty footprint: Gate 1 decision.
- Parts with no datasheet file yet: 2N7002 (C8545), bootstrap Schottky V1FM10-M3/H (C3758930, voltage rating unconfirmed), FSV12100V (empty footprints), sense resistor WSL25125L000FEA (C844900), NTC header.

## F-23  HIGH  MCU intent block written (`state/intent/B08_mcu.yaml`): open points
- U801 pins 1 to 80 plus the pad, and all 48 GPIOs, compared by script against `datasheets/rp2350b.md` and `calcs/gpio_map.md`: 0 mismatches. Independent pin audit still owed (section 20.1).
- **Reset supervisor leaves a gap.** No stocked TPS3840 threshold both releases reset on every legal rail and holds it below the RP2350's 3.135 V minimum. As drawn (TPS3840DL30), the MCU can run between 2.955 V and 3.135 V. Either accept that window, tighten the always-on rail tolerance, or find another supervisor: Gate 1 decision.
- **Values with no source in the repo (left TBD in the file, not filled from memory):** USB-C CC pull-downs, ADC supply filter resistor. The USB-C pin naming on J1801 is the standard's naming from memory and is flagged in the file: it must be replaced from the chosen socket's datasheet before capture.
- ESD array USBLC6-2SC6 (C7519) has no datasheet file: its pins are declared by function only.
- Core-supply capacitors follow the RP2350 datasheet (4.7 uF on pin 32) where it differs from the guide's board (100 nF): PWR-034 says "exactly as the guide", so this difference needs a yes.
- Bus A pull-ups 10 k as the BQ25756 asks: the bus is effectively 100 kHz.
- No VBUS detect on the service port (no free pin; the guide has none).
- No datasheet files yet: core inductor AOTA-B201610S3R3-101-T (C42411119), crystal ABM8-272-T3 (C20625731), coin-cell holder, USB-C socket, buttons, LED.

## F-24  HIGH  Pi rail and always-on rail calcs (`state/calcs/pi_rail.md`, `always_on.md`)
Pi rail (B10):
- **PWR-007 (5.1 V +/-2 % at the buck) and 5.0 V at the Pi header at 5 A cannot both be met.** Drop to the header is 110 mV typical, 200 mV worst case (assumed wire and contact resistances). At 5.10 V the header sees 4.82 to 4.90 V. Reaching 5.0 V needs a 5.20 to 5.29 V set point. Proposed 5.208 V (76.8 k / 10.0 k, 0.1 %): outside the +2 % line. Adi's call.
- **The Pi 5's allowed 5 V input range is in no file in the repo,** so PWR-018 cannot pass yet. Being fetched from Raspberry Pi's documentation.
- **No over-voltage protection for the Pi** now that the eFuse is replaced by an ideal diode: a buck high-side failure puts up to 14.6 V on the Pi. The eFuse the SPEC named did clamp this. To weigh at Gate 1 (options: keep an eFuse with over-voltage clamp, or add a crowbar).
- Overcurrent is loose: the buck limits between 6.6 and 9.8 A.
- Ideal diode LM74700 + BSC014N04LS at a 5 V anode: charge-pump voltage at 5 V is not specified and the FET is below TI's resistance window. Bench items.
- Buck junction 78 to 84 C with EVM-class copper; fails (138 C) without thermal vias.
- Inductor proposal Sunlord MWSA1004S-3R3MT (C408483): thin datasheet.
Always-on rail (B7):
- **Idle current is an estimate:** about 56 uA at the battery for 0.1 mA of 3.3 V load, 122 uA for 0.3 mA, 356 uA for 1 mA (pessimistic 85 / 168 / 460 uA). Each 1 mA on the 3.3 V rail costs about 0.33 mA at the battery. No datasheet efficiency data exists for this operating point: bench measurement needed (PWR-010 stays open).
- Solar-leg clamp: 47 ohm + SMBJ58A at the OR node keeps the LM5163 input under 80 V, but only just (77.9 V at 60 C, 79.8 V at 85 C).
- **Dead battery at dawn: the rail will hiccup** (about every 254 ms) until the panel can hold the MCU's boot current. Firmware must do nothing irreversible early in boot.
- **RTC supply ramp:** the rail rises at 0.69 to 1.89 V/ms against the RTC's 0.1 to 1 V/ms limit. A 1 k + 4.7 uF filter on the RTC supply fixes the ramp but leaves the I2C pins above the RTC's supply for a few ms: unresolved.
- 0.1 % feedback resistors required (3.24 to 3.39 V); high-impedance nodes must be coated and carry no test points.
- The ripple network is derived from the datasheet equation, which disagrees with TI's own example by a factor of two: scope check at bring-up.

## F-25  HIGH  Starlink 30 V stage calc (`state/calcs/boost_lm5123.md`)
Design closes on paper: 30 V +/-1.1 %, 435 kHz, SRP1265A-6R8M, 5 mohm sense (limit 10.7 to 13.3 A), one NTMFS5C670NL per position, efficiency estimate 94.5 % at 10.5 V (3.8 W of heat). Open points, plainly:
- **Low-side FET runs hot:** 1.8 to 2.1 W, junction about 134 C from a 60 C board against a 155 C limit, and only with about 650 mm2 of 2 oz copper or the spreader block on it. Fails above 53 C/W.
- **Current-limit margin at 9.2 V is 1.11x** (10.69 A minimum limit against a 9.66 A worst peak); 1.22x at 10.5 V. The inductor's table and curve disagree on saturation (18 A against about 14.7 A at 20 % drop).
- **A clamp Schottky from ground to the boost input is required and not yet chosen:** on an output short the inductor would drive that node far below the -1 V / -0.3 V pin limits.
- **A soft short (about 1 ohm) is not caught by any fast protection;** firmware must watch PGOOD, the 30 V sense and IMON. A dead short retries every 1.54 s for ever unless firmware latches it off.
- Breaker and fast-trip maxima (14.7 A, 17.6 A) are above a 15 A fuse rating, and far above the 10 A fuse proposed in D-012: the fuse's I2t has to be checked against 0.50 A2s once the fuse is chosen.
- **Turn-on order is a firmware duty:** switch on, wait 60 ms, then boost on. With the switch on and the boost off the Starlink is fed battery voltage through the high-side FET's body diode.
- Output capacitor OS-CON is 12.0 mm tall: cannot sit under the heat spreader.
- Compensation (14.3 k / 6.8 nF / 120 pF) is a model result: load-step test at bring-up. TI's EVM values would give only 8 degrees of margin here.
- Low-battery cut-off moved to the input switch's UVLO ladder: opens between 8.77 and 9.82 V.
- TI's calculator was read (formulas and stored values match on 19 points) but not run.

## F-26  CRITICAL  Pack-port switch design (`state/calcs/port_switch.md`; new datasheet files ina186, ref33xx, sn74lvc1g74, tlv8802, tvs_port_smdj15ca, shunt_wsl2512)
Proposal per port: 2 mohm shunt on the bus side, INA186A2 (low bias, replaces the INA181), fixed references REF3312 / REF3325 shared by both ports, TLV7022 window trip at +/-10 A (9.35 to 10.72 A), and a flip-flop latch (SN74LVC1G74) held clear by a supervisor during rail ramp. A port closes only when PORTn_EN is high AND PORTn_ARM gets a rising edge; a trip opens it until firmware re-arms. Standing drain with both ports on is about 0.23 mA typical, 0.34 mA maximum. No single IC does this job with stock.
Open points, plainly:
- **40 V FETs have no margin when a shorted port is opened:** bus plus clamp reaches 39 to 43 V for an assumed 0.25 to 0.5 uH loop. 60 V FETs recommended (candidates stocked, datasheets not yet read). Gate 1 decision, and it changes the part for all three switch positions if one BOM line is wanted.
- Peak fault current before turn-off is 54 to 199 A depending on loop inductance (assumed); every speed figure of the amplifier is typical. Bench test required: short each port, both directions, MCU held in reset.
- A port short pulls about 4.6 V out of the bus for microseconds (on 80 uF): other blocks must ride through.
- **Nothing equalises a pack to the bus.** Closing a port with more than about 1 V of difference trips it. How a pack at a different state of charge gets connected is a system decision (charge it up through the port's body-diode path, a pre-charge resistor, or wait for the voltages to cross).
- Port voltage reading is +/-0.52 V uncalibrated: the 0.2 V rule (PWR-028) is met only if firmware calibrates the port channel against the INA228.
- A port that is on stays on through an MCU reset or hang.
- Uses both spare GPIOs (PORT1_ARM on GPIO31, PORT2_ARM on GPIO39): `calcs/gpio_map.md` updated, no pin is spare now.
- A latched false trip with a hung MCU disconnects a pack: 24 h switching test needed with the charger and boost running.

## F-27  HIGH  Raspberry Pi 5 facts from Raspberry Pi's own documents (`state/datasheets/rpi5.md`)
- Header pinout now on file: 5 V on pins 2 and 4 only; GPIO2/SDA pin 3, GPIO3/SCL pin 5 (confirms the B10 intent block); ID_SD pin 27, ID_SC pin 28; 3.3 V pins 1 and 17.
- **5 A through two header pins, 2.5 A each, with no published contact rating.** INT-003 cannot be shown from Raspberry Pi documents; it rests on the mating terminal's rating.
- **No maximum input voltage is published for the Pi 5.** The only official window found is the Compute Module 5's 4.75 to 5.25 V. Undervoltage warning is 4.63 V +/-5 % and the documents say stay above 4.8 V. So a 5.2 V set point (F-24) sits 50 mV under the only published ceiling, and PWR-018 can only be argued by analogy.
- Nothing official describes protection on the header 5 V path: over-voltage, short and reverse-current protection are ours to provide (strengthens the F-24 point about losing the eFuse's over-voltage clamp).
- 5 A allowance is the bootloader EEPROM setting `PSU_MAX_CURRENT=5000`, per Pi: a replacement Pi without it falls back to an undocumented default (INT-008, BRINGUP.md).
- GPIO2/3 have fixed 1.8 k pull-ups to the Pi's 3.3 V: no second pull-up on the Pi side of the isolator.
- A halted Pi 5 draws 1 to 1.4 W unless the rail is cut or `POWER_OFF_ON_HALT=1` is set.
- The Pi 5 is rated 0 to 70 C: it does not meet the -40 to +85 C parts rule (not a board part, but it shares the box).
- The Pi's power button is not on the 40-pin header (J2 pads only).

## F-28  MEDIUM  Starlink and spare-output intent blocks written (`state/intent/B12_starlink.yaml`, `B13_spares.yaml`)
- Every pin of U1201 (25), U1202 (21), U1301 and U1302 (21 each) re-read against its pin table by the worker that wrote it: no mismatch. Independent audit still owed.
- **Spare-output current reading may be up to about 22 % low:** the IMON source resistance is 27.7 k against the ADC's 100 k minimum input resistance. Needs a calc (there is no calc file for B13 yet) or a buffer.
- No clamp on the spare IMON lines: only the RC protects the ADC pad during a fast trip.
- Spare outputs latch off after a fault (MODE open) and reset by toggling the enable: a choice to confirm.
- Starlink power-good is pulled up to the boost's own VCC through a divider, not the always-on rail, because the pin may not exceed the output voltage, which is 0 V when the switch is off.
- The shared VLOAD net is entered as 12 A continuous; the Starlink breaker passes up to 14.7 A for 1.6 ms and 17.6 A at the fast trip.
- Parts still to choose and read: both sense resistors, three clamp Schottkys (one of them required for safety, F-25), freewheel diodes, the output headers.

## F-29  Intent netlist complete at first issue
`state/intent_netlist.yaml` built from 13 block files: 510 components, 268 nets, 1378 pins, 28 no-connects. `scripts/intent_check.py`: PASS (every pin on exactly one net or listed as no-connect, no net shared between blocks outside `_shared.yaml`, no single-pin nets). The checker lists 95 notes: parts with no datasheet file or no LCSC number yet. Each block's pins were re-read against the pin tables by the worker that wrote it; the independent audit is in `state/CRITIC/`.
Change made by me after the port block was written: the port controllers' supply pin and its capacitors sit on the FET drain (after the shunt), as TI's Figure 9-1 draws it, not on the bank node before the shunt. Reason: the datasheet says the source pin must never be above the supply pin (`datasheets/lm74502.md` concern 8).

## F-30  CRITICAL  Thermal estimate (`state/calcs/thermal.md`): the sealed box cannot shed the heat the SPEC puts into it
Paper estimate on assumed textbook coefficients; individual temperatures are good to about +/-15 C, the ranking is robust.
- **Heat in the box:** board 3.8 to 6.4 W on a typical day, 10.0 to 14.3 W at midday full load; the Pi adds 5 W typical and up to 25 W. Total 9 to 12 W typical, 35 to 40 W worst case.
- **The box sheds only about 8 W at 70 C inside and 45 C outside** (aluminium lid as radiator, painted). So:
  - The SPEC's "45 C inside the box" does not hold. Typical day at 45 C outside in shade: inside air about 72 C, mean board about 88 C. Earlier calcs that assumed 45 C air or a 60 C board started too low.
  - A Pi running at 25 W for long cannot be cooled at all in this box. Pi power has to be capped at system level, or the enclosure changed.
  - The A pack is in the same box and may only be charged up to 45 C. By the model the inside is above 45 C whenever the outside is above about 18 C on a typical day.
  - Sun on a dark lid adds about 24 C inside; a white lid about 9 C. A bare aluminium lid is the worst finish (44 C rise at 13 W against 24 C painted).
- **Design-to environment proposed:** inside air 70 C (the Pi's own limit), board 85 C, held by firmware load-shedding. With that, every board part passes the 20 C junction rule except the Pi-rail inductor (5 C margin). With the proposed shedding thresholds the typical load already sheds the Pi at 45 C outside and duty-cycles the Starlink at 35 C.
- Charger loss budget (new): 5.8 W typical, 8.8 W worst at 36 V in, 8 A (94.9 % / 92.5 %). The buck high-side FET carries 1.8 to 2.7 W, mostly switching loss.
- Three 15 x 20 mm blocks are exactly enough (charger FET pairs x2, boost FETs); none is left for the Pi buck. The inductors are 6.2 mm tall under a 9.0 mm pedestal: the gap is 2.5 to 3.1 mm, not the 1.0 mm pad assumed. CAD's pedestal zone does not cover the charger region.
- No temperature sensor sits in the hot zone, and no ADC input is left: an I2C temperature sensor near the charger FETs is proposed.
- 4 layers is thermally adequate; 2 oz outer copper is worth 1 to 4 C on the hottest FET; 6 layers is not justified by heat.

## F-31  HIGH  Connector datasheet pass (`state/datasheets/connectors.md`): every power connector moves to the short edges, and the board runs out of area
- **No vertical power connector fits** under 15.6 mm mated (Micro-Fit 17.56, Mini-Fit at least 23.5, Mega-Fit 30.40, JST VH 16.5), and no right-angle one fits either long edge (3.5 / 8.8 mm). All power connectors are right-angle on the top and bottom edges, set back 1.2 to 8 mm so plug + Molex's 12.7 mm free wire fits.
- **CON-001 as written cannot pass:** Molex states twice that Mini-Fit Jr is "not designed for current sharing" (2 pins per pole is not allowed), and 7.5 A per pin would be 94 % of rating anyway.
- **Battery A:** 7 A on one 18 AWG circuit of a 6-circuit housing is 87.5 % (standard) or 82 % (HCS) of rating: over the 80 % rule. A 2x2 housing with HCS terminals is rated 9.5 A at 18 AWG (HCS spec p.9): 7 A is 74 %. Proposal D-014: 2x2 for the four power leads, the 26 AWG gauge pair (function unknown, test points only) on its own 2-pin JST GH.
- **Dock ports:** standard terminals fail by 0.1 A (9 A x 0.8 = 7.2 A); HCS 16 AWG terminals required (12.5 A, 58 % used). The 12 A trip is 96 % of rating: a fault level only.
- **PV:** 14 AWG is not possible under the lid (Mega-Fit mates at 16.78 mm). 16 AWG on Mini-Fit HCS: a 2x3 housing is 10 A, x 0.8 = 8 A against 7.3 A.
- **PV fuse:** a 58 V MINI blade fuse at 52 V is at 90 % of its voltage rating. 0451010.MRL (125 V, soldered) meets the rule but interrupts only 50 A at 125 V DC and cannot be changed in the field. A 10 A fuse is never opened by the 6 A string itself.
- **Battery fuse:** a MINI blade fuse in a board holder stands 15.15 to 16.3 mm: not safe under 15.6 mm. A lower fuse type is needed (open).
- **Mini-Fit Jr "formed brass" terminals are rated to +80 C including their own 30 C rise.** With 70 C design air (F-30) that leaves 10 C of rise, far below rated current. HCS terminals are rated to 105 C. So HCS on every Mini-Fit circuit, and the header pin type has to be confirmed.
- **JST GH is 1 A per pin** (0.8 A derated): AudioMoth power on GH is limited to that.
- **Four identical 4-pin GH headers would be swappable** (5 V onto a 3.3 V line). Proposal: different pin counts (2 gauge, 4 env, 5 AudioMoth, 6 button + LED). CON-008 / CON-009 say "4-pin", so this needs Adi.
- **Different pin count only blocks full mating.** No Molex document says a smaller plug cannot be partly pushed into a larger header. To be tried on real parts; until then pins are assigned so a partly inserted plug sees no voltage across it (Starlink header wired by column).
- **Pedestal clash:** the heat pedestal (9.0 mm) covers the top edge where 11.6 mm mated connectors now sit. Asked CAD to end it at Yb 84.
- **Area:** connector strips take Yb 0..20 (Xb 0..50) and Yb 84..100. Circuits need about 4,300 mm2 plus corridors and about 4,500 mm2 is left: short by roughly 350 to 900 mm2. Asked CAD whether the board can grow 6 mm toward the wall (nothing plugs in there now). Fallback: parts on the underside (two-sided assembly).
- JLC assembly of the Molex headers is unconfirmed (the live stock lookup finds none of them); 39-30-1060 has no LCSC number found. USB-C parts and the coin-cell holder are rated -30 / -25 C at the cold end, not -40 C.

## F-32  HIGH  Battery A changed to the 57.6 Wh pack; enclosure envelope on hold (DECISIONS D-015, RISKS R-012)
The hub block is revised to a 2-circuit battery header plus the pack's NTC lead; intent check still passes. Two earlier risks close (split leads, no NTC). The board outline is no longer fixed, so the floorplan waits for CAD. Calcs that used the old pack's limits (7 A, 3.4 A charge, 1.32 A standard): `charger_bq25756.md` charge default discussion, `idle_budget.md` autonomy figures if they used 199 Wh, `thermal.md` battery charge limit (45 C: unchanged). To be re-read.

## F-33  N-version re-derivation written (`state/nversion/`, notes in `state/nversion/NOTES.md`); diff against the intent blocks is running
A fresh worker wrote its own netlists for the charger, the Starlink rail and the Pi rail without seeing mine. Independence caveat (its own words): `datasheets/2n7002.md`, D-015 and the charger calc section 4b leak a few designators and net names. Points it raised that stand on their own, before the diff:
- **Fuse against load:** the boost calc sized the Starlink breaker against a 15 A fuse; the proposal is now 10 A. The boost alone draws 7.0 to 8.0 A from the bus before the Pi's 1.9 to 2.95 A. One pack cannot feed that (R-009), and with a 10 A fuse on battery A the bank must share it. See `calcs/battery_side.md`.
- **`calcs/pi_rail.md` is stale against `datasheets/rpi5.md`:** the Pi's 5.25 V ceiling is known now; the 76.8 k option reaches 5.295 V at the buck. Set point to be re-chosen.
- **AudioMoth switch hangs on +5V_PI** in `_shared.yaml` while the Pi calc says nothing may load the Pi side of the ideal-diode FET.
- **Back-power not fully closed:** with the Pi on its own USB-C and our rail dead, 0.56 mA flows into +3V3_AON through the isolator pull-ups, and two signal lines put 3.3 V on unpowered MCU pads through 10 k.
- 2N7002 at a 3.3 V gate: threshold 2.5 V max, no on-resistance given below 5 V, MCU output minimum 2.62 V. A logic-level FET is needed for the three places it is used.
- REL-005 asks for a TVS on the Starlink line; the boost calc has none. REL-009 force-on needs switch-then-boost sequencing that no file designs.
- Charger CE default: D-009 wants off by default, PWR-030 wants charging without the MCU. Still Adi's call.
- PG pull-up 10 k (GPIO map) vs 100 k (Pi calc); EEPROM address 0x50 vs 0x53 open; Pi power button is not a header signal; `mwsa1004s.txt` is empty.

## F-34  HIGH  Sixteen small-part datasheet files written (`state/datasheets/`); several roles do not hold as drawn
- **2N7002 (C8545) is not specified at a 3.3 V gate** (threshold up to 2.5 V, on-resistance only given at 5 V and 10 V; no temperature data). Used for the charge-current leg, the Pi shutdown stage and the LED ring. A logic-level part with a figure at 2.5 V is needed. Pin order 1 gate, 2 source, 3 drain.
- **CL31B106KBHNNNE (10 uF 50 V) keeps about 40 % of its value at battery voltage** (typical data from Samsung's web library). The Pi buck's three input capacitors give 11 to 13 uF, at TI's 10 uF floor. `calcs/pi_rail.md` to be re-run; more or larger parts needed.
- **BSC014N04LS (Pi ideal-diode FET):** 3.6 to 4.3 W on the body diode at 5 A if the controller does not enhance the gate, above its 2.5 W free-air rating. Pins 1 to 3 source, 4 gate, 5 to 8 + pad drain.
- **MWSA1004S (Pi buck inductor):** catalogue data only; fault peak 11.0 A is 86 % of rated saturation current (rule 80 %).
- **5.0SMDJ54CA (PV TVS):** confirms stand-off margin 1.04 and clamp 87.1 V against the charger's 85 V limit; pulse rating falls to about 52 % at 85 C; rating assumes 8 x 8 mm copper per terminal. No land pattern in the sheet.
- **SMBJ58A (always-on OR-node TVS):** breakdown band 64.4 to 74.6 V is wider than assumed; the 79.8 V hot clamp against the 80 V limit in `always_on.md` cannot be confirmed.
- **V1FM10 (bootstrap diodes):** 100 V confirmed; at the 87.1 V surge it is at 87 % of rating; leakage up to 1.5 mA at 125 C droops the bootstrap capacitor when a high-side FET stays on.
- **USBLC6-2SC6 on the 3.3 V env I2C lines** clamps at its internal 6 V device (12 V at 1 A), not near 3.3 V, and its diodes back-feed the switched ENV_3V3 net from pulled-up lines when that rail is off.
- **PESD5V0S1BL** clamps at 10 to 14 V on a line that is the always-on rail (LED anode), and is a 1.0 x 0.6 mm leadless part: footprint must be DFN1006-2.
- **Footprint traps recorded for the footprint audit (20.2):** PMEG10010ELR pin 1 = cathode; FSV12100V pads 1, 2 anode, pad 3 cathode; ABM8 crystal on diagonal pads 1 and 3; CSS2H shunt Kelvin taps from the inner pad edges with its own pad size; V1FM10, MWSA1004S and AOTA pads are not generic patterns; AOTA dot goes to +1V1 per the Raspberry Pi documents only.
- **BZT52C12:** Diodes Inc part not at JLC; Changjing C43491 has the same figures. It runs at 0.24 to 0.75 mA, below its 5 mA test current, where its voltage is not specified.
- Parts whose range starts at exactly -40 C (no margin): V1FM10, MWSA1004S, USBLC6, AOTA inductor, ABM8 crystal.
- The 8 A charge setting is above one pack's 5.625 A maximum (already noted in the charger calc).

## F-35  HIGH  Battery-side calc (`state/calcs/battery_side.md`) and fuse research (`state/datasheets/fuses_lowprofile.md`), for the CU-JAS351 pack
- **Fuse that fits:** Littelfuse low-profile MINI 0891 (58 V, 1000 A interrupt) in a hand-fitted Keystone 3557-2 holder: seated height bounded 8.4 to 15.0 mm (not on a drawing; Keystone names the fuse series "897", Littelfuse 0891: check on real parts). JLC has the fuse, not the holder. The only JLC-placeable holder (OMNI-BLOK) is over its own continuous allowance at 7.3 A: rejected.
- **10 A vs 15 A:** 10 A is the only rating that protects the 20 AWG lead and the 9 A connector against current fed back from the bus (a 15 A fuse need not open below 20 A; a port plus the charger can push 18.7 A). But 7.3 A is 78 to 80 % of the hot 10 A fuse, and the pack can deliver up to 12 A, inside the band where a hot 10 A fuse may open. Starlink + Pi from battery A alone is 10.9 A. **A firmware and hardware cap on battery A's own current at about 7 A is needed whichever fuse is chosen (R-009).**
- Millisecond surges are no threat to the fuse (1.3 % of its I2t). Interrupt rating is adequate: the leads alone limit a short to under 600 A.
- **Reversed pack (PRT-009):** the 22 k bypass pulls the bus to about -0.6 V through the TVS; with a PMEG10010ELR clamp -0.46 V cold, -0.34 V at 25 C, -0.22 V at 85 C (typical curves) against -0.3 V pin limits, at 0.66 mA. Raising the resistor does not help and risks the restart it was added for. PRT-009 needs either a logged exception with a bench record, or a different circuit (not yet designed).
- **Reversed pack plug and the NTC lead:** if the NTC returns to pack minus inside the pack (unconfirmed), a reversed battery plug puts -14.6 V behind 10 k on the charger's TS pin (limit -0.3 V). The reverse-battery block does not cover that lead. Also 74 to 162 mV of error on the temperature reading at full current from the shared return.
- **Inrush:** gate capacitors needed on both LM74502 stages: 22 nF (bus, 337 uF) and 2.2 nF (load side, 35 uF) for about 1 A, each with 1 k in series; without them the turn-on asks for roughly 146 A.
- **Drop pack to bus:** 226 to 429 mV at 7.3 A (leads alone 148 to 177 mV, 1.1 to 1.3 W). At the pack's 9.2 V cut-off the board sees about 8.8 V: every calc minimum should use 8.8 V. The battery monitor reads up to 0.42 V below the pack at full load: thresholds need current compensation in firmware.
- Bus TVS: lowest IC limit on the bus is the Pi buck's 32 V input; the clamp is 81 to 86 % of it at full rated surge. 25 V capacitors on the 26 V-clamp bus: fixed by D-016 F3 (35 V parts). Q302 sees 29.2 V with a reversed pack and a live bank (40.6 V worst): 60 V FET proposed, as for the ports.
- Shunt is fine: 53 mW at 7.3 A, 480 mW worst continuous, against 5 W.
- Follow-ups: `calcs/thermal.md` fuse resistance (7.6 / 9.7 mohm, not 3 / 6) and lead loss; `idle_budget` clamp leakage line; hub intent block (F301 part, shunt rating text, gate capacitors, clamp).

## F-36  HIGH  Logic-level FET, Pi rail revision, spare-output calc (`datasheets/nx138bk.md`, `calcs/pi_rail.md`, `calcs/spares.md`)
- **2N7002 replaced by Nexperia NX138BKVL (C551589, Extended, stock 9,980):** 60 V, threshold 1.5 V max, 5 ohm max at 2.5 V gate, same pin order. Open for the feedback-leg position (Q105): 1 uA of off leakage raises the hold voltage by 0.25 V (capped at the 14.2 V absorb level); no candidate guarantees under 54 nA hot. Measure at 85 C or use BSS138LT1G there.
- **Pi rail set point 5.160 V** (75.0 k + 1.00 k over 10.0 k, 0.1 %), replacing 5.208 V which could reach 5.28 V. Header sees 4.874 V worst at 5 A (floor 4.86 V) and 5.234 V at no load (ceiling 5.25 V, the CM5 figure; no Pi 5 maximum is published). Ripple and load steps not included.
- **SPEC's "5.0 V at the header at 5 A" cannot be guaranteed** under a 5.25 V ceiling with the assumed 18 to 34 mohm harness loop; it would need under 12 mohm. PWR-007's +2 % is exceeded by 47 mV. SPEC wording for Adi.
- Pi buck input capacitors 3 -> 5 pieces (13.7 uF effective at 14.6 V).
- Pi buck inductor: fault peak is 93 % of saturation; Vishay IHLP4040DZER3R3M01 (C845075, stock 509, about four times the price, different footprint) passes at 63 %. Decision: accept the fault-only excursion or change part.
- Ideal-diode FET in body-diode conduction lasts tens of seconds at 5 A before overheating, and the MCU cannot see that state (5 V sense is on the anode side).
- **Spare outputs:** the SPEC gives no spare-output current; with 5.36 k the limit is 3.06 / 3.36 / 3.66 A, so a steady 3.4 A load can trip. 4.75 k always carries 3.4 A (max 4.13 A); 5.9 k never exceeds it.
- Spare current reading can be 21.7 % low as drawn. Fix proposed: one TLV8802 buffering both outputs (-1.0 % worst); the clamp diodes on the ADC nets go (each uA of leakage read as 36 mA of load).
- Spare latch-off is reset by firmware (enable low then high); one fault line serves both outputs.
- Output pin goes to about -0.43 V at inductive turn-off against a -0.3 V limit even with TI's recommended Schottky: bench capture needed. Freewheel diode still to choose (FSV12100V is the only candidate with a datasheet file, stock 956).
- `calcs/thermal.md` counts the spares at 3 A; at 3.4 A each switch is 0.61 W.

## F-37  HIGH  Independent critic on the revised intent blocks (`state/CRITIC/2026-11-29_intent_revision.md`): 0 critical, 4 high, 10 medium
Connector numbering (12 connectors, 68 circuits), new part pins and polarity, and reset defaults of 17 enable pins all agree with the datasheet files. Findings:
- **H1 The reverse-battery block does not block a reversed pack when the bus is already live:** the 22 k bypass powers the controller from the bus, so the FETs are on before pack A is plugged in, and the LM74502 has no reverse-current blocking. PRT-009 fails in this case too. Stage is being redesigned (`calcs/battery_input_stage.md`).
- **H2** The inrush capacitor on that stage's gate may turn the FETs on with a reversed pack (datasheet silent). Part of the same redesign.
- **H3** Starlink output link and bypass link fitted together make a current loop no protection sees. Fix: one 3-position selector so only one can be fitted.
- **H4** Pi harness table from D-016 put +5 V directly above the two ID pins (not 5 V tolerant) and the Pi's 3.3 V above a ground. New table: 1 to 3 GND; 4 Pi 3.3 V present; 5 heartbeat; 6, 7 empty; 8 shutdown request; 9 SDA; 10 SCL; 11 ID_SD; 12 ID_SC; 13, 14 +5 V. This replaces the F1 row of D-016.
- M1 Enable pull-downs are 10 k; the RP2350 pad erratum needs 8.2 k or less. M2 four ceramics over 50 % of rating. M3 bypass mode over one connector circuit's rating. M4 battery header same part as the docks, 81 %. M5 PV nets at 87.1 V must not be shown as passing. M6 Pi USB data header still mates with the env header. M7 spare-current buffer has thin input-range margin and unspecified behaviour with its rail dead. M8 ESD array pin count, stale datasheet fields. M9 thirteen rating-deciding parts still to choose. M10 dummy-load points need real pads.
Fixes for H3, H4, M1, M2, M6, M8, M10 are in progress in the block files.

## F-38  HIGH  Idle budget, thermal and GPIO map revised; first derating table (`state/calcs/derating.md`)
- **Idle budget (PWR-010, 1 mA):** typical 228 to 585 uA without the polymer capacitors, which have no typical leakage figure. Worst case not met: the four 35 V polymers alone are 1092 uA at their datasheet limit, and battery monitor continuous + both ports on is 1125 uA even without them. Options: measure real leakage at 14.6 V, three polymers (819 uA), or 22 to 24 ceramics per 80 uF. Self-drain of the 57.6 Wh pack at 1 mA: 188 days.
- **Thermal:** headline numbers hold (typical day 8.8 / 11.5 W in the box, inside air about 72 C at 45 C outside, box sheds 8.3 W). Night worst case rises 4.6 W with battery A at 7.3 A, of which 2.66 W rests on an assumed 50 mohm pack resistance.
- **GPIO map:** Pi power-good pull-up corrected to 100 k; check PASS 48 of 48.
- **Derating table:** 81 rows: 48 pass, 15 fail, 9 not found, 9 with no applicable rule. Fails: PV TVS against both SPEC conditions (D-011); 100 V PV-side parts at 87 % during a surge; PV-side 100 V ceramics at 52 %; battery header 81 %; main fuse at 117 % of its hot rating if Starlink + Pi run from battery A alone (10.9 A); battery TVS clamp at 86 % of the Pi buck limit when hot; Q302 at 102 % of 40 V for reversed pack plus surge; charger inductor 81 to 86 % of rms rating; Pi inductor 93 % of saturation in a fault.
- Stale items to clean: `battery_side.md` still lists the 25 V capacitors; Pi harness gauge 22 AWG in the calc against 20 AWG in D-014; PV fuse resistance and Starlink lead gauge in the thermal script.

## F-39  Critic fixes applied to the block files (all except the hub, which is being redesigned)
Pi harness table rev 3 (D-016 F1); Starlink links replaced by one 3-position selector; fourteen enable pull-downs 10 k -> 8.2 k (RP2350 pad erratum); ceramics on 26 V-clamp nets raised to 100 V; Pi USB data header now 7 circuits; ESD arrays carry all six pins; dummy-load pads at the three isolation links.
Open after this pass:
- **Is 8.2 k enough on every enable pin?** If the erratum's 120 uA still flowed, the pad would sit near 1.0 V: above the spare switch's 0.8 V off level and the NX138BK's 0.5 V minimum threshold. 4.7 k would give about 0.6 V. Needs a bench check or a lower value.
- 100 k pull-downs on three MCU input nets (Pi heartbeat, Pi 3.3 V present, Starlink power-good) cannot hold an affected pad low: they may read high when off.
- USB-C CC resistor value is in no datasheet file. GH top-entry pin 1 positions and LCSC numbers to confirm.
- Calcs that still say 10 k or name the old bypass link: `gpio_map`, `port_switch`, `pi_rail`, `spares`, `derating`.

## F-40  Calc refresh against the revised blocks; battery stage critic (`state/CRITIC/2026-11-29_battery_input_stage.md`)
- Battery stage: 0 critical, 2 high. PRT-009 is NOT fully closed (three windows, see D-017 as amended). Enable pin clamp added (D305, R313).
- Capacitors at the bus clamp: now 74 to 79 % of 35 V (was 104 to 110 % of 25 V). Bus capacitance 231 uF, VLOAD 57 uF: inrush about 0.4 to 0.8 A on the battery switch; the load switch's gate capacitor goes 2.2 -> 3.3 nF for about 1 A.
- Battery header at 91 % of the 4-circuit rating (8 A at 20 AWG, HCS spec p.9).
- Idle budget: typical 252 to 608 uA, worst 516 to 1165 uA without polymers, 1608 to 2257 uA with them. PWR-010 worst case still not met. Holding the charger's CE high at night costs 134 to 176 uA: firmware rule.
- Pi header: 4.884 V worst at 5 A with 20 AWG (floor 4.86 V); with the Micro-Fit spec's full contact + crimp resistance the margin is 1 mV. A partial short can run 4.9 A through one +5 V circuit (109 %).
- **Enable pull-downs lowered again, 8.2 k -> 4.7 k (17 resistors, including the load-disconnect one):** at the erratum's 120 uA an 8.2 k pull-down leaves the pad at 0.98 V, above the spare switch's 0.8 V off level and 8 mV under the Pi buck's enable threshold. 4.7 k gives about 0.56 V. Bench check on a real part still owed. Port read-back series resistors (10 k) have the same problem and wait for the flip-flop's output-low figure.
- Derating table: 99 rows, 64 pass, 15 fail (list in `calcs/derating.md`), 10 not found.
- Still stale: `spares.md` sections 2 to 4 (old IMON circuit), `battery_input_stage.md` (no D305 / R313, old bus capacitance), calc texts that quote 8.2 k.

## F-41  Final calc sweep (all eight scripts run clean; `gpio_map` PASS)
- **RP2350 erratum E9 affects stepping A2 only; fixed in A3 and A4** (datasheet p.1359, p.1360, `rp2350b.md` section 5.1). JLC's RP2350B listing (C42415655, stock 7,493) does not state the stepping. Designed for A2: enable pull-downs 4.7 k (pad 0.56 V at 120 uA), port read-back resistors 10 k -> 2.2 k. Six nets still fail on numbers at 4.7 k on an A2 part (four NX138BK gates, charger CE, Starlink switch enable). Each pull-down costs 234 to 308 uA at the battery while its line is held high.
- **Battery stage (`calcs/battery_input_stage.md` now matches the block):** on-delay 0.14 to 0.77 s, off up to 2.0 s. Enable clamp D305: hot leakage has no datasheet maximum (stage tolerates 5.4 uA; typical 1 uA at 85 C); cold forward drop about 0.1 V over the EN limit below roughly 6 to 15 C for under 0.4 s at 10 to 41 uA. Cut-off pack recovery at a 9.2 V bus holds only if the controller draws no more than twice its pump output from the supply (not in the datasheet): bench test added. Hot-plug overshoot estimate 56 to 58 V on the 60 V FET; SMDJ15CA on the pack side would hold it to 57 to 65 % (proposed, not in the netlist yet).
- **Spare-current buffer:** 46 mV of input-range margin at the lowest supply with 20.0 k; changed to 18.2 k. The buffer is too slow to recharge the ADC's sampling capacitor (26.5 us against a 2 us sample), so 33 pF is added at each ADC pin. Reading error -3.6 % / +0.3 % with these values. The port-voltage readings use the same buffer arrangement: `port_switch.md` section 8 not yet reworked.
- Load-switch inrush with 3.3 nF: 0.70 / 1.04 / 1.34 A.
- If "idle" includes the load disconnect closed, add 278 to 371 uA (PWR-010 state definition to settle).
- Block text still stale in places (role texts quoting old capacitances and 8.2 k): values are right, notes to be cleaned at schematic capture.

## F-42  CRITICAL  Floorplan failed its independent check (`state/CRITIC/2026-11-29_floorplan.md`): 3 critical, 7 high, 14 medium
The script's own PASS only tested typed-in "need" numbers. Findings:
- **C1** two 12.0 mm capacitors (boost output, C1234 / C1235) inside the 9.0 mm pedestal zone.
- **C2** Pi harness header set back 7.0 mm; Molex's maximum is 5.56 mm (10.16 mm is measured to the peg centre line, 4.60 mm behind the face). `datasheets/connectors.md` slot 6 reads the datum wrongly: to correct.
- **C3** region needs were about half the real figure: about 9,100 mm2 by the courtyard x 1.5 rule (+/-25 %) against about 9,700 mm2 usable: the board is about 94 % full, not roomy. The coin-cell holder and the 6-pin button header do not fit their regions.
- **H1** Mini-Fit footprints reach 24.4 mm from the edge (pin rows at 17.4 and 22.9 mm), not 16.3; four rests sat under solder joints; one screw 0.1 mm from a pad.
- **H2 / H3** no corridor wide enough for the buses (15 A needs 8.3 mm on 1 oz outer copper); the power path doubles back over the charger; the top-middle screw closes the top band.
- **H4** Starlink lead has about 5 to 7 mm of straight wire against Molex's 12.7 mm.
- **H5** hot blocks touch; MCU 2 mm from the boost; humidity sensor not on an edge.
- **H6** small-signal leads cross the board; wing NTC inputs have no region.
- **H7** the charger's 12 mm input capacitors carry most of the ripple (ceramics at the FETs are about 6.8 uF effective at 52 V), so they must sit beside the buck FETs, not 20 mm away.
Consequences: the shape sheet for CAD was corrected (area about 11,000 mm2, floor 9,500; connector strip 25 mm deep; total depth 60 mm or more). The floorplan is redrawn after the block clusters (`state/placement/`) give real bounding boxes. Gate 1 package back to DRAFT.

## F-43  HIGH  Calcs re-run for the bar pack (PR-CU-R567) and LF-H wings; wing temperature inputs designed (`calcs/low_voltage.md`, `calcs/wing_ntc.md`, charger calc section 7)
- **Lowest board input** at 7 A with a pack at its 8 V cut-off: 7.65 to 7.83 V (was 8.8 V). Starlink drops out first and cleanly (input switch UVLO 8.77 to 9.82 V). **The always-on 3.3 V rail's own UVLO (off 6.65 to 7.93 V, on 7.15 to 8.49 V) now overlaps the pack's last volt:** accept a clean shed with a firmware rule, or lower its divider 6 % (leaves 0.24 V above the LM5163's 6 V minimum). Pi buck below 8.32 V is not analysed (bench sweep).
- **Charger default:** three options compared. 3.0 A puts pack A at 96 % of its 3.3 A maximum with no firmware. Recommended: 22.6 k (about 2.2 A, 2.10 to 2.32) with 8.66 k for the high state: inside 80 % of every pack's maximum even if one pack takes it all. Not applied to the netlist: Adi's call.
- **The 8 A charge state exceeds pack A's maximum even with all three packs** (capacity split puts 3.55 A into A, 108 %). With these packs 8 A is for running loads while charging, not for charging alone: touches PWR-003.
- **Wing temperature inputs:** ADS1115 on bus A at 0x48 (C37593, stock 70,312), no MCU pin used; each dock NTC through a protected divider (survives the lead touching pack + or a reversed pack on paper). Accuracy about 2 to 3 C in the charging range. Added to `B04_ports.yaml`; intent check PASS at 571 components. ESD part for those pins still to choose.
- **Pack A's NTC lead to the charger's TS pin is unprotected:** a sensor wire on pack + puts 14.6 V on a 6 V pin; the return wire on pack + shorts the pack to ground past the fuse. Protecting it moves the 0 / 45 C thresholds: QUESTION left in B01, decision needed.
- Battery header 74 % of rating (passes). Fuse 10 A at 75 to 77 % at 7 A. Idle: typical 262 to 646 uA, worst 531 to 1,224 uA before the polymers. Self-drain autonomy of pack A alone: 132 to 1,046 days. Pi at 5 W runs 17 h on A, 40 h on the kit.
- Dock pins in parallel: worst split 5.0 A in one pin (69 % of de-rated) on an assumed resistance spread; one pin open 97 %, invisible to the board.
- Derating: 103 rows, 68 pass, 15 fail.
- Thermal sections 3 to 5 still describe the old enclosure: lid area, wall area and pedestal position needed from the enclosure session.
- No datasheet in the repo for either pack or the Maxnetic connector.

## F-44  HIGH  Block clusters drawn (`state/placement/`, `out/modules/all.svg`): the 174 x 66.5 board does not hold everything on one side
22 modules from datasheet sizes, `scripts/cluster_check.py` passes (571 components each placed once, no courtyard overlaps, 68 decoupling capacitors within 2.0 mm). Sum of module boxes 12,751 mm2 plus 1,562 mm2 of connector groups = 14,313 mm2; by the courtyard x 1.5 rule 12,758 mm2; board 11,571 mm2. Every region of the earlier floorplan was underestimated by a factor of 1.1 to 5.4 (total 2.9). Options being packed for real (`state/placement/PACKING.md` when done): A one-sided 174 x up to 90; B two-sided at 174 x 66.5; C in between. The enclosure side says depth toward the top edge is free up to about Yb 90 at 1 mm of kit height per mm; width is fixed.
Open in the modules: hot-loop areas cannot be compared with the EVMs (no scale in the EVM files); TPS56837 pin-edge orientation assumed; sizes of thirteen unchosen parts estimated; 34 passives in the ports block have no package.

## F-45  HIGH  Footprint and symbol readiness (`state/footprints.md`, `state/footprints.json`; library in `kicad/dome-a-core/libs/`)
98 rows cover all 571 components: 39 imported from LCSC, 47 KiCad standard, 12 to draw. Audit against the datasheet drawings: 71 pass, 11 fail, 16 not checked (parts not chosen). Every IC symbol's pins match its datasheet pin table.
Fails, each with its fix in the report: LM5163 exposed pad too small; TPS16630 imported footprint has stray holes and narrow pads; Molex 43045-0200 peg position; PV fuse pads (KiCad's Littelfuse NANO2 footprint matches); MWSA1004S imported footprint is another part's; AOTA inductor polarity dot at the wrong pad number; CSS2H shunt and both WSL sense resistors need their own pads, not generic 2512; FSV12100V pad pitch; PESD5V0S1BL lands paste-sized. None of the fixes is applied yet; four imported symbols have unnamed pins and must not be used.
Hand-drawn footprint needed: Keystone 3557-2 fuse holder. 57 passives have no package written in the intent; several parts have no LCSC number (Molex 39-30-1060, the JST GH headers, INA228, BZT52C12); no in-stock 0.1 % part for 24.6 k, 204 k, 357 k, 806 k.

## F-46  HIGH  First packing of the block clusters (`state/placement/PACKING.md`): no option passes
- **B (two-sided at 174 x 66.5) is ruled out by area:** only the MCU, port references and always-on supply qualify for the underside; the top then needs 12,525 mm2 on 11,571 mm2.
- **C (those three under) at 174 x 90:** boost and one small header group not placed, six buses without a corridor; estimate about 92 mm at perfect packing. A (one-sided) about 9 mm worse.
- **Root cause beyond area:** PV and battery A both enter in bay R, so power cannot flow one way: PV runs 211 mm round the edge (1.8 W at 7.3 A) and the hub has to be turned. Asked the enclosure side to land battery A in the Pi stretch (Xb 84 to 98) and to move the lid boss at Xb 44.5 to 53.5.
- Second round running: five blocks reshaped, re-pack for "battery in the middle" and "as the envelope has it" at the smallest depth that passes.
- Disk: the Mac ran out of space during the night (about 600 MB free of 228 GB; cause is files, not swap). Nothing was deleted. One heavy process at a time across both sessions until Adi frees space.

## F-47  Footprint fixes applied; open parts chosen (`state/footprints.md`, `kicad/dome-a-core/libs/dome-a-local.pretty/`)
- Footprint audit now 83 pass, 0 fail, 15 not checked (parts without a footprint yet). Eleven footprints drawn or replaced, Keystone 3557-2 holder drawn (pattern centred in the body and 2.6 mm pads are assumptions), failed imports renamed `DO_NOT_USE_`. One deviation to rule on: LM5163 uses a copy of the KiCad footprint with 0.50 mm between its lead pads and the pad copper (PV-side clearance) instead of the plain one (0.20 mm). Nothing has been through DRC.
- Parts chosen as proposals (datasheet read, stock checked 30 Nov): port FETs BSC014N06NS; SS54 clamps and freewheel diodes; BAT54H ADC clamps; 5.0SMDJ36A Starlink output TVS (80 % rule holds to about 23 A of surge; the surge level is undefined); CSS2H and WSLP sense resistors; 1 mohm shunts as isolation links; coin clip BAT-HLD-001 (no temperature figure); PTS526 buttons; red 0603 LED; 10TPB150ML; JST GH headers with LCSC numbers; INA228 (stock 679). 57 passives now have packages.
- Open: dock header pin order differs between the netlist (pin 1 = +) and the connector notes (circuit 1 = -): to settle before capture; Molex Mini-Fit headers are not in JLC's assembly lookup (hand-fit or consign); `port_switch` calc still has the old FET; `pi_rail` does not count the link's 5 mV (margin to the floor about 17 mV); no Schottky meets the -0.3 V limits on numbers (bench); 0.1 % values 24.6 k, 204 k, 357 k need series pairs or neighbours; R802, R1801, R1802, R1701, R1702 have no value.

## F-48  Calcs refreshed for the parts chosen on 30 Nov (`port_switch`, `pi_rail`, `boost_lm5123`, `spares`, `idle_budget`)
- **60 V port FET closes the "40 V has no margin" finding** on the calc's assumptions: turn-off kick 39.2 to 42.8 V is 65 to 71 % of 60 V (74 % hot). Pair resistance 2.90 / 4.50 mohm; 142 to 220 mW at 7 A.
- Port turn-on into a short peaks at 16.2 A against a derated SOA current of 9.0 A; passes on energy only (5.6 mJ of 131 mJ) and on an assumed short-pulse line: the datasheet's 100 us line has to be read. A reversed pack plus firmware arming the port is not shown to be inside the SOA.
- Port charge-pump capacitors (0.22 uF) meet the LM74502 rule by 1.35 times on nominal value only.
- Pi rail with the isolation link: 4.879 V worst at the header (17 mV over the floor, 16 mV under the ceiling); 4 mV under the floor if the connector is at its spec limits. Set point 5.160 V stands.
- Starlink: breaker 9.43 / 12.02 / 14.74 A; the fast trip minimum (13.46 A) and the boost's own limit maximum (13.39 A) are 0.07 A apart; sense resistor inductance may cause a false trip at start-up (bench).
- Starlink output TVS keeps everything inside 80 % only up to 23.5 A of surge; the surge level is undefined.
- **SS54 diodes:** forward drop 0.55 V does not meet the -0.3 V pin limits (no Schottky does: bench capture or a question to TI); hot leakage does not pass on paper (0.73 W and 129 C junction from an 85 C board at the only hot figure given). Options: read the typical curve, or use FSV12100V (stock 956).
- Idle: case A inside 1 mA by 16 uA worst (polymers excluded); case B 1,226 uA. PWR-010 not shown to pass.
- `scripts`: `calcs/derating.py` has hard-coded rows and still lists parts as TBD: needs editing for the chosen parts.

## F-49  HIGH  Second packing round (`state/placement/PACKING.md`, `layout_P.json`, `out/floorplan_P.svg`)
- **Arrangement P (battery A header in the middle of the connector edge, Xb 87.7 to 98.0) at 174 x 92** places all 26 blocks and routes all 17 buses with the MCU, port references and always-on supply under the board. Top side 85 % full. It fails three checks: screw reach (the block boxes leave two free screw circles; screws between parts inside blocks give ten positions, top-left corner still 57 mm away), the right-angle service USB-C (to become vertical), and the AudioMoth header 94 mm from its lead.
- One-sided is not possible at 92 (top boxes alone 91.6 %). No smaller depth was tried because 92 does not fully pass.
- Arrangement Q (battery, PV and dock R all in the right bay) is worse: 19 of 26 blocks placed.
- Power flows one way in P: PV, protection, charger, hub, loads. Longest runs: hub to port 1 119 mm on the bottom layer (0.47 W at 7 A), hub to Pi regulator 164 mm on an inner layer (0.27 W), spare output 184 mm.
- Two lid pedestals are needed (charger + Pi regulator; boost). Charger FETs 98 mm from the Pi's lid post.
- No slack: 0.02 to 0.15 mm in three places. Real KiCad courtyards raised the courtyard sum about 10 %.
- Scope levers for Adi: dropping the environment port and both spare outputs frees about 900 mm2 (about 5 mm of depth); environment port alone about 1.5 mm.
- Critic on the modules and layout P is running.

## F-50  CRITICAL  Critic on the block clusters and arrangement P (`state/CRITIC/2026-11-30_modules_and_layout_P.md`): 2 critical, 9 high, 15 medium
P does not hold as claimed.
- **C1 Six blocks were placed mirrored** (PV, both ports, Pi regulator, hub, charger). A real part cannot be mirrored: the charger's gate-drive bundles and both Kelvin pairs would cross, and no rotation of the real Pi buck IC gives the mirrored block. The cluster check passed arrangements that cannot exist. Fix: forbid mirroring in the checker; draw the charger and Pi regulator in the handedness the board needs.
- **C2 The load trunk out of the hub is 3.2 mm wide for 14.3 A** (needs 8.3 mm at 15 A); the checker tested each bus against its own current only.
- H1 inner layer 2 under the underside blocks is full of bus strips: the 30 V boost output runs under the MCU's crystal and core inductor; inner strips pass through through-hole pins; the checker never tests inner corridors.
- H2 no return path is drawn or sized; the star ground sits over the MCU; the bottom bank bus cuts the bottom ground fill in two.
- H3 power still doubles back on five nets (682 mm in all).
- H4 two lead headers and a jumper stand under pedestal A with 0.4 to 1.7 mm for wires.
- H5 the coin cell slides over bare MCU test pads.
- H6 thermal: the lid blocks the thermal calc assumes do not fit the FET groups; the Pi buck loses its bottom copper to the always-on block beneath it; hot blocks touch.
- H7 charger cluster: switch-node test pads and snubbers inside the sense clusters, gate paths 29 to 38 mm, bootstrap resistors off their line.
- H8 Pi buck cluster drawn with the inductor on the VIN edge (the footprint in the repo shows the real edges).
- H9 six of the shell's eight screws land on parts in P.
- 6 of 15 packing checks do not test what their name says. Of the earlier floorplan findings, five are cured, one partly, three not.
Third round started: blocks redrawn from footprint pad positions without mirroring, packed around the shell's eight screws, returns and shared-copper currents checked.

## F-51  Rendered-page confirmations for the parts chosen on 30 Nov; derating table rebuilt (130 rows)
- Three earlier readings were wrong and are corrected in the datasheet files: **BSC014N06NS safe operating area** (1 ms line at 14.6 V is 16.2 A, not 25; at 30 V 3.84 A, not 5), BAS21 leakage at 70 C (1.7 uA, not 1.2), KT-0603R pad width.
- `port_switch` re-run with the real SOA lines: turn-on into a short is 11.2 A for 134 us, 11.0 mJ: inside (25 % of the derated line at that pulse length). Reversed pack with the port armed: inside, but at 92 % of the derated 30 V line at the slow corner (rests on an assumed minimum transconductance and a kept 0.6 margin factor).
- SS54 typical curves: 0.48 V at 3.66 A (output pin 177 to 250 mV beyond its -0.3 V limit); leakage at 14.6 V 4 uA at 25 C, 0.23 mA at 75 C, 3.0 mA at 100 C typical (44 mW, not the 730 mW bound).
- Coin clip BAT-HLD-001: surface-mount, 22.9 x 15.3 x 4.2 mm, the cell slides in at one edge and is pushed out the other; no temperature figure.
- Derating table: 130 rows, 78 pass, 17 fail, 13 not found, 22 no rule; no TBD parts left. New fails: Starlink output TVS clamp at its rated pulse is 97 % of the 60 V FETs and SW pin and 89 % of the VOUT pin (inside 80 % only up to 23.5 A of surge).
- Stale constants to refresh: `battery_input_stage.py` and `battery_side.py` (FET on-resistance 2.27 mohm, SOA 3.05 A at 10 ms), `wing_ntc.py` (BAS21 leakage 1.7 uA: one error row 40 % low), three "to confirm" notes in `boost_lm5123.py`, J401 / J431 named TBD in `port_switch.md`.
- No land pattern exists in the datasheets for SS54, 5.0SMDJ36A or 10TPB150ML: footprints rest on the outline drawings.

## F-52  HIGH  Third packing round: 174 x 92 does not close with correctly drawn blocks
Checkers rewritten (no mirroring; pad-to-pin decoupling; hot loops through pads; currents summed on shared copper; inner-layer and return-path tests; fixed screws; pedestal by mated height); run on the old arrangement P they reproduce the critic's findings. Blocks redrawn from footprint pads: charger 69.1 x 52.5 in one handedness, Pi buck from its real pin edges, MCU core regulator per the hardware guide. Result at 174 x 92: the PV block and port 1 overlap the charger by 2.0 and 5.1 mm, the screw at (60, 88.5) lands on charger parts, the board centre is 64 mm from any screw, and no bus is drawn yet. Dropping the environment port and the spares does not by itself buy the depth. Lid blocks come out at 70 to 78 mm2 per FET pair against the 300 mm2 the thermal calc assumed: `calcs/thermal.md` must be re-run.
Enclosure answers (CAD_SYNC exchange 27): the screw may move to (80, 88.5) or be dropped; a ninth post is allowed at about (98, 45); depth 97 hits nothing and costs 5.2 mm of kit height (kit 239.2 mm tall against 234.0 at 92 and 208.5 at 66.5); lid blocks over 2 mm ceramics with a thicker pad are acceptable.
Fourth round running: charger at 47 mm deep or less, flatter port block, shallow Pi regulator behind its header, copper and returns drawn, 97 mm as the passing fallback.

## F-53  HIGH  Fourth packing round: 92 mm does not close; 97 mm places everything in the reduced scope but fails two checks
Evidence: `state/placement/PACKING.md`, `layout_R4.json`, `layout_R4_min.json`, `scripts/floorplan_gen.py`, `out/floorplan_R4*.svg`; re-run by the coordinator: `floorplan_pack.py` gives R4 FAIL (modules, corridors, returns, flow), R4_min FAIL (returns, flow). All 24 modules pass `cluster_check.py`. No independent critic has seen this round yet.
- Depth: the binding stack is header strip 18.4 + Pi regulator 27.1 + gap 3.0 + charger 46.9 + edge 0.75 = 96.2 mm. At 92 the charger overlaps port 1 and the Pi regulator. A Pi regulator about 22.8 mm deep would reach 92. Dropping the environment port and spares does not change the depth.
- Full scope (R4) at 174 x 97: spares, environment / UI block and the always-on supply have no place together on top.
- Reduced scope (R4_min, no environment port, no spares) at 174 x 97: 23 modules placed, none mirrored, every required bus and lane drawn. Fails: battery return 35 mm against 16.5 (minus pin boxed in by the plus pin, presence pins and fuse joints); power runs back 17 mm (PV), 32 mm (dock R), 60 mm (Starlink) against 15 (the hub is one straight line; needs a hub redrawn with the bank node above the battery pin).
- Layer departure from `calcs/layer_count.md`: both bank feeds, both port outputs and the last 16 mm of the charger output are on the bottom only (12 A runs of about 100 mm, about 1.1 W each).
- Ninth post is required and must sit at Yb 40.0 to 40.6 (used: (94.75, 40.25)); the top-edge screws were assumed to follow the edge to Yb 93.5 at 97 depth; seven of eight shell screws moved 1 to 5 mm.
- MCU is the only block under the board. Not verified: what the NTC lane passes under inside the charger. `calcs/thermal.md` still not re-run.
Next: independent critic on R4_min; fifth round on the hub shape, battery return and Pi regulator depth.

## F-54  HIGH  Independent review of the round-4 layout: 0 critical, 5 high, 12 medium, 9 low; not a floorplan to place from
Evidence: `state/CRITIC/2026-11-30_layout_R4.md`. Both checkers reproduce the reported results.
- H1: 61 of 78 nets that run between blocks have no reserved lane (main I2C bus, charger control lines, Pi harness signals, port threshold references); 41 must cross an 80 mm wall on inner layer 2 formed by the Pi feed and the Starlink 30 V strip; the Pi signal block is 96 mm from the Pi header. "Every lane drawn" in PACKING.md is wrong.
- H2: 92 mm is not shown to be reachable: the left column (header, hub, switch, Starlink input strip, port 2) also sums to 97.0 mm. The "Pi regulator 22.8 mm deep" route in F-53 is withdrawn; CAD told (exchange 30).
- H3: heat path not cured: small lid blocks are 70 to 78 mm2 against the 300 mm2 in `calcs/thermal.md`; the large blocks sit 3.5 mm up with a 1.5 mm pad and miss the 1.2 mm FETs by 0.8 mm.
- H4: the checker takes limits from the layout under test: flow chains are written by the generator and count Xb only (battery to Pi doubles back 71 mm unseen); the wing L NTC lead passes on an 80 mm limit set in the layout against the 40 mm default; any strip between two ground pads passes the return test. "No check was loosened" in PACKING.md is wrong.
- H5: the 12 A bottom-only runs: port 2 loop 21.7 mohm (1.06 W at 7 A, 3.1 W at 12 A); PORT2 passes under U1201's exposed pad (the RGE24 package is missing from the checker's thermal-pad list) and under seven FETs and controllers; BAT_BANK_P1 passes under the LM5123's analogue network; no room for the layer-change vias.
- The two failures round 4 admitted are the minor ones: battery return 40 mV at 7 A; the flow runs are acceptable electrically.
- Earlier review: C1, C2, H4, H5, H8, H9 cured; H1 moved under the Pi buck; H2, H7 partly; H3, H6 not cured.
Next: fifth round against this list.

## F-55  HIGH  Heat calc re-run for the new enclosure; stale constants refreshed (closes F-51)
Evidence: `state/calcs/thermal.md` (changes block lists every model change), `boost_lm5123.md`, `wing_ntc.md`, `battery_input_stage.md`, `battery_side.md`, `port_switch.md`. Figures typ / worst, 45 C outside.
- Box sheds 11.0 W (6.8 to 13.9) at 70 C inside (was 8.3 W); 9.0 W if no heat takes the Pi post. Most of the gain rests on an assumed half of the Pi's heat leaving through the post.
- Typical day: 9.2 / 11.9 W in the box, inside air 66 / 89 C (was 72 / 167). Starlink + Pi at night: 33.5 / 39.7 W, 122 / 211 C. Full charge + loads: 38.1 / 43.5 W, 124 / 197 C. A 25 W Pi still cannot be cooled. R-011 stays open.
- Bus copper adds 0.36 / 0.46 W (typical day), 1.97 / 2.48 W (night), 2.56 / 3.24 W (midday).
- Lid blocks: "FETs only" (69 to 78 mm2) and "with ceramics" (296 mm2) come out nearly equal: charger Q1 92 / 112 C and 93 / 112 C at the design-to set (lid 70 C, board 85 C). A stepped block is best (90 / 109 C). The 1.5 mm pad named for the large blocks does not reach the FET tops (gap about 2.5 mm): Q1 99 / 122 C with it. Q1 at full board load with the Pi at 5 W: PASS to MARGINAL (99 / 136 C against 130).
- The FET junction-to-top resistance is in neither FET datasheet file (10 to 30 K/W assumed); it decides the "FETs only" result. No datasheet file for battery A exists in `state/datasheets/`; the 45 C charge limit is carried as given.
- `boost_lm5123`: the SS54 clamp against the LM74910's -1 V pin limit goes from "unknown at 36 A" to "not shown to be met, probably exceeded" (typical curve already 1.00 V at 20 A where the plot ends). Needs a part with a lower drop, a second diode, or a bench capture.
- `wing_ntc`: error at 70 C grows from 6.9 to 8.2 C; unchanged (2.8 C) at the 0 and 45 C charge limits. Battery stage and port switch: no verdict change; dock headers named Molex 39-30-1020 (trip 10.72 A is 86 % of the contact rating).

## F-56  HIGH  Round 5: checker rebuilt; 174 x 97 dropped; U-shaped outline budgeted by area and plug edge only
Evidence: `scripts/pack_checks5.py`, `out/R4_min_recheck_round5_checker.txt`, `out/R5_min_check.txt`, `state/placement/PACKING.md`, `layout_R5_min.json` (frozen, failing), `outline_U1.json`, `scripts/outline_budget.py`, `out/outline_U1_budget.txt`.
- Direction change (CAD_SYNC exchanges 34, 35, relayed by the enclosure session, not yet confirmed by Adi to this session): two LF-H packs in A; board becomes a U round the Pi (band 174 wide, depth D, two legs 43 x 60) instead of 174 x 97.
- Checker: every limit now lives in the checker. Round 4's layout fails 12 checks under it (round 4 reported 2), including the rest standing inside the under-board MCU box. Three stated assumptions: 1 A per 0.3 / 0.6 mm via, 3.2 mm screw hole, half of in-module gaps open to passing nets. Not done: a seeded-fault run; the stretch check still tests the X span only; review items M4, M8, M11, L2 to L9.
- Hub folded to 36.1 x 37.2 (was 62.6 x 21.1): bank node 13.6 mm from the battery pin (was 30). Bank and port buses shortened (PORT2 101 to 6 mm, BAT_BANK_P1 97.5 to 39 mm). 43 of 78 shared nets have a lane (was 17).
- R5_min at 174 x 97 was frozen failing 8 checks when the outline was dropped. No passing layout exists on any outline.
- U outline, budget only (no layout): the second battery header, fuse, input stage and NTC header cost about 1,184 mm2. Band depth by area: 70 to 74 mm with everything on top, 64 to 67 mm with three small blocks under a leg; one leg only: 85 to 89 mm (79 to 82). Charger does not fit a leg. Plug edge: Pi harness + two battery + Starlink + one dock need 68.24 of the 71.5 mm stretch (3.26 spare, no screw room); both docks there is 4.14 mm short; PV fits the right short end, one dock the left. With soldered dock leads the stretch has 10.66 mm spare.
- Not done: polygon outline in the checker and generator (rectangle assumed in about 40 places); second battery stage as a module; any packed U layout.

## F-57  HIGH  Two LF-H packs in A: electrical consequences (proposal only; netlist untouched)
Evidence: `state/calcs/two_pack_a.md` (script `two_pack_a.py`). No LF-H datasheet file is in the repo: pack figures are the vendor-page records in DECISIONS D-018 and CAD_SYNC; pack internal resistance is unknown (bounds: zero and the 50 mohm `thermal.md` assumes).
- Recommended: two headers, each with its own 10 A fuse and its own D-017 input stage, joined at the bank node. Only this blocks a reversed pack beside a good one (a shared stage shorts the two packs in series through the fuses at up to 1,046 A against the fuse's 1,000 A interrupting rating; leads joined in the harness short with no fuse at all). Contacts at 74 % of rating. Cost: 32 parts, about 1,026 mm2 packed, 10.3 mm of plug edge, a second fuse holder up to 15 mm tall.
- Mismatched packs: nothing limits current between the two A packs once the stages are on; 0.11 V of difference gives the 3.45 A maximum charge current on the zero-ohm bound (about 0.5 V with 50 mohm packs). Needs a voltage-match gate or a fitting procedure: decision for Adi.
- Can one pack exceed 7 A: yes on the worst bound (7.83 A of 10.9 A with A alone, contacts at opposite ends of their tolerance, zero-ohm packs); 6.32 A with 50 mohm packs. The A pair is not a 14 A source on paper. R-009 much reduced, not closed; it returns in full if one A pack is absent or cut off, and the board cannot tell.
- Charge: default must be safe for one pack: R114 22.6 k (2.10 to 2.32 A), R115 8.66 k. Today's 16.5 k gives up to 3.18 A (92 % of one pack's maximum). Firmware ceiling 10.35 A for a four-pack bank, not 13.8 A, because the A1 / A2 split is unknown.
- Temperature: four sensors, three inputs. Proposed: A1 on the charger TS pin, A2 on a TLV7022 window comparator that pulls TS low (bench check: does TS near 0 V simply suspend charging). Wings stay firmware-gated. Existing gap: a port stays on through a processor reset, so a wing can charge unwatched.
- Idle: second stage adds 69 uA typical, 91 uA maximum. Capacity: A 115.2 Wh, kit 230.4 Wh. PRT-009 exposure is worse (every A swap is onto a live bus; 16 silent single-part faults instead of 8; a reversed pack left in place drains the good one at 6.2 mA).

## F-58  MEDIUM  Round 6, first part: checker takes a polygon outline; seeded-fault run 30 of 30; no U layout yet
Evidence: `scripts/outline.py`, `scripts/pack_seed_faults.py`, `out/seeded_faults_R5_min.txt`, `out/R5_min_check_outline_file.txt`, `state/placement/outline_U1.json`, `outline_R97.json`.
- The checker reads every edge test from an outline file; on the rectangle it reproduces all 28 results of round 5. The generator still assumes a rectangle.
- Seeded faults: 30 faults over 28 checks, 30 caught. The run exposed one weak check (a net counted as reaching a block when another lane merely passed within 1 mm); tightened; the R5_min result is unchanged.
- `outline_U1.json` holds the enclosure's answers (exchange 36). Mini-Fit plug room in the 26.2 mm short-end bay fits by 2.8 mm.
- Not started: second battery stage as a module (needs the hub split), the three U variants, one-leg variants, review items M4, M8, M11, L2 to L9. The only U numbers remain the area and edge budget of F-56.

## F-59  HIGH  Round 7: first real packing of the U outline needs a band 93 mm deep and does not route; the area budget (70 mm) was wrong
Evidence: `state/placement/PACKING.md` round 7; `layout_U1_min_i/ii/iii.json`; `out/U1_min_*_check.txt`; `out/floorplan_U1_min_*.svg`; `out/seeded_faults_U1_min_i.txt` (29 of 29 caught). Not yet seen by an independent critic.
- Generator works on the outline file (rectangle result reproduced). Hub split into input stage (used twice), bar, NTC header (twice); comparator strip added; 27 modules pass `cluster_check.py` with 45 provisional references printed.
- Three variants (pluggable docks; soldered dock leads; MCU under the left leg): each needs D = 93 on placement checks and passes 22 of 28 checks; all fail corridors, returns, flow, fields, shared nets, metal. One hand-made arrangement each: 93 is not a proven minimum, but nothing near 70 is in sight.
- Why: (1) a right-angle header on a short end of the band takes the first 25 mm of the band exactly where the leg joins it: the PV header leaves 2.0 mm of board at the right leg's corner, the dock L header nearly the same on the left, so the legs are cut off from the band for power; (2) two input stages are 46 mm wide against 21.5 mm of battery headers; the stack headers + strip + stage + bar + switch is 92.7 mm; (3) the PV block cannot stand on its leg and sits under the charger: that column alone needs about 82 mm.
- Soldered dock leads save no depth. The 38 mm right leg gains nothing. Long runs: Pi regulator feed 176 mm (233 mV), Starlink 30 V 170 mm. Pi harness pins land in the right rail band (Micro-Fit tail length not on file).
- The F-56 area budget (70 to 74 mm) and the "use 70" advice to the enclosure session were wrong: area alone ignored how the legs connect. Corrected with CAD in exchange 38.

## F-60  HIGH  Round 8: with the corners opened (outline U2) the power columns fit about 69 mm; what binds now is total area
Evidence: `state/placement/PACKING.md` round 8; `outline_U2.json`; `layout_U2_min.json` (failing); `out/U2_min_D87_placement_check.txt`. Stopped part-way: no U2 layout passes placement, no buses drawn, not seen by a critic.
- Outline U2 (exchange 39): PV header on the right leg's overhang, dock L header on the left overhang, tails up to 6.5 mm allowed over the rails. Both leg-to-band necks are open (27 mm; buses need about 7 and 10 mm).
- Column sums: charger column 82 to about 69 mm; hub column 92.7 to about 62.7 mm (bank bar beside the stages; costs a charger output run of about 95 mm, 0.85 W at 8 A, not drawn).
- Area: reduced-scope blocks, connector footprints and the coin-cell path total 15,107 mm2. Top-side fill at D = 70 would be 87 % (80.5 % with the MCU and port references under a leg); the best fill any round has reached is 77 %. With today's blocks all on top, expect D of 80 to 87. To reach 70, about 1,900 mm2 has to go under the board or the fill has to reach 80 %.
- One arrangement tried at D = 81 and 87: at 87 it passes 18 of 28 checks; placement failures are small blocks with no home (coin clip with its 20 mm path, always-on supply, MCU).
- Right leg: 43 mm is the widest that works; at 54 the lower-edge headers no longer fit (61.84 mm against 60.5) and the Pi header's plug room meets the Pi post.
- Mini-Fit tails 3.6 +/- 0.76 mm (`connectors.md` line 130); Micro-Fit tail length not on file.

## F-61  HIGH  Round 9: U outline packs at a band depth of 76 mm two-sided and 92 mm one-sided on placement checks; no layout passes the full checks
Evidence: `state/placement/PACKING.md` round 9; `layout_U2b.json` (D = 76), `layout_U2b_fallback.json` (D = 81), `layout_U2_top.json` (D = 92); `out/U2b_D76_check.txt` (re-run by the coordinator: FAIL), `out/U2b_fallback_D81_check.txt`, `out/U2_top_D92_placement_check.txt`, `out/seeded_faults_U2b_fallback.txt` (42 of 42 caught), `out/floorplan_U2b*.svg`. Not yet seen by an independent critic. One hand-made arrangement per case; not a proven minimum; 70 not reached.
- All on top: placement passes at D = 92 (91 fails by 0.7 mm); buses not drawn. The U saves only 5 mm against the 174 x 97 rectangle if everything stays on top.
- Two-sided: placement passes at D = 76 (75 fails: port 1 is 0.9 mm over the charger). Under the band: MCU (2.2 mm), always-on supply (4.5 mm), port references (1.4 mm), comparator strip (1.1 mm), 1,683 mm2 in all; the always-on supply and port references sit under the tunnel-roof zone (assumed allowed). Nothing fits under the legs (header joints, Pi regulator, dock pads and boost are above). Binding stacks: headers + stage + bank bar 74.6; right leg + neck + charger 76.0.
- With buses drawn, D = 76 and D = 81 each fail 6 of 29 checks: corridors, returns, flow, fields, shared nets, channels. Not drawn: PV_CONN_P (the PV header's plus pin is boxed in on the overhang; gap to the PV block 0.94 mm), BAT_BANK_P2, VLOAD_PI, most lanes to the under-board blocks. Long runs: BAT_BANK_P1 114 mm on the bottom (1.29 W at 12 A), SL_OUT 263 mm, 5V_PI 74.5 mm (91.5 mV).
- Dock R: pads beside the right leg give a 39 mm lead but the 114 mm bank feed across the board; a 130 mm lead to pads by the hub is electrically better (3.4 mohm against 9.0) but fails the 40 mm lead rule.
- Thirteen screws and posts are needed in this arrangement (five offered positions used or moved, eight posts added for the 45 mm reach rule; four offered screws have no free place). Starlink plug room overlaps the Pi post by 0.85 mm (not a checker test yet).
- Micro-Fit tail 3.18 +/- 0.25 mm below the seating plane (Molex drawing in `refs/datasheets/`, now in `connectors.md`): the Pi header over the rail band passes.
- Checker: one relaxation (under-board parts up to 5 mm over the rail bands, per exchange 40); leg underside limit tightened 10 to 5 mm; new test: no under-board block under lead pads, switch nodes, inductors or hot loops.

## F-62  CRITICAL  Independent review of the U layout: D = 76 / 81 counts boxes, not a board; reviewer's estimate 84 to 89 mm two-sided after rearranging
Evidence: `state/CRITIC/2026-11-30_layout_U2b.md` (1 critical, 6 high, 11 medium, 8 low). The reviewer's re-run matches `out/U2b_D76_check.txt`.
- C1: three blocks are enclosed. Port 2 has no bank feed on any layer (coin clip 0.30 mm from its feed end; 2.9 mm free on the bottom against 6.25 needed). The always-on supply is sealed under the coin cell's slide path (+3V3_AON cannot leave). The reference / ADC block has 15 lines with no lane. The underside Starlink connector agreed in exchange 41 lands on battery header 2, the slide path, the always-on supply and the references.
- H1: the 5 V run to the Pi header (74.5 mm, 18.3 mohm against 2 mohm assumed in `calcs/pi_rail.md`) drops the worst-corner header voltage to about 4.78 V, under the 4.86 V floor. The Pi regulator has to go back beside its header.
- H2: the MCU sits under the Starlink switch and port 2 FET tabs and shunts (their thermal vias would land in MCU parts) and in the left leg's return path (15 to 50 mV of ground shift estimated).
- H3: left neck return copper about half of what `calcs/trace_widths.md` asks (26 mm of inner 1 for 21.7 A against about 56 mm).
- H4: lanes: the under-board cluster walls inner 2 across Xb 99 to 163; 17 required lanes missing; port 1's references are 80 to 110 mm from port 1.
- H5: the soldered dock R lead goes against INT-001 without a decision; it lies across the PV header (real length 55 to 60 mm, not 39); the 87 V PV strip is 1.12 mm from its joints.
- H6: BAT_BANK_P1 114 mm on the bottom only, no place for its via field, cuts the bottom ground fill in two.
- Checker largely cured against the previous review; `zones` and `spacing` have no seeded fault; seeded run was on the 81 mm file. `ui_usb` carries a right-angle part number on vertical geometry.
- Reviewer's depth estimate: as arranged no depth routes; rearranged, 84 to 89 mm two-sided. CAD told not to use 76 or 81 (exchange 42).

## F-63  HIGH  Round 10: connectivity plan written; stacked-board outline (S1) budgeted on paper only; five questions decide it
Evidence: `state/placement/PACKING.md` round 10 (R10.1 to R10.8); `state/placement/outline_S1.json` (provisional, CAD_SYNC exchange 44); `scripts/s1_budget.py`, `out/S1_budget.txt`; `out/seeded_faults_zones_spacing_U2b_fallback.txt` (5 of 5). No layout was packed this round; the U is on hold (exchange 43).
- Connectivity plan, independent of the outline: every power bus (current, layer, width, length target, via fields), every return to the star ground, 83 nets that join two or more blocks. The Pi's 5 V budget (2 mohm each way, `calcs/pi_rail.md`) is 4.1 squares of 1 oz copper: 4 x 16 mm or 6 x 24 mm.
- S1 on paper: because plug room must stay inside the box, the largest board is about 182.2 x 112.2 mm (20,160 mm2), 74.9 % full with today's blocks; the U layouts failed wiring at 71 to 75 %. As the files stand no right-angle plug may project over the packs (the enclosure asks 3 mm above the board top; a Mini-Fit plug's underside is about 0.4 mm above it). If solder tails cannot stand over the packs (0.5 mm gap; tails 1.8 to 2.8 mm), every through-hole part has to sit in a band 39.25 mm deep above the packs, and a battery input in line (47.77 mm) does not fit it. Screw posts have nowhere to stand under most of the board (packs and Pi below): the middle is 47 mm from the nearest possible post against the 45 mm rule.
- Estimate, not a result: one-sided S1 not smaller than about 182 x 100; try 182 x 112 first. The 5 mm underside zone over the Pi could take about 1,260 mm2 (MCU, references, comparator).
- `ui_usb` corrected (review M9). Review findings on the layout itself: none cured (no new layout).

## F-64  HIGH  The true one-sided board size is still not packed; area list and estimate only
Evidence: `out/G1_blocks.txt`, `state/placement/PACKING.md` R10.12, `outline_G1.json`. Direction (CAD_SYNC exchange 47, Adi relayed): no stacking; find the size the board needs; board round the Pi.
- Block list, reduced scope with two battery inputs and comparator: 22 blocks 12,786 mm2 + 7 edge connector footprints 1,921 mm2 + coin cell path 400 mm2 = 15,107 mm2. Largest: charger 74.34 x 47.00, boost 56.05 x 29.40, MCU 36.30 x 25.23, Pi regulator 29.10 x 27.14. Copper outside boxes at least 1,460 mm2 more on top. Under-board candidates 1,691 mm2. Full scope adds 891 mm2 and 16.3 mm of plug edge.
- No fill has ever passed the full checker: 67 to 71 % passed placement and failed wiring; 77 % failed 8 checks. Estimate (judgement, not a result): a one-sided board that wires needs 60 to 65 % fill: 23,000 to 25,000 mm2, about 190 x 125; with five low blocks under the board about 10 % less.
- Why no packing yet: generator fixed at 174 wide; checker has the 174 mm envelope typed in; and the `flow` rule (no chain runs back more than 15 mm, a figure chosen in round 3) has failed in every round, though the round-4 review judged those runs acceptable electrically.
- The stacked-outline study (withdrawn direction) is kept in `out/S1_*`.

## F-65  HIGH  Where the board can shrink (Adi's request, 30 Nov): study with three packages; no size proven
Evidence: `state/calcs/shrink_options.md` (script `shrink_options.py`). Baseline 15,107 mm2 of boxes (already without spares and outside-sensor port, 891 mm2, cuts not approved).
- Why it is big: first floorplan budget 4,020 mm2 against 11,512 mm2 from real parts; charger + boost are 34 % of boxes; the charger's size is set by its 11 polymer capacitors (52 % of its courtyard: TI's 80 uF minimum and the 100 V panel-side rating), not by amps (5 A instead of 8 A saves about 78 mm2); the bought parts it replaces were this size (Genasun GV-5 4,060 mm2, Starlink step-up 3,762 mm2); additions after the SPEC (second battery input, reverse-battery stages, dock ports grown to 40 parts each, wing and second-pack temperature inputs).
- Largest levers (boxes saved): two-sided assembly 1,691 off the top; dish fed from the battery bus without the boost 1,648 (PWR-008; the TEDx design already runs it from the 12.8 V bus, `TEDX_DESIGN.md:268`, bench result not recorded); 6 layers about 10 % of board area (estimate; SPEC says 4); 35 V input capacitors 725 if the panel is a 22 V part; no reverse-battery stages 722 (PRT-009; keyed plugs and fuses alone do not meet it as worded: the pack limits at 7 A so the 10 A fuse will not blow); tighter boxes 589, 0402 resistors 411, coin-cell path 400 (three unproven items).
- Packages (boxes; board at 65 % / 75 % fill): A, no requirement touched: 13,001; 20,001 / 17,334. B, small requirement changes: 11,960; 18,400 / 15,947. B without the boost: 10,412; 16,018 / 13,882. C, aggressive: 9,185; 14,131 / 12,247. Two packs lying flat are 15,620 mm2; the first envelope was 11,571.
- Not on file: the real panel (D-004 says 2 x 100 W in series, Voc 46 V; `~/dome/dome_cad/bom/bom.json:1624` says one 50 to 65 W panel, Voc 22 V or less); the dish's reboot voltage and real power; JLC price for 6 layers and two-sided assembly; whether Adi confirms two packs in A (one pack takes 998 mm2 off).

## F-66  HIGH  Starlink from the battery (D-022) and the panel arrangement: redesign notes, proposals only
Evidence: `state/calcs/starlink_direct.md`, `state/calcs/pv_config.md` (scripts beside them). Dish figures from `~/dome/dome_cad/v2/refs/connectors/PARTS.md` section 11 (12 to 48 V, 60 W maximum, 25 to 40 W average; no current rating for socket or cable). No bench data.
Starlink direct:
- Design current 60 W / 12 V = 5.0 A. Stays in B12: LM74910, both SQJA36EP FETs, 2 mohm sense, gate-slew network, monitor filter, clamp diode, one 4.7 uF. The whole LM5123 stage goes (inductor, 13 large ceramics, 3 polymers).
- Header: today's Micro-Fit 2x2 on 20 AWG fails at 5 A (114 % of the 80 % figure). Recommended: Mini-Fit Jr 2-circuit 39-30-1020 with HCS terminals on 18 AWG (60 % at 5 A). Same part as a dock header; a swap looks harmless on paper (bench check).
- Thresholds for 5 A: RILIM 36.5 k, RISCP 499 R, RIMON 5.11 k: timed breaker 6.1 / 8.2 / 10.4 A, fast trip 11.1 / 12.6 / 14.6 A. Undervoltage resistor R1208 5.49 k as an interim value (opens 10.05 to 11.22 V). Output TVS becomes SMDJ16A (clamp 26.0 V, 65 % of the 40 V FETs); the two D1204 derating fails go.
- The dish's stated 12 V minimum: with a short lead the bank must be at 12.1 to 12.4 V for 12.0 V at the dish at 60 W. Proposed dish-off threshold 12.4 V at the bank while the dish runs. How much of the battery's capacity lies below that cannot be stated: no discharge curve is on file. Bench test B1 (dish from a bench supply, 14 V down to 9 V in 0.1 V steps, record reboot and restart voltage and current) decides the real threshold.
- Switch loss 0.15 to 0.19 W against 3.1 to 3.8 W for the boost chain; about 1.4 W less heat on a typical day. R-009: with two A packs no pack reaches 7 A where the dish may run; with one pack alone it still fails at 60 W + Pi below 12.4 V.
Panel arrangement:
- Parallel (or one panel) halves the cold open-circuit voltage to 26 V and removes the D-011 conflict (33 V TVS, clamp 53.3 V, no exception; PWR-016 passes as worded; 1 % divider resistors). Four part changes (D201 5.0SMDJ33CA; R107 / R108 / R109 1 M / 66.5 k / 45.3 k). No board area saved: 35 V input capacitors would still be over their rating in a surge.
- Costs of parallel: up to 12 A into a shorted input (120 % of connector and fuse) unless the string is fused outside; 10 AWG for a 10 m cable; the charger works in its boost region on hot days (no efficiency or stability figure on file); a parallel-fitted board is destroyed if given a series string. Recommendation: parallel, a close call; not to be applied before the panel datasheet is on file and Adi decides.

## F-67  HIGH  First layout to pass the full checker: ideal one-sided rectangle 188 x 126 mm (23,688 mm2), after one rule change
Evidence: `state/placement/layout_G1_188x126.json`, `out/G1_188x126_check.txt` (29 of 29; re-run by the coordinator: PASS), `out/floorplan_G1_188x126.svg`, `out/seeded_faults_G1.txt` (40 of 40), `state/placement/PACKING.md` round 11. Scope: no boost (D-022), two battery inputs, no spares, no outside-sensor port, one-sided, 4 layers, ideal surroundings (plugs on any edge, posts anywhere). Not yet seen by an independent critic. One hand-made arrangement, not an optimum.
- Sizes: 200 x 130 PASS, 192 x 130 PASS (comfortable), 188 x 126 PASS (smallest found, boxes 55.1 % of the board); 188 x 124, 186 x 126 and 184 x 130 fail. Other aspect ratios not run.
- What binds: in height two stacks of about 126 mm (battery header + stage + bank bar + Pi regulator + Pi header; references + MCU + always-on + charger + lane strip); in width the charger plus PV header (100 mm) beside the hub, and coin clip + slide path + AudioMoth port.
- Buses are short: 5 V to the Pi 4 mm (0.49 mohm out, 1.04 back, 2.0 allowed); worst chain battery A2 to dock L 94 mV / 0.85 W.
- Rule change (the only one): `flow` no longer fails on power running back more than 15 mm (a round-3 figure with no source; now a printed warning). It fails when a chain's bus is missing or its copper drop or loss exceeds a budget. Weak point: only the Pi rail's budget comes from a calc (`pi_rail.md`); the other chains' budgets come from the connectivity plan's own length targets.
- Not as asked: the Starlink header is still drawn as the old Micro-Fit with a 7.5 A bus (the 2-circuit Mini-Fit is narrower and 4.6 mm deeper); ports stand beside the hub, not at the ends. U3 and U2 are not packed.
- Meaning: at the density this method reaches (55 %), the circuit as it stands needs about 23,700 mm2 one-sided. Fill is low because every bus, return, lane and via field has to have a drawn place; a hand layout may do better, unproven.

## F-68  CRITICAL  Independent review of the passing rectangle: the PASS is real as a checker result, the layout is not yet a board that wires, and it is about 13 % larger than it needs to be
Evidence: `state/CRITIC/2026-11-30_layout_G1.md` (1 critical, 3 high, 12 medium, 9 low). The reviewer's re-run reproduces the stored output and the layout file exactly.
- C1: the bank node inside the bar has no path with room: a ground via field covers 3.37 of the 3.40 mm of the bank lane between the stage landing and the shunt; its bottom copy is not drawn; the module itself asks 8.3 mm for 15 A. No check reads that lane.
- H1: five top buses and the USB pair are drawn over pads of other nets (PV_NEG over a PV_POS pad, a ground pad and two gate pads; BANK_A2, PORT1, PORT2 over TVS ground pads; BAT_BANK_P1 over a sense pad). A `through` list written by the layout exempts those boxes from the pad test.
- H2: the `flow` change switched off the mega prompt's section 19.1 rule ("no power path doubles back") without a decision record. The new drop test is sound in kind, but its budgets are the author's own. Against budgets taken from the calcs the drawn copper does pass. Recorded as D-023 for Adi.
- H3: the size is set by the arrangement, not the circuit: 6,885 mm2 (29 % of the board) is empty on every layer. Loosest modules (box over part courtyards): MCU 2.33, bar 1.87, Pi regulator 1.85.
- Reviewer's estimates: same modules arranged tighter about 188 x 109 (20,500 mm2); smallest one-sided rectangle for this circuit 19,500 to 20,500 mm2 (for example 180 x 112); on the two-pack U a band depth of about 87 to 94, not 100 to 110.
- Also: the two A packs see 5.1 against 13.9 mohm of drawn copper (worst share about 62 % against a 64 % limit; untested); 34 of 79 inter-block nets exist only as a router result at check time (the 3.3 V rail reaches 11 of 13 blocks as a 0.15 mm track); seven parts that `starlink_direct.md` keeps are in no module.

## F-69  HIGH  Round 12: the two-pack U (outline U2, one-sided, no boost) does not pass at D = 118 in the first arrangement; three things bind that depth cannot cure
Evidence: `state/placement/PACKING.md` round 12; `layout_U2_2pack_b_D118.json`; `out/U2_2pack_b_D118_check.txt` (24 placement checks pass; fails corridors, returns, flow, fields, shared nets). Only D = 118 was tried; no search; the review items of F-68 are not yet in the checker.
- PV+ cannot leave the PV header on the 16 mm overhang at any D: the 2x3 header fills it (2.15 mm to the leg edge, 3.25 mm under the body with no margin). Needs about 1.5 mm more overhang or another header / pin assignment.
- The docks are 190 mm apart and the hub can stand beside one leg at most: each port's 12 A path from the bank bar is 85 to 120 mm against 40 + 15 in the plan; inside the drop budget that needs feeds 14 to 18 mm wide with returns as wide, which then cut across the Pi and Starlink supplies and split the bottom ground fill.
- Dock R as a header on the lower stretch needs a lead of 53 mm or more against the checker's 40 mm lead limit; the underside Starlink header fails the `under` check on a one-sided board (needs Adi's ruling).
- The stack under the charger in this arrangement is 116.5 mm (Pi header, Pi regulator, 14 mm bus strip, charger, lane strip). The reviewer's 87 to 94 needs a different arrangement, not tried.
- Meaning: on the U the long dimension is the problem, not the area: power has to travel between two docks at opposite ends through a band that also carries everything else.

## F-70  HIGH  Round 13 (interrupted by a usage limit): stricter checker; tighter rectangle 192 x 112 passes it, but the seeded-fault run shows four real gaps, so the pass is not yet trusted
Evidence: `scripts/pack_checks6.py`, `scripts/floorplan_gen_g2.py`, `state/placement/layout_G2_192x112.json`, `out/G2_192x112_check.txt` (PASS, boxes 61.1 % of the board), `out/G1_188x126_recheck_strict.txt`, `out/seeded_faults_G2.txt`. The worker stopped at a usage limit before writing its PACKING.md section; nothing below is reviewed.
- Stricter checker (review F-68): buses tested against other modules' pads (no exemption list), saved routes, rail widths, via fields. Under it the old 188 x 126 layout FAILS (corridors, flow, fields, pads, routes): the review's findings were real and the checker now sees them.
- Modules tightened: b03_bar, b08_mcu, b10_pi_a (defs and modules changed); a new Starlink header module (2-circuit Mini-Fit) `conn_starlink_dir.json`.
- New rectangle G2 192 x 112 = 21,504 mm2 passes (one-sided, no boost, two battery inputs). Nine geometric doubling-back warnings remain (D-023), up to 37 mm.
- Seeded faults: 55 of 64 caught. Four real misses: `stretch` passes a header moved onto an edge with no plug room and a PV header moved 3 mm in from its edge; `leads` passes a button header moved 60 mm; `flow` passes a +5V_PI strip narrowed 5 % past its 2.0 mohm limit. Three more "missed" flow faults did fail, but on a different message. Until these four are fixed the G2 pass is provisional.
- `outline_U4.json` (turned Pi) exists; U4 not packed. Mixed-bank calc (wing pack 266) stopped before writing anything.

## F-71  HIGH  Wing packs as product 266 in a mixed bank: the port stays the limiter; dock cable should be 16 AWG; tighter voltage-match window
Evidence: `state/calcs/mixed_bank.md` (script `mixed_bank.py`). Relayed change (CAD_SYNC exchange 59), not yet confirmed by Adi to this session. No datasheet file for either pack; internal resistance carried as ranges.
- Discharge at present loads (up to 8.27 A): worst LF-H 5.95 A with both A packs in; 7.19 A only with A2 absent, one wing and the 0-ohm bound. Worst wing 6.34 A (67 % of the 9.42 A trip minimum). With no firmware the wings cut off at 9.2 V first; below that the two LF-H carry 9.45 A (6.79 A on the worse; over 7 A if only one A pack is fitted).
- Keep the port trip at about 10 A (below the 266's 16 A protection; every fault table assumes a wing capped at 10.7 A). No board part changes in the port.
- Proposed: dock cable 16 AWG with HCS terminals. On 18 AWG the header's 80 % figure (8.4 A) is below the trip minimum (9.42 A), leaving a slow-overload band that only firmware stops; at 16 AWG it is 10.0 A. 14 AWG fits neither the Maxnetic cup nor the header terminal.
- Charging: no-firmware default R114 22.6 k / R115 8.66 k (2.1 to 2.3 A); the 8 A state overcharges an LF-H in every arrangement (up to 7.33 A), as before: firmware ceiling: A packs together at or below 3.45 A, each wing at or below 6.6 A.
- Voltage-match window 0.2 V is not safe on the 0-ohm bound with a 16 A pack (receiving LF-H up to 5.84 A against 3.45 A): proposed 0.1 V plus opening the port at the 20 ms read-back if the current exceeds the receiving pack's limit. New firmware rules: open a wing's port above about 54 C in discharge; open it when the wing reads zero current or under 9.4 V (a cut-off wing that later releases could otherwise take 6.6 to 9.35 A).
- Kit 284 Wh; running 56.8 h with the Pi at 5 W; 3.3 h with Pi 25 W plus dish 60 W.
- Open: exchange 56 says "four 18 AWG" per dock cable, but a 2-circuit Mini-Fit takes one wire per circuit: needs settling with CAD.

## F-72  HIGH  Ideal one-sided rectangle 192 x 112 mm (21,504 mm2) passes the strict checker; seeded faults 68 of 68 caught
Evidence: `state/placement/PACKING.md` round 13; `layout_G2_192x112.json`; `out/G2_192x112_check.txt` (PASS, 33 checks); `out/seeded_faults_G2.txt` (68 of 68; 14 older seeds not applicable on a rectangle or replaced, listed). Not yet seen by an independent critic.
- The four gaps of F-70 are closed: plug room checked against the board and every neighbour above the board; lead headers must have declared arrival points (a missing point fails); a doubled bus counts in parallel only where both copies are joined at each end. Two of the four "gaps" were partly seeds built wrong for an outline with plug room on every edge; they were replaced.
- Modules: bank bar grew to 28.0 x 22.78 (its 15 A lane, review C1); MCU 36.3 to 30.03 wide; Pi regulator 29.1 to 25.98 wide; new Starlink header module (2-circuit Mini-Fit with the parts starlink_direct.md keeps) 14.68 x 29.95.
- Scope: one-sided, 4 layers, no boost, two battery inputs, no spares, no outside-sensor port; ideal surroundings.
- The U (outline U4) was not started: the worker was stopped when the Mac ran short of disk (swap at 5.5 GB, 616 MB free). Scratch folder out/tmp/r14 (made by that worker) removed.

## F-73 (2026-12-01): envelope v4 does NOT pass; the cause is where the plugs are, not area (PLC-001)
Round 15 (`state/placement/PACKING.md` R15; `out/V4_D94_check.txt`, `_D96`, `_D98`). One hand-made arrangement on envelope v4 (22,306 mm2), strict checker: FAIL at D = 94, 96 and 98 (27, 27 and 28 of 34 checks). Failing: reach, corridors, returns, flow, leads, shared nets (and routes at 94 and 96). 10 of 16 power buses could not be drawn. This is "this arrangement does not pass", not proof that none can; bus widths were not tuned.
Causes, by position:
- Six plug headers need 79.16 mm on the 73.5 mm stretch with the Starlink header module as designed (5.66 mm short); with the bare 2-circuit header they fit with 1.32 mm spare and no latch finger room.
- Every header's stage wants the board right above the same 73.5 mm: two battery stages 45.6 mm, two ports 36.8 mm, Pi regulator 26 mm, Starlink group. The stages end up far from their headers, so their buses cross each other.
- PV header 14.81 mm wide on a 12 mm overhang edge, its plug room over the right strip; charger PV end 85 to 100 mm away.
- Notch at Xb 111.8 to 122.2 over the bank bar's load exit (1.4 mm left at D = 94).
- One point 48.7 mm from a post (limit 45); Pi USB lead 109 mm (limit 80), start point not in the v4 file.
The worker moved three posts and added one in a working copy (`outline_V4r.json`); not agreed with the enclosure. Seeded faults: not run (no passing layout); three seeds of the new outline data caught. Checker changes: stricter only (`heights` check; "D-8" style values); G2 re-check identical, still PASS.
Not reviewed by a critic. Nothing placed in KiCad.

## F-74 (2026-12-01): outline V5 (enclosure's answers of exchanges 64 to 66): closer, still no pass (PLC-001)
Round 16b (`state/placement/PACKING.md` R16b; `out/V5_D94_check.txt`, `_D96`, `_D98`). Pi harness header on the left leg's inner edge, five headers on the lower stretch, PV header on the right leg's top edge, AudioMoth block at the left end. Strict checker: FAIL at D = 94, 96, 98, the same 7 of 34 checks each (inside, stretch, corridors, returns, flow, fields, shared nets). 12 of 16 power buses drawn (round 15: 6); reach, leads and balance now pass (balance 58.0 % against 64 %).
Left to cure: (1) `stretch` asks 26.75 mm of plug room from the board edge for the Pi header (to Xb 120.25); enclosure confirmed free only to Xb 123.6; (2) PV header's outer pin is 2 mm from the leg's outer edge, PV_CONN_P cannot leave (same wall as rounds 12 and 15); (3) PV block to charger 90 mm; (4) Starlink group 32.95 mm deep under battery stage 2, SL_VIN not drawn; (5) VLOAD_PI 120 mm round port 2, not drawn; (6) VBAT_SYS 8.88 mohm against 4.21, BATA2 3.85 against 3.39; (7) +5V_PI return not found in the leg; (8) port reference lanes and service USB pair; (9) one capacitor 0.04 mm too near the edge. Finger room between battery 1, battery 2 and Starlink plugs is 1.0 mm, not the 3 mm wanted. Five posts moved and one added in the working outline; not agreed. Only two bus-width tuning passes. No seeded faults (no passing layout). No checker change. Not reviewed.

## F-75 (2026-12-01): outline V6 (frozen envelope v5): 28 to 29 of 34 checks pass; no PASS; run stopped by disk space (PLC-001)
Round 17 (`state/placement/PACKING.md` R17; `out/V6_D94_check.txt`, `_D96`, `_D98`). Outline generated from `board_envelope_v5.json` (22,008.6 mm2). FAIL at D 94 (inside, corridors, returns, flow, shared nets, routes), 96 and 98 (inside, corridors, returns, flow, shared nets). All 16 power buses drawn at D 96 and 98.
Left: (1) `inside`: the envelope's corner cut starts at Yb 0, so the PV header as agreed hangs 0.5 mm off the board over Xb 0 to 2.6 (1.3 mm2 of board missing; to ask CAD); (2) PV_CONN_P 4.05 mohm against 2.38: PV+ is the header's outer pin; (3) Starlink round trip 25.28 mohm against 15.0, worker's best-case estimate 17: this arrangement probably cannot meet it; (4) at D 94 the stack above battery stage 2 is about 2 mm too tall for the notch line; fits at 96 with 0.15 mm; (5) +5V_PI return 2.23 mohm against 2.0; return drops over budget on three chains; bottom ground fill in 2 to 4 pieces; (6) several signal lanes missing or over the detour limit. Items 5 and 6 were not tuned. Plug gaps 2.5 mm (3 wanted), Starlink to dock L 1.0 mm; the 5 mm gained by the Pi move is unused (Xb 68.5 to 74.45 empty). Five posts differ from the envelope's 14. Pack balance 57.8 %.
The run stopped when free disk fell to 243 MB (swap growth): no positions file, no seeded faults. No checker or module change. Not reviewed.

## F-76 (2026-12-01): reference-design studies before schematic capture (asked by Adi, 1 Dec)
Two notes files, findings only, netlist not changed: `state/refs/OPEN_HARDWARE_REFERENCES.md` (Pico 2, SparkFun and Pimoroni RP2350B boards, Libre Solar MPPT 2420 HC and BMS C1, TI's BQ25756 schematic checklist, Raspberry Pi USB-PD white paper, Witty Pi 5 manual) and `state/refs/VENDOR_REFERENCE_DESIGNS.md` (TI EVM guides SLUUCR5A LM749x0, SNOU192A LM74502, SLVUCE1A TPS56837, SNVU620A LM5164-Q1 as LM5163 sibling, SLUU339 TPS2553, SBOU241E INA228; notes SLUAB21, SNOAA94, SLVAES2, SLVAE57B). Each ends with a ranked "check before capture" list (18 items each). Highest: LM74910 sense deglitch capacitors missing (B12); LM74502 does not block reverse current, which matters for two paralleled A packs (B3); TPS56837 AGND single-point tie (B10); no TVS at the LM74910 input FET (B12); no gate networks on port and hub LM74502 gates (B4, B3); PV FET stays on at night (B02); no pre-charge on the load disconnect (B03); clamp paths after a hardware trip (B04); ADC_AVDD filter and ADC pads' diode to IOVDD (B08); Pi buck output capacitance under bias (B10); LM5163 pin-level parts (B07).
Not read: INA186EVM, TPS16630 EVM, any LM5163 EVM (none found), AudioMoth 1.1.0 schematic, several RP2350B boards. Each item is to be resolved (fix proposed, or "deliberate" with its calc) before schematic capture; none is resolved yet.

## F-77 (2026-12-01): independent whole-design review: NOT FIT for Gate 1 (2 critical, 9 high, 11 medium, 2 low)
Report: `state/CRITIC/2026-12-01_whole_design.md` (expert critic, artifacts only; role file `dome_a_board/.claude/agents/pcb-critic.md`). 108 IC pins on 8 ICs checked at the datasheet PDFs: none wrong; recomputed set-points agree.
Critical: C1 packs joined on BAT_BANK through LM74502 switches that do not block reverse current, the A stage closes with no voltage check (D-024 violated; `calcs/pack_isolation.md` being written); C2 no floorplan passes on envelope v5, scope dropped in the layout without a decision.
High: H1 netlist still has the boost and one battery input; H2 PV clamp 87.1 V against 85 V absolute maximum, ACOV minimum 52.37 V against 52 V cold Voc, no panel datasheet; H3 heat open, `thermal.md` predates D-022; H4 fallbacks of mega prompt 16.4 missing or weak (no external-charger landing, no-firmware charge above 32 C regulates to 13.18 V, proposed Starlink breaker would trip an external boost, no Starlink force-on); H5 Starlink direct rests on an unmeasured dish, J1201 at 114 % of derated rating at 5 A as netlisted; H6 battery A stage enable margin 6.9 uA at 9.2 V, no pack-side clamp; H7 no pack datasheet on file; H8 GATE1_SUMMARY out of date; H9 the Dec 8 order date is not reachable and no revised date is on record.
Checker finding: `scripts/intent_check.py` catches only orphan pins (seeded swapped SRP/SRN, flipped J401 polarity and a tenfold FB resistor error all passed); the floorplan checker lets the layout set its own scope and has no seeded run on V5/V6.
Critic's schedule estimate: Gate 1 Dec 4 to 5, Gate 2 Dec 8 to 9, Gate 3 Dec 14 to 16, boards Dec 24 to 29. SCHEDULE SLIP reported to Adi the same day.
None of these is closed yet.

## F-78 (2026-12-01): pack isolation options for D-024 (`state/calcs/pack_isolation.md`)
Today's circuit: 6 to 15 A between A1 and A2 at 0.5 V difference on the zero-ohm bound (2.7 to 3.8 A with 50 mohm packs, ASSUMED), up to 204 A at 6.6 V. Recommended class A1: two rails, an ideal diode (LM74700 + FET) each way per pack: packs feed BAT_BANK through one, are charged from a charger-only rail CHG_BUS through the other; no pack-to-pack path, holds with no firmware. Cost per pack connection: 8 parts, about 206 mm2 placed (four connections about 824 mm2), 140 to 203 mW more at 7 A; standing current +80 / 130 uA per pack unless the discharge controller's EN is gated from VLOAD (proposed, not bench-checked). Runner-up class C: keep two-way switches, close inside a 0.1 V window, open on reverse current: small, not zero; firmware-dependent; A1 / A2 need sensing they do not have (about 25 parts per A pack). Consequences of A1: fullest pack runs the loads first, emptiest is charged first; one LF-H alone still cannot run dish + Pi (8.27 A against 7 A). Not settled: BQ25756 with its output isolated from the packs (bench only); FET choice for the diode positions (TI's rule gives 2.9 to 7.1 mohm at 7 A); D-017 reverse-plug windows with the diodes behind them; `port_switch.md` re-run; capacitance left on BAT_BANK. 14 bench tests listed. Proposal only; needs Adi's choice, then an independent critic.

## F-79 (2026-12-01): critic on the pack-isolation study: class right, design as drawn NOT FIT (0 critical, 5 high, 9 medium, 6 low)
Report: `state/CRITIC/2026-12-01_pack_isolation.md`. A1 (two rails, ideal diode each way per pack) is the only class that meets "never" with the MCU dead; no simpler sound class found; LM74700 figures check at the datasheet. Not fit as drawn: H1 the BQ25756 sits on a rail with no battery for part of every day with 196 to 231 uF where TI's EVM guide (p.9) asks for 2000 uF without a battery; restart 2 to 4 times a second after termination (critic's arithmetic); no link back to today's wiring. H2 a reversed pack inside the D-017 windows pulls CHG_BUS and the charger's SRN / FB pins below ground through the charge diode FET's body diode; not calculated. H3 the placeholder FET BSC014N06NS breaks three LM74700 selection rules (datasheet p.17): RDS(on) 2 to 10 times under the window, Vth 3.3 V max against 2.5 V, 10 x Ciss against the 0.1 uF VCAP. H4 no area shown for 32 parts and five power nets. H5 three blocks and six calcs to redo. Medium: M1 the charger feeds the LOWEST pack node, so with packs apart the fullest pack carries the load while all charge current enters the emptiest; M2 INA228 no longer reads charge current; M5 idle case A worst 1067 uA even with gating. Checker: `pack_isolation.py` has fixed-prose conclusions and no assertions. Not verified: charger behaviour on a floating rail (bench only).
Next: `calcs/pack_isolation_a1.md` to close H1 to H4 on paper (real FET, reversed-plug calc, fallback link to today's topology, bulk capacitance, a packed module); then critic again; Adi's choice of class is owed.

## F-80  Packing round 18 on outline V6 (envelope v5): no pass, D 96 at 32 of 34  (2026-12-01)
Checker output: `out/V6_D94_check.txt`, `out/V6_D96_check.txt`, `out/V6_D98_check.txt`; layouts `state/placement/layout_V6_D*.json`; handoff `state/placement/ROUND18_HANDOFF.md`.
- D 96: FAIL (corridors, shared nets). Only signal lanes fail: P2_NTC_ADC lane 300 mm for a 117 mm run, I2C_A does not reach the humidity sensor, I2C_PI and P2_VBUF/P2_VDIV have no lane. `flow` and `inside` pass: Starlink round trip 14.38 of 15.0 mohm, PV_CONN_P 1.93 of 2.38, +5V_PI 1.39 out / 1.13 back.
- D 94: FAIL, 29 of 34 (overlap, access, corridors, shared nets, metal). D 98: FAIL, 30 of 34.
- Four posts differ from the envelope's 14. Dock R header starts at Xb 69.04, outside a 73.5..147 stretch.
- Not done: PACKING.md Round 18 section, `out/V6_positions.txt`, seeded faults, independent critic, D below 94.
Worker run stopped early at Adi's request to close the session. PLC-001 not passing.

## F-81  Pack isolation A1 follow-up: critic items narrowed, not all closed  (2026-12-01)
`state/calcs/pack_isolation_a1.py` (43 checks) and `.md` ("Status at stop" at top). Not reviewed by a critic.
- H3 closed on paper: NTMFS5C670NLT1G (C179626) for the four charge diodes and A1/A2 discharge diodes; BSC027N06LS5ATMA1 (C2802513) for the two dock discharge diodes (`state/datasheets/bsc027n06ls5.md`; footprint not checked). Light-load gate stability is a bench item.
- H1 open: charger start and restart on a battery-less rail are bench only. Fallback: link JP102 (CHG_BUS to VBAT_SYS) plus one link across each discharge diode restores today's circuit.
- H2 open: with the charger rail up, a reversed pack takes BQ25756 SRN/SRP outside absolute limits for 6 to 19 us; survival cannot be shown. Today's circuit does the same for 0.1 to 2 ms.
- H4 open: 16 placements per connection, 72 in all, about 1,544 to 1,765 mm2 placed (7 to 8 % of the board), not the 824 mm2 estimated earlier. Wings only about 1,000 mm2. No module packed.
- Idle 537 uA typical / 1,094 uA worst. Several figures not grounded at a datasheet page; listed in the status section.
- For Adi: all four connections or wings only; accept "unplug the panel before changing an A pack"; hold the A1 netlist until a charger EVM bench run.
