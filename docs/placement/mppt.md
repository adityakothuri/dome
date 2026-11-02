# mppt sheet placement (checkpoint 3, power stage re-placed 2026-11-02)

Region x 44-94, y -6..44 (board mm, y0 = rear). Source: design/placement/mppt.yaml.
All parts on top, except the 15 test points (bottom). Gate: `check_place` = 0 staged, 0 errors, 0 warnings;
`check_3d` = 0 violations. Ratsnest (mppt sheet) 1442 mm (was 1538 mm before the re-place).

## References followed

- **LT8705 datasheet, "Circuit Board Layout Checklist" and Fig. 13a** (pp. 35-36, text in refs/lt8705_layout.txt).
  The LT8491 DS "Board Layout Considerations" (p.76) points to it for the power stage. Source: the dtsheet.com mirror
  of the LT8705 DS (8705p); analog.com still unreachable from this machine.
- **DC2703A demo board, top-side photo** (demo manual Rev 0, Fig. 5, p.12; chipdip mirror). It shows the switch
  FETs in one column, **M2 / RSENSE (R003) / M3 next to each other**, M1 beside M2 and M4 beside M3, the CIN and COUT
  ceramics beside them. The inductor is not on the top side (it sits on the bottom of that board).
  The demo board's layout files (design ZIP) were **not** obtained: only the photo was used.

## Power stage: one inline row (Fig. 13a), y 12.8-18.4, all over the gap pad

`COUT C321/C319/C320 | M4 Q305 | M3 Q304 | R313 | M2 Q303 | M1 Q302 | CIN C305/C306 (C307)`, left to right.

- **R313 (RSENSE) stands upright between M3 and M2** (rot 90): RSNS pad at the bottom (65.8, 18.6), GND pad at the
  top (65.8, 12.6). M3's sources (right side, rot 180) and M2's sources (left side, rot 0) face it from both sides:
  3.0 mm and 3.7 mm pad to pad (closest pads about 2 mm). Was: M2 2.0 mm, **M3 31.5 mm**.
- The switch nodes sit between the FET pairs: SW1 = M2 drain tab + M1 source pins (3.6 mm apart), SW2 = M3 drain
  tab + M4 source pins (3.6 mm).
- CIN VIN1 pad to the M1 drain 3.8 mm; COUT VOUT1 pad to the M4 drain 4.1 mm (unchanged).
- Hot loops as Fig. 13a draws them: CIN -> M1 -> M2 -> R313 runs 21 mm along the row, COUT -> M4 -> M3 -> R313 21 mm,
  and both return on the L2 GND plane directly under the row. Before, the buck loop was a compact 10 x 13 mm square
  but the boost loop had the 31.5 mm M3 -> R313 path.
- **L301** (rot 180) sits under the row, centred on R313: SW2 pad (60.5) under M3's tab, SW1 pad (71.1) under M2's tab.
  Each SW node runs about 4 mm down to the inductor pad (tab edge to pad edge).
- **Schottkys** under the SW nodes: D305 (SW1 -> GND, across M2) at (76.5, 20), its SW1 pad under M1's source pins;
  D306 (SW2 -> GND, across M3) at (55, 20).
- **Snubbers:** R318 (rot 0, SW1 pad left) at (83.3, 21.3) with C314 under its SNB1 end; DNP R319/C315 beside D306.
- **Gates:** M1/M2 gate pins face down (toward U301), M3/M4 gate pins face up (toward the rear strip; via there).

## LT8491 (U301) right of L301

U301 at (81, 34.9), rot 90: the gate/BST/SW pin row faces up toward the FET row. Three rows of drive parts in
between, all within 1.6-6 mm of their pins:

- row next to the pins: C312 (BST1), C313 (BST2), **C327 (INTVCC/GATEVCC 4.7 uF, 1.6 mm from pin 24)**, R342 (RT);
- middle row: gate resistors R314 (TG1), R317 (TG2), R315 (BG1), R316 (BG2);
- top row: D303/D304 (bootstrap diodes), C314, R324 (GATEVCC' feed). C328 (2nd 4.7 uF) beside R342, 5.4 mm from pin 24.

Gate path, pin -> gate resistor -> FET gate (straight-line sums):

| Gate | Before | After |
|---|---|---|
| TG1 -> M1 | 15.3 mm | **12.3 mm** |
| BG1 -> M2 | 13.1 mm | 18.8 mm |
| BG2 -> M3 | 19.1 mm | 29.6 mm |
| TG2 -> M4 | 21.2 mm | 29.3 mm |

U301 sits closest to M1/M2, the hard-switched buck pair (normal mode, 36 V -> 14.4 V). M3/M4 only switch in boost
or buck-boost (VIN < ~16 V, low PV power). Route every gate on L3 with its own return beside it.

Other pins:
- Left side (column x 73.9-77.0): C331 (EXTVCC, 3.3 mm), C308 (VIN/PV_POS bypass, 2.6 mm), the CSNOUT filter
  (R323, C325, C326) and the CSNIN filter (R304, C309, C310).
- Right side, three columns: SS, VC comp, IMON_OUT/IN, LDO33, the CSP/CSN filter (R320, R321, C316-C318), SHDN, CA,
  TSENSE and the FBIN/CDACI network. Each 0402 sits on its pin's row, about 1 mm from the pin.
  R309/R307 (PV_POS dividers) are on the far right.
- Below U301: U302 (TCA9801), directly under the LT8491 SDA/SCL pins. The FBOUT divider (R332-R336), CLKDET (C338),
  VINR (R305/R306) and R347 sit under L301.

## Other groups

- **VBUS output** (left edge): R322 (RSENSE2) at (46.4, 23.4), VBUS exit y ≈ 26-29 at x 44. C322/C323 under it,
  C324 (100 uF polymer) under L301 at (62.8, 40.4). C324 is on the VBUS pour, about 17 mm from R322.
- **C343** (PV damping, 10 x 10) at the bottom left (50.5, 38.4). It is fed by an inner-layer PV_POS strip.
  calcs §2a: no hot-loop requirement.
- **EXTVCC disconnect:** Q306 + R325 in the rear strip at (59.6, 10.1), between Q301 and J301.
  Q307, R326, R327 and R328 are on the left, between C315 and C343.
- **FB-divider switch** Q308/Q309 and a 0402 column (R331, R330, the DNP trim R349/R348, D307, R345) are on the right
  strip, x 87.6-94, y 9-21. C304 (PV_POS) sits under them. D308 (DNP trim) is next to Q309.
- **J302** (NTC) is in the bottom-right corner (90.4, 40.6).
- The PV input chain in the rear strip (J301, F301, C301-C303, R303, Q301, D301, D302, R301, R302) is unchanged.

## Over the gap pad (x 2.5-91.5, y 11-57)

- Fully on: all four FETs, L301, R313, R322, R318, D305, D306, U301, CIN, C343, C324.
- Off or partly off: R303 40 %, C321 36 %, Q301 and F301 0 % (rear strip), unchanged.

## Test points (bottom)

Unchanged:
- TP301 PV_POS, TP302 PV-, TP303 VOUT1 and TP315 GND are in the rear strip.
- TP304-TP314 are in two columns at x 87.6/90.6, y 13-26.5, now 10-20 mm from U301.

## Checklist status (LT8705 DS, bullet by bullet)

| Checklist item | Status |
|---|---|
| Dedicated GND plane, no traces, next to the FET layer | Routing rule: L2 solid GND under the whole row and U301 |
| M1-M2-RSENSE-CIN loop compact; M3-M4-COUT loop compact (Fig. 13a) | Inline row as Fig. 13a, return on L2 directly under it |
| Avoid signal traces parallel to SW1/SW2/TG1/TG2 | Routing rule; small-signal parts are on U301's sides, away from L301 |
| Immediate vias to GND for every component, several per power part | Routing rule (heat_plan.md via arrays) |
| No GND/VIN copper under the SW1/SW2 regions | Routing rule: cut L2/L3 under the M2-M1 / M3-M4 node copper and the L301 pads |
| Flood unused areas with copper tied to quiet GND | Routing rule |
| Partition power GND from signal GND | Routing rule: U301 signal GND to the EP, single tie to power GND |
| M2 and M3 close to the controller; short GND/BG/SW | **Partly met:** M2 BG1 18.8 mm, M3 BG2 29.6 mm. The 16 x 17 mm inductor sits between them and the IC |
| Short, wide M2/M3 source -> RSENSE | **Met:** 3.0 / 3.7 mm, same pour (was 31.5 mm for M3) |
| Keep SW1, SW2, BOOST1, BOOST2, TG1, TG2 away from small-signal nodes | Met by grouping; check at routing |
| COUT (-) as close as possible to CIN (-) | Through the L2 plane only: about 40 mm apart in-plane (Fig. 13a has the same geometry) |
| CB1 close to BOOST1/SW1, CB2 close to BOOST2/SW2 | C312 2.0 mm, C313 1.7 mm |
| CIN/COUT close to the FETs | 3.8 / 4.1 mm |
| FBIN/FBOUT dividers to CIN+ / COUT+, off the high-current path | FBOUT top from Q308 (VBUS); FBIN from PV_POS (R309); route as signals |
| CSP/CSN, CSPIN/CSNIN, CSPOUT/CSNOUT routed as pairs, Kelvin at RSENSE, filter cap at the IC | Filters at the IC (C316-C318, C309/C310, C325/C326). **CSP/CSN pair is ~27-31 mm** (R313 -> R320/R321), was ~15 mm: route as a tight pair on L3, away from the SW nodes |
| VC network close to the IC, to signal GND | C336, R341, C335 1.0-1.5 mm from pin 18 |
| INTVCC/GATEVCC bypass close to the IC | C327 1.6 mm (pin 24), C328 5.4 mm |

## Remaining deviations from the references

1. **Inductor on the top side**, not the bottom as on DC2703A. The board is top-side only: the bottom faces the gap pad.
   So L301 sits under the FET row rather than under the FETs. That costs the gate lengths above and the CSP/CSN pair length.
2. **The DC2703A layout files were not seen**, only its top photo. The row order and the M2/RSENSE/M3 grouping follow
   the photo and Fig. 13a. Trace widths, via counts and plane cuts come from the checklist text, not from ADI's Gerbers.
3. The inline loops are longer in-plane (21 mm each) than the old compact buck square (10 x 13 mm). They rely on
   the L2 return directly beneath (Fig. 13a style). Bench-check the SW1 ringing (R318/C314 fitted, R319/C315 DNP) as planned.
