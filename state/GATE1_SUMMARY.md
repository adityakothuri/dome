# HUMAN GATE 1 package: Dome A core board

Status: **NOT READY for sign-off.** Rewritten 2 Dec 2026 on branch `overnight/2026-12-01` (the 30 Nov text described a 30 V boost, one pack in A and a 174 x 97 rectangle; all three are gone). Sign-off goes in `state/DECISIONS.md` under "HUMAN GATE 1". No schematic capture or placement starts before it.

What blocks the gate, in order:
1. **Pack isolation (D-024, D-026).** The class is decided (each pack on its own ideal diodes). The circuit is on paper only (`state/calcs/pack_isolation_a2.md`) and is not in the netlist: it needs one bench afternoon on a BQ25756 evaluation board, a written exception for a reversed pack, and 1,000 to 4,000 mm2 of board that is not there. Section 7, items 1 to 4.
2. **No floorplan passes on the frozen enclosure outline.** Best so far: 32 of 34 checks (`state/placement/ROUND18_HANDOFF.md`), without the isolation parts, without the spares and the outside-sensor port. Section 4.
3. **Heat.** The sealed box sheds about 10 W; a typical day puts 8 to 10 W in, and the charger must stop at a 45 C pack. Section 7, item 5.
4. **No datasheet for the packs or the panel.** Section 8.

## 1. What the board is, in plain words

Solar comes in, a charger fills a bank of 4-cell lithium iron phosphate packs (two inside Dome A, up to two more on the docks), and the bank feeds the Raspberry Pi 5 (5 V) and the Starlink Mini (straight from the battery bus through a switch with a breaker; the 30 V boost is removed, D-022, and may return only if it fits, D-026). A small always-on processor (RP2350B) watches voltages, currents and temperatures and switches every load. Every load is off until the processor turns it on. Every path has a fuse or an electronic breaker.

## 2. Intent netlist (what connects to what)

`state/intent_netlist.yaml`, built from 13 block files in `state/intent/`. **538 components, 277 nets** (was 571 / 292 with the boost).

| Block file | What it is | State on 2 Dec |
|---|---|---|
| B01_charger | BQ25756 solar buck-boost charger | disable link, external-charger pads and an unfitted temperature-lead protection option added tonight |
| B02_pv_input | PV connector, fuse, surge clamp, reverse-polarity FET | fast turn-off diode added tonight |
| B03_hub | Battery A input stage, bank current monitor, load disconnect | **stale: one battery input, no isolation.** Waits for item 1 |
| B04_ports | Two dock ports: switch, current sense, hardware trip | **stale: no isolation.** Waits for item 1 |
| B07_always_on | Always-on 3.3 V supply | isolation link and bench-feed pads added tonight |
| B08_mcu | RP2350B, flash, clock, RTC, service USB-C | two pins freed by the boost's removal |
| B10_pi | Pi 5 V supply, Pi harness, Pi link | unchanged |
| B12_starlink | Starlink switch, breaker, output header | rewritten tonight for D-022 (D-027) |
| B13_spares | Two spare 12 V outputs | proposed cut (D-025) |
| B14, B15, B17 | AudioMoth USB, box humidity sensor, button + LED | unchanged |
| B16_env | Outside sensor port | proposed cut (D-025) |

Checks that run on it (all by script, outputs in `overnight/checks/`):
- `scripts/intent_check.py --check`: structure, and that the stored netlist is the one the blocks build. PASS.
- `scripts/intent_rules.py` against `state/intent/rules.yaml`: 13 electrical rules (sense polarity, enable defaults, I2C, 25 set-points with tolerances, 17 connectors, capacitor ratings, logic levels, diode and FET orientation, decoupling, rails shorted). **27 failures, none hidden:** 20 are real design findings (section 7, item 9), 7 are missing data (section 8).
- `scripts/intent_seed_faults.py`: 69 deliberate faults, 69 caught, 7 known blind spots listed. 37 of the faults were chosen by the independent reviewer.
- `scripts/netlist_diff.py`: the pin-for-pin comparison the schematic will be held to. Tested on a synthetic netlist only; no schematic exists.

Independent reviews (`state/CRITIC/`), newest first: fallbacks and Starlink round 2 (2 Dec, see the file); pack isolation a2 (2 Dec); Starlink block and PV surge (2 Dec: 1 critical, 4 high; critical fixed in D-027); rule checks (2 Dec: 6 high; rebuilt); pack isolation a1 (2 Dec: 7 high); whole design (1 Dec: NOT FIT, 2 critical, 9 high). Pin audits to date found no wrong IC pin.

## 3. Calculations (`state/calcs/`, each a script plus its output)

| Calc | Headline | Current? |
|---|---|---|
| pv_cold_voc, pv_input | Cold open-circuit voltage 52 V. 54 V surge clamp, low-side reverse FET. Clamp reaches 87.1 V against the charger's 85 V limit | yes, series panels only |
| pv_negative_surge (new) | A negative surge in daylight takes the charger's input pins to about -2 V; cure proposed (diode D203) | being revised after review |
| pv_config | Panels in parallel removes the clamp conflict on paper; needs a bench test | yes |
| charger_bq25756 | 14.2 V absorb, 13.5 V hold; 3 A with no firmware as drawn (2.2 A recommended for one pack) | pack list stale |
| ts_lead_protection (new) | Protecting the temperature lead moves the cold charge cut-off to -4.9 C; netlisted unfitted | yes |
| starlink_direct | Dish at battery voltage: 5.0 A design current; breaker 6.1 / 8.2 / 10.4 A | yes |
| starlink_kick (new) | Short at the dish lead: negative kick at the switch output | in progress |
| pi_rail | Set point 5.160 V; 4.86 to 5.23 V at the Pi header | yes |
| always_on, low_voltage, wing_ntc | 3.3 V from battery or solar; behaviour down to 8 V | low_voltage stale (one input) |
| port_switch | Dock ports trip at +/-10 A and latch off | yes for today's ports; not for isolated ports |
| two_pack_a, mixed_bank | Two packs in A; mixed pack types | superseded in part by pack_isolation_a2 |
| pack_isolation, _a1, _a2 | Ideal-diode isolation; not ready (item 1) | yes |
| battery_side, battery_input_stage | 10 A fuse; reverse-battery stage | stale (one input, old pack) |
| idle_budget | Typical 262 to 646 uA; worst case over 1 mA | re-run 2 Dec |
| thermal | Box sheds 10.3 W at 70 C inside, 45 C outside; typical day 7.8 / 10.4 W; charger FET 95 / 134 C against 130 | re-run 2 Dec; battery side and board area stale |
| derating | 120 rows: 71 pass, 17 fail, 12 not found, 20 no rule | re-run 2 Dec |
| trace_widths | Older IPC formula; still has boost rows, no Starlink row | stale |
| layer_count | 4 layers; revised 2 Dec without the boost (section 5) | yes |
| gpio_map, i2c_map | 46 of 48 pins used, 2 spare; no address clash | re-run 2 Dec |

## 4. Floorplan: NOT READY

Frozen enclosure outline: envelope v5, a U round the Pi, band 174 mm wide, 22,010 mm2, 14 posts (`~/dome/dome_cad/v2/pcb_envelope/board_envelope_v5.json`).
- Best layout: `state/placement/layout_V6_D96.json`, band depth 96 mm, 32 of 34 checks. Picture: `overnight/renders/floorplan_V6_D96_not_passing.png`. Failing: four signal lanes from the left end to the processor have no route.
- It holds two battery inputs (not in the netlist) and none of the isolation parts. The isolation circuit adds 1,774 to 4,100 mm2 by courtyard sums (not packed).
- It leaves out the spares and the outside-sensor port.
- The checker is a necessary test, not a sufficient one (review of 1 Dec, answer D): it checks boxes and corridors, not copper.
A floorplan goes here only when a layout passes on the frozen outline with the decided scope, with seeded faults and an independent review.

## 5. Layer count

4 layers (Adi, D-022). `state/calcs/layer_count.md`, section "Revision 2026-12-02", gives the argument line by line. The honest version: current, signal count, processor fan-out and FET heat do NOT need the inner layers. What needs them is an unbroken ground plane 0.21 mm under the charger and the Pi supply, which three of the four chip makers ask for in writing and TI's own charger board has. On 2 layers that plane would be 1.5 mm away and cut by every bus. No interference number is on file for either stack, and no 2-layer layout has been tried. A reviewer who does not accept the makers' guidance as a reason will find the 4-layer case weak; that is stated in the file.

## 6. Changes against the SPEC (nothing is final until signed)

| Decision | Change |
|---|---|
| D-008, D-016, F-36 | Part substitutions and fixes from the datasheet pass and the independent re-derivation |
| D-011 | PV protection: 54 V clamp and a low-side FET, no ideal-diode controller |
| D-013, D-017 | Reverse-battery stage on the battery input (to be re-examined with the isolation circuit) |
| D-014 | All power connectors right-angle; signal connectors with different pin counts |
| D-021, D-022 | Two LF-H packs in A (one may go), U-shaped board, one-sided, 4 layers, **no boost** |
| D-024, D-026 | Packs must not be able to charge each other; boost may return if it fits |
| D-025 | Schedule re-plan and cuts (proposal) |
| D-027 | Starlink header Mini-Fit Jr HCS, 5 A breaker set, force-on jumper (agent's choice, needs Adi) |

## 7. Decisions needed from Adi (most important first)

1. **Four packs or three.** Isolation for four packs: 94 parts, 1,334 mm2 of courtyard, plus the second battery stage (32 parts, 716 mm2). For three: 73 parts, 1,014 mm2. Neither is shown to fit the frozen board. (`pack_isolation_a2.md` section 8)
2. **Reversed-pack exception.** With isolation, a pack plugged in backwards while the panel is live can kill the charger chip. Accept the rule "unplug the panel and wait 30 s before changing an A pack", or ask for a different battery stage.
3. **One bench afternoon before the netlist is fixed:** the charger on a rail with no battery behind it, on a BQ25756 evaluation board (procedure in `pack_isolation_a2.md` 5.3). If it misbehaves, is shipping with one link fitted (pack A1 can then charge the others) acceptable?
4. **Two no-board tests this week:** the dish on a bench supply at 12 to 14.6 V through a series resistor; current between two real packs at a known voltage difference.
5. **Heat (R-011).** Design to 70 C air and 85 C board with firmware shedding load, cap the Pi's power, or change the box? The charger FET is marginal on the worst-case column and the pack may only charge below 45 C.
6. **Schedule and cuts (D-025).** Gate 1 Dec 4 to 5 at the earliest, order Dec 14 to 16, boards Dec 24 to 29. Cut the spares, the outside-sensor port, rail LEDs and silk art?
7. **Panels series or parallel** (`pv_config.md`). Parallel removes the 87.1 V against 85 V conflict on paper.
8. **Starlink header (D-027).** Same part as the dock ports: accept with labelled harnesses, or a keyed part?
9. **Requirements the design does not meet as worded** (rule script, R4): absorb voltage worst case 14.10 to 14.31 V against 14.2 to 14.4 (PWR-002); charge current ceiling nominal 8.03 A against "8 A hard" (PWR-003); Pi rail 5.163 V nominal, worst 5.25 V, against 5.1 V +/-2 % (PWR-007, chosen on purpose for the harness drop). Reword, or change values?
10. **Charger with a blank processor.** Default is the 13.5 V hold level; above about 32 C the chip's warm band drops that to 13.2 V, which does not charge the packs usefully. Make absorb the default?
11. **Temperature lead protection** (`ts_lead_protection.md`): fit it and accept a -4.9 C cold cut-off, or leave the lead unprotected.
12. **Flow rule (D-023), main fuse 10 A or 15 A, idle current over 1 mA worst case, connector exceptions, dock connector, Pi power button, QR-code URL, panel model:** as in D-019 to D-023; unchanged.

## 8. Known gaps (honest list)

- No battery pack datasheet and no panel datasheet. Every pack limit is a vendor-page line.
- No bench data for anything. Every "holds" in this package is on paper.
- Values still TBD: R802, R1701, R1702, R1801, R1802; fuse F201 not chosen; J201 has no supplier number; 16 capacitors sit at 52 to 55 % of rating against the 50 % rule.
- The 18 AWG terminal for the new Starlink header is not on file.
- Calcs marked stale in section 3. `requirements.json` has no entry yet for D-024 and still carries the boost requirements (they may not be reworded; the superseding decisions are in DECISIONS).
- The RP2350 stepping at JLC is unknown; six enable nets do not pass on numbers if it is the A2 stepping.
- 0 of 172 requirements are marked passing. Nothing is marked passing without evidence.

## 9. Teach-back (answers get recorded in DECISIONS.md)

1. Why does every load stay off when the processor is blank or in reset, and which resistor on the Pi rail makes that true?
2. Why can two battery packs wired straight together hurt each other, and what does an "ideal diode" per pack change?
3. The dish now runs straight from the battery. What does the breaker in front of it protect, and why did its setting have to come down when the connector changed?
