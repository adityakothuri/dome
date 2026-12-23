# L2_dfm_mech_connectors, run 1 (harsh audit, 18 Dec 2026)

Reviewer: independent block reviewer, L2 (DFM, mechanical fit, connectors / harness, bring-up). Read-only on the design.

Tools written for this block (run from the repo root, outputs saved beside them):
- `audit/tools/layout_L2.py`: own s-expression parser of `kicad/dome-a-core/dome-a-core.kicad_pcb` (no pcbnew, no kicad-cli). Output: `audit/tools/layout_L2_output.txt` (cited below as `L2out:<line>`).
- `audit/tools/calcs_L2.py`: connector current margins, DFM margins against JLCPCB, coating leakage, swap consequences. Output: `audit/tools/calcs_L2_output.txt` (cited as `calc C-nn`).

Primary sources used besides the repo files: Molex SD-5569-002 (header) and SD-5557-003 (receptacle) drawings read as images; Molex PS-45750 p.9, PS-5556 p.8, PS-43045 p.8 current tables; JST VH / GH p.1; Keystone catalogue p.42 (`refs/datasheets/keystone_3568.pdf`, read as an image); Littelfuse LP-MINI 0891 p.1; BQ25756 p.82; BTG7016A p.80; LM7480-Q1 p.5; PAC195x pin table. JLCPCB capabilities: `https://jlcpcb.com/capabilities/pcb-capabilities`, **read by this reviewer on 18 Dec 2026** (cited as "JLC-web"); the designer's `state/datasheets/jlcpcb_capabilities.md` was used only to find the page.

## 1. Scope and what was checked

| Area | What was done | Result |
|---|---|---|
| Connector pinout vs harness | Every J* / JP1001 pad, its net (netlist and PCB pad net) and position, against `out/HARNESS.md` and the Molex / JST numbering | All 15 match (section 2). Pin 1 of every Mini-Fit footprint sits in the row next to the peg, CKT 1 position of SD-5569 p.1; cavity N of SD-5557 mates circuit N |
| Current per terminal | calc C-01..C-14 | J401 / J431 over the 12.5 A rating in the designer's own fault band; J301 / J321 over rating when one pack carries the bank; J1001 one-crimp-open 143 %; the enclosure BOM's leads may not be HCS (L2-001, L2-002, L2-004) |
| Keying / swaps | calc C-61..C-66 | Only printed tags stop four classes of swap; the dock swap defeats the wing temperature gate (L2-003) |
| Locking under vibration | maker pages | Mini-Fit, Micro-Fit (board end), GH, VH latch. Pi-end 2x20 housing and the J2 press-fit pins do not (L2-004). Fuse retention UNKNOWN (L2-011) |
| Mechanical vs enclosure | `layout_L2.py mech`, lid-block and rest checks | Outline, 8 holes, 14 connector pin-1s identical to V19 (0.000 to 0.005 mm). Lid blocks, rests, MC4 / button zones clean. Enclosure has moved (kitF, 15 to 17 Dec) but still reads the 5 Dec V19 model (L2-012) |
| Heights | V19 model heights vs lid 17.10 mm, pedestals, under-board 3.5 mm | Clean (tallest 15.0 fuse holder; THT tails <= 2.76 mm) |
| Coating | `out/COATING.md` vs the board | Contradiction over the charger FETs; bare TPs with 1.0 mm gaps to EN nodes (L2-005) |
| Copper near edge | tracks, vias, pads, zone fills | Fill 0.30 mm min (JLC >= 0.2 mm). Clean |
| DFM vs JLCPCB 6-layer | widths, vias, rings, hole spacing, mask dams, paste, via-in-pad, edge parts | Two below JLC's stated numbers (J1001 ring, U106 dam), several exactly at the limit (L2-006, L2-007, L2-008) |
| BOM / CPL | `layout_L2.py bom` | Consistent: 357 / 357, no fitted part missing, no DNP in either, LCSC matches, every rotation offset is in ORDER_NOTES section 4 |
| DRC / ERC | all 47 + 1 warnings | Table in section 6 |
| Bring-up | TP list, links, `out/BRINGUP.md` | Rails probeable; procedure not followable by a first-timer (L2-009, L2-010) |

## 2. Pin tables (connectors; this block has no ICs)

Harness column = `out/HARNESS.md`. Net = `audit/blocks/ALL.txt` lines 790-873, identical to the PCB pad nets (`L2out:5-131`). Footprint position = KiCad global (mm).

### J201 PV in, Molex 39-30-1060 (5569-06A2), KiCad 5569-06A2 footprint, rot 0
| Pin | Maker position (SD-5569 p.1) | Net | Harness | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | CKT 1, row next to peg | PV_NEG | PV - (black), cavity 1 | OK | SD-5569 p.1 hole layout; L2out J201 |
| 2 | CKT 2 | NC | empty | OK | |
| 3 | CKT 3 | PV_CONN_P | PV + (red), cavity 3 | OK, 8.4 mm from PV - with cavity 2 empty between | |
| 4-6 | upper row | NC | empty | OK | |

### J301 / J321 A1 / A2 pack, Molex 39-30-1040, EasyEDA footprint CONN-TH_39301040, rot 0
| Pin | Maker position | Footprint local (x, y), peg at (0, +10.05) | Net | Harness | Verdict | Citation |
|---|---|---|---|---|---|---|
| 1 | CKT 1: peg row, right when the mating face is toward the viewer's bottom | (+2.10, +2.75) | GND | pack - (black), cavity 1 | OK | SD-5569 p.1 (04A2 view: CKT 1 lower right, CKT 3 above it) |
| 2 | CKT 2 | (-2.10, +2.75) | NC | empty | OK | |
| 3 | CKT 3, above CKT 1 | (+2.10, -2.75) | BATA1_P / BATA2_P | pack + (red), cavity 3 | OK | |
| 4 | CKT 4 | (-2.10, -2.75) | NC | empty | OK | |
The non-KiCad (EasyEDA) footprint has the same handedness as the KiCad 5569 footprints (checked by rotating one onto the other) and matches SD-5569: OK.

### J401 / J431 dock R / L, Molex 39-30-1020 (5569-02A2), rot 180
| Pin | Maker | Net | Harness | Verdict |
|---|---|---|---|---|
| 1 | CKT 1, next to the peg (local (0,0), peg (0,-7.3)) | GND | - (black), cavity 1 | OK (SD-5569 p.1, 02A2 hole layout) |
| 2 | CKT 2, 5.5 mm behind | P1_PORT / P2_PORT | + (red), cavity 2 | OK |

### J101, J102, J402, J432 NTC, JST BM02B-GHS-TBT
| Pin | Net (J101 / J102 / J402 / J432) | Harness | Verdict |
|---|---|---|---|
| 1 | CHG_TS_LEAD / CHG_TS2_LEAD / P1_NTC / P2_NTC | NTC wire (unpolarised) | OK electrically; see L2-003 for swaps |
| 2 | CHG_TS_RTN / CHG_TS2_RTN / P1_NTC_RTN / P2_NTC_RTN | NTC wire | OK |
| MP | no net | | OK |

### J1001 Pi harness, Molex 43045-2001
Pin-by-pin against HARNESS.md table: 1 P1_CHG_EN, 2 I2C_A_SDA, 3 I2C_A_SCL, 4/5/8/9/18/19 GND, 6 P2_CHG_EN, 7 SL_SW_EN, 10/20 +5V_PI, 11 PI_3V3, 12 CHG_VABS, 13 AM_EN, 14/15 PWRBTN_A/B, 16 BTN_LED, 17 ICHG_A_EN: **all 20 match** (ALL.txt 816-835). The Pi-end mapping (Pi pins 2/4, 6..., GPIO numbers) belongs to B4/B7 and `state/calcs/gpio_map.md`: not re-verified here (UNVERIFIABLE in this block).

### J1201 Starlink, JST B2PS-VH, rot 0
| Pin | Net | Harness | Verdict |
|---|---|---|---|
| 1 | GND | GND (black), cavity 1 | OK; silk "SL+" at pin 2 (117.42, 87.33) |
| 2 | SL_OUT | SL + (red), cavity 2 | OK. JST housing numbering vs KiCad footprint: UNVERIFIABLE (no VH header drawing page read); KiCad library generated footprint |

### J1401 / J1402 / J1701 (GH 5 / 7 / 6)
J1401: 1 AM_VBUS, 2 AM_DM, 3 AM_DP, 4 GND, 5 NC. J1402: 1 AM_PI_VBUS (TP1402 only), 2 AM_DM, 3 AM_DP, 4 GND, 5-7 NC. J1701: 1 UI_LED_A, 2 UI_LED_K, 3 PWRBTN_A, 4 PWRBTN_B, 5-6 NC. All match HARNESS.md: OK.

### JP1001 (force-on header, open) 1 VBAT_SYS, 2 PI_FORCE: matches the schematic intent; not in HARNESS.md (no cable): OK.

## 3. Findings

```
ID: L2-001
Severity: MAJOR
Block / sheet / refs: sheets 11-14; J401, J431 (dock), J301, J321 (A packs); F301/F321/F401/F431
Fact: J401/J431 are 2-circuit Mini-Fit Jr (39-30-1020), one circuit per pole. The maker's rating for an HCS 16 AWG terminal in a 2-circuit dual-row housing, wire-to-board, is 12.5 A at a 30 C rise over room ambient, for all circuits powered; 18 AWG in a 4-circuit housing is 9.5 A, 20 AWG 8.0 A. The designer's own dock current is 12.6 A (derating.md J401 row) = 101 %. Each pack path is one ideal-diode leg of an OR (FACTS F9 bank 12.6 A), so the pack at the highest voltage carries the whole load until the fuse acts; the 10 A LP-MINI holds 110 % (11 A) for at least 100 h. J301 is derated in derating.md against 7 A only (pack protection), while J401 is derated against the bank current: two methods for the same topology. HARNESS.md allows 20 AWG on the A packs.
Conclusion: J401/J431 sit at 101 % of the maker's maximum in the accepted fault band (calc C-07) and 88 % with the fuse holding 11 A (C-08). J301/J321 reach 116 % of the 18 AWG rating (C-05) whenever one A pack carries the bank above 9.5 A, and 88 % at 7 A with 20 AWG (C-04). The ratings are a 30 C rise over ROOM ambient: in 45 to 70 C box air the contact runs at 75 to 100 C at rated current (C-20). In a sealed, months-long deployment this is the classic slow failure: tin contact oxidation, rising resistance, thermal runaway of the contact.
Unknown: whether the LF-H "7 A" (FACTS F1) is a PCM trip or only a rating (if it is a rating, as for product 266 whose PCM trips at 90-110 A per batteryspace_pcm_5175.pdf p.1, nothing but F301 limits J301); the Mini-Fit housing temperature limit (not in the files read); actual load sharing between packs.
Evidence: ALL.txt J401/J431/J301 rows and pins 800-815; HCS PS-45750 p.9 wire-to-board table; LP-MINI 0891 p.1 (110 % -> 360,000 s min); calcs_L2_output.txt C-04, C-05, C-07, C-08, C-20; state/calcs/derating.md lines 196, 199. Designer's stated reason: DECISIONS D-083 item 1 (owner accepted 101 %). A stated acceptance is not a margin.
Fix: rev B: dock and pack headers 4-circuit with two circuits per pole (HCS 16 AWG 4-ckt 11.5 A per circuit, two in parallel), or Mini-Fit Plus HCS 2-ckt with 14 AWG-class Mega-Fit; now: specify 16 AWG HCS 45750-3112 on all four pack/dock harnesses (no 20 AWG), and add a firmware limit: if one U502 channel reads above 9 A for more than 60 s, open the other paths' charge, shed the Starlink.
Bench test that proves the fix: one pack (bench supply 13.2 V standing in) on J301 alone, load 11 A from VBAT_SYS for 2 h in a 45 C chamber, thermocouple on the J301 pin 3 solder joint and the plug body; pass: plug body under 85 C and millivolt drop across the mated pair stable within 10 % over the run.
```

```
ID: L2-002
Severity: MAJOR
Block / sheet / refs: harness (out/HARNESS.md) vs enclosure build (~/dome/dome_cad/v2/refine/BOM_FLAT.md D6/D7, BUILD_GUIDE_FLAT.md lines 133, 153, 161, 167); J201, J301, J321, J401, J431
Fact: HARNESS.md specifies Mini-Fit Plus HCS terminals 45750-1112 / -3112 crimped on. The enclosure session's BOM (the list Adi buys from, 17 Dec) instead buys Molex 2153412124 / 2153411124 "Mini-Fit lead already crimped, 16 AWG, 300 mm" for 2 docks, 1 solar, 2 A packs, and the build guide butt-splices the A packs' own leads and the MC4 extension leads onto these pre-crimped leads. The terminal series in 215341-series leads is not on file. The standard Mini-Fit Jr 5556 brass terminal is rated 9 A (2-3 ckt) and 8 A (4-6 ckt) at 16/18 AWG.
Conclusion: if the pre-crimped leads carry standard 5556 terminals, J401/J431 run at 122 % (C-09), J201 at 92 % (C-02), J301/J321 at 88 % at only 7 A (C-06). The two sessions' documents disagree about the part that carries the highest currents on the board, and nobody owns the reconciliation.
Unknown: the terminal fitted in Molex 2153412124 (Molex page not reachable from here, 18 Dec); the gauge of the MC4 extension leads being spliced (not stated); splice method rating.
Evidence: HARNESS.md power table; BOM_FLAT.md lines 34-35; BUILD_GUIDE_FLAT.md 133, 161, 167; PS-5556 p.8 Table 3; PS-45750 p.9; calcs_L2_output.txt C-02, C-06, C-09.
Fix: pick one harness spec and put it in both files: either buy HCS-terminated leads (Molex sells 45750-series pre-crimped leads; confirm the exact part number has "HCS" / 45750 in its drawing) or state in HARNESS.md that the pre-crimped lead's terminal is 45750. Specify the splice (inline crimp splice rated for the larger gauge, heat-shrink) and the MC4 lead gauge.
Bench test that proves the fix: read the terminal part number off the bought lead's drawing; then the L2-001 hot test on J401 with that lead at 11 A.
```

```
ID: L2-003
Severity: MAJOR
Block / sheet / refs: sheets 08, 09, 13, 14, 15; J301/J321, J401/J431, J101/J102/J402/J432
Fact: the four pairs of identical headers are J301/J321 (39-30-1040), J401/J431 (39-30-1020), J101/J102/J402/J432 (BM02B-GHS-TBT). Pin maps are identical within each group. A pack's power and its NTC go to two different connectors (e.g. wing R power J401, wing R NTC J402). The enclosure BOM buys four identical 1.5 m TEWA NTC leads (BOM_FLAT D17), so length does not stop a swap. The wing NTC is read only by the ADC (P1_NTC -> R417 -> U465 AIN0, ALL.txt 1240-1249, 1582) and the dock charge is gated in Pi software; the A-pack NTCs gate the A paths in hardware (TLV7022 windows, BRINGUP A2 window table). Silk tags and colour bands are the only defence (ORDER_NOTES section 7).
Conclusion (calc C-61..C-66): (a) dock R and dock L power swapped with the NTCs right: each wing is charged on the other wing's temperature; the wings hang on opposite sides of the dish, one can be in sun: a hot wing is charged, the gate the design relies on is defeated and nothing detects it. (b) any NTC lead in any of the four GH sockets: plausible reading, undetectable. (c) A1/A2 swaps: the same, inside one box (lower consequence). (d) a 2-way dock plug may enter one column of a 4-way A header: right column gives correct polarity onto the A1 path (gated by A1's NTC), left column nothing; physically UNVERIFIED. (e) A 4-way plug cannot enter a 2-way header (SD-5557 p.1 width table). No case found that damages hardware electrically; every bad case is a wrong temperature gate.
Unknown: whether a 2-way Mini-Fit receptacle enters and latches in a 4-way header column (cavity polarising shapes not compared); whether a 5-way GH plug enters a 6-way GH header (C-66).
Evidence: ALL.txt 790-815, 1714-1767; calcs_L2_output.txt C-61..C-66; ORDER_NOTES.md section 7; RISKS.md lines 323, 401 (designer already lists it as MEDIUM, open).
Fix: now (harness only): each pack's power lead and its NTC lead in one sleeve, one tag, cut to the same length, so they can only move as a pair; firmware: refuse to enable a dock path when its NTC reads open while the U502 channel shows a pack present, and log which NTC warms when each path charges (a swapped pair shows up as the wrong NTC rising). Rev B: carry each pack's NTC in its own power housing (J301/J321 already have empty cavities 2 and 4; make J401/J431 4-way with the NTC pair in 3/4), which makes the power/NTC mismatch impossible.
Bench test that proves the fix: deliberately swap the dock power plugs with the NTC plugs right, warm one wing's NTC with a hot-air gun to 50 C: the firmware must refuse charge on that wing's actual path; repeat with the sleeved harness and confirm the pair cannot be separated without cutting the sleeve.
```

```
ID: L2-004
Severity: MAJOR
Block / sheet / refs: sheet 16; J1001 harness Pi end; Pi J2 button lead
Fact: J1001 (board end) has a positive Micro-Fit latch. The Pi end is a 2x20 2.54 mm crimp housing on an unkeyed header, "held in place by a clip in the enclosure (the clip is not yet in the enclosure BOM: open)" (HARNESS.md lines 50, 86); BOM_FLAT.md has no such clip (grep: none). The J2 button lead is a 2-way crimp housing on two press-fit pins (HARNESS.md 72). +5 V reaches the Pi on two 22 AWG circuits: 2.5 A each = 71 % of the 3.5 A Micro-Fit figure (C-11); one open crimp puts 5 A on the other = 143 % (C-12). The Pi-end terminal (C-Grid III 90119) rating is not on file.
Conclusion: under transport vibration (air travel to DRC) and months of thermal cycling the Pi-end housing can walk off or shift a row; HARNESS.md itself states a rotated or shifted housing puts 5 V on a GPIO or ground pin and kills the Pi. There is no designed retention, only a promised clip.
Unknown: retention force of the 2x20 friction housing; Pi 5 GPIO-header 5 V pin current rating (not published in refs/web/rpi); C-Grid III terminal rating.
Evidence: HARNESS.md lines 50-52, 72, 86; BOM_FLAT.md (no retention clip); PS-43045 p.8 table; calcs_L2_output.txt C-11, C-12.
Fix: specify and model the Pi-end retention (a latching 2x20 IDC-style housing with a polarising key, or a printed clamp bar screwed to the Pi standoffs over the housing), and add a keyed blank (plug a cavity and cut the matching header pin, or use a housing with a polarising tab) so the housing cannot go on shifted; ship the kit with the Pi harness unplugged at J1001.
Bench test that proves the fix: shake the assembled A (Pi + harness + clamp) on a vibration table or a 30 min car-trunk test; measure housing displacement (paint mark) and do the BRINGUP 'Before sealing' beep check after; pass = no movement, beep check passes.
```

```
ID: L2-005
Severity: MAJOR
Block / sheet / refs: out/COATING.md; charger power stage Q101-Q104, R101, R131-R133, TP102 (sheets 04/05); all 58 TP pads; TP434/TP437, TP307-TP310, TP327-TP330
Fact: COATING.md "Mask first (do NOT coat these)" lists "the pads under the lid's thermal blocks (the rectangles on the User.2 layer), so the gap pads touch copper". The board has NO solder-mask opening there: no gr_ shape or zone on F.Mask / B.Mask (layout_L2 check), so the gap pads touch solder mask, not copper. The User.2 rectangles cover Q101, Q102, Q103, Q104, R101, R131, R132, R133, D103, TP102, with nets CHG_VIN, PV_POS (up to 52 V cold Voc, FACTS F4), CHG_SW1, CHG_SW2 and the gate nets; different-net pad gaps down to 0.52 mm (Q101.3 SW1 / Q101.4 gate). The same file says "Must be covered: the PV input and charger area". It also leaves all 58 TP pads bare: 21 pairs of different-net TP pads are only 1.0 mm apart, e.g. TP434 (P2_PK, 14.6 V) next to TP437 (P2_CHG_ENP = U437 EN/UVLO).
Conclusion: the coating plan contradicts itself and, as written, leaves the highest-voltage switching stage on the board uncoated in a condensing box, which is exactly the area it calls most important. The bare TP pairs give leakage paths: a film under about 372 to 403 k between TP434 and TP437 lifts U437 EN above V(UVLOR) 1.195 V and enables the dock 2 charge path against the Pi (calc C-30).
Unknown: surface resistance of a condensed, contaminated film over 1.0 mm of bare ENIG (no data on file); whether the gap-pad compression seals any of the FET area.
Evidence: COATING.md lines 17-21; L2out:530-537 (lid section: parts and nets under each lid block; 0 mask-layer graphics or zones); L2out tp section lines 325-385; lm7480-q1.txt p.5 line 337 (V(UVLOR) 1.195 V min); ALL.txt R459 / R460; calcs_L2_output.txt C-30.
Fix: rewrite COATING.md: coat the lid-block areas (there is no copper to expose; the gap pad sits on coating, which is thermally negligible at 25-75 um); coat every TP except the GND pads (TP110, TP305) and the dummy-load hole pairs; field probing goes through the acrylic with a sharp probe or after local solvent removal. Rev B: 2.54 mm pitch minimum between a pack-voltage TP and an enable TP, or move enable TPs away from pack-voltage TPs.
Bench test that proves the fix: board 1 coated per the new plan; 85 % RH / 40 C chamber for 96 h with condensing cycles, packs simulated at 14.6 V, Pi line low: TP437 must stay under 0.3 V throughout; insulation resistance TP434-TP437 logged.
```

```
ID: L2-006
Severity: MINOR
Block / sheet / refs: sheet 16; J1001 (43045-2001), all 20 pads
Fact: pads 1.50 mm on 1.02 mm holes: ring 0.24 mm. JLC-web: PTH annular ring, multilayer 2 oz: "0.254 mm or above".
Conclusion: below JLC's stated 2 oz figure (calc C-40); risk of breakout / thin ring on the hand-soldered Pi connector, the only path for 5 A to the Pi. ORDER_NOTES section 8 item 6 plans to "accept" if JLC asks.
Unknown: JLC's actual drill position tolerance on this order.
Evidence: L2out:150-163 (dfm section, smallest rings); JLC-web Traces; calcs_L2_output.txt C-40.
Fix: pad 1.55 mm (ring 0.265) if the 3.0 mm pitch row clearance allows; otherwise ask JLC to confirm in writing before production.
Bench test that proves the fix: X-ray or cross-section of J1001 on one bare spare board; pull test on a soldered header pin.
```

```
ID: L2-007
Severity: MINOR
Block / sheet / refs: U106 (TCA9517A, I2C buffer), U101, U1201, U465, U501; all outer layers
Fact: U106 different-net pad gap 0.150 mm (pads 2/3 CHG_SCL / CHG_SDA). JLC-web: 2 oz soldermask "Min. pad spacing: 0.20 mm (any color)"; SMD pad to pad clearance 0.15 mm. U101, U1201, U465, U501 gaps are 0.200 mm, exactly the 2 oz limit. Minimum track / space is 0.150 mm on all layers (899 F.Cu segments at 0.150), exactly JLC's 2 oz multilayer 0.15 / 0.15.
Conclusion: U106 gets no mask dam on 2 oz (bridging risk on the charger I2C, the Pi's only control of the charger); four other ICs are exactly at the limit; the whole board's 2 oz etch is at JLC's limit. ORDER_NOTES section 2 and 8 already ask JLC to open windows.
Unknown: JLC's DFM response for this order.
Evidence: L2out:193-209 (mask section), 143-149 (track widths); calcs_L2_output.txt C-40; JLC-web Soldermask, Traces.
Fix: none needed if JLC accepts; inspect U106 / U101 by AOI and X-ray (ask for it), then the I2C presence step of L2-009.
Bench test that proves the fix: on each assembled board, `i2cdetect` on the Pi bus with the charger powered: all expected addresses respond (U101 through U106, U465, U501, U502).
```

```
ID: L2-008
Severity: MINOR
Block / sheet / refs: Q101-Q104, Q108, Q109, Q201 (BSC070N10LS5, pad 8 4.56 x 4.00 mm), Q1001 pad 8 4.60 x 4.30 mm
Fact: these pads carry paste over 100 % of the pad (no reduction, no windows). U101 (72 %, = TI p.82) and U1201 (9.80 mm2, = Infineon Figure 56 p.80) follow their makers' stencils exactly.
Conclusion: full-area paste on large drain pads gives more voiding and floating / tilt than a windowed aperture; no maker recommendation for BSC070N10LS5 is on file to show 100 % is intended.
Unknown: the Infineon recommended stencil for PG-TDSON-8 (not in refs).
Evidence: L2out:211-289 (paste section); calcs_L2_output.txt C-50.
Fix: get Infineon's PG-TDSON-8 footprint/stencil note; if it recommends windows, split pad 8 paste into 4 windows at about 70 %.
Bench test that proves the fix: X-ray voiding of Q101-Q104 on board 1 (target under 25 % void area).
```

```
ID: L2-009
Severity: MAJOR
Block / sheet / refs: out/BRINGUP.md, out/ORDER_NOTES.md section 9; TP202
Fact: BRINGUP.md is a set of per-sheet notes ("the full block-by-block procedure is a Phase 7 deliverable", line 1); 9 sections are "PROPOSED, owner to confirm". There is no single ordered sequence from unpowered board to full load. Steps need a current-limited bench supply, an electronic load, a scope with ground spring, a micro-ammeter, thermocouples, an oven at 70 C and a hot plate. Several steps are hazardous if mis-done: body-diode tests "ONLY with the load at 1.0 A or less (NEVER above 2 A) ... at most 30 s"; driving pads from a supply at 5.0 V / 1 mA; "never probe or clip TP118 with the charger powered" while TP108, the pad to probe powered, is 1.0 mm away. TP202 (PV-, NOT ground) has no silk label (BRINGUP line 6; confirmed: no silk text near (223.0, 145.7)) although a scope ground on it removes reverse-polarity protection. No step checks I2C device presence; no step tests the Starlink switch output (TP1203/TP1205/TP1202 are never used) or the AudioMoth switch (TP1401/TP1403 never used).
Conclusion: a first-timer cannot follow it safely as written: the order is not given, the hazards are buried in long paragraphs, and two switched outputs have no bring-up at all. The ORDER_NOTES 5-step short version does not say which input to power first.
Unknown: none (document review).
Evidence: BRINGUP.md lines 1, 6, 63, 99, 61; TP cross-check of BRINGUP references (this review: every TP named exists with the stated net; 15 TPs never used); L2out:325-385.
Fix: write one numbered sequence: (1) unpowered resistance checks; (2) VBAT_SYS from a 0.2 A limited supply via TP501/TP305 with all harnesses off; (3) Pi buck T16; (4) I2C presence scan; (5) AudioMoth switch: AM_EN high, TP1401 5 V, short TP1401 to GND through 1 ohm, current limit 448-562 mA; (6) Starlink switch into a 2.5 ohm load on TP1202; (7) charger and OV barrier; (8) packs one at a time; put every hazard as a boxed STOP line; hand-mark TP202 red before first power.
Bench test that proves the fix: have someone who did not write it bring up board 2 from the sequence alone, with the author silent; every deviation found is a fix to the text.
```

```
ID: L2-010
Severity: MINOR
Block / sheet / refs: TP110, TP305 (GND), TP111/112/203/1001/1202 (2-pad holes); whole board
Fact: the only dedicated GND test points are two flat 1.5 mm SMD pads (TP110, TP305). The 2-pad TPs have 1.3 mm holes with a GND pad but nothing fitted. There is no rail status LED anywhere (only the panel-button LED, through J1701).
Conclusion: no point takes a scope or meter ground clip without soldering something; a slipping clip on a flat pad is how probes end on TP202 or TP118. Rail state can only be read with a meter.
Unknown: none.
Evidence: L2out:325-385; ALL.txt D1702/D1703 (the only LED-related nets).
Fix: solder a bare-wire loop into TP111.2 / TP1001.2 / TP1202.2 on every board at bring-up (no board change); rev B: two keystone-type GND loops near the charger and near the Pi buck.
Bench test that proves the fix: clip a scope ground to each loop and pull it: it holds.
```

```
ID: L2-011
Severity: MINOR
Block / sheet / refs: F301, F321, F401, F431 (Keystone 3557-2 with Littelfuse 0891010.NXS)
Fact: Keystone p.42 lists the 3557-2 as "LOW PROFILE MINI FUSE HOLDER For Littelfuse Low Profile Mini 897 series or equivalent", "Low insertion force", contacts tin-nickel plated brass; the fuse is the 0891 (58 V) series with "silver plated zinc" terminals (0891 p.1). Board pads match the holder (4 x 1.8 mm holes on 13.5 x 3.4 mm; Keystone 1.60 mm min). Seated height and retention force are on no drawing (designer's fuses_lowprofile.md concerns 1 and 2 still open).
Conclusion: the 0891-in-3557-2 fit is asserted, not shown; a low-insertion-force clip with no latch is the weakest retention of any pack-path contact for air transport; tin-nickel against silver in a humid box is a mixed-metal contact carrying up to 11 A.
Unknown: seated height (8.4 to 15.0 mm bounds), retention force, contact resistance after humidity.
Evidence: refs/datasheets/keystone_3568.pdf p.42 (image read); littelfuse_lpmini_0891.pdf p.1; L2out F301 block (lines 5-24).
Fix: buy the holders and fuses now (they are hand-fit parts), measure seated height and pull-out force; ship packs with fuses out; if retention is low, the lid clearance (17.1 mm) can be used as a stop only if seated height is above about 15 mm.
Bench test that proves the fix: pull-out force of the 0891 from the 3557-2 (spring gauge), then 10 A for 1 h at 45 C: holder-to-fuse drop logged, under 30 mV and stable.
```

```
ID: L2-012
Severity: MINOR
Block / sheet / refs: mechanical; out/cad_V19/board_model_V19.json vs routed board; ~/dome/dome_cad/v2
Fact: routed board file dated 12 Dec 19:17. Against V19: outline identical (vertex offsets are the R 1.0 corner arcs), 8 holes 0.000 mm, 14 connector pin-1s 0.000-0.005 mm, nets identical. Six parts not in the V19 model (D403, D404, D433, D434, R152, R153), 16 small parts (<= 1.8 mm) moved outside their V19 boxes (largest R131 10.7 mm). None lands under a lid block above its limit, none in the MC4 / button height zones, no THT tail in the AudioMoth strain-relief exception (F431 pad 2 is 1.46 mm outside it, clip tail 1.2 mm below the board against 2.1 allowed), no rest on a THT tail or exposed copper. The V19 model still says 4 layers. The enclosure has changed since the board froze: kitF (flat A on a separate adapter, solar on glands) from 15 Dec, uncommitted in ~/dome (git log of dome_cad stops at 6 Dec); kitF_checks.json still reads the V19 layout (sha 08ad3c96) and board_model_V19.json, passes all board checks (lid 17.10 mm over the board, 3.5 mm under, 14 plug rooms clear). PCB_ISSUES.md (13 Dec) asked for a re-export of the routed board model: not done.
Conclusion: no mechanical mismatch found today, but the enclosure is checked against a 5 Dec stand-in, not the board being built, and the enclosure keeps changing without that file.
Unknown: J1201 VH mated height (enclosure assumed 11.6, BOARD_V19_REPLY 11b); seated fuse height (L2-011); Micro-Fit and VH tail lengths below the board (drawings not read; Mini-Fit 3.6 +/- 0.76 total from SD-5569 p.1 gives at most 2.76 mm below a 1.6 mm board, OK).
Evidence: L2out:483-529 (mech section); L2out:530-536 (lid section); ~/dome/dome_cad/v2/state/kitF_checks.json items 25-43, 68; refine/PCB_ISSUES.md.
Fix: regenerate board_model from the routed PCB (6 layers, all 460 footprints with heights) and have the enclosure session re-run kitF against it before any print.
Bench test that proves the fix: test-fit a bare spare board (5 are ordered) in the printed A with posts, rests and the lid before the populated boards go in.
```

```
ID: L2-013
Severity: MINOR
Block / sheet / refs: out/HARNESS.md vs enclosure BUILD_GUIDE_FLAT.md
Fact: HARNESS.md describes PV leads "from the MC4 bulkheads"; the enclosure now uses two glands with MC4 extension tails butt-spliced to 16 AWG Mini-Fit leads (BUILD_GUIDE_FLAT line 161). HARNESS.md says the panel button wiring is a GH lead (26-30 AWG, jst_gh p.1); the build guide solders 22 AWG to the button lugs and joins it to GH leads (line 166). HARNESS "Still open" lists the gauge step as unspecified.
Conclusion: two documents describe different harnesses; the splices (10/12 AWG to 16 AWG for PV, 22 to 28 AWG for the button) appear in neither as a specified part.
Unknown: MC4 extension gauge.
Evidence: HARNESS.md lines 13, 84-87; BUILD_GUIDE_FLAT.md 161, 166; jst_gh.txt p.1 wire range.
Fix: one harness document, owned by the board session, updated to the kitF build.
Bench test that proves the fix: pull test (50 N) on each splice; 7.3 A for 1 h on the PV splice, temperature rise under 20 K.
```

```
ID: L2-014
Severity: NIT
Block / sheet / refs: silk; J301, J321, J401, J431, F301-F431
Fact: no "+" / "-" or cavity marks beside the pack and dock headers; the four fuses are labelled "10A" but not with the pack they protect.
Conclusion: the harness polarity check depends on the harness drawing only; the field user cannot tell which fuse is which pack from the board.
Unknown: none.
Evidence: silk text list (section 1 run; gr_text on F.SilkS).
Fix: rev B silk: "+ 3 / - 1" at J301/J321, "+ 2 / - 1" at J401/J431, "A1", "A2", "R", "L" beside each fuse.
Bench test that proves the fix: visual.
```

No BLOCKER was found in this block. For the items marked COVERED in section 4, that means they were checked and passed, not skipped.

## 4. Coverage (error classes)

| Class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED (connectors) | All 15 connectors vs HARNESS.md and Molex numbering; VH housing numbering PARTIAL (no JST header drawing page read) |
| Wrong footprint / package | PARTIAL | Mini-Fit (SD-5569), fuse holder (Keystone p.42), U101 / U1201 paste vs maker checked; GH, VH, Micro-Fit land patterns not dimension-checked |
| Voltage domain mismatch | COVERED (connectors) | Mini-Fit 600 V, VH 250 V, GH 50 V vs 52 V / 14.6 V / 5 V |
| Absolute-max violation | N/A here | IC pins belong to other blocks |
| Missing pull-up / pull-down | N/A here | |
| Wrong power-up default | N/A here | |
| Sequencing | PARTIAL | only as bring-up order (L2-009) |
| Back-powering | N/A here | |
| Current / thermal overload | COVERED (terminals) | calc C-01..C-14; Pi-end and Maxnetic terminals BLIND (no data) |
| Missing protection | PARTIAL | connector-level only (keying, swaps) |
| Power budget overrun | N/A here | |
| I2C address collision | N/A here (no presence step: L2-009) | |
| Connector mirror | COVERED | pin 1 vs peg row and handedness for KiCad and EasyEDA footprints |
| Mechanical mismatch | COVERED against V19 / kitF checks; PARTIAL against the real printed box | L2-012 |
| Missing test access | COVERED | 58 TPs listed; ground clips and LEDs L2-010 |

## 5. Bench tests that settle the BLIND / UNKNOWN items
1. Read the terminal part number on Molex 2153412124 (HCS 45750 or standard 5556) before buying 5 kits (L2-002).
2. Try a 39-01-2020 receptacle into each column of a 39-30-1040 header, and a GHR-05V-S into a BM06B-GHS-TBT: does it enter, does it latch (L2-003 d, C-66).
3. Measure LP-MINI 0891 seated height and pull-out force in a 3557-2 (L2-011).
4. 11 A, 2 h, 45 C on J301 and J401 with the actual harness (L2-001).
5. Pi-end housing vibration test with the retention design (L2-004).
6. J1201 mated VHR-2N height on a real part (L2-012).
7. Humidity soak of a coated board with TP434-TP437 logged (L2-005).
8. Fit a bare spare board in the printed A before populated boards (L2-012).

## 6. DRC / ERC disposition (audit/raw/drc.json 47 warnings, erc.json 1 warning)

| # (L2out:422-482) | Type | Objects | Class | Reason |
|---|---|---|---|---|
| 1 | track_dangling | GND F.Cu stub 1.6 mm at (93.89, 50.70) | real defect, harmless | GND stub; acts as nothing at these frequencies; delete in rev B |
| 2, 3 | isolated_copper | CHG_BUS F.Cu fill islands at (89.08, 26.54), (91.10, 26.13) | real defect, harmless | dead copper connected to nothing; set the zone to remove islands and refill |
| 4-12 | hole_to_hole (9) | via pairs 0.415-0.499 mm edge to edge (CHG_CE_PIN/TS, CE/ICHG, ILIM/FBG, ICHG_N/FB, PI_5V_PG/EN, I2C SCL/SDA, SL_IS/SL_SW_EN, BTN_LED/BTN_LED, PI_MODE/PI_5V_EN) | acceptable | the project rule is 0.5 mm; JLC-web "Via Hole-to-Hole Spacing: 0.2mm"; all are low-voltage signals (calc C-40) |
| 13 | lib_footprint_mismatch | U101 TQFN-36 | acceptable | the board copy was edited for paste (D-102 B2); its paste is 72 %, equal to TI's example stencil (bq25756.pdf p.82, calc C-50) |
| 14 | silk_overlap | F321 circle / F301 rectangle | acceptable (cosmetic) | holder bodies are 0.8 mm apart (19.8 mm bodies on 20.6 mm centres) |
| 15 | silk_overlap | U106 polygon / C154 segment | acceptable, check | if the clipped polygon is U106's pin-1 mark, confirm pin 1 in JLC's placement preview (ORDER_NOTES section 4) |
| 16-47 | silk_over_copper (32) | outline segments of C101-C107, C160 (polymer caps) crossing their pads | false positive / cosmetic | the fab clips silk at mask openings; polarity on these parts is set by CPL rotation and checked in JLC's preview |
| ERC 1 | pin_to_pin | U502 pin 15 (GPIO/ALERT2) on GND with #FLG1101 | false positive | PAC195x pin 15 "Default: GPIO, Input mode" (pac195x.txt line 1101, PDF p.17); tied to GND by design; an open-drain output into GND is harmless |

DRC unconnected 0, parity 0 (drc.json). No DRC error, no waiver needed by this block.
