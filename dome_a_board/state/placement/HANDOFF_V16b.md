# Floorplan handoff, round 28b, V16b (3 Dec 2026, final fixes)

**SUPERSEDED (4 Dec 2026) by V17: `state/placement/HANDOFF_V17.md`, `state/placement/layout_V17_D88.25.json`.** V16b could not hold the
D-044 shunts, U502 or the D-046 .. D-060 parts (critic overnight_5 C1, H1, M1); keep this file as history only.

**Status: DRAFT, not reviewed, not placed in KiCad.** Plan: `state/placement/layout_V16b_D84.json` (generator `scripts/floorplan_gen_v16b.py 84`,
a copy of `floorplan_gen_v16.py`, which is untouched). Netlist V7, outline `state/placement/outline_V8.json` unchanged.
Check: `out/V16b_D84_check.txt`, **32 of 36** on checker V9 (files not edited). Seeded faults **12 of 12** (`out/V16b_seeded_faults.txt`).
Drawing `out/V16b_floorplan.svg` / `.png`. Generator log `out/V16b_generator_run.txt`. Decision: DECISIONS D-042.

**For the enclosure: outline, D, posts, every connector and every module box are as V16. One thing is new: rest R4.** Everything else in
`HANDOFF_V16.md` (connector table, post table, height-map blocks) still holds.

## What changed against V16 (and nothing else)

| Item | V16 | V16b | Why |
|---|---|---|---|
| Rest under J1001's far end | none (S9 only, about 40 mm away) | **R4 at (Xb 156.0, Yb -16.34)**, 4 mm rest, under the board | CRITIC 2026-12-04 M2: J1001 mates with up to 160 N (Molex PS-43045 6.2 item 7: 8.0 N per circuit x 20) |
| Pi-buck branch of VBAT_SYS (VLOAD_PI, VLOAD_PI_B, VLOAD_PI_T) | typed 2.7 A | **5.9 A** (+0.01 A jumper feed) | CRITIC M7; `calcs/bus_widths_v7.md` row "System bus to Pi buck" 5.9 A, 1.1 mm at 2 oz |
| VLOAD_PI_B width (bottom, along the lower edge) | 2.25 mm | **2.50 mm** (widest that fits; 6.0 down to 2.0 mm offered) | lower loss at 5.9 A |
| Via fields | sized at 1.0 A per via | **0.9596 A per via** (`calcs/layer_count.md` V6g rule 3) | CRITIC M7 |
| F_BB_P1 / F_BB_P2 (BAT_BANK, 12.7 A) | 13 / 13 | **14 / 14** | ceil(12.7 / 0.9596) |
| F_5V_PI (+5V_PI, 9.8 A) | 10 (Yb -33.5..-23.5) | **11** (Yb -33.5..-22.5, one pitch up) | ceil(9.8 / 0.9596) |
| F05 / F06 (Pi branch layer changes) | 3 / 3 at 2.71 A | **7 / 7** at 5.91 A | ceil(5.91 / 0.9596) |

Recount of every field at 0.9596 A per via: 14 fields, none short.

## Checks (checker V9, unchanged)

| Check | V16 | V16b | Note |
|---|---|---|---|
| reach | FAIL | FAIL | 68.9 mm, unchanged; owner relaxed the 45 mm rule |
| shared nets | FAIL (CHG_VABS, P2_NTC_ADC) | FAIL (CHG_VABS, P2_NTC_ADC, CHG_TS2_LEAD) | the router now finds no inner-2 / bottom lane for CHG_TS2_LEAD either (V16 drew it at 229 mm, over its 217 mm target) |
| corridors | FAIL (CHG_TS2_LEAD too long) | PASS | the over-long lane is no longer drawn |
| returns | PASS | **FAIL** | F_BB_P2 now 14 vias in one 14 mm row: the plane under BAT_BANK_P2 keeps 19.5 mm uncut at (168.5, 67.8), 19.7 mm needed, 2 of 79 slices. Two rows do not fit: the only 14-via field the checker accepts within 3 mm of Q433's tab is the one-row field (all positions searched, `scripts/v16b_fieldprobe.py`) |
| flow | PASS | **FAIL** | at the real 5.9 A the Pi feed (VLOAD_PI 2.0 mm x 66 mm + VLOAD_PI_B 2.5 mm x 99 mm = 17.8 mohm, 0.62 W) takes the four pack-to-Pi chains over their plan targets: 0.92 / 0.96 / 0.99 / 1.12 W against 0.78 / 0.78 / 0.91 / 0.91 W. V16 passed only because the branch was typed at 2.7 A |
| all others | PASS | PASS | rests now 4 |

**The two new FAILs are what the critic predicted** ("the width margin hides it today"): the numbers were hidden by the 2.7 A typing and the
1.0 A per via. Nothing in the checker was changed to pass them. What closes them at layout (Phase 4): the Pi feed as a pour, or on both outer layers
where the lower edge allows, to about 10 mohm; F_BB_P2 as two rows once the panel-button group can give 1 mm, or a second layer-change point on
BAT_BANK_P2 outside the 19.7 mm band. Electrically the 0.62 W and about 105 mV are on the buck's input side; the Pi's own 5 V budget
(`calcs/pi_rail.md` 3a, +5V_PI at most 2 mohm each way) is a separate check and passes (`flow` CALC line).

## Not done in V16b
- The floorplan's via-field model still uses 0.6 mm pads on a 1.0 mm pitch (`pack_checks5.VIA_PAD`, `VIA_PITCH`); the project via at 2 oz is
  0.3 / 0.85 mm and non-GND fields want 1.3 mm pitch (`layer_count.md` V6g rules 2 and 3). Real fields will be larger than reserved here.
- The two FAILs above; the lanes of `shared nets`; checker clean-up of stale parts (critic L2).

## D-044 (3 Dec 2026): per-pack charge sense, placement items
- Four 5 mohm WSLP2512 shunts in series in the charge paths, CHG_BUS side of each charge FET: R317 (A1, cell b03_iso), R337 (A2, b03_iso_m), R423 / R453 (docks, b04_iso x2). U502 PAC1954 (VQFN-16 3 x 3) + C507 in b03_bar next to U501. By area every box still fits (`calcs/charge_sense.md` 6: box / sum 1.80, 1.59, 3.08): floorplan not re-run.
- Each shunt sits in line with its cell's CHG_BUS stub (8.5 A copper, 1.9 mm) and the charge FET source; the stub is cut by the shunt, nothing else joins the two sides.
- Kelvin: each SENSE+ / SENSE- pair leaves from the inner pad edges of its own shunt (WSLP p.2, PAC p.22) and runs as a differential pair on inner 2 to U502; up to 1 k of trace allowed (p.6). The four SENSE+ pins are all on CHG_BUS in the netlist: route each from its own shunt pad, never from the CHG_BUS pour (no net-tie in the netlist; a DRC cannot catch it: review item).

## D-045 (3 Dec 2026): panels back in series, PV loop width
- The D-043 PV fault-loop row (12 A, J201 - F201 - D201, 3.0 mm one layer / 1.2 mm per side doubled) is withdrawn (`calcs/bus_widths_v7.md` re-run): the series string's Isc is 6 A, under the 7.4 A PV running row that the floorplan already carries. Nothing to widen; V16b was never widened for D-043, so the floorplan stands as drawn.
- Silkscreen at J201: "PV SERIES STRING, 60 V MAX" (same text on the bulkhead label).
