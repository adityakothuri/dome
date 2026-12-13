# Dome A core board, rev A

Solar charger and battery hub for Dome A. A BQ25756 buck-boost charges the bank from a series PV string. Two internal packs and two side docks each sit behind ideal-diode switches. The board also feeds the Pi 5 (5 V buck) and the Starlink Mini. It is 6 layers, 206 x 150 mm, with every part on the top side.

## What's here
- `dome-a-core_schematic.pdf`: 18 sheets: block diagram, power tree, then one sheet per function
- `dome-a-core_kicad.zip`: full KiCad 10 project
- `fab/`: JLC Gerbers and drill, BOM (150 lines, 357 parts), CPL
- `images/`: top view, 3D, parts coloured by block, and an assembly drawing with every reference

## Layout
Power flows one way, right to left: PV input on the right leg, then the charger (laid out like TI's EVM), the over-voltage barrier, the four pack and dock channels, the bus along the top, and the Pi and Starlink loads on the left. The outline is the enclosure's free space around the Pi and battery, which is why parts of it are empty. `images/placement_blocks.png` shows the blocks.

6 layers, not 4: with 2 oz outer copper and wide power pours for 10 A pack paths, 4 layers still left 83 connections unrouted after several passes. The two inner GND planes (layers 2 and 5) stay solid under the switching stages.

## Checks done
- DRC: 0 errors, 0 unconnected, 0 parity, at 0.15 mm (JLC 2 oz) with the PV nets held to 0.6 / 1.0 mm
- ERC: clean apart from one harmless warning
- The netlist matches the design intent pin for pin, and every IC pin was checked against its datasheet
- Independent reviews: schematic, footprints, BOM / CPL, power and signal layout, fab files, mechanical fit. The fixes from those reviews were re-checked.
- DC current-flow check on the routed copper: no power path close to its limit

## Worth a look
- Six power nets have short necks under my own 0.8 mm floor, 0.4 to 0.55 mm. The worst dissipates about 80 mW at 10 A.
- Dock R isn't laid out as a copy of the other three channels, and the A1 temperature network sits about 35 mm from its comparator.
- The strip above the charger is dense, so about 180 references live on the assembly drawing instead of the silkscreen.
- TI's layout checklist items M2, M3 and L1 aren't met: a few small charger parts sit 9 to 15 mm from their pins.
- The Pi 5 V buck input was reworked late and checks out on paper, but needs a temperature check at full load.

## Ordering
JLC 6-layer, 1.6 mm, 2 oz outer, ENIG. Epoxy-fill and cap every 0.2 and 0.3 mm hole (124 vias sit in pads). Allow through-hole assembly for the connectors. Check part rotations in JLC's placement preview before paying. The PV socket, Pi socket and four fuse holders aren't stocked at JLC and are fitted by hand.
