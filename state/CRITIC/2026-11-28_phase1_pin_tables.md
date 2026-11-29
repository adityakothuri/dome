# CRITIC report: Phase 1 pin tables, 2026-11-28

Scope: the "Pin table" section of 15 files in `state/datasheets/`, compared pin by pin against the manufacturer text in `refs/datasheets/txt/` (and `rp2350_datasheet.pdf` by page range). For each part I also checked the absolute maximum table or key electrical values against the cited page.

Result in one line: **no wrong pin number, pin name, pin function or exposed-pad net in any of the 15 files (0 CRITICAL).** 3 HIGH findings, all the same kind of mistake: a number is right but sits in the wrong min / typ / max column (LM5163 x1, TPS56837 x2). 3 LOW findings.

## How it was checked

- Pin tables: every row read against the datasheet's pin function table (number, name, type, and each quoted requirement with its page).
- Pages rendered and looked at as images: bq25756 p.59, lm5163 p.5, tps1663 p.16, tps56837 p.6, cat24c32 p.1, sht4x p.17.
- RP2350: pages 17 to 20, 346, 401, 402, 409, 413, 540, 966, 1331 to 1337, 1342 extracted with `scripts/pdf_pages.py`.
- Package drawing pages: grep for the stated drawing number, pitch and pad size on the cited page.

## Not checked

- The "Planned connection on Dome A" column is design intent, not a datasheet fact. I only compared it against the datasheet where it restates a datasheet rule.
- Sections 6 to 12 of each file (default state, I2C registers, design procedure, layout, thermal, concerns) were not reviewed, except where a pin-table row cites them.
- Land pattern and stencil dimensions were not checked beyond the headline numbers listed per part below.
- RP2350 pins 16 to 30 and 46 to 60: the pinout figure text is scrambled on the top and bottom edges, so these come from Tables 1674 to 1679 only. Pins 1 to 15 and 31 to 45 were confirmed by both figure text and tables.

## Summary per part

| # | File | Pins checked | Pins wrong | Facts checked | Facts wrong |
|---|---|---|---|---|---|
| 1 | bq25756.md | 37 (36 + pad 37) | 0 | 22 | 0 |
| 2 | lm74502.md | 8 | 0 | 30 | 0 |
| 3 | lm74910-q1.md | 25 (24 + RTN pad) | 0 | 45 | 0 |
| 4 | tps56837.md | 10 (no pad) | 0 | 40 | 2 |
| 5 | lm5163.md | 9 (8 + EP) | 0 | 30 | 1 |
| 6 | lm74700-q1.md | 14 (DDF 8 + DBV 6) | 0 | 20 | 0 |
| 7 | tps1663.md | 46 (HTSSOP 20 + pad, VQFN 24 + pad) | 0 | 30 | 0 (1 LOW wording) |
| 8 | ina228.md | 10, plus 16 of 16 address rows | 0 | 20 | 0 |
| 9 | rp2350a.md | 61 (60 + pad), 4 ADC pins, 30 GPIO function rows | 0 | 14 | 0 |
| 10 | w25q128jv.md | 8 (SOIC-8), plus SOIC-16, TFBGA and WLCSP reference lists | 0 | 8 | 0 |
| 11 | rv-3028-c7.md | 8 | 0 | 16 | 0 |
| 12 | cat24c32.md | 8 | 0 | 10 | 0 |
| 13 | sht40.md | 5 (4 + die pad) | 0 | 9 | 0 |
| 14 | tps2553.md | 13 (DBV 6, DRV 6 + pad) | 0 | 18 | 0 (1 LOW) |
| 15 | lm5123-q1.md | 21 (20 + EP) | 0 | 28 | 0 |

Pin counts are exact. "Facts" counts are approximate (to the nearest few): they are the individual numbers compared against the cited page (absolute maximum rows, recommended-condition rows, electrical rows, package numbers).

## Findings

| ID | Severity | Part | What the file says | What the datasheet says | Suggested fix |
|---|---|---|---|---|---|
| C-01 | HIGH | lm5163.md, section 5 table (line 75) and section 6 (line 123) | "EN/UVLO shutdown threshold, rising: 1.1 V" in the **Typ** column, and "shutdown threshold (1.1 V typ rising ...)" | VSD-RISING is **1.1 V MAX**; there is no typ (p.5, confirmed on the rendered page). VSD-FALLING is 0.45 V min. So the part is only guaranteed in shutdown below 0.45 V and only guaranteed out of shutdown above 1.1 V; between the two is not defined | Move 1.1 V to the Max column. Reword section 6: "guaranteed shutdown below 0.45 V; guaranteed out of shutdown above 1.1 V". Design impact is small while EN/UVLO is tied to VIN or a VIN divider, but any future logic drive of this pin must pull below 0.45 V |
| C-02 | HIGH | tps56837.md, section 5 table (line 118), also pin 4 row and the comparison tables (lines 49, 287) | "PG sink current: 10 mA" in the **Typ** column | IPGSINK is **10 mA MIN** (p.6, confirmed on the rendered page) | Move to the Min column. Harmless in practice (the real spec is stronger than the file states) but the column is wrong |
| C-03 | HIGH | tps56837.md, section 5 table (line 110) | "Low-side negative current limit: 2.5 A" in the **Typ** column | INOCL is **2.5 A MIN** (p.6, confirmed on the rendered page) | Move to the Min column |
| C-04 | LOW | tps1663.md, pin 15 FLT row | "Rated 60 V (p.7)" | p.7 gives FLT absolute maximum 67 V and recommended maximum 60 V. The 60 V figure is the recommended limit | Say "recommended max 60 V, abs max 67 V (p.7)" |
| C-05 | LOW | tps2553.md, section 5 | Current limit at RILIM 15 k: 1610 / 1700 / 1800 mA, no temperature condition | That row is specified for -40 C <= TJ <= 105 C only (p.7) | Add the condition |
| C-06 | LOW | tps2553.md, section 1 table | RILIM range "20 k to 210 k (certified range)" | Correct as the safety-certified range (p.3). The recommended operating range is 15 k to 232 k (p.4, p.5), which the pin table states. Two ranges in one file can confuse | Label the section 1 column "safety-certified RILIM range" |

## Per-part notes

1. **bq25756: clean.** All 36 pins plus pad 37 match Table 4-1 (p.3 to p.5), including the three NC pins (15, 16, 31: "leave floating, do not tie to PGND"), the two different VAC pins (32, 33), the "do not float" rules on CE, ICHG, ILIM_HIZ, ACUV, ACOV, FSW_SYNC (p.22), and the pad to PGND. Absolute maximum table (p.6) matches row for row. Checked: VREF_ACUV / ACOV, VACUV_DPM, all eight TS thresholds, REGN, DRV_SUP UV / OV, KICHG, VIH_ILIM_HIZ 3.7 V, logic levels (p.8 to p.13). Figure 7-1 component values in section 8.2 match the rendered p.59. Package: RRV0036A, 0.5 mm pitch, pad 3.7 x 4.7 max (p.79, p.80).
2. **lm74502: clean.** 8 pins match Table 5-1 (p.3). OV "connect to ground when not used" and the 3 uA EN/UVLO sink (p.12) confirmed. Absolute maximum and recommended tables (p.4) and the full electrical table (p.5, p.6) match.
3. **lm74910-q1: clean.** 24 pins match Table 5-1 (p.3, p.4). **Exposed pad: the datasheet names it RTN and says "Leave exposed pad floating. Do not connect to GND plane" (p.4); RTN to GND abs max is -65 V to +0.3 V (p.5); the package drawing says it must be soldered (p.48). The file's "isolated copper island, no net" is correct.** Unused-pin rules (UVLO to EN or VS, OV to ground p.24; SLEEP to EN, SLEEP_OV floating p.25; TMR, ILIM, ISCP p.4) confirmed. The "50 to 100 mOhm" in the CS+ pin row is correctly flagged by the file as a datasheet error (p.31 says 50 to 100 Ohm). Section 5 supply / control / current-sense tables match p.7 and p.8.
4. **tps56837: pins clean, 2 column errors (C-02, C-03).** 10 pins match Table 4-1 (p.3), no exposed pad, MODE table matches Table 6-1 (p.13). Absolute maximum and recommended tables (p.4) match.
5. **lm5163: pins clean, 1 column error (C-01).** 8 pins plus EP match Table 4-1 (p.3). EP "no internal electrical connection, solder to GND" confirmed. BST capacitor 1.5 to 2.5 nF in the absolute maximum table confirmed (p.4). RON 20 pF limit (p.25), PGOOD 14 V (p.14) confirmed.
6. **lm74700-q1: clean.** Both pin tables match (DBV p.3, DDF p.4); the two packages do have different numbering and the file has each right. Ratings (p.5) and electrical values (p.6, p.7) match.
7. **tps1663: clean.** TPS16630 HTSSOP-20 matches Table 5-1 (p.5, p.6): IN 1 to 3, N.C 4, 5, 17, P_IN 6, UVLO 7, OVP 8, GND 9, dVdT 10, ILIM 11, MODE 12, SHDN 13, IMON 14, FLT 15, PGOOD 16, OUT 18 to 20. VQFN-24 list also matches. SHDN 1000 kOhm pull-up to 2.7 V and MODE 1.2 MOhm to 3 V confirmed on the rendered block diagram (p.16), so "SHDN floats ON" is right.
8. **ina228: clean.** 10 pins match Table 5-1 (p.3). All 16 rows of Table 7-2 (p.19) match, and the hex values are right (0x40 to 0x4F). Ratings (p.3), IQ 640 / 750 uA and 1.1 mA over temperature (p.6) confirmed.
9. **rp2350a: clean.** All 60 pins plus pad match Tables 1674 to 1679 (p.1333 to p.1336) and Figure 152 (p.1331). ADC inputs are GPIO26 to GPIO29 = ADC0 to ADC3 on pins 40 to 43, and they are the non-fault-tolerant pads. The F1 to F4, F9, F11 function table matches Table 3 (p.18, p.19) for all 30 GPIOs. The file's note that pin 1 is missing from the datasheet's own IOVDD list is true: Table 1679 prints "11, 20, 30, 38, 45, 54" (p.1335), which omits 1 and wrongly includes 54 (QSPI_IOVDD). That is a datasheet error, not a file error. Flash wiring in the last column matches the W25Q128JV SOIC-8 pinout.
10. **w25q128jv: clean.** SOIC-8 pins match section 3.3 (p.6). The SOIC-16, TFBGA and WLCSP reference lists also match (p.7 to p.9).
11. **rv-3028-c7: clean.** 8 pins match the pin description (p.9) and protection diagram (p.10). "EVI should not be left floating", "VBACKUP to VSS through 10 k when unused", metal lid to VSS (p.107) confirmed.
12. **cat24c32: clean.** The file is honest that the drawing only numbers pin 1 (confirmed on rendered p.1); the derived numbering 1 A0, 2 A1, 3 A2, 4 VSS, 5 SDA, 6 SCL, 7 WP, 8 VCC follows the drawing. WP high = protected, floating = writable (p.6, p.7) confirmed. Pull-down currents are uA, not mA as the text extraction prints.
13. **sht40: clean.** 4 pins match section 5.4 and Figure 18 (rendered p.17): 1 SDA, 2 SCL, 3 VDD, 4 VSS. Die pad not connected to any pin, not to be soldered (p.16, p.17).
14. **tps2553: clean.** DBV: 1 IN, 2 GND, 3 EN, 4 FAULT, 5 ILIM, 6 OUT. DRV: 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, pad to GND (p.4). TPS2553 is the active-high part.
15. **lm5123-q1: clean.** 20 pins plus EP match Table 5-1 (p.4, p.5). EP to analog ground. Unused-pin rules and the 33 kOhm EN pull-down (p.16), 5 kOhm UVLO series (p.18), 1 kOhm SYNC series (p.22) confirmed. Absolute maximum and recommended tables match (p.6, p.7).

## Pattern worth a second pass by the authors

All three HIGH findings are single-value rows where `pdftotext` drops the column position. Rows with one number are the risk. I checked every such row in lm5163 (p.5, p.6) and tps56837 (p.5, p.6) against rendered pages, and the single-value rows in lm74502, lm74700-q1, tps1663, tps2553 and the bq25756 rows quoted above by column alignment in the text. I did not do this for every electrical row of bq25756 (p.9 to p.14), lm5123-q1 (p.9 to p.11), or the files outside this review's list.
