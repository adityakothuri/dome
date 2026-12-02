# Round 18 handoff (1 Dec 2026): stopped by session close. NO PASS. Best: `layout_V6_D96.json`, 32 of 34 checks

Not committed. Nothing placed in KiCad. Not reviewed. `PACKING.md` has NO "Round 18" section yet (not written: session closed); this file stands in for it.
`out/V6_positions.txt`, `scripts/pack_seed_faults_v6.py`, `out/seeded_faults_V6.txt` were NOT made (no passing layout: seeded faults 0 of 0). The stretch-limited run (Xb 73.5..147) was NOT run; by arithmetic it fails `stretch`, because the dock R header stands at Xb 69.04..75.44.

## 1. Result per D (checker re-run at the end; the check files match the layout files on disk)

| D | Layout file | Check file | RESULT line | Pass / fail |
|---|---|---|---|---|
| 94 | `state/placement/layout_V6_D94.json` | `out/V6_D94_check.txt` | `RESULT V6_D94: FAIL (overlap, access, corridors, shared nets, metal)` | 29 / 5 |
| **96** | `state/placement/layout_V6_D96.json` | `out/V6_D96_check.txt` | `RESULT V6_D96: FAIL (corridors, shared nets)` | **32 / 2** |
| 98 | `state/placement/layout_V6_D98.json` | `out/V6_D98_check.txt` | `RESULT V6_D98: FAIL (corridors, returns, shared nets, routes)` | 30 / 4 |

D below 94 was not run. There is no smallest passing D.

Failing at D 96 (signal lanes only, all from the left end of the board to the MCU / port references under the charger):
- `corridors`: lane L_port2_shared_3 (P2_NTC_ADC) is 300 mm long for ports 117 mm apart (limit 1.5 x + 10).
- `shared nets`: I2C_A does not reach the humidity sensor (L_sht_shared not routed); I2C_PI_SCL / I2C_PI_SDA have no lane (L_pisig_mcu not routed); P2_VBUF, P2_VDIV have no lane.

Extra at D 94: `overlap` charger / port references by 26.4 x 1.5 mm (the charger sits 2 mm lower; MCU turned 270 is 30.0 mm tall with the references above it: this quiet-zone stack needs D 96); `access` + `metal`: humidity sensor 24.4 mm from Q1202 of the Starlink switch (limit 25; at D 94 the notch holds the switch 2 mm lower).
Extra at D 98: the lanes route differently (charger 2 mm higher): L_pisig_mcu 344 mm, R_3V3_AON_pi 102 mm, +3V3_AON in 3 pieces (`routes`), bottom ground fill cut into 3 regions by bottom lanes (`returns`), five port reference lines without a lane.

## 2. Figures at D 96 (from `out/V6_D96_check.txt`)

- `flow` PASS. Starlink round trip 14.38 mohm (limit 15.0; round 17: 25.28). +5V_PI 1.39 mohm out / 1.13 back (limit 2.0 each way; round 17 return 2.23).
- PV_CONN_P 1.93 mohm (target 2.38; round 17: 4.05): top 4.25 mm + bottom 4.25 mm copy, joined by the header's through-hole pin and a via field at the fuse. No outline override, no pin change.
- VBAT_SYS 2.26 mohm (target 4.21): 64.5 mm at 14 mm on the BOTTOM, a via field at each end.
- Pack balance: A1 9.95 / A2 14.48 mohm round trip, worst share 57.9 % (limit 64).
- `inside` PASS with NO override: the enclosure regenerated `board_envelope_v5.json` (cut from Yb 0.5, 22 010 mm2); `outline_V6.json` was regenerated from it.
- Flow WARNINGS (D-023): 10. Worst: 'PV to battery A2' 40 mm back on Xb / 97 on Yb; 'PV to battery A' 34 / 97; 'battery A2 to Starlink' 53 / 58; 'battery A2 to the Pi' 47 / 62.
- Lower stretch (Xb): dock R 69.04..75.44, [port 1 75.44..93.84], battery 1 93.94..104.2, battery 2 109.2..119.46, Starlink group 122.87..137.55, dock L 140.55..146.95. Gaps 18.5 / 5.0 / 3.4 / 3.0 mm. All Mini-Fit, mating -Yb. Pi harness header: left leg inner edge, mating -Xb. PV header: right leg top edge, mating +Yb (as round 17).
- Posts that differ from the envelope's 14: (6.5, 28) -> (14.2, 14.0); (170.5, 12) -> (179.0, 44.5); (107, 29.5) -> (105.5, 29.5); (71.5, 31.5) -> (71.2, 33.0). (118, D-3.5) is back at the envelope's place. Rests: in the layout file (`rests`), not tabulated.

## 3. What changed

No checker file was touched (`floorplan_pack.py`, `pack_checks5.py`, `pack_checks6.py`, `outline.py`: unmodified, so G2 was not re-run). No module file was touched. No outline override exists.
- `scripts/make_outline_v6.py`: docstring / status text; post list MOVES (section 2).
- `scripts/floorplan_gen_v6.py` (its docstring lists the arrangement): row shifted 5.4 mm right with port 1 hard against the charger, column between stage 2 and port 2 now 14.5 mm; charger output on the bottom; PV + doubled; bar moved so both stage nodes come straight up; switch lying as high as the notch allows; Starlink load bus and feed on the bottom (8 mm), feed return = bottom strip + TOP strip down the column; Pi load bus = inner 2 + bottom part `PI_DOWN` (keeps inner 2 behind the headers free); port 2 feed return split 6 A inner 1 + 6 A bottom; PORT2 return on top; port 2 2.7 mm higher; MCU turned 270; `ret()` takes a width list, way points and field hints; `small_rails(mods=)`.

## 4. What I was trying next, and why

The two failing checks are one problem: about six lanes must go from port 2, the left leg and the left strip to the MCU through the 12 mm inner-2 channel behind the headers (Yb 25.6..37), and the lane router is order-dependent.
- L_switch_mcu (SL_IMON) runs down the left edge and along the lower edge on inner 2: it shuts the left leg off, so the Pi I2C pair finds no way. Port 2's own lanes then wall off Xb 163..169.
- Tried and NOT better (all back to 2 to 4 failing checks): Pi I2C first; Pi I2C second with the switch lane last (P17); MCU turned 90; charger lane steered round the port references; switch lane steered over the top; post (105.5, 29.5) moved between the battery headers (P16: same two fails, so the post is not the choke).
- Not tried: a lane routine that draws the left bundle in one planar order (port 2 sense lowest, Pi I2C round port 2's sense pads, references above, sensor last), or a second channel (e.g. raise the stages 2 mm), or the Pi signal cluster moved out of the leg.
- D 94 needs the quiet zone re-stacked (references beside, not above, the MCU) and the humidity sensor rule met with the switch 2 mm lower.

## 5. Open assumptions and build-access remarks

- Battery A2 path, Starlink header group and comparator strip are PROVISIONAL as before. Battery 2 to Starlink gap is 3.4 mm, Starlink to dock L 3.0 mm: finger room 3 mm is met on the stretch at D 96.
- Two returns are split or in two parts in series (port 2 feed; Starlink feed); several returns join their bus ends by fields up to 9 mm away. The checker accepts them; a reviewer should look.
- Starlink margin is 0.62 mohm of 15.

## 6. Scratch, can be deleted

- `out/floorplan_P0.svg`, `out/floorplan_P2.svg` .. `out/floorplan_P17.svg`, `out/floorplan_SH.svg` (trial drawings; NOT `out/floorplan_P.svg`, which is older).
- `out/tmp/r18/` (trial layouts, check files, probe / map scripts, backups `floorplan_gen_v6_r17.py`, `floorplan_gen_v6_final32.py` = the generator now in `scripts/`).
- `out/tmp/r17/layout_R18_base.json` (one timing run made at the start of round 18).
