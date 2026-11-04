# Dome P1: CAD to PCB interface sheet

Board: `dome_a_board` at commit 9b9f5d8 (3 Nov 2026). Its outline and placement are the same as fb0cbd7. Enclosure: Dome P1 rev 5 (`scripts/layout_p1.py`).

Sources:
- PCB side: `../dome_a_board/design/board.yaml`, `design/placement/*.yaml`, `docs/connector_table.md`, `docs/heights.md`.
- CAD side: `scripts/layout_p1.py`, checked in `reports/audit_p1.md`.

**Frames.** Board frame (KiCad, top side up):
- x = 47 - dish x
- y = dish y + 127.5

So the board's rear edge (y 0) sits at dish y -127.5, toward A's tail. The front edge (y 66) sits at dish y -61.5, toward the dish centre. The board's top side faces the dish.

## 1. Board

| Item | PCB says | CAD P1 uses | Match |
|---|---|---|---|
| Outline | 94 x 66 rectangle, no chamfer | 94 x 66 at dish x -47..47, y -127.5..-61.5 | yes |
| Tab | x 10..30, y -5..0 (rear edge, under J101) | zone "PCB tab (J101)" at dish x 17..37, y -132.5..-127.5, over open air beside the plate | yes |
| Thickness | 1.6 | 1.6 | yes |
| Mounting holes | M3 at (5,5), (89,5), (5,61), (89,61) | same 4 positions, into M3 tapped holes in the heat plate | yes |
| Standoffs | "4 mm brass standoffs on the cover" | **M3 x 3 nylon spacers + M3 x 8 nylon screws** on a flat 3 mm aluminium plate | **no**: see mismatch 2 |
| Board bottom above the metal | 1.5 mm (gap pad 1.5 mm) | **3.0 mm** (gap pad 3.5 mm squeezed to 3.0) | **no**: see mismatch 3 |
| Gap pad plan | x 2.5..91.5, y 11..57 | x 2.5..91.5, y 12..56 (1 mm off the THT tail rows) | about the same (1 mm smaller in y) |
| THT pockets | rear y 5..11, J101 x 12..30.5 y 2..14, front y 56..64 (v53 machined pockets) | no pockets: the plate is flat. THT tails sit 1.2 mm above the plate with 3.0 mm of air, off the pad | ok (more room than asked) |
| Parts, top side | 14 mm everywhere, 15.5 in the rear strip y < 14 | zones of 14 and 15.5 mm. A's brick sits 3.1 mm above the 14 mm zone and 1.6 mm above the 15.5 mm strip | yes |
| Bottom side | test pads only, no parts | nothing below except the gap pad and spacers | yes |
| Tallest part | J101 at 13.0 mm (rear strip, limit 15.5). C418 at 11.9 (limit 14). J302 mated at 12.0 | checked against the populated envelope STEP: 0 mm3 against every part and zone | yes |
| Board frame in board.yaml | `kicad_y = dish_y + 142` (v53) | `+ 127.5` (P1) | **no**: documentation only, see mismatch 1 |

## 2. Connectors

Positions are the footprint origin in the board frame, from `design/placement/*.yaml`. The dish frame is computed. "Mating" is the direction the cable plug goes on.

| Ref | Function | Part number | Board xy | Dish xy | Height (mated) | Mating | CAD room |
|---|---|---|---|---|---|---|---|
| J101 | Battery A + B-bus in | Molex Mini-Fit Jr 39-30-1080 (2x4 RA) | (13.4, 4.5), on the tab. B+ pins x 13.4, A+ pins x 26.0 | (33.6, -123.0) | 13.0 | horizontal, toward -y (the tail) | "J101 plug room" x 17..38, 25 mm past the tab, up to 26 above the underside |
| J301 | PV in | JST VH S2P-VH (2-pin RA) | (69.8, 8.0) | (-22.8, -119.5) | 9.5 | horizontal, toward -y | "J301 plug room" x -26..-14, 30 mm past the edge |
| J302 | Battery NTC | JST GH BM02B-GHS-TBT (vertical) | (90.4, 40.6) | (-43.4, -86.9) | 12.0 | vertical (toward the brick) | 5.1 mm left above the mated plug for the cable to turn. Tight: use a pre-bent GH lead |
| J401 | Starlink 15 V + Witty Pi out | Molex Micro-Fit 3.0 43045-0609 (2x3 RA) | (18.5, 53.05) | (28.5, -74.5) | 10.5 | horizontal, toward +y (the tip) | front plug room, 20 mm. Starlink lead runs forward to the well cover's M12 gland. Witty Pi lead runs back along harness channel R |
| J501 | Pi link | JST GH SM12B-GHS-TB (12-pin RA) | (64.8, 62.65) | (-17.8, -64.9) | 4.2 | toward +y | front plug room. Lead runs back along harness channel L (new in rev 5) |
| J502 | Switch LED | JST PA S02B-PASK-2 | (81.5, 57.7) | (-34.5, -69.8) | 6.5 | toward +y | front plug room. Lead goes to the switch on the rear face (dish x 14) |
| J503 | SWD (Tag-Connect TC2030-NL) | footprint only | (58.6, 50.4) | (-11.6, -77.1) | probe | vertical | bench only: the brick covers it once A is assembled. Flash the MCU before the cover goes on |
| J504 | Qwiic sensor | JST SH SM04B-SRSS-TB | (49.8, 62.65) | (-2.8, -64.9) | 3.0 | toward +y | front plug room. Lead goes to the sensor breakout at dish x -48..-28, y -163..-140 |

## 3. Holes in the housing

| Item | Housing hole | Board side |
|---|---|---|
| Power switch + LED ring | 12 mm hole, rear face, dish x 14, 33 mm up from the underside (rev 9) | J502 by cable (no line-up needed) |
| PV in | M12 gland, rear face, x -14, 33 mm up (rev 9) | J301 by cable, routed up over the inline fuse (150 to 200 mm lead); MC4 pigtail outside |
| AudioMoth USB-C | 12 mm bulkhead, rear face, x 31 | to the Pi's USB-A (not the board) |
| Camera WiFi | RP-SMA bulkhead, rear face, x 0 | to the Pi (USB WiFi) |
| Breather vent | M12, rear face, x -31 | sensor breakout beside it |
| Starlink DC + Ethernet | M12 + M16 glands in the well cover, in A's tip | J401 (DC). Ethernet from the Pi |
| Board LEDs, buttons | none face the housing | nothing on the board has to line up with a hole |

## 4. Keepouts the PCB must respect

- Nothing taller than 14 mm (15.5 mm in y < 14). The brick is 1.6 to 3.1 mm above.
- Nothing past the outline + 3 mm at the sides (x 0 and x 94), or past the plug rooms front and rear.
- No parts on the bottom side. THT tails no longer than 1.8 mm below the board, and none over the gap pad (y 12..56 under x 2.5..91.5).
- Mounting holes need a 4 mm keep-clear for the M3 spacer and nylon screw head.

## 5. Mismatches to settle with the PCB project

1. **Board frame text.** `board.yaml` still describes v53 (`dish_y + 142`, heat insert, 1.5 mm gap). The board geometry is unchanged, and the PCB session confirmed on 3 Nov that this is documentation only.
2. **Standoffs.** The PCB says 4 mm brass. P1 uses 3 mm nylon, so the plated mounting pads don't short to the aluminium plate. The PCB project should confirm that the mounting holes are not used as ground.
3. **Thermal gap.** The PCB heat plan (`docs/heat_plan.md`) assumes a 1.5 mm pad. P1 has 3.0 mm, which roughly doubles the pad's thermal resistance. The PCB session is redoing the numbers (its POWER_BUDGET.md). For a 1 to 2 hour indoor demo the margin is large: the hottest part was 86 °C at 60 °C ambient against a 150 °C rating.
4. **Battery NTC.** J302 expects a battery thermistor. BatterySpace product 266 has no NTC lead on its listing, so tape a 10 k NTC (the B value the LT8491 network was designed for) to A's brick. If no NTC is fitted, the charger may refuse to charge. Confirm with the PCB project what an open J302 does.
