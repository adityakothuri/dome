**NOT FIT to order as the pack stands. Findings: 1 BLOCKER, 3 MAJOR, 10 MINOR.** The blocker is in the assembly BOM / CPL, not in the copper; the layout itself needs one small part move (M-1) and silk edits (M-2).

# Final audit, mechanical, markings, bring-up and test (12 Dec 2026)

Auditor domain: AUDIT_PACK 10.6 (mechanical, markings) and 10.7. Sources: `kicad/dome-a-core/dome-a-core.kicad_pcb` (text and the coordinator's dump), `out/audit/netlist.xml`, `out/audit/gerbers/`, `out/fab/`, `out/ORDER_NOTES.md`, `out/BRINGUP.md`, `out/FIELD_SERVICE.md`, `~/dome/dome_cad/v2/pcb_envelope/`, datasheet PDFs in `refs/datasheets/`. No design file was changed. No DRC, ERC or Copper tool was run.

Items checked: 247. PASS 188, FAIL 47, UNVERIFIED 8, N/A 4 (rows of the tables in section 2 and of the online checklist).

## 1. Findings (most severe first)

Frames: KiCad board frame (x right, y down, mm) and enclosure frame (Xb, Yb) of `board_envelope_v6.json`. Transform proved in section 2.1: `x = 210 - Xb`, `y = 110 - Yb`.

### BLOCKER

**B-1. The JLC BOM and CPL leave out every fitted jumper link (JP101, JP102, JP1002, JP1201); nothing tells the buyer to fit them by hand.**
- Refs: JP101 (CHG_BAT to CHG_LINK, 1 mohm 2512, "FITTED"), JP102 (CHG_CE_N to U101.7 CE#, 0R 0603), JP1002 (PI_5V_BUCK to PI_5V_ANODE, 1 mohm 2512, "FITTED"), JP1201 (SL_VIN to SL_OUT, 1 mohm 2512, "FITTED"). Also dropped: JP1001 (2-pin header), J1201 (VH), the seven SMD GH headers J101, J102, J402, J432, J1401, J1402, J1701.
- Evidence: `scripts/jlc_bom_cpl.py` line 7: `handfit = lambda ref: ref.startswith(("J", "TP", "NT")) or ref in ("F301", ...)`. `"JP101".startswith("J")` is true, so every JP ref is treated as a hand-fit connector. `out/fab/bom_raw.csv` lines 64, 65, 68, 69 list JP101, JP102, JP1002, JP1201 as not DNP; `grep JP out/fab/BOM_JLC.csv out/fab/CPL_JLC.csv` returns nothing (BOM line 49 "0R 0603" holds R129..R134, R1702 only; line 106 holds R501 only). `out/ORDER_NOTES.md` "Hand work after assembly" and the hand-fit table name only the DNP strips, the fuse holders and "J201, J301, J321, J401, J431, J1001 (and the other J headers)".
- What fails: boards come back with the charger output open (JP101: no charge current reaches CHG_LINK / U105), CE# not tied to its 4.7k pull-down (JP102: CE# = VBAT_SYS x 280k / 1.28M = 2.8 V at 12.8 V on an active-low enable; charge is inhibited if that is above the pin's high threshold, which I did not re-read), no 5 V to the Pi (JP1002) and no Starlink output (JP1201). `out/BRINGUP.md` T16 step 1 says "JP1002 as assembled (fitted)" and the OV-barrier test says "with JP101 fitted": both false for the pack as built. Three more 2512 1 mohm strips and one 0R 0603 per board are needed and are not on any buy list (R501 is the only C4175647 on the order).
- Fix: change the filter to exact connector refs (`re.match(r"J\d", ref)`), rebuild BOM_JLC.csv / CPL_JLC.csv (expect +4 lines of refs: JP101, JP1002, JP1201 on the R501 line, JP102 on the 0R line; 333 parts), decide and state in ORDER_NOTES whether the SMD GH headers and J1201 are JLC-assembled (they have LCSC numbers C161690, C189891, C189892, C5305068, C158007) or bought loose, and add JP1001 (C492401) to the hand-fit table. If the order has already gone: buy 3 x CSS2H-2512R-1L00F and 1 x 0R 0603 per board and fit by hand before bring-up.

### MAJOR

**M-1. R153 sits under the corner of the J301 (pack A1) mating plug.**
- Ref: R153 (22R 0603, A2 NTC return limiter), centre (90.87, 108.71) = Xb 119.13, Yb 1.29; body x 90.07..91.67, pad 2 copper to x 92.10; y 107.96..109.47. J301 mating face at y 106.6 (Yb 3.4), plug body in front of it.
- Measured vs limit: the 4-circuit receptacle body is 9.60 mm wide (SD-5557-003 sheet 1, table "A" for 4 ckt) centred on x 96.21, so its edge is at x 91.41 +/- 0.2. Overlap with R153: 0.26 mm of body, 0.69 mm of pad and fillet. Vertical gap under the plug body: 0.40 mm (header stand-off step, 55690002-SD sheet 1 ".016 (.40)"; the enclosure model uses the same, `ref_cab_plugs_lower_edge` from_height 0.4 and it reports R153 under that box). R153 height 0.45 +/- 0.10 mm (Yageo AF0603 table, yageo_af_antisulfur.pdf; the fitted UniOhm part is the same case size): 0.05 mm nominal interference, 0.15 mm worst case.
- What fails: the A1 pack plug rides on R153 or shears it when pushed home. R153 open = J102 return open = the A2 window reads "open lead" and A2 never charges (BRINGUP D-089: "A reading of open means the part has fused").
- Fix: move R153 at least 1.0 mm in -x (to x <= 89.9) or behind the J301 face line (y < 106.0); 3 short tracks. No other part sits under any plug box (checked all five lower-edge plugs, J201 and J1001 against the envelope boxes).

**M-2. Two of the eight harness tags are hidden once the hand-fit parts are on; the board therefore does not carry the mitigation D-089k relies on.**
- "A2 YELLOW" for J102 (A2 NTC): text centre (77.455, 105.7) = Xb 132.5, Yb 4.3, spans x 73.4..81.6, y 105.2..106.2. That is inside the J321 housing (footprint body x 70.4..80.7, y 93.8..106.6): only the last stroke shows. J102 itself is at x 82.4..89.5.
- "DOCK R GREEN" for J402 (dock R NTC): text centre (132.875, 82.8) = Xb 77.1, Yb 27.2, spans x 127.4..138.4. The F401 holder body covers x 114.8..134.6, y 77.45..84.25 (Keystone 3557-2, 19.8 x 6.8 mm) and the text also crosses F401 pad 1 (DRC silk_over_copper "PCB text 'DOCK R GREEN' ... PTH pad 1 of F401"). Only the last three or four letters stay visible, ending 0.8 mm from J402.
- "DOCK L WHITE" is printed twice, 2.66 mm apart in x and 1.11 mm in y ((54.0, 96.985) and (56.655, 95.875)): the two strings overprint each other. Still readable as one label for J431 / J432.
- Wording: ORDER_NOTES "Harness tags" asks for "A1 PACK / A1 NTC, A2 PACK / A2 NTC, DOCK R / DOCK R NTC, DOCK L / DOCK L NTC". The silk says "A1 BLUE", "A2 YELLOW", "DOCK R GREEN", "DOCK L WHITE" (1.0 mm high, 0.15 mm line: size is met).
- What fails: J101 and J102 are identical 2-pin GH headers 7.25 mm apart; the only visible label near them is "A1 BLUE" above J101. ORDER_NOTES: "A swapped NTC lead gates a pack on the wrong temperature and nothing in hardware notices." J402 likewise has no readable tag. A dock NTC on the wrong header can also make firmware see a wing on the empty dock and enable live contacts (FIELD_SERVICE, D-089g).
- Fix: move the J102 tag onto free silk beside J102, outside the J321 and J301 body outlines; move the J402 tag clear of the F401 outline and pads; delete one "DOCK L WHITE"; make the wording match the harness labels.

**M-3. ORDER_NOTES leaves JP401 out of the "add a wire" caveat, but its BAT_BANK pad hangs on a 0.40 mm track.**
- Ref: JP401 pad 2 (BAT_BANK) at (112.05, 68.4) = Xb 97.95, Yb 41.6. Copper to the bank: F.Cu 3.2 mm band up to (108.3, 49.0), then F.Cu track 0.40 mm wide, 8.40 mm long, (109.35, 47.54) to (109.35, 39.14) (Xb 100.65, Yb 62.5..70.9), into the Q403 / Q404 drain pour; plus one 0.85 / 0.3 via at (109.37, 59.86) to a 0.4 mm In2 strap. Source: `tracks.json` and a render of the BAT_BANK F.Cu copper.
- Limit: ORDER_NOTES line 26 and line 83 give the wire caveat for JP302 / JP322 / JP431 only ("JP401 is also DNP"). Those three were confirmed on 0.40 mm tracks (JP302: B.Cu 0.40 x 14.6 mm; JP322: In2 0.40 x 7.3 mm; JP431: F.Cu 0.40 x 5.1 mm). JP401 is the same.
- What fails: if JP401 is ever fitted as the notes read (no wire), dock R current (7.3 A continuous, 10 A fuse) runs through 0.40 mm of 2 oz copper (0.028 mm2). The track opens. Documentation error, but following it damages the board.
- Fix: add JP401 to both ORDER_NOTES sentences. No layout change needed.

### MINOR

**m-1. No board identity and no polarity or rating text on the silkscreen.** The only board-level silk texts are the eight harness tags (21 `gr_text` items: 8 on F.SilkS, 13 on User.2). No board name, revision or date; no "+ / -" or "PV+ / PV-" at J201, J301, J321, J401, J431, J1201; no "+" at the 2-pad wire points TP111, TP112, TP203, TP1001, TP1202 (pin 1 is only the rounded-rectangle pad); no fuse rating beside F201 or F301..F431; no JLC order-number position given in ORDER_NOTES (JLC then prints it where it likes). Fix: add one text block (name, rev, date), "+" marks, "10 A" at the fuses, and an order-number remark.

**m-2. BRINGUP says the silk beside TP202 reads "PV-, NOT GND" (D-066). It does not.** TP202 (223.0, 145.65) has only its reference at (223.75, 149.4). A grounded scope clip on TP202 bypasses Q201. Fix: add the text or correct BRINGUP.

**m-3. Reference designators are not usable for bring-up without a drawing.** 156 of 460 footprints have their reference hidden, among them C309, C311, C312, C332, C415, C444, C446 whose pads BRINGUP T13 uses as probe points. 95 silk_over_copper and 70 silk_overlap warnings: in the charger test-point cluster (x 147..164, y 30..45) the labels TP104, TP108, TP109, TP114, TP118, TP120, TP121 are rotated and printed across their own or a neighbour's pad; "TP436" lies across the TP435 and TP436 pads; "TP1205", "J401", "R446", "R152", "R1206", "C1203" are printed under hand-fit connector bodies. TP118 (never probe powered) and TP108 (the pad to use) are 2.5 mm apart with merged labels. No assembly drawing exists in `out/`. Fix: export an F.Fab assembly drawing with a test-point map and ship it with BRINGUP; tidy the TP labels if the silk is touched anyway.

**m-4. Test access gaps.** U101 INT#, STAT1, STAT2, PG# (pins 3, 4, 5, 6) are unconnected: no pad, no LED. No test point on I2C on either side of U106 (CHG_SCL / CHG_SDA are 3-pin nets; I2C_A only at J1001.2 / .3). No pads on the sense pairs (A1/A2/P1/P2_SNS, HUB_INP/INN, CHG_ACP/ACN, CHG_SRP/SRN), on SL_IS / SL_IMON, on the DC_MID / CHG_IN nodes (BRINGUP uses capacitor pads). Ground points are TP110 (189.0, 40.3), TP305 (79.5, 28.4) and the second pad of the five wire points; none near the pack ports. The 3 to 5 A loads of T13 / T16 have no wire pad on BAT_BANK ("the BAT_BANK pad of R501"). TP102 / TP103 sit under the lid heat blocks, so switch-node and thermal measurements cannot be taken in the same set-up.

**m-5. Document errors in the bring-up and order notes (none damages hardware; M-3 is listed separately).**
- ORDER_NOTES short list step 4 "then enable charging (CE)": there is no CE control. CE# is held low by JP102 + R122 4.7k whenever the charger is powered; with JP102 out it follows VBAT_SYS through R142 1M / R159 280k.
- ORDER_NOTES and SPEC refer to `out/HARNESS.md`: the file does not exist. The Pi-end pin map of the J1001 harness is in no file under `out/`.
- BRINGUP T16 step 1: "the Pi side has only C1006 / C1005 on it": U1401 pin 1 (IN) is also on +5V_PI.
- BRINGUP A2 window table, row "open": recomputed CHG_TS2 = 4.76 V (5.0 x 182k / 191.09k), the table says 4.81 V. The decision (below 0.3 V on TP330) is the same.
- BRINGUP A-ENABLE DRIVE asks for a bench supply limited to 1 mA; state a series resistor alternative for supplies that cannot.
- BRINGUP is a set of dated notes, not an ordered procedure ("the full block-by-block procedure is a Phase 7 deliverable"). No ESD handling line in ORDER_NOTES / BRINGUP / FIELD_SERVICE.

**m-6. The enclosure files named in AUDIT_PACK section 9 and BRIEF are stale.** `bosses.json`, `height_limits.json`, `openings.json`, `harness_routes.json` (all 29 Nov) describe a 70 x 100 mm board with five bosses H1..H5 and 3.2 mm holes. Only `board_envelope_v6.json` (5 Dec, layout V19) describes this board. All mechanical checks here use v6.

**m-7. PLAN_POST_INNER rule areas cover In1 and In2 only.** The board is now 6 layers. Measured GND fill to plated hole wall: In1 0.79 mm, In4 0.50 mm, at all eight holes. The holes are plated with no net and the posts are ASA or isolated brass, so no fault found. Extend the rule areas to In3 / In4 if the board is touched.

**m-8. J301 / J321 (footprint `copper-lcsc:CONN-TH_39301040`) have no pin-1 mark**: four round pads, outline only. J201, J401, J431 have a rectangular pad 1 and a triangle. The pad numbering itself matches the Molex drawing (section 2.4).

**m-9. Same-family cross-plugging is possible on paper and was never tried on parts.** Mini-Fit Jr pockets are individual; `state/datasheets/connectors.md` note A already says a smaller receptacle may enter a larger header. Electrical result from the netlist if it does: GND is always on the board-side row and + on the latch-side row (J301 / J321 ckt 1 / 3, J401 / J431 ckt 1 / 2), J201 uses the board-side row only (ckt 1 PV-, ckt 3 PV+, latch-side row not connected). A dock plug in a pack header or a pack plug hung on a dock header therefore lands same-polarity or on unconnected pins; no case puts a pack across PV or reverses it. What it does break is the pairing of port, charge-current leg and NTC. Try it with real housings when they arrive.

**m-10. Service access notes.** J101 / J102 stand in a 9.9 mm slot between the 9.6 mm high J321 and J301 bodies (and their plugs): unlatching a GH plug there needs tweezers. The enclosure's A1 lead route (`ref_A1_lfh_leads`, 5.6 to 7.6 mm above the board) runs over screw S16 / H16. Under-board margins are small but positive: Mini-Fit tails 2.76 mm worst case against 3.0 mm free; rest R1 0.85 mm from the J401 pad 1 land; rest R3 0.61 / 0.79 mm from the J201 peg holes; rest R2 0.94 mm from an F321 land.

## 2. Coverage

### 2.1 Transform proof and envelope version
- `x_kicad = 210 - Xb`, `y_kicad = 110 - Yb`: a 180 degree rotation in the plane, same viewing side (parts side), no mirror.
- Outline: all 40 Edge.Cuts segments equal the 40 `outline_edges_xb_yb` segments after the transform (set difference empty both ways; polygon symmetric difference 0.0 mm2; Hausdorff distance 0.0 mm). Area 21687.0 mm2 both (the file's `area_mm2` field says 21688.0). Bounding box 206.0 x 149.75 mm on centre lines (board_meta gives 206.05 x 149.8 with the 0.05 mm line width).
- A mirror cannot fit: the two legs are 36 mm (Xb -16..20 = x 190..226) and 43 mm (Xb 147..190 = x 20..63) wide, and the two edge notches differ (16.0 x 17.5 mm and 18.6 x 23.5 mm).
- Mounting holes: S13..S20 land on H13..H20, error 0.000 mm on all eight.
- Parts: the 36 tallest boxes of the enclosure's own part model (8 x C10x, 4 x fuse holders, L101, L1001, 4 x 8 x 6.9 caps, the SMC TVS parts and so on) each overlap their KiCad footprint 100 %.
- Version: working-tree `board_envelope_v6.json` used. It differs from the committed HEAD copy only in the order of list entries and in the numbering of `ref_screw_brd_NN` labels; after sorting and ignoring that label the two are equal, and `board`, `screw_posts`, `rests` are identical as stored. The board matches both. `board_outline_v6.step` (2 changed lines) was not parsed.
- Clearance to the shell: envelope rule 1 gives inner side walls at Xb -26.2 / 200.2, 10.2 mm from the band ends, and 2.2 mm from the top-corner facets. Taken from the file, not re-measured against the shell model.

### 2.2 Mounting holes
All eight: plated through, drill 3.4 mm, pad 6.0 mm on F and B, no net, 7.0 mm keep-out (D-081), M3 x 6 pan head (envelope models the head as 5.6 mm square, 2.0 mm high). Count 8: inside the owner's 6 to 8. Hole wall to board edge 2.80 mm, pad to edge 1.50 mm at the six edge holes.

| Hole | Post | KiCad x, y | Xb, Yb | Nearest F.Cu from centre | Nearest B.Cu from centre | Nearest part courtyard from centre | Status | Note |
|---|---|---|---|---|---|---|---|---|
| H13 | S13 brass | 85.8, 89.0 | 124.2, 21.0 | 4.85 (PK_A1 fill) | 5.24 (F301.2) | 4.45 (F301) | PASS | In2 track P1_CHG_EN at 3.20 from centre |
| H14 | S14 | 221.5, 32.75 | -11.5, 77.25 | 15.68 | 18.79 | none within 6.5 | PASS | |
| H15 | S15 | 24.5, 32.75 | 185.5, 77.25 | 13.20 | 15.87 | none within 6.5 | PASS | |
| H16 | S16 | 221.5, 165.5 | -11.5, -55.5 | 7.02 (FID2) | 19.30 | 4.45 (FID2 keep-out) | PASS | A1 leads routed over it |
| H17 | S17 | 24.5, 165.5 | 185.5, -55.5 | 8.76 | 3.86 (+5V_PI fill) | none within 6.5 | PASS | B fill 0.36 outside the 7.0 post |
| H18 | S18 | 194.5, 165.5 | 15.5, -55.5 | 20.16 | 20.16 | none within 6.5 | PASS | |
| H19 | S19 | 51.5, 165.5 | 158.5, -55.5 | 7.07 | 6.87 | 3.96 (J1001) | PASS | driver r 3.0 clears by 0.96 |
| H20 | S20 brass | 160.2, 89.0 | 49.8, 21.0 | 9.06 | 10.85 | none within 6.5 | PASS | |

| Row | Status | Note |
|---|---|---|
| Hole positions vs posts | PASS | 8 / 8 at 0.000 mm |
| Drill vs screw | PASS | 3.4 mm for M3, as the envelope states |
| Head / washer keep-out on F and B | PASS | no copper, via or pad inside r 3.5 on F or B at any hole |
| Inner layers at the holes | PASS | In1 GND 0.79 mm, In4 GND 0.50 mm from the hole wall; rule areas only on In1 / In2 (m-7) |
| MLCC within 3 mm of a screw head | PASS | no capacitor within 5.8 mm of any hole centre |
| Screw count 6 to 8 | PASS | 8 |
| Driver access | PASS | nearest tall body 4.45 mm (F301 to H13), 3.96 mm (J1001 to H19) |

### 2.3 Heights
Limits from `board_envelope_v6.json`: lid inside face 17.1 mm above the board top; lid blocks with gap pads over Q101 / Q102 (pad from 1.2 / 2.1 mm, block from 2.0), Q103 / Q104 (pad from 1.2, block from 2.0), L101 (pad from 6.5), L1001 (pad from 4.0); wall ports from 0.7 mm (no footprints allowed, PLAN_KO rule areas); 3.0 mm free under the board. The same rectangles are drawn on User.2 in the board file.

| Part | Height above board, source | Region limit | Status | Note |
|---|---|---|---|---|
| C101..C107, C160 (100SXV15M) | 12.0 max (8.0 x 11.9 +0.1 / -0.4, oscon_sxv_100sxv15m.pdf p.1, p.2) | 17.1 | PASS | 5.1 spare |
| C127, C128, C137, C138 (35SVPF39M) | 7.0 max (E7 8.0 x 6.9, oscon_svpf p.1, p.2) | 17.1 | PASS | |
| L101 (SRP1265A-100M) | 6.5 max (6.2 +/- 0.3, srp1265a.pdf p.1) | 6.5 pad | PASS | zero gap by design |
| L1001 (MWSA1004S-3R3MT) | 4.0 max (3.8 +/- 0.2, note mwsa1004s-3r3mt.md citing p.2) | 4.0 pad | PASS | PDF not re-read |
| F301, F321, F401, F431 with fuse | holder 7.4 (keystone_3557-2.pdf p.1), fuse 8.4 with 2.6 mm blades (littelfuse_lpmini_0891.pdf p.2): about 13.2 seated, 15.8 if not seated | 17.1 | PASS | seated height is on no drawing |
| J201, J301, J321, J401, J431 | header 9.6 + 0.4 step (55690002-SD sheet 1); plug 11.6 across the latch (SD-5557-003) | 17.1 | PASS | |
| J1001 | 7.37 body, 8.77 over the latch ramp (SD-43045-001); 11.0 "for latching" (430250000-SD) | 17.1 | PASS | |
| J1201 (B2PS-VH) | 8.5 header dimension (jst_vh.pdf p.3) | 17.1 | UNVERIFIED | drawing axis not readable in the text layer; all header dimensions are under 11 mm |
| GH headers | 4.05 / 4.25 (jst_gh.pdf p.3); enclosure plug box to 7.3 | 17.1 | PASS | |
| JP1001 with jumper | 2.5 + 6.1 = 8.6 (pz254v-11.pdf); jumper cap not on file | 17.1 | PASS | |
| D103, D104, D107, D207 (TO-277) | 1.1 typical (fsv12100v.pdf p.1) | 2.0 block / 1.2 pad at D104 corner | PASS | maximum not read |
| Q101..Q104 (TDSON-8) | 0.90 to 1.20 (bsc070n10ls5.pdf package table) | 1.2 pad | PASS | pad contact by design |
| R101, R102, C112, C126, R131..R134 under the blocks | 0603 / 2512 parts, 0.9 mm or less | 1.2 / 2.0 | PASS | |
| Test points | flat pads (TestPoint_Pad_D1.5mm), wire pads unpopulated | any | PASS | no loops fitted |
| Parts under MC4 nuts, MC4 pins, button body and leads | none | 0.7 / 4.7 | PASS | |
| Bottom side parts | none (460 footprints, all F) | 3.0 under | PASS | |
| Through-hole tails | Mini-Fit 3.6 +/- 0.76 total = 2.76 max below a 1.6 mm board; peg 1.3; Micro-Fit 1.58; Keystone 1.8; pin header 1.4 | 3.0 under | PASS | 0.24 mm spare; VH tail not read |
| Tails against posts and rests | nearest: R1 to J401 land 0.85, R3 to J201 peg holes 0.61 / 0.79, R2 to F321 land 0.94 | no overlap | PASS | |
| Mated plug bodies against board parts | R153 under J301 plug corner | 0.40 gap | FAIL | M-1 |

### 2.4 Connectors
Lower-edge group mates toward +y (the enclosure's "-Yb, over the Pi"); J201 mates toward -y into the edge notch; J1001 toward +x into the Pi bay. Pad patterns checked against the Molex drawings: Mini-Fit pegs 7.30 mm in front of the first row, rows 5.50 mm apart; Micro-Fit pegs 4.32 mm in front of the first row.

| Ref | Part | Mating direction, face position | Pins (netlist) | Status | Note |
|---|---|---|---|---|---|
| J201 | Mini-Fit 2x3 RA | -y, face y 112.5, notch edge y 109.5 | 1 PV_NEG (x 210.6), 3 PV_CONN_P (x 219.0), 2 / 4 / 5 / 6 nc | PASS | enclosure PV+ lead box x 216.7..223.9 lines up with pin 3 |
| J301 | Mini-Fit 2x2 RA | +y, face y 106.6, edge y 110 | 1 GND, 3 BATA1_P, 2 / 4 nc | FAIL | R153 under the plug (M-1); numbering matches Molex (ckt 3 above ckt 1) |
| J321 | Mini-Fit 2x2 RA | +y, face y 106.6 | 1 GND, 3 BATA2_P | PASS | identical to J301 |
| J401 | Mini-Fit 2x1 RA | +y, face y 107.0 | 1 GND, 2 P1_PORT | PASS | |
| J431 | Mini-Fit 2x1 RA | +y, face y 107.0 | 1 GND, 2 P2_PORT | PASS | identical to J401 |
| J1201 | JST VH 2 side entry | +y, face y 105.2 | 1 GND, 2 SL_OUT | PASS | only VH on the board |
| J1001 | Micro-Fit 2x10 RA | +x, face x 58.5, edge x 63; pegs 9.6 from the edge (10.16 max, SD-43045-001 note 7) | 1 P1_CHG_EN .. 20 +5V_PI | PASS | pin 1 at the peg-side row end, as the Molex layout |
| J101 | GH 2 top entry | up | 1 CHG_TS_LEAD, 2 CHG_TS_RTN | PASS | A1 NTC |
| J102 | GH 2 | up | 1 CHG_TS2_LEAD, 2 CHG_TS2_RTN | PASS | A2 NTC; tag hidden (M-2) |
| J402 | GH 2 | up | 1 P1_NTC, 2 P1_NTC_RTN | PASS | tag hidden (M-2) |
| J432 | GH 2 | up | 1 P2_NTC, 2 P2_NTC_RTN | PASS | |
| J1401 | GH 5 | up | AM_VBUS, AM_DM, AM_DP, GND, nc | PASS | |
| J1402 | GH 7 | up | AM_PI_VBUS, AM_DM, AM_DP, GND, 3 nc | PASS | |
| J1701 | GH 6 | up | UI_LED_A, UI_LED_K, PWRBTN_A, PWRBTN_B, 2 nc | PASS | |

| Row | Status | Note |
|---|---|---|
| Plug room past the board edge (lower edge 7.3 mm overhang plus wire, J1001 3.2 mm plus wire) | UNVERIFIED | envelope `plug_travel` and `plug_rooms` report no conflict; the shell and Pi models were not opened |
| J201 plug room in the notch (23.5 mm deep, plug needs 19.6 mm to start) | PASS | wires run straight on to the MC4 glands |
| Harness polarity against a harness document | UNVERIFIED | `out/HARNESS.md` does not exist; BRINGUP uses J301 / J321 ckt 3 +, ckt 1 -, J401 / J431 ckt 2 +, ckt 1 -, which matches the netlist |
| dock_carrier.json pin plan (2+ / 2- / NTC pair) against J401 + J402 | PASS | counts agree; carrier is a proposal, not ordered |
| Swap J301 / J321 | PASS | same circuit both sides; only the NTC pairing and per-port accounting change |
| Swap J401 / J431 | PASS | same circuit; NTC pairing and dock enable follow the wrong wing |
| Swap among J101 / J102 / J402 / J432 | FAIL | fits; no hardware detection; depends on tags (M-2) |
| J1401 / J1402 / J1701 pin counts | PASS | 5 / 7 / 6, all different |
| Smaller Mini-Fit plug in a larger header | UNVERIFIED | m-9 |
| Fuses reachable | PASS | F301..F431 pull straight up; 0.6 mm from the J header bodies; F201 is soldered by decision |
| Jumper JP1001 reachable | PASS | top side, 8.6 mm high |

### 2.5 Markings

| Row | Status | Note |
|---|---|---|
| Board name | FAIL | m-1 |
| Revision | FAIL | m-1 |
| Date | FAIL | m-1 |
| PV+ / PV- at J201 | FAIL | m-1 |
| + / - at J301, J321 | FAIL | m-1 |
| + / - at J401, J431 | FAIL | m-1 |
| + / - at J1201 | FAIL | m-1 |
| + mark at TP111, TP112, TP203, TP1001, TP1202 | FAIL | m-1 |
| Tag at J301 | PASS | "A1 BLUE" at (96.13, 108.015), in front of the face |
| Tag at J101 | PASS | "A1 BLUE" at (85.93, 93.705), above it |
| Tag at J321 | PASS | "A2 YELLOW" at (75.53, 108.015) |
| Tag at J102 | FAIL | under J321 (M-2) |
| Tag at J401 | PASS | "DOCK R GREEN" at (135.25, 108.445) |
| Tag at J402 | FAIL | under F401 (M-2) |
| Tag at J431 | PASS | "DOCK L WHITE" at (56.655, 95.875), overprinted by its twin |
| Tag at J432 | PASS | "DOCK L WHITE" at (54.0, 96.985) |
| Tag text height | PASS | 1.0 mm, 0.15 mm line |
| Tag wording as ORDER_NOTES | FAIL | colour words instead of PACK / NTC (M-2) |
| Pin-1 marks on ICs | PASS | all 24 U footprints carry silk graphics; U101 has a silk circle at its pin-1 corner in the board file; the others were not looked at one by one |
| Cathode marks on diodes | PASS | all 39 D footprints carry silk graphics; D207 mark seen in the Gerber; the others not looked at one by one |
| Polarity of the 12 polymer capacitors | PASS | "+" and chamfer survive the pad clipping (seen C101, C104..C107) |
| Pin-1 mark at J301 / J321 | FAIL | m-8 |
| Fuse rating text | FAIL | m-1 |
| Test-point labels | FAIL | references only, clipped and overlapping (m-3) |
| Reference designators present | FAIL | 156 hidden (m-3) |
| 95 silk_over_copper: any polarity mark lost | PASS | 62 are reference texts, 32 are outline segments of C101..C107 / C160 over their own pads, 1 is the DOCK R tag |
| 1 silk_edge_clearance | PASS | reference text of D110 at (178.3, 29.685) clipped by the tab edge; no functional mark |
| "PV-, NOT GND" at TP202 | FAIL | m-2 |
| Bottom silk | N/A | empty layer |

### 2.6 Test points (58, all on the front, all with a visible reference)

| TP | Net | KiCad x, y | Xb, Yb | Status | Note |
|---|---|---|---|---|---|
| TP101 | 1=CHG_VIN | 198.55, 60.45 | 11.45, 49.55 | PASS |  |
| TP102 | 1=CHG_SW1 | 194.12, 47.19 | 15.88, 62.81 | PASS | under lid heat block Q101/Q102 (lid off to probe) |
| TP103 | 1=CHG_SW2 | 149.56, 47.19 | 60.45, 62.81 | PASS | edge of lid heat block Q103/Q104 |
| TP104 | 1=CHG_OUT | 157.13, 40.40 | 52.87, 69.60 | PASS |  |
| TP105 | 1=CHG_REGN | 188.35, 30.45 | 21.65, 79.55 | PASS |  |
| TP106 | 1=CHG_TS | 147.55, 42.90 | 62.45, 67.10 | PASS |  |
| TP107 | 1=CHG_DRV_SUP | 189.81, 36.12 | 20.19, 73.88 | PASS |  |
| TP108 | 1=CHG_ICHG_N | 161.30, 30.43 | 48.70, 79.56 | PASS | label clipped by pads |
| TP109 | 1=CHG_ILIM | 162.55, 40.44 | 47.45, 69.56 | PASS |  |
| TP110 | 1=GND | 188.99, 40.27 | 21.02, 69.73 | PASS |  |
| TP111 | 1=CHG_BAT, 2=GND | 142.21, 37.15 | 67.79, 72.85 | PASS | 2 wire pads; no + / - mark |
| TP112 | 1=CHG_BUS, 2=GND | 122.58, 24.43 | 87.42, 85.57 | PASS | 2 wire pads; no + / - mark |
| TP113 | 1=CHG_BUS | 142.03, 41.79 | 67.97, 68.21 | PASS |  |
| TP114 | 1=CHG_CE_PIN | 148.17, 40.40 | 61.83, 69.60 | PASS | label printed over TP106 / TP114 pads |
| TP115 | 1=CHG_OVP_EN | 133.60, 35.66 | 76.40, 74.34 | PASS |  |
| TP116 | 1=CHG_LINK | 130.20, 35.66 | 79.80, 74.34 | PASS |  |
| TP117 | 1=ICHG_A_EN | 152.55, 42.90 | 57.45, 67.10 | PASS |  |
| TP118 | 1=CHG_ICHG | 163.80, 30.43 | 46.20, 79.56 | PASS | U101 pin 9: unpowered checks only (BRINGUP); label overlaps TP108 label |
| TP119 | 1=CHG_ICHG_D1 | 150.67, 40.40 | 59.33, 69.60 | PASS |  |
| TP120 | 1=CHG_ICHG_D2 | 150.05, 42.90 | 59.95, 67.10 | PASS | label over TP120 / TP103 pads |
| TP121 | 1=CHG_ICHG_A4 | 153.17, 40.40 | 56.83, 69.60 | PASS | label over TP117 / TP121 pads |
| TP201 | 1=PV_POS | 199.27, 105.26 | 10.73, 4.74 | PASS |  |
| TP202 | 1=PV_NEG | 223.00, 145.65 | -13.00, -35.65 | PASS | PV-, not ground; no warning text on silk |
| TP203 | 1=PV_POS, 2=GND | 199.29, 93.45 | 10.71, 16.55 | PASS | 2 wire pads; no + / - mark |
| TP302 | 1=BAT_BANK | 92.61, 33.58 | 117.39, 76.42 | PASS |  |
| TP305 | 1=GND | 79.50, 28.38 | 130.50, 81.62 | PASS |  |
| TP307 | 1=PK_A1 | 93.86, 68.05 | 116.14, 41.95 | PASS |  |
| TP308 | 1=A1_DDA_EN | 93.86, 65.55 | 116.14, 44.45 | PASS |  |
| TP309 | 1=A1_DDB_EN | 96.36, 68.05 | 113.64, 41.95 | PASS |  |
| TP310 | 1=A1_CHG_EN | 96.36, 65.55 | 113.64, 44.45 | PASS |  |
| TP327 | 1=PK_A2 | 73.26, 67.75 | 136.74, 42.25 | PASS |  |
| TP328 | 1=A2_DDA_EN | 73.26, 65.25 | 136.74, 44.75 | PASS |  |
| TP329 | 1=A2_DDB_EN | 75.76, 67.75 | 134.24, 42.25 | PASS |  |
| TP330 | 1=A2_CHG_EN | 75.76, 65.25 | 134.24, 44.75 | PASS |  |
| TP401 | 1=P1_PORT | 132.40, 75.90 | 77.60, 34.10 | PASS | 0.52 mm from F401 body |
| TP404 | 1=P1_PK | 110.95, 60.80 | 99.05, 49.20 | PASS |  |
| TP405 | 1=P1_DDA_EN | 123.15, 68.16 | 86.85, 41.84 | PASS |  |
| TP406 | 1=P1_DDB_EN | 110.95, 53.41 | 99.05, 56.59 | PASS |  |
| TP407 | 1=P1_CHG_ENP | 123.15, 65.66 | 86.85, 44.34 | PASS |  |
| TP431 | 1=P2_PORT | 55.41, 75.90 | 154.59, 34.10 | PASS | 0.52 mm from F431 body |
| TP434 | 1=P2_PK | 50.06, 68.25 | 159.94, 41.75 | PASS |  |
| TP435 | 1=P2_DDA_EN | 50.06, 65.75 | 159.94, 44.25 | PASS |  |
| TP436 | 1=P2_DDB_EN | 50.06, 63.25 | 159.94, 46.75 | PASS | label over TP435 / TP436 pads |
| TP437 | 1=P2_CHG_ENP | 52.56, 68.25 | 157.44, 41.75 | PASS |  |
| TP501 | 1=VBAT_SYS | 106.90, 31.53 | 103.10, 78.47 | PASS |  |
| TP1001 | 1=PI_5V_BUCK, 2=GND | 42.45, 131.34 | 167.55, -21.34 | PASS | 2 wire pads; no + / - mark |
| TP1002 | 1=+5V_PI | 42.50, 154.95 | 167.50, -44.95 | PASS |  |
| TP1003 | 1=PI_3V3 | 40.00, 154.95 | 170.00, -44.95 | PASS | 0.48 mm from JP1001 |
| TP1004 | 1=PI_5V_PG | 23.60, 133.15 | 186.40, -23.15 | PASS | label over 0402 pads |
| TP1005 | 1=PI_5V_EN | 23.25, 126.35 | 186.75, -16.35 | PASS |  |
| TP1201 | 1=SL_VIN | 130.23, 103.25 | 79.77, 6.75 | PASS |  |
| TP1202 | 1=SL_VIN, 2=GND | 122.05, 103.80 | 87.95, 6.20 | PASS | 2 wire pads; no + / - mark |
| TP1203 | 1=SL_IN | 107.97, 101.32 | 102.03, 8.68 | PASS |  |
| TP1204 | 1=SL_DENP | 105.26, 102.13 | 104.74, 7.87 | PASS |  |
| TP1205 | 1=SL_OUT | 130.23, 105.75 | 79.77, 4.25 | PASS | label under J401 body |
| TP1401 | 1=AM_VBUS | 61.00, 120.65 | 149.00, -10.65 | PASS | 0.73 mm from board edge |
| TP1402 | 1=AM_PI_VBUS | 58.50, 120.65 | 151.50, -10.65 | PASS |  |
| TP1403 | 1=AM_EN | 56.00, 120.65 | 154.00, -10.65 | PASS |  |

Rails and key signals without a test point:

| Row | Status | Note |
|---|---|---|
| Every power rail | PASS | PV_POS, PV_NEG, CHG_VIN, CHG_OUT, CHG_BAT, CHG_LINK, CHG_BUS, CHG_REGN, CHG_DRV_SUP, PK_A1, PK_A2, P1/P2_PORT, P1/P2_PK, BAT_BANK, VBAT_SYS, PI_5V_BUCK, +5V_PI, PI_3V3, SL_VIN, SL_OUT, AM_VBUS, AM_PI_VBUS all have one; PI_5V_ANODE, CHG_OVP_MID, the four DC_MID and CHG_IN nodes do not |
| GND points | PASS | TP110, TP305 and pad 2 of TP111, TP112, TP203, TP1001, TP1202 |
| CE | PASS | TP114 |
| STAT / PG / INT | FAIL | pins unconnected (m-4) |
| TS | PASS | TP106 (CHG_TS); CHG_TS1 / CHG_TS2 nodes have none |
| I2C, Pi side of U106 | FAIL | only J1001.2 / .3 |
| I2C, charger side of U106 | FAIL | none |
| Enables | PASS | TP115, TP308..TP310, TP328..TP330, TP405..TP407, TP435..TP437, TP1005, TP117, TP1403, TP1203; P1/P2_CHG_EN and SL_SW_EN only at J1001 |
| Sense outputs | FAIL | SL_IS, SL_IMON, shunt Kelvin pairs: none |
| REGN, DRV_SUP | PASS | TP105, TP107 |
| SW nodes | PASS | TP102, TP103 (charger); PI_SW none |
| Current-limited first power-up | PASS | pack side: a Mini-Fit plug on J301 or wires on TP501 / TP305; PV side: J201 or wire pads TP203; charger output side: TP111 / TP112 |

What comes up, from the netlist. Pack port only, no Pi: PK_Ax, BAT_BANK (ideal diodes), VBAT_SYS (R501), then the Pi buck by its own EN divider (R1023 97.6k / R1007 10.7k, ratio 10.12; BRINGUP gives 11.59 to 12.94 V) and +5V_PI; PI_3V3 comes from the Pi, so U465, U501, U502 and U106 side B stay off; Starlink and AudioMoth stay off (R1211, R1402 pull-downs); the charger side stays dead (back-to-back charge switches, EN low without REGN). PV only, no packs: the charger runs (CE# low through JP102 / R122) and regulates CHG_BAT / CHG_BUS, the pack charge switches stay off without an NTC, VBAT_SYS stays at 0 V: the Pi rail cannot be brought up from PV alone.

### 2.7 BRINGUP.md, ORDER_NOTES short list and FIELD_SERVICE.md against the netlist

| Step | Status | Note |
|---|---|---|
| PV: TP202 = PV_NEG = Q201 drain | PASS | Q201.5..8 on PV_NEG, source GND |
| PV: silk "PV-, NOT GND" beside TP202 | FAIL | not on the board (m-2) |
| PV: TP201 = PV_POS after F201 | PASS | F201.2 on PV_POS |
| PV: D205 / D206 unpowered check | PASS | D205 PV_NEG to GND, D206 PV_POS to GND |
| Charger input: eight 100SXV15M C101..C107, C160 | PASS | |
| Charger input: R139 / C136 DNP, TP201 / TP101 / TP110 | PASS | |
| Power stage: U101 pins 19, 21, 25, 27 = HIDRV2, LODRV2, LODRV1, HIDRV1 | PASS | |
| Power stage: R131..R134 0R gate links, no gate-source resistors | PASS | gate nets have 2 pins each |
| Power stage: TP105 REGN, TP107 DRV_SUP through R127 10R | PASS | |
| Power stage: TP102 / TP103, snubbers R135 / C132, R136 / C133 DNP | PASS | under the lid blocks (m-4) |
| ICHG: TP118 to GND 22.61 k | PASS | R181 6.81k + R114 15.8k |
| ICHG: TP108 to GND 15.8 k | PASS | |
| ICHG: 6.81 k with a dock line high | PASS | Q110 + Q115 (Q111 + Q116) short CHG_ICHG_N to GND |
| ICHG: 8.44 k / 1.63 k with the A chain on | PASS | 15.8k in parallel with R179 1.82k = 1.632k |
| ICHG: J1001.1 = P1_CHG_EN, J1001.6 = P2_CHG_EN | PASS | |
| Starlink: TP1204 = DEN | PASS | SL_DENP = U1201.3 |
| Switch pairs: TP119 / TP120 / TP121 and Q110..Q117 roles | PASS | every FET named sits where the table says |
| A-enable drive: TP310, TP330, TP117, R177 / R178, R180 | PASS | 1 mA limit is hard to set on a bench supply (m-5) |
| Pull-downs: R180 2.7k, R429 + R430, R459 | PASS | |
| A2 window: CHG_TS2 2.80 / 3.85 / 2.05 / 4.81 / 0.97 V | PASS | recomputed 2.79 / 3.82 / 2.05 / 4.76 / 0.97 V; thresholds 2.23 V and 3.65 V (R146 / R147 / R148); every row decides as stated |
| OV barrier: TP111, TP112, TP113, TP116, TP115, R164 / R165 | PASS | refs and nets right; divider (124k + 10k) / 10k = 13.4; trip voltages not recomputed (OV threshold not re-read) |
| OV barrier: "with JP101 fitted" | FAIL | not assembled as the pack stands (B-1) |
| T13: J301 ckt 3 / 1, R501 BAT_BANK pad, TP307, TP302, Q305, Q306, C309 | PASS | C309 has no silk reference |
| T13: TP308 = U302 EN (drives Q305), TP309 = U303 EN (drives Q306), TP310 = U304 EN, U502 channel 1 | PASS | |
| T13-A2: J321, TP327..TP330, Q325, Q326, C329, C331 / C332, Q327 | PASS | |
| T13-P1: J401 ckt 2 / 1, TP404..TP407, Q403, Q404, C413, C415 / C416, Q405, channel 3 | PASS | |
| T13-P2: J431, TP434..TP437, Q433, Q434, C445 / C446, Q435, channel 4 = U502 pins 9 / 10 | PASS | TP labels there are unreadable (m-3) |
| T16: TP501 / TP305, TP1005, TP1001, TP1002, TP1004, C1013 | PASS | feedback ratio 1 + 75.96k / 10k = 8.596; EN divider ratio (97.6k + 10.7k) / 10.7k = 10.12 |
| T16: buck start 11.59 to 12.94 V, output 5.071 to 5.245 V | UNVERIFIED | 1.16 to 1.28 V at TP1005 x 10.12 = 11.7 to 13.0 V, consistent; the output window implies a 0.590 to 0.610 V reference; neither threshold was re-read in the datasheet |
| T16: "JP1002 as assembled (fitted)" | FAIL | B-1 |
| T16: "only C1006 / C1005" on the Pi side | FAIL | U1401.1 also on +5V_PI (m-5) |
| T18: J1701.3 / .4, D1701, D1704 | PASS | |
| D-085: J101.2 / J102.2 return, harness polarity check | PASS | |
| D-089: R152 / R153 22 ohm, D403 / D404 / D433 / D434, U101.24, U106.1, R1701 100R | PASS | |
| D-089: tags match the silk | FAIL | colours match; two tags not visible (M-2) |
| ORDER_NOTES step 1, 2, 3, 5 | PASS | |
| ORDER_NOTES step 4 "enable charging (CE)" | FAIL | no CE control (m-5) |
| ORDER_NOTES: `out/HARNESS.md` | FAIL | file missing (m-5) |
| FIELD_SERVICE: J201, isolator rule, tags, colours | PASS | Molex says not to mate live (55690002-SD note 9) |

### 2.8 Protection per input (from the netlist)

| Input | Status | First in line, and what a wrong plug does |
|---|---|---|
| PV, J201 | PASS | F201 10 A on pin 3, then D201 / D204 (PV_POS to PV_NEG, bidirectional 54 V), D206 and D207 to GND, D205 across Q201; Q201 in the return (gate R201 100k, D202 12 V, R202 1M, fast-off D203 / R203). Reversed leads: gate at or below source, D205 stands off 54 V, no loop. Only 6-circuit Mini-Fit on the board. Hot plug forbidden by the maker; isolator rule in FIELD_SERVICE |
| PV inrush into the 8 input polymers | UNVERIFIED | BRINGUP itself says not analysed |
| Packs, J301 / J321 | PASS | F301 / F321 10 A, then D306 / D326 (cathode on the pack node), then LM74700 pairs (discharge) and LM74800 pairs (charge). No reverse-blocking part: a reversed harness forward-biases the TVS and opens the fuse; LM74800 OUT is then driven negative (state/calcs/u105_out_negative.md, not re-read; owner decision D-085; the BRINGUP polarity check is the protection) |
| Docks, J401 / J431 | PASS | F401 / F431, D401 / D431, same stages; an enabled empty dock has live contacts (D-089g) |
| A-pack NTC, J101 / J102 | PASS | 2.2k 1206 series (R141 / R149), 5.1 V zener + Schottky clamp (D105 / D106, D108 / D109), 22R return (R152 / R153) that opens if the return wire meets pack + |
| Wing NTC, J402 / J432 | PASS | 4.7k series, PESD24VL1BA on both wires, 2.2k return |
| NTC or pack on the wrong header | FAIL | no hardware detection; a pack is then gated on another pack's temperature; tags are the only barrier and two are hidden (M-2) |
| Pi harness, J1001 | PASS | +5V_PI through Q1001 / U1002 (blocks back-feed), no fuse and no over-voltage cut (BRINGUP T16 states it); signal pins direct; keyed, only 20-way Micro-Fit |
| Starlink, J1201 | PASS | U1201 smart switch (limit, I2t), D1201 freewheel, D1204 TVS at the connector, pull-down R1211 |
| AudioMoth and UI, J1401 / J1402 / J1701 | PASS | U1401 current-limited switch, D1401 on D+ / D-, D1701..D1704 on the button and LED lines |

### 2.9 Jumpers and bypass strips

| Ref | Status | What it bridges, and the copper |
|---|---|---|
| JP101 (fitted) | FAIL | CHG_BAT to CHG_LINK, the whole charge current; not in the JLC BOM (B-1) |
| JP102 (fitted) | FAIL | CHG_CE_N (R122 4.7k to GND) to U101 CE#; not in the JLC BOM (B-1) |
| JP1002 (fitted) | FAIL | PI_5V_BUCK to PI_5V_ANODE; not in the JLC BOM (B-1) |
| JP1201 (fitted) | FAIL | SL_VIN to SL_OUT; not in the JLC BOM (B-1) |
| JP1001 (header, open) | FAIL | VBAT_SYS to PI_FORCE (R1022 86.6k into the buck EN divider); in neither the BOM nor the hand-fit table |
| JP103 (DNP) | PASS | CHG_BUS to PK_A1 (charger straight to the A1 fused node). CHG_BUS pad shares an F.Cu island with JP104, D107, TP112; the island reaches the bus by In2 0.80 mm x 10.0 mm, In3 0.80 mm x 4.3 mm and F.Cu 0.40 mm x 6.1 mm: the "0.8 mm inner straps" caveat is right |
| JP104 (DNP) | PASS | CHG_BUS to VBAT_SYS; same island; VBAT_SYS side is on a wide fill |
| JP302 (DNP) | PASS | PK_A1 to BAT_BANK, across Q305 / Q306; BAT_BANK pad leaves by B.Cu 0.40 mm x 14.6 mm: caveat right |
| JP322 (DNP) | PASS | PK_A2 to BAT_BANK; In2 0.40 mm x 7.3 mm: caveat right |
| JP431 (DNP) | PASS | P2_PK to BAT_BANK; F.Cu 0.40 mm x 5.1 mm: caveat right |
| JP401 (DNP) | FAIL | P1_PK to BAT_BANK; F.Cu 0.40 mm x 8.4 mm and no caveat (M-3) |
| Board works with the DNP strips out | PASS | discharge: fuse, PK node, LM74700 pair, BAT_BANK, R501, VBAT_SYS; charge: CHG_BAT, JP101, U105 pair, CHG_BUS, shunt, LM74800 pair, PK node, fuse. No DNP part is in either path |

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| M-01 | PASS | 40 / 40 outline segments and 8 / 8 holes match board_envelope_v6.json at 0.000 mm; thickness 1.6 both |
| M-02 | FAIL | R153 (0.45 +/- 0.10 mm high) under the J301 plug corner, 0.40 mm gap (M-1); no other part under a plug box |
| M-03 | PASS | plated, no net; nearest F copper 4.85 mm, B copper 3.86 mm from a hole centre against the 3.5 mm keep-out |
| M-04 | PASS | hole wall to edge 2.80 mm; no MLCC within 5.8 mm of a hole centre |
| M-05 | PASS | all 7 right-angle headers face their plug boxes in the envelope; Micro-Fit pegs 9.6 mm from the edge (10.16 max); J301 plug clash is under M-02 |
| M-06 | UNVERIFIED | board numbering matches the Molex drawings and BRINGUP; out/HARNESS.md does not exist |
| M-07 | FAIL | no polarity or pin text at any connector; silk holds references and 8 colour tags only |
| M-08 | PASS | F301..F431 and JP1001 on top, clear above; F201 soldered by decision |
| M-09 | N/A | no LED or button on the board; the panel button is on J1701 |
| M-10 | PASS | rests under J201, J401, F321, J1001; lid pads on L101, L1001; 8 screws |
| M-11 | PASS | User.2 rectangles with H< limits and PLAN_KO rule areas equal the envelope boxes; post rule areas miss In3 / In4 |
| M-12 | FAIL | no name, revision, date or warning text on any layer |
| M-13 | FAIL | 156 of 460 references hidden, 95 clipped by mask, 70 overlaps; charger TP cluster unreadable |
| M-14 | N/A | bottom silk layer is empty |
| B-01 | PASS | 24 rails with a pad; GND on TP110, TP305 and five wire-pad seconds |
| B-02 | FAIL | U101 STAT1 / STAT2 / PG / INT unconnected; no I2C pad either side of U106; CE, TS and enables have pads |
| B-03 | FAIL | no pad on any shunt sense pair (A1/A2/P1/P2_SNS, HUB_IN, ACP / ACN, SRP / SRN) |
| B-04 | FAIL | nearest GND pad to the ICHG pads TP108 / TP118 is TP111 pad 2, 25 mm away; pack-port tests use capacitor pads as return |
| B-05 | PASS | all 58 on top; closest body 0.48 mm (TP1003 to JP1001); TP102 / TP103 under the lid blocks only |
| B-06 | FAIL | references only, no net names; labels clipped or merged in two clusters |
| B-07 | PASS | JP101, JP102, JP1002, JP1201, R128, R131..R134 split the stages (but see B-1: four are missing from the BOM) |
| B-08 | FAIL | no LED on the board |
| B-09 | N/A | no programmable device on the board |
| B-10 | PASS | ORDER_NOTES 5-step list plus BRINGUP tests; errors listed in 2.7 |
| B-11 | UNVERIFIED | OV-barrier and body-diode tests are written; reversed-pack and short tests are only one-liners in state/PLAN.md |
| B-12 | PASS | ORDER_NOTES step 1 and the unpowered resistance tables in BRINGUP |
| B-13 | FAIL | no ESD handling line in ORDER_NOTES, BRINGUP or FIELD_SERVICE |
| B-14 | PASS | this audit; no author material was used as evidence |

## 3. What I verified and found correct
- Outline, hole positions, hole size, keep-outs and the enclosure's height boxes (2.1 to 2.3).
- Pad numbering and mating direction of J201, J301, J321, J401, J431, J1001 against 55690002-SD and SD-43045-001.
- Every reference, net and nominal value in BRINGUP except the items marked FAIL or UNVERIFIED in 2.7.
- The wire caveats for JP103, JP104, JP302, JP322, JP431 against the copper.
- Polarity marks of the polymer capacitors and the pin-1 / cathode graphics survive the 95 mask clippings.

## 4. What I could not verify
- Room for the mated plugs and wire bends beyond the board edge (Pi bay, PV notch): the shell and Pi models were not opened; the envelope's own check reports no conflict.
- The envelope keep-outs named in its rule 6 (ETH_UNDER_BAND, POST_S20_CABLE, PI_PLUG_ROOM, AUDIOMOTH_LEAD_NOTCH): no geometry for them is in the files read.
- Whether a 2-circuit Mini-Fit receptacle physically enters a 4- or 6-circuit header (pocket shapes in PS-45750-001 p.22 are not legible enough).
- The Pi end of the J1001 harness and every harness build detail: no harness document exists.
- Seated height of a 0891 fuse in the 3557-2 holder; JST VH tail length and header height axis; TO-277 and SMC maximum heights; M3 pan-head diameter (envelope model value used).
- Copper widths of the main power paths: my own erosion script gave false splits at Kelvin and small pads, so I report only track widths read directly from `tracks.json` and three copper renders. The power-path auditor owns that question.
- Bench behaviour of anything.

## 5. Checks of the checkers
- Re-derived the outline and hole match from `board_meta.json`, `footprints.json` and the envelope without using any author file.
- Cross-checked the shared dump against the Molex drawings (7.30 / 5.50 / 4.32 mm row and peg distances) before relying on its pad positions.
- Proved the BOM filter fault by reading the script and by grepping both output files; did not run the script.
- Compared committed and working-tree envelope files after normalising list order.
- Did not re-run DRC, ERC, the gate script or the power-path script (forbidden or not in this domain). No fault was seeded into any author script.

## 6. Scores (for this domain only)
- Electrical correctness: 7. Connector numbering, protection order and bring-up values agree with the netlist.
- Protection and safety: 6. Mix-up protection rests on tags, two of which are hidden; no reverse block on packs by decision.
- Thermal: not assessed here beyond the lid-block height fit.
- Manufacturability: 4. The assembly BOM drops four fitted parts and all connectors without saying so.
- Testability and bring-up: 5. 58 pads on the rails, but no status pins, no I2C pads, labels unreadable where they matter.
- Documentation and traceability: 4. No board identity, no harness document, stale enclosure files cited, bring-up notes not yet a procedure.
- Schedule realism: 6. Every fix above is under an hour of work before the order; after the order B-1 and M-1 become hand rework on every board.
