# Critic report: placement modules (second issue, 30 Nov) and arrangement P at 174 x 92

Reviewed: `state/placement/modules/*.json`, `state/placement/README.md`, `scripts/cluster_check.py`, `state/placement/layout_P.json`, `state/placement/PACKING.md`, `scripts/floorplan_pack.py`.
Sources used: `state/footprints.json` and the footprint files it names (`kicad/dome-a-core/libs/*.pretty`, KiCad library files, read as text), `state/intent/B*.yaml` (nets), `state/datasheets/*.md`, `state/calcs/trace_widths.md`, `layer_count.md`, `thermal.md`, `refs/pcb_envelope_v3/board_envelope_v3.json`, `state/CAD_SYNC.md` exchanges 19 to 26, mega prompt sections 1.4, 5.6, 16, 19, `state/CRITIC/2026-11-29_floorplan.md`.
Method: every part of every module was given its pads from the footprint file, turned by the module's own rule (README section 3 / `modlib.py`: "rot 0: pin 1 at the upper left, pins down the W side"; FETs "source and gate W, drain E"), and joined to the nets of the intent files. Board positions come from `floorplan_pack.Placed`. Frames: module frame (x, y) where stated, otherwise board frame (Xb, Yb). [calc] = my arithmetic. Nothing was edited except this file. `floorplan_pack.py` was run once (it rewrites `out/floorplan_P.svg` with the same content; git shows no change). No KiCad, no Copper, no rendered pages.

Verdict: the packer's "P holds every module and every bus" does not hold. 2 CRITICAL, 9 HIGH, 15 MEDIUM, 7 LOW. Of the earlier floorplan findings, C1, C2, C3, H1, H7 are cured; H2, H3, H5, H6 are cured only in part or moved (section 2).

## 1. Check table

| # | Check | Verdict |
|---|---|---|
| 1a | Charger buck input loop and boost output loop, from pads | **FAIL as documented**: about 43 mm2 through the pads for the 100 nF loop against 13.6 in the JSON; the "incl. 4.7 uF row" figure is not a loop (M1). Arrangement itself follows the EVM description |
| 1b | Input ceramics and 12 mm polymers against the buck FET pads | PASS with a note: ceramic VIN pads 2.5 mm from the Q101 drain pads; polymer + pads 4.3 mm beyond; the ceramic row's ground pads lie between, so the polymer current goes round the W end or through the plane (M1) |
| 1c | Sense-resistor Kelvin routes | **FAIL**: the ACP / ACN pair has to pass the SW1 snubber, the SW1 test pad and the D103 pad; SW2 test pad sits among the SRP / SRN and ICHG parts (H7) |
| 1d | Gate-drive path lengths, bootstrap parts | **FAIL**: 29 to 38 mm per gate with the gate resistors off the line; bootstrap series resistors 8 to 10 mm from their pins (H7) |
| 1e | Controller's quiet side away from both switch nodes | **FAIL** inside the module (test pads TP102 / TP103, H7) and on the board (Pi buck 0.2 mm below it, M6) |
| 1f | Four charger FETs under one lid block, nothing taller between | **FAIL**: two pairs 22 mm apart with the 6.5 mm inductor between (two blocks, as `thermal.md` plans); 2.1 mm ceramics 1.5 mm from the buck pair on the drain side; the boost's block does not fit at all (H6) |
| 1g | Both charger variants | Same core, same findings (variant a = variant b shifted 6.5 mm in y; only polymers, exit and poured parts differ) |
| 2a | Boost LM5123: loops, 12 mm capacitors, sense resistor | Loop 32 mm2 through the pads against 13.2 stated (M1); 12 mm cans outside pedestal B: PASS; gate paths 24 to 30 mm, sense pair needs inner 2 which P fills (M2) |
| 2b | Pi buck TPS56837: input capacitors against VIN / PGND edge | **FAIL**: by the footprint, the edge the module gives the inductor is the VIN edge; SW and BOOT leave on the S edge inside the declared analogue island (H8) |
| 2c | Always-on buck LM5163 | PASS inside the module (input capacitor pads 0.5 mm from pins 1 / 2 [calc]); FAIL where P puts it (H1, H6) |
| 2d | LM74910, LM74502 stages: charge-pump capacitor, gate network | PASS for the capacitors (1.3 to 1.6 mm pad to pin); gate and source test pads on 24 to 30 mm stubs in the hub (M14) |
| 2e | TPS16630 spares | PASS for the IN / OUT capacitors (2.2 mm); VLOAD port stated on W only, second channel's IN pins are 17 mm inside (M14) |
| 2f | RP2350B core: decoupling, crystal, flash, core regulator | Decoupling 1.1 to 2.05 mm pad to pin: PASS; crystal and flash acceptable; core regulator is not the guide's Figure 4 arrangement (M3) |
| 3a | Courtyard clearances against the rule cited | PASS as cited (0 overlaps, touching allowed); the 2 mm decoupling rule is not tested to the pin (section 5) |
| 3b | Parts that cannot be assembled or reworked | **FAIL** at layout level: six modules are mirrored (C1); through-hole joints 0.04 to 0.3 mm from underside boxes (M9) |
| 3c | Stated ports against where the nets are | PASS for charger, hub, Pi, boost, switch; spares VLOAD (M14) |
| 4a | Bus corridors against the width the current needs | **FAIL**: VLOAD trunk 3.2 mm for 14.3 A (C2); 15 A stub 6.1 mm (M4) |
| 4b | Bank bus on the bottom under top modules | Passes under the SW2 test pad, the charger's ICHG / ILIM / SRP / SRN parts and both TPS16630 PowerPADs, with inner-1 ground between; compatible with the unbroken ground plane, NOT with `layer_count.md` (bottom = second copy) (M4, H2) |
| 4c | Inner-layer runs (164, 112, 104, 184 mm) | **FAIL**: pierced by through-hole pins, under the MCU and the always-on buck (H1, M5) |
| 4d | Return paths, star ground | **FAIL**: no return path is drawn or calculated; the only continuous return is 0.0152 mm copper; the star point is over the MCU (H2) |
| 5a | MCU under the board: crystal and ADC pins against what is above | Nearest top switch node 25 mm or more away: PASS. Adjacent layer is inner 2 with the 30 V output on it; star ground above (H1, H2) |
| 5b | Debug access, SWD | Relay pads on top exist; they lie in the coin cell's slide path (H5) |
| 5c | Two-sided assembly | CANNOT BE JUDGED from the repo (no part masses, no assembler rule); zero margin to through-hole joints (M9) |
| 5d | Always-on buck underneath: field against MCU and Pi buck | 18 mm from the MCU package: PASS. L701 (semi-shielded) is 8.6 mm centre to centre from L1001 through the board, and the Pi buck loses its bottom copper (H6) |
| 6 | Thermal sanity | **FAIL**: 7.2 / 10.5 W under pedestal A in one contiguous group, blocks of `thermal.md` do not fit, `thermal.md` is for the old enclosure (H6); fuse and polymers (M8) |
| 7 | Leads and service | **FAIL**: two lead headers under pedestal A (H4); AudioMoth 94 mm; Pi-USB cable over the hub (M10); coin cell (H5); fuse reachable: PASS; links and load pads on top: PASS |
| 8 | The packing checker | 6 of 15 checks do not test what their name says (section 5) |

## 2. Earlier floorplan findings: cured or not

| Earlier finding | Status in the modules / P |
|---|---|
| C1 12 mm capacitors in the pedestal | CURED and now script-checked (part bodies only: see H4) |
| C2 Pi header set-back | CURED: 5.0 mm (box starts Yb 4.5, face 0.5 inside) |
| C3 region areas | CURED: modules built from courtyards, 61 to 68 % fill |
| H1 Mini-Fit depth, rests on pin fields | CURED: 22.25 mm courtyards, rests 1.2 mm behind the back-row pads [calc] |
| H2 no corridors | PARTLY: corridors exist. Shared trunks are not summed (C2), the two port buses are longer than before (119 and 68 mm) and still have no row in `trace_widths.md` |
| H3 power doubles back | NOT CURED, moved: PV to charger to hub is one-way now; five nets double back (H3 below) |
| H4 Starlink free wire | CHANGED, not checkable: exit is now an opening under the board at Xb 114 to 117.6; the lead runs under the MCU (M10) |
| H5 zoning | NOT CURED: charger, Pi buck and boost touch (0.2 mm gaps), always-on buck under the Pi buck; MCU moved under the board but onto the boost's output strip (H1); humidity sensor is on an edge but at the charger's corner, far from the vent (M7). INA228 is clear |
| H6 harness rule | NOT CURED: AudioMoth 94 mm, pack-A NTC over the Pi buck and under the pedestal, Pi-USB cable not considered |
| H7 charger input polymers | CURED: C104 to C107 are inside the module, 4.3 mm beyond the ceramic row |
| M4 list of parts over 5 mm | NOT CURED: PACKING lists parts over 9.0 mm only. Missing: L101, L1201 (6.5), C127 / C128 / C137 / C138 / C1213 (7.0), JP1001 / JP601 (8.6), Micro-Fit headers (8.77), GH mated (7.3) |
| M8 long analogue runs | NOT ADDRESSED: port 1 sense lines 45 to 100 mm to the MCU, references 70 mm to port 1, no lane reserved |
| M10 PV creepage number | NOT CURED: still 0.5 mm clearance only; PV block 0.1 mm (courtyards) from J402 |
| L4 IPC-2152 | still open in `trace_widths.md` |

## 3. CRITICAL

### C1. Six modules are placed mirrored; a part cannot be mirrored, so the charger and the Pi buck cannot be built as P shows them
- Evidence: `layout_P.json` has `"mirror": true` for `pv`, `port1`, `pi`, `hub`, `charger`, `port2`. `floorplan_pack.py` `Placed.pt`: `if self.mirror: x = self.w - x`, and README section 10 allows it ("mirror if needed (x -> w - x, rot -> (180 - rot))"). An IC's pin order has a handedness; mirroring the module leaves the IC unmirrored.
- Charger: `b01_charger_b` U101 at rot 90: pins 1-10 S, 11-18 E, 19-28 N, 29-36 W (footprint `TQFN-36_L6.0-W5.0-P0.50-BL-EP-1`, pads read from the file; `bq25756.md` section 2). Pins 25 to 28 (LODRV1, BTST1, HIDRV1, SW1) are at the W end of the N row, pins 29 / 30 (ACN / ACP) on W, pins 13 / 14 (SRN / SRP) on E: this only fits the buck pair on the W. In P the buck pair is on the other side (Q101 / Q102 at Xb 25.6 / 31.7, U101 at Xb 42.7, Q103 / Q104 at Xb 53.7 / 59.8). With the real IC the two gate-drive bundles cross each other between the IC and the inductor and both Kelvin pairs cross under the IC (against `bq25756.md` section 9 items 6, 7, 9). Turning U101 by 180 degrees puts each side's pins on the right half but the gate-drive row then faces away from the FETs.
- The EVM has the input half on the left seen from the part side (`bq25756evm.md` Figure 3-2); P's charger is its mirror image. Mega prompt 19.2: "same orientation of the hot loop".
- Pi buck: the TPS56837 footprint (`VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR`, PASS in `footprints.json` against land pattern p.32) has VIN along one edge and its corner, PGND as a bar leaving the next edge, SW leaving the opposite edge. No rotation of the real part gives the mirrored `b10_pi_a` (input capacitors N, analogue E, inductor W).
- Also mirrored and needing a new ring of small parts: U301, U501, U601 (hub), U401 to U404 and U431 to U434 (ports), U1002, U1003, U1101 (Pi module); the FET gate pads change corner.
- Consequence: the box sizes may survive, but `cluster_check.py`'s PASS (decoupling sides, loops, Kelvin paths) describes six arrangements that will not exist, and the charger, the largest block, has no valid form for the place P gives it.
- Smallest fix: forbid `mirror` in the checker (fail on it). Build a second charger def with the input on the right: either the unmirrored module turned 180 degrees (IC toward the top edge, exits re-planned) or a def drawn for that handedness with U101 placed so pins 25 to 28 face the buck pair. Same for the Pi buck. Re-run the packing with those boxes.

### C2. The VLOAD trunk out of the hub is 3.2 mm wide and carries 14.3 A; the checker passes it and there is no room to widen it
- Evidence: `layout_P.json` corridors `VLOAD_SL` rect 0 and `VLOAD_SP` rect 0 are the same rectangle, Xb 147.82 to 151.02, Yb 44.5 to 61.8 / 57.85 ("shares the riser"). Currents 7.5 A + 6.8 A = 14.3 A [calc] over 13.35 mm. The Pi branch (2.7 A) enters at the same port. The hub module's own port is "VLOAD alternative exit N at the Q602 drain, 12 A, 6.1 mm".
- `trace_widths.md`: 7.5 A needs 3.2 mm, 12 A 6.1 mm, 15 A 8.3 mm (1 oz outer, 20 C). With the file's formula (I = k x dT^0.44 x A^0.725) a 3.2 mm strip rises about 58 C at 12 A and about 87 C at 14.3 A [calc].
- The strip sits in the gap between the spares box (to Xb 147.15) and the port 2 box (from 151.45): 4.30 mm in all.
- Why the check passes: `floorplan_pack.py` compares each corridor with its own current and skips overlap between rectangles of the same net (`if A[1] == B[1] ... continue`).
- Smallest fix: sum the currents of corridors that share copper and test the sum; give the trunk 6.1 mm (move port 2 or the spares by 3 mm, or take the load exit at the hub's E end port (151.42, 40.85) with separate branches).

## 4. HIGH

### H1. Inner layer 2 under the three underside modules is filled with bus strips, and inner runs go through through-hole pins; the checker never looks at an inner corridor
- For a part on the bottom, the adjacent layer (0.21 mm away, stack in `layer_count.md`) is inner 2, not the inner-1 ground plane (1.3 mm away [calc: 0.2104 + 0.0152 + 1.065]).
- `SL_OUT` (30 V boost output, inner, 4 mm): rect Xb 86.04 to 151.68, Yb 22 to 26. It runs under the MCU box (Xb 98.02 to 123.25, Yb 0.75 to 37.05): under U801 (Xb 105.94 to 117.13, Yb 15.73 to 26.93), under the crystal Y801 (Xb 119.16 to 123.25, Yb 18.93 to 23.72), under the core-regulator inductor L801 (Yb 23.08 to 25.38), 2 mm from the ADC supply capacitor C817 (Yb 27.84), then under the port references (`shared`, Xb 123.28 to 131.88). The MCU module's own keep-out says "crystal: no other traces under or beside it" and "cut the layer-2 copper under the VREG_LX node"; `rp2350_minimal_design.md` item 7 asks for the USB pair over solid, uninterrupted ground.
- `SP1_OUT` (Xb 69 to 75) and `SP2_OUT` (Xb 76.84 to 82.84) run under the always-on buck: U701 at Xb 70.40 to 77.86, L701 at Xb 79.96 to 87.66, Yb 32.6 to 39.5. `lm5163.md` section 9 items 5 and 10 ask for a ground plane and thermal vias into it.
- Through-hole pins inside inner strips: battery header J301 back row at Yb 22.9, Xb 90.74 and 94.94 (1.80 mm holes, `connectors.md` line 129) inside `SL_OUT`'s 4 mm; Pi load pads TP1001 at (86.11, 22.78) in `SL_OUT` and (81.03, 22.78) in `SP2_OUT`; charger load pads TP111 at (72.34, 46.8) in `SP1_OUT` [calc from the 5.08 mm pair].
- Why the check passes: in `floorplan_pack.py` all box, through-hole and rest tests sit under `if layer != "inner":`.
- Smallest fix: make inner 2 solid ground under every underside box (a rule in the checker: no inner corridor through an underside box or a through-hole courtyard). Take `SL_OUT` out of the MCU area; it only runs there because the boost's output end is 60 mm from its header (H3).

### H2. No return path is drawn or sized; the star ground is over the MCU and the return copper is 0.0152 mm
- `REQUIRED` in `floorplan_pack.py` has no ground entry; `trace_widths.md` has no ground row. The hub's port "GND (star point at the hub), 15 A, 8.3 mm" is at (104.19, 25.5), the battery minus pin at Xb 94.94: both directly above or 3 mm from the MCU box (from Xb 98.02) and U801.
- The bottom layer cannot help: the bank lane on the bottom is one copper wall from Xb 49 to 170 at Yb 48.6 to 54.7 with a leg down to Yb 25.24, so the bottom ground fill is cut in two. The continuous return is inner 1, 0.0152 mm (`layer_count.md`): 1.13 mohm per square [calc].
- Example: wing pack R to the loads at the left end: out through port 1 and 119 mm of bank bus, back through the plane from about Xb 115 to the dock R pin at Xb 28.9. About 2.5 squares = 2.8 mohm: 20 mV at 7 A, 34 mV at 12 A [calc, width 40 mm assumed]. That is 25 to 42 counts of a 12-bit 3.3 V converter between port 1's sense parts and the MCU's ground, and it flows under the charger's ICHG / ILIM / FSW resistors (`bq25756.md` section 9 item 8: "Ground noise causes inaccuracy").
- Charger: 8 A returns from the battery minus pin (Xb 94.9) to the charger's output capacitors (Xb 60 to 77) through the same plane, under the Pi buck.
- Smallest fix: add the return of every bus to the layout as corridors with widths (two layers stitched), keep the bottom lane from cutting the fill (or move the bank bus to the top), move the MCU box away from the battery minus pin, and add a ground row to `trace_widths.md`.

### H3. Power still doubles back: five nets, 682 mm of copper [calc], run from the left end back to the right
- Mega prompt 19.1: "No power path doubles back across the board." PACKING section 4 says the defect is gone.
- Hub loads end at Xb 149. From there: `VLOAD_PI` 164 mm back to the Pi regulator at Xb 61.6 under the boost and the charger; `SL_OUT` 111.6 mm (boost input at Xb 137.7, output end at Xb 81.7, header at Xb 149.7); `SP1_OUT` 183.5 mm and `SP2_OUT` 103.8 mm to headers with no destination; `BAT_BANK_P1` 119.4 mm back under the charger to Xb 52.
- Cause: battery in the middle with the Pi header and the Pi regulator on the charger side of it, and the boost placed with its output away from its header.
- Smallest fix: these are arrangement choices for the next round, not routing: Pi regulator on the load side of the hub (or a second load exit at the hub's right end for the Pi feed, 30 mm); boost turned so its output end faces bay L; spares dropped or put at their headers.

### H4. Two lead headers stand under pedestal A, and a live jumper pin is 0.4 mm below it
- Pedestal A: Xb 22.43 to 82.48, Yb 28.53 to 78.59, 9.0 mm clear. J101 (pack-A NTC, top-entry GH) is at (60.41, 48.55); port 1's J402 (wing R NTC, top-entry GH) at (25.94, 40.60). Top entry mated height 7.3 mm (`connectors.md` slot 7): 1.7 mm is left for wires that leave straight up [calc].
- JP1001 (Pi force-on header, 8.6 mm, `pz254v-11-02p.md`) at (59.0, 33.9) is inside the same rectangle: 0.4 mm to an aluminium pedestal, before the jumper shunt (height NOT FOUND) and gasket compression.
- Why the check passes: the pedestal test uses the part body height `h` (4.25 mm for GH); the boss test in the same file does use the mated 7.3 mm.
- Smallest fix: pedestal as two rectangles (charger FETs and inductor; Pi buck) instead of one 60 x 50 mm slab, or move J101, J402 and JP1001 out; use mated height plus a wire allowance in the test.

### H5. The coin cell slides over the bare MCU test pads
- Slide path Xb 107.9 to 127.9, Yb 2.45 to 22.45; relay strips `tp_mcu` (Xb 108.4 to 117.9, Yb 2.95 to 12.95: 8 MCU pads and the SWD pads), `tp_shared`, `tp_aon` are inside it. The pads include MCU_DVDD (TP802), PORT1_ARM / PORT2_ARM (TP803 / TP804), RUN, UART, ground (intent B08 nets).
- A 20 mm metal cell face moved across them bridges any two pads it covers, with the board powered from the main battery: 3.3 V to the 1.1 V core rail, or an ARM line to a rail. `bat-hld-001.md`: "Cell slides in from the open side: keep that side clear".
- Why the check passes: the access test skips reserved boxes with `h == 0` ("bare pads allowed in it" is the packer's own rule, PACKING section 7).
- Smallest fix: no pad of any net in the slide path; put the relay strips beside it.

### H6. Thermal: the blocks the calculation assumes do not fit the modules, the Pi buck loses its copper, and the hot blocks are one group
- `thermal.md` section 5: three blocks of 15 x 20 mm, "nothing taller than 1.2 mm inside it", block underside 2.0 mm above the board (section 4.1). Module facts, charger buck pair: courtyards x 18.34 to 30.34, y 19.74 to 27.18; on the drain side of Q101 the ceramics C108 to C111 (2.1 mm tall, taller than the 2.0 mm gap) start at y 28.64, 1.5 mm away; L101's body (6.5 mm) starts at x 31.4; R101 ends at x 17.24. A 15 x 20 mm block fits only by hanging 11 mm to the S over the small-signal parts, where there is no drain copper; toward the drain copper the calc's fin ("16 mm of perimeter x 4 mm") is cut off after 1.5 mm [calc]. Boost pair: between L1201's body (x to 19.14) and the 4.7 uF column (2.1 mm, from x 28.83) and above C1214 (1.35 mm, to y 17.08): 9.7 x 12.3 mm = 119 mm2 against 300 [calc]; a 20 mm block centred on the pair would also overhang the board's top edge by 3 mm in P (FETs at Yb 82.1 and 88.2).
- The Tj figures (charger Q1 margin 24 / 14 C) rest on that pad geometry.
- Pi buck: `thermal.md` priority 7 asks for "about 15 x 15 mm of unbroken copper around it on both outer layers" and a via array at PGND. In P the bottom under U1001 (64.1, 37.5) is the always-on module: C701 to C703 on AON_VIN (up to 87 V through the solar leg) at Xb 65.8 to 75.0, Yb 33.5 to 41.3. The Pi inductor has 5 C of margin in that file.
- Contiguous: charger box ends Xb 81.49, boost starts 81.69; charger starts Yb 45.25, Pi regulator ends 45.05. Under pedestal A: charger 5.81 / 8.82 W + Pi rail 1.18 / 1.51 W + always-on 0.17 W = 7.2 / 10.5 W [calc from `thermal.md` section 2].
- `thermal.md` says of itself that sections 3 to 5 use the old enclosure and old positions. No requirement on heat has an evidence path for P.
- Smallest fix: re-run `thermal.py` with the block sizes above and P's positions before P is called possible; move the always-on module from under the Pi buck; either lower the ceramics next to the FETs or set the block gap from the tallest part under it.

### H7. Charger module: switch-node test pads and snubbers sit in the sense clusters, the Kelvin pair has to pass them, gate and bootstrap parts are off their lines (both variants)
Module frame of `b01_charger_b`; pads from the footprints.
- TP102 (SW1 test pad) at (21.67, 12.39): 2.0 mm from R109's ACOV pad (23.65, 11.58), 2.5 to 4 mm from R118 (FSW, pads (23.71, 8.62 / 10.27)). The intent's own note on CHG_ACUV: "High impedance: keep away from SW1". TP103 (SW2) at (50.19, 8.18): 2.0 mm from R106 (SRN filter, pad (49.67, 10.08)), 4 mm from C134 / R115 (ICHG).
- ACP / ACN pair: R101 pads at (15.15, 23.32) and (15.15, 28.61); filter resistors R103 / R104 at (26.55, 11.65) and (25.04, 13.12). The only way round the buck pair passes R135 (SW1 snubber, pad (19.56, 15.80)), then between TP102 (y to 13.64) and D103 (SW1 cathode, courtyard from y 14.24): a 0.6 mm slot. `bq25756.md` section 9 item 9: "away from switching nodes".
- Gate paths [calc, pin to resistor plus resistor to gate, Manhattan]: HIDRV1 16.1 + 13.6 = 30 mm; LODRV1 15.6 + 21.9 = 38 mm; LODRV2 11.8 + 17.6 = 29 mm; HIDRV2 9.0 + 20.8 = 30 mm. Straight pin to gate is 22 to 27 mm. R131 / R132 sit SW of the IC among the ACP / ACN and ACUV parts, so HIDRV1 with its SW1 return runs through that cluster. Q102's and Q103's gate pads are on the far (N) side of the FETs, between the VIN / PGND pads, under C112 / C126.
- Bootstrap: C118 is 1.7 mm from pin 26, but its series resistor R129 is at (28.0, 13.1): pin 26 to R129 10.5 mm, R129 to C118 6.3 mm. Same for R130 (8.3 + 7.9 mm). Item 5: capacitors "as close as possible to the IC".
- C114 (100 nF on VAC) is 3.6 mm from pin 33, the 1 uF C113 1.6 mm: "lowest value capacitors closest" (item 11) is reversed.
- Cause: README section 9: the poured parts "have not been looked at one by one".
- Smallest fix: TP102 / TP103 and the snubbers at the FETs' S side next to D103 / D104; gate resistors on the straight line between the N pins and the FETs; R129 / R130 between the pin and the capacitor; swap C113 / C114; then fix these positions in the def instead of pouring them.

### H8. Pi buck module: the inductor is on the VIN edge and SW leaves inside the "no switching" island
- Footprint pads, turned by the module's rule (pins 1 to 4 on W): VIN (pin 8) is a bar along the E edge and the NE corner; PGND (pin 9) a bar reaching the N edge at mid width; SW (pin 6) and BOOT (pin 7) leave on the S edge, right of centre.
- Module `b10_pi_a`: L1001 "on its E edge" (pad 1 at (15.32, 15.71)); C1011 / R1006 (bootstrap) on E at (11.38, 20.2) / (11.39, 18.36), 3.2 mm from the SW pad; SW leaves at about (9.35, 17.5), inside the keep-out "no switching current under the IC; AGND island" (x 0.86 to 10.92, y 17.11 to 21.11). C1010 is centred on the IC; VIN is 1.3 mm to its right.
- The module's own problem line says the edge was assumed and to "read the pin drawing". The answer is in the repo's footprint file. `tps56837.md` section 9 items 4, 6, 7, 8.
- Same for `b10_pi_b`.
- Smallest fix: redraw the module from the footprint: C1010 across the N-middle / NE pads, inductor S or SE of the IC with the bootstrap parts at the S edge, island limited to the W side. Then see C1 for the mirrored use.

### H9. P is checked against two screws; the shell's eight do not fit it
- `layout_P.json` has two screws; `reach` fails at 104.4 mm. CAD_SYNC exchange 26 gives eight M3 positions "to pack around". In P: (3.5, 88.5) is on the humidity sensor (Xb 0.8 to 2.8, Yb 87.55 to 91.17); (60, 88.5) on C127 / C137; (104.5, 88.5) on the boost's 4.7 uF block (C1226 to C1229); (170.5, 88.5) in the USB-C module; (170.5, 30) 2.6 mm inside port 2; (3.5, 30) clips the PV block (from Xb 5.67) [calc, 3.25 mm keep-out radius]. A 5 mm move does not clear the boost or the charger ones (fill 66 to 67 %).
- The same exchange withdraws the 6 mm short-end rule, so the `ends` failure and `UNDER_END` are stale.
- Smallest fix: third round as planned; screws as reserved boxes inside the module defs, not found afterwards.

## 5. The checkers, check by check

`floorplan_pack.py` (as printed for P):

| Check | Tests the thing? |
|---|---|
| modules | Yes (counts use of each module file). Does not reject `mirror` (C1) |
| depth | Yes |
| inside | Yes for boxes. EDGE 0.75 assumes courtyard = body + 0.25; true polymer cans come to 0.98 mm from the top edge (L2) |
| overlap | Yes for boxes on one side |
| stretch | X span only. Not: room depth and height in front of the plug, gaps between neighbouring plugs (0.3 mm between `conn_pi` and `conn_spare2` courtyards) |
| screws | Vacuous: only the two screws the packer found are in the file |
| reach | Yes (fails) |
| ends | Rule withdrawn by exchange 26; pad insets are from the library, typed in |
| rests | Partly: through-hole courtyards and underside boxes. Not the rail bands (R2 at (28.0, 27.6) and R7 at (153.6, 25.4) are inside them [calc]); "near" is 12 mm, the packer's figure |
| pedestal | No: part body height only. Not mated height or wire exit (H4), not the block gap of 2.0 mm or the block sizes of `thermal.md` (H6) |
| bosses | Yes |
| access | No: coin path may contain pads (H5); USB-C only "courtyard at an edge", not plug room in the bay; sensor only "at an edge", not distance to hot parts or the vent |
| under | Partly: height, 1 A, bands, through-hole overlap with zero margin. Not: what is on inner 2 above the box (H1), the 8 mm lead zone at Xb 117 to 174 (exchange 22), the Pi buck's need for bottom copper |
| corridors | Partly: width against each corridor's own current. Not: shared copper (C2); the 15 A stub (entered as 12 A); anything at all for inner corridors (H1, M5); PowerPADs and via fields above a bottom bus (M4); return paths (H2). Required list has no ground, no +3V3_AON, no PV_POS / VBAT_SYS feed to the always-on buck, no 5 V to the AudioMoth port, no USB pair |
| leads | Straight line from an assumed start. For the NTC pairs the start is the back of the header, not where the lead arrives. Not: what the lead crosses, pedestal above the header, internal cables (J1402), J1601 |
| distances (reported) | Plan view only, to a list of parts without the switch-node test pads and snubbers; no threshold, no layer |

`cluster_check.py`: overlap and coverage are real tests. The decoupling test measures courtyard to courtyard on the stated side of the IC body, not capacitor pad to pin: C502 (INA228 VS) 4.8 mm, C114 3.6 mm, C1011 3.2 mm, C701 3.1 mm, C1215 3.0 mm, C1604 2.7 mm centre to centre all pass [calc, module pin convention]. Ports are tested for lying on the box, not for the net being there. Hot loops: only that the references exist. Keep-outs: only that they have area (the "no part over 2.8 mm here" zone is never compared with part heights).

Requirements of the earlier critic that still have no mechanical check: one-way power flow; hot blocks apart; distance of crystal / ADC / sense from switch nodes with a limit; humidity sensor distance from hot parts and bus copper; leads crossing blocks; hot-loop area against the EVM (19.3); decoupling to the pin; ratsnest length and crossings (19.3); PV creepage against low-voltage connectors (0.1 mm is printed and passes); list of parts over 5 mm (1.4); bus rows in `trace_widths.md`; plug and finger room; screw near each plug group; test-pad grid; fall-back landing pads (16.4).

## 6. MEDIUM

- M1. Hot-loop figures in the JSON / README section 6 are polygons through part centres: charger 100 nF loop 13.6 stated, about 43 mm2 through the pads; boost 13.2 stated, about 32 mm2 [calc]. "Buck input loop incl. 4.7 uF row" (C109, Q101, Q102, C110) strings two capacitors as one and is not a loop. The 1210 row is vertical with all ground pads on the far side (y 32.41), so its return is a 90 mm2 top-layer hook or vias to the plane [calc]. Fix: compute from pads; consider the 1210s turned 90 degrees across the Q101 / Q102 boundary.
- M2. Boost module: QL gate pad is at the far NE corner (25.6, 28.3), R1223 on the IC's W side: LO path 5.6 + 23.6 = 29 mm; HO 6.7 + 18.0 = 25 mm with R1224 on the E side and the gate on the W (`lm5123-q1.md` section 9 items 5, 6). C1215 (CSP-CSN) is 3.0 mm from pin 1 while C1223 sits at pins 1 / 2: swap. The 38 mm CSP / CSN pair passes the SW test pad TP1203 and must cross the driver row or the compensation parts on the top layer; the EVM runs it on an inner layer, which P fills under the boost with `VLOAD_PI`, `SP1_OUT`, `SP2_OUT` (Yb 62.2 to 80.2).
- M3. RP2350 core regulator is not Figure 4 of the guide: L801 is turned 90 degrees, VREG_LX runs 5.3 mm past C801 and the +1V1 pad to the far pad (23.5, 21.9), C802 is beside the inductor, not between it and the chip (`rp2350_minimal_design.md` lines 183, 190: "closely follow our layout"). The module note admits it was not compared with the published board.
- M4. Bank bus on the bottom: the 15 A stub (Xb 122.19 to 128.29) is 6.1 mm, about 33 C rise by the file's formula [calc], 8.3 mm needed. The lane runs under both TPS16630 PowerPADs (U1302 at (123.3, 54.4) on the stub, U1301 at (140.3, 54.4)): their thermal vias and the bus exclude each other. Each end needs 12 or more vias (`trace_widths.md` rule) beside the INA228 shunt at (130.3, 40.9). `layer_count.md` gives the bottom a second copy, not the only one: needs a decision and a revised file.
- M5. Inner strips also run under via fields: `VLOAD_PI` under Q104, Q1204, L1201 and the boost's output ceramics; `SP1_OUT` under U1202's pad vias (`lm5123-q1.md` item 9). Drain-tab thermal vias are not at ground. The 5 / 6 mm inner widths will not survive.
- M6. The charger module asks "S side is the quiet side: keep switching blocks away from it". P puts the Pi regulator 0.2 mm below it: U1001 (64.1, 37.5) is 11.6 mm from J101 / the TS line and 14 mm from the ILIM and ICHG parts [calc].
- M7. Humidity sensor at (1.8, 89.4): on an edge, but at the corner of the charger (5.8 to 8.8 W), 24.9 mm from Q101, at the opposite end from the vent (left wall). README asks "as far as possible from the charger, boost and buck".
- M8. Fuse F301 at (98.9, 40.9), 1.1 mm from the Pi regulator box and 6.5 mm from L1001's courtyard: `fuses_lowprofile.md` concern 7 puts the 10 A blade fuse at 80 % at 85 C "with no margin". Seated height still unmeasured (15.0 against 15.5). Polymers: C128 / C138 (105 C category, 5000 h) stand under pedestal A between the charger and the Pi buck; `thermal.md` item 13: life not calculated, and no life formula is in the repo.
- M9. Through-hole joints against underside boxes: MCU box 0.05 mm from the battery header courtyard, 0.2 mm from the fuse holder; always-on box 0.17 mm from TP1001 and 0.29 mm from JP1001. TP1001's hole pad at (81.03, 22.78) is 0.42 mm from R701 (solar leg, up to 87 V) [calc]: a load wire soldered there pokes through next to it. Two-sided assembly (which side second, hanging parts) cannot be judged: no part masses or assembler rule in the repo.
- M10. Leads not in the check: the Pi-USB cable to J1402 (91.3, 58.3) crosses the hub from the lower edge, past the 15 mm fuse; the pack-A NTC pair crosses the Pi buck to J101; the Starlink lead and the Pi's Ethernet run under the board to the opening at Xb 114 to 117.6, under the crystal, the SWD pads and the port references (8 mm zone, exchange 22).
- M11. USB pair: 116 mm by Manhattan distance from the USB module's port (155.65, 80.6) to the MCU's port (98.0, 22.1) [calc], PACKING says about 70; it must change sides, and on the bottom its reference is inner 2.
- M12. PV: PV block courtyard 0.1 mm from J402 (an outside lead); the PV_POS feed to the always-on module's port at (62.36, 25.6) crosses port 1 and ends 7.4 mm from the Pi header's footprint, with no corridor and no check. Creepage figure for 60 V coated (16.2) still not set.
- M13. Rule 1.4 list of parts over 5 mm with positions is missing (see section 2, M4).
- M14. Hub: TP304 (gate of Q301 / Q302) and TP306 (their common source) are 24 to 30 mm from the nodes they probe, at the fuse end: long stubs on a charge-pump gate. Spares: VLOAD port on W only; U1302's IN pins are at x 21.0, 17 mm inside, across channel 1.
- M15. JP101 (charger link) courtyard is 0.1 mm from C138 (7 mm can); workable from the S side only.

## 7. LOW

- L1. LM74910 switch: HGATE net spans 18.5 mm, DGATE 12.7 mm (`lm74910-q1.md` items 2, 5).
- L2. Polymer can bodies come to 0.98 mm from the top edge (courtyard 8.96 across an 8.5 mm body), rule 1.0.
- L3. Flash: QSPI SD1 / SD2 17 and 16 mm to the far pin row.
- L4. Dock R lead crosses the PV plug's wires in bay R (PV header is the outer one).
- L5. Rests R2 and R7 are inside the rail bands; CAD took them, the script does not test it.
- L6. README section 1 text "all parts on the top side" and `cluster_check.py`'s top-only test describe the module frame; the three underside modules rely on PACKING only.
- L7. `DEPTH_NOW`, `END_TH`, `UNDER_END`, `BOSSES` in `floorplan_pack.py` are older than exchanges 23 to 26.

## 8. What I could not check, and why

- EVM hot-loop areas and the true orientation of the EVM's FETs and ceramics: the figures have no scale (`bq25756evm.md` section 7, `lm5123evm.md` 7.1) and I rendered no page. The 1.2 x rule stays unevaluated.
- Pin-1 corners: I used the module's stated rule on the real footprint pads. If a def meant another corner, the pad-to-pin distances in H7, H8, M2 change; C1 does not.
- Polarity of the polymer pads (which pad is +) is not fixed in the modules.
- Plug room: USB-C plug length, GH wire bend, Mini-Fit plug under the lid at the new positions: no figures in the repo.
- Two-sided reflow: no masses, no JLCPCB rule on disk.
- Capacitor life at 85 to 118 C: no life formula in `bulk_caps.md`.
- Thermal figures for P: `thermal.md` is for the old enclosure.
- Missing parts of rule 16.4 (3.3 V to MCU link, landing pads for an external charger): no such part is in any intent file, so no module has them; that is an intent question.
- Arrangement Q, layouts A to C, `b10_pi_b`, `b12_boost_b` beyond the shared core: not reviewed.
- The drawings `out/floorplan_P.svg` and `out/modules/*.svg` were not looked at by eye.
