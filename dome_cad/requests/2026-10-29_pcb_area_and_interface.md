# Request from the PCB project: board extension and interface changes (2026-10-29)

From: the Dome A board project (`../dome_a_board`), checkpoint 2 (schematic done, before
placement). Approved by Adi on 2026-10-29. Please fold this into the v41+ layout table
(`scripts/layout_A_v41.py`) and `CLAUDE.md` §8, and re-run the audit.

Sources in the PCB repo:
- `docs/plan.md` §1 Q1 (board frame and wall measurements);
- `docs/feasibility.md` (area numbers);
- `docs/connector_table.md` and `docs/connectors.md` (connector bodies);
- `design/board.yaml` (board data).

All coordinates are in the dish frame of `CLAUDE.md` §4 unless marked KiCad. The PCB
frame is KiCad x = 71 − dish x, KiCad y = −61 − dish y (180° about z, top side toward
the lid).

## 1. Why: the parts don't fit on 54 × 85

The finished schematic needs **4,562 mm² of footprint courtyards on the top side**. That
is after three changes made on the PCB side:
- the Pi link went from a 40-pin IDC to a 12-pin locking JST GH;
- test points became bare pads on the underside;
- the power connectors were merged into two.

The 54 × 85 board has **4,390 mm² usable**, which makes **104 % fill**. A hand-routed
4-layer power board needs about 70 % (80 % at most). So the board needs about
**+1,300 mm² minimum, +2,100 mm² preferred**. The two power converters (MPPT and the
Starlink 15 V converter) can't shrink further.

## 2. Request: extend the PCB into the centre bay (L-shaped board)

| Item | Request |
|---|---|
| Extension | Rectangle **dish x −12 to 17, y −126 to −61** (29 × 65 mm, +1,885 mm²), joined to the existing 54 × 85 board along dish x = 17. In KiCad: x 54 to 83, y 0 to 65 |
| Result | About 6,200 mm² usable, **≈ 73 % fill** |
| Clearances checked against `reports/dome_A_layout_v41.json` (layout table only; real cables not modelled) | No overlap with any zone. 4 mm to `pi_stack` (x −16); 2 mm to `fuse_block` (y −128); `tray` runs under the whole extension (board sits 0.5 mm above it, same as now); 0 mm to `harness_R`/`usb_wifi` only at the shared edge with the existing board |
| Height above the extension | The bay is free from h 29.5 to 57.5 (lid at 61), so **parts up to about 25 mm above the board top** could sit here, not the 14 mm used over the main board. Please confirm the real limit; we'd like to use it for vertical (top-entry) power connectors |
| Mounting | Please add **2 M3 standoffs** in the extension, proposed at dish (−8, −67) and (−8, −120), i.e. KiCad (79, 6) and (79, 59). Move them if that suits the tray better and tell us the final positions |
| Fill the 4 mm gap to the Pi? | Say if the extension can go wider (toward x −16) or must stay narrower for harness routing between the Pi and the board. Every extra mm × 65 mm helps |

Please check what isn't in the layout table:
- the harness route from the Pi side to the PCB side;
- the battery leads coming up through the tray cut beside the fuse block;
- the B-port leads from the rib hole at (0, −144.5) into the fuse block;
- the Witty Pi HAT on top of the Pi stack (its connectors face the bay side?).

## 3. Earlier requests, still open

1. **Corner clash:** the PCB's KiCad (0,0) corner (dish (71, −61)) sits 0.15 mm inside the
   right wall: overlap 0.43 mm³; wall inner face at x 70.85 for y −61. The board now has a
   **3 mm × 45° chamfer** there.
2. **No fitting clearance at the bottom wall:** the board edge is flush with the wall's
   inner face at y −146. Please move the PCB zone and its standoffs **0.5 mm toward +y**
   and allow a 1 mm gap-pad strip along that wall. That edge is the PCB's heat edge
   (converter FETs and inductors).
3. **B-port fuses** in the 3-way block: **10 A per port** (the magnetic connector is
   2 pins × 5 A).
4. **`CLAUDE.md` §8 is out of date** against the PCB spec (Rev B.1). Corrections:
   - The **Witty Pi 5 HAT+ stays** on the Pi. The board does **not** replace it, and
     there's no USB-C Pi buck and no DS3231/coin cell on the board.
   - Starlink is fed from a **regulated 15 V / 5 A converter** (LM5176), not a 12 V
     high-side switch.
   - The charger output ceiling is **8.3 A**.
   - Night draw of the board is about 0.35 mA.
   - The vandal switch's **contacts go to the Witty Pi**; its **LED ring** goes to the
     board (J502).

## 4. Connectors on the board (bodies for the interference model)

All are right-angle, at the board edge, unless the extension's height allows top-entry.
Exact positions come at PCB checkpoint 3, with a STEP of the populated board.

| Ref | Function | Part | Footprint courtyard (W × D mm) | Cable goes to |
|---|---|---|---|---|
| J101 | A pack + B-bus in | Molex Mini-Fit Jr 39-30-1082, 2 × 4, 4.2 mm | ≈ 10.6 × 30.6 | A battery leads + fuse-block lead |
| J401 | Starlink 15 V out + Witty Pi VIN | Molex Micro-Fit 3.0 43045-0609, 2 × 3 | ≈ 15 × 18 | Starlink DC cable (M12 collar gland), Witty Pi KF350 terminal |
| J301 | PV in | JST VH S2P-VH, 2-pin | ≈ 8.9 × 16.4 | PV gland, bottom wall x +85 |
| J501 | Pi link | JST GH SM12B-GHS-TB, 12-pin | ≈ 18 × 6.5 | Witty Pi stacking header (12 wires into a 2 × 20 crimp housing) |
| J302 | Battery NTC | JST GH 2-pin | ≈ 7 × 6.4 | A pack |
| J502 | Switch LED ring | JST PA 2-pin | ≈ 6 × 11.7 | Vandal switch, bottom wall x −85 |
| J504 | Qwiic sensor breakout | JST SH 4-pin | ≈ 7.8 × 6.6 | Sensor breakout at the vent (left wall, y −100) |

Each right-angle connector needs about **15–20 mm of plug and cable room** in front of it.
The mated heights to verify are Mini-Fit Jr (est. 12.5–13 mm) and VH (est. 11 mm).

## 5. What we need back

- **Approved extension outline** (or your counter-proposal) and the **standoff
  positions**.
- **Height limit above the extension.**
- Confirmation of the 0.5 mm shift and the chamfer.
- Which board edges have **plug room** for the connectors above.

The PCB project waits on this before placement (its checkpoint 3).
