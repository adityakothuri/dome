# Rev9 to rev10: what changes in the CAD

Every rev9 product, one line each. Rev10 is rebuilt from `rev10/layout.json` by `scripts/build_rev10_cq.py`; the shell, adapter, packs and stand are inherited unchanged from `scripts/layout_p1.py`.

| Rev9 part | Rev10 | Change |
|---|---|---|
| a_shell | **keep** | Rebuilt, identical to rev9 (volume 203439 mm³, 395 faces). New modules are VHB-mounted or carried on the cover, so no new bosses are needed |
| a_cover | **modify** | Plate window grows from 92 x 64 to **116 x 64** (x ±58, y -126.5 to -62.5). New **12.2 mm hole for the M12 sensor vent** at (21, -27). New **sensor chamber printed as part of the cover**: 30 x 30 footprint, 1.6 mm walls to u 20, 45° hip roof to u 34, two 4 mm posts for the BME688, a 6 x 3 cable slot. Volume goes from 60605 to 60700 mm³ |
| adapter | **keep** | Identical. Exported on its own as `step/rev10/dome_p1r10_adapter.step` |
| well_cover | **keep** | Identical. Its M12 gland now carries the 24 V Starlink lead |
| heat_plate | **modify** | Grows from 100 x 72 x 3 to **124 x 72 x 3** (x ±62). The four PCB tapped holes are removed. It now carries the boost, plus the GV-5 later |
| pcb_zone | **delete** | The custom PCB is dropped, along with its plug rooms (J101, J301, front plugs), its tab and its harness links |
| brick_A | **keep** | Same place. Now ordered with 18 AWG leads, and its PCM end faces -x |
| pi_stack | **keep** | Same 90 x 62 x 40 envelope and Pi posts. The contents are now named: Pi 5 + NVMe Base + 990 EVO Plus + Witty Pi 5 HAT+ + low-profile heatsink |
| powerpole_a/b L, R | **keep** | Rev9 positions kept, because nothing in the new layout reaches the rear corners |
| friction_hinge L, R | **keep** | |
| stand_panel | **keep** | |
| stand_bar | **modify** | **22 mm clearance hole** round the sensor vent's cap at (21, -27). Volume goes from 31240 to 28769 mm³ |
| b_side_l / r, lids | **keep** | Identical |
| brick_L / R | **keep** | |
| starlink_mini | **keep** | Reference only |
| (rev9 zone) B-bus fuse block, inline 15 A fuse, sensor breakout | **delete** | Replaced by the bus and fuses in the tip, the 10 A main fuse and the sensor chamber in the cover |
| **boost RSDW60F-24** | **new (bought)** | 50.8 x 25.4 x 10.5, case down on the plate at x -56 to -30.6, y -112 to -61.2 |
| **Relay 3 Click** | **new (bought)** | 57 x 25 x 20 in the tail bay, x ±28.6, y -160 to -134.6 |
| **bus + fuses** | **new (bought)** | 46 x 32 x 37 zone in the tip, x -44 to 2, y -58 to -26 |
| **BME688** | **new (bought)** | Inside the cover's sensor chamber, on its posts |
| **GV-5-MOD** | **new reserved zone** | 83 x 48 x 16 on the plate, x -22 to 61, y -114 to -66, plus its ribbon room |
| **USB WiFi adapter** | **new reserved zone (optional)** | Left of the Pi stack |
| **wiring lanes** | **new zones** | Channels L/R, boost output lane, tip cross lane, tail lane. The rev9 risers are kept, trimmed 1.5 mm to clear the wider plate |
| **sensor vent M12** | **new port** | Through the cover into the sensor chamber |

Reprint only **a_cover** (with the sensor chamber) and **stand_bar**, and cut a new **124 x 72 plate**. Everything else from rev9 is unchanged.
