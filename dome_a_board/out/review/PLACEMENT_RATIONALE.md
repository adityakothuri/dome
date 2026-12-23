# Dome A core board: why each block is where it is (12 Dec 2026)

Pictures in this folder: `placement_blocks.png` (every part coloured by block), `pcb_top.png` (top copper and silk), `assembly_top.png` / `.svg` (every reference designator).
Board: 206 x 150 mm frame around the Pi and battery bay, 6 layers, every part on the top side.
Every part has a written reason in `state/placement_plan.json` (field `reason`). This page is the summary. An independent cold review of the placement checked it against the board (`state/CRITIC/2026-12-12_placement_cold_review.md`); its corrections are in this text and its open points are in the last section.

## The outline came first
The shape is the enclosure's free area (`board_envelope_v6.json`; outline and all eight mounting holes match it to 0.000 mm). The middle is cut out for the Pi and the battery. That leaves a band across the top and two legs. Large parts of the band below the charger and of both legs are empty: the outline is what the enclosure leaves, not what the circuit needs.

## Power flows one way, right to left
1. **PV input, right leg.** Header J201 is on the notch edge at the MC4 leads. Fuse F201 is 0.7 mm from it. The clamps D201 / D204 / D206 and D207 (a shunt clamp from PV+ to ground, not a series diode) stand in one column. The reverse-polarity FET Q201 and its gate parts are one cluster under the header, in the PV return. Nothing else is on this leg.
2. **MPPT charger, top right.** A mirror image of TI's BQ25756 evaluation board: Q104, Q103, inductor L101, Q102, Q101 on one line; output sense resistor R102 at the left end and input sense resistor R101 at the right end on the same line; the hot-loop ceramics in the gap between each FET pair, 0.5 to 1.6 mm from the FETs; the controller U101 centred above the inductor. The gate drives are 19 to 25 mm long with two vias each, because they go round the inductor.
3. **Input and output capacitors.** Four input polymers (C104 to C107) share a row with the two output polymers below the power stage. The other four (C101 to C103, C160) are a column at the right end, next to the input sense resistor.
4. **Charge over-voltage barrier** (U105, Q108 / Q109) is one column to the left of the charger output: divider, capacitors, controller directly over the first gate, the two FETs drain to drain, the link JP101 below.
5. **Four pack channels, top middle.** Pack A1 and Pack A2 are the same layout copied 20.6 mm apart (24 of 27 parts at the identical offset): three FETs in a row, a fourth below, the three controllers with their charge-pump capacitors, the shunt, the fallback strip, the test pads, the TVS, the fuse holder, then the header on the lower edge. Dock L and Dock R use the same module for the FETs, the over-voltage controller and the shunt.
6. **Bank bus and monitor** along the top edge. The bus monitor U501 sits 6 mm from its shunt R501. U502 reads the four pack shunts over Kelvin pairs 31 to 52 mm long. U465 is the ADC for the dock NTCs and the Starlink current.
7. **Loads.** The Starlink switch U1201 is at the foot of the system-rail trunk, with its header J1201 on the cut-out edge. The Pi 5 V buck is in the left leg, 1 mm from the Pi harness header J1001, and follows the TPS56837 datasheet example: input capacitor at the pins, inductor beside the switch pin, output capacitors beyond it, feedback parts on the far side. The AudioMoth headers and their ESD part are one row; the button header is at the top-left corner near the panel button.

## Rules that were held
- Every part is at 0 / 90 / 180 / 270 degrees.
- Power headers face the edge their cable comes from; the A-pack NTC headers sit between the two A-pack headers.
- Each IC's bypass and bootstrap capacitors are at its pins (U101: 1.3 to 2.5 mm).
- Nothing is printed on the silkscreen under a part body or on a pad. References with no free spot are hidden and are on the assembly drawing.

## What a reviewer will notice, and the answer
1. **"The strip above the charger is packed edge to edge while a third of the board is empty."** True: the strip is about 68 % full and the area below the charger about 14 %. The strip is the only quiet place on the controller's side of the power stage; the empty area is on the switching side and next to the input capacitors.
2. **"Dock R does not match the other three."** Its two ideal-diode controllers (U405, U406) with their capacitors, the fallback strip and two test pads are on the other side of the pack-node copper, and its FET row is 2.5 mm higher. Only 13 of its 27 parts sit at the Pack A1 offset (Dock L 19, Pack A2 24). The reason is the bank-bus and charge-bus copper on that side, not a different circuit.
3. **"The dock headers are not under their own fuses."** J431 (Dock L) is 18.5 mm right of its fuse F431 and sits under Pack A2's fuse; J401 is 10.5 mm right of F401. The Dock L column is over the left leg, which has no edge for a header. The silk names each header ("DOCK L", "DOCK R").
4. **"J402 is in the middle of the board."** The Dock R NTC header is 24 mm in from the edge, beside the Dock R fuse. Tagged "DR NTC".
5. **"The A1 temperature network is far from its comparator."** R119, R120, R140, R141, D105, D106 sit right of the controller, 30 to 39 mm from U104, while the identical A2 network is 3 to 16 mm from U102. This is the weakest placement on the board. The signal is a slow NTC voltage; it works, and it is the first thing to move if the board is ever re-placed.
6. **"Seven small charger parts are far from their pins."** R127 is 31 mm from the two neighbouring pins it joins; C131 is 14.6 mm from its pin; R107, R108, R109, C116, C117 are 9 to 11 mm away. TI's layout checklist items M2, M3 and L1 are therefore not met. No effect is expected at these frequencies; it is recorded, not fixed.
7. **"The eight charge-current FETs are in three orientations and their rows do not line up."** Each drain was placed to land on the next source. It reads untidy; it is electrically deliberate.
8. **"Many parts have no reference on silk."** 184 of 441, mostly resistors and capacitors in the charger strip, because there is no room beside them; the controller U101 is one of them. All are on `assembly_top.png`.
9. **"Some parts touch."** The over-voltage FETs Q108 / Q109 touch the output polymers C128 / C138 courtyard to courtyard.
10. **Routing that looks casual:** a 3.3 V track that follows the cut-out edge for 60 mm and then crosses empty board on a diagonal, and star-shaped via fans at the pour joints.

## Known electrical leftovers (not placement)
- Six power nets have short necks under the 0.8 mm floor (`out/final/d102_power_paths.txt`).
- Most parts are not on a round placement grid; they sit at module offsets.
