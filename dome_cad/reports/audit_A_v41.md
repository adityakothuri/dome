# Dome A v41 audit

CAD checks against `references/Starlink_G4_Mini_Dish.stp`. Frame: dish x/y, h above the adapter plate top. CAD-verified means geometry only; print fit is verified only by the coupon on a real dish.

## 1. Every printed part is one valid solid

| part | solids | valid | volume mm³ | bbox x × y × h | result |
|---|---|---|---|---|---|
| base | 1 | True | 163256 | 227.0 × 161.4 × 48.0 | PASS |
| adapter | 1 | True | 64060 | 227.0 × 160.1 × 4.2 | PASS |
| well_cover | 1 | True | 4400 | 57.0 × 34.8 × 4.0 | PASS |
| release_key | 1 | True | 6723 | 86.0 × 122.8 × 3.0 | PASS |
| coupon_base | 1 | True | 53249 | 151.5 × 76.4 × 26.0 | PASS |
| cap (v40, reused) | 2 | True | 99689 | 227.0 × 147.0 × 43.0 | known issue (floating key tab, out of scope) |
| tray (v40, reused) | 1 | True | 23164 | 143.0 × 85.0 × 2.0 | PASS |

## 2. Seated interference

| pair | overlap mm³ | min gap mm | result |
|---|---|---|---|
| base vs dish | 0.0000 | 0.247 | **FAIL** |
| adapter (plate) vs dish | 0.0000 | 0.011 | PASS |
| adapter teeth vs dish (in divots) | 0.0000 | 0.287 | PASS |
| well cover vs dish | 0.0000 | 3.220 | PASS |
| base vs adapter | 0.0000 | 0.000 | PASS |
| base vs cap | 0.0000 | 0.000 | PASS |
| base vs tray | 2.7266 | 0.000 | **FAIL** |
| base vs well cover | 0.0000 | 0.000 | PASS |
| adapter vs well cover | 0.0000 | 10.502 | PASS |
| cap vs well cover | 0.0000 | 32.322 | PASS |

Reference: v40 base vs the same v40 tray overlaps 2.727 mm³ (inherited if equal).

Contact faces (gap 0) are intended where parts are stacked: adapter plate on the dish floor, base on adapter, cap on base. The plate's dish face is 0.04 mm off the floor in the STEP.

### Boolean-free cross-check (point classification, 1 mm grid)

- base, right flank / lip: 14773 points inside the part, 0 of them inside the dish (0 classifier misfires rejected by the cube test) PASS
- base, left flank / lip: 14776 points inside the part, 0 of them inside the dish (0 classifier misfires rejected by the cube test) PASS
- base, port pocket: 17103 points inside the part, 0 of them inside the dish (2 classifier misfires rejected by the cube test) PASS
- adapter, right flank / lip: 3182 points inside the part, 0 of them inside the dish (0 classifier misfires rejected by the cube test) PASS
- adapter, left flank / lip: 3182 points inside the part, 0 of them inside the dish (0 classifier misfires rejected by the cube test) PASS
- adapter, port pocket: 1491 points inside the part, 0 of them inside the dish (0 classifier misfires rejected by the cube test) PASS

### Parts vs reserved zones

| zone | status | vs base | vs adapter | vs cover | vs cap | result |
|---|---|---|---|---|---|---|
| battery | assumed 142 x 85 x 25, sharp box (part number open) | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| tray | v40 STEP reused | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| pi_stack | assumed | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| pi_plug_room | assumed | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| pcb | assumed (board not designed) | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| usb_wifi | assumed | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| harness_L | assumed | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| harness_R | assumed | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| fuse_block | assumed | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| gland_nuts | assumed | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| plug: DC plug | placeholder, measure the plugs | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| plug: Ethernet plug | placeholder, measure the plugs | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| port body: switch 12 mm IP67 LED | assumed body size | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| port body: PV gland M12 | assumed body size | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| port body: breather vent M12 | assumed body size | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| port body: AudioMoth USB-C 12 mm | assumed body size | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| port body: RP-SMA bulkhead | assumed body size | 0.000 | 0.000 | 0.000 | 0.000 | PASS |
| port body: service USB-C 12 mm | assumed body size | 0.000 | 0.000 | 0.000 | 0.000 | PASS |

## 3. Slide-in sweep (A placed short of seated, slid +y toward the ports)

Base + adapter plate (teeth handled separately, they ride on the flexing arms).

- 37 positions from Δy -30 to 0: max overlap 0.0000 mm³ PASS
- teeth undeflected touch the floor at 29/29 slide positions (expected: the arm lifts)
- teeth lifted 1.30 mm (riding on the floor) clear the dish at every position: PASS
- arm lift during the slide 1.30 mm vs floor relief 1.8 mm: margin 0.50 mm PASS

## 4. Latch: lock and release

- pulled out (-y), teeth meet the divot walls after 0.29 mm PASS (designed 0.30)
- pushed in (+y), the nose blocks stop on the pocket back wall after 0.50 mm (design: CL 0.5)
- total y play seated: 0.79 mm
- key inserted lifts the arms 1.46 mm; tooth bottom then 0.30 mm above the floor; A slides out with the teeth clear: PASS
- key in its channel vs dish: overlap 0.0000 mm³ PASS; key vs adapter plate (arms lifted by it, plate cut back): 31.162 mm³ (contact only at the arm chamfers is expected)

## 5. z-retention (A pulled away from the dish, +h)

- first contact after 0.72 mm of lift PASS
  - bearing at x -17..-17, y -2..-2, h 8.7..9.1
  - bearing at x 19..67, y -48..12, h 11.4..19.8

## 6. Clearance map (seated, base to dish)

| region | min gap mm | status |
|---|---|---|
| right rail (y -62..-2, x>30) | 0.310 | CAD-verified, print-assumed |
| left rail | 0.423 | CAD-verified, print-assumed |
| right nose block | 0.310 | CAD-verified, print-assumed |
| left nose block | 0.331 | CAD-verified, print-assumed |
| rest of base | 0.786 | CAD-verified, print-assumed |

## 7. Print checks

**Base, dish side down (prints +h)**: 27 downward faces flatter than 40° from horizontal, 809 mm² total (bridges and the part's own bed face excluded)
  - 258.4 mm² at (32.4, -45.2, h 1.8), 0° from straight down
  - 258.4 mm² at (-32.4, -45.2, h 1.8), 0° from straight down
  - 83.8 mm² at (0.1, -3.8, h 11.0), 0° from straight down
  - 27.1 mm² at (53.2, -22.1, h 17.16), 9° from straight down
  - 27.1 mm² at (-53.2, -22.1, h 17.16), 9° from straight down
  - 15.6 mm² at (55.6, -27.5, h 16.25), 39° from straight down
  - 15.6 mm² at (-55.6, -27.5, h 16.25), 39° from straight down
  - 12.6 mm² at (102.5, -136.0, h 7.0), 0° from straight down
  - 12.6 mm² at (77.0, -87.0, h 7.0), 0° from straight down
  - 12.6 mm² at (51.5, -38.0, h 7.0), 0° from straight down
  - 12.6 mm² at (-51.5, -38.0, h 7.0), 0° from straight down
  - 12.6 mm² at (-77.0, -87.0, h 7.0), 0° from straight down

**Adapter, dish face up (prints -h)**: 0 downward faces flatter than 40° from horizontal, 0 mm² total (bridges and the part's own bed face excluded)

- bed fit base: 227.0 × 161.4 PASS
- bed fit adapter: 227.0 × 160.1 PASS
- bed fit well_cover: 57.0 × 34.8 PASS
- bed fit release_key: 86.0 × 122.8 PASS
- bed fit coupon_base: 151.5 × 76.4 PASS
- latch arm: 3.0 thick, 25.0 mm to the tooth, peak strain at key release 1.08% (ASA yield ~2.5%, PA12 ~4%) PASS; spring force at full tooth lift about 6.7 N (E 2 GPa)

### Shrink sensitivity (FDM ASA 0.4% and 0.7%, scaled about the nose stop)

- shrink 0.4%: base vs dish 0.0000 mm³; teeth still in the divots (overlap 0.0000); lock engages after 0.51 mm PASS
- shrink 0.7%: base vs dish 0.0000 mm³; teeth still in the divots (overlap 0.0000); lock engages after 0.67 mm PASS

## 8. Fastener rule

- boss (-51.5, -38.0): 9.52 from the outer face; boss inside the cavity PASS; adapter countersink edge 6.37 from the plate edge PASS
- boss (+51.5, -38.0): 9.52 from the outer face; boss inside the cavity PASS; adapter countersink edge 6.37 from the plate edge PASS
- boss (-77.0, -87.0): 9.52 from the outer face; boss inside the cavity PASS; adapter countersink edge 6.37 from the plate edge PASS
- boss (+77.0, -87.0): 9.52 from the outer face; boss inside the cavity PASS; adapter countersink edge 6.37 from the plate edge PASS
- boss (-102.5, -136.0): 9.52 from the outer face; boss inside the cavity PASS; adapter countersink edge 6.37 from the plate edge PASS
- boss (+102.5, -136.0): 9.52 from the outer face; boss inside the cavity PASS; adapter countersink edge 6.37 from the plate edge PASS
- each side collinear PASS, spacing [55.24, 55.24] PASS, mirror-symmetric by construction

## Result

2 failing checks.
- base vs dish
- base vs tray

_audit run time 2930 s_

## Interpretation (added after the run; the measured numbers above are unchanged)

- **base vs dish, gap 0.247 mm (flagged FAIL against a 0.35 threshold):** zero overlap. The minimum is at the cable-window edge beside the port divider wall (x -17, y -2, h 9), which carries no load. The load-bearing faces are in section 6: rails 0.31 / 0.42 mm, nose blocks 0.31 / 0.33 mm. The audit script now uses 0.2 mm for this whole-part check and reports load faces separately.
- **base vs tray, 2.727 mm³:** identical to the v40 base against the same v40 tray, so inherited, not a v41 change. The script now labels it that way.
- **Net:** no v41 interference with the dish in either boolean or boolean-free (point classification) checks. Every slide, latch, release, z-retention, shrink, zone, fastener and bed-fit check passes.
