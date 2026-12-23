NOT FIT to send to the mentor as a standalone PDF. It is FIT to send the same day with the cover note in section 7, once the power-tree pin error (m1) is corrected. Findings: BLOCKER 0, MAJOR 7 (one of them owner-accepted), MINOR 9, PRESENTATION 6.

# Critic C: schematic audit of sheets 15 to 18, cross-cutting checks, mentor package (10 Dec 2026)

Scope (brief): (a) sheets 15_bank_monitor, 16_pi_supply, 17_starlink and 18_audiomoth_ui, plus every net that leaves them; (b) design-wide checks: I2C addresses and pull-ups, 3.3 V pins driven from 5 V or battery nets, current limits on off-board power, ESD on off-board lines, one MPN per value and footprint; (c) whether `out/schematic/dome-a-core.pdf` works on its own for a mentor.

Method: I worked from artifacts only. I did not read PROGRESS.md and edited nothing outside `state/CRITIC/`. Scratch files went in `out/tmp/critic/` and were deleted afterwards. I did not run kicad-cli, because a routing job (`route_guarded.py` / `route_astar.py`) was writing `dome-a-core.kicad_pcb` the whole time. I used the netlist XML, Copper `sch_read` / `pcb_read`, the PDF, and a read-only parse of the .kicad_sch / .kicad_pcb files.

**Input caveat.** The brief names `out/sch/whole/net.xml` and `erc.json` (both 23:13 on 9 Dec). They predate the 23:31 to 23:32 edits to sheets 04, 08 and 09 (see m2). I audited against `out/sch/d085/net.xml` (23:33). The connectivity of the two files is identical: my diff found 0 net differences and 10 component-field differences, none of them on sheets 15 to 18.

---

## 1. Findings, most severe first

### MAJOR

**M1. The four PAC1954 Kelvin taps are one net, so the router joined them away from the shunts. Per-pack charge-current readings can carry an error of the order of 10 %.**
- *Schematic.* U502 SENSE1+ / SENSE2+ / SENSE3+ / SENSE4+ (pins 11, 13, 8, 10) are all on net `CHG_BUS` (sheet 15; `out/sch/d085/net.xml`). There is no net tie and no separate sense net per shunt. `pac1954.md` concern 5 already warned: "the four SENSE+ pins are all on CHG_BUS and must each be routed from their own shunt pad". PAC195x layout guidance (p.22, Fig. 4-3) asks for Kelvin pairs with no high-current metal in the measurement path.
- *Copper evidence.* In the live board file, locked In2.Cu segment uuid `97c95dfc…`, (87.3, 27.4) to (87.3, 28.4), 0.4 mm, joins the pin-10 route (to R453) and the pin-11 route (to R317). Segment `afaed2a1…`, (87.22, 48.35) to (88.10, 48.35), joins the pin-13 route (to R337) and the pin-11 route. Each of these routes also lands on its own shunt pad 1 (R453 at (54.92, 56.29), R317 at (98.72, 56.34), R337 at (78.12, 56.04)). The 0.25 mm In2 sense traces therefore form loops in parallel with the CHG_BUS power copper between the shunts.
- *Why it matters.* Each SENSE+ pin now reads a weighted mix of shunt-pad voltages, not its own pad. My estimate, with the bus drop ASSUMED at 2 mV between R453 and R317 at full charge current:
  - the sense loop is about 160 mohm (45 mm + 34 mm of 0.25 mm, 35 um copper at about 2 mohm/mm);
  - the tap error is about 1 mV against a signal of 5 mohm x 2 A = 10 mV.
  D-044 ("i need these to just charge properly") and the firmware's per-pack charge limits rest on these four readings. The netlist cannot catch this. A routing checker would not catch it either, because all four taps are legally on one net.
- *What settles it.* Choose one:
  - give each tap its own net through a KiCad net tie at each shunt pad (for example `CHG_BUS_K1`..`K4`), then re-route;
  - or delete the two junction segments and add a layout rule: each SENSE+ trace touches only its own shunt pad.
  Either way, bench-check each channel against a clamp meter at 2 A with the other three paths also charging.

**M2. The wing NTC pins at the docks have no ESD protection, and they are exposed contacts.**
- *Evidence.*
  - J402.1 (P1_NTC) and J432.1 (P2_NTC) reach only R416 / R446 (47 k to PI_3V3) and R417 / R447 (4.7 k). J402.2 / J432.2 reach only R420 / R450 (2.2 k to GND) (`net.xml`).
  - `calcs/wing_ntc.md` line 100: "ESD (PRT-013 …): NOT closed by this circuit. The dock pins are bare when a wing is off … nothing clamps a positive strike at the connector." Same file, line 159: part "Not chosen".
  - Mega prompt 16.2 asks for TVS protection on every external connector, B-port sense lines named.
- *Every other off-board line has a clamp:*
  - PV: D201 / D204 / D205 / D206.
  - Docks power: D401 / D431.
  - A packs: D306 / D326.
  - Starlink: D1204.
  - AudioMoth USB: D1401.
  - Button: D1701 to D1704.
  - (J1001, J1402, J101 and J102 stay inside the box.)
- *Why it matters.* A user handles the side docks with the wing off. A positive strike lands on the 0603 resistors and on the Pi's 3.3 V rail through 47 k, with no clamp anywhere.
- *What settles it.* An ESD diode with a stand-off above 14.6 V at J402 / J432 (both pins), chosen with its datasheet on file. Or an owner D-entry that accepts the gap.

**M3. D1201 (SS54) leakage runaway: the calc says SHORT, and the part was kept with only a bench test.**
- *Evidence.*
  - `calcs/d1201_leakage.md` verdict, line 27: "SHORT … the datasheet cannot exclude runaway for a worst part at 85 to 100 C copper". The stability product k x P x Rth is 0.97 at 85 C and 4.5 at 100 C for the maximum-leakage bound.
  - D-085.6: "kept SS54 … Bench item".
  - D1201 sits on SL_VIN copper bonded to U1201 OUT. Sheet 17 note 8 puts U1201 Tj at 99 to 122 C.
- *Why it matters.* If a worst-case SS54 runs away and fails short, it shorts the Starlink output. U1201 latches off on OCT, and the station loses its uplink until someone visits. A bench test of 5 loose parts does not bound a worst part.
- *What settles it.* A clamp with a hot reverse-leakage maximum on file at 14.6 V and 100 C, on the same SMA footprint. Then rerun the calc. The BTG7016A turn-off energy only needs a brief forward path, so fast diodes with much lower leakage than a 40 V Schottky are candidates. Choose one from its datasheet, not from this note.

**M4. R1701 / R1702 are fitted parts with the value "TBD" and no MPN or LCSC number. R1701 is also the only current limit on an off-board 3.3 V line.**
- *Evidence.*
  - `net.xml`: R1701 value "TBD pending the button's datasheet, 0603", R1702 "TBD … (may be 0 ohm)". There is no `dnp` property, and the schematic source says `(dnp no) (in_bom yes)`.
  - R1701 runs from PI_3V3 to UI_LED_A, which is J1701.1 and leaves the board to the panel button.
  - RISKS sheet 18 items 4 and 10 already flag the LED supply margin: PV0 LED 2.8 V on a 3.3 V rail.
- *Why it matters.* The BOM is not orderable as it stands. JLC will either leave the parts off or stop on the line. If someone fits 0 ohm "to make it light", a pinched button cable shorts the Pi's own 3.3 V rail.
- *What settles it.* Choose one:
  - values from the PV0 datasheet, with R1701 at least sized to limit a cable short to the Pi's GPIO budget;
  - mark both DNP for this order and hand-fit them later;
  - or move the anode feed to +5V_PI (RISKS item 10 option).

**M5. The Pi-end harness still has no cavity map or keying drawing, and the bring-up has no "harness powered, no Pi" check. One mis-mate can kill the Pi.**
- *Evidence.*
  - D-084 f requires a "keyed housing … plus a harness drawing with both cavity maps". No `out/HARNESS.md` or any other harness drawing exists (`ls out`).
  - Sheet 16's J1001 caption gives the Pi pins for some circuits only. The six GND circuits have no Pi pin, and PI_3V3 is "pin 1 (or 17)".
  - BRINGUP T16 step 6 goes from a board-only check straight to "plug the Pi harness, power on".
  - Critic r3 H1 on sheet 16 asked for the intermediate step: harness plugged into the board, no Pi, 5.1 V only on housing cavities 2 / 4. That step was not added.
- *Why it matters.* A 2 x 20 housing on a 2 x 20 header fits rotated or shifted. Rotated, +5V_PI lands on GPIO26 / GND and the buck feeds RP1's pad diodes (sheet 16 r3 H1). This does not block the board order. It does block the first Pi power-up.
- *What settles it.* A harness drawing with both cavity maps, the keying method, and a T16 step 5b: harness on the board, no Pi, meter every Pi-end cavity before the first mate.

**M6 (owner-accepted, PLAN exception 10). Nothing limits +5V_PI below the harness rating.**
- *Evidence.* The only limit on the off-board Pi feed is U1001's valley limit. Limiting starts at 6.7 to 9.5 A (`tps56837.md` concern 7, from p.5 and p.15). The harness is 2 x 3.5 A per circuit at 22 AWG (J1001 Rating field). PLAN line 55: "a damaged Pi cable can run the harness at up to 163 % and L1001 at 134 C (125 C max), forever … [accept]". D-084 e also accepts no OV cut and no fallback on this path.
- *Why it is listed.* This is the one off-board power output on my sheets whose current limit does not protect its own wire. The other off-board power outputs pass the brief's check:
  - SL_OUT: OCT 8.6 to 20 A plus an I2t curve-3 ceiling of 6.7 A, against J1201's derated 8.0 A.
  - AM_VBUS: 448 to 562 mA.
  - Dock ports: charger ceiling, plus F401 / F431.
  - NTC bias lines: series resistors.
  The mentor should see M6 stated, not find it.

**M7. Sheet 15 still prints R501 / U501 worst cases from a calc marked STALE. The fault-current survival of R501 is not shown.**
- *Evidence.*
  - The PDF text, page 15, still reads "21.0 A worst = 51 % of range" (FIRMWARE SETTINGS) and "Most the packs could source continuously … 21.0 A … fault level 28.4 A" (note 4).
  - Critic r3 H1 on sheet 15 showed that these come from `calcs/battery_side.md` 3, whose header reads "STALE since 2 Dec". `calcs/trace_widths.md` 2.6 gives 36.1 / 54.1 / 61.8 / 74.1 A.
  - My arithmetic at 1 mohm: 61.8 A = 3.82 W, 90 % of the 4.25 W left at an 85 C terminal; 74.1 A = 5.49 W, 129 %. The INA237 at ADCRANGE 1 saturates at 40.96 A (ina237 p.1).
  - The text was not corrected (RISKS sheet 15 round 3 lists no fix for it).
- *Why it matters.* The mentor would check the shunt against 21 A and pass it. The real exposure is a fault held below the four 10 A fuses' trip, which can last.
- *What settles it.* Rewrite note 4 and the caption from `trace_widths.md` 2.6. State the R501 short-time rating (5x for 5 s, `css2h-2512.txt` lines 72 to 74) against the fuse-clearing case.

### MINOR

**m1. The power tree (page 2) gives the wrong Pi feed pins.** It says "+5V_PI … -> J1001.19 / .20". The netlist has +5V_PI on J1001.10 and .20, and **GND on .19** (`net.xml`; D-038 re-pin). Sheet 16 is correct. A harness built from page 2 would short the 5 V circuit to ground. The buck would hiccup, so nothing is damaged, but the error is in the first table the mentor reads.

**m2. The brief's input netlist and ERC files are stale against the schematic.** `out/sch/whole/net.xml` and `erc.json` are from 23:13. Sheets 04, 08 and 09 were saved at 23:31 to 23:32. The differences are 10 refs:
- D105, D106, D108 and D109 are DNP in `whole` but fitted in the schematic and in `d085`;
- R141 and R149 are 0R in `whole` and 2.2 k now;
- R146, R147, R148 and R107 have different values or MPNs.

Any tool or person given `whole/` audits the pre-D-085 board. Copper's status reports the ERC as "not stale", so its staleness test missed this. Point all packages at `out/sch/d085/` or regenerate `whole/`.

**m3. U1002 / Q1001: the FET's RDS(on) is below TI's selection window.** LM74700-Q1 p.17 asks for 20 mV / I to 50 mV / I, which is 4 to 10 mohm at 5 A. BSC014N04LS is 1.1 to 1.9 mohm (bsc014n04ls p.4). The fast reverse comparator (-17 to -2 mV, p.6) then trips only once reverse current reaches about 1 to 17 A. The slow 20 mV regulation loop still blocks DC reverse current (p.15), so normal operation is fine. The fast case is a sudden reverse event, for example a shorted buck output while the Pi is fed from its own USB-C. Accept in writing, or note it in the FMEA.

**m4. BRINGUP T16 step 4 still loads TP1001, which is ahead of JP1002 / Q1001.** The ideal diode therefore carries 0 A, and "0.7 V across JP1002.2 to TP1002" cannot appear. This is sheet 16 r2 M2 and it is still open. The first load Q1001 ever carries is the Pi. Either add a 5 A load point on +5V_PI (for example a J1001 test plug) or reword the step.

**m5. Several value / footprint groups carry more than one MPN** (fitted parts, my grouping of `net.xml`):

| Value / footprint | MPNs and refs |
|---|---|
| 0R 0402 | AF0402JR-070RL (R1005) and 0402WGF0000TCE (R1006), on the same sheet |
| 4.7k 1 % 0603 | 0603WAF4701T5E (R1201, R1202, R1211, R122, R1404) and AF0603FR-074K7L (R1208, R417, R447, anti-sulfur) |
| 10k 1 % 0402 | 0402WGF1002TCE (10 refs) and RCA040210K0FKED (R1001, anti-sulfur) |
| 1M 1 % 0603 | 0603WAF1004T5E (R202) and AF0603FR-071ML (R142, R183 to R187) |
| 10.0k 0.1 % 0603 | TNPW060310K0BEEA (R165, anti-sulfur) and RT0603BRD0710KL (R1003, the Pi buck feedback bottom; Yageo RT, not anti-sulfur) |
| 10R 1 % 0603 | TNPW060310R0BEEA and 0603WAF100JT5E |
| 0.1 uF / 100 nF 0603 | GCJ188R71H104KA12D, GCJ188R72A104KA01D, CC0603KRX7R9BB104 and CL10B104KC8NNNC. Some of these splits are voltage- or soft-termination-driven (D-053 / D-063). C1202, C1203, C1013 and C501 are not. |
| 5 mohm 2512 | WSL2512 (R102) and WSLP2512 (R317 / R337 / R423 / R453) |

  An anti-sulfur part is already in the BOM at 4.7 k, 10 k and 10.0 k 0.1 %. The standard parts at those values in feedback and divider paths (R1003, R1201, R1211) break mega prompt 16.1 for no stock reason.

**m6. All 58 test points are `in_bom yes` with no LCSC number.** TP1001 and TP1202 (the 2-pad 5.08 mm "unpopulated" positions) are not DNP. The JLC BOM will carry 58 lines with no part, so exclude them from the BOM. This repeats RISKS sheet 16 item 16.

**m7. BRINGUP has no step for the monitors on sheets 15 to 18.**
- There is no I2C scan step. Expected: 0x10, 0x40 and 0x48 with only the Pi up; 0x6B appears only while REGN is up (PV present), per `calcs/i2c_map.md`.
- There is no INA237 / PAC1954 sanity read against a known current.
- There is no AudioMoth current-limit check.
- There is no first-dish-start procedure on a resistive load before the real dish. The CLS burst needs firmware.

A bring-up engineer on day one has nothing written for these blocks.

**m8. Bus-A low-level margin through U106 (TCA9517A).**
- *Datasheet figure.* VILC is 0.45 V (`tca9517a.txt` line 307). Every B-side device must pull below it (line 717).
- *Device side.*
  - The Pi's VOL is 0.4 V max (rpi5.md line 111), a 50 mV margin, and `i2c_map.md` makes it depend on "drive strength set to maximum by firmware".
  - The PAC1954 VOL is not on file.
- *What settles it.* Put the drive-strength setting in the Pi image checklist, and scope the low level once.

**m9. D301 and D1204 (SMDJ16A) run at 91 % of VRWM.** That is 16.0 V stand-off against the 14.6 V bus. The 80 % rule (16.1) fails. This is TVS practice rather than a defect, and it is carried as sheet 15 L16. It still needs a line in the exceptions list, because the cover note will say "derating per 16.1".

### PRESENTATION

**P1. No review package.** Mega prompt 20.8 asks for `out/review/` with the schematic PDF, block diagram, power tree, floorplan, layout renders, audit summary, open risks, and "a list of specific questions". None of it exists: there is no `out/review`, no BOM file, no `out/HARNESS.md`, and no `ACCEPTANCE_TEST.md`. `state/audits/` (the 20.1 per-IC pin tables) is empty. The pin checks live inside the per-sheet critic reports.

**P2. The PDF cites documents the mentor will not have.** It references RISKS 113 times, D-0xx entries 216 times, "PLAN exception" 42 times and `calcs/` 91 times (counted with `pdftotext`). Without DECISIONS.md, RISKS.md, PLAN.md and the calcs, every "accepted (D-083)" or "OPEN (RISKS sheet 17 item 7)" is a dead end.

**P3. Stale capture-order text on 9 pages** (pages 3, 4, 5 (twice), 6, 8, 9, 10, 13 and 14). Examples: "until sheet 11 is drawn, ERC reports GND as not driven on this sheet", "until sheets 05 / 06 are drawn", "(not drawn yet)". The current ERC has 0 errors and 1 warning, so these lines contradict it and will cost the mentor time.

**P4. Nothing on page 1 explains the DNP parts or the accepted ERC warning.**
- *DNP parts.* There are 20, but their explanations are spread over sheets 05, 07 to 14 and 17.
- *ERC warning.* The one ERC warning (U502.15 GPIO strap vs #FLG1101) is accepted in D-085.4. Sheet 15 note 13 explains it, but page 1 does not.
- *Fix.* Add a short DNP table and an "ERC: 0 errors, 1 warning, accepted, why" line on page 1, or in the cover note.

**P5. Value fields mislead.**
- *One MPN, several values.* CC0603KRX7R9BB104 (Yageo, "9" = 50 V) appears as "100 nF 10 % 10 V", "… 25 V" and "0.1 uF 50 V". Six other MPNs carry two or three different value strings, for example "0.1 uF" vs "100 nF", "1M" vs "1.00M", and three SMDJ16A strings.
- *Wrong claim.* R1204's value says "anti-sulfur thick film (REL-004)", but its MPN is the standard 0603WAF3012T5E (B12 sourcing: "ANTI-SULFUR NOT STOCKED"). This was carried from sheet 17 r3 L1 and not fixed.
- *Prose.* Several values hold prose: J1001, Q1001, D1201, J1201, TP1001, and others.

**P6. Density.** All notes are 1.27 mm text. Sheet 16 has 13 note paragraphs plus captions. Across the PDF there are 62 "OPEN" and 37 "NOT ON FILE" markers and no summary of which ones matter. It is readable zoomed on screen or printed at A3. It is not readable at A4.

---

## 2. What I verified and found correct (sheets 15 to 18)

- **Pins against the datasheet notes.** Every pin of U501, U502, U465, U1001, U1002, U1201, U1401, D1401 and Q1701 matches its note's pin table and page:
  - ina237.md (p.3);
  - pac1954.md (Table 3-1, p.17);
  - ads1115.md (p.3);
  - tps56837.md (Table 4-1, p.3);
  - lm74700-q1.md (DBV Table 5-1, p.3);
  - btg7016a-1epw.md (p.7, p.8);
  - TPS2553 DBV, USBLC6-2SC6 and NX138BK (as in sheet 18 r1).
  
  U502's EP is on GND (p.17). U1201's EP (pin 15) is VS = VBAT_SYS. The NC / unused pins are U465.2, U501.3, U1201.6, U1201.11, U1401.4, J1401.5, J1402.5 to 7 and J1701.5 / 6, and each matches its datasheet's "leave open" rule.
- **Cross-sheet nets.** Every global net leaving sheets 15 to 18 lands on the intended pins:
  - A1 / A2 / P1 / P2_CHG_IN reach the load-side pads of R317 / R337 / R423 / R453.
  - CHG_BUS reaches pad 1 of each shunt.
  - P1 / P2_NTC_ADC reach the R418 / R419 and R448 / R449 dividers.
  - The J1001 enables reach their gates and pull-downs (Q115 / R429, Q116 / R459, Q117 / R180, Q105 / R113).
  - I2C_A reaches U106 B side.
  - PI_3V3 reaches U106 VCCB / EN and R416 / R446.
  - BAT_BANK reaches the eight Dd FET drains and ideal-diode cathodes.
- **Math recomputed from the drawn values:**
  - Pi buck: 0.6 x (1 + 75.959 k / 10.0 k) = 5.158 V; band 5.080 to 5.235 V over VFB 0.591 to 0.609 V.
  - EN UV cut: start 11.85 V typ, stop 10.44 V typ.
  - Force-on: start 6.2 V; EN 2.80 V at 14.6 V and 4.9 V at 26 V.
  - TPS2553: 501.6 mA typ.
  - BTG7016A OCT: about 8.7 A hot minimum to 19.8 A cold maximum.
  - I2t: 21.5 k sits inside the curve-3 window (20.74 to 22.46 k, p.55).
  - Sense load: 857 ohm, above the 820 ohm minimum (p.57).
  - SL_IMON: 0.135 V at 5 A; 3.16 V with IS at VS 14.6 V.
- **Defined states.** Every enable and gate on these sheets has a defined level with no Pi:
  - U1001 EN divider;
  - U1002 EN tied to ANODE;
  - U1201 IN by R1211 and DEN by R1213;
  - U1401 EN by R1402;
  - Q1701 gate by R1703;
  - U502 SLOW, GPIO and ADDRSEL to GND, PWRDN to PI_3V3.
  
  The open-drain outputs left open (U501 ALERT, U465 ALERT / RDY, U1201 IDL, U1401 FAULT) are allowed open by their datasheets. PG has R1008.
- **Polarity.** All correct:
  - D301, D1201 and D1204: K on the positive net.
  - D1202: A = SL_IMON, K = PI_3V3.
  - D1205: A = SL_SW_EN.
  - C1403: + on AM_VBUS.
  - Q1001: S = anode side, D = cathode.
  - J1201: pin 2 = +.
  - J1401 / J1402: pin 1 VBUS, 2 D-, 3 D+.
- **Ratings checked.** All within limits:
  - every MLCC on these sheets is at or below 52 % of its rating at the 26.0 V clamp;
  - C1403 runs at 53 % of 10 V;
  - L1001 Isat 12.8 A against a 10.5 A worst inductor peak;
  - Q1001 40 V, VGS ±20 V;
  - U1001 VIN 26 V against 32 V absolute maximum;
  - INA237 and PAC1954 inputs are rated with VDD at 0 (ina237 p.36, pac195x p.5).
- **I2C (whole design).** Bus A holds 0x10 (PAC1954), 0x40 (INA237), 0x48 (ADS1115) and 0x6B (BQ25756, behind U106). There are no collisions. Bus A's only pull-ups are the Pi's 1.8 k. The charger segment (CHG_SDA / CHG_SCL) has one pull-up pair, R174 / R175 10 k to REGN. TCA9517A VCCA = REGN, which is under the 5.5 V limit.
- **3.3 V pins from 5 V or battery nets (whole design).** Every Pi line on J1001 lands on FET gates, pull-downs, the LM74800 EN through 33.2 k (200 nA pin current, no internal pull), TPS2553 EN, or BTG7016A IN / DEN through 4.7 k. None is pulled toward a rail that stays alive with the Pi's 3.3 V off. BTG7016A's 25 uA latch current gives 0.12 V across R1211. SL_IMON is held under VDD by R1212 up to 14.6 V.
- **Netlist checker.** IDENTICAL on `d085/net.xml` (435 parts, 1093 pins).

## 3. What I could not verify

- Live JLC stock for any part. The newest stock snapshot on file is 3 to 4 Dec. BTG7016A (70) and PAC1954 (500) were thin then.
- A Pi-end contact rating; the J2 pad voltage and pull-up (NOT ON FILE).
- The VCAP pump of U1002 at a 5 V anode.
- PAC1954 VOL.
- Whether the R502 / R503 taps of R501 reach the inner Kelvin pads. The board was being written during my session and the zone / segment parse was not conclusive. Treat it like M1 until checked.
- The magnitude of the M1 error. The bus drop between shunts is ASSUMED; it needs a measurement or a copper extraction.
- Thermal results (U1001, U1201, D1201) beyond the calcs on file.
- The datasheet pages behind the notes. I re-read only tca9517a.txt for VILC and the LM74700 RDS(on) rule through its note.

## 4. Checks of the checkers

- **netlist_diff, seeded.** `scripts/netlist_diff.py` was re-run on `d085/net.xml` and gave IDENTICAL, which matches the stored `d085/netlist_diff.txt`. I then gave it three seeded copies in scratch:
  - (A) U1001 EN and FB swapped: caught, "MOVED 2".
  - (B) U465 ADDR moved from GND to PI_3V3 (address 0x49): caught, "MOVED 1".
  - (C) a 10.0k 0.1 % value changed to 12.0k (it hit R165): caught, "VALUE 1".
- **What no current checker can catch:**
  - M1: the shared Kelvin net is legal for both the netlist and DRC.
  - M4: `sch_style_check` FIELDS passes TBD parts, the known RISKS sheet 18 item 20.
  - M7: stale numbers that agree with the stale calc.
  - m1: power-tree text.
  - m2: input staleness; Copper reported ERC "not stale" while three sheets were newer than its run.
- **ERC ignored checks.** The four ignored ERC checks in `erc.json` (single_global_label, four_way_junction, simulation_model_issue, footprint_filter) are KiCad 10 defaults: `dome-a-core.kicad_pro` has no `rule_severities` overrides. That is not a waiver. It does mean ERC does not check symbol-to-footprint filters; the footprint audit and fields_pads_check cover that.

## 5. Scores (out of 10)

- **Electrical correctness: 7.** Every pin, value and divider I checked on sheets 15 to 18 is right. The two real defects are the single CHG_BUS sense net (M1) and the two TBD parts (M4).
- **Protection and safety: 6.** The off-board clamps and limits are mostly there. Still open: the wing NTC pins have no ESD (M2), the Pi feed is limited above its wire rating (M6, accepted), and there is no Pi OV cut (D-084 e, accepted).
- **Thermal: 5.** D1201 is shown SHORT and kept (M3). U1001 Tj is unproven until layout. U1201 runs at 99 to 122 C.
- **Manufacturability: 6.** Two unorderable fitted parts, 58 test-point BOM lines without parts, hand-fit J1001 / J201, and thin stock on U1201 and U502.
- **Testability and bring-up: 5.** Test pads are present. BRINGUP has no I2C, monitor or dish steps for these sheets, and T16 tests an ideal diode with no current through it.
- **Documentation and traceability: 5.** The documentation is detailed and mostly correct. It contains stale worst-case numbers (M7), a wrong pin on the power tree (m1), stale capture notes on 9 pages, a stale input netlist, and roughly 460 references to files a mentor will not have.
- **Schedule realism: 4.** On 10 Dec there are 158 unrouted connections, and routing is still producing defects of M1's kind. A Saturday 12 Dec order leaves the mentor about a day.

## 6. Open items already on record (not re-counted above)

The mentor should still see these:
- RISKS sheet 16 items 8 and 18: no Pi fallback and no OV cut, accepted in D-084 e.
- RISKS sheet 17 item 8: U1201 single source; D-084 g, 15 spares.
- RISKS sheet 17 items 9, 10 and 17: DEN margin, CLS retry, CLS exit.
- RISKS sheet 18 items 7 and 8: AudioMoth sustained short, and tin / silver dry-circuit contacts.
- PLAN exception 10, D-083.1 (J401 101 %), D-084 c (87 % surge margins), and the D-038 PWR-007 conflict.

## 7. What the cover note to the mentor should say

1. **What the board is, in one paragraph.**
   - It is a solar MPPT charger (BQ25756) feeding four packs (A1 / A2 in the box, two wings on magnetic docks), with per-pack charge paths that cannot charge each other (D-026 / D-028).
   - Its loads are a Pi 5 5.16 V buck behind an ideal diode, a Starlink switch (BTG7016A) and an AudioMoth USB switch.
   - There is no MCU: the Pi is the only computer (D-029). With no Pi, the hardware charges the A packs and powers the Pi above 11.85 V. Everything else defaults off.
2. **Version and evidence.** Give the commit hash and the date of the PDF and netlist (`out/sch/d085/`, not `whole/`). The netlist matches the intent: 435 parts, 199 nets, 20 DNP. ERC shows 0 errors and 1 warning (U502.15 GPIO strap to GND, accepted in D-085.4). The four ERC checks left at KiCad defaults are named. Layout is in progress; this review is the schematic only.
3. **How to read the PDF.** Page 1 is the block diagram and contents. Page 2 is the power tree; correct its J1001 pins first (m1). Each sheet carries its own notes. Bundle DECISIONS.md, RISKS.md, PLAN.md (exceptions) and the `calcs/` index with the PDF, or give a one-page key for D-xxx / RISKS / PLAN references.
4. **The DNP list with purpose:**

   | Ref(s) | Purpose |
   |---|---|
   | JP103 / JP104 / JP302 / JP322 / JP401 / JP431 | fallback links |
   | R135 to R137, C132 to C134 | charger snubbers / ICHG RC |
   | R139 / C136 | input damping leg |
   | D103 / D104 | bridge Schottkys |
   | R140 / R151 | NTC stand-ins |
   | C1211 / R1229 | dish-lead damping placeholders |

5. **Text to ignore:** the stale "until sheet N is drawn" ERC lines (P3), and sheet 15's 21.0 / 28.4 A figures (M7), unless fixed before sending.
6. **Accepted risks, with the owner's decision ID:**
   - Pi feed limited only by the buck (PLAN exception 10); no Pi OV cut and no fallback (D-084 e);
   - J401 / J431 at 101 % (D-083.1);
   - surge margins at 87 % (D-084 c);
   - PWR-007 vs the Pi floor (D-038);
   - no Starlink force-on (REL-009);
   - BTG7016A at stock 70, with 15 spares bought (D-084 g);
   - tin GH / VH contacts;
   - TVS at 91 % of stand-off.
7. **Specific questions for him:**
   - (a) The PAC1954 Kelvin taps: net ties, or a layout rule (M1)?
   - (b) Which ESD part for the exposed dock NTC pins (M2)?
   - (c) Replace D1201 or accept it (M3)?
   - (d) Is an ideal diode with no OV cut acceptable on a Pi fed from a 14.6 V bus?
   - (e) Does the BTG7016A CLS start with a peak-held DEN look sound (sheet 17 notes 4 and 5)?
   - (f) Is the TS / NTC window design on sheets 08 / 09 credible?
   - (g) Is anything on the PV side (sheets 03 to 05) outside creepage or surge practice?
8. **Not done yet:**
   - the per-IC 20.1 pin tables (`state/audits/` is empty; pin checks are in the per-sheet critic reports);
   - no simulation;
   - bench items pending: BQ25756EVM, dish capacitance, D1201 hot leakage, J2 pad test;
   - no harness drawing (M5);
   - R1701 / R1702 values TBD (M4).
9. **Timing.** The order target is Sat 12 Dec. Ask him to flag anything that needs a board change, as opposed to firmware or bench work, by a stated time.
