# Printing Dome P1 (rev13, final) on a Bambu Lab P1P

Everything is sliced already. The plates are in **`print_P1P_PETG/`**, numbered in print order.

Each `.gcode.3mf` was sliced with OrcaSlicer 2.4.2 for:
- **Bambu Lab P1P, 0.4 mm nozzle, Textured PEI plate**;
- **Bambu PETG Basic**, 255 °C nozzle, 70 °C bed;
- 0.20 mm layers, 4 walls, 5 top / 5 bottom, 20 % infill.

To print, open the file in Bambu Studio (or Bambu Handy / an SD card), check the plate and filament, and start the job yourself.

The raw STLs, in print orientation, are in `stl/print/rev13/` if you want to re-slice. The presets are in `reports/rev13/slice/presets/`.

**Totals:** about **24 h 44 min** of printing and **702 g** of PETG, so buy 1 kg plus a spare roll.

## Why PETG, not ASA

The P1P has no enclosure. ASA shrinks as it cools, so a 191 mm shell warps and splits its layers in open air. PETG prints well on an open printer and holds its shape to about 65 °C (heat deflection temperature). On stage, the air inside A is about 53-60 °C (estimate), so PETG is fine indoors for TEDx.

**Don't leave the unit in a hot car or in direct sun.** Field units go back to ASA (enclosed printer) or MJF PA12.

## Before you start

1. **Dry the PETG:** 65 °C for 4-6 h (filament dryer or the P1P bed with a box over the spool). Wet PETG strings and prints weak layers. Dryness matters most for the 11 h shell.
2. **Plate:** Textured PEI, washed with dish soap and water, no fingerprints. No glue is needed on textured PEI. On a smooth PEI plate, use a thin layer of glue stick as a release (PETG can tear smooth PEI).
3. **Room:** keep the P1P out of drafts (window, AC vent). No enclosure needed.

## Print order

| # | File | Time | PETG | Supports | Notes |
|---|---|---|---|---|---|
| 01 | `01_p1r13_adapter` | 1 h 14 | 50 g | none | **Print first, click it into the real Starlink Mini** (CLAUDE.md section 14, v41 steps). It must click, the key must release it, and it must not rattle. Only then print the shell. |
| 02 | `02_A_v41_release_key` | 0 h 21 | 7 g | none | |
| 03 | `03_p1r13_b_side_r` | 3 h 11 | 91 g | under the connector block (plate only) | Logo on the outer side wall |
| 04 | `04_p1r13_b_side_r_lid` | 0 h 33 | 20 g | none | |
| 05 | `05_p1r13_b_side_l` | 3 h 12 | 91 g | under the connector block | Logo (own cut, reads correctly) |
| 06 | `06_p1r13_b_side_l_lid` | 0 h 33 | 20 g | none | |
| 07 | `07_p1r13_stand_bar` | 0 h 43 | 20 g | none | |
| 08 | `08_p1r13_stand_panel` | 1 h 45 | 68 g | none | Logo on the plate side. The first layers show the logo as gaps, and the layers above bridge over it. Leave it on the plate until it's cool. |
| 09 | `09_p1r13_a_cover` | 1 h 58 | 65 g | none | Inner ribs and sensor chamber face up |
| 10 | `10_p1r13_a_shell` | 10 h 59 | 267 g | tree, in the rear-corner pockets and under the pocket housings | The long one. Start it in the morning and check the first layer. |
| 11 | `11_p1r13_well_cover` | 0 h 16 | 5 g | none | **Only after you've measured the Starlink DC plug** (open item) |

Times and weights come from the slicer.

## After printing

- **Supports:** pull them out with pliers. PETG supports were sliced with a 0.25 mm gap so they release; a flush cutter cleans what's left. Don't force supports out of the shell's corner pockets with a screwdriver against the dovetail walls.
- **Heat-set inserts in PETG:** set the iron to **about 220-230 °C** (lower than for ASA) and press slowly and straight.
  - M3 × 5.7: cover screw bosses (9), adapter bosses (4), pack-lid bosses (8).
  - M4 × 8.1: pack-screw bosses in A (2).
  - M2.5 × 4: Pi posts (4).
- **Port holes** are 12.4 mm for the M12 / 12 mm parts and 6.8 mm for RP-SMA. If a part is tight, ream lightly with a step drill.
- **Logo:** to make it pop, run a fine paint marker or acrylic paint (white on black) into the recess and wipe the face clean with isopropyl.
- Assemble in the order in CLAUDE.md (the P1 fitting order). Use the **Shore 40-50A** silicone cord in the cover groove.

## What PETG changes (FEA, `reports/rev13/audit/audit_report.md`)

- **Kickstand panel and hinge bar:** hold, safety factor 3.8 and 3.2. The panel flexes more than ASA (6 mm at the foot under the hinge-slip load); that's expected.
- **Packs:** handling rule unchanged. Never lift or pry the kit by a pack (SF 1.3 at a 50 N pry).
- **Cover seal:** PETG is softer, so with the soft cord the seal opens 0.26 of its 0.3 mm squeeze. The cover is dust- and splash-tight, **not waterproof**. That's fine on stage; don't take the PETG unit out in the rain.
