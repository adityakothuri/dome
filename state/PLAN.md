# Dome A board: the plan (4 Dec 2026, netlist V7 + D-044 to D-060, floorplan V17)

**Status:** five independent audits ran overnight (`state/CRITIC/2026-12-04_overnight_1..5`). Every CRITICAL / HIGH / MEDIUM circuit, part, firmware and document finding is fixed, reduced or written down below (DECISIONS D-046 to D-060). Floorplan V17 places every part of this netlist (`state/placement/HANDOFF_V17.md`). **Gate 1 is not signed.** No schematic yet. Branch `overnight/2026-12-01` in `~/dome-a-pcb`: nothing pushed, merged or ordered.

## The board
One 4-layer board, 1.6 mm, 2 oz outer copper, shaped like a U around the Pi 5. Solar comes in on the right leg and the Pi connects on the left leg. Every battery and output plug sits along the lower edge. The Pi 5 is the only computer.

| Block | What it does |
|---|---|
| Solar MPPT charger (BQ25756) | An over-voltage barrier (D-046) between the charger and the packs opens at 16 to 17 V, so a failed charger cannot put the panels on the packs. |
| (charger, continued) | 2 x 100 W panels **wired in series** (about 36 V, 44 V open circuit, 6 A short-circuit; D-045), hung in the trees on a long 10 AWG cable. 54 V solar TVS; charging runs from 13.6 to 53 V and only bucks. With no software it charges at about 2.2 A and 13.5 V. The current ceiling rises in hardware only while the Pi has a dock switched on (D-047). |
| 2 A packs (LF-H, 57.6 Wh each) | Each has a plug, a 10 A fuse, a crowbar and ideal diodes, so no pack can charge another. Each one charges whenever the sun is up AND its own NTC reads 0 to 45 C (D-050): a hot, cold or unplugged A pack stops only itself. |
| 2 docks (PR-CU-R567, 84 Wh each) | Same as the A packs. The charge switch (LM74800) is off unless the Pi turns it on inside the pack's 0 to 45 C window. |
| Charge current per pack (D-044) | A 5 mohm shunt in each of the four charge paths and one PAC1954 read every pack's charge current. The Pi holds each pack under 90 % of its maximum. |
| Battery monitor | Shunt plus INA237 on the bank (D-060; INA228 out of stock). The charger reports its own current and sits behind an I2C buffer that cuts it off the Pi's bus whenever it is unpowered (D-051). |
| Pi 5 V supply (TPS56837) | Turns on by itself above 11.85 V and off below 10.44 V, so the Pi's alarm can wake it. |
| Starlink switch (BTG7016A) | Dish on and off from the Pi. It trips on a fault and never holds more than 6.7 A. |
| AudioMoth port | Power switch from the Pi, plus USB data. |
| Button and LED ring | Wired to the Pi's own power pads. |

**404 parts, 382 fitted, 187 nets** (D-046 to D-060 added 36 fitted parts, about 430 mm2, and removed 6, about 60 mm2). **Board V17: D 89.75, 212 x 149.75 mm, 17 174 mm2** (V16b: D 84, 212 x 144, 16 453 mm2; +721 mm2). The same U and the same A width. D grows by 5.75 mm because the four charge shunts, the A-path second FETs and their 9-via fields have no width in the cell row, so the cells take them in height. Five posts, five rests (R5 new, under the charger lid zone).

![Floorplan V17](../out/V17_floorplan.png)

## Checks (re-run 4 Dec 2026, D-057)
- `intent_check`: **PASS**. 404 components, 187 nets, 1030 pins, 31 nc (`overnight/checks/intent_check_d057.txt`).
- `intent_rules`: **29 findings** (was 32): R4 3, R6 18, R8 2, R18 3, R26 3. Structural errors 0. All are exceptions below. Output `overnight/checks/intent_rules_d057.txt`. Rule rows re-pointed for the new circuits and one checker extension (R23 `en_extra` on LM74800 rows): logged in `overnight/STATE.md`, 'Rule changes for Adi to review (4 Dec, D-046 to D-060)'.
- Intent seeded faults: **235 of 235** caught, 12 known blind spots (`overnight/checks/seed_faults_d057.txt`; new seeds D46a to D57a, M1a, M1b, V7c2; the two faults critic overnight_4 found unseen are now caught).
- Library: every footprint (52) and both symbol libraries load in kicad-cli; `state/LIBRARY_V7.md` regenerated, 0 missing (INA237, TCA9517A, PAC1954 rows added).
- Floorplan checker V10 on V17: **32 of 39** (`out/V17_D89.75_check.txt`). It now also checks part coverage, courtyard overlap, enclosure contacts, the series shunts and the OV barrier in the walks, the project via and PV clearance at 1.0 mm. FAIL: reach (owner-relaxed), corridors (long signal lanes, one junction bookkeeping), returns (Q201 field, BAT_BANK_P2 plane slice), flow (Pi feed, critic M5), fields (+5V_PI 11 vias), shared nets / routes (PI_3V3, I2C_A_SCL). Module checks: PASS (`out/V17_module_check.txt`). Seeded faults: `out/V17_seeded_faults.txt`. Plate model with R5: 0.09 / 0.22 mm (nominal / worst), was 0.25 / 0.50 (`calcs/board_flex_v17.md`).

## What the Pi software must do (full list in `ARCHITECTURE_V7.md`)
- **Charger init on every dawn (charger POR):** ICHG_REG 2.80 A first, EN_ICHG_PIN stays 1 (never 0), EN_TERM 0, VBAT_LOWV 55 %, IPRECHG 0.5 A, VRECHG 93 %, EN_PFM 0, VAC_DPM 24 V, EN_MPPT 1 (sweep every 10 min), watchdog 40 s; read all back; detect the next POR by EN_MPPT reading 0. Never set EN_HIZ or clear EN_CHG.
- **Charge loop:** each path at or under 3.00 A (A) / 2.85 A (dock); proportional cut when over (not straight to 2.80 A); freeze ICHG_REG during an MPPT sweep. On start write 2.80 A, read back, THEN drop the dock lines.
- **Docks:** line high only inside the wing NTC window and while the path takes 0.30 A or more; drop on an NTC jump or a near-zero reading.
- **Absorb:** CHG_VABS high from dawn until every active path is under C/20 for 10 min (2 h cap), then hold.
- **Charger fault:** a path stuck over its limit with ICHG_REG at 2.80 A, or a dead CHG_BUS in sun: switch both docks on, alarm 'unplug the PV'.
- **Watchdogs:** kernel_watchdog_timeout 5 s, BOOT_WATCHDOG_TIMEOUT set; RTC alarm set and read back before every halt; refuse loads and halt if the bank is under 12.0 V at boot.
- **Measure:** integrate bank charge in software (INA237 has no accumulator); Starlink IS on AIN2 at +/-1.024 V, fault above 0.70 V.
- **A packs' temperature is hardware (D-050):** nothing for the Pi to do.

## Exceptions to sign (one line each; my pick in brackets)
Closed by D-046 to D-060: the old 13 (one A pack stops all charging) and the old 11 as written (a Pi reset leaves 7.3 A on one A pack for 40 s).
1. My picks D-031 to D-060 (D-043 withdrawn). Only you can sign them. **[confirm]**
2. The Pi 5 V is on whenever the bank is above 11.85 V. Switching it off needs a second controller, which was cut. **[accept]**
3. A Pi that halts without setting its alarm stays off until someone presses the button. **[accept]**
4. Docks charge only while the Pi is awake; their 0 to 45 C limit is Pi software. (A packs are now hardware-gated.) **[accept]**
5. A reversed pack blows its fuse and may damage its charge FETs, its LM74800 (A packs too since D-050), the charger's sense pins or the charge-current monitor U502. Firmware then runs at 2.80 A. **[accept]**
6. A 12 to 17 A dish fault can blow an A fuse before the Starlink switch trips. **[accept]**
7. Pack headers run close to the fuse (A: 9.5 A; docks 111 % of their 80 % figure). The pack's own 7 A protection covers them. **[accept]**
8. A partial short on the bank copper itself (not a part) is limited by nothing but the pack fuses and protections. **[accept]**
9. Five 10 uF standard-termination ceramics stay on VBAT_SYS (Pi buck input; no verified soft part in stock); eight 0.47 uF charge-pump capacitors (not across the bus) and four charger-output 10 uF are standard too. **[accept, or pick: TDK CNA once its datasheet is on file, or series pairs]**
10. Between 5 A and the Pi buck's 9.8 A limit nothing trips: a damaged Pi cable can run the harness at up to 163 % and L1001 at 134 C (125 C max), forever; firmware can only alarm. A fuse does not close it (a 7 A fuse needs hours at 140 %). **[accept]**
11. Charge ceiling: if the Pi HANGS with both dock lines high and both docks stop taking charge at that moment, one A pack can take up to 7.68 A (223 %) until the 5 s watchdog resets the Pi. A Pi reset, halt or dock-off can no longer cause it (hardware, D-047). **[accept]**
12. Pi harness +5 V contacts carry 2.5 A each at 5 A (rated 3 A at the Pi end). **[accept]**
13. **The A packs are too hot to charge in the box as modelled (D-058):** they sit at about 40 to 68 C and may charge only 1.5 to 2.8 h a day; the docks carry the station. Change the enclosure (A packs in their own shaded, vented space) or accept the A packs as a reserve that only drains. **[change the enclosure]**
14. Standby draw about 0.67 to 1.05 mA plus up to 10 uA for the two A-path LM74800s in shutdown (`idle_budget.md` is stale). **[accept]**
15. Energy: 589 Wh/day load against about 629 to 646 Wh harvest at 4 PSH (`pack_temp_energy.md`), with only the docks as night storage in the hot-box case (about 118 to 152 Wh usable against about 141 Wh of night load). A dish schedule is still required for dull days. **[accept]**
16. Charger voltage is accurate to +/-0.7 %, not the +/-0.5 % PWR-002 asks for. **[accept]**
17. LED-ring resistors R1701 / R1702 get their values at bring-up, from the PV0 datasheet (momentary NO part required). **[accept]**
18. 29 rule findings stay open, each one an item of this list. **[accept]**
19. **Solar surge (rewritten, D-055):** no external arrester can by itself keep the charger under 85 V line to line: every product read leaves 230 V or more, and the board TVS conducts from 60 V. The board now has two TVS in parallel and holds 85 V up to about 98 A (25 C) / 77 A (85 C) of 10/1000 us line-to-line current; a bigger line-to-line surge can still kill the charger. The arrester (Bourns 1440-PV-48-D proposed, Uc 85 V) handles the common mode and needs an earth at the box, which is not on file. Solar capacitors stay at 52 % of rating at a cold dawn and 87 % in a full surge. **[accept]**
20. A shorted charger FET (Q101) is held off the packs by the barrier, but the charger side then sits at the string voltage: the four 35 V output polymers are over their rating until the PV plug is pulled. **[accept]**
21. 16 sense / divider resistor positions have no anti-sulfur part in stock at their value and use standard thick film (list in `state/stock/parts_d046.md`). **[accept, or accept the nearest anti-sulfur values and re-run the calcs]**
22. At the 26.0 V battery clamp, U1001 VIN is at 81 % of 32 V and the BTG7016A VS at 93 % of 28 V (surge only); C108 to C111 and C1209 are X7S (16.1 asks X7R / X5R). **[accept]**

**Requirement conflicts for you to rule on (not exceptions; SPEC not edited):**
- **PWR-007:** use the D-038 text below.
- **PWR-003 / FWH-002 (D-044, replaces the D-039 text):**
  - PWR-003: "The ICHG pin sets the no-firmware charge ceiling (about 2.2 A) at or under 70 % of the smallest pack maximum with all of it in one pack. With firmware, each pack charge path is measured and held at or under 90 % of that pack's maximum charge current, worst case over the measurement accuracy, and the total charger output is at most 7.5 A (top 7.8 A)."
  - FWH-002: "Firmware holds each pack's measured charge-path current at or under its limit (A packs 3.00 A, docks 2.85 A as read) by adjusting ICHG_REG in a 100 ms loop. Any loss of measurement returns the total to 2.80 A. The charger watchdog stays enabled whenever ICHG_REG is above 2.80 A."

## Buy list (you place every order)
- **BTG7016A-1EPW, at least 15.** JLC has only 70 in stock.
- **PAC1954T-E/4MX** (U502): JLC has exactly 500 and no drop-in was found. Check on the order day; buy and consign if it falls under 500 (RISKS R-015).
- U501 is now INA237AIDGSR (10,688 in stock, D-060); INA228 had 91.
- **BQ25756EVM**, for one bench afternoon.
- A Raspberry Pi RTC battery.
- Confirm the PV0 button is the momentary version.
- Panels in series (D-045): 10 AWG two-core cable for the run to the box, the real panel datasheet, and a PV surge arrester at the cable entry: Bourns 1440-PV-48-D proposed (`state/datasheets/bourns_1440.md`), plus an earth at the box for it.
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

## Bench tests owed (first board)
- **EVM afternoon, must run before ordering** (`calcs/dawn_start.md` 5): dawn start from 0 V into an LM74800 pair and one / two packs; no pack (terminate / restart cycle, EN_TERM default and 0); pin-only ceilings at 22.6 k / 10.5 k / 6.84 k; ICHG_REG step; MPPT with ICHG_REG capped; unpowered charger behind a TCA9517A on a 3.3 V bus.
- OV barrier: ramp the charger side past 16 V with packs on CHG_BUS: the barrier must open and re-close (D-046).
- One-day sun test with a thermocouple on an A pack inside the real enclosure (D-058, R-011).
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
