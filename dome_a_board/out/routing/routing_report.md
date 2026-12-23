# Dome A core: signal routing, GND stitching, silkscreen (routing session 2, 10 Dec 2026)

Board `kicad/dome-a-core/dome-a-core.kicad_pcb`. Start: commit 67af1e2 (power + Kelvin routed, 0 DRC errors, 381 unconnected).
End: commit ae3f66c (+ this report). Gates released (D-084); decisions D-086 (method), D-087 (U101 bottom-row nudge).

## Result (kicad-cli `drc/s14_signals_final.json`, zones refilled; Copper verify(drc) agrees)

| | start | end |
|---|---|---|
| DRC errors | 0 | **0** |
| schematic parity | 0 | **0** |
| unconnected (KiCad connectivity) | 381 | **197** (109 nets; GND 40) |
| silkscreen warnings (true count, see note) | 405+ (capped at 199 per type) | **171** (98 silk_over_copper, 72 silk_overlap, 1 silk_edge) |
| other warnings | 3 isolated_copper | 23 track_dangling, 4 via_dangling, 2 hole_to_hole (co-located same-spot vias), 1 isolated_copper |

**The board is NOT complete: 197 connections are still open.** It is DRC-clean and every power pour is as whole as it
was at 67af1e2 (checked per net after every import, see method 3).

Note: kicad-cli reports at most 199 violations per type; the 405 silk warnings of the placement session were a capped figure.

## Method

1. **GND stitching** (`scripts/gnd_stitch.py`): 0.85 / 0.3 vias inside every F.Cu / B.Cu GND pour island (0.2 mm inside
   the island, 0.3 mm from any pad, 0.35 mm from other-net fills on every layer, 3 mm pitch): 17 vias in 8 islands
   (16 islands had no legal spot; they were already joined to In1 by the floorplan via fields). Closed 3 GND pads.
2. **Freerouting 1.9.0** (Java 17; 2.4.1 needs Java 25, which is in `~/.local/share/freerouting/java`, but ran 17 min per
   pass and was stopped) on a DSN from `scripts/fr_export.py`: existing copper fixed; F.Cu / In2 / B.Cu zones exported
   as their real fills (grown by zone clearance - 0.16 mm), also written as keepouts (Freerouting 1.9 otherwise routes
   other nets straight through a plane); In1 a power (plane) layer; classes PV w 0.3 / c 1.0 (D-054 maximum, stricter
   than the D-079 exemptions), Power w 0.4, gate drive w 0.3, signals w 0.2, all c 0.16; vias 0.85 / 0.3 (D-031);
   optimizer off (`-mt 0`; `-mt 1` runs an endless optimizer). Three runs (10 / 10 / 6 passes, about 40 min each).
   Freerouting 1.9 shows a modal dialog and stalls on co-located vias in the DSN: remove duplicate vias first.
3. **Import + pour guard** (`scripts/fr_import.py`, `scripts/fr_pour_guard.py`): the session is imported onto the board
   keeping every existing item; kicad-cli refills; any pour net whose unconnected count rose is checked: the copper
   the refill took away (> 0.02 mm2) is compared with the new items, and every new item of a net that touches it is
   removed. Repeated until no net is worse than before the import. Kept: 516 + 448 + 285 items of 3 runs.
4. **route_astar** (`scripts/route_astar.py`, jobs from `scripts/jobs_from_drc.py`): the switching-loop links and two
   passes over the Freerouting leftovers (0.1 mm grid / 0.2 mm, then 0.05 mm grid / 0.15 mm signals, GND pours
   allowed to refill around new copper). Its PV clearance now honours D-054's Power / Stage exemption (0.6 mm there,
   1.0 mm to signals). About 75 links.
5. **Silkscreen** (`scripts/silk_refs.py`, 6 passes): references named in a silk DRC violation moved to the nearest
   clear spot within 4.5 mm (7 mm for parts that must stay visible), shrunk to 0.8 / 0.15 mm (JLC minimum) where
   needed, hidden on plain R / C / JP only when no spot exists (about 130 R / C references hidden, list in
   `silk_refs_log.txt`). Connectors, test points, LEDs, diodes, fuses, ICs and transistors keep a visible reference.
   32 references still in a warning, all on that keep-visible list (D110-D112, Q110-Q117, Q405, TP104-TP121,
   TP436, TP1004, U101, U102, U104, U106, U1001, U1002) or C1009 / C1010 / C116 (script and KiCad disagree on them).

## Layer use
- F.Cu: power pours (unchanged), short signal links, switching-loop links. In1.Cu: one GND plane; renders show it
  whole, perforated only by via clearances (no split under either switching stage). In2.Cu: most autorouted signals
  (long 45-degree runs, Freerouting) and the Kelvin pairs. B.Cu: power corridors (unchanged) and some signals; large
  free areas remain on B.Cu.

## Compromises
- **D-087 placement nudge:** C120 / R129 / R108 / C118 / C119 moved +1.0 mm, C121 / R130 +0.8 mm (down, away from U101)
  so the U101 bottom-row pins can escape. 0 courtyard overlaps after.
- Gate drive at 0.25-0.3 mm, not TI's 20 mil, where it leaves U101's 0.5 mm pitch pins. LODRV2 to R133 is 17.9 mm
  (F.Cu + In2, 2 vias): the gate resistors sit at the FETs, 18-21 mm from U101, by the placement plan.
- Signal tracks 0.15 mm in pass 2 of route_astar (5.6 minimum; Freerouting copper is 0.2 mm).
- Pours lose small slivers (< 0.2 mm2 each, near pads where a signal enters) to new copper; no pour split (checked).

## Still open (197 connections) and why
- **U101 pins 25 / 26 / 27 (LODRV1, BTST1, HIDRV1), HIDRV2, Q104_G:** the strip between the pin tips and C120 / R129 is
  1 mm; BTST1 / HIDRV1 are PV class and need 0.6 mm to REGN / LODRV1. Needs C120 / R129 re-placed by hand (KiCad):
  e.g. C120 rotated under pins 22-24, R129 right of pin 28. Without these the charger cannot switch.
- **GND 40:** SMD GND pads in dense IC fields (U101, U105, U304 / U324 / U407 / U437 pins 5 / 7, the Pi buck caps) with
  no legal 0.85 mm via spot within reach; and F.Cu GND islands. Needs hand dog-bones or a 0.6 / 0.3 via for GND only
  (D-031 says 0.85 for the 2 oz annular ring: a decision).
- **About 150 signal / feed links** spread over 105 nets (charger TS / ILIM / FB / I2C, pack and dock DDA / DDB / DC gate
  drives, Pi supply EN / FB / PG, Starlink sense): both routers fail at pin escape in the dense blocks, with free
  room on B.Cu and In2. Next: KiCad's interactive router by hand (push-and-shove), block by block, or Freerouting 2.x
  (Java 25 present) overnight with only these nets in the DSN.
- 23 dangling track stubs / 4 dangling vias / 2 co-located via pairs (159.14, 24.71) and (156.64, 33.79): left by
  rip-ups; harmless to DRC errors, clean up when routing by hand.
- IPC-2152 width check and JLC via plating still owed (power_report.md).

## Files
`drc/s14_signals_final.json` (final DRC), `gnd_stitch_log.txt`, `silk_refs_log.txt`, `astar_jobs_*.json`,
`astar_gate_result.jsonl`. Scripts: `fr_export.py`, `fr_import.py`, `fr_pour_guard.py`, `gnd_stitch.py`,
`jobs_from_drc.py`, `silk_refs.py`, `ratsnest.py` (unused: GetRatsnestForNet has no Python edges in 10.0.7).

# Session 3 (10 Dec 2026, D-088 / D-089 sync): 197 -> 174 unconnected, still 0 DRC errors

Start 3eee645 (197 unconnected, 109 nets). End: see git log (`out/routing/s15/s15_final.json`, kicad-cli, zones refilled,
--schematic-parity): **0 errors, parity 0, 174 unconnected in 101 nets (GND 35)**; warnings 108 silk_over_copper,
92 silk_overlap, 1 silk_edge_clearance, 3 isolated_copper; 0 track_dangling / via_dangling / hole_to_hole.
Copper verify(drc) agrees (0 / 174 / 0). Renders of F.Cu, In1, In2, B.Cu looked at: In1 one whole GND plane.
Parts count is now 449 (D-089 pcb_sync, +14 parts), so the 174 includes the new parts' links.

What was done (D-088 a-e, D-089 sync; DECISIONS D-088):
- U101 fan-out rule area + 0.15 mm D-088 rule (IPC-2221B B4 51-100 V 0.13 mm); LODRV1 / BTST1 / HIDRV1 / HIDRV2 /
  Q104_G / DRV_SUP-C121 routed; SW1 pin 28, SW2 pin 18, TP103, R136 re-joined by bridges (In2 / F.Cu / B.Cu). C120 /
  R129 not moved.
- U101 exposed pad: 16 thermal vias 0.85 / 0.3 in the datasheet p.81 pattern (order note: plug / tent vias in pad).
- Freerouting 2.4.1 twice (real class clearances, PV-Sig class_class 1.0, all copper fixed, fanout + optimizer off,
  2 passes, 37 min each; it scores 2557 violations against the fixed copper because the D-079 / D-088 exemptions are not
  in the DSN): merged net by net under KiCad DRC (`scripts/merge_guarded.py`), 7 nets kept.
- route_astar through `scripts/route_guarded.py` (each job kept only when DRC errors stay 0, parity 0, no net worse):
  ~25 links; GND pad / F.Cu-island dog-bones to 0.85 / 0.3 vias or the pour: 8.
- D-089: old U502 Kelvin copper on the wrong nets removed (`scripts/rip_u502_kelvin.py`, `rip_shunt_gap.py`), net ties
  NT301-NT432 on the inner shunt pad edges, D403 / D404 / D433 / D434 / R152 / R153 placed by explicit moves (locked);
  **6 of 8 taps routed as 0.25 mm In2 runs; open: P1_SNS_N (U502.7) and A1_SNS_P (U502.11)** (pin 7 / 11 escapes boxed
  by the neighbouring taps: rip and re-order the whole U502 fan-out by hand). Harness tags on F.Silkscreen
  (`scripts/harness_tags.py`, D-089k words).
- Clean-up: dangling stubs / vias and co-located via pairs removed (`scripts/clean_dangling.py`, iterated).

Compromises: SW1 / SW2 bridges add vias in the gate-drive return of pins 28 / 18; snubber R136 now reaches SW2 by an
8 mm B.Cu bridge; gate links 0.2-0.25 mm in the pin field; HIDRV2 19.6 mm; D-088 0.15 mm relies on IPC-2221B B4 reading
solder mask as the coating (2221C gives 0.30 mm for solder mask): conformal coat closes that.

Still open (174): GND 35 (25 F.Cu pour islands with no legal 0.85 via spot; pads in dense fields); charger signals
(ACP / ACN / VACP / ACUV / ACOV / TS / ILIM / FB / CE / I2C at U101), OVP block, TS comparators, pack / dock DDA / DDB
enables, Pi supply, Starlink, the D-089 parts' links, 2 Kelvin taps. Both routers fail at pin escape with 0.85 mm vias;
these need hand routing in KiCad's interactive router (push-and-shove), block by block.

# Session 4 (10 Dec 2026, D-090): 174 -> 133 unconnected, 0 DRC errors, parity 0

Evidence: `out/routing/s16/s16_final.json` (kicad-cli, --refill-zones, --schematic-parity): 0 errors, parity 0, 133 unconnected; warnings silk 201, isolated_copper 3, lib_footprint_mismatch 1 (U101 paste windows). Copper verify(drc) agrees (0 / 133 / 0). Renders F.Cu / In1 / In2 / B.Cu looked at: In1 one whole GND plane.
- D-090a: 0.6 / 0.3 vias for signals + GND, 0.85 / 0.3 kept for power by DRU rule. TI checklist: 2 oz outer in stack-up, U101 paste windows 71.8 %.
- Freerouting 1.9.0 (Java 17, -Xmx2g; Java 25 for 2.4.1 is no longer on the Mac), 16 passes, 64 min, DSN from `fr_export.py` (D-090a vias): 374 tracks / 42 vias imported; `merge_guarded.py` kept 18 nets (176 -> 155).
- One guarded route_astar pass (`jobs_pass1.json`, 125 jobs, 0.6 vias for signal / GND): 22 kept (155 -> 133). 169 no path, 49 rejected by DRC.
- Fiducial keep-outs 1.5 mm; teardrops tried and reverted (split SW2 pour); 1 dangling GND stub removed.
- Acute-angle scan (`scratch acute.py`): 918 joins under 90 deg, mostly power pour / star joins and overlapping collinear segments; signal bends not yet cleaned.

Open (133) per block: pack / dock enables and gates 41 (A1/A2/P1/P2 CHG_EN, DDA/DDB_EN, DC_HG, DC_CAP, DDB_G, PK); U101 charger 24 (ACN, ACP, ACOV, ACUV, VACP, FB, ILIM, SRN, SDA, CE pin side, REGN, DRV_SUP, BST_A, BTST1_C, CHG_BUS, VABS); GND 24; TS comparators 12; Pi supply 12 (PI_3V3, 5V_BUCK, EN, PG, FB, FB_TOP, FF, MODE, OR_GATE); OVP 7; Starlink 3; U502 Kelvin taps 2 (A1_SNS_P, P1_SNS_N); other 8 (BAT_BANK 2, HUB_INP 2, HUB_INN, PV_POS, BTN_LED, ICHG_A_EN). Not done: TI H1 / H2 / L2 gate-drive widening + SW pairing, TI M2 / M3 / L1 part grouping (no legal spot).

# Session 5 (10 Dec 2026, D-091): gate drive re-routed (TI H1 / H2 / L2), 133 -> 129 unconnected, 0 DRC errors, parity 0

Evidence: `out/routing/s17/s17_final.json` (kicad-cli, --refill-zones, --schematic-parity): **0 errors, parity 0, 129 unconnected**; warnings silk 205, isolated_copper 3, lib_footprint_mismatch 1 (U101 paste). Copper verify(drc) agrees (0 / 129 / 0). Renders F.Cu and In1 looked at: In1 one whole GND plane.
- Gate drive (D-091 a-c, `scripts/d091_gate_drive.py`, ops `s17/d091_gate_drive_ops.json`, checkpoint `20261210-125900-pre-D091-gate-drive-20261210`): 89 old items ripped (8 gate nets, SW1 In2 bridge, BTST2_C B.Cu loop) and redrawn; R131 moved to Q101's gate (188.31, 46.95). Measured (`scripts/gate_drive_measure.py`), gate copper U101 pin to FET gate pad, plus the 1.6 mm 0R:

| Gate | Copper | Width | Layers | Vias | Return |
|---|---|---|---|---|---|
| HS1 HIDRV1 -> Q101 | 21.2 mm | 0.5 mm for 16.9 mm, 0.2 mm for 4.3 mm pin escape (boxed by BTST1 / R129 / C115) | B.Cu 14.8, F.Cu 6.5 | 2 | SW1 trace 0.5 mm alongside on B.Cu, then F.Cu beside R131 to Q101 pin 3 |
| LS1 LODRV1 -> Q102 | 25.9 mm | 0.5 mm for 24.6, 0.25 for 1.3 | In2 21.7, F.Cu 4.2 | 2 | new B.Cu GND pour GD_GND_B 0.21 mm below + In1 |
| LS2 LODRV2 -> Q103 | 23.2 mm | 0.5 mm for 22.2, 0.2 for 1.0 | In2 18.9, F.Cu 4.3 | 2 | GD_GND_B below + In1 |
| HS2 HIDRV2 -> Q104 | 24.0 mm | 0.5 mm for 22.7, 0.25 for 1.3 | B.Cu 19.4, F.Cu 4.6 | 2 | SW2 trace 0.5 mm alongside on B.Cu (pin 18 via to the Q104 SW2 via) |

  HS and LS paths do not cross and stay more than 2 mm apart past the pin row. Lengths stay about 20-26 mm because the FETs and L101 are fixed 11-17 mm from U101; the gain is width, a paired return and a near plane, not length.
- U101 open pins: one guarded route_astar pass (22 jobs, `s17/guard_u101.jsonl`): 1 kept (BTST1_C), the rest no path (pin field boxed in by C113-C115, C129, C130, R117, R181).
- Freerouting 1.9.0 (Java 17, -Xmx2g, -mp 20 -mt 0): 32 min, 323 tracks / 26 vias; `merge_guarded` kept 2 nets (CHG_DRV_SUP, A2_DDA_EN; 132 -> 130).
- One guarded route_astar pass on all 99 open links (`s17/guard_pass2.jsonl`): 1 kept (P1_NTC_ADC), 95 no path, 3 rejected (130 -> 129).
- TI M2 / M3 / L1 part moves: not done (no legal spot, D-091 d).

Open (129) per block: pack / dock enables and gates 39; GND pads 24; U101 charger 22 (ACN, ACP, VACP, ACUV, ACOV, FB, TS-side, ILIM, SRN, SDA, CE, REGN, DRV_SUP, BST_A, CHG_BUS, VABS); TS comparators 12; Pi supply 12; OVP 7; Starlink 3; U502 Kelvin taps 2 (A1_SNS_P, P1_SNS_N); other 8 (BAT_BANK 2, HUB_INP 2, HUB_INN, PV_POS, BTN_LED, ICHG_A_EN). The scripted routers are exhausted on this placement: what is left needs KiCad's interactive router (push and shove) or moving passives in the U101 pin field.

# Session 6 (10 Dec 2026, D-092): scripted re-spread + simple-rule Freerouting, 129 -> 137 unconnected, 0 DRC errors, parity 0

Evidence: `out/routing/s18/s18_final.json` (kicad-cli, --refill-zones, --schematic-parity): **0 errors, parity 0, 137 unconnected**; warnings silk 237, isolated_copper 3, lib_footprint_mismatch 1. Copper verify(drc) agrees (0 / 137 / 0). Renders F.Cu and In1 looked at: In1 one whole GND plane.
- Re-spread (`scripts/d092_respread.py`, moves `s18/d092_moves.json`, list in DECISIONS D-092 b): 31 parts moved (U101 2, pack / dock 5, TS 13, Pi 5, OVP 2, U502 4), 188 items ripped, DRC after the move 0 errors / 193 unconnected (`s18_respread.json`). The U101 field is full: nothing there can move at 0.5 mm gaps without evicting a decoupling part (D-092 c); TI M2 / M3 / L1 still open.
- Freerouting 1.9.0 on the simple-rule DSN (`fr_d092.dsn`, rule areas out, PV 0.6 / 1.0, rest 0.16): run 1 (-mp 40) cut at 90 min with no session; run 2 (-mp 12) 26.9 min, 483 tracks / 30 vias. `merge_guarded` kept 22 nets (193 -> 161, `merge_d092.jsonl`).
- One guarded route_astar pass (`jobs_d092.json`, 124 jobs): 25 kept, 92 no path, 7 rejected (161 -> 135, `guard_d092.jsonl`). Dangling clean-up: 137.
- Teardrops not applied (count not 0).

Open (137) per block: pack / dock enables and gates 30; GND pads 34; U101 charger 15 (ACN, ACP, VACP, ACUV, ACOV, FB, ILIM, SRN, SDA / SCL, CE, BST_A, DRV_SUP, TS); TS comparators 9; Pi supply 9; OVP 5; U502 6; other / track-end links 29 (switch 3, chgpin 2, adc 1 and stubs). Net effect of the session: TS / Pi / OVP blocks routed more nets (22 Freerouting nets kept), but the ripped GND dog-bones and pack / dock feeds were not all recovered, so the total rose by 8. The scripted path is exhausted; what is left needs KiCad's interactive router (push and shove) block by block, or moving power pours / FETs to make room at U101.

# Session 7 (10 Dec 2026, D-093): via-in-pad (POFV) 0.4 / 0.2, 137 -> 116 unconnected, 0 DRC errors, parity 0

Evidence: `out/routing/s19/s19_final.json` (kicad-cli 10.0.7, --refill-zones, --schematic-parity): **0 errors, parity 0, 116 unconnected**; warnings silk 237, isolated_copper 3 (unchanged), lib_footprint_mismatch 1; no hole-to-hole, no dangling. Copper verify(drc) agrees (0 / 116 / 0). Render F.Cu + In2 + B.Cu looked at (`kicad/dome-a-core/copper-out/render/pcb-top.png`). Checkpoint `20261210-172303-pre-D093-via-in-pad-20261210`.
- Rule (D-093a): via-in-pad 0.4 / 0.2 for signal nets and GND only, inside a courtyard (DRU) and at an SMD pad centre (`scripts/d093_audit.py`: 10 vias, 0 failures, `s19/d093_audit.json`). Board minimums via 0.4 / drill 0.2 / ring 0.1; other vias keep 0.6 / 0.3 and power 0.85 / 0.3.
- Script: `scripts/d093_inpad.py` (driver, guarded by kicad-cli DRC per attempt) + `scripts/route_astar.py` extended (`inpad`, `gnd_inpad`, `inpad_ok`). Two passes, GND first then by block: pass 1 137 -> 120, pass 2 120 -> 116. 21 links kept, 10 with in-pad vias. Log `s19/d093.jsonl`, console `s19/d093.out`.
- In-pad blockers (272 failed in-pad attempts): another net's copper under the pad on In2 / B.Cu 117, A* no path between the ends 76, the far end a track stub or ineligible 64, pads too small / fine-pitch IC pins 14, DRC reject 1. B.Cu is not empty where the open links are.
- Clean-up: `clean_dangling.py` went 116 -> 118 and was reverted; 3 new hole-to-hole pairs fixed by guarded edits (D-093 e).
- Teardrops not applied (count not 0).

Open (116) per block: GND 24; Pi supply 10; U101 charger input 8 (ACN, ACP, VACP, ACUV, ACOV) + output 5 (CE, FB, SCL, SDA, TS) + bridge 1 (DRV_SUP) + REGN 3 + VABS 1; dock L 8; OVP 7; pack A1 7; dock R 6; pack A2 6; TS 4 (TS1, TS1_COLDF, TS_COLDF, TS_HOT); bank monitor 2; Starlink 2; global feeds and enables 20 (A2_CHG_EN 4, BAT_BANK 3, CHG_BUS 3, A1_CHG_IN 2, A1_CHG_EN 2, PK_A1, PV_POS, P1_NTC_ADC, BTN_LED, ICHG_A_EN); U502 Kelvin taps 2 (A1_SNS_P, P1_SNS_N).

# Session 8 (10-11 Dec 2026, D-094 / D-095): from-scratch signal route, D-095a rules, soft zones, neck guard: 116 -> 100 unconnected, 0 DRC errors, parity 0

Evidence: `out/routing/s20/s20_final.json` (kicad-cli, --refill-zones, --schematic-parity): **0 errors, parity 0, 100 unconnected**. Checkpoint `20261210-175856-pre-D094-signal-reroute-20261210`.
- D-094 strip of 112 low-current signal nets (1395 items; power, GND, gate drive, Kelvin, in-pad vias kept): 325. Freerouting runs: run 1 no vias (missing `(vias on)` in autoroute_settings), run 2 killed at 21:00, both discarded; board reverted to 424ab43.
- D-095a (Default class 0.15 / 0.15, via 0.45 / 0.2, JLC standard class): Freerouting 181 min on the strip, pour_guard, merge_guarded, route_guarded: 114. Round 3 incremental (147 min): 0 kept. Soft-zone guarded passes: 98, 97. Round 6 rip-up Freerouting (76 min) + replace import: 95.
- D-095d neck check: 95 had 3 new power-pour necks; 5 nets ripped and re-routed neck-guarded: 100, no new necks. In1 unused, one island.
- Tool fixes: fr_import with a board from outside the project rewrote .kicad_pro (restored; import now in place / in scratch); fr_export via-list regex; route_guarded `--neck`.

Open (100) per block: GND pads 23; U101 charger input 9 (ACN, ACP, VACP, ACUV, ACOV, REGN); dock L 7; OVP 7; Pi supply 7; dock R 6; pack A1 6; pack A2 5; Starlink 3; charger output 2; bridge 1; AudioMoth / UI 1; global feeds and enables 23 (A2_CHG_EN 6, CHG_BUS 3, BAT_BANK 2, A1_CHG_IN 2, A1_CHG_EN 2, PK_A1, PV_POS, I2C_A_SDA, SL_SW_EN, BTN_LED, CHG_REGN); Kelvin taps 2 (A1_SNS_P, P1_SNS_N). The scripted path (Freerouting incremental and rip-up, A* with soft zones, In1 hops, in-pad vias) has levelled off: the open pads sit in packed passive columns where pads, tracks and via sites block, not pours.

## Session 8 continued (11 Dec 2026, D-095 e-g): 100 -> 89
GND island stitch vias 16 (92), GND in-pad 1 (91), D-095d cluster pass 1 (89). No gain from: Freerouting 2.4.1 (stopped by main), obstacle-aware pour corridors (36 cells), local rip-up (66 links), pour-only keep-outs + rip-up (candidate 110). Evidence: `out/routing/s20/` (d095d_cluster*.jsonl, d095f_main.jsonl, d095fg*.jsonl). Open 89: GND 12, U101 input 9, dock L / R 13, packs 11, OVP 7, Pi 7, globals and the rest.

## Session 8 end (11 Dec 2026, D-097): 6 layers, 89 -> 83
6-layer stack-up (In3 signals, In4 GND), route_guarded with In3 (87), Freerouting 1.9 on 6 layers (83), rip-up Freerouting discarded (worse), stitch / per-net neck pass 0 kept. Evidence `out/routing/s20/s6_final.json`; blockers `out/routing/s20/blockers.json`; handoff `out/routing/s20/HANDOFF.md`.

## Session 9 (11-12 Dec 2026, D-098): floorplan authority, 83 -> 25
Gate on every kept change: kicad-cli DRC --refill-zones --schematic-parity (errors 0, parity 0, no net's count rises, total falls) and d095d_neck per zone and per net not worse than the session start (`out/routing/s21/gate.py`). Final DRC: `out/routing/s21/s21_final.json` (0 errors, parity 0, 25 unconnected). Open links with positions: `out/routing/s21/open_links.txt`.
What closed links (in order of yield):
- Escape vias at fine-pitch pins (0.4 / 0.2 inside the IC courtyard, D-093a as written), then route_astar on In3 / In2 (In3 was nearly empty): WSON GND pins, LM74800 DC_CAP / DC_HG via pairs, U101 ACUV / ACOV, U105 OVP pins, Pi buck feedback pins, Kelvin P1_SNS_N, BTN_LED, A2_CHG_EN (80 mm on In3), PI_OR_GATE.
- A bug fixed in the session's own tooling: route_astar point goals need goal_layers, otherwise a route ends on an inner layer under an F.Cu track end and connects nothing.
- Copper moves: VBAT_SYS 3.2 mm B.Cu trunk to x 39.4 (Pi cluster); BAT_BANK sense "trunks" 3.2 -> 0.4 mm at dock L / pack A1 (cut-check evidence in D-098 d); OVP_MID sense link and the dock-L BAT_BANK sense link to In3; small jogs (P1_DC_G, P2_PK, BAT_BANK at U437).
- Part moves: C113 +0.1 mm x; Q108 / Q109 -0.5 mm y (D-098 c).
- GND island stitch vias (`island.py`).
What is left (25) and why, by group:
- U101 PV corner (ACP R103-D111, VACP D110-R182 and R107-R182, PV_POS R182.1 / C160 island): every via site under R182 / D111 is taken by In2 / In3 tracks (CHG_BST_A, CHG_REGN, CHG_TS1, CHG_ACOV) or the PV 0.6 / 1.0 mm clearance; F.Cu routes split the PV_POS pour. Next: move those inner tracks (BST_A, TS1, REGN) 1-2 mm and put 0.85 / 0.3 PV vias in the R182 / D111 pads, or re-place R182 (10R VACP filter) beside D110.
- U101 SRN (pin 13 boxed by the CHG_FB track around it; C129 cannot move west, R106 courtyard), DRV_SUP, REGN (In2 end to F.Cu end).
- LM74800 power-pin slivers (PK pin 9 of U304 / U407, DC_MID pins 3 / 4 of U324 / U437, CHG_IN pin 2 of U304, OVP_MID pins 3 / 12 of U105, CHG_BUS pin 9 of U105): D-090a forbids small vias on Power nets and the F.Cu exits split the neighbouring DC_MID pour (each attempt traded one net for another). Next: give the DC_MID pins their own In3 link first (0.85 vias in the FET drain pads), then the PK / CHG_IN exits.
- CHG_BUS B.Cu pour island and NT401 - U105.9 (OVP block); BAT_BANK F.Cu_3 island and U501.8; P1_CHG_ENP (trades with P1_DC_MID); A1_DDB_EN to TP309 (via necks the CHG_BUS B.Cu pour); A2_DDB_EN R335.2; I2C_A_SDA at U501 (under the PK_A1 3.2 mm B.Cu diagonal); A1_SNS_P (no escape at U502.11); A1_CHG_IN.

## Session 10 (12 Dec 2026, D-099): 25 -> 19, power paths
Gate on every kept change as session 9 plus `scripts/d099_power_paths.py --erode 0.4` (0 splits). Final DRC: `out/routing/s21/drc_chk.json` (0 errors, parity 0, 19 unconnected).
- Found with the new power-path check: pack A1 (F301 -> Q305 / Q306 / Q308) and dock R (F401 -> Q403 / Q404 / Q408) pack paths, Q438 sources, R423, D104 and the CHG_BUS north group were joined only by 0.4 mm (or 0.25 mm) tracks. Cause: gate / enable tracks on F.Cu across the pours. Fixed by moving A1_DDA_G, A1_DDB_G, P2_DDA_G, P1_DDA_EN to In3 and by power-via straps (D-099 c).
- Closed: C160, VACP R107.1, A2_DC_MID / P2_DC_MID islands, CHG_BUS R423 island, a GND island.
- Left (19): `out/routing/s21/open_links.txt`; next moves in `out/routing/s21/HANDOFF.md` (session 10 block).

## Session 11 (12 Dec 2026, D-100): 19 -> 5
Gate on every kept change: `out/routing/s21/gate.py` (kicad-cli DRC --refill-zones --schematic-parity, errors 0, parity 0, no net's count rises, d095d_neck per zone / per net vs the s21 baselines, d099 power paths 0 splits). Final DRC: `out/routing/s21/s21_s11_final.json` (0 errors, parity 0, 5 unconnected, 0 power splits).
- Gate fix (D-100b): the per-zone neck check and d099 now unfracture fills before eroding; KiCad's fracture slits read as false necks (one 0.4 via at TP309 made CHG_BUS B.Cu "split" 12 mm away).
- Part moves (D-100a, placement_plan.json): C129, R106, R105 -0.25 mm x (U101 FB / SRN escape column).
- Closed: BAT_BANK U501.8 and U322.4 islands, I2C_A_SDA (U501.4), P1_CHG_ENP, A1_SNS_P, A1_DDB_EN (TP309), A2_DDB_EN (R335.2), U105.3 OVP_MID, U101 SRN, DRV_SUP, REGN, U407.9 P1_PK (+ the DC_MID fragment it cut), U304.2 A1_CHG_IN (+ U304.3/4 DC_MID kept), C311.1 A1_CHG_IN.
- New in-pad 0.85 / 0.3 power vias (POFV): U322.4 pad edge, C120.1, C416.1, Q408.5, C311.1.
- Left (5): U304.9 PK_A1, U105.9 CHG_BUS, U105.12 CHG_OVP_MID fragment, PV corner VACP (R182.2) and ACP (R103.2 - D111.1). Positions: `out/routing/s21/open_links.txt`; tried moves and next steps: `out/routing/s21/HANDOFF.md` (session 11 block).

## Session 12 (12 Dec 2026, D-101): 5 -> 0, finish
- VACP R182.2: in-pad 0.85 via + In3; CHG_BST_A In2 loop removed, CHG_TS1 / CHG_ACOV moved round it (no part move).
- ACP R103.2 -> C116.1 / D111.1: escape via (176.91, 38.055) + 24.5 mm In3 + via at C116.1.
- U304.9 PK_A1: F.Cu north to the PK_A1 pour after U302.4 got an in-pad BAT_BANK via (B.Cu trunk + In3 to a via in the Q305 drain tab).
- U105.12 / U105.10 MID strap on F.Cu; U105.11 CAP via 0.4 in-pad vias + In3; CHG_BUS In3 trunk jogged west.
- U105.9 CHG_BUS: 0.85 via where C148.1 was (C148 +1.29 mm x, C147 -0.15 mm x), In2 to the BUS via at (131.05, 40.73). CHG_OVP_OV re-routed with a new via; 2 CHG_LINK stitch vias moved inside the LINK pour; P1_CHG_EN In2 re-routed. A B.Cu link was rejected because it cut the CHG_LINK B.Cu bridge.
- Finish: refill + save, single-item dangling clean-up (each DRC-checked), 2 same-net overlapping via pairs merged, silk_refs. Final kicad-cli DRC 0 / 0 / 0, ERC 0 errors + U502.15, gate PASS 0 splits (`out/final/`). Fab pack in `out/fab/`.
