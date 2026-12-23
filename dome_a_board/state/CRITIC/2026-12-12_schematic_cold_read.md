NO: a senior reviewer would not call this schematic "a big mess" again, because the circuit can be read off every one of the 16 function sheets without hunting; he would send back one mis-drawn corner on the two dock sheets (13, 14) and complain about roughly 45,000 words of text on the sheets, numbers that differ between sheets, and a drawing that never says where it departs from SPEC.md.

Scope: cold read of `/Users/sandhyakothuri/dome-a-pcb/out/schematic/dome-a-core.pdf` only (18 pages, A3, KiCad 10.0.7, plotted 10 Dec 2026). No netlist, notes, state files or KiCad files were opened before sections 0 to 7 were written. `state/SPEC.md` was opened afterwards, for section 8 only; sections 1 to 3 were not edited after that. Findings: 0 C, 1 H (readability, sheets 13/14), 7 M, 9 L. This is a readability verdict, not an electrical one.

## 0. Sheets 1 and 2

- Sheet 1 (block diagram) exists. One box per function sheet, power flows left to right, each arrow carries a rail name, volts and amps, plus a contents list. It shows power only. Control (Pi GPIO, I2C, NTC inputs) is not drawn; a text line sends the reader to sheet 2.
- Sheet 2 (power tree) exists. It is a table, not a tree: 14 rails, each with source -> load, voltage, max current, enable, and default with no Pi. It answers question 3 on its own.

## 1. What the board is (five sentences, written before opening SPEC.md)

1. It is the power and I/O board of an unattended solar station ("Dome A core board"): a solar charger, a battery combiner and three switched load outputs, with a Raspberry Pi 5 as the only controller (no MCU on the board).
2. In: one series PV string (44 V typical, 52 V design maximum, about 6 A Isc assumed) on J201; up to four 4S LiFePO4 packs, two internal "A" packs (J301, J321, 57.6 Wh each, own NTC on J101 / J102) and two "wing" packs on dock connectors (J401, J431, 84 Wh each, NTC on J402 / J432).
3. In from the Pi over one 20-pin harness (J1001): seven GPIO enables, I2C bus A, and the Pi's own 3.3 V, which powers the board's monitors.
4. Out: 5.16 V at 5 A to the Pi (J1001), switched battery voltage (9.2 to 14.6 V) at 5 A design to a Starlink Mini (J1201), 5 V at about 0.5 A plus USB data pass-through to an AudioMoth (J1401, data from a Pi USB port on J1402), and a panel button with LED ring (J1701).
5. Telemetry out over I2C: charger BQ25756 (0x6B, behind a buffer), bank current and voltage INA237 (0x40), four per-pack charge currents PAC1954 (0x10), wing NTCs and Starlink current ADS1115 (0x48).

Not stated anywhere in the PDF: what "Dome A" is, what the station does, where it is installed. The reader infers it from the loads.

## 2. Main power path (from the drawing)

| Step | Sheet | Path | Volts | Amps |
|---|---|---|---|---|
| PV in | 3 | J201.3 -> F201 10 A 125 V -> PV_POS; return J201.1 = PV_NEG -> Q201 (low-side reverse-polarity N-FET) -> GND. TVS D201 + D204 line to line, D205 across Q201, D206 and D207 PV_POS to GND | 44 V typ, 51.64 V cold Voc, 87.1 V at the TVS clamp | 6 A Isc assumed, 7.4 A design |
| Charger input | 4 | PV_POS -> 4 x 15 uF -> R101 2 mohm (input current sense) -> 4 x 15 uF -> CHG_VIN | as above | input limit 6.71 / 6.99 / 7.27 A (R117) |
| Power stage | 5 | CHG_VIN -> Q101 / Q102 -> L101 10 uH -> Q103 / Q104 -> CHG_OUT (BQ25756 4-switch buck-boost, 250 kHz) | 36 V in, about 13.5 V out | 7.64 A max out |
| Charger output | 6, 7 | CHG_OUT -> output caps -> R102 5 mohm (battery current sense) -> CHG_BAT | 13.48 V hold (default), 14.2 V absorb (Pi GPIO24) | ceiling 2.30 A (no Pi) / 6.17 A (A pair) / 7.64 A (dock), 8.5 A net class |
| OV barrier | 10 | CHG_BAT -> JP101 1 mohm link -> Q108 (ideal diode) -> Q109 (OV switch, U105 LM74800) -> CHG_BUS | opens at about 16.5 V | 8.5 A |
| Charge paths x 4 | 11 to 14 | CHG_BUS -> 5 mohm shunt (R317 / R337 / R423 / R453) -> back-to-back FET pair (LM74800) -> pack node (PK_A1, PK_A2, P1_PK, P2_PK) | 9.2 to 14.6 V | A pack 3.0 A held by firmware, dock 2.85 A |
| Pack ports x 4 | 11 to 14 | pack connector -> 10 A MINI blade fuse -> pack node (16 V TVS "crowbar") -> two LM74700 ideal diodes in parallel -> BAT_BANK | 9.2 to 14.6 V, 26.0 V clamp | 7 A per A pack, 10 A per dock |
| Bank | 15 | BAT_BANK (D301 TVS) -> R501 1 mohm -> VBAT_SYS | 9.2 to 14.6 V | 12.6 A design |
| Pi | 16 | VBAT_SYS -> U1001 TPS56837 buck -> PI_5V_BUCK -> JP1002 link -> Q1001 / U1002 ideal diode -> +5V_PI -> J1001 pins 10 / 20 | 5.071 / 5.158 / 5.245 V, 4.88 V worst at the Pi | 5 A design, 5.84 A buck input, 9.8 A valley limit |
| AudioMoth | 18 | +5V_PI -> U1401 TPS2553 -> AM_VBUS -> J1401 | 5.3 V typed | limit 448 / 502 / 562 mA |
| Starlink | 17 | VBAT_SYS -> U1201 BTG7016A -> SL_VIN -> JP1201 1 mohm link -> SL_OUT -> J1201 | battery voltage | 5.0 A design, 6.7 A I2t curve, fast trip 8.6 to 20.0 A latched |

Everything in this table came from sheets 1 and 2 plus the top band of each function sheet. No hunting was needed.

## 3. Power-up with no firmware and no Pi attached

| Block | State | Why (sheet) |
|---|---|---|
| PV input, Q201 | ON in daylight, OFF at night | gate self-biased from PV+ by R201 / R202 (3) |
| Charger BQ25756 | ON, host-less, 13.48 V hold, 2.30 A ceiling | CE held low by R122 via JP102; CHG_VABS low by R113; ICHG ladder legs off (6, 7) |
| OV barrier U105 | ON while the charger output is up | EN/UVLO from VS through R173 (10) |
| A1, A2 charge paths | ON only if that pack's NTC reads 2.2 to 43.0 C | TLV7022 window on REGN (8, 9, 11, 12) |
| Dock (wing) charge paths | OFF | R429 / R459 2.7 k pull-downs on P1 / P2_CHG_EN (13, 14) |
| Discharge ideal diodes, BAT_BANK, VBAT_SYS | ON whenever a pack is plugged in | each LM74700 EN from its own pack node (11 to 15) |
| +5V_PI | ON above 11.85 V bus, OFF below 10.44 V; live on J1001 pins 10 / 20 with nothing plugged in | EN divider R1023 / R1007 (16) |
| Starlink output | OFF | R1211 pull-down (17) |
| AudioMoth USB power | OFF | R1402 pull-down (18) |
| PI_3V3 and everything on it | OFF: INA237, PAC1954, ADS1115, Pi side of the I2C buffer, wing NTC dividers, button LED | PI_3V3 comes from the Pi (15, 16) |

In short: sun -> charger -> the two A packs (inside their temperature window) -> bank -> 5 V rail runs on hardware alone. Wing charging, Starlink, AudioMoth, the 14.2 V absorb level and all telemetry need the Pi.

## 4. Per-sheet table

| Sheet | What it does | Followed without hunting | Worst readability defect | Score |
|---|---|---|---|---|
| 3 PV input | Fuse, five surge clamps, low-side reverse-polarity FET. In: PV string. Out: PV_POS | yes | What each of the five clamps (D201, D204, D205, D206, D207) is for is only in notes 7 and 8 (about 600 words) | 8 |
| 4 Charger input | Input bulk, 2 mohm input shunt, ACP / ACN filter, VAC feed, ACUV / ACOV divider. In: PV_POS. Out: CHG_VIN | yes | Net CHG_VACP is three labelled stubs on one sheet instead of one wire; R107 hangs from a label | 8 |
| 5 Power stage | Four FETs, inductor, gate drive, bootstrap, REGN. In: CHG_VIN. Out: CHG_OUT | yes | Eight gate / switch nets join the IC to the FETs by label (normal practice); 40 parts on the sheet | 8 |
| 6 Charger output | Output caps, 5 mohm battery shunt, FB divider with absorb switch, ILIM, FSW, TS, CE strap, I2C buffer | mostly | Three unrelated functions on one sheet; CE strap behaviour is only readable from a text box; C128 value text prints over C138 (B7); label CHG_ILIM sits on its own wire (C6) | 6.5 |
| 7 ICHG ladder | Resistor ladder on the ICHG pin, switched by FET pairs, sets the 2.30 / 6.17 / 7.64 A ceiling | yes | CHG_ICHG_N rail drawn in two pieces joined by name | 8.5 |
| 8 A1 NTC window | NTC divider, lead protection, window comparator, A1_CHG_EN | yes | None that blocks; label CHG_TS_RTN has a wire through it (B1) | 8 |
| 9 A2 NTC window | Twin of 8; thresholds come from sheet 8 | yes | Dead tap CHG_TS2_MID ("NOT READ by anything since V6") still drawn with its own label | 7.5 |
| 10 OV barrier | Isolation link, back-to-back ideal diode + OV switch, 16.5 V trip. In: CHG_BAT. Out: CHG_BUS | yes | Three not-fitted bypass provisions (JP103, JP104, TP112) share the sheet with the barrier they bypass | 8 |
| 11 Pack A1 | Fuse, TVS, two parallel discharge ideal diodes, charge shunt and back-to-back charge pair | mostly | Pack node drawn as two bands joined by the PK_A1 label; Kelvin taps are detached net-tie fragments in the bottom-left corner | 7 |
| 12 Pack A2 | Twin of 11 | mostly | Same as 11; captions differ from sheet 11 at the same positions (TP328 vs TP308, CHG_BUS captions) | 7 |
| 13 Dock R | As 11, plus Pi-driven charge enable and the wing NTC front end | mostly; no at C4 | U406 GND wire runs through the labels P1_NTC, P1_NTC_RTN and P1_PK into a GND symbol whose name is overprinted by a note; notes are in three places | 5.5 |
| 14 Dock L | Twin of 13 | mostly; no at C4 | Same as 13 (U436, P2_ labels) | 5.5 |
| 15 Bank and monitors | Bank TVS, 1 mohm bank shunt, INA237, PAC1954, ADS1115 | yes | Reference designators from four number ranges on one sheet (D301, TP302, R501, U465, C469) | 8.5 |
| 16 Pi supply | 5.16 V buck, bus under-voltage cut, ideal diode, 20-pin Pi harness | mostly | U1001 drawn turned 90 degrees with sideways pin names; FB returns by label | 7 |
| 17 Starlink | High-side smart switch with I2t curve, current sense to ADC, output clamps | yes | None that blocks; R1229 DNP fields under the SL_DAMP label | 8 |
| 18 AudioMoth / UI | USB power switch, USB data pass-through with ESD, button LED driver, button contacts | yes | USB data pair joined by labels across three symbols; R1701 / R1702 carry no part number | 8 |

Single change that would raise each score most:
- 3, 4, 5, 7, 8, 9, 10, 15: add the two boxes sheets 17 and 18 already have ("AT A GLANCE", "PROTECTIONS") and cut the numbered notes to what a reader of the circuit needs.
- 6: split into two sheets (power output + sense; straps + I2C buffer), or at least box the three functions.
- 9: delete the unused CHG_TS2_MID label or the split resistor.
- 11, 12: draw the pack node as one wire (charge pair output wired to the fuse node) and draw the Kelvin taps at the shunt.
- 13, 14: redraw grid C4 (move D403 / D404 beside J402, give U406 its own clear GND drop), keep the notes in one block.
- 16: draw U1001 upright with FB wired.
- 18: put part numbers on R1701 / R1702.

## 5. Protections and unusual items, per sheet

Sheet 3
- Protections: F201 10 A 125 V (overcurrent on PV+; the notes say a shorted TVS draws only the 6 A Isc and does not open it). D201 + D204 54 V bidirectional TVS, line to line (surge, shared so one part stays in rating). D205 bidirectional TVS across Q201 (holds Q201 VDS in a common-mode surge). D206 unidirectional TVS PV_POS to GND (positive common mode, night). D207 Schottky GND to PV_POS (negative common mode). Q201 + R201 / R202 + D202 12 V zener (reversed string). D203 + R203 (fast turn-off of Q201 when PV+ collapses).
- Unusual: PV- is not GND (flagged on TP202 and at J201: explained). D203 / R203 from gate to PV_POS (explained, note 6). TP203 "external-charger PV landing, NOT POPULATED. STOP: land nothing here" (explained only as a reference to a critic finding).

Sheet 4
- Protections: D110 / D111 / D112 Schottky clamps behind 10 ohm on VAC / ACP / ACN (negative surge below the pins' -0.3 V). ACUV / ACOV divider R107 / R108 / R109 (converter stops outside about 8.2 to 52.3 V; the notes say this is not surge protection). DNP damping leg R139 / C136.
- Unusual: 2 mohm sense resistor where the TI figure shows 5 (explained). ACOV trip 52.34 V minimum is 0.70 V above the assumed 51.64 V cold Voc (explained, flagged as open). Input polymers "NOT ANALYSED" for hot-plug surge current (flagged).

Sheet 5
- Protections: none dedicated. DNP Schottkys D103 / D104 and DNP snubbers R135 / C132, R136 / C133 are placeholders.
- Unusual: 0 ohm in every gate and bootstrap line (explained as tuning places). FETs at 87 % of VDS rating at the TVS clamp, "over the 80 % rule and not in any accepted exception" (stated, open). Test point TP110 "GND, scope ground" beside the IC (explained).

Sheet 6
- Protections: R117 hardware input-current limit. FB divider default 13.48 V with Q105 off (R113 pull-down). CE default low (charging on) with R122; JP102 out = charger off. U106 I2C buffer drops the charger off the Pi bus when REGN or PI_3V3 is down.
- Unusual: charger TS pin on a fixed divider, so the charger's own temperature protection never acts (explained: per-pack windows on sheets 8 / 9). CE strap fed from VBAT_SYS, "a dead bus RE-ENABLES U101 at dawn" (explained, flagged). A box of firmware rules "this hardware relies on", including "NOTHING in hardware stops a write up to 0x1F (14.63 V worst)" (stated plainly).

Sheet 7
- Protections: R181 in series at the pin, so no short behind it can lift the ceiling above 7.64 A. Two FETs in series per leg on one signal (one shorted FET does not latch the leg on). R180 pull-down, 1 M gate resistors.
- Unusual: series FET pairs (explained). A-pair leg needs three signals high: A1_CHG_EN, A2_CHG_EN, ICHG_A_EN (explained). "ONE BIT DEFEATS THIS SHEET: EN_ICHG_PIN = 0" (stated).

Sheets 8 and 9
- Protections: R141 / R149 2.2 k in the lead, D105 / D108 5.1 V zener, D106 / D109 Schottky (NTC lead shorted to pack + or reversed). R152 / R153 22 ohm in the return (opens if the return wire touches pack +). Open or shorted lead reads cold or hot: charge path off. Hysteresis R168 / R169.
- Unusual: both windows share one threshold string on sheet 8, a single fault there removes both (explained). R152 used as a fusible part (explained; no part number on the symbol). Sheet 9 keeps a split resistor R145 + R154 whose tap nothing reads (explained as history, not justified).

Sheet 10
- Protections: Q109 over-voltage cut, 16.5 V typical (shorted buck FET putting the string on the packs). Q108 reverse blocking (bank back into the charger). D107 Schottky (negative excursions of CHG_BUS). R143 22 k bleed. JP101 isolation link + TP111 dummy-load pads for bring-up.
- Unusual: U105 pin 13 (RTN) left floating (explained with datasheet page). JP103 / JP104 "fallback" links that bypass the barrier and the pack paths (explained). TP112 external-charger pads with "STOP: land nothing here until the owner has chosen the fallback charger" (explained).

Sheets 11 and 12
- Protections: F301 / F321 10 A 58 V blade fuse. D306 / D326 SMDJ16A TVS (reversed pack: conducts until the fuse opens; 26.0 V clamp). Two LM74700 ideal diodes (bank cannot charge a pack). LM74800 back-to-back charge pair (blocks both ways when off), enabled only inside the NTC window.
- Unusual: two complete ideal-diode controllers and FETs in parallel per pack; the sheet says what happens when one gate drive is open (note 6) but never says why two are fitted (not explained). LM74800 used as a plain switch with OV grounded (explained). Kelvin taps through net-tie symbols NT301 / NT302 (explained). JP302 / JP322 DNP link marked "HAZARD" (explained).

Sheets 13 and 14
- Protections: as 11 / 12 (F401 / F431, D401 / D431, ideal diodes, charge pair). Charge enable default off (R429 / R459), R430 / R460 33.2 k in series with the Pi GPIO. NTC input: R417 / R447 4.7 k, D402 / D432 BAS21, D403 / D404 and D433 / D434 24 V ESD, R420 / R450 2.2 k return.
- Unusual: no hardware temperature cut on wing charging, firmware only (explained). "A REVERSED wing is NOT covered: PLAN exception 5 accepts damage to U407, the charge FETs and U502" (stated). NTC scaled down to 49 to 312 mV at the ADC (explained).

Sheet 15
- Protections: D301 SMDJ16A on BAT_BANK. R502 / R503 10 ohm input filter on the INA237.
- Unusual: all three monitors run from the Pi's 3.3 V, so they are dead when the Pi is off while their sense pins sit at battery voltage (explained, note 10). No alert pin is used (explained). ADS1115 AIN3 reads PI_3V3 as its own reference (explained).

Sheet 16
- Protections: bus under-voltage cut on EN (on 11.85 V, off 10.44 V). Ideal diode Q1001 / U1002 (backfeed from the Pi's USB-C). Buck current limit and hiccup. No fuse and no over-voltage clamp on +5V_PI (both stated).
- Unusual: 5.158 V set point (explained: harness drop). 5 A through two harness circuits rated 3.5 A, and nothing trips between 5 A and 9.8 A (explained, "PLAN exception 10"). JP1001 "force-on" jumper that defeats the under-voltage cut (explained).

Sheet 17
- Protections: listed in a box on the sheet. Latched fast trip 8.6 to 20.0 A, I2t wire curve 5.5 to 6.7 A, thermal shutdown, RGND 47 ohm, D1201 Schottky and D1204 TVS on the output, D1202 clamp of SL_IMON to PI_3V3, R1211 pull-down.
- Unusual: start-up into the dish needs a firmware PWM burst at about 30 kHz (explained, note 4; exotic). DEN made from IN by a peak-hold D1205 / C1212 / R1213 (explained). Exposed pad is VS, not GND (called out twice).

Sheet 18
- Protections: listed in a box. TPS2553 current limit, thermal shutdown, UVLO, reverse blocking; USBLC6-2SC6 on the USB pair; four PESD5V0S1BL on the panel lines; R1402 pull-down.
- Unusual: /FAULT not connected, a sustained short cycles until firmware notices (explained). J1402 pin 1 (Pi VBUS) goes only to a test point (explained). LED ring fed from PI_3V3 through 100 ohm with a 0 ohm cathode link (explained, values "to confirm").

## 6. Would be sent back (blockers to understanding)

S1 (H). Sheets 13 and 14, grid C4, below U406 / U436 and left of J402 / J432. The GND wire from U406 pin 2 runs straight down through the net labels P1_NTC, P1_NTC_RTN and P1_PK and ends in a GND symbol whose name is overprinted by the note "= the pack node P1_PK (top band)". The two ESD diodes D403 / D404 hang on label stubs 30 mm away from the connector they protect. At normal zoom this reads as pack positive tied to ground. Evidence: 400 dpi crop of pages 13 and 14 at that position; identical on both. Settled by redrawing that corner. Nothing else on these sheets is hard.

That is the whole list. No other place in the 18 pages stopped me from understanding the circuit.

## 7. Will be noticed

M1. Text volume. 2,100 to 3,300 words per function sheet, about 45,000 words on sheets 3 to 18 (counted with `pdftotext`; nearly all of it notes), in 1.27 mm text. Unreadable on an A4 print. The notes mix circuit explanation, calculations, bring-up procedure, sourcing, ERC bookkeeping and review history. Sheets 17 and 18 have "AT A GLANCE" and "PROTECTIONS" boxes; sheets 3 to 16 do not, so listing the protections on those sheets meant reading the full notes.

M2. Internal codes the PDF cannot resolve: 241 "D-0xx" references, plus "PLAN exception n", "RISKS sheet 10 round 2", "critic 2026-12-08 r2 M1", "AG 2", "OVB 3", "V6", "V7", "intent". A reviewer who has only the PDF cannot follow any of them.

M3. Open items printed on the drawing. Counted in the page text: "RISKS" 107 times, "OPEN" 56, "NOT ON FILE" 36, "ASSUMED" 31. Examples a reviewer will stop at: sheet 3 note 8 (Q201 SOA in a surge "NOT ANALYSED"), sheet 4 note 8 (polymer surge current "NOT ANALYSED"), sheet 10 note 7 (35 V polymers at 126 to 149 % of rating with a shorted Q101), sheets 13 / 14 note 1 (reversed wing not covered), sheet 6 text box (nothing in hardware stops a 14.63 V write).

M4. Numbers that differ between sheets:
- OV barrier trip band: "15.98 to 17.01 V" (sheets 2, 10), "15.98 to 17.02 V" (sheets 11, 15), "15.96 to 17.03 V" (sheet 10 once, sheets 12, 13, 14).
- Charger input limit: "7.32 A" five times on sheet 3 (the fuse and Q201 loss figures use it); "6.71 / 6.99 / 7.27 A" on sheets 2, 4 and 6.
- Sheet 1 says the arrow figures are "design A", but the +5V_PI arrow carries "9.8 A", which sheet 2 gives as the buck valley limit (design is 5 A).
- Sheet 2 PI_3V3 row lists loads on sheets 15 to 18 only; sheet 6 (U106 VCCB and EN) and sheets 13 / 14 (R416 / R446) also load it.
- Hold voltage "13.48 V" (sheets 2, 6) against "13.5 V" (sheets 4, 11 to 14): rounding, not a conflict.

M5. Twin sheets drift. Sheet 11 against 12: test-point captions and the CHG_BUS captions differ at the same positions. Sheets 13 / 14 against 11 / 12: two CHG_BUS power symbols 20 mm apart on one node (grid C1), fuse value text separated from its reference F401 by the TP401 fields (grid A2). Four sheets carry about 12,000 words of near-identical notes; the real differences are in one note each.

M6. Sheet 1 shows no control or telemetry. The seven Pi GPIO lines, the I2C bus and the NTC inputs appear only as text in sheet 2 and as labels on J1001 (sheet 16). The Pi itself is not a box on the block diagram.

M7 (found while grading, section 8). The drawing is a different board from SPEC.md and never says so in one place. SPEC.md names 18 blocks; the titles use B1, B2, B3, B4, B10, B12, B14, B17 and are silent on the other ten (MCU, RTC, always-on 3.3 V, load disconnect, battery monitor block, HAT ID EEPROM, spare outputs, humidity sensor, env sensor port, debug). Sheets 11, 16, 17 and 18 each mention one departure in a note ("10 A against SPEC's 15 A", "SPEC B14 still names a USB-A receptacle", "SPEC B17 says RGB"). A reviewer holding SPEC.md and this PDF will ask where the supervisor MCU, the 30 V Starlink boost and the master load disconnect went. A "departures from SPEC" box on sheet 1 would settle it.

L1. Sheet 6, B7: C128 value "39 uF 35 V polymer" overprints the "+" of C138; same for C127 / C137 at A4. C6: label CHG_ILIM lies on its wire. C5: label CHG_TS touches its wire.
L2. Sheets 8 and 9, B1: label CHG_TS_RTN / CHG_TS2_RTN has the J101 / J102 pin 2 wire through it.
L3. Sheet 17, B6: R1229 DNP fields under the SL_DAMP label; C1203 value runs into D1201's reference.
L4. Parts with no part number on the symbol: R152, R153 (22 ohm, sheets 8, 9), R1701, R1702 (sheet 18). Fuses F301 / F321 / F401 / F431 show the holder (Keystone 3557-2) on the symbol and the fuse part number only in the notes. L1001 gives "12.8 A" without saying saturation or RMS.
L5. Title blocks: filled on all 18 pages (title, sheet n of 18, Rev A, date, company). "Reviewer:" is empty on pages 1 to 14 and reads "open, signed at HUMAN GATE 2" on 15 to 18. Dates are 5, 8 and 9 Dec under one Rev A.
L6. Reference designators do not follow sheet numbers (sheet 3 uses 2xx, sheets 4 to 10 use 1xx, sheet 15 mixes 3xx / 4xx / 5xx, sheet 18 mixes 14xx / 17xx). U104 serves pack A1 and U102 serves pack A2.
L7. Block codes B1, B2, B3, B4, B10, B12, B14, B17 in the titles: the gaps are unexplained on the drawing (see M7).
L8. Sheet density: sheets 5, 6, 13, 14 and 16 carry about 40 parts each, not counting power symbols and flags. None is clearly over 40. Sheet 6 is the only one that feels full.
L9. Two-pad landings are given TP references (TP111, TP112, TP203, TP1001, TP1202) and drawn as connectors; eight not-fitted bypass or fallback provisions sit on the power path (JP103, JP104, JP302, JP322, JP401, JP431, TP112, TP203).

## 8. Self-grade against SPEC.md

`state/SPEC.md` is a frozen copy dated 28 Nov 2026. It describes a board with a supervisor MCU. The drawing has none. So most of the mismatches below are the drawing departing from SPEC.md, not a misreading. I did not open DECISIONS.md, so I cannot say which side is current: not verified. Each item is still a readability defect, because the drawing does not tell the reader it departs (M7).

Wrong or unclear because of the drawing (2):

| # | My answer | SPEC.md | Cause on the drawing |
|---|---|---|---|
| G1 | Q1 sentence 2 and Q2 row 1: PV string "44 V typical" | Vmp about 36 V, Voc about 44 V | Sheet 2 voltage column says "44 V typ" without saying it is open-circuit voltage. The working voltage (36 V) is only in sheet 4 note 1 and sheet 5 note 1 |
| G2 | Q1 sentence 5: INA237 reads "bank current" | Battery monitor counts net battery current (charge minus loads) through a shunt in the battery negative | Sheet 15 titles R501 "bank shunt" and "bank current". R501 sits between BAT_BANK and VBAT_SYS, so it carries load current only; charge current reaches the packs through CHG_BUS and never crosses it. The sheet does not say "load current" |

Disagrees with SPEC.md, and the drawing is clear about what it shows (11):

| # | My answer (from the drawing) | SPEC.md |
|---|---|---|
| G3 | No MCU on the board; the Pi 5 is the only controller; the board's 3.3 V comes from the Pi | Supervisor MCU RP2350A (B8), RTC (B9), always-on 3.3 V buck (B7); the MCU decides what gets power |
| G4 | Two internal A packs of 57.6 Wh, two wing packs of 84 Wh | One A pack of 84 Wh inside; B packs of 57.6 Wh clip on, up to three |
| G5 | Two dock ports, each with ideal-diode OR-ing and a Pi-enabled charge path | Three B ports (default), one high-side switch each, port voltage sense, connect only within about 0.2 V of the bus |
| G6 | Starlink fed at battery voltage, 9.2 to 14.6 V, 5 A design, JST VH | Starlink fed at 30 V from a boost after a high-side switch, 2.5 A or less, Micro-Fit |
| G7 | VBAT_SYS always connected; no master cut | Load disconnect LM74502 + back-to-back FETs (B6), opened below 11.0 V |
| G8 | With no firmware the Pi 5 V rail is ON above 11.85 V | "Every power-up: all loads default OFF until the MCU decides" |
| G9 | Bank monitor INA237, high side | INA228, in the battery negative |
| G10 | Pi supply TPS56837 + LM74700 ideal diode; harness carries enables, I2C, PI_3V3 | TPS56637 + TPS25947 eFuse; harness carries ID EEPROM lines, heartbeat and shutdown-request GPIOs; HAT ID EEPROM on the board (B11) |
| G11 | Pack fuses 10 A; bus design current 12.6 A | 15 A field fuse; about 9 A worst case, copper for 15 A |
| G12 | PV on a 6-circuit Mini-Fit Jr, low-side reverse FET, no night backfeed part | Micro-Fit 2-pin; ideal-diode controller for reverse polarity and backfeed |
| G13 | Charger TS pin on a fixed divider; pack temperature cut by external comparators (A packs) or firmware (wings); ceiling 7.64 A | NTC on the TS pin stops charge below 0 C and above 45 C; 8 A ceiling |

Not on the drawing at all, and I did not list them (consistent with the drawing, absent against SPEC.md): spare 12 V outputs (B13), SHT40 (B15), outside sensor port (B16), debug USB-C and SWD (B18).

Agreed with SPEC.md: 4S LiFePO4, 9.2 to 14.6 V bus; BQ25756 buck-boost with 5 mohm battery shunt; hold about 13.5 V and absorb 14.2 V; Pi at about 5.1 V and 5 A over one latching harness with the set point raised for harness drop; TPS2553 for the AudioMoth with USB data passed from a Pi port; Mini-Fit Jr 4-circuit for the A pack; panel button with LED on JST GH.

## 9. What I could not judge

- Whether the drawing matches the netlist, the BOM or the layout. Not opened.
- Electrical correctness. Pin numbers, ratings and thresholds were read, not checked against datasheets.
- Whether the cited datasheet pages and calc files say what the notes claim.
- Whether SPEC.md or the drawing is the current intent where they differ (section 8). DECISIONS.md not opened.
- Hidden pins, footprint assignment, DNP flags in the BOM.
- How the PDF prints on paper. I read it on screen at 170 to 400 dpi.
- The per-sheet PDFs in the same folder (dated 8 to 9 Dec). I read the combined PDF (10 Dec) only; if the two sets differ I did not see it.

## 10. Checks of the checkers

None. This was a reading test; no script was run or seeded. Text counts above come from `pdftotext` on the PDF.

## 11. Scores

- Electrical correctness: not assessed (out of scope for a cold read).
- Protection and safety: not assessed; the drawing names its own gaps (M3).
- Thermal: not assessed.
- Manufacturability: not assessed.
- Testability and bring-up, as drawn: 8 / 10. Test points with expected values, isolation links and dummy-load pads on every power stage.
- Documentation and traceability, as drawn: 6.5 / 10. Every part has value, rating and part number and every sheet cites its reference circuit; points lost for text volume, unresolvable codes, cross-sheet number drift and no statement of departures from SPEC.md.
- Schedule realism: not assessed.
