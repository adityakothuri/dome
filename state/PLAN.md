# Dome A board: the plan (4 Dec 2026, netlist V7 + D-044 to D-066, floorplan V17)

**Status:** five independent audits ran overnight (`state/CRITIC/2026-12-04_overnight_1..5`). Every CRITICAL / HIGH / MEDIUM circuit, part, firmware and document finding is fixed, reduced or written down below (DECISIONS D-046 to D-060). Floorplan V18 places every part of this netlist on outline V9 (`state/placement/HANDOFF_V18.md`, draft until reviewed). **Gate 1 is not signed.** No schematic yet. Branch `overnight/2026-12-01` in `~/dome-a-pcb`: nothing pushed, merged or ordered.

## The board
One 4-layer board, 1.6 mm, 2 oz outer copper, shaped like a U around the Pi 5. Solar comes in on the right leg and the Pi connects on the left leg. Every battery and output plug sits along the lower edge. The Pi 5 is the only computer.

| Block | What it does |
|---|---|
| Solar MPPT charger (BQ25756) | An over-voltage barrier (D-046) between the charger and the packs opens at 16 to 17 V, so a failed charger cannot put the panels on the packs. |
| (charger, continued) | 2 x 100 W panels **wired in series** (about 36 V, 44 V open circuit, 6 A short-circuit; D-045), hung in the trees on a long 10 AWG cable. Two 54 V solar TVS line to line plus one across Q201 and one from PV+ to ground (D-062: the box has no earth, so the board clamps common mode itself). Charging runs from 8.2 to 53 V (D-064: one fully shaded panel at the end of 80 m still charges; it boosts there). With no software it charges at about 2.2 A and 13.5 V. The current ceiling rises in hardware only while the Pi runs: any dock line, or the A pair with both A packs in their window (D-065). |
| 2 A packs (LF-H, 57.6 Wh each) | Each has a plug, a 10 A fuse, a crowbar and ideal diodes, so no pack can charge another. Each one charges whenever the sun is up AND its own NTC reads 0 to 45 C (D-050): a hot, cold or unplugged A pack stops only itself. |
| 2 docks (PR-CU-R567, 84 Wh each) | Same as the A packs. The charge switch (LM74800) is off unless the Pi turns it on inside the pack's 0 to 45 C window. |
| Charge current per pack (D-044) | A 5 mohm shunt in each of the four charge paths and one PAC1954 read every pack's charge current. The Pi holds each pack under 90 % of its maximum. |
| Battery monitor | Shunt plus INA237 on the bank (D-060; INA228 out of stock). The charger reports its own current and sits behind an I2C buffer that cuts it off the Pi's bus whenever it is unpowered (D-051). |
| Pi 5 V supply (TPS56837) | Turns on by itself above 11.85 V and off below 10.44 V, so the Pi's alarm can wake it. |
| Starlink switch (BTG7016A) | Dish on and off from the Pi. It trips on a fault and never holds more than 6.7 A. |
| AudioMoth port | Power switch from the Pi, plus USB data. |
| Button and LED ring | Wired to the Pi's own power pads. |

**435 parts, 411 fitted, 199 nets** (D-073 to D-076: R183 to R187, D110 to D112, TP119 to TP121 added; R137 / C134 not fitted; `state/placement/NEW_PARTS_D073.md`). Before that **424 parts, 402 fitted, 194 nets** (D-068 to D-072, after critic 2026-12-04_D062_D067: +C160, R181, Q115 to Q117, TP118, R182, D207, R203, D1205, C1212, R1213, -R162; `state/placement/NEW_PARTS_D068.md`. D-062 to D-066 added 12 and removed 3: `NEW_PARTS_D061.md`).

![Floorplan V18](../out/V18_floorplan.png)

## Checks (re-run 4 Dec 2026, D-062 to D-067)
- `intent_check`: **PASS**. 413 components, 188 nets, 1050 pins, 31 nc (`overnight/checks/intent_check_d062.txt`).
- `intent_rules`: **33 findings**: R4 3, R6 23, R8 2, R18 3, R26 2 (+1 since D-062: C160, a polymer at 87 % in a full surge, exception 19). Structural errors 0. All are exceptions below (map in exception 18). R29 now matches LCSC numbers and covers every diode on a net of 40 V or more (D-072); the no-firmware ICHG row walks every DC path from the pin (D-068); set points carry resistor TCR (D-072). Output `overnight/checks/intent_rules_d068.txt`.
- Intent seeded faults: see `overnight/checks/seed_faults_d062.txt` (D-062 to D-067: the audit's six PV seeds A to F made permanent, F was missed before R29; 23 more on the new parts). Before: 235 of 235 (`overnight/checks/seed_faults_d057.txt`; new seeds D46a to D57a, M1a, M1b, V7c2; the two faults critic overnight_4 found unseen are now caught).
- Library: every footprint (52) and both symbol libraries load in kicad-cli; `state/LIBRARY_V7.md` regenerated, 0 missing (INA237, TCA9517A, PAC1954 rows added).
- Floorplan checker V11 on V18 (round 32b): **40 of 45** (round 32: 39) (`out/V18_D89.75_check.txt`; layout path and sha256 on its first line). FAIL: corridors (two long signal lanes), flow (Pi chains 0.86 to 1.05 W, critic M5), shared nets / routes (PI_3V3 two pieces, CHG_VABS, P1_NTC_ADC), delta rules (D205 8.1 mm; blocker in HANDOFF_V18). Clamps D110 to D112 at 3.2 to 5.8 mm under a 6 mm limit (coordinator ruling, waits for your signature). The scoped D-054 PV rule (1.0 mm to signal / connectors / test pads, 0.6 mm to power-stage nets, U101 exempt) waits for your signature (overnight/STATE.md round 32). Post S4 moves to (80.8, D-3.5): the enclosure must accept outline V9. Seeds: `out/V18_seeded_faults.txt`. Older V17 line kept for history:
- Floorplan checker V10 on V17: **32 of 39** (`out/V17_D89.75_check.txt`). It now also checks part coverage, courtyard overlap, enclosure contacts, the series shunts and the OV barrier in the walks, the project via and PV clearance at 1.0 mm. FAIL: reach (owner-relaxed), corridors (long signal lanes, one junction bookkeeping), returns (Q201 field, BAT_BANK_P2 plane slice), flow (Pi feed, critic M5), fields (+5V_PI 11 vias), shared nets / routes (PI_3V3, I2C_A_SCL). Module checks: PASS (`out/V17_module_check.txt`). Seeded faults: `out/V17_seeded_faults.txt`. Plate model with R5: 0.09 / 0.22 mm (nominal / worst), was 0.25 / 0.50 (`calcs/board_flex_v17.md`).

## What the Pi software must do (full list in `ARCHITECTURE_V7.md`)
- **Charger init on every dawn (charger POR):** ICHG_REG 2.80 A first, EN_ICHG_PIN stays 1 (never 0), EN_TERM 0, VBAT_LOWV 55 %, IPRECHG 0.5 A, VRECHG 93 %, EN_PFM 0, VAC_DPM 8.84 V (D-064, was 24 V), EN_MPPT 1 (sweep every 10 min), watchdog 40 s; read all back; detect the next POR by EN_MPPT reading 0. Never set EN_HIZ or clear EN_CHG.
- **Charge loop:** each path at or under 3.00 A (A) / 2.85 A (dock), on the path reading alone (a load through a pack node only makes it safer, `charge_sense.md` 8); proportional cut when over (not straight to 2.80 A); freeze ICHG_REG during an MPPT sweep, and suspend every near-zero / threshold rule during a sweep and 2 s after (audit M2). On start write 2.80 A, read back, THEN drive the lines. **ICHG_A_EN (GPIO22) high while both A paths are open and the loop runs** (D-065). Input-current readings (IAC) are now on a 2 mohm RAC_SNS (D-069): the datasheet's own scale.
- **Docks:** line high only inside the wing NTC window and while the path takes 0.30 A or more; drop on an NTC jump or a near-zero reading.
- **Absorb:** CHG_VABS high from dawn until every active path is under C/20 for 10 min (2 h cap), then hold.
- **Charger fault:** a path stuck over its limit with ICHG_REG at 2.80 A, or a dead CHG_BUS in sun: switch both docks on, alarm 'PV input fault: switch the PV isolator OFF'. **PV input heater check:** VAC held under ACUV in daylight: same alarm (RISKS R-021).
- **Starlink start (D-068):** CLS PWM at 30 kHz, 50 % duty; GPIO12 at its strongest drive; SL_SW_EN low at least 5 ms before any restart.
- **Watchdogs:** kernel_watchdog_timeout 5 s, BOOT_WATCHDOG_TIMEOUT set; RTC alarm set and read back before every halt; refuse loads and halt if the bank is under 12.0 V at boot.
- **Measure:** integrate bank charge in software (INA237 has no accumulator); Starlink IS on AIN2 at +/-1.024 V, fault above 0.70 V.
- **A packs' temperature is hardware (D-050):** nothing for the Pi to do.

## Exceptions to sign (one line each; my pick in brackets)
Closed by D-046 to D-060: the old 13 (one A pack stops all charging) and the old 11 as written (a Pi reset leaves 7.3 A on one A pack for 40 s).
1. My picks D-031 to D-067 (D-043 withdrawn; D-061 is the floorplan V17 entry). Only you can sign them. **[confirm]**
2. The Pi 5 V is on whenever the bank is above 11.85 V. Switching it off needs a second controller, which was cut. **[accept]**
3. A Pi that halts without setting its alarm stays off until someone presses the button. **[accept]**
4. Docks charge only while the Pi is awake; their 0 to 45 C limit is Pi software. (A packs are now hardware-gated.) **[accept]**
5. A reversed pack blows its fuse and may damage its charge FETs, its LM74800 (A packs too since D-050), the charger's sense pins or the charge-current monitor U502. Firmware then runs at 2.80 A. **[accept]**
6. A 12 to 17 A dish fault can blow an A fuse before the Starlink switch trips. **[accept]**
7. Pack headers run close to the fuse (A: 9.5 A; docks 111 % of their 80 % figure). The pack's own 7 A protection covers them. **[accept]**
8. A partial short on the bank copper itself (not a part) is limited by nothing but the pack fuses and protections. **[accept]**
9. Five 10 uF standard-termination ceramics stay on VBAT_SYS (Pi buck input; no verified soft part in stock); eight 0.47 uF charge-pump capacitors (not across the bus) and four charger-output 10 uF are standard too (the two open R26 groups). Every PV-side ceramic is now soft (D-063). **PV side, stated plainly (RISKS R-021):** any part on PV+ that fails as a resistance (a capacitor, a TVS, a polymer) is fed by the string, up to about 198 W, all day; the 10 A fuse never opens on a 6 A string and nothing on the board switches it off. Only the PV isolator and the firmware alarm end it. **[accept, or pick: TDK CNA once its datasheet is on file, or series pairs]**
10. Between 5 A and the Pi buck's 9.8 A limit nothing trips: a damaged Pi cable can run the harness at up to 163 % and L1001 at 134 C (125 C max), forever; firmware can only alarm. A fuse does not close it (a 7 A fuse needs hours at 140 %). **[accept]**
11. **Charge ceiling with a hung Pi: ACCEPTED by the owner, 4 Dec 2026 ("yeah sure", D-078).** If the Pi hangs with lines latched high and the other paths stop taking charge, for at most about 5 s until the watchdog resets it: a dock pack up to 7.64 A = 232 % of 3.3 A (579 % of its standard rate); an A pack up to 6.17 A = 179 % of 3.45 A on the A-pair state (7.64 A, 222 %, on a dock-line state). Pack protection: 7 A protection + 7 A polyswitch on both (charge-direction action not on file). With no Pi, or after any Pi reset, the pin gives 2.30 A max into the A packs only, and no single failed part on the ICHG network can raise that above 2.33 A (D-068, D-073, D-074). **[ACCEPTED]**
12. Pi harness +5 V contacts carry 2.5 A each at 5 A (rated 3 A at the Pi end). **[accept]**
13. **The A packs are too hot to charge in the box as modelled (D-058):** they sit at about 40 to 68 C and may charge only 1.5 to 2.8 h a day; the docks carry the station. Change the enclosure (A packs in their own shaded, vented space) or accept the A packs as a reserve that only drains. **[change the enclosure]**
14. Standby draw about 0.67 to 1.05 mA plus up to 10 uA for the two A-path LM74800s in shutdown (`idle_budget.md` is stale). **[accept]**
15. Energy (`energy_v6.md` 0b, re-run with D-065 / D-068 and the 80 m cable loss): 589 Wh/day load against 626 Wh harvest at 4 PSH with docks and A pair charging, 619 Wh with the docks only (the loop caps two docks at 2 x 2.85 A), 625 Wh with the A pair alone, 317 Wh with one A pack alone, the pair after one A pack is full, or the Pi halted; 473 Wh at 3 PSH. Margin +30 to +37 Wh/day at 4 PSH, negative below about 3.8 PSH. No firmware (flat bank, Pi off): 9 V floor gives 43 Wh on a 1 PSH day against 72 Wh with the old 15 V floor (`no_firmware_floor.md`); kept for the shaded-panel case. Only the docks are night storage in the hot-box case. A dish schedule is still required for dull days. **[accept]**
16. Charger voltage is accurate to +/-0.7 %, not the +/-0.5 % PWR-002 asks for. **[accept]**
17. LED-ring resistors R1701 / R1702 get their values at bring-up, from the PV0 datasheet (momentary NO part required). **[accept]**
18. 33 rule findings stay open, each one an item of this list: R4 hold / absorb (16), R4 Pi 5 V (PWR-007 conflict, D-038), R6 the eight input polymers at 87 % and the twelve PV-side ceramics at 52 % plus the two not-fitted footprints C132 / C136 (19), R8 R1701 / R1702 (17), R18 J1001 (12), J401 / J431 (7), R26 two open groups (9). **[accept]**
19. **Solar surge, floating box (D-062, D-070, D-071; owner: no earth):** the board clamps everything itself. Line to line D201 + D204 hold the charger under 85 V up to about 98 A (25 C) / 77 A (85 C) of 10/1000 us current. Positive common mode: D205 (bidirectional) holds Q201 under 100 V; D206 holds VAC under 85 V up to about 52 A at night / 140 A by day. **Negative common mode** (`calcs/pv_negative_cm.md`, bound models: no VF curve on file above 12 A for D207 or at all for the 5 kW TVS): D207 holds PV_POS at about -0.8 V at 20 A, -1.2 V at 50 A, -1.7 V at 100 A; the charger body diodes and R101 take about 15 % at 100 A (ACP - ACN -31 mV, inside -0.3 V up to about 480 A); D203 / D202 stay at a few mA behind R203. **What is left:** the VAC, ACP and ACN pins (three pins, not one) sit beyond their -0.3 V absolute minimum; since D-075 each pin net is clamped by its own Schottky behind 10 ohm at about -0.57 V at 100 A, so up to about 0.27 V past the limit, with the pin's own current small (the pins' injection tolerance is not in the datasheet); a bigger surge than these can kill the charger (no fallback, R-013); the site surge level is not on file. The arrester has nothing to do without an earth (optional). Solar capacitors stay at 52 % of rating at a cold dawn and 87 % in a full surge. The dish and its mount must be insulated from earth (`state/BONDING_FLOATING_BOX.md`). **[accept]**
20. A shorted charger FET (Q101) is held off the packs by the barrier, but the charger side then sits at the string voltage: the four 35 V output polymers are over their rating until the PV plug is pulled. **[accept]**
21. 16 sense / divider resistor positions have no anti-sulfur part in stock at their value and use standard thick film (list in `state/stock/parts_d046.md`). **[accept, or accept the nearest anti-sulfur values and re-run the calcs]**
22. At the 26.0 V battery clamp, U1001 VIN is at 81 % of 32 V and the BTG7016A VS at 93 % of 28 V (surge only). (C108 to C111 and C1209 are X7R since D-063.) **[accept]**
23. **TVS stand-off 1.046 x the -10 C cold Voc, not SPEC B2's 1.1 x (D-064):** a 58 V part (1.12 x) clamps at 93.6 V, over the charger's 85 V absolute maximum, so SPEC B2's two rules cannot both be met (`pv_input.md` 2). ACOV sits at 52.34 to 53.52 V between the 51.64 V cold Voc and the 54 V stand-off; J201 label '52 V MAX'. **[accept]**

**Requirement conflicts for you to rule on (not exceptions; SPEC not edited):**
- **PWR-007:** use the D-038 text below.
- **PWR-003 / FWH-002 (D-044, replaces the D-039 text):**
  - PWR-003: "The ICHG pin sets the no-firmware charge ceiling (about 2.2 A) at or under 70 % of the maximum of the smallest pack that can receive it with no firmware (the A packs, LF-H 3.45 A), with all of it in one pack. With firmware, each pack charge path is measured and held at or under 90 % of that pack's maximum charge current, worst case over the measurement accuracy, and the total charger output is at most 7.5 A (top 7.8 A)."
  - FWH-002: "Firmware holds each pack's measured charge-path current at or under its limit (A packs 3.00 A, docks 2.85 A as read) by adjusting ICHG_REG in a 100 ms loop. Any loss of measurement returns the total to 2.80 A. The charger watchdog stays enabled whenever ICHG_REG is above 2.80 A."

## Buy list (you place every order)
- **BTG7016A-1EPW, at least 15.** JLC has only 70 in stock.
- **PAC1954T-E/4MX** (U502): JLC has exactly 500 and no drop-in was found. Check on the order day; buy and consign if it falls under 500 (RISKS R-015).
- U501 is now INA237AIDGSR (10,688 in stock, D-060); INA228 had 91.
- **BQ25756EVM**, for one bench afternoon.
- A Raspberry Pi RTC battery.
- Confirm the PV0 button is the momentary version.
- Panels in series (D-045): 10 AWG two-core cable for the run to the box (bundled with the Starlink cable, `state/BONDING_FLOATING_BOX.md`), the real panel datasheet (Voc, its temperature coefficient, bypass diodes).
- **PV isolator at the bulkhead (D-066):** DC-rated 2-pole PV switch, 60 V / 10 A DC or more, breaks under load, IP65 (`state/PV_ISOLATOR.md`). No product chosen.
- Surge arrester: **optional** since the owner ruled out an earth (D-062): it cannot protect the charger without one.
- **5.0SMDJ54A/TR13 (D206 only since D-070):** JLC has 164, one per board (6 with attrition for 5): check on the order day; second-source datasheet not on file. D205 is the well-stocked 5.0SMDJ54CA.
- FSV12100V (D207): JLC 936.
- One Keystone 3557-2 holder and one 0891 fuse to measure fit and height before the footprint is frozen (critic overnight_2 M6).
- A Pi-side harness drawing with cavity maps for both ends (critic overnight_3 M3).
- On the PCB order:
  - 2 oz outer / 1 oz inner copper (confirm the stack-up with JLC).
  - **Via-in-pad (filled and capped, POFV)** for the BTG7016A pad vias. The 4-layer cost is not on file; read it off the quote.

**Parts we supply** (hand-fit, or consign to JLC; quantities for 5 boards, spares not included):

| Part | Refs | Per board | For 5 | Why |
|---|---|---|---|---|
| Molex 43045-2001 (Pi harness) | J1001 | 1 | 5 | not listed at JLC |
| Molex 39-30-1060 (PV) | J201 | 1 | 5 | not listed at JLC |
| Molex 39-30-1040 (A packs) | J301, J321 | 2 | 10 | JLC lists it (C293510, 2,754 in stock, critic overnight_4 L1): JLC THT or hand-fit, your choice |
| Molex 39-30-1020 (docks) | J401, J431 | 2 | 10 | JLC lists it (C240832, 5,271): JLC THT or hand-fit |
| Keystone 3557-2 fuse holder | F301, F321, F401, F431 | 4 | 20 | not at JLC |
| Littelfuse 0891010.NXS fuse | F301, F321, F401, F431 | 4 | 20 | pushed into the holders by hand |
| BTG7016A-1EPW | U1201 | 1 | 5 (buy 15) | 70 in stock |

## Bring-up notes (day one)
- **Fit 10 k stand-ins R140 / R151 (across J101 / J102), or plug in both A pack NTCs.** Without them the A packs are not charged (each path stays off); the docks still can be.
- **Harness before Pi (critic overnight_3 M3):** continuity-test the J1001 harness against its drawing, then power the board into the harness with NO Pi: 5.1 V only on Pi pins 2 / 4, 0 V on every GPIO pin. Only then mate the Pi.
- Measure both J2 pads to Pi GND; remove D1701 / D1704 if either is above 5.0 V (D-057).
- **After a hardware low-voltage cut, the Pi restarts only once the bank rises above 11.85 V** (worst case 12.94 V, `calcs/pi_uv_cut.md`). In practice that means only under charge.
- STAT, INT and PG are open, so read the charger's state over I2C.
- **TP202 is PV-, NOT ground** (silkscreen 'PV-, NOT GND', D-066): a scope ground clip there shorts Q201. Use GND test points only for the probe ground (`out/BRINGUP.md`).
- Never plug or unplug J201 with the panels in sun: PV isolator OFF first (`out/FIELD_SERVICE.md`).

## Bench tests owed (first board)
- **EVM afternoon, must run before ordering** (`calcs/dawn_start.md` 5): dawn start from 0 V into an LM74800 pair and one / two packs; no pack (terminate / restart cycle, EN_TERM default and 0); pin-only ceilings at 22.6 k / 10.5 k / 6.84 k; ICHG_REG step; MPPT with ICHG_REG capped; unpowered charger behind a TCA9517A on a 3.3 V bus.
- OV barrier: ramp the charger side past 16 V with packs on CHG_BUS: the barrier must open and re-close (D-046).
- One-day sun test with a thermocouple on an A pack inside the real enclosure (D-058, R-011).
- **Shaded panel on the real cable (D-064):** cover one panel fully at the end of the real cable; the charger must keep charging (VAC regulates near 9 to 10 V, boost mode); log VAC, IBUS, output. Cold dawn: log Voc against ACOV.
- **EVM: ACUV floor and VAC_DPM 8.84 V** with a supply ramped down to 8 V; ICHG pin at 8.45 k (A pair) and 6.82 k (dock).
- **Input ripple at the Q101 drain, VAC and ACP - ACN ripple and the IAC reading at 7.5 A out** with the 4 / 4 polymer split and 2 mohm RAC_SNS (D-069), compared with the EVM.
- **Long cable:** one panel stand-in (22 V, 2.5 ohm) through 117 uH, VAC ramped 9 to 15 V at 4 A out: no oscillation, else fit R139 / C136 (`long_cable_stability.md`).
- **ICHG resistance check** on every board before power, each FET of each switch pair through the midpoint pads TP119 to TP121 (`out/BRINGUP.md`).
- KILIM at 7.15 k and KICHG at 22.61 k are outside the datasheet's tested resistor values: measure both ceilings on the EVM (D-077).
- **Starlink DEN hold:** scope DEN through a CLS start; IS must read the load current afterwards (`starlink_den_hold.md`).
- **Kill the charge-loop process with the lines high:** time the Pi reset (exception 11, R-020).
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

**Slip:** Gate 1 was due Dec 2 and is still unsigned on Dec 4. The overnight fixes add a floorplan round (V17) and the EVM afternoon before capture, so Dec 5 (Gate 2) is not reachable; the realistic order is Gate 1 sign-off, V17 floorplan, EVM bench, then capture. Capture cannot start before it is signed, so Dec 5 holds only if you sign by the morning of Dec 4 and every step passes first time.

## Signature (copy into `state/DECISIONS.md`)
`Gate 1 signed by Adi, ____ Dec 2026. Picks D-031 to D-060: confirmed / except ____. Exceptions accepted: 1 to 22 / except: ____.` (D-045: the solar surge is exception 19 again; the D-043 parallel exception is gone)
`PWR-007 replaced by: "Pi 5 V rail: at the Pi's 5 V header pins, at least 4.86 V at 5 A and at most 5.25 V at no load, worst case over part tolerance, temperature and harness (calc in calcs/); regulation band of the buck within +/-2 % of its set point; ripple within Pi spec." (D-038) approved / replaced by: ____`
`PWR-003 / FWH-002 replaced by the D-044 text: approved / replaced by: ____`
