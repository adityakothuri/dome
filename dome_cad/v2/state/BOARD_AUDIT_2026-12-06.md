# Dome A board: audit and system simulation, 6 Dec 2026 (enclosure session)

Board as it stands: `~/dome-a-pcb` HEAD 1ddf02e. That is the intent netlist (435 refs, 199 nets, library V8) plus floorplan V19 on outline V10. No KiCad schematic or PCB exists yet, so there is no ERC or DRC to run.

How it was run:
- Every script ran on a `git archive` copy in my scratchpad. Nothing in `~/dome-a-pcb` was written.
- The simulation is `v2/scripts/board_sim.py`. Its results are in `v2/out/board_sim/`.
- It is a SYSTEM simulation: minute-by-minute energy, control and heat, using the board's own figures. It is not SPICE: there is no schematic, and ngspice is not on this Mac.

## 1. The board's own checks, re-run

| Check | Result | Notes |
|---|---|---|
| `intent_check.py --check` (bookkeeping) | PASS | 8 blocks, 435 parts, 199 nets, 1093 pins; the stored netlist matches a fresh build |
| `intent_seed_faults.py --no-kicad` | PASS | 285 of 285 seeded faults caught by the right rule; 12 known blind spots |
| `intent_rules.py` (electrical rules) | FAIL, 33 rows | All 33 are on the PLAN's proposed exception list, which **you have not signed**. Breakdown below |
| `floorplan_pack_v11.py` on layout V19 | 4 FAIL rows | corridors, flow, shared nets, check summary. These are the known placement and routing items (43/48 on their own count) |
| `state/calcs/*.py`, 49 scripts | 39 run; 10 stop or crash | See section 2 |

The 33 electrical-rule failures, by kind:

1. **Charger input caps (23 rows, R6).** The 100 V caps on the PV input sit at 52 % of rating at the 52 V cold open-circuit voltage (limit 50 %). The polymer caps reach 87 % at the TVS clamp (limit 80 %).
2. **Regulator setpoints at worst-case tolerance (3 rows, R4).**
   - Charger hold: 13.38 to 13.57 V against 13.4 to 13.6.
   - Charger absorb: 14.10 to 14.31 V against 14.2 to 14.4.
   - Pi 5 V rail: 5.071 to 5.245 V against 4.998 to 5.202.
   - Nominal values are inside in all three.
3. **Connector current (3 rows, R18).**
   - **J1001, the Pi harness: 175 % of its derated rating** if the buck's 9.8 A limit flows through two circuits.
   - The dock headers J401 / J431: 111 %.
4. **Soft-termination caps not available at JLC (2 rows, R26).**
5. **Missing values (2 rows, R8).** The button LED resistors R1701 / R1702 are still TBD.

## 2. Calc scripts that are stale against the current netlist

These no longer run. Their numbers in the .md files predate the change that broke them:

| Script | Stops with | Meaning |
|---|---|---|
| `trace_widths.py` | U501 declared INA228, part is INA237 (D-060) | **trace widths not re-derived since D-060** |
| `protection_coordination.py` | F401 note no longer names the wing pack's protection current | fuse coordination for the docks not re-run since the pack identity change |
| `idle_budget.py` | U302 EN fed from PK_A1, not VLOAD / CHG_BUS | idle budget not re-run on the current topology |
| `port_switch.py` | port FETs Q401 / Q402 / Q431 / Q432 no longer exist (D-029 cut) | obsolete script |
| `pack_isolation_a2.py`, `two_pack_a.py`, `shrink_options.py` | missing stage / module names | history |
| `board_flex_v19.py`, `post_heat_V10.py`, `post_options_V19.py` | need command-line arguments | not failures |

Derating (`derating.py`): **17 FAIL**, 12 NOT FOUND, 20 NO RULE, out of 120 rows. The ones that matter most:
- **D201 PV TVS:** stand-off is 106 % of 1.1 × cold Voc (57.2 V needed, 54 V part), and its clamp is 102 % of the BQ25756's absolute maximum at a full pulse.
- **D1204 Starlink TVS:** 145 % against the switch FETs, if the 36 V part stayed.
- **L101:** at 81 % RMS.
- **L1001:** at 93 % of saturation in a fault.
- **F301:** at 101 % (dish 60 W + Pi 5 A from one A pack at 9.2 V).
- **J1001:** at 109 %.
- **Dock connector power pins:** at 97 % with one pin open.

`pi_rail.py`: **the TPS56837 junction reaches 137 °C at 45 °C ambient** (limit 130). The board's design ambient inside A is 70 °C.

## 3. Cross-check with the enclosure: wing pack identity

- **The board assumes** the wing (dock) packs are **PR-CU-R567**: 84.48 Wh, 3.3 A maximum charge, 7 A protection (DECISIONS 457, 645).
- **The enclosure has been built since 30 Nov (D21) around** **BatterySpace product 266**: 12.8 V, 6.6 Ah, 84 Wh, 16 A PCM, 140 × 56 × 65, on edge in the wing.

Same energy, different pack: charge limit, protection current, fuse coordination and the NTC all depend on which one it is. **Adi to confirm which pack goes in the wings.** Both sessions then align.

## 4. System simulation (`v2/scripts/board_sim.py`)

**Model**, every figure from the board's files unless marked:
- **Solar:** two 100 W panels in series, derate 0.8 (ASSUMED), half-sine day scaled to peak-sun hours (PSH).
- **Charger:** BQ25756 at 95 %. Ceilings are 7.34 A with the Pi running and 2.21 A with no host.
- **Charge paths:** A at 3.0 A, docks at 2.85 A. Docks charge only while the Pi runs.
- **Temperature gate:** each A pack stops charging above 44.8 °C (a_pack_temp_gate.md).
- **Bank:** ideal-diode OR.
- **Loads:**
  - Pi: 4.24 W at 90 %, hardware cut at 10.44 V and restart at 11.85 V.
  - Dish: 30 W, only above 20 % state of charge.
- **Box:** sheds 0.32 W/K (board RISKS R-011: 8 W at 25 K). The enclosure's own estimate is 0.44 to 0.56 W/K. Heat capacity is 1900 J/K (my estimate).
- **Outside air:** Salonga in January, in shade: 22 to 31 °C (ASSUMED).

| Scenario (5 days unless noted, 60 % start) | Harvest Wh/day | Bank at end | Lowest | Dish h/day | Hottest air in A | A packs blocked from charging, h of daylight/day |
|---|---|---|---|---|---|---|
| 1 Typical: 4 PSH, dish 4.65 h, Pi always on | 263 | 77 % | 50 % | 4.65 | **51.0 °C** | **9.1** |
| 2 Same, box sheds 0.5 W/K | 266 | 82 % | 50 % | 4.65 | 45.3 °C | 0.2 |
| 3 Hot spell, 34 °C shade | 261 | 74 % | 50 % | 4.65 | 53.1 °C | 9.4 |
| 4 Cloudy week, 2 PSH (7 days) | 248 | **49 %** | 39 % | 4.65 | 51.1 °C | 8.1 |
| 5 Pi hung, no host (dish off) | 78 | **7 %** | **1 %** | 0 | 45.7 °C | 8.1 |
| 6 Dish all day (SPEC 1.5) | 490 | **15 %** | 5 % | 13.5 | **56.6 °C** | 9.2 |
| 7 Scheduled Pi (4 × 30 min), dish 1 h | 48 | 98 % | 59 % | 0.5 | 38.0 °C | 0 |
| 8 = 1 with the heat gate off | 266 | 82 % | 50 % | 4.65 | 54.1 °C | 0 |
| 9 = 4 with the heat gate off | 258 | 73 % | 50 % | 4.65 | 51.6 °C | 0 |
| 10 = 6 with the heat gate off | 586 | 20 % | 9 % | 16.6 | 59.9 °C | 0 |

What it shows:
1. **Heat decides how well the board charges, not the charger.**
   - With the box shedding 0.32 W/K (the board's own figure), the air inside A passes 44.8 °C for about 9 daylight hours every day.
   - Both A packs are then barred from charging for most of the solar day. Only the wings charge, and once they are full the rest of midday's PV is wasted (plot: `out/board_sim/sim_scenario1.png`).
   - On a typical schedule that costs little: scenario 1 harvests 263 Wh/day against 266 for scenario 8.
   - In a cloudy week the bank ends at 49 % instead of 73 %.
   - With the dish on all day it costs 96 Wh/day and 3 h of dish time.
   - At 0.5 W/K (the enclosure's estimate) the problem almost disappears. **The closed-box test (critic F3, RISKS R-011) settles which figure is right. It is now the most important test on the kit.**
2. **A packs live at 45 to 57 °C every day** in scenarios 1, 3 and 6. That is above the 45 °C charge limit, and it ages LiFePO4 faster. Worth asking BatterySpace for the LF-H's storage and discharge temperature limits.
3. **A hung Pi starves the kit.**
   - With no host, the charger falls to 2.21 A on the A paths only, the docks never charge, and the A paths are heat-blocked at midday.
   - Harvest drops to 78 Wh/day and the bank is flat in about 4 days.
   - The board has no recovery timer (cut in D-029/D-030). So the Pi's own hardware watchdog must be enabled in the field image. That is a firmware item, not a board item, but it must not be forgotten.
4. **Dish on all day (SPEC 1.5) is not sustainable at 4 PSH:** the bank falls to 15 %. This agrees with the board's own energy_v6 verdict. The rev10 schedule (4.65 h) is sustainable with margin.
5. **Pi under-voltage cut:** it cuts once at 10.44 V in scenario 5 and holds the Pi off until 11.85 V, as designed. There is no chatter.

Limits of this simulation:
- It is not a circuit simulation: no transients, ripple, loop stability, inrush or surge.
- The pack OCV curve and the CV taper are typical shapes.
- Pack temperature is taken as the box air (no lag beyond the box).
- The wings are taken at outside air + 3 K.
- The panel derate and the climate are assumed.
- The box heat model is one lumped node. Its conductance (0.32 to 0.5 W/K) is the biggest unknown.

## 5. What to do

| # | Item | Owner |
|---|---|---|
| 1 | Closed-box thermocouple test of A in shade, with the Pi and a 5 to 8 W heater for the charger | Adi (bench) |
| 2 | Decide the wing pack: product 266 (CAD) or PR-CU-R567 (board) | Adi |
| 3 | Sign or reject the 33 proposed rule exceptions. The Pi harness at 175 % and the PV TVS stand-off are the two to look at first | Adi with the board session |
| 4 | Re-run `trace_widths.py`, `protection_coordination.py` and `idle_budget.py` against the current netlist | board session |
| 5 | Pi buck at 137 °C junction at 45 °C ambient: a heat path, or a bigger buck, before layout | board session |
| 6 | Pi hardware watchdog in the field image | firmware |
| 7 | If the box test shows about 0.32 W/K: let the A packs charge into the evening, or move more heat to the lid | board + enclosure |
