**Verdict: NOT FIT to order. 1 BLOCKER, 3 MAJOR, 9 MINOR.** (Final audit, domain 10.3: BOM, CPL and assembly. 12 Dec 2026.)

The BOM and CPL that would be uploaded leave out 15 parts that the circuit needs and that the board file marks as fitted. The fix is a script fix and a re-export, not a board change. Nothing in this report needs a change to copper.

Quantity assumed: PCBA quantity 5 (mega prompt line 617: "10 boards, 5 assembled"). Results for 10 assembled are given beside each stock figure.

Frame used in every table: CPL frame, mm, X right, Y negative downwards (Y_cpl = -Y_kicad). "N" means towards the top edge of the board as KiCad draws it (the less negative Y).

---

## 1. Findings

### B1 (BLOCKER) 15 fitted parts are in neither the BOM nor the CPL, and not on the hand-fit list

Refs: **C108, C109, C110, C111, C156, C157, C158, C159, C1209** (2.2 uF 100 V X7R 1210, C388903), **D107** (FSV12100V, C895434), **R138** (1.8 k 0603, C4177), **JP101, JP1002, JP1201** (1 mohm 2512 strip, C4175647), **JP102** (0R 0603, C21189).

Evidence:
- Board: `audit_data/footprints.json` has `dnp = False`, `exclude_from_bom = False`, `exclude_from_pos = False` for all 15. Schematic: `audit_data/netlist.json` has no `dnp` property on any of them. Spec fields say "1 mohm 5 W 2512 link, FITTED" (JP101), "1 mohm 5 W link, FITTED" (JP1002), "1.0 milliohm link, FITTED" (JP1201).
- `out/fab/pos.csv` has all 15 (lines 9, 127, 179, 180, 188, 189, 256 and the other C rows). `out/fab/BOM_JLC.csv` and `out/fab/CPL_JLC.csv` have none of them.
- Cause 1: `scripts/fab_pack_cli.sh:13-14` groups the BOM by `Value,Footprint,LCSC` and exports `${DNP}` per group. kicad-cli writes "DNP" on the whole group when one member is DNP. `scripts/jlc_bom_cpl.py:13` then drops the whole group. Three mixed groups are lost: `out/fab/bom_raw.csv:3` (C108..C111, C156..C159, C1209 fitted, with C136 DNP), `:35` (D107 fitted, with D103 / D104 DNP), `:97` (R138 fitted, with R137 DNP).
- Cause 2: `scripts/jlc_bom_cpl.py:7` treats every reference that starts with "J" as a hand-fit connector. That also removes JP101, JP102, JP1002, JP1201 (`bom_raw.csv:64, 65, 68, 69`).
- Count check: fitted SMD parts with an LCSC number in the schematic = 351. BOM = 329. The difference is these 15 plus the 7 SMT GH headers of M2.
- I re-ran the script on a scratch copy of `bom_raw.csv` / `pos.csv`. Output is byte-identical to the stored files (md5 c9df0dae... and 46bd3cfd...), so the stored files are what the script makes. The script prints only counts and cannot fail on a missing part.

What fails in practice (nets from `netlist.json`):
- JP101 is the only link from CHG_BAT (charger output, R102.2, C128, C138) to CHG_LINK (Q108 source, U105.2). Without it no charge current reaches any pack.
- JP102 is the link from CHG_CE_N to U101.7 (CE#). Its Spec2 field says "out = off". Without it the charger stays disabled.
- JP1002 is the only link from PI_5V_BUCK (L1001, C1002..C1004) to PI_5V_ANODE (Q1001 source, U1002). Without it the Pi gets no 5 V.
- JP1201 is the only link from SL_VIN (U1201 outputs) to SL_OUT (J1201.2). Without it the Starlink port is dead.
- C108..C111 and C156..C159 are all eight ceramic capacitors on CHG_VIN at the Q101 drain. Without them the buck-boost input hot loop has only the 100 nF C112 and polymer cans. Expect ringing at SW1 against 100 V FETs and the 85 V pins of U101.
- D107 is the Schottky from GND to CHG_BUS. C1209 is the SL_OUT ceramic. R138 is the series part of the ILIM_HIZ filter (C135 hangs open without it).
- The boards would arrive unable to charge, power the Pi, or power the dish. Every one of the 15 would have to be found, bought and soldered by hand on five boards. Nobody would have bought them, because the hand-fit list does not name them.

Fix: filter DNP per reference, not per group (export one row per ref, or group by `Value,Footprint,LCSC,${DNP}`), and make the hand-fit test explicit (a list of refs, or the footprint attribute through-hole), not the letter "J". Add a completeness check that fails the build: every schematic ref that is not DNP, not `exclude_from_bom` and not on a named hand-fit list must be in the BOM and in the CPL. Expected result: 344 placed parts (351 with the GH headers), 138 BOM lines or fewer after merging. Stock for the added parts at 5 / 10 boards: C388903 needs 45 / 90, JLC stock 1971 (live today, Extended). C4175647 needs 20 / 40 in total, stock 2160. C895434 needs 10 / 20 in total, stock 901. C4177 is Basic, 526,803. C21189 is Basic.

### M1 (MAJOR) The CPL carries raw KiCad rotations; JLC's own library footprint is turned 90 or 180 degrees from the board footprint on 18 placed parts

Refs and correction to add to the CPL rotation (counter-clockwise, same sense as KiCad):
- **U302, U303, U322, U323, U405, U406, U435, U436, U1002** (LM74700, KiCad `SOT-23-6`, C2941042) and **D1401** (USBLC6-2SC6, `SOT-23-6`, C7519): +270 (= -90).
- **U465** (ADS1115, C37593) and **U501** (INA237, C2864837), KiCad `TSSOP-10_3x3mm_P0.5mm`: +270.
- **U106** (TCA9517, `VSSOP-8_3x3mm_P0.65mm`, C201698): +270.
- **U1201** (BTG7016A, local `Infineon_PG-TSDSO-14`, C22394341): +270.
- **D207** (FSV12100V, KiCad `TO-277A`, C895434): +90, and JLC's library origin sits 0.8 to 1.0 mm from the board anchor along the part's long axis. The same applies to **D107** once B1 puts it in the CPL.
- **D203, D402, D432** (BAS21, KiCad `SOT-23`, C8661): +180.

Evidence:
- `scripts/jlc_bom_cpl.py:24` copies the kicad-cli rotation unchanged. No offset table, no per-part field. All 329 CPL rotations equal the footprint rotation in `footprints.json` (checked).
- For 31 part numbers I fetched JLC's own library footprint (EasyEDA API, `https://easyeda.com/api/products/<C-number>/components`, part number only) and fitted its pad coordinates onto the board footprint's pads at zero rotation. Table E3 has the result. Example, C2941042: JLC library pad 1 at (-0.95, +1.15) mm, pads in two rows, pin 1 bottom-left. KiCad `SOT-23-6`: pad 1 at (-1.14, -0.95), pads in two columns, pin 1 top-left. The two differ by 270 degrees.
- JLC's footprint names say the same: `...-BL` (pin 1 bottom-left) for the SOT-23-6, MSOP-10, VSSOP-10, VSSOP-8 and TSSOP-14 parts; KiCad puts pin 1 top-left.
- Two community tables agree on the size of the offset for these families (downloaded today): JLCKicadTools `cpl_rotations_db.csv` has `^SOT-23,-90`, `^TSSOP-,270`, `^VSSOP-8_3.0x3.0mm_P0.65mm,270`, `^TO-277,90`; Fabrication-Toolkit `transformations.csv` has `^SOT-23,180`, `^TSSOP-,270`, `^TO-277,90`. They disagree with each other on SOT-23 and on QFN, which is why I used JLC's own footprint data per part number.
- The parts taken from JLC's library into `copper-lcsc` (DFN-5, TO-236AB, TDSON-8, TQFN-36, VQFN-10, SOT-23-8, the TPS2553 SOT-23-6, the 8.3 mm polymer can) fit at 0 degrees with 0.00 mm origin difference. All two-pin polarised parts fit at 0 degrees by function (cathode or + on the same side).

What fails in practice: JLC's preview starts from their library orientation, so these 18 parts will show turned. JLC's own FAQ (jlcpcb.com/help/article/pcb-assembly-faqs-part-2) says: "The 0 degree that you defined for your design may be different with the one that we defined"; the customer can edit the rotation in the pick-and-place file; otherwise "our engineers will review and fix the rotation and polarity of the components", and "we will judge them according to your silk layer". So the outcome rests on one engineer reading the silk of 18 parts by hand. All 18 have a pin-1 mark on silk or can sit only one way (E1), which helps. A SOT-23-6 or a VSSOP turned 90 degrees does not fit its pads and gets turned; which way is the engineer's reading of the silk. Nine of the 18 are the ideal-diode controllers of every pack path; one turned 180 degrees puts ANODE, CATHODE and GATE on the wrong pins.

What I could not confirm: what JLC's order-page preview will show. Only that preview is authoritative. This finding says the CPL does not match JLC's library data; it does not say JLC will build it wrong.

Fix: add the corrections above to the CPL (script, per footprint name), re-export, and then check every row of table E1 in JLC's placement preview before paying. If the preview disagrees with a correction, the preview wins.

### M2 (MAJOR) 9 connectors the board needs are in neither the BOM nor the hand-fit table; the table gives no part number, source or quantity for the 6 it does name

Refs:
- SMT JST GH headers **J101, J102, J402, J432** (BM02B-GHS-TBT, C161690), **J1401** (BM05B, C189891), **J1402** (BM07B, C5305068), **J1701** (BM06B, C189892): `smd = True` in `footprints.json`, LCSC numbers in the schematic, removed from the BOM and CPL only by the "J" rule at `scripts/jlc_bom_cpl.py:7`.
- Through-hole **J1201** (JST B2PS-VH, C158007) and **JP1001** (2-pin header, C492401).

Evidence:
- `out/ORDER_NOTES.md:47` lists only "J201, J301, J321, J401, J431, J1001 | as on the schematic | see each part's Sourcing field | per board". Line 25 adds "(and the other J headers): hand-fit (D-014)" with no refs, parts or source.
- The Sourcing field is empty for J301, J321, J401, J431 (and for all GH headers, J1201, JP1001). For J201 and J1001 it says only "HAND-FIT: no JLC listing"; no distributor or order code.
- `state/DECISIONS.md:106-126` (D-014) decides nothing about hand-fitting SMT GH headers. Its point 7 concerns only "the through-hole Molex headers".
- Live today: C161690 JLC stock 31,375; C189891 49,595; C5305068 7,197; C189892 9,144, all "SMT Assembly, PCBA Type: Economic and Standard" (jlcpcb.com/partdetail/C161690). C158007 34,567; C492401 373,965; C293510 (J301 / J321) 1,436, "Wave Soldering, Economic and Standard"; C240832 (J401 / J431) 5,165.

What fails in practice: 35 fine-pitch SMT headers (1.25 mm pitch, 0.6 x 1.7 mm pads) to solder by hand on five boards, with no order placed for them. J101 / J102 are the A-pack NTC inputs and J402 / J432 the wing NTC inputs; D-089 c records that an open NTC input reads cold and holds the A charge path off, so no pack charges until they are fitted. J1201 is the only Starlink output. The person ordering cannot buy the Molex parts from the table as written.

Fix (owner's choice): either put the seven GH headers in the BOM / CPL (JLC stocks them; BM02B needs +180 on the rotation and has a 0.27 mm origin difference, check in the preview), or add them to the hand-fit table. In both cases give every hand-fit row a manufacturer part number, a distributor order code and a quantity for 5 boards plus spares: J201 Molex 39-30-1060 x1, J301 / J321 39-30-1040 x2 (LCSC C293510), J401 / J431 39-30-1020 x2 (LCSC C240832), J1001 Molex 43045-2001 x1, J1201 B2PS-VH x1 (C158007), JP1001 x1 (C492401, optional service header), GH 2-pin x4, 5-pin x1, 6-pin x1, 7-pin x1.

### M3 (MAJOR) ORDER_NOTES leaves out options the order form asks for, and carries superseded text that contradicts the current text

Missing (searched `out/ORDER_NOTES.md` for each word; no hit):
- **Surface finish.** The ground truth asks for ENIG (mega prompt lines 189, 513, 588; requirement DFM-005). ORDER_NOTES does not say it. The gbrjob in the zip says `"Finish": "HAL lead-free"` (`out/audit/gerbers/dome-a-core-job.gbrjob:22`). The board has a 0.5 mm pitch 36-pad QFN, five 0.5 mm WSON-12, a VQFN-HR and in-pad vias.
- **Solder mask colour.** Mega prompt line 588 asks for purple, with black as the fallback.
- **PCB quantity and PCBA quantity** (10 and 5 per mega prompt line 617).
- **PCBA type.** Economic or Standard is not named. JLC's capability page (jlcpcb.com/capabilities/pcb-assembly-capabilities) lists Economic as 2 / 4 / 6 layers, 0.8 to 1.6 mm, single side, 2 to 50 pieces, minimum package 0402, IC pitch 0.4 mm, "Layer stackup: standard only". The board meets the listed rows. Whether Economic accepts 2 oz outer copper and POFV is not on that page: UNVERIFIED.
- **Edge rails / tooling holes / fiducials** ("added by JLCPCB" or by customer). See m4: 24 placed parts sit closer than 2.5 mm to the outline.
- **Confirm parts placement** and **confirm production file** (both should be "yes" on a one-shot order), **parts selection by customer**, **board cleaning**, **bake**, **conformal coating: none**, **depanel / remove rails**, inner copper weight, remove-order-number choice.
- What to do if JLC proposes a substitute is covered in one sentence (line 21). Good, keep it.

Contradictions a person in a hurry could follow:
1. Line 13: "POFV for all vias". Line 17: "Solder mask over all other vias (tented)". JLC's form has one via-covering choice for the whole board. If POFV is for all vias there are no "other" vias.
2. Line 70 (old 4-layer block): "Vias in pads (U101 exposed pad, 16 thermal vias): order via in pad... If not taken, at least tent / plug them from the bottom. All other vias: tented". Lines 13, 71 and 77 say do not order without POFV on all vias.
3. Line 68: "Stack-up: 4 layers, 1.6 mm, **2 oz**" (marked superseded, still printed) against line 12 "6 layers".
4. Line 69: "Vias: two sizes. Power 0.85 / 0.3; signal and GND 0.6 / 0.3". The board has four sizes (`audit_data/README.md`: 0.85/0.3 x553, 0.45/0.2 x167, 0.4/0.2 x90, 0.6/0.3 x54), as line 77 says.
5. Line 71: "Fee on 4 layers: NOT ON FILE ... confirm 4-layer availability".
6. Lines 21 and 84: "LCSC stock has NOT been checked by a tool". It was checked today (section 4.2).
7. Line 8: "DNP parts, hand-fit parts and test pads are not in either file". True, but 15 fitted parts and 7 SMT headers are also not in either file (B1, M2).
8. Lines 75 and 90 carry "25 connections were open" and "19 unconnected" beside a status of ORDERABLE.
9. Lines 29 and 82 point to `out/HARNESS.md`. The file does not exist.

What fails in practice: the wrong finish or colour is ordered, or the order stops on an engineering query during a rush. Choosing "tented" because of line 17 or line 70 leaves the in-pad 0.4 / 0.2 vias open under paste.

Fix: one order table at the top with one row per JLC form field and one value each; delete the superseded blocks (they are in git).

### m1 (MINOR) Five lines are under 500 in JLC stock; one is nearly gone

R113 ERJ-UP3F2201V (C1870059): JLC assembly stock 13, LCSC retail 0. Need at 5 boards = 5 + 4 attrition = 9 (fits). Need at 10 boards = 14 (short by 1). C347536 (C1403) 51. C22394341 (U1201) 70; the 15 spares in ORDER_NOTES plus 5 fitted take 20. C522700 (D206) 152. C3687526 (U502) 466. Requirement REL-011 (500 or more) is not met on these five. Settle: cart or pre-order R113 today, or name a second source of the same anti-surge 0603 2.2 k.

### m2 (MINOR) D105 / D108: the live part is 350 mW, the schematic value says 500 mW

BOM lines 31 and 33, C19077401, BZT52C5V1 (hongjiacheng). Live record: "350mW 4.85V~5.36V". In circuit the zener carries about 4 mA through 2.2 k from 14.6 V (D-084 a), about 23 mW. No functional risk. Correct the value text or pick a 500 mW part.

### m3 (MINOR) R1204: the value text claims an anti-sulfur part; the ordered part is not one

BOM line 119, C23000, UNI-ROYAL 0603WAF3012T5E, ordinary thick film. The comment reads "anti-sulfur thick film (REL-004)". REL-004 allows a logged reason instead (D-046 logs 16 such positions). Correct the text or the part.

### m4 (MINOR) 24 JLC-placed parts have pad copper closer than 2.5 mm to the board outline; the outline is not a rectangle; ORDER_NOTES says nothing about rails

JLC assembly terms: "The distance between the body of the components and the edge of the board must be equal or greater than 2.5mm" and "Tooling holes, Edge rails and Fiducials are required for PCB assembly orders" (jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service). Nearest: R153 0.81 mm (to the y = 110 edge), C117 1.00, D105 1.10, C1012 1.20, R142 1.25, R159 1.25, R1703 1.26, C160 1.27 (the 11.9 mm tall can), D203 1.30. Full list in G3. The outline has a stepped top edge, a 16 mm deep notch in the left edge (y 70.5 to 88), an 18.6 mm deep notch in the right edge (y 86 to 109.5) and a 127 x 60 mm bay in the bottom edge (x 63 to 190). No pair of opposite edges is clear at 3 mm. Settle: choose "edge rails added by JLCPCB" and ask for rails on the left and right edges (the two longest straight runs); expect an engineering query.

### m5 (MINOR) 57 small two-pad parts have one pad solid in a pour and the other on a 0.15 to 0.3 mm track

All 108 F.Cu zones use `pad_connection = 2` (solid) (`audit_data/zones_meta.json`); outer copper is 2 oz. 15 of the 57 are 0402 (C1011, R452, C1017, R335, R421, R334, R451, R314, R422, R1008, C1404, R315, C1006, R1004, R1007). Worst 20 in G4. JLC disclaims tombstoning. Expect a few lifted parts across five boards; AOI shows them; rework by hand is possible. No change asked before this order.

### m6 (MINOR) Hand-fit through-hole pins sit solid in 2 oz pours

Fuse holders F301 / F321 / F401 / F431: all 16 pins per board are solid in F.Cu pours (fill covers 87 to 100 % of the ring round each pad, zone connection solid). Connector power pins the same (J301.3, J321.3, J201.1, J1201.2, J1001.10 / .20, J401.2, J431.2). GND pins on In1 / In4 have thermal spokes (`pad_connection = 3`). Needs a high-power iron or pre-heat; D-031 item 4 already accepts this as a bench item.

### m7 (MINOR) Notes point to things that are not there

`out/ORDER_NOTES.md:29, 82` refer to `out/HARNESS.md` (missing). `out/BRINGUP.md:141` says "ask JLC for 5 spare pieces" of SS54 "with the order"; ORDER_NOTES does not carry that request. Mating housings and crimp terminals for the Molex, VH and GH headers are on no buy list I could find.

### m8 (MINOR) The BOM / CPL builder cannot fail

`scripts/jlc_bom_cpl.py` prints counts and a "missing LCSC" list. It never compares its output with the set of fitted schematic parts, so B1 passed silently and the pack was called complete ("329 parts, the same refs as the BOM"). A checker that cannot fail is not a check.

### m9 (MINOR) Three MSL 3 parts; no bake decision recorded

JLC part pages list MSL 3 for C347536 (10TPB150ML), C22394341 (BTG7016A) and C3687526 (PAC1954). MSL is not listed there for the BQ25756, LM74800 or TPS56837. ORDER_NOTES has no line on baking. For parts from JLC's own stock this is JLC's storage matter; note it and move on.

---

## 2. What I verified and found correct

- BOM structure: 136 lines, 329 refs, no duplicate ref, each line's refs share one value, one footprint, one LCSC number and one MPN in the schematic and on the board (script over `netlist.json` and `footprints.json`, 0 mismatches). Quantity is the ref count on every line.
- DNP: 20 refs flagged in the schematic, the same 20 on the board; none is in the BOM or the CPL. Each is right to leave off (table 4.3).
- No through-hole part is in the BOM or CPL (the 12 through-hole footprints are F301 / F321 / F401 / F431, J201, J301, J321, J401, J431, J1001, J1201, JP1001).
- LCSC numbers: all 121 distinct numbers found live today. Live MPN equals the schematic MPN on 135 lines; line 136 differs only by Infineon's ordering code. Resistance, capacitance, tolerance, voltage, dielectric and case size agree on every line (automated compare plus reading all 136 rows). Where they differ the live part is the better one (50 V for 25 V and 10 V; 0.1 % for 1 %), except m2 and m3.
- Stock: every one of the 136 lines covers 5 assembled boards plus attrition. Fuse C3661987 (0891010.NXS) LCSC 1325. Holder C352820 (Keystone 3557-2) JLC 0 and LCSC 0, as ORDER_NOTES says.
- CPL: 329 rows, the BOM's refs exactly, all Top; X, Y equal the footprint anchors, Y negated; rotation equals the footprint rotation; column names and "mm" units are what JLC accepts.
- Frame: Gerbers, drill and CPL share one frame. C101 pad 1 is at KiCad (204.72, 76.9444); `dome-a-core-F_Paste.gtp:1567` flashes `X204720000Y-76944400`; `dome-a-core-PTH.drl:980` has `X24.5Y-32.75` for H15 at (24.5, 32.75); the CPL has C101 at (204.72, -73.22). No aux origin.
- Paste: 1143 pads carry F.Paste and the paste Gerber has 1143 flashes at exactly those positions. B.Paste is empty.
- Spacing: smallest body-to-body gap (F.Fab outlines) 0.40 mm; smallest pad-to-pad gap between different parts 0.30 mm; no two CPL centres within 0.2 mm.
- Fiducials: 3, 1.0 mm copper, at (25, -116), (222, -158), (115, -45); 5.0, 4.0 and 24.75 mm from the outline (JLC asks 3.35 mm); not symmetric; no F.Cu track or fill within 1.5 mm.
- All 460 footprints are on the front.

## 3. Checks of the checkers

- Re-ran `scripts/jlc_bom_cpl.py` on scratch copies: output identical to the stored BOM / CPL. The seeded fault is already in the data: three mixed DNP groups. The script drops them without a message. Confirmed it cannot fail.
- The audit helper's `courtyard_F` box is 0.045 mm larger per side than the drawn courtyard (R178: 3.05 x 1.55 against the board file's 2.96 x 1.46). A first pass with it showed 308 "overlaps". After correcting, there are none between rectangular courtyards, which agrees with the DRC (courtyards_overlap = error, 0 errors). Two box overlaps remain (J432 / D434, J102 / R153); both involve the stepped GH courtyard and are not DRC errors.
- The live lookup's typed capacitance field is rounded to 0.0; I compared on the `params.Capacitance` text instead.

---

## 4. Coverage

### 4.1 All 136 BOM lines against the schematic and the live lookup

Source of the live columns: `audit_data/lcsc_live.tsv` (12 Dec 2026). "Match" = live MPN equals the schematic MPN field and the value, tolerance, rating, dielectric and case size agree. Line numbers are file lines of `out/fab/BOM_JLC.csv` (line 1 is the header).

| Line | LCSC | Refs (count) | Schematic value / MPN | Live MPN / maker / package | Match | JLC stock | Class | Verdict |
|---|---|---|---|---|---|---|---|---|
| 2 | C542593 | C101,C102,C103,... (8) | 15 uF 20% 100 V polymer, 8 x 11.9 mm / 100SXV15M | 100SXV15M / PANASONIC / SMD,D8.3xL8.3mm | yes | 1052 | Extended | OK |
| 3 | C161117 | C112,C114,C116,... (5) | 100 nF 10% 100 V X7R 0603 / GCJ188R72A104KA01D | GCJ188R72A104KA01D / Murata Electroni / 0603 | yes | 55672 | Extended | OK |
| 4 | C354362 | C113 (1) | 1 uF 10% 100 V X7R 1206 / GCJ31CR72A105KA01L | GCJ31CR72A105KA01L / Murata Electroni / 1206 | yes | 9412 | Extended | OK |
| 5 | C105526 | C115,C129 (2) | 470 nF 10% 16 V X7R 0603 / CL10B474KO8NNNC | CL10B474KO8NNNC / Samsung Electro- / 0603 | yes | 55423 | Extended | OK |
| 6 | C14663 | C118,C119 (2) | 100 nF 10% 25 V X7R 0603 / CC0603KRX7R9BB104 | CC0603KRX7R9BB104 / YAGEO / 0603 | yes | 37673050 | Basic | OK (part is 50 V; schematic asks 25 V) |
| 7 | C98195 | C120,C121 (2) | 4.7 uF 10% 25 V X7R 0805 / CL21B475KAFNNNE | CL21B475KAFNNNE / Samsung Electro- / 0805 | yes | 31688 | Extended | OK |
| 8 | C89632 | C122,C123,C124,C125 (4) | 10 uF 10% 50 V X7R 1206 (3.8 uF typ at 14.6 V) / CL31B106KBHNNNE | CL31B106KBHNNNE / Samsung Electro- / 1206 | yes | 148492 | Extended | OK |
| 9 | C189474 | C127,C128,C137,C138 (4) | 39 uF 20% 35 V polymer, 30 mohm, 8 x 6.9 mm / 35SVPF39M | 35SVPF39M / PANASONIC / SMD,D8xL6.9mm | yes | 986 | Extended | OK |
| 10 | C15725 | C130,C131 (2) | 100 nF 10% 100 V X7R 0603 / CL10B104KC8NNNC | CL10B104KC8NNNC / Samsung Electro- / 0603 | yes | 376562 | Extended | OK |
| 11 | C14663 | C135 (1) | 100 nF 10% 10 V X7R 0603 / CC0603KRX7R9BB104 | CC0603KRX7R9BB104 / YAGEO / 0603 | yes | 37673050 | Basic | OK (part is 50 V; schematic asks 10 V) |
| 12 | C1525 | C139,C142,C143,... (14) | 100 nF 16 V X7R 0402 / CL05B104KO5NNNC | CL05B104KO5NNNC / Samsung Electro- / 0402 | yes | 35953706 | Basic | OK |
| 13 | C161115 | C147,C153,C308,... (19) | 0.1 uF 50 V X7R 0603 / GCJ188R71H104KA12D | GCJ188R71H104KA12D / Murata Electroni / 0603 | yes | 65223 | Extended | OK |
| 14 | C161117 | C148,C149 (2) | 0.1 uF 100 V X7R 0603 / GCJ188R72A104KA01D | GCJ188R72A104KA01D / Murata Electroni / 0603 | yes | 55672 | Extended | OK |
| 15 | C77572 | C306,C307,C326,... (8) | 0.47 uF 50 V X7R 0603 / 0603B474K500NT | 0603B474K500NT / FH (Guangdong Fe / 0603 | yes | 66444 | Extended | OK |
| 16 | C354388 | C309,C329,C413,C443 (4) | 0.22 uF 50 V X7R 0603 / GCJ188R71H224KA01D | GCJ188R71H224KA01D / Murata Electroni / 0603 | yes | 5872 | Extended | OK |
| 17 | C1525 | C469,C502,C507 (3) | 0.1 uF 16 V X7R 0402 / CL05B104KO5NNNC | CL05B104KO5NNNC / Samsung Electro- / 0402 | yes | 35953706 | Basic | OK |
| 18 | C14663 | C501,C1013 (2) | 0.1 uF 50 V X7R 0603 / CC0603KRX7R9BB104 | CC0603KRX7R9BB104 / YAGEO / 0603 | yes | 37673050 | Basic | OK |
| 19 | C86286 | C1001 (1) | 150 pF 50 V C0G 0402 / CL05C151JB5NNNC | CL05C151JB5NNNC / Samsung Electro- / 0402 | yes | 9776 | Extended | OK |
| 20 | C21397 | C1002,C1003,C1004,C1005 (4) | 22 uF 25 V X7R 1210 / GRM32ER71E226KE15L | GRM32ER71E226KE15L / Murata Electroni / 1210 | yes | 68000 | Extended | OK |
| 21 | C307331 | C1006,C1011,C1017 (3) | 0.1 uF 50 V X7R 0402 / CL05B104KB54PNC | CL05B104KB54PNC / Samsung Electro- / 0402 | yes | 21745966 | Basic | OK |
| 22 | C89632 | C1007,C1008,C1009,... (5) | 10 uF 50 V X7R 1206 / CL31B106KBHNNNE | CL31B106KBHNNNE / Samsung Electro- / 1206 | yes | 148492 | Extended | OK |
| 23 | C107020 | C1012 (1) | 47 nF 10% 25 V X7R 0402 / CC0402KRX7R8BB473 | CC0402KRX7R8BB473 / YAGEO / 0402 | yes | 261927 | Extended | OK |
| 24 | C29936 | C1018 (1) | 1.0 uF 10% 25 V X7R 0603 / CL10B105KA8NNNC | CL10B105KA8NNNC / Samsung Electro- / 0603 | yes | 5173151 | Extended | OK |
| 25 | C161116 | C1201,C1212 (2) | 22 nF 50 V X7R 0603 / GCJ188R71H223KA01D | GCJ188R71H223KA01D / Murata Electroni / 0603 | yes | 11788 | Extended | OK |
| 26 | C161115 | C1202,C1203 (2) | 100 nF 50 V X7R 0603 / GCJ188R71H104KA12D | GCJ188R71H104KA12D / Murata Electroni / 0603 | yes | 65223 | Extended | OK |
| 27 | C15195 | C1204 (1) | 10 nF 50 V X7R 0402 / CL05B103KB5NNNC | CL05B103KB5NNNC / Samsung Electro- / 0402 | yes | 5225544 | Basic | OK |
| 28 | C95841 | C1402 (1) | 10 uF 16 V X7R 0805 / CL21B106KOQNNNE | CL21B106KOQNNNE / Samsung Electro- / 0805 | yes | 289392 | Extended | OK |
| 29 | C347536 | C1403 (1) | 150 uF 20% 10 V tantalum-polymer, 7343 (D3L) 2.8 mm high / 10TPB150ML | 10TPB150ML / PANASONIC / 2917 | yes | 51 | Extended | OK; JLC stock 51; MSL 3 |
| 30 | C179426 | D101,D102,D110,... (5) | Schottky 1 A, 100 V, SOD-123W / PMEG10010ELRX | PMEG10010ELRX / Nexperia / SOD-123W | yes | 20473 | Extended | OK |
| 31 | C19077401 | D105 (1) | 5.1 V zener (4.8 to 5.4 V at 5 mA), 500 mW, SOD-123 / BZT52C5V1 | BZT52C5V1 / hongjiacheng / SOD-123 | yes | 1995581 | Preferred | MINOR m2: live 350 mW, schematic says 500 mW |
| 32 | C21107 | D106,D109,D1202 (3) | Schottky 30 V 200 mA, SOD-323 / BAT54HT1G | BAT54HT1G / onsemi / SOD-323 | yes | 105997 | Extended | OK |
| 33 | C19077401 | D108 (1) | 5.1 V zener, 500 mW, SOD-123 / BZT52C5V1 | BZT52C5V1 / hongjiacheng / SOD-123 | yes | 1995581 | Preferred | MINOR m2: live 350 mW, schematic says 500 mW |
| 34 | C522701 | D201,D204 (2) | 5.0SMDJ54CA/TR13 / 5.0SMDJ54CA/TR13 | 5.0SMDJ54CA/TR13 / Brightking / SMC(DO-214AB) | yes | 2904 | Extended | OK |
| 35 | C43491 | D202 (1) | BZT52C12 / BZT52C12 | BZT52C12 / Jiangsu Changjin / SOD-123 | yes | 180071 | Extended | OK |
| 36 | C8661 | D203,D402,D432 (3) | 200 V 200 mA switching diode, SOT23 / BAS21,215 | BAS21,215 / Nexperia / SOT-23 | yes | 55395 | Extended | OK |
| 37 | C522701 | D205 (1) | 5.0SMDJ54CA, 54 V stand-off, VBR 60.0 to 66.3 V, VC 87.1 V / 5.0SMDJ54CA/TR13 | 5.0SMDJ54CA/TR13 / Brightking / SMC(DO-214AB) | yes | 2904 | Extended | OK |
| 38 | C522700 | D206 (1) | 5.0SMDJ54A, 54 V stand-off, VBR 60.0 to 66.3 V, VC 87.1 V  / 5.0SMDJ54A/TR13 | 5.0SMDJ54A/TR13 / Brightking / SMC(DO-214AB) | yes | 152 | Extended | OK; JLC stock 152 |
| 39 | C895434 | D207 (1) | 100 V 12 A Schottky, TO-277 (two anode pads, cathode tab) / FSV12100V | FSV12100V / onsemi / TO-277-3L | yes | 901 | Extended | OK; D107 (same part, fitted) MISSING from this line: B1 |
| 40 | C310106 | D301 (1) | SMDJ16A / SMDJ16A | SMDJ16A / Brightking / SMC(DO-214AB) | yes | 2678 | Extended | OK |
| 41 | C310106 | D306,D326,D401,D431 (4) | 16 V stand-off, 26.0 V clamp at 115.4 A, 3 kW 10/1000 us,  / SMDJ16A | SMDJ16A / Brightking / SMC(DO-214AB) | yes | 2678 | Extended | OK |
| 42 | C69324 | D403,D404,D433,D434 (4) | PESD24VL1BA,115 / PESD24VL1BA,115 | PESD24VL1BA,115 / Nexperia / SOD-323 | yes | 19110 | Extended | OK |
| 43 | C22452 | D1201 (1) | Schottky 40 V 5 A, IFSM 120 A, SMA / SS54 | SS54 / MDD(Microdiode S / SMA(DO-214AC) | yes | 1132390 | Basic | OK |
| 44 | C310106 | D1204 (1) | unidirectional TVS 3 kW, SMC; stand-off 16.0 V, breakdown  / SMDJ16A | SMDJ16A / Brightking / SMC(DO-214AB) | yes | 2678 | Extended | OK |
| 45 | C21107 | D1205 (1) | 30 V 200 mA Schottky, SOD-323 / BAT54HT1G | BAT54HT1G / onsemi / SOD-323 | yes | 105997 | Extended | OK |
| 46 | C7519 | D1401 (1) | USBLC6-2SC6 / USBLC6-2SC6 | USBLC6-2SC6 / STMicroelectroni / SOT-23-6L | yes | 1742 | Extended | OK |
| 47 | C84374 | D1701,D1702,D1703,D1704 (4) | PESD5V0S1BL,315 / PESD5V0S1BL,315 | PESD5V0S1BL,315 / Nexperia / DFN1006-2 | yes | 60628 | Extended | OK |
| 48 | C44479 | F201 (1) | 10 A, 125 V, NANO2 451 series, SMD, 5.6 mohm cold / 0451010.MRL | 0451010.MRL / Littelfuse / 2410 | yes | 35697 | Extended | OK |
| 49 | C21189 | R129,R130,R131,... (7) | 0R 0603 / 0603WAF0000T5E | 0603WAF0000T5E / UNI-ROYAL(Uniroy / 0603 | yes | 13270406 | Basic | OK; JP102 (same part, fitted) MISSING from this line: B1 |
| 50 | C840531 | L101 (1) | 10 uH 20%, Isat 15.5 A, Irms 10 A / SRP1265A-100M | SRP1265A-100M / BOURNS / SMD,13.5x12.5mm | yes | 1447 | Extended | OK |
| 51 | C408483 | L1001 (1) | 3.3 uH 20 %, Isat 12.8 A, 11.8 mohm max, 4.0 mm high / MWSA1004S-3R3MT | MWSA1004S-3R3MT / Sunlord / SMD,11x10mm | yes | 1568 | Extended | OK; LCSC retail stock not reported, JLC 1568 |
| 52 | C3278731 | Q101,Q102,Q103,Q104 (4) | 100 V 8.5 mohm at 4.5 V / BSC070N10LS5ATMA1 | BSC070N10LS5ATMA1 / Infineon Technol / TDSON-8 | yes | 1129 | Extended | OK |
| 53 | C551589 | Q105,Q110,Q111,... (10) | 60 V logic-level N-FET, VGSth 1.5 V max, 5 ohm max at 2.5  / NX138BKVL | NX138BKVL / Nexperia / TO-236AB | yes | 9980 | Extended | OK |
| 54 | C3278731 | Q108,Q109 (2) | 100 V 7.0 mohm max at 10 V / BSC070N10LS5ATMA1 | BSC070N10LS5ATMA1 / Infineon Technol / TDSON-8 | yes | 1129 | Extended | OK |
| 55 | C3278731 | Q201 (1) | BSC070N10LS5ATMA1 / BSC070N10LS5ATMA1 | BSC070N10LS5ATMA1 / Infineon Technol / TDSON-8 | yes | 1129 | Extended | OK |
| 56 | C179626 | Q305,Q306,Q307,... (16) | 60 V, 6.1 mohm max at 10 V, DFN5 5 x 6 (SO-8FL) / NTMFS5C670NLT1G | NTMFS5C670NLT1G / onsemi / SO-8FL | yes | 28900 | Extended | OK |
| 57 | C2760081 | Q1001 (1) | 40 V, 1.9 mohm max at 4.5 V, TDSON-8 / BSC014N04LS | BSC014N04LS / Infineon Technol / TDSON-8FL | yes | 4907 | Extended | OK |
| 58 | C844899 | R101 (1) | 2 mohm 1% 2512 1 W / WSL25122L000FEA | WSL25122L000FEA / Vishay Intertech / 2512 | yes | 5971 | Extended | OK |
| 59 | C844900 | R102 (1) | 5 mohm 1% 2512 1 W / WSL25125L000FEA | WSL25125L000FEA / Vishay Intertech / 2512 | yes | 7863 | Extended | OK |
| 60 | C844675 | R103,R104,R105,... (5) | 10R 1% 0603 / TNPW060310R0BEEA | TNPW060310R0BEEA / Vishay Intertech / 0603 | yes | 20860 | Extended | OK (0.1 % thin film; schematic asks 1 %) |
| 61 | C511360 | R107 (1) | 1M 0.1% 1206, working voltage >= 100 V / TNPW12061M00BEEA | TNPW12061M00BEEA / Vishay Intertech / 1206 | yes | 34686 | Extended | OK on value; the 100 V working voltage is not in the live record |
| 62 | C2089521 | R108 (1) | 130k 0.1% 0603 / TNPW0603130KBEEA | TNPW0603130KBEEA / Vishay Intertech / 0603 | yes | 4289 | Extended | OK |
| 63 | C728586 | R109 (1) | 26.1k 0.1% 0603 / RT0603BRD0726K1L | RT0603BRD0726K1L / YAGEO / 0603 | yes | 8383 | Extended | OK |
| 64 | C515724 | R110 (1) | 249k 0.1% 0805 / ARG05BTC2493 | ARG05BTC2493 / Viking Tech / 0805 | yes | 4912 | Extended | OK |
| 65 | C861325 | R111 (1) | 32.0k 0.1% 0603 / RT0603BRD0732KL | RT0603BRD0732KL / YAGEO / 0603 | yes | 785 | Extended | OK |
| 66 | C23076 | R112 (1) | 523k 1% 0603 / 0603WAF5233T5E | 0603WAF5233T5E / UNI-ROYAL(Uniroy / 0603 | yes | 38424 | Extended | OK |
| 67 | C1870059 | R113 (1) | 2.2k 1% 0603 / ERJ-UP3F2201V | ERJ-UP3F2201V / PANASONIC / 0603 | yes | 13 | Extended | OK on value; JLC stock 13, LCSC 0: m1 |
| 68 | C861143 | R114 (1) | 15.8k 0.1% 0603 / RT0603BRD0715K8L | RT0603BRD0715K8L / YAGEO / 0603 | yes | 3891 | Extended | OK |
| 69 | C861562 | R117 (1) | 7.15k 0.1% 0603 / RT0603BRD077K15L | RT0603BRD077K15L / YAGEO / 0603 | yes | 2471 | Extended | OK |
| 70 | C22870 | R118 (1) | 133k 1% 0603 / 0603WAF1333T5E | 0603WAF1333T5E / UNI-ROYAL(Uniroy / 0603 | yes | 26987 | Extended | OK |
| 71 | C23125 | R119,R144 (2) | 9.09k 1% 0603 / 0603WAF9091T5E | 0603WAF9091T5E / UNI-ROYAL(Uniroy / 0603 | yes | 47677 | Extended | OK |
| 72 | C33619 | R120 (1) | 226k 1% 0603 / 0603WAF2263T5E | 0603WAF2263T5E / UNI-ROYAL(Uniroy / 0603 | yes | 5052 | Extended | OK |
| 73 | C23162 | R122,R1201,R1202,... (5) | 4.7k 1% 0603 / 0603WAF4701T5E | 0603WAF4701T5E / UNI-ROYAL(Uniroy / 0603 | yes | 18643924 | Basic | OK |
| 74 | C22859 | R127 (1) | 10R 1% 0603 / 0603WAF100JT5E | 0603WAF100JT5E / UNI-ROYAL(Uniroy / 0603 | yes | 4263010 | Basic | OK |
| 75 | C17477 | R128 (1) | 0R 0805 / 0805W8F0000T5E | 0805W8F0000T5E / UNI-ROYAL(Uniroy / 0805 | yes | 4148912 | Basic | OK |
| 76 | C855138 | R141,R149,R420,R450 (4) | 2.2k 1% 1206 / AF1206FR-072K2L | AF1206FR-072K2L / YAGEO / 1206 | yes | 1230 | Extended | OK |
| 77 | C144090 | R142 (1) | 1.00M 1% 0603 / AF0603FR-071ML | AF0603FR-071ML / YAGEO / 0603 | yes | 13860 | Extended | OK |
| 78 | C31850 | R143,R1213 (2) | 22k 1% 0603 / 0603WAF2202T5E | 0603WAF2202T5E / UNI-ROYAL(Uniroy / 0603 | yes | 1725690 | Basic | OK |
| 79 | C22894 | R145 (1) | 182k 1% 0603 / 0603WAF1823T5E | 0603WAF1823T5E / UNI-ROYAL(Uniroy / 0603 | yes | 13184 | Extended | OK |
| 80 | C728583 | R146 (1) | 16.2k 0.1% 0603 / RT0603BRD0716K2L | RT0603BRD0716K2L / YAGEO / 0603 | yes | 752 | Extended | OK |
| 81 | C861156 | R147 (1) | 16.9k 0.1% 0603 / RT0603BRD0716K9L | RT0603BRD0716K9L / YAGEO / 0603 | yes | 21326 | Extended | OK |
| 82 | C728587 | R148 (1) | 26.7k 0.1% 0603 / RT0603BRD0726K7L | RT0603BRD0726K7L / YAGEO / 0603 | yes | 8948 | Extended | OK |
| 83 | C144107 | R150,R155,R158,... (8) | 47k 1% 0603 / AF0603FR-0747KL | AF0603FR-0747KL / YAGEO / 0603 | yes | 40581 | Extended | OK |
| 84 | C23345 | R152,R153 (2) | 22R 1% 0603 / 0603WAF220JT5E | 0603WAF220JT5E / UNI-ROYAL(Uniroy / 0603 | yes | 5883174 | Basic | OK |
| 85 | C23056 | R154 (1) | 44.2k 1% 0603 / 0603WAF4422T5E | 0603WAF4422T5E / UNI-ROYAL(Uniroy / 0603 | yes | 149841 | Extended | OK |
| 86 | C23213 | R156,R157,R168,R169 (4) | 6.8M 1% 0603 / 0603WAF6804T5E | 0603WAF6804T5E / UNI-ROYAL(Uniroy / 0603 | yes | 4592 | Extended | OK |
| 87 | C22970 | R159 (1) | 280k 1% 0603 / 0603WAF2803T5E | 0603WAF2803T5E / UNI-ROYAL(Uniroy / 0603 | yes | 128399 | Extended | OK |
| 88 | C861097 | R164 (1) | 124k 0.1% 0603 / RT0603BRD07124KL | RT0603BRD07124KL / YAGEO / 0603 | yes | 9550 | Extended | OK |
| 89 | C844890 | R165 (1) | 10.0k 0.1% 0603 / TNPW060310K0BEEA | TNPW060310K0BEEA / Vishay Intertech / 0603 | yes | 73922 | Extended | OK |
| 90 | C144081 | R171 (1) | 10.0k 1% 0603 / AF0603FR-0710KL | AF0603FR-0710KL / YAGEO / 0603 | yes | 250971 | Extended | OK |
| 91 | C22866 | R172 (1) | 12.7k 1% 0603 / 0603WAF1272T5E | 0603WAF1272T5E / UNI-ROYAL(Uniroy / 0603 | yes | 33549 | Extended | OK |
| 92 | C183030 | R173,R177,R178 (3) | 100k 1% 0603 / AF0603FR-07100KL | AF0603FR-07100KL / YAGEO / 0603 | yes | 2698 | Extended | OK |
| 93 | C25744 | R174,R175,R314,... (10) | 10k 1% 0402 / 0402WGF1002TCE | 0402WGF1002TCE / UNI-ROYAL(Uniroy / 0402 | yes | 34462409 | Basic | OK |
| 94 | C861208 | R179 (1) | 1.82k 0.1% 0603 / RT0603BRD071K82L | RT0603BRD071K82L / YAGEO / 0603 | yes | 19791 | Extended | OK |
| 95 | C6463123 | R180,R429,R459 (3) | 2.7k 1% 0402 / AF0402FR-072K7L | AF0402FR-072K7L / YAGEO / 0402 | yes | 18642 | Extended | OK |
| 96 | C861538 | R181 (1) | 6.81k 0.1% 0603 / RT0603BRD076K81L | RT0603BRD076K81L / YAGEO / 0603 | yes | 13006 | Extended | OK |
| 97 | C144090 | R183,R184,R185,... (5) | 1M 1% 0603 / AF0603FR-071ML | AF0603FR-071ML / YAGEO / 0603 | yes | 13860 | Extended | OK |
| 98 | C3960492 | R201 (1) | 100k 1% 1206, working voltage >= 100 V / CRCW1206100KFKEAHP | CRCW1206100KFKEAHP / Vishay Intertech / 1206 | yes | 14914 | Extended | OK on value; the 100 V working voltage is not in the live record |
| 99 | C22935 | R202 (1) | 1M 1% 0603 / 0603WAF1004T5E | 0603WAF1004T5E / UNI-ROYAL(Uniroy / 0603 | yes | 5769796 | Basic | OK |
| 100 | C23182 | R203,R1206 (2) | 47R 1% 0603 / 0603WAF470JT5E | 0603WAF470JT5E / UNI-ROYAL(Uniroy / 0603 | yes | 802630 | Basic | OK |
| 101 | C844913 | R317,R337,R423,R453 (4) | 5 mohm 1% 2512 3 W, +/-110 ppm/C / WSLP25125L000FEA | WSLP25125L000FEA / Vishay Intertech / 2512 | yes | 5939 | Extended | OK |
| 102 | C144108 | R417,R447,R1208 (3) | 4.7k 1% 0603 / AF0603FR-074K7L | AF0603FR-074K7L / YAGEO / 0603 | yes | 6077 | Extended | OK |
| 103 | C144085 | R418,R448 (2) | 150k 1% 0603 / AF0603FR-07150KL | AF0603FR-07150KL / YAGEO / 0603 | yes | 4990 | Extended | OK |
| 104 | C2100515 | R419,R449 (2) | 33k 1% 0603 / AF0603FR-0733KL | AF0603FR-0733KL / YAGEO / 0603 | yes | 91511 | Extended | OK |
| 105 | C2075328 | R430,R460 (2) | 33.2k 1% 0603 / TNPW060333K2BEEA | TNPW060333K2BEEA / Vishay Intertech / 0603 | yes | 1652 | Extended | OK (0.1 % thin film; schematic asks 1 %) |
| 106 | C4175647 | R501 (1) | 1 mohm 1% 2512, 5 W at 70 C terminal temperature, +/-75 pp / CSS2H-2512R-1L00F | CSS2H-2512R-1L00F / BOURNS / 2512 | yes | 2160 | Extended | OK; JP101 / JP1002 / JP1201 (same part, fitted) MISSING from this line: B1; live TCR 50 ppm, comment says 75 |
| 107 | C844675 | R502,R503 (2) | 10 ohm 1% 0603 / TNPW060310R0BEEA | TNPW060310R0BEEA / Vishay Intertech / 0603 | yes | 20860 | Extended | OK (0.1 % thin film; schematic asks 1 %) |
| 108 | C2077241 | R1001 (1) | 10k 1% 0402 / RCA040210K0FKED | RCA040210K0FKED / Vishay Intertech / 0402 | yes | 27579 | Extended | OK |
| 109 | C723587 | R1002 (1) | 75.0k 0.1% 0603 / RT0603BRD0775KL | RT0603BRD0775KL / YAGEO / 0603 | yes | 141342 | Extended | OK |
| 110 | C95204 | R1003 (1) | 10.0k 0.1% 0603 / RT0603BRD0710KL | RT0603BRD0710KL / YAGEO / 0603 | yes | 1789996 | Extended | OK |
| 111 | C2599068 | R1004 (1) | 49.9R 1% 0402 / RK73H1ERTTP49R9F | RK73H1ERTTP49R9F / KOA Speer Elec / 0402 | yes | 17129 | Extended | OK |
| 112 | C144043 | R1005 (1) | 0R 0402 / AF0402JR-070RL | AF0402JR-070RL / YAGEO / 0402 | yes | 32366 | Extended | OK |
| 113 | C17168 | R1006 (1) | 0R 0402 / 0402WGF0000TCE | 0402WGF0000TCE / UNI-ROYAL(Uniroy / 0402 | yes | 14883291 | Basic | OK |
| 114 | C270654 | R1007 (1) | 10.7k 1% 0402 / 0402WGF1072TCE | 0402WGF1072TCE / UNI-ROYAL(Uniroy / 0402 | yes | 167771 | Extended | OK |
| 115 | C25741 | R1008 (1) | 100k 1% 0402 / 0402WGF1003TCE | 0402WGF1003TCE / UNI-ROYAL(Uniroy / 0402 | yes | 14359439 | Basic | OK |
| 116 | C11550 | R1020 (1) | 909R 1% 0402 / 0402WGF9090TCE | 0402WGF9090TCE / UNI-ROYAL(Uniroy / 0402 | yes | 7546 | Extended | OK |
| 117 | C19709 | R1022 (1) | 86.6k 1% 0402 / 0402WGF8662TCE | 0402WGF8662TCE / UNI-ROYAL(Uniroy / 0402 | yes | 16131 | Extended | OK |
| 118 | C62742 | R1023 (1) | 97.6k 1% 0402 / 0402WGF9762TCE | 0402WGF9762TCE / UNI-ROYAL(Uniroy / 0402 | yes | 49771 | Extended | OK |
| 119 | C23000 | R1204 (1) | 30.1k 1% 0603, anti-sulfur thick film (REL-004) / 0603WAF3012T5E | 0603WAF3012T5E / UNI-ROYAL(Uniroy / 0603 | yes | 54215 | Extended | MINOR m3: comment says anti-sulfur, 0603WAF is ordinary thick film |
| 120 | C22911 | R1205 (1) | 21.5k 1% 0603 / 0603WAF2152T5E | 0603WAF2152T5E / UNI-ROYAL(Uniroy / 0603 | yes | 35201 | Extended | OK |
| 121 | C144087 | R1207 (1) | 1.00k 1% 0603 / AF0603FR-071KL | AF0603FR-071KL / YAGEO / 0603 | yes | 123955 | Extended | OK |
| 122 | C22767 | R1212 (1) | 1.30k 1% 0603 / 0603WAF1301T5E | 0603WAF1301T5E / UNI-ROYAL(Uniroy / 0603 | yes | 303143 | Extended | OK |
| 123 | C26982 | R1401 (1) | 52.3k 1% 0402 / 0402WGF5232TCE | 0402WGF5232TCE / UNI-ROYAL(Uniroy / 0402 | yes | 526990 | Extended | OK |
| 124 | C25900 | R1402 (1) | 4.7k 1% 0402 / 0402WGF4701TCE | 0402WGF4701TCE / UNI-ROYAL(Uniroy / 0402 | yes | 11872252 | Basic | OK |
| 125 | C22775 | R1701 (1) | 100R 1% 0603 / 0603WAF1000T5E | 0603WAF1000T5E / UNI-ROYAL(Uniroy / 0603 | yes | 13813298 | Basic | OK |
| 126 | C25879 | R1703 (1) | 2.2k 1% 0402 / 0402WGF2201TCE | 0402WGF2201TCE / UNI-ROYAL(Uniroy / 0402 | yes | 3031202 | Basic | OK |
| 127 | C19272232 | U101 (1) | BQ25756RRVR / BQ25756RRVR | BQ25756RRVR / Texas Instrument / VQFN-36(5x6) | yes | 4859 | Extended | OK |
| 128 | C2862588 | U102,U104 (2) | TLV7022DDFR / TLV7022DDFR | TLV7022DDFR / Texas Instrument / TSOT-23-8 | yes | 3419 | Extended | OK |
| 129 | C3215600 | U105,U304,U324,... (5) | LM74800QDRRRQ1 / LM74800QDRRRQ1 | LM74800QDRRRQ1 / Texas Instrument / SON-12(3x3) | yes | 2909 | Extended | OK |
| 130 | C201698 | U106 (1) | TCA9517ADGKR / TCA9517ADGKR | TCA9517ADGKR / Texas Instrument / VSSOP-8-0.65mm | yes | 14076 | Extended | OK |
| 131 | C2941042 | U302,U303,U322,... (9) | LM74700QDBVRQ1 / LM74700QDBVRQ1 | LM74700QDBVRQ1 / Texas Instrument / SOT-23-6 | yes | 6396 | Extended | OK |
| 132 | C37593 | U465 (1) | 16-bit, 4 inputs, VSSOP-10 (DGS) / ADS1115IDGSR | ADS1115IDGSR / Texas Instrument / VSSOP-10 | yes | 62211 | Extended | OK |
| 133 | C2864837 | U501 (1) | INA237AIDGSR / INA237AIDGSR | INA237AIDGSR / Texas Instrument / VSSOP-10-0.5mm | yes | 9617 | Extended | OK |
| 134 | C3687526 | U502 (1) | PAC1954T-E/4MX / PAC1954T-E/4MX | PAC1954T-E/4MX / Microchip Tech / VQFN-16(3x3) | yes | 466 | Extended | OK; JLC stock 466; MSL 3 |
| 135 | C22428366 | U1001 (1) | TPS56837RPAR / TPS56837RPAR | TPS56837RPAR / Texas Instrument / VQFN-HR-10(3x3) | yes | 9305 | Extended | OK |
| 136 | C22394341 | U1201 (1) | BTG7016A-1EPW / BTG7016A-1EPW | BTG7016A1EPWXUMA1 / Infineon Technol / TSDSO-14 | yes | 70 | Extended | OK (live MPN is the ordering code of the same part); JLC stock 70; MSL 3 |
| 137 | C55266 | U1401 (1) | TPS2553DBVR / TPS2553DBVR | TPS2553DBVR / Texas Instrument / SOT-23-6 | yes | 17225 | Extended | OK |

Twelve LCSC numbers sit on two or three lines each because the schematic value text differs (C161117, C14663, C89632, C1525, C161115, C19077401, C21107, C522701, C310106, C3278731, C844675, C144090). Same part each time; harmless; JLC charges the extended fee once per number.

Lookups that failed or returned found = false: none. Parts whose live package does not fit the footprint name: none (2917 = 7343 metric; DFN1006-2 = SOD-882; SO-8FL = DFN-5 5 x 6; VSSOP-10 = KiCad TSSOP-10 3 x 3 mm; TSOT-23-8 = SOT-23-8; 2410 = NANO2).

### 4.2 Stock and class (5 assembled; 10 in brackets)

- Distinct LCSC numbers in the BOM: 121. Basic 19, Preferred 1 (C19077401), Extended 101.
- Extended fee estimate on Economic PCBA: 101 x $3 = $303 (JLC FAQ: "Extended components cost $3 each", jlcpcb.com/help/article/pcb-assembly-faqs; Preferred parts are exempt there). With C388903 added by the B1 fix: 102, $306. With the four GH numbers of M2: 106, $318.
- Lines with zero JLC assembly stock: none.
- Lines with too little stock at 5 boards (quantity x 5 + attrition): none. At 10 boards: C1870059 (R113), need 14, stock 13.
- Lines under 500 in stock: C1870059 13 (LCSC retail 0); C347536 51; C22394341 70; C522700 152; C3687526 466.
- Next lowest: C728583 752, C861325 785, C895434 901 (needs 10 [20] after B1), C189474 986 (needs 20 [40]), C542593 1052 (needs 40 [80]), C3278731 1129 (needs 35 [70]).
- Minimum order above the need: 49 lines have a JLC minimum of 15 or 20 pieces against a need of 11 to 18 (0402 / 0603 passives). Cost is cents. No line has a minimum that blocks the order.
- Parts added by the B1 fix (live today): C388903 GCJ32DR72A225KA01L, Extended, JLC 1971, minimum 2; C4177 0603WAF1801T5E, Basic, 526,803.
- Standard-only or special handling: 15 part pages read on jlcpcb.com/partdetail (C542593, C189474, C347536, C19272232, C22428366, C22394341, C3687526, C84374, C3215600, C408483, C4175647, C840531, C3278731, C161690, C293510). All say "PCBA Type: Economic and Standard". C293510 says "Assembly Type: Wave Soldering" (through-hole). The other 106 numbers were not read: UNVERIFIED for those.
- Hand-fit items: Keystone 3557-2, LCSC C352820: JLC 0, LCSC 0 (live today; matches ORDER_NOTES). DigiKey 36-3557-2-ND stock: not confirmed (a search today returned no live count; one cached DigiKey page shows a 14 week factory lead time). Littelfuse 0891010.NXS, C3661987: JLC / LCSC 1325, "10A 1kA@58V 58V 7.59mOhm"; need 24 (4 per board x 5 boards = 20, plus 4 spare).

### 4.3 Every reference that is not in the BOM (131 of 460 footprints)

DNP by design (20). None is in the BOM or CPL.

| Ref | What it is | Nets | Leaving it off is |
|---|---|---|---|
| C132, C133 | 33 pF 100 V snubber capacitors, placeholder value, no LCSC | CHG_SNB1 / CHG_SNB2 to GND | right: snubbers are tuned on the bench |
| R135, R136 | 3.3R 1206 snubber resistors, placeholder | CHG_SW1 / CHG_SW2 to the snubber nodes | right, same reason |
| D103, D104 | FSV12100V Schottky across the low-side FET (SW1 to GND) and SW2 to CHG_OUT | charger bridge | right: optional parallel diodes; the FET body diodes carry the dead time |
| C134, R137 | 100 nF and 1.8 k filter on the ICHG pin | CHG_ICHG_N, CHG_ICHG_RC | right: a series RC to GND with both parts off is simply absent |
| C136, R139 | 2.2 uF and 10R input damping leg | PV_POS, CHG_VIN_DAMP | right: D-077 keeps them DNP |
| R140, R151 | 10 k bench stand-ins for the pack NTCs | CHG_TS_LEAD / CHG_TS2_LEAD to GND | right, and necessary: fitted, they would sit in parallel with the real NTC |
| C1211, R1229 | 22 uF + 0.22R damper on the Starlink output, placeholder | SL_OUT, SL_DAMP | right: placeholder values |
| JP103, JP104 | 1 mohm fallback strips CHG_BUS to PK_A1 / VBAT_SYS | bypass the pack path | right, and necessary: fitted, they bypass the OVP and ideal-diode stages |
| JP302, JP322, JP401, JP431 | 1 mohm fallback strips pack / dock to BAT_BANK | bypass the isolation stages | right, and necessary, same reason |

Note: R137 (DNP) and R138 (fitted) share one BOM group, as do D103 / D104 (DNP) and D107 (fitted), and C136 (DNP) and the nine fitted 2.2 uF. That is how B1 happened.

Copper only, no part (77): FID1 to FID3 (fiducials); H13 to H20 (M3 mounting holes); NT301, NT302, NT321, NT322, NT401, NT402, NT431, NT432 (net ties); 53 SMD test pads (TP101 to TP110, TP113 to TP121, TP201, TP202, TP302, TP305, TP307 to TP310, TP327 to TP330, TP401, TP404 to TP407, TP431, TP434 to TP437, TP501, TP1002 to TP1005, TP1201, TP1203 to TP1205, TP1401 to TP1403); 5 drilled two-pad wire positions (TP111, TP112, TP203, TP1001, TP1202: 5.08 mm pitch, 1.3 mm holes, left empty).

Hand-fit and listed in ORDER_NOTES with a source and quantity (4): F301, F321, F401, F431 (Keystone 3557-2, DigiKey 36-3557-2-ND, 4 per board + 2) and their fuses (0891010.NXS, C3661987, 4 per board + 4).

Hand-fit and named in ORDER_NOTES, but with no usable source or quantity (6): J201 (Molex 39-30-1060), J301, J321 (39-30-1040, C293510), J401, J431 (39-30-1020, C240832), J1001 (Molex 43045-2001). See M2.

Needed, fitted, and in neither the BOM nor the hand-fit table (24): the 15 parts of B1; J101, J102, J402, J432, J1401, J1402, J1701 (SMT GH headers); J1201 (JST VH); JP1001 (2-pin service header; the board works without it). See B1 and M2.

20 + 77 + 4 + 6 + 24 = 131.

### 4.4 CPL check

| Check | Result |
|---|---|
| Rows | 329, one per BOM ref, no extra, no duplicate |
| Columns | Designator, Mid X, Mid Y, Layer, Rotation (JLC's names) |
| Units | mm, written as "204.720000mm" |
| Side | all Top; all 460 footprints are on F |
| Position | equals the footprint anchor in `footprints.json` for all 329 (difference 0.0000 mm), Y negated |
| Origin | absolute page origin, the same as the Gerbers and the drill files (see section 2) |
| Rotation | equals the KiCad footprint rotation for all 329; no correction applied by `scripts/jlc_bom_cpl.py` |
| Anchor against body centre | DFN-5 (16 FETs): the anchor is 0.93 mm from the body centre, but it is JLC's own library origin (0.00 mm difference), so the CPL point is the one JLC's footprint expects. TO-277A: the board anchor is 0.8 to 1.0 mm from JLC's library origin (M1). GH BM02B: 0.27 mm. All others within 0.1 mm |
| Completeness | FAIL: 15 fitted SMD parts absent (B1); 7 SMT headers absent (M2) |

### 4.5 Rotations

#### E1. Where pin 1, the cathode or the + terminal must be, for every polarised or multi-pin part

Pad positions come from `footprints.json` (the board), not from the rotation number. Compass is from the part centre, seen from the top; N is the top edge of the board in KiCad. Coordinates are in the CPL frame. "NOT IN CPL" marks parts that B1 / M2 say are missing. Silk marks come from the footprint graphics in the board file.

Parts that do not care about orientation: the bidirectional TVS D201, D204, D205 (5.0SMDJ54CA), D403, D404, D433, D434 (PESD24VL1BA), D1701 to D1704 (PESD5V0S1BL); the inductors L101 and L1001 (no polarity; a dot on the part body, if any, is not used); fuse F201; all 2512 shunts and strips (R101, R102, R317, R337, R423, R453, R501, JP101, JP1002, JP1201: the Kelvin pads are symmetric).

| Ref | Part | Package (footprint) | X, Y (CPL, mm) | CPL rot | Pin 1 / cathode / + must be (as seen from the top) | On silk | Rotation to add so JLC's library part lands this way (derived, see E3) |
|---|---|---|---|---|---|---|---|
| C101 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 204.72, -73.22 | 90 | + (pad 1): S at (204.72, -76.94) | mark at (206.63, -76.62), SE of centre, 1.9 mm from that pad | 0 |
| C102 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 204.72, -60.66 | -90 | + (pad 1): N at (204.72, -56.94) | mark at (202.81, -57.26), NW of centre, 1.9 mm from that pad | 0 |
| C103 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 204.72, -48.10 | 90 | + (pad 1): S at (204.72, -51.82) | mark at (206.63, -51.50), SE of centre, 1.9 mm from that pad | 0 |
| C104 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 195.56, -73.22 | -90 | + (pad 1): N at (195.56, -69.50) | mark at (193.65, -69.82), NW of centre, 1.9 mm from that pad | 0 |
| C105 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 186.60, -73.22 | -90 | + (pad 1): N at (186.60, -69.50) | mark at (184.69, -69.82), NW of centre, 1.9 mm from that pad | 0 |
| C106 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 177.64, -73.22 | -90 | + (pad 1): N at (177.64, -69.50) | mark at (175.73, -69.82), NW of centre, 1.9 mm from that pad | 0 |
| C107 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 168.68, -73.22 | -90 | + (pad 1): N at (168.68, -69.50) | mark at (166.77, -69.82), NW of centre, 1.9 mm from that pad | 0 |
| C127 | 35SVPF39M | CP_Elec_8x6.9 | 159.80, -72.74 | -90 | + (pad 1): N at (159.80, -69.27) | outline longer / closed on the N side (no dot) | 0 |
| C128 | 35SVPF39M | CP_Elec_8x6.9 | 139.26, -54.50 | 90 | + (pad 1): S at (139.26, -57.98) | outline longer / closed on the S side (no dot) | 0 |
| C137 | 35SVPF39M | CP_Elec_8x6.9 | 151.00, -72.74 | -90 | + (pad 1): N at (151.00, -69.27) | outline longer / closed on the N side (no dot) | 0 |
| C138 | 35SVPF39M | CP_Elec_8x6.9 | 139.26, -66.10 | 90 | + (pad 1): S at (139.26, -69.58) | outline longer / closed on the S side (no dot) | 0 |
| C160 | 100SXV15M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 204.72, -35.54 | -90 | + (pad 1): N at (204.72, -31.82) | mark at (202.81, -32.14), NW of centre, 1.9 mm from that pad | 0 |
| C1403 | 10TPB150ML | CP_EIA-7343-31_Kemet-D | 36.16, -119.50 | 0 | + (pad 1): W at (33.04, -119.50) | outline longer / closed on the W side (no dot) | 0 |
| D101 | PMEG10010ELRX | Nexperia_CFP3_SOD-123W | 179.17, -40.91 | 0 | cathode (pad 1): W at (177.77, -40.91) | outline longer / closed on the W side (no dot) | 0 |
| D102 | PMEG10010ELRX | Nexperia_CFP3_SOD-123W | 166.08, -39.94 | 180 | cathode (pad 1): E at (167.48, -39.94) | outline longer / closed on the E side (no dot) | 0 |
| D105 | BZT52C5V1 | D_SOD-123 | 192.25, -31.45 | -90 | cathode (pad 1): N at (192.25, -29.80) | outline longer / closed on the N side (no dot) | 0 |
| D106 | BAT54HT1G | D_SOD-323_onsemi_477-02 | 195.57, -40.69 | -90 | cathode (pad 1): N at (195.57, -39.57) | outline longer / closed on the N side (no dot) | 0 |
| D107 | FSV12100V | TO-277A | 119.60, -28.93 | -90 (NOT IN CPL) | cathode (pad 3): W at (118.56, -28.93) | mark at (122.93, -26.79), NE of centre, 4.9 mm from that pad | +90, and centre 0.82 mm off |
| D108 | BZT52C5V1 | D_SOD-123 | 136.03, -24.84 | 90 | cathode (pad 1): S at (136.03, -26.49) | outline longer / closed on the S side (no dot) | 0 |
| D109 | BAT54HT1G | D_SOD-323_onsemi_477-02 | 133.43, -25.59 | 90 | cathode (pad 1): S at (133.43, -26.70) | outline longer / closed on the S side (no dot) | 0 |
| D110 | PMEG10010ELRX | Nexperia_CFP3_SOD-123W | 178.30, -31.68 | 0 | cathode (pad 1): W at (176.90, -31.68) | outline longer / closed on the W side (no dot) | 0 |
| D111 | PMEG10010ELRX | Nexperia_CFP3_SOD-123W | 182.55, -34.19 | 0 | cathode (pad 1): W at (181.15, -34.19) | outline longer / closed on the W side (no dot) | 0 |
| D112 | PMEG10010ELRX | Nexperia_CFP3_SOD-123W | 182.55, -36.44 | 0 | cathode (pad 1): W at (181.15, -36.44) | outline longer / closed on the W side (no dot) | 0 |
| D201 | 5.0SMDJ54CA/TR13 | D_SMC | 194.67, -128.45 | 90 | pad 1: S at (194.67, -131.85) | outline longer / closed on the S side (no dot); bidirectional: orientation does not matter | 0 |
| D202 | BZT52C12 | D_SOD-123 | 218.14, -144.80 | 90 | cathode (pad 1): S at (218.14, -146.45) | outline longer / closed on the S side (no dot) | 0 |
| D203 | BAS21,215 | SOT-23 | 223.45, -141.97 | 90 | cathode (pad 3): N at (223.45, -141.03) | mark at (223.23, -143.27), S of centre, 2.2 mm from that pad | +180 |
| D204 | 5.0SMDJ54CA/TR13 | D_SMC | 194.67, -118.45 | -90 | pad 1: N at (194.67, -115.05) | outline longer / closed on the N side (no dot); bidirectional: orientation does not matter | 0 |
| D205 | 5.0SMDJ54CA/TR13 | D_SMC | 204.39, -142.25 | -90 | pad 1: N at (204.39, -138.85) | outline longer / closed on the N side (no dot); bidirectional: orientation does not matter | 0 |
| D206 | 5.0SMDJ54A/TR13 | D_SMC | 194.67, -108.05 | -90 | cathode (pad 1): N at (194.67, -104.65) | outline longer / closed on the N side (no dot) | 0 |
| D207 | FSV12100V | TO-277A | 195.37, -98.90 | 0 | cathode (pad 3): S at (195.37, -99.94) | mark at (193.23, -95.57), NW of centre, 4.9 mm from that pad | +90, and centre 0.82 mm off |
| D301 | SMDJ16A | D_SMC | 84.15, -31.88 | 90 | cathode (pad 1): S at (84.15, -35.28) | outline longer / closed on the S side (no dot) | 0 |
| D306 | SMDJ16A | D_SMC | 93.01, -73.65 | 0 | cathode (pad 1): W at (89.61, -73.65) | outline longer / closed on the W side (no dot) | 0 |
| D326 | SMDJ16A | D_SMC | 72.41, -72.90 | 0 | cathode (pad 1): W at (69.01, -72.90) | outline longer / closed on the W side (no dot) | 0 |
| D401 | SMDJ16A | D_SMC | 126.20, -73.65 | 0 | cathode (pad 1): W at (122.80, -73.65) | outline longer / closed on the W side (no dot) | 0 |
| D402 | BAS21,215 | SOT-23 | 148.21, -84.40 | 0 | cathode (pad 3): E at (149.15, -84.40) | mark at (146.91, -84.19), W of centre, 2.2 mm from that pad | +180 |
| D403 | PESD24VL1BA,115 | D_SOD-323_onsemi_477-02 | 141.94, -87.22 | 0 | pad 1: W at (140.83, -87.22) | outline longer / closed on the W side (no dot); bidirectional: orientation does not matter | 0 |
| D404 | PESD24VL1BA,115 | D_SOD-323_onsemi_477-02 | 142.82, -89.19 | 0 | pad 1: W at (141.71, -89.19) | outline longer / closed on the W side (no dot); bidirectional: orientation does not matter | 0 |
| D431 | SMDJ16A | D_SMC | 49.21, -73.65 | 0 | cathode (pad 1): W at (45.81, -73.65) | outline longer / closed on the W side (no dot) | 0 |
| D432 | BAS21,215 | SOT-23 | 59.51, -103.33 | 0 | cathode (pad 3): E at (60.45, -103.33) | mark at (58.21, -103.11), W of centre, 2.2 mm from that pad | +180 |
| D433 | PESD24VL1BA,115 | D_SOD-323_onsemi_477-02 | 53.07, -107.21 | 0 | pad 1: W at (51.96, -107.21) | outline longer / closed on the W side (no dot); bidirectional: orientation does not matter | 0 |
| D434 | PESD24VL1BA,115 | D_SOD-323_onsemi_477-02 | 50.69, -105.25 | 0 | pad 1: W at (49.58, -105.25) | outline longer / closed on the W side (no dot); bidirectional: orientation does not matter | 0 |
| D1201 | SS54 | D_SMA | 109.64, -93.65 | -90 | cathode (pad 1): N at (109.64, -91.65) | outline longer / closed on the N side (no dot) | 0 |
| D1202 | BAT54HT1G | D_SOD-323_onsemi_477-02 | 110.42, -104.77 | 90 | cathode (pad 1): S at (110.42, -105.88) | outline longer / closed on the S side (no dot) | 0 |
| D1204 | SMDJ16A | D_SMC | 123.70, -96.85 | -90 | cathode (pad 1): N at (123.70, -93.45) | outline longer / closed on the N side (no dot) | 0 |
| D1205 | BAT54HT1G | D_SOD-323_onsemi_477-02 | 105.26, -98.47 | 0 | cathode (pad 1): W at (104.15, -98.47) | outline longer / closed on the W side (no dot) | 0 |
| D1401 | USBLC6-2SC6 | SOT-23-6 | 44.25, -111.05 | 90 | pad 1: SW at (43.30, -112.19) | mark at (42.58, -112.50), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| D1701 | PESD5V0S1BL,315 | D_SOD-882 | 49.94, -34.90 | 0 | pad 1: W at (49.59, -34.90) | outline longer / closed on the W side (no dot); bidirectional: orientation does not matter | 0 |
| D1702 | PESD5V0S1BL,315 | D_SOD-882 | 51.54, -34.90 | 0 | pad 1: W at (51.19, -34.90) | outline longer / closed on the W side (no dot); bidirectional: orientation does not matter | 0 |
| D1703 | PESD5V0S1BL,315 | D_SOD-882 | 53.14, -34.58 | 90 | pad 1: S at (53.14, -34.93) | outline longer / closed on the S side (no dot); bidirectional: orientation does not matter | 0 |
| D1704 | PESD5V0S1BL,315 | D_SOD-882 | 54.60, -32.30 | 90 | pad 1: S at (54.60, -32.65) | outline longer / closed on the S side (no dot); bidirectional: orientation does not matter | 0 |
| F201 | 0451010.MRL | Fuse_Littelfuse-NANO2-451_453 | 202.91, -131.52 | 180 | pad 1: E at (205.37, -131.52) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| J101 | BM02B-GHS-TBT | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.2 | 85.93, -98.45 | 0 (NOT IN CPL) | pad 1: SW at (85.31, -100.40) | symmetric outline, no polarity mark | +180 (if ever put in the CPL) |
| J102 | BM02B-GHS-TBT | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.2 | 85.93, -105.70 | 0 (NOT IN CPL) | pad 1: SW at (85.31, -107.65) | symmetric outline, no polarity mark | +180 (if ever put in the CPL) |
| J402 | BM02B-GHS-TBT | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.2 | 142.70, -82.80 | 0 (NOT IN CPL) | pad 1: SW at (142.07, -84.75) | symmetric outline, no polarity mark | +180 (if ever put in the CPL) |
| J432 | BM02B-GHS-TBT | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.2 | 54.00, -101.73 | 0 (NOT IN CPL) | pad 1: SW at (53.38, -103.68) | symmetric outline, no polarity mark | +180 (if ever put in the CPL) |
| J1401 | BM05B-GHS-TBT | JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.2 | 37.10, -112.30 | 0 (NOT IN CPL) | pad 1: SW at (34.60, -114.25) | symmetric outline, no polarity mark | not derived |
| J1402 | BM07B-GHS-TBT | JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.2 | 52.65, -112.30 | 0 (NOT IN CPL) | pad 1: SW at (48.90, -114.25) | symmetric outline, no polarity mark | not derived |
| J1701 | BM06B-GHS-TBT | JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.2 | 43.16, -32.30 | 0 (NOT IN CPL) | pad 1: SW at (40.03, -34.25) | symmetric outline, no polarity mark | not derived |
| JP101 | CSS2H-2512R-1L00F | R_Shunt_Bourns_CSS2H-2512_Kelvin | 136.81, -75.75 | -90 (NOT IN CPL) | pad 1: N at (136.81, -73.15) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| JP102 | 0603WAF0000T5E | R_0603_1608Metric | 171.41, -27.27 | -90 (NOT IN CPL) | pad 1: N at (171.41, -26.45) | symmetric outline, no polarity mark | not derived |
| JP1002 | CSS2H-2512R-1L00F | R_Shunt_Bourns_CSS2H-2512_Kelvin | 31.87, -147.79 | 90 (NOT IN CPL) | pad 1: S at (31.87, -150.39) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| JP1201 | CSS2H-2512R-1L00F | R_Shunt_Bourns_CSS2H-2512_Kelvin | 124.10, -89.90 | 180 (NOT IN CPL) | pad 1: E at (126.70, -89.90) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| L101 | SRP1265A-100M | IND-SMD_L12.6-W12.5-SRP1265A-220M | 171.80, -51.34 | 180 | pad 1: E at (177.55, -51.34) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| L1001 | MWSA1004S-3R3MT | L_Sunlord_MWSA1004S_11.0x10.0mm | 36.67, -138.54 | 0 | pad 1: W at (31.92, -138.54) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| Q101 | BSC070N10LS5ATMA1 | Infineon_PG-TDSON-8_BSC070N10LS5_G | 190.21, -52.36 | 180 | pad 1: NE at (192.12, -49.34) | dot at (192.11, -48.56), NE of centre, 0.8 mm from that pad | 0 |
| Q102 | BSC070N10LS5ATMA1 | Infineon_PG-TDSON-8_BSC070N10LS5_G | 182.81, -52.36 | 0 | pad 1: SW at (180.91, -55.38) | dot at (180.91, -56.16), SW of centre, 0.8 mm from that pad | 0 |
| Q103 | BSC070N10LS5ATMA1 | Infineon_PG-TDSON-8_BSC070N10LS5_G | 159.59, -52.36 | 0 | pad 1: SW at (157.69, -55.38) | dot at (157.69, -56.16), SW of centre, 0.8 mm from that pad | 0 |
| Q104 | BSC070N10LS5ATMA1 | Infineon_PG-TDSON-8_BSC070N10LS5_G | 153.49, -52.36 | 180 | pad 1: NE at (155.40, -49.34) | dot at (155.39, -48.56), NE of centre, 0.8 mm from that pad | 0 |
| Q105 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 160.80, -34.94 | 180 | pad 1: NW at (159.75, -33.98) | symmetric outline, no polarity mark | 0 |
| Q108 | BSC070N10LS5ATMA1 | Infineon_PG-TDSON-8_BSC070N10LS5_G | 131.90, -55.54 | 180 | pad 1: NE at (133.81, -52.52) | dot at (133.80, -51.74), NE of centre, 0.8 mm from that pad | 0 |
| Q109 | BSC070N10LS5ATMA1 | Infineon_PG-TDSON-8_BSC070N10LS5_G | 131.90, -62.98 | 0 | pad 1: SW at (130.00, -66.00) | dot at (130.00, -66.78), SW of centre, 0.8 mm from that pad | 0 |
| Q110 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 147.13, -30.93 | -90 | pad 1: SW at (146.18, -31.98) | symmetric outline, no polarity mark | 0 |
| Q111 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 141.87, -32.16 | 180 | pad 1: NW at (140.82, -31.21) | symmetric outline, no polarity mark | 0 |
| Q112 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 151.99, -32.39 | -90 | pad 1: SW at (151.04, -33.44) | symmetric outline, no polarity mark | 0 |
| Q113 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 151.99, -36.40 | -90 | pad 1: SW at (151.04, -37.45) | symmetric outline, no polarity mark | 0 |
| Q114 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 155.39, -36.25 | 90 | pad 1: NE at (156.34, -35.20) | symmetric outline, no polarity mark | 0 |
| Q115 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 147.13, -34.94 | -90 | pad 1: SW at (146.18, -35.99) | symmetric outline, no polarity mark | 0 |
| Q116 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 137.86, -32.16 | 180 | pad 1: NW at (136.81, -31.21) | symmetric outline, no polarity mark | 0 |
| Q117 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 155.39, -32.24 | 90 | pad 1: NE at (156.34, -31.19) | symmetric outline, no polarity mark | 0 |
| Q201 | BSC070N10LS5ATMA1 | Infineon_PG-TDSON-8_BSC070N10LS5_G | 210.89, -142.63 | 0 | pad 1: SW at (208.99, -145.65) | dot at (208.99, -146.43), SW of centre, 0.8 mm from that pad | 0 |
| Q305 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 90.46, -41.57 | 0 | pad 1: SW at (88.56, -43.45) | dot at (87.86, -43.87), SW of centre, 0.8 mm from that pad | 0 |
| Q306 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 84.10, -41.57 | 0 | pad 1: SW at (82.19, -43.45) | dot at (81.50, -43.87), SW of centre, 0.8 mm from that pad | 0 |
| Q307 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 98.18, -40.67 | 90 | pad 1: SE at (100.06, -42.58) | dot at (100.48, -43.27), SE of centre, 0.8 mm from that pad | 0 |
| Q308 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 94.27, -47.57 | -90 | pad 1: NW at (92.39, -45.66) | dot at (91.97, -44.97), NW of centre, 0.8 mm from that pad | 0 |
| Q325 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 69.86, -41.27 | 0 | pad 1: SW at (67.95, -43.15) | dot at (67.26, -43.57), SW of centre, 0.8 mm from that pad | 0 |
| Q326 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 63.50, -41.27 | 0 | pad 1: SW at (61.59, -43.15) | dot at (60.90, -43.57), SW of centre, 0.8 mm from that pad | 0 |
| Q327 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 77.58, -40.37 | 90 | pad 1: SE at (79.45, -42.27) | dot at (79.88, -42.97), SE of centre, 0.8 mm from that pad | 0 |
| Q328 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 73.67, -47.27 | -90 | pad 1: NW at (71.80, -45.37) | dot at (71.37, -44.67), NW of centre, 0.8 mm from that pad | 0 |
| Q403 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 118.60, -39.07 | 0 | pad 1: SW at (116.69, -40.95) | dot at (116.00, -41.37), SW of centre, 0.8 mm from that pad | 0 |
| Q404 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 112.24, -39.07 | 0 | pad 1: SW at (110.33, -40.95) | dot at (109.64, -41.37), SW of centre, 0.8 mm from that pad | 0 |
| Q405 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 126.32, -38.17 | 90 | pad 1: SE at (128.19, -40.08) | dot at (128.62, -40.77), SE of centre, 0.8 mm from that pad | 0 |
| Q408 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 122.41, -45.07 | -90 | pad 1: NW at (120.53, -43.16) | dot at (120.11, -42.47), NW of centre, 0.8 mm from that pad | 0 |
| Q433 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 46.66, -41.52 | 0 | pad 1: SW at (44.76, -43.40) | dot at (44.06, -43.82), SW of centre, 0.8 mm from that pad | 0 |
| Q434 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 40.30, -41.52 | 0 | pad 1: SW at (38.40, -43.40) | dot at (37.70, -43.82), SW of centre, 0.8 mm from that pad | 0 |
| Q435 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 54.38, -40.62 | 90 | pad 1: SE at (56.26, -42.52) | dot at (56.68, -43.22), SE of centre, 0.8 mm from that pad | 0 |
| Q438 | NTMFS5C670NLT1G | DFN-5_L6.1-W5.1-P1.27-BL | 50.47, -47.52 | -90 | pad 1: NW at (48.59, -45.62) | dot at (48.17, -44.92), NW of centre, 0.8 mm from that pad | 0 |
| Q1001 | BSC014N04LS | TDSON-8_L5.1-W5.9-LS6.2-P1.20-BL-E | 25.62, -146.88 | 90 | pad 1: SE at (28.62, -148.78) | dot at (29.20, -149.81), SE of centre, 1.2 mm from that pad | 0 |
| Q1701 | NX138BKVL | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 50.84, -32.30 | -90 | pad 1: SW at (49.89, -33.35) | symmetric outline, no polarity mark | 0 |
| R101 | WSL25122L000FEA | R_Shunt_Vishay_WSL2512_0R001-0R004 | 196.35, -54.86 | -90 | pad 1: N at (196.35, -52.70) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| R102 | WSL25125L000FEA | R_Shunt_Vishay_WSL2512_0R005-0R006 | 147.35, -54.86 | -90 | pad 1: N at (147.35, -52.22) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| R317 | WSLP25125L000FEA | R_Shunt_Vishay_WSL2512_0R005-0R006 | 98.72, -54.75 | 90 | pad 1: S at (98.72, -57.40) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| R337 | WSLP25125L000FEA | R_Shunt_Vishay_WSL2512_0R005-0R006 | 78.12, -54.45 | 90 | pad 1: S at (78.12, -57.09) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| R423 | WSLP25125L000FEA | R_Shunt_Vishay_WSL2512_0R005-0R006 | 126.86, -52.25 | 90 | pad 1: S at (126.86, -54.90) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| R453 | WSLP25125L000FEA | R_Shunt_Vishay_WSL2512_0R005-0R006 | 54.92, -54.70 | 90 | pad 1: S at (54.92, -57.34) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| R501 | CSS2H-2512R-1L00F | R_Shunt_Bourns_CSS2H-2512_Kelvin | 101.47, -33.58 | 0 | pad 1: W at (98.88, -33.58) | symmetric outline, no polarity mark; not polarised (symmetric); either way works | not derived |
| U101 | BQ25756RRVR | TQFN-36_L6.0-W5.0-P0.50-BL-EP-1 | 171.80, -35.69 | 180 | pad 1: NE at (174.05, -33.19) | dot at (174.80, -32.68), NE of centre, 0.9 mm from that pad | 0 |
| U102 | TLV7022DDFR | SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR | 149.03, -25.59 | 180 | pad 1: NW at (147.80, -24.61) | dot at (147.80, -23.98), NW of centre, 0.6 mm from that pad | 0 |
| U104 | TLV7022DDFR | SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR | 159.01, -25.59 | 180 | pad 1: NW at (157.78, -24.61) | dot at (157.78, -23.98), NW of centre, 0.6 mm from that pad | 0 |
| U105 | LM74800QDRRRQ1 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_E | 132.70, -49.27 | 90 | pad 1: SW at (131.45, -50.66) | dot at (131.08, -51.02), SW of centre, 0.5 mm from that pad | 0 |
| U106 | TCA9517ADGKR | VSSOP-8_3x3mm_P0.65mm | 168.90, -23.00 | 180 | pad 1: SE at (171.01, -23.98) | mark at (171.06, -24.66), SE of centre, 0.7 mm from that pad | +270 (= -90) |
| U302 | LM74700QDBVRQ1 | SOT-23-6 | 90.83, -52.85 | 90 | pad 1: SW at (89.88, -53.99) | mark at (89.16, -54.30), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| U303 | LM74700QDBVRQ1 | SOT-23-6 | 90.83, -58.41 | 90 | pad 1: SW at (89.88, -59.55) | mark at (89.16, -59.86), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| U304 | LM74800QDRRRQ1 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_E | 94.58, -52.40 | 180 | pad 1: SE at (95.97, -53.65) | dot at (96.33, -54.02), SE of centre, 0.5 mm from that pad | 0 |
| U322 | LM74700QDBVRQ1 | SOT-23-6 | 70.23, -52.55 | 90 | pad 1: SW at (69.28, -53.69) | mark at (68.56, -54.00), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| U323 | LM74700QDBVRQ1 | SOT-23-6 | 70.23, -58.11 | 90 | pad 1: SW at (69.28, -59.25) | mark at (68.56, -59.56), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| U324 | LM74800QDRRRQ1 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_E | 73.98, -52.10 | 180 | pad 1: SE at (75.37, -53.35) | dot at (75.73, -53.72), SE of centre, 0.5 mm from that pad | 0 |
| U405 | LM74700QDBVRQ1 | SOT-23-6 | 111.95, -50.00 | 180 | pad 1: SE at (113.09, -50.95) | mark at (113.40, -51.67), SE of centre, 0.8 mm from that pad | +270 (= -90) |
| U406 | LM74700QDBVRQ1 | SOT-23-6 | 111.95, -56.36 | 180 | pad 1: SE at (113.09, -57.31) | mark at (113.40, -58.03), SE of centre, 0.8 mm from that pad | +270 (= -90) |
| U407 | LM74800QDRRRQ1 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_E | 122.72, -49.90 | 180 | pad 1: SE at (124.11, -51.15) | dot at (124.47, -51.52), SE of centre, 0.5 mm from that pad | 0 |
| U435 | LM74700QDBVRQ1 | SOT-23-6 | 47.03, -52.80 | 90 | pad 1: SW at (46.08, -53.94) | mark at (45.36, -54.25), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| U436 | LM74700QDBVRQ1 | SOT-23-6 | 47.03, -58.36 | 90 | pad 1: SW at (46.08, -59.50) | mark at (45.36, -59.81), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| U437 | LM74800QDRRRQ1 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_E | 50.78, -52.35 | 180 | pad 1: SE at (52.17, -53.60) | dot at (52.53, -53.97), SE of centre, 0.5 mm from that pad | 0 |
| U465 | ADS1115IDGSR | TSSOP-10_3x3mm_P0.5mm | 90.94, -23.83 | 0 | pad 1: NW at (88.79, -22.83) | mark at (88.78, -22.25), NW of centre, 0.6 mm from that pad | +270 (= -90) |
| U501 | INA237AIDGSR | TSSOP-10_3x3mm_P0.5mm | 105.02, -28.38 | 180 | pad 1: SE at (107.17, -29.38) | mark at (107.18, -29.95), SE of centre, 0.6 mm from that pad | +270 (= -90) |
| U502 | PAC1954T-E/4MX | VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1 | 90.55, -27.93 | 180 | pad 1: SE at (92.01, -28.68) | mark at (92.16, -29.70), SE of centre, 1.0 mm from that pad | 0 |
| U1001 | TPS56837RPAR | VQFN-10_L3.0-W3.0-P0.50-TPS56838RP | 30.29, -130.10 | -90 | pad 1: NW at (28.95, -129.35) | dot at (28.45, -128.80), NW of centre, 0.7 mm from that pad | 0 |
| U1002 | LM74700QDBVRQ1 | SOT-23-6 | 25.62, -141.79 | 90 | pad 1: SW at (24.67, -142.93) | mark at (23.95, -143.24), SW of centre, 0.8 mm from that pad | +270 (= -90) |
| U1201 | BTG7016A-1EPW | Infineon_PG-TSDSO-14_EP2.65x4mm_Th | 107.63, -87.35 | 0 | pad 1: NW at (104.78, -85.40) | dot at (104.33, -84.40), NW of centre, 1.1 mm from that pad | +270 (= -90) |
| U1401 | TPS2553DBVR | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | 45.92, -120.10 | 180 | pad 1: NW at (44.57, -119.15) | dot at (44.52, -118.45), NW of centre, 0.7 mm from that pad | 0 |

Reading notes for E1:
- SOT-23 three-lead parts (D203, D402, D432, Q105, Q110 to Q117, Q1701) can only sit one way on their pads; check that the single lead is on the single pad.
- The 16 DFN-5 FETs and the 7 + 1 TDSON-8 FETs: the four small leads (S, S, S, G) are on the pin-1 side, the drain tab opposite.
- TO-277 (D207, and D107 once added): two small anode leads on one side, the cathode tab on the other. D207 anodes must be N, tab S. D107 anodes E, tab W.
- JLC on its preview: "we do not call the red dot pin 1, but a marking only" (jlcpcb.com/help/article/pcb-assembly-faqs-part-2). Compare the drawn leads and tab with the pads, not the dot alone. JLC also says that where silk and CPL conflict "we will make the placement according to the silkscreen layer by default", so the silk marks in the last-but-one column are what their engineer reads.

#### E2. "Check in the preview" list from community rotation tables (not a verified error)

JLC publishes no offset table. Two community tables, downloaded today, applied by name to this board's footprints:

| Board footprint (library) | Placed | JLCKicadTools table | Fabrication-Toolkit table |
|---|---|---|---|
| SOT-23 (KiCad) | 3 | -90 | 180 |
| SOT-23-6 (KiCad) | 10 | -90 | 180 |
| SOT-23-6_L2.9... and SOT-23-8_L2.9... (from JLC's library) | 3 | -90 by name | 180 by name |
| TSSOP-10_3x3mm_P0.5mm (KiCad) | 2 | 270 | 270 |
| VSSOP-8_3x3mm_P0.65mm (KiCad) | 1 | 180 (its 3.0x3.0 entry says 270) | 180 or 270 (two entries) |
| VQFN-16-1EP_3x3mm (KiCad) | 1 | 270 | none (its `^QFN-` entry says 90) |
| TO-277A (KiCad) | 1 (+1) | 90 | 90 |
| CP_EIA-7343-31_Kemet-D (KiCad) | 1 | 180 | 180 |
| CP_Elec_8x6.9 (KiCad) | 4 | none | 180 |
| DFN-5_L6.1... (from JLC's library) | 16 | 270 by name | 270 by name |
| All diode footprints (SMA, SMC, SOD-123, SOD-123W, SOD-323, SOD-882), chip parts, TDSON, WSON-12, TQFN-36, VQFN-10, polymer can 8.3 mm, shunts, inductors | rest | none | none |

The tables disagree with each other (SOT-23, QFN) and match by name only, so they also hit footprints that were taken from JLC's library and need nothing. Use E3 instead, and the preview above all.

#### E3. Board footprint against JLC's own library footprint for the same C-number (derived today)

Method: JLC / EasyEDA library footprint fetched per C-number; pads matched by number (by function for two-pin diodes and capacitors); the angle is the counter-clockwise turn that takes JLC's footprint at zero onto the board footprint at zero. That angle is what must be added to the KiCad rotation for JLC's part to land as drawn. This predicts what JLC's preview will draw. It is not JLC's word.

| Board footprint | Part numbers checked | JLC library footprint | Add to CPL rotation | Origin difference |
|---|---|---|---|---|
| SOT-23-6 (KiCad) | C2941042 LM74700, C7519 USBLC6 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL | **+270** | 0 |
| TSSOP-10_3x3mm_P0.5mm (KiCad) | C37593 ADS1115, C2864837 INA237 | MSOP-10 / VSSOP-10 ...-BL | **+270** | 0 |
| VSSOP-8_3x3mm_P0.65mm (KiCad) | C201698 TCA9517 | VSSOP-8_L3.0-W3.0-P0.65-LS5.0-BL | **+270** | 0 |
| Infineon_PG-TSDSO-14 (local) | C22394341 BTG7016A | TSSOP-14_L5.0-W4.0-P0.65-LS6.0-BL-EP4.0 | **+270** | 0 |
| TO-277A (KiCad) | C895434 FSV12100V | TO-277_3P-L5.7-W4.2-LS6.5 | **+90** | **0.8 to 1.0 mm** along the long axis |
| SOT-23 (KiCad) | C8661 BAS21 | SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR | **+180** | 0.10 mm |
| JST_GH_BM02B (KiCad) | C161690 | CONN-SMD_2P-P1.25_BM02B-GHS-TBT | **+180** (not in the CPL today) | 0.27 mm |
| CP_EIA-7343-31_Kemet-D (KiCad) | C347536 10TPB150ML | CAP-SMD_L7.3-W4.3-L-FD | 0 (+ on pad 1, left, in both) | 0 |
| CP_Elec_8x6.9 (KiCad) | C189474 35SVPF39M | CAP-SMD_BD8.0-L8.3-W8.3-LS9.0-FD | 0 | 0 |
| D_SMA (KiCad) | C22452 SS54 | SMA_L4.4-W2.8-LS5.4-R-RD (pad 2 = K, left) | 0 by function (cathode left in both; the pad numbers are swapped, which does not matter to placement) | 0 |
| D_SMC (KiCad) | C310106 SMDJ16A, C522700 5.0SMDJ54A, C522701 | SMC_L6.9-W5.9-LS7.9-RD / -BI | 0 | 0 |
| D_SOD-123 (KiCad) | C19077401, C43491 | SOD-123_...-RD | 0 | 0 |
| Nexperia_CFP3_SOD-123W (KiCad) | C179426 PMEG10010ELR | SOD-123FL_L2.7-W1.8-LS3.8-RD | 0 | 0 |
| D_SOD-323_onsemi_477-02 (local) | C21107 BAT54H, C69324 | SOD-323_L1.8-W1.3-LS2.5-RD / -BI | 0 | 0 |
| D_SOD-882 (KiCad) | C84374 | SOD-882_L1.0-W0.6-BI | 0 (bidirectional) | 0 |
| VQFN-16-1EP_3x3mm (KiCad) | C3687526 PAC1954 | QFN-16_L3.0-W3.0-P0.50-TL-EP1.1 | 0 | 0 |
| TI_DRR0012E_WSON-12 (local) | C3215600 LM74800 | WSON-12_L3.0-W3.0-P0.50-TL-EP-2 | 0 | 0 |
| Infineon_PG-TDSON-8_BSC070N10LS5 (local) | C3278731 | PG-TDSON-8_L5.0-W6.0-P1.27-BL-EP | 0 | 0.10 mm |
| DFN-5, TO-236AB, TDSON-8_L5.1, TQFN-36, VQFN-10, SOT-23-8, SOT-23-6_L2.9 (TPS2553), CAP-SMD_BD8.0 (all from JLC's library) | C179626, C551589, C2760081, C19272232, C22428366, C2862588, C55266, C542593 | the same footprint | 0 | 0.00 mm |

Not derived (the library fetch was refused after 31 parts): L101 C840531, L1001 C408483, F201 C44479, the 2512 shunts C4175647 / C844913 / C844899 / C844900, GH 5 / 6 / 7-pin. All of these except the GH headers are symmetric and do not care.

### 4.6 Assembly checks

**G1. Single-sided.** All parts on top. B.Paste and B.Silk are empty.

**G2. Spacing.** DRC has courtyards_overlap as an error and reports none. From the dump: 235 pairs of courtyards touch (gap 0.01 mm or less), 205 of them between two JLC-placed parts; 93 more pairs are under 0.1 mm. Smallest body gap (F.Fab outline to F.Fab outline) 0.40 mm (R1008 / R1004, R1005 / R1007, R1001 / R1020, R1004 / R1020, all 0402 at U1001). Smallest pad-to-pad gap between different parts 0.30 mm. No pair under JLC's unstated limit that I could identify ("High density is not supported", no number given in the assembly terms). Rework access is tight everywhere near U101, U1001 and the TS comparators.

**Tall parts.** The tallest placed parts are C101 to C107, C160 (11.9 mm), C127, C128, C137, C138 (6.9 mm), L101, L1001 (4.0 mm). Small parts next to them: Q108 0.71 mm from C128, Q109 0.71 mm from C138, U105 0.91 mm from C128, R1006 0.65 mm and C1011 0.67 mm from L1001, R108 0.84 mm and C118 / C119 0.85 mm from L101. Convection reflow copes with this; AOI views of those parts are partly hidden. Hand-fit parts next to placed parts: fuse holder F401 0.69 mm from JP101, F301 / F321 / F401 / F431 0.70 mm from D306 / D326 / D401 / D431, J1201 0.75 mm from D1201, J321 0.68 mm from R152.

**G3. Board edge.** Outline: 206 x 149.75 mm box, not a rectangle (see m4). Fitted parts with pad copper under 3.0 mm from the outline:

| Distance to outline (mm) | Ref | In CPL | Footprint |
|---|---|---|---|
| 0.81 | R153 | yes | R_0603_1608Metric |
| 1.00 | C117 | yes | C_0603_1608Metric |
| 1.10 | D105 | yes | D_SOD-123 |
| 1.20 | C1012 | yes | C_0402_1005Metric |
| 1.25 | J1701 | no | JST_GH_BM06B-GHS-TBT_1x06-1MP_ |
| 1.25 | R142 | yes | R_0603_1608Metric |
| 1.25 | R159 | yes | R_0603_1608Metric |
| 1.26 | R1703 | yes | R_0402_1005Metric |
| 1.27 | C160 | yes | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3- |
| 1.30 | D203 | yes | SOT-23 |
| 1.36 | R1702 | yes | R_0603_1608Metric |
| 1.50 | J102 | no | JST_GH_BM02B-GHS-TBT_1x02-1MP_ |
| 1.51 | C116 | yes | C_0603_1608Metric |
| 1.52 | U106 | yes | VSSOP-8_3x3mm_P0.65mm |
| 1.53 | C142 | yes | C_0402_1005Metric |
| 1.54 | R118 | yes | R_0603_1608Metric |
| 1.87 | Q1001 | yes | TDSON-8_L5.1-W5.9-LS6.2-P1.20- |
| 1.92 | C139 | yes | C_0402_1005Metric |
| 1.92 | C152 | yes | C_0402_1005Metric |
| 1.93 | R168 | yes | R_0603_1608Metric |
| 1.98 | C469 | yes | C_0402_1005Metric |
| 2.05 | R1002 | yes | R_0603_1608Metric |
| 2.30 | Q1701 | yes | TO-236AB_L2.9-W1.3-P0.95-LS2.3 |
| 2.43 | R169 | yes | R_0603_1608Metric |
| 2.43 | U465 | yes | TSSOP-10_3x3mm_P0.5mm |
| 2.49 | D108 | yes | D_SOD-123 |
| 2.50 | C1001 | yes | C_0402_1005Metric |
| 2.50 | R1023 | yes | R_0402_1005Metric |
| 2.63 | R174 | yes | R_0402_1005Metric |
| 2.66 | R148 | yes | R_0603_1608Metric |
| 2.66 | R155 | yes | R_0603_1608Metric |
| 2.71 | C1005 | yes | C_1210_3225Metric |
| 2.71 | C1013 | yes | C_0603_1608Metric |
| 2.72 | JP102 | no | R_0603_1608Metric |
| 2.82 | R1701 | yes | R_0603_1608Metric |
| 2.84 | C154 | yes | C_0402_1005Metric |
| 2.84 | D110 | yes | Nexperia_CFP3_SOD-123W |
| 2.87 | C151 | yes | C_0402_1005Metric |
| 2.93 | R450 | yes | R_1206_3216Metric |

JLC-placed parts with pads within 3 mm of each side of the bounding box: top 13, left 7, right 1, bottom 0. Within 5 mm: top 33, left 13, right 2, bottom 0. The bottom side is two legs (x 20 to 63 and 190 to 226) with a 127 mm bay between them, so it is not one conveying edge. The left and right edges are the longest straight runs (x = 20: y 29.25 to 69.5 and 89 to 169; x = 226: y 29.25 to 85 and 110.5 to 169). Neither pair of edges is clear without rails.

**Fiducials.** 3 (FID1 (25.0, -116.0), FID2 (222.0, -158.0), FID3 (115.0, -45.0)); 1.0 mm copper, 2.0 mm mask opening; 5.0, 4.0 and 24.75 mm from the outline (JLC: "minimum clearance of 3.35 mm from the board edge", "Three to four fiducial markers"; jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order). Not symmetric. No F.Cu track or fill within 1.5 mm; nearest pad 3.59 mm (FID3 to Q404.4). FID3 is in the middle of the board, not at an edge; with rails JLC adds its own.

**Tooling holes.** None on the board. Eight plated M3 holes (3.4 mm drill, 6.0 mm pad): H14 to H19 at 4.5 mm from two edges, H13 and H20 inboard. JLC adds 1.152 mm tooling holes in blank areas or in rails; whether a blank area free of copper on all six layers exists was not checked (the GND planes cover the board).

**G4. Tombstoning.** Method: for each pad of each fitted 0402 / 0603 / SOD-323 / SOD-882 two-pad part, the share of a 0.4 mm ring round the pad that is same-net F.Cu copper (fill plus tracks). 201 parts analysed. 57 have one pad at 0.6 or more and the other at 0.25 or less. Worst 20:

| Ref | Footprint | Pad 1 net | Pad 1 copper share | Pad 1 tracks (mm) | Pad 2 net | Pad 2 copper share | Pad 2 tracks (mm) |
|---|---|---|---|---|---|---|---|
| C328 | C 0603 | ...ack_a2/A2_DC_CAP | 0.0 | [] | ...ack_a2/A2_DC_MID | 1.0 | [0.4] |
| C131 | C 0603 | ...r_output/CHG_SRN | 0.0 | [] | ...GND | 0.99 | [0.3] |
| R114 | R 0603 | ..._ichg/CHG_ICHG_N | 0.02 | [0.15] | ...GND | 1.0 | [] |
| C411 | C 0603 | ...ck_r/P1_DDB_VCAP | 0.03 | [0.15] | .../13_dock_r/P1_PK | 1.0 | [] |
| R109 | R 0603 | ...r_input/CHG_ACOV | 0.03 | [0.15] | ...GND | 1.0 | [] |
| R120 | R 0603 | ...er_ts_a1/CHG_TS1 | 0.03 | [0.15] | ...GND | 1.0 | [] |
| C307 | C 0603 | ...k_a1/A1_DDB_VCAP | 0.03 | [0.15] | ...PK_A1 | 1.0 | [] |
| C440 | C 0603 | ...ck_l/P2_DDA_VCAP | 0.03 | [0.15] | .../14_dock_l/P2_PK | 0.99 | [] |
| R113 | R 0603 | ...CHG_VABS | 0.04 | [0.15] | ...GND | 0.99 | [] |
| C312 | C 0603 | ...ack_a1/A1_DC_MID | 0.95 | [] | ...GND | 0.0 | [0.2] |
| C327 | C 0603 | ...k_a2/A2_DDB_VCAP | 0.03 | [0.15] | ...12_pack_a2/PK_A2 | 0.98 | [] |
| C412 | C 0603 | ...dock_r/P1_DC_CAP | 0.0 | [] | ...dock_r/P1_DC_MID | 0.93 | [] |
| C446 | C 0603 | ...dock_l/P2_DC_MID | 1.0 | [] | ...GND | 0.06 | [0.3] |
| C416 | C 0603 | ...dock_r/P1_DC_MID | 1.0 | [] | ...GND | 0.06 | [0.3] |
| C332 | C 0603 | ...ack_a2/A2_DC_MID | 1.0 | [] | ...GND | 0.06 | [0.3] |
| D106 | D SOD-32 | ...er_ts_a1/CHG_TS1 | 0.08 | [0.15] | ...GND | 1.0 | [] |
| C149 | C 0603 | ...rge_ovp/CHG_LINK | 0.99 | [0.4, 1.9] | ...GND | 0.06 | [0.3] |
| C308 | C 0603 | ...ack_a1/A1_DC_CAP | 0.0 | [] | ...ack_a1/A1_DC_MID | 0.92 | [] |
| C410 | C 0603 | ...ck_r/P1_DDA_VCAP | 0.03 | [0.15] | .../13_dock_r/P1_PK | 0.94 | [] |
| R143 | R 0603 | ...CHG_BUS | 1.0 | [] | ...GND | 0.09 | [0.4] |

A share of 0.0 with no track means the pad is fed by a via at the pad. Every F.Cu zone on the board connects pads solid; 7 pads carry their own solid override; no pad asks for thermal relief.

**G5. Hand soldering into heavy copper.** Share of the 0.35 mm ring round each through-hole pad that is same-net fill, per layer:

| Pads | Layer and share | Connection |
|---|---|---|
| F301, F321, F401, F431, all 4 pins each | F.Cu 0.87 to 1.00 | solid, 2 oz |
| J301.3, J321.3 | F.Cu 0.90 | solid |
| J201.1 (PV_NEG) | F.Cu 0.87, B.Cu 0.24 | solid |
| J201.3 (PV_CONN_P) | F.Cu 0.34, B.Cu 0.31 | solid |
| J401.2, J431.2 | F.Cu 0.55, 0.64 | solid |
| J1201.2 | F.Cu 0.86 | solid |
| J1001.10, J1001.20 (+5V_PI) | F.Cu 1.00 (pin 20 also B.Cu 0.29) | solid |
| JP1001.1 | F.Cu 0.83 | solid |
| All GND pins (J1001.4/5/8/9/18/19, J1201.1, J301.1, J321.1, J401.1, J431.1) | In1 and In4 0.21 to 0.56 | thermal spokes (zone setting 3: relief for through-hole) |

### 4.7 ORDER_NOTES against JLC's order form

| Form field | In ORDER_NOTES | Comment |
|---|---|---|
| Layers, thickness | yes (6, 1.6 mm), and also "4 layers" in an old block | M3 |
| Outer copper | yes, 2 oz | fab domain |
| Inner copper | "as JLC's build-up gives" | not a form value; fab domain |
| Surface finish | no | ground truth says ENIG; gbrjob says HAL lead-free (M3) |
| Solder mask colour | no | ground truth says purple, fallback black (M3) |
| Via covering | yes, POFV for all vias; contradicted twice | M3 |
| PCB quantity | no | 10 per the ground truth |
| Confirm production file | no | |
| Mark on PCB / remove order number | no | |
| PCBA type | no | Economic fits the published rows; 2 oz and POFV on Economic not confirmed |
| Assembly side | yes, all Top | correct |
| PCBA quantity | no | 5 per the ground truth |
| Tooling holes | no | |
| Edge rails / fiducials | fiducials yes; rails no | m4 |
| Confirm parts placement | rotation check on the preview: yes; the form option itself: no | |
| Parts selection by customer | no | |
| Substitutes | yes: do not accept a swap without checking | correct |
| Stock check before paying | yes | done today, section 4.2 |
| Bake, board cleaning, conformal coating, depanel | no | JLC default is no-clean, not washed (assembly terms) |
| Stencil | not needed on a PCBA order | n/a |
| DNP list | "DNP parts ... are not in either file"; the 20 refs are not listed | list them, JLC asks about unpopulated pads with paste |
| Hand-fit list | yes, incomplete | M2 |

### 4.8 Domain 10.3 checks, one line each

| Check | Outcome | Basis |
|---|---|---|
| Every placed, fitted part appears once in the BOM | FAIL | B1 |
| No duplicate refs | PASS | 329 unique |
| No missing refs | FAIL | B1, M2 |
| DNP excluded | PASS | 20 of 20 absent from BOM and CPL |
| No needed part flagged DNP or excluded | PASS | table 4.3 |
| Quantity = ref count per line | PASS | 136 lines |
| One component type per line | PASS | one value, footprint, LCSC per line |
| Refs on a line agree with the schematic | PASS | 0 mismatches |
| Every LCSC number is that part | PASS | 136 of 136; notes m2, m3 |
| Package fits footprint name | PASS | 136 of 136 |
| Stock for 5 boards | PASS | all lines |
| Stock for 10 boards | FAIL | R113 short by 1 |
| Class and fee | done | 19 / 1 / 101; about $303 |
| Standard-only parts | UNVERIFIED | 15 of 121 read, all Economic and Standard |
| CPL refs = BOM refs | PASS | 329 |
| CPL coordinates and frame | PASS | section 2 |
| CPL side, units, columns | PASS | |
| Rotation corrections | FAIL | none applied; M1 |
| Pin-1 table for the preview | done | E1 |
| Hand-fit list complete | FAIL | M2 |
| Through-hole parts in the BOM / CPL | PASS | none |
| Tall parts / shadowing | PASS | notes in 4.6 |
| Nozzle spacing | PASS | body 0.40 mm, pads 0.30 mm minimum |
| Tombstoning | FAIL (risk) | m5 |
| Hand soldering into heavy copper | noted | m6 |
| Fiducials | PASS | 3, clear, asymmetric |
| Tooling holes | UNVERIFIED | JLC adds; blank area not checked |
| Edge clearance for rails | FAIL | m4 |
| Single-sided | PASS | |
| ORDER_NOTES complete and consistent | FAIL | M3 |

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| C-01 | FAIL | Stock covers 5 boards on all 121 numbers (lcsc_live.tsv), but no second source is recorded on any symbol, lifecycle was not checked, and R113 (C1870059) has 13 left with LCSC at 0 |
| C-02 | PASS | Live JLC stock read today for all 136 lines; ORDER_NOTES l.21 tells the orderer to check again on the JLC BOM page before paying; nothing is carted yet |
| C-21 | UNVERIFIED | 15 of 121 part pages read on jlcpcb.com/partdetail, all "Economic and Standard"; the other 106 not read |
| C-22 | UNVERIFIED | Order-day action; MSL 3 found for C347536, C22394341, C3687526; ORDER_NOTES has no bake line |
| A-01 | PASS | BOM_JLC.csv header is Comment, Designator, Footprint, LCSC Part #; CSV; plain file name |
| A-02 | PASS | CPL_JLC.csv header is Designator, Mid X, Mid Y, Layer, Rotation; values in mm |
| A-03 | PASS | 329 unique designators, identical set in BOM and CPL, no two centres within 0.2 mm (the set itself is incomplete: B1) |
| A-04 | PASS | All 136 rows hold one value, one footprint, one LCSC number and one reference prefix |
| A-05 | UNVERIFIED | Order-day action; ORDER_NOTES l.21 says only not to accept a swap unchecked |
| A-06 | FAIL | 15 fitted parts and 7 SMT headers are not in the BOM at all (B1, M2), so they cannot be selected; the 20 DNP refs are correctly absent |
| A-07 | FAIL | scripts/jlc_bom_cpl.py:24 copies KiCad rotations; 18 placed parts differ from JLC's library orientation by 90 or 180 degrees (M1, table E3) |
| A-08 | PASS | ORDER_NOTES l.9 instructs the preview check of ICs, SOT-23, SOD-123W and polarised parts; table E1 of this report gives the pin-1 position to check against; the check itself is still to do |
| A-09 | PASS | ORDER_NOTES l.9 covers polarised parts; JLC-library comparison gives 0 degrees for all two-pin polarised footprints (E3); bidirectional TVS listed as don't-care |
| A-10 | N/A | No bottom-side parts: all 460 footprints on F, B.Paste empty |
| A-11 | UNVERIFIED | Order-day action; ORDER_NOTES does not name the "review before payment" option |
| A-12 | UNVERIFIED | Order-day action; single board, panel option not named in ORDER_NOTES |
| A-13 | FAIL | 24 JLC-placed parts have pad copper under 2.5 mm from the outline (R153 0.81, C117 1.00, D105 1.10 mm); no rails instruction in ORDER_NOTES (m4) |
| A-14 | PASS | Board 206 x 149.75 mm, above 70 x 70; 3 fiducials 1.0 mm with 2.0 mm opening, 4.0 mm or more from the edge |
| A-15 | UNVERIFIED | No tooling holes on the board; a copper-free blank area on all six layers was not looked for; JLC can use rails |
| A-16 | PASS | DRC courtyard overlaps 0; smallest body gap 0.40 mm, smallest pad gap 0.30 mm; tall parts 0.65 mm or more from small ones; rework access is tight |
| A-17 | PASS | All SMT parts on the top side |
| A-18 | FAIL | Polarised cans alternate (C101, C103 + south; C102, C104 to C107, C160 + north; C127 / C137 north, C128 / C138 south); inspection aid only, no finding raised |
| A-19 | FAIL | 57 small two-pad parts (15 of them 0402) with one pad solid in a pour and the other on a thin track; all F.Cu zones connect solid (m5) |
| A-20 | PASS | 1143 pads carry F.Paste; the paste Gerber has 1143 flashes at the same coordinates |
| A-21 | FAIL | Fuse holders and six Molex headers are noted; J1201, JP1001 and the seven GH headers are on no list (M2) |
| A-22 | UNVERIFIED | Order-day action; BOM and CPL hashes equal md5_before.txt, but both files must be regenerated first (B1) |
| A-23 | FAIL | No IPC-A-610 class or other acceptance target in ORDER_NOTES, SPEC.md or the mega prompt (searched) |

## 5. What I could not verify

- What JLC's placement preview will actually show. E3 predicts it from JLC's library data; the preview is the authority.
- That every silk pin-1 mark listed in E1 is clear in the plotted silk Gerber. The DRC carries 70 silk_overlap and 95 silk_over_copper warnings; I did not check each mark against them. JLC's engineer reads polarity from the silk.
- Whether Economic PCBA accepts this board's 2 oz outer copper, POFV and stack-up. JLC's capability page lists layers, thickness, size, quantity and "standard stackup only" for Economic; it is silent on copper weight.
- "Standard only" status for 106 of the 121 part numbers (15 read).
- DigiKey stock of Keystone 3557-2 (36-3557-2-ND). ORDER_NOTES quotes 248,790 on 10 Dec; I could not read a live figure.
- Lifecycle status (active, NRND, EOL) of any part.
- Working-voltage ratings of R107 and R201, IFSM of D1201, RDS(on) at 2.5 V of the NX138BK: these are not in the live LCSC record; they rest on the datasheet notes in `state/datasheets/`, which I did not re-open.
- JLC library footprints for 8 numbers (two inductors, the fuse, four shunts, three GH headers): the fetch was refused after 31 parts. All but the GH headers are symmetric.
- Whether the footprints themselves have the right pin numbering against the datasheets (domain 10.2).
- That JLC's engineers will or will not add rails without a query.
- Mating connector housings and terminals: no buy list found; `out/HARNESS.md` is missing.

## 6. Scores

- Electrical correctness: not scored here (domain 10.1).
- Protection and safety: not scored here.
- Thermal: not scored here.
- Manufacturability: 3 / 10. The uploaded files would build a board that cannot charge or power its loads; rotations are uncorrected on 18 parts; the outline needs rails nobody asked for.
- Testability and bring-up: 6 / 10. 58 test pads; the missing-part fault would show at the first power-up step.
- Documentation and traceability: 4 / 10. Order notes carry superseded and contradictory text, a missing file and a part count that is wrong by 15.
- Schedule realism: 5 / 10. The fixes are a script change, a re-export and one page of order notes: an hour or two. Ordering today without them costs days of hand work on five boards.
