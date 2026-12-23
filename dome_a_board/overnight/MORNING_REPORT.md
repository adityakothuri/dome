# Morning report, night of 1 to 2 Dec 2026

Branch `overnight/2026-12-01` in `~/dome-a-pcb`. Nothing pushed, merged, ordered or deleted. Full log: `overnight/STATE.md`.

## 1. Bottom line
There is still no schematic and no board: the project is before Gate 1, and the ground truth forbids drawing sheets until you sign it, so I did not. The design on paper is closer to sign-off than last night: the netlist now matches your decisions (no boost, fallbacks in), the checks on it are ones an engineer can trust, and every open problem is written down with numbers. It is **not ready for Gate 1**, and two things look structural: the pack isolation you asked for does not fit the frozen board yet, and the sealed box still cannot shed its heat.

## 2. Numbers
| | Start | End |
|---|---|---|
| KiCad ERC (empty project) | 0 | 0 |
| KiCad DRC (empty project) | 1 (no outline yet) | 1 (same) |
| Netlist | 571 parts, 292 nets, boost still in | 542 parts, 278 nets, matches D-022 |
| Electrical rule script | did not exist | 22 rules; 36 open findings listed, none hidden |
| Seeded faults caught | 1 of 4 (reviewer's test, 1 Dec) | 87 of 87, 9 blind spots listed |
| Requirements | 0 of 172 passing | 0 of 178 passing (6 added, nothing marked without evidence) |
| Loops / commits / critic reports | | 9 loops, 26 commits (with this one), 5 reports in `state/CRITIC/2026-12-02_*` |

## 3. What changed, most important first
1. **Starlink block redrawn for "no boost"** (B12): switch, breaker 6.1 / 8.2 / 10.4 A, a header rated for the dish current, force-on jumper, output clamp moved to where TI draws it.
2. **Checks rebuilt three times against the critic**: sense polarity, enable defaults, 30 set-points with tolerances, every connector, fallback wiring, stale-netlist detection, and the pin-for-pin diff the schematic will be held to.
3. **Fallbacks the ground truth requires** added: charger disable link, 3.3 V isolation link with bench feed, Starlink force-on. Solar reverse FET gets a fast turn-off diode.
4. **Pack isolation taken to a full change list** for 3 and 4 packs (`state/calcs/pack_isolation_a2.md`). Not applied: see section 6.
5. **Calcs re-run without the boost**: thermal, derating, idle current, GPIO map, trace widths, layer count. New calcs: negative solar surge, short at the dish lead, temperature-lead protection.
6. `state/GATE1_SUMMARY.md` rewritten (status NOT READY). Schedule re-plan in D-025.

## 4. Needs Adi
1. **Three or four packs, and must "can't charge each other" survive one failed FET?** Four packs adds about 126 parts and 2,050 mm2 of courtyard; three adds 73 and 1,014. Neither is shown to fit.
2. **One bench afternoon on a BQ25756 evaluation board** before the battery netlist is fixed, plus two no-board tests: the dish at 12 to 14.6 V, and current between two real packs.
3. **Reversed-pack rule**: "unplug the panel, wait 30 s, then change an A pack", or a different battery stage.
4. **The Genasun GV-5 fallback cannot be used with two panels in series** (27 V max, common positive). Panels in parallel, another charger, or no fallback (RISKS R-013).
5. **Schedule (D-025)**: Gate 1 Dec 4 to 5 at best, order Dec 14 to 16, boards Dec 24 to 29. Cut spares, outside-sensor port, rail LEDs?
6. **Heat**: charger FET 134 C worst case against 130; pack may only charge below 45 C.
7. **Fuses and breakers do not coordinate** (`state/calcs/protection_coordination.md`, 30 of 62 rows fail): with one pack on the bus, a held dish fault plus the Pi opens the 10 A main fuse before the breaker acts. Options there; my pick is keep 10 A, tighten the breaker after the dish bench test, add a firmware interlock.
8. My choices on the branch, yours to confirm: Starlink header is the same part as the dock ports (D-027); temperature-lead protection netlisted but not fitted (it moves the cold cut-off to -4.9 C); main fuse 10 A or 15 A.
9. Requirements the design misses as worded: absorb voltage worst case 14.10 V (asks 14.2 to 14.4), charge ceiling 8.03 A nominal (asks 8 A hard), Pi rail 5.163 V (asks 5.1 V +/-2 %).
- Rule changes: none loosened. One reading to choose: capacitor voltage against the surge clamp level or the working voltage (both are printed).
- UNVERIFIED: lead and pack inductance; dish plug rating and start-up current; 18 AWG terminal for the new header; status LED part; pack and panel datasheets.

## 5. Disagreements with the critic
None on substance. I was wrong once: I first kept the old Starlink breaker, and the critic showed it sat above the connector, wire and fuse. Fixed in D-027.

## 6. Blocked
- **Pack isolation into the netlist.** Tried twice on paper (a1: 7 high findings; a2: 8 high). What is left is a bench test, your rulings and a packed layout, not more paper.
- **Floorplan.** Best layout is 32 of 34 checks, without the isolation parts. It cannot pass until the pack decision fixes the parts list. Picture: `overnight/renders/floorplan_V6_D96_not_passing.png`.
- **Schematic sheets and board renders**: none exist to render; Gate 1 comes first.

## 7. Next, top 3
1. Your answers to items 1 to 5 above (15 minutes with `state/GATE1_SUMMARY.md` section 7).
2. Bench: BQ25756EVM afternoon, dish test, pack-to-pack test.
3. Then: battery blocks revised, floorplan on the frozen outline, Gate 1.
