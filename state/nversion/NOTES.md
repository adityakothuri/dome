# N-version re-derivation notes (B1 charger, B12 Starlink, B10 Pi)

Written 2026-11-29 by a subagent that did not open `state/intent/B01_charger.yaml`, `B10_pi.yaml`, `B12_starlink.yaml`,
`state/intent_netlist.yaml`, `state/CRITIC/` or `state/AUDITS.md`. Files: `B01_charger.yaml`, `B12_starlink.yaml`, `B10_pi.yaml` in this folder.

Page keys: DS = BQ25756 datasheet, EVM = BQ25756EVM guide, SW = LM74910-Q1 datasheet, BO = LM5123-Q1 datasheet,
BK = TPS56837 datasheet, ID = LM74700-Q1 datasheet, SWI = PCA9306 datasheet, EE = CAT24C32 datasheet, HAT = HAT+ spec.
IC pin numbers were read from the pin tables in `refs/datasheets/txt/` (BQ25756 p.3 to p.5, LM74910 p.3, p.4, LM5123 p.4, p.5,
TPS56837 p.3, LM74700 p.3) and, for PCA9306 and CAT24C32, from the pin tables in their `state/datasheets/*.md` files.

## 0. Independence: what leaked through the files I was allowed to read

These allowed files describe parts of the existing netlists. I could not un-read them, so the diff is less independent on these points:

- `state/datasheets/2n7002.md` (pin table, "Planned connection") names the existing designators and nets for the small FETs
  (Q105 on CHG_VABS / CHG_FB_SW, Q106 on CHG_ICHG_HI / CHG_ICHG_SW, Q1002 on the Pi shutdown line) and says the source is
  "GND in all four uses". My Q105 / Q106 / Q1002 numbers and two net names match because of this, not by independent derivation.
  I still put Q105's source on FBG, not GND (question 3 below).
- `state/DECISIONS.md` D-015 says the existing B01 has the NTC lead on "J101"; `calcs/charger_bq25756.md` section 4b says the
  existing B01 carries the section 4 divider values (64.9 k / 22.6 k).
- `state/calcs/gpio_map.md` describes the Pi shutdown N-FET and the 10 k pull-downs; `state/datasheets/i2c_isolation.md` section 3
  gives the PCA9306 circuit pin by pin. Both are design documents, so agreement there proves only that both netlists follow them.

## 1. Design choices I had to make (the sources left room)

### B1 charger
- FET numbering follows datasheet Figure 7-1 (DS p.59): Q103 = boost LOW side, Q104 = boost HIGH side.
- Both VAC pins (32, 33) tied straight to PV_POS, the panel side of RAC_SNS, with 1 uF + 100 nF (DS p.5, DS p.59; the EVM puts only 100 nF on pin 32, EVM p.15).
- ACP on the panel side of RAC_SNS, ACN on the converter side; SRP on the converter side of RBAT_SNS, SRN on the battery side (DS p.4, p.5, p.59).
- External bootstrap Schottkys from DRV_SUP to BTST1 / BTST2 (EVM p.15), part PMEG10010ELR because its datasheet text is in the repo; the EVM part V1FM10 has no file.
- REGN to DRV_SUP through 10 ohm (DS p.59 Figure 7-1); the EVM uses 0 ohm (EVM p.15).
- 0 ohm gate resistors on all four FETs (EVM p.15); the datasheet draws none (DS p.59).
- ACUV / ACOV divider: section 4b values (1 M / 63.4 k / 24.6 k, 0.1 %), as the task asked. Section 4 values are noted in the value fields.
- FB switched leg returns to FBG (Q105 source on FBG), from the calc's own formula (calc s.1, DS p.60 eq.10).
- Series RC (1.8 k + 100 nF) on ICHG and ILIM_HIZ copied from the EVM (EVM p.17).
- CE: the MCU net goes straight to the pin; one 10 k goes to a 3-pad jumper that selects +3V3_AON (default, charger off without MCU) or GND (charger on without MCU). D-009 item 1 and gpio_map GPIO13 say "resistor + jumper" without a circuit.
- Pull-ups for INT, STAT1, STAT2, PG (10 k to +3V3_AON, DS p.3) are placed in this block. I2C pull-ups are not (they are in B8 per `_shared.yaml`).
- Output isolation link JP102 between RBAT_SNS and VBAT_SYS, with the FB divider top and SRN on the charger side of it, so the charger regulates into a dummy load with the link open (REL-006).
- Capacitor groups: counts are mine (questions 9, 10). Fig 7-1's damped branch (2.4 ohm + 100 uF, DS p.59) is not drawn: the polymer groups (40 mohm ESR) do that job. Not proven.
- DNP snubber footprints on SW1 and SW2 (EVM p.15). The EVM's DNP Schottky footprints across the low-side buck and high-side boost FETs are not carried.
- DNP 10 k from TS to GND as a bench stand-in for the NTC (EVM p.17 idea, value checked against the 9.09 k / 226 k divider: 51 % of REGN, inside the normal band).
- Not in this block: PV rail test point, charging LED, external-charger landing pads (REL-007). No source says which block owns them.

### B12 Starlink
- Topology is TI Figure 9-1 (SW p.26): Q1201 source on VLOAD, common drains, RSENSE between the drains on the Q1202 side of VS, Q1202 source = boost input.
- SLEEP tied to EN (SW p.25); OV to GND (SW p.24); SLEEP_OV floating (SW p.25); pad on an isolated island (SW p.4); UVLO ladder from the SW pin (SW p.3, calc s.10).
- LM5123: CSP through 0 ohm from the supply end of RS, CSN through 100 ohm from the inductor end, 100 pF across (lm5123evm.md R5, R6, C27; BO p.25).
- BIAS straight to the boost input with 1 uF (BO p.4); VOUT/SENSE straight to the QH drain with 0.1 uF (BO p.4). The EVM fits 100 nF at BIAS and no CVOUT; I followed the datasheet as calc s.15 says.
- PGOOD divider 56 k from VCC / 100 k to GND, MCU net taken at the pin (calc s.15).
- SL_VOUT_SENSE: 10 k / 1 k from the boost output side of the isolation link (calc s.13) plus a Schottky clamp to +3V3_AON, which calc s.13 does not have but `gpio_map.md` rule 2 asks for.
- Added parts that no calc lists: output isolation link, DNP bypass link from the boost input to the connector (REL-006, REL-008), a TVS on the Starlink output (REL-005), three test points.
- Starlink connector wired as `connectors.md` slot 4 proposes (1, 3 GND; 2, 4 +30 V).
- Optional 10 nF CCS+ / CISCP capacitors of Figure 9-1 (SW p.26) not drawn.

### B10 Pi
- Feedback: 76.8 k / 10 k 0.1 % (calc s.3 option B), sensed at the buck output, with TI's 49.9 ohm injection resistor and 150 pF + 0 ohm feed-forward (calc s.3).
- Isolation link between the buck output and the ideal-diode anode (REL-006), so the Pi side stays behind the diode.
- Force-on jumper (REL-009): open solder jumper plus 2.2 k from +3V3_AON to EN (calc s.7 says "through a resistor", gives no value).
- PG pull-up 100 k to +3V3_AON (calc s.8).
- Everything that touches a Pi GPIO is referenced to the Pi's own 3.3 V brought back on harness circuit 10: EEPROM supply and pull-ups, isolator VREF1 / VREF2 / EN, shutdown-line pull-up.
- Pi-link isolator exactly as `i2c_isolation.md` section 3. The 10 k MCU-side pull-ups are placed in this block.
- PI_3V3_PRESENT: 100 k pull-down on the harness side, 10 k in series to the MCU (gpio_map says only "through a series resistor").
- PI_HEARTBEAT: 100 k pull-down on the harness side, 10 k in series to the MCU.
- PI_SHDN_REQ: 2N7002 with 10 k gate pull-down (gpio_map GPIO5), 330 ohm in the drain line and a 10 k pull-up to the Pi's 3.3 V (HAT p.5: provide an external pull if a state is needed).
- EEPROM address pins all to GND = 0x50 (`i2c_map.md`); WP 1 k pull-up and a test point (HAT p.8).
- Harness circuits as `connectors.md` slot 6 proposes; circuit 14 used as a fourth ground; circuit 7 left open (question 20).
- Nothing but capacitors and the CATHODE pin on the Pi side of the FET (calc s.9).

## 2. Contradictions, errors and questions (numbered; this is the list for the final report)

### B1 charger
1. **Two repo files number the boost FETs opposite ways.** `bq25756.md` pin table (rows 18, 19, 21) uses Figure 7-1's naming (HIDRV2 -> "Q4 gate", SW2 = "Q3 drain, Q4 source", DS p.59); `bsc070n10ls5.md` pin table and `bq25756evm.md` use the EVM's (Q3 = boost high side, source on SW2, EVM p.15). A schematic drawn from one file and checked against the other swaps HIDRV2 and LODRV2. The datasheet text itself is unambiguous by role (DS p.4): HIDRV2 = boost high-side gate, LODRV2 = boost low-side gate.
2. **QUESTION: are the bootstrap diodes inside the IC?** Fig 7-1 draws a diode from DRV_SUP to each BTST pin (DS p.59); the pin text names only the capacitor (DS p.4) and the block diagram (DS p.19) does not settle it. The EVM fits external 100 V Schottkys (EVM p.15), so I fitted them. If the IC also has them, the external ones are harmless.
3. **QUESTION: where does the switched FB leg return?** calc s.1 says only "in parallel with RBOT". I returned it to FBG (matches the calc's formula; no battery drain when FBG is high-impedance, DS p.4). `2n7002.md` shows the existing design returns the FET source to GND: that works too (2 mV difference) but draws about 19 uA from the battery whenever CHG_VABS is high with no PV, and with the source on FBG the gate drive is referenced to a node that floats to battery voltage at night (VGS down to -14.6 V, inside +/-20 V).
4. **The 2N7002 is not specified at a 3.3 V gate, and the ICHG leg needs it to be a good switch.** Threshold max 2.5 V at 250 uA and no RDS(on) figure below VGS = 5 V (`2n7002.md` section 5, p.2); the RP2350's VOH minimum is 2.62 V (quoted in calc `pi_rail.md` s.7). Q106 carries 0.2 mA (2.0 V on ICHG / 10 k, DS p.8) with as little as 0.12 V of overdrive, so the "8 A" ceiling of calc s.2 (7.63 / 8.03 / 8.44 A) has an unquantified low-side error. The error is in the safe direction, but the calc does not mention it. The FB leg (3 uA) is not affected.
5. **QUESTION: CE default.** D-009 item 1 (PROPOSED) wants "charge off by default"; SPEC B3 ("can ALWAYS charge"), critic item 9 and PWR-030 want charging without the MCU. `bq25756.md` concern 2 lists it as an open decision. I drew a jumper that allows both; the default drawn is OFF, which means a blank MCU never charges the battery.
6. **QUESTION: the series RC on ICHG and ILIM_HIZ** (1.8 k + 100 nF, EVM p.17) is on the EVM but nowhere in the IC datasheet (DS p.4, p.59). I copied it; its purpose is not documented in any repo file.
7. **calc s.4 text is stale about part ratings.** It justifies ACOV 57 V as "under 80 % of 80 V parts = 64 V", while the chosen FETs are 100 V (`bsc070n10ls5.md` p.3) and `bsc070n10ls5.md` concern 5 quotes a 93.6 V clamp from the 58 V TVS file, where `pv_input.md` section 2 proposes the 54 V part (87.1 V). The numbers a reviewer sees depend on which file is opened.
8. **Section 4b leaves 0.5 V between cold Voc and ACOV minimum, and needs a 1 M 0.1 % resistor that sees up to 87.1 V.** calc s.4b says so for the margin; no file gives the working voltage of the 1 M part (two in series or a 1206: "to check", `pv_input.md` section 3 says the same of its 100 k). At the 87.1 V clamp the ACUV pin sits at 7.0 V and ACOV at 2.0 V (my arithmetic), both far inside 85 V (DS p.6).
9. **QUESTION: input capacitor counts are not fixed anywhere.** DS p.7 needs 80 uF after derating; `bulk_caps.md` concern 1 leaves three options open and says it "needs a decision with CAD" (12.0 mm cans). I drew 7 x 100SXV15M (3 + 4 across RAC_SNS, DS p.61 "distribute equally") + 4 x 4.7 uF 100 V. Whether the SXV parts count as "no wet electrolytic" is itself unproven (`bulk_caps.md` concern 2).
10. **The output-side candidates in `bulk_caps.md` section B break two rules the other calcs apply.** 25SVPF100M and the 22 uF 25 V ceramics are 25 V parts on a bus whose TVS clamps at 26.0 V (`_shared.yaml`; `boost_lm5123.md` s.8 rejects a 25 V part for exactly this reason), and a 25 V ceramic at 14.6 V is 58 %, over the 50 % ceramic rule (`pi_rail.md` s.5 uses 50 V parts for that reason). I drew 35 V polymers and 50 V ceramics instead; their count rests on an ASSUMED 50 % DC-bias figure (`pi_rail.md` s.5), and two 35SVPF39M add up to 546 uA of maximum leakage on the battery bus (`bulk_caps.md` p.2 of the SVPF sheet) against the 1 mA idle budget (PWR-010).
11. **QUESTION: NTC wiring and type.** D-015: the beta of the pack's NTC is unknown and it is not known whether the white lead returns to pack minus inside the pack; calc s.5 ASSUMES B3380 while the IC recommends a 103AT-2 (DS p.4). The J101 connector part is in no file. With no NTC connected TS reads 96 % of REGN, a cold fault, so the charger does not charge (my arithmetic from calc s.5 values).
12. **EVM details that contradict the IC datasheet and were not copied:** pin 17 drawn as "MODE" through R32 (0 ohm on the schematic, 3 k in the BOM, EVM p.15, p.24) where the datasheet says tie directly to PGND (DS p.4); copper and test points on NC pins 15, 16, 31 (EVM p.15) where the datasheet says leave floating (DS p.4, p.5); only 100 nF on pin 32 (EVM p.15) where the datasheet asks for 1 uF (DS p.5).
13. **PWR-002 / PWR-003 cannot pass as worded with these values** (calc s.1, s.2 say so themselves): +/-0.7 % total on charge voltage, and the hardware ceiling is 3 A by default, 8 A only with CHG_ICHG_HI high.

### B12 Starlink
14. **The calc sizes the breaker against a 15 A fuse; DECISIONS proposes a 10 A fuse.** calc s.12 checks 9.5 / 12.0 / 14.7 A (breaker) and 13.5 / 15.2 / 17.6 A (fast trip) against "the 15 A fuse"; D-012 item 2 and D-015 item 4 propose 10 A. With 10 A the whole breaker window sits above the fuse, and the boost alone draws 6.98 A at 10.5 V and 7.97 A at 9.2 V (calc s.1) before the Pi's 1.9 to 2.95 A (`pi_rail.md` s.11) is added.
15. **LM74910 pin table misprints** (SW p.4): CS+ "50 to 100 mohm" where the design text says 50 to 100 ohm (SW p.31); the SW pin text names a "VSNS" pin that does not exist on this package (SW p.3). CTMR is 10 nF on Figure 9-1 and 68 nF in the worked text (SW p.26, p.32). The calc uses 49.9 ohm, the SW-pin ladder and 68 nF; I followed it.
16. **QUESTION: force-on jumper for the Starlink (REL-009).** calc s.13 requires switch first, 60 ms, then boost, and s.10 says SL_BOOST_EN must never be high with SL_SW_EN low. No file designs a hardware delay and `_shared.yaml` has no force-on net, so I drew nothing. A single jumper cannot meet the sequence without added parts.
17. **QUESTION: Starlink output protection and connector numbering.** REL-005 wants a TVS on every line leaving the enclosure; calc `boost_lm5123.md` has none on the 30 V output. I added one with no part chosen. `connectors.md` slot 4 says its own "3 sits above 1" numbering is inferred and must be confirmed on the footprint.
18. **Parts the calc needs but that have no datasheet file:** both 2512 sense resistors, the VSL_IN clamp Schottky, both ADC clamp Schottkys (calc concern 21). `refs/datasheets/txt/css2h-2512.txt` appeared during this session; I did not assess it. The calc also cites `rp2350a.md` for ADC pad limits while the GPIO map is for the RP2350B (ADC4 / ADC5 on GPIO44 / 45 exist only on the B).
19. **SL_VOUT_SENSE clamp.** `gpio_map.md` says "divider + clamp"; calc s.13 has the divider only. With +3V3_AON dead and 30 V present the 909 ohm divider would put 2.7 V on a pad limited to 0.5 V (gpio_map rule 2). A Schottky to +3V3_AON (drawn) then feeds about 2.7 mA into the dead rail: it protects the pad but is a back-feed path.

### B10 Pi
20. **QUESTION: power-button line.** SPEC 1.3 and CON-006 put a power-button signal on the Pi harness and `connectors.md` slot 6 gives it circuit 7; `rpi5.md` concern 12 says the Pi 5 power button is the J2 pad pair, not a 40-pin header signal, with no published electrical data. `_shared.yaml` has no net for it. Circuit 7 is left open.
21. **calc `pi_rail.md` is stale against `rpi5.md`.** The calc says the Pi 5's input range and the number of 5 V / GND header pins are "NOT FOUND in any repo file" (s.2, s.3). `rpi5.md` now gives 5V on pins 2 and 4, eight GND pins (section 1.2), under-voltage detection at 4.63 V +/-5 % and "keep above 4.8 V" (section 2 item 4), and concern 2 says to treat 5.25 V at the header as the working ceiling and keep the setpoint at 5.1 V. The calc's proposed option B (76.8 k) gives up to 5.295 V at the buck and 5.28 V at the header at no load, above that ceiling. I drew 76.8 k because the task named the calc's set point; the two files disagree.
22. **Task wording against `_shared.yaml`:** the task says PI_PG; the shared name is PI_5V_PG. I used PI_5V_PG.
23. **`gpio_map.md` says a 10 k pull-up on PI_5V_PG; calc s.8 chooses 100 k** (and explains the 330 uA cost of 10 k). I drew 100 k.
24. **`_shared.yaml` says +5V_PI "also feeds the AudioMoth USB switch"; calc s.9 says nothing may load the Pi side of the FET**, because it would drain the Pi's USB-C supply when our rail is off. A switch input on +5V_PI is such a load (and is powered from the Pi's USB-C through no protection of ours).
25. **"No board pin can back-power the Pi or be back-powered by it" is not fully met by any topology in the sources.** With the Pi powered from USB-C and our always-on rail dead, the PCA9306 conducts and the Pi's 1.8 k pull-ups feed 0.56 mA into +3V3_AON through our two 10 k (`pca9306.md` concern 6, `i2c_isolation.md` concern 4), and the heartbeat and PI_3V3_PRESENT lines put up to 3.3 V on unpowered RP2350 pads through 10 k (allowed to 3.63 V, leakage "very little", no number: `i2c_isolation.md` section 2). The reverse direction (our rail up, Pi off) is clean: every pull-up on a Pi line goes to the Pi's own 3.3 V and the only MCU output is an open drain.
26. **QUESTION: which Pi GPIOs carry heartbeat and shutdown request.** No file fixes them (`gpio_map.md` covers the RP2350 only). The board does not care; the harness drawing and Pi image do.
27. **QUESTION: EEPROM address / HAT+ class.** `i2c_map.md` says 0x50; `hat_plus.md` concern 1 and `cat24c32.md` concern 2 leave 0x50 against 0x53 open and ask for strap options on A0 / A1, which I did not draw. CAT24C32 pin numbers 2 to 8 are inferred from the drawing's positions, not printed (EE p.1; `cat24c32.md` concern 6).
28. **No over-voltage protection for the Pi and a FET below TI's RDS(on) window** (calc concerns 5 and 7; ID p.17): both are accepted in the calc as open judgements. PRT-006's wording ("eFuse blocks backfeed") no longer matches the part (D-008).
29. **The inductor's datasheet text file is empty** (`refs/datasheets/txt/mwsa1004s.txt`, 0 bytes; the calc read rendered pages of an image-only catalogue). The `ds:` for L1001 therefore points at the PDF, and its values are not checkable from text.
30. **TPS56837 EVM details I could not check:** whether TI's 0 ohm bootstrap resistor sits on the BOOT side or the SW side of the capacitor, and that the feed-forward branch spans R6 only (below the 49.9 ohm). Both taken from calc s.3 and s.5 wording (BK p.17), not from a schematic I saw.
