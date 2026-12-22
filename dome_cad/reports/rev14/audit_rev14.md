# rev14 audit: ports, connectors, fit, assembly, mounting

83 checks, **3 failures**. CAD only (B-rep booleans and distances on the layout in rev14/layout.json).


## 1 internal connectors

| item | result | detail |
| --- | --- | --- |
| pi_plug_room | PASS | right-angle RJ45 (Starlink, dropped in from the bay), right-angle USB-A (AudioMoth), USB WiFi dongle |
| mppt_header_room | PASS | GV-5 24-pin IDC + ribbon, out of its left end |
| acc_pp_A_R_leads | PASS | Powerpole crimp contacts and 14AWG leads out of the housing's rear |
| acc_pp_A_L_leads | PASS | Powerpole crimp contacts and 14AWG leads out of the housing's rear |
| acc_witty_vin | PASS | Witty Pi 5 HAT+ VIN terminal at the stack's +x side |
| acc_bme_stemma | PASS | BME688 STEMMA QT plug + 50 mm cable to the Pi's I2C (Qwiic SHIM) |
| acc_relay_terminals | PASS | Relay 3 Click screw terminals face the back; screwdriver column with the lid off |
| acc_boost_terminals | PASS | boost screw terminals (in, out, REM) on its top edge; screwdriver column |
| acc_bus_fuses | PASS | pull any ATO fuse and open any WAGO lever with the lid off |
| acc_fuse_B | PASS | pull the pack's ATO fuse with the pack lid off |
| acc_pp_B_leads | PASS | pack Powerpole crimp contacts and leads |
| starlink_cable_bay | PASS | Starlink plugs, glands and both cables: only the two cables |
| bend cable_eth | PASS | R 15.5 mm for 3.8 mm OD = 4.1 x OD (cable's minimum 4 x OD) |
| bend cable_dc | PASS | R 18.0 mm for 5.0 mm OD = 3.6 x OD (cable's minimum 3 x OD) |
| all product checks | PASS | 58 product checks, 0 failures |

## 2 external ports

| item | result | detail |
| --- | --- | --- |
| pv | PASS | gland nut + PV cable, 4 x OD bend below the face (60 mm out): 0.00 mm3 into shell / packs / dish |
| rpsma | PASS | 2 dBi swivel antenna hanging straight down (110 mm out): 0.00 mm3 into shell / packs / dish |
| pushbutton | **FAIL** | finger (25 mm out): 0.12 mm3 into shell / packs / dish |
| usbc | PASS | USB-C plug overmold + strain relief (AudioMoth cable) (35 mm out): 0.00 mm3 into shell / packs / dish |
| vent | PASS | vent cap must see free air (12 mm out): 0.00 mm3 into shell / packs / dish |
| status_led | PASS | light pipe view (10 mm out): 0.00 mm3 into shell / packs / dish |
| plugs vs each other | PASS | all eight keep-outs used at once without touching |

## 3 fit

| item | result | detail |
| --- | --- | --- |
| gland_eth_M16 | PASS | nearest part starlink_cable_bay 0.30 mm; shell 7.30 mm  (tight, < 0.5) |
| gland_dc_M12 | PASS | nearest part gland_eth_M16 0.50 mm; shell 9.32 mm |
| battery_K157 | **FAIL** | nearest part harness_mid 0.00 mm; shell 0.43 mm |
| pi_stack | PASS | nearest part acc_witty_vin 0.20 mm; shell 0.11 mm  (tight, < 0.5) |
| bme688 | PASS | nearest part acc_bme_stemma 0.10 mm; shell 10.00 mm  (tight, < 0.5) |
| mppt_gv5 | PASS | nearest part mppt_header_room 0.50 mm; shell 0.30 mm  (tight, < 0.5) |
| relay_3click | PASS | nearest part acc_relay_terminals 0.10 mm; shell 0.80 mm  (tight, < 0.5) |
| boost_24V | PASS | nearest part acc_boost_terminals 0.10 mm; shell 0.80 mm  (tight, < 0.5) |
| bus_fuses | PASS | nearest part acc_bus_fuses 0.10 mm; shell 0.57 mm  (tight, < 0.5) |
| powerpole_A_R | PASS | nearest part harness_R 0.60 mm; shell in its wall window |
| powerpole_A_L | PASS | nearest part battery_K157 1.60 mm; shell in its wall window |
| desiccant | PASS | nearest part relay_3click 2.00 mm; shell 1.01 mm |
| battery_LF-H | PASS | nearest part harness_B 0.60 mm; shell 0.01 mm  (tight, < 0.5) |
| fuse_10A | PASS | nearest part acc_fuse_B 0.10 mm; shell 0.01 mm  (tight, < 0.5) |
| powerpole_B | PASS | nearest part harness_B 0.14 mm; shell in its wall window  (tight, < 0.5) |

## 4 assembly (lid off)

| item | result | detail |
| --- | --- | --- |
| gland_eth_M16 | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| gland_dc_M12 | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| mppt_gv5 | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| relay_3click | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| boost_24V | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| bus_fuses | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| desiccant | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| pi_stack | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| bme688 | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| battery_K157 | PASS | straight down from behind; base 0.00 mm3; nothing fitted earlier in the way |
| cables | PASS | fed through their glands and laid over the battery last; plugs on after |
| pack: fuse_10A | PASS | straight down into the pack base; base 0.00 mm3 |
| pack: battery_LF-H | PASS | straight down into the pack base; base 0.00 mm3 |
| opening | PASS | lid carries the whole rounded back edge; base walls end at f 46.0, so the opening is the full cavity |

## 4b walls

| item | result | detail |
| --- | --- | --- |
| A back + outer walls >= 2.4 mm | PASS | cavity outside the 2.4 mm inner skin: 0.000 mm3 |
| pack back + outer walls >= 1.5 mm | PASS | cavity outside the 1.5 mm inner skin: 0.000 mm3 |
| A floor / walls next to the dish >= 2.0 mm | PASS | thinnest A wall against the dish 2.51 mm at x 78.0, y -72.0, f 10.9 (cavity to dish 3.01 minus the 0.5 mm air gap; design 2.5) |
| pack floor next to the dish >= 1.2 mm | PASS | thinnest pack floor 2.81 mm (cavity to dish 3.31 minus the 0.5 mm air gap; design 1.6) |
| A side wall at the pack seam | PASS | A cavity to pack 3.10 mm |

## 5 mounting

| item | result | detail |
| --- | --- | --- |
| A 0.5 mm short of home | PASS | 0.01 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A 1 mm short of home | PASS | 0.02 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A 2 mm short of home | PASS | 0.03 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A 5 mm short of home | PASS | 0.06 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A 10 mm short of home | PASS | 0.06 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A 15 mm short of home | PASS | 0.06 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A 20 mm short of home | PASS | 0.06 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A 25 mm short of home | PASS | 0.06 mm3 into the dish (sliver at the STEP's tessellation, < 0.1 mm3) |
| A at home | PASS | 0.00 mm3 |
| pack dropping on, 12 mm low, 60 mm off the dish | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack dropping on, 12 mm low, 30 mm off the dish | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack dropping on, 12 mm low, 10 mm off the dish | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack dropping on, 12 mm low, 3 mm off the dish | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack dropping on, 12 mm low, 0.5 mm off the dish | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack dropping on, 12 mm low, 0 mm off the dish | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack sliding up, 12 mm from home | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack sliding up, 9 mm from home | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack sliding up, 6 mm from home | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack sliding up, 3 mm from home | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack sliding up, 1 mm from home | PASS | dish 0.00 mm3, A 0.00 mm3 |
| pack sliding up, 0.5 mm from home | PASS | dish 0.00 mm3, A 0.00 mm3 |
| Powerpoles line up | **FAIL** | same x and f; faces -8.40 mm apart at home along the slide (PP15/45 engage 7.9 mm of the 12 mm slide) |

## 6 design

| item | result | detail |
| --- | --- | --- |
| flush back plane | PASS | A lid / pack lids back faces at f [57.5, 57.5, 57.5] |
| mirror symmetry | PASS | packs at x -207.40 / 207.40 |
| one parting line | PASS | lid / base split at f 46.0 on all three parts, 0.6 x 0.6 groove, lines up across the seams |
| radii | PASS | R20.0 outer plan corners, R8.0 back edge, R2.5 at seams and tabs; engraved panel line 0.6 x 1.0 mm |
| nothing on the outside without a job | PASS | outside: lids, logo, two recessed port clusters, thumb grip on each pack (push to slide on), Powerpoles hidden in the seams |
