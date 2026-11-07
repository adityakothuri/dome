# Dome P1: hand-off for the TEDxBoston demo

## What it is

Dome is a small solar-powered computer and battery that clips onto the back of a Starlink Mini satellite dish. It's built for wildlife monitoring in the Congo rainforest. A Raspberry Pi computer records sound (from an AudioMoth recorder) and sends data over Starlink. A custom circuit board charges the batteries from a solar panel and powers both the Pi and the dish.

It has three parts:
- **Box A** clips into the dish's kickstand slot. It holds the computer, the circuit board and one battery.
- **Two side packs** slide onto A's sides from behind. Each is one extra battery.
- **A fold-out back panel** (like the Nintendo Switch 2's stand) on two friction hinges holds the whole thing at any angle from 20 to 40 degrees on a table. Folded, it is A's back face.

Every battery is 84 Wh, under the 100 Wh airline limit, so the kit can travel in carry-on luggage.

## Where it stands (3 Nov 2026)

| Area | Status |
|---|---|
| 3D design | **Done and checked on the computer.** 13 printed parts plus an aluminium plate; everything fits, nothing collides. One error was found and fixed today (the computer's mounting posts were in the wrong place) |
| Printing | not started. About 0.4 kg of ASA plastic and roughly 13 to 26 hours of printer time (estimate) |
| Batteries | **must be ordered now** (5 to 10 business days) |
| Circuit board | designed, not yet made. **Must be ordered by about 6 Nov** |
| Tested for real | nothing yet: no print, no fit on a real dish, no water or heat test |

**One-line summary:** the design is ready to print. The demo now depends on ordering the batteries and the circuit board this week, and fitting one small temperature sensor to the main battery.

## One-page summary

- **Size:** 273 x 342 mm (the dish is 260 x 299). It sticks out 102 mm behind the dish.
- **Weight:** about 4.5 kg with the dish, 3.4 kg without. Estimated, not yet weighed.
- **Battery:** 3 x 84 Wh = 253 Wh. That runs the Pi and the Starlink dish for about 5 hours with no sun.
- **Stage angle:** 35 degrees. Never steeper than 40 degrees with cables plugged in (the rear ports face the table).
  - Stability: the table would have to tilt 31 degrees before it falls backward. A 10 N push (about 1 kg of force) on the top edge of the dish tips it backward.
  - Don't use the 50 degree setting on stage: there, a half-kilogram push tips it over.
- **Heat:** fine for 1 hour indoors. Test it before running 2 hours, because the closed box warms by about 30 degrees C over 2 hours.
- **Showing charging indoors:** feed the solar input from a bench power supply set to 30 to 36 V with a 2 to 3 A current limit.

## Bill of materials

Removed. The only bill of materials is **`bom/Dome_P1_BOM.pdf`** (source `bom/bom.json`, rev11).

## Print settings

| Setting | Value |
|---|---|
| Printer | any enclosed printer with a bed of at least 200 x 200 mm (the audit assumed 256 x 256 x 256) |
| Material | **ASA** (stiff, handles heat and sun). PETG works for an indoor demo but softens in a hot car or in the sun |
| Nozzle / layer | 0.4 mm / 0.2 mm |
| Walls / top and bottom | 4 walls / 5 layers |
| Infill | 15 % gyroid (the side packs are almost all wall anyway) |
| Temperatures | 260 °C nozzle, 100 °C bed, enclosure about 60 °C. Dry the filament first |
| Holes | print as modelled, then clean with a drill: 3.4 mm (M3 clearance), 4.4 mm (M4 clearance). Leave the insert holes (4.0 and 5.6) as printed |

| Part (file in `stl/print/`) | Qty | Lies on the bed | Supports | Time (est.) |
|---|---|---|---|---|
| `dome_p1_adapter.stl` | 1 | flat, latch teeth up | none | 1.5 to 2.5 h. **Print this first and click it onto the dish** |
| `dome_A_v41_release_key.stl` | 1 | flat | none | 0.3 h |
| `dome_p1_a_shell.stl` | 1 | dish side down | in the two rear corner pockets only | 5 to 10 h |
| `dome_p1_a_cover.stl` | 1 | outer face down | none | 1.5 to 3 h |
| `dome_p1_well_cover.stl` | 1 | plate down | none | 0.2 h |
| `dome_p1_b_side_r.stl`, `_l.stl` | 1 each | floor down | 5 mm under the connector block | 2 to 4 h each |

The side packs are 172 mm long since rev 6 (8 mm added at the front for the lid screws).
| `dome_p1_b_side_r_lid.stl`, `_l_lid.stl` | 1 each | flat outer face down (countersinks on the bed, screw pads up) | none | 0.5 h each |
| `dome_p1_stand_panel.stl` (kickstand back panel) | 1 | outer face down | none | 2 to 4 h |
| `dome_p1_stand_bar.stl` (hinge bar) | 1 | outer face down | none | 0.7 h |

Total printer time is roughly 13 hours on a fast printer (Bambu class) and 26 on a standard one. These are estimates from part volume; no slicer was run.

## Step-by-step assembly

Tools: a soldering iron with a heat-set insert tip, hex keys (2, 2.5 and 3 mm), a Phillips #1, a crimp tool for Molex/JST, a wire stripper, a multimeter, a 3.4 mm and a 4.4 mm drill bit.

**Before you start:**
- Flash the board's microcontroller (Tag-Connect pad J503) and load the Pi's SSD. Once A is closed, the battery covers the board.
- **Program the board's LT8491 charger chip once on the bench** (PCB team's BRINGUP.md). A factory-fresh chip will not charge.

### Box A

1. **Test fit first.** Screw the adapter (4 x M3 x 8 countersunk) to a printed coupon or the shell. Slide it onto the Starlink Mini until both latches click. Push the release key in and slide it off. If it doesn't click or doesn't release, stop and measure the dish (CLAUDE.md §14).
2. **Inserts.** Melt in the brass inserts with the iron:
   - 8 x M3 in the cover bosses;
   - 4 x M3 in the adapter bosses;
   - 2 x M4 in the rear corner bosses, pressed in from the pocket end face.
3. **Ports.** Fit the five rear-face ports: vent, PV gland, RP-SMA, switch, USB-C. Fit the well cover with its two glands.
4. **Powerpole sockets in A.** Assemble each pair in Anderson's standard orientation: tongue up, **red on top**. Push the pair into its sleeve from the pocket until it stops on the back lip. Hold it with one small drop of CA glue at the face, not epoxy, so a mistake can be undone. Write "RED UP" beside the pocket. Leads exit through the lip. (The field version pots it in epoxy.)
5. **Pi stack.** Assemble Pi 5 + NVMe Base + SSD + heatsink + Witty Pi. Screw it to the four posts with M2.5 x 6 screws (a drop of plastic-safe threadlocker).
6. **Battery.**
   - Tape the 10 k NTC to the battery's side.
   - Stick the battery to the top floor with VHB, in front of the Pi.
   - Run its leads through the 15 A inline fuse.
7. **Wiring along the reserved channels** (see `img/plan_zones.png`):
   - Witty Pi power from J401, Pi link (J501) and Qwiic (J504) run back along the side channels under the battery's ends, then up behind the battery to the Pi.
   - Starlink DC from J401 runs forward to the well cover gland.
   - Leave 150 to 200 mm leads.
   - The PV lead runs from J301 up over the 15 A inline fuse to its gland, which is 33 mm up the rear face since rev 9.
   - The sensor breakout reads A's inside air. Mount it as high as its standoffs allow, toward the vent (it sits about 20 mm below the vent).
8. **Cover kit.**
   - Bond the aluminium plate to the cover's inside with MS polymer, over the window.
   - Lay the gap pad on it.
   - Stand the board on the four nylon spacers with nylon screws.
   - Fit the 2-way B-bus fuse block (2 x 10 A) on the cover.
9. **Plug in:**
   - J101: battery A and the B-bus from the Powerpole sockets through the fuse block;
   - J301: PV;
   - J302: NTC;
   - J401, J501, J502 (switch LED) and J504.
10. **Close.**
    - Lay the 1.5 mm silicone cord in the cover groove.
    - Fit the cover.
    - Fit 4 x M3 x 10 countersunk screws at the four rear holes. The four front holes take the hinge bar's screws.

### Kickstand

11. **Hinges on the bar.** Melt 4 short M4 inserts into the hinge bar and 4 into the panel. Screw each Southco E6-10-220-50 hinge's fixed leaf to the bar (2 x M4 x 8 + washers).
12. **Bar and panel on A.** Bar on the four front cover holes with M3 x 12 button heads. Lay the panel flat on A's back and screw each hinge's moving leaf to it. It should swing smoothly and hold at 35°. **First measure the real hinge:** if its holes or barrel differ from the CAD, update `STAND["hw"]` in `scripts/layout_p1.py` and reprint the bar and panel.

### Side packs

13. **Pack wiring.** Melt in the four M3 inserts in the pack's corner bosses. Fit the Powerpole pair into the pack's block, **red on top**, held with a drop of CA. Wire the 10 A inline fuse into the battery's + lead, in the space behind the battery.
14. **Close the pack.** Drop the battery in through the open top and add the foam pad. Screw the lid on with 4 x M3 x 8 countersunk screws; the heads sit flush. No glue: unscrew the lid to reach the fuse or fix the wiring.
15. **Check polarity before the first mate.** On every Powerpole face, A's and each pack's, the meter must read **+12 to 14 V on red**. If it reads negative, do not mate.
16. **Fit the packs.** **Charge every pack full first, and dock only when all packs are within 0.5 V of each other, with the loads off.** A low pack docked onto full ones draws 11 to 17 A and can blow its 10 A fuse, which is sealed inside the pack. Slide each pack on from behind until its block stops. Tighten the flush M4 x 30 screw with a 3 mm hex key.

### On the dish

17. Plug the Starlink leads in, slide A onto the Mini until it clicks, and set it on its kickstand.

## Demo day

- **Charging on stage, no sun:**
  - Bench supply at 30 to 36 V with a 2 to 3 A current limit, into the PV input (MC4 lead). That gives about 4.9 A into the batteries at a 2 A limit, or 7.3 A at 3 A (PCB audit; not bench-tested yet).
  - **Turn the bench supply on first.** The board only switches the Pi and Starlink on above about 13.4 V (worst case 14.0 V), and resting batteries alone may sit below that.
  - Don't use a USB-C PD trigger: the charger's power-point tracking can push a PD charger into shutdown.
- **Time:** power up about 15 minutes before you go on, not hours earlier. The box warms by about 20 °C in the first hour.
- **After the talk:** fold the panel flat before people pick the unit up. If someone leans on the dish, the hinges let the panel fold slowly; nothing breaks.

### Flying

- Each battery is 84 Wh, under the 100 Wh limit, and needs no airline approval. Keep them in carry-on.
- Pull the 10 A fuses from A's B-bus block. Tape over the Powerpole faces on the packs.
- Stick a label on each pack and on A: "LiFePO4 12.8 V 6.6 Ah 84 Wh". The vendor label is hidden inside the printed case.
- Carry the BatterySpace spec page and the UN38.3 summary.

### Spares

- 1 spare friction hinge, 1 adapter, 1 release key;
- 1 battery;
- 10 A and 15 A fuses;
- M3 and M4 screws;
- Powerpole housings and contacts;
- a hex key set, a multimeter, a USB-C cable, and a spare board if two were built.

## If the PCB is late

See `BACKUP_POWER.md`. In short, a Genasun/Sunforge GV-5-MOD-LFP (83 x 48 x 12 mm) goes in the board's slot inside A and charges all three batteries. Its load output feeds the Witty Pi directly (the Witty Pi takes 6 to 30 V), and the Starlink Mini runs from its own mains supply on stage. **With this module, set the bench supply to 18 to 20 V, never 30 V or more.** Order it now as insurance (about $140 to $170 with the parts around it).

## Known limits of this prototype

- Not waterproof. The Powerpole windows are potted, not sealed to IP67. Indoors only.
- Heat: fine for 1 hour indoors. Untested in the sun.
- The adapter has not been tried on a real dish yet.
- The kickstand's hold comes from two bought friction hinges (catalogue torque, not yet measured). If someone leans on the dish, it folds slowly instead of holding.
- Battery and part sizes are from vendor pages, not measured.

## What changes for the field version (Congo)

- IP67 connectors between A and the packs (the magnetic spring-pin design, v53), potted housings, and a gasket under the pack lids.
- Friction hinges sized after a real torque test, and a recess so the folded panel sits flush.
- 97 Wh custom batteries (8 x 3.8 Ah cells), still under 100 Wh.
- A proper heat path and testing in full sun at 35 °C.
- Water tests: 30 minutes at 300 mm.
- Printing in MJF nylon (PA12) instead of FDM ASA, so there are no leak paths through layer lines.

## Two-and-a-half-week plan (4 to 23 Nov)

| Day | Date | Work |
|---|---|---|
| 1 | Tue 4 Nov | Order the 4 batteries, the Pi parts (US sellers), Powerpoles, ports, fasteners, inserts, gap pad and NTC. Start printing the adapter + release key |
| 2 | Wed 5 Nov | Click the adapter onto the real Mini (test 1). Order the aluminium plate. Print the A shell |
| 3 | Thu 6 Nov | **Order the PCB (fab + assembly).** Measure the ports when they arrive. Print the cover and the well cover |
| 4 | Fri 7 Nov | Print the side packs and lids. Decide go / no-go on the PCB backup and order the modules if needed |
| 5 | Sat 8 Nov | Print the kickstand panel and hinge bar. Test the slide: one pack on A, check that it slides with 0.4 mm clearance and that the Powerpole faces meet |
| 6 to 7 | 9 to 10 Nov | Inserts, ports, Powerpole potting in A. Assemble the Pi stack and load the software |
| 8 | Tue 11 Nov | Kickstand assembly (hinges arrive); stand test at 20 / 35 / 40° with dummy weights (sandbags of 0.8 kg in place of the bricks); hang 2 kg off the open panel's edge |
| 9 to 12 | 12 to 15 Nov | Batteries arrive (earliest). NTC on A's brick; pack wiring, potting, lids. **Meter test every Powerpole face** |
| 13 to 14 | 16 to 17 Nov | PCB arrives (if ordered 6 Nov). Bench bring-up outside the box (PCB team's BRINGUP.md) |
| 15 | Tue 18 Nov | Fit the PCB, close A, full system on the dish, charge from the bench supply |
| 16 | Wed 19 Nov | **2-hour soak test:** thermocouple on the Pi and the brick, Starlink on, the real demo script |
| 17 | Thu 20 Nov | Fix what the soak test found. Weigh it and check the stability numbers |
| 18 | Fri 21 Nov | Rehearse: set-up time, charging demo, packing for the flight |
| 19 to 20 | 22 to 23 Nov | Travel and demo. Spares bag |
