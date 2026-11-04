# Dome A board: fit check in the P1 enclosure (second pass)

Date: 2026-11-03.
- **Board:** placed, unrouted, commit 3f86d15 (branch `audit/pcb-field-sync`). Footprints are identical to main's a6f2ac4 and to fb0cbd7.
- **CAD:** `../dome_cad` P1 rev 6 (STEP files from 18:48, layout from 18:48 on 3 Nov).

**Verdict: the board fits A. Every part, every mated plug and every lead clears the shell, the battery, the plate, the fuses, the Pi and the harness zones. Nothing touches.**

Four items are not board changes but must be done (section 4).

## 1. What was checked, and how

This pass did not rely on the CAD's own audit. The CAD audit only tests overlap volume (0 mm³). Two parts touching would pass that test. It also never placed the board against the four harness zones added in rev 5, and it never modelled the mated plugs. This pass measures real minimum distances.

| Check | Method | Script / evidence |
|---|---|---|
| Board outline, holes, thickness | Read from the KiCad board with pcbnew | in this file, section 2 |
| Router's working copy | Every footprint position compared with HEAD: 0 moved | |
| Populated board (554 solids: every part model, or a datasheet-height box where there is no model) | Placed in the P1 dish frame (180° about the dish normal, board bottom 9.0 mm above A's underside), then the minimum distance to every A part and every layout zone | `evidence/fit/fit_env.py`, `fit_env.log` |
| Mated plugs + 5 mm of straight wire | Boxes built from JST drawings (VH, GH, SH, PA) and Molex / LCSC data (Mini-Fit Jr, Micro-Fit 3.0), rounded up. Checked against each plug's CAD room and all A parts | `evidence/fit/fit_plugs.py`, `plugs.json` |
| Cable path from the front plugs to the side channels | Box x 38.5-51 each side, y -61.5 to -55 | `fit_plugs.py` |
| Leads under the board | Every plated through-hole position vs the gap pad and the spacers | section 2 |
| Screw heads | Part courtyards near each mounting hole | section 2 |

## 2. Results

### Board

| Item | Board | CAD | Result |
|---|---|---|---|
| Outline | 94 x 66, plus a 20 x 5 tab at x 10-30 | same | match |
| Thickness | 1.6 | 1.6 | match |
| Mounting holes | (5,5) (89,5) (5,61) (89,61) | plate tapped holes at the same points | match |
| Nearest part to a hole centre | 4.06 mm (C302) | M3 nylon head about 2.8 mm radius, 7 mm washer 3.5 mm | clear |
| Leads over the gap pad (y 12-56, x 2.5-91.5) | none. Nearest: J101 pin row at y 10.0 (2.0 mm off the pad edge), J502 pins at y 57.7 (1.7 mm off) | pad held 1 mm off the lead rows | clear |
| Spacers vs gap pad | about 2 mm apart | | clear |

### Populated board vs P1 (minimum distance)

| Neighbour | Distance | Note |
|---|---|---|
| A's battery (brick) | **4.1 mm** | tallest part J101 at 13.0 mm, under the brick's rear edge |
| Aluminium plate | **1.2 mm** | through-hole leads (J101, J301, J502) above bare metal. See 4.1 |
| B-bus fuse block (assumed 29 x 16 x 18) | 1.8 mm | J101 header body |
| Harness channels L / R | 4.0 / 4.0 mm | board edge |
| Harness risers L / R | 4.3 / 8.1 mm | |
| Cover | 6.0 mm | |
| Sensor breakout zone | 7.2 mm | |
| A's shell | 16.6 mm | |
| Kickstand brackets | 16.8 mm | |
| Cover screws | 18.6 mm or more | |
| Pi stack / Pi plug room | 18.4 / 18.8 mm | |
| Inline 15 A fuse | 21.1 mm | |
| Adapter, well cover | 62.4, 56.4 mm | |

A first run showed 0.00 mm to the shell. That came from six tiny chip-part models (0402 size, including C429) whose broken geometry confuses the distance routine. A full scan (`evidence/fit/shell_touch.py`) found exactly these six, all sitting on the board top at u 10.6-11.2. A solid box at each spot measures 40.2 to 54.5 mm to the shell. The true minimum over the whole board, from the full-board run, is 16.6 mm.

### Mated plugs (plug + 5 mm of straight wire)

| Plug | Inside its CAD room? | Nearest thing | Source of the dimensions |
|---|---|---|---|
| J101 battery / B-bus | yes | B-bus fuse block 1.3 mm, inline fuse 4.1 mm | Molex drawing could not be downloaded. Header from KiCad's Molex footprint; plug length estimated on the long side |
| J301 PV | yes | sensor breakout 2.9 mm | JST VH drawing |
| J401 Starlink + Witty Pi | yes | plate 4.6 mm, brick 6.2 mm | Micro-Fit data, LCSC 3D model (8.77 mm tall) |
| J501 Pi link | yes | plate 4.6 mm | JST GH drawing |
| J504 Qwiic | yes | plate 4.6 mm | JST SH drawing |
| J502 switch LED | yes | plate 4.6 mm | JST PA drawing |
| J302 NTC (vertical) | n/a | brick 9.8 mm above the mated plug | JST GH drawing: mated height **7.3 mm**, not the 12.0 mm assumed before. More room than the CAD shows |

The cable path from the front plugs to the side channels is open on both sides, lying on the plate's edge. Nothing in A's shell is there.

### J401 footprint (raised during this pass)

The board orders Molex 43045-0609 (tin). The footprint is KiCad's 43045-0610 (gold). LCSC's own footprint for C587578 is the same land pattern:
- the same 6 pads plus 2 tabs;
- the same 4.63 mm row pitch and 5.47 mm row-to-tab distance;
- pin 1 on the tab side in both;
- no drilled hole, so no locating peg.

The suffix is plating only. **No change needed.**

## 3. What changed in this pass

| Change | Before | After | Why |
|---|---|---|---|
| `kicad/dome_a.kicad_pcb` rebuilt with `make pcb` from committed sources | 6 schematic-parity errors: R102, R103, R306, U502 part numbers; C329 value and part number | 0 parity, 0 DRC errors, 0 parts moved | My first-pass part fixes changed the schematic but not the board file. The routing house's acceptance step runs `drc --schematic-parity`, and it would have failed |

This was committed on the branch `audit/pcb-field-sync` (3f86d15), **not main**. Main's working tree holds the local router session's uncommitted files (zones, `design/routing/`, script changes). Merging needs a decision on that work (OPEN_QUESTIONS Q14).

## 4. Must do (not board changes)

1. **Insulate the plate under the lead rows.**
   - J101's battery pins (A+, B-bus+, GND) end 1.2 mm above the bare aluminium plate. The plate is floating, so one lead touching it does nothing, but two touching it is a battery short.
   - Put one layer of Kapton tape on the plate over board y -3 to 12 (rear strip) and y 56 to 66 (front strip), or use an anodised plate.
   - Keep nylon spacers and screws.
2. **Re-pack the routing hand-off** after Q14 is settled.
   - The package in `release/Dome_A_routing_handoff_2026-11-03/` is stale. It still has the old BOM lines (R102/R103 1 Ω, U502 out of stock, R306, C329 4.7 µF) and three old schematic sheets.
   - `scripts/pack_handoff.py` copies `kicad/` from the working tree. Run it only from a clean tree, so the router's local zones don't go out by accident.
3. **Lay out the sensor breakout.**
   - It has a schematic but no board: `kicad_dome_sensor/` has no `.kicad_pcb`, and its 20 x 25 size is marked "placeholder".
   - Either place it (2 layers, 6 parts, outline and 2 x M2 holes agreed with the CAD's zone at dish x -48 to -28, y -163 to -140), or buy off-the-shelf Qwiic boards for TEDx (OPEN_QUESTIONS Q15).
4. **Physical mock-up of the J101 harness** before the cover is closed for the first time.
   - The CAD reserves rooms but does not model the wires.
   - Behind J101 there is about 8 mm before the inline fuse zone. That is enough for a 90° bend in 18 AWG only at about 3 times the wire diameter.
   - The B-bus fuse block size is still assumed. Buy it, measure it, and keep it at least 1.3 mm from the J101 plug.
   - Leave 150-200 mm leads as the CAD build plan says, so the board can be plugged in with the cover held beside A.

## 5. Advisory

- **Gap pad squeeze.** The 3.5 mm pad is held at 3.0 mm by four corner screws. A firm pad will bow the board's middle upward, by an estimated 0.3-0.5 mm (rough plate-bending estimate, not measured). That is within the 4.1 mm battery margin, but it strains the solder joints. Use a soft pad (Shore 00 about 30 or lower) and don't over-tighten the nylon screws.
- **Stale comments in `design/board.yaml`.** Its frame (dish y + 142), brass standoffs, 1.5 mm pad and the v52 height profile describe older enclosure versions. They don't affect the board. P1 needs only "14 mm everywhere", and the tallest part is 13.0 mm. Update them after TEDx (Q13).
- **Uncertain numbers.** J101's exact header height and its mated plug length come from KiCad's Molex footprint and estimates, not the Molex drawing (the Molex site refused downloads). Even at 15.5 mm the header would clear the battery by 1.6 mm. Check the drawing `039301080_sd.pdf` by hand before ordering harness parts.

## 6. Re-check against CAD rev 7 (3 Nov, evening)

Rev 7 replaces the kickstand with a hinged plate and links on side rails, using six of the existing cover screw holes. A's shell STEP was rebuilt (20:37). The board, plate, brick, cover screws and fuse-block layout numbers are unchanged. Both checks were re-run against the new files (`evidence/fit/*_rev7.log`):

| Neighbour | Before | Rev 7 |
|---|---|---|
| A's shell (true minimum, broken chip models skipped; `shell_min_valid.py`) | 16.6 mm | **16.6 mm** |
| New stand rails / links / plate | n/a | 17.0 / 22.5 / 41.7 mm |
| Brick, plate, fuse block, channels, risers, cover, cover screws | as section 2 | unchanged |
| New CAD zones "harness link L/R" (cable space added from this check) | n/a | touch the board's front edge by design (air zone); J401 plug 3.5 mm, J502 plug 1.0 mm from them |
| All six mated plugs inside their rooms | yes | yes |

The CAD session also adopted from this check:
- Kapton on the plate under board y -3 to 12 and y 56 to 66 (BOM and assembly steps);
- the 7.3 mm J302 mated height;
- the B-bus fuse block stays marked "assumed, measure the real part", with the 1.3 mm J101 margin noted.

**The board still fits. No board change.**

## 7. Re-check against CAD rev 8 (3 Nov, night)

Rev 8 replaces the rev 7 stand with a back panel on two friction hinges. The hinges sit on a hinge bar held by the four front cover screws. The shell, cover and plate STEP files are the same files checked for rev 7 (20:37 / 17:04 / 17:05). Every layout number near the board is unchanged.

The new parts, measured against a box around the whole populated board (`evidence/fit/stand_rev8.log`; real gaps are larger):

| Part | Where | Distance to the board |
|---|---|---|
| Hinge bar | outside the cover (u -6.5 to 0) | 10.4 mm or more |
| Back panel | outside the cover | 20.8 mm or more |
| Front cover screws holding the bar | same holes as before | 18.6 mm or more |

**The board still fits. No board change.**

## 8. Re-check against CAD rev 9 (3 Nov, late)

Rev 9 raises the five rear-face ports (vent, PV gland, RP-SMA, switch, USB-C) to 33 mm above the underside, and rebuilds A's shell (22:03). All checks were re-run (`evidence/fit/*_rev9.log`):
- A's shell is still 16.6 mm from the board at its closest.
- All other distances are unchanged from section 2.
- All six mated plugs are inside their rooms.

**The board still fits. No board change.**

Two notes for the harness, not the board:
- The PV lead from J301 now climbs from the plug room (up to 26 mm) to the gland at 33 mm, passing over the inline fuse. That is fine with 150-200 mm leads.
- The sensor breakout zone (3.5-12 mm up) now sits about 20 mm below the vent it is meant to sample. Mount the TEDx sensor board near the vent's height if possible.
