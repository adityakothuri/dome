VERDICT: WORKS WITH FIXES. 0 BLOCKER, 0 HIGH, 3 MEDIUM, 10 LOW. (System-prompt severity map: C 0, H 0, M 3, L 10.) FIT for JLC order after M-1 to M-3 are settled. None of the three stops the board from being built. Each one is a known way for the assembled board to fail inspection or to drift in the field.

# Dome A core: footprints, pin mapping, polarity, CPL, BOM and fab-capability audit (20 Dec 2026)

Scope: domain MANUFACTURING / FOOTPRINT / ASSEMBLY only. The board is 6 layers with 363 placed parts on 153 BOM lines, all on the top side, fully assembled by JLC.

Inputs:
- `kicad/dome-a-core/dome-a-core.kicad_pcb` and `.kicad_sch`; `git diff HEAD` is empty for both.
- `out/fab/` BOM_JLC.csv, CPL_JLC.csv, pos.csv, bom_raw.csv and the gerber zip. These are byte-identical to `kicad/dome-a-core/copper-out/fab` apart from gerber timestamps.
- `scripts/jlc_bom_cpl.py`, `out/ORDER_NOTES.md`, `out/HARNESS.md`, `out/d107/drc_refill.json`.
- Datasheets in `refs/datasheets/`; EasyEDA/LCSC footprint data per LCSC number; the live JLC capability page and the live JLC stock API.

No design file was edited. Scratch work was done in the session scratchpad and deleted at the end.

## Findings

### M-1 (MEDIUM): THT power pins have solid (no thermal relief) connections into 2 oz outer pours. Barrel fill and joint quality are at risk.
- **Statement.** Through-hole power pins connect to 2 oz F.Cu (and in places B.Cu) pours with full solid connections. The affected pins are:
  - J201 pins 1 and 3 (F.Cu and B.Cu);
  - J301/J321 pin 3;
  - J401/J431 pin 2;
  - J1201 pin 2;
  - fuse holders F301, F321, F401 and F431;
  - J1001 pins 10 and 20;
  - JP1001 pin 1.
- **Evidence.**
  - A pcbnew zone-connection dump (scratch `thtconn.py`) read pad and zone connection modes. Every outer-layer pour connects pads solid. Only inner GND (In1/In4) uses thermal reliefs on THT pads.
  - Stackup outer copper is 0.07 mm (2 oz).
  - `out/ORDER_NOTES.md` has no line asking for selective or wave soldering, preheat, or a barrel-fill check on these pins.
- **Why it matters.**
  - These pins carry pack and PV current, so solid connections are right electrically.
  - But a 70 um copper pour on both sides sinks heat. On a hand iron or a short selective-solder dwell, the barrel may not fill.
  - IPC-A-610 accepts reduced vertical fill on holes tied to large conductor planes, but only if the joint wets on the solder side.
  - A cold joint on J201 PV+ or on a pack connector is a field failure: heating, then an open circuit in an unattended box.
- **What would settle it.** An owner decision, either:
  - (a) add an ORDER_NOTES remark asking JLC for wave or selective soldering with preheat on these refs, and a photo or X-ray of the barrel fill on J201, J301, J321, J401, J431 and J1201 before shipment; or
  - (b) change these pads to thermal relief with spokes wide enough for the current. A calc is needed before (b).
- **Bring-up check.** Inspect the barrel fill on the solder side.

### M-2 (MEDIUM): The U106 (TCA9517A, VSSOP-8) land pattern is wider than TI's. It leaves a 0.15 mm copper gap and no possible solder-mask dam on 2 oz copper.
- **Evidence.**
  - Board pads are 1.625 x 0.50 mm at 0.65 mm pitch, so the pad-to-pad gap is 0.15 mm. Pin 1 (CHG_REGN) sits next to pin 2 (CHG_SCL), and pin 8 (PI_3V3) next to pin 7 (I2C_A_SCL). Source: pcbnew dump of U106 (scratch `padlayers.py`) and a same-footprint gap scan (`ring.py`): U106 0.150 mm, U101 0.200 mm. No other part is below 0.20 mm.
  - TI `tca9517a.pdf` p.23, DGK0008A land pattern: 8X (0.45) x 8X (1.4), which gives a 0.20 mm gap.
  - The live JLC capability page (jlcpcb.com/capabilities/pcb-capabilities, fetched 20 Dec) gives the solder-mask bridge minimum as: "2oz: Min. pad spacing: 0.20 mm (any color)".
  - ORDER_NOTES line 50 already lets JLC open the U106 dam as a window.
- **Why it matters.**
  - With no mask dam, solder can bridge a 0.15 mm gap on 0.65 mm pitch.
  - A REGN-to-SCL bridge puts the charger's 5 V regulator on the charger I2C clock.
  - A PI_3V3-to-I2C_A_SCL bridge holds the Pi-side bus high, so the charger telemetry is lost.
  - Neither is likely to destroy parts, but either makes the board non-functional until reworked.
- **What would settle it.** Either:
  - swap U106 to a 0.45 mm wide pad (TI pattern), giving a 0.20 mm gap and a printable dam; or
  - keep the pattern and ask JLC for AOI attention on U106 pins 1-2 and 7-8.
- **Bring-up check.** Probe for continuity between U106 pins 1-2 and 7-8.

### M-3 (MEDIUM): R1204 is labelled "anti-sulfur thick film (REL-004)" but the fitted part is a standard thick-film resistor. R1204 sets the Starlink high-side switch over-current trip.
- **Evidence.**
  - `out/fab/BOM_JLC.csv` line 136 and `bom_raw.csv` line 146 read `"30.1k 1% 0603, anti-sulfur thick film (REL-004)",R1204,...,C23000`.
  - JLC listing for C23000: "0603WAF3012T5E ... Thick Film Resistor ±1% ±100ppm/℃". UniOhm WAF is the standard series.
  - R1204 pads sit on `/17_starlink/SL_OCT` and `SL_DGND` (pcbnew dump).
  - `state/requirements.json` line 513: REL-004 is HIGH, "Anti-sulfur resistors in all sense/feedback/divider paths (or logged reason why not)".
  - `state/DECISIONS.md` line 307 records R1204 as 36.5 k. The board and BOM have 30.1 k. The newer value is not traced in this audit; check that the later D-entry exists.
- **Why it matters.**
  - The BOM text claims a reliability property the part lacks. A reviewer reading the BOM would pass REL-004 on false evidence.
  - In a sulfur-bearing atmosphere a standard thick-film resistor opens slowly, which moves or removes the over-current trip.
  - Every value in the netlist agrees with the BOM, so this is a traceability defect on a protection setpoint, not a wrong value.
- **What would settle it.** Either:
  - an anti-sulfur 30.1 k 0603 with JLC stock (for example a TNPW or ERJ-S series), checked live; or
  - correct the BOM text and add R1204 to the logged exception list.
- **Also open.** Confirm the 36.5 k to 30.1 k change has a D-entry.

### L-1 (LOW): All 7 JST GH connectors (J101, J102, J402, J432, J1401, J1402, J1701) sit in the CPL 0.275 mm off their pad pattern.
- **Evidence.**
  - KiCad anchors are at the connector's own origin. For J101 the anchor is (85.93, 98.45) but the pad-pattern centre is (85.93, 98.725). J1402 and J1701 show the same offset.
  - The EasyEDA footprint C161690 is centred on its pads (signal pads at y −1.675, MP at +1.675).
  - `jlc_bom_cpl.py` line 22 gives JST_GH a 180° turn but no POS_ADD entry.
  - The simulated mean pad offset is 0.274-0.275 mm on all 7 parts (scratch `cplsim.py`).
- **Why it matters.** The offset runs along the 1.7 mm pad length, so leads still land on the pads. JLC's DFM preview usually catches and corrects it. If not caught, solder fillets are asymmetric.
- **Settle.** Add POS_ADD for `^JST_GH_` of 0.275 mm toward the signal-pad row (+y in footprint frame), or check in the JLC preview.

### L-2 (LOW): The assembly drawing PNG crops the right side of the board and carries no pin-1 or polarity marks.
- **Evidence.**
  - `out/fab/assembly_top.png` is 4000 x 4000 px. `assembly_top.svg` is 4201 x 3196.
  - In the PNG, U101, C106, C107 and C156 are cut at the right edge, and J201, F201, D201 and D206 are missing. The SVG has J201 at x = 3936.
  - The drawing shows boxes and reference designators only.
- **Why it matters.** The bring-up engineer and the incoming inspection use this drawing to check orientation. It cannot be used to check C1403, polymer capacitors, diodes or IC pin 1.
- **Settle.** Render the PNG at the SVG aspect ratio and add pin-1 dots and polarity marks.

### L-3 (LOW): Two lines have thin JLC stock.
- **Evidence.** Live JLC API, 20 Dec:

  | LCSC | Part | Board ref | Stock | Attrition |
  |---|---|---|---|---|
  | C347536 | 10TPB150ML | C1403 | 11 | 0 |
  | C1870059 | ERJ-UP3F2201V | R113 | 13 | 4 |

- **Why it matters.** If another buyer takes them before the order, the order stalls at JLC's parts check.
- **Settle.** Pre-order or reserve them with the PCB order, or name a stocked alternate now.

### L-4 (LOW): 39 silkscreen reference designators are 0.8 mm high, below JLC's 1.0 mm minimum legend height.
- **Evidence.**
  - pcbnew scan (scratch `silk.py`): 39 texts at 0.8 mm / 0.15 mm stroke (TP114, TP1201, C507, R1002, U106, Q105, D105 and others); 241 texts at 1.0 mm.
  - JLC capability page: "Minimum text height 40 mil (1.0mm) Characters height less than 40 mil(1.0mm) will be unidentifiable."
- **Why it matters.** Some reference designators will not be readable during bring-up and rework. The assembly drawing (L-2) does not fully make up for this.
- **Settle.** Accept, or raise these to 1.0 mm where space allows.

### L-5 (LOW, known): The J1001 PTH annular ring is 0.24 mm against JLC's 0.254 mm for 2 oz multilayer.
- **Evidence.**
  - pcbnew ring scan: J1001 is the only PTH below 0.254 mm.
  - JLC capability page: "Multilayer: ... 2 oz: 0.254 mm or above".
  - ORDER_NOTES line 142 plans to accept this.
- **Settle.** Already planned. Accept in writing with JLC.

### L-6 (LOW): D1201 (SS54, C22452) has its EasyEDA pad numbering reversed against KiCad.
- **Detail.** EasyEDA pad 1 is the anode, on the right. The physical placement is correct: with CPL rotation 270, the cathode bar lands on KiCad pad 1 (K).
- **Evidence.** EasyEDA svgs data for C22452, set against the KiCad D_SMA pad map and the cathode silk.
- **Why it matters.** If the JLC preview checker sees "pin 1" on the anode side, they may "correct" the rotation by 180°. That would reverse the diode.
- **Settle.** Add a one-line ORDER_NOTES remark: "D1201: cathode bar to KiCad silk bar; do not rotate".

### L-7 (LOW): J1201 (JST B2PS-VH side-entry) has no board pegs, so nothing forces its orientation.
- **Evidence.**
  - KiCad and EasyEDA footprints have two plated holes only.
  - JST VH catalogue (`refs/datasheets/jst_vh.pdf`, side-entry B2PS-VH row): no peg is listed for the 2-circuit side-entry header.
- **Why it matters.** A 180° insertion would point the mating face inward and swap GND with SL+. This is unlikely, because the error is obvious.
- **Settle.** Check the JLC THT photo.

### L-8 (LOW): The datasheet fields of Q101, Q108 and Q201 still point at the BSC070N10LS5. The fitted part is BSC0805LS (C534374).
- **Evidence.** Schematic symbol properties. The MPN and LCSC fields are correct.
- **Settle.** Update the field (traceability only).

### L-9 (LOW): The `jlc_bom_cpl.py` gate cannot catch a wrong LCSC part or a wrong rotation.
- **Evidence.**
  - Re-run in scratch: output is byte-identical and the gate passes.
  - A seeded blank LCSC field on C1403 gave FAIL "no LCSC: C1403".
  - A seeded DNP on C1403 gave FAIL "fitted parts missing from the BOM".
  - The script has no check that the LCSC package matches the footprint, that the value matches, or that pin 1 lands on pad 1 (the FAIL path is at line 88).
- **Why it matters.** The rotation and pin-1 correctness in this audit rests on a one-off simulation, not on a standing gate.
- **Settle.** Keep the simulation as a check, or accept.

### L-10 (LOW): 14 LCSC numbers appear on 29 separate BOM lines.
- **Examples.** C14663 x3, C310106 x3, C534374 x3, C4175647 x4.
- **Why it matters.** It is cosmetic. JLC prices per LCSC, and split lines can raise questions during their BOM review.
- **Settle.** Merge the lines by LCSC, or accept.

## What I verified and found correct
**Netlist against board**
- 449 components: footprints and DNP flags all match; 0 pad-net mismatches; no netlist pin lacks a pad.
- Board-only items are FID1-3 and H13-H20.

**Pinouts against datasheets** (symbol pin → pad → net):
- BQ25756 p.3; LM74800-Q1 DRR p.3 (x5; RTN EP left floating per datasheet, board pad 13 has no net); LM74700-Q1 DBV p.3 (x9).
- TPS56837 RPA p.3; BTG7016A-1EPW p.7 (EP = VS); PAC1954 Table 3-1 p.17 (EP N/C, tied to GND, acceptable).
- INA237, ADS1115 DGS, TCA9517A DGK, TLV7022 (x2), TPS2553 DBV, USBLC6-2 p.1.
- BSC0805LS (x7) p.1/10/11: 1-3 S, 4 G, 5-8 D. NTMFS5C670NL (x16), BSC014N04LS, NX138BK (x10) p.2: 1 G, 2 S, 3 D.
- BAS21 p.2: 1 A, 3 K. FSV12100V p.1: 3 K, 1-2 A.

**Diodes and TVS**
- Pad 1 = K on every unidirectional part.
- Unidirectional TVS D206, D301, D306, D326, D401, D431 and D1204 have K on the positive rail.
- D201, D204, D205, D403, D404, D433, D434 and D1701-D1704 are bidirectional parts.

**Polarised capacitors**
- C1403 pad 1 (+) = AM_VBUS. The EasyEDA "+" is on pad 1.
- Polymer capacitors C101-C107, C160, C127, C128, C137 and C138: pad 1 (+) is on the chamfer side in both libraries.

**Connectors against `out/HARNESS.md`**
- J201: 1 PV−, 3 PV+. J301/J321: 1 GND, 3 pack+. J401/J431: 1 GND, 2 +. J1201: 1 GND, 2 SL+.
- J1001: all 20 cavities match.
- Molex SD-5569-002 p.1: CKT #1 is on the peg row. This matches the KiCad numbering and EasyEDA (0.001 mm).

**CPL simulation** (139 non-chip parts placed at the EasyEDA origin with CPL rotation)
- Every pad matches by number within 0.3 mm, except:
  - D1201 (L-6);
  - shunts R102, R317, R337, R423, R453 (0.42 mm) and L101 (0.36 mm): non-polar, centring only;
  - the GH connectors (L-1).
- Every ROT_ADD and POS_ADD entry in `jlc_bom_cpl.py` lines 20-30 is confirmed: SOT-23-6, TSSOP-10, VSSOP-8, PG-TSDSO-14, TO-277A, SOT-23, Mini-Fit, PinHeader, JST VH and Micro-Fit.
- Chip R/C sample (0402, 0603, 1206, 1210): rotation 0 is horizontal in both libraries.

**BOM**
- 363 unique references, 363 CPL rows, all on the top side.
- All 20 DNP parts are absent from BOM and CPL. No TP, FID or H in the CPL.
- Every schematic MPN equals the JLC manufacturer part for its LCSC number.
- All values agree, except the R1204 description (M-3). Harmless conservative ratings: C118, C119 and C135 are 50 V parts; R138 is a 1 % part.

**Stock**

Live on 20 Dec:

| LCSC | Stock |
|---|---|
| C22394341 | 70 |
| C3687526 | 425 |
| C522700 | 152 |
| C485576 | 740 |
| C534374 | 2689 |
| C19272232 | 3544 |
| C3215600 | 1996 |
| C310106 | 2676 |
| C22428366 | 9182 |
| C2760081 | 14648 |
| C844899 | 5821 |

From the stored 19 Dec list only: C388903 1082, C4175647 2039, C522701 2864.

**Fab capability** (live JLC page, 20 Dec)
- Tracks are 0.15/0.15 mm on 2 oz. This equals the multilayer 2 oz row ("Multilayer: 0.15 / 0.15 mm"), and ORDER_NOTES item 3 already covers the 0.16 mm help-article conflict.
- The 9 hole_to_hole DRC warnings (via to via, 0.415-0.499 mm, `out/d107/drc_refill.json`) are within "Via Hole-to-Hole Spacing 0.2mm". The 0.5 mm project rule is stricter than JLC.

**POFV and holes**
- The POFV remark (ORDER_NOTES line 50) matches the drill file: 257 x 0.20 mm and 621 + 6 x 0.30 mm.
- No via is within 0.45 mm of a THT or NPTH hole.
- U1201 thermal holes are ≥ 0.958 mm from any via.
- U101 EP paste: 12 windows, about 72 %.

**Fiducials**
- FID1 to FID3 are asymmetric, with 1.0 mm copper and 2.0 mm mask openings.

**Gerbers**
- Metric, FSLAX46Y46. CPL Y = −board Y, consistent with JLC.

## What I could not verify
- R101 (C844899): no EasyEDA footprint data, so its CPL rotation is unconfirmed. It is a non-polar 2512 shunt, so the risk is centring only.
- Chip R/C rotation: checked by sample, not all 224.
- Live stock for C388903, C4175647 and C522701: the API gave no answer after retries. Only the 19 Dec stored values are available.
- JLC's final DFM preview and their actual THT process (wave, selective or hand). This bears on M-1.
- The BTG7016A OCT pin's behaviour if R1204 goes open (not looked up).
- The D-entry for the R1204 36.5 k → 30.1 k change.
- Thermal adequacy of pours and vias, and the impedance and stackup tolerance. No impedance requirement exists.
- I did not re-run full-board DRC, as the brief asked. The DRC figures above come from `out/d107/drc_refill.json`.

## Checks of the checkers
- **`jlc_bom_cpl.py`.** Re-run in scratch: byte-identical output, gate PASS. Seeded faults:
  - blank LCSC on C1403 → FAIL, caught;
  - DNP on C1403 → FAIL, caught;
  - nothing seeded for wrong LCSC or wrong rotation, because the gate has no such check (L-9).
- **My CPL simulation.** Seeded faults:
  - U101 +90° → 4.9 mm error;
  - D206 +180° → 7.1 mm error, polarity reversed;
  - Q305 +0.4 mm in x → 0.4 mm.
  All were caught, so the simulation can fail.
- **Fab pack.** Byte comparison of `out/fab` against `copper-out/fab`: identical apart from gerber timestamps.

## Scores (out of 10, this domain's view)
- **Electrical correctness: 8.** Every pinout, polarity and connector map checked is right. Points lost for R1204 traceability and the U106 pattern.
- **Protection and safety: 7.** TVS orientation is right. The over-current setpoint resistor is not the anti-sulfur part its label claims.
- **Thermal: 6.** Only the THT pour connections and U1201 vias were looked at. The solid joints into 2 oz copper risk poor barrel fill.
- **Manufacturability: 7.** Within JLC 6-layer limits except a 0.15 mm gap at U106, 0.8 mm silk and a 0.24 mm ring. POFV is well specified.
- **Testability and bring-up: 6.** The assembly drawing is cropped and has no orientation marks. Some silk is too small to read.
- **Documentation and traceability: 6.** The R1204 label is false, three MOSFET datasheet fields are stale, and the GH CPL offset is undocumented.
- **Schedule realism: 7.** Two thin stock lines. Otherwise the pack is ready to upload.

## Appendix: parts checked (CPL simulation set plus pinout checks)
| Ref | LCSC | Footprint | CPL rot | Worst pad error (mm) | Pin 1 / pinout OK | Polarity OK | Rotation OK |
|---|---|---|---|---|---|---|---|
| C101 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 90 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C102 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 270 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C103 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 90 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C104 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 270 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C105 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 270 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C106 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 270 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C107 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 270 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C127 | C189474 | CP_Elec_8x6.9 | 270 | 0.181 | n/a | yes (+ = pad 1) | yes |
| C128 | C189474 | CP_Elec_8x6.9 | 90 | 0.181 | n/a | yes (+ = pad 1) | yes |
| C137 | C189474 | CP_Elec_8x6.9 | 270 | 0.181 | n/a | yes (+ = pad 1) | yes |
| C138 | C189474 | CP_Elec_8x6.9 | 90 | 0.181 | n/a | yes (+ = pad 1) | yes |
| C160 | C542593 | CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD | 270 | 0.001 | n/a | yes (+ = pad 1) | yes |
| C1403 | C347536 | CP_EIA-7343-31_Kemet-D | 0 | 0.233 | n/a | yes (+ = pad 1) | yes |
| D101 | C179426 | Nexperia_CFP3_SOD-123W | 0 | 0.236 | yes (pad 1 = K) | yes | yes |
| D102 | C179426 | Nexperia_CFP3_SOD-123W | 180 | 0.236 | yes (pad 1 = K) | yes | yes |
| D105 | C19077401 | D_SOD-123 | 270 | 0.014 | yes (pad 1 = K) | yes | yes |
| D106 | C21107 | D_SOD-323_onsemi_477-02 | 270 | 0.061 | yes (pad 1 = K) | yes | yes |
| D107 | C895434 | TO-277A | 0 | 0.259 | yes (pad 1 = K) | yes | yes |
| D108 | C19077401 | D_SOD-123 | 90 | 0.014 | yes (pad 1 = K) | yes | yes |
| D109 | C21107 | D_SOD-323_onsemi_477-02 | 90 | 0.061 | yes (pad 1 = K) | yes | yes |
| D110 | C179426 | Nexperia_CFP3_SOD-123W | 0 | 0.236 | yes (pad 1 = K) | yes | yes |
| D111 | C179426 | Nexperia_CFP3_SOD-123W | 0 | 0.236 | yes (pad 1 = K) | yes | yes |
| D112 | C179426 | Nexperia_CFP3_SOD-123W | 0 | 0.236 | yes (pad 1 = K) | yes | yes |
| D201 | C522701 | D_SMC | 90 | 0.034 | yes (bidirectional) | n/a (bidir) | yes |
| D202 | C43491 | D_SOD-123 | 90 | 0.042 | yes (pad 1 = K) | yes | yes |
| D203 | C8661 | SOT-23 | 270 | 0.297 | yes (pad 1 = K) | yes | yes |
| D204 | C522701 | D_SMC | 270 | 0.034 | yes (bidirectional) | n/a (bidir) | yes |
| D205 | C522701 | D_SMC | 270 | 0.034 | yes (bidirectional) | n/a (bidir) | yes |
| D206 | C522700 | D_SMC | 270 | 0.286 | yes (pad 1 = K) | yes | yes |
| D207 | C895434 | TO-277A | 90 | 0.259 | yes (pad 1 = K) | yes | yes |
| D301 | C310106 | D_SMC | 90 | 0.286 | yes (pad 1 = K) | yes | yes |
| D306 | C310106 | D_SMC | 0 | 0.286 | yes (pad 1 = K) | yes | yes |
| D326 | C310106 | D_SMC | 0 | 0.286 | yes (pad 1 = K) | yes | yes |
| D401 | C310106 | D_SMC | 0 | 0.286 | yes (pad 1 = K) | yes | yes |
| D402 | C8661 | SOT-23 | 180 | 0.297 | yes (pad 1 = K) | yes | yes |
| D403 | C69324 | D_SOD-323_onsemi_477-02 | 0 | 0.005 | yes (bidirectional) | n/a (bidir) | yes |
| D404 | C69324 | D_SOD-323_onsemi_477-02 | 0 | 0.005 | yes (bidirectional) | n/a (bidir) | yes |
| D431 | C310106 | D_SMC | 0 | 0.286 | yes (pad 1 = K) | yes | yes |
| D432 | C8661 | SOT-23 | 180 | 0.297 | yes (pad 1 = K) | yes | yes |
| D433 | C69324 | D_SOD-323_onsemi_477-02 | 0 | 0.005 | yes (bidirectional) | n/a (bidir) | yes |
| D434 | C69324 | D_SOD-323_onsemi_477-02 | 0 | 0.005 | yes (bidirectional) | n/a (bidir) | yes |
| D1201 | C22452 | D_SMA | 270 | see note | yes (pad 1 = K) | yes | yes (EasyEDA pad numbers reversed; cathode lands on K) |
| D1202 | C21107 | D_SOD-323_onsemi_477-02 | 90 | 0.061 | yes (pad 1 = K) | yes | yes |
| D1204 | C310106 | D_SMC | 270 | 0.286 | yes (pad 1 = K) | yes | yes |
| D1205 | C21107 | D_SOD-323_onsemi_477-02 | 0 | 0.061 | yes (pad 1 = K) | yes | yes |
| D1401 | C7519 | SOT-23-6 | 0 | 0.011 | yes (pad 1 = K) | yes | yes |
| D1701 | C84374 | D_SOD-882 | 0 | 0.025 | yes (bidirectional) | n/a (bidir) | yes |
| D1702 | C84374 | D_SOD-882 | 0 | 0.025 | yes (bidirectional) | n/a (bidir) | yes |
| D1703 | C84374 | D_SOD-882 | 90 | 0.025 | yes (bidirectional) | n/a (bidir) | yes |
| D1704 | C84374 | D_SOD-882 | 90 | 0.025 | yes (bidirectional) | n/a (bidir) | yes |
| F201 | C44479 | Fuse_Littelfuse-NANO2-451_453 | 180 | 0.126 | n/a | n/a | yes |
| F301 | C19727305 | Fuseholder_XFCN_XF-508P_MINI | 180 | 0.001 | n/a | n/a | yes |
| F321 | C19727305 | Fuseholder_XFCN_XF-508P_MINI | 180 | 0.001 | n/a | n/a | yes |
| F401 | C19727305 | Fuseholder_XFCN_XF-508P_MINI | 180 | 0.001 | n/a | n/a | yes |
| F431 | C19727305 | Fuseholder_XFCN_XF-508P_MINI | 180 | 0.001 | n/a | n/a | yes |
| J101 | C161690 | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_ | 180 | 0.275 | yes (HARNESS.md / drawing) | n/a | yes; offset 0.275 mm (M-3) |
| J102 | C161690 | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_ | 180 | 0.275 | yes (HARNESS.md / drawing) | n/a | yes; offset 0.275 mm (M-3) |
| J201 | C114098 | Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20 | 180 | 0.001 | yes (HARNESS.md / drawing) | n/a | yes |
| J301 | C293510 | CONN-TH_39301040 | 0 | 0.002 | yes (HARNESS.md / drawing) | n/a | yes |
| J321 | C293510 | CONN-TH_39301040 | 0 | 0.002 | yes (HARNESS.md / drawing) | n/a | yes |
| J401 | C240832 | Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20 | 0 | 0.001 | yes (HARNESS.md / drawing) | n/a | yes |
| J402 | C161690 | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_ | 180 | 0.275 | yes (HARNESS.md / drawing) | n/a | yes; offset 0.275 mm (M-3) |
| J431 | C240832 | Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20 | 0 | 0.001 | yes (HARNESS.md / drawing) | n/a | yes |
| J432 | C161690 | JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_ | 180 | 0.275 | yes (HARNESS.md / drawing) | n/a | yes; offset 0.275 mm (M-3) |
| J1001 | C485576 | Molex_Micro-Fit_3.0_43045-2000_2x10_P3 | 90 | 0.001 | yes (HARNESS.md / drawing) | n/a | yes |
| J1201 | C158007 | JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal | 0 | 0.001 | yes (HARNESS.md / drawing) | n/a | yes |
| J1401 | C189891 | JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_ | 180 | 0.275 | yes (HARNESS.md / drawing) | n/a | yes; offset 0.275 mm (M-3) |
| J1402 | C5305068 | JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_ | 180 | 0.274 | yes (HARNESS.md / drawing) | n/a | yes; offset 0.275 mm (M-3) |
| J1701 | C189892 | JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_ | 180 | 0.275 | yes (HARNESS.md / drawing) | n/a | yes; offset 0.275 mm (M-3) |
| JP101 | C4175647 | R_Shunt_Bourns_CSS2H-2512_Kelvin | 270 | 0.101 | n/a | n/a | yes |
| JP1001 | C492401 | PinHeader_1x02_P2.54mm_Vertical | 0 | 0.000 | n/a | n/a | yes |
| JP1002 | C4175647 | R_Shunt_Bourns_CSS2H-2512_Kelvin | 90 | 0.101 | n/a | n/a | yes |
| JP1201 | C4175647 | R_Shunt_Bourns_CSS2H-2512_Kelvin | 180 | 0.101 | n/a | n/a | yes |
| L101 | C840531 | IND-SMD_L12.6-W12.5-SRP1265A-220M | 180 | 0.358 | n/a | n/a | yes (non-polar; centring 0.36) |
| L1001 | C408483 | L_Sunlord_MWSA1004S_11.0x10.0mm | 0 | 0.251 | n/a | n/a | yes |
| Q101 | C534374 | Infineon_PG-TDSON-8_BSC070N10LS5_Gap1. | 180 | 0.154 | yes (datasheet) | n/a | yes |
| Q102 | C534374 | Infineon_PG-TDSON-8_BSC070N10LS5_Gap1. | 0 | 0.154 | yes (datasheet) | n/a | yes |
| Q103 | C534374 | Infineon_PG-TDSON-8_BSC070N10LS5_Gap1. | 0 | 0.154 | yes (datasheet) | n/a | yes |
| Q104 | C534374 | Infineon_PG-TDSON-8_BSC070N10LS5_Gap1. | 180 | 0.154 | yes (datasheet) | n/a | yes |
| Q105 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 180 | 0.001 | yes (datasheet) | n/a | yes |
| Q108 | C534374 | Infineon_PG-TDSON-8_BSC070N10LS5_Gap1. | 180 | 0.154 | yes (datasheet) | n/a | yes |
| Q109 | C534374 | Infineon_PG-TDSON-8_BSC070N10LS5_Gap1. | 0 | 0.154 | yes (datasheet) | n/a | yes |
| Q110 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q111 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 180 | 0.001 | yes (datasheet) | n/a | yes |
| Q112 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q113 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q114 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 90 | 0.001 | yes (datasheet) | n/a | yes |
| Q115 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q116 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 180 | 0.001 | yes (datasheet) | n/a | yes |
| Q117 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 90 | 0.001 | yes (datasheet) | n/a | yes |
| Q201 | C534374 | Infineon_PG-TDSON-8_BSC070N10LS5_Gap1. | 0 | 0.154 | yes (datasheet) | n/a | yes |
| Q305 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q306 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q307 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 90 | 0.001 | yes (datasheet) | n/a | yes |
| Q308 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q325 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q326 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q327 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 90 | 0.001 | yes (datasheet) | n/a | yes |
| Q328 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q403 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q404 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q405 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 90 | 0.001 | yes (datasheet) | n/a | yes |
| Q408 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q433 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q434 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 0 | 0.001 | yes (datasheet) | n/a | yes |
| Q435 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 90 | 0.001 | yes (datasheet) | n/a | yes |
| Q438 | C179626 | DFN-5_L6.1-W5.1-P1.27-BL | 270 | 0.001 | yes (datasheet) | n/a | yes |
| Q1001 | C2760081 | TDSON-8_L5.1-W5.9-LS6.2-P1.20-BL-EP | 90 | 0.002 | yes (datasheet) | n/a | yes |
| Q1701 | C551589 | TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR | 270 | 0.001 | yes (datasheet) | n/a | yes |
| R102 | C844900 | R_Shunt_Vishay_WSL2512_0R005-0R0069 | 270 | 0.421 | n/a | n/a | yes (non-polar; centring 0.42) |
| R317 | C844913 | R_Shunt_Vishay_WSL2512_0R005-0R0069 | 90 | 0.421 | n/a | n/a | yes (non-polar; centring 0.42) |
| R337 | C844913 | R_Shunt_Vishay_WSL2512_0R005-0R0069 | 90 | 0.421 | n/a | n/a | yes (non-polar; centring 0.42) |
| R423 | C844913 | R_Shunt_Vishay_WSL2512_0R005-0R0069 | 90 | 0.421 | n/a | n/a | yes (non-polar; centring 0.42) |
| R453 | C844913 | R_Shunt_Vishay_WSL2512_0R005-0R0069 | 90 | 0.421 | n/a | n/a | yes (non-polar; centring 0.42) |
| R501 | C4175647 | R_Shunt_Bourns_CSS2H-2512_Kelvin | 0 | 0.101 | n/a | n/a | yes |
| U101 | C19272232 | TQFN-36_L6.0-W5.0-P0.50-BL-EP-1 | 180 | 0.001 | yes (datasheet) | n/a | yes |
| U102 | C2862588 | SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR | 180 | 0.001 | yes (datasheet) | n/a | yes |
| U104 | C2862588 | SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR | 180 | 0.001 | yes (datasheet) | n/a | yes |
| U105 | C3215600 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3 | 90 | 0.022 | yes (datasheet) | n/a | yes |
| U106 | C201698 | VSSOP-8_3x3mm_P0.65mm | 90 | 0.019 | yes (datasheet) | n/a | yes |
| U302 | C2941042 | SOT-23-6 | 0 | 0.011 | yes (datasheet) | n/a | yes |
| U303 | C2941042 | SOT-23-6 | 0 | 0.011 | yes (datasheet) | n/a | yes |
| U304 | C3215600 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3 | 180 | 0.022 | yes (datasheet) | n/a | yes |
| U322 | C2941042 | SOT-23-6 | 0 | 0.011 | yes (datasheet) | n/a | yes |
| U323 | C2941042 | SOT-23-6 | 0 | 0.011 | yes (datasheet) | n/a | yes |
| U324 | C3215600 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3 | 180 | 0.022 | yes (datasheet) | n/a | yes |
| U405 | C2941042 | SOT-23-6 | 90 | 0.011 | yes (datasheet) | n/a | yes |
| U406 | C2941042 | SOT-23-6 | 90 | 0.011 | yes (datasheet) | n/a | yes |
| U407 | C3215600 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3 | 180 | 0.022 | yes (datasheet) | n/a | yes |
| U435 | C2941042 | SOT-23-6 | 0 | 0.011 | yes (datasheet) | n/a | yes |
| U436 | C2941042 | SOT-23-6 | 0 | 0.011 | yes (datasheet) | n/a | yes |
| U437 | C3215600 | TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3 | 180 | 0.022 | yes (datasheet) | n/a | yes |
| U465 | C37593 | TSSOP-10_3x3mm_P0.5mm | 270 | 0.039 | yes (datasheet) | n/a | yes |
| U501 | C2864837 | TSSOP-10_3x3mm_P0.5mm | 90 | 0.200 | yes (datasheet) | n/a | yes |
| U502 | C3687526 | VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm | 180 | 0.086 | yes (datasheet) | n/a | yes |
| U1001 | C22428366 | VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR | 270 | 0.001 | yes (datasheet) | n/a | yes |
| U1002 | C2941042 | SOT-23-6 | 0 | 0.011 | yes (datasheet) | n/a | yes |
| U1201 | C22394341 | Infineon_PG-TSDSO-14_EP2.65x4mm_Therma | 270 | 0.050 | yes (datasheet) | n/a | yes |
| U1401 | C55266 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | 180 | 0.001 | yes (datasheet) | n/a | yes |

Not in the table:
- Chip R/C (sample-checked, rotation 0 horizontal).
- R101 (no EasyEDA data).
- THT parts placed by JLC, which are covered by ROT_ADD/POS_ADD confirmation and the HARNESS.md map.

Sources:
- JLC PCB capabilities: https://jlcpcb.com/capabilities/pcb-capabilities (fetched 20 Dec 2026).
- JLC POFV: https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv
- JLC copper weight: https://jlcpcb.com/help/article/jlcpcb-copper-weight
- TI TCA9517A datasheet p.23 (DGK0008A land pattern), `refs/datasheets/tca9517a.pdf`.
