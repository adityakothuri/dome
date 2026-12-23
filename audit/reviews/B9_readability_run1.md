# B9 schematic readability review, run 1

Input: `~/dome-a-pcb/audit/raw/schematic.pdf` only (18 pages, A3, KiCad 10.0.7, Rev A). I read every page as an image and zoomed into each circuit region at 150 to 400 dpi. I used `pdftotext` for word counts and term counts. I did not open the netlist, the design notes or any other review.
Reviewer stance: the hostile senior hardware engineer who rejected the earlier board with "I need to be able to read the schematics to even understand the circuit, and it is a big mess right now."

## Overall grade: C-

The drawings themselves are no longer a mess, but the sheets still are.

What is now good:
- Every functional circuit is drawn left to right with named nets. There are 0 auto names (`Net-(...)`) anywhere.
- Global labels carry sheet cross-references.
- Decoupling sits at every IC pin.
- DNP parts are crossed out.
- No four-way junctions were found.
- Sheet 1 (block diagram) and sheet 2 (power tree with a "default, no Pi" column) are good reading aids.

What fails:
- Notes fill the bottom half of every circuit sheet (3 to 18). That is 46,347 words in total and 2,135 to 3,299 words per sheet, about the length of a 90-page report printed in 6-point type under the circuit.
- The notes carry 241 decision IDs (`D-0xx`) and 58 different repository file paths, plus "PLAN exception 19", "AG 3", "critic 2026-12-08 r2 M1" and "since V6". None of these can be resolved from the PDF.
- The notes mix design intent with open analysis: "OPEN" 57 times, "NOT ON FILE" 36, "ASSUMED" 31, "NOT ANALYSED" 3, plus "Q201 overheats and fails, all day, unattended. Owner acceptance open".
- A reader cannot tell what the circuit is meant to do from what someone still worries about.
- Sheets 6 and 16 each mix several functional blocks.
- Sheet 16 draws the main Pi buck rotated 90 degrees.
- There are a few local defects: a wire through pins, overlapping text, misleading net names, inconsistent twin sheets, and a USB data path drawn only as label stubs.

He could read the circuits. He would still reject the package, because a cold reader has to dig through a design log to answer simple questions. Only sheets 17 and 18 have the short "AT A GLANCE" and "PROTECTIONS" headers that every sheet should have.

## Per-sheet grades

| Sheet | Title | Grade | One-line reason |
|---|---|---|---|
| 1 | Block diagram | B+ | Clear left-to-right flow with V/A on the arrows. The legend says "design A", but two arrows show limits (B9-017). Pi control and I2C are not shown. |
| 2 | Power tree (table) | A- | Best page in the set: each rail with source, voltage, current, enable and no-Pi default. Cites repository files. |
| 3 | PV input and protection | C | The circuit is clean. A misleading net name (PV_Q_D). 2,190 words of notes. Open SOA and over-rating items are printed on the face. |
| 4 | Charger input (U101 A) | C | The circuit is fine. VAC pins are joined only by a label. 2,837 words of notes. The ACUV/ACOV window is buried in note 5. |
| 5 | Charger power stage (U101 B) | C | Good flow from VIN through the bridge and L101 to OUT. A wire runs through D104's pins. The boost hot-loop caps are on sheet 6. 2,868 words of notes. |
| 6 | Charger output (U101 C) | D | Several blocks on one sheet. A firmware-rules text block sits in the drawing area. Text overlaps. 3,258 words of notes. |
| 7 | ICHG ceiling ladder | B- | Clean ladder with "ALWAYS THERE" and leg captions next to the parts. 2,382 words of notes. |
| 8 | A1 NTC window U104 | B- | Clean: NTC in on the left, window comparator, open-drain out on the right. Notes are heavy. |
| 9 | A2 NTC window U102 | C | A twin of sheet 8 that differs from it: a dead divider node and inconsistent naming. |
| 10 | OV barrier U105 | C+ | Readable path. VBAT_SYS power symbol is upside down. "STOP" pads. 2,750 words of notes. |
| 11 | Pack A1 port | C | Dense. The pack node is split across two halves and joined by a label. 2,771 words of notes. |
| 12 | Pack A2 port | C | Twin of sheet 11, but its pack label scope differs (local, where sheet 11's is global). |
| 13 | Dock R | C- | ESD parts are drawn away from their connector, in a crowded gap. 3,218 words of notes. 26 decision IDs. |
| 14 | Dock L | C- | Same as sheet 13. |
| 15 | Bank bus and monitors | C+ | Each of the three monitor ICs is clean with its decoupling. A FIRMWARE SETTINGS register list sits in the drawing area. 2,996 words of notes. |
| 16 | Pi 5 V supply and harness | D+ | Buck IC rotated 90 degrees. FB reaches its divider only by label. Mixes buck, ideal diode and the board's whole Pi interface connector. 3,221 words of notes. |
| 17 | Starlink switch | B- | Has the AT A GLANCE and PROTECTIONS headers and is clean. SL_VIN is actually the switch output. 3,071 words of notes. |
| 18 | AudioMoth switch, button/LED | C | Has the AT A GLANCE header. Two unrelated blocks. The USB data path is drawn only as label stubs. |

## Regions a human would reject on sight

1. The bottom half of sheets 3 to 18 (zones C to F, columns 1 to 8): the notes walls (B9-001, B9-002, B9-003).
2. Sheet 6, the whole sheet, and especially zone B-C, columns 1-2 (the U106 buffer plus the FIRMWARE RULES and CE strap text inside the drawing) (B9-004).
3. Sheet 16, zone A-B, columns 1-4: the rotated U1001 and its label-only FB. Also the J1001 harness block (B9-006).
4. Sheet 5, zone A-B, column 7: D104 with the CHG_SW2 wire running through its pins (B9-012).
5. Sheets 13 and 14, zone B-C, columns 4-5: the ESD diodes sitting among the charge-path FETs (B9-014).
6. Sheet 18, zone B, columns 5-8: the USB D+/D- path as label stubs (B9-015).

## Cold-read test (answered from the PDF only)

C = CLEAR, U = UNCLEAR. The five questions:

- Q1: what the sheet does, and what goes in and out.
- Q2: the main power path, with voltages and currents.
- Q3: what is on and what is off at power-up with no Pi.
- Q4: every protection on the sheet and what it protects against.
- Q5: three unusual things.

| Sheet | Q1 | Q2 | Q3 | Q4 | Q5 (three unusual things) |
|---|---|---|---|---|---|
| 1 | C: whole board, PV to charger to OV barrier to packs/docks to bank to loads | C: 52 V/7.4 A in, 14.2 V/8.5 A charge, 14.6 V/12.6 A bank, Pi 5.84 A, Starlink 6.7 A. Some are limits, not design values | U: deferred to page 2 | U: not shown | The charger is drawn as 6 sheets. Control is "not drawn here". Wings and packs share one bus. |
| 2 | C | C | C: "Default, no Pi" column; only PV to A packs to bank to +5V_PI runs | U: no protections listed | Dock charging needs the Pi. GND has a single PWR_FLAG at J301.1. PI_3V3 comes back from the Pi. |
| 3 | C: J201 PV string in; PV_POS out to sheet 4 | C: 44 V typ / 52 V max, 7.4 A, through F201 10 A; return through low-side Q201 | C: note 10, no firmware; Q201 on in daylight, off at night | U: F201, D201/D204 line-line TVS, D205/D206 common-mode TVS, D207 negative clamp, Q201 reverse polarity and D203/R203 fast turn-off are all named, but the same notes say the SOA is "NOT ANALYSED", parts sit at 87 % "over the 80 % rule", and with D206/D207 shorted "Q201 overheats and fails" | PV_NEG is not GND (low-side FET in the return). Net "PV_Q_D" is not the drain. TP203 is an unpopulated "STOP: land nothing here" pad. |
| 4 | C | C: PV_POS through R101 2 mohm to CHG_VIN; 8 polymer bulk caps split around the shunt | C: note 10 | U: D110-D112 negative clamps are labelled at their pins, but the ACUV/ACOV trip levels (52.34 / 53.52 V) are only in note 5's prose | DNP damping leg R139/C136. VAC pins 32/33 joined only by the CHG_VACP label. 10 ohm feeds into the sense pins. |
| 5 | C | U: topology is clear (VIN, Q101/Q102, L101 10 A, Q103/Q104, OUT), but no operating current or voltage appears near the path | C: note 10 | U: none drawn except DNP snubbers and DNP Schottkys | All gate resistors 0R. DNP 3-pin Schottkys across both switch nodes. Boost-side output caps on another sheet. |
| 6 | U: output caps, shunt, I2C buffer, CE strap, FB with absorb/hold switch, TS, ILIM, FSW all on one sheet | C: CHG_OUT through R102 5 mohm to CHG_BAT, 13.48 / 14.2 V | C: "R122 4.7 k holds CE low = charging ON with no host" | U: no protection summary; the firmware rules say "NOTHING in hardware stops a write up to 0x1F (14.63 V)" | I2C buffer powered from charger REGN, so the charger drops off the bus at night. FB divider switched by Pi GPIO through Q105. CE disable through 1 M/280 k from VBAT_SYS behind JP102. |
| 7 | C | C: signal only; 2.30 / 6.17 / 7.64 A ceilings at the legs | C: 2.30 A ceiling with no Pi | C: R181 sits at pin 9 so a short cannot ground the pin (stated at the top) | Charge current set by a FET-switched resistor ladder. Two FETs in series per dock leg. DNP EVM RC. |
| 8 | C | C: REGN-powered signal block | C: REGN off at night, so A1_CHG_EN is low | C: R141 2.2 k in the lead, D105 5V1 and D106 clamps | One open-drain output drives three places. Threshold string shared with sheet 9. 22R in the NTC return. |
| 9 | C | C | C | C | Twin of sheet 8 but with a two-resistor divider whose mid node is "NOT READ by anything since V6". Local net CHG_TS_COLDF breaks the TS1/TS2 pattern. Thresholds come from sheet 8. |
| 10 | C | C: CHG_BAT through JP101 1 mohm link, Q108/Q109, to CHG_BUS 8.5 A; trip 16.5 V typ | C: on while charging, dead at night | C: OV barrier 15.98-17.01 V, D107 negative clamp | LM74800 used as an OV switch, not as an ideal diode. A 1 mohm link instead of a shunt. DNP bypass links JP103/JP104 that defeat the barrier. |
| 11 | C | U: both paths are drawn (PK_A1 through Q305/Q306 to BAT_BANK; CHG_BUS through R317, Q307/Q308, to PK_A1), but no currents appear near them; 7 A is only in note 6 | C: discharge pair on when a pack is in; charge path follows A1_CHG_EN | C: F301 fuse, D306 crowbar, ideal-diode backfeed block, OV handled upstream (stated by U304) | Crowbar TVS meant to blow the fuse. Two parallel LM74700 discharge diodes. Pack node joined top-to-bottom by a label. |
| 12 | C | U: same as sheet 11 | C | C | Same as sheet 11, but PK_A2 is a local label where sheet 11's PK_A1 is global. |
| 13 | C | U: same as sheet 11 | C: dock charge off (R429 pull-down), discharge on | U: D403/D404 ESD are not drawn at J402; you only find them by label | Live wing contacts with no hardware interlock (stated in the notes). NTC front end fed from PI_3V3. Same pack label scope as sheet 12. |
| 14 | C | U | C | U | Twin of sheet 13 with the same issues. |
| 15 | C | C: BAT_BANK through R501 1 mohm to VBAT_SYS, 12.6 A | C: monitors unpowered with the Pi off | C: D301 16 V TVS on the bank | No I2C pull-ups on the board. ADS1115 AIN3 tied to its own supply. Register settings printed on the schematic. |
| 16 | C | C: VBAT_SYS 9.2-14.6 V through U1001 (5.158 V) and Q1001 ideal diode to +5V_PI, 5 A | C: UV cut on at 11.85 V, off at 10.44 V; JP1001 force-on open | U: only the buck valley current limit and the upstream TVS; no OVP or fuse on +5V_PI, stated only deep in notes 4 and 9 | Ideal diode after the buck. A UV cut decides when the Pi boots. 5 A dummy-load pads. |
| 17 | C | C | C | C: PROTECTIONS header lists them | Device ground through 47R. DEN held by a diode and cap. A 1 mohm link rather than a shunt. |
| 18 | C | C: +5V_PI through U1401 (448-562 mA) to AM_VBUS | C: AM_EN pull-down, so off | C: PROTECTIONS header | USB data passes through the board on label stubs. Pi VBUS unused. LED through a 0R link. |

Score: 16 of 90 sheet-question answers are UNCLEAR, and 14 of those 16 are Q2 (power path) or Q4 (protections). The answer exists, but only inside long notes, or the notes contradict themselves about whether a protection is good enough. Q3 (no-Pi state) is clear on every circuit sheet.

## Checklist results

| Check | Result |
|---|---|
| One functional block per sheet | Fails on sheets 6, 16 and 18. Sheet 15 is acceptable (all monitors). |
| Signal left to right, power top to bottom | Mostly passes. Sheet 6's Q105 runs right to left (noted on the sheet). Sheet 16 has a rotated IC. |
| Named power symbols | Passes. Two oddities: VBAT_SYS symbol inverted on sheet 10, and GND symbols rotated sideways on sheets 13, 14 and 16. |
| Meaningful net names, no auto names | Passes on auto names (0 found). Misleading names: PV_Q_D (sheet 3), SL_VIN (sheet 17), CHG_TS_COLDF (sheet 9). |
| Decoupling next to every IC | Passes: U101 A/B, U104, U102, U105, U106, U302-U304 and twins, U501, U502, U465, U1001, U1201, U1401. |
| Non-obvious values explained (equation plus datasheet page) | Content passes; presentation fails. The equations exist but are buried in 2-3k words per sheet. |
| Notes readable, not walls of text | Fails on sheets 3 to 18. |
| No four-way junctions | None found. |
| No wires through pins | Fails: D104 on sheet 5. Near-misses on the D103, D207 and D107 3-pin glyphs. |
| No labels floating off wires | Passes in the regions inspected. Every label sits on a wire end or stub. |
| No overlapping text | Fails: C128 on sheet 6. Crowding at D403/D404 on sheet 13 and D433/D434 on sheet 14. |
| Title block (revision, date, author) | Revision A, a date and "Designer: Adi / Geologic Dome" on all 18 sheets. Inconsistencies in B9-018. |

## Findings

| ID | Severity | Sheet | Fact (what is on the page) | Location | Fix |
|---|---|---|---|---|---|
| B9-001 | MAJOR | 3-18 | Every circuit sheet carries 9 to 17 numbered note paragraphs in small type: 2,135 (sheet 8) to 3,299 (sheet 14) words per sheet, 46,347 words in the PDF. Notes take roughly the bottom 45-55 % of each A3 sheet. Value derivations, fault narratives, bring-up procedures and risk discussion all run together. | Zones C-F, columns 1-8, every sheet 3-18 | Keep at most about 250 words per sheet: a 3-line PURPOSE / IN / OUT, a "no Pi" line, and a PROTECTIONS list (copy the sheet 17/18 headers). Put each value's equation plus datasheet page as a 1-2 line callout next to the part. Move analysis, fault cases and bring-up to a separate design-notes document. |
| B9-002 | MAJOR | 3-18 | The notes cite 241 decision IDs (e.g. sheet 13: 26 `D-0xx`), 58 distinct repository paths (`calcs/pv_negative_surge.md 5 option C`, `state/intent/B02_pv_input.yaml`, `out/BRINGUP.md`), and internal shorthand: "PLAN exception 19", "AG 3", "critic 2026-12-08 r2 M1", "since V6", "REL-007". The title block says "Source of truth: state/intent". | Throughout the notes; title block on all 18 sheets | Remove the IDs and paths from the face. The schematic must stand alone. One line in the sheet 1 title block can point to the design-notes document and revision. |
| B9-003 | MAJOR | 3, 4, 5, 6, 10, 11-18 | A Rev A drawing carries unresolved engineering items as prose: "OPEN" 57 times, "NOT ON FILE" 36, "ASSUMED" 31, "NOT ANALYSED" 3. For example, sheet 3 note 8: "that transition is NOT ANALYSED against Q201's SOA ... open item", and "Q201 (VDS 100 V) and D207 ... at 87 % of rating ... over the 80 % rule ... owner ruling open". Sheet 3 note 9: "Q201 overheats and fails, all day, unattended. Owner acceptance open". Sheet 6: "NOTHING in hardware stops a write up to 0x1F (14.63 V)". | Sheet 3 notes 8-9 (zone C-D, columns 5-8). Sheet 6 FIRMWARE RULES (zone B-C, columns 1-2). Other sheets passim. | Keep open items in an issue list. On the sheet, at most a one-word "OPEN-n" tag next to the affected part. A reader must be able to tell design intent apart from worry. |
| B9-004 | MAJOR | 6 | One sheet holds: output caps C122-C138, shunt R102, I2C level buffer U106 (TCA9517A), CE strap with R122/R142/R159/JP102, FB divider with Pi-driven absorb/hold switch Q105, TS bias, ILIM_HIZ RC, FSW resistor, and U101 unit C. A 25-line "FIRMWARE RULES" and "CE strap" text block sits inside the drawing area to the left of U106. | Whole sheet. Text block zone B-C, columns 1-2. | Split the sheet. Keep sheet 6 to the output power path, FB and sense. Move U106 to a "Pi I2C bus" sheet with J1001. Move CE and VABS control to a "charger control" sheet. Move the firmware rules out of the schematic. |
| B9-005 | MAJOR | 16 | U1001 (TPS56837) is drawn "turned 90 degrees": every pin on the top or bottom edge with vertical pin names. FB pin 2 goes to a label stub (PI_FB), and the divider sits about 120 mm away on the right. The sheet also holds the ideal diode Q1001/U1001 and J1001, the 20-pin Pi harness that carries every GPIO and I2C line for the board, described in a 300-word paragraph. | U1001 at zone A-B, columns 3-4. Divider at zone A-B, columns 5-6. J1001 at zone B-C, columns 7-8. | Redraw U1001 with VIN on the left, SW/BOOT on the right, EN/FB/SS on the bottom, and horizontal pin names. Wire the FB divider directly to pin 2. Move J1001 to its own "Pi interface" sheet with U106. |
| B9-006 | MINOR | 3 | Net PV_Q_D is labelled on the D203 cathode / R203 node, with a note saying "PV_Q_D = D203 K / R203 node, not Q201 drain". The name says "drain" and the note has to deny it. | Zone B, columns 5-6 (R203/D203) | Rename it to something like PV_TOFF_K. Delete the note. |
| B9-007 | MINOR | 17 | SL_VIN is U1201's OUT pins 8-14. The power tree reads "U1201 -> SL_VIN -> JP1201". A net called VIN that is a switch output misleads a cold reader. | Zone B, columns 4-5 | Rename it to SL_SW_OUT or SL_OUT_PRE. |
| B9-008 | MINOR | 9 | The local comparator feedback node is CHG_TS_COLDF. Twin sheet 8 uses CHG_TS1_COLDF. The name nearly collides with the global CHG_TS_COLD on the same sheet. | Zone B, column 6 (R156/R158 node, U102 pin 3) | Rename it to CHG_TS2_COLDF. |
| B9-009 | MINOR | 9 | Twin sheet 9 replaces sheet 8's single R120 226 k with R145 182 k + R154 44.2 k. Its mid node CHG_TS2_MID carries the note "NOT READ by anything since V6". The page shows a dead node. | Zone B-C, column 3 | Use the sheet 8 single resistor, or say in 5 words why the split exists. No version history on the face. |
| B9-010 | MINOR | 11-14 | The pack node is drawn twice: the top band (connector, fuse, discharge pair) and the bottom band (charge path output), joined only by a label. On sheet 11 that label (PK_A1) is global. On sheets 12-14 PK_A2, P1_PK and P2_PK are local. The three "twin" sheets do not use the same label scope. | Sheet 11 PK_A1 at zone B column 2 and zone C column 5. Same positions on 12-14. | Join the bands with a wire, or keep one label kind on all four sheets and say why sheet 11's is global (JP103) next to the label. |
| B9-011 | MINOR | 5 | The CHG_SW2 wire runs straight through both anode pins (1 and 2) of DNP D104 (FSV12100V 3-pin glyph). Junction dots sit on the pins, and the pin numbers overlap the glyph. D103 (sheet 5), D207 (sheet 3) and D107 (sheet 10) use the same glyph with a pin-1 jog. D207 uses two GND symbols for one node. | Sheet 5 zone A-B, column 7. Sheet 3 zone B, column 3. Sheet 10 zone B, column 6. | Use a 2-pin Schottky symbol with stacked anode pins, or end the wires at the pins with one stub. |
| B9-012 | MINOR | 6 | The value text "39 uF 35 V polymer" of C128 runs over the lead wire of C138. | Zone A, column 8 | Space C128 and C138 further apart, or shorten the value field. |
| B9-013 | MINOR | 13, 14 | The ESD diodes for the wing NTC connector J402 (D403/D404) and J432 (D433/D434) are not at the connector. They sit in the gap between the discharge pair and the charge path, joined by label. U406/U436's GND pin wire passes right next to the P1_NTC / P2_NTC label. The GND symbols are rotated 90 degrees. | Sheet 13 zone B-C, columns 4-5. Same on sheet 14. | Draw the ESD parts at the J402/J432 pins, inside the NTC front-end block (zone B-C, columns 6-7). Use upright GND symbols. |
| B9-014 | MINOR | 18 | The USB data path J1402 (from the Pi) to D1401 (USBLC6) to J1401 (to the AudioMoth) is drawn only as AM_DP/AM_DM label stubs on all three parts. D1401 has the same label on both sides of each line (pins 1/6, 3/4). A reader cannot see that the data passes straight through. | J1402 zone C, columns 2-3. D1401 zone B, column 6. J1401 zone B, column 8. | Draw one left-to-right lane: J1402, then D1401 in line, then J1401, with wires. |
| B9-015 | MINOR | 18 | Two unrelated blocks share the sheet: the AudioMoth USB power switch (B14) and the panel button/LED ring (B17). | Top half / bottom-right | Either split them, or draw a titled box round each with its own IN/OUT line. |
| B9-016 | MINOR | 5, 6 | The boost-side output caps that close the Q103/Q104 hot loop (C126 100 nF, C122-C125) are on sheet 6. Sheet 5 shows only the buck-side input ceramics. The power stage's two hot loops cannot be seen on one page. | Sheet 5 zone A, columns 7-8. Sheet 6 zone A, columns 1-3. | Move C126 and C122-C125 to sheet 5 next to Q103/Q104, or mark them with a 1-line callout there. |
| B9-017 | MINOR | 1 | The legend says "Arrows: rail, highest running V / design A". But CHG_BAT shows 8.5 A (sheet 2 calls 8.5 A "typed", while the ICHG ceiling is 7.64 A), and +5V_PI shows 9.8 A (sheet 2: the U1001 valley limit; design 5 A). | Zone B, column 3 (CHG_BAT). Zone A-B, column 7 (+5V_PI). | Show design currents on the arrows (7.64 A, 5 A), or change the legend to "limit". |
| B9-018 | MINOR | all | The title block reads Rev A on all 18 sheets, but the dates vary: 2026-12-05 (sheets 1-2), 12-08 (six sheets), 12-09 (ten sheets). There is no revision history. "Reviewer:" is blank on sheets 1-14 and "open, signed at HUMAN GATE 2 (state/DECISIONS.md)" on 15-18. Sheet 13 note 11 says the Reviewer is "blank until the Gate 2 review". PDF Author metadata is empty. | Title block, all sheets | Use one release date and revision for the set, add a revision table on sheet 1, and make the reviewer field the same on every sheet. |
| B9-019 | MINOR | 1 | The block diagram shows power only. Pi control, I2C bus A and the enables are "not drawn here". | Zone D, columns 1-4 (text) | Add a thin control lane: Pi J1001 to the EN nets and the I2C monitors. It is the second thing a reader asks after power. |
| B9-020 | MINOR | 15 | A "FIRMWARE SETTINGS (not drawn: the Pi must use these)" block of register values (ADCRANGE, CURRENT_LSB, SHUNT_CAL, FSR) sits in the drawing area. | Zone A, columns 5-6 | Move it to the firmware document. At most keep the I2C addresses at each IC, which are already shown. |
| B9-021 | NIT | 10 | The VBAT_SYS power symbol below JP104 points down, the ground convention. Everywhere else VBAT_SYS points up. | Zone B, column 7 | Use the upward power symbol. |
| B9-022 | NIT | 4 | VAC pins 32 and 33 are joined only through the CHG_VACP label, one stub from R182/D110 and one from R107. A 4-line note explains it. | Zone B-C, columns 6-7 | Fine on purpose. Add a 2-word tag "one net" at the pins instead of the paragraph. |
| B9-023 | NIT | 6 | The Q105 / CHG_VABS path flows right to left (input on the right edge). The sheet notes this. | Zone B-C, column 7 | Acceptable. It goes away if B9-004 is fixed. |
| B9-024 | NIT | 11-14, 13 | Reference designators sit detached from their symbols. The FET field blocks "Dc FET 1, DGATE (TI Q1) / NTMFS5C670NLT1G / C179626 / Q307" are right-aligned about 10 mm up and to the left, with the ref on the last line. On sheet 13 the R417/R418 refs print under their LCSC codes, between parts. | Sheet 11 zone B-C, columns 3-4. Sheet 13 zone B, column 6. | Put the ref on the top line, next to the symbol. Show the LCSC code in the BOM, not on the drawing. |
| B9-025 | NIT | 3-18 | Notes use the same small type as the component fields. There is no visual hierarchy between a 1-line design rule and a 20-line fault analysis. | All note areas | After B9-001, use a larger, bold PURPOSE / IN / OUT / NO-PI / PROTECTIONS header (as on sheets 17/18) and small type only for the value callouts. |

## Counts

- MAJOR: 5 (B9-001 to B9-005)
- MINOR: 15 (B9-006 to B9-020)
- NIT: 5 (B9-021 to B9-025)
- Total: 25

## What to copy, not change

- Sheet 2's power-tree table.
- Sheet 17/18's "AT A GLANCE" and "PROTECTIONS" headers. Every sheet should open this way.
- Global labels with sheet numbers.
- Short captions at the part, such as sheet 7's "ALWAYS THERE: R114 15.8 k ... 2.30 A" and sheet 16's FB divider equation block. That is the right size for a note.
- DNP parts crossed out with their purpose stated.
- Test points named by net.
