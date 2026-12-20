# Dome A harnesses: what plugs into the board (12 Dec 2026, D-102 l)

Goal: no soldering and no crimping by you. JLC solders the board-side sockets; every cable arrives with its plug already on; you plug in and push the fuses into their holders.

Board-side sockets fitted by JLC in the PCBA order: J301, J321, J401, J431, J1201, JP1001 and the seven JST GH headers. Not in JLC's stock: the PV socket J201, the Pi socket J1001 and the four fuse holders F301, F321, F401, F431, soldered by a helper after delivery (see "Still open" at the end).

Pin numbers below come from the board netlist; housing and terminal part numbers come from the maker drawings in `refs/datasheets/` (Molex SD-5557-003, SD-43025, JST VH, JST GH).

## How to get the cables made, easiest first
0. **Who crimps (D-106 g).** The GH and VH leads are bought pre-crimped (BOM_FLAT D9, D11): no tool. The Mini-Fit HCS terminals (packs, docks, PV: BOM_FLAT D6, D7) need Molex hand tool 63819-0900 (connectors.md crimp table, ATS-638190900 p.1), or a local electronics / battery repair shop; the A-pack ends must be crimped where the packs are, so a mail-order cable shop cannot do them. The Pi harness (Micro-Fit 43030 + C-Grid 90119, 100 mm, keyed) goes to a cable shop as one finished cable; doing it yourself needs Molex 63819-0000 for the Micro-Fit end plus a C-Grid tool for the Pi end.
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

Cavity numbers are moulded on the housing: go by the numbers, not by position. In the 4-way housing, cavities 1 and 3 are one above the other (Molex SD-5569 p.1, 4-way view). In the 6-way housing (PV, J201), cavities 1, 2 and 3 are one row: PV - in cavity 1 and PV + in cavity 3 are the two ends of that row, with cavity 2 empty between them (SD-5569 p.1, 6-to-24 view; corrected 15 Dec 2026, field audit m1).

**Dock pod leads (J401 / J431, J402 / J432).** Each dock pod's Maxnetic connector has two + contacts, two - contacts and two NTC contacts (solder cups). Join the two + cups to each other and the two - cups to each other at the cups, inside the pod's potting (enclosure refine/BOM.md line 42), then run **one 16 AWG red lead from the joined + cups and one 16 AWG black lead from the joined - cups** to one HCS 45750-3112 terminal each. One wire per terminal: never crimp two wires into one Mini-Fit terminal (SD-45750 note 7). The two NTC cups take a 26-28 AWG pair ending in the GH plug for J402 / J432. Added 15 Dec 2026 (field audit M4).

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
Board end: plug housing 43025-2000 (20-way), terminals **43030-0008** (20-24 AWG, plating B select gold, loose; Molex SD-43030 p.1). The board header J1001 is 43045-2002 (30 u" gold; 43045-2001, 15 u" gold, also fits; D-106), gold either way: never use the tin 43030-0007 / -0001 here, because tin against gold corrodes in a humid box (corrected 15 Dec 2026, field audit M1). Pi end: a 2 x 20, 2.54 mm crimp housing, Molex C-Grid III 90142-0040 with **gold** 90119-2110 terminals (22-24 AWG; enclosure BOM_FLAT D14; D-106 f: the tin 90119-0109 was listed before, and Raspberry Pi does not publish the header plating, so gold to match the common gold header), with only the positions below filled. Retention (19 Dec 2026, D-106): no clip part; once fitted and checked, a bead of neutral-cure silicone (BOM_FLAT A27) along the housing-to-header seam on two sides, peeled off for service.

**Pi-end orientation (field audit M2).** The Pi's 40-pin header has no key, so this plug can go on rotated or shifted by a row, and either way puts 5 V on a ground or 3.3 V pin and kills the Pi. Mark pin 1 on the housing with paint, and the matching corner on the Pi. Before the first power-up, do the J1001 continuity check in `out/BRINGUP.md` ("Before sealing").

**Pi-end key (19 Dec 2026, D-104, audit PI-004).** Fill cavity 34 of the 2 x 20 housing from the mating face with a drop of epoxy, and clip pin 34 off the Pi header flush with the plastic (pin 34 is GND, `state/datasheets/rpi5.md` section 2; the harness uses the other GND pins 6, 9, 14, 20, 25, 30, and 34 is not wired). The plug then will not seat rotated (cavity 34 lands on pin 7) or shifted along the header by one or more columns (it lands on pin 32 or 36). It does not stop a shift sideways across the two rows with half the plug hanging off, so the pin 1 mark and the beep check stay. Retention (the clip) is still open, below.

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

GPIO numbers and header pins: `state/calcs/gpio_map.md`. Power and ground pins: `state/datasheets/rpi5.md` section 2. **Use 22 AWG for every circuit**, because 22 AWG is the largest the Pi-end terminal takes (J1001 note). **Keep the harness at 100 mm or less** from plug face to plug face. `state/calcs/pi_rail.md` budgets 80 mm typical and 100 mm worst case. Each extra 100 mm costs about 18 mV at 5 A (22 AWG, 2 x +5 V and 6 x GND circuits), and the worst-case margin to the Pi's 4.86 V floor is about 17 mV. Corrected 15 Dec 2026 (field audit M3; was "20 AWG", which does not fit the Pi-end terminal).

**Pi J2 power button, no soldering (15 Dec 2026, D-103 e):** the Pi 5's J2 pads (between the RTC battery connector and the board edge) come with no header fitted. Press 2 pins of an Adafruit 5938 press-fit header (see ORDER_NOTES section 5) into J2 with flat pliers, one pin at a time, with the Pi unpowered and supported underneath. Cavities 14 and 15 of the Pi harness end in a 2-way 2.54 mm crimp housing (Molex C-Grid III 90156-0142, BOM_FLAT B5), using the same gold 90119-2110 terminals as the 2 x 20 Pi-end housing, that plugs onto these pins. There is no polarity: either wire on either pin. The retention clip at the Pi end holds this plug too.
- Check: with the Pi running, a short press on the panel button gives the shutdown prompt or shuts down; a press on the halted Pi boots it.
- If the press-fit pins will not hold (loose or wobbling after fitting), have the helper solder 2 pins of an ordinary 2.54 mm header instead (1 minute, same plug).

## Fuses (no tools)
Push a Littelfuse 0891010.NXS (10 A low-profile MINI) into each of F301, F321, F401, F431. The PV fuse F201 is a surface-mount NANO2 part that JLC solders on.

## Before the first pack goes in
1. With each pack on its finished plug but not on the board, check with a meter that + is in cavity 3 (A packs) or cavity 2 (docks). A reversed pack blows the fuse and can damage the pack's ideal-diode controller.
2. Every cable end carries its printed tag and colour band; the board silk carries the same words. Plug like to like.

## Still open
- **J201 (PV), J1001 (Pi) and the four fuse holders are not in JLC's stock.** Decided: bought from DigiKey with the boards and soldered by a helper when the boards arrive (six large through-hole parts, about 15 minutes).
- Lengths: measure on the enclosure (Pi harness 100 mm maximum, above).
- Pi-end retention: silicone bead, above (D-106).
- Starlink far end: the Mini's DC cable (BOM_FLAT A17), cut and spliced to the VH lead; meter its polarity first. PV gauge step: a 12-10 to 16-14 AWG step-down heat-shrink butt splice per wire (BOM_FLAT A22b) joins the 12 AWG MC4 leads to the 16 AWG lead into J201. The 45750-3112 terminal takes 16 AWG only.
