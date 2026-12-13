# Dome A harnesses: what plugs into the board (12 Dec 2026, D-102 l)

Goal: no soldering and no crimping by you. JLC solders the board-side sockets; every cable arrives with its plug already on; you plug in and push the fuses into their holders.

Board-side sockets fitted by JLC in the PCBA order: J301, J321, J401, J431, J1201, JP1001 and the seven JST GH headers. Not in JLC's stock, so not fitted yet: the PV socket J201, the Pi socket J1001 and the four fuse holders F301, F321, F401, F431 (see "Still open" at the end).

Pin numbers below come from the board netlist; housing and terminal part numbers come from the maker drawings in `refs/datasheets/` (Molex SD-5557-003, SD-43025, JST VH, JST GH).

## How to get the cables made, easiest first
1. **Cable-assembly service.** Send this sheet to a harness maker. Molex's Custom Cable Creator (molex.com/en-us/custom-cable-creator) and DigiKey's custom-cable quote take exactly this kind of spec. They return finished cables.
2. **The pack ends.** The packs come with bare leads. Ask BatterySpace to fit the plug when you order (give them the A-pack or dock row below), or have any electronics or battery repair shop crimp it; it is a five-minute job with the right tool.
3. **Lengths.** Measure each run on the enclosure (socket to pack, dock, gland or Pi) and add 30 mm for the bend. The lengths are not on this sheet because the enclosure is still changing.

## Power harnesses (Molex Mini-Fit Jr, 4.2 mm, latching)

| Harness | Board socket | Plug housing | Terminals | Wire | Cavity: wire | Tag and colour band |
|---|---|---|---|---|---|---|
| Pack A1 | J301, 39-30-1040 (4-way) | 39-01-2040 (5557-04R) | Mini-Fit Plus HCS 45750-1112 (18-20 AWG) | the pack's own 18 / 20 AWG leads | 3: pack + (red). 1: pack - (black). 2 and 4: empty | A1 PACK, blue |
| Pack A2 | J321, same | 39-01-2040 | 45750-1112 | same | same | A2 PACK, yellow |
| Dock R | J401, 39-30-1020 (2-way) | 39-01-2020 (5557-02R) | HCS 45750-3112 (16 AWG) | 16 AWG, red / black | 2: + (red). 1: - (black) | DOCK R, green |
| Dock L | J431, same | 39-01-2020 | 45750-3112 | same | same | DOCK L, white |
| PV in | J201, 39-30-1060 (6-way) | 39-01-2060 (5557-06R) | HCS 45750-3112 (16 AWG) | 16 AWG from the MC4 bulkheads | 3: PV + (red). 1: PV - (black). 2, 4, 5, 6: empty | PV IN |

Cavity numbers are moulded on the housing. In the 4-way and 6-way housings, cavities 1 and 3 are in the same column: 1 on the row nearest the board, 3 on the latch side.

## Starlink (JST VH, 3.96 mm, latching)

| Harness | Board socket | Plug housing | Terminals | Wire | Cavity: wire |
|---|---|---|---|---|---|
| Starlink | J1201, B2PS-VH | VHR-2N | SVH-41T-P1.1 (20-16 AWG) | 16 AWG red / black | 2: SL + (red). 1: GND (black) |

## Temperature sensors and small signals (JST GH, 1.25 mm, latching)
All GH plugs use JST contacts SSHL-002T-P0.2 (26-30 AWG). Pre-crimped GH leads are sold ready-made.

| Harness | Board socket | Plug | Cavity: wire | Far end |
|---|---|---|---|---|
| A1 NTC | J101 (2-way) | GHR-02V-S | 1 and 2: the two NTC wires (not polarised) | 10 k NTC bead, +/- 1 %, B 3380 to 3435, taped to pack A1. Tag A1 NTC, blue |
| A2 NTC | J102 | GHR-02V-S | same | bead on pack A2. Tag A2 NTC, yellow |
| Dock R NTC | J402 | GHR-02V-S | same | the dock R connector's two NTC pins (wing pack's taped bead). Tag DOCK R NTC, green |
| Dock L NTC | J432 | GHR-02V-S | same | dock L connector NTC pins. Tag DOCK L NTC, white |
| AudioMoth | J1401 (5-way) | GHR-05V-S | 1 VBUS, 2 D-, 3 D+, 4 GND, 5 empty | IP67 USB bulkhead to the AudioMoth |
| Pi USB data | J1402 (7-way) | GHR-07V-S | 1 Pi VBUS, 2 D-, 3 D+, 4 GND, 5-7 empty | a USB-A plug into one of the Pi's USB ports |
| Button / LED | J1701 (6-way) | GHR-06V-S | 1 LED anode, 2 LED cathode, 3 button A, 4 button B, 5-6 empty | IP67 panel button with LED ring |

Without its NTC plugged in, a pack never charges: the board reads an open sensor as unsafe.

## Pi harness (Micro-Fit 3.0 to the Pi's 40-pin header)
Board end: plug housing 43025-2000 (20-way), terminals 43030-0007 (20-24 AWG). Pi end: a 2 x 20, 2.54 mm crimp housing with only the positions below filled, held in place by a clip in the enclosure.

| J1001 cavity | Net | Pi header pin |
|---|---|---|
| 10, 20 | +5V to the Pi | 2, 4 |
| 4, 5, 8, 9, 18, 19 | GND | 6, 9, 14, 20, 25, 30 |
| 11 | Pi 3.3 V (reference for the I2C buffer) | 1 |
| 2 | I2C SDA (GPIO2) | 3 |
| 3 | I2C SCL (GPIO3) | 5 |
| 1 | P1_CHG_EN (GPIO17) | 11 |
| 6 | P2_CHG_EN (GPIO27) | 13 |
| 7 | SL_SW_EN (GPIO12) | 32 |
| 12 | CHG_VABS (GPIO24) | 18 |
| 13 | AM_EN (GPIO23) | 16 |
| 16 | BTN_LED (GPIO13) | 33 |
| 17 | ICHG_A_EN (GPIO22) | 15 |
| 14, 15 | panel power button A / B | the Pi's J2 power-button pads, not the 40-pin header |

GPIO numbers and header pins: `state/calcs/gpio_map.md`. Power and ground pins: `state/datasheets/rpi5.md` section 2. Use 20 AWG for the +5 V and GND circuits.

**One soldering job on the Pi itself:** the Pi 5's J2 power-button pads have no header fitted. Either have a 2-pin header soldered onto J2, or leave cavities 14 and 15 empty and do without the hardware power button; the Pi still boots when power comes on.

## Fuses (no tools)
Push a Littelfuse 0891010.NXS (10 A low-profile MINI) into each of F301, F321, F401, F431. The PV fuse F201 is a surface-mount NANO2 part that JLC solders on.

## Before the first pack goes in
1. With each pack on its finished plug but not on the board, check with a meter that + is in cavity 3 (A packs) or cavity 2 (docks). A reversed pack blows the fuse and can damage the pack's ideal-diode controller.
2. Every cable end carries its printed tag and colour band; the board silk carries the same words. Plug like to like.

## Still open
- **J201 (PV), J1001 (Pi) and the four fuse holders are not in JLC's stock.** Either JLC buys them through its Global Sourcing service (Digi-Key / Mouser, 9 to 15 days before assembly can start), or someone solders them after delivery: six large through-hole parts, about 15 minutes with an iron.
- Lengths: measure on the enclosure.
