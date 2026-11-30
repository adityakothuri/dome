# HUMAN GATE 1 package: Dome A core board

Status: **DRAFT, not ready for sign-off.** Written 29 Nov 2026. One required item is missing: the floorplan (the enclosure session is re-drawing the board outline, RISKS R-012). Everything else below is ready to read. Nothing is placed or routed. Requirements passing: 0 of 172 (none can pass before there is a board).

Sign-off goes in `state/DECISIONS.md` under "HUMAN GATE 1". No placement starts before it.

## 1. What the board is, in plain words

Solar comes in, a charger fills a 4-cell lithium iron phosphate bank (one pack inside Dome A, up to two more packs on the docks), and the bank feeds three loads: the Raspberry Pi 5 (5 V), the Starlink Mini (30 V, made by a boost converter) and two spare 12 V outputs. A small always-on processor (RP2350B) watches voltages, currents and temperatures and switches every load. Every path has a fuse or an electronic breaker, and every load is off until the processor turns it on.

## 2. Intent netlist (what connects to what)

`state/intent_netlist.yaml`, built from 13 block files in `state/intent/`. Check: `scripts/intent_check.py` PASS. 551 components, 284 nets, 1,483 pins.

| Block file | What it is |
|---|---|
| B01_charger | BQ25756 solar buck-boost charger |
| B02_pv_input | PV connector, fuse, surge clamp, reverse-polarity FET |
| B03_hub | Battery A input stage, bank current monitor, load disconnect |
| B04_ports | Two dock ports: switch, current sense, hardware trip |
| B07_always_on | Always-on 3.3 V supply |
| B08_mcu | RP2350B, flash, clock, RTC, service USB-C |
| B10_pi | Pi 5 V supply, Pi harness, Pi link |
| B12_starlink | Starlink input switch and 30 V boost |
| B13_spares | Two spare 12 V outputs |
| B14, B15, B16, B17 | AudioMoth USB, box humidity sensor, outside sensor port, button + LED |

Independent checks run on it (reports in `state/CRITIC/`):
- Pin audit of 401 IC pins against the datasheets: no wrong pin or net.
- A second team re-derived the charger, Starlink and Pi circuits without seeing mine: 150 of 171 pins the same; every difference is fixed or explained in DECISIONS D-016.
- Critic on the revision: 0 critical, 4 high, all acted on. Critic on the battery input stage: 0 critical, 2 high, one fixed, one left as a decision (item 3 in section 7).

## 3. Calculations (`state/calcs/`, each a script plus its output)

| Calc | Headline |
|---|---|
| pv_cold_voc, pv_input | Cold open-circuit voltage 52 V. 54 V surge clamp, low-side reverse FET |
| charger_bq25756 | 14.2 V absorb, 13.5 V hold; 3 A with no firmware, 8 A ceiling with firmware |
| boost_lm5123 | 30 V, 2.2 A for the Starlink; input breaker 9.5 / 12.0 / 14.7 A |
| pi_rail | Set point 5.160 V; 4.884 V worst at the Pi header at 5 A, 5.234 V at no load |
| always_on | 3.3 V from battery or solar, whichever is present |
| port_switch | Dock ports trip in hardware at +/-10 A and latch off |
| spares | Limit 3.06 to 3.66 A as drawn |
| battery_side, battery_input_stage | 10 A low-profile fuse; reverse-battery stage with a plug-present loop |
| idle_budget | Typical 252 to 608 uA; worst case over 1 mA (section 7, item 6). Each enable held high costs 234 to 308 uA more |
| thermal | Box sheds about 8 W; typical day puts 9 to 12 W in it (section 7, item 1) |
| derating | 99 rows: 64 pass, 15 fail, 10 not found |
| trace_widths, layer_count | Widths by the older IPC formula; 4 layers proposed |
| gpio_map, i2c_map | All 48 processor pins assigned, check PASS; two I2C buses, no address clash |

## 4. Floorplan: NOT READY

The 70 x 100 mm floorplan in `state/floorplan.md` is out of date. Battery A changed to a thinner pack (D-015) and the enclosure session is re-drawing Dome A; the board may turn, move or change outline. I gave it what the board needs: about 7,500 to 7,900 mm2, at least 13 mm above the board, two straight edges with 20 to 24 mm of room for plugs (about 54 mm and 45 mm long), hot parts under the lid pedestal and away from the battery. The floorplan is redrawn when the new outline arrives. **Gate 1 cannot close without it.**

Update, later on 29 Nov: the enclosure session sent a candidate outline, not approved by you: a 170 x 45.5 mm rectangle at the top of a 176 x 173 x 49 centre unit, with all three packs changed to the BatterySpace LF-H1P6S4R2WRH-V1 (7 A, 18 AWG leads). On paper the board fits it with one change asked for (one port channel 24 mm wide). Details and my open questions are in `state/CAD_SYNC.md` exchange 13. The outline was then settled between the two sessions at 174 x 45.5 mm with all connectors on one long edge, and a candidate floorplan for it is drawn and passes its checks: `state/floorplan_candidate.md`, `out/floorplan_candidate.svg` (CAD_SYNC exchange 14). It is a candidate: it needs your approval of the new enclosure direction first. The netlist is not changed for the new pack. **Please confirm (1) the new enclosure direction and this board outline, and (2) which pack battery A is: the netlist assumes the CU-JAS351 (D-015); the enclosure session now has the LF-H1P6S4R2WRH-V1 for all three packs, which has no temperature sensor lead and a 3.45 A maximum charge.**

Later still on 29 Nov: the enclosure session reports you want a long bar battery back in A (PR-CU-R567, 84 Wh) and is waiting for your answer on the size cost. If that goes ahead the layout under the board changes again and the candidate floorplan is redrawn; the board outline would stay 174 x 45.5 (CAD_SYNC exchange 15). Battery A has had four definitions today; the netlist stays on the CU-JAS351 until you confirm one. What changes with the pack is small and known: the battery connector, the charge-current default, and whether there is a temperature sensor lead.

## 5. Layer count

4 layers proposed (`state/calcs/layer_count.md`): signal + power / ground / power / signal + power. 6 layers is not ruled out: TI's charger reference board is 6. Not done: a price quote for 4 against 6 layers, and the trace-width check against the newer IPC-2152 charts.

## 6. Part substitutions and additions against the SPEC

Nothing is swapped until approved. Full text in `state/DECISIONS.md`.

| Decision | Change |
|---|---|
| D-008 | Substitutions found in the datasheet pass (Phase 1) |
| D-011 | PV protection: 54 V clamp and a low-side FET; no ideal-diode controller (the part the SPEC names cannot survive behind any usable clamp) |
| D-013, D-017 | Reverse-battery stage on the battery A input (not in the SPEC) |
| D-014 | Connectors: all power connectors right-angle on the short edges; PV on 16 AWG; signal connectors with different pin counts |
| D-015 | Battery A is the 57.6 Wh pack (recorded by the enclosure session as your words; please confirm) |
| D-016 | Fixes from the independent re-derivation: surge clamp on the Starlink output, isolation links, Pi force-on jumper, 35 V output capacitors, lower-leakage diodes |
| F-36 | Logic-level FET NX138BKVL instead of 2N7002; Pi set point 5.160 V; five Pi input capacitors; op-amp buffer on the spare current readings |

## 7. Decisions needed from Adi

Most important first. Each has its evidence file.

1. **Heat (R-011, `calcs/thermal.md`).** The sealed box sheds about 8 W with 70 C inside and 45 C outside. A typical day puts 9 to 12 W in it, the worst case 35 to 40 W. The battery may only charge below 45 C, and a Pi at 25 W cannot be cooled in this box. Proposal: design to 70 C air and 85 C board, with firmware shedding loads as it heats. Accept, cap the Pi's power, or change the enclosure?
2. **Battery A current (R-009, `calcs/battery_side.md`).** One pack gives at most 7.3 A; Starlink plus Pi need about 10.9 A. With only battery A connected that load must be refused or limited. Is running Starlink + Pi from battery A alone required?
3. **Reversed battery (PRT-009, D-017).** The new stage needs a 4-pin battery plug with a wire loop, and still leaves three windows where a reversed pack meets closed switches (up to 2 s after a plug leaves a live bus; loop pins mating early; a broken power pin with the loop intact). Accept with a written exception and a keyed, tested harness, or ask for a different approach?
4. **PV surge clamp (D-011).** Clamp stand-off is 1.04 times the cold voltage (SPEC asks 1.1) and it clamps at 87.1 V against the charger's 85 V limit. No real part meets both SPEC conditions. What surge must the PV input survive?
5. **Main fuse: 10 A or 15 A (D-012, `calcs/battery_side.md`).** 10 A protects the pack's thin leads; the SPEC says 15 A.
6. **Idle current (PWR-010, `calcs/idle_budget.md`).** Worst case is over 1 mA on paper: the charger's four polymer capacitors alone may leak 1.09 mA at their datasheet limit, and the battery monitor running continuously with both ports on is 1.17 mA without them. Measure real leakage first, or change the capacitors?
7. **Charger with a blank processor (D-009 against PWR-030).** As drawn it charges at 3 A without firmware. Off by default instead?
8. **Pi supply wording (PWR-007, `calcs/pi_rail.md`).** "5.0 V at the header at 5 A" cannot be guaranteed under a 5.25 V ceiling; the header sees 4.86 to 5.23 V. The Pi loses the over-voltage cut-off the SPEC's eFuse would have given. Reword?
9. **Connector exceptions (D-014, D-017).** Battery header at 81 % (2-pin) or 91 % (4-pin) of rating against the 80 % rule; CON-001's "2 circuits per polarity" is forbidden by Molex; signal headers with 5, 6 and 7 pins where CON-008 / CON-009 say 4.
10. **Spare outputs (`calcs/spares.md`).** The SPEC gives no current. Always carry 3.4 A (limit up to 4.13 A) or never exceed 3.4 A?
11. **Force-on without firmware for the Starlink (REL-009).** Needs a switch-then-boost delay circuit that is not designed. Required?
12. **Pi power button (CON-006).** On the Pi 5 it is a pad pair, not a header pin. Drop it, or solder a lead to the Pi?
13. **Dock carrier board and solder pads (D-010).** From the enclosure session; still open.
14. **Derating exceptions (`calcs/derating.md`).** 15 rows over the rules, mostly parts that only exceed 80 % during a full surge, plus two inductors (charger 81 % of rms rating, Pi 93 % of saturation in a fault only).
15. **The four items the mega prompt asks for before Dec 2:** your real panel model, the dock port count (2, as the enclosure has it), the side connector (Mill-Max Maxnetic or DuraSwap; the Maxnetic footprint is still unverified), and the QR-code URL for the board.

## 8. Known gaps (honest list)

- Floorplan and board outline (section 4).
- No bench data: every "passes" above is on paper.
- Thirteen parts that decide ratings are still to be chosen (isolation links, Starlink surge clamp, several Schottkys, two sense resistors). `scripts/intent_check.py` lists parts without a datasheet file or LCSC number.
- Whether JLC can fit the Molex through-hole headers, or they are fitted by hand.
- NTC type of the pack and where its lead returns; protection of the charger's temperature pin against a reversed plug.
- The RP2350 pad erratum (E9) only affects stepping A2; A3 and A4 are fixed (datasheet p.1359). JLC's listing (C42415655) does not state the stepping, so the board is designed for A2: enable pull-downs 4.7 k, port read-back 2.2 k. Six enable nets still do not pass on numbers at 4.7 k if the part is A2 (four FET gates, charger CE, Starlink switch enable). Check the package marking on delivery, or bench-test.
- The battery stage's enable clamp diode has no stated hot leakage maximum; the stage may fail to enable when hot if leakage is several times typical. Its cold forward drop is about 0.1 V over the pin limit below roughly 6 to 15 C, at 10 to 41 uA for under half a second. Both go to the bench list.
- Hot-plug overshoot on the battery input: about 56 to 58 V estimated on a 60 V switch when a reversed pack meets a live bus. A surge clamp on the pack side (SMDJ15CA) is proposed but not yet in the netlist; needs a scope capture with a real pack.
- Spare-current and port-voltage readings pass through a slow buffer; a 33 pF capacitor at each ADC pin is added for the spares, and the same question is open for the port-voltage readings.
- Layer-count price, IPC-2152 check, and the pack's internal resistance and short-circuit current.

## 9. Teach-back (answers get recorded in DECISIONS.md)

1. Why does every load stay off when the processor is blank or in reset, and which resistor on the Pi rail makes that true?
2. The solar panels can reach 52 V on a cold morning, but the battery is at most 14.6 V. Which block handles that difference, and what protects it if a nearby lightning strike pushes the input higher?
3. Why can't the board promise to run Starlink and the Pi from battery A alone, and what are the three ways to deal with that?
