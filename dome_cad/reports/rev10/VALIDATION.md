# Dome A rev10: validation report

6 November 2026. This is a CAD-only report. The checks come from `scripts/audit_rev10.py`, and the full results are in `validation_checks.md` and `clearances_rev10.md`.

**Result: 139 checks, 0 failures, 4 notes.** Nothing here was printed, measured or simulated.

## 1. Interference

| Group | Pairs | Result |
|---|---|---|
| Every printed part vs the Starlink STEP | 11 | 0 mm³ overlap. Smallest gap 0.04 mm (adapter, as in rev9, by design) |
| Housing parts vs each other (shell, cover, adapter, well cover, plate, bar, panel) | 21 | 0 mm³. The plate sits on the cover's inner face (0.00 mm gap, MS polymer bond). The sensor chamber is part of the cover, and the BME688 and vent nut sit inside it with 0 mm³ overlap |
| Bought parts, connector bodies and zones vs the housing | 43 | 0 mm³ except where a part is meant to sit (bricks in their packs, Powerpoles in their windows) |
| Bought parts and zones vs each other | 862 | 0 mm³ between any two parts. Wiring lanes run into the parts they feed, by design. Every pair is listed in `clearances_rev10.md` |

Tightest clearances worth knowing:
- **Brick to its lead gap: 0.35 mm.** The brick's leads have a 3.3 mm gap to the wall. Use the 18 AWG lead option (see the risks).
- **Pi stack to the rear port bodies: 0.50 mm.** This is unchanged from rev9.
- **Boost to its output lane: 0.50 mm.** The bus zone is 0.5 mm from the boost's input leads.
- **Vent cap: 1.5 mm radial gap** in the stand bar's 22 mm hole. The cap's 19 mm diameter is an ESTIMATE, so measure the vent when it arrives.
- **Optional WiFi dongle: 1.0 mm to the shell.**

## 2. Valid solids

- **One valid solid each:** every printed part and the cut plate is one valid solid (BRepCheck), 12 parts in all. The cover and its sensor chamber are a single solid.
- **Unchanged parts:** the parts rev10 doesn't change are identical to rev9 (same volume, area, face count and bounding box). Those are the shell, adapter, well cover, both packs, both lids and the panel.
- **Assembly file:** the assembly STEP re-imports as 36 parts, all valid. Its lowest point is at Z 0.00, so it stands on the ground.

## 3. Printability (ASA, 0.2 mm layers, 256 mm bed)

| Part | Rev10 status | Size mm | Print orientation | Supports | Walls |
|---|---|---|---|---|---|
| a_shell | same as rev9 | 151 x 191 x 84 | dish side down | rear-corner pockets, Powerpole sleeves, v41 rail steps | median 2.0; 0.3 % under 1.2 |
| a_cover | **changed** | 151 x 190 x 34 (the sensor chamber stands 31 mm up from the plate) | outer face down | none: chamber walls are vertical, its roof is 45° | median 3.0; 4.3 % under 1.2: the inherited cord-groove lip (0.7 mm) |
| adapter | same | 151 x 147 x 4 | base side down, latch teeth up | none | median 3.0 |
| release key | same (v41) | 86 x 123 x 3 | flat | none | median 3.0; tips thin by design |
| well cover | same | 57 x 35 x 4 | plate down | none | 7.9 % under 1.2: the inherited lip |
| b_side_r / l | same | 79 x 172 x 72 | floor down | 5 mm under the connector block | 1.6 by design |
| lids r / l | same | 60 x 172 x 3 | dish side down | none | 1.6 |
| stand panel | same | 149 x 126 x 6 | outer face down | none | 6.0 |
| **stand bar** | **changed** | 139 x 42 x 6 | outer face down | none | 5.5 or more |

The print-ready STLs are in `stl/print/rev10/`, and `print_list_rev10.md` has quantities and masses. **If you already printed rev9, reprint only the cover (it now includes the sensor chamber) and the stand bar.**

## 4. Sealing and the IP67 plan for the Congo

**P1 is a presentation prototype and is not IP67.** These are the paths water could take in:

| Path | Rev10 state | Field fix |
|---|---|---|
| Cover to shell | 1.5 mm silicone cord, 20 % squeeze, 8 x M3 | Keep it. Test with 30 min at 300 mm under water |
| Plate window | Plate bonded with MS polymer round a 4 mm rim | Keep it. Run the bead all the way round, with no gaps at the corners |
| Sensor vent (new) | M12 ePTFE vent, IP69K, its own O-ring in the cover | Same part as the rear breather. The vent opens into the sensor chamber, which is walled off inside A |
| Sensor chamber cable slot | Butyl putty | Pot it with silicone for the field |
| Rear ports (5) | Gland, vent, IP67 switch, IP67 USB-C, IP67 RP-SMA, all O-ring sealed | Keep them. Fit dust caps on the USB-C and RP-SMA when nothing is plugged in |
| Powerpole windows | Held with a drop of CA (rev6) | Pot them in epoxy (rev9 plan). An open window is a direct leak path |
| Well cover glands | M12 + M16 (rev9) | Keep them. Blank the unused Ethernet gland with a plug |
| ASA layer lines | FDM | MJF PA12 for field units (CLAUDE.md 10) |
| Inside air | Vent breathes. Night condensation is likely | Add 5 to 10 g of silica gel and conformal-coat the Pi, the Witty Pi, the relay and the GV-5 |

The relay is an open mechanical relay. In 100 % humidity its contacts will corrode, so the field version should use a sealed relay or a MOSFET switch.

## 5. Risks and open questions

### Threats to the TEDx date (about 24 November)

| # | Risk | What to do |
|---|---|---|
| 1 | **The bricks take 5 to 10 business days** from BatterySpace (3 needed) | Order on Monday 9 Nov at the latest. Ask which protection board is fitted: the title says 16 A, the part number says "-14A". Ask for the 6 in 18 AWG lead option (LFP-4S2P-14A) |
| 2 | **Boost converter stock.** Digi-Key has 0 and a 17-week lead time. OnlineComponents showed 33 in stock at $51 (snapshot) | Order today, 2 pieces. Backup with the same footprint: TRACO TEN 60-2415WIN (Digi-Key showed 65). Check that its remote pin also turns off when pulled low |
| 3 | **Witty Pi 5 HAT+ with the NVMe Base:** neither vendor says the two stack together | Bench-test the stack in the first week. Fallback: power the Pi over USB-C from a 12 V to 5 V 5 A buck and skip the Witty Pi's timer |
| 4 | **Starlink DC plug size:** Starlink's drawing says 5.5 x 2.5, vendors say 5.5 x 2.1 | Measure the Mini's socket before buying the pigtail, or cut Starlink's own cable |
| 5 | **Relay 3 Click is discontinued** at RS and SparkFun | You already have one. Order a MIKROE Relay Click (5 A, 30 V) as a spare |
| 6 | **Brick lead exit:** only 3.3 mm from the PCM end to the wall. Measure where the leads leave | If they come out of the middle of the end face, 18 AWG bends in the gap. If they need more room, turn the brick so the PCM end faces +x (the same gap) and wrap the leads flat with Kapton tape |

### After TEDx (field version)

| # | Risk |
|---|---|
| 7 | **Battery charging above 45 °C.** In 35 °C shade the inside air reaches 55 to 60 °C. Use the Relay 3 Click's spare second relay to cut the PV line through its NC contact whenever the Witty Pi's TMP112 reads over 43 °C. Add a 10 k NTC on the brick |
| 8 | **The Pi throttles under long full load** in the field. A stick-on heatsink isn't enough, so add a metal path from the chip to the outside (a copper strap to the rear face) or keep the field workload light |
| 9 | **The folded panel covers the heat plate** on a tree, and the plate reaches about 88 °C. Cut a window in the panel over the plate (it must miss the hinge inserts at y -72.7), or hang the unit with the panel open |
| 10 | **Daily energy:** the 5 A GV-5 brings in about 221 Wh a day, against 324 Wh with the Pi always on. Schedule the Pi with the Witty Pi, or move to a 10 A charger with a 100 to 130 W panel |
| 11 | **The GV-5 must have pin 7 tied to load-minus**, or it charges a 4S battery only to 10.7 V |
| 12 | **Mounted height of the GV-5 is an ESTIMATE** (16 mm on its IDC). Its zone has 5.7 mm under the brick to spare |
| 13 | **A third B pack:** P1 has 2 docks, so a third needs a new dock (the rev9 decision stands) |
| 14 | **ESTIMATES still to measure:** Pi 5 component heights, NVMe Base stack height, Wago 221-415 height, vent cap diameter, USB-C bulkhead depth, AudioMoth current, Pimoroni BME688 holes |

## 6. Not verified (needs parts)

These have not been checked:
- the real sizes of every part, measured against their vendor figures
- the boost's efficiency at 12.8 V in
- the Witty Pi's efficiency
- the SSD's power on a Pi
- the thermal model (needs a thermocouple run: closed box, 2 h, Starlink on)
- the slide and Powerpole mate (unchanged rev9 items)
- water tightness
