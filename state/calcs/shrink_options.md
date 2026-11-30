# Where the board can be made smaller (study only, 30 Nov 2026)

Nothing here is applied. No requirement, netlist, module or decision file was changed. Every cut that touches a requirement names it and is marked **owner**. Arithmetic: `state/calcs/shrink_options.py` (reads `out/G1_blocks.txt` and `state/placement/modules/*.json`, writes nothing).

How to read the figures:
- **box** = a block's rectangle in `out/G1_blocks.txt`. **cy** = the sum of its parts' courtyards in the module file.
- **[box]** a whole block or header removed: exact. **[scaled]** a part removed from a block that stays: cy saved x that block's own box / cy ratio. An estimate: a block does not always shrink in proportion. **[est]** a size that is not in any module file.
- Board area = boxes / fill. `out/G1_blocks.txt` section 4: 67 to 71 % placed and failed wiring, 77 % failed 8 checks. **No fill has passed, so no board size here is proven.**

## 1. Short answer: why the board is this big

| # | Cause | Evidence |
|---|---|---|
| 1 | The first budget was wrong, not the board. The floorplan allowed 4,020 mm2 for the blocks; drawn from real part sizes they are 11,512 mm2, 2.9 times more. | `state/placement/README.md` section 2 |
| 2 | The board replaces five bought items, and two of them were already this size. Genasun GV-5: 83.2 x 48.8 = 4,060 mm2. Starlink step-up: 66 x 57 = 3,762 mm2. Our charger block is 3,494 mm2, boost + switch 2,029 mm2. | `~/dome/dome_cad/TEDX_DESIGN.md:155`, `:156`; `out/G1_blocks.txt` |
| 3 | Two blocks are 34 % of all boxes: charger 3,494 + boost 1,648 = 5,142 of 15,107 mm2. | `out/G1_blocks.txt` |
| 4 | The charger's size comes from voltage and from TI's capacitor minimum, not from amps. 11 polymer capacitors are 52 % of its courtyard (1,196 of 2,321 mm2). TI asks for 80 uF after derating on each side; 100 V parts are needed on the panel side. | script section 2; `state/datasheets/bq25756.md` lines 112, 113, 426; `state/datasheets/bulk_caps.md` A1 |
| 5 | Blocks added or grown by decisions after the SPEC: second battery input (D-021), reverse-battery stage (D-013, D-017), each dock port from one switch chip to 40 parts (D-008), wing and second-pack temperature inputs (D-018, D-021), links, selector and jumpers (D-016). | `state/DECISIONS.md` |
| 6 | Connectors take 1,921 mm2 and 85.5 mm of edge. Pin counts were raised to stop mix-ups (PV has 6 circuits, 2 used). | `out/G1_blocks.txt` section 2; `state/DECISIONS.md` D-014 |
| 7 | Fill is only 65 to 75 %. The 4-layer stack's inner copper is 0.0152 mm and carries about 3 A at most, so every bus runs on the outer layers beside the parts. | `state/calcs/layer_count.md`; `out/G1_blocks.txt` section 3 |
| 8 | The 15,107 mm2 already leaves out the two spare outputs and the outside-sensor port (891 mm2). Those two cuts are not approved. | `out/G1_blocks.txt` section 5; D-020 item 2. Touches PWR-025, CON-005, PWR-027, SNS-003, CON-007, PRT-010. **owner** |

## 2. Every block

Fill = cy / box. Mega prompt 19.1 budgets cy x 1.5, a fill of 67 %. "SPEC" = block of SPEC 1.2.

| Block | What it does | Requirements | SPEC or added | Box mm2 | cy mm2, fill | What drives the area |
|---|---|---|---|---|---|---|
| charger | Charges the battery from the panels and tracks their best power point. | PWR-001 to 006, 013 to 017, 030; REL-006, REL-007 | SPEC B1. Grew: polymers (D-016 F3), exit link (F7), second current resistor (D-009) | 3,494 | 2,321, 66 % | 7 x 12 mm polymers 788 (34 %); 4 x 7 mm polymers 408 (18 %); inductor 204; 4 FETs 176; 47 x 0603 203; 10 test pads |
| boost | Raises battery voltage to 30 V for the dish. | PWR-008, 019, 020; REL-006, REL-008 | SPEC B12. Grew: output TVS, link, selector (D-016 F6 to F8) | 1,648 | 1,088, 66 % | 2 x 12 mm polymers 225; inductor 204; 12 x 1210 177; 3-position selector 50 |
| mcu | Supervisor processor, flash, clock, reset chip. | MCU-001, 003, 006, 007; PWR-034 | SPEC B8, B9. RP2350B (10 x 10) instead of A (D-008) | 916 | 394, **43 %** | Processor 125; flash 54; 8 test pads 50; SWD pads 40. 522 mm2 is room: crystal and fan-out |
| pi | 5.1 V 5 A supply for the Pi with a reverse-blocking FET. | PWR-007, 018; PRT-006; REL-006 | SPEC B10. 8 A buck, FET instead of eFuse (D-008); link (D-016 F7) | 790 | 426, **54 %** | Inductor 152 (36 %); 9 large ceramics 112; FET 46; link 29; load pads 25 |
| port1, port2 | Connects a wing pack only when it is safe; trips on a short. | PRT-004, 013, 015; PWR-028, 029; CON-002 | SPEC B4 was one switch chip. Now 40 parts (D-008); wing temperature input (D-018 item 3) | 601 each | 392, 65 % | See section 6 |
| in1 | Fuse and reverse-battery stage for pack A1. | PRT-003, PRT-009; INT-005; CON-014 | Fuse: SPEC B3. Stage: **added** (D-013, D-017; PRT-009 is not a seed requirement) | 578 | 411, 71 % | Fuse holder 148 (36 %); stage 257 (28 parts) |
| in2 | The same for pack A2. | as in1 | **Added** (D-021 item 4; not confirmed by Adi) | 578 | 411, 71 % | as in1 |
| bar | Counts battery current, clamps surges, master load cut. | SNS-001, 005; INT-002; PRT-008; PWR-022, 023; REL-009 | SPEC B5, B6, B3 | 578 | 309, **54 %** | 2 FETs 85; TVS 66; shunt 29; jumper header 22; 4 test pads |
| aon | 3.3 V for the processor from battery or panel. | PWR-010, 011, 012 | SPEC B7. 100 V part because of the solar leg (D-008) | 425 | 283, 67 % | Inductor 53; 5 x 1210 74; regulator 40; TVS 33 |
| coin | Holds the clock's coin cell. | MCU-003; CON-012 | SPEC B9 | 410 (+400 slide path) | 410, 100 % | One clip, 23.4 x 17.5. The cell slides in over 20 mm of bare board |
| audiomoth | Switches AudioMoth power and passes its USB data. | PWR-026; PRT-011; CON-009 | SPEC B14 | 393 | 262, 66 % | Two GH headers 158 (60 %); 150 uF capacitor 42 |
| switch | Turns the dish feed on and off with a current breaker. | PWR-009, 021, 033; PRT-005; SNS-009 | SPEC B12. LM74910 + 2 FETs (D-008) | 381 | 249, 65 % | 2 FETs 85; 17 x 0603 73; shunt 29; clamp diode 24 |
| usb | Service USB-C socket, BOOTSEL and RUN buttons. | MCU-002, 010, 012 | SPEC B18 | 288 | 217, 75 % | Socket 100; two buttons 86 |
| pv | Panel fuse, surge clamp, reverse-polarity FET. | PRT-001, 002, 007, 016 | SPEC B2 (D-011) | 256 | 174, 68 % | TVS 66; FET 44; fuse 27 |
| pisig | Pi ID memory, I2C isolation, shutdown and heartbeat lines. | HAT-001; PRT-014; MCU-011; FWH-004; REL-009 | SPEC B11. Isolation and extras: D-008, D-016 F9, F10, F15 | 237 | 147, 62 % | Memory 43; jumper header 22; isolator 20 |
| shared | References, reset chip, buffer and converter for both ports. | PRT-015; PWR-028 | **Added** (D-008; converter for wing sensors D-018) | 227 | 144, 64 % | 2 references 27; buffer 24; converter 22 |
| button | Panel button and its light. | CON-008; PRT-012 | SPEC B17 | 171 | 114, 67 % | GH header 79 (69 %) |
| ts2 | Stops charging if pack A2 is too hot or cold, without firmware. | none names it (PWR-006 asks for one pack) | **Added** (D-021 item 7) | 115 | 75, 65 % | 9 x 0603; comparator |
| ntc1, ntc2 | Sockets for the two A-pack temperature leads. | PWR-006; SNS-007 (ntc1) | ntc1: PWR-006. ntc2: **added** (D-021) | 46 each | 46 | GH header |
| sht | Humidity sensor inside the box. | SNS-002 | SPEC B15 | 7 | 6 | - |
| connectors | Seven headers on the edge. | CON-001 to 006; INT-003, INT-004 | SPEC 1.3; D-014, D-017 | 1,921 | - | Pi 475; PV 374; batteries 2 x 259; Starlink 231; docks 2 x 162 |

## 3. Lever 1: charger (3,494 mm2)

**Is it oversized?** Not against the panel on file. Against the packs alone, yes.

| Compare | Figure | Source |
|---|---|---|
| Charger design current | 8 A out, peak 10.6 A, inductor needs 13.2 A saturation | `charger_bq25756.md` section 6 |
| Hardware ceiling | 8 A (PWR-003) | `state/requirements.json` |
| One pack | 2.25 A standard, 3.45 A maximum | `two_pack_a.md` line 14 |
| Two A packs, split unknown | safe total is one pack's figure: 2.25 / 3.45 A | `two_pack_a.md` 3.2 |
| Four packs | 9.0 A standard; firmware ceiling 10.35 A | `two_pack_a.md` 3.2 |
| The 8 A is output, not battery current | At midday full load the loads take 7.1 A, about 0.9 A reaches the packs | `thermal.md` line 179 |
| Panel on file | 198 W assumed (2 x 100 W). 8 A x 14.2 V = 114 W | `charger_bq25756.md` 7.3 |
| Panel in the old parts list | "Solar panel 50-65 W, Voc <= 22 V" with a 5 A Genasun; Renogy panels listed as "not used in Dome" | `~/dome/dome_cad/bom/bom.json:1624`, `:1632` |

The two panel entries disagree. D-004 took the 2 x 100 W string from `dome_a_board/design/prompt.md:258`. **The real panel is not on file.**

**What a lower maximum current would save: little.**

| Part | Sized by | Line | At 5 A |
|---|---|---|---|
| Inductor SRP1265A-100M, 204 mm2 | 8 A, peak 10.6 A; already at 81 % of its rms rating (over the 80 % rule) | `charger_bq25756.md` section 6; `srp1265a.md` lines 56, 72 | A 10 x 10 mm class part. No such 10 uH part is on file. About 78 mm2 [est, scaled] |
| 4 FETs, 176 mm2 | Voltage: 100 V for cold Voc + clamp (PWR-016) | `pv_cold_voc.md`; `pv_input.md` | No change. Less heat: Q1 is marginal at 8 A (`thermal.md` line 58) |
| 2 sense resistors, 66 mm2 | 5 mohm fixed by the chip; 0.32 W at 8 A in a 1 W part | `charger_bq25756.md` section 2 | Smaller 5 mohm part not on file |
| 7 x 12 mm polymers, 788 mm2 | 80 uF minimum x -20 % tolerance x 100 V rating. Not current | `bulk_caps.md` A1; `B01_charger.yaml:126` | **No change** |
| 4 x 7 mm polymers, 408 mm2 | 80 uF minimum on the output; four give 125 uF | `B01_charger.yaml:165`; D-016 F3 | No change with current; see 1a |

**Is buck-boost needed?** The string runs at about 36 V, above the 14.6 V battery. It falls below the battery only between the 13.6 V cut-off and 14.6 V (`charger_bq25756.md` section 6, last two rows). A half-shaded string sits at 15 to 18 V, just above the battery, and the calc calls shade "the normal case under canopy" (section 4). So the boost half works in a narrow band. Removing it needs a different controller (none on file) and changes SPEC B1.

| Lever | Saves (boxes) | Cost / risk | Requirements | Owner |
|---|---|---|---|---|
| 1a. Three output polymers instead of four (93.6 uF at -20 %, still over 80) | 154 [scaled] | Undoes part of D-016 F3. Takes 273 uA off the idle budget | none | no |
| 1b. Six input polymers + one more ceramic | 147 [scaled] | 72 uF + ceramics is about 80 uF at 52 V, on curve readings: no margin | none, but at TI's floor | no, not advised |
| 1c. Design for 5 A | about 78 [est] | Loads + charging share 5 A. Needs a new inductor datasheet | PWR-003, FWH-002 | **owner** |
| 1d. If the panel is a 22 V class part: 3 x 35 V polymers on the input | 725 [scaled] | Only valid for that panel. Buck-boost then essential. Surge clamp to redo | SPEC 1.1, PWR-001, PRT-001 | **owner** (panel fact) |
| 1e. Buck-only controller | about 190 [scaled] | New chip, not on file; one board spin; loses half-shade harvest | SPEC B1 | **owner**, not advised |

## 4. Lever 2: Starlink boost (1,648) and switch (381)

| Question | Answer | Source |
|---|---|---|
| Who asks for 30 V? | PWR-008 ("30 V at >= 2.2 A from a 10.5 V bus"); SPEC B12; SPEC 1.1 "Fed at 30 V so it never browns out as the battery sags" | `state/requirements.json`; `state/SPEC.md` |
| Dish input range | "12 to 48 V", marked *verify* in the SPEC; the same from retail listings | `state/SPEC.md` 1.1; `~/dome/dome_cad/v2/state/PROGRESS.md:132` |
| Has it run without a boost? | Yes. TEDx design: "No boost: the Mini runs on 12-48 V straight off the 12.8 V bus" | `~/dome/dome_cad/TEDX_DESIGN.md:268`, `:402` |
| Dish power | 25 to 40 W there; 60 W peak (*verify*) in the SPEC; the calc sizes for 66 W | `TEDX_DESIGN.md:104`; `SPEC.md` 1.1; `boost_lm5123.md` line 39 |
| Voltage at which the dish reboots | A bench test is planned. **Result not on file** | `TEDX_DESIGN.md:682` |
| Cable drop that motivated the boost | **Not on file.** Only "25 cm Starlink cable" | `TEDX_DESIGN.md:267` |
| Does the SPEC already allow battery feed? | Yes, as a fallback: REL-008 and mega prompt 16.4 ("it accepts 12 V and up") | mega prompt 16.4 |
| When must the dish run? | Never below 12.0 V on load: it is switched off there | `SPEC.md` 1.5 |

| Lever | Saves | Cost / risk | Requirements | Owner |
|---|---|---|---|---|
| 2. Feed the dish from the battery bus through the switch; no boost | **1,648 [box]** (1,549 net of package A). Also two 12 mm parts and about 3.8 W of heat gone (`boost_lm5123.md` line 566) | Dish sees 12.0 to 14.6 V less drops. If it reboots above about 11.5 V, run time is lost. Current about 6.3 A at 10.5 V [calc: 66 W / 10.5 V] instead of 2.2 A: the 20 AWG Micro-Fit circuit is over its derated figure (D-016 F8), so a bigger header or two circuits per pole. Output TVS to redo | PWR-008, PWR-019, PWR-020, REL-008, INT-003, SPEC B12 | **owner**. Needs the reboot voltage first |
| 2b. Keep the boost, ceramics instead of its two 12 mm polymers | 96 [scaled] | 11 more 1210 parts; frees the 12 mm height | none | no |
| External sealed step-up on the cable (66 x 57 x 22) as the fallback | none on the board | Already allowed by mega prompt 16.4 | - | - |

The switch (381) stays in every case: PWR-009, PWR-021, PRT-005.

## 5. Lever 3: battery inputs (2 x 578), bar (578), headers (2 x 259)

What PRT-009 says: "Reverse-connected battery at port A does not damage the board; path analysed and saved." It was added by this project (not a seed), from critic item 8 of the mega prompt.

What keyed plugs and fuses alone give:
- The Mini-Fit plug goes in one way only (SPEC 1.3, INT-004). Only a wrongly crimped harness can reverse a pack.
- If that happens, -14.6 V reaches pins rated -0.3 V: charger output, INA228, always-on regulator (D-013).
- The fuse does not help. It is 10 A; the pack limits itself at 7 A (D-018). It would not blow.
- So keyed + fuse **does not meet PRT-009 as worded**. It needs a written exception.
- The active stage does not fully meet it either: three windows remain open (D-017).

| Lever | Saves | Cost / risk | Requirements | Owner |
|---|---|---|---|---|
| 3a. Remove both stages, keep fuses | 722 [scaled] (631 net) | A mis-crimped harness destroys the board. Mitigation: test every harness before first use | PRT-009 | **owner** |
| 3b. Plain stage as TI draws it (drop the 17 parts beyond that circuit, D-017) | 326 [scaled] (261 net) | Does not block a reversed pack plugged onto a live bus | PRT-009 | **owner** |
| 3e. Battery headers 4 to 2 circuits (no plug loop) | 195 [box], 7.7 mm of edge | Same exception as D-017 point 1 | PRT-009, CON-001 | **owner** |
| 3c. One blade holder + one soldered fuse | 170 [scaled]; one 15 mm part fewer | Second pack's fuse not replaceable in the field | INT-005, CON-014 | **owner** |
| Shared stage for both packs | 263 cy (`two_pack_a.md` 1.5) | Ruled out: a reversed pack shorts across the good one (F-57) | PRT-009 | not advised |
| 3d. Remove the master load cut | 275 [scaled] (241 net) | Every load already has its own switch (Pi buck enable, dish switch, USB switch). Loses the single cut below 11.0 V and the loads' reverse protection | PWR-022, PWR-023, SPEC B6, SPEC 1.5 | **owner**, not advised |
| One A pack instead of two | 998 [box] (in2 578, header 259, ntc2 46, ts2 115) | Half of A's energy; R-009 back in full | D-021 | **owner** (he asked for two) |

## 6. Lever 4: dock ports (2 x 601 + 227 shared)

Per port, from `b04_port.json` (script section 4):

| Sub-function | cy mm2 | Box share | Asked by |
|---|---|---|---|
| Switch: 2 back-to-back FETs + LM74502 | 104.5 | 160 | PRT-004, PWR-029, CON-002 |
| Port TVS | 65.7 | 101 | REL-005 |
| Current sense: shunt + amplifier | 59.2 | 91 | PRT-015; charge share per pack (`two_pack_a.md` 3.2) |
| Wing temperature input (header, clamp, 5 resistors) | 86.7 | 133 | **No requirement.** D-018 item 3 |
| Hardware trip: comparator + latch | 36.7 | 56 | PRT-015. The LM74502 has no current limit (`lm74502.md` line 200) |
| Port voltage sense | 20.5 | 31 | PWR-028, PRT-013 |
| Test pads | 18.8 | 29 | REL-012 |

Shared strip (227): two references and threshold string for the trip (PRT-015), reset chip, buffer (PWR-028), I2C converter for the wing sensors (D-018).

No single chip does both-way conduct and both-way block (D-008, F-17), so the switch, sense and trip stay.

| Lever | Saves | Cost / risk | Requirements | Owner |
|---|---|---|---|---|
| 4a. No wing temperature inputs | 308 [scaled] (276 net) | Wings charge with no temperature check; only A's sensor gates the charger | none by text (PWR-006 names one pack); a safety choice | **owner** |
| 4b. Second A-pack comparator out; firmware reads that sensor | 115 [box] (80 net) | No protection for A2 with dead firmware. The converter's AIN2 is free (`B04_ports.yaml:266`) | none by text; D-021 item 7 offers it | **owner** |
| 4c. Smaller port TVS body | about 101 [est] | No 15 V part in an SMB body on file | PRT-013 | no, needs a datasheet |

## 7. Lever 5: connectors (1,921 mm2, 85.5 mm of edge)

| Alternative | On file | Saves | Cost / risk | Requirements | Owner |
|---|---|---|---|---|---|
| Vertical power headers | None fits under the 15.6 mm limit: Micro-Fit 17.56, Mini-Fit 23.5 or more, Mega-Fit 30.4, JST VH 16.5 mm mated (`connectors.md` section 16 item 11) | 0 | - | - | - |
| 5a. Soldered dock leads | Accepted by the enclosure side (PACKING.md line 506, exchanges 36 / 39) | 323 [box], 12.8 mm of edge; pads not counted | Leads cannot be unplugged at the board | INT-001 ("no soldered pigtails"), CON-011 | **owner** |
| 5b. PV header 6 to 4 circuits | 39-30-1040 is the fallback in `connectors.md` 3.3 | 115 [box], 4.6 mm | Only after 3e, or PV and battery plugs match | INT-004, CON-003 | **owner** (with 3e) |
| PV header 2 circuits | same family | 212 [box] | Same part as a dock or battery header: a 52 V plug fits a battery socket | INT-004, CON-003 | not advised |
| JST VH for PV or docks | `connectors.md` section 12: 10 A, 8 A derated, 8.5 mm high | width **not on file** | Not better than Mini-Fit by that file | - | - |
| 5c. Pi header 14 to 12 circuits | Two circuits are empty (D-016 F1) | 55 [box], 3 mm | Stock of the 12-circuit part not on file | none | no |
| 5d. Plug straight onto the Pi's 40-pin row | "Direct mating would save the header and its 26.75 mm of plug room" (PACKING.md line 213) | 475 [box], 26.2 mm | **Ruled out by Adi** ("nothing on top of the Pi", CAD_SYNC exchange 50) | CON-006, MEC-001c | closed |
| GH headers with fewer pins | AudioMoth uses 5 and 7 pins, button 6, to stop mix-ups (D-014 point 4) | about 25 to 40 | Mix-ups possible | INT-004 | not advised |

## 8. Lever 6: low-current blocks

| Block | Idea | Saves | Cost / risk | Requirements | Owner |
|---|---|---|---|---|---|
| coin + slide path (810) | 6a. Lay the slide path over test pads, a header set-back strip or the board edge. The path may hold pads (`ui_coin.json` keep-out) | 400 [box] | Needs a place in the layout; unproven | none | no |
| coin | Smaller cell, supercap, or top-loading holder | **not on file** (no datasheet; RTC draws 115 nA typ, `rv-3028-c7.md` line 72) | - | MCU-003, CON-012 | **owner** |
| coin | Other holder on file (BS-08-B2AA002, 24.1 x 15.7) | 0 | -25 C only (`connectors.md` slot 9) | - | - |
| usb (288) | 6b. BOOTSEL and RUN as pads, not buttons | 116 [scaled] | Tweezers instead of a finger | none (MCU-002 "accessible", MCU-012 "pad or button") | no |
| usb | 6c. No service USB-C; flash through the SWD pads | 160 more | Needs a debug probe in the field | MCU-002, MCU-010, SPEC B18 | **owner** |
| mcu (916) | 7a. Box is at 43 % fill; the 19.1 budget gives 591 | 325 [est] | Crystal keep-out and fan-out may not allow it | none | no |
| mcu, pisig | 6d. Flash in WSON 6 x 5 (`w25q128jv.md` line 12), ID memory in TSSOP-8 (in stock, `cat24c32.md` line 9) | about 73 [est] | Part number changes; new footprints | none | no (logged swap) |
| mcu | Back to the smaller RP2350A | not computed | Needs a mux and an expander (D-008): no gain | - | - |
| aon (425) | 8c. Remove the unfitted second output capacitor footprint | 22 [scaled] | - | none | no |
| aon | Drop the solar leg, use a small low-voltage regulator | not computed | Board cannot wake from sun with a dead battery | PWR-011, PWR-012 | not advised |
| audiomoth (393) | 60 % is two headers; see lever 5 | - | - | - | - |
| button (171), pisig (237), shared (227), ts2 (115) | 8b, 4b, 7b, 7c below | - | - | - | - |

## 9. Lever 7: density

Passives in the reduced scope, counted from the module files (script section 3):

| Package | Count | cy mm2 | Where most are |
|---|---|---|---|
| 0402 | 134 | 230 | mcu 38, pisig 17, ports 16 each, pi 16 |
| 0603 | 164 | 709 | charger 47, boost 25, switch 17, in1 / in2 14 each |
| 0805 | 19 | 124 | charger 5 |
| 1206 | 20 | 209 | charger 8, pi 5 |
| 1210 | 27 | 397 | boost 13, charger 5, aon 5 |
| 2512 | 7 | 223 | shunts and sense resistors |
| Test pads (1.5 mm) | 51 | 319 | charger 10, mcu 8 |
| Links, selector, load pads, jumper headers | 11 | 243 | charger, boost, pi, bar, pisig |

| Lever | Saves | Cost / risk | Requirements | Owner |
|---|---|---|---|---|
| 7b. 106 x 0603 resistors to 0402 | 411 [scaled] | Working voltage and anti-sulfur stock of 0402 parts **not on file**; PV-side resistors may have to stay | REL-004 to re-check | no |
| 35 x 0603 capacitors (not 100 V) to 0402 | 144 [scaled], **not counted** | A 50 V 0.1 uF 0402 part is not on file; bus-side parts need 50 V for the 50 % rule | REL-002 | no, needs datasheets |
| 7c. Test pads 1.5 to 1.0 mm | 190 [scaled] | Harder to probe by hand | none (REL-012 floor is 1.0 mm) | no |
| 7a. mcu, pi, bar boxes down to cy x 1.5 | 589 [est] | Unproven until redrawn | none | no |
| Two-sided assembly: mcu, aon, shared, ts2, sht under the board | 1,691 [box] off the top (`out/G1_blocks.txt`) | Second assembly side; cost **not on file** | none (D-020 item 3) | **owner** (cost) |
| 6 layers | No box saving. Buses move inside, so fill can rise. About 75 to 80 % [est, unproven] against 65 to 70 % | Price and lead time **not on file** ("NOT QUOTED", `layer_count.md` line 23). SPEC says 4 layers | DFM-004, PLC-005, SPEC 1.4 | **owner** |

Copper outside the boxes today: 872 mm2 on top, 223 mm2 of via fields, 365 mm2 of screw keep-outs, on a layout with buses missing (`out/G1_blocks.txt` section 3). This is what 6 layers would move.

## 10. Lever 8: other findings

| Finding | Saves | Requirements | Owner |
|---|---|---|---|
| 8a. Three pairs of dummy-load pads (charger, boost, pi). REL-006 asks for a link, not for load pads; a load can land on the link pads | 124 [scaled] | none | no |
| 8b. Two 2.54 mm jumper headers, 8.6 mm tall (force-on). A solder jumper does the same | 46 [scaled] | none (REL-009 says "jumper") | no |
| 8d. Three layers of load switching: master cut, then a switch per load. The dish switch also has its own reverse-blocking FET | 65 [scaled] for that FET | needs another controller, not on file | no |
| Derating rules that force big parts: 100 V polymers at 53 % steady (87 % only in a surge); boost output polymers at 34 % of 100 V because no 50 or 63 V part is on file; charger inductor at 81 % | - | REL-002. `derating.md` lines 210, 220; `srp1265a.md` line 56 | - |
| Two 15 mm fuse holders; INT-005 asks for one | see 3c | INT-005 | **owner** |
| Wing and A2 temperature circuits: no requirement names them | see 4a, 4b | - | **owner** |
| Spares and outside-sensor port: already out of the 15,107 | 891 if they return | PWR-025, CON-005, PWR-027, SNS-003, CON-007 | **owner** |

## 11. Ranked levers

Net = after package A (no double count). Edge = mm of plug edge freed.

| Rank | Lever | Saves mm2 | Cost / risk | Owner |
|---|---|---|---|---|
| 1 | Two-sided assembly (5 low blocks under) | 1,691 off the top | Second assembly side, cost not on file | y |
| 2 | 2. Dish from the battery bus, no boost | 1,648 (1,549 net) | Needs the dish's reboot voltage; bigger dish header | y |
| 3 | 6 layers | fill, not boxes: about 10 % of board area [est] | Price not on file; SPEC says 4 | y |
| 4 | 1d. 35 V input capacitors, if the panel is a 22 V part | 725 | Depends on the real panel | y |
| 5 | 3a. No reverse-battery stages | 722 (631 net) | PRT-009 exception | y |
| 6 | 7a. Tighten mcu, pi, bar boxes | 589 | Unproven | n |
| 7 | 7b. 0603 resistors to 0402 | 411 | Part ratings to check | n |
| 8 | 6a. Coin slide path over pads or edge | 400 | Unproven | n |
| 9 | 5a. Soldered dock leads | 323, edge 12.8 | INT-001 | y |
| 10 | 4a. No wing temperature inputs | 308 (276 net) | Safety choice | y |
| 11 | 3d. No master load cut | 275 (241 net) | PWR-022; not advised | y |
| 12 | 3e. Battery headers to 2 circuits | 195, edge 7.7 | PRT-009 exception | y |
| 13 | 7c. Test pads to 1.0 mm | 190 | Probing | n |
| 14 | 3c. One blade fuse + one soldered | 170 | INT-005 | y |
| 15 | 6c. No service USB-C | 160 | MCU-002 | y |
| 16 | 1a. Three output polymers | 154 | none | n |
| 17 | 8a. No dummy-load pads | 124 | none | n |
| 18 | 6b. Pads instead of two buttons | 116 | none | n |
| 19 | 5b. PV header to 4 circuits (with 3e) | 115, edge 4.6 | INT-004 | y |
| 20 | 4b. A2 comparator to firmware | 115 (80 net) | Safety choice | y |
| 21 | 2b. Boost output in ceramics | 96 | none | n |
| 22 | 1c. Charger for 5 A | about 78 | PWR-003 | y |
| 23 | 6d, 5c, 8b, 8c | 73, 55, 46, 22 | none | n |
| - | 5d. Plug onto the Pi header | 475 | ruled out by Adi | closed |

## 12. Three packages

Boxes include connectors and the slide path, as in `out/G1_blocks.txt` section 4. Today: 15,107 mm2 of boxes; 23,241 mm2 at 65 % fill; 20,142 mm2 at 75 %.

| Package | Levers | Boxes mm2 | Board at 65 % | Board at 75 % | Same, low blocks under the board: 65 % / 75 % |
|---|---|---|---|---|---|
| Today | - | 15,107 | 23,241 | 20,142 | 20,640 / 17,888 |
| **A. No requirement touched** | 1a, 5c, 6a, 6b, 7a, 7b, 7c, 8a, 8b, 8c | 13,001 | 20,001 | 17,334 | 18,106 / 15,692 |
| A without its three estimates (7a, 7b, 6a) | 1a, 5c, 6b, 7c, 8a, 8b, 8c | 14,401 | 22,155 | 19,201 | - |
| **B. Small requirement changes** (A plus) | 5a, 3e, 5b, 6c, 4b, 3c | 11,960 | 18,400 | 15,947 | 16,628 / 14,411 |
| B plus the dish without the boost | 2 | 10,412 | 16,018 | 13,882 | 14,245 / 12,346 |
| **C. Aggressive** (B plus) | 2, 1c, 3a, 3d, 4a | 9,185 | 14,131 | 12,247 | 12,424 / 10,767 |

Yardsticks: first envelope 174 x 66.5 = 11,571 mm2. Two packs 2 x 110 x 71 = 15,620 mm2.

Reading it:
- A alone does not reach the size of two packs. 1,400 of its 2,106 mm2 rest on three unproven items.
- B needs these decisions from the owner: INT-001 (soldered dock leads), PRT-009 (2-circuit battery plugs), INT-004 (PV plug), MCU-002 (no USB-C), INT-005 (one blade fuse), and the A2 temperature choice.
- Only "B + no boost" at 75 % fill, or C, gets under two packs. 75 % fill has not passed the checks on 4 layers.
- The first envelope (11,571 mm2) is reached only by C with parts under the board at 75 % fill. That is every cut at once.
- Lever 1d (a 22 V panel) is in no package. If true it takes a further 725 mm2 and all 12 mm parts off the charger.

## 13. Facts not on file that would change the answer

1. **The real solar panel.** Two entries disagree: 2 x 100 W in series, Voc 46 V (D-004), or one 50 to 65 W panel, Voc <= 22 V (`~/dome/dome_cad/bom/bom.json:1624`). Decides lever 1d (725 mm2), the 100 V parts and whether 8 A can ever be reached.
2. **The voltage at which the Starlink Mini reboots**, and its real peak and average power. The bench test of `TEDX_DESIGN.md:682` has no recorded result. Decides lever 2 (1,648 mm2).
3. **The Starlink Mini's accepted input range from Starlink's own document.** The file has "12 to 48 V" from the SPEC (marked *verify*) and from retail listings only.
4. **The cable drop that motivated the boost.** No figure anywhere.
5. **JLCPCB price and lead time** for 6 layers and for two-sided assembly (`layer_count.md`: NOT QUOTED).
6. **What fill 6 layers allows.** No layout has been tried on 6 layers.
7. **Sun reaching the panels under the canopy** (`charger_bq25756.md` 7.3: NOT FOUND). Decides whether a 5 A charger loses energy.
8. **A 10 uH inductor for 5 A** in a 10 x 10 mm body; a 5 mohm sense resistor smaller than 2512. No datasheets.
9. **0402 parts:** working voltage of 0402 resistors, anti-sulfur 0402 stock, a 50 V 0.1 uF 0402 capacitor.
10. **A smaller coin cell, a supercap backup, or a top-loading holder.** No datasheets.
11. **Width of the JST VH side-entry header** and stock of the 12-circuit Micro-Fit header.
12. **Whether Adi has confirmed two packs in A** to this session (D-021 says not yet). One pack would take 998 mm2 off.
13. **Pack internal resistance and split between packs** (`two_pack_a.md` 1.2). Decides the true charge ceiling.
