Verdict: floorplan V18 is NOT FIT to freeze for routing. Outline V9 with its posts and rests is fit to send to the enclosure for acceptance (lid steps provisional, see F1). Findings: 1 BLOCKER, 3 HIGH, 4 MEDIUM, 6 LOW.

# Floorplan V18 review, Dome A core board (4 Dec 2026, independent critic)

## Scope
- Layout `state/placement/layout_V18_D89.75.json`, sha256 a1e5ac70...4e03. I recomputed the hash and it matches. Commit 510e557 is still HEAD at the time of writing.
- The working tree has uncommitted edits to `build_modules_v8.py`, `floorplan_gen_v17.py`, `floorplan_gen_v18.py`, `pack_checks11.py` and `pack_seed_faults_v11.py`. They are not reviewed here.
- All re-runs were done on a `git archive HEAD` copy in `out/tmp/critic/sb`. My own checks are independent scripts that use only the checker's module-to-board transform (`floorplan_pack.Placed`). Board frame: Xb, Yb in mm.
- Severity scale: BLOCKER, HIGH, MEDIUM, LOW, as the brief asked. BLOCKER means the floorplan cannot freeze with it.

## Findings

### F1 BLOCKER: the buck switch node cannot be drawn on the top layer between Q101 and Q102
**Evidence.** Pad positions in the board frame:

| Part | Pad | Net | Xb | Yb |
|---|---|---|---|---|
| Q101 | pins 1 to 3 (source) | CHG_SW1 | 17.51 to 20.80 | 60.21 to 61.11 |
| Q101 | pin 4 (gate) | CHG_Q101_G | 21.32 to 22.07 | same row |
| Q102 | pins 5 to 8 (drain) | CHG_SW1 | 24.91 to 29.47 | 59.81 to 61.11 |
| R131 | pad 2 | CHG_Q101_G | 21.40 to 22.35 | 61.71 to 62.51 |
| C132 | GND pad (DNP part) | GND | 19.83 to 20.78 | 61.81 to 62.72 |
| R135 | pad | CHG_SNB1 | 17.46 to 19.21 | 61.82 to 62.94 |
| D103 | GND pads (DNP part) | GND | 23.29 to 24.56 | 62.36 to 65.84 |
| R111, R113 | courtyards | | | from 66.96 |

- **Why the bridge is blocked.** Q101's own gate pin sits in the SW1 pin row, facing Q102. The SW1 bridge must go round it:
  - Below the row is the FET body.
  - Above it, the gap between the gate pin and R131 is 0.60 mm.
  - The only all-top path runs above R131, C132 and D103's GND pads, in a strip about 1 mm wide (Yb 66.0 to 67.0) and about 15 mm long.
- **The boost is clear.** Q103 pin 8 and Q104 pin 1 are 1.54 mm apart, with nothing between them.
- **The cause.** Rotation-only placement makes the buck the boost turned round, not its mirror image, so the buck gate pin lands in the bridge.

**Why it matters.**
- The SW1 bridge carries the commutating current: 8.14 A rms, 10.6 A peak (`B01_charger.yaml` CHG_SW1 note). It is part of the hot loop TI ranks first: "Place components on the same side of the board. Minimize loop area" (bq25756.pdf Table 9-1, p.71).
- The way the board is placed now, that bridge must go through vias to inner 2 or the bottom, or round a 1 mm wide detour.
- The stage uses 100 V FETs on a PV input that clamps at 87.1 V in a surge (`_shared.yaml` PV_POS). Every nH of loop inductance adds switch-node overshoot where there is little headroom.
- HIDRV1 cannot run as a pair with its SW1 return either (TI priority 7). Gate paths are still 19.8 to 24.0 mm (module checker, verbose), the same as the earlier finding M4.
- No checker looks at whether the switch-node copper can be drawn.

**What settles it.** A charger-module change, before freeze:
- Clear Yb 61.1 to 64.5 above both FET pin rows of R131, C132, R135 and D103, so that one top-layer SW1 pour joins Q101 pins 1 to 3, Q102 pins 5 to 8 and L101 pad 1.
- Run Q101's gate out through the inter-FET gap (Xb 22.07 to 24.91) with one via, and redraw HIDRV1 / SW1 as a pair.
- Alternatively, find an FET arrangement that puts Q101's gate on the outside.
- Then draw the actual SW1 / VIN / GND copper of both legs as polygons and check them for clearance (a script), not only pad positions.
- Re-issue the lid steps if the FETs move.

### F2 HIGH: the input and output ceramic arrays are polarity checkerboards; the earlier H2 is not closed
**Evidence (buck).** Pad nets, board frame, columns at Xb 18.7 / 21.9 (under Q101) and Xb 25.3 / 28.5 (under Q102):

| Yb | Xb 18.7 / 21.9 | Xb 25.3 / 28.5 |
|---|---|---|
| 51.64 (row 1, near the FETs) | CHG_VIN | GND |
| 48.69 (row 1, far) | GND | CHG_VIN |
| 47.03 (row 2, near row 1) | GND | CHG_VIN |
| 44.09 (row 2, far) | CHG_VIN | GND |

- The middle VIN block (C110, C111, C158, C159) is boxed in by GND on three sides and by the other column. On the top layer it can reach Q101's drain only through a 0.65 mm column gap, or round the polymer row (about 40 mm).
- So 4 of the 8 2.2 uF 1210s need vias in the loop. C108, C109, C156 and C157 need GND vias to the plane.

**Evidence (boost).** C122 and C123 have CHG_OUT on their far pads; C124 and C125 have GND on their far pads. The same thing happens there: 2 of the 4 10 uF 1206s are outside a top-layer loop.

**Evidence (the check).**
- The check that "closed" H2 (`cluster_check_v11.py` ROW1 loop) tests each capacitor alone: its near pad must match the nearest FET pad. Turning every capacitor by that rule (`orient_loop_caps`) is what produced the checkerboard.
- My drawing of the pads confirms it (pad raster from the layout, deleted after the review).

**Why it matters.** The D-061 / D-063 second row (the reason outline V9 grew 388 mm²) does not do what it was added for. Only C112, C126 and half of each row are in a top-layer loop.

**What settles it.**
- Lay the 1210s and 1206s across the two FET columns, as in TI Figure 9-1 (p.72) and EVM Fig 3-2: VIN pad over Q101's drain, GND pad over Q102's source, stacked along Yb between a VIN strip and a GND strip. Mirror this for the boost.
- Add a whole-array connectivity test: each ceramic's two pads reach the FET pins of their nets on the top layer without crossing.

### F3 HIGH: the FB, ILIM, FSW and ICHG_N networks are parked 12 to 42 mm from their pins, beside the buck switch node
**Evidence.** Pad-edge distances to the nearest CHG_SW1 copper (R135 and D103 pads are on SW1):

| Part | Role | Distance to SW1 copper | Distance to its pin |
|---|---|---|---|
| R111 | FB RBOT, 32 k 0.1 %; CHG_FB pad / CHG_FBG pad | 2.48 mm / 1.02 mm | |
| Q105 | FB absorb switch, CHG_FB_SW pad | 1.04 mm | |
| R113 | | 1.35 mm | |
| R117 | RILIM, 7.0 A input limit | 2.1 mm | 24 mm from pin 10 |
| R118 | RFSW | 6.7 mm | 13 mm from pin 36 |

Net spans:

| Net | Span | From | To |
|---|---|---|---|
| CHG_FB | 24 mm | pin 12 at Xb 41.2 | R110 / R111 / R112 at Xb 17 to 23 |
| CHG_ILIM | 45 mm | | |
| CHG_ICHG_N | 42 mm | TP108 at Xb 19.3 | R137 (DNP) at Xb 61.4 |

The ICHG pin node itself is fixed: R181 is 0.67 mm from pin 9, and CHG_ICHG spans 3.6 mm.

**Why it matters.**
- These set the charge voltage, the PV current limit and the switching frequency with no firmware.
- TI p.72: current-limit resistors "Minimize ground return ... to the IC ground pin"; voltage sense "Avoid routing close to high power switching nodes".
- The mega prompt section 12 lists "Feedback trace routed beside a switch node" as a known failure, and critic item 5 asks for it to be checked.
- The FB Thevenin resistance is about 28 kΩ (249 k / 32 k), so a 24 mm high-impedance trace that ends 1 mm from an 87 V, 250 kHz node is exactly that failure.
- No checker rule covers these parts. `quiet lanes` sees only declared lanes; `far_from` covers only TP102 and TP103.

**What settles it.**
- Move R110 to R113, Q105, R117, R118, TP108 and TP109 into the quiet field next to pins 10 to 12 and 36. Keep the low-impedance CHG_BAT side as the long run.
- Add a rule: every pad of CHG_FB, CHG_FB_SW, CHG_ILIM, CHG_FSW and CHG_ICHG* at least 5 mm from switch-node copper, and its part within 6 mm of its pin. Seed it.

### F4 HIGH (checker): the hot-loop rule cannot fail on loop size, and the reported area leaves out half the loop
**Evidence.**
- `cluster_check_v11.rules` fails a loop only when it is "crossed" or a capacitor faces the wrong way. It has no area or path limit.
- Seeded on a copy: C126 moved 7.0 mm away from the FETs, same turn, into free space.

  | | Loop area | Path |
  |---|---|---|
  | Before | 3.0 mm² | 5.5 mm |
  | After | 16.4 mm² | 19.4 mm |

  Result: no FAIL (only D205's existing FAIL).
- The "pad-based" polygon (cap+ to nearest high-side pad, to nearest low-side GND pad, to cap GND) leaves out the FET-to-FET switch-node leg. That is why it reports 5.0 mm² for the buck where the same module prints 43.7 mm² "through the pads".
- Mega prompt 19.3 (at most 1.2 x the EVM's hot loop) is still evaluated by nobody.

**What settles it.**
- An area or path limit per loop that includes the SW-node segment, with a stated reference: the EVM area if it can be scaled from the EVM's gerbers, else a written figure.
- Seed it with C126 moved 7 mm.

### F5 MEDIUM: D205 is 8.12 mm from Q201's source (5 mm asked)
- Module checker FAIL, re-run and reproduced. The PV_NEG side is 1.22 mm.
- A surge is 8/20 µs or slower, so 8 mm of trace adds well under 1 V there. The rule exists, so it must pass or be signed off.
- The PV-block split now in progress is a placement change. It must be done before freeze, and checked for the Q201 GND channel width (7.3 A return).

### F6 MEDIUM: the Pi feed runs 172 mm of copper, 0.5 mm from the plug edge, under two breakaway tabs
**Evidence (the route).** The Pi buck input is fed through four corridors:

| Corridor | Layer | Length | Width |
|---|---|---|---|
| VLOAD_PI | top | 31.8 mm | 3.5 mm |
| VLOAD_PI2 | top | 41.2 mm | 2.0 mm |
| VLOAD_PI_B | bottom | 99 mm | 2.5 mm |
| VLOAD_PI_T | top | 2.5 mm | 2.5 mm |

- Total 17.3 mΩ forward and 7.3 mΩ return at 5.9 A [check output, recomputed: 1.72e-8 x 0.099 / (2.5e-3 x 70e-6) = 9.73 mΩ].
- The `flow` row FAILs at 0.86 to 1.05 W against the 0.78 / 0.91 W plan targets, about 0.1 W over.

**Evidence (the tabs).**
- VLOAD_PI_B lies at Yb 0.5 to 3.0, 0.5 mm from the Yb 0 edge, through the 5 mm tabs at Xb 114.79 and 142.97.
- F_5V_PI (11 vias, 9.8 A) is 1.4 mm from the edge at the tab (190, -45.88).
- JLCPCB's mouse-bite guide asks traces and parts to keep at least 1.5 mm from the nearest tab edge ([JLCPCB mouse-bite guide](https://jlcpcb.com/blog/mouse-bite-panelization-guide)).
- The `panel` check tests part bodies and connectors only, not copper.

**What settles it.**
- Move the tabs off bus copper, and extend `panel` to copper and via fields.
- Get an owner ruling on D-023 (doubling back) for the 0.1 W.
- Widening the left-leg stretch needs the split-piece checker model the handoff names. That is routing-stage.

### F7 MEDIUM: enclosure acceptance is not on file, and the hole rule differs
- `dome_cad/v2/pcb_envelope/board_envelope_v5.json` still says "FINAL 3 Dec 2026 ... round 25, band depth 95, posts S1..S14".
- V18 changes:
  - outline V9: +388 mm² in Xb 20 to 68.5;
  - S4 moved 41 mm, to (80.8, 86.25);
  - rests R5 and R6;
  - stepped lid blocks.
- The enclosure asks for a 3.4 mm hole and 7 mm kept free of parts on both sides. The checker assumes a 3.2 mm hole and a 6.5 mm keep-out on top.
- My measurement passes the 7 mm circle anyway: the nearest courtyard is 3.79 mm from S4's centre (D109), and the nearest pad 4.53 mm.
- **What settles it:** the enclosure session's written acceptance of outline V9, S4, R5, R6 and the lid steps. Align the checker constants to 3.4 mm and 7.0 mm.

### F8 MEDIUM: the remaining routing FAILs are routing-stage, but one analog line is long
I ran an independent grid search at 0.1 mm. Obstacles: every via field (whole rectangle), through-hole pads, other nets' corridors on that layer, screws, and the outline inset 0.5 mm. Other signal routes were ignored.

| Net | Layer | Width / clearance | Path |
|---|---|---|---|
| PI_3V3, from D1202 in the switch pocket | inner 2 | 0.30 / 0.15 mm | 89 mm |
| CHG_VABS | inner 2 / bottom | 0.15 / 0.15 mm | 270 mm / 232 mm |
| P1_NTC_ADC | inner 2 | | none |
| P1_NTC_ADC | bottom | | 120 mm |

- P1_NTC_ADC is boxed in on inner 2: the ADC pocket (Xb 117 to 132, Yb 82.5 to 88.1) is closed by other lanes, S3 and the edge.
- So none of the three needs a placement change.
- P1_NTC_ADC carries 49 to 312 mV from a high-impedance NTC divider across about 120 mm. Its filter C409 is at the ADC end, which is right. Keep it off the bottom bus copper's edges and 2 mm or more from the switch nodes.
- `corridors` (L_switch_adc 269 mm) is the grid router's limit, not a board limit.

### F9 LOW: pin clamps D110 to D112 at 3.21 / 5.76 / 5.41 mm
- The 6 mm ruling (pending owner) is reasonable for 10/1000 µs and 8/20 µs events: a few nH.
- It is not reasonable for ns-edge transients, but D201 / D204 / D206 take those at the connector.
- Sign it or reject it. The handoff gives D112 as 5.16 mm in one place and 5.41 mm in another; the check output says 5.41 mm.

### F10 LOW: the U101 exemption hides five sub-rule pairs
- Scoped D-054 board-wide, my own implementation over all 1231 pads, cross-module included: 0 violations.
- Without the U101 exemption, five pairs at 0.49 to 0.50 mm would fail. The worst: C113.1 (CHG_VACP, PV) is 0.49 mm from U101 pin 36 (CHG_FSW, signal, 1.0 mm class).
- This is acceptable only with conformal coating over the charger. Put U101's west edge inside the coat area, not in a keep-out.

### F11 LOW: the frame handedness has no guard
- The top-side transform is Xb = x0 + W - x, with Xb growing to the left as seen from the part side.
- The enclosure reader already mirrored a pedestal once (dome commit 69af173).
- Add one seeded test to the KiCad placement script: after placement, U101 pin 1 and the Q101 / Q102 / L101 left-to-right order match the layout.

### F12 LOW: stale labels and notes
- The layout `title` still reads "outline V8 ... netlist D-046..D-060 ... round 29".
- `V18_floorplan.png` names `floorplan_pack_v10.py`.
- The layout `notes` say "NO via-field place" for Q103 and Q201, yet G_Q103 and G_Q201 exist: 0.82 to 3.31 mm and 0.36 to 2.90 mm from their GND pads.
- `board_flex_v17.md` still describes V17. The V18 numbers are below.

### F13 LOW: PK_P1 is the narrowest pack-node bus
- It is 3.5 mm wide at 12.7 A. IPC-2221 external, 2 oz, 20 °C rise gives 3.28 mm [calc: A = (12.7 / (0.048 x 20^0.44))^(1/0.725) = 356 mil²].
- The other pack nodes are 6.75 mm.
- Widen it at routing.

### F14 LOW: thermal is not tied to the lid geometry
- `thermal.md` counts no lid contact and assumes 3 to 15 mm of spreading copper on the FETs.
- On Q102 / Q103 that copper is the switch node, which F1 must keep small.
- Re-check once F1 and F2 settle the copper.

## Earlier findings (2026-12-04_floorplan_viability.md), checked on the layout
| ID | Status | What I checked |
|---|---|---|
| B1 | Partly closed: V18 on V9, 435 / 435 placed, 0 courtyard overlaps and 0 foreign pads under 0.2 mm (my own check). Enclosure acceptance open (F7). | Re-ran checker V11: same 45 rows as the stored output |
| H1 | Pin node closed (R181 0.67 mm, span 3.6 mm). The ICHG_N / FB / ILIM network is not closed (F3) | |
| H2 | **Not closed** (F1, F2) | |
| H3 | Implemented, 0 violations board-wide; owner signature open | F10 |
| H4 | Closed on the board side. V18 plate model re-run: U101 104 / 241 / 499 µε (nominal / worst / 85 N), was 440 / 1063 / 1622; max deflection 0.069 / 0.191 / 0.344 mm at (189, -33) | |
| H5 | Rules exist and the K / S seeds catch them; the hot-loop rule has no size limit (F4) | |
| H6 | I2C lane exists; three nets open, routing-stage (F8) | |
| M1 | Open (F5) | |
| M2 | Open, pending owner (F9) | |
| M3 | Row 2 at 6.56 mm, but outside the loop (F2) | |
| M4 | Open: gate paths 19.8 to 24.0 mm (F1) | |
| M5 | Open (F6) | |
| M6 | Closed: no MLCC body under either lid step (my overlap check; R101 / R102 and the DNP D103 / D104 are under the 3.5 mm step) | |
| M7 | Closed: hashes match | |
| M8 | Fiducials closed (keep-outs clear: FID2 is 1.69 mm from Q434's pad, 1.5 mm needed). Panel open for copper (F6) | |

## What I verified and found correct
- Checker V11 and module checker V11 re-run on a HEAD copy: identical PASS / FAIL rows and identical measured values.
- Scoped PV rule: 0 violations over all pad pairs, my own code.
- Pads to the outline: none closer than 1.0 mm. Part bodies: 45 parts are 1.0 to 2.5 mm from the edge, all carried by the panel frame.
- Screw keep-outs against the enclosure's 7 mm circle: nearest courtyard 3.79 mm (S4); no outer-layer corridor within 3.5 mm of any post.
- Via counts: F08 / F09 (7 vias) for 5.91 A, F_5V_PI (11) for 9.8 A, and G_Q102 / G_Q103 (9 each) for 8.2 A, all at 0.96 A per via.
- VLOAD_PI_B resistance and loss recomputed. The IPC-2221 width for 12.7 A at 2 oz recomputed.
- TI Table 9-1 and Figure 9-1 read from bq25756.pdf p.71 to 72.

## What I could not verify
- The EVM's hot-loop area (no scale).
- IPC-2221B Table 6-1 values from the standard itself.
- Enclosure acceptance of anything in V18.
- The plate model's inputs (pad forces and modulus are assumptions). I only reproduced its outputs.
- Whether D103 / D104 will ever be fitted: if not, removing their footprints frees much of F1.
- The uncommitted PV split and flow-check work.

## Checks of the checkers
| Seed or run | Result |
|---|---|
| C126 moved 7 mm, same turn | **NOT caught** (F4) |
| C126 moved 5 to 6 mm in −x | Caught, only by the facing rule |
| ACP / ACN Kelvin route detached 15 mm from R101 | Caught ("does not start at the pads of R101") |
| C111 moved 6 mm | Caught, by overlaps / PV spacing, not by a loop rule |
| Panel check | Reads bodies only: corridors at tabs pass (F6) |
| Row-1 orientation check | Passes the checkerboard of F2 by design |

## Scores (out of 10)
| Area | Score | Reason |
|---|---|---|
| Electrical correctness | 4 | Buck switch node, ceramic arrays and FB placement contradict TI priorities 1, 2, 8 and 10. |
| Protection and safety | 6 | PV clearance holds board-wide; D205 and the clamps are still open. |
| Thermal | 5 | Copper losses are small; FET spreading is not tied to the real copper. |
| Manufacturability | 6 | 0 overlaps, fiducials and rails are in place; tabs sit on bus copper. |
| Testability and bring-up | 6 | Test pads are present; TP108 / TP109 are on long high-impedance stubs. |
| Documentation and traceability | 6 | Hashes are good; titles, notes and the flex file are stale. |
| Schedule realism | 4 | F1 to F3 are charger re-placement work, with Gate 2 on Dec 5. |

**One line:** No. Floorplan V18 is not fit to freeze for routing. Before freezing:
- Re-place the buck leg so that SW1 can be drawn on top (F1).
- Lay out the input and output ceramics across the FET pair (F2).
- Move the FB / ILIM / FSW network to its pins (F3).
- Give the hot-loop check a size limit (F4).
- Finish the D205 split.

Outline V9, the posts and the rests can go to the enclosure now for acceptance, with the lid steps marked provisional.

Sources: TI BQ25756 SLUSEN5A Table 9-1 and Figure 9-1, p.71 to 72 (`refs/datasheets/bq25756.pdf`); [JLCPCB mouse-bite panelization guide](https://jlcpcb.com/blog/mouse-bite-panelization-guide); [JLCPCB: how to avoid damaged traces and pads](https://jlcpcb.com/blog/how-to-avoid-damaged-traces-and-pads).
