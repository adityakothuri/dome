# Thickness stack-up (prompt 2.5)

All depths in mm behind the recess floor. Status: datasheet or assumed sizes, nothing measured.

## What sets A's thickness in F4

| Column | Under it | Stack | Top |
|---|---|---|---|
| Battery (recess) | adapter level 3.0 | 2.4 floor + 1.0 + 28.0 + 1.0 + 2.4 lid | **37.8** |
| Pi + NVMe Base Duo (free air) | 0 | 2.4 + 31.2 + 0.5 + 2.4 | 36.5 |
| Board at the battery-side edge (dish 11.5 proud) | 12.5 | 2.4 + 3.0 + 1.6 + 12.0 + 2.4 | 33.9 |
| Board plug zone (dish 15.9 proud) | 16.9 | 2.4 + 16.6 + 2.4 | 37.4 |

A's own box (lid to its lowest floor) is 37.8 - 3.0 = 34.8 over the recess and 36.5 in the hanging row.

## Levers, in the prompt's order

| # | Lever | Saves | Note |
|---|---|---|---|
| 1 | No active cooler; thermal pad from the SoC to an aluminium plate in the lid | 0 mm in F4 | The USB / RJ45 stack (16 mm above the board) is taller than any cooler, so the cooler never set the height. Still needed for heat: a sealed box has no airflow. The plate needs a pedestal about 13 mm down to the SoC |
| 2 | Low-profile standoffs: single NVMe Base (7 mm) instead of the Duo (12 mm) | 0 mm in F4 (Pi column 36.5 -> 31.5, battery still 37.8) | Would matter only with a thinner battery |
| 3 | Right-angle plugs | already assumed everywhere (board headers, Pi RJ45 and USB) | Straight plugs would add 15 to 20 mm at the Pi |
| 4 | Floor and lid at 2.4, ribbed | already assumed | 3.0 walls would add 1.2 |
| 5 | SSD off the stack on a PCIe FFC | 0 mm in F4; needed only to cut the hang (F5: hang 28, but T 41 and A 288 wide) | Not recommended |

Other things that could cut the 37.8:
- Battery clearance 1.0 per side is the prompt's rule; nothing to take.
- Leaving the adapter plate out from under the battery (plate only from y -58 up): the battery floor drops from 5.4 to 2.4 + 0.4 gap, top 35.2. Then the Pi column (36.5) and the board plug zone (37.4, movable) set T. **Possible 36.5** if the board's plug zone moves off the highest part of the flank. To check in Phase 3 against the latch geometry.

True minimum with the parts as owned: about 36.5 (Pi stack 31.2 + 0.5 + 4.8 of shell). With the single NVMe Base and the adapter trimmed: about 35.2 (battery).
