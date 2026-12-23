# Packing, eighth round (30 Nov 2026): outline U2 (plugs on the leg overhangs). STOPPED PART-WAY: no U2 layout passes placement yet

Status in one line: **Can the U reach a band depth near 70 mm? Not with today's blocks all on the board: at D = 70 the boxes would have to fill 87 % of it (80.5 % with the MCU and port references under a leg). The best fill reached so far is 69 % (U1) and 77 % (the 174 x 97 rectangle, failing). U2 does open the leg corners. One U2 arrangement was tried; at D = 87 it still fails 4 placement checks (the under-board MCU has no place). No buses were drawn. Nothing committed.** [calc] = script arithmetic.

| What | Assumption needing the enclosure | D on placement | Checks failing | What binds |
|---|---|---|---|---|
| U1 as round 7 (i, ii, iii) | none | 93 | 6 (corridors, returns, flow, fields, shared nets, metal) | leg corners closed by the short-end headers; hub stack 92.7 |
| U1 with the Pi header off the rail band | none | not re-packed | metal (Pi post) | the header must end at Xb 54 or start at Xb 71 to clear the Pi post, and start at Xb 34 or more to clear the band: only Xb 71..97.2 does both, and then the two battery headers do not fit the stretch. With answer D the band no longer matters IF the Micro-Fit tail is 6.5 mm or less (not on file) |
| U2, right leg 43, dock R soldered at port 1, MCU under the right leg | answers A, D of exchange 39 (given) | NOT reached. At 87: inside, screws, under, zones fail | + metal; buses not drawn, so corridors, returns, flow, shared nets, channels fail by default (18 of 28 pass) | the MCU block: under the right leg it sits under the PV header's and the Pi regulator's solder joints and the Pi buck's copper; on top there is no 36 x 25 mm place left under D = 87 |
| U2, right leg 54 | answer C (given) | not packed | | no gain found: see R8.4 |
| One-leg variants | | not packed | | legs are worth having only as far as they are reachable; not shown yet |

Files: `state/placement/outline_U2.json`, `scripts/floorplan_gen_u2.py`, `state/placement/layout_U2_min.json` (D = 87, modules and furniture only), `out/U2_min_D87_placement_check.txt`, `out/U2_min_D87_positions.txt`, `out/floorplan_U2_min.svg`. No `outline_U1a` files were made: the enclosure's answers arrived first and U2 replaces what-if A.

## R8.1 Area: why 70 is out of reach [calc from the module files]

Blocks 12 785 mm2 + connector footprints to the edge 1 921 + coin cell slide path 400 = 15 107 mm2 (reduced scope, two packs, comparator strip).

| D | Board mm2 | Fill, all on top | MCU + references under | also no dock headers |
|---|---|---|---|---|
| 70 | 17 340 | 87.1 % | 80.5 % | 78.7 % |
| 75 | 18 210 | 83.0 % | 76.7 % | 74.9 % |
| 80 | 19 080 | 79.2 % | 73.2 % | 71.5 % |
| 85 | 19 950 | 75.7 % | 70.0 % | 68.4 % |
| 90 | 20 820 | 72.6 % | 67.1 % | 65.5 % |

Reached so far: 68.9 % (U1 i, D 93), 67.8 % (U2 attempt, D 87), 77.2 % (R5_min rectangle, failing 8 checks). Bus strips are not in these figures. **To pack at 70 about 1 900 mm2 must leave the top side or the fill must reach 80 %.** Candidates, none decided: MCU + references under a leg (1 142 mm2, counted above); coin clip + slide path (810); the second input stage's small parts under the board (about 230); a narrower stage.

## R8.2 What U2 changes (from the arrangement tried)

| Leg | Stands on it | Fill | Neck (band to leg) | Must carry | Copper |
|---|---|---|---|---|---|
| right, 43 wide | PV header (overhang), PV block, Pi regulator, Pi signal cluster; MCU under (fails) | 68.1 % | Xb 0..27 at Yb 0, fully open: 27 mm | PV_POS 7.3 A, +5V_PI 5 A, VLOAD_PI 2.7 A | needs 3.25 + 2.0 mm on top and 1.0 mm bottom or 5 mm inner 2: about 7 of 27 mm on one layer. NOT drawn |
| left, 43 wide | dock L header (overhang), boost upright | 70.1 % | Xb 147..174 at Yb 0, fully open: 27 mm | SL_VIN 7.5 A, PORT2 12 A, SL_OUT 2.2 A | 3.25 + 6.25 mm on top, 4 mm inner 2: about 10 of 27 mm. NOT drawn |

- The PV block is off the band. The charger column is then Starlink header 20.7 + charger 47 + margins = 69 (was 82).
- The bank bar stands BESIDE the stages, lane level with their tops (module turned, not mirrored). Hub column: headers 25.5 + strip 3.9 + stage 25.5 = 54.9, + a 7 mm bus strip = 62.7 with the edge margin (was 92.7). Cost, by distance, not drawn: the charger output runs about 95 mm to the shunt (about 13 mohm, 0.85 W at 8 A [calc] for 3.5 mm on 1 oz).
- The boost fits the left leg beside the dock L header. The switch stands in the band above it.
- PV + dock R on one overhang does not fit (14.8 + 1 + 6.4 = 22.2 mm against 16): dock R is soldered at port 1, in the band left of the battery headers. **This depends on where the dock R lead arrives**: it now has to reach about Xb 100 on the lower edge.

Stack sums per band column, this arrangement (Yb, before the edge margin 0.75):

| Column (Xb) | Stack | Sum |
|---|---|---|
| 0 to 27 | free neck, charger from D - 47.75 | charger sets it |
| 27 to 75 | Pi header 18.2 / Starlink header 20.7, charger 47 | 68.0 |
| 75 to 79 | lane for the charger output | - |
| 79 to 125 | battery headers 25.5, strip 3.9, stages 25.5, bus strip 7 | 61.9 |
| 125 to 156 | port 2 19.3, switch 14.5 to 34.1, bar 36.3 to 54.9, references to 64.0, always-on supply to 81.1 | 81.1 |
| 79 to 117 | above the bus strip: coin clip turned, 23.4 deep from 62.6 | 86.0 |
| 160 to 173 | AudioMoth 20.0 to 50.5, button to 65.1, sensor | 70.0 |

**What binds is no longer a power column. It is the small blocks with no home: the coin clip with its 20 mm path (86.0), the always-on supply (81.1) and the MCU.** The zone under the charger (Xb 27..75, 47 mm wide) is only D - 69 mm deep and takes none of them below D = 87.

## R8.3 Checker and generator changes. No limit loosened without a stated source

| Where | Change | Limit: old -> new, reason |
|---|---|---|
| metal, rail bands | clear height over the rails read from the outline file (`rail_clear_mm`) | 3.5 -> 7.0 mm on U2 only. Reason: enclosure exchange 39, answer D (rails trimmed; tails to 6.5 mm fine). U1 and the rectangle keep 3.5. A joint whose tail length is not on file still FAILS |
| modules | a dock header is not wanted for a dock lead the layout solders (`lead_pads`) | old: both dock headers or none. Reason: exchanges 36 / 39 accept soldered dock leads |
| stretch | plug edges on a leg's top edge (side N). In `outline_U2.json` their room is entered as clear height + 3.5 mm set-back (24.6 and 24.1 mm), because the check measures from the mating face and asks 23.4 | no figure changed |

R5_min and U1_min_i re-checked after these changes: same results as before.

## R8.4 Right leg 43 to 54 wide

Not packed. From the boxes: the lower stretch would start at Xb 38. Pi harness + Starlink + two battery headers need 61.84 mm with gaps; the stretch would be 60.5. So 38 does not fit; Xb 36.6 is the limit (leg 52.6 wide). But any start right of Xb 27.8 puts the Pi header's plug room onto the Pi post (Xb 54..71). **43 is the widest right leg that keeps the Pi header clear of the post.** A wider leg also costs the SD card access (exchange 39).

## R8.5 Solder tail lengths (item 6)

| Part | Tail below the board | Source |
|---|---|---|
| Mini-Fit Jr right-angle header | 3.6 +/-0.76 mm below the seating plane: 2.76 mm past a 1.6 mm board at most | `state/datasheets/connectors.md` line 130 |
| Micro-Fit 3.0 right-angle header | NOT FOUND. The file gives 12.24 mm "over the tails" in depth (line 278), no length below the board | `connectors.md` lines 276 to 280; no figure in `kicad/dome-a-core/libs` either (only one Micro-Fit footprint file, marked DO_NOT_USE; its 3D file was not opened) |
| 2.54 mm jumper header, load pad pairs, USB-C shell legs | NOT FOUND | - |

## R8.6 Done and not done

Done: `outline_U2.json`; the three checker changes; `floorplan_gen_u2.py` with one arrangement; placement tried at D = 81 and 87; area table; tail lengths.

Not done: a U2 arrangement that passes placement; the 1 mm depth search; buses, returns, lanes and the full check on U2 (the failing list above is of a layout with no buses); the narrower input stage, the in-line stages, small parts under the board, the bar in a leg (item 2: only the bar beside the stages was tried); the Pi-header-off-the-band packing (arithmetic only); one-leg variants; a position list for a best layout (the file given is of the failing D = 87 attempt).

Open in the D = 87 attempt, exactly: MCU under the right leg is 0.0 to 0.15 mm from solder joints of J201, TP1001, JP1001 and under the Pi buck's copper; its crystal is 1.3 mm from U1001; J102 is 1.6 mm from Q401's gate pad; the test-pad strip stands in a post's keep-out; C821 is 0.95 mm from the outline; four Pi-header pins and JP601 stand over rail bands with no tail length on file.

## Next

1. Find the MCU a place: under the band at Xb 96..132, Yb 1..26 as in R5_min (needs the battery headers 1.2 mm further right and the dock R pads moved off that zone), or under the left leg clear of the boost's and the dock header's joints.
2. Then step D down from 87 in 1 mm; the coin clip and the always-on supply decide it.
3. Decide what leaves the top side (R8.1). Without that, expect D of 80 to 87, not 70.
4. Get the Micro-Fit tail length.

---

