# Rev10 calculation tables (generated)

## Volume budget
| Zone | Kind | In cavity cm3 |
|---|---|---|
| A brick | install | 516.9 |
| Pi stack | install | 218.2 |
| Pi plug room | connector | 34.7 |
| boost 12 to 24 V | install | 14.2 |
| boost input pins + leads | connector | 1.0 |
| boost output pins + leads | connector | 2.2 |
| GV-5-MOD MPPT (reserved) | reserved | 63.6 |
| GV-5 header + ribbon room | connector | 14.0 |
| relay (Starlink on/off) | install | 32.0 |
| BME688 sensor | install | 1.8 |
| bus + fuses | install | 54.5 |
| Starlink DC lead + glands | connector | 57.6 |
| USB WiFi adapter (optional) | reserved | 34.3 |
| brick lead gap L | wire | 2.1 |
| channel L | wire | 9.8 |
| channel R | wire | 9.8 |
| boost output lane | wire | 2.9 |
| tip cross lane | wire | 11.6 |
| tail lane | wire | 8.8 |
| riser L | wire | 8.2 |
| riser R | wire | 5.7 |
| sensor chamber (in the cover) | printed_box | 22.8 |
- cavity_cm3: **1948.8** (A's closed outer body minus shell, cover (with its sensor chamber), adapter, well cover, heat plate and the two open rear-corner pockets (rev10 STEPs))
- components_cm3: **935.5** (sum of component envelopes inside the cavity (Pi stack, brick, boost, GV-5 reserve, relay, BME688, bus + fuses, optional WiFi))
- keepouts_cm3: **146.3** (plug rooms, lead ends, ribbon room, Starlink lead, sensor chamber, rear port bodies)
- wiring_allowance_cm3: **270.4** (25 % of components + keep-outs, as the brief asks)
- wire_lanes_reserved_cm3: **58.9** (the wiring lanes actually reserved in layout.json (for comparison with the 25 % allowance))
- needed_cm3: **1352.2** ((components + keep-outs) x 1.25)
- packing_pct: **69.4** (needed / cavity)
- free_cm3: **596.6** (cavity - needed)

## Thermal cases
| Case | Heat in air W | Heat on plate W | Air C | Plate C | SoC C (low-profile sink) | SoC C (bare) | Boost case C | Throttles | Brick over 45 C |
|---|---|---|---|---|---|---|---|---|---|
| TEDx: 22 C room, Pi typical, Starlink on | 6.47 | 3.61 | 42.3 | 56.5 | 61.2 | 73.8 | 57.9 | no | no |
| TEDx: 22 C, Pi at full load for an hour, Starlink on | 13.69 | 4.44 | 56.1 | 68.5 | 97.3 | 124.7 | 70.2 | yes | yes |
| Field: 35 C shade, Pi typical, Starlink off | 6.07 | 0.0 | 54.8 | 47.8 | 73.7 | 86.3 | 47.8 | no | yes |
| Field: 35 C shade, Pi typical, Starlink on | 6.47 | 3.61 | 59.9 | 87.6 | 78.8 | 91.4 | 89.0 | no | yes |
| Field: 35 C, Pi full load, Starlink on, GV-5 charging | 13.69 | 7.04 | 77.5 | 133.7 | 118.7 | 146.1 | 135.4 | yes | yes |
| Field: 35 C, sun on a black cover (stand in the open), Pi typical, Starlink on | 6.47 | 3.61 | 78.2 | 123.9 | 97.1 | 109.7 | 125.3 | yes | yes |
| Same, cover printed white (absorptance 0.3) | 6.47 | 3.61 | 68.4 | 90.1 | 87.3 | 99.9 | 91.5 | yes | yes |
- areas_m2: **{'tip': 0.0207, 'top': 0.0268, 'cover': 0.0268, 'sides': 0.0214, 'rear': 0.012}** (A's outer faces by direction (CAD))
- U_wall_W_m2K: **3.38** (1 / (1/h_in 6.0 + t/k 3.0/1000/0.17 + 1/h_out 9.0))
- wall_area_m2: **0.0627** (cover minus the plate window + rear + tip + half the sides (the packs cover them with a 1 mm gap))
- G_walls_W_K: **0.212** (U x wall area)
- G_plate_out_W_K: **0.078** (h_out x window)
- G_plate_rim_W_K: **0.012** (plate to outside through the bonded rim of the cover)
- G_plate_in_W_K: **0.064** (h_in x plate's free inner face)
- field_full_load_soc_floor_C: **76.2** (SoC at full load if A's inside air stayed at 35 C (infinite walls): 35 + 0.7 x 9.8 W x 6 K/W)
- field_full_load_R_needed_K_W: **2.93** (heatsink resistance that would hold the SoC under 80 C at full load with the typical field air temperature (59.9 C))
- heat_capacity_J_K: **1446.0** (brick 816 g x 1.0 + ASA 350 g x 1.3 + plate 72 g x 0.9 + Pi stack 123 g x 0.9 (J/gK))
- tau_min: **42.0** (thermal time constant of A's inside: heat capacity / total conductance)
- plate_tau_min: **10.0** (plate + boost alone (72 g Al, 38 g module))

## Power
| Item | Rail | Typical W | Peak W | Source |
|---|---|---|---|---|
| Raspberry Pi 5 8 GB | 5 V via Witty Pi | 3.2 | 9.8 | Jeff Geerling (measured) |
| Samsung 990 EVO Plus 2 TB | 5 V via Pi | 0.06 | 3.0 | datasheet idle; on-Pi active ESTIMATE |
| Witty Pi 5 HAT+ (quiescent) | 12.8 V | 0.04 | 0.04 | UUGear manual (3 mA) |
| AudioMoth (USB) | 5 V via Pi | 0.1 | 0.15 | ESTIMATE |
| USB WiFi adapter (camera link, optional) | 5 V via Pi | 0.8 | 1.5 | ESTIMATE |
| BME688 | 3.3 V via Pi | 0.01 | 0.06 | Bosch datasheet |
| Relay 3 Click coil (only while Starlink is on) | 5 V via Pi | 0.4 | 0.4 | MIKROE / Songle |
| Starlink Mini | 24 V via boost | 32.5 | 60.0 | Starlink spec: 25 to 40 W average, 60 W rated |
| Boost RSDW60F-24 loss | 12.8 V | 3.61 | 8.18 | Mean Well 92 % at 24 V in; 90 % assumed at 12.8 V |
| Boost, remote off | 12.8 V | 0.03 | 0.03 | ESTIMATE |
| GV-5-MOD (after TEDx) | 12.8 V | 0.0 | 2.6 | Genasun spec (standby; loss at 65 W) |

Starlink on 4.0 h + boot 0.65 h a day.

| Daily Wh | Starlink | Relay | Pi always on | Pi scheduled | Standby | Total (Pi always on) | Total (Pi scheduled) |
|---|---|---|---|---|---|---|---|
| Starlink typ | 167.9 | 2.1 | 152.0 | 42.8 | 1.5 | 323.5 | 214.3 |
| Starlink high | 206.7 | 2.1 | 152.0 | 42.8 | 1.5 | 362.3 | 253.1 |

| Brick | Set | Usable Wh | Pi | Hours with no sun |
|---|---|---|---|---|
| prototype 84 Wh | A alone | 76.0 | always_on | 5.6 |
| prototype 84 Wh | A alone | 76.0 | scheduled | 8.5 |
| prototype 84 Wh | A + 2B | 228.0 | always_on | 16.9 |
| prototype 84 Wh | A + 2B | 228.0 | scheduled | 25.5 |
| prototype 84 Wh | A + 3B | 304.0 | always_on | 22.6 |
| prototype 84 Wh | A + 3B | 304.0 | scheduled | 34.1 |
| field 97 Wh | A alone | 88.0 | always_on | 6.5 |
| field 97 Wh | A alone | 88.0 | scheduled | 9.8 |
| field 97 Wh | A + 2B | 263.0 | always_on | 19.5 |
| field 97 Wh | A + 2B | 263.0 | scheduled | 29.4 |
| field 97 Wh | A + 3B | 350.0 | always_on | 26.0 |
| field 97 Wh | A + 3B | 350.0 | scheduled | 39.2 |
- gv5_daily_harvest_Wh: **221.0** (65 W panel (the GV-5's 4S limit), 4.0 peak-sun hours (Salonga, open sky, ESTIMATE), 85 % for heat, dirt and tracking)
- energy_balance_Wh: **{'always_on': -102.0, 'scheduled': 7.0}** (harvest minus daily use (typical))
- p5_peak_W: **14.9** (Pi full load + SSD active + AudioMoth + WiFi + relay coil)
- witty_margin: **1.68** (Witty Pi 5 A x 5 V = 25 W against 14.9 W)
- boost_margin: **1.5** (60 W rating against 40 W average; 60 W peak is at the rating, 125 to 210 % OLP covers start-up)
- boost_in_A_at_10V: **6.8** (60 W at 88 % from a 10 V battery)

| Circuit | Fuse A | AWG | Length mm | Peak A | Drop V | Drop % | Ampacity A | Fuse OK |
|---|---|---|---|---|---|---|---|---|
| A brick to bus | 10 | 18 | 230 | 9.0 | 0.087 | 0.68 | 16 | yes |
| bus to Powerpole left (B pack) | 10 | 14 | 330 | 9.0 | 0.049 | 0.38 | 32 | yes |
| bus to Powerpole right (B pack) | 10 | 14 | 380 | 9.0 | 0.057 | 0.44 | 32 | yes |
| bus to boost input | 10 | 16 | 90 | 6.7 | 0.016 | 0.12 | 22 | yes |
| boost output to Starlink | none (converter limits) | 18 | 500 | 2.5 | 0.052 | 0.41 | 16 | yes |
| bus to Witty Pi VIN | 5 | 18 | 300 | 2.4 | 0.03 | 0.24 | 16 | yes |
| bus to GV-5 battery (after TEDx) | 7.5 | 16 | 120 | 5.0 | 0.016 | 0.12 | 22 | yes |
| PV gland to GV-5 (after TEDx) | 7.5 | 16 | 260 | 5.0 | 0.034 | 0.27 | 22 | yes |

## Mass and tipping
| Part | g | Group |
|---|---|---|
| Starlink Mini | 1100.0 | A |
| a_shell | 141.0 | A |
| a_cover | 42.0 | A |
| adapter | 36.0 | A |
| well_cover | 3.0 | A |
| stand_bar | 20.0 | A |
| heat_plate | 72.0 | A |
| brick_A | 816.0 | A |
| pi_stack | 123.0 | A |
| boost RSDW60F-24 | 38.0 | A |
| Relay 3 Click | 20.0 | A |
| bus + fuses | 70.0 | A |
| BME688 breakout | 2.0 | A |
| harness | 80.0 | A |
| Powerpoles in A | 24.0 | A |
| b_side_r | 57.0 | B |
| b_side_r_lid | 11.0 | B |
| brick_R | 816.0 | B |
| pack r fuse + Powerpole + foam | 40.0 | B |
| b_side_l | 57.0 | B |
| b_side_l_lid | 11.0 | B |
| brick_L | 816.0 | B |
| pack l fuse + Powerpole + foam | 40.0 | B |

Totals: {'Mini + A + 2B': {'mass_g': 4436.0, 'cg_h': [-0.8, -73.2, 33.6]}, 'Mini + A': {'mass_g': 2588.0, 'cg_h': [-1.3, -52.6, 20.7]}}

| Tilt | Set | kg | CG height mm | Flat margins mm | 10 deg shift mm | Margins on 10 deg mm | Stable on 10 deg |
|---|---|---|---|---|---|---|---|
| 20 | Mini + A + 2B | 4.51 | 89.0 | {'backward (over the tail edge)': 96.0, 'side': 109.0, 'forward (over the panel foot)': 155.0} | 16.0 | {'backward (over the tail edge)': 80.0, 'side': 93.0, 'forward (over the panel foot)': 139.0} | yes |
| 20 | Mini + A | 2.67 | 107.0 | {'backward (over the tail edge)': 111.0, 'side': 74.0, 'forward (over the panel foot)': 139.0} | 19.0 | {'backward (over the tail edge)': 93.0, 'side': 55.0, 'forward (over the panel foot)': 121.0} | yes |
| 35 | Mini + A + 2B | 4.51 | 110.0 | {'backward (over the tail edge)': 69.0, 'side': 112.0, 'forward (over the panel foot)': 153.0} | 19.0 | {'backward (over the tail edge)': 50.0, 'side': 93.0, 'forward (over the panel foot)': 134.0} | yes |
| 35 | Mini + A | 2.67 | 131.0 | {'backward (over the tail edge)': 80.0, 'side': 74.0, 'forward (over the panel foot)': 143.0} | 23.0 | {'backward (over the tail edge)': 57.0, 'side': 51.0, 'forward (over the panel foot)': 120.0} | yes |
| 40 | Mini + A + 2B | 4.51 | 116.0 | {'backward (over the tail edge)': 59.0, 'side': 113.0, 'forward (over the panel foot)': 150.0} | 20.0 | {'backward (over the tail edge)': 39.0, 'side': 93.0, 'forward (over the panel foot)': 130.0} | yes |
| 40 | Mini + A | 2.67 | 137.0 | {'backward (over the tail edge)': 68.0, 'side': 74.0, 'forward (over the panel foot)': 142.0} | 24.0 | {'backward (over the tail edge)': 44.0, 'side': 50.0, 'forward (over the panel foot)': 118.0} | yes |

| Tilt | Dish weight in plane N | Normal N |
|---|---|---|
| 20 | 3.7 | 10.1 |
| 35 | 6.2 | 8.8 |
| 40 | 6.9 | 8.3 |
| 90 | 10.8 | 0.0 |

## Layout options
- **A. Power bay in the tip (chosen)** (21/25): fit 5 (fits; packing 69.4 % of the cavity; shell unchanged); heat 4; CG 4; cable 3; assembly 5
- **B. Pi stack beside the brick** (14/25): fit 1 (needs 152 mm of inner width; A has 147.2: grows 4.8 mm in x (packs move out, system 10 mm wider than rev9, 22 mm past the dish)); heat 3; CG 3; cable 4; assembly 3
- **C. Vertical stack along the adapter axis** (11/25): fit 1 (needs 116 mm of inner depth; A has 81: grows 35 mm in z (A 35 mm deeper, dish farther off the ground)); heat 2; CG 2; cable 4; assembly 2
