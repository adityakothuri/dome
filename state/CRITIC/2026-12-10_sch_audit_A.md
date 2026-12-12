Verdict: FIT to send to the mentor for sheets 1 to 7, once the netlist and ERC exports are regenerated first (finding m2). It is NOT FIT to order. Findings: BLOCKER 0, MAJOR 4, MINOR 6, PRESENTATION 3.

# Schematic audit A: root sheet, 02_power_tree, 03_pv_input, 04 to 07 charger (2026-12-10)

Scope: `dome-a-core.kicad_sch`, `02_power_tree`, `03_pv_input`, `04_charger_input`, `05_charger_bridge`, `06_charger_output`, `07_charger_ichg`, plus every net that leaves these sheets.
Inputs used: `out/sch/whole/net.xml` and `erc.json` (both 9 Dec 23:13), the live `.kicad_sch` files (read with Copper `sch_read` and as text), `kicad/dome-a-core/dome-a-core.kicad_pcb` (file time 10 Dec 08:56, routing still in progress), `state/datasheets/*.md`, `refs/datasheets/txt/*.txt`, `state/calcs/`, `state/DECISIONS.md` up to D-088, and `state/RISKS.md`.
Root sheet and 02_power_tree contain no symbols. They are a block diagram and a text table only.

## MAJOR

### M1. Each MPPT sweep may switch REGN off, and REGN feeds parts that must stay on
- **Statement.** On sheets 04, 05, 06, 08 and 09, CHG_REGN is the only supply for:
  - U106 VCCA (pin 1), the TCA9517A I2C buffer;
  - the charger's I2C pull-ups R174 / R175;
  - the TS divider R171 / R172;
  - the A1 / A2_CHG_EN pull-ups R177 / R178, which gate U304 / U324 (LM74800 EN, pin 6) and Q112 / Q113 (the A-pair ICHG chain);
  - the window comparators U102 / U104 (VCC, pin 8).

  The datasheet says that before every full panel sweep the device "momentarily enters HIZ mode to measure input source open-circuit voltage" (bq25756.txt p.29, line 1936). It also says HIZ mode "disables switching and disables the REGN LDO" (p.22, line 1478).
- **Evidence.** Netlist: CHG_REGN lands on U101.24, U106.1, U102.8, U104.8, R119, R127, R144, R146, R171, R174, R175, R177 and R178. Firmware sets EN_MPPT = 1 (`ARCHITECTURE_V7.md` init list). RISKS.md line 242 (M3) says: "Not analysed anywhere". RISKS.md line 303 records it as MEDIUM.
- **Why it matters.** If REGN drops at each sweep (every 3 to 20 min), then at each sweep:
  - both A-pack charge paths open;
  - the A-pair ICHG ceiling drops;
  - the Pi-to-charger I2C link goes dead in the middle of a transaction;
  - after the sweep, everything restarts through the LM74800 charge pumps.

  Charging still recovers, so this does not damage anything. But this one rail now carries most of the charging architecture, and its behaviour has not been checked. Page 22 describes forced HIZ (EN_HIZ or ILIM_HIZ). Whether the internal VOC step behaves the same way is NOT ON FILE.
- **What would settle it.** On the EVM, before ordering: scope REGN, U106.1 and an A-path EN node through FORCE_SWEEP, with ADC_EN = 0 and with ADC_EN = 1. If REGN drops, either feed these loads from a rail that stays up during HIZ, or write the firmware tolerance rules and accept the toggling in DECISIONS.

### M2. U101's exposed pad has no thermal vias on the current board
- **Statement.** U101 pad 37 (GND, 3.5 x 4.5 mm) has zero vias.
- **Evidence.**
  - Copper `design_review(checks=['thermal_pad'])` returned: "U101 (BQ25756RRVR) exposed pad 37 ... has no thermal vias".
  - My scan of the 598 board vias within 3.5 mm of U101 (171.8, 35.685) found only CHG_ILIM, CHG_HIDRV2, CHG_LODRV2 and CHG_SW1. None is on GND.
  - The datasheet says: "Always solder the thermal pad to the board, and have vias on the thermal pad plane star-connecting to PGND and ground plane" (bq25756.md pin 37, p.5). Page 81 draws 16 vias.
- **Why it matters.** U101 dissipates its REGN LDO drop plus the gate drive: about 0.54 W in buck at 52 V (bsc070n10ls5.md concern 1, D-066 L1), plus quiescent loss. Sheet 06 note 1 assumes a board-coupled thermal path (PsiJB, 70 C air). Without vias, that path is the top copper only. The Tj figure on the sheet then no longer holds.
- **Scope note.** This is a layout finding. The schematic tie of pin 37 to GND is correct. The board is mid-route, so this is the state at 08:56 today.
- **What would settle it.** Place the p.81 via pattern (or as many as the D-088 fan-out allows), then re-run thermal_pad and DRC before Gerbers.

### M3. One shorted Q101 overstresses the output capacitors, and nothing can clear the fault
- **Statement.** If Q101 shorts, the string voltage reaches CHG_OUT / CHG_BAT through L101 and Q104's body diode:
  - the 35 V polymers C127 / C137 (CHG_OUT) and C128 / C138 (CHG_BAT) see up to 53.5 V (153 %);
  - the 50 V MLCCs C122 to C125 see up to 107 %.

  The source is the PV string (Isc about 6 A, ASSUMED). F201 (10 A) never opens on it (`calcs/f201_justification.md` §1).
- **Evidence.**
  - Netlist: Q101 D = CHG_VIN, S = CHG_SW1; L101 is SW1 to SW2; Q104 D = CHG_OUT, S = SW2; C127 / C137 are 35SVPF39M on CHG_OUT; C128 / C138 are on CHG_BAT.
  - ACOV maximum is 53.52 V, recomputed below.
  - Owner acceptance is in D-084 c, "the 35 V output polymers in a shorted-Q101 fault, ACCEPTED".
- **Why it matters.** This is an owner-accepted risk. I restate it because the mentor should see it. It is a single-point failure on an unattended board in a hot box. If a polymer fails short, it is fed up to about 200 W all day with no disconnect. U105 protects the packs, not these capacitors.
- **What would settle it.** The owner re-confirms the acceptance with the mentor, or 50 / 63 V output polymers go on the same footprint (stock and height to be checked).

### M4. D-084 c accepted the surge margin of U101 SW1 / SW2 as "87 %"; against U101's 85 V limit it is 102.5 %
- **Statement.** D-084 c reads: "Q101 / Q102 / D101 / D102 / D103 and U101 SW1 / SW2 at 87 % in the 87.1 V clamp event, ... ACCEPTED".
  - 87 % is 87.1 V / 100 V, which applies to the 100 V FETs and diodes.
  - U101's SW1, SW2, VAC, ACP and ACN are rated 85 V absolute maximum (bq25756.md §3, p.6).
  - At the 87.1 V clamp these pins are at 102.5 % of their absolute maximum.
- **Evidence.**
  - DECISIONS.md line 713.
  - `calcs/pv_surge_board.md` lines 14 to 25: the two TVS hold U101 under 85 V only up to about 98 A at 25 C and 77 A at 85 C (10/1000 us).
  - 5.0smdj54ca.md concern 2: 87.1 V at 57.5 A.
  - The site surge level is NOT ON FILE.
  - There is no earth and no arrester (D-062).
- **Why it matters.** The owner accepted a margin on a misstated number. The real position is that U101 is within its rating only below a surge current that nothing on file bounds. A charger loss is board-fatal (no fallback, R-013).
- **What would settle it.** Correct the D-084 c text and put the true figure to the owner for a fresh acceptance. Nothing on the board needs to change for that.

## MINOR

### m1. F201 does not protect against a source landed on TP203, although the calc says it does
- **Evidence.** TP203 is on PV_POS and GND (netlist TP203.1 = PV_POS, TP203.2 = GND). F201 sits between PV_CONN_P and PV_POS. `calcs/f201_justification.md` §2.1 says that for "an external charger landed on TP203 ... F201 is the only part that opens". F201 is not in that loop.
- **Why it matters.** A supply on TP203 meeting a shorted D201 / D204 / D206 or input polymer is unfused. A reversed supply there drives D206 and D207 forward straight across it, also unfused.
- **What would settle it.** Correct the calc and the sheet 03 note 12. If the fallback is ever used, require a fused lead or move the pad pair upstream of F201.

### m2. The evidence handed to reviewers is older than the schematic
- **Evidence.** `out/sch/whole/net.xml` and `erc.json` date from 9 Dec 23:13. Since then, `04_charger_input.kicad_sch` was saved at 23:31 and `08` / `09` at 23:32.
  - In net.xml, R107 is RT1206BRD071ML / C309662.
  - The live sheet 04 has TNPW12061M00BEEA / C511360 (sch_read).
  - The PCB also has C511360 (checked in the .kicad_pcb).
  - Re-running `out/sch/04_charger_input/fields_pads_check.py out/sch/whole/net.xml` gives `MISMATCH R107: LCSC C309662 != intent C511360` and `RESULT: FAIL (2)`.
- **Why it matters.** The mentor is pointed at a netlist that fails the project's own field check. The ERC 0 / 1 result in that erc.json does not cover the last saves of sheets 04, 08 and 09.
- **What would settle it.** Re-export net.xml and erc.json from the current files, then re-run the five fields checks and netlist_diff. Do this after the routing job, which needs the RAM now.

### m3. No hardware view of the charger state at bring-up
- **Evidence.** U101.3 (INT), .4 (STAT1), .5 (STAT2) and .6 (PG) are all no-connect, with no pads (netlist). The datasheet allows REGN as their pull-up rail (bq25756.md §7, p.21). STAT1 / STAT2 encode charging, done and fault (p.31).
- **Why it matters.** With no Pi attached, the bring-up engineer can only infer the state from REGN and the currents.
- **What would settle it.** Either add two test pads (STAT1, PG) with 10 k to REGN, or record in BRINGUP that state is read only over I2C. This conflicts with the owner's "no extras" direction, so it is the owner's call.

### m4. U101 land pattern and stencil differ from TI's
- **Evidence.** Footprint `copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1`, compared with TI p.81 / p.82:

  | Feature | Footprint | TI recommendation |
  |---|---|---|
  | Signal pads | 0.3 x 0.7 mm | 0.25 x 0.6 mm |
  | Pad row spacing | 5.0 / 6.0 mm | 4.8 / 5.8 mm |
  | Gap between pads | 0.20 mm | 0.25 mm |
  | Exposed pad | 3.5 x 4.5 mm | 3.6 x 4.6 mm |
  | EP paste | one full aperture, 100 % | 12 apertures, 72 % |

  The full aperture is confirmed on the board copy of pad 37 (layers F.Cu / F.Mask / F.Paste, no paste margin). Pin order is correct: counter-clockwise from pin 1 bottom-left, and pin 1 marker present.
- **Why it matters.** A full EP print on a 0.5 mm pitch QFN raises the risk of float, bridging and voids on the one part that has no fallback.
- **What would settle it.** Add an EP paste ratio or split apertures per p.82. Confirm with JLC's stencil review.

### m5. Charger input-current sense offset from clamp-diode leakage
- **Evidence.** D111 (CHG_ACP) and D112 (CHG_ACN) are PMEG10010ELRX behind R103 / R104 (10 ohm). IR maximum is 500 uA at 100 V and 125 C (pmeg10010elr.md line 49). D-075 assumes the two diodes "match", but no matching is specified.
- **Why it matters.** A 100 uA mismatch gives 1 mV, which is 0.5 A of error on the 2 mohm R101. The ILIM minimum of 6.71 A would then fall to about 6.2 A, against an assumed Isc of 6 A. The IAC telemetry would also be off when hot.
- **What would settle it.** On board 1, read the IAC ADC with no input current at 25 C and at 70 C.

### m6. TP118 sits directly on U101 pin 9 (ICHG)
- **Evidence.** Netlist: CHG_ICHG = U101.9, R181.1, TP118. If pin 9 is pulled to GND, the hardware limit is disabled (bq25756.md §4 footnote, p.7), and ICHG_REG powers up at 20 A (p.39). D-068 says: "Only a short at pin 9 itself remains".
- **Why it matters.** A probe slip from TP118 to a nearby GND during bring-up removes the only no-firmware charge ceiling. The charge current is then bounded only by ILIM and the panel.
- **What would settle it.** Keep TP118 well away from GND copper and mark it on silk. Alternatively, measure pin 9 through TP108 plus R181.

## PRESENTATION

### p1. Value fields disagree with the fitted MPNs
- C118 / C119 say "25 V" and C135 says "10 V". Their MPN CC0603KRX7R9BB104 (LCSC C14663) is 50 V (LCSC page, read today).
- R103 to R106 and R182 say "1%". TNPW060310R0BEEA is 0.1 %.
- R137 / R138 say "5%". 0603WAF1801T5E is 1 % (already in RISKS line 230).

All of these are safe in direction, but a mentor checking the BOM against the sheet will stop at each one.

### p2. Power-tree sheet (02) is stale against D-085
- **Evidence.** Sheet 02 says "A1 / A2_CHG_EN: NTC window 0.9 to 44.6 C". D-085 re-issued the window: nominal 2.15 / 42.87 C, worst case 0.10 / 44.79 C (B3380).
- Its +5V_PI row says "U1401 AudioMoth switch (sheet 16)". U1401 is on sheet 18 (netlist sheetpath).
- The sheet 04 title block date is 2026-12-08, but R107 was changed on 9 Dec.
- "Reviewer:" is blank on every sheet.

### p3. The sheets carry decision history, not just design notes
- **Evidence.** Sheet 03 has 14 numbered notes and sheet 06 has 15. They are dense with critic IDs, D-numbers and RISKS cross-references (render of 03 and 06).
- **Why it matters.** The circuit is right, but the reason for each part is buried. A reviewer who wants function first will have to dig.
- **Suggestion.** A one-page reviewer's guide for sheets 3 to 7 (topology, set points, defaults with no Pi, accepted exceptions) would save the mentor time.

## What I verified and found correct
- **U101 pins.** All 37 pins match BQ25756 Table 4-1 (bq25756.md §2, p.3 to p.5):
  - NC pins 15 / 16 / 31 are floating, as the datasheet asks ("do not tie to PGND").
  - PGND 17 / 22 and EP 37 go to GND.
  - VAC 32 / 33 are tied, and the ACUV / ACOV divider top is on the same node.
  - FBG returns the FB divider.
  - CE, TS, ICHG, ILIM_HIZ and FSW_SYNC are all resistor-defined, none floating.
  - BTST1 / BTST2 have 100 nF to SW, with external PMEG diodes from DRV_SUP (correct polarity).
  - DRV_SUP is fed from REGN through 10 ohm with 4.7 uF, as in Fig 7-1.
- **Power stage.**
  - Q101 to Q104 have D, S and G on the right nets for the 4-switch buck-boost, and the custom PG-TDSON-8 footprint maps pads 1-3 = S, 4 = G, 5-8 + tab = D (bsc070n10ls5.md).
  - L101 is between SW1 and SW2.
  - D103 / D104 (DNP) have the correct polarity.
  - R101 has ACP on the PV side and ACN on the converter side. R102 has SRP on CHG_OUT and SRN on CHG_BAT.
  - The sense filters are 10 ohm with 470 nF differential and 100 nF to GND, per p.4 / p.5.
- **Footprint pad order checked on the board file.**
  - Q201: pads 1-3 GND, 4 gate, 5-8 + tab PV_NEG.
  - D207: pads 1 / 2 = GND (anode), pad 3 tab = PV_POS (cathode, fsv12100v.md).
  - D206: pad 1 = K = PV_POS.
  - D202: pad 1 = K = PV_Q_G.
  - NX138BK: 1 G, 2 S, 3 D (nx138bk.md).
  - 100SXV15M footprint: pad 1 is under the chamfer and "+" silk.
- **PV front end.**
  - Q201 is a low-side reverse-polarity N-FET. Its body diode conducts for correct polarity and blocks for reversed.
  - The gate is R201 100 k / R202 1 M with the 12 V zener; VGS limit is +/-20 V.
  - With the string reversed, D207 / D206 hold PV_POS within about 0.4 V of GND, so the 52 V falls across the bidirectional D201 / D204 / D205 (54 V stand-off) and Q201 (100 V).
- **Recomputed from the drawn values.**

  | Quantity | Min | Nominal | Max | Basis |
  |---|---|---|---|---|
  | ACOV | 52.34 V | 53.15 V | 53.52 V | 0.1 % resistors, VREF p.8 |
  | ACUV | 8.10 V | 8.15 V | 8.21 V | |
  | VACUV_DPM floor | 8.86 V | 8.96 V | 9.07 V | |
  | Hold (float) | 13.38 V | 13.48 V | 13.57 V | |
  | Absorb (Q105 on) | 14.07 V | 14.21 V | 14.34 V | VFB +/-0.7 %, FBG 33 to 55 ohm, R112 1 % |
  | ICHG ceiling, no line | 2.12 A | 2.21 A | 2.30 A | |
  | ICHG ceiling, A pair | 5.68 A | 5.91 A | 6.15 A | |
  | ICHG ceiling, any dock line | 7.05 A | 7.34 A | 7.64 A | |
  | ILIM | 6.71 A | 6.99 A | 7.27 A | |
  | TS | 55.45 % | 55.95 % | 56.44 % of REGN | inside the 46.55 to 66.45 % normal band |
  | FSW | | 250 kHz | | 133 k, Table 6-2 |
  | CE with JP102 out | | 0.219 x VBAT_SYS | | |

  All of these match the sheet notes and the calcs.
- **TVS coordination.** VRWM 54 V is above the 51.64 V cold Voc, and above the 53.52 V ACOV maximum. The cold VBR minimum of 57.9 V is above the 53.52 V ACOV maximum. This matches 5.0smdj54ca.md p.3 and D-064.
- **Capacitor counts.** CIN after the -20 % tolerance is 96 uF, against 80 uF minimum (p.7). COUT is above 80 uF from the polymers alone.
- **Defaults with no Pi.** Charging is on (CE low through JP102 / R122). Float is 13.48 V (R113 pulls Q105 off). The ceiling is 2.21 A (R180, R429 and R459 pull down the dock and A-pair lines). U106 is off (VCCB = PI_3V3).
- **Cross-sheet nets.** Every net leaving my sheets lands on the right remote pins:
  - P1 / P2_CHG_EN go to J1001.1 / .6 (GPIO17 / 27).
  - ICHG_A_EN goes to J1001.17 (GPIO22). CHG_VABS goes to J1001.12 (GPIO24).
  - I2C_A_SDA / SCL go to J1001.2 / .3, INA237 4 / 5, PAC1954 5 / 4 and ADS1115 9 / 10.
  - A1 / A2_CHG_EN go to LM74800 EN/UVLO pin 6 (lm7480-q1.md) and TLV7022 OUTA / OUTB 1 / 7.
  - CHG_REGN goes to TLV7022 VCC pin 8.
  - CHG_BAT goes to JP101.1. VBAT_SYS goes to R142.
  - No global label in these sheets appears on only one sheet. I checked this by parsing all 18 .kicad_sch files, because ERC ignores `single_global_label`.
- **TCA9517A.** VCCA = 5 V and VCCB = 3.3 V are both inside the recommended ranges (0.9 to 5.5 V and 2.7 to 5.5 V). No VCCA <= VCCB rule exists. I/Os are 5.5 V tolerant when unpowered (tca9517a.txt p.1, p.5). Pins 1 to 8 match Table 4-1.
- **MPN and LCSC on the LCSC site today.**

  | LCSC | Part | Used on |
  |---|---|---|
  | C861143 | RT0603BRD0715K8L, 15.8 k 0.1 % | R114 |
  | C861538 | RT0603BRD076K81L, 6.81 k | R181 |
  | C861562 | RT0603BRD077K15L, 7.15 k | R117 |
  | C861208 | RT0603BRD071K82L, 1.82 k | R179 |
  | C728586 | RT0603BRD0726K1L, 26.1 k | R109 |
  | C511360 | TNPW12061M00BEEA, 1 M 0.1 % 1206 | R107 |
  | C840531 | SRP1265A-100M, 10 uH, Isat 15.5 A | L101 |
  | C44479 | 0451010.MRL, 10 A, 125 V DC, 50 A interrupting | F201 |
  | C43491 | JSCJ BZT52C12 (the sheet that bzt52c12.md read) | D202 |
  | C14663 | CC0603KRX7R9BB104, 50 V | C118, C119, C134, C135 |

  The remaining MPN / LCSC pairs on my sheets agree with `state/stock` and the datasheet notes. J201 (Molex 39-30-1060) has no LCSC number by design: it is hand-fitted (D-014).
- **ERC.** The stored erc.json shows 0 violations on sheets 1 to 7.

## What I could not verify
- Whether the internal VOC step of the MPPT sweep really turns REGN off (M1). The datasheet describes forced HIZ only.
- The DC-bias effective capacitance of C113 (GCJ31CR72A105KA01L) at 36 to 52 V, against the CVAC 1 uF minimum (p.7). p.7 does not say whether 1 uF is nominal or derated, and the Murata curve is not on file.
- The DC-bias curve of the GCJ32DR72A225KA01L PV ceramics (D-063 used a proxy).
- The output-polymer ripple current in boost mode. I did not compute it with ILIM binding. 35SVPF39M is rated 2.8 A rms each (bulk_caps.md).
- The panel datasheet (R-002). The whole PV chain rests on the owner's 46 V Voc limit (D-004) and an ASSUMED -0.35 %/C coefficient.
- Whether the schematic PDF exactly matches the live files. Its file time (23:32:54) is after the last save; I rendered sheets 03 and 06 only.
- The footprint audit of ground truth 20.2 for the 56 parts that netlist_diff does not pad-check. I covered only the parts listed above.
- Whether REGN back-feed with U101 off stays under 6 V on the real part. D-085 bounds it with the TS divider as load; U101's own REGN behaviour when off is NOT ON FILE.

## Checks of the checkers
- **netlist_diff.py**, run on `out/sch/whole/net.xml` without flags: "RESULT: INCOMPLETE ... pad order of 56 part(s) was not checked", exit 1. The stored `netlist_diff.txt` says IDENTICAL, so it was produced with `--allow-unchecked-pads`.
- **Seeded into copies of net.xml** (under out/tmp/critic, since deleted):

  | Seed | netlist_diff.py | fields_pads_check.py |
  |---|---|---|
  | U101 pins 29 / 30 nets swapped | caught (MOVED x2) | not run |
  | Q105 G / D swapped | caught (PAD + MISSING / EXTRA) | not run |
  | D206 reversed | caught (EXTRA / MISSING) | sheet 03 copy: caught (FAIL 2) |
  | R114 LCSC changed to C861538 (the 6.81 k part), value unchanged | **missed**: "differences: 0" | sheet 07 copy: caught (FAIL 1) |

  Conclusion: netlist_diff does not compare LCSC / MPN (as RISKS H4 / M2 already say). The per-sheet `fields_pads_check.py` scripts cover that gap.
- **Per-sheet fields checks re-run on the provided netlist.**
  - Sheets 03, 05, 06 and 07: PASS.
  - Sheet 04: FAIL on R107. The netlist is stale; see m2.
- **ERC configuration.** erc.json ignores `single_global_label` and `footprint_filter`. I replaced the first with a parse of all sheets (no single-sheet global labels in my scope). The second is covered by the fields checks above.
- **Not run.** kicad-cli (by instruction: routing job on an 8 GB Mac), `intent_rules.py`, and the R29 seeds.

## Scores (out of 10)
- **Electrical correctness: 8.** Pin maps, polarities, set points and cross-sheet nets are right. M1 is the open architectural question.
- **Protection and safety: 5.** The PV clamps are coordinated. But U101 depends on surge current staying under about 77 A at 85 C with no earth (M4), and a single Q101 short overstresses the output capacitors with no disconnect (M3).
- **Thermal: 5.** U101's EP has no vias yet (M2). L101 runs at about 78 % of Irms at the 7.64 A ceiling in a 70 C box.
- **Manufacturability: 6.** EP paste and land pattern differ from TI (m4). J201 is hand-fitted. The 12 mm polymers set the height in that zone.
- **Testability and bring-up: 6.** Rails and switch nodes have pads, and TP110 is a scope ground. There is no STAT / PG access (m3), and TP118 is on the ICHG pin (m6).
- **Documentation and traceability: 6.** Strong datasheet citations. But the evidence files are stale (m2), sheet 02 is stale (p2), the F201 calc claim is wrong (m1), and one D-entry is misstated (M4).
- **Schedule realism: 3.** Order is set for Sat 12 Dec. Routing is unfinished, and the U101 escape was still open in D-087 / D-088. The EVM bench, "a must-do before ordering" (D-049), is not on file as done, and M1 depends on it.
