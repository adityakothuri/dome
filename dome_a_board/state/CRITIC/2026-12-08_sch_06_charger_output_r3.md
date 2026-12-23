NOT FIT for sign-off of sheet 06_charger_output (round 3). Findings: CRITICAL 0, HIGH 0, MEDIUM 6 (5 carried, 1 new), LOW 13 (10 carried, 3 new).

# Critic, sheet 06_charger_output, round 3 (8 Dec 2026)

Scope: `kicad/dome-a-core/06_charger_output.kicad_sch` and `out/schematic/06_charger_output.pdf` (both 2026-12-08 16:25, commit 908810a), `out/sch/06_charger_output/`. Truth: `state/intent/B01_charger.yaml`, `_shared.yaml`, `rules.yaml`, `state/intent_netlist.yaml`, `state/SPEC.md`, `state/DECISIONS.md` (D-042, D-047), `state/ARCHITECTURE_V7.md` charger init, `state/PLAN.md`, `state/calcs/`, `state/datasheets/`, `refs/datasheets/txt/` (bq25756, tca9517a, oscon_svpf_35svpf39m). Standard: mega prompt 7, 16, 18; SCHEMATIC_GUIDE 3, 4, 6; SCHEMATIC_BEST_PRACTICES A1 to C24.

No wrong net, pin or value. Every round-2 drawing finding (M6, L8, L9, L10, L11) is addressed on the sheet. Sign-off is still blocked by two guide-4 conditions. (1) One cold-read answer (q4) is wrong, and the drawing caused it: the FIRMWARE RULES box gives one bit (EN_ICHG_PIN) and leaves out two more (EN_ILIM_HIZ_PIN, DIS_CE_PIN). Each of those bits defeats a "hardware" limit drawn on this sheet. (2) ERC still has two errors and three warnings that the brief does not exempt. They clear only when sheets 07, 15 and 16 are drawn.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | What settles it |
|---|---|---|---|---|---|---|
| M1 | MEDIUM | design | yes | With JP102 out, CE is a sure high only while VBAT_SYS > 6.94 V. A dead or cut-off bank turns U101 back on at dawn. That is exactly the case the external-charger fallback exists for. | RISKS sheet 06 r2 item 1. Notes 7 and 14, and the CE box. bq25756.txt lines 896, 900 (VIH 1.3 V, VIL 0.4 V). | Owner: accept it in the fallback procedure (R-013), or change the CE pull-up source (intent change). |
| M2 | MEDIUM | design | yes | Every MPPT full sweep enters HIZ, which turns REGN off. The effect on U106, R174 / R175, the TS divider and the A-path gating is not analysed. | RISKS r2 item 2. bq25756.txt line 1478 ("disables the REGN LDO"). The firmware box says NOT ANALYSED. | EVM bench: scope REGN and the U106 A side through FORCE_SWEEP. |
| M3 | MEDIUM | design | yes | There is no test point on CHG_VABS, CHG_SCL or CHG_SDA, and none on bus A anywhere (mega prompt 16.3). | RISKS r2 item 3. Note 14 states the gap. | Owner D-entry: add the TPs, or record an exception. |
| M4 | MEDIUM | design | yes | Bus A logic levels behind U106. (a) The B-side buffered low (0.45 / 0.52 / 0.6 V) is above the U501 INA237 VIL of 0.4 V. (b) The Pi's VOL plus the 44 mV harness offset leaves 6 mV against VILC. (c) U106 joins the bus with no idle check. (d) The intent note still names INA228. | RISKS r3 item 1. I re-read tca9517a.txt lines 299 to 307 (p.7). Note 11 now states (a) to (c) as OPEN. | As logged: bench RP1 VOL and the offset; add a firmware bus-recovery rule; owner corrects the intent note. |
| M5 | MEDIUM | design | yes | R110, R111 and R117 set the charge voltage and the input limit. They are not anti-sulfur and are not on exception 21. The Yageo RT precision grade is rated -10 to +85 C only. An open R110 lets the charger trickle-charge with no voltage limit, and this case is not in the FMEA. | RISKS r3 item 2. Note 8 now says OPEN, RISKS. | Owner D-entry: anti-sulfur 0.1 % parts or an exception-21 entry; add R110-open to the FMEA. |
| M6 | MEDIUM | drawing | no | The FIRMWARE RULES box lists one of three register bits that each defeat a limit this sheet presents as hardware. It does not say "only guard" for any of them. (a) EN_ICHG_PIN = 0 removes the sheet-07 ceiling ladder. The box says "stays 1" but not that the ladder is then firmware-dependent. D-042 item 5 says it outright: "only clearing one bit defeats it". (b) EN_ILIM_HIZ_PIN = 0 removes the R117 7 A input limit and the HIZ pin function. This bit is not on the sheet. (c) DIS_CE_PIN = 1 makes U101 ignore CE, which defeats the JP102-out "charger off" fallback. This bit is not on the sheet either. It is reset only by REG_RESET, not by WATCHDOG, so a stray write lasts until the next POR. ARCHITECTURE_V7 lists both missing bits, but the sheet does not. As a result, the cold reader called the ICHG ladder "a hardware cap on charge current independent of firmware" (q4 wrong). | bq25756.txt lines 2863 to 2872 (REG0x18: EN_ICHG_PIN and EN_ILIM_HIZ_PIN, POR 1, reset by REG_RESET and WATCHDOG). Lines 2812 to 2815 (REG0x17 DIS_CE_PIN, POR 0, reset by REG_RESET only). Lines 1901, 1911 (the ILIM_HIZ function is lost when the bit is 0). ARCHITECTURE_V7.md lines 48, 51. DECISIONS.md line 394 (D-042 item 5). Cold-read q4. | Firmware box: "EN_ICHG_PIN stays 1 and EN_ILIM_HIZ_PIN stays 1 (a write of 0 removes the sheet-07 ceiling / the R117 limit; the watchdog restores both); DIS_CE_PIN stays 0 (not reset by the watchdog: a write of 1 defeats JP102 until the next POR). These rules are the only guard." Then run a fresh cold read. |
| L1 | LOW | design | yes | ERC errors and warnings beyond the expected GND item: power_pin_not_driven on PI_3V3 (#PWR627) and VBAT_SYS (#PWR629); isolated_pin_label on I2C_A_SCL, I2C_A_SDA and CHG_ICHG. Not waived. Guide 4's ERC pass condition (0 errors) is not met. | My `kicad-cli sch erc --format json --severity-all` on the root: 6 violations (3 errors, 3 warnings). Identical to the stored `out/sch/06_charger_output/erc.json`. RISKS r1 item 1. | They clear when sheets 07, 15 and 16 are drawn. Re-run ERC then. Do not add duplicate flags here. |
| L2 | LOW | design | yes | The value text disagrees with the fitted part: C135 says 10 V (the part is 50 V) and R138 says 5 % (the part is 1 %). The drawing still prints "1.8k 5%" on R138, so the cold reader flagged it again. | RISKS r1 items 2 and 3. Note 15. PDF R138 value. | Owner D-entry to align the value strings. |
| L3 | LOW | design | yes | The R113 text is stale in two places: `nx138bk.md` line 78 says 10 k, and the CHG_VABS note says 4.7 k. The part is 2.2 k (D-052). | RISKS r1 item 8. | D-entry to correct the texts. |
| L4 | LOW | design | yes | The night costs (1.09 mA polymer leakage, 19 uA with CHG_VABS high) are "likely moot, to confirm". | RISKS r2 item 6. Notes 4 and 5. | Confirm there is no back-feed from CHG_BUS / VBAT_SYS with JP103 / JP104 DNP. |
| L5 | LOW | design | yes | R102 takes 2.9 to 5.8 W at the battery OCP trip. Its short-time overload rating is not on file. | RISKS r2 item 7. Note 3. | Read the WSL pulse figure into shunt_wsl2512.md. |
| L6 | LOW | design | yes | With JP102 out, CE reaches 5.78 V at the 26 V clamp, which is 96 % of the 6 V abs max. | RISKS r2 item 4. bq25756.txt line 345 (CE abs max 6 V). | Owner: accept it, or change the ratio. |
| L7 | LOW | design | yes | Still open: no `state/datasheets/tca9517a.md` (`ls state/datasheets` shows none); `calcs/charger_bq25756.md` line 44 still says "about 14.57 V"; the R102 temperature rise and the boost ripple current are not calculated. | RISKS r1 items 4 to 7, r2 item 5. Checked today. | As logged. |
| L8 | LOW | design | yes | R105 / R106 show "10R 1%", but TNPW060310R0BEEA is a 0.1 % part. | RISKS r3 item 3. | Fold into the value-text D-entry. |
| L9 | LOW | design | yes | The low end of the worst-case absorb (14.07 V) is under SPEC's 14.2 to 14.4 V. This undercharges; it is safe. | RISKS r3 item 4. | Owner: accept it, or align SPEC. |
| L10 | LOW | design | yes | There is no polymer lifetime calc for the 35SVPF39M (mega prompt 16.1). | RISKS r3 item 5. | Add it with the ripple calc. |
| L11 | LOW | drawing | no | Note 11 puts two different margins in one sentence: "NOT by U501 INA237 (VIL 0.4 V max) ... Pi VOL 0.4 V max + 44 mV offset leaves 6 mV". The cold reader merged them into "the B-side VIL margin for U501 (6 mV)". The 6 mV is the Pi's VOL against U106's VILC. It is not U501's margin. | Cold-read unclear #10. Note 11 text on the PDF. tca9517a.txt lines 299 to 307. | Split the sentence: (a) U501 may misread U106's 0.45 to 0.6 V low; (b) the Pi's low reaches U106 with 6 mV to spare against VILC 0.45 V. |
| L12 | LOW | drawing | no | Note 4's arithmetic slips: "3.4 uF x 4 = 13.5 uF". 3.8 x 0.9 = 3.42 uF, and x 4 = 13.7 uF. The sum (113 uF) is right only because 99.8 + 13.7 = 113.5. | Note 4 on the PDF. cl31b106kbhnnne.md line 53 (3.8 uF at 14.6 V). oscon text lines 22 to 27 (+/-20 % tolerance, +/-20 % endurance). bq25756.txt line 396 (COUT 80 uF minimum after derating). | Write "3.42 uF x 4 = 13.7 uF". |
| L13 | LOW | drawing | no | The cold reader could not tell where CHG_CE_N goes. It is a local net (JP102 to R122) and is listed in note 15, but the CE box does not say so. | Cold-read unclear #2. | One clause in the CE box: "CHG_CE_N is local: JP102 to R122 only." |

## Cold-read grades

| Q | Grade | Why / what misled the reader |
|---|---|---|
| q1 what and I/O | correct | Unit C pins, the IN / OUT labels, the rails, the chemistry, the NC and unused open-drain pins all match the intent and SPEC. |
| q2 power path | correct | The capacitor list, 113 uF, R102 at 7.64 A (38 mV, 0.29 W), the Kelvin filter to pins 14 / 13, hold 13.48 V and absorb 14.21 V (bands 13.35 to 13.61 and 14.07 to 14.35 V), ILIM 6.71 / 6.99 / 7.27 A, the ceiling 2.12 to 2.30 A up to 7.64 A, and 250 kHz all match the sheet, the intent and my recompute. |
| q3 no firmware | correct | U106 off, Q105 off (hold), CE 0.07 V with JP102 fitted, autonomous charging when VAC is in the window, ILIM 7 A, pin ceiling, TS mid-band, MPPT off (EN_MPPT POR 0, bq25756.txt line 2968), VFB_REG at 0x10, night behaviour, and the JP102-out band 6.94 / 1.83 V all match. |
| q4 protections | wrong | One item is wrong: "CHG_ICHG to the sheet 07 hardware ceiling ladder: hardware cap on charge current independent of firmware." Firmware can disable the ladder with one bit (EN_ICHG_PIN = 0; bq25756.txt line 2863; D-042 item 5). The R117 item ("hardware input-current limit") has the same unstated dependency on EN_ILIM_HIZ_PIN. The cause is on the drawing (M6): the firmware box lists "EN_ICHG_PIN stays 1" without saying it is the only guard, and it omits EN_ILIM_HIZ_PIN and DIS_CE_PIN. All other items are correct, including "the VFB_REG firmware rule is the only guard", which the round-3 box fixed. |
| q5 unusual | correct | The switched FB leg with Q105 to GND and fail-safe hold, the pin-strapped limits and the fixed TS, the buffer on CHG_REGN with its EN_HIZ hazard, the JP102 link and its dead-bank hole, and the reversed flow are all right. The round-2 error (VFB_REG) is gone. |
| unclear list | unclear | Two of the 12 come from the drawing: #2 (CHG_CE_N, L13) and #10 (the note 11 conflation, L11). #3 and #4 are the carried value-text item L2, which the drawing prints. #5 to #9 and #11 are open items that the sheet honestly marks (M2, L5, L7, F-36, L4). #1 and #12 belong to other sheets. |

## What I verified and found correct
- My netlist export plus `netlist_diff.py --refs 06_charger_output --allow-unchecked-pads`: 40 parts, 118 pins, 0 differences, IDENTICAL. `fields_pads_check.py` on my export: PASS. `sch_style_check.py`: PASS, 0 findings. All three match the stored outputs.
- ERC re-run: 6 violations, identical item for item to the stored `erc.json`.
- BQ25756 register PORs that the q3 / no-firmware story depends on: EN_ICHG_PIN 1 and EN_ILIM_HIZ_PIN 1 (reset by WATCHDOG), EN_MPPT 0, EN_HIZ 0 (reset by WATCHDOG), EN_CHG 1 (reset by WATCHDOG, with EN_CHG_BIT_RESET_BEHAVIOR 1). bq25756.txt lines 2817 to 2872 and 2968. Address 0x6B (line 2295), distinct from U501 0x40, U465 0x48 and U502 0x10 (`_shared.yaml` line 24).
- SCL / SDA / TS / CE abs max is 6 V (line 345), and the 10 k pull-ups go to REGN (5 V): TI asks for this (p.3). REGN current limit is 70 mA (line 775).
- TCA9517A A-side VOL is 0.2 V max at 6 mA, and the B side is 0.45 / 0.52 / 0.6 V (tca9517a.txt lines 299 to 307), as note 11 says.
- Note 5 (rewritten): hold 13.476 V; absorb with (R111 + RFBG) || R112 = 30.18 k gives 14.207 V. The worst case with 0x1D is 1.562 x 1.007 x (1 + 249.249 / 30.109) = 14.594 V, and with 0x1F it is 14.632 V. Both match the note.
- Note 4: the polymer tolerance (+/-20 %) and the endurance change (+/-20 %) are on the Panasonic sheet. The ceramic 3.8 uF at 14.6 V is in cl31b106kbhnnne.md line 53. COUT 80 uF minimum is at bq25756.txt line 396.
- Notes 7 and 14 now use the same CE formula: 0.219 x 7.65 - 0 to 0.22 = 1.45 to 1.67 V.
- On the drawing: the Q105 pins (1 G, 2 S to GND, 3 D to CHG_FB_SW), the R113 pull-down, R111 to CHG_FBG, SRP on the converter side and SRN on the battery side, the U106 pins 1 to 8, EN tied to PI_3V3, and the NC flags with their note.

## What I could not verify
- Whether the BQ25756 stretches SCL (M4a); no statement in bq25756.txt.
- The RP1 VOL at 1.83 mA, the real harness ground offset, and the REGN behaviour during a sweep.
- Whether the "40 s watchdog" restores EN_HIZ in 40 s. The datasheet gives tLP_WDT only for the 160 s setting (100 to 160 s, line 940) with EN_HIZ = 1. The scaling at the 40 s setting is not stated in the lines I read.
- The pad order of the four polymers (netlist_diff reports UNCHECKED; the 20.2 footprint audit owns it).
- Whether Viking ARG05 is anti-sulfur (no datasheet on file).
- Outside sources: none were needed. Every limit above is from the TI, Panasonic and Samsung text on file.

## Checks of the checkers
- On copies of my export, five seeds, each run through both `netlist_diff.py` and `fields_pads_check.py`:
  - (a) R110 value 0.1 % changed to 1 %: diff CAUGHT (VALUE 1); fields_pads MISSED (does not compare values).
  - (b) U101 pins 13 / 14 swapped: both CAUGHT.
  - (c) R111 pins swapped: both CAUGHT.
  - (d) R117 LCSC changed: diff MISSED (known: no LCSC compare); fields_pads CAUGHT.
  - (e) U106 pins 4 (GND) / 5 (EN) swapped: both CAUGHT.
  - Every seed is caught by at least one of the two scripts. Neither covers both values and LCSC on its own.
- `sch_style_check.py` on a copy of the sheet with one wire end moved 0.3 mm: CAUGHT (OFFGRID 1, FAIL).
- Not covered by any checker: whether the firmware box lists every register bit that defeats a pin-strapped limit (M6), tolerance codes against the value text (L2, L8), and logic-level compatibility across a buffer (M4). All of these are review-only.
- The scratch files under `out/tmp/critic/` are deleted. The Copper render cache `kicad/dome-a-core/copper-out/render/dome-a-core-06_charger_output.png` was overwritten by my crop renders.

## Scores (out of 10)
- Electrical correctness: 8. Every pin, net and value is right. Bus A levels behind U106 are open (M4).
- Protection and safety: 6. Three "hardware" limits each fall to one register bit, and the sheet names only one of them (M6). The JP102-out hole, the CE abs-max margin and the R110-open case are still open.
- Thermal: 6. U101 junction is given. R102 rise, ripple heating and polymer life are not calculated.
- Manufacturability: 7. All parts carry LCSC and MPN, and the footprints match. Value text disagrees with the part on four parts. Three precision resistors are outside 16.1.
- Testability and bring-up: 5. Expected TP values are stated. No TP on CHG_VABS or on either I2C segment.
- Documentation and traceability: 7. The round-2 fixes landed and the numbers agree. Two notes still mislead a reader (M6, L11), and there is one arithmetic slip (L12).
- Schedule realism: 2. Mega prompt 15 puts Gate 3 and the order on 8 Dec (today). Capture is at sheet 6 of 18, in its third critic round.
