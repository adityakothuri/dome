# Dome A core board: why each block is where it is (12 Dec 2026)

Pictures: `placement_blocks.png` (every part coloured by block), `pcb_top.png` (top copper and silk).
Board: 206 x 150 mm frame around the Pi and battery bay, 6 layers, every part on the top side.
Every part has a written reason in `state/placement_plan.json` (field `reason`); this page is the summary.

## The outline came first
The shape is the enclosure's free area (`board_envelope_v6.json`; outline and all eight mounting holes match it to 0.000 mm). The middle is cut out for the Pi and the battery. That leaves a wide band across the top and two legs: a narrow one on the right and a wider one on the left.

## Power flows one way, right to left
1. **PV input, right leg.** J201 sits on the edge at the MC4 leads. Behind it, in line: fuse F201, the TVS column D201 / D204 / D206, the blocking diode D207. The reverse-polarity FET Q201 is in the PV return beside the header. Nothing else is on this leg, so the 52 V nets have it to themselves.
2. **MPPT charger, top right.** Laid out like TI's BQ25756 evaluation board: boost pair Q104 / Q103, inductor L101, buck pair Q102 / Q101 in one row; output sense resistor R102 on the left end, input sense resistor R101 on the right end; the eight input polymer capacitors in a row along the edge; the controller U101 directly above the inductor with its gate drives going straight down to the FETs. The charge-current switch FETs (Q110 to Q117) and the pack temperature comparators sit in the quiet strip above the controller.
3. **Charge over-voltage barrier** (U105, Q108 / Q109) is the next thing to the left: the charger output passes through it on its way to the packs.
4. **Four pack channels, top middle.** Dock R, Pack A1, Pack A2, Dock L are four columns. Each column reads top to bottom in current order: three FETs, their controllers, the fallback strip, the TVS, the fuse holder, then the pack connector on the lower edge facing its lead. Pack A1 and Pack A2 are the same layout copied 20.6 mm apart (24 of 27 parts at the identical offset).
5. **Bank bus and monitor** run along the top edge above the four columns: the shunt R501 and the monitors U501 / U502 / U465 sit on the bus they measure.
6. **Loads, left.** The Starlink switch U1201 and its header J1201 are directly under the bus. The Pi 5 V buck is in the left leg beside the Pi harness header J1001, which is on the edge nearest the Pi's 40-pin header. The AudioMoth USB switch and the button header are next to their own headers.

## Rules that were held
- Every connector is on the edge that faces its cable; every NTC header is beside its pack connector.
- Hot parts (charger FETs and inductor, the pack FETs, the Pi buck) are spread along the band, not stacked.
- Every part is at 0 / 90 / 180 / 270 degrees.
- Input capacitors of the charger and of the Pi buck are at the switches they serve (charger hot loops 47 and 37 mm2, ceramics 0.5 to 1.6 mm from the FETs).

## What a reviewer may still pick on (known, not hidden)
- **Dock R is not a copy of Dock L.** Same circuit, different arrangement, because Dock R shares its side with the over-voltage barrier and the charger output. Its NTC header J402 sits to the right of the fuse holder, not beside J401.
- **The strip above the charger is dense.** The temperature comparators and the charge-current switches are packed tightly and their reference texts overlap in places.
- **Most parts are not on a round placement grid** (they sit at module offsets), which shows only in the editor.
- **Six power nets have short necks under the 0.8 mm floor** (`out/final/d102_power_paths.txt`).
- **TI's layout checklist items M2, M3 and L1** for the charger (three small parts 9 to 15 mm from their pins) are not met.
