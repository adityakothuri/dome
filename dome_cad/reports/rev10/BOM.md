# Dome P1 rev10: bill of materials (one A + two B packs)

6 November 2026. Prices and stock are snapshots from 6 November and change daily. Sources are in `components_research.md`. **ESTIMATE** means no confirmed price or part number was found. **Order** column: **NOW** means it gates the TEDx build (about 24 Nov) and should be ordered by 9 Nov. "Have" means you already own it.

## A. Electronics for the TEDx build

| # | Item | Part number | Qty | Unit USD | Where | Order | Status |
|---|---|---|---|---|---|---|---|
| 1 | LiFePO4 brick 12.8 V 6.6 Ah 84 Wh, UN38.3, **6 in 18 AWG leads** | BatterySpace product 266, option LFP-4S2P-14A | 3 | 109 to 121 | [BatterySpace](https://www.batteryspace.com/12.8V-6.6Ah-84Wh-16A-rate-for-Diving-light.aspx) | **NOW** (5 to 10 business days) | VENDOR. Ask whether the protection board is 14 A or 16 A |
| 2 | Raspberry Pi 5 8 GB | SC1112 | 1 | 175 | Adafruit, PiShop, Digi-Key | NOW | list price, Nov 2026 product brief |
| 3 | Pimoroni NVMe Base | PIM699 | 1 | 29.95 | Pimoroni, Best Buy | NOW | VENDOR |
| 4 | 2 TB 2280 NVMe SSD | Samsung 990 EVO Plus MZ-V9S2T0 (or WD Black SN770 2 TB, which is on Pimoroni's tested list) | 1 (+1 of the other if budget allows) | ESTIMATE 120 to 150 | Amazon, B&H | NOW | 990 EVO Plus is not on Pimoroni's tested list |
| 5 | Witty Pi 5 HAT+ | UUGear WP5 (Adafruit 6449) | 1 | 59.95 | [Adafruit](https://adafruit.com/product/6449) | NOW | VERIFIED |
| 6 | Low-profile Pi 5 heatsink | Pi Hut 105875 | 1 | ESTIMATE 5 | The Pi Hut | NOW | height ESTIMATE (under 11 mm) |
| 7 | **Boost 12 to 24 V, 60 W, 2 x 1 in** | **Mean Well RSDW60F-24** | 2 (1 + spare) | 51.14 | [OnlineComponents](https://www.onlinecomponents.com/en/mean-well/rsdw60f24-54406688.html) (33 in stock); Digi-Key 1866-RSDW60F-24-ND (0, 17 weeks) | **NOW** | VERIFIED datasheet. Backup: TRACO **TEN 60-2415WIN** (same footprint, Digi-Key showed 65 in stock, check its remote-pin logic) |
| 8 | Capacitors for the boost: 220 µF 35 V on the input, 100 µF 50 V on the output, low-ESR | any | 1 each | ESTIMATE 2 | Digi-Key | NOW | |
| 9 | Thermally conductive adhesive pad, 0.5 mm | 3M 8805 class | 1 small sheet | ESTIMATE 12 | Digi-Key, Amazon | NOW | |
| 10 | Relay 3 Click | MIKROE-3357 | 1 | have | | **Have** | Discontinued at RS / SparkFun |
| 11 | Spare relay board | MIKROE Relay Click (MIKROE-1370, 5 A 30 V DC) | 1 | ESTIMATE 15 | Digi-Key, MIKROE | optional | |
| 12 | Female-female jumper wires (Dupont), 20 cm | | 1 pack | ESTIMATE 5 | | have? | |
| 13 | BME688 breakout, Qwiic | Pimoroni PIM575 (fallback: Adafruit 5046) | 1 | ESTIMATE 15 (Adafruit 19.95) | Pimoroni, Adafruit | NOW | Pimoroni page could not be fetched |
| 14 | Qwiic / STEMMA QT cable 200 mm | Adafruit 4401 class | 1 | ESTIMATE 1 | Adafruit | NOW | |
| 15 | M12 membrane vent (new sensor vent) | Amphenol LTW VENT-PS1YBK-N8001 | 1 (+1 for the rear breather if not bought yet) | ESTIMATE 6 | Digi-Key, Master Electronics | NOW | cap diameter MEASURE (stand-bar hole is 22 mm) |
| 16 | Starlink DC lead: barrel plug pigtail, 18 AWG, 0.5 m | 5.5 x 2.5 mm (**MEASURE**: vendors also say 5.5 x 2.1) | 1 | ESTIMATE 8 | Amazon, or cut a Starlink DC cable | NOW | size unconfirmed |
| 17 | USB-C (panel) to USB-A lead, 15 cm (AudioMoth bulkhead to Pi) | | 1 | ESTIMATE 8 | | NOW | |
| 18 | Right-angle USB-C to micro-B cable (outside, to the AudioMoth) | | 1 | ESTIMATE 10 | | NOW | AudioMoth is micro-USB |
| 19 | LiFePO4 charger 14.6 V, 2 to 5 A (charge the bricks before the demo) | e.g. BatterySpace 4S LiFePO4 smart charger | 1 | ESTIMATE 40 | BatterySpace | NOW | TEDx has no solar charger in A |

## B. Power distribution and wiring (TEDx)

| # | Item | Part number | Qty | Unit USD | Status |
|---|---|---|---|---|---|
| 20 | Lever connector, 5-way | WAGO 221-415 | 4 (+ and - bus, pairs linked) | ESTIMATE 1.50 | width 29.9 VENDOR, height ESTIMATE |
| 21 | Inline ATO fuse holder, 20 A, 16 AWG leads, with cover | Littelfuse FHAC0001ZXJ | 5 (+1 later for the GV-5) | ESTIMATE 3 | VERIFIED part |
| 22 | ATO fuses: 10 A x 4, 5 A x 1, spares; 7.5 A x 2 for later | | 1 kit | ESTIMATE 10 | |
| 23 | Silicone wire, red + black, 1 m each: 14 AWG, 16 AWG, 18 AWG; 22 AWG x 1 m | | 1 set | ESTIMATE 25 | |
| 24 | Adhesive heat-shrink butt splices + heat shrink | | 1 kit | ESTIMATE 10 | |
| 25 | Adhesive cable-tie mounts + small zip ties | | 1 pack | ESTIMATE 5 | |
| 26 | VHB tape (relay, cable mounts) | 3M 5952 class | 1 roll | ESTIMATE 10 | |
| 27 | Butyl putty (sensor box cable slot) | | 1 | ESTIMATE 5 | |
| 28 | Optional: USB WiFi dongle with an RP-SMA antenna port, for the camera traps | not chosen | 1 | ESTIMATE 25 | ESTIMATE size |

## C. Carried over from the rev9 BOM (buy only if you don't have them yet)

| # | Item | Qty |
|---|---|---|
| 29 | Anderson Powerpole housings 1327 (red) + 1327G6 (black), 30 A contacts 1331 (16 to 12 AWG) | 4 + 4 housings, 8 contacts (+ spares); crimp tool |
| 30 | Southco E6-10-220-50 constant-torque hinges | 2 |
| 31 | M3 x 5.7 brass heat-set inserts (cover, adapter, pack lids) + M4 x 6 (pack screw) + M4 x 4 short (hinges) | about 20 + 2 + 8 |
| 32 | Screws: M3 x 10 countersunk (cover, 4), M3 x 12 ISO 7380 (cover + hinge bar, 4), M3 x 8 countersunk (adapter 4, lids 8), M4 x 30 ISO 4762 (2), M4 x 8 button + washers (8) | as listed |
| 33 | 1.5 mm silicone O-ring cord | about 0.8 m |
| 34 | MS polymer adhesive sealant (plate, sensor box, ports) | 1 cartridge |
| 35 | Rear ports: M12 IP68 cable gland (Lapp 53112000) for PV, 12 mm IP67 momentary switch with LED ring (Bulgin MAV0120 class), 12 mm IP67 USB-C bulkhead (Amphenol LTW UC-00PMFY-SC7001 class), IP67 RP-SMA bulkhead (Amphenol 901 series) | 1 each |
| 36 | Well cover glands M12 + M16 split (rev9) | 1 each |
| 37 | Inline 10 A fuse holder + fuse, one in each pack | 2 |
| 38 | Foam pads (take up brick slack in the packs) | 1 sheet |
| 39 | ASA filament (about 0.5 kg for a full set, 1 spool) | 1 kg |

## D. Cut or machined

| # | Item | Qty | Note |
|---|---|---|---|
| 40 | **Aluminium sheet 3 mm, cut 124 x 72**, deburred, no holes | 1 | from `step/rev10/dome_p1r10_heat_plate.step` (rev9's was 100 x 72) |

## E. After TEDx (field)

| # | Item | Part number | Qty | Unit USD | Status |
|---|---|---|---|---|---|
| 41 | MPPT charger, 5 A, 4S LiFePO4 | Genasun / Sunforge GV-5-MOD-LFP (**tie pin 7 to load-minus for 4S**) | 1 | 104 (Sunforge) | VERIFIED spec. Single-unit order to confirm |
| 42 | IDC socket 24-pin + ribbon + breakout | Sullins SFH210-PPPC-D12-ID-BK | 1 | ESTIMATE 5 | |
| 43 | Solar panel, 50 to 65 W, Voc 22 V or less | | 1 | ESTIMATE 80 | the GV-5 must stay under 27 V absolute |
| 44 | 10 k B3380 NTC for the brick (charge-temperature cut-off) | | 1 | ESTIMATE 2 | see VALIDATION risk 7 |
| 45 | Field bricks, 97 Wh custom (IFR26650-38A class) | BatterySpace custom | 3 | quote | as rev9 |
| 46 | Silica gel 5 to 10 g, conformal coat (MG 422B) | | | ESTIMATE 20 | |
| 47 | Epoxy for potting the Powerpoles | | | ESTIMATE 10 | |

## Rough cost (TEDx, A + 2B, new purchases only, rev9 mechanical parts excluded)

| | USD |
|---|---|
| 3 bricks | about 330 to 365 |
| Pi 5 + NVMe Base + SSD + Witty Pi + heatsink | about 390 to 420 |
| Boost x 2 + capacitors + pad | about 117 |
| Sensor, vent, cables, charger, Starlink lead | about 95 |
| Wiring, fuses, WAGO, tapes | about 75 |
| **Total** | **about 1,000 to 1,070** |

## Still unconfirmed

1. BatterySpace protection-board rating: the title says 16 A, the part number says -14A. Also where the leads leave the brick, which matters because of the 3.3 mm gap.
2. RSDW60F-24 live stock, and whether the TEN 60-2415WIN remote pin works the same way.
3. Witty Pi 5 HAT+ together with the Pimoroni NVMe Base: needs a bench test.
4. The Starlink Mini's DC barrel size (5.5 x 2.5 or 5.5 x 2.1).
5. Prices marked ESTIMATE, the SSD in particular.
6. The M12 vent's cap diameter: the stand bar's hole is 22 mm.
7. Pimoroni BME688 mounting holes: it is held with VHB on posts, so this matters little.
