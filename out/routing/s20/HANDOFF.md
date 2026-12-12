# Routing handoff (session 8 end, 11 Dec 2026)

Board: `kicad/dome-a-core/dome-a-core.kicad_pcb`, 6 layers (D-097): F.Cu / In1 GND / In2 sig / In3 sig / In4 GND / B.Cu, 1.6 mm, 2 oz outer.
State: kicad-cli DRC **0 errors, parity 0, 83 unconnected**; power-pour neck test 20 zones (= the 424ab43 baseline). Commit: see `git log -1` (message "session 8 handoff").
History and reasons: state/DECISIONS.md D-094 .. D-097; per-link blockers: `out/routing/s20/blockers.json`.

## The gate (run after every change)
    kicad-cli pcb drc --format json --schematic-parity --severity-all --refill-zones -o OUT.json BOARD
    python3 scripts/drc_summary.py OUT.json --items 3
    kipython scripts/d095d_neck.py BOARD [--all] [--per-net]     # power-pour necks vs trace_widths.md width x 1.1
Keep a change only if errors 0, parity 0, no net's unconnected count rises, and no zone (or, with --per-net, no net)
gets more eroded islands than before.

## Scripts (usage lines)
- `python3 scripts/route_guarded.py ABS_BOARD JOBS.json LOG.jsonl [--grid 0.05] [--safe 0.04] [--retry-soft] [--neck | --neck-net] [--stitch]`
  one job at a time via route_astar --write, kept only if the gate passes. `--neck` per zone, `--neck-net` per net
  across layers, `--stitch` adds a same-net 0.85 / 0.3 via in a pour island the route cut off, then re-judges.
  Verdict text "rejected errors 0 ... worse {...}" means a net got worse (usually a power pour split), not DRC errors.
- `kipython scripts/route_astar.py BOARD JOBS.json [--write]` job keys: net, start_pad, goal_pad | goal, width,
  layers, via [d, drill], soft_zones (True / list / "GND"), ignore_sig, in1_forbid boxes, layer_cost, gnd_inpad,
  inpad, goal_pour, fanout_via. Layers include In3 / In4 when enabled.
- `python3 scripts/jobs_from_drc.py DRC.json OUT.json [--nets a,b] [--d095a]` jobs from the unconnected list.
- `python3 scripts/d095g_box_jobs.py DRC.json OUT.json x0,y0,x1,y1 BOARD` jobs for links in a box, real net classes
  applied to via sizes (Default 0.45 / 0.2, GND 0.6 / 0.3, Power / PV 0.85 / 0.3, Stage 0.6 / 0.3), In1 hops, soft.
- `kipython scripts/d095c_jobs.py BOARD IN.json OUT.json` adds In1 hops with keep-out boxes (U101 fan-out, SW, gates).
- `kipython scripts/fr_export.py BOARD OUT.dsn --simple --d095a [--unfix-sig]` Specctra DSN: fills as planes,
  In1 / In4 power layers, classes rewritten, existing copper fixed (`--unfix-sig`: signal copper rippable).
- Freerouting 1.9: `java -Xmx2g -jar ~/.local/share/freerouting/freerouting-1.9.0.jar -de X.dsn -do X.ses -mp 30 -mt 1`
- `kipython scripts/fr_import.py BOARD SES OUT` (adds new copper only) / `kipython scripts/fr_import_replace.py BOARD SES OUT NETS.txt`
  (replaces the listed nets' copper; for --unfix-sig runs).
- `kipython scripts/fr_pour_guard.py BEFORE.kicad_pcb AFTER.kicad_pcb NET,NET [--write]` removes routed copper that split pours.
- `python3 scripts/merge_guarded.py ABS_PROJECT_BOARD ABS_CANDIDATE_BOARD LOG.jsonl` adds a candidate's new copper net by net under the gate.
- `kipython scripts/d095e_stitch.py BOARD [--net N] [--write]` one stitch via per pour island without one.
- `python3 scripts/d097_diag.py ABS_BOARD DRC.json JOBS.json GUARD.jsonl OUT.json` per-link first blocker (a / b / c / d / e).
- `kipython scripts/d097_viasite.py BOARD REF.PAD [--soft]` legal via spot within 3 mm of a pad?

## Gotchas
- **.kicad_pro overwrite:** any pcbnew SaveBoard of a board loaded from OUTSIDE the project folder over the project
  board rewrites `dome-a-core.kicad_pro` with KiCad defaults (all rules gone). Load and save in the same folder; do
  candidates in a scratch folder holding copies of .kicad_pro / .kicad_dru / *.kicad_sch; `cmp` the .kicad_pro after
  every kipython save (a copy is in `out/routing/s20/pro_pre6.json`).
- **DSN via naming:** KiCad names via padstacks `Via[0-N]_D:d_um` with N = copper layers - 1 (`Via[0-5]` on 6 layers).
  fr_export now uses `Via[0-5]`; on another layer count fix the regexes or the export half-processes silently.
- **Freerouting autoroute_settings:** a hand-added `(autoroute_settings ...)` block without `(vias on)` makes 1.9 route
  with NO vias. Keep `(vias on)`; In1 / In4 `(active off)`.
- `pgrep -f pattern` in a wait loop also matches the loop's own shell; wait on `kill -0 PID`.
- Freerouting 2.4.1 is not usable on this DSN (flat at ~248 unrouted, 2656 violations).
- GND detection in job builders must be exact (`net.split("/")[-1] == "GND"`): SL_DGND etc. are Power class.

## What is left (83) and why (blockers.json, 63 links diagnosed)
a 21 (a path exists but splits a power pour: P2_DC_MID, P2_PK, PK_A1, A2/A1/P1_DC_MID, P1_PK, PK_A2, VBAT_SYS ...);
c_hard 19 (no via site within 3 mm: fine-pitch IC pins U437 / U324 / U304 / U407 / U105 / U101.29/34/35 / U1001.1);
c_pour 12 (a via site only if a pour yields: FET gate pins Q108 / Q306 / Q328 / Q408 / Q434 pad 4, R107 / R109 ...);
e 8 (blocked by other signal copper). Not tried: the 0.4 / 0.2 in-pad (POFV) pass on the open pads (D-093a rule).
