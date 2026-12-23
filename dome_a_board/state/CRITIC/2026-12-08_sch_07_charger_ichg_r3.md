NOT FIT for sign-off of sheet 07 (GUIDE 4 / mega prompt 18.4): 0 CRITICAL, 0 HIGH, 6 MEDIUM, 8 LOW (new: 1 MEDIUM, 2 LOW; carried: 5 MEDIUM, 6 LOW). Every pin is on its intent net, and every round-2 drawing finding (M1, M2, M3, L1, L2) is fixed on the sheet and in BRINGUP. One cold-read answer is wrong (q5 item 1). The cause is one caption, and fixing it is the only drawing change that blocks sign-off.

# Critic, sheet 07_charger_ichg, round 3 (2026-12-08)

Inputs: `out/schematic/07_charger_ichg.pdf` and `kicad/dome-a-core/07_charger_ichg.kicad_sch` (both 20:28, commit d64155a, clean in git); `out/sch/07_charger_ichg/*`; `state/intent_netlist.yaml`; `state/schematic/sheet_assignment.yaml`; `out/BRINGUP.md` lines 36 to 68; `state/RISKS.md` lines 259 to 287; `state/PLAN.md` line 56; DECISIONS (searched for D-084 and later, and for rulings on R-030 to R-034: none found); `refs/datasheets/txt/bq25756.txt`, `nx138bk.txt`, `tlv7022.txt`, `yageo_af_antisulfur.txt`; `state/datasheets/tlv7022.md`; SCHEMATIC_GUIDE 3, SCHEMATIC_BEST_PRACTICES A to C; the cold-reader answers.

Expected interim ERC item: power_pin_not_driven on GND (#PWR101, sheet 04, confirmed `power:GND`). I counted it as expected.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| M1 | MEDIUM | drawing | no | The A-PAIR LEG caption does not say that Q112 / Q113 are single FETs. The cold reader concluded the whole four-FET A chain is there "for single-fault tolerance: one shorted FET must not raise the charge ceiling". That is false for Q112 / Q113. | Cold read q5 item 1. The caption reads "R179 1.82 k + Q112 (A1_CHG_EN) + Q113 (A2_CHG_EN) + Q114 / Q117 (ICHG_A_EN, Pi GPIO22). All on (D-065)". The dock captions say "in series, both on P1_CHG_EN", so the reader carried the doubling over to the A chain. The single-FET fact sits only in the middle of note 5 and in note 7. A shorted Q112, with A1 out of its window, A2 in its window and ICHG_A_EN high, moves the ceiling from 2.30 A to 6.17 A, all into pack A2 (note 7, R-032). Mega prompt 18.4: a wrong cold-read answer is a readability defect. | Add one line to the A-PAIR caption: "Q112 / Q113 single, not doubled: one short drops that pack's window from the AND (note 7, R-032). Only Q114 / Q117 are a pair." Then run a new cold read. |
| M2 | MEDIUM | design | yes | The no-firmware ceiling is not proven hot. During boot the gate sits at 0.25 V against VGS(th) min 0.33 V at 85 C. VGS(th) is specified at 250 uA, and the subthreshold extrapolation gives 3.4 to 4.1 A. (R-030) | RISKS R-030; note 6. My web search (RP1 / Pi 5 GPIO reset pull) found no per-pin default, so this is unchanged from round 2. | Same as before: bench an NX138BK pair at 85 C / VGS 0.25 V / VDS 1.4 V, lower the pull-downs (D-entry), or read GPIO17 / 22 / 27 with `pinctrl` on a Pi 5 at reset. |
| M3 | MEDIUM | design | yes | One open pull-down plus the assumed boot pull-up gives 6.17 A or 7.64 A with no firmware. PLAN exception 11, which is ACCEPTED, still says no single failed part can raise the ceiling above 2.33 A. (R-031) | PLAN line 56 is unchanged; note 7 "NOT IN THE SCAN". No owner ruling in DECISIONS. | Owner ruling. Correct the exception 11 wording. |
| M4 | MEDIUM | design | yes | Q112 / Q113 are single FETs with no pad on CHG_ICHG_A2 / A3. Detection now relies on the new A-ENABLE DRIVE, which has not been tried on a board. (R-032) | RISKS R-032; BRINGUP lines 57, 58, 61. | Owner: accept, double them, or add pads (D-entry). Bench-confirm the drive on board 1. |
| M5 | MEDIUM | design | yes | R181 / R114 / R179 are RT0603 parts. They are not anti-sulfur, and their precision rating covers only -10 to +85 C. (R-033) | Note 9; RISKS R-033. | Owner D-entry (the TNPW 0.1 % route), or an exception that names the three parts. |
| M6 | MEDIUM | design | yes | `netlist_diff.py` does not compare LCSC / MPN / footprint. Only the per-sheet `fields_pads_check.py` covers them. | Carried from sheet 03 H4 / M2 (RISKS round 3 "Carried" line). | Tool owner: fold the field check into netlist_diff.py. |
| L1 | LOW | drawing | no | The test-point labels do not give the expected value, and TP118 does not carry its warning at the symbol. Every value and the "unpowered only" rule are in note 10, about 300 mm away from the pads. | TP labels read "ICHG pin 9", "CHG_ICHG_N", "dock 1 pair mid", "dock 2 pair mid", "A pair mid", "ICHG_A_EN". SCHEMATIC_BEST_PRACTICES B14: "each with a label saying what it reads and its expected value". TP118 is the one pad where a slip to GND removes the hardware limit (bq25756 p.7 note 2; ICHG_REG POR 20 A). | TP118: "pin 9, UNPOWERED ohms only, 22.61 k". TP108: "15.8 k / 1.40 V". TP119 / TP120 / TP121: "open to GND, lines low". TP117: "2.70 k". Put the same warning on TP118's silkscreen at layout. |
| L2 | LOW | drawing | no | The notes grew to 2,076 words in 18 text items, up from 2,045. Note 10 is now a full bring-up procedure that repeats BRINGUP lines 50 to 63, so two copies can drift apart. Note 5 gives the drain-gate-short value as 22.37 k; the drawn values give 22.36 k. | My count of the `(text ...)` items. 6.81 + 15.8 x 1000 / 1015.8 = 22.364 k (the 2.33 A result is unaffected). Round 2 L3 asked for derivations to move to the calc / BRINGUP files; this round replaced only the process references. | Keep in note 10 the TP118 warning, the all-lines-low readings and a pointer to BRINGUP. Move the A-ENABLE DRIVE method and the per-FET rows to BRINGUP only. Change 22.37 to 22.36. |
| L3 | LOW | design | yes | DECISIONS contradicts itself on EN_ICHG_PIN: D-044 item 3 and D-047 item 3 disagree. (R-034) | Note 6 states it; no ruling found. | Owner D-entry striking the D-044 clause. |
| L4 | LOW | design | yes | There is no GND test pad on this sheet. All of its bring-up checks are resistances to GND, and the probe ground is TP110 on sheet 05. | RISKS round 3 L4; note 10 "Ground: TP110 (sheet 05)". | Owner / D-entry: a GND pad in B01, or a placement rule. |
| L5 | LOW | design | yes | ERC: isolated_pin_label on A1_CHG_EN / A2_CHG_EN. This is interim: their partners are on the undrawn sheets 08 / 09. It is not on the expected list. | kicad-cli ERC re-run: 3 errors / 4 warnings, identical to the stored `erc.json`. The other items belong to sheets 04 (GND, expected) and 06 (PI_3V3, VBAT_SYS, I2C_A_*, logged under sheet 06). | Re-check when 08 / 09 are drawn. Not waived. |
| L6 | LOW | design | yes | KICHG is specified only at 10 k / 5 k / 3.33 k. The 22.61 k default lies outside that range. | bq25756 p.8; D-077 item 3. | Bench item. |
| L7 | LOW | design | yes | The PLAN exception 11 text is stale: "232 % of 3.3 A (579 % of its standard rate)". The sheet says 116 % of 6.6 A (D-082). | PLAN line 56, read today. | Owner: align it together with M3. |
| L8 | LOW | design | yes | Six bare test pads (TP108, TP117 to TP121) are in_bom yes with no LCSC / MPN. | My netlist field dump: LCSC / MPN None on all six. This is the board-wide item sheet 03 r4 M4. | Owner D-entry: exclude bare pads from the BOM. |

## Cold-read grades

| Q | Grade | Why / what on the drawing misled |
|---|---|---|
| q1 | correct | Function, equation, KICHG 48 / 50 / 52, all six global labels with their shapes and sources, the pull-downs and their sheets, and the test points all match intent and `_shared.yaml`. |
| q2 | correct | The ladder order, values and gate wiring match my netlist export pin for pin. The ceilings 2.12 / 2.21 / 2.30, 5.68 / 5.92 / 6.17 and 7.04 / 7.34 / 7.64 A match my recompute, as do 0.29 mA, 0.59 mW and 5.2 V. |
| q3 | correct | CE / JP102, ICHG_REG POR 20 A, 0.25 V vs 0.33 V, R-030, EN_ICHG_PIN and its reset to 1 by REG_RESET / WATCHDOG (bq25756.txt line 1587; register reset, p.44) all match the sheet and the datasheet. |
| q4 | correct | All ten items are true as stated. Item 3's 22.37 k inherits note 5's rounding (L2), and the 2.33 A result is right. Item 5 is true for a healthy chain; the shorted-Q112 exception is in note 7. |
| q5 | wrong | Item 1 says the four-FET A chain exists "for single-fault tolerance: one shorted FET must not raise the charge ceiling". Q112 / Q113 are single, and one short raises the ceiling to 6.17 A in the A1-out / A2-in / Pi-high state (note 7). The reader was misled by the A-PAIR caption, which lists the chain without saying which FETs are doubled while the dock captions say "in series" (M1). Items 2 and 3 and the closing paragraph are correct. |
| unclear 1 (U101 on sheet 06, R181 at pin) | acceptable | Off-sheet by design. The CHG_ICHG label shows inter-sheet reference "6". R181 placement is a layout item (note 9). |
| unclear 2 (R429 / R459 on 13 / 14) | acceptable | Named in notes 4 and 10; presence check in BRINGUP line 65 onward. |
| unclear 3 (Pi reset pulls) | carried design | M2 (R-030). |
| unclear 4 (subthreshold at 85 C) | carried design | M2. |
| unclear 5 (hot IGSS) | acceptable | Data gap; fail-safe direction stated in note 5. |
| unclear 6 (firmware split, D-044 / R-034) | carried design | L3, M3. |
| unclear 7 (KICHG at 22.61 k) | carried design | L6. |
| unclear 8 (A1 / A2 comparators on 08 / 09) | acceptable | Off-sheet; note 4 gives polarity, window 0.9 to 44.6 C, and the REGN dependence. |
| unclear 9 (R-031 to R-033, R-020) | carried design | M3, M4, M5; R-020 bench. |
| unclear 10 (TP110 on sheet 05) | carried design | L4. |

## What I verified and found correct
- Netlist: fresh `kicad-cli sch export netlist`. `netlist_diff.py --refs 07_charger_ichg`: 25 parts, 52 pins, IDENTICAL. My own script (intent_netlist.yaml vs net.xml, independent of netlist_diff) found 52 / 52 pins on their intent nets, 0 mismatches. That covers all 8 FETs with pin names G_1 / S_2 / D_3 and gate nets G1 to G5.
- NX138BK pinout 1 G, 2 S, 3 D (`nx138bk.txt` Table 2, line 54).
- Value, LCSC, MPN and DNP of all 25 refs equal the intent (field dump). R137 / C134 are DNP and drawn crossed.
- BQ25756: ICHG pull-down to PGND, eq. 4, precharge 20 %, termination 10 %, "lower of pin and register", eq. 5, short-to-PGND behaviour, and EN_ICHG_PIN (`bq25756.txt` lines 1562 to 1590). HIZ disables the REGN LDO (line 1477 to 1478), which supports note 4's "REGN off in HIZ". The termination register is "the lower of ITERM and" the pin value (line 2702), so the 10 % figure is a maximum, as the sheet says.
- Arithmetic recomputed: 22.61 k gives 2.12 / 2.30 A; 8.442 k gives 5.68 / 6.17 A; 6.81 k gives 7.04 / 7.64 A; percentages 67 / 116 / 179 / 222 %; 93.6 uA x 2.7 k = 0.253 V; TP108 1.398 V; 15.8 || 1.82 = 1.632 k; C134-short cases 1.67 k and 8.43 k. Only 22.37 k is off by rounding (L2).
- Round-2 fixes are present: the note 10 Q114 statement and a new Q114 row (BRINGUP line 59); TP118 unpowered-only (note 10, BRINGUP line 63); note 7's shorted-Q112 consequence; note 6's EN_ICHG_PIN clause; note 4's window; process references replaced by R-0xx IDs.
- The new A-ENABLE DRIVE is electrically sound as written. TLV7022 output abs max is 7 V independent of VCC (`tlv7022.md` line 45). With the back-fed CHG_REGN at about 1.2 V (below the 1.6 V supply minimum), the TLV702x POR holds the outputs high-impedance (`tlv7022.txt` line 1075). So the drive works with or without the NTC substitutes, and the "within 0.1 V at 1 mA limit" rule catches any sink.
- Yageo AF is the anti-sulfur series (`yageo_af_antisulfur.txt` line 2).
- Readability by render at 2400 px: left-to-right ladder, GND down on every leg, the dock twins identical, junction dots at every T, no crossings, input-shaped enable labels, and the CHG_ICHG inter-sheet reference shown. Stored `style.txt` is PASS (0 findings).

## What I could not verify
- Pi 5 GPIO17 / 22 / 27 reset pull states. Web search found nothing per-pin ([Zephyr RP1 pinctrl](https://docs.zephyrproject.org/latest/build/dts/api/bindings/pinctrl/raspberrypi,rp1-pinctrl.html), [QNX gpio-rp1](https://www.qnx.com/developers/docs/BSP8.0/com.qnx.doc.bsp_raspberrypi.bcm2712.rpi5_8.0/topic/gpio-rp1.html)).
- The real CHG_REGN level under the A-ENABLE DRIVE. It depends on U101 REGN and TCA9517A internal loads on an unpowered net, which are not on file. The drive's self-check covers this, but it has not been tried on a board.
- NX138BK subthreshold current and IGSS at 85 C; KICHG at 22.61 k; layout (R181 at pin 9, TP118 surroundings); live JLC stock.

## Checks of the checkers
- Seed (Q117 pins 1 and 2 swapped in a copy of the fresh net.xml): netlist_diff reports DIFFERENT, 8 differences (MISSING 3, EXTRA 3, PAD 2), and names both pads. Caught.
- Re-runs match the stored outputs: kicad-cli ERC 7 violations, the same items as `out/sch/07_charger_ichg/erc.json`; netlist_diff IDENTICAL as stored; `net.xml` content the same as the stored copy.
- Round 2 seeds (gate-net swap, value change, LCSC change, off-grid label, long wire) were not repeated. The LCSC blind spot of netlist_diff is still open (M6).

## Scores
- Electrical correctness 8/10: every pin, value and part matches intent; the hot no-firmware ceiling is still unproven (M2).
- Protection and safety 6/10: R181 floor and the Pi pairs are sound; Q112 / Q113 single (M4), open pull-down exposure (M3), hung-Pi 5 s window unbenched.
- Thermal 9/10: microwatt parts; only FET leakage is temperature-sensitive.
- Manufacturability 7/10: RT parts not anti-sulfur, -10 C precision floor (M5); six empty BOM lines (L8).
- Testability and bring-up 6/10: every FET now has a check, and the A drive is sound on paper, but untried; no GND pad here (L4); TP labels lack values (L1).
- Documentation and traceability 7/10: numbers cited and correct; one wrong cold-read answer from one caption (M1); notes too long and duplicated with BRINGUP (L2); PLAN exception 11 still stale (L7).
- Schedule realism 3/10: mega prompt 15 puts Gate 3 and the order on Dec 8 (today); capture is at sheet 7 of 18.

Sources (outside the project): [SCHEMATIC_BEST_PRACTICES sources S1 / S2 as cited in B14](https://resources.altium.com/p/schematic-review-checklist); [EMA, rules to make schematics clear](https://www.ema-eda.com/ema-resources/blog/rules-to-make-schematics-clear-and-easy-to-understand/); [Annotations and notes](https://caul-cbua.pressbooks.pub/lined/?p=470).
