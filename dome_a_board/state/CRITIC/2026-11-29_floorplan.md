# Critic report: floorplan 174 x 66.5 mm (version regenerated 29 Nov 23:58, after CAD_SYNC exchange 18)

Reviewed: `state/floorplan.md`, `out/floorplan.svg`, `scripts/floorplan.py` (BTN region, spares in bay L, H2 at (170.5, 24), low zones).
Sources used: `state/datasheets/*.md`, `state/intent/B*.yaml`, `state/calcs/trace_widths.md`, `state/calcs/thermal.md`, `state/DECISIONS.md` D-014 / D-017 / D-018, `state/CAD_SYNC.md` exchanges 14 to 18, mega prompt sections 1.4, 16, 19. Two drawings were looked at as rendered pages: `refs/datasheets/molex_sd-43045_microfit_ra_header.pdf` p.1 and `refs/datasheets/molex_sd-5569-002_minifit_ra_header.pdf` p.1.
Nothing was edited except this file. [calc] = my arithmetic. [allowance] = my assumption, not a datasheet value.

Verdict: the script's `CHECK: PASS` does not hold. 3 CRITICAL, 7 HIGH, 14 MEDIUM, 4 LOW. The floorplan should not go to Gate 1 as drawn.

## 1. Check table

| # | Check | Verdict |
|---|---|---|
| 1a | Connector widths along the edge against the drawings | PASS (5.4 / 13.8 / 9.6 / 24.65 / 9.65 / 6.65 mm all match) |
| 1b | Connector depth (body, pegs, pin rows) | **FAIL** for all four Mini-Fit headers: pin rows reach 19.4 mm behind the face, script uses 12.8 (H1). Micro-Fit 12.3 is right |
| 1c | Neighbouring through-hole patterns | PASS between headers (nearest holes 7.5 mm apart); **FAIL** against rests, regions and screw H2 (H1) |
| 1d | Gaps between headers (1.5 to 3.2 mm), latch and fingers | PASS on the drawings (latches are on top); finger room tight, not provable on paper (L1) |
| 1e | Maker's maximum set-back | **FAIL** Pi harness: 7.0 mm against 5.56 mm maximum (C2). Starlink, spares PASS (0.5 mm). Mini-Fit: no maker rule exists, cannot be judged |
| 1f | Mated height against 15.5 mm | PASS (Mini-Fit about 11.6, Micro-Fit 10.81 / 11.0, GH top entry 7.3) |
| 1g | Wire room in the direction the wire leaves | **FAIL** Starlink (H4); NOT CHECKABLE for the bays and over the Pi (no depth figure, no envelope export) |
| 2 | Region areas against contents | **FAIL**: 9 of 15 regions too small, total need about 2 times the stated 4420 mm2 (C3) |
| 3a | Parts taller than 9.0 mm against the pedestal zone | **FAIL**: C1234, C1235 (12.0 mm) are inside it (C1) |
| 3b | Fuse against 15.5 mm | PASS on the bound (8.4 to 15.0 mm), 0.5 mm margin, seated height still unmeasured (M3) |
| 3c | 12 mm input capacitors 20 mm from the charger | Not forbidden by the datasheet, but the floorplan's reason ("bulk only") is wrong and the link is a 3 mm neck (H7) |
| 3d | Under the board against 3.5 mm | PASS: Mini-Fit tails 2.76 mm max, Micro-Fit 1.6 mm, fuse holder 1.2 mm below a 1.6 mm board [calc] |
| 4 | Current paths and corridors | **FAIL**: hub boxed in, 2 mm gaps, top band 6 mm and closed at H7, three paths cross other blocks (H2, H3) |
| 5a | Switch nodes next to crystal / ADC / sense | **FAIL** at floorplan level: MCU region 2 mm from the boost (H5) |
| 5b | 52 V next to low-voltage nets | **FAIL**: dock R's PORT+ pin lies inside the PV region; PV and bank bus cross in a 2 mm gap (H1, H2) |
| 5c | Humidity sensor and heat | **FAIL**: not on a board edge, 2 mm above port 2, in the path of the bus pour (H5) |
| 5d | Coin cell and service connector access | **FAIL**: holder does not fit MCU2; USB-C part differs from the netlist (C3, M1) |
| 6a | Screws and rests against connectors | **FAIL**: four rests on Mini-Fit pin fields, H2 0.15 mm from a pad, H7 closes the bus band (H1, H2) |
| 6b | Board support under the pedestal | No rest under the hot zone's centre (M5) |
| 6c | 6 mm underside strips at the short ends | PASS (no through-hole part inside Xb 0..6 or 168..174; Dock L pins at Xb 165.7) |
| 7 | Section 19 rules | 19.1: 2 met, 5 not met, 1 process item. 19.2 to 19.4 cannot be judged yet; two will fail with these regions (section 4) |

## 2. CRITICAL

### C1. Two 12.0 mm capacitors are inside the 9.0 mm pedestal zone
- Evidence: `state/intent/B12_starlink.yaml` C1234, C1235 = 100SXV15M "8 x 11.9 mm", role COUT bulk of the boost. `state/datasheets/bulk_caps.md` A1 (SXV sheet p.1, p.2): case E12, height 12.0 mm max. Floorplan: SL region Xb 92..118, Yb 20..46; pedestal zone Xb 46..118, Yb 20..49 at 9.0 mm. Interference 3.0 mm [calc].
- The floorplan's tall-part list names only the charger's input capacitors, the fuse and the connectors. `TALL = []` in `scripts/floorplan.py` is never filled or checked.
- Smallest fix: give the two capacitors their own region outside the zone, next to the Starlink header and the boost output, for example Xb 100..118, Yb 49..59 (two 8.3 x 8.3 bases side by side need about 18 x 10), or end the pedestal at Xb 108 and keep Xb 108..118 at full height; or change them to the 8.0 mm F8 case (100SXV15MX has 6 in stock, 80SXV27MX 297: `bulk_caps.md`), which is a part change for DECISIONS. Add a tall-part table to the script and fail on any part taller than the zone it sits in.

### C2. Pi harness header is set back further than Molex allows; the plug would hit the board
- Evidence: `molex_sd-43045_microfit_ra_header.pdf` p.1, note 7 and LOCATION DETAIL (rendered): "header must be placed within 10.16 max from edge of PCB"; the 10.16 mm dimension runs from the board edge to the **peg centre line**. Side view, same page: peg centre is 4.60 mm behind the mating face. Maximum face set-back = 10.16 - 4.60 = **5.56 mm** [calc]. Floorplan: 7.0 mm (peg at 11.6 mm).
- `state/datasheets/connectors.md` slot 6 and section 13 say a 7.75 mm set-back is "inside the 10.16 mm placement rule". That reads the rule as face-to-edge and is wrong; the file needs correcting (not my file to edit).
- Consequence: with 5.0 mm set-back the plug and its free wire (7.65 + 19.1 mm, `connectors.md` slot 6) reach 21.75 mm past the edge [calc]. Whether that room exists over the Pi's 40-pin header is not known (exchange 18: distance of the 40-pin row from the edge still asked).
- Smallest fix: `("Pi harness", 60.5, 85.2, 5.0, 12.3, ...)`; body then ends at Yb 17.3. Ask CAD for 22 mm past the edge at Xb 60..86 at board-top level and up.

### C3. Region areas: the "need" figures are about half of what the netlist contains; the area rule of 19.1 was not applied
Section 19.1 asks for courtyard sums x 1.5. The script's needs are hand-typed numbers; the only test is `need <= area`, which they were chosen to pass. My estimate: body sizes from the datasheet files (bodies only, no courtyard margin, so low), plus [allowance] 4 mm2 per 0603/0805-class passive, 2.5 mm2 per 0402, 3 mm2 per test point. Accuracy about +/-25 %.

| Region | Area | Script need | Big parts (source) | My raw sum | x 1.5 | Verdict |
|---|---|---|---|---|---|---|
| CHG + CHGI | 812 + 280 | 760 + 140 | 7 x 100SXV15M base 8.3 x 8.3 = 482; 4 x 35SVPF39M base 8.3 x 8.3 = 276 (`bulk_caps.md`); L101 13.5 x 12.5 = 169 (`srp1265a.md` p.1); 4 FETs 5.35 x 6.10 = 131 (`bsc070n10ls5.md` p.10); 2 x TO-277 6.65 x 4.75 = 63 (`fsv12100v.md` p.4); 5 x 1210, 4 x 1206, 2 x 2512, IC 5 x 6 (`bq25756.md` p.79); 40 R, 21 small C, 11 TP | about 1570 | about 2350 | **2.2 times too small**. The seven input polymers alone (482) exceed CHGI (280): at most two fit in 20 x 14 mm |
| SL | 676 | 600 | L1201 169; 12 x 1210 = 96; C1213 69; C1234/5 138; 2 FETs 60 (`ntmfs5c670nl.md` p.6); R1212 2512; TVS D1204 (TBD, SMC class 50); about 37 passives | about 780 | about 1170 | **1.7 times too small** |
| SLSW | 306 | 300 | LM74910 4 x 4; 2 x SO-8L 6.25 x 5.0 (`sqja36ep.md` p.7); 2512 | about 160 | about 235 | fits |
| PI5V | 396 | 320 | L1001 land pattern 13.6 x 11 = 150 (`mwsa1004s-3r3mt.md` p.2); 4 x 1210; 5 x 1206; Q1001; U1001 to U1003, U1101; 2 links; 25 R, 9 C | about 480 | about 720 | **1.8 times too small** |
| HUB | 520 | 400 | fuse holder 19.8 x 6.8 = 135 (`fuses_lowprofile.md` K42); 3 x SO-8L 93; TDSON 33; SMDJ16A 8.13 x 6.22 = 50 (`tvs_bat_smdj16a.md` p.2); shunt 6.35 x 3.05; 3 ICs; 6 small semis; 18 R, 10 C, 8 TP | about 560 | about 840 | **1.6 times too small**. The 19.8 mm holder also fills the 20 mm width |
| P1 / P2 | 304 / 288 | 270 | 2 FETs, SMDJ15CA, 2512 shunt, 4 small ICs, half of U461 to U464, 16 R, 12 C, 4 TP | about 310 each | about 470 each | **1.5 to 1.6 times too small** |
| PV | 272 | 190 | TVS 50 (+ 2 x 8 x 8 mm copper the 5 kW rating assumes, `5.0smdj54ca.md` note 2), FET 33, fuse (size not read), zener, 2 R | 130 to 205 | 190 to 310 | borderline (M9) |
| AON | 140 | 130 | LM5163 4.9 x 6.0; L701 6.3 x 6.3; 5 x 1210; SMB TVS; 2 diodes; 9 R, 3 C | about 200 | about 300 | **2 times too small** |
| SP | 288 | 280 | 2 x HTSSOP-20 6.5 x 6.4 (`tps1663.md` p.40); VSSOP; 2 Schottky TBD; 11 R, 11 C | about 220 | about 325 | slightly small |
| MCU | 572 | 400 | QFN-80 land 10.6 x 10.6 (`rp2350b.md`); flash; crystal; RTC; 43 passives; 9 TP | about 310 | about 465 | fits |
| MCU2 | 306 (18 x 17) | 300 | coin holder body **24.10 x 15.70 mm**, pads about 29.6 mm end to end (`connectors.md` slot 9: centres 25.7 apart, pads 4.3 and 3.5 long) [calc]; six GH headers, 47 mm of width in total (B = A + 4.5, `jst_gh.txt` table); USB-C 8.94 x 7.35; 2 buttons; 7 small ICs; C1403 150 uF (TBD); about 30 passives | about 900 | about 1380 | **4.5 times too small. The coin holder does not fit in either direction** and needs about 20 mm clear to slide the cell out (`connectors.md` section 13) |
| BTN | 56 (7 x 8) | 30 | J1701 BM06B-GHS-TBT is 10.75 mm wide [calc from the GH table] x 4.05; 3 ESD diodes, FET, 5 R, 1 C (`B17_ui.yaml`) | about 87 | about 130 | **header is longer than either side of the region** |
| SHT | 64 | 30 | 1.5 x 1.5 mm sensor + 1 C + slots | | | fits |
| **Total** | 5280 | 4420 | | about 6100 | **about 9100** | board 11571 less connectors (about 1500 with the real pin fields), screws (about 230) and low zones (140) leaves about 9700 |

- So the board is about 94 % full by the project's own rule, not "84 % of 5280"; "area is no longer tight" (CAD_SYNC exchange 16) is not true. Reference boards: BQ25756 EVM 112 x 84 mm (`bq25756evm.md` section 1), LM5123 EVM at least 94.2 x 78.7 mm (`lm5123evm.md` 7.2), TPS56837 example 76 x 76 mm (`tps56837.md` section 9).
- Smallest fix: compute each need in the script from a part list (body + courtyard) x 1.5 and resize. Indicative sizes: charger with its input capacitors as ONE region of about 2400 mm2 (for example 56 x 43), boost about 1200 (30 x 40), Pi 5 V about 720 (24 x 30), hub about 850 (26 x 33), each port about 470 (20 x 24), AON about 300 (15 x 20), MCU2 about 1400 or move the coin holder (needs 30 x 16 plus 20 mm slide room) and the headers out into their own strips, BTN at least 13 x 10 (for example Xb 1..8 is too narrow for the ESD parts as well: use Xb 8..22, Yb 57..66 beside H3, clear of its keep-out to Xb 6.75).

## 3. HIGH

### H1. Mini-Fit footprints are 6.6 mm deeper than the script's boxes; four rests, three regions and screw H2 land on the pin fields
- Evidence: `molex_sd-5569-002_minifit_ra_header.pdf` p.1 side view (rendered): mating face to peg 6.6 mm; peg to first pin row 7.30 +/-0.38; first to second row 5.50 +/-0.38. Pin rows are 13.9 and 19.4 mm behind the face; the body is 12.8 mm. With 3.5 mm set-back: peg at Yb 10.1, rows at **Yb 17.4 and 22.9** [calc], pads to about Yb 24.4 ([allowance] 1.5 mm pad radius on the 1.80 mm hole). The script uses 12.8 mm ("Body to Yb 16.3") and so cannot see this.
- Clashes [calc]:
  - Regions PV, HUB and SP start at Yb 20: they overlap the back pin row of the PV / dock R, battery and dock L headers by about 4.4 mm. Dock R's PORT+ pin (circuit 2, back row, Xb 11.2, Yb 22.9) is inside the 52 V PV region; dock L's (165.7, 22.9) is inside SP.
  - Rests (11, 20), (23, 20), (37, 20), (166, 20), drawn 2 mm radius: each sits between the two pin rows of a header, 2.6 to 3.3 mm from the hole centres. They bear on solder joints and tails (tails protrude up to 2.76 mm).
  - H2 (170.5, 24), keep-out to Xb 167.25: dock L's back-row pad edge is at about Xb 167.2. 0.05 to 0.15 mm apart.
- Smallest fix: Mini-Fit depth 19.4 + 1.5 = 20.9 in `CONN` (footprint to Yb 24.4); start PV, HUB, SP at Yb 25. Rests to Yb 6.0 under the header nose (clear strip between face Yb 3.5 and peg hole edge Yb 8.6), i.e. (11.2, 6), (22.9, 6), (36.8, 6), (165.7, 6), or behind the back row at Yb 28. H2 to (170.5, 30). Add a rest-against-footprint check to the script.

### H2. High-current paths have no corridor: the hub is boxed in, the gaps are 2 mm, the top band is 6 mm and closed at H7
Widths needed, 1 oz outer, `state/calcs/trace_widths.md`: 15 A 8.3 mm; port 12 A 6.1 mm; charger out 3.5 mm; PV 3.1 mm; Starlink input 3.2 mm; 7 A 2.9 mm. Inner layers cannot carry these (7 A needs 17 mm).
- HUB (26..46, 20..46) has PV / P1 on its right across a 2 mm gap (Xb 24..26), CHGI directly on top (Yb 46), CHG on its left (Xb 46) and the battery header below. The only free exits are the 2 mm gaps at Xb 24..26 and Xb 44..46. VLOAD (Pi 2.7 A + Starlink 7.5 A + spares 6.8 A) and BAT_BANK to port 2 (7 A, 12 A trip) must both leave through or over another block.
- "Top 18 mm (Yb 48 to 66.5) left mostly free": not so. CHGI reaches Yb 60, AON 59, SLSW 59. Free band at Xb 24..92 is Yb 60..66.5, 6.0 mm after the 0.5 mm edge rule; two buses need 6.1 + about 5 mm plus a gap. H7 (87, 63) has its keep-out at Yb 59.75..66.25 and SLSW ends at Yb 59: **the band is closed at Xb 83.75..90.25**.
- PV_POS has to go from the PV block (top at Yb 37) to CHGI (bottom at Yb 46) through the gap at Xb 24..26, exactly where BAT_BANK crosses from HUB to P1: 52 V and the bank bus cross in a 2 mm slot, one of them on the bottom layer.
- P1 to the dock R header ("25 mm away"): the path crosses the PV block, or runs in the strip Xb 0..8, which the new BTN region (1..8, 22..30) now closes.
- P2 to the dock L header ("20 mm away"): the path crosses SP, or runs in Xb 166..174, where H2's keep-out leaves 1.25 mm.
- Port 2 and both spares are fed over 110 mm. [calc, copper 1.72e-8 ohm m, 35 um, 20 C]: bank bus 6.1 mm wide = 8.9 mohm, 62 mV and 0.43 W at 7 A; spare bus 2.9 mm wide = 18.6 mohm, 127 mV and 0.86 W at 6.8 A; about 30 % more hot. Not yet in `trace_widths.md`.
- Smallest fix: (a) CHGI, AON and SLSW tops at Yb 52 or lower so a 14 mm band (Yb 52..66) runs from Xb 24 to 148; H7 to (87, 49.5) or to the top-edge low zone at about (49, 63) with a second at (125, 63) if CAD accepts; (b) each port block directly behind its header (P1 at Yb 25..45 over dock R, PV block over the PV header; P2 over dock L, SP over the spare headers, side by side in Xb, not stacked in Yb); (c) widen Xb 24..26 and 44..46 to at least 8 mm or route those nets through the band; (d) add both 110 mm buses to `trace_widths.md` with drop and loss.

### H3. Power does not flow one way (19.1, 1.4): it doubles back over the charger
PV header (Xb 16..30) to PV block (8..24), to CHGI (24..44), to CHG (46..74), **back** to HUB (26..46), then forward again past the same charger to the Pi buck (74..92), boost and the left end. The load bus and the port-2 bank bus both pass the charger's switch nodes or squeeze round it (H2).
- Smallest fix: order along Xb as PV block, charger with its input capacitors, hub, loads; battery header under the hub (about Xb 62..72 if the charger grows to Xb 24..60; battery leads "reach anywhere on the lower edge", exchange 16). Port 1 then needs its bank bus run back past the charger in the top band (about 50 mm at 7 A): state that as the one accepted exception, or move the dock R header next to the hub and lengthen that harness. This is a trade for Adi; either beats the present double pass.

### H4. Starlink wire: less free wire than the maker's minimum, and the exit sits in front of the Pi harness plug
- Evidence: `connectors.md` slot 4: 7.65 mm of receptacle in front of the header face, free wire T 12.7 mm min (UF3-PS p.21). Face at Yb 0.5: plug rear at Yb -7.15, free wire to Yb -19.85 [calc]. CAD_SYNC exchange 16 / 17: Starlink leads leave at Xb 87, 12 mm below the edge. From the plug rear (centre Xb 92.35) to the exit is about 7.2 mm of wire [calc], against 12.7.
- The exit at Xb 87 is in the 2.3 mm gap between the Pi harness (to 85.2) and Starlink (from 87.5) headers: the Pi harness wires (T 19.1 mm) fan out over it. The Starlink plug is also 1.3 mm from the Pi socket block (5.9 mm tall from 5.4 mm past the edge): the wires must turn at once along a wall.
- Smallest fix: ask CAD to move the exit to at least 20 mm below the edge and to Xb 92 (under the Starlink header), or give the wire a dressed loop with a stated radius; confirm with a real crimped lead.

### H5. Zoning rules of 19.1 not met: hot blocks contiguous, MCU 2 mm from the boost, humidity sensor not on an edge
- Charger (46..74), Pi buck (74..92) and boost (92..118) share edges with no gap: one 72 mm strip carrying 10 to 14 W (`calcs/thermal.md` section 2). "Spread apart" is not met; the pedestal makes it tolerable only if the thermal calc is redone for touching blocks.
- MCU region now starts at Xb 120; SL ends at 118. The crystal, RTC, ADC reference and ADC inputs are 2 mm from a 66 W boost stage. Fix: keep Xb 118..128 for the MCU's connectors or the spare switches only, and write into the floorplan that Y801, U901, the references and pins 52 to 59 of U801 (`rp2350b.md` concern 12) sit at Xb 136 or beyond.
- SHT region (152..160, 54..62) is 4.5 mm from the top edge and 14 mm from the left end, 2 mm above port 2 (FETs, shunt, TVS) and at the far end of both 110 mm buses (1.3 W of copper loss arriving there, H2). `sht40.md` concern 1: 1 C of error is 5 %RH at 90 %RH. Rule 19.1 asks for a board edge behind slots; the vent is at the Xb 174 end (exchange 16). Fix: Xb 166..173, Yb 44..56 on the left edge (clear of H4's keep-out from Yb 59.75 and of H2 after H1's move), no bus copper within 10 mm, port 2 below Yb 40.
- INA228 and its shunt (a "quiet block" in 19.1) are in the hub, sharing an edge with the charger. It cannot move away from the bus; say so and put the shunt at the hub's far side from the charger's switch nodes.

### H6. Harness rule (19.1): three leads still cross the board or other blocks; four are unplaced
- AudioMoth (J1401) is in MCU2 (126..144); its M8 lead arrives at the Xb 174 end: 30 to 48 mm over SP / P2 or along the plugs of bay L.
- Battery NTC header J101 belongs to the charger's TS pin (`B01_charger.yaml`) but is listed in MCU2 ("NTC x3"), 60 to 100 mm from the charger at Xb 46..74, across the Pi buck and the boost. Put it beside the battery header.
- The two wing NTC inputs (D-018 point 3) have no circuit and no region; the dock leads end 110 mm apart.
- Env sensor (J1601): its lead's entry point is not stated for the D19 enclosure. Cannot be judged.
- All of MCU2's headers sit in the band Xb 98.5..145 where nothing may leave the lower edge; they are top entry (7.3 mm mated, fine) but every lead must then travel over the board to an end. Say in the floorplan which way each goes.

### H7. Charger input: the 12 mm capacitors are not "bulk only", and CHGI joins CHG through a 3 mm neck
- Datasheet guidance (`bq25756.md` section 9, p.71, p.72): input ceramics close to the FETs; the example and the EVM (`bq25756evm.md` Figure 3-2) put the polymers outboard but on the same input copper shape, with RAC_SNS on the DC side. No distance is given, so 20 mm is not forbidden.
- But the block needs at least 80 uF effective on the input (`bq25756.md` concern 10). At the FETs the netlist has 4 x 4.7 uF 100 V 1210 = about 6.8 uF at 52 V (`bulk_caps.md` A2: about 1.7 uF each). The four converter-side polymers C104 to C107 therefore carry most of the buck's input ripple current, through 20 mm of copper.
- CHGI (24..44, 46..60) and CHG (46..74, 20..49) only face each other over Yb 46..49, across a 2 mm gap: a **3 mm neck** for 7.3 A DC (3.1 mm needed) plus the ripple, entering the charger at one corner. AON sits against the rest of that edge.
- R101's Kelvin pair then runs 20 to 40 mm to the IC (rule 9: "away from switching nodes"), and rule 19.2 (copy of the EVM arrangement, hot loop within 1.2 x) cannot be met with the input bank in a separate region.
- Smallest fix: one charger region with the polymers inside it, on the input side, outside the pedestal: for example pedestal over Yb 20..49 and the polymers in a strip of the same region at Yb 49..60, directly above the buck FETs (7 x 8.3 = 58 mm of strip). Move AON elsewhere.

## 4. Section 19, rule by rule

| Rule | Verdict |
|---|---|
| 19.1 floorplan and drawing to scale, every block a region with a reason | PARTLY: drawing is to scale (7 px per mm). No region for the wing NTC inputs, the fall-back landing pads of 16.4 (external charger, external boost), the links and jumpers, or the test points of 16.3. "Contents" are listed, reasons mostly not |
| 19.1 connectors first, from the enclosure | PARTLY: power headers follow the bays. AudioMoth, NTC and env headers do not (H6). No envelope export exists (exchange 17), so nothing can be checked against a file |
| 19.1 power flows one way, no path doubles back | NOT MET (H3) |
| 19.1 hot blocks spread, toward the heat path, away from SHT40 / crystal / MCU | NOT MET (H5); "toward the heat path" is met (under the pedestal) |
| 19.1 quiet blocks grouped, SHT40 at an edge behind slots | NOT MET (H5) |
| 19.1 harness rule | NOT MET (H6, H4); whether a harness crosses the Pi's SoC cannot be judged (SoC position not given) |
| 19.1 area budget from courtyard sums x 1.5 | NOT MET (C3) |
| 19.1 Gate 1 includes the floorplan | process: not reached |
| 19.2 EVM copies, decoupling, Kelvin, grid, placement plan | CANNOT BE JUDGED YET; the split charger region already rules out the EVM copy (H7) |
| 19.3 metrics | CANNOT BE JUDGED YET; "every part inside its block region" will fail with these regions (C3); "connector keep-outs for plug bodies and fingers" has no data in the script |
| 19.4 routing after placement | not applicable yet |
| 19.5 layer-count file | exists (`calcs/layer_count.md`), not reviewed here; H2 shows the plan leans on the bottom layer for buses, which the file should now account for |
| 1.4 list every part over 5 mm with its position | NOT MET (M4) |

## 5. MEDIUM

- M1. Service USB-C: floorplan says "vertical"; the netlist's J1801 is the right-angle HRO TYPE-C-31-M-12, which must sit on a board edge (`connectors.md` 8.1) and would face the band where no plug may leave. The vertical part is a different maker and its pin table was not read (8.2). Decide and record; a part change is not to be made in a floorplan caption (hard rule 8).
- M2. Plugs over the Pi: battery A (Xb 32..41.6) and Starlink (87.5..97.2) overlap the 40-pin header strip (Xb 39..90) where the harness's Pi-end plug stands; its height and the row's distance from the edge are not known (exchange 18). Cannot be fixed on paper: needs CAD's number for the Pi-end plug height and position.
- M3. Fuse: 0.5 mm of margin at the upper bound and "15.5 mm" has no tolerance; the 19.8 mm holder in a 20 mm hub leaves no finger or puller room at its ends. Measure the seated height; give the holder 5 mm clear at one end.
- M4. Tall-part list is incomplete against rule 1.4 (over 5 mm): L101 and L1201 6.5 mm, C127 / C128 / C137 / C138 and C1213 7.0 mm, fuse holder 7.4 mm, GH top entry 7.3 mm mated, vertical USB-C 6.8 mm, coin holder 5.3 mm, plus C1 above. The 2.54 mm jumper headers JP601 and JP1001 (with a shunt fitted) have no datasheet height; JP1001 is under the pedestal.
- M5. No rest under the middle of the pedestal zone, where gap pads press on FETs and inductors; nearest supports are the rests at Yb 16..22 and H7 at Yb 63. Add rests at about (60, 36), (83, 32), (105, 34) with a 4 mm bare circle on the bottom.
- M6. Script defects: docstring says top edge 45.5; the output says it was generated by `floorplan_candidate.py`; needs are constants; `TALL` unused; rests are drawn but never checked; the plug-room test merges "bay R" and "over the Pi" into one stretch, so it cannot flag a plug over the 40-pin strip; "connectors and their set-back strips 1330 mm2" uses the wrong Mini-Fit depth; no test that a region clears a connector's pin field or that a corridor of a stated width exists.
- M7. Lead support: the lower-left corner now has three headers (Xb 146..168.4) and its nearest screws are H6 (122, 3.5) and H2 (170.5, 24); mating force is in the board plane, so the screws take it. State the force (not in `connectors.md`) and check H2 alone is enough.
- M8. Long analogue runs: PORT1_VSENSE / ISENSE from Xb 8..24 to the MCU at 120..146 pass the charger, buck and boost; the charger's TS line likewise if J101 stays in MCU2. Reserve an inner-layer lane under solid ground and say where.
- M9. PV block: the TVS's 5 kW rating assumes 8 x 8 mm copper on each terminal (`5.0smdj54ca.md` note 2); with that the region is at about 115 % by the x 1.5 rule. F201's dimensions page was never read.
- M10. Creepage for the 52 V nets is "to be set in the rules" while the layout puts PV between the dock R header, port 1 and the button header (an outside, ESD-exposed lead at Xb 1..8). Set the number (16.2) before the regions are fixed.
- M11. Coin cell: wherever the holder goes it needs about 20 mm of clear slide-out path on its open side (`connectors.md` section 13); at Yb 3..20 the side toward the lower edge faces the Pi's USB plugs. State the orientation.
- M12. CHGI's 12 mm capacitors end at Xb 44, exactly where the lid-boss low zone (1.4 mm max) begins: 0 mm margin, in X only; say so to CAD.
- M13. Rest (73, 22) is 0.2 mm from the Pi header's back-row pads at 7.0 mm set-back [calc: rows at 4.60 + 4.32 and + 3.00 behind the face, `molex_sd-43045` p.1]. C2's fix gives 2.2 mm.
- M14. "Underside bare within 6 mm of each short end" (exchange 14): not stated whether copper is allowed. It decides whether any bus can be doubled on the bottom at the ends.

## 6. LOW

- L1. Header-to-header gaps 1.5 to 3.2 mm: hole patterns are clear and the latches are on top, but three plugs side by side in bay L and the Starlink plug beside a 5.9 mm wall leave little finger room. Try with real parts.
- L2. Pi harness +5 V pins (circuits 8, 9) are at the low-Xb end of the header (about Xb 64..67 [calc: hole span 18.0 centred on the header]), in front of the charger, not the Pi buck (74..92): 10 to 12 mm of sideways 5 A copper under the header. Mirror the pin plan or shift the buck.
- L3. H6 keep-out to MCU2: 0.75 mm; H5 keep-out to the Pi header: 1.25 mm; SLSW to H7: 0.75 mm. Legal, no margin for a screw head or washer larger than 6.5 mm (no datasheet for the screw).
- L4. `trace_widths.md` is IPC-2221, not IPC-2152 as the requirement asks (its own open item).

## 7. What I could not check

- Room past the lower edge in bay R, bay L and over the Pi (depth, floor height): no figure in D-018 or CAD_SYNC, and `refs/pcb_envelope/` is the superseded box. Needed: Mini-Fit 19.9 mm past the edge at 3.5 mm set-back, Micro-Fit 2/4 circuit 19.85 mm, Pi harness 21.75 mm at 5.0 mm set-back [calc from `connectors.md` section 13].
- Whether a mated Mini-Fit receptacle clears the board when the header is set back 3.5 mm: Molex gives no rule (drawing p.1 has none) and `connectors.md` has no receptacle widths or lower-face height.
- Wire bend radius: makers give only the free length T.
- Dock pin positions on the side walls and the dock leads' route (D19 gives 23 to 61 mm below the edge only).
- Screw head and washer size; lid pedestal tolerance; the meaning of "15.5 mm" (to the lid or usable).
- Insertion and withdrawal forces (not in `connectors.md`).
- Parts still TBD in the netlist: port FETs, D1204, D1201, D1301 / D1302, C1403, buttons, coin holder choice, JP parts, F201 size; sizes above use the class named in the netlist.
- Thermal effect of three touching hot blocks; ripple current in C104 to C107 (not computed here).
- The SVG was checked through its generator and its text, not by eye against a print.
