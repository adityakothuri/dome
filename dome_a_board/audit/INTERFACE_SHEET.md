# Dome A board: interface sheet (PCB to P1 enclosure)

Date: 2026-11-03.
- **Board:** commit 6a49f97. Footprints and placement are unchanged since fb0cbd7, which is the version the P1 CAD was checked against.
- **CAD source:** `../dome_cad` P1 rev 4/5 (`scripts/layout_p1.py`, `reports/audit_p1.md`), confirmed by the CAD session on 3 Nov.

Coordinates are board mm. The origin is the board's rear-left corner (KiCad top view). x runs along the 94 mm edge; y = 0 is the rear edge (cell strip and fuse block side) and y = 66 is the front edge.
- P1 frame: dish x = 47 - x, dish y = y - 127.5.
- `design/board.yaml` still says dish y = y - 142 (the v53 position). The CAD session confirmed that is documentation only: the board is unchanged; only its position inside A moved.

## 1. Board

| Item | Value | Matches CAD? |
|---|---|---|
| Outline | 94 x 66 mm rectangle, no chamfer, plus a 20 x 5 mm tab at x 10-30, y -5 to 0 (carries J101) | Yes |
| Thickness | 1.6 mm, 4 layers, 2 oz outer copper | Yes (CAD uses 1.6) |
| Mounting holes | 4 x 3.2 mm plated, 6.4 mm pad, at (5, 5), (89, 5), (5, 61), (89, 61). **Plated and tied to GND** | Yes. P1 uses M3 x 3 **nylon** spacers and M3 x 8 nylon screws into a bare aluminium plate. Keep nylon so board GND stays off the plate |
| Clearance around each hole | 4 mm radius kept clear of through-hole leads | Yes |
| Parts on the bottom | None. Test points are bare copper pads only | Yes |
| Through-hole leads below the board | Only in the rear strip (y < 11) and front strip (y > 56). They stick out 1.8 mm max; CAD measured the tails 1.2 mm above the plate | Yes. P1 has a flat plate with 3.0 mm of air everywhere off the gap pad (no pockets needed) |
| Height above the board | 14 mm max everywhere, 15.5 mm in the rear strip (y < 14) | Yes. A's brick sits 3.1 mm above the 14 mm envelope and 1.6 mm above the 15.5 mm strip |
| Tallest parts | J101 13.0 mm (rear strip). In the 14 mm zone: C418 11.9 mm (**DNP**, footprint only), then L301 / C343 at 10.0 mm. J302 mated plug 12.0 mm | Yes (`scripts/check_3d.py`: 0 violations) |
| Gap pad (heat path) | Board marking x 2.5-91.5, y 11-57. P1 pad is x 2.5-91.5, y 12-56, 3.5 mm thick squeezed to 3.0 mm, onto a 3 mm aluminium plate (100 x 72) | CAD pad sits inside the board marking: OK. Thickness is double the 1.5 mm in `docs/heat_plan.md`; re-estimated in POWER_BUDGET.md §5: still fine |

## 2. Connectors

Height is above the board top; "mated" includes the plug. "Faces" is the side the plug enters from.

| Ref | Function | Part number (board / mating) | Position (footprint origin) | Height / mated | Faces | Plug room | Notes |
|---|---|---|---|---|---|---|---|
| J101 | A pack + B-bus in | Molex Mini-Fit Jr 39-30-1080 RA 2x4 / 39-01-2080 + 18 AWG crimps | (13.4, 4.5), on the tab | 13.0 / 27 mm long | rear (-y) | 25 mm past the tab edge | B-bus +: pins 1,5; GND 2,6,3,7; A +: pins 4,8 |
| J301 | PV in | JST VH S2P-VH RA / VHR-2N | (69.8, 8.0) | 9.5 | rear (-y) | 30 mm | Pin 1 PV+, pin 2 PV-. MC4 pigtail through the M12 gland on the rear face (dish x -14) |
| J302 | Battery NTC | JST GH BM02B-GHS-TBT vertical / GHR-02V-S | (90.4, 40.6) | 4.2 / 12.0 | top | 5.1 mm to the brick for the cable to turn | 10k B3380 NTC taped to A's brick. **Required for charging** |
| J401 | Starlink 15 V + Witty Pi out | Molex Micro-Fit 3.0 43045-0609 RA 2x3 / 43025-0600 | (18.5, 53.1); body y 48.8-65.9 | 8.8 / 10.5 | front (+y) | 20 mm | Starlink +: pins 1,4; GND 2,5. Witty Pi +: pin 3, GND 6 |
| J501 | Pi link | JST GH SM12B-GHS-TB RA / GHR-12V-S | (64.8, 62.7) | 4.2 | front (+y) | 20 mm | Custom harness to the Pi header, about 150-200 mm long (CAD rev 5 harness channel) |
| J504 | Qwiic sensor | JST SH SM04B-SRSS-TB RA / SHR-04V-S | (49.8, 62.7) | 3.0 | front (+y) | 20 mm | To the sensor breakout at the vent |
| J502 | Switch LED ring | JST PA S02B-PASK-2 side entry / PAP-02V-S | (81.5, 57.7) | 6.5 | front (+y) | 20 mm | To the 12 mm IP67 switch on A's rear face (dish x 14) |
| J503 | SWD (programming) | Tag-Connect TC2030-NL footprint (no part fitted) | (58.6, 50.4) | 0 | top | probe on the bench only | Board must be out of the enclosure to program |

## 3. Harnesses to build (not on the board)

| Harness | From | To | Wire | Length (estimate) | Notes |
|---|---|---|---|---|---|
| Battery / B-bus | J101 | A pack (through the 15 A inline ATO fuse); B-bus through the 2 x 10 A blade block to the two Powerpole PP15/45 sockets | 18 AWG | about 100 mm | Red meets red on every Powerpole pair; there is no mechanical key against a miswired pack, so the board's reverse-polarity FETs are the backstop |
| PV | J301 | MC4 pigtail through the M12 gland | 16-18 AWG | about 150 mm | Add the external surge arrester for the field (spec) |
| Starlink DC | J401 pins 1,4 / 2,5 | Starlink Mini DC input, through the well-cover M12 gland | 18 AWG | about 250 mm (UNVERIFIED) | **Measure the Mini's barrel: Starlink's drawing says 5.5 x 2.5 mm, SPARROW and sellers say 5.5 x 2.1 mm.** Centre positive |
| Witty Pi VIN | J401 pin 3 / 6 | Witty Pi 5 KF350-2P screw terminal | 20 AWG | 150-200 mm | **Fit a P6KE16A axial TVS (stripe to +) in the screw terminal together with the wires** (audit Q3, C9). Sleeve its leads |
| Pi link | J501 | Pi header via the Witty Pi stacking header: 2x20 2.54 mm crimp housing, 12 positions used | 28 AWG GH crimps | 150-200 mm | Pi pins 2/4 (5 V) and 27/28 (ID EEPROM) must stay empty. Map in `docs/pin_map.md` |
| Sensor | J504 | For TEDx: off-the-shelf Qwiic BME688 board, then a Qwiic SHTC3 board, daisy-chained (Q15). Later: our breakout J601 | Qwiic cable | to the vent | Standard Qwiic cable (JST SH 4-pin). Addresses 0x77 / 0x70 as designed. Check the bought boards' pull-ups (the Pi already has 1.8k) and cut extras if needed |
| LED ring | J502 | Vandal switch LED pins | 24 AWG | to the rear face | Switch contacts go to the Witty Pi's SWITCH/GND pads, not to this board |
| NTC | J302 | 10k B3380 NTC on A's brick | 28 AWG GH | about 100 mm | |

## 4. Keep-outs

- 4 mm radius around each mounting hole: no through-hole leads.
- No parts on the bottom. No leads below the board except in the rear (y < 11) and front (y > 56) strips.
- Plug rooms: 25-30 mm behind the rear edge for J101 and J301, and 20 mm in front of the front edge for J401, J501, J504 and J502.
- Sides x = 0 and x = 94: 3 mm.
- The BME688/SHTC3 are on the separate breakout at the vent, far from the converters. Do not conformal-coat their openings.

## 5. Things that must line up with the housing

None on the board. There are no LEDs, buttons or ports that need a hole. The only indicator is the switch's LED ring on A's rear face, wired through J502.

## 6. Mismatches with the CAD, and their status

| # | Mismatch | Effect | Status |
|---|---|---|---|
| 1 | `board.yaml` dish frame +142 (v53) vs P1 +127.5 | None: the board is unchanged, only its position in A | Documentation only (CAD session, 3 Nov) |
| 2 | `board.yaml` / `heat_plan.md` describe the v53 machined insert, 1.5 mm pad, pockets and 4 mm brass standoffs; P1 uses a flat plate, 3.0 mm compressed pad and 3 mm nylon spacers | Higher part temperatures, still within ratings | Re-estimated in POWER_BUDGET.md §5. Update board.yaml comments after TEDx |
| 3 | P1 gap pad y 12-56 vs board marking y 11-57 | None: the CAD pad is smaller | OK |
| 4 | Brief says "IP67 magnetic spring-pin connector" to the B packs; P1 uses Anderson Powerpole | None for the board | CAD decision |
| 5 | Starlink barrel 2.5 vs 2.1 mm | Cable only | Measure (OPEN_QUESTIONS Q8) |
| 6 | CAD checked against envelope `fb0cbd7`; commit 9b9f5d8 rewrote `out/dome_a_envelope.step` | No footprint moved since, so the geometry should match | CAD session is re-checking |
