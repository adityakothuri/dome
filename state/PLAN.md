# Dome A board: the plan (3 Dec 2026, netlist V7 + D-044, floorplan V16b)

**Status:** netlist V7 and floorplan V16b are done on paper. The final review's must-fix items are closed or written down below (`state/CRITIC/2026-12-04_final_readiness.md`; DECISIONS D-039 to D-042). **D-044 (3 Dec): each pack's charge current is now measured, so the station charges at up to 7.5 A instead of 3.0 A. D-045 (3 Dec): the panels are back in series (D-043 undone).** **Gate 1 is not signed.** No schematic yet. Branch `overnight/2026-12-01` in `~/dome-a-pcb`: nothing pushed, merged or ordered.

## The board
One 4-layer board, 1.6 mm, 2 oz outer copper, shaped like a U around the Pi 5. Solar comes in on the right leg and the Pi connects on the left leg. Every battery and output plug sits along the lower edge. The Pi 5 is the only computer.

| Block | What it does |
|---|---|
| Solar MPPT charger (BQ25756) | 2 x 100 W panels **wired in series** (about 36 V, 44 V open circuit, 6 A short-circuit; D-045), hung in the trees on a long 10 AWG cable. 54 V solar TVS; charging runs from 13.6 to 53 V and only bucks. With no software it charges at about 2.2 A and 13.5 V. |
| 2 A packs (LF-H, 57.6 Wh each) | Each has a plug, a 10 A fuse, a crowbar and ideal diodes, so no pack can charge another. They charge whenever the sun is up. |
| 2 docks (PR-CU-R567, 84 Wh each) | Same as the A packs. The charge switch (LM74800) is off unless the Pi turns it on inside the pack's 0 to 45 C window. |
| Charge current per pack (D-044) | A 5 mohm shunt in each of the four charge paths and one PAC1954 read every pack's charge current. The Pi holds each pack under 90 % of its maximum. |
| Battery monitor | Shunt plus INA228 on the bank. The charger reports its own current. |
| Pi 5 V supply (TPS56837) | Turns on by itself above 11.85 V and off below 10.44 V, so the Pi's alarm can wake it. |
| Starlink switch (BTG7016A) | Dish on and off from the Pi. It trips on a fault and never holds more than 6.7 A. |
| AudioMoth port | Power switch from the Pi, plus USB data. |
| Button and LED ring | Wired to the Pi's own power pads. |

**370 parts, 346 fitted, 167 nets** (D-044 added 6 parts and 4 nets; D-045 put back R161 and its net). **Board: D 84, 212 x 144 mm, 16,453 mm2**, 69.9 % covered by blocks (78.8 % with buses). D-044 adds about 190 mm2 inside the existing blocks; the floorplan is not re-run.

![Floorplan V16b](../out/V16b_floorplan.png)

## Checks (re-run 3 Dec 2026, D-045)
- `intent_check`: **PASS**. 370 components, 167 nets, 921 pins, 28 nc (`overnight/checks/intent_check_d045.txt`).
- `intent_rules`: **32 findings** (14 under D-043, 14 under D-044): the 18 solar-side capacitor rows are back with the series string (exception 19). The new rule R28 (every pack charge path has its own listed shunt) passes. 31 are exceptions below; the 32nd is the PWR-007 conflict. Structural errors: 0. Output `overnight/checks/intent_rules_d045.txt`.
- Intent seeded faults: **219 of 219** caught, 12 known blind spots (`overnight/checks/seed_faults_d045.txt`; D-044's D44a to D44h included; S07c, S27 back on their series targets).
- Floorplan checker V9: **32 of 36** (`out/V16b_D84_check.txt`).
  - `reach` fails, as the owner relaxed it.
  - `shared nets` fails: three signal lanes have no route.
  - `flow` and `returns` are new honest failures. They show up now that the Pi feed is typed at its real 5.9 A and each via counts as 0.96 A. Both are layout items (`placement/HANDOFF_V16b.md`).
- Floorplan seeded faults: **12 of 12** (`out/V16b_seeded_faults.txt`).
- Footprint library loads in kicad-cli: 14 of 14.

## What the Pi software must do (details in `ARCHITECTURE_V7.md`)
- **Halt and wake.** Set `POWER_OFF_ON_HALT=1`. Set and read back an RTC alarm before every halt. Wake in daylight so the docks charge.
- **Charge current (D-044; replaces D-039's 3.00 A total).** Every 100 ms read the four charge currents from the PAC1954 (0x10).
  - Keep each reading at or under **3.00 A for an A pack** and **2.85 A for a dock**. With the measurement error that is at most 89.7 % of 3.45 A and 89.1 % of 3.3 A.
  - Raise ICHG_REG 50 mA at a time while every reading has 0.15 A to spare, up to **7.50 A** total. Lower it 0.10 A when a reading is just over; go straight to **2.80 A** when a reading is more than 0.10 A over, on any read failure, and at start.
  - Always write ICHG_REG before clearing EN_ICHG_PIN.
  - Before switching the dish or the Pi load off, lower ICHG_REG by the load current first, wait 0.2 s, then switch.
  - Before a halt: ICHG_REG = 2.80 A, then disable the charger watchdog. With no software the pin's 2.2 A (2.32 A at most) is under both packs' maximum.
- **Watchdogs (D-040).**
  - Set `kernel_watchdog_timeout` and `BOOT_WATCHDOG_TIMEOUT`, and have the charge loop kick the watchdog (16 s maximum). A hung Pi then resets, and the pull-downs cut the docks.
  - Kick the charger's own watchdog after each good loop cycle. Turn it off only with ICHG_REG at 2.80 A or less (D-044).
- **Charger temperature (D-040).** Never clear EN_TS. Leave the TS thresholds and JEITA at their power-on values.
- **Docks.** Drive a dock's charge line high only while that dock pack's NTC reads 0 to 45 C. Drive both lines low first whenever the charge service starts.
- **Loads.** Start the dish only when the bank is above 11 V. Shut down cleanly before 10.4 V.

## Exceptions to sign (one line each; my pick in brackets)
1. My picks D-031 to D-045 (including the isolator reversal in D-033, D-044's charge-current monitor, and D-045's return to the series-string parts; D-043 is withdrawn). Only you can sign them. **[confirm]**
2. The Pi 5 V is on whenever the bank is above 11.85 V. Switching it off needs a second controller, which was cut. **[accept]**
3. A Pi that halts without setting its alarm stays off until someone presses the button. **[accept]**
4. Docks charge only while the Pi is awake, and their 0 to 45 C limit is Pi software. A hung Pi is reset by its watchdog. **[accept]**
5. A reversed pack blows its fuse and may damage a charge FET, the charger's sense pins, a dock LM74800, or (A packs) the charge-current monitor U502 and its shunt. Firmware then runs at the safe 2.80 A. Preventing that needs four more power stages. **[accept]**
6. A 12 to 17 A dish fault can blow an A fuse before the Starlink switch trips. The dish's start-up current is not on file. **[accept]**
7. Pack headers run close to the fuse (A: 9.5 A; docks: 111 % of their 80 % figure). The pack's own 7 A protection covers them. **[accept]**
8. Nothing limits a partial short on the bank copper (up to 44 A at night, 52 A in sun). The cure is an eFuse stage. **[accept]**
9. 34 battery-net capacitors are standard termination; JLC stocks no crack-resistant part in these values. **[accept]**
10. L1001 reaches 134 C against its 125 C limit, but only at the Pi buck's 9.8 A limit. **[accept]**
11. Above 2.2 A, each pack's limit is held by the Pi's loop, not by hardware. If the dish trips without warning, one pack can be over its limit for about 0.25 s. If the loop hangs, the split is unchecked for up to 40 s until the charger's watchdog drops it back to 2.2 A (D-044). **[accept]**
12. Pi harness +5 V contacts carry 2.5 A each at 5 A (rated 3 A at the Pi end). **[accept]**
13. One A pack too hot, too cold or unplugged pauses all charging. An open A1 NTC needs a field visit. **[accept]**
14. Standby draw is 0.66 to 1.04 mA, mostly the pack-isolation controllers. **[accept]**
15. With the Pi always on and the dish on the SPEC schedule, the station needs 589 Wh a day. At 4 PSH it now harvests 646 Wh (D-044), so it balances on a good day, but it needs 3.65 PSH every day and the kit lasts only 0.4 days without sun. A dish schedule is still required for dull days. **[accept]**
16. Charger voltage is accurate to +/-0.7 %, not the +/-0.5 % PWR-002 asks for. **[accept]**
17. LED-ring resistors R1701 / R1702 get their values at bring-up, from the PV0 datasheet. **[accept]**
18. 31 rule findings stay open, and each one is one of the items above. **[accept]**
19. Solar surge (series string, D-045): the solar capacitors sit at 52 % of rating at a cold dawn (50 % rule) and 87 % in a full surge (80 % rule), and the TVS's full pulse (87.1 V at 57.5 A) tops the charger's 85 V. **An external surge arrester at the cable entry is required (D-004)**: rated for a floating DC string, continuous voltage at least 57.2 V, and a protection level low enough that the board TVS never takes more than about 41 A (`calcs/pv_cable.md` section 3). No product is chosen yet. **[accept]**

**Requirement conflicts for you to rule on (not exceptions; SPEC not edited):**
- **PWR-007:** use the D-038 text below.
- **PWR-003 / FWH-002 (D-044, replaces the D-039 text):**
  - PWR-003: "The ICHG pin sets the no-firmware charge ceiling (about 2.2 A) at or under 70 % of the smallest pack maximum with all of it in one pack. With firmware, each pack charge path is measured and held at or under 90 % of that pack's maximum charge current, worst case over the measurement accuracy, and the total charger output is at most 7.5 A (top 7.8 A)."
  - FWH-002: "Firmware holds each pack's measured charge-path current at or under its limit (A packs 3.00 A, docks 2.85 A as read) by adjusting ICHG_REG in a 100 ms loop. Any loss of measurement returns the total to 2.80 A. The charger watchdog stays enabled whenever ICHG_REG is above 2.80 A."

## Buy list (you place every order)
- **BTG7016A-1EPW, at least 15.** JLC has only 70 in stock.
- **PAC1954T-E/4MX** (U502): JLC has exactly 500. Check on the order day; four INA228 are the fallback (RISKS R-015).
- **BQ25756EVM**, for one bench afternoon.
- A Raspberry Pi RTC battery.
- Confirm the PV0 button is the momentary version.
- Panels in series (D-045): 10 AWG two-core cable for the run to the box, a DC surge arrester for a floating PV string at the cable entry (exception 19), and the real panel datasheet.
- On the PCB order:
  - 2 oz outer / 1 oz inner copper (confirm the stack-up with JLC).
  - **Via-in-pad (filled and capped, POFV)** for the BTG7016A pad vias. The 4-layer cost is not on file; read it off the quote.

**Parts we supply** (hand-fit, or consign to JLC; quantities for 5 boards, spares not included):

| Part | Refs | Per board | For 5 | Why |
|---|---|---|---|---|
| Molex 43045-2001 (Pi harness) | J1001 | 1 | 5 | not listed at JLC |
| Molex 39-30-1060 (PV) | J201 | 1 | 5 | not listed at JLC |
| Molex 39-30-1040 (A packs) | J301, J321 | 2 | 10 | JLC assembly lookup returns nothing |
| Molex 39-30-1020 (docks) | J401, J431 | 2 | 10 | JLC assembly lookup returns nothing |
| Keystone 3557-2 fuse holder | F301, F321, F401, F431 | 4 | 20 | not at JLC |
| Littelfuse 0891010.NXS fuse | F301, F321, F401, F431 | 4 | 20 | pushed into the holders by hand |
| BTG7016A-1EPW | U1201 | 1 | 5 (buy 15) | 70 in stock |

## Bring-up notes (day one)
- **Fit 10 k stand-ins R140 / R151 (across J101 / J102), or plug in both A pack NTCs.** Without them, charging never starts.
- **After a hardware low-voltage cut, the Pi restarts only once the bank rises above 11.85 V** (worst case 12.94 V, `calcs/pi_uv_cut.md`). In practice that means only under charge.
- STAT, INT and PG are open, so read the charger's state over I2C.

## Bench tests owed (first board)
- EVM: the charger starts a flat bank with no software (KICHG at 22.6 k).
- **Series string on the long cable (D-045):** plug the real string into J201 at the end of the real cable with a scope on PV_POS: the peak must stay under 66 V (calc 59 V). Then run MPPT at noon and log input voltage, current and loss against `calcs/pv_cable.md`.
- Charge-current monitor (D-044): each of the four paths against a reference meter at 1, 3 and 3.5 A, cold and hot (gain error is ASSUMED 1 % over temperature).
- Loop: two real packs at different charge, ICHG_REG ramped to 7.5 A; then trip the dish and log each path at 10 ms. Every pack must stay under its threshold except for the trip excursion.
- Safe total: ICHG_REG 2.80 A into one pack, at most 2.97 A.
- **Pi pins under a 0 to 5 A load step and at idle in Eco-mode.** Record the overshoot, then accept it or move R1020 one E96 step.
- Dock header with EN low and 14.4 V on the charger rail: under 50 mV into 10 k.
- J1001: mate and unmate 10 times with a dial gauge on the board edge. Add a post if the edge lifts.
- Dish start-up through the BTG7016A.
- The button works through the harness to J2.
- A pack plug cannot fit the Starlink header.
- One sacrificial board with a reversed pack.
- Two real packs at different charge on the bus.
- A Mini-Fit hand-fitted on 2 oz copper with a solid inner tie.

## Schedule
| Day | Step |
|---|---|
| Dec 2 (slipped) | Gate 1 |
| Dec 3 | Final fixes done (this page) |
| Dec 4 | Schematic capture, one sheet per block, checked pin for pin |
| Dec 5 | Placement and routing (power first), clean DRC, JLC files: your deadline and Gate 2 |
| Dec 8 | Gate 3 and order |
| Jan 4, 2027 | Deploy |

**Slip:** Gate 1 was due Dec 2 and is still unsigned on Dec 3. Capture cannot start before it is signed, so Dec 5 holds only if you sign by the morning of Dec 4 and every step passes first time.

## Signature (copy into `state/DECISIONS.md`)
`Gate 1 signed by Adi, ____ Dec 2026. Picks D-031 to D-045: confirmed / except ____. Exceptions accepted: 1 to 19 / except: ____.` (D-045: the solar surge is exception 19 again; the D-043 parallel exception is gone)
`PWR-007 replaced by: "Pi 5 V rail: at the Pi's 5 V header pins, at least 4.86 V at 5 A and at most 5.25 V at no load, worst case over part tolerance, temperature and harness (calc in calcs/); regulation band of the buck within +/-2 % of its set point; ripple within Pi spec." (D-038) approved / replaced by: ____`
`PWR-003 / FWH-002 replaced by the D-044 text: approved / replaced by: ____`
