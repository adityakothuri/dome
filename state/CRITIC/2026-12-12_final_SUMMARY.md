# Final pre-order audit, SUMMARY (12 Dec 2026)

**Verdict: FIX FIRST. Do not upload the pack as it stands.** 3 BLOCKER, 6 MAJOR. The schematic is sound; the problems are in the assembly files, one paste pattern, the clearance rule set and three places in the copper.

Audit of AUDIT_PACK.md Part 2 (sections 9 to 12): seven domains run as ten independent passes, plus the 232-item online checklist. Nothing under `kicad/`, `state/intent_netlist.yaml`, `state/SPEC.md` or `out/fab/` was changed (md5 of all 163 design and fab files equal before and after).

## How to read the severities

Ten auditors worked without seeing each other's results. The coordinator then re-checked every BLOCKER and MAJOR against the board file, the BOM / CPL and the datasheet drawings. "Confirmed" below means that re-check reproduced the number. Where the coordinator's rating differs from an auditor's, both are given.

## Fix-first list (in this order)

| # | What | Kind of fix | Board copper changes? |
|---|---|---|---|
| B1 | 16 fitted parts missing from the JLC BOM and CPL | two lines in two scripts, re-export | no |
| B2 | U101 exposed-pad paste turned 90 degrees | F.Paste in one footprint, re-export | no |
| B3 | Copper clearance filled and checked at 0.127 mm; PV clearances not in force | rule file, refill all zones, DRC, clear what appears | yes (every pour edge) |
| M1 | Pi buck U1001 input pin on a hairline; C1010 reversed | reroute about 5 x 5 mm | yes |
| M2 | CHG_LINK: whole charger output through a 0.28 mm strip | pour + vias at Q108 | yes |
| M6 | R153 under the J301 plug | move one 0603 by 1 mm | yes |
| M4, M5 | Connectors on no buy list; ORDER_NOTES incomplete and contradictory | text + BOM | no |
| M3 | CPL rotations | script offsets, then JLC's preview | no |

B3 forces a refill, a new DRC and a new Gerber set anyway, so M1, M2 and M6 cost little extra in the same session. B1, B2, M4 and M5 can be done at once.

**Schedule:** the order cannot go out today (Sat 12 Dec) with these files. B1, B2 and the order notes are an hour's work. B3 is the unknown: raising the clearance from 0.127 to 0.15 mm moves every pour edge on a board that only just closed routing, so some connections may reopen.

---

## BLOCKER

### B1. The JLC BOM and CPL leave out 16 parts that must be fitted (confirmed)

- **Parts:** C108, C109, C110, C111, C156, C157, C158, C159 (2.2 uF 100 V 1210, all eight ceramics at the charger's input half-bridge), C1209, D107, R138, JP101, JP102, JP1002, JP1201, JP1001.
- **Evidence:** 449 schematic parts; `out/fab/BOM_JLC.csv` and `CPL_JLC.csv` hold 329. All 16 are `dnp no` in the schematic, not DNP on the board, and have rows in `out/fab/pos.csv`. None is on the hand-fit list.
- **Cause 1:** `scripts/fab_pack_cli.sh` line 13 groups the BOM by Value, Footprint, LCSC. A group with one DNP member is marked DNP as a whole (`out/fab/bom_raw.csv` lines 3, 35, 97), and `scripts/jlc_bom_cpl.py` line 13 drops the group.
- **Cause 2:** `jlc_bom_cpl.py` line 7 treats every ref starting with "J" as a hand-fit connector, which also drops JP101, JP102, JP1002, JP1201 and JP1001.
- **What fails:** JP102 missing leaves the BQ25756 CE pin high, so charging is disabled. JP101 missing opens the only path from the charger to the packs. JP1002 missing means no 5 V to the Pi. JP1201 missing means no Starlink power. The bridge would switch with no ceramic input capacitance.
- **Fix:** take DNP per reference (add `${DNP}` to `--group-by` or export ungrouped); match hand-fit connectors as `J` followed by a digit; rebuild; add a check that every fitted schematic part that is not on the named hand-fit list is in both files. Expect 344 rows (345 with JP1001).
- **Stock for the added parts (live, 12 Dec):** C388903 1,971 (9 per board), C4177 526,803, C895434 901, C4175647 2,160, C21189 in stock.
- **Found independently by:** 8 of the 10 auditors. Reports: `final_bom_cpl_assembly.md` B1, `final_schematic_charger.md` B-1.

### B2. U101 (BQ25756) exposed-pad paste windows are turned 90 degrees (confirmed)

- **Where:** U101 at (171.8, 35.685), footprint `copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1`, and the shipped `dome-a-core-F_Paste.gtp`.
- **Measured:** the exposed pad is 4.5 mm (x) by 3.5 mm (y), y 33.935 to 37.435. The 12 paste windows span y 33.522 to 37.847. Six windows run 0.41 mm past the pad on both long sides, across the whole mask gap, and touch the inner ends of 16 pin pads: pins 2 to 9 (SDA, INT, STAT1, STAT2, PG, CE, TS, ICHG) and 20 to 27 (BTST2, LODRV2, PGND, DRV_SUP, REGN, LODRV1, BTST1, HIDRV1). 2.45 mm2 of paste sits on solder mask. Pad coverage is 56 %, not the recorded 71.8 %.
- **Reference:** bq25756.pdf p.80 to 82 (RRV0036A stencil): all windows inside the pad.
- **What fails:** likely solder bridges from PGND to the gate-drive, REGN, TS and CE pins, under the QFN where they cannot be seen or reworked easily.
- **Note:** this is the one `lib_footprint_mismatch` DRC warning. It was accepted in D-101f without being opened.
- **Fix:** F.Paste only. Rotate the 12 windows 90 degrees about the pad centre (x = 171.8 +/- 0.5625 and +/- 1.6875, y = 35.685 and +/- 1.1667), re-plot F.Paste.
- **Reports:** `final_footprints.md` FP-B1, `final_fab_files.md` B-1.

### B3. Copper is filled and checked at 0.127 mm, not 0.15 mm, and the PV clearances are not in force (confirmed)

- **Cause:** `kicad/dome-a-core/dome-a-core.kicad_dru` lines 27 to 28, `(rule "Copper jlc: copper clearance" (constraint clearance (min 0.127mm)))`, has no condition. It sits in the Copper-managed block and overrides the net-class clearances (0.15, PV 0.6), the zone clearances (0.2) and the board minimum wherever no later rule matches. No D-054 / D-079 rule covers PV against GND, Power or Stage nets.
- **Measured on the stored fills:**
  - 1,164 different-net gaps of 0.127 mm on the 2 oz outer layers (F.Cu 1,086, B.Cu 78). Coordinator's own measurements: P1_PK to BAT_BANK 0.1271 mm at (116.22, 39.54); +5V_PI to GND 0.1271 mm at (49.06, 120.36); CHG_SW2 to CHG_OUT 0.1271 mm at (156.14, 48.04).
  - PV voltage against GND: PV_POS to GND 0.1275 mm at (197.24, 96.45); CHG_VIN to GND 0.1275 mm at (184.43, 63.72); In1 / In4 GND plane 0.1275 mm from the PV connector's through-hole pad J201.3. PV_CONN_P to PV_NEG is 0.325 mm on B.Cu at (208.96, 139.29), against the recorded 1.0 mm.
  - Four spots that are not pours and need a manual move: CHG_LINK track to C147.2 0.135 mm (131.39, 44.42); PI_3V3 track to U501.7 0.1375 mm (102.87, 27.59); GND track to PI_3V3 track 0.1375 mm (102.87, 27.73); Q108.2 to the CHG_OVP_MID via 0.146 mm (132.45, 51.50).
- **JLC limit:** 2 oz multilayer track / space 0.15 / 0.15 mm (jlcpcb.com/capabilities/pcb-capabilities, read 12 Dec); the copper-weight article says 0.16 mm for 2 oz. The gbrjob itself declares 0.127.
- **What fails:** the Gerbers break the fab's published 2 oz limit at over a thousand places. Expect an engineering hold, a request to drop to 1 oz, or JLC trimming pours on its own. In the field, 36 to 52 V DC sits across 0.13 mm at bare pads in a humid box. The "DRC 0 errors" in AUDIT_PACK section 1 was measured against 0.127 mm, so it does not show that the recorded exceptions (D-054, D-079, D-088) hold.
- **Severity:** the signal auditor rates it BLOCKER, the fab and converter auditors MAJOR. Rated BLOCKER here because it is below the fab's published capability. The only way to leave it is JLC's written acceptance of 0.127 mm on 2 oz before paying, and that does not cover the PV spacing.
- **Fix:** add an unconditional 0.15 mm clearance rule (0.2 mm is better) after the `copper:end` marker, not inside the Copper block (it is overwritten). Add a PV to non-PV 0.6 mm rule before the D-079 exemptions, and restrict the `A.Parent == B.Parent` exemption to pad-to-pad. Refill, re-run DRC and clear what appears.
- **Reports:** `final_signal_grounding.md` S-01 / S-02, `final_power_converters.md` MAJOR-1, `final_fab_files.md` M-1 / M-2.

---

## MAJOR

### M1. Pi 5 V buck U1001 (TPS56837): the input pin hangs on a hairline and has no capacitor at the pin (confirmed for VIN and C1010)

- **VIN:** U1001.8 at (31.62, 129.35) sits alone on a 5.3 mm2 F.Cu island with one 0.85 / 0.3 via at (32.752, 128.911). From there the only copper is an In2 track 0.4 mm wide, 4.31 mm long, 0.0152 mm thick, to the via at (29.063, 127.41). All five 10 uF input capacitors are behind that link.
- **C1010 (0.1 uF):** mounted reversed to the pins. Its VBAT_SYS pad (30.12, 127.41) is over the PGND pin and its GND pad (31.67, 127.41) is over the VIN pin, so it reaches VIN through two vias and 6.6 mm.
- **PGND (three auditors, not re-measured by the coordinator):** U1001.9 leaves on one 0.3 mm track, 2.16 mm long; nearest GND via about 3 mm away.
- **Datasheet:** tps56837.pdf p.23 items 2 to 5 (wide VIN / PGND, at least two PGND vias, input capacitor at the pins).
- **What fails:** at a typical Pi load of about 1 A input it will run. At the SPEC 5 A load the link carries about 3.2 A rms in 0.0061 mm2 of inner copper (estimated 17 to 20 K rise) and the part cools through pins that have almost no copper; the converter auditor expects thermal shutdown and Pi resets at sustained high load in a hot box (estimate, not simulated). It is the Pi's only supply and cannot be reworked on a built board.
- **Why the gate missed it:** `scripts/d099_power_paths.py` lines 27 to 31 never count IC pads as current-carrying.
- **Fix:** turn C1010 by 180 degrees; join the pin-8 island to the VBAT_SYS pour with 1.1 mm or more of F.Cu or four or more vias; two or more GND vias at pin 9; delete the In2 link.
- **Reports:** `final_power_paths.md` M1, `final_power_converters.md` MAJOR-2, `final_signal_grounding.md` S-03.

### M2. CHG_LINK: the whole charger output reaches Q108 through one strip 0.28 to 0.45 mm wide (confirmed)

- **Where:** JP101.2 to Q108 source pads 1 to 3, F.Cu, along x about 131.0, y 46 to 51, about 5.5 mm long; narrowest 0.28 mm at (131.13, 50.04). No via in the Q108 source island, no pour under it. Coordinator's erosion test: JP101 and Q108 separate at 0.3 mm width and join only at 0.25 mm.
- **Needed:** 1.9 mm for the 8.5 A the net is typed for (`state/calcs/trace_widths.md`).
- **What fails:** about 3 K rise at the 3 A firmware ceiling, an estimated 16 to 25 K at the 7.64 A hardware ceiling. It works at normal charge current; it is the only charge path on the board and misses the project's own 0.8 mm floor by a factor of three.
- **Fix:** extend the B.Cu CHG_LINK pour under the Q108 sources with six or more 0.85 / 0.3 vias, or widen the F.Cu feed.
- **Report:** `final_power_paths.md` M2.

### M3. CPL rotations are raw KiCad values; 18 parts are 90 or 180 degrees off JLC's library orientation (not verifiable before JLC's preview)

- **Parts:** U302, U303, U322, U323, U405, U406, U435, U436, U1002, D1401 (SOT-23-6, +270); U465, U501 (TSSOP-10, +270); U106 (VSSOP-8, +270); U1201 (TSDSO-14, +270); D207 (TO-277A, +90, and D107 once B1 adds it); D203, D402, D432 (SOT-23, +180).
- **Evidence:** `jlc_bom_cpl.py` line 24 copies the rotation. The auditor fitted JLC's library footprints for 31 part numbers onto the board footprints. Two-pin polarised parts and the DFN-5 FETs fit at 0 degrees.
- **What fails:** JLC's engineers correct rotation from silk by hand; nine of these parts are the pack-path ideal-diode controllers.
- **Fix:** add the offsets in the script, then check every row of the pin-1 table (129 parts, `final_bom_cpl_assembly.md` table E1) against JLC's placement preview before paying.

### M4. Nine connectors are in neither the BOM nor a usable hand-fit list (confirmed)

- **Parts:** J101, J102, J402, J432 (BM02B-GHS-TBT, C161690), J1401 (C189891), J1402 (C5305068), J1701 (C189892), J1201 (B2PS-VH, C158007), JP1001 (C492401). All in JLC stock today.
- **Evidence:** `out/ORDER_NOTES.md` names only J201, J301, J321, J401, J431, J1001, with "see each part's Sourcing field" (empty for four of them), and "and the other J headers".
- **What fails:** boards arrive without NTC, USB, button and Starlink headers and nothing buys them. With J101 / J102 unfitted the A packs never pass the temperature gate.
- **Fix:** put the seven SMT GH headers on the JLC BOM / CPL, or list every hand-fit part with MPN, order code and quantity.

### M5. ORDER_NOTES is incomplete and contradicts itself (confirmed)

- **Surface finish and colour not stated.** `state/SPEC.md` line 128 says ENIG; the board file and gbrjob say "HAL lead-free", which JLC does not offer on 6 layers.
- **Via-in-pad list covers 39 of 124 in-pad vias** and none of the six thermal holes in the U1201 pad. Line 88 says to "name them in the order remarks", which invites JLC to fill only the named ones. All in-pad drills are 0.2 or 0.3 mm, inside JLC's fill range. Use a remark by hole size only: "Epoxy filled and capped (POFV) for ALL holes of 0.20 mm and 0.30 mm on the whole board; do not fill holes of 1.0 mm and larger."
- **Contradictions:** "POFV for all vias" against "all other vias tented"; superseded 4-layer text still present; "two via sizes" (the board has four); "stock not checked".
- **JP401 is missing from the "add a wire" caveat.** Its BAT_BANK pad hangs on an F.Cu track 0.40 mm wide, 8.4 mm long, (109.35, 39.14) to (109.35, 47.54), the same as JP302 / JP322 / JP431. Fitting it as written puts dock current through that track.
- **Also missing:** PCB and PCBA quantities, PCBA type, the 20 DNP refs, "confirm production file", where JLC may print the order number. `out/HARNESS.md`, cited twice, does not exist.
- **Fix:** one table with one value per JLC form field (`final_fab_files.md` has the 28-row table); delete the superseded blocks.

### M6. R153 sits under the corner of the pack A1 plug (confirmed geometry; borderline)

- **Where:** R153 at (90.87, 108.71), in the 3.4 mm strip between J301's mating face (y 106.6) and the board edge (y 110). The 9.6 mm plug body reaches x 91.41 +/- 0.2 and overlaps R153's body by 0.26 mm and its pad by 0.69 mm.
- **Height:** the header stands 0.40 mm off the board (Molex 55690002-SD); R153 is 0.45 +/- 0.10 mm high.
- **What fails:** the plug rides on R153 or shears it. R153 open means the A2 NTC return is open and A2 never charges.
- **Fix:** move R153 at least 1.0 mm in -x or behind y 106.0.
- **Report:** `final_mechanical_bringup.md` M-1.

---

## Rated MAJOR by an auditor, lower here

- **Pack-path necks (owner may accept).** PK_A1, PK_A2, P1_PK and P2_PK each pass the pack current through F.Cu pour necks of 0.43 to 0.59 mm (coordinator's erosion test agrees: the fuse and FET groups separate between 0.4 and 0.6 mm on all four nets). The project floor is 0.8 mm. Computed loss is about 0.1 W per neck and a few kelvin, because the necks are short; they will not act as fuses. The RISKS "CLOSED" entries for pack A1, dock R and Q438 are not true on the saved board. `final_power_paths.md` M3.
- **The power-path gate cannot fail.** `scripts/d099_power_paths.py` keeps each eroded fill as one item (lines 65 to 72), so a neck that splits a pour still counts as joined, and it leaves out every U pin and JP. "nets split: 0" in `out/final/d099_power_paths.txt` is therefore not evidence. Fix the script before relying on it for the M1 / M2 repairs. `final_power_paths.md` M4.
- **Two harness tags hidden after hand assembly.** "A2 YELLOW" lies under the J321 housing and "DOCK R GREEN" under the F401 holder; "DOCK L WHITE" is printed twice on top of itself; the silk says "A1 BLUE" etc., not "A1 PACK / A1 NTC". Silk edit. `final_mechanical_bringup.md` M-2.
- **Fuse-holder holes.** The 1.60 mm holes are exactly Keystone's drawing for the 3557-2, but the tab diagonal is 1.62 mm and JLC's hole tolerance is +0.13 / -0.08 mm. Widen to 1.7 to 1.8 mm if the board is re-exported; otherwise file the tabs, never ream the holes. `final_footprints.md` FP-M1.

## Minor findings worth knowing (full lists in the domain reports)

- **Silkscreen:** no board name, revision, date, polarity mark or fuse rating anywhere; 156 of 460 references hidden; 1,092 strokes at 0.12 mm (JLC asks 0.15).
- **Solder-mask dams on 2 oz:** 0.150 mm at U106 and 0.200 mm at U101, U465, U501, U1201 (JLC 0.20 mm). JLC will likely open them as windows.
- **BQ25756 layout:** TI checklist items M2, M3 and L1 still not met (ACUV / ACOV, ILIM RC and 100 nF caps 9 to 15 mm from their pins); SRP / SRN not routed as a pair; bootstrap caps reach the SW pins through long copper. No blocker found in the power stage: hot loops are 47 and 37 mm2 with the ceramics 0.5 to 1.6 mm from the FETs.
- **Inner-layer power tracks have no calc.** `state/calcs/trace_widths.md` assumes 1 oz inner and says no power net is on an inner layer; the board is 0.5 oz inner and has power tracks on In2 / In3.
- **No thermal vias under any FET tab**, which `state/calcs/thermal.md` assumes.
- **Bring-up docs:** BRINGUP says the silk at TP202 reads "PV-, NOT GND"; it does not. No test pad on I2C, on the charger's STAT / PG / INT, or on any shunt sense pair.
- **Stock (live, 12 Dec):** all 136 BOM lines found and in JLC assembly stock. Thin: R113 ERJ-UP3F2201V 13 (LCSC retail 0), C1403 51, U1201 BTG7016A 70 (the notes want 15 spares), D206 152, U502 466. 112 of 136 lines are Extended parts.
- **Enclosure:** outline and all eight holes match `board_envelope_v6.json` to 0.000 mm. `bosses.json`, `height_limits.json` and `openings.json` are stale (29 Nov, a 70 x 100 mm board), so component heights could not be checked against them.

## What was checked and found correct

- **DRC / ERC / netlist re-run by the coordinator on the saved files:** 0 errors, 0 unconnected, 0 parity, 179 warnings; ERC 0 errors and the one U502.15 warning (harmless: the pin defaults to an input); the re-exported netlist is identical to `out/audit/netlist.xml`.
- **Schematic:** every IC, FET, diode and connector pin against its datasheet PDF: no pin, polarity or programming error. BQ25756 programming recomputed: charge voltage 13.476 V, switching 250 kHz, input window 8.15 to 53.15 V, 5 mohm and 2 mohm sense resistors.
- **Intent:** the netlist equals `state/intent_netlist.yaml` pin for pin.
- **Footprints:** symbol pin to board pad net, 449 components, 1,240 pads, 0 mismatches. All 54 footprints match their package drawings and the parts ordered, except the U101 paste (B2).
- **Ratings:** no capacitor, resistor, FET, inductor, fuse or connector rating fails in normal operation.
- **Connectivity:** a geometric pad-to-pad trace of all 240 nets found no open; a different-net overlap scan found no short.
- **Gerbers:** the zip is byte-identical to the audited set; six positive copper layers in the right order; 946 of 946 drill hits on copper; outline one closed contour; export not stale.
- **JLC:** 2 oz outer on 6 layers at 1.6 mm with 0.5 oz inner is offered and is what the board file assumes. The nine hole-to-hole warnings are fine (via to via, 0.415 to 0.499 mm against JLC's 0.2 mm).

## Coverage

| Domain (AUDIT_PACK section) | Report | Checked | PASS | FAIL | UNVERIFIED | N/A |
|---|---|---|---|---|---|---|
| 10.1 Schematic, sheets 03 to 10 | `final_schematic_charger.md` | 259 | 233 | 20 | 4 | 2 |
| 10.1 Schematic, sheets 11 to 18 | `final_schematic_packs_loads.md` | 82 | 67 | 8 | 6 | 1 |
| 10.1 Ratings and intent diff | `final_schematic_ratings_intent.md` | 90 | 77 | 5 | 7 | 1 |
| 10.2 Footprints and library | `final_footprints.md` | 78 | 72 | 4 | 2 | 0 |
| 10.3 BOM, CPL and assembly | `final_bom_cpl_assembly.md` | 57 | 28 | 16 | 9 | 1 |
| 10.4 Power paths and thermal | `final_power_paths.md` | 101 | 56 | 33 | 6 | 6 |
| 10.4 Converter layout and PV clearance | `final_power_converters.md` | 89 | 57 | 27 | 3 | 2 |
| 10.5 Signal and grounding | `final_signal_grounding.md` | 78 | 61 | 13 | 0 | 4 |
| 10.6 Fab files and JLC capability | `final_fab_files.md` | 81 | 50 | 21 | 6 | 4 |
| 10.6 Mechanical and markings, 10.7 Bring-up | `final_mechanical_bringup.md` | 247 | 188 | 47 | 8 | 4 |
| 11 Online checklist (232 items) | `final_online_checklist.md` | 232 | 137 | 58 | 22 | 15 |

The domain counts include each report's share of the online checklist rows, so the last row overlaps the others. In the 10.3 row, three more lines were recorded without a pass or fail. All report names carry the prefix `2026-12-12_`.

## Not verified

- What JLC's placement preview shows for the 18 rotation parts (M3), and which PCBA class JLC assigns for 6 layers, 2 oz and POFV.
- Component heights against the enclosure (the limit files are stale).
- The U1001 thermal and ringing figures and the neck temperature rises are estimates; nothing was simulated.
- The cause given for B3 is read from the rule file and the measured geometry; no seeded DRC was run to prove the rule precedence.
- IPC-2221B spacing values were taken from secondary sources, not the standard.
- No errata were searched for any IC. No requirement in `state/requirements.json` is marked passing (0 of 178), and this audit did not update that file because Part 2 limits writes to `state/CRITIC/`.
- No human engineer has checked these findings.

## Audit housekeeping

- One auditor's Copper render overwrote `kicad/dome-a-core/copper-out/render/pcb-top.png` (an untracked preview image). No design file changed.
- Shared data, scripts and the live stock table used by the auditors: `/private/tmp/claude-501/-Users-sandhyakothuri-dome-a-board/fa51d829-b619-4cbe-b953-f02c4852bd4d/scratchpad/audit_data/` (session scratch, not kept).
