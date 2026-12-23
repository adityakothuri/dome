# Round 1 merge: findings grouped by root cause (18 Dec 2026, 04:05 CST)

Source: 12 reviewer reports in `audit/reviews/`, 166 findings (`audit/merged/findings_raw.json`, `audit/tools/merge.py`).

Merge rule (audit prompt section 8):
- A finding seen in 2 or more runs is kept.
- A finding seen in one run is re-checked against its evidence before it is kept.

Column legend:
- "Runs" lists every reviewer that reported the root cause.
- "Check" says how the merge verified it.
- "Owner" quotes a recorded owner acceptance. The severity is NOT lowered for it (audit DECISIONS_LOG A-08).

## BLOCKER candidates

| RC | Root cause | Runs (IDs) | Merged severity | Check | Owner |
|---|---|---|---|---|---|
| PV-001 | Short from PV_POS or CHG_VIN to GND is fed by the string (Isc about 6 A, under F201's 10 A). Nothing opens the loop. The return current runs in Q201's body diode, about 4.8 to 6.6 W (destroyed), and the failed part (polymer, MLCC, TVS) is fed all day in a sealed box beside LiFePO4 packs. | B1r1-002 (BLOCKER), B1r2-002 (MAJOR) | BLOCKER (higher of the two; "unsafe" per the prompt's definition) | 2 runs agree on the mechanism; the OS-CON maker's short-circuit warning is quoted by both | RISKS R-021 HIGH, OPEN (not accepted) |
| BAT-001 | Reversed pack or wing: the port TVS (SMDJ16A) forward-clamps the pack node to -2 to -3.5 V. The LM74800 OUT pin (U304, U324, U407, U437 pin 9) sits on that node, abs min -0.3 V. With the path enabled, VS and C are also exceeded. Expected result: a dead charge controller, so that pack never charges again. | B3r1-001 (BLOCKER), B3r2-002 (MAJOR) | BLOCKER (the prompt's premise: a user WILL plug a pack in wrong) | 2 runs; netlist U304.9 to PK_A1 confirmed in audit/blocks/B3 | Designer: PLAN exception 5, D-085.5 (harness polarity check only). Not an owner ruling |
| SL-001 | Starlink Mini rated 12 to 48 V (official spec sheet, audit/datasheets). Fed straight from VBAT_SYS (boost removed, D-022). There is no hardware UV cut (U1201 VS(UV) 2.0 to 2.75 V), and no software rule accounts for the 59 to 139 mohm path drop. The dish connector falls under 12.0 V at a bank of 12.13 to 12.70 V, and the dish keeps running to the Pi halt (11.0 V) and the Pi buck stop (9.36 to 10.83 V). | B5-001 | BLOCKER (the prompt's own Block 5 rule: "BLOCKER unless a boost converter handles it") | Single run. Calc checked: the starlink_direct.md line 86 designer statement "below 12.0 V ... not on file" agrees. The fix needs no copper (firmware rule + bench) | D-022 (owner removed the boost) |

## MAJOR

| RC | Root cause | Runs (IDs) | Check | Owner |
|---|---|---|---|---|
| PV-002 | PV TVS clamp 87.1 V at its rated pulse = 102.5 % of U101 VAC / ACP / ACN / SW abs max 85 V. The pair holds 85 V only up to about 98 A at 25 C, less when hot. No design surge is defined. | B1r1-001, B1r2-001, B2r1 (minor), B2r2-007 (minor) | 4 runs | D-084c re-accepted by Adi 10 Dec ("surge margin is fine as is") |
| CHG-001 | The ICHG pin ceiling is one total (7.04 to 7.64 A with a dock line high, 6.17 A into one A pack with the A-pair leg), not per pack. Packs are limited only by the Pi loop + a Pi watchdog that has not been benched. | B2r1-001, B2r2-001, B3r2-003 | 3 runs | D-083.2 (owner: Pi watchdog only, no board change) |
| CHG-002 | No RC filter on the ICHG pin (pin resistance 6.8 to 22.6 k); TI E2E 1451199 recommends one above 5 k, and the EVM fits it at the pin. R137 / C134 (DNP) sit behind R181, so even fitted they do not filter the pin. | B2r1-002 | Single run; TI quote verified (refs/web/ti_e2e/1451199.txt line 114) | none |
| CHG-003 | Charger stage thermal: Q101 1.5 to 2.2 W, Tj 118 to 156 C at 45 C ambient on the datasheet RthJA; no thermal vias in the Q101 to Q104 drain tabs; board-level 11.8 W noon worst case in a sealed box (27 to 45 K over box air) | B2r1-003, L1-013, L1-003 | 2 reviewers | none |
| CHG-004 | A shorted Q101 (or a stuck HIDRV1) puts up to Isc into the lowest packs, then 52 V onto the 35 V output polymers; nothing can cut the string | B2r2-003, B2r1-011 (minor), B1r1-010 (minor) | 3 runs | PLAN exception 20 / D-084c (owner) |
| I2C-001 | U106 TCA9517A: VCCA = CHG_REGN, which goes off at night, in HIZ and at each MPPT full sweep. The A side connects and disconnects with no bus-idle guarantee; there is no bus-recovery rule in the Pi software; the behaviour with VCCA collapsing and VCCB up is unspecified. Bus A carries INA237 / PAC1954 / ADS1115. | B2r2-002, B7-002, B2r1-005 (minor) | 3 runs | none |
| I2C-002 | Bus-A low levels: INA237 VIL 0.4 V max (ina237 txt line 310, verified); a Pi low plus a 39 mV ground offset reaches 0.439 V; the U106 B-side buffered low is 0.45 to 0.60 V, so the INA237 never sees a low driven by the charger | B7-003, B2r2-004 (minor) | 2 runs; VIL verified | none |
| BAT-002 | Ideal-diode ORed discharge: the fullest pack carries the load alone. A-pack LF-H "7 A protection" (record, no datasheet) is exceeded at 8.27 A dish load / 12.6 A design. No per-pack discharge current or pack-node voltage is measured (all four U502 VBUS read CHG_BUS). A blown pack fuse, open PCM or shorted Dd FET is invisible. One dock carrying the full 12.59 A puts J401 at 101 % and F401 in its may-open band. | B3r1-002, B3r2-004, B3r2-005, B3r2-006, B5-006, L2-001, B3r1-005 (minor) | 6 runs | D-083.1 (owner accepted J401 at 101 %); "A-pack 7 A record" still open for the owner (D-083) |
| BAT-003 | Dock spring contacts on A's outer wall are live whenever P*_CHG_EN is high, with no wing-presence interlock; a short gives a repetitive cap-dump (about 200 A, 5 us) that puts the PAC1954 sense pair over 500 mV; a swapped NTC harness gates the dock on the other wing's temperature | B3r2-001, L2-003, B3r1-009 (minor), B2r2-012 (minor) | 4 runs | D-089g "accepted risk" (agent under D-084, not asked) |
| PI-001 | Pi 5 V hardware low-voltage cut stops at 9.36 to 10.83 V (EN-pin currents typ only, +/-50 % assumed); the wing PCM cuts at 8.88 to 9.52 V per pack (2.3 +/- 0.08 V per cell), so the PCM can trip first and the Pi loses power uncleanly; one cell 50 mV low makes it trip at 9.67 V | B4-001 | Single run; PCM figure is cited to batteryspace_pcm_5175.pdf p.1 | none |
| PI-002 | Voltage at the Pi header 4.880 to 4.896 V worst at 5 A (< 5.0 V, MEC-001c); no-load max 5.245 V (> PWR-007 5.202 V); 18 to 35 mV static margin to the Pi's low-voltage band; FB senses before the ideal diode and the link | B4-002, B4-007 (minor) | Single reviewer; the designer's own pi_rail.md gives 4.880 V | D-038 / RISKS: no owner ruling on MEC-001c |
| PI-003 | No overvoltage cut on +5V_PI: one open FB top resistor (3 joints in series, two 0402) or a shorted high-side FET puts the bank (up to 14.6 V, 26 V clamp) on the Pi, the NVMe and U1401 (7 V abs max) | B4-003 | Single run; matches RISKS HIGH item 18 | D-084e (owner: "no fallback and no OV cut, ACCEPTED") |
| PI-004 | The Pi-end 2x20 housing has no key and no latch (clip "not yet in the enclosure BOM"); rotated or shifted = 5 V on GND / GPIO, up to 9.8 A with no fuse | B4-004, L2-004 | 2 runs | D-084f said "keyed housing (polarising plug / clipped pin)": HARNESS.md still says unkeyed = not implemented |
| SL-002 | U1201 exposed-pad thermal holes reach VBAT_SYS copper on F.Cu only; the datasheet 34.8 K/W assumes vias into an inner plane; Tj 144 to 159 C at 6.7 A in 70 C air (TSD minimum 150 C) | B5-002, L1-015 | 2 runs + merge check (audit/tools/verify_single_output.txt) | none |
| SL-003 | Dish-switch fault coordination: between about 10 A and the OCT trip (9.1 to 20 A), only the I2t curve acts (1.5 to 7.5 s), so a resistive dish-lead fault can blow an internal 10 A A-pack fuse first; the designer's protection_coordination.md lists 8 FAIL rows | B5-003 | Single run; designer's own FAIL rows | none |
| SL-004 | D1201 SS54: datasheet max IR (1 mA at 25 C, 50 mA at 100 C, 40 V) gives thermal runaway at 70 to 85 C local; it sits on SL_VIN copper heated by U1201; a short kills the dish path | B5-004 | Single run; SS54 IR figures verified (ss54_mdd txt lines 75 to 77) | D-085.6: kept SS54, bench item |
| SL-005 | The halt sequence in the software contract (ARCHITECTURE_V7) does not drop SL_SW_EN or AM_EN; POWER_OFF_ON_HALT defaults to 0 on Pi 5; the dish can run on after the 11.0 V halt until the Pi buck stops | B5-005 | Single run; halt text verified (ARCHITECTURE_V7 "Before a halt: ICHG_REG = 2.80 A, dock lines low, ICHG_A_EN low, then WATCHDOG = 00b") | none |
| USB-001 | USB ESD D1401 not flow-through: the D- clamp hangs on a 16.9 mm dead-end branch off the Pi-side connector, 31 mm of copper from the bulkhead pad; D+ on a 2.8 mm branch | B7-001 | Single run, computed from the .kicad_pcb (reviewer script calcs_B7.py C75 / C76) | none |
| LAY-001 | Pack-node copper necks between each fuse and its LM74800 FET sources: effective 0.37 to 0.56 mm F.Cu at 12.6 A, 0.8 to 1.15 W and at least 8.5 to 20.7 K local rise beside the fuse holders; D-102e accepted them on "about 0.1 W and a few kelvin" | L1-001, L1-009 (minor) | Single reviewer, solver script | D-102e (agent's acceptance under D-084) |
| LAY-002 | Charger gate drive: U101 18.5 to 21.1 mm from each FET gate; HIDRV / LODRV 19 to 25 mm, all narrower than 20 mil, two vias each; GND under only 55 to 62 % of LODRV; against TI p.71 to 72 | L1-002, B2r1-007 (minor) | 2 runs | D-086.2 (agent: 0.3 mm instead of 0.5 mm) |
| MECH-001 | The enclosure BOM buys pre-crimped Molex 2153412124 / 2153411124 leads; HARNESS.md specifies HCS 45750 terminals; with standard 5556 terminals J401 / J431 run at 122 %, J201 92 % | L2-002 | Single run; terminal series of the 215341 leads NOT ON FILE | none |
| DOC-001 | COATING.md contradicts itself (leaves the 52 V charger FET area uncoated for gap pads that touch mask, not copper) and leaves all 58 test points bare; TP434 (14.6 V) 1.0 mm from TP437 (U437 EN): about 372 to 403 k of film leakage enables the dock-L charge path | L2-005 | Single run | none |
| DOC-002 | out/BRINGUP.md is per-sheet notes, not an ordered procedure; hazards buried; the Starlink switch, the AudioMoth switch and an I2C presence scan are never tested | L2-009 | Single run | none |
| SCH-001 | Schematic notes walls: 2,135 to 3,299 words per sheet (46,347 total); 241 decision IDs and 58 repo paths the PDF cannot resolve; "OPEN" 57 times on a Rev A drawing; sheet 6 holds 5 functions; sheet 16 buck rotated 90 degrees | B9-001 to B9-005 | Single reviewer (the readability test is per reviewer by nature) | none |

## MINOR and NIT
These are kept as the reviewers wrote them (`audit/merged/findings_raw.json`), grouped in the report by block. Single-run MINOR findings are not re-verified beyond the reviewer's own citation. The critic may reject any of them.

Sense-path errors merged into one MINOR root cause PV-003 (input current sense):
- B1r2-003: R182, the VAC feed, sits on the ACP Kelvin island, reached only by the 0.25 mm sense trace (merge check CONFIRMED). The reviewer rated it MAJOR. Merged MINOR, because the input limit cannot bind: the string Isc of 6 A is under the 6.99 A ILIM, so the effect is a 0.5 to 1 A error in the IAC reading.
- L1-005 and B2r1-006: ACN is tied to the Q101 drain feed and reads 10 % high.
