FIT to order the PCB/PCBA once M3 is fixed (a text edit), with 0 BLOCKER and 3 MAJOR. M1 and M2 are purchases or decisions that must be made with the order, not after it.

# Final pre-order check, Dome A core board order pack (19 Dec 2026)

Scope: the four checks named in the brief. Only BLOCKER and MAJOR findings are listed. Items already accepted in DECISIONS (D-102 e necks, D-104 PV-001 / BAT-001), surge margins and silk warnings are left out.

Note on file state: another session rewrote `out/HARNESS.md`, `out/ORDER_NOTES.md` and `~/dome/dome_cad/v2/refine/BOM_FLAT.md` at 19:55 while this check ran (D-106; also uncommitted MPN edits in `16_pi_supply.kicad_sch` and `dome-a-core.kicad_pcb`). This report judges the 19:55 versions. The PCB change is the J1001 MPN property only. It is hidden on F.Fab (`dome-a-core.kicad_pcb` line 19476-19479), so the gerbers from 11:38 are still current.

DRC and ERC were not re-run, as the brief asked. The only kicad-cli call was `sch export netlist --format kicadxml`, used for the parts comparison.

## Findings

### M1 (MAJOR): No crimp tool and no cable-shop order is on any buy list, so the power and Pi harnesses cannot be built from what will be bought.
- Evidence: BOM_FLAT D6 / D7 (lines 50-51) say "Crimp with Molex 63819-0900, or have the cable shop that makes the Pi harness (D13) crimp them". D13 (line 57) says "this is the harness to have made by a cable shop". Section 5 Tools (lines 122-132) has no crimper. No section has a cable-assembly line. `state/datasheets/connectors.md` lines 547-549 give the tools: HCS 45750 terminals need Molex 63819-0900, and Micro-Fit 43030 needs 63819-0000. The Pi-end C-Grid III 90119 terminals (D14) need a third tool, which is not named anywhere.
- Why it matters: J301, J321, J401, J431, J201 and J1001 all take loose crimp terminals. The A-pack terminals (45750-1112) go onto the leads of packs that are already owned (HARNESS.md line 18, BOM_FLAT line 15). A remote cable shop cannot fit them unless the packs are shipped to it. Without the tool or the service, the board arrives and no pack, dock, PV or Pi cable can be plugged in before Jan 4.
- What would settle it: an owner decision, written into BOM_FLAT, either (a) buy 63819-0900, 63819-0000 and the C-Grid III tool, or (b) place a named cable-shop order now (Pi harness, dock / PV leads), with lead time, and decide who crimps the A-pack ends locally.

### M2 (MAJOR): The Pi end of the Pi harness pairs tin C-Grid III terminals with a Pi header whose plating is unverified and which the project's own notes call gold. That is the tin-on-gold pairing the project rejected at J1001. These two contacts also carry the whole Pi 5 V feed.
- Evidence: BOM_FLAT D14 (line 58) and HARNESS.md line 50 specify Molex 90119-0109. Distributor data lists 90119-0109 as tin-plated phosphor bronze, 22-24 AWG, 3 A max per contact (Arrow/Farnell datasheet and RS listing, sources below). `state/datasheets/connectors.md` line 349 says "the Pi 40-pin header pins are gold" but cites no source. `state/datasheets/rpi5.md` line 233 lists pin plating as not found. HARNESS.md line 50 states the rule "never use the tin ... because tin against gold corrodes in a humid box". The +5 V feed uses 2 Pi-end contacts (Pi pins 2 and 4, HARNESS line 58), so 5 A is 2.5 A per contact, 83 % of the listed 3 A. `state/calcs/pi_rail.md` line 128 / `pi_rail.py` line 463 assume 20 mohm for this contact as UNVERIFIED. The calc leaves about 17 mV of margin to the Pi's 4.86 V floor (HARNESS line 72).
- Why it matters: fretting corrosion at this contact raises resistance on the Pi 5 V path. That path already has only 17 mV of margin, so the Pi browns out in the field. No Molex C-Grid III specification is on file to check the rating or the resistance.
- What would settle it: find the Pi 5 header plating in a Raspberry Pi document. If it is gold, buy a gold-plated 90119 variant. Search results name 90119-0110 (selective gold, 0.38 um) and 90119-0111; confirm on the Molex drawing before buying. Put the C-Grid III product spec on file and replace the 20 mohm assumption.

### M3 (MAJOR): The order remark to paste into JLC's form gives the wrong 0.30 mm hole count, and the stock note is a week old.
- Evidence: ORDER_NOTES.md line 48 says "619 x 0.30 mm (613 vias + 6 thermal holes in the U1201 pad)". The drill file in the zip has 627 holes of 0.30 mm: T2 ViaDrill 0.300 = 621 and T3 ComponentDrill 0.300 = 6 (`dome-a-core-PTH.drl`, counted per tool). The board file agrees: 878 vias, of which 621 have a 0.3 drill (567 at 0.85/0.3, 54 at 0.6/0.3) and 257 have a 0.2 drill. The 8 extra are the D-104 a stitching vias (0.85/0.3), added after the remark was written. The 0.20 count (257) is correct. ORDER_NOTES lines 66-67 still print the 12 Dec stock: C1403 10TPB150ML (C347536) "51". The 19 Dec read shows 11 (`out/d105/jlc_stock_19dec.json`), against 5 needed before JLC attrition.
- Why it matters: JLC's CAM engineers compare the remark with the drill file. A count mismatch on a fill-or-scrap instruction (124 vias in pads, ORDER_NOTES line 50) produces a query and a held order. C347536 fell by 40 in 7 days; at that rate it runs out before or during the order.
- What would settle it: change the remark to 627 x 0.30 mm (621 vias + 6 U1201 pad holes). Re-read C347536 stock on the JLC BOM page at payment, and decide in advance what to do if it is below 5 plus attrition.

## What I verified and found correct
1. **Parts parity.** Fresh netlist from the schematic has 449 parts: 28 DNP (20 parts + NT301-NT432), 66 TP/NT, and 363 fitted. All 363 are either in BOM_JLC.csv (357 refs) or in the hand-fit list (F301, F321, F401, F431, J201, J1001). BOM_JLC and CPL_JLC refs match one-to-one: 357 each, no extras either way. The LCSC number and footprint of every BOM ref match the schematic fields. The 131 LCSC numbers match the 19 Dec stock file one-to-one, with matching per-board counts.
2. **The seven FETs.** Q101-Q104, Q108, Q109 and Q201 all carry LCSC C534374 and MPN BSC0805LS (BOM lines "Q101,Q102,Q103,Q104", "Q108,Q109", "Q201"). Datasheet p.1: PG-TDSON-8, pins 1-3 S, 4 G, 5-8 D. The netlist agrees (pin 4 = gate net on all seven). Datasheet p.11 Fig. 2 land pattern (4.41 x 4.55 drain, 1.27 pitch, 1.25 gap) is the same drawing as BSC070N10LS5 p.11; I rendered both. Footprint `Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm`: pads 1-4 at y +3.02, pads 5-8 and the 4.56 x 4.0 drain pad above, 1.27 pitch, 1.31 mm gap. Pin order matches the p.1 top view. DRC reports no footprint mismatch on any Q.
3. **Connector mating and plating.** Each board connector mates with its named plug family and pitch, with like plating:
   - J301/J321: C293510 = 39301040. J401/J431: C240832 = 39301020. Both are Mini-Fit Jr 5569 right-angle tin headers (MF-RA p.2 via connectors.md lines 72, 154). They mate with 5557 receptacles 39-01-2040 / 2020. HCS 45750 terminals are listed for 5557 / 5569 (PS-45750, text lines 20, 123). 45750-1112 / 3112 are finish 1, tin (SD-45750 notes).
   - The CONN-TH_39301040 pad numbering matches Molex: front row 1-2 at 7.30 mm from the peg, pad 3 above pad 1. So HARNESS cavity 3 = pack +, matching netlist pin 3 = BATA1_P / BATA2_P.
   - J201: 39-30-1060 with 39-01-2060.
   - J1001: 43045-2001 is finish B, 43045-2002 is finish C (SD-43045 chart line 74), mated with 43030-0008, finish B gold, 20-24 AWG, loose (SD-43030 line 18). Gold on gold.
   - J1201: B2PS-VH(LF)(SN) mates with VHR-2N and SVH-41T (VH catalogue lines 77, 130, 221). Tin on tin.
   - J101/J102/J402/J432/J1401/J1402/J1701: BMxxB-GHS-TBT(SN) mate with GHR-0xV-S and SSHL-002T, tin (GH catalogue lines 102-106, 133-138).
   - JP1001 is a 2.54 mm header that stays open; nothing mates with it.
   - Every HARNESS cavity table matches the netlist pin-to-net map (J301, J321, J401, J431, J201, J1201, J1001 all 20 circuits, J1401, J1402, J1701).
4. **Fuse holder.** Keystone 3557-2 footprint holes sit on 13.5 x 3.4 mm, which matches the K42 catalogue page (`fuses_lowprofile.md` line 53). Holes are 1.8 mm against the catalogue's 1.60 mm, which is oversize and fine for hand solder. Mouser's catalogue pairs the 3557-2 with the Littelfuse 891 LP-MINI.
5. **Buy-list coverage for one working box, at 19:55.** Each item below is on BOM_JLC, ORDER_NOTES §5 or BOM_FLAT:
   - plug housings D3-D5, D8, D10, D12, D14 and B5;
   - terminals and pre-crimped leads D6, D7, D9, D11, D13 and D14;
   - fuses D15 and ORDER_NOTES §5, and wing fuses D16;
   - hand-fit parts B2-B4;
   - four NTCs D17 (A1, A2, two wings);
   - button D18 (SPST-NO, Off-(On), per the DigiKey listing);
   - J2 pins B6 and J2 tail housing B5 (90156-0142 is a 2-way C-Grid III housing for 90119 terminals);
   - PV step-down splice A22b (no seller found yet);
   - Pi retention by silicone A27;
   - wire A24.
6. **Gerber zip.** It holds 13 Gerbers: F_Cu (L1), In1-In4 (L2-L5), B_Cu (L6), F/B mask, F/B paste, F/B silk and Edge_Cuts, with X2 FileFunction tags as listed. It also holds PTH.drl (Plated 1-6) and NPTH.drl (8 x 3.0 mm pegs), metric. The outline is 40 segments with every endpoint shared, so it is closed: 206.0 x 149.75 mm on the line centres, matching the 206.05 x 149.8 on the form. All files are dated 11:38:21, after the PCB save at 11:37:45. There are 34 holes of 1.8 mm = 2x4 (J301/J321) + 2x2 (J401/J431) + 6 (J201) + 4x4 (fuse holders).

## What I could not verify
- Plating of the Pi 5 40-pin header (M2), and the rating and resistance of C-Grid III 90119 from a Molex specification. The only source was distributor listings.
- Whether JLC's preview places C534374 at 0 degrees (ORDER_NOTES §4 defers this to the preview).
- 16 AWG silicone wire (A24) outside diameter against the HCS 1.80-3.15 mm insulation range (connectors.md line 160). The TEWA NTC lead gauge against the A21 sleeves.
- A seller and stock for the A22b step-down splice ("not sourced").
- The JLC attrition quantity for C347536 and C1870059 (stock 11 and 13, 5 needed).

## Checks of the checkers
- I did not trust `scripts/fab_pack_cli.sh`'s gate. I rebuilt the parity independently from a fresh kicad-cli netlist with my own script, and the result agrees with the gate (0 missing, 0 extra).
- I recounted drill holes per tool, not per diameter. A per-diameter count merges T2 (via) and T3 (component) and gives a wrong 0.30 total. That is how the stale 619 in M3 can survive a casual check.
- I did not seed faults into the fab-pack gate.

## Scores (out of 10)
- Electrical correctness: 8. The BOM, CPL, FET swap and connector pin maps are consistent. The Pi-end contact is unverified.
- Protection and safety: 7. Not re-examined. Accepted items were excluded by the brief.
- Thermal: not assessed in this check.
- Manufacturability: 8. The fab pack is complete and consistent. The POFV remark count is stale.
- Testability and bring-up: 6. Harness assembly has no tool or service path (M1).
- Documentation and traceability: 7. Good evidence trail. Three files were edited during the check and are uncommitted, and some stock and count text is stale.
- Schedule realism: 5. The crimping path and the C1403 stock trend are both on the critical path to Jan 4.

## Sources (outside facts)
- [E-Switch PV0H240SS-331, DigiKey listing (SPST-NO)](https://www.digikey.com/en/products/detail/e-switch/PV0H240SS-331/5964417)
- [Molex 90119-0109 datasheet (tin, phosphor bronze), Arrow copy](https://static6.arrow.com/aropdfconversion/6f8bd4a1e3e1806a95f643646893cf97fe822bd8/dtemp0901190109.pdf)
- [Molex 90119 22-24 AWG, RS listing (3 A)](https://uk.rs-online.com/web/p/crimp-contacts/6661086)
- [Molex 90156-0142 2-way C-Grid III housing, element14](https://au.element14.com/molex/90156-0142/connector-rcpt-2pos-1row-2-54mm/dp/3291443)
- [Keystone 3557-2 pairing with Littelfuse 891 LP-MINI, Mouser catalogue p.726](https://www.mouser.lt/catalog/catalogusd/645/726.pdf)
- [Littelfuse 891 LP-MINI series page](https://littelfuse.com/products/fuses/automotive-passenger-car/blade-fuses/891-lp-mini.aspx)
