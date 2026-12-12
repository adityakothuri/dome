NOT FIT to order as the files stand: 1 BLOCKER, 1 MAJOR, 6 MINOR in the footprint domain (10.2), plus 1 BLOCKER seen outside the domain (assembly BOM drops 15 fitted parts) passed to the BOM auditor.

# Final footprint and library audit, Dome A core board, 12 Dec 2026

Auditor domain: AUDIT_PACK 10.2. Board file md5 e14dce0982f391cbbc703cb626977130 (same as `audit_data/md5_before.txt`; nothing in `kicad/`, `state/` or `out/fab/` was changed). Evidence is the board file, the shipped Gerbers in `out/audit/gerbers/`, the netlist, the live LCSC table and the maker drawings in `refs/datasheets/`. Author notes were not used as proof.

Coordinates: board frame in mm, x right, y down. "Local" = footprint frame (pad position rotated back by the footprint rotation).

## 1. Findings

### FP-B1 (BLOCKER) U101 BQ25756RRVR: the 12 paste windows of the exposed pad are turned 90 degrees against the pad; paste is printed across the mask gap onto the pin rows

- Footprint: `copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1`, ref U101 at (171.8, 35.685), rot 180. Only instance.
- Board file: `kicad/dome-a-core/dome-a-core.kicad_pcb` line 183 onward. Pad 37: `(at 0 0.0001 90) (size 3.5 4.5) (layers "F.Cu" "F.Mask")`. The pad angle makes the copper 4.5 mm along local x and 3.5 mm along local y (local y range -1.75 .. +1.75). The 12 paste-only pads (lines 426 onward, `size 0.991666 0.95`) sit at x = -1.167 / 0 / +1.167 and y = -1.687 / -0.562 / +0.563 / +1.688: 3 columns along the 4.5 mm side, 4 rows along the 3.5 mm side. The paste block is 3.32 x 4.33 mm on a 4.5 x 3.5 mm pad. Whoever made the windows read `size 3.5 4.5` as x, y and ignored the pad's 90 degree angle.
- Datasheet: bq25756.pdf p.80 (RRV0036A outline: thermal pad 3.5-3.7 across, 4.5-4.7 along the 10-pin sides), p.82 (stencil: 12 x 1.03 x 0.96, 3 across the 3.6 mm width at 1.23 pitch, 4 along the 4.6 mm length at 1.16 pitch, all inside the pad, 72 % coverage).
- Shipped Gerber (this is what the stencil is cut from): `out/audit/gerbers/dome-a-core-F_Paste.gtp` aperture D11 `R,0.991666X0.950000`, flashes at y = 33.9974 (lines 362, 366 ...) and y = 37.3724 (line 359 ...). Those two rows span y 33.5224 .. 34.4724 and 36.8974 .. 37.8474. `dome-a-core-F_Mask.gts`: exposed-pad opening 4.5 x 3.5 at (171.8, 35.685), y 33.935 .. 37.435. Pin pads 1-10: y 32.835 .. 33.535. Pin pads 19-28: y 37.835 .. 38.535.
- So on both long sides the paste runs 0.4125 mm past the exposed-pad edge, over the whole 0.40 mm solder-mask web, and overlaps the inner tips of the pin pads by 0.0126 mm. 6 apertures, 0.402 mm2 each off the pad (2.41 mm2 in total). My script over every paste shape in the Gerber found no other paste outside a mask opening on the board (only U101, plus two 0.02-0.04 mm2 rounding slivers on Q1001).
- Pins under or touching the overhang (aperture x ranges 170.1375-171.1292, 171.3042-172.2958, 172.4708-173.4625):
  - top row (y 33.185): pin 8 TS, pin 7 CE#, pin 6 PG#, pin 5 STAT2, pin 4 STAT1, pin 3 INT#, part of pin 9 ICHG and pin 2 SDA;
  - bottom row (y 38.185): pin 21 LODRV2, pin 22 PGND, pin 23 DRV_SUP, pin 24 REGN, pin 25 LODRV1, pin 26 BTST1, part of pin 20 BTST2 and pin 27 HIDRV1.
- What fails in practice: paste is printed as one continuous deposit from the PGND pad to those pins. Each overhang holds about 0.04 mm3 of paste (0.99 x 0.41 x 0.10 mm stencil), about 0.02 mm3 of solder. Under a QFN with about 0.05 mm stand-off that is enough to fill the whole 0.99 x 0.40 mm gap it was printed on. Expect solder bridges from PGND to REGN, DRV_SUP, BTST1, LODRV1, LODRV2 (no gate drive, REGN LDO shorted), to TS (charger sees a hot fault) and to CE# (charge enable stuck active, which defeats the hardware charge-inhibit path). The joints are under the package and cannot be inspected or reworked without hot air on the charger IC. The charger is the core of the board.
- The one DRC warning that pointed at this, `lib_footprint_mismatch` on U101 (`audit_data/drc_rerun_stored.json`; DECISIONS D-101f lists it as a left-over warning), was accepted without being opened. ORDER_NOTES says "paste stays the 12-window pattern".
- Suggested fix (F.Paste only, no copper change, DRC result unaffected): replace the 12 paste pads of U101 by TI's pattern in the footprint frame: 12 apertures 0.96 (x) x 1.03 (y) at x = -1.74 / -0.58 / +0.58 / +1.74 and y = -1.23 / 0 / +1.23. Extent is x +/-2.22, y +/-1.745, inside the 4.5 x 3.5 pad. Re-plot F.Paste, re-zip, and re-run the paste-inside-mask check. Do not order the stencil from the current `F_Paste.gtp`.

### FP-M1 (MAJOR) F301 / F321 / F401 / F431 Keystone 3557-2: 1.60 mm plated holes for 1.57 x 0.41 mm tabs, no margin against the fab's hole tolerance

- Footprint: `dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini`, 4 instances, 16 holes. Pads at local (+/-6.75, +/-1.70), drill 1.60, pad 2.6. Drill file `dome-a-core-PTH.drl` tool T7 C1.600, 16 hits.
- Drawing: keystone_3557-2.pdf p.1 (catalogue p.41), 3557-2 block: mounting detail .530 [13.5] x .134 [3.4], ".063 [1.60] DIA. (4) PLS"; legs ".062 [1.57] (2) PLS"; contacts .016 (.41) brass. Pattern and nominal hole match the drawing.
- Calculation: tab 1.57 x 0.41 has a diagonal of sqrt(1.57^2 + 0.41^2) = 1.62 mm. JLCPCB plated-hole tolerance is "+0.13 / -0.08 mm" (https://jlcpcb.com/capabilities/pcb-capabilities, read 12 Dec 2026), so a finished hole can be 1.52 mm. The tab is an interference fit at nominal and will not enter at the low end.
- The author's own note (`state/footprints.md` line 567) records the same 1.62 mm figure and asks for a test fit "before the board is frozen". No test fit is on file. The board is frozen.
- What fails in practice: the four pack / dock fuse holders are hand-fitted after assembly. If the tabs do not enter, the choices are filing 16 brass tabs or opening plated holes on a 6-layer board, which removes the barrel that joins the inner layers on the pack current path.
- Suggested fix: drill 1.80 mm (pad 2.6 leaves 0.40 mm ring; 3.0 mm pad if the neighbouring copper allows). One footprint, 16 pads, then re-run DRC. If the board is ordered unchanged, plan to file the tabs, never to ream the holes.

### FP-m1 (MINOR) U1201 BTG7016A: the 6 thermal holes in the exposed pad are footprint pads, not vias, and are not named in the POFV remark

- Footprint `dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias`, U1201 at (107.63, 87.35). Six PTH pads "15", drill 0.30, at local (+/-0.6, -1.3 / 0 / +1.3), F.Cu + B.Cu, no mask layers. Four of them lie under the two paste windows (2.65 x 1.85 at y +/-1.075, the Infineon stencil of btg7016a-1epw.pdf p.80 Fig. 56). In the drill file they are a separate tool (T3 C0.300, 6 hits).
- `out/ORDER_NOTES.md` lists the in-pad vias for POFV and names U101's but not these. The exposed pad is the only VS connection of the high-side switch (btg7016a-1epw.pdf p.7).
- If the holes are left open, solder wicks into them and the VS joint is starved. Fix: add "U1201 exposed pad, 6 x 0.30 mm holes" to the order remark, or say "all 0.20 and 0.30 mm holes".

### FP-m2 (MINOR) Q101-Q104, Q108, Q109, Q201 BSC070N10LS5: source and gate lands start 0.09 mm further out than Infineon's

- Footprint `dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm`: source / gate pads 0.749 x 0.90, local y 2.569 .. 3.469; drain copper down to y 1.263; gap 1.306.
- bsc070n10ls5.pdf p.11 Fig. 2: lands 0.50 x 0.85, gap 1.25, total 6.65, so the Infineon land starts at 2.475. p.10: E 5.70-6.10, L1 0.45-0.65, so the lead runs about 2.40 .. 2.95 at nominal.
- The wetted lead length is about 0.38 mm of 0.55 mm at nominal, 0.28 mm at the worst tolerance corner. The joint still forms and there is a 0.5 mm toe. No change needed unless the footprint is touched for another reason.

### FP-m3 (MINOR) U101 pin lands are 0.30 mm wide on 0.50 mm pitch: the mask web is at the fab's limit

- Board pads 0.30 x 0.70; bq25756.pdf p.81 gives 0.25 x 0.60. Web between pin pads = 0.20 mm with the 1:1 mask in the Gerber. JLCPCB: "For 2 oz copper, Min. pad spacing: 0.20 mm (any color)" for a mask bridge (same page as above). At the limit, not over it. If JLC drops the web between pins, bridging risk on the charger rises. Narrowing the 36 pads to 0.25 mm gives 0.25 mm web. Optional.

### FP-m4 (MINOR) J1001 Micro-Fit: annular ring 0.24 mm on a 2 oz board

- `Connector_Molex:Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal` (KiCad stock): pad 1.50, drill 1.02, ring 0.24 mm. JLCPCB: PTH annular ring, multilayer 2 oz "0.254 mm or above". 0.014 mm short. JLC may query it. Pad 1.6 mm closes it. For the fab auditor.

### FP-m5 (MINOR) No 3D model on 11 footprints

- No `model` entry on: WSON-12 (LM74800 x5), PG-TSDSO-14 (U1201), CSS2H shunt (x10), both WSL2512 shunts (x6), SOD-323 (x8), Keystone holder (x4), both test points, net tie, fiducial, mounting hole. Height checks from a STEP export do not include these. The tall ones are the fuse holders (7.4 mm body plus fuse, keystone_3557-2.pdf).

### FP-m6 (MINOR, for the power-layout auditor) R501 Kelvin finger carries other tracks

- R501 (`R_Shunt_Bourns_CSS2H-2512_Kelvin`) pad-2 sense finger (local x 0.30 .. 1.75, y +/-0.20, net VBAT_SYS) has four 0.40 mm VBAT_SYS track ends on it besides the 0.25 mm sense track. Any current in those tracks drops across the finger and adds to the INA237 reading on a 1 mohm shunt. Not a footprint fault.

### X-01 (BLOCKER, outside 10.2, for the BOM / CPL auditor) 15 fitted parts are missing from BOM_JLC.csv and CPL_JLC.csv

Seen while cross-tabulating BOM lines against board footprints. Not counted in my totals.
- `scripts/jlc_bom_cpl.py` line 7: `handfit = lambda ref: ref.startswith(("J", "TP", "NT")) ...`. Prefix "J" also matches JP101, JP102, JP1002, JP1201 (and JP1001). JP101 / JP1002 / JP1201 are CSS2H 2512 links marked "FITTED" in the schematic (charge path CHG_BAT to CHG_LINK, the Pi 5 V link, the Starlink link); JP102 is a 0R 0603.
- `out/fab/bom_raw.csv` groups by Value / Footprint / LCSC and prints the DNP flag per group. Line 3: "C108,C109,C110,C111,C136,C156,C157,C158,C159,C1209" marked DNP because C136 alone is DNP. Line 35: "D103,D104,D107" marked DNP (D107 is fitted). Line 97: "R137,R138" (R138 is fitted). The script then drops the whole group.
- Board and netlist agree these are fitted: `footprints.json` dnp = false and `netlist.json` has no dnp property for C108-C111, C156-C159, C1209, D107, R138, JP101, JP102, JP1002, JP1201.
- Result: 9 of the 2.2 uF 100 V 1210 capacitors (8 are on the BQ25756 bridge, sheet 05), the OVP Schottky D107, R138, and the three series links are not assembled, and none is on the hand-fit list in ORDER_NOTES. The board arrives with no charge path, no Pi rail and no Starlink rail.

## 2. Coverage: all 56 footprint names on the board (54 component footprints, fiducial, mounting hole)

Method per footprint: pad numbers and positions from the board copy (`footprints.json`, cross-checked against the board text); symbol pin names per pad from the netlist; maker drawing opened at the page given; land sizes compared by number; LCSC package from `lcsc_live.tsv`; silk and courtyard read from the footprint graphics in the board file. Board copy = library copy for every footprint except U101 (script compare of pad number, position, size, shape, drill, layers).

| Footprint | Refs (count) | Part ordered (MPN / LCSC) | Drawing used | Pad numbering | Geometry | Package match | Pin-1 / polarity mark | Courtyard | Overall |
|---|---|---|---|---|---|---|---|---|---|
| Capacitor_SMD:CP_Elec_8x6.9 | C127 C128 C137 C138 (4) | 35SVPF39M / C189474 | oscon_svpf_25svpf100m.pdf p.1 (E7: W 8.3, C 9.0, P 3.2, R 0.6-0.8) | 1 = +, 2 = - ok | pads 1.40..5.55 x 1.9 cover leads 1.6..4.5 | SMD D8 x L6.9 ok | + and chamfer at pad 1 | yes | PASS |
| Capacitor_SMD:C_0402_1005Metric | 23 | 5 LCSC numbers, all "0402" | LCSC package field | n/a | KiCad stock | ok | n/a | yes | PASS |
| Capacitor_SMD:C_0603_1608Metric | 55 | 9 LCSC numbers, all "0603"; C132 / C133 DNP placeholders | LCSC package field | n/a | KiCad stock | ok | n/a | yes | PASS |
| Capacitor_SMD:C_0805_2012Metric | C120 C121 C1402 (3) | CL21B475KAFNNNE / C98195, CL21B106KOQNNNE / C95841 | LCSC package field | n/a | KiCad stock | 0805 ok | n/a | yes | PASS |
| Capacitor_SMD:C_1206_3216Metric | 10 | CL31B106KBHNNNE / C89632, GCJ31CR72A105KA01L / C354362 | LCSC package field | n/a | KiCad stock | 1206 ok | n/a | yes | PASS |
| Capacitor_SMD:C_1210_3225Metric | 15 | GRM32ER71E226KE15L / C21397, GCJ32DR72A225KA01L / C388903 (not in live table: dropped from BOM, X-01), C1211 DNP | LCSC package field, MPN size code | n/a | KiCad stock | 1210 ok | n/a | yes | PASS |
| Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D | C1403 (1) | 10TPB150ML / C347536 | 10tpb150ml.pdf p.1 (D3L 7.3 x 4.3, S 1.3, W1 2.4) | 1 = + ok | pads 2.085..4.155 x 2.59 cover terminals | 2917 ok | bar at pad 1 | yes | PASS |
| Connector_JST:JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_Vertical | J101 J102 J402 J432 (4) | BM02B-GHS-TBT / C161690 (hand-fit) | jst_gh.pdf p.2 (PC board layout, top entry), p.3 | circuit 1 matches (drawing turned 180) | 0.6 x 1.7, 1.25 pitch, MP 1.0 x 2.8 at 1.35 ok | ok | outline + pin-1 tick | yes | PASS |
| Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical | J1401 (1) | BM05B-GHS-TBT / C189891 | as above | ok | ok | ok | yes | yes | PASS |
| Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical | J1701 (1) | BM06B-GHS-TBT / C189892 | as above | ok | ok | ok | yes | yes | PASS |
| Connector_JST:JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical | J1402 (1) | BM07B-GHS-TBT / C5305068 | as above | ok | ok | ok | yes | yes | PASS |
| Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal | J1201 (1) | B2PS-VH / C158007 | jst_vh.pdf p.3 (model table), p.4 (side entry layout: 3.96, dia 1.65 +0.1/0) | No.1 left with body towards the edge: ok | drill 1.70, pad 2.7 | ok | outline | yes | PASS |
| Connector_Molex:Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal | J1001 (1) | Molex 43045-2001 (hand-fit) | molex_sd-43045_microfit_ra_header.pdf sheet 1 (PCB layout component side; 20 ckt: B 27.0, C 22.7; -2000 / -2001 / -2002 share it) | circuit 1 = peg-side row end, 2 next to it, 11-20 far row: ok, not mirrored | holes 1.02, rows 3.00, pegs 3.00 NPTH at 4.32 and 2.15 / 24.85: ok; ring 0.24 (FP-m4) | ok | outline, no pin-1 mark seen | yes | PASS |
| Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal | J401 J431 (2) | Molex 39-30-1020 / C240832 (hand-fit) | molex_sd-5569-002_minifit_ra_header.pdf sheet 1 (5569-02A2 hole layout; 39-30-1020 = 5569-02A2) | circuit 1 = hole 7.30 from the peg: ok | 1.80 holes, 5.50, peg 3.00 NPTH: ok | ok | pin-1 mark | yes | PASS |
| Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal | J201 (1) | Molex 39-30-1060 (hand-fit) | same drawing, general layout | 1-3 peg-side row, 4-6 far row, 1 and 4 same end: ok | 4.20 x 5.50, 1.80, pegs 3.00 at 7.30: ok | ok | pin-1 mark | yes | PASS |
| Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical | JP1001 (1) | PZ254V-11-02P / C492401 | pz254v-11.pdf p.1 (0.64 sq, 2.54) | ok | drill 1.0, pad 1.7 | ok | pin-1 box | yes | PASS |
| Diode_SMD:D_SMA | D1201 (1) | SS54 / C22452 (MDD) | ss54_mdd.pdf p.1 (DO-214AC, band = cathode) | 1 = K ok | KiCad stock | SMA ok | cathode bar at pad 1 | yes | PASS |
| Diode_SMD:D_SMC | D201 D204-D206 D301 D306 D326 D401 D431 D1204 (10) | SMDJ16A / C310106, 5.0SMDJ54A / C522700, 5.0SMDJ54CA / C522701 | smdj_brightking.pdf, 5.0smdj_brightking.pdf p.1-2 (DO-214AB, band = cathode) | 1 = K on the unidirectional parts ok | KiCad stock | SMC ok | bar at pad 1 | yes | PASS |
| Diode_SMD:D_SOD-123 | D105 D108 D202 (3) | BZT52C5V1 / C19077401, BZT52C12 / C43491 | bzt52c_jscj.pdf p.1, bzt52c_diodes.pdf p.1 (bar = cathode) | 1 = K ok | KiCad stock | SOD-123 ok | bar at pad 1 | yes | PASS |
| Diode_SMD:D_SOD-882 | D1701-D1704 (4) | PESD5V0S1BL,315 / C84374 | pesd5v0s1bl.pdf Fig. 10 (lands 0.4 x 0.7, paste 0.3 x 0.6) | bidirectional | matches | DFN1006-2 ok | n/a | yes | PASS |
| Diode_SMD:Nexperia_CFP3_SOD-123W | D101 D102 D110-D112 (5) | PMEG10010ELRX / C179426 | pmeg10010elr.pdf p.1-2 (pin 1 = cathode) | 1 = K ok | KiCad Nexperia footprint | SOD-123W ok | bar at pad 1 | yes | PASS |
| Fuse:Fuse_Littelfuse-NANO2-451_453 | F201 (1) | 0451010.MRL / C44479 | littelfuse_451_453.pdf (pad layout 6.86 / 2.95 / 3.15 / 1.96) | n/a | 1.96 x 3.15, gap 2.95: exact | 2410 ok | n/a | yes | PASS |
| NetTie:NetTie-2_SMD_Pad0.5mm | NT301 NT302 NT321 NT322 NT401 NT402 NT431 NT432 (8) | copper only | none | pad 1 on the shunt pad inner edge (local x +/-1.84), pad 2 sense | F.Cu only, `net_tie_pad_groups "1, 2"` on all 8 | n/a | n/a | none (copper only) | PASS |
| Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm | U502 (1) | PAC1954T-E/4MX / C3687526 | pac195x.pdf p.2 (pinout), p.84-86 (4MX: EP 1.10, C1 = C2 = 2.90, 0.30 x 0.80) | 16 pins + EP match, CCW from top left | 0.25 x 0.775 at 2.925, EP 1.1, paste 0.89 sq (62 %) | VQFN-16 3x3 ok | triangle at pin 1, outside body | yes | PASS |
| Package_SO:TSSOP-10_3x3mm_P0.5mm | U465 U501 (2) | ADS1115IDGSR / C37593, INA237AIDGSR / C2864837 | ads1115.pdf p.3, ina237.pdf p.3 (DGS pinouts) | both match | 1.45 x 0.30 at 4.30 | VSSOP-10 ok | mark at pin 1 | yes | PASS |
| Package_SO:VSSOP-8_3x3mm_P0.65mm | U106 (1) | TCA9517ADGKR / C201698 | tca9517a.pdf p.4 (DGK) | match | KiCad stock | VSSOP-8 ok | mark at pin 1 | yes | PASS |
| Package_TO_SOT_SMD:SOT-23 | D203 D402 D432 (3) | BAS21,215 / C8661 | bas21.pdf p.2 (1 A, 2 n.c., 3 K) | match; pad 2 has no net | KiCad stock | SOT-23 ok | asymmetric outline | yes | PASS |
| Package_TO_SOT_SMD:SOT-23-6 | U302 U303 U322 U323 U405 U406 U435 U436 U1002 (LM74700), D1401 (10) | LM74700QDBVRQ1 / C2941042, USBLC6-2SC6 / C7519 | lm74700-q1.pdf p.3 (DBV), usblc6-2.pdf p.1 | both match | KiCad stock | SOT-23-6 ok | mark at pin 1 | yes | PASS |
| Package_TO_SOT_SMD:TO-277A | D103 D104 D107 D207 (4; D103 D104 DNP) | FSV12100V / C895434 | fsv12100v.pdf p.1 (pin 3 cathode tab, 1 and 2 anode), p.4 (case 340BQ, footprint) | 1, 2 = A, 3 = K: match | anode pads 1.4 x 1.27 at 2.08 pitch, tab 4.8 x 4.72, 9 paste windows inside the tab (56 %) | TO-277 ok | mark at anode end | yes | PASS |
| Resistor_SMD:R_0402_1005Metric | 25 | 14 LCSC numbers, all "0402" | LCSC package field | n/a | KiCad stock | ok | n/a | yes | PASS |
| Resistor_SMD:R_0603_1608Metric | 92 | 46 LCSC numbers: 45 in the live table, all "0603"; C4177 not in it (R138 dropped, X-01; 0603 by MPN); R140 R151 DNP, no part | LCSC package field | n/a | KiCad stock | ok | n/a | yes | PASS |
| Resistor_SMD:R_0805_2012Metric | R110 R128 (2) | ARG05BTC2493 / C515724, 0805W8F0000T5E / C17477 | LCSC package field | n/a | KiCad stock | ok | n/a | yes | PASS |
| Resistor_SMD:R_1206_3216Metric | 10 | 3 LCSC numbers, all "1206"; R135 R136 R139 R1229 DNP placeholders | LCSC package field | n/a | KiCad stock | ok | n/a | yes | PASS |
| TestPoint:TestPoint_2Pads_Pitch5.08mm_Drill1.3mm | TP111 TP112 TP203 TP1001 TP1202 (5) | no part | none | n/a | drill 1.3, pad 2.6 | n/a | n/a | yes | PASS |
| TestPoint:TestPoint_Pad_D1.5mm | 53 | no part | none | n/a | F.Cu + F.Mask, no paste | n/a | n/a | yes | PASS |
| copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | C101-C107 C160 (8) | 100SXV15M / C542593 | oscon_sxv_100sxv15m.pdf p.1 (E12: 8.0 x 11.9, W 8.3, C 9.0, R 0.8-1.1, P 3.2) | 1 = + ok | pads 1.424..6.024 x 1.6 cover leads 1.6..4.5 x 1.1; Panasonic land table not in the PDF | ok | + and chamfer at pad 1 | yes | PASS |
| copper-lcsc:CONN-TH_39301040 | J301 J321 (2) | Molex 39-30-1040 / C293510 (hand-fit) | molex_sd-5569-002 sheet 1 (5569-04A2 hole layout) | circuit 1 peg-side right, 2 peg-side left, 3 far right, 4 far left, seen from the component side: match, same convention as the KiCad 2- and 6-way | 4.20 x 5.50, 1.80, peg 3.00 NPTH centred at 7.30: ok | ok | outline | yes | PASS |
| copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL | Q305-Q308 Q325-Q328 Q403-Q405 Q408 Q433-Q435 Q438 (16) | NTMFS5C670NLT1G / C179626 | ntmfs5c670nl.pdf p.6 (case 488AA style 1, soldering footprint) | 1-3 S, 4 G, 5 D: match | 0.75 x 1.0 at 1.27; drain 4.56 x 4.53 with 0.495 ears; gap 0.985 (0.965): match | SO-8FL ok | dot at pin 1 | yes | PASS |
| copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M | L101 (1) | SRP1265A-100M / C840531 | srp1265a.pdf p.1 (layout 14.2 / 8.0 / 5.0) | n/a | gap 8.0, width 5.0, overall 15.0 | 13.5 x 12.5 ok | n/a | yes | PASS |
| copper-lcsc:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | U1401 (1) | TPS2553DBVR / C55266 | tps2553.pdf p.4 (DBV) | match, CCW | 1.1 x 0.6 at 2.70 | ok | dot at pin 1 | yes | PASS |
| copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR | U102 U104 (2) | TLV7022DDFR / C2862588 | tlv7022.pdf p.4 (DDF pinout); DDF0008A land (lm74700-q1.pdf p.30-31: 1.05 x 0.45 at 2.6) | match, CCW | 1.25 x 0.35 at 2.45 (TI 0.45 wide; lead 0.22-0.38) | ok | dot at pin 1 | yes | PASS |
| copper-lcsc:TDSON-8_L5.1-W5.9-LS6.2-P1.20-BL-EP | Q1001 (1) | BSC014N04LS / C2760081 | bsc014n04ls.pdf p.1 (pins), p.10 (outline), p.11 (board pads) | 1-3 S, 4 G, 5-8 D: match | source bar starts 2.125 (lead starts 2.28), drain copper to 1.414, 0.64 mm clear of the source lead | TDSON-8 FL ok | dot at pin 1 | yes | PASS |
| copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | Q105 Q110-Q117 Q1701 (10) | NX138BKVL / C551589 | nx138bk.pdf p.2 (1 G, 2 S, 3 D) | match, CCW | 1.4 x 0.6 at 2.10 | ok | asymmetric outline | yes | PASS |
| copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1 | U101 (1) | BQ25756RRVR / C19272232 | bq25756.pdf p.3-5 (pins), p.80-82 (RRV0036A) | 37 pads match; 10 pins on the 6 mm sides, 8 on the 5 mm sides; CCW; not mirrored | copper ok (0.30 x 0.70, EP 4.5 x 3.5); **paste windows turned 90 degrees, 2.41 mm2 off the pad (FP-B1)** | VQFN-36 5x6 ok | dot at pin 1, outside body | yes | **FAIL** |
| copper-lcsc:VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR | U1001 (1) | TPS56837RPAR / C22428366 | tps56837.pdf p.3 (pins), p.31-33 (RPA0010A; the datasheet covers TPS56836 / 37 / 38 in this one package) | 10 pads match the top view | each pad compared with the TI land: pins 1-4 0.25 x 0.6 at 1.4; 5 / 7 / 10 ok; SW bar 0.25 x 1.8; PGND bar 0.4 x 2.1; VIN bar 0.4 x 2.08 with 3 fingers at 0.5 pitch. Whole pattern sits 0.0625 mm off the footprint origin (harmless) | VQFN-HR-10 3x3 ok | dot at pin 1 | yes | PASS |
| dome-a-local:D_SOD-323_onsemi_477-02 | D106 D109 D1202 D1205 (BAT54H), D403 D404 D433 D434 (PESD24) (8) | BAT54HT1G / C21107, PESD24VL1BA,115 / C69324 | bat54ht1g.pdf p.3 (case 477-02 style 1: pin 1 cathode; 0.63 x 0.83, 1.60, 2.85), pesd24vl1ba.pdf p.1 | 1 = K on BAT54H: match | exact | SOD-323 ok | bar at pad 1 | yes | PASS |
| dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini | F301 F321 F401 F431 (4) | Keystone 3557-2 (hand-fit) | keystone_3557-2.pdf p.1 | 2 + 2 legs per end | pattern exact; **1.60 hole for a 1.62 diagonal tab (FP-M1)** | ok | dot | yes | **FAIL** |
| dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm | Q101-Q104 Q108 Q109 Q201 (7) | BSC070N10LS5ATMA1 / C3278731 | bsc070n10ls5.pdf p.1 (pins), p.10-11 | 1-3 S, 4 G, 5-8 D: match | lands 0.09 further out than Infineon (FP-m2); drain covers the package pad | TDSON-8 ok | dot at pin 1 | yes | PASS |
| dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias | U1201 (1) | BTG7016A-1EPW / C22394341 | btg7016a-1epw.pdf p.7-8 (pins), p.79-80 (Fig. 55, 56) | 14 + EP (VS) match | 1.31 x 0.45 at 5.70, EP 2.65 x 4.0, paste 2 x 2.65 x 1.85: exact; 6 holes (FP-m1) | TSDSO-14 ok | dot at pin 1 | yes | PASS |
| dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm | L1001 (1) | MWSA1004S-3R3MT / C408483 | mwsa1004s.pdf p.2 (image; I 4.1, J 5.4, H 4.1) | n/a | exact | 11 x 10 ok | n/a | yes | PASS |
| dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin | R501 JP101 JP1002 JP1201 + 6 DNP (10) | CSS2H-2512R-1L00F / C4175647 | css2h-2512.pdf p.2 (pads 1.80 x 3.40, gap 3.40, sense from the inner edges) | 2 pads + same-number sense fingers | exact; fingers F.Cu only | 2512 ok | n/a | yes | PASS |
| dome-a-local:R_Shunt_Vishay_WSL2512_0R001-0R0049 | R101 (1) | WSL25122L000FEA / C844899 | wsl.pdf p.2 (a 3.05, b 3.68, l 1.27) | n/a | exact | 2512 ok | n/a | yes | PASS |
| dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069 | R102 R317 R337 R423 R453 (5) | WSL25125L000FEA / C844900, WSLP25125L000FEA / C844913 | wsl.pdf p.2, wslp.pdf p.2 (a 2.11, b 3.68, l 3.18) | n/a | exact | 2512 ok | n/a | yes | PASS |
| dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm | U105 U304 U324 U407 U437 (5) | LM74800QDRRRQ1 / C3215600 | lm7480-q1.pdf p.3 (pins; RTN pad "Leave exposed pad floating"), p.43-45 (DRR0012E) | 12 + RTN match; RTN has no net on all 5 | 0.62 x 0.25 at 2.78, EP 1.3 x 2.5, paste 2 x 1.21 x 1.1 (82 %): exact | SON-12 3x3 ok | dot at pin 1 | yes | PASS |
| dome-plan:Fiducial_1.0_Mask2.0_KO3.0 | FID1-FID3 (3) | no part | none | n/a | 1.0 copper, 2.0 mask, no paste | n/a | n/a | yes | PASS |
| dome-plan:MountingHole_M3_3.4_Pad6.0_KO7.0 | H13-H20 (8) | no part | none | n/a | 3.4 plated, pad 6.0, no net | n/a | n/a | yes | PASS |

Totals: 56 footprint names. PASS 54. FAIL 2 (U101 paste, fuse holder holes). UNVERIFIED 0.

Script results behind the table:
- Symbol pin to pad net, all 449 netlist components against the board: 1240 numbered pads compared, 0 mismatches, 0 schematic pins without a pad. (Two name differences are only `{slash}` escaping: U1401.4, U465.2.)
- Numbered pads without a net: JST GH "MP" pads (14 pads on 7 headers), BAS21 pad 2 (x3), mounting holes (x8). None needs a net.
- Exposed-pad nets: U101.37 GND; U502.17 GND; U1201.15 VBAT_SYS (VS); U105 / U304 / U324 / U407 / U437 pad 13 RTN no net (datasheet: floating).
- Paste per exposed pad (area of paste inside the pad / pad area): U101 56 % (plus 2.41 mm2 outside, FP-B1); LM74800 82 %; PAC1954 62 %; BTG7016A 93 % (Infineon's own stencil); TO-277A tab 56 %; SOD-882 64 %. FET drain tabs (BSC070N10LS5, BSC014N04LS, NTMFS5C670NL) and the TPS56837 bars: 100 %.
- Vias inside SMD pads: 99 (50 x 0.4 / 0.2, 34 x 0.85 / 0.3, 15 x 0.6 / 0.3). U101 exposed pad: 16 x 0.85 / 0.3 on GND. All drills are inside JLC's 0.15-0.55 mm fill range.
- Through-hole drills against the drill files: PTH T4 1.00 x2, T5 1.02 x20, T6 1.30 x10, T7 1.60 x16, T8 1.70 x2, T9 1.80 x18, T10 3.40 x8, T3 0.30 x6; NPTH 3.00 x8 (the Molex pegs). Counts equal the pads on the board.
- Pads with copper but no mask opening: net-tie pads, CSS2H sense fingers, the six U1201 thermal holes. All intended.

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| F-01 | PASS | 449 components, 1240 pads: pad net = pin net; pin names per pad read against each maker's pin table (section 2) |
| F-02 | PASS | Pad order checked for rotation sense against the top-view / component-side drawings for every IC, FET, SOT and connector; none mirrored |
| F-03 | PASS | `lcsc_live.tsv` package equals the footprint for every BOM line (every passive LCSC number / footprint pair in the live table, all ICs, FETs, diodes); TPS56837RPAR and TPS56838RPAR share RPA0010A (tps56837.pdf p.31) |
| F-04 | PASS | Copper lands match the maker land pattern or the KiCad stock footprint for all 56; deviations listed as FP-m2, FP-m3 |
| F-05 | PASS | Compared by number from pad coordinates against pin tables and drawings, not by eye |
| F-06 | UNVERIFIED | No 1:1 print or part-on-board check on file; 11 footprints have no 3D model (FP-m5) |
| F-07 | PASS | Every soldered SMD and PTH pad has a mask opening in F_Mask.gts; the only mask-covered copper pads are net ties, CSS2H sense fingers and U1201 thermal holes |
| F-08 | PASS | Every soldered SMD pad has paste (own layer or windows); test points, fiducials, net ties have none |
| F-09 | FAIL | U101: 12 windows turned 90 degrees, paste 0.41 mm past the pad on both long sides onto pins 2-9 and 20-27 (FP-B1) |
| F-10 | PASS | All exposed pads are numbered pads with a net (U101.37, U502.17, U1201.15); LM74800 pad 13 RTN left open as lm7480-q1.pdf p.3 requires |
| F-11 | PASS | ORDER_NOTES orders POFV for all vias; 99 in-pad vias, drills 0.2 / 0.3; add the six U1201 pad holes to the remark (FP-m1) |
| F-12 | PASS | All pads NSMD, mask 1:1 (`pad_to_mask_clearance 0`); JLC page: "Pad size:soldermask opening can be 1:1" |
| F-13 | PASS | Exposed pads 56-93 % paste, small pads 100 %; FET drain tabs are 100 % (maker stencils allow it) |
| F-14 | PASS | 53 test pads, 5 wire-pad pairs, 3 fiducials, 8 net ties: no paste |
| F-15 | PASS | All soldered through-hole pads are in the PTH file; NPTH file holds only the 8 Molex peg holes |
| F-16 | PASS | Silk read per footprint: dot / triangle at pin 1 on ICs and FETs, bar at the cathode pad, + / chamfer / bar at the + pad of C101-C107, C127 / C128 / C137 / C138, C1403 |
| F-17 | PASS | Pin-1 marks of U101, U1001, U502, U1201, the WSON-12s, FETs and SOTs sit outside the body outline |
| F-18 | UNVERIFIED | Two conventions on one board: KiCad stock (pin 1 top left) and EasyEDA-derived `copper-lcsc` (pin 1 bottom left or bottom right at rot 0); CPL carries raw KiCad angles; only JLC's preview settles it |
| F-19 | PASS | Hole patterns, peg positions and circuit numbering match the Molex and JST component-side drawings; bodies point at the y = 110 / x = 63 edges |
| F-20 | PASS | Pack shunts R317 / R337 / R423 / R453: net ties on the pad inner edges; R101 / R102: 0.25 mm taps at the inner-edge centre; R501: inner fingers (see FP-m6) |
| F-21 | FAIL | Courtyard on every footprint except the copper-only net ties; 3D model missing on 11 footprints (FP-m5, MINOR) |
| F-22 | PASS | 8 net ties, all with `net_tie_pad_groups "1, 2"`, all Kelvin taps |

## 3. Checks of the checkers

- Pin-to-pad script: seeded a swap of U101 pads 13 / 14 on a copy of the data: both pads reported. Seeded a netless U502 exposed pad: reported. Real data: 0.
- Paste-inside-copper script (pad data) and paste-inside-mask script (Gerber data) are independent; both flag U101 and nothing else of size.
- Board copy against library copy: my compare reports exactly one differing footprint, U101, the same one KiCad's `lib_footprint_mismatch` names.
- The project sets `missing_courtyard` to "ignore": checked by hand from the board file (55 of 56 names have F.CrtYd graphics on every instance).
- Local-frame transform checked against the library text (SOT-23 pad 1 at -0.9375, -0.95; U101 paste pads identical to the stored local values).
- DRC was not re-run (rule of this audit).

## 4. What I could not verify

- Panasonic's recommended land for the OS-CON E7 / E12 base: not in the PDFs on file. Judged from lead dimensions only.
- The exact y positions of the three VIN fingers of the TPS56837 land: the TI dimension chain on p.32 is not fully readable; they sit on the 0.5 mm pin grid, as the package outline shows.
- Fit of a real Keystone 3557-2 and a real 0891 fuse in the footprint; seated height.
- JLC rotation and pin-1 position per part in the placement preview (F-18).
- LCSC data for the hand-fit connectors (C158007, C161690, C189891, C189892, C240832, C293510, C492401, C5305068) and for C388903 / C4177: not in the live table because they are not on the JLC BOM.
- JST VH post cross-section against the 1.70 mm hole at JLC's low tolerance (drawing gives the hole, not the post).
- Whether JLC's stencil or DFM step would catch FP-B1 by itself. Do not rely on it.
- 3D heights of the 11 footprints without models.

## 5. Scores (footprint domain only)

- Electrical correctness: 9/10. Every pad number and pin name checked matches its datasheet.
- Protection and safety: 5/10. The paste fault can short CE# to ground and defeat the charge-inhibit path.
- Thermal: 8/10. Exposed pads have paste and vias; U1201 holes need naming for fill.
- Manufacturability: 3/10. One stencil fault on the main IC; one hole with no tolerance margin.
- Testability and bring-up: 7/10. Test pads are paste-free and present; the fault found is not inspectable.
- Documentation and traceability: 6/10. The footprint notes cite pages, but two open points (U101 lib mismatch, fuse-holder fit) were carried to "orderable" unclosed.
- Schedule realism: 6/10. Both fixes are under an hour; ordering today without them is not sound.
