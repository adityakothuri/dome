NOT FIT to pass sheet 15_bank_monitor (round 1). Findings: CRITICAL 0, HIGH 1, MEDIUM 8 (4 carried), LOW 13 (5 carried).

# Critic: schematic sheet 15_bank_monitor, round 1 (9 Dec 2026, file dated to the capture series 2026-12-08)

Scope: `kicad/dome-a-core/15_bank_monitor.kicad_sch`, `out/schematic/15_bank_monitor.pdf`, 14 refs (D301 TP302 TP305 R501 U501 R502 R503 C501 C502 TP501 U502 C507 U465 C469). Artifacts only. Nothing in the design was edited.

The netlist is right: every pin is on its intent net, and the pin numbers and names of U501, U502 and U465 match their datasheets. The sheet fails on documentation and on two unprotected stress cases. The cold read got 2 of 5 answers wrong and listed 9 unclear items. Both wrong answers trace to sheet notes 4 and 5. SCHEMATIC_GUIDE 4 requires no open HIGH, so the sheet cannot pass yet.

## ERC (re-run: `kicad-cli sch erc --severity-all`, whole project, 9 Dec): 2 errors, 2 warnings. Copper verify agrees (2 / 2, 0 new). Same as stored `out/sch/15_bank_monitor/erc.json`.
| Item | Class |
|---|---|
| isolated_pin_label SL_IMON (sheet 15, 248.92 / 147.32) | PENDING isolated_pin_label SL_IMON -> resolves on sheet 17 (`sheet_assignment.yaml` lines 755-756 `SL_IMON: - 17_starlink`; 17_starlink global SL_IMON lines 895-896) |
| power_pin_not_driven #PWR627 PI_3V3 (sheet 06) | PENDING power_pin_not_driven PI_3V3 -> resolves on sheet 16 (`sheet_assignment.yaml` lines 984-986 `PI_3V3: sheet: 16_pi_supply, at: J1001.11`) |
| pin_not_driven U465.6 AIN2 (net SL_IMON) | UNEXPECTED by type (pin_not_driven is not on the expected list). Same root cause as the SL_IMON label. The partners on sheet 17 are passive (R1208.2, C1204.1, D1202.A, R1212.1, intent SL_IMON) and should clear it. See L5. |
| pin_to_pin U502.15 GPIO vs #FLG1101 (GND flag, sheet 11) | UNEXPECTED, carried (RISKS sheet 15 r1 item 1). See L6. |

## Netlist diff (re-run: `kicad-cli sch export netlist` then `scripts/netlist_diff.py state/intent_netlist.yaml <xml> --refs 15_bank_monitor`)
14 parts and 56 pins on each side. Differences: 0. D301 pad order is reported UNCHECKED (exit 1, INCOMPLETE). It is covered by `out/sch/15_bank_monitor/fields_pads_check.py`, which I re-ran: PASS. In my own export, D301 pin 1 (K) is on BAT_BANK and pin 2 (A) on GND, footprint D_SMC. That matches guide 6 (SMC TVS pad 1 = K).

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | drawing | no | The sheet fails the 18.4 cold-read test: Q2 and Q4 are wrong and 9 items are unclear. A reviewer would send it back. | Cold-read grades below. Mega prompt 18.4: "Any wrong or unclear answer is a schematic readability defect". SCHEMATIC_GUIDE 4: cold read "Every answer correct". Unclear items that the sheet can fix: what drives CHG_BUS and at what voltage and current (intent CHG_BUS: U105 / Q109 OV barrier output, 8.5 A, trip 15.98 to 17.02 V, dead at night; the sheet gives only "sheet 10"); which bank current governs (M1); which ADCRANGE the firmware sets (calcs/battery_side.md 3 says ADCRANGE = 1 "at every boot", the sheet lists both); whether D301's 0.06 V stand-off shortfall is accepted; the ADDRSEL "0 ohm" wording (L1). | Fix M1, M2, L1. Add one line each for the CHG_BUS source, the ADCRANGE / SHUNT_CAL choice and the D301 status. Re-run the cold read with a new subagent. |
| M1 | MEDIUM | drawing | no | Note 4 gives the wrong design current and does not trace its loss figure. It calls 15 A "the BAT_BANK net class" and never states the typed 12.6 A. Its 480 mW "worst continuous" figure does not match the calc it cites. | Intent `_shared.yaml` line 6, BAT_BANK `i: 12.6` ("Was 15 A (the old one-bus figure, never re-derived)"). VBAT_SYS also 12.6 A. `calcs/battery_side.md` 3, table row "A + two ports, all at 7 A": 21.0 A, 441 mW. The intent R501 note (B03_hub.yaml line 85) says 480 mW (= 21.9 A), and the sheet copies it. battery_side.md 3 is still written for the INA228 (78.1 nA LSB, 0.05 % gain). | State "design current 12.6 A (BAT_BANK / VBAT_SYS net class): 0.16 W in R501 = 3.2 % of 5 W". Give the worst-case figure the calc actually computes. Owner / calc owner: re-issue battery_side.md 3 for the INA237 and reconcile the intent R501 note (480 vs 441 mW). |
| M2 | MEDIUM | drawing | no | Note 5 implies D301 clamps CHG_BUS. It does not. CHG_BUS reaches a clamp only through a conducting charge path into a pack-node crowbar. With the charge paths off, D301 does nothing for CHG_BUS. | Sheet note 5: "26.0 V is the clamp every part on BAT_BANK / VBAT_SYS / CHG_BUS is rated against". Intent CHG_BUS note: "26.0 V stays the typed level (battery TVS clamp reached through a pack path)". D301.K is on BAT_BANK only (my netlist). The cold reader concluded that D301 protects "everything on BAT_BANK, VBAT_SYS and CHG_BUS". | Reword: D301 clamps BAT_BANK and VBAT_SYS. CHG_BUS is clamped by the pack crowbars D306 / D326 / D401 / D431, and only while a charge path conducts. Say what bounds CHG_BUS with every path off (sheet 10). |
| M3 | MEDIUM | design | no | U502 has no series resistance on any SENSE pin. A charge shunt that is open, unfitted or cracked, or a load-side short, puts more than the 500 mV absolute-maximum differential across a SENSE pair. That can destroy U502 and take all four channels with it. | PAC195X DS20006539D p.5 abs max: "Voltage between Sense Pins (abs(SENSE+ - SENSE-)) 500 mV", "Input Current to Any Pin Except VDD +/-100 mA" (pac195x.txt lines 239-242). Example: an open R317 with CHG_BUS at 14 V while A1_CHG_IN sits behind a blocking LM74800 gives about 14 V differential. A short after R423 fed by the CHG_BUS polymers exceeds 100 A for microseconds, which is more than 0.5 V across 5 mohm. D-044 item 5 accepts U502 damage only for the reversed-pack case ("No series resistors added (8 more parts for a case exception 5 already accepts)"). The open-shunt and output-short cases are not on file. p.6: up to 1 k per lead (RTRACE) costs no accuracy (pac1954.md line 63). | Owner D-entry: either accept (U502 loss means the firmware falls back to 2.80 A, so harvest drops from 7.5 A to 2.8 A until a field visit), or add 8 series resistors, for example 100 ohm to 1 k (RTRACE is 1 k typical). Bring-up note: never power CHG_BUS with a charge shunt unfitted. |
| M4 | MEDIUM | design | yes (pac1954.md concern 5, RISKS sheet 15 r1 item 3) | The four SENSEn+ pins are on CHG_BUS and the netlist cannot enforce the Kelvin connection. A pour or router can tie any of them to bus copper. At 5 mohm, 0.5 mohm of copper is a 10 % error against a 2.44 % budget that holds the packs at 90 % of their maximum charge current. | Intent CHG_BUS pins U502.8/10/11/13. D-044 item 2 accuracy budget. | Still open. A net-tie, a 4-terminal shunt symbol, or a placement rule with a check script, plus a layout-critic item. |
| M5 | MEDIUM | design | no | The design drifts from SPEC with no DECISIONS ruling. SNS-001 / INT-002 require that every amp in or out passes one shunt measuring net battery current. R501 sees discharge only, and charge goes through the four PAC1954 shunts. | SPEC.md line 36 (B5), line 88. requirements.json SNS-001, INT-002 (status None). Raised in CRITIC/2026-12-02_v4_netlist_and_rules.md M1 ("put to the owner") and calcs/pack_isolation_a3.md line 693. Not in the PLAN.md "Requirement conflicts" list (lines 70-74). No D-entry found (grep DECISIONS.md). | Owner: rule that U501 + U502 together are "the shunt" (Σ PAC charge − INA discharge = net), or restate SNS-001 / INT-002. Add the entry to the PLAN conflicts list. |
| M6 | MEDIUM | design | yes (RISKS sheet 06 r3 item 1 (a)) | U501 INA237 VIL max 0.4 V is below the low level that U106's buffered B side drives (0.45 to 0.6 V). | ina237.txt lines 308-310 (p.6). tca9517a.txt lines 299-307. | Still open. Owner or bench. |
| M7 | MEDIUM | design | yes (RISKS sheet 13 r1 item 2, r2 C9) | A wing NTC lead on pack + with PI_3V3 off drives AIN0 / AIN1 of an unpowered U465 (abs max VDD + 0.3 V) and back-feeds PI_3V3. | ADS1115 p.4 abs max (ads1115.txt line 186). Intent P1_NTC_ADC note: "2.61 V max with the lead on pack +", true only while powered. | Still open. |
| M8 | MEDIUM | design | yes (R-015) | U502 has exactly 500 in JLC stock, no drop-in, and is a single source for the D-044 charge loop. | Intent U502 note. PLAN buy list. 16.1 (">= 500"). | Still open. Buy and consign. |
| L1 | LOW | drawing | no | Note 2 says "ADDRSEL resistor at 0 ohm" but the drawing ties ADDRSEL straight to GND. Note 7 says pin 15 is tied "because ... firmware never makes it an output". The pin is open-drain in every mode, so the GND tie is safe even as an output. | pac195x.txt lines 2131-2135 (Table 6-1, "0 (GND)"), lines 1177-1182 (3.9 "open-drain configuration"). | Reword both notes. |
| L2 | LOW | design | no | R502 / R503 show "10 ohm 1%", but TNPW060310R0BEEA is a 0.1 % part. The intent's own sourcing line says "0.1 % anti-sulfur". | Intent R502 / R503 (value vs sourcing). Same class as sheet 13 r2 item 6 (R430). | Correct the intent Value with a D-entry. No electrical effect. |
| L3 | LOW | design | no | TP305 is described as a "GND post (scope / meter)" but its footprint is a 1.5 mm pad (TestPoint_Pad_D1.5mm). A scope ground clip cannot hold onto it. | My netlist export: TP305 footprint. Intent TP305 role "ground post". | Use a post or loop footprint, or rename it a pad. |
| L4 | LOW | design | no | There are no test pads on HUB_INP / HUB_INN or SL_IMON. Mega prompt 16.3 asks for one on every analog sense line. Bus A, NTC_ADC and CHG_IN are already carried. | Sheet note 11: "No pad on HUB_INP / HUB_INN, the SENSE lines or the ADC inputs". Intent nets HUB_INP / HUB_INN: 3 pins, no TP. | Owner: exception or pads (intent change). |
| L5 | LOW | drawing | no | ERC pin_not_driven U465.6 is not one of the expected interim types, and the sheet's ERC note 13 does not list it. | kicad-cli and Copper ERC above. | Name it in note 13 as pending sheet 17, and confirm it clears once sheet 17 is drawn. |
| L6 | LOW | drawing (library) | yes (RISKS sheet 15 r1 item 1) | ERC pin_to_pin U502.15 bidirectional vs the GND PWR_FLAG. | ERC above. | Still open. Use a local symbol with pin 15 typed input, or a DECISIONS entry. |
| L7 | LOW | design | no | At the 26.0 V clamp, U502 SENSE is at 81 % of its 32 V operating range. That breaks the 16.1 80 % rule, and PLAN exception 22, which names U1001 and the BTG7016A for the same clamp, does not name U502. | Sheet note 5 "32 V operating = 81 %". PLAN.md exception 22. | Add U502 to exception 22. 40 V abs max = 65 %, so the risk is small. |
| L8 | LOW | design | no | The U465 Value field holds a description ("16-bit, 4 inputs, VSSOP-10 (DGS)"), not the part number. A BOM grouped by Value will print that text. | My netlist export. Intent U465 value. | Put ADS1115IDGSR in Value (intent change), or confirm the BOM is built on MPN. |
| L9 | LOW | design | no | R501 is a 2-pin symbol. The Kelvin taps R502.1 and R503.1 are plain BAT_BANK / VBAT_SYS, so a bus pour satisfies them anywhere. U501's reading is informational only (D-060), so the impact is reading error, not control. | Intent nets BAT_BANK (R502.1), VBAT_SYS (R503.1). R501 footprint `dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin`. | Net-tie or 4-pad symbol, or a layout-critic item. |
| L10 | LOW | design | yes (RISKS sheet 10 r2 item 1, PLAN exc. 5) | U502 SENSE -0.3 V minimum is violated in the reversed-pack and D-017 events. | pac195x.txt line 239. | Accepted as exception 5. Still open to the extent of the re-derivation that RISKS asks for. |
| L11 | LOW | design | yes (tvs_bat_smdj16a.md concern 1) | D301 VRWM is 16.0 V against 1.1 x 14.6 V = 16.06 V. | smdj_brightking.txt line 124. | Still open. Owner. |
| L12 | LOW | design | yes (pac1954.md concern 2) | PAC1954 gain error over temperature is typical only. The +/-1.0 % in the budget is ASSUMED. | pac1954.md 11.2. | Still open. Bench. |
| L13 | LOW | design | yes (RISKS line 243, M4) | There is no test point anywhere on I2C bus A. | Intent I2C_A_SDA / SCL pins. | Still open. |

## Cold-read grades
| Q | Grade | Why / what misled |
|---|---|---|
| q1 | correct | Function, inputs and outputs, partner sheets and the addresses 0x40 / 0x10 / 0x48 match the intent and sheet_assignment. |
| q2 | wrong | The path, filter corner (79.6 kHz) and ranges are right. It gives the "BAT_BANK net class" as 15 A and the worst continuous case as 480 mW / 21.9 A. The intent is 12.6 A, and calc 3 gives 21.0 A / 441 mW. Misled by note 4 (M1). |
| q3 | correct | Matches the intent PI_3V3 note, PAC p.5 / p.7, ADS p.18 and D-044. |
| q4 | wrong | Says D301 protects CHG_BUS. Intent CHG_BUS reaches the clamp only "through a pack path". Misled by note 5 (M2). The rest is correct. |
| q5 | correct | Kelvin-per-pin CHG_BUS, monitors dead without the Pi, GPIO strap. It also caught the ADDRSEL "0 ohm" inconsistency (L1). |
| unclear | unclear | 9 items. CHG_BUS source / voltage, governing current, ADCRANGE choice and D301 status are fixable on the sheet (H1). PAC leakage at VDD 0 is truly NOT ON FILE: p.5 specifies ISENSE only for VDD 2.7 to 5.5 V. R416 / R446 and the I2C pull-ups are other sheets' business, and the reader was right to defer them. |

## What I verified and found correct
- Pin numbers and names against the datasheet tables. INA237 Table 5-1 (ina237.txt 136-152). PAC195X-1 Table 3-1 p.17. PAC1954T-E/4MX is the -1 (high-side) variant: the ordering table (pac195x.txt lines 4636-4642) lists only PAC1954T-E/4MX, with no -2. ADS1115 Table 4-1 p.3. Each pin sits on its intent net (my export, Copper sch_read).
- Addresses. INA237 A1 = A0 = GND gives 1000000 = 0x40 (Table 7-2). PAC ADDRSEL GND gives 0x10 (Table 6-1). ADS ADDR GND gives 0x48 (Table 7-2). No collision with 0x6B.
- Note arithmetic. 1/(2π·20 Ω·0.1 µF) = 79.6 kHz. PAC 100 mV / 65536 = 1.53 µV = 0.31 mA; 7.64 A × 5 mohm = 38.2 mV. INA237 LSBs 5 / 1.25 µV and VBUS 3.125 mV (ina237.txt 1302-1314). ADS ±4.096 V / 32768 = 125 µV. R501 at 7.3 / 15 A = 53 / 225 mW.
- D301 data: SMDJ16A VRWM 16.0, VBR 17.8 to 19.7 V, VC 26.0 V at 115.4 A (Brightking p.2). Polarity K to BAT_BANK on pad 1.
- PAC SENSE at 32 V with VDD 0 is allowed (pac195x.txt line 279). INA237 bus voltage is allowed with the supply off (ina237.txt 609). The ALERT pins may float (INA Fig. 10-1 note 2; ADS p.29).
- Capacitor derating: 3.3 V on 16 V parts = 21 %. C501 sees only mV. All parts are rated -40 °C or below to +125 °C.
- A stuck bus A caused by a dead monitor fails safe. The Pi loses the charger as well, and the charger watchdog returns it to the 2.2 A pin ceiling (D-044 item 2).

## What I could not verify
- The footprint land patterns of U502 (VQFN-16 EP size), U465 / U501 (TSSOP-10 3 x 3 for the DGS package), and the R501 Kelvin footprint. Those belong to the 20.2 footprint audit.
- PAC1954 behaviour beyond 500 mV differential (no internal clamp data). The SENSE current with VDD at 0 V.
- Whether a sheet-17 SL_IMON fault level (3.16 V) stays inside VDD + 0.3 V when PI_3V3 sags.
- The CSS2H thermal resistance (not published).

## Checks of the checkers
- `netlist_diff.py`: seeded a swap of U502 pins 7 / 8 and of U465 pins 4 / 5 in a copy of my netlist. It reported 4 MOVED, RESULT DIFFERENT. Caught.
- `sch_style_check.py`: moved one wire end 0.3 mm off grid in a copy. It reported OFFGRID 1, FAIL. Caught. A clean re-run gives PASS, identical to the stored style.txt.
- `fields_pads_check.py`: seeded LCSC C999999 and an 0402 footprint on R502 / R503. It reported 4 MISMATCH, FAIL. Caught. My first seed only edited the `<property>` element and the checker passed it. That is correct, because it reads `<field>`, but it means a stale property would go unseen. The stored PASS reproduces.
- ERC: both tools agree, 2 errors and 2 warnings, the same as stored.

## Scores
- Electrical correctness 8/10: the netlist and pins are exact. The 500 mV differential stress on U502 is unprotected (M3).
- Protection and safety 6/10: no hardware action and fail-safe firmware fallback. D301 is misdescribed (M2). The U502 differential is exposed.
- Thermal 8/10: R501 is at under 5 % of its rating. The rise cannot be computed (no Rth).
- Manufacturability 6/10: U502 has 500 in stock (single source). The Kelvin connections are not netlist-enforced.
- Testability and bring-up 6/10: TP302 / TP501 / TP305 have expected values. There are no pads on the sense or I2C lines, and the "post" is a pad.
- Documentation and traceability 5/10: dense and well cited, but notes 4 and 5 caused two wrong cold-read answers, and the calc and intent figures disagree.
- Schedule realism 3/10: Gate 3 and the order were due 8 Dec. On 9 Dec, sheets 16, 17, 18, 01 and 02 are still undrawn.
