# Dome A core board: current run through the routed copper (DC simulation, 12 Dec 2026)

What this is: the real copper of each power net (stored pours, tracks, pads, vias, all six layers) was turned into a resistor network on a 0.1 mm grid, the design current was pushed in at the source pads and taken out at the sink pads, and the network was solved. Script: `scripts/d102_dc_sim.py` (input: `scripts/d102_dump_board.py`). Pictures: one PNG per segment in this folder; grey is copper that carries almost nothing, yellow to red is where the power is lost (log scale, red = most).

What it is not: it does not simulate the charger's control loop, MPPT, the buck regulator or firmware. FETs, shunts, fuses and connectors are not in the copper model; the budgets below add them from their rated resistances.

Assumptions: copper 1.72e-8 ohm m at 20 C (losses are about 25 % higher at 85 C); outer copper 70 um, inner 15.2 um; via plating 20 um; the pads of one part are tied together; parallel parts share equally. Necks 0.4 mm wide are only four grid cells across, so their resistance is slightly overstated.

## Result per segment
| # | Segment | Net | A | mohm | Drop mV | Loss W | Peak A/mm2 | Peak at (x, y), layer | Loss within 1 mm of the peak, mW |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PV header to the PV fuse | PV_CONN_P | 7.30 | 1.79 | 13.1 | 0.095 | 71 | (220.8, 134.9) B.Cu | 3 |
| 2 | PV fuse to the input sense resistor | PV_POS | 7.30 | 10.44 | 76.2 | 0.557 | 138 | (203.6, 52.7) F.Cu | 11 |
| 3 | input sense resistor to the buck high-side FET | CHG_VIN | 7.30 | 0.34 | 2.5 | 0.018 | 110 | (194.2, 55.4) F.Cu | 3 |
| 4 | switch node 1: Q101 source to the inductor (the 0.5 mm band) | CHG_SW1 | 7.30 | 1.34 | 9.8 | 0.072 | 243 | (188.8, 49.9) F.Cu | 30 |
| 5 | switch node 2: inductor to the boost high-side FET | CHG_SW2 | 7.64 | 0.86 | 6.5 | 0.050 | 111 | (162.2, 50.8) F.Cu | 8 |
| 6 | charger output to the output sense resistor | CHG_OUT | 7.64 | 0.26 | 2.0 | 0.015 | 100 | (149.4, 53.5) F.Cu | 2 |
| 7 | output sense resistor to the link JP101 | CHG_BAT | 7.64 | 2.63 | 20.1 | 0.154 | 125 | (144.9, 57.3) F.Cu | 9 |
| 8 | link to the over-voltage FET (reworked: B.Cu strap + 2 vias) | CHG_LINK | 7.64 | 2.26 | 17.3 | 0.132 | 100 | (134.7, 53.6) B.Cu | 6 |
| 9 | between the two over-voltage FETs | CHG_OVP_MID | 7.64 | 0.03 | 0.2 | 0.002 | 17 | (132.0, 59.2) F.Cu | 1 |
| 10 | charge bus to the pack A1 charge shunt (whole charge current into one pack) | CHG_BUS | 7.64 | 1.32 | 10.1 | 0.077 | 55 | (101.7, 64.0) B.Cu | 2 |
| 11 | charge bus to the dock L charge shunt (longest run) | CHG_BUS | 7.64 | 2.50 | 19.1 | 0.146 | 74 | (58.3, 64.0) B.Cu | 3 |
| 12 | pack A1 charge shunt to its charge FET | A1_CHG_IN | 7.64 | 1.12 | 8.6 | 0.066 | 114 | (100.3, 48.0) F.Cu | 10 |
| 13 | pack A1 charge path mid node | A1_DC_MID | 7.64 | 0.25 | 1.9 | 0.014 | 92 | (97.2, 43.7) F.Cu | 5 |
| 14 | pack A1 node, charging: Q308 to the fuse | PK_A1 | 7.64 | 5.08 | 38.8 | 0.297 | 258 | (91.1, 50.3) F.Cu | 32 |
| 15 | pack A1 node, discharging at the fuse rating: fuse to the two ideal-diode FETs | PK_A1 | 10.00 | 5.43 | 54.3 | 0.543 | 330 | (91.1, 50.3) F.Cu | 53 |
| 16 | pack A1 fuse to its header | BATA1_P | 10.00 | 0.11 | 1.1 | 0.011 | 41 | (98.5, 85.1) F.Cu | 4 |
| 17 | pack A2 node, discharging at the fuse rating | PK_A2 | 10.00 | 4.21 | 42.1 | 0.421 | 354 | (70.6, 50.0) F.Cu | 66 |
| 18 | dock R node, discharging at the fuse rating | P1_PK | 10.00 | 4.29 | 42.9 | 0.429 | 291 | (115.7, 42.0) F.Cu | 56 |
| 19 | dock L node, discharging at the fuse rating | P2_PK | 10.00 | 6.27 | 62.7 | 0.627 | 435 | (49.0, 59.8) F.Cu | 76 |
| 20 | bank bus: pack A1 diodes to the bus shunt (one pack carries the whole 9 A load) | BAT_BANK | 9.00 | 0.65 | 5.9 | 0.053 | 94 | (93.8, 35.2) F.Cu | 7 |
| 21 | bank bus: dock L diodes to the bus shunt (longest run) | BAT_BANK | 9.00 | 3.41 | 30.7 | 0.276 | 152 | (60.9, 38.1) F.Cu | 14 |
| 22 | system rail to the Pi buck input pin (reworked) | VBAT_SYS | 3.20 | 18.59 | 59.5 | 0.190 | 69 | (32.0, 125.0) B.Cu | 3 |
| 23 | system rail to the Starlink switch | VBAT_SYS | 6.00 | 7.72 | 46.3 | 0.278 | 116 | (106.5, 65.1) F.Cu | 16 |
| 24 | Pi buck switch pin to its inductor | PI_SW | 5.00 | 1.66 | 8.3 | 0.041 | 179 | (31.5, 131.1) F.Cu | 13 |
| 25 | Pi buck output to the link JP1002 | PI_5V_BUCK | 5.00 | 1.60 | 8.0 | 0.040 | 88 | (33.7, 146.2) F.Cu | 5 |
| 26 | link to the Pi OR-ing FET | PI_5V_ANODE | 5.00 | 0.13 | 0.7 | 0.003 | 52 | (29.5, 145.5) F.Cu | 2 |
| 27 | 5 V to the two Pi header pins | +5V_PI | 5.00 | 1.25 | 6.3 | 0.031 | 43 | (45.3, 158.1) B.Cu | 2 |
| 28 | Starlink switch output to the link JP1201 | SL_VIN | 6.00 | 1.13 | 6.8 | 0.041 | 69 | (123.5, 88.0) F.Cu | 3 |
| 29 | link to the Starlink header | SL_OUT | 6.00 | 0.27 | 1.6 | 0.010 | 73 | (120.2, 89.2) F.Cu | 5 |

Sum of the copper loss over all 29 segments at their test currents: 4.7 W (they are never all at full current at once).

## End-to-end budgets (copper from the simulation + parts at their rated maximum resistance)
| Path | Current | Total drop | Total loss | Of which copper |
|---|---|---|---|---|
| PV header to the buck FET (F201, R101) | 7.30 A | 147 mV | 1.08 W | 0.67 W |
| Charger sense point (R102) to the pack A1 header (JP101, Q108, Q109, R317, Q307, Q308, F301) | 7.64 A | 402 mV | 3.07 W | 0.75 W |
| Pack A1 header to the system rail (F301, Q305 and Q306 in parallel, R501) | 9.0 A | 161 mV | 1.44 W | 0.50 W |
| System rail to the Pi buck input pin | 3.2 A | 60 mV | 0.19 W | 0.19 W |
| System rail to the Starlink header (copper and JP1201; the switch U1201 itself not included) | 6.0 A | 61 mV | 0.37 W | 0.33 W |
| Pi buck output (its sense point) to the two Pi header pins (JP1002, Q1001) | 5.0 A | 29 mV | 0.15 W | 0.07 W |

## What it shows
1. **Nothing in the copper is close to failing.** The most a single net loses is 0.63 W (the dock L pack node at the 10 A fuse rating). At the 7.3 A a dock pack can deliver it is 0.33 W.
2. **The accepted necks are the hottest spots, and they are small.** Peak current density is 435 A/mm2 in the dock L node at (49.0, 59.8), 354 in pack A2, 330 in pack A1, 291 in dock R and 243 in the switch node at Q101. Each of these spots dissipates 30 to 76 mW inside a 2 mm circle, surrounded by wide pours that carry the heat away.
3. **The charge path drops 0.40 V between the charger's sense point and the pack at the full 7.64 A** (0.16 V at the 3 A firmware ceiling). Most of it is the two over-voltage FETs, the two pack FETs, the shunt and the fuse; copper is 0.10 V. The pack therefore sees less than the set voltage until the current tapers. Charging slows earlier than an ideal charger would; it still ends at the set voltage, because the drop goes to zero with the current.
4. **The long PV run is the largest single copper loss:** 10.4 mohm, 76 mV and 0.56 W from the PV fuse to the input sense resistor at 7.3 A. At a 36 V panel voltage that is 0.2 %.
5. **The two reworked paths check out.** The charge link is 2.26 mohm (0.13 W at 7.64 A). The system rail to the Pi buck pin is 18.6 mohm: 60 mV and 0.19 W at 3.2 A, spread over a 100 mm run, with no hot spot (peak 69 A/mm2).
6. **The Pi gets its voltage.** From the buck's sense point to the header pins the drop is 29 mV at 5 A; the harness comes on top of that.
7. **The system rail to the Starlink switch has one narrow stretch** (peak 116 A/mm2 at (106.5, 65.1)): 46 mV and 0.28 W at 6 A.

## Heat, as an estimate only
A pack channel at a continuous 10 A loses about 0.5 to 0.6 W in its node copper, 0.76 W in the fuse, 0.25 W in the two diode FETs. That is roughly 1.5 W in a 15 x 40 mm column. With the two ground planes spreading the heat, a simple plate estimate gives a local rise in the order of 15 to 30 K above the board average. This is not a thermal simulation; it is the number to check with a thermal camera at bring-up.

## Limits
- DC only. The switch-node and buck currents are pulsed; the simulation uses their average.
- Copper at 20 C. Multiply losses and drops by about 1.25 for 85 C copper.
- Parallel FETs are assumed to share equally; pads are treated as equipotential.
- Ground returns (the two solid planes) are not simulated.
