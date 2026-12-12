NOT FIT to order with the files as they stand: 2 BLOCKER, 3 MAJOR, 13 MINOR (auditor: fab files and JLC capability, AUDIT_PACK 10.6 fab part; 12 Dec 2026).

Scope: `out/fab/dome-a-core_gerbers_jlc.zip` (sha256 f30799d0...865256d4), `out/audit/gerbers/`, `out/ORDER_NOTES.md`, the board dump in `audit_data/`, JLCPCB live pages read today. No DRC, no refill, no export was run. Nothing in `kicad/`, `state/` (except this file) or `out/` was written. Two findings (B-2, M-2) are outside my domain; I hit them while checking paste and spacing and they are too serious to leave out. The owning auditors should confirm them.

Coordinates are KiCad board mm (x right, y down). "Gerber" numbers come from my own RS-274X / Excellon parser (`scratchpad/work/fab/gbr.py`); "dump" numbers come from `audit_data/*.json`. Where both exist they agree.

---

## 1. Findings

### B-1 BLOCKER. U101 (BQ25756) exposed-pad paste windows are rotated 90 degrees against the pad; six windows print paste across the mask gap onto the inner ends of 16 pins

- File / layer: `dome-a-core-F_Paste.gtp`; board footprint U101 at (171.8, 35.685), rot 180.
- Measured:
  - EP copper and mask opening (F_Cu flash `U101,37`, F_Mask flash): 4.5 mm in x by 3.5 mm in y, x 169.55 to 174.05, y 33.935 to 37.435.
  - The 12 paste apertures (0.9917 x 0.95 mm): 3 columns in x (170.633, 171.8, 172.967) by 4 rows in y (33.997, 35.122, 36.247, 37.372). The array spans x 170.137 to 173.463 and y 33.522 to 37.847, i.e. 3.33 x 4.33 mm: it is the pattern for a pad that is 3.5 wide and 4.5 tall.
  - Top row windows reach y 33.522. The EP ends at y 33.935. Pin pads 1 to 10 end at y 33.535. Bottom row windows reach y 37.847; EP ends at 37.435; pin pads 19 to 28 start at 37.835.
  - Each of the 6 outer windows has 0.409 mm2 off the EP. Total paste on solder mask 2.41 mm2; paste overlapping pin pads 0.045 mm2 (0.013 mm overlap). Paste on the EP is 8.85 mm2 = 56.2 % coverage, not the 71.8 % recorded in ORDER_NOTES line 72 / D-090c.
  - Pins whose inner pad end is touched by an EP paste window: 2 SDA, 3 INT#, 4 STAT1, 5 STAT2, 6 PG#, 7 CE#, 8 TS, 9 ICHG (top row) and 20 BTST2, 21 LODRV2, 22 PGND, 23 DRV_SUP, 24 REGN, 25 LODRV1, 26 BTST1, 27 HIDRV1 (bottom row).
- Reference: bq25756.pdf p.80 to p.82 (RRV0036A). Pins 1 to 10 sit on the 6 mm side; the EP long side (4.5 / land 4.6) runs along that side; the stencil is "12X (1.03) x (0.96)", 3 across the 3.6 mm width and 4 along the 4.6 mm length, "72% printed coverage". On this board the 10-pin rows run along x, so the windows must be 4 along x and 3 along y. The library footprint (`libs/copper-lcsc.pretty/TQFN-36_L6.0-W5.0-P0.50-BL-EP-1.kicad_mod`) has pad 37 as `size 3.5 4.5` rotated 270: the windows were laid out on the unrotated size. DRC already carries the warning `lib_footprint_mismatch` on U101.
- JLC: "Stencils are created based on the solder paste layer" (https://jlcpcb.com/blog/common-pcb-design-issues-recommendations). The stencil will print this pattern.
- In practice: a continuous paste deposit from the PGND pad across the 0.4 mm mask gap to the pin pads, under a 0.5 mm pitch QFN whose stand-off is 0.00 to 0.05 mm (bq25756.pdf p.80). Probable results: solder bridges EP to REGN / DRV_SUP / BTST1 / BTST2 / LODRV1 / LODRV2 / HIDRV1 / TS / CE# / ICHG / SDA (hidden under the part, X-ray only), or solder balls under the part. Any one of the REGN / DRV_SUP / BTST / gate bridges kills the charger. I cannot put a number on the bridge probability; the defect in the file is certain. No second spin.
- Fix (paste layer only, no copper change, no re-route): turn the 12 window pads 90 degrees about (171.8, 35.685): x = 171.8 +/-0.5625 and +/-1.6875 (width 0.95), y = 35.685 and +/-1.1667 (height 0.9917). Extent becomes 4.325 x 3.325 mm inside the 4.5 x 3.5 pad, coverage 71.8 %. Re-export F_Paste, re-check with a Gerber overlay of paste on copper.

### B-2 BLOCKER (cross-domain: BOM / CPL, found by the paste-versus-CPL check). 15 fitted SMD parts are missing from `BOM_JLC.csv` and `CPL_JLC.csv`

- Evidence: 42 components have paste apertures and are not in the CPL. 20 are DNP (correct). 7 are the SMT JST GH headers J101, J102, J402, J432, J1401, J1402, J1701 (hand-fit by D-014). The other 15 are fitted in the netlist (`audit_data/netlist_rerun.xml`, no `dnp` property) and in the board (`dnp` false, not excluded from position files):
  - C108, C109, C110, C111, C156, C157, C158, C159: all eight 2.2 uF 100 V X7R 1210 capacitors on CHG_VIN to GND (the ceramic input bank of the buck-boost; only C104 to C107 polymer and C112 100 nF remain on that net).
  - C1209 (SL_OUT to GND), D107 (Schottky, CHG_BUS to GND clamp), R138 (CHG_ILIM RC).
  - JP101 (1 mohm link CHG_BAT to CHG_LINK, "FITTED"), JP102 (0R, CHG_CE_N to CHG_CE_PIN), JP1002 (1 mohm link PI_5V_BUCK to PI_5V_ANODE, "FITTED"), JP1201 (1 mohm link SL_VIN to SL_OUT, "FITTED").
- Cause 1, `out/fab/bom_raw.csv` line 3: `"C108,C109,C110,C111,C136,C156,C157,C158,C159,C1209", ... ,"DNP"`. kicad-cli groups by Value / Footprint / LCSC, C136 is DNP, the group's `${DNP}` cell reads DNP, and `scripts/jlc_bom_cpl.py` line `if r.get("DNP", "").strip() not in ("", "0"): continue` drops the whole group. Same for line 35 (D103, D104 DNP + D107 fitted) and line 97 (R137 DNP + R138 fitted).
- Cause 2, `scripts/jlc_bom_cpl.py`: `handfit = lambda ref: ref.startswith(("J", "TP", "NT")) ...`. "J" also matches JP101, JP102, JP1002, JP1201 (and JP1001).
- 351 fitted SMD footprints on the board minus 22 = 329 = the CPL row count. The "329 parts, all with an LCSC number" line in AUDIT_PACK section 3 hides the loss.
- In practice: JLC delivers boards with the charger output link, the Pi 5 V link and the Starlink link open, the CE link open, and the charger input with no ceramic capacitors. `out/BRINGUP.md` lines 87 and 121 assume JP101 and JP1002 "as assembled (fitted)". Enabling the charger without C108 to C111 / C156 to C159 puts the whole hot-loop ripple on four polymer cans and the layout inductance.
- Fix: add `DNP` to the BOM `--group-by` (or export ungrouped) and match hand-fit refs with a regex such as `^(J\d|TP\d|NT\d)`; rebuild; assert "every fitted SMD ref not on the hand-fit list is in both files" (expected 344 rows if the 7 GH headers stay hand-fit). The script today has no check that can fail on a dropped part.

### M-1 MAJOR. Outer-layer (2 oz) copper spacing is 0.127 mm at 1,164 places, not 0.15 mm; the DRC gate has been running with an effective 0.127 mm clearance

- Measured (dump, and independently from the Gerber regions; both give 0.1271 to 0.1275 mm):
  - F.Cu: 1,086 zone-fill-to-other-net pairs below 0.15 mm (452 pad, 334 track, 189 via, 111 zone-to-zone). Also pad-to-track 0.135 mm at C147 (130.82, 43.62) CHG_LINK / CHG_OVP_MID and 0.1375 mm at U501 (102.87, 25.57) PI_3V3 / GND; track-to-track 0.1375 mm GND / PI_3V3 at (103.32, 27.88); pad-to-via 0.1456 mm at Q108 (132.45, 51.5).
  - B.Cu: 78 pairs at 0.1275 mm (57 via-to-zone, 21 track-to-zone), e.g. BAT_BANK track to CHG_BUS fill at (73.56, 64.55).
  - In1 / In4: 633 via / pad to plane pairs at 0.1275 mm. In2: one track-to-via at 0.1329 mm, P1_SNS_P / P1_DC_CAP near (121.68, 50.65).
  - Track width: 896 segments on F.Cu and 240 on B.Cu are 0.15 mm.
  - `dome-a-core-job.gbrjob` states it itself: Outer `PadToPad 0.127, PadToTrack 0.127, TrackToRegion 0.127, RegionToRegion 0.127`.
- Probable cause (not proven by a DRC run, which I may not make): `dome-a-core.kicad_dru` has the unconditional Copper-managed rule `(rule "Copper jlc: copper clearance" (constraint clearance (min 0.127mm)))`. A custom rule outranks net-class clearance and zone local clearance (99 zones are set to 0.2 mm, 18 to 0.6 mm; all fill at 0.127). So "0 errors" was measured against 0.127, while `.kicad_pro` shows 0.15 and AUDIT_PACK / D-095a claim 0.15 / 0.15.
- JLC limit for 2 oz: "2 oz, multilayer: 0.15 / 0.15 mm (6 / 6 mil)" (https://jlcpcb.com/capabilities/pcb-capabilities). The copper-weight article, last updated 10 Nov 2026, says "2oz | Any-layer FR4 | 0.16 mm (6.5 mil)" (https://jlcpcb.com/help/article/jlcpcb-copper-weight). The pages conflict; the stricter value is 0.16 mm. The board is below both on spacing (0.127) and below the stricter one on width (0.15). POFV adds a cap-plating step on the outer layers, which does not make fine etching easier.
- In practice: JLC's CAM check flags 5 mil gaps on 2 oz. Expect an engineering query (a day or more), a request to widen or to drop to 1 oz, or JLC trimming pours on its own. If it is built as is, gaps this size on 70 um copper are where shorts and near-shorts appear; the E-test catches hard shorts, not thin residual gaps in a board that then sits at up to 53 V in humid air.
- Fix: make that rule 0.15 mm (0.16 or more if the stricter page is taken), or scope it to inner layers; refill; re-run DRC and the neck / power-path gate (the pours shrink from 0.127 to 0.2 mm clearance, so necks can open); clear the five non-pour spots listed above. Or an owner decision: keep the files and ask JLC in writing, before paying, whether they accept 0.127 mm pour clearance on 2 oz. Inner layers at 0.5 oz are fine at 0.127 (JLC 0.09).

### M-2 MAJOR (cross-domain: PV clearance, same root as M-1). PV spacing in the fab data is not what AUDIT_PACK section 5 / D-054 / D-079 record

- Measured from the dump (`work/fab/pv.py`, `pv2.py`):
  - PV+ to PV-: PV_CONN_P fill to PV_NEG fill 0.325 mm on B.Cu at (208.96, 139.12) and 0.369 mm on F.Cu at (207.16, 138.25). Recorded rule: 1.0 mm.
  - PV nets to GND: 0.127 mm on F.Cu, e.g. PV_POS fill to D207.2 at (196.34, 96.9), CHG_VIN fill to C108.2 at (184.43, 63.72), CHG_ACP pads D111.1 / C116.1 / R103.2 to the GND fill; 0.127 mm on In1 and In4 between the GND plane and J201.1 (PV_NEG), J201.3 (PV_CONN_P) and TP203.1 (PV_POS). Recorded PV-class baseline: 0.6 mm.
  - PV_POS fill to R109 pad (CHG_ACOV, class Stage) 0.137 mm; PV_Q_D fill to R201 pad (PV_Q_G) 0.127 mm.
- Probable cause (not proven by a DRC run): (a) the unconditional 0.127 mm rule replaces the PV class's 0.6 mm wherever no later D-054 rule matches (GND is class Power; "PV to signal" excludes Power and Stage); (b) the rule "D-079 pads of one footprint exempt" uses `A.Parent == B.Parent`, which is also true for two items that have no parent footprint (fills, tracks, vias), so it gives 0.15 mm to every PV fill / track pair and overrides "PV+ to PV- 1.0 mm".
- In practice: at 53.3 V (D-061) the project's own notes quote IPC-2221B Table 6-1 as 0.13 mm for coated external copper (B4, DRU comment at D-088) and 0.6 mm for uncoated external copper (B2, D-054). The outer layers sit at 0.127 mm: at the coated figure with no margin, 4.7 times under the figure the design recorded as its basis, on a board for an unattended humid site. I did not re-read the standard, and I have no figure on file for internal layers. Not a certain failure; it is a recorded rule that the checker did not enforce.
- Fix: with the M-1 rule change, add `A.Type == 'Pad' && B.Type == 'Pad'` to the same-footprint exemption, refill, and read the new DRC list. Owner decision if 0.127 / 0.33 mm is to be accepted as built.

### M-3 MAJOR (order-day wording). The POFV list in ORDER_NOTES covers 39 of 124 in-pad vias and none of the 6 U1201 thermal holes; if the order is placed "per the list", 85 vias in solder pads stay open

- Count (every via whose 0.2 / 0.3 mm hole lies in or touches an SMD pad on F.Cu; none on B.Cu; all same-net): 124 vias on 107 pads. 74 are 0.4 / 0.2, 35 are 0.85 / 0.3, 15 are 0.6 / 0.3. 93 holes are fully inside the pad, 31 straddle the pad edge. 116 holes are under a paste aperture. Table in section 3.
- ORDER_NOTES names 12 pads (15 vias), the U101 EP (16) and cites `out/routing/s19/d093_audit.json`, which is a 10 Dec file with 10 entries (9 still match; R106.2 moved 0.25 mm). Missing: 85 vias on 84 pads: 62 x 0.4 / 0.2, 15 x 0.6 / 0.3, 8 x 0.85 / 0.3. Examples at pad centre of small parts: R1001.1, R1703.1 (0402), R104.2, R1205.2, R1002.1, R1003.1 (0603), C308.1, C328.1, C412.1, C442.1, Q306.4, Q308.4, Q408.4, Q438.4 (gate pads), U303.5, U323.2, U435.2 / .5, U1002.5; and the WSON / VQFN pins U105.1 / .7 / .8, U304.5 / .8 / .11, U324.5 / .6 / .8 / .11, U407.5 / .8 / .11, U437.5 / .7 / .11, U502.7 / .11, U1001.1.
- Also not on the list: U1201 pin 15, six 0.3 mm plated holes that are footprint pads, drilled as tool T3 "ComponentDrill", in the exposed pad; four of the six are under the EP paste.
- JLC: resin fill is selectable per via: "add a note or an image showing which vias to fill, or specify all vias of a given diameter"; "Specify the plugging hole diameter in the order remarks"; with Gerbers "attach an image marking the vias" (https://jlcpcb.com/help/article/pcb-via-covering, https://jlcpcb.com/blog/five-via-finishes). ORDER_NOTES line 13 has the right remark ("all vias (0.2 and 0.3 mm drill)") but lines 13 to 16 then list "the in-pad vias that need it" and line 88 says "Name them in the order remarks with the others". A remark that names vias invites JLC to fill only those.
- Does the list matter? No, if and only if the remark is by hole size and says all. Every 0.2 and 0.3 mm hole on this board is a via or a thermal via; the smallest real component hole is 1.0 mm. Write exactly this and nothing that names pads:
  "Via covering: Epoxy filled and capped (POFV) for ALL holes of 0.20 mm and 0.30 mm on the whole board: 257 holes of 0.20 mm and 613 holes of 0.30 mm (607 vias + 6 thermal holes in the U1201 pad). None of them is a component hole. Do not fill the holes of 1.0 mm and larger. Solder mask covers every via except where it lies in a pad opening."
  Select "Confirm production file" and check the fill on JLC's production file.
- All in-pad drills are 0.2 or 0.3 mm: inside JLC's fill range on every page (capabilities "0.15 to 0.55 mm"; via-covering article "should not be larger than 0.5 mm"; POFV news "0.2 to 0.5 mm", https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv). Pad over hole: POFV guide "Minimum pad size = Drill diameter + 0.15mm" (https://jlcpcb.com/help/article/via-in-pad-pofv-guide): 0.35 / 0.45 needed, 0.40 / 0.45 / 0.60 / 0.85 present. "More than 0.45 mm from regular PTHs or NPTHs" (news page): the closest via to a component hole is 0.5 mm or more.

### MINOR

- m-1. Solder-mask dams on 2 oz. JLC: "Bridge, 2 oz: 0.20 mm for any colour"; expansion "1:1" (capabilities page). Gerber mask is 1:1 with the pads. Dam widths: U106 (VSSOP-8) 0.150 mm; U101, U465, U501, U1201 0.200 mm; U1001 0.229; U105, U304, U324, U407, U437, U502 0.250. After JLC's own mask compensation the dams at U106 and at the four 0.200 mm parts will most likely be removed (one window per pin row). Expect a query "bridge too narrow, open as a window?"; answer ready: yes. Raises bridging risk at U101's pins a little; do not combine with B-1.
- m-2. Silkscreen. 1,092 strokes are 0.12 mm wide and 59 reference designators are 0.8 mm high; JLC: line ">=0.15mm", text height "40 mil (1.0mm)" (capabilities). Silk is not subtracted from mask openings in the Gerber (12.7 mm2 of text over openings; the 95 `silk_over_copper` items): JLC clips it. Footprint graphics lose at most 0.9 % (the 8 polymer-cap outlines, Q103); I found no polarity or pin-1 graphic that is cut away, but I did not identify each mark by eye. D110's designator is cut by the board edge.
- m-3. J1001 (20 pads, 1.02 mm drill, 1.5 mm pad): annular ring 0.24 mm. JLC row "PTH, multilayer 2 oz: 0.254 mm or above" (general ">=0.20mm"). 0.014 mm short of the 2 oz row; passes the general row.
- m-4. Surface finish. `gbrjob` says `"Finish": "HAL lead-free"`. JLC: HASL "not supported on FR-4/HDI with 6 or more layers" (capabilities); 6-layer page: "Surface finish: ENIG 2u\"" (https://jlcpcb.com/6-layer-pcb). ORDER_NOTES does not state a finish. The form will force ENIG; price it.
- m-5. Stack-up. The board file / gbrjob build (prepreg 0.2104 / core 0.3 / prepreg 0.3584 / core 0.3 / prepreg 0.2104, outer 0.070, inner 0.0152) is not one of JLC's tables (https://jlcpcb.com/impedance lists 18 six-layer codes, every table with 0.035 mm outer copper; "the calculator only supports 1 oz" outer, https://jlcpcb.com/help/article/User-Guide-to-the-JLCPCB-Impedance-Calculator). No impedance-controlled net depends on it. Order with impedance control "No" and no stack-up requirement; JLC picks the build. ORDER_NOTES says nothing on this.
- m-6. Via price tier. 90 vias are 0.4 / 0.2. JLC: "0.2 or 0.25 mm holes with via diameter under 0.45 mm cost more" (capabilities). Not in ORDER_NOTES (D-095a notes only that 0.45 / 0.2 is at the line).
- m-7. NPTH to copper. The In1 / In4 GND plane is 0.200 mm from the edge of all eight 3.0 mm NPTH holes (J201, J301, J321, J401, J431, J1001 x2); In2 track CHG_TS_LEAD 0.374 mm from J301's. JLC minimum "NPTH to track: 0.2mm" (met with zero margin); JLC's design note: "Leave at least 2mm clearance between npth and copper traces" (https://jlcpcb.com/blog/common-pcb-design-issues-recommendations).
- m-8. Zip contents. Two drill-map Gerbers (format 4.5, the 13 layer files are 4.6) and the `.gbrjob` are in the upload; JLC's KiCad guide asks for the Gerbers and "both .drl drill files". Harmless in my reading, but they are two extra `.gbr` files for JLC's layer detection; leave them out. Drill table has 1.00 mm (JP1001 x2) and 1.02 mm (J1001 x20) as separate tools.
- m-9. Paste on parts that are not placed: the 20 DNP parts and the 7 hand-fit GH headers get stencil apertures (solder bumps after reflow; no harm, hand-fitting onto bumps is slightly harder).
- m-10. Copper to edge is 0.3005 mm on F, In1, In4, B (JLC routed edge ">=0.2 mm": pass). JLC's V-cut needs ">=0.4 mm". If JLC adds assembly rails (Standard PCBA: edge rails and fiducials "Necessary", https://jlcpcb.com/capabilities/pcb-assembly-capabilities) they must be joined by mouse bites or routing, not V-cut; the outline is also not a rectangle. Have that answer ready.
- m-11. `out/routing/s19/d093_audit.json` is stale (10 vias, 10 Dec; the board now has 90 vias of 0.4 / 0.2). AUDIT_PACK section 5 says 0.4 / 0.2 vias sit "only at a pad of their own net": 16 of the 90 touch no pad (list in section 3); two of them, GND at (122.70, 48.20) and (94.90, 50.70), sit 0.155 mm from another net's FET pad (Q408.5 / Q308.5). The DRU rule only tests "intersects a courtyard".
- m-12. `state/calcs/trace_widths.md` line 179 says "No power net is routed on an inner layer" and gives inner widths for 1 oz. The board has 0.25 to 1.0 mm tracks of nets typed 7.4 to 12.6 A on In2 / In3 at 0.5 oz (BAT_BANK 63 mm, CHG_BUS 41 mm, CHG_OUT 34 mm, VBAT_SYS 15 mm, P2_PK 19 mm, PV_POS 35 mm, CHG_VIN 22 mm and others). IPC-2221 internal, 0.5 oz, 20 K: 0.37 A at 0.3 mm, 0.46 A at 0.4 mm, 0.75 A at 0.8 mm, 0.89 A at 1.0 mm. No calc covers them. JLC will build 0.5 oz inner (its default), so nothing assumes an unbuildable weight; whether any of these tracks is a sole current path is for the power-layout audit (not verified here).
- m-13. Copper balance: F 33.7 %, In1 96.2 %, In2 6.1 %, In3 4.1 %, In4 96.4 %, B 19.4 % of the board area. Planes are symmetric; the 2 oz outers are 34 % against 19 %. Some bow risk on a 206 x 150 mm board; no action unless JLC raises it.

---

## 2. What I verified and found correct

- The 18 files in the zip are byte-identical to `out/audit/gerbers/` and to `kicad/dome-a-core/copper-out/fab/gerbers/` (sha256 of every file).
- Six copper layers, positive, in order: gbrjob and X2 `Copper,L1,Top` .gtl, `L2,Inr` .g1, `L3` .g2, `L4` .g3, `L5` .g4, `L6,Bot` .gbl. JLC's KiCad guide: In1.Cu "is still written as .G1" (https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-9); JLC detects ".G1 and .G2" and does not read ".GP1 / .GP2" (https://jlcpcb.com/help/article/suggested-naming-patterns).
- Every layer file: `%FSLAX46Y46*%`, `%MOMM*%`, `TF.SameCoordinates,Original`, only `%LPD*%`. In1 and In4 are each one positive region (20,279 and 20,313 mm2). Excellon: `METRIC`, decimal, absolute, PTH and NPTH separate.
- Drill against board: 946 plated hits = 864 vias + 82 pads, equal by size (0.2 x257, 0.3 x613, 1.0 x2, 1.02 x20, 1.3 x10, 1.6 x16, 1.7 x2, 1.8 x18, 3.4 x8), every hit within 0.0007 mm of its board position. A via or pad flash sits under every hit on F and B (946 / 946) and on the inner layers (938 / 946; the eight 3.4 mm mounting holes have no inner pad). NPTH 8 / 8 (3.0 mm). No slots.
- Outline: 40 segments, every end point shared by exactly two, one closed polygon of 21,687.0 mm2, identical to the dump.
- Stale-export test: per layer the Gerber draw count and width histogram equal the dump (F 2366, In2 385, In3 327, B 429), zone area equals the stored fills (F 5280.2, B 2739.9 mm2), 864 via flashes on each layer, board md5 unchanged since `md5_before.txt`.
- Mask: an opening for each of the 1,234 front and 84 back pads that carry a mask layer, 1:1 with the pad. Pads without an opening are by design (20 Kelvin tabs under the 2512 strips, 16 net-tie pads, the U1201 thermal holes on the back). No via hole is exposed on the back; on the front only the in-pad ones. Fiducials: 1.0 mm copper, 2.0 mm opening, 4.0 mm or more from the edge, 1.07 mm or more to other copper, asymmetric.
- Paste: none on test points, fiducials, mounting holes or through-hole parts; every CPL part has paste on every pad; no paste outside pad copper except U101 (B-1).
- Hole to hole: the dump has exactly 9 pairs under 0.5 mm (the same 9 as DRC), all via-to-via, 0.415 to 0.499 mm; JLC "Via hole-to-hole: 0.2mm", "Pad hole-to-hole: 0.45mm". Table in section 3.
- Via sizes: 0.85 / 0.3 x553, 0.45 / 0.2 x167, 0.4 / 0.2 x90, 0.6 / 0.3 x54; JLC multilayer "0.15 mm hole size / 0.25 mm via diameter", "Via diameter should be 0.1 mm larger than the hole (0.15 mm preferred)". No copper-weight limit on the 0.2 mm drill is published; 1.6 mm / 0.2 mm is 8:1.
- Via hole to other-net copper: 0.2275 mm or more on every layer (JLC 0.2). Mask opening to other-net copper: 0.127 mm or more (JLC 0.09).
- Board 206.05 x 149.8 mm: inside JLC's 6-layer maximum (656 x 586 mm) and both PCBA classes (Economic 10 x 10 to 470 x 500, Standard 70 x 70 to 460 x 500).
- 2 oz outer on 6 layers, 1.6 mm, with 0.5 oz inner: offered ("Finished outer layer, multilayer: 1 oz / 2 oz"; inner "0.5 oz / 1 oz / 2 oz", default 0.5 oz; 6-layer page the same). The board file assumes 0.5 oz inner (0.0152 mm x4, D-097a).
- KiCad 10.0.7 wrote the board, both DRC runs, the ERC, the Gerbers and the drill files. Board saved 03:21:30, DRC 03:21:36 / 03:21:40, Gerbers 03:23:07. DRC with refill and on stored fills agree (0 / 0 / 0, 179 warnings, same types); the export used `--check-zones`; parity 0.

## 3. Coverage

| Check | Status | Number / note |
|---|---|---|
| A zip = audit Gerbers | PASS | 18 / 18 sha256 equal |
| A six copper layers, order (gbrjob, X2) | PASS | L1 to L6 |
| A extensions as JLC reads them | PASS | .gtl .g1 .g2 .g3 .g4 .gbl |
| A mask, paste, silk, Edge, PTH, NPTH files | PASS | all present; B paste / B silk empty (all parts on top) |
| A origin, units, number format | PASS | 4.6 mm absolute, same origin; drill maps 4.5 (m-8) |
| A polarity, In1 / In4 positive | PASS | no LPC anywhere |
| A drill hits vs dump | PASS | 946 / 946, max offset 0.0007 mm |
| A drill hits on copper | PASS | F / B 946, inner 938 (8 mounting holes padless inside) |
| A NPTH hits | PASS | 8 / 8 |
| A slots | N/A | none |
| A outline closed | PASS | 1 contour, 21,687.0 mm2 |
| A copper back from edge | PASS | 0.3005 mm min (F, In1, In4, B), 0.525 (In2, In3) |
| A mask opening per pad | PASS | 1,234 + 84 |
| A paste only on placed SMD pads | FAIL | 42 unplaced parts have paste; 15 of them should be placed (B-2) |
| A U101 12-window paste | FAIL | B-1 |
| A vias under mask | PASS | back 0 exposed; front 122 in-pad only |
| A stale export | PASS | counts and areas equal |
| B 2 oz outer, 6 layers, 1.6 mm offered | PASS | capabilities + 6-layer page |
| B inner weight assumed = buildable | PASS | 0.5 oz (JLC default) |
| B stack-up code for 2 oz outer | UNVERIFIED | no JLC page shows a 6-layer table with 0.070 outer |
| B board dielectric build = a JLC table | FAIL | m-5 (harmless without impedance control) |
| B calcs vs inner weight | PASS | none needs 1 or 2 oz inner; inner power tracks uncovered (m-12) |
| C 2 oz outer track width | FAIL | 0.15 mm: at 0.15 (capabilities), under 0.16 (copper-weight article) |
| C 2 oz outer spacing | FAIL | 0.127 mm (M-1) |
| C inner track / space at 0.5 oz | PASS | 0.15 / 0.1275 vs 0.09 |
| C via drill / diameter / ring, four sizes | PASS | ring 0.10 to 0.275 |
| C 0.2 mm drill with 2 oz, 1.6 mm | PASS | no restriction published |
| C PTH annular ring | FAIL | 0.24 at J1001 vs 0.254 (2 oz row); m-3 |
| C POFV rules | PASS | holes 0.2 / 0.3; pads >= drill + 0.15; ENIG |
| C hole to hole | PASS | 9 pairs >= 0.415 vs 0.2 |
| C copper to NPTH | PASS | 0.200 vs 0.2 (m-7) |
| C mask expansion | PASS | 1:1 |
| C mask bridges on 2 oz | FAIL | 0.150 at U106, 0.200 at four ICs (m-1) |
| C mask opening to neighbour copper | PASS | >= 0.127 vs 0.09 |
| C silk on pads | PASS | clipped by JLC; no mark lost that I could find |
| C silk line / text minimum | FAIL | 0.12 mm x1,092; 0.8 mm x59 (m-2) |
| C board size, fab and PCBA | PASS | 206 x 150 |
| C PCBA class JLC assigns (Economic / Standard) for 6 layers, 2 oz, POFV | UNVERIFIED | page gives no copper-weight row |
| D in-pad vias found | PASS | 124 + 6 U1201 pad holes |
| D in ORDER_NOTES list | FAIL | 85 + 6 missing (M-3) |
| D in-pad drill in 0.15 to 0.5 | PASS | 0.2 x74, 0.3 x50 (+6) |
| D vias within 0.35 mm of an opening | PASS | 187 more (not in a pad); all are epoxy-filled under "all vias", none needs ink plugging |
| D order remark unambiguous | FAIL | M-3 text |
| E queries JLC may raise | PASS | list below |
| E order options stated | FAIL | 19 of 28 unstated (table below) |
| F KiCad version | PASS | 10.0.7 everywhere |
| F fills current at export | PASS | two DRC runs equal; `--check-zones` |
| F parity | PASS | 0 |

Totals: 48 checks: 34 PASS, 11 FAIL, 2 UNVERIFIED, 1 N/A.

### Hole pairs under 0.5 mm edge to edge (all found from the dump; JLC via hole-to-hole 0.2 mm)

| Hole A (via dia / drill, net, x, y) | Hole B | Centre distance | Edge gap | Nets | Verdict |
|---|---|---|---|---|---|
| 0.45 / 0.2 CHG_ICHG (169.550, 31.740) | 0.45 / 0.2 CHG_CE_PIN (169.591, 31.126) | 0.615 | 0.415 | different | PASS |
| 0.45 / 0.2 PI_5V_EN (29.529, 133.466) | 0.45 / 0.2 PI_5V_PG (29.896, 132.965) | 0.621 | 0.421 | different | PASS |
| 0.45 / 0.2 PI_MODE (28.087, 128.710) | 0.45 / 0.2 PI_5V_EN (28.199, 129.349) | 0.649 | 0.449 | different | PASS |
| 0.45 / 0.2 I2C_A_SCL (167.983, 23.325) | 0.45 / 0.2 I2C_A_SDA (167.993, 22.675) | 0.650 | 0.450 | different | PASS |
| 0.40 / 0.2 CHG_TS (170.550, 32.685) | 0.45 / 0.2 CHG_CE_PIN (171.170, 32.480) | 0.653 | 0.453 | different | PASS |
| 0.45 / 0.2 SL_SW_EN (106.423, 97.661) | 0.45 / 0.2 SL_IS (107.015, 97.340) | 0.673 | 0.473 | different | PASS |
| 0.40 / 0.2 BTN_LED (49.560, 29.830) | 0.45 / 0.2 BTN_LED (49.080, 30.330) | 0.693 | 0.493 | same | PASS |
| 0.45 / 0.2 CHG_ICHG_N (165.961, 31.183) | 0.45 / 0.2 CHG_FB (165.968, 30.489) | 0.694 | 0.494 | different | PASS |
| 0.45 / 0.2 CHG_ILIM (167.458, 30.624) | 0.45 / 0.2 CHG_FBG (167.580, 29.935) | 0.699 | 0.499 | different | PASS |

No via-to-component-hole or component-hole pair is under 0.5 mm. Pad-to-pad copper between the two vias of each pair is 0.165 to 0.249 mm.

### 0.4 / 0.2 vias that touch no pad (16)

(170.55, 32.69) CHG_TS; (168.05, 34.43) CHG_FB, 0.155 mm from C129.2 (CHG_SRN); (122.70, 48.20) GND, 0.155 mm from Q408.5; (94.90, 50.70) GND, 0.155 mm from Q308.5; (25.20, 143.82) GND; (175.42, 34.93) CHG_ACUV; (175.45, 32.62) CHG_ACOV; (123.85, 48.05) P1_CHG_ENP; (135.25, 50.95) CHG_OVP_OV; (134.55, 50.20) CHG_OVP_EN; (96.10, 50.80) A1_CHG_EN; (44.98, 145.12) BTN_LED; (71.68, 60.00) A2_DDB_EN; (29.45, 129.85) PI_FB; (136.70, 51.60) CHG_OVP_SW; (48.95, 51.60) P2_DC_HG.

### All in-pad vias (hole in or touching an SMD pad). "Listed" = named in ORDER_NOTES, or in the cited d093 file, or the U101 EP

| Ref.pad | Footprint | Pad mm | Via x count | Position(s) | Hole | Pad has | DNP | Listed |
|---|---|---|---|---|---|---|---|---|
| C1003.2 | C_1210_3225Metric | 1.15x2.7 | 0.60/0.3 x1 | 38.94,147.81 | in | paste |  | NO |
| C104.2 | CAP-SMD_BD8.0-L8.3-W8.3-LS | 4.6x1.6 | 0.60/0.3 x1 | 195.46,76.94 | in | paste |  | NO |
| C105.2 | CAP-SMD_BD8.0-L8.3-W8.3-LS | 4.6x1.6 | 0.60/0.3 x1 | 186.50,76.94 | in | paste |  | NO |
| C106.2 | CAP-SMD_BD8.0-L8.3-W8.3-LS | 4.6x1.6 | 0.60/0.3 x1 | 177.54,76.94 | in | paste |  | NO |
| C107.2 | CAP-SMD_BD8.0-L8.3-W8.3-LS | 4.6x1.6 | 0.60/0.3 x1 | 168.58,76.94 | in | paste |  | NO |
| C113.2 | C_1206_3216Metric | 1.15x1.8 | 0.60/0.3 x1 | 179.01,33.35 | in | paste |  | NO |
| C120.1 | C_0805_2012Metric | 1.0x1.45 | 0.85/0.3 x1 | 172.25,40.65 | in | paste |  | yes (named) |
| C1204.1 | C_0402_1005Metric | 0.56x0.62 | 0.40/0.2 x1 | 107.18,96.63 | in | paste |  | yes (d093 file) |
| C127.2 | CP_Elec_8x6.9 | 4.15x1.9 | 0.60/0.3 x1 | 159.55,75.84 | in | paste |  | NO |
| C130.2 | C_0603_1608Metric | 0.9x0.95 | 0.60/0.3 x1 | 167.21,37.33 | in | paste |  | NO |
| C131.1 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 155.15,40.12 | in | paste |  | yes (d093 file) |
| C131.2 | C_0603_1608Metric | 0.9x0.95 | 0.60/0.3 x1 | 155.35,41.67 | in | paste |  | NO |
| C133.2 | C_0603_1608Metric | 0.9x0.95 | 0.60/0.3 x1 | 153.31,47.59 | in | paste | DNP | NO |
| C135.2 | C_0603_1608Metric | 0.9x0.95 | 0.60/0.3 x1 | 159.43,41.69 | in | paste |  | NO |
| C137.2 | CP_Elec_8x6.9 | 4.15x1.9 | 0.60/0.3 x1 | 150.95,76.24 | in | paste |  | NO |
| C147.1 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 131.95,46.52 | in | paste |  | yes (named) |
| C158.2 | C_1210_3225Metric | 1.15x2.7 | 0.60/0.3 x1 | 193.53,60.40 | in | paste |  | NO |
| C308.1 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 93.19,54.93 | in | paste |  | NO |
| C311.1 | C_0603_1608Metric | 0.9x0.95 | 0.85/0.3 x1 | 95.70,57.83 | in | paste |  | yes (named) |
| C312.2 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 93.23,55.94 | straddles edge | paste |  | NO |
| C328.1 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 72.64,54.63 | in | paste |  | NO |
| C412.1 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 121.38,52.43 | in | paste |  | NO |
| C416.1 | C_0603_1608Metric | 0.9x0.95 | 0.85/0.3 x1 | 122.92,53.89 | in | paste |  | yes (named) |
| C442.1 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 49.44,54.88 | in | paste |  | NO |
| C442.2 | C_0603_1608Metric | 0.9x0.95 | 0.85/0.3 x1 | 50.59,55.40 | straddles edge | paste |  | NO |
| C501.1 | C_0603_1608Metric | 0.9x0.95 | 0.40/0.2 x1 | 100.24,27.61 | in | paste |  | yes (d093 file) |
| D104.3 | TO-277A | 4.8x4.72 | 0.85/0.3 x2 | 158.00,47.30; 159.30,47.30 | in | mask only | DNP | yes (named) |
| D105.2 | D_SOD-123 | 0.9x1.2 | 0.60/0.3 x1 | 191.97,33.04 | in | paste |  | NO |
| D107.3 | TO-277A | 4.8x4.72 | 0.85/0.3 x1 | 119.76,28.93 | in | mask only |  | yes (named) |
| D112.1 | Nexperia_CFP3_SOD-123W | 1.2x1.2 | 0.85/0.3 x1 | 181.25,36.53 | in | paste |  | NO |
| NT301.2 | NetTie-2_SMD_Pad0.5mm | 0.5x0.5 | 0.40/0.2 x1 | 98.72,55.59 | in | under mask |  | NO |
| NT402.2 | NetTie-2_SMD_Pad0.5mm | 0.5x0.5 | 0.40/0.2 x1 | 126.86,51.41 | in | under mask |  | NO |
| Q1001.4 | TDSON-8_L5.1-W5.9-LS6.2-P1 | 1.5x0.7493 | 0.40/0.2 x1 | 28.62,144.97 | in | paste |  | NO |
| Q108.8 | Infineon_PG-TDSON-8_BSC070 | 4.56x4.0 | 0.85/0.3 x1 | 130.80,55.30 | in | paste |  | NO |
| Q115.2 | TO-236AB_L2.9-W1.3-P0.95-L | 1.4x0.6 | 0.60/0.3 x1 | 148.08,35.99 | in | paste |  | NO |
| Q305.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 91.92,43.05 | straddles edge | paste |  | NO |
| Q305.5 | DFN-5_L6.1-W5.1-P1.27-BL | 0.5x0.5 | 0.85/0.3 x1 | 91.60,38.40 | in | paste |  | yes (named) |
| Q306.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 86.00,43.45 | in | paste |  | NO |
| Q308.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 92.39,49.48 | in | paste |  | NO |
| Q325.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 71.77,43.15 | in | paste |  | yes (d093 file) |
| Q328.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 72.39,49.17 | straddles edge | paste |  | NO |
| Q408.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 120.53,46.98 | in | paste |  | NO |
| Q408.5 | DFN-5_L6.1-W5.1-P1.27-BL | 0.5x0.5 | 0.85/0.3 x1 | 124.60,45.00 | in | paste |  | yes (named) |
| Q433.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 48.12,42.99 | straddles edge | paste |  | NO |
| Q433.5 | DFN-5_L6.1-W5.1-P1.27-BL | 0.5x0.5 | 0.85/0.3 x1 | 49.00,41.40 | straddles edge | paste |  | NO |
| Q438.4 | DFN-5_L6.1-W5.1-P1.27-BL | 0.75x1.0 | 0.40/0.2 x1 | 48.59,49.42 | in | paste |  | NO |
| R1001.1 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 25.19,128.61 | in | paste |  | NO |
| R1002.1 | R_0603_1608Metric | 0.8x0.95 | 0.40/0.2 x1 | 22.45,128.35 | in | paste |  | NO |
| R1003.1 | R_0603_1608Metric | 0.8x0.95 | 0.40/0.2 x1 | 26.08,127.41 | in | paste |  | NO |
| R1004.2 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 25.71,130.64 | in | paste |  | NO |
| R1005.2 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 27.36,129.75 | in | paste |  | NO |
| R104.2 | R_0603_1608Metric | 0.8x0.95 | 0.85/0.3 x1 | 177.56,39.05 | in | paste |  | NO |
| R106.2 | R_0603_1608Metric | 0.8x0.95 | 0.40/0.2 x1 | 165.81,34.41 | in | paste |  | yes (d093 file) |
| R107.1 | R_1206_3216Metric | 1.125x1.75 | 0.85/0.3 x1 | 185.51,39.44 | in | paste |  | NO |
| R117.2 | R_0603_1608Metric | 0.8x0.95 | 0.40/0.2 x1 | 173.16,31.40 | in | paste |  | NO |
| R1205.2 | R_0603_1608Metric | 0.8x0.95 | 0.85/0.3 x1 | 106.06,95.33 | in | paste |  | NO |
| R1206.1 | R_0603_1608Metric | 0.8x0.95 | 0.85/0.3 x1 | 110.80,99.20 | straddles edge | paste |  | NO |
| R1401.2 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 48.70,119.89 | in | paste |  | NO |
| R1703.1 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 49.56,29.83 | in | paste |  | NO |
| R175.2 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 171.31,29.93 | in | paste |  | yes (d093 file) |
| R182.2 | R_0603_1608Metric | 0.8x0.95 | 0.85/0.3 x1 | 181.44,32.19 | in | paste |  | yes (named) |
| R335.2 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 72.23,63.07 | straddles edge | paste |  | NO |
| R421.2 | R_0402_1005Metric | 0.54x0.64 | 0.40/0.2 x1 | 119.09,51.59 | in | paste |  | yes (d093 file) |
| R430.2 | R_0603_1608Metric | 0.8x0.95 | 0.40/0.2 x1 | 124.11,60.47 | in | paste |  | NO |
| TP309.1 | TestPoint_Pad_D1.5mm | 1.5x1.5 | 0.40/0.2 x1 | 95.95,67.50 | straddles edge | mask only |  | NO |
| TP329.1 | TestPoint_Pad_D1.5mm | 1.5x1.5 | 0.40/0.2 x1 | 75.76,67.75 | in | mask only |  | NO |
| U1001.1 | VQFN-10_L3.0-W3.0-P0.50-TP | 0.6x0.25 | 0.40/0.2 x1 | 28.95,129.30 | straddles edge | paste |  | NO |
| U1002.5 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 25.62,140.65 | in | paste |  | NO |
| U101.37 | TQFN-36 EP (4.5 x 3.5 as placed) | 3.5x4.5 | 0.85/0.3 x16 | 169.75,35.07; 169.75,36.30; 170.64,34.13 ... | in | mask only |  | yes (EP, 16) |
| U102.7 | SOT-23-8_L2.9-W1.6-P0.65-L | 1.252x0.35 | 0.40/0.2 x1 | 150.16,25.21 | in | paste |  | NO |
| U105.1 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 131.45,50.31 | straddles edge | paste |  | NO |
| U105.11 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 131.95,47.85 | in | paste |  | yes (named) |
| U105.7 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 133.95,48.23 | straddles edge | paste |  | NO |
| U105.8 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 133.45,47.53 | straddles edge | paste |  | NO |
| U106.3 | VSSOP-8_3x3mm_P0.65mm | 1.625x0.5 | 0.40/0.2 x1 | 171.01,22.68 | in | paste |  | yes (d093 file) |
| U1401.2 | SOT-23-6_L2.9-W1.6-P0.95-L | 1.1x0.6 | 0.40/0.2 x1 | 44.23,120.06 | in | paste |  | NO |
| U302.3 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 91.73,54.74 | straddles edge | paste |  | NO |
| U302.4 | SOT-23-6 | 1.325x0.6 | 0.85/0.3 x1 | 91.78,51.71 | in | paste |  | yes (named) |
| U302.5 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 90.83,50.96 | straddles edge | paste |  | NO |
| U303.3 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 91.73,59.55 | in | paste |  | NO |
| U303.5 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 90.83,57.27 | in | paste |  | NO |
| U304.11 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 93.54,53.15 | straddles edge | paste |  | NO |
| U304.5 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 95.62,51.65 | straddles edge | paste |  | NO |
| U304.8 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 93.54,51.65 | straddles edge | paste |  | NO |
| U322.3 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 71.18,54.00 | in | paste |  | NO |
| U322.4 | SOT-23-6 | 1.325x0.6 | 0.85/0.3 x1 | 71.18,51.91 | in | paste |  | yes (named) |
| U322.5 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 70.23,51.41 | in | paste |  | yes (d093 file) |
| U323.2 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 70.23,59.25 | in | paste |  | NO |
| U324.11 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 72.94,52.85 | straddles edge | paste |  | NO |
| U324.5 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 75.02,51.35 | straddles edge | paste |  | NO |
| U324.6 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 75.47,50.75 | straddles edge | paste |  | NO |
| U324.8 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 72.94,51.35 | straddles edge | paste |  | NO |
| U405.3 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 112.74,49.05 | in | paste |  | NO |
| U406.3 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x2 | 113.09,55.41; 113.74,55.06 | straddles edge | paste |  | NO |
| U407.11 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 121.68,50.65 | straddles edge | paste |  | NO |
| U407.5 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 123.76,49.15 | straddles edge | paste |  | NO |
| U407.8 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 121.68,49.15 | straddles edge | paste |  | NO |
| U435.2 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 47.03,53.94 | in | paste |  | NO |
| U435.3 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 47.93,53.94 | in | paste |  | NO |
| U435.5 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 47.03,51.66 | in | paste |  | NO |
| U436.2 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 47.03,59.50 | in | paste |  | yes (d093 file) |
| U436.5 | SOT-23-6 | 1.325x0.6 | 0.40/0.2 x1 | 47.08,57.32 | in | paste |  | NO |
| U437.11 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 49.74,53.10 | straddles edge | paste |  | NO |
| U437.5 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 51.82,51.60 | straddles edge | paste |  | NO |
| U437.7 | TI_DRR0012E_WSON-12_3x3mm | 0.62x0.25 | 0.40/0.2 x1 | 49.74,51.10 | straddles edge | paste |  | NO |
| U502.11 | VQFN-16-1EP_3x3mm_P0.5mm | 0.775x0.25 | 0.40/0.2 x1 | 89.49,28.18 | straddles edge | paste |  | NO |
| U502.7 | VQFN-16-1EP_3x3mm_P0.5mm | 0.25x0.775 | 0.40/0.2 x1 | 90.30,26.87 | straddles edge | paste |  | NO |
| U1201.15 (pad holes) | PG-TSDSO-14 EP, footprint thermal vias | 2.65x4.0 | 0.85/0.3 x6 | 107.03 / 108.23 x 86.05 / 87.35 / 88.65 | in | 4 of 6 under paste |  | NO |

Capped vias matter most where the hole is under paste at a small pad: the 0402 pads (R1001.1, R1004.2, R1005.2, R1401.2, R1703.1, R175.2, R335.2, R421.2, C1204.1), the 0603 pads, the 0.25 mm wide WSON / VQFN pins, the U101 and U1201 exposed pads. Uncapped, each is a solder-wicking open or a tombstone.

### Order-form options against ORDER_NOTES "Board options to pick on the quote"

Option names follow JLC's form as I know it; I could not load the live form (it needs a browser session), so the names are not verified today. The "JLC" column is from the pages cited in section 1.

| Order option | ORDER_NOTES | What to pick / JLC note |
|---|---|---|
| Base material | not stated | FR-4 |
| Layers | 6 | 6 |
| Dimensions | not stated | 206.05 x 149.8 mm (gbrjob) |
| PCB quantity / PCBA quantity | not stated | owner; Economic PCBA is 2 to 50 pcs |
| Product type / delivery format | not stated | single PCB |
| PCB thickness | 1.6 mm | 1.6 mm (+/-10 %) |
| PCB colour | not stated | owner; bridge limit on 2 oz is 0.20 mm for any colour |
| Silkscreen colour | not stated | default for the colour |
| Material / TG | not stated | JLC's 6-layer default |
| Surface finish | not stated | ENIG is the only finish on 6 layers; state gold thickness tier |
| Outer copper weight | 2 oz | 2 oz |
| Inner copper weight | "as JLC's build-up gives" | 0.5 oz (the board file's assumption) |
| Layer stack-up / specify stack-up | not stated | no requirement (m-5) |
| Impedance control | not stated | no |
| Via covering | epoxy filled and capped, all vias | as M-3 remark |
| Min via hole / diameter tier | not stated | 0.2 mm hole with 0.4 mm pad: the dearer tier (m-6) |
| Board outline tolerance | not stated | regular +/-0.2 mm unless the enclosure audit asks for +/-0.1 |
| Confirm production file | not stated | yes (JLC: "crucial") |
| Mark on PCB / remove order number | not stated | owner: remove, or mark a location; no silk block is provided |
| Electrical test | not stated | flying probe, full test |
| Gold fingers / castellated holes / edge plating / press-fit | not stated | no (none in the design) |
| Paper between boards / appearance / packaging | not stated | owner |
| PCBA type (Economic / Standard) | not stated | whichever the form allows for 6 layers, 2 oz, POFV (not verified) |
| Assembly side | "all Top" | top |
| Edge rails / fiducials / tooling holes | fiducials FID1 to FID3 only | "added by JLCPCB", mouse-bite rails (m-10) |
| Confirm parts placement | "check the rotation" | yes |
| Stencil / paste source | not stated | JLC cuts from F_Paste: fix B-1 first |
| Order remark | POFV text + a pad list | the M-3 text only |

Stated, fully or in part: 9 of 28. Unstated: 19.

### Queries JLC may raise, with the answer to have ready

1. "Spacing 0.127 mm is below our 2 oz capability." (M-1.) Answer only after the owner decides: fix the files, or ask for acceptance in writing.
2. "Which holes do we fill? The 0.30 mm holes in the U1201 pad are pads, not vias." Fill and cap every 0.20 and 0.30 mm hole.
3. "Solder-mask bridge too narrow at U106 / U101 / U465 / U501 / U1201 on 2 oz: open as a window?" Yes.
4. "HASL is not available on 6 layers." ENIG.
5. "Edge rails for assembly: V-cut?" No: mouse bites; copper is 0.30 mm from the edge and the outline is not a rectangle.
6. "Where may we print the order number?" Pick "remove" or name a spot.
7. "Paste apertures at U101 extend past the pad." (B-1.) Must not reach this point.
8. "Pads with paste and no part (15 + 20 + 7 footprints)." (B-2.) Must not reach this point for the 15.
9. Stack-up: none expected with impedance control off.

---

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| D-01 | FAIL | Effective clearance is 0.127 mm (unconditional DRU rule); F.Cu 1,086 and B.Cu 78 spacings at 0.127 mm on 2 oz (M-1) |
| D-02 | PASS | Smallest via 0.4 / 0.2 (ring 0.10); via hole-to-hole min 0.415 mm; no pad-hole pair under 0.5 mm |
| D-03 | PASS | Smallest PTH ring 0.24 mm (J1001) >= 0.20; under the 2 oz row 0.254 (m-3) |
| D-04 | PASS | Via hole to other-net copper >= 0.2275 mm on all six layers; 0.10 ring minus 0.075 position tolerance leaves 0.025 |
| D-05 | PASS | In-pad drills 0.2 (74) and 0.3 (50 + 6); 6 layers; fill target by hole size in the ORDER_NOTES remark |
| D-06 | PASS | 122 in-pad + 187 other vias within 0.35 mm of an opening; all epoxy-filled under "all vias", none ink-plugged |
| D-07 | UNVERIFIED | Order-day action; ORDER_NOTES does not instruct it |
| D-08 | FAIL | No JLC stack-up named in ORDER_NOTES; board build 0.2104 / 0.3 / 0.3584 / 0.3 / 0.2104 is not a JLC table; inner is 0.5 oz so the 2 oz inner limit does not apply |
| D-09 | PASS | 6 layers, 1.6 mm, 0.070 outer, 0.0152 inner in board and gbrjob = 2 oz outer / JLC default inner |
| D-10 | PASS | Min copper to edge 0.3005 mm (F, In1, In4, B), 0.525 (In2, In3); no V-cut in the design |
| D-11 | FAIL | NPTH 3.0 mm; copper at 0.200 mm (In1 / In4 plane), 0.374 (In2), 0.953 (B), 1.40 (F): under the 2 mm recommendation, at the 0.2 mm minimum |
| D-12 | N/A | No slots: no routed or G85 entry in either drill file, no oval drill in the dump |
| D-13 | PASS | PTH file Plated (946), NPTH file NonPlated (8 x 3.0 mm) = board pad types; mounting holes 3.4 mm plated with 6 mm pads |
| D-14 | FAIL | Mask dam 0.150 mm at U106 and 0.200 mm at U101 / U465 / U501 / U1201 on 2 oz; opening to other-net copper >= 0.127 mm |
| D-15 | FAIL | 1,092 silk strokes 0.12 mm; 59 designators 0.8 mm high; silk not subtracted from openings (12.7 mm2 overlap) |
| D-16 | UNVERIFIED | DRC lists 0 copper_sliver (severity warning); acute-angle traps not checked by me |
| D-17 | PASS | Copper 33.7 / 96.2 / 6.1 / 4.1 / 96.4 / 19.4 %: planes symmetric, outers 34 against 19 |
| D-18 | PASS | 40 segments, one closed contour 21,687.0 mm2, equal to the dump; nothing else on Edge_Cuts |
| D-19 | FAIL | 0 errors / 0 unconnected, but measured against 0.127 mm clearance and with hole_to_hole as a warning; single-pad-net rule not examined |
| D-20 | PASS | Export ran `--check-zones`; DRC with refill and on stored fills agree; Gerber fill area = stored fill area |
| D-21 | PASS | Schematic parity 0 in three DRC runs (03:21:36, 03:21:40, 11:46) |
| D-22 | PASS | All 18 files stamped 2026-12-12T03:23:07; every layer parsed with an independent parser and aligned to the drill within 0.0007 mm |
| D-23 | FAIL | gbrjob finish "HAL lead-free" is not offered on 6 layers; ORDER_NOTES leaves finish and 18 other options unstated |
| D-24 | PASS | .gtl / .g1 to .g4 / .gbl with X2 L1 to L6; no layer-number markers on copper |
| D-25 | FAIL | ORDER_NOTES has thickness, outer copper, via fill; no IPC class, finish, inner copper or dielectric |
| D-26 | PASS | FID1 to FID3: 1.0 mm copper, 2.0 mm opening, 4.0 mm or more from the edge, 1.07 mm or more copper-free, spacings 201 / 115 / 156 mm, top only (all parts on top) |
| D-27 | UNVERIFIED | Order-day action: no rails or tooling holes in the design; JLC adds them for Standard PCBA |
| D-28 | N/A | No V-cut in the design; if JLC adds rails, copper is 0.30 mm from the edge (under 0.4) so not V-cut |
| D-29 | N/A | No mouse bites in the design |
| D-30 | UNVERIFIED | Order-day action; no silk block for a serial; ORDER_NOTES silent on the order-number mark |
| D-31 | FAIL | 1.00 mm (JP1001 x2) and 1.02 mm (J1001 x20) are near-duplicate tools; other sizes match the footprints |
| D-32 | FAIL | No assembly or fab drawing PDF and no fab readme under out/ (only schematic PDFs); net ties mentioned in ORDER_NOTES only |
| D-33 | PASS | KiCad 10.0.7 in the DRC JSONs, ERC JSON, gbrjob, every Gerber and both drill files |

---

## 4. Checks of the checkers

- My own drill comparison: seeded two faults in a scratch copy of `PTH.drl` (one hit moved 0.05 mm, one hit deleted). Both were reported (offset 0.05 and a missing 0.2 mm hit). Scratch copy deleted.
- My Gerber parser against the dump: per-layer segment counts and width histograms, zone areas, via and pad flash counts all equal; the spacing result (0.1275 mm) was obtained twice, once from Gerber regions and once from the dump's fill polygons.
- `kicad-cli pcb drc` as a gate for "0.15 / 0.15": it cannot fail on a 0.127 to 0.15 mm gap. Evidence: 0 clearance items in three runs against 1,164 measured outer-layer gaps in that range. Not re-run with a changed rule (forbidden).
- `scripts/jlc_bom_cpl.py`: prints "BOM refs without CPL" only. It has no test for a fitted part that is in neither file, so it could not catch B-2. The real output is the seeded fault.
- `scripts/d093_audit.py`: not re-run (it needs pcbnew and writes under out/). Its stored output is from 10 Dec and covers 10 of today's 90 vias of 0.4 / 0.2.
- d099 power-path and neck scripts: not examined (another auditor's).

## 5. What I could not verify

- JLC's live order form (option names, the via tier names, which PCBA class it allows for 6 layers / 2 oz / POFV, prices and the POFV fee). It needs a browser session. URL: https://cart.jlcpcb.com/quote.
- The JLC stack-up code used for 6 layers, 1.6 mm, 2 oz outer. No page I could open shows one. The quote FAQ at https://jlcpcb.com/quote/pcbOrderFaq/Copper%20Weight returned HTTP 404; a search snippet of it reads "1oz and 2oz inner copper weight is only available for 4 layer boards ... 2 oz inner copper weight is only available for 1.6mm with JLC3313 stackup and 2oz outer copper weight". The board needs only 0.5 oz inner, which satisfies even that reading.
- Whether JLC accepts 0.127 mm pour clearance on 2 oz, or trims it, or rejects. Only JLC can say.
- Whether JLC's stencil engineers would alter or query the U101 apertures.
- The exact DRC mechanism behind M-1 and M-2 (rule precedence, `A.Parent == B.Parent` on parentless items). The geometry is measured; the cause is inferred from the rule file. One DRC run with the 0.127 rule removed would settle it.
- Whether any inner-layer power track (m-12) is a sole current path.
- Pin-1 and polarity marks one by one (another auditor's item); I only measured how much footprint silk overlaps mask openings.
- Acid traps.
- Rotation offsets in the CPL (JLC placement preview only).

## 6. Scores (fab files and order readiness only)

- Electrical correctness: 4 / 10. The copper matches the board, but 15 fitted parts are missing from assembly and the spacing is not the spacing claimed.
- Protection and safety: 4 / 10. PV spacing is 0.127 to 0.37 mm where 0.6 / 1.0 mm is recorded.
- Thermal: 6 / 10. U101 pad paste lands 56 % on the pad; vias are in range for filling.
- Manufacturability: 3 / 10. One paste defect that can short the main IC, 2 oz spacing under JLC's limit, mask dams at the limit.
- Testability and bring-up: 5 / 10. Bring-up text assumes links that the assembly files leave off.
- Documentation and traceability: 4 / 10. ORDER_NOTES states 9 of 28 options; the POFV list and the d093 file are stale; the audit pack's rule summary does not match the measured board.
- Schedule realism: 3 / 10. B-1 and B-2 are an hour. M-1 / M-2 need a refill, a new DRC and a re-run of the neck and power-path gate: not a same-day order unless the owner accepts 0.127 mm and JLC agrees in writing.

## Sources (read 12 Dec 2026)

- https://jlcpcb.com/capabilities/pcb-capabilities
- https://jlcpcb.com/help/article/jlcpcb-copper-weight (last updated 10 Nov 2026)
- https://jlcpcb.com/6-layer-pcb
- https://jlcpcb.com/impedance
- https://jlcpcb.com/help/article/User-Guide-to-the-JLCPCB-Impedance-Calculator
- https://jlcpcb.com/help/article/pcb-via-covering
- https://jlcpcb.com/help/article/via-in-pad-pofv-guide
- https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv (2 Nov 2022)
- https://jlcpcb.com/blog/five-via-finishes
- https://jlcpcb.com/blog/common-pcb-design-issues-recommendations
- https://jlcpcb.com/help/article/suggested-naming-patterns
- https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-9
- https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- https://jlcpcb.com/help/article/instructions-for-ordering
- TI BQ25756 datasheet, `refs/datasheets/bq25756.pdf` p.80 to p.82 (RRV0036A outline, land pattern, stencil)
- IPC-2221B Table 6-1 (as quoted in `dome-a-core.kicad_dru` and D-054; not re-read from the standard)

Scratch: scripts and small tables kept in `/private/tmp/claude-501/-Users-sandhyakothuri-dome-a-board/fa51d829-b619-4cbe-b953-f02c4852bd4d/scratchpad/work/fab/` (gbr.py parser, a1 to a8, h2h, vip, vip2, sp, sp2, pv, pv2, mk, sk, misc; vip.json, h2h.json). Pickles, the unzipped copy and the seeded drill file were deleted.
