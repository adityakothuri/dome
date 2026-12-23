# L1_layout_power, run 1: power layout, current paths, thermal, stack-up

Reviewer: independent layout reviewer (L1). Board file read-only: `kicad/dome-a-core/dome-a-core.kicad_pcb`.
No kicad-cli, no Copper. State/CRITIC, AUDIT_REPORT and other reviews not read. DECISIONS.md read only for D-097
(layer count) and D-102 e (accepted necks), to quote the designer's reasons.

Tools (all run from the repo root; outputs cited by tag and line):

| script | what | output |
|---|---|---|
| `audit/tools/layout_L1_export.py` (kipython) | board geometry to `audit/tools/_L1_cache/geom.json` (pads as copper polygons, tracks, vias, filled zones, stack-up) | cache |
| `audit/tools/l1_geom.py`, `audit/tools/l1_solve.py` | geometry helpers; DC conduction solver on rasterised copper of every layer with via barrels (18 um wall), neck sweep, local thermal bound | library |
| `audit/tools/layout_L1.py` | sections A stack-up, B hot loops, C switch nodes, D gate drive, E sense / Kelvin, F exposed pads, H plane continuity, J layer counterfactual, K pin gaps / reliefs | `audit/tools/layout_L1_out.txt` |
| `audit/tools/layout_L1_paths.py` | section G: 45 current paths incl. 3 GND cases, design currents from `state/intent_netlist.yaml` `i` | `audit/tools/layout_L1_paths_out.txt` |
| `audit/tools/calcs_L1_layout_power.py` | losses, IPC table, via capacity, box model, fuse, FB drop | `audit/tools/calcs_L1_layout_power_out.txt` |

Model limits stated once: IPC-2152 charts are not on file, so capacities use the IPC-2221B closed form at dT 20 K
(45 C box air, 65 C copper) with the correct k per layer, plus a "cons" column with the inner k on every layer
(paths_out lines 3-7, calcs C-01). IPC long-trace numbers are pessimistic for necks a few tenths of a mm long; the
local thermal number (net copper sinking through FR-4 to an isothermal GND plane, no convection) is optimistic. A
FAIL in the first with a rise of several K in the second is a finding to be settled on the bench, not a proof of
damage. Copper thickness is taken from the file: outer 70 um, inner 15.2 um (A-02).

## 1 Scope

Block L1_layout_power: stack-up and layer count; BQ25756 four-switch stage (U101, Q101-Q104, L101, C101-C112,
C122-C127, C156-C160, R101, R102, sense filters); TPS56837 Pi buck (U1001, L1001, C1002-C1016); every high-current
path (PV in, charger, CHG_BUS, four packs/docks to BAT_BANK, R501, VBAT_SYS, Pi 5 V, Starlink, GND); thermal of the
stage, buck, ideal-diode FETs, shunts, BTG7016A (U1201); ground continuity under fast nets.
Out of scope: schematic values, firmware, enclosure CAD (only used for the BLIND list).

## 2 Pin tables (layout requirements only; electrical function is other blocks' job)

### U101 BQ25756 (TQFN-36 + EP). Pin names: bq25756.pdf p.3-5 (txt lines 183-322). Layout rules: p.71-72 Table 9-1 (txt 4487-4590).

| pin | name | net (board) | layout requirement | verdict | citation |
|---|---|---|---|---|---|
| 1 | SCL | CHG_SCL | none specific | OK | H-01 line 189 (33/164 samples over via antipads near U101, plane otherwise under) |
| 2 | SDA | CHG_SDA | none specific | OK | H-01 line 188 |
| 3,4,5,6 | INT, STAT1, STAT2, PG | unconnected | n/a | OK | geom.json pad nets |
| 7 | CE | CHG_CE_PIN | DC | OK | K-01 (R142 8.72 mm, 48.2 mm routed) |
| 8 | TS | CHG_TS | DC divider | OK | K-01 (R171 5.30 mm) |
| 9 | ICHG | CHG_ICHG | resistor short GND return | OK | K-01 (R181 0.68 mm) |
| 10 | ILIM_HIZ | CHG_ILIM | resistor short GND return (p.72) | OK | K-01 R117 1.82 mm; F-02 R117.2 via 0.00 mm |
| 11 | FBG | CHG_FBG | divider bottom close | OK | K-01 R111.2 3.37 mm |
| 12 | FB | CHG_FB | top of divider at target regulation location (p.72) | SUSPECT | R110.1 on CHG_BAT at R102.2, 64.8 mohm before the pack (calcs C-13); L1-010 |
| 13 | SRN | CHG_SRN | Kelvin, differential pair, away from SW (p.72) | SUSPECT | Kelvin 0.0 % (E-04 line 153); F 2.9 mm + B.Cu 13.2 mm with no partner (E-03 line 149); C131 13.69 mm (K-01 line 216) |
| 14 | SRP | CHG_SRP | Kelvin to pad centre (p.72) | WRONG | sense point 2.331 mV off the shunt pad at 8.5 A = +5.5 % (E-04 line 152); L1-005 |
| 15,16 | NC | unconnected | float, not PGND (p.5) | OK | pad nets |
| 17, 22 | PGND | GND | tie to PGND / EP | OK | F-03 line 179: 0.40 mm to EP |
| 18 | SW2 | CHG_SW2 | small node, paired with HIDRV2 | SUSPECT | C-02 line 105: 120.7 mm2 incl. DNP D104, TP103, R136; L1-007 |
| 19 | HIDRV2 | CHG_HIDRV2 | minimise length, >= 20 mil, paired with SW2, not next to LODRV (p.71) | WRONG | D-01 line 120: 22.6 mm all < 0.508 mm; paired median 0.56 mm (D-02 line 134); L1-002 |
| 20 | BTST2 | CHG_BTST2 | BTST cap as close as possible (p.71) | SUSPECT | R130 1.39 mm; C119 SW side 5.91 mm from pin 18 over a 43.2 mm SW2 pin trace (K-01 line 230) |
| 21 | LODRV2 | CHG_LODRV2 | minimise length, >= 20 mil, GND plane close (p.71) | WRONG | D-01 line 121: 21.5 mm, 0.20-0.50 mm; D-04 line 137: plane under 62 %; L1-002 |
| 23 | DRV_SUP | CHG_DRV_SUP | cap as close as possible | OK | C121 1.30 mm (K-01); net 117 mm long (D-01 line 130) |
| 24 | REGN | CHG_REGN | cap close | OK | C120 1.50 mm (K-01) |
| 25 | LODRV1 | CHG_LODRV1 | as pin 21 | WRONG | D-01 line 119: 24.6 mm; D-04 line 136: plane 55 %; L1-002 |
| 26 | BTST1 | CHG_BTST1 | cap close | SUSPECT | R129 1.85 mm; C118 SW side 5.17 mm from pin 28 (K-01 line 229) |
| 27 | HIDRV1 | CHG_HIDRV1 | as pin 19 | WRONG | D-01 line 118: 19.4 mm all < 0.508 mm; L1-002 |
| 28 | SW1 | CHG_SW1 | small node, paired with HIDRV1 | SUSPECT | C-02 line 97: 137.4 mm2 incl. DNP D103 22.7 mm2 tab; L1-007 |
| 29 | ACN | CHG_ACN | Kelvin to pad centre, differential pair, away from SW | WRONG | sense via joined to the Q101 drain feed: -1.463 mV = -9.9 % (E-04 line 151); not paired (E-02 line 147); L1-005, L1-006 |
| 30 | ACP | CHG_ACP | as pin 29 | SUSPECT | Kelvin 0.0 % (E-04 line 150); not paired, gap up to 7.02 mm (E-02 line 146); L1-006 |
| 31 | NC | unconnected | float | OK | pad nets |
| 32, 33 | VAC | CHG_VACP | 1 uF to PGND close | OK | C113 1.12 mm, C114 0.54 mm (K-01) |
| 34 | ACUV | CHG_ACUV | divider, away from switching nodes (p.72) | OK | R107 7.82 mm; not in the nets under SW (C-03 lines 98, 106) |
| 35 | ACOV | CHG_ACOV | divider | SUSPECT | R108 8.98 mm; CHG_ACOV is routed under the CHG_SW1 copper on a lower layer (C-03 line 98; In1 GND between) |
| 36 | FSW_SYNC | CHG_FSW | resistor short GND return | OK | R118 1.63 mm, R118.2 GND via 1.56 mm (F-02 line 169) |
| 37 | EP | GND | vias star-connecting to PGND and ground plane (p.5) | OK | F-01 line 156: 16 x 0.3 mm vias to all six layers |

### U1001 TPS56837 (VQFN-10). Pins: tps56837.pdf p.3 (txt 174-193). Layout guidelines: p.23 items 1-14 (txt 1613-1634).

| pin | name | net | layout requirement | verdict | citation |
|---|---|---|---|---|---|
| 1 | EN | PI_5V_EN | none | OK | K-01 C1018 2.52 mm |
| 2 | FB | PI_FB | FB small, away from SW, separate VOUT path (items 9-11) | OK | R1003 2.92 mm; PI_FB not under PI_SW (C-03 line 109); 19/139 samples over antipads (H-01 line 196) |
| 3 | AGND | GND | AGND to PGND plane at a single point (p.3, item 13) | SUSPECT | F-04 line 180: pin shares the F.Cu GND pour with PGND; nearest via 2.81 mm; L1-012 |
| 4 | PG | PI_5V_PG | none | OK | R1008 3.76 mm |
| 5 | SS | PI_SS | SS away from SW (item 8) | OK | C1012 7.48 mm; PI_SS not under PI_SW (C-03 line 109) |
| 6 | SW | PI_SW | short and wide (item 6) | SUSPECT | 0.42 mm effective neck at (31.4,131.0) between VIN pad and BOOT parts (paths_out line 397); L1-011 |
| 7 | BOOT | PI_BOOT | cap BOOT-SW close | OK | R1006 0.56 mm |
| 8 | VIN | VBAT_SYS | input caps as close as possible (item 4), wide (item 2) | OK | C1010 0.51 mm, loop 3.1 mm2 (B-04 line 72, B-05 line 84); one via carries 3.04 A (paths_out line 390, L1-009) |
| 9 | PGND | GND | at least two vias for PGND pad (item 3) | SUSPECT | F-01 line 157: 0 vias in pad; GND vias 0.99 and 1.33 mm away; L1-012 |
| 10 | MODE | PI_MODE | resistor to AGND | OK | R1001 3.84 mm, R1001.2 to GND via 2.76 mm (F-02 line 178) |

### U1201 BTG7016A (PG-TSDSO-14 + EP). Pins: btg7016a-1epw.pdf p.7-8 (txt 366-415).

| pin | name | net | layout requirement | verdict | citation |
|---|---|---|---|---|---|
| EP | VS | VBAT_SYS | supply; heat path | OK | F-01 line 159: 6 plated holes, all layers |
| 1 | GND | SL_DGND | logic ground | OK | pad net |
| 2,3,4,5,7 | IN, DEN, IS, I2t, OCT | SL_IN, SL_DENP, SL_IS, SL_I2T, SL_OCT | none in this block | UNVERIFIABLE | not examined (signal block) |
| 6 | IDL | unconnected | may be left open (p.7) | OK | pad net |
| 8-10, 12-14 | OUT | SL_VIN (all six) | all OUT pins tied, traces sized for max current (p.8 note 1) | OK | path SL_VIN margin 1.66 (paths_out line 529) |
| 11 | NC | unconnected | not bonded | OK | pad net |

## 3 Findings

Severity counts: BLOCKER 0, MAJOR 3, MINOR 12, NIT 1.

### L1_layout_power-001
- Severity: MAJOR
- Block / sheet / refs: packs and docks, pack-side nets PK_A1 (F301, Q305, Q306, Q308), PK_A2 (F321, Q325, Q326, Q328), P1_PK (F401, Q403, Q404, Q408), P2_PK (F431, Q433, Q434, Q438)
- Fact: at the 12.6 A design current (intent_netlist `i`) the discharge current from the fuse to the two LM74800 FET sources passes an F.Cu neck of effective width 0.43 / 0.56 / 0.51 / 0.37 mm (2 oz). Copper loss in the net 1.02 / 0.79 / 0.80 / 1.15 W; drop fuse-to-FET 83 / 66 / 65 / 92 mV; IPC-2221B margin 0.26 / 0.28 / 0.29 / 0.22; local rise lower bound 11.3 / 8.5 / 11.3 / 20.7 K (P2_PK at (48.4,57.5), next to F431). PK_A1 also pushes 1.52 A through a 0.43 mm In2 (15.2 um) track, margin 0.31; P1_PK 1.24 A through each of two vias. At 10 A (the fuse rating) the rises are 7.1 / 5.4 / 7.1 / 13.0 K; at a realistic 7.7 A one-pack night load 4.2 / 3.2 / 4.2 / 7.7 K.
- Conclusion: the four necks are the hottest copper on the board and the designer's acceptance basis in DECISIONS D-102 e ("about 0.1 W and a few kelvin each at 12.6 A") is contradicted by a factor of about 8 to 10 in loss. The heat sits beside the fuse holders: an LP-Mini fuse is temperature-rerated (littelfuse_lpmini_0891.pdf p.1 rerating curve, not read numerically), so the local heat lowers the current at which the pack fuse opens, on top of the box air (L1-003).
- Unknown: real temperature (the model is a lower bound for the neck and ignores the board mean rise); the fuse rerating factor at that temperature.
- Evidence: `audit/tools/layout_L1_paths_out.txt` lines 188-197, 239-247, 289-297, 340-348; `audit/tools/calcs_L1_layout_power_out.txt` C-12 lines 53-56; DECISIONS.md D-102 e (line 922).
- Fix: open each pour around the FET source pins and the fuse pad so that at least 2 mm of 2 oz copper (C-02: 3.25 mm for 12.6 A outer) joins them, or add a B.Cu copy of the pour with 6+ vias each side of the neck; drop the inner-layer PK tracks.
- Bench test: single pack, 10 A then 12.6 A DC load from VBAT_SYS for 30 min at 25 C, thermal camera on F301/F321/F401/F431 and the FET groups; pass if neck copper < 25 K over board mean and no fuse opens.

### L1_layout_power-002
- Severity: MAJOR
- Block / sheet / refs: charger bridge, U101 pins 19, 21, 25, 27; Q101-Q104; nets CHG_HIDRV1/2, CHG_LODRV1/2
- Fact: U101 sits 18.5-21.1 mm (straight line) from each FET gate (D-05 lines 138-141). Gate tracks: HIDRV1 19.4 mm, LODRV1 24.6 mm, HIDRV2 22.6 mm, LODRV2 21.5 mm, all of it narrower than 0.508 mm (0.20-0.50 mm), two vias each, LODRV on F.Cu and In2 (D-01 lines 118-121). LODRV F.Cu track has the In1 plane under 55 % / 62 % of its length (D-04 lines 136-137), the rest over via antipads. TI asks: "Minimize gate drive length and aim for at least 20-mil gate drive trace width", ground plane close to LODRV (bq25756.pdf p.71 Table 9-1, txt 4525-4540; repeated p.72 txt 4587). The TI EVM places the IC between the FETs (bq25756evm_ug.pdf p.19-21).
- Conclusion: the gate loops are about 20 mm long instead of a few mm; every gate is driven through a long loop whose inductance is BLIND (not extracted) at a 3.4 ohm / 1.0 ohm driver (bq25756.pdf p.12, txt 812-840). Expected effects: slower edges (computed turn-on 19.6 ns at Qgd 8 nC, 0.93 W switching loss in Q101, calcs C-05 line 12), gate ringing, and dv/dt-induced turn-on of the low-side FETs (Crss 16 pF typ, bsc070n10ls5.pdf p.4). Shoot-through margin cannot be shown from layout.
- Unknown: actual gate-loop inductance; whether the BQ25756 dead time covers the slower edges.
- Evidence: `audit/tools/layout_L1_out.txt` lines 118-141, 184-187; calcs C-05.
- Fix: before order: move U101 to sit between Q101/Q102 and Q103/Q104 (EVM arrangement) or at least route each HIDRV/SW and LODRV/PGND pair at >= 0.5 mm on F.Cu over unbroken In1; if no re-placement, add gate resistor footprints at the FET gates for damping tuning.
- Bench test: scope Vgs of Q102 and Q103 (low-side, differential probe at the FET pins) and SW1/SW2 at 36 V in, 8.4 A charge; pass if no Vgs bump above 1.1 V (BSC070N10LS5 VGS(th) min, p.4) during the high-side turn-on and SW overshoot < 80 V (80 % of the 100 V V(BR)DSS, bsc070n10ls5.pdf p.4).

### L1_layout_power-003
- Severity: MAJOR
- Block / sheet / refs: whole board in the sealed box
- Fact: computed board dissipation: noon worst (charger 8.44 A, charge path to one pack, Pi 5 A, dish 5 A) 11.8 W; night worst (12.6 A from one pack) 9.7 W; night typical 1.5 W (calcs C-05 to C-08). The charger stage alone is 5.30 W (95.8 %, consistent with bq25756.pdf p.15 Fig 5-1 read as about 96 %); the charge path (two back-to-back ideal-diode pairs, shunt, fuse, copper) another 4.68 W. With natural convection plus radiation h = 6 to 10 W/m2K (ASSUMED) on both faces of the 21687 mm2 board, the board mean sits 27-45 K above box air at noon worst, 22-37 K at night worst, 4-6 K typical (C-09 lines 36-41). Part estimates before the board term: Q104 (held on in buck mode, 0.85 W, no vias in its tab) +35 K, Q108/Q109 +29 K each, U1001 at 5 A +28 K, BTG7016A at 6.7 A +52 K (C-10 lines 42-47).
- Conclusion: in 45 C box air the board would sit at 72-90 C at the noon worst case, above the 65 C copper / 70 C CSS2H terminal limit that every current check in this block (and the designer's trace_widths) is based on. Whether this happens depends on box air temperature, which is itself raised by these watts and the packs: UNKNOWN. The datasheet thermal figures used (TPS56837 30 K/W on a 2-1-1-2 oz EVM, tps56837.pdf p.5 / p.23 item 1; BTG7016A 34.8 K/W on a 2s2p board with 35 um inner layers, btg7016a-1epw.pdf p.12) are better than this board's 15.2 um inner copper allows.
- Unknown: enclosure air temperature with 10-12 W inside; real h; whether the dish and Pi run at full load during peak charge.
- Evidence: `audit/tools/calcs_L1_layout_power_out.txt` lines 10-47.
- Fix: cap the charge current in firmware to what the box can shed (conduction losses scale with I squared: 5 A instead of 8.44 A cuts them by 65 %, switching loss by 41 %), or add copper/thermal vias under Q101-Q104, Q108/Q109 and spread the stage; decide with the soak test below.
- Bench test: assembled board in the closed box at 45 C chamber (or 25 C room + offset), 8.4 A charge + Pi stress + 5 A dish load for 2 h; thermocouples on L101, Q104, Q108, U1001, U1201, F301, board centre and box air. Pass if all < 70 C at the 45 C equivalent.

### L1_layout_power-004
- Severity: MINOR
- Block / sheet / refs: charger bridge hot loops, C108-C112, C156-C159, C122-C126, Q101-Q104
- Fact: buck input loop area through the smallest cap C112 (100 nF 0603) 43.2 mm2; through the 2.2 uF caps 56-81 mm2 (B-02 lines 44-61). Boost output loop C126 34.7 mm2, 10 uF caps 44-76 mm2 (B-03 lines 62-71). In1 GND under 97-99 % of every loop. Polymer bulk caps 14-25 mm from the FETs (B-06 lines 87-90). Q101 rotated 180 places its gate pin and R131 between the Q101 source pins and the Q102 drain tab, so the HS-to-LS connection inside the loop is a strip of effective width 0.57 mm carrying 8.2 A (IPC margin 0.44, 104 mW, paths_out lines 54-62).
- Conclusion: same-side placement and solid return plane meet TI p.71; loop area is not minimised (TI gives no number), and the 0.57 mm strip adds inductance inside the highest di/dt loop. Overshoot on SW1 is not provable from layout.
- Unknown: loop inductance; SW1 overshoot.
- Evidence: `audit/tools/layout_L1_out.txt` lines 44-71, 87-90; paths_out lines 54-62.
- Fix: rotate Q101 so its source pins face Q102's drain tab (as Q103/Q104 mirrored pair), widen the strip to the full source-pin width.
- Bench test: SW1 and SW2 with a tip-and-barrel probe at 36 V and at PV max Voc, 8.4 A; record overshoot and ring frequency.

### L1_layout_power-005
- Severity: MINOR
- Block / sheet / refs: R101 (2 mohm input shunt), R104 / CHG_ACN; R102 (5 mohm charge shunt), R105 / CHG_SRP
- Fact: DC solve at 7.4 A puts the ACN sense point 1.463 mV below the R101.2 pad (-9.9 % of the 14.8 mV shunt drop): the sense via at (193.61,55.45) is tied by a 0.3 mm F.Cu track to the Q101 drain feed at (192.21,55.45) as well as to R101.2. At 8.5 A the SRP sense point sits 2.331 mV above R102.1 (+5.5 % of 42.5 mV): the R105 chain touches the CHG_OUT pour near Q104 / D104 / TP104 instead of the R102 pad. ACP (R103) and SRN (R106) taps are clean (0.0 %). TI: "Use Kelvin-sensing technique" (bq25756.pdf p.72, txt 4562-4565).
- Conclusion: the input current reads about 10 % high (input current limit acts 10 % early, IBUS ADC high) and the charge current regulates about 5 % low; both errors drift with copper temperature (0.39 %/K). Safe direction, but the set points are off.
- Unknown: none beyond the bench check.
- Evidence: `audit/tools/layout_L1_out.txt` lines 150-153; calcs C-11 lines 48-49.
- Fix: cut the extra joins so each sense track leaves its shunt pad on the pad's inner edge only; or correct ICHG / IAC limits in the Pi's charger configuration by the measured factor.
- Bench test: 4-wire DMM across R101 and R102 pads vs the charger's ADC (IAC, ICHG) at 2, 5, 8 A.

### L1_layout_power-006
- Severity: MINOR
- Block / sheet / refs: CHG_ACP, CHG_ACN (after R103/R104), CHG_SRN; C116, C117, C131
- Fact: filtered ACP/ACN are not routed as a pair: median gap 1.1-1.6 mm, up to 7.02 mm, ACN changes to B.Cu where ACP is absent (E-02 lines 146-147); SRN runs 13.2 mm on B.Cu with no partner (E-03 line 149). Plan distance from ACP/ACN to SW1/SW2 copper on some layer 0.00 mm (E-01 lines 142-143; In1 or In4 GND lies between). 109/339 and 134/339 samples of ACP/ACN sit over plane voids near U101 (H-01 lines 194-195). The optional common-mode caps are far from the pins: C116 9.90 mm, C117 8.34 mm, C131 13.69 mm (K-01 lines 211, 212, 216). TI: route as differential pairs, away from switching nodes; lowest-value caps closest (p.72).
- Conclusion: the 0.47 uF differential cap C115 is at the pins (0.55 / 1.23 mm), which limits the damage; common-mode noise pickup on 15-43 mV signals remains possible.
- Unknown: ripple at the pins.
- Evidence: as cited.
- Fix: route ACP/ACN and SRP/SRN side by side on one layer over In1; move C116/C117/C131 to the pins or DNP them.
- Bench test: scope ACP-ACN at the IC pins (differential probe) at full charge; compare charge-current ripple with and without C116/C117 fitted.

### L1_layout_power-007
- Severity: MINOR
- Block / sheet / refs: CHG_SW1 / CHG_SW2; D103, D104 (Schottky, 22.7 mm2 tabs), TP102, TP103, R135/C132, R136/C133 (placeholder snubbers)
- Fact: CHG_SW1 copper 137.4 mm2 (F.Cu 123.3, B.Cu 9.6); CHG_SW2 120.7 mm2 (C-01/C-02 lines 91-105). The nodes include the D103 cathode tab (22.7 mm2) and D104 pads, test-point strips and snubber pads (C-04 lines 110-117). Nets on lower layers under SW1: ACOV, ACUV, DRV_SUP, HIDRV1, LODRV1, CHG_VIN, PV_POS; under SW2: CHG_BAT, BST_A, DRV_SUP, HIDRV2, LODRV2, CHG_OUT, REGN, ICHG_A_EN (C-03 lines 98, 106; In1 GND between, 2.3-3.9 mm2 of the node not over In1, H-02 lines 197-198).
- Conclusion: TI asks for small switch nodes (p.71); the extra copper adds capacitance and radiating area. Shielded by In1 for most of it.
- Unknown: EMI level.
- Evidence: as cited.
- Fix: if D103/D104 stay DNP, shrink their tabs to the minimum or remove the footprints; take TP102/TP103 off the long strip.
- Bench test: near-field probe scan over the charger at full charge.

### L1_layout_power-008
- Severity: MINOR
- Block / sheet / refs: vias of CHG_LINK (132.75,52.52), VBAT_SYS (32.75,127.85), BAT_BANK (100.65,37.57), GND near Q201 (208.09,145.65)
- Fact: the solver puts 3.65 A, 3.04 A, 2.48 A and 2.54 A in one 0.3 mm via; segments > 1 A: CHG_LINK 5, VBAT_SYS 4, BAT_BANK from P1 10, GND charging 4 (paths_out lines 123, 390, 328 and the GND charging case at line 474 ff.). One 0.3 mm via with 18 um wall: 0.018 mm2 barrel, 1.0 A by IPC-2221B at 20 K, 1.77 mohm (calcs C-03, C-04); TI: 1 to 2 A per 10-mil via at 1 oz (bq25756.pdf p.71, txt 4510).
- Conclusion: these vias run 1.5-3.6 times the TI rule of thumb; loss per via 16-24 mW, so the risk is barrel heating and long-term cracking, not drop.
- Unknown: real plating thickness (JLC average, not minimum).
- Evidence: as cited.
- Fix: add 3-4 vias beside each listed via, or move the transition into a pour region with a via field.
- Bench test: covered by L1-003 thermal imaging (look for hot spots at the listed coordinates).

### L1_layout_power-009
- Severity: MINOR
- Block / sheet / refs: other power pours under margin: VBAT_SYS (R501 to U1201/U1001), BAT_BANK, CHG_LINK, CHG_BAT, PV_POS, CHG_SW2, P1/P2_CHG_IN
- Fact: worst IPC-2221B margins: BAT_BANK from P1 0.42 (F.Cu 0.98 mm at (100.2,37.4)), from P2 0.54, CHG_LINK B.Cu 0.68 (0.80 mm carrying 6.74 A), VBAT_SYS 0.75 (F.Cu 2.19 mm, 1.20 W, R501.2 132 mV above U1001.8, local 10.9 K at (106.5,56.7)), CHG_BAT 0.76, P1_CHG_IN 0.66, P2_CHG_IN 0.73, CHG_SW2 0.84, PV_POS 0.89 (paths_out summary lines 487-533). At 10 A VBAT_SYS reaches 0.94 and BAT_BANK 0.53 (C-12).
- Conclusion: none of these is as hot as L1-001; they add to the board heat (L1-003). The 132 mV VBAT_SYS drop at 12.6 A is 1 % of a 12.8 V pack: harmless electrically.
- Unknown: as L1-003.
- Evidence: as cited.
- Fix: widen where the pour narrows; not needed if L1-003 soak passes.
- Bench test: L1-003.

### L1_layout_power-010
- Severity: MINOR
- Block / sheet / refs: R110 (FB top, 249k), R102, JP101, Q108/Q109, R317, Q307/Q308, F301
- Fact: R110.1 is on CHG_BAT at R102.2 (E-05/E-06 lines 154-155). Between that point and pack A1: 64.8 mohm (JP101, two ideal-diode pairs, R317, fuse, copper) = 551 mV at 8.5 A, 259 mV at 4 A, 65 mV at 1 A (calcs C-13). TI: "Route the top of the divider point to the target regulation location" (bq25756.pdf p.72, txt 4568-4571).
- Conclusion: the pack sees up to 0.55 V less than the regulation set point during constant current; CV is reached early and the charge tapers longer. Safe direction (no overcharge); one FB cannot sense four packs, so the drop has to be handled in the set point.
- Unknown: whether the VREG set point in the Pi's charger config already allows for this.
- Evidence: as cited.
- Fix: document the drop; if the full charge is short, raise VREG by the drop at termination current (65 mV at 1 A), not at 8.5 A.
- Bench test: pack terminal voltage vs CHG_BAT at 8.5, 4 and 1 A during a charge.

### L1_layout_power-011
- Severity: MINOR
- Block / sheet / refs: U1001 pin 6 SW, R1006 / C1011 (BOOT), L1001
- Fact: PI_SW F.Cu effective width 0.42 mm at (31.4,131.0), between the VIN pad 8 and the BOOT parts; 9.8 A (TPS56837 valley-limit design current) gives margin 0.29, 200 mW, 10.7 K local (paths_out lines 392-400); at the 5 A Pi load margin 0.57, 52 mW, 2.8 K (C-12). TI: "Keep the SW trace as physically short and wide as practical" (tps56837.pdf p.23 item 6). Designer accepted 0.40 mm ("U1001 pin 6 is a 0.25 mm pad", D-102 e).
- Conclusion: the neck is set by where R1006/C1011 sit, not only by the pin; at the real 5 A load it is warm, not dangerous.
- Unknown: none.
- Evidence: as cited.
- Fix: move R1006/C1011 off the SW copper side so the SW pour widens right at pin 6.
- Bench test: thermal camera on U1001 / L1001 at 5 A Pi load (stress-ng plus USB load).

### L1_layout_power-012
- Severity: MINOR
- Block / sheet / refs: U1001 pins 3 (AGND) and 9 (PGND)
- Fact: PGND pad 9: no via in the pad; nearest GND vias 0.99 mm and 1.33 mm away through the F.Cu pour (F-01 line 157, F-04 line 181). AGND pin 3 sits on the same F.Cu GND pour as PGND, nearest via 2.81 mm. TI: "Put at least two vias for PGND pad" (p.23 item 3); AGND to PGND plane at a single point (p.3 pin 3, p.23 item 13). EVM thermal figure 30 K/W is for 2-1-1-2 oz (p.23 item 1); this board's inner layers are 15.2 um.
- Conclusion: heat and return current leave the IC through the F.Cu pour first; junction rise at 5 A estimated +28 K on TI's board (C-10 line 45), worse here by an unknown amount.
- Unknown: real RthJA on this stack.
- Evidence: as cited.
- Fix: add two vias inside or touching the PGND pad (POFV is in the order, D-097 a).
- Bench test: U1001 case temperature at 5 A for 30 min (L1-011 test).

### L1_layout_power-013
- Severity: MINOR
- Block / sheet / refs: Q101-Q104 drain tabs, Q306, Q1001; Q305
- Fact: no thermal vias in the drain tabs of Q101, Q102, Q103, Q104, Q306, Q1001; Q305 has one (F-01 lines 161-167). Q104 is held on during buck-mode charging: 0.85 W (C-05 line 11), +35 K by a 650 mm2 2 oz RthJA proxy (C-10 line 42).
- Conclusion: heat spreads only through the F.Cu pour; the inner planes (0.21 mm below) are not used.
- Unknown: BSC070N10LS5 RthJA on this pour (not read).
- Evidence: as cited.
- Fix: add 4-6 filled vias into each drain tab (POFV is already ordered) where the tab net allows (not SW nodes Q102/Q103 if the SW area must stay small).
- Bench test: L1-003.

### L1_layout_power-014
- Severity: MINOR
- Block / sheet / refs: J301.1, J321.1, J401.1, J431.1, J1201.1 (pack/dish minus THT pins)
- Fact: no F.Cu or B.Cu GND copper reaches these pins; on In1 and In4 they join the plane through thermal-relief spokes of 3.23 mm total width per layer (J1201.1: 2.42 mm) (K-02 lines 240-259). The GND discharge case returns 6.3 A per layer through them; spoke neck margin 0.33 (paths_out lines 452-461, short spokes, about 2 mW each). The designer's own rule (state/calcs/layer_count.md, rule 4) is a solid inner connection for these pins.
- Conclusion: electrically small loss; the relief limits heat sinking of the connector pin and contradicts the stated rule.
- Unknown: connector pin temperature at 12.6 A.
- Evidence: as cited.
- Fix: set the zone connection of these pads to solid (pad override), add F.Cu/B.Cu GND copper to the pins.
- Bench test: L1-001 test, camera on the pack connectors.

### L1_layout_power-015
- Severity: MINOR
- Block / sheet / refs: U1201 BTG7016A
- Fact: at its 6.7 A design current and 33 mohm (max at 150 C) the switch dissipates 1.48 W; with the datasheet's 34.8 K/W (2s2p with 35 um inner layers and a via array) the junction is 52 K over local air (C-10 line 47). The board's EP has 6 plated holes into 15.2 um inner planes.
- Conclusion: at 45 C air plus board heating (L1-003) the switch is near its own over-temperature protection at the design current; at the 5 A Starlink figure (FACTS F9) about 0.7 W, comfortable.
- Unknown: real RthJA; Starlink current profile.
- Evidence: as cited.
- Fix: none in copper beyond the B.Cu VBAT_SYS pour already there; keep the OCT threshold at the 5 A need, not 6.7 A.
- Bench test: U1201 case temperature at 5 A and 6.7 A load, 30 min.

### L1_layout_power-016
- Severity: NIT
- Block / sheet / refs: stack-up
- Fact: the .kicad_pcb stack-up gives inner copper 0.0152 mm (A-02, A-03 lines 13-14); ORDER_NOTES and the brief quote 0.5 oz as 0.0175 mm. DECISIONS D-097 a records 0.0152.
- Conclusion: the documents disagree; every inner-layer number in this review uses 15.2 um (the thinner).
- Fix: state 0.5 oz = 15.2 um finished (JLC) in ORDER_NOTES.
- Bench test: none.

### Checked and clean
- All BQ25756 and TPS56837 power parts on F.Cu, same side (B-01 lines 36-43; TI p.71).
- In1 GND under 97-100 % of every hot loop and switch node (B-02/B-03/B-04, H-02).
- TPS56837 input loop with C1010 3.1 mm2, 0.51 mm from VIN (B-04 line 72, B-05 line 84).
- U101 exposed pad: 16 vias to all layers; PGND pins 0.40 mm from EP (F-01 line 156, F-03 line 179).
- HIDRV routed beside its SW trace (median 0.50 / 0.56 mm) and kept 0.64 / 0.70 mm from LODRV with 1.2 / 0.5 mm parallel run (D-02, D-03 lines 132-135).
- USB pair AM_DP/AM_DM: 0 of 575 samples over a plane void (H-01 lines 182-183).
- In1/In4 GND 93 % of the board each; largest real voids about 20 mm2 around THT parts (H-03 lines 200-201; the 308.9 mm2 entry is the edge pull-back ring).
- PV input, charger input/output, CHG_BUS legs, BATA*/P*_PORT, +5V_PI, SL_VIN/SL_OUT paths: IPC margin >= 0.84 (summary lines 487-533).

## 3a Layer count (FACTS F12: 6 layers)

What each layer carries (A-05 to A-08, lines 16-35): F.Cu all parts plus 5215 mm2 of power pours in 37 nets; In1 and In4 solid GND (20144 / 20178 mm2, 93 % each, no tracks); In2 383 signal segments, 2508 mm, 67 nets; In3 327 segments, 819 mm, 59 nets; B.Cu 2730 mm2 of power pours (CHG_BUS 1000 mm2, BAT_BANK, VBAT_SYS, CHG_LINK, +5V_PI, PV) plus 1694 mm of tracks. On 4 layers (drop In3 and In4, the pre-D-097 stack): In3's 819 mm in 59 nets has to go somewhere, and it cannot: 96 net pairs of In2 and In3 tracks overlap in plan (J-01 line 202) and 77 pairs would cross B.Cu copper if moved there (J-02 line 203); the GND return also loses half its plane (the discharge case puts 6.3 A on each of In1 and In4, paths_out line 457-458). On 2 layers: there is no reference plane under the switch nodes and hot loops (In1 is under 96-100 % of them today), TPS56837 asks for a four-layer board (p.23 item 1), and In2 alone (2508 mm) would cross F.Cu copper in 381 net pairs (J-03 line 204). Conclusion: with this placement and the fixed board size, 4 layers would fail to route and 2 layers would fail both routing and the converter layout rules; 6 is justified. Not shown: that a re-placement could not route on 4 layers (UNKNOWN, not attempted).

## 4 Coverage vs error classes

| class | status | reason |
|---|---|---|
| wrong pinout | PARTIAL | power-pin nets of U101/U1001/U1201 read from the board and matched to the datasheet pin tables (section 2); signal pins left to other blocks |
| wrong footprint / package | PARTIAL | pads used as copper polygons; pad sizes not compared to land patterns |
| voltage domain mismatch | BLIND | not a layout question; other blocks |
| abs-max violation | PARTIAL | SW overshoot not provable from layout (L1-002, L1-004 bench tests) |
| missing pull-up / pull-down | BLIND | other blocks |
| wrong power-up default | BLIND | other blocks |
| sequencing | BLIND | other blocks |
| back-powering | BLIND | other blocks |
| current / thermal overload | COVERED (copper, vias) / PARTIAL (parts, box) | DC solve of 45 paths; losses and box model use ASSUMED h and RthJA proxies (L1-001, L1-003, L1-008, L1-013, L1-015) |
| missing protection | PARTIAL | fuse vs 12.6 A noted (calcs C-12: 126 % of a 10 A LP-Mini, fuse bounds sustained current); protection logic is another block |
| power budget overrun | PARTIAL | board dissipation computed (L1-003); system budget is another block |
| I2C address collision | BLIND | other block |
| connector mirror | BLIND | other block |
| mechanical mismatch | BLIND | enclosure air path and board mounting not modelled |
| missing test access | PARTIAL | TP102/TP103/TP104 exist on SW and CHG_OUT; no Kelvin test pads at R101/R102 (L1-005 bench test probes the pads) |

## 5 Bench tests for BLIND / unproven items

1. Pack neck soak (L1-001, L1-014): one pack, 10 A then 12.6 A from VBAT_SYS, 30 min, thermal camera on the four fuse/FET areas and pack connectors.
2. Gate drive and SW ringing (L1-002, L1-004): Vgs of Q102/Q103 at the FET pins, SW1/SW2 at 36 V and PV max Voc, 8.4 A charge.
3. Sealed-box soak (L1-003, L1-009, L1-013, L1-015): full noon load in the closed box at 45 C equivalent, 2 h, thermocouples on L101, Q104, Q108, U1001, U1201, F301, board centre, box air; pass < 70 C.
4. Current-sense accuracy (L1-005): 4-wire across R101/R102 vs charger ADC at 2, 5, 8 A.
5. Sense ripple (L1-006): differential probe at ACP-ACN pins at full charge.
6. Charge-path drop (L1-010): pack terminal vs CHG_BAT at 8.5, 4, 1 A.
7. Pi buck (L1-011, L1-012): U1001/L1001 temperature at 5 A Pi load, 30 min.
8. Starlink switch (L1-015): U1201 case temperature at 5 A and 6.7 A.
9. Near-field EMI scan over the charger (L1-007).
