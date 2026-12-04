# Bonding scheme for the Dome A box: a floating (unearthed) station (proposal for the owner, D-062)

4 Dec 2026. Owner's ruling: **there is no earth (no ground rod) at the site.** This page says what is joined to what so that the board is safe without
one. It is a proposal: nothing is ordered, and the enclosure is not this session's to change. Calculation behind it: `state/calcs/pv_common_mode.md`.

## The principle
With no earth, a lightning-induced surge hurts the board only when two cables that leave the box are pushed to different voltages and the current
crosses the board between them. So: **one reference (board GND), every cable kept together, nothing joined to anything outside the box.**

## What is joined where
| Conductor | Joined to | Notes |
|---|---|---|
| Board GND | the battery minus of every pack, the Starlink cable minus (J1201.1), the AudioMoth GND, the dock contacts' minus, the button common | as the netlist already has it; the only reference in the box |
| PV- (J201.1) | board GND **only through Q201 and D205** | never wired to GND, the box or a pack minus (pv_input.md 3). TP202 is PV-, not GND |
| PV+ (J201.3) | the board through the bulkhead isolator and F201 | D201 / D204 to PV-, D206 to GND |
| Metal parts of the box (hinges, screws, any metal plate) | **nothing**, or all of them to board GND at one point (one mounting post) | do not leave a big metal part floating next to the PV copper with a different potential: either all plastic, or one bond |
| Dish (Starlink Mini) mount / mast | **nothing** (not earthed, not bonded to a tree-mounted metal pole that touches the ground) | if the mast is metal and reaches the ground, it becomes an earth: ask before doing it, the scheme changes |
| AudioMoth | its lead only (80 mm) | plastic housing; nothing else |
| PV cable | its two cores only | **two-core cable (buy list), run in the same bundle as the Starlink cable as far as both go the same way**, so a surge couples into both equally and little crosses the board |
| Surge arrester (Bourns 1440-PV-48-D, D-055) | **optional, not required** | its PE terminal has nothing to go to; line to line it sits at about 1.2 kV and never protects the charger (`calcs/pv_common_mode.md` 5) |
| PV isolator (D-066) | in series with both PV cores at the bulkhead | DC-rated 2-pole, `state/PV_ISOLATOR.md` |

## What the board does on its own (D-062)
- D205 across Q201 (PV- to GND), D206 PV+ to GND, D201 + D204 PV+ to PV-: every pair of PV conductor and board GND has a 5 kW clamp at 60 to 87 V.
- VAC to PGND stays under the charger's 85 V up to about 52 A of 10/1000 us current at night (about 140 A by day); a surge driving the PV pair BELOW board
  GND puts VAC at about -1 V, under its -0.3 V limit: residual risk (PLAN exception 19).

## If an earth is ever added (not the plan)
Ask before connecting anything: the floating design assumes no earth. An earth would need the arrester's PE and the box joined at one point at the PV
entry, and a decision on board GND (the GDT and hard-bond options were analysed and withdrawn, `calcs/pv_common_mode.md` 4).

## What the owner must make sure of (critic 2026-12-04_D062_D067 M7)
The floating scheme assumes nothing outside the box ties board GND to earth. On file there is NO statement of whether the Starlink Mini's DC minus is
bonded to its housing or mount, nor the dish cable's length, nor a surge rating for J1201's GND contact or the dish's input. So, before deployment:
1. **Dish:** mount it on a non-conducting bracket or a pole that does not reach the ground, and do not earth the mast. Check with a meter on the real dish:
   resistance from the dish's DC minus (its cable plug) to the metal of its mount and housing. Open circuit = floating (good). A short means the dish
   is a path to whatever the mount touches: then the mount must be insulated from the tree and the ground.
2. **AudioMoth:** plastic housing on its 80 mm lead; no metal mount to the tree.
3. **Cables:** PV, Starlink and AudioMoth run bundled on one route as far as they share it; no cable touches the ground.
4. **Box:** no metal part of the box bonded to a tree, a guy wire or the ground.
5. **What carries a common-mode surge on the board** (`calcs/pv_common_mode.md` 1, `pv_negative_cm.md`): it enters on the PV pair through D205 / D206 /
   D207 / Q201, crosses the board's GND plane and leaves on the Starlink cable's minus (J1201 pin 1) or the AudioMoth lead. Neither J1201's GND contact
   nor the dish's input has a surge rating on file: keeping the dish floating is what keeps that current small.
