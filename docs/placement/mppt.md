# mppt sheet placement (checkpoint 3)

Region x 44-94, y 0-44 (board mm, y0 = rear). Source: design/placement/mppt.yaml.
All parts on top, except the 15 test points (bottom). Used courtyard box: top x 44.1-93.7, y 0.35-43.95;
bottom (TPs) x 46.5-91.6, y 1.0-26.5. Nothing is outside the region. Gate: `check_place --sheet mppt` = 0 errors,
0 warnings.

Layout guidance: the LT8491 DS "Board Layout Considerations" (p.76) only says to follow the LT8705 layout
checklist for the power stage. The LT8705 DS is **not in refs/**, so the rules below are the general
4-switch buck-boost practice the LT8705 checklist describes, plus docs/calcs/mppt.md §11 (hot-loop list).
refs/dc2703a.txt has no layout text (it only says board layout matters for the QFN thermal pad).

## Power stage (row y 11-28, all over the gap pad)

`COUT | M4/M3 | L301 | M1/M2 | CIN + RSENSE`, left to right. The output is on the left, the PV on the right.

- **L301** (rot 180) sits in the centre at (64.5, 19.5). SW1 pad is on the right (x 69.8), SW2 pad on the left (x 59.2).
  Each FET's switch-node terminal faces its L301 pad, about 1.5 mm away.
- **Input (buck) hot loop, the tight one:** M1 Q302 (rot 0, D right) sits above M2 Q303 (rot 180, D left, S right).
  C305/C306 sit against the M1 drain, with VIN1 pads 1 mm from it. R313 (RSENSE, rot 0) sits against the M2 source pins. The C305/C306 GND
  pads and the R313 GND pad are 2-3 mm apart on the right edge: loop CIN -> M1 -> SW1 -> M2 -> R313 -> GND ≈ 10 x 13 mm.
  C307 (3rd CIN) is above C305, on the same VIN1 node as the R303 output.
- **Output (boost) loop:** M4 Q305 (rot 180, D left) is above M3 Q304 (rot 0, D right, S left).
  C319/C320/C321 sit against the M4 drain on the left.
  **Trade-off:** there is only one shared RSENSE (R313), and the 16 x 17 mm inductor forces the two legs about 24 mm apart.
  I kept R313 tight on the buck leg, because buck (36 V -> 14.4 V) is the normal mode and M1 is the 1.1 W hard-switched part.
  The M3-source -> R313 (RSNS) path is therefore about 30 mm. Route it as a wide inner-layer pour under L301.
  It only carries switched current in boost/buck-boost (VIN < ~16 V, low PV power).
- Snubber and Schottkys: D305 (SW1-GND, across M2) is under M2. R318/C314 (SW1 RC snubber) are under D305.
  D306 (SW2-GND, across M3) is under M3, with R319/C315 (DNP SW2 snubber) beneath it.
- Gate drive: U301 (rot 90) has its gate/BST/INTVCC pin row facing up at L301's bottom edge. A row of R316, R317, R314, C313, R315
  (BG2, TG2, TG1, BST2 cap, BG1) sits between L301 and U301, about 1 mm from the pins. C312 (BST1) and D303 (DB1) sit at U301's top-left corner.
  D304 (DB2) and R324 (GATEVCC') are in the bottom-right cluster, about 15 mm away. BST2 only switches in boost.
  Gate traces to the FETs run 10-18 mm, which is unavoidable with the IC centred under the inductor. Route them on L3 with returns.
- Small-signal parts are below and beside U301, away from the switch nodes; L301 is above it.
  - Right side: comp (R341/C335/C336), SS C337, RT R342, LDO33 (C330, C329) and INTVCC (C327/C328) caps are within 1-2 mm of their pins.
    Next out are the CSP/CSN filters (R320/R321/C316-318), IMON, CLKDET and the FBIN/FBOUT dividers.
  - Bottom row: R306, C338, R311, R312.
  - Left side: VIN bypass C308 (1210, on the VIN pins) and EXTVCC C331. Further out are the CSNIN/CSNOUT filters (R304/C309/C310, R323/C325/C326)
    and the EXTVCC disconnect (Q306/Q307/R325-R328).

## PV input chain (rear strip, y 0-12)

J301 (rot 180, pins (69.8, 6.6) PV+ and (65.84, 6.6) PV-, both in the rear pocket) feeds two paths:
- PV+: F301 (to the right, pad 1 next to pin 1) -> PV_POS node -> C301/C302/C303 -> R303 RSENSE1 (73.6-79.5, 10.6) -> VIN1 into C307/C305/C306 and M1.
- PV-: Q301 (left of J301, drain toward pin 2) -> GND. Its gate network D302/R301/R302 is below Q301.
- D301 (TVS) is left of Q301, between PV_POS and PV_CONN_N.
  - Its PV- pad is 3 mm from the Q301 drain.
  - Its PV_POS pad needs an inner-layer link from the F301 output, about 15 mm under J301.
- C343 (10 x 10 elec, damping) and C304 sit on PV_POS at the right edge (x 81-94, y 20-35). Feed them by an inner-layer PV_POS strip
  down the right strip. That's fine for a 17 kHz damping cap; calcs §2a: no hot-loop requirement.

## Exits (board mm)

| Net | Where | Toward |
|---|---|---|
| VBUS (8.3 A) | R322 pad 2 (46.4, 26.2), C322/C323 pads (44.9, 29-32) -> left edge x 44, y ≈ 24-28 | power_in VBUS junction (x 24-44, y 14-20) |
| I2C_SCL / I2C_SDA | U302 pins 2/3 (56.6, 41.9 / 42.5) -> y 44 at x ≈ 55-56.5 | mcu pull-ups R508/R509 |
| +3V3 | U302 pin 1 / C340 (54.3, 43.2) -> y 44 at x ≈ 54 | mcu |
| LT_I2C_EN | U302 pin 5 (60.9, 43.2) -> y 44 at x ≈ 61 | mcu R513 / U501 |
| MPPT_STATUS | R347 pad 2 (63.7, 43.5) -> y 44 at x ≈ 64 | mcu U501 pin 7 |
| MPPT_TRIM (DNP) | R348 (49.6, 27.2) -> inner layer -> y 44 at x ≈ 52-57 | mcu U501 pin 12 |
| PV_POS (aux) | C308 pad 1 (62.7, 38.2) -> via -> y 44 at x ≈ 58 | mcu D501 |
| VBUS (aux, LED ring) | from the VBUS pour at x 44-47 on an inner layer | mcu D501 / F501 |
| NTC | J302 at (89.9, 16.3), right strip, cable exits upward | battery pack NTC |

VBUS leaves at y ≈ 24-28, just below the y 10-25 band the coordinator asked for. The COUT stack plus R322 fixes that height.

## Over the gap pad (x 9.5-85.5, y 11-57)

- Fully on: L301, Q302 (M1), Q303 (M2), Q304 (M3), Q305 (M4), R322 (RSENSE2), R318, D305, D306, U301.
- R313 (RSENSE, 0.20 W): about 70 % on, x 80.3-88.0. The RSNS end and body are on; the GND pad overhangs into the GND pour.
- Off: R303 (RSENSE1, y 8.7-12.5), Q301 and F301. calcs §10 puts them at 0.07 W, 0.09 W and 0.07 W at full charge.

## Test points (bottom)

- Off the gap pad, so they stay probe-able:
  - TP301 PV_POS, TP302 PV-, TP303 VOUT1 and TP315 GND are in the rear strip.
  - TP304-TP314 (INTVCC, LDO33, TSENSE, IMON_IN/OUT, SWENO, STATUS, LT_SDA/SCL, VC, ECON) are in two columns at x 87.6/90.6, y 13-26.5.
- Cost: 10-25 mm stubs from U301. Ratsnest is 1538 mm with them, 1317 mm with the test points under U301.

## Open items

- The LT8705 layout checklist isn't in refs/. Check the power-stage layout against it before routing.
- The DNP trim network is split up: R348/R349 are left of R319, C342 is at (44.9, 3.5) and D308 is in the bottom-right cluster.
  - Only D308's IMON_OUT pad is on a sensitive node.
  - Fine while it stays DNP. Regroup it if the trim is ever fitted.
- The tightest courtyard gaps are 0.03-0.09 mm, all small passives with no overlaps: R319 vs C322/C323/D303, C312 vs U301, C303 vs F301/R303, R328 vs U302.
