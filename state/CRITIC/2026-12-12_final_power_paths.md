NOT FIT to order. Findings: 0 BLOCKER, 4 MAJOR, 10 MINOR. (Final pre-order audit, domain: high-current paths outside the BQ25756 / TPS56837 converter loops. Auditor: independent critic, 12 Dec 2026. Board md5 e14dce0982f391cbbc703cb626977130, unchanged from `audit_data/md5_before.txt`.)

The stored "d099 power paths: nets split 0" does not mean what the audit pack says it means. The script cannot see a neck inside a pour and never looks at IC power pins or at the fitted 1 mohm links. Re-done correctly, 5 nets split at 0.8 mm, and three current paths the script never tested are on signal-width copper.

## 0. Method (so every number can be re-checked)

- Geometry: `audit_data/` dump (zone fills, tracks, vias, pads), shapely. Spot-checked against the board file and the Gerbers: neck vertices (88.125, 52.7799) and (88.125, 53.0944) are in `dome-a-core.kicad_pcb` and in `out/audit/gerbers/dome-a-core-F_Cu.gtl` (lines 48464, 49033); the In2 track (31.2508, 127.41) to (32.7518, 128.911) is in the board file (line 130421) and in `dome-a-core-In2_Cu.g2` (lines 1980-1983).
- "Bottleneck width": every layer of the net is opened morphologically (erode w/2, dilate w/2), layers are joined through the net's vias and plated pins, and w is raised until the source pads and the sink pads fall apart. It is the widest single path's narrowest point.
- "FD": my own finite-difference DC solve of the net's copper on all layers (0.05 to 0.2 mm grid, source and sink pads as electrodes, vias as barrels). Gives resistance, loss, current density and the current in every via. Copper 1.724e-8 ohm m at 20 C; multiply losses by 1.25 for 85 C copper. Outer 0.070 mm, inner 0.0152 mm (board stackup block, `audit_data/stackup_from_pcb.txt`; JLC says 0.5 oz inner is about 0.0152 mm after treatment, https://jlcpcb.com/help/article/multi-layer-pcb-standard-laminated-structures). Via wall 0.020 mm ASSUMED (IPC-6012 class 2 minimum as quoted by JLC, https://jlcpcb.com/blog/pcb-plating-thickness): a 0.3 mm via is 0.020 mm2 of copper, about 1.4 mohm end to end. I use 1.5 A per 0.3 mm via as the working limit (IPC-2221 formula on that cross-section: 1.1 A internal constant, 2.2 A external constant, 20 K).
- Capacity column: IPC-2221 formula, 20 K rise (the same basis as `state/calcs/trace_widths.md`): 2 oz outer I = 5.36 x w^0.725 A; 0.5 oz inner I = 0.886 x w^0.725 A (w in mm). I do not have the IPC-2152 charts. IPC-2152 is less harsh on inner layers next to planes (https://resources.altium.com/p/ipc-2221-vs-2152-truth-about-pcb-trace-current-ratings), so where the verdict hangs on that I say so and give a conduction estimate instead.
- Currents: `state/calcs/trace_widths.md` section 1 and 2.2 (typed design current per net: bank and pack nodes 12.6 A, pack leads 11.1 A, charger rail 8.5 A with 7.64 A the Pi register ceiling and 3.0 A the firmware ceiling of D-039, PV 7.4 A, Starlink 6.7 A, Pi buck input 5.9 A, Pi 5 V 9.8 A). `state/SPEC.md` 1.1: "Max board load at worst case ~9 A from the battery bus at 10.5 V". Losses scale with I squared: at 9 A they are 0.51 of the 12.6 A figures.
- Honest physics note. A neck a few tenths of a millimetre long in 2 oz copper does not act as a fuse at these currents: its heat goes into the wide copper on both sides. My estimates of local rise are given per finding. The MAJOR grade on the necks rests on: the project's own rule is missed by a factor of 4 to 12, the gate that claims they are closed is wrong, every amp of a battery path hangs on one sub-0.5 mm link, and the fix is a zone-outline edit. If the owner accepts the computed numbers, M3 can be downgraded; M1 and M2 cannot.

## 1. Findings, most severe first

### M1 (MAJOR). VBAT_SYS into the Pi buck U1001: VIN pin 8 is fed through two single vias and 4.3 mm of 0.4 mm inner 0.5 oz track; PGND pin 9 leaves on a 0.3 mm track; the only nearby capacitor is mounted the wrong way round for the pins

- Net VBAT_SYS, U1001.8 (VIN, pad at 31.62, 129.35). The pin sits on its own F.Cu island (30.5..33.7, 127.7..130.5, 5.3 mm2) with no capacitor on it. The island's only connection to the rest of VBAT_SYS is: via (32.752, 128.911) 0.85 / 0.3 -> In2 track 0.4 mm, (32.752, 128.911) -> (31.251, 127.41) -> (29.063, 127.41), 4.31 mm, 0.0152 mm copper -> via (29.063, 127.41) 0.85 / 0.3 -> B.Cu track 0.4 mm to (27.26, 125.61), 2.55 mm -> the 3.2 mm B.Cu trunk at x 27.0. FD: both vias carry 100 % of the buck input current (5.90 of 5.90 A).
- The bulk input capacitors C1007, C1008, C1009, C1015, C1016 (5 x 10 uF) are on the far side of that link (F.Cu pour 20.9..36.4, 118.2..125.5, joined to B.Cu by 7 vias at x 23.45..25.45, y 119.55..121.55). C1010 (0.1 uF 0603 at 30.89, 127.41) has its VBAT_SYS pad at x 30.1, above the PGND pin (x 30.14), and its GND pad at x 31.65, above the VIN pin (x 31.62). So even the 0.1 uF reaches pin 8 only through the via - In2 - via link.
- Net GND, U1001.9 (PGND, pad 0.4 x 2.1 at 30.14, 129.45): no via at the pin; the nearest GND via is (33.20, 130.00), 3.1 mm away on the far side of the VIN island. The pin leaves by one 0.3 mm F.Cu track, (30.14, 128.85) -> (31.67, 127.32), 2.16 mm, to the C1010.2 pad, then a 0.4 mm track (31.67, 127.41) -> (31.67, 125.84) to the bulk capacitors' GND pads and the GND via field at x 33..37. FD (5.9 A, U1001.9 to J431.1): 23 A/mm at (31.10, 127.90).
- Measured vs needed. Needed: `trace_widths.md` row "System bus to Pi buck": 5.9 A, 1.1 mm of 2 oz outer. Datasheet `refs/datasheets/tps56837.pdf` Table 4-1 (p.3): pin 8 "Connect the input decoupling capacitors between VIN and PGND"; section 7.4.1 (p.23) items 2 to 5: "Make VIN and PGND traces as wide as possible", "Put at least two vias for PGND pad", "Place the input capacitor ... as close to the device as possible", "Provide sufficient vias for the input capacitor". Measured: 0.4 mm x 0.0152 mm = 0.0061 mm2 of copper (IPC-2221 inner, 20 K: 0.46 A; with the outer constant: 0.9 A) and one 0.3 mm via (1.5 A) twice in series. FD, R501.2 to U1001.8 at 5.9 A: 31.7 mohm, 187 mV, 1.10 W in total, of which 0.38 W in the In2 link (12.2 mohm at 20 C).
- What fails in practice.
  1. Heating. The link carries the buck's pulsed input current because no bulk capacitor sits behind it: about Iout x sqrt(D). Pi at 5 A, bus 12 V: 3.2 to 3.6 A rms, 0.13 to 0.16 W in a 4.3 mm inner track, estimated 17 to 20 K above the planes (strip between planes, FR4 0.35 W/mK ASSUMED). At the typed design current (buck at its 9.8 A limit, the project's own rule in `trace_widths.md` 2.0): about 7.3 A rms, 0.65 to 0.8 W, estimated 90 to 110 K rise, 175 to 195 C on an 85 C board. That is above FR4 Tg.
  2. Hot loop. VIN and PGND see their capacitors through about 5 nH (0.1 uF) and about 7 nH (bulk) by my estimate (0.35 to 0.4 nH/mm tracks, two vias, capacitor ESL). At 5 A and a few ns edges that is several volts of spike and ringing on a pin with a 32 V absolute maximum (`tps56837.pdf` 5.1, p.4) and a 14.6 V bus (TVS clamp 26 V). AGND (pin 3) is tied to the same local copper as the PGND pin, so the controller's reference moves with it. I did not simulate this; the converter auditor owns the loop. From the current-path side it is enough: the Pi's whole supply runs through a signal track.
- Why the gate missed it: `scripts/d099_power_paths.py` line 27-31 counts only Q / F / J / L / D / NT / mohm-R pads as "power pads". U1001.8 is none of these. VBAT_SYS passes because its two "power pads" are the two pads of R501.2.
- Suggested fix. Rotate C1010 180 degrees so its VBAT_SYS pad is at pin 8 and its GND pad at pin 9, both on F.Cu with no via between. Join the pin-8 island to the bulk-capacitor pour with F.Cu copper at least 1.1 mm wide (or at least 4 x 0.85 / 0.3 vias to a wide B.Cu / In3 strap) and delete the In2 link. Give the PGND pin a short wide F.Cu connection to the C1010 / bulk GND pads and at least two GND vias at the pin. Then have the converter auditor re-read the block.

### M2 (MAJOR). CHG_LINK: the whole charger output reaches Q108's source pads through one F.Cu strip 0.29 to 0.45 mm wide and about 5.5 mm long

- Net /10_charge_ovp/CHG_LINK, JP101.2 (fitted 1 mohm link) -> Q108.1 / .2 / .3 (source pads at y 52.52). The B.Cu LINK pour does not reach under the Q108 source island (no B.Cu at 132.5, 52.5) and the island has no via. The island hangs from the LINK via star at (130.7, 43.7) by a single F.Cu strip along x 131.0. Width of that strip across x, measured on the fill: y 46.0: 0.50 mm; 46.5: 0.34; 47.0: 0.41; 47.5: 0.33; 48.0: 0.29; 48.5: 0.45; 49.0: 0.38; 49.5: 0.36; 50.0: 0.33; then two legs of 0.4 to 0.56 mm at y 50.5..51.0 (one is the 0.4 mm track at x 130.9). Bottleneck 0.28 mm at (131.13, 50.04). The strip runs 0.13 mm from U105 pads 1 and 12.
- Measured vs needed. Needed: 8.5 A typed, 1.9 mm of 2 oz (`trace_widths.md` row "Charger output through the over-voltage barrier"). Measured 0.29 mm: IPC-2221 20 K capacity 2.2 A. FD at 8.5 A, JP101.2 to Q108 source: 7.11 mohm, 60 mV, 0.51 W (0.36 W on F.Cu), 44 A/mm at (131.10, 48.16); loss within 1 mm of four points along the strip: 0.119 W (131.10, 48.16), 0.096 W (131.10, 46.56), 0.090 W (131.00, 50.06), 0.054 W (130.90, 45.06).
- What fails in practice. At the firmware ceiling of 3.0 A (D-039): 0.045 W, about 3 K, nothing. At the Pi register ceiling 7.64 A: about 0.3 W in a 5.5 mm long, 0.3 mm wide strip; my fin estimate (ends in wide copper, plane 0.21 mm below) is 16 to 25 K above its surroundings, next to U105. In the firmware-defect state of `trace_widths.md` 2.3 (20 A, "not a design state"): about 2 W in the strip, more than 100 K rise: the strip, not a fuse, is what opens, and it opens the only charge path on the board. One over-etched spot on a 0.29 mm 2 oz feature has the same result.
- Why the gate missed it: JP101 is skipped as a "JP" (line 29), so the only "power pads" on CHG_LINK are Q108.1 / .2 / .3, which sit on one island: trivially one group.
- Suggested fix. Bring the B.Cu CHG_LINK pour under the Q108 source pads and stitch it with at least 6 x 0.85 / 0.3 vias beside the pads (8.5 A / 1.5 A), or widen the F.Cu feed to 1.9 mm by moving the U105 pin-1 side escape. Add JP101 to the checker's pad set.

### M3 (MAJOR). All four battery nodes (PK_A1, PK_A2, P1_PK, P2_PK) thread the pack current through pour necks of 0.26 to 0.74 mm; the D-099 "CLOSED" entries for pack A1, dock R and Q438 are not true for the saved board

Needed on all four: 12.6 A typed, 3.2 mm of 2 oz (`trace_widths.md` rows "A pack nodes behind the fuse" and "Dock pack nodes"); D-099 b's own floor is 0.8 mm. IPC-2221 20 K capacity of the measured necks: 0.43 mm 2.9 A, 0.47 mm 3.1 A, 0.57 mm 3.6 A, 0.70 mm 4.1 A. All on F.Cu; widths are the bottleneck between the two named pads.

| Net | Step along the path | Narrowest width (mm) | Where (x, y) | Parallel copper |
|---|---|---|---|---|
| PK_A1 | F301.2 -> D306.1 -> TP307.1 | 3.2 / 2.6 | | |
| PK_A1 | TP307.1 -> JP302.1 | 0.84 | (95.11, 65.55) between TP308 clearance and the pour edge | none |
| PK_A1 | U303.6 region -> U302.6 region | 0.47 | (88.35, 52.86): slit end (88.125, 52.78) to cut-out arc (88.58, 52.81) | none: every amp of pack A1 passes here |
| PK_A1 | U302.6 region -> Q308 / Q305 / Q306 sources | 0.43 | (90.89, 50.41) under the Q308.4 gate pad | In2 track 0.4 mm, vias (89.88, 49.16) and (89.69, 46.01): 1.68 A and 1.09 A at 12.6 A |
| PK_A1 | Q305 sources -> Q306 sources | 0.97 | (86.01, 44.60) | B.Cu track |
| PK_A2 | TP327.1 -> JP322.1 | 0.59 | (72.09, 65.17) | none |
| PK_A2 | U322.6 region -> Q328 / Q325 sources | 0.74 | (70.39, 50.35) | none |
| PK_A2 | Q325 sources -> Q326 sources | 0.71 | (65.37, 42.14) | none |
| P1_PK (dock R) | main pour -> Q403 / Q404 sources (discharge) | 0.57 | (115.99, 42.31) beside a via clearance | In2 track 0.4 mm, vias (111.61, 42.29) and (111.19, 51.88): 1.11 A at 12.6 A |
| P1_PK | Q403 sources -> Q404 sources | 0.71 | (114.11, 39.94) | 0.4 mm tracks |
| P1_PK | main pour -> U405.6 / U406.6 sense regions | 0.46 / 0.26 | (112.49, 53.04) / (112.16, 55.33) | feeds the In2 track above |
| P1_PK | F401.2 -> Q408 sources (charge) | 3.08 | | fixed, as D-099 says |
| P2_PK (dock L) | JP431.1 region -> U436.6 region | 0.48 | (49.06, 59.80) between U436.3 and a round cut-out | none: the x <= 43.4 rectangle is fed only through this channel |
| P2_PK | same channel, further necks seen by FD | about 0.6 to 0.9 | (48.48, 56.55), (48.67, 58.15), (46.58, 56.25) | none |
| P2_PK | U435.6 region -> Q438 / Q433 sources | 0.70 | (47.54, 50.40) | In2 0.4 mm and 0.2 mm tracks |
| P2_PK | Q433 sources -> Q434 sources | 0.71 | (42.17, 42.39) | none |

FD result, fuse pad to both discharge FET source rows, 12.6 A, 20 C copper:

| Net | R (mohm) | Drop (mV) | Loss (W) | Peak density, where | Loss within 1 mm of the worst necks (W) |
|---|---|---|---|---|---|
| PK_A1 | 6.10 | 76.9 | 0.97 | 42.5 A/mm at (88.25, 52.64) | 0.107, 0.103 (90.84, 50.54), 0.095 (93.55, 61.74), 0.075 (94.75, 66.04) |
| PK_A2 | 4.90 | 61.7 | 0.78 | 31.8 A/mm at (70.58, 50.00) | 0.114, 0.106 (72.38, 65.59), 0.084 (71.97, 64.00) |
| P1_PK | 4.40 | 55.4 | 0.70 | 27.8 A/mm at (115.63, 41.99) | 0.104, 0.074 (118.43, 42.49) |
| P2_PK | 6.63 | 83.5 | 1.05 | 38.5 A/mm at (46.58, 56.25) | 0.120 (49.08, 59.65), 0.115 (48.48, 56.55), 0.104 (48.67, 58.15), 0.096 |

For scale: a clean 3.2 mm, 40 mm long 2 oz trace would be 3.1 mohm and 0.49 W at 12.6 A. Charge direction (Q308 / Q328 / Q438 source to the fuse, 8.5 A): PK_A1 5.83 mohm 0.42 W, PK_A2 4.46 mohm 0.32 W, P2_PK 6.50 mohm 0.47 W, P1_PK 2.63 mohm 0.19 W.

- What fails in practice. Steady state: each neck takes about 0.1 W at 12.6 A (0.05 W at 9 A). Spreading into the adjacent 2 oz pour that is a few kelvin (my estimate 2 to 6 K per neck, P / (2 pi k t) x ln(r2 / r1)); the stage as a whole gets up to 1.05 W (1.3 W hot) of copper loss beside U302 / U303 / U435 / U436 that `state/calcs/thermal.md` does not count. Current density in the necks is 400 to 600 A/mm2, ten times the design rule. Each pack's path is a chain of single links: an etch defect or crack at (88.35, 52.86) takes pack A1 off the board; the same at (49.06, 59.80) for dock L. `trace_widths.md` 2.5 asks 0.51 mm doubled on two layers for a 100 K adiabatic rise under the fuse's 102 A2s let-through; these necks are single-layer and narrower (short necks are helped by conduction, so I do not claim they fuse).
- RISKS.md claims tested. "CLOSED, Q438 source link" (D-099): the Q438 / Q433 source island now joins the rest through the 0.70 mm neck at (47.54, 50.40) plus thin tracks: better than a 0.4 mm In2 track, still under 0.8 mm. "CLOSED, pack A1 and dock R pack paths on 0.4 mm tracks ... power-path check 0 splits": pack A1 is on a 0.47 mm and a 0.43 mm neck in series; dock R discharge is on a 0.57 mm neck. Only the dock R charge FET Q408 (3.08 mm) and R423 are really fixed.
- Suggested fix. Redraw the four PWR_PK_* F.Cu zone outlines so the wedge-shaped slits disappear (the slit at x 88.125, y 50.7..52.78 comes from the zone outline: no other net's F.Cu copper lies within 0.25 mm of it), move or shrink the via clearances at (116.0, 41.9), (93.15, 62.0), (49.5, 59.2), give each FET source row its own solid join of at least 3.2 mm to the fuse-side pour, or add a B.Cu / In3 strap with at least 9 x 0.85 / 0.3 vias per end. Re-check with a corrected checker (M4).

### M4 (MAJOR). The gate evidence "d099: nets split 0" and "neck: no worse than baseline" cannot fail on the defects above

- `scripts/d099_power_paths.py` lines 65-72: each ORIGINAL fill outline is eroded and re-inflated, then appended as ONE union-find item (`items.append(("z", fr, {L: fr}))`). If erosion cuts the outline into two islands at a neck, both islands stay one item, so the neck still "connects". The check only notices a pad whose own local copper vanishes. The D-100b Unfracture() change is correct and needed (it stops zero-width fracture slits from opening); it does not cure this.
- Lines 27-31 and 53: "power pads" exclude every U pin and every JP, and a net with fewer than two such pads is skipped. Vias always connect (line 57), whatever their number. Tracks of 0.8 mm count the same on 0.0152 mm inner copper as on 2 oz.
- `out/routing/s21/gate.py` passes any neck already in `neck_base_zone.txt` (20 zones listed, among them VBAT_SYS, BAT_BANK, CHG_BAT) and `d095d_neck.py` only compares island counts (`n1 > n0`), so a neck whose far side erodes away is invisible (baseline file `neck_base_net.txt`: "NET PK_A1 all union islands 6 3", fewer islands after erosion, so never flagged).
- My reproduction (section 3.2): the script as written gives 0 splits on the saved board, as stored. With the one-line correction (each eroded island its own item) the same pad set gives 5 splits. With IC and fitted-link pads added, VBAT_SYS (U1001.8), CHG_LINK (JP101.2) and PI_SW also split.
- What fails in practice: any repair of M1 to M3 will be re-gated by the same script and will read "0 splits" whether or not it worked.
- Suggested fix: split eroded fills into separate items; add U power pins (VIN, VS, OUT, SW) and fitted JP links to the pad set; require a minimum via count per layer change (current / 1.5 A); treat inner-layer tracks by cross-section, not width; drop the neck baseline.

### m1 (MINOR). VBAT_SYS feed to the Starlink switch U1201 narrows to 0.82 mm for 16.5 mm
F.Cu strip x 105.75..106.57 from y 48.5 to 65.2 (3.0 mm wide above y 46 and below y 68; the BAT_BANK trunk to JP401 takes the space). It is the only copper to U1201.15: FD at 6.7 A, R501.2 to U1201.15: 8.51 mohm, 57 mV, 0.38 W, 8.4 A/mm all along the strip. Needed 1.4 mm (`trace_widths.md` row "Starlink feed, continuous"). IPC-2221: 4.6 A at 20 K; 42 K at 6.7 A, 21 K at 5 A (60 W at 12 V), 29 K at 5.7 A (60 W at 10.5 V). With the plane 0.21 mm below, my conduction estimate is 10 to 20 K at 6.7 A. Fix: widen to 1.4 mm (the left VBAT_SYS strip is 0.5 mm away; join the two strips) or narrow the DNP JP401 trunk beside it.

### m2 (MINOR). CHG_SW1: Q101 source row joins the inductor copper through two slivers around the Q101 gate pad
Net /05_charger_bridge/CHG_SW1, Q101.1-3 -> L101.1. Bottleneck 0.34 mm at (188.33, 50.12): copper passes above and below the Q101.4 gate-pad clearance (x 187.8..188.9, y 48.6 and y 50.1..50.3). FD at 8.2 A rms: 1.85 mohm, 0.125 W, 34 A/mm at (188.80, 49.97), 0.066 W within 1 mm. Needed 1.8 mm. The corrected d099 flags it (Q101 sources split from L101 / Q102 at 0.8 mm). Owner: the charger-layout auditor; reported here because it is a power-path neck.

### m3 (MINOR). Vias above 1.5 A at the typed currents
From FD (0.3 mm drill, current in the busiest barrel): Q201 source to GND, 3 vias at (211.53, 146.65), (208.09, 145.65), (210.25, 146.65): 2.61, 2.60, 2.19 A at 7.4 A PV return (they are the only vias within 2 mm of the source pads). BAT_BANK near R501.1, dock R discharging: (100.65, 37.57) 2.49 A at 12.6 A (1.8 A at 9 A). CHG_BUS at R423.1: (127.40, 57.10) 1.76 A at 8.5 A. CHG_LINK: (130.67, 44.72) 1.75 A at 8.5 A. PK_A1: (89.88, 49.16) 1.68 A. BAT_BANK dock L: (54.95, 36.50) 1.57 A. Loss per barrel is under 10 mW, so this is margin, not heat. Fix if cheap: 3 more GND vias at Q201 sources, 2 more at each of the others.

### m4 (MINOR). Every power connector's GND pin joins GND only through the In1 / In4 thermal spokes
J301.1, J321.1, J401.1, J431.1 (pack and dock minus), J1001 GND pins: 4 spokes x 0.8 mm on In1 and on In4 (zones 124 / 133, pad_connection 3 = thermal for through-hole only, spoke 0.8 mm, gap 0.5 mm); J1201.1: 3 spokes per plane. No F.Cu or B.Cu GND copper touches any of these pads (measured copper crossing a ring 0.3 mm outside each pad: F 0.0 mm, B 0.0 mm; the one exception is a 0.3 mm F.Cu track on J1001.18). So up to 12.6 A of pack return crosses 8 spokes of 0.8 x 0.0152 mm (0.097 mm2, 130 A/mm2). Because a spoke is 0.5 mm long this is 0.089 mohm and 14 mW at 12.6 A: it works, and it solders easily. It is not the "3.2 mm outer, doubled, via-stitched" ground of `trace_widths.md` row "Ground". FD: J1201.1 to J301.1 at 6.7 A: 1.19 mohm, 8 mV, all in In1 / In4. Accept, or add an outer GND pour at the pins.

### m5 (MINOR). No thermal vias under any FET tab; the spreading path assumed in thermal.md is not on the board for the charge pairs, the OVP pair and Q101
`state/calcs/thermal.md` section 3: "RthJC + copper spreading from a 3 mm to a 15 mm radius (ASSUMED geometry)" = 6.5 / 9.4 K/W, i.e. a 707 mm2 disc of 2 oz on the drain. Measured (table 3.3): drain-net F.Cu within 10 mm of the part is 56 to 111 mm2; the DC_MID and CHG_OVP_MID islands are 67 to 69 mm2 in total and each is shared by two FETs; vias inside a tab: 0 or 1 everywhere (the single ones are sense vias). Heat therefore crosses 0.21 mm of prepreg into the 0.0152 mm In1 plane. My estimate (table 3.3) keeps every FET inside its limit at the firmware ceiling (3 A charge, 9 A load) and at 45 C air. At the 7.64 A register ceiling Q101 comes out at about 105 C in 45 C air and about 130 C in thermal.md's 70 C air before its neighbours' heat is added, against thermal.md's 113 C: the 130 C limit is not shown to hold there. Bench item already in AUDIT_PACK section 8; add thermal vias beside the tabs if the layout is opened anyway.

### m6 (MINOR). Pack A2's LM74700 cathode pins (U322.4, U323.4) sense BAT_BANK at Q305's drain tab, not at Q325 / Q326
The spur carrying U322.4, U323.4, JP322.2 and C330.1 reaches BAT_BANK only through In3 / In2 0.3 to 0.4 mm tracks that end at the via in the Q305 drain tab (91.60, 38.40) (FD: U322.4 to Q325.5 is 124 mohm through vias (71.18, 51.91), (91.78, 51.71), (91.60, 38.40)). FD potentials with one pack delivering 12.6 A into R501.1: dock L discharging: Q325.5 at 24.4 mV, U322.4 at 8.6 mV, error 15.8 mV; pack A2 discharging: 23.8 mV vs 8.6 mV, error 15.2 mV (1.2 mV per amp). The LM74700 regulates V(anode - cathode) to 13 / 20 / 29 mV (`lm74700-q1.pdf` electrical characteristics, V(AK REG)). With a 13 mV part and 12.6 A flowing from dock L, the A2 controllers read +15.8 mV while the true drop is zero, so they can hold Q325 / Q326 on against up to about 2.8 mV of reverse drop (under 1 A back into pack A2). At 9 A the error is 11.3 mV, below 13 mV: no reverse conduction. Datasheet 12.1 (p.23): "Connect ANODE, GATE and CATHODE pins ... close to the MOSFET's SOURCE, GATE and DRAIN pins." U302 / U303 (via in the Q305 tab; Q306 tab is 1.8 mV away), U405 / U406 and U435 / U436 read their own drains (error 0.0 mV). Fix: an in-pad via in the Q325 tab to the A2 spur, cut the link to the A1 spur.

### m7 (MINOR). PAC1954 sense pairs are not routed as pairs
Taps are right (net ties at the inner pad edge, table 3.4). The runs to U502 split onto different layers and drift apart: A1_SNS_P In2 0.15 mm 31.9 mm, A1_SNS_N In2 0.25 mm 32.2 mm, median spacing 1.95 mm, 14 % of the run within 1 mm, up to 6.4 mm apart at (93.7, 45.4); P2_SNS_P on B.Cu 43.9 mm, P2_SNS_N on In2 43.3 mm, median 1.87 mm; A2 pair B.Cu vs In2, median 0.95 mm; P1 pair In2 vs In2 + In3, median 0.99 mm. Loop area about 0.5 to 0.8 cm2 per channel. They are more than 50 mm from CHG_SW1 / CHG_SW2 and PI_SW, and the PAC1954 averages, so I expect an offset of a few LSB at most under charge. Bench: each channel against a clamp meter (already in RISKS 10 Dec).

### m8 (MINOR). Widths a little under the project's own table
P1_CHG_IN and P2_CHG_IN: 1.23 mm at (127.0, 47.5) / (55.06, 49.96), needs 1.9 mm (6.2 A at 20 K; 8.5 A gives 40 K by formula; path under 10 mm, 0.09 W). CHG_BAT: 1.64 mm (7.7 A; 2.68 mohm, 0.19 W at 8.5 A). PI_5V_BUCK: 2.06 mm, needs 2.3 mm (9.05 A vs 9.8 A). BAT_BANK from dock L: 1.88 mm at (61.16, 37.57), needs 3.2 mm; path 3.49 mohm, 0.55 W at 12.6 A. BAT_BANK from dock R: F.Cu 1.0 mm at (99.81, 36.35) in parallel with the B.Cu via field (see m3). All pass at the firmware-ceiling currents.

### m9 (MINOR). DNP fall-back strips: JP401 is missing from the wire-link note; the documented ones are confirmed
FD: JP302.2 to R501.1 59 mohm (9.4 W at 12.6 A); JP103.1 / JP104.1 to Q109 source 33.5 mohm through one via (131.05, 40.73) and 0.8 mm In3 (2.4 W at 8.5 A); JP401.2 to R501.1 8.6 mohm with a 0.40 mm bottleneck (1.4 W at 12.6 A). `out/ORDER_NOTES.md` line 83 asks for a wire on JP302 / JP322 / JP431 only. Add JP401. The board does not depend on any of them (all DNP).

### m10 (MINOR). The width calculation is not for this stackup
`trace_widths.md` header: inner 1 oz "ASSUMED", "no power net is sized on an inner layer". The board is 0.5 oz inner (D-097) and carries power on In2 / In3: VBAT_SYS to U1001 (M1), the PK_A1 / P1_PK / P2_PK 0.4 mm In2 by-passes, CHG_BUS north straps (0.8 mm In3 to D107, JP103, JP104), CHG_OUT 1.0 mm In3 to D104 (DNP). The .kicad_dru has no width or via-count rule for any power net (Power class minimum track 0.3 mm). Documentation and rule gap; the hardware items are M1 to M3.

## 2. What I verified and found correct

- Pack and dock leads (BATA1_P, BATA2_P, P1_PORT, P2_PORT): 4.5 to 5.9 mm bottleneck, 0.11 to 0.53 mohm.
- BAT_BANK from Q305 / Q306 and Q325 / Q326 to R501.1: 3.2 mm bottleneck, 0.68 / 1.89 mohm.
- CHG_OUT 1.9 mm, CHG_OVP_MID 5.7 mm, CHG_BUS to all four charge shunts 2.5 to 4.6 mm with via fields of 10 or more (about 1 A per via at 8.5 A), A/P x_DC_MID 2.17 mm, A1 / A2_CHG_IN 1.83 mm.
- PV_CONN_P 2.44 mm with 9 vias, PV_POS 1.59 mm (needs 1.6), CHG_VIN 1.65 mm, PV_NEG 3.49 mm with 8 vias. C160 is connected (1.6 mm B.Cu, 5.0 mohm to R101.1): the D-099 c fix is real.
- R423 CHG_BUS pad: 2.5 mm bottleneck, 4 vias, busiest 1.76 A: the D-099 c fix is real.
- SL_VIN 2.99 mm with 10 vias, SL_OUT 1.48 mm, PI_5V_ANODE 2.68 mm, +5V_PI 2.3 / 3.3 mm to J1001.10 / .20 with 29 vias, VBAT_SYS to the Pi buck capacitors: F.Cu 2.0 mm, 7 vias down at (104.3..106.3, 107.0..109.1), 7 vias up at the capacitors (busiest 1.27 A at 5.9 A).
- Zone pad connection: all 117 power and local zones are solid (pad_connection 2); only the two GND planes use through-hole thermals. No SMD power pad is on spokes.
- INA237 shunt R501: both taps are true Kelvin taps (table 3.4).
- GND planes In1 and In4: one island each, 20 279 / 20 313 mm2. Largest slots from via fences: 9.9 x 3.2 mm at (45.6..55.5, 34.9..38.1), 8.7 mm at (20.6..26.5, 147.6..156.3), 7.0 mm at (73.6..80.6, 58.9..64.9), 6.8 mm at (110.5..115.7, 85.3..92.1), 6.1 mm at (113.8..119.9, 31.8..35.0); 32 holes of 4 mm or more per plane, none splits a plane. No effect on DC return; signals crossing them are the signal auditor's.
- AUDIT_PACK section 6 "got worse" items: C148.1 to U105.10 1.3 mohm; U105.10 (VS) and U105.12 (C) to the Q108 drain 77 mohm through In3 and vias (137.54, 39.80), (130.80, 55.30); U105.11 to C147.1 two 0.4 / 0.2 vias (131.95, 47.85), (131.95, 46.52) and In3, 9.3 mohm; U407.10 / .12 to Q408.5 10.1 / 9.3 mohm through vias (122.92, 53.89), (125.72, 47.90); U304.12, U324.12, U437.12 to their FET drains 25 to 42 mohm; U302.4 to the Q305 tab 50.6 mohm. All carry bias current only (LM74800 charge pump 2.7 mA, `lm7480-q1.pdf` 9.3): under 0.3 mV against the 10.5 mV regulation point. No power current flows in any of them. Bench checks in AUDIT_PACK section 8 stand.

## 3. Coverage

### 3.1 Path table (A)

Capacity = IPC-2221, 20 K, for the bottleneck on its layer (2 oz outer unless noted). Vias: count on the net / what the busiest carries (FD).

| Path | Segment (net, from -> to) | Layer | Min width (mm) | Vias (n x drill) | Current (A) | Capacity (A) | Verdict |
|---|---|---|---|---|---|---|---|
| Pack A1 | BATA1_P J301.3 -> F301.1 | F | 5.5 | plated pins | 11.1 | 18.4 | PASS |
| Pack A1 | PK_A1 F301.2 -> Q305 / Q306 / Q308 S | F (+In2 0.4) | 0.43 / 0.47 in series | 22 x 0.3; by-pass via 1.68 A | 12.6 | 2.9 | FAIL (M3) |
| Pack A1 | BAT_BANK Q305 / Q306 D -> R501.1 | F | 3.2 | none needed | 12.6 | 12.5 | PASS |
| Pack A2 | BATA2_P J321.3 -> F321.1 | F | 5.5 | plated pins | 11.1 | 18.4 | PASS |
| Pack A2 | PK_A2 F321.2 -> Q325 / Q326 / Q328 S | F | 0.59 | 0 | 12.6 | 3.7 | FAIL (M3) |
| Pack A2 | BAT_BANK Q325 / Q326 D -> R501.1 | F | 3.2 | none needed | 12.6 | 12.5 | PASS |
| Dock R | P1_PORT J401.2 -> F401.1 | F | 4.46 | plated pins | 12.6 | 15.8 | PASS |
| Dock R | P1_PK F401.2 -> Q403 / Q404 S | F (+In2 0.4) | 0.57 | 2 x 0.3, 1.11 A | 12.6 | 3.6 | FAIL (M3) |
| Dock R | P1_PK Q408 S -> F401.2 | F | 3.08 | 0 | 8.5 | 12.1 | PASS |
| Dock R | BAT_BANK Q403 / Q404 D -> R501.1 | F + B | 1.0 on F beside the B.Cu field | 75 x 0.3 on the net; busiest 2.49 A | 12.6 | 5.4 (F) + vias | FAIL, minor (m3, m8) |
| Dock L | P2_PORT J431.2 -> F431.1 | F | 5.93 | plated pins | 12.6 | 19.5 | PASS |
| Dock L | P2_PK F431.2 -> Q433 / Q434 / Q438 S | F (+In2 0.4) | 0.48 | 2 x 0.3 | 12.6 | 3.2 | FAIL (M3) |
| Dock L | BAT_BANK Q433 / Q434 D -> R501.1 | F (+B) | 1.88 | busiest 1.57 A | 12.6 | 8.5 | FAIL, minor (m8) |
| Bank | R501 1 mohm (BAT_BANK -> VBAT_SYS) | F | pad 1.8 x 3.4 | | 12.6 | 0.16 W in a 5 W part | PASS |
| System | VBAT_SYS R501.2 -> Pi buck capacitors | F then B | 2.0 | 7 x 0.3 down at (104.3..106.3, 107.0..109.1), 7 x 0.3 up at the capacitors; busiest 1.27 A | 5.9 | 8.9 | PASS |
| System | VBAT_SYS capacitors -> U1001.8 VIN | B 0.4, In2 0.4 (0.5 oz) | 0.4 on 0.0152 mm | 1 x 0.3 then 1 x 0.3, each 100 % | 5.9 | 0.46 (inner) ; 1.5 per via | FAIL (M1) |
| System | VBAT_SYS R501.2 -> U1201.15 VS | F | 0.82 for 16.5 mm | 6 x 0.3 in the exposed pad | 6.7 | 4.6 | FAIL, minor (m1) |
| Starlink | SL_VIN U1201 OUT -> JP1201.1 | F (+B) | 2.99 | 10 x 0.3 | 6.7 | 11.9 | PASS |
| Starlink | SL_OUT JP1201.2 -> J1201.2 | F | 1.48 | 0 | 6.7 | 7.1 | PASS |
| Pi 5 V | PI_SW U1001.6 -> L1001.1 | F | 0.48 at the 0.25 mm pin | 0 | 9.8 | pin-limited | UNVERIFIED (converter auditor) |
| Pi 5 V | PI_5V_BUCK L1001.2 -> JP1002.1 | F | 2.06 | 0 | 9.8 | 9.05 | FAIL, minor (m8); PASS at 5 A |
| Pi 5 V | PI_5V_ANODE JP1002.2 -> Q1001 S | F | 2.68 | 0 | 9.8 | 11.0 | PASS |
| Pi 5 V | +5V_PI Q1001 D -> J1001.10 / .20 | F + B | 2.3 / 3.34 | 29 x 0.3 | 9.8 | 9.8 / 12.9 | PASS |
| PV | PV_CONN_P J201.3 -> F201.1 | F + B | 2.44 | 9 x 0.3, busiest 0.94 A | 7.4 | 10.2 | PASS |
| PV | PV_POS F201.2 -> R101.1 | F (+B) | 1.59 | 24 x 0.3, busiest 1.2 A | 7.4 | 7.5 | PASS (10.6 mohm, 0.58 W over 80 mm) |
| PV | CHG_VIN R101.2 -> Q101 D | F | 1.65 | 0 | 7.4 | 7.7 | PASS |
| PV | PV_NEG J201.1 -> Q201 D | F + B | 3.49 | 8 x 0.3, busiest 1.11 A | 7.4 | 13.3 | PASS |
| PV | GND Q201 S -> planes | F -> In1 / In4 | pads | 3 x 0.3 at the pads: 2.2 to 2.6 A | 7.4 | 1.5 per via | FAIL, minor (m3) |
| Charger out | CHG_OUT Q104 D -> R102.1 | F | 1.9 | 0 | 8.5 | 8.5 | PASS |
| Charger out | CHG_BAT R102.2 -> JP101.1 | F | 1.64 | 0 | 8.5 | 7.7 | FAIL, minor (m8); PASS at 7.64 A |
| Charger out | CHG_LINK JP101.2 -> Q108 S | B then F | 0.29 for about 5.5 mm | 28 x 0.3 in the fields, 0 at Q108; busiest 1.75 A | 8.5 | 2.2 | FAIL (M2) |
| Charger out | CHG_OVP_MID Q108 D -> Q109 D | F | 5.72 | 0 | 8.5 | 19.0 | PASS |
| Charger out | CHG_BUS Q109 S -> R317.1 / R337.1 / R453.1 | F + B | 4.3 to 4.6 | 52 x 0.3, about 1 A each | 8.5 | over 15 | PASS |
| Charger out | CHG_BUS Q109 S -> R423.1 | F + B | 2.5 | 4 x 0.3, busiest 1.76 A | 8.5 | 10.4 | PASS (via margin, m3) |
| Charge path | A1_CHG_IN, A2_CHG_IN R317.2 / R337.2 -> Q307 / Q327 S | F | 1.83 | 0 | 8.5 | 8.3 | PASS (98 %) |
| Charge path | P1_CHG_IN, P2_CHG_IN R423.2 / R453.2 -> Q405 / Q435 S | F | 1.23 | 0 | 8.5 | 6.2 | FAIL, minor (m8) |
| Charge path | A1 / A2 / P1 / P2_DC_MID FET D -> FET D | F | 2.17 | 0 | 8.5 | 9.4 | PASS |
| Return | GND J301.1 / J321.1 / J401.1 / J431.1 -> planes | In1 + In4 | 8 spokes x 0.8 (0.5 oz), 0.5 mm long | plated pin | 12.6 | 14 mW computed | PASS (m4) |
| Return | GND J1201.1 -> J301.1 | In1 + In4 | planes | | 6.7 | 1.19 mohm, 8 mV | PASS |
| Return | GND J1001 GND pins -> J431.1 | In1 + In4 | planes | | 5.0 | 1.39 mohm, 7 mV | PASS |
| Return | GND U1001.9 PGND -> planes | F 0.3 track | 0.3 | 0 at the pin; nearest (33.20, 130.00), 3.1 mm away | 5.9 | 2.2 | FAIL (M1) |
| Fall-back, DNP | BAT_BANK side of JP302 / JP322 / JP401 / JP431; CHG_BUS side of JP103 / JP104 | In3 / F | 0.4 / 0.8 inner | 1 | 12.6 / 8.5 | n/a | N/A (not fitted; m9) |

### 3.2 d099 comparison (B)

`out/final/d099_power_paths.txt`: "nets split: 0 (WMIN 0.80 mm; 0.3 mm for AM_VBUS, CHG_DRV_SUP, CHG_REGN, CHG_VACP, CHG_VIN_DAMP, PI_3V3, PWRBTN_A, PWRBTN_B)".

| Run (my shapely re-implementation on `audit_data`, erode 0.4 mm, tracks >= 0.8 mm) | Nets checked | Split | Skipped (< 2 power pads) |
|---|---|---|---|
| Script logic as written (one item per original fill outline; Q / F / J / L / D / NT / mohm-R pads) | 34 | 0: reproduces the stored result | 19 |
| Same pads, each eroded island its own item | 34 | 5 | 19 |
| Corrected, plus U pins and fitted JP pads | 42 | 23 (most are sense / bias pins on thin tracks, as intended; the power ones are below) | 11 |

Nets where my result differs from "0 splits":

| Net | Groups at 0.8 mm (corrected, script's own pad set) | Result |
|---|---|---|
| PK_A1 | Q305 / Q306 / Q308 sources ; F301.2 + D306.1 | FAIL |
| PK_A2 | Q325 + Q328 sources ; Q326 sources ; F321.2 + D326.1 | FAIL |
| P1_PK | F401.2 + D401.1 + Q408 sources ; Q404 sources ; Q403 sources | FAIL |
| P2_PK | Q433 + Q438 sources ; Q434 sources ; F431.2 + D431.1 | FAIL |
| CHG_SW1 | D103.3 + L101.1 + Q102 drain ; Q101 sources | FAIL (m2) |
| CHG_LINK (needs JP101 in the pad set) | Q108 sources ; JP101.2 | FAIL (M2) |
| VBAT_SYS (needs U pins) | R501.2 + U1201.15 ; U1001.8 | FAIL (M1) |
| PI_SW (needs U pins) | U1001.6 ; L1001.1 (0.25 mm pin pad) | UNVERIFIED (pin geometry) |

Power-class nets the script does not test at all (fewer than two "power pads"): CHG_BAT (8.5 A), PI_5V_BUCK (9.8 A), PI_SW (9.8 A), SL_VIN (6.7 A), AM_PI_VBUS, CHG_ACN, CHG_ACP, CHG_BTST1, CHG_BTST1_C, CHG_DRV_SUP, CHG_HIDRV1, CHG_Q101_G, CHG_REGN, CHG_SNB1, CHG_VACP, CHG_VIN_DAMP, PI_FORCE, PV_Q_D, SL_DGND. Tested only trivially (all counted pads on one part): VBAT_SYS (the two R501.2 pads), CHG_LINK (Q108.1-3), PI_5V_ANODE (Q1001.1-3). GND is excluded by design. CHG_OVP_MID also matches the Stage pattern `CHG_OVP_*`; whether KiCad reports it as Power to the script is UNVERIFIED (its copper is 5.7 mm wide). My own checks of the four high-current skipped nets: CHG_BAT 1.64 mm, PI_5V_BUCK 2.06 mm, SL_VIN 2.99 mm (pass), PI_SW pin-limited.

### 3.3 FET, diode and shunt dissipation (D)

Rds(on): NTMFS5C670NL 6.1 mohm max at 10 V (`ntmfs5c670nl.pdf` p.2), x 1.6 at 125 C (Figure 5, p.3), RthJC 2.4, RthJA 41 K/W on 650 mm2 of 2 oz (p.1). BSC070N10LS5 7.0 mohm max at 10 V, 8.5 at 4.5 V (`bsc070n10ls5.pdf` p.4), RthJC 1.5 max, RthJA 50 K/W on 6 cm2 (p.3); hot factor 1.65 taken from thermal.md, not re-read off the diagram. BSC014N04LS 1.9 mohm max at 4.5 V (`bsc014n04ls.pdf` p.4), RthJC 1.3. LM74700 forward regulation 13 / 20 / 29 mV, LM74800 6.8 / 10.5 / 13.4 mV. Copper = drain-net F.Cu joined to the tab within 10 mm (other layers in brackets). Rise estimate = P x (RthJC + 0.21 mm prepreg over that copper at 0.35 W/mK ASSUMED + 12 K/W board-to-air spreading ASSUMED, self-heating only), good to about +/- 50 %.

| Part(s) | Case (current) | Loss per FET (W) | Drain copper within 10 mm (mm2) | Vias in tab / within 2 mm | Estimated rise over inside air (K) | Tj at 45 C air | thermal.md | Result |
|---|---|---|---|---|---|---|---|---|
| Q305, Q306, Q325, Q326, Q403, Q404, Q433, Q434 (discharge, LM74700) | 12.6 A shared by the pair, 6.3 A each | 0.39 (I2R hot; 0.13 at the 20 mV floor) | 67 to 111 F (+19 to 112 B on some) | 0 or 1 / 0 to 7 | 8 | 53 C | 0.40 / 0.51 W at 7 A | PASS |
| same | 12.6 A in one FET (no sharing) | 1.55 | same | same | 32 | 77 C | 1.30 / 1.65 W, 104 C at 85 C board | PASS (est.) |
| Q307 + Q308, Q327 + Q328, Q405 + Q408, Q435 + Q438 (charge pairs, LM74800) | 7.64 A | 0.57 each, 1.14 per pair | 67 to 69 for the PAIR, F only | 0 or 1 / 0 or 1 | 25 | 70 C | 0.48 / 0.61 W, 92 C at 85 C board | PASS (est.); 3 A: 0.09 W each |
| Q108 + Q109 (OVP pair, LM74800 U105) | 7.64 A | 0.67 each, 1.35 per pair | 67 for the PAIR, F only | 1 / 0 | 29 | 74 C | 0.58 / 0.67 W, 92 C | PASS (est.) |
| Q201 (PV return) | 7.4 A | 0.63 if fully enhanced | 69 F + 44 B | 0 / 0 (8 within 10 mm) | 14 | 59 C | no row | UNVERIFIED (gate drive level not checked) |
| Q1001 (Pi OR-ing, LM74700 on 5 V) | 5 A / 9.8 A | 0.08 / 0.31 | 77 F + 93 B | 0 / 8 | 2 / 6 | 51 C | 0.10 to 0.31 W | PASS |
| Q101 (charger high side) | 3.32 A / 7.64 A out, 36 V in | 1.01 / 2.55 (thermal.md, not re-derived) | 60 F (CHG_VIN) | 0 / 1 | 24 / 60 | 69 / 105 C | 96 / 113 C at 70 C air | UNVERIFIED at 7.64 A (about 130 C in 70 C air by my model, limit 130) |
| Q102, Q103, Q104 (charger) | 7.64 A | 0.99 / 0.83 / 1.12 worst (thermal.md) | 103 / 75 / 58 F | 0 / 0 to 2 | 20 to 28 | 65 to 73 C | 94 to 97 C | PASS (est.) |
| D107 (CHG_BUS clamp), D207 (PV_POS clamp) | reverse biased, pulse only | leakage only: 0.0084 mA typ at 70 V (`fsv12100v.pdf` p.2); hot value not read | 77 / 149 F | 1 / 0 | about 0 | | no row | PASS (hot leakage UNVERIFIED) |
| R501 1 mohm | 12.6 A | 0.16 (5 W part) | 26 / 32 F | | | | | PASS |
| R317, R337, R423, R453 5 mohm | 7.64 A | 0.29 (3 W part) | 13 to 19 F | | | | | PASS |
| R102 5 mohm, R101 2 mohm | 8.5 A / 7.4 A | 0.36 (1 W part) / 0.11 | 27 / 20 F | | | | | PASS |
| JP101, JP1002, JP1201 1 mohm links | 8.5 / 9.8 / 6.7 A | 0.07 / 0.10 / 0.05 | 18 to 35 F | | | | | PASS |

Copper loss not in thermal.md, at the typed currents and 20 C: PK nodes 0.70 to 1.05 W each (M3), CHG_LINK 0.51 W (M2), VBAT_SYS to the Pi buck 1.10 W (M1), PV_POS 0.58 W, BAT_BANK from dock L 0.55 W, VBAT_SYS to Starlink 0.38 W. Packing: each pack stage has four FETs, three controller ICs and 0603 X7R capacitors inside about 15 x 12 mm; under 2 W per stage at the worst typed case, no NTC input or precision part within 10 mm of a FET tab (U502 PAC1954 is 11 mm from the Q305 / Q306 row, U501 INA237 6 mm from R501; NTC inputs are at connectors J101, J102, J402, J432, more than 40 mm away).

### 3.4 Sense resistors and net ties (E)

| Shunt | Monitor | Tap geometry | Check | Result |
|---|---|---|---|---|
| R501 1 mohm (BAT_BANK side) | INA237 U501 via R502.1; U501.8 VBUS | inner finger of pad 1 (100.45, 33.58), own tracks to R502.1 (100.03, 25.45) | FD, 12.6 A from each pack into R501.1: R502.1 and U501.8 sit 0.007, 0.007, 0.000, 0.008 mV from the pad | PASS |
| R501 (VBAT_SYS side) | INA237 via R503.1 | inner finger of pad 2 (102.5, 33.58), 0.4 mm F.Cu to via (about 100.3, 31.3), In2, local islands only at R503.1 (96.5, 29.63) | FD, 6.7 A out: R503.1 at 0.000 mV from the pad | PASS |
| R317 5 mohm | PAC1954 U502.11 / .12 via NT301 / NT302 | NT301.1 (98.72, 56.59) on the inner edge of pad 1 (edge y 56.345), NT302.1 (98.72, 52.91) on the inner edge of pad 2 (edge y 53.155), both on the pad centre line; sense nets leave from NT301.2 (98.72, 55.59) / NT302.2 (98.72, 53.91) under the body; main current enters pad 1 from the via field at y 60..63, outside | inner-edge centre taps, no shared copper (separate nets) | PASS for the taps; pair routing FAIL (m7) |
| R337 5 mohm | U502.13 / .14 via NT321 / NT322 | NT321 (78.12, 55.8), NT322 (78.12, 53.1): same pattern | same | PASS / m7 |
| R423 5 mohm | U502.8 / .7 via NT401 / NT402 | NT401 (126.86, 53.6), NT402 (126.86, 50.9): same pattern | same | PASS / m7 |
| R453 5 mohm | U502.10 / .9 via NT431 / NT432 | NT431 (54.92, 56.0), NT432 (54.92, 53.4): same pattern | same | PASS / m7 |
| JP101, JP1002, JP1201 (1 mohm links, Kelvin footprint) | not sensed (no net on the inner fingers other than the pad's own) | | | N/A |
| R101, R102 (charger) | BQ25756 | not examined: the charger auditor's | | UNVERIFIED (not mine) |
| LM74700 cathode taps (not shunts, but sense points) | U302, U303, U405, U406, U435, U436: own FET drain, 0.0 to 1.8 mV error at 12.6 A; U322, U323: at Q305's tab, 15 to 16 mV error | FD potentials | | 6 PASS, 2 FAIL (m6) |

### 3.5 Items of brief section C

| Item | Current that really flows | On the saved board | Result |
|---|---|---|---|
| C148.1 to U105.10 | LM74800 supply, mA | 1.3 mohm, 0.46 mm bottleneck, F.Cu | PASS |
| C147 via 2 x 0.4 vias + In3 | charge pump, mA | 9.3 mohm | PASS |
| U302.4 cathode sense from the Q305 tab via In3 | sense, uA | 50.6 mohm, reads Q305's own drain | PASS |
| 15 mm P1_DC_MID link at U407 / Q408 | VS + C pin, about 1 to 3 mA | 9.3 to 10.1 mohm, 0.03 mV at 3 mA | PASS (bench check stands) |
| Q438 source link ("CLOSED") | dock L charge current, 2 to 7.64 A | 0.70 mm F.Cu neck at (47.54, 50.40), In2 0.4 mm in parallel | FAIL vs 0.8 mm (M3) |
| DNP strips' BAT_BANK side | none unless fitted | 0.4 mm; JP401 too | N/A, documented except JP401 (m9) |
| D-099 pack A1 | 12.6 A | 0.47 and 0.43 mm necks in series | FAIL (M3) |
| D-099 dock R | 12.6 A discharge / 8.5 A charge | 0.57 mm to Q403 / Q404; 3.08 mm to Q408 | FAIL / PASS |
| D-099 R423 | 8.5 A | 2.5 mm, 4 vias | PASS |
| D-099 D104 strap | none: D104 is DNP | 8.3 mohm (1.0 mm In3, 5 vias) | N/A |
| D-099 CHG_BUS north group | D107 pulse only; JP103 / JP104 DNP | 33 mohm through via (131.05, 40.73) and 0.8 mm In3 | PASS for D107 / TP112; N/A for the strips |
| D-099 C160 | ripple only | 1.6 mm B.Cu, 2 + 2 vias, 5.0 mohm | PASS |

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| P-03 | FAIL | FD: VBAT_SYS to U1001.8 is 31.7 mohm through 2 single 0.3 mm vias and 4.3 mm of 0.4 mm In2 (M1); CHG_LINK 7.1 mohm through a 0.29 mm strip (M2); PK nodes 4.4 to 6.6 mohm (M3). |
| P-04 | FAIL | 0 or 1 via inside every FET tab; DC_MID and OVP_MID pairs share 67 mm2 islands on F.Cu only (table 3.3, m5); inductors not examined (other auditor). |
| P-13 | N/A | No two FETs share a gate: each paralleled discharge FET has its own LM74700 (Q305.4 A1_DDA_G, Q306.4 A1_DDB_G, same on the other three stages); power-path asymmetry Q305 vs Q306 is a 0.97 mm link, about 1 mohm against 6 mohm Rds. |
| P-14 | FAIL | Taps leave from the inner pad edge centre through net ties NT301..NT432 (pass), but the pairs split layers and run a median 0.95 to 1.95 mm apart, up to 6.4 mm (m7); over 50 mm from any switch node. Charger shunts not examined. |
| P-15 | PASS | R501 taps within 0.01 mV of the pad under 12.6 A (FD); PAC1954 taps are separate nets joined only at the net ties; no sense net shares pour copper. Note m6 for the LM74700 cathode pins of pack A2. Charger shunts not examined. |
| P-16 | N/A | No hot-swap controller with an external sense resistor on the board (LM74700 / LM74800 sense the FET; BTG7016A senses internally). |
| P-19 | PASS | `state/calcs/trace_widths.md` 1 and 2.2 give a design current and a 20 K rise per power net; `thermal.md` gives the ambient cases. No figure for vias or inner layers (m10). |
| P-20 | FAIL | Calc is IPC-2221 with 2 oz outer and an ASSUMED 1 oz inner, "no power net is sized on an inner layer"; the board is 0.5 oz inner and carries power on In2 / In3 (m10, M1). |
| P-21 | FAIL | Power class minimum track 0.3 mm in .kicad_pro; no width or via-count rule per net in .kicad_dru; connection_width is a warning with min_connection 0; enforcement is by scripts that cannot fail (M4). |
| P-22 | FAIL | Single via twice in series on the Pi buck input (29.063, 127.41), (32.752, 128.911); no via at Q108 sources or at U1001 PGND; 3 vias carry 7.4 A at Q201 sources (m3). The pour-to-pour fields (CHG_BUS 52, BAT_BANK 75, +5V_PI 29) are adequate. |
| P-23 | FAIL | Necks of 0.26 to 0.74 mm in PK_A1, PK_A2, P1_PK, P2_PK, 0.29 mm x 5.5 mm in CHG_LINK, 0.82 mm x 16.5 mm in VBAT_SYS, 0.34 mm in CHG_SW1 (M2, M3, m1, m2). Plane slots up to 9.9 mm, planes whole. |
| P-24 | PASS | All 117 power / local zones connect solid; only In1 / In4 use through-hole thermals (0.8 mm spokes); pack GND pin: 8 spokes, 0.089 mohm, 14 mW at 12.6 A (m4). |
| P-25 | PASS | Through-hole power pins: GND on inner thermals only; plus pins solid into F.Cu 2 oz pours of 48 to 300 mm2 (J301.3 full 11.3 mm perimeter). Hand-solderable with a high-power iron; no pin sits solid in an inner plane. Not bench-tested. |
| P-26 | PASS | Stack F / In1 GND / In2 / In3 / In4 GND / B: both power layers face a GND plane; inner power straps are short (In2 / In3) and lie between the planes. |
| P-27 | PASS | Under 2 W per pack stage at the typed worst case; no NTC input or precision IC within 10 mm of a FET tab (table 3.3 note). Charger block not judged here. |
| P-28 | UNVERIFIED | `thermal.md` states its environment (70 C air / 85 C board, 45 C per SPEC) but says the box model is "NOT re-run" and no lid blocks are on file; its copper-spreading assumption is not what was built (m5). |
| P-29 | FAIL | U1001's bulk capacitors are behind the thin link (M1). Pack headers have 0.47 uF + 0.47 uF + 0.22 uF and a TVS per node, no bulk (packs are the source); J1201 has 2.2 uF (C1209) on SL_OUT; J1001 has 22 uF + 0.1 uF on +5V_PI. Only the U1001 case is a defect. |

## 4. Checks of the checkers

- `scripts/d099_power_paths.py`: read in full; not executed, because it refills zones in memory and the audit rules forbid refills. Re-implemented in shapely on the stored fills. As written it returns 0 splits on the saved board (matches the stored file). The saved board is itself the seeded fault: PK_A1 has a 0.47 mm and a 0.43 mm neck in series and the script passes it. With eroded islands kept separate the same data gives 5 splits.
- `scripts/d095d_neck.py` and `out/routing/s21/gate.py`: read; the baseline `neck_base_zone.txt` lists 20 zones with a neck under the needed width that the gate accepts by construction; the per-zone test compares island counts only.
- `scripts/d099_fet_feed.py`: read; it removes one narrow TRACK at a time, so a neck in a pour is outside what it can see. Its "none" for Q438 is consistent with my geometry and says nothing about the 0.70 mm pour neck.
- My own tools: the bottleneck search and the FD solver agree on every neck location (two independent methods); FD current balance source vs sink within 0.02 %; a plain pour (BATA1_P) returns 0.112 mohm for about 5 mm x 5.5 mm of 2 oz, as hand-calculated (0.246 mohm per square). Grid 0.1 mm puts 3 to 5 cells across the narrowest necks: neck losses are good to about +/- 20 %.

## 5. What I could not verify

- The real script output on a refilled board (not run; refills are forbidden here). My statement about it rests on reading the code and on the emulation.
- IPC-2152 chart values (not on file); capacities are IPC-2221 formula values. Temperature rises of necks and strips are my conduction estimates with FR4 at 0.35 W/mK and the listed geometry, not measurements.
- JLC's actual via wall thickness (0.020 mm assumed) and finished 2 oz thickness; an over-etched neck was not modelled.
- The switching behaviour of U1001 with this input loop (no simulation, no EVM comparison); loop inductance is an estimate.
- FET junction temperatures in the real box: estimates only; the charger FET losses are thermal.md's, not re-derived; the BSC070N10LS5 hot factor and the FSV12100V hot leakage were not read off the datasheet curves; Q201's gate drive level was not checked.
- Charger shunts R101 / R102, SRP / SRN and ACP / ACN routing, the charger and Pi-buck hot loops, PV creepage: the other auditor's domain. I reported the CHG_SW1 neck and the U1001 pins only as current paths.
- Connector terminal ratings (one Mini-Fit circuit per pole at 11.1 A on J301 / J321; pins 2 and 4 unconnected): `state/datasheets/connectors.md` records it as a decision; not re-checked.
- Whether CHG_OVP_MID is inside the real script's net list (class pattern overlap).

## 6. Scores

- Electrical correctness: 5 / 10. Nets are connected and the big pours are sound, but the Pi buck's power pins and the charger's link to Q108 are wired like signals.
- Protection and safety: 6 / 10. Fuses, TVS and ideal diodes sit in the right order; several single sub-0.5 mm links sit in series with them; one sense tap can allow under 1 A of pack-to-pack back-feed at the corner.
- Thermal: 5 / 10. No thermal vias under any FET; copper losses of 0.4 to 1.1 W per path are missing from thermal.md; nothing is shown to exceed a limit at firmware-ceiling currents.
- Manufacturability: 7 / 10 (this domain only). Solid pads, thermals only on plane pins; 0.29 mm features in 2 oz power paths leave no etch margin.
- Testability and bring-up: 6 / 10. The bench list in AUDIT_PACK section 8 covers the right spots but would find M1 and M2 only after the boards exist.
- Documentation and traceability: 5 / 10. Currents and widths are well recorded; three RISKS "CLOSED" entries are wrong and the width calc is for another stackup.
- Schedule realism: 3 / 10. Four layout fixes and a checker fix stand between this board and an order placed today.

## 7. Coverage count

Path rows 42 (26 PASS, 14 FAIL, 1 UNVERIFIED, 1 N/A); d099 comparison rows 8 (7 FAIL, 1 UNVERIFIED); FET / diode / shunt rows 13 (11 PASS, 2 UNVERIFIED); sense rows 9 (6 PASS, 1 FAIL, 1 UNVERIFIED, 1 N/A; a tap that passes with the m7 pair-routing note is counted PASS); section C rows 12 (7 PASS, 3 FAIL, 2 N/A; the dock R row is counted FAIL); online checklist 17 (6 PASS, 8 FAIL, 1 UNVERIFIED, 2 N/A). Total 101 items: 56 PASS, 33 FAIL, 6 UNVERIFIED, 6 N/A.
