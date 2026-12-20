VERDICT: WORKS WITH FIXES. 0 BLOCKER, 1 HIGH, 2 MEDIUM, 5 LOW. No copper, part or value change is needed in the loads and control domain. The fixes are one document (the Pi software specification), one 15-minute bench measurement on the real Starlink Mini, and two config lines.

# Audit: loads and control domain (Pi 5 V supply, Starlink switch, AudioMoth, I2C and monitoring, button and LED, Pi interface), 20 Dec 2026

Scope: sheets 15, 16, 17 and 18 of `kicad/dome-a-core`, the J1001 harness, and the Pi software duties that this hardware depends on. Sources were `out/d107/netlist.xml` (parsed directly), `out/fab/BOM_JLC.csv`, the datasheet text extracts in `refs/datasheets/txt/`, the calcs (each recomputed where a number matters), `out/HARNESS.md`, `out/BRINGUP.md`, `out/PI_SOFTWARE.md`, `state/ARCHITECTURE_V7.md`, `state/DECISIONS.md` and `state/RISKS.md`. No KiCad job was re-run. Nothing in the design was edited.

## Answers to the five questions

**1. Pi 5 V supply (U1001 TPS56837, U1002 LM74700 + Q1001, JP1002, J1001).**
- Output voltage. VOUT = 0.6 x (1 + (R1004 49.9 + R1002 75.0 k + R1020 909) / R1003 10.0 k) = **5.158 V nominal** (TPS56837 SLVSGM3B Eq. 6, p.18). VFB is 0.591 to 0.609 V over -40 to 150 C (p.5). With 0.1 % and 1 % resistors the range is **5.071 to 5.245 V**. I recomputed this; it matches `calcs/pi_rail.md` 3a.
- Mode and current limit. MODE R1001 = 10 k selects **500 kHz** and the **ILIM-1** low-side valley limit of **6.0 / 7.2 / 8.5 A** (Table 6-1, p.13; p.5). The output limit is at least about 6.7 A (valley minimum plus half the ripple).
- L, C and compensation follow TI's own table row for 5 V at 500 kHz: 3.3 uH, 22 uF x 1 to 10, C10 100 to 200 pF (Table 7-2, p.19). The design has 3.3 uH, 3 + 1 x 22 uF 25 V 1210 and 150 pF across R6.
- Inductor. Ripple is 2.0 A p-p at 14.6 V in (Eq. 8, p.20, my calc), so the peak is 6.0 A at 5 A out. The MWSA1004S Isat is 12.8 A. A fault peak (8.5 A + ripple) stays under that.
- Capacitor ratings. Input: 5 x 10 uF 50 V X7R 1206 + 0.1 uF; at 14.6 V the bus uses 29 % of the rating. Output: 25 V parts at 5.25 V.
- Soft start. C1012 47 nF gives Tss = 47 nF x 0.6 V / 6 uA = **4.7 ms** (Eq. 1, p.13).
- Enable. R1023 97.6 k / R1007 10.7 k on EN form a hardware UVLO. With IEN 1 uA + 3 uA (p.5, p.14) it turns on at **11.85 V** and off at **10.44 V** typical. I recomputed both. Worst case it turns on at up to 12.94 V (VEN_ON max 1.26 V). The bus is above that for most of a LiFePO4 bank's range.
- Ideal diode. The LM74700 runs from 4 V on ANODE (lm74700-q1.txt line 324). Its charge pump gives at least 8 V of gate drive at a 3.2 V anode (line 385). The BSC014N04LS is specified at VGS 4.5 V. It blocks back-feed from a Pi USB-C supply, as HAT+ spec section 4 asks ("must only source current", hat_plus_spec.txt line 404).
- Voltage at the Pi pins. At 5 A it is **5.06 V typical and 4.880 V worst** (100 mm of 22 AWG, two +5 V and six GND circuits, 60 C, maximum contacts). My own loop sum is 27.4 mohm x 5 A + 29 mV (FET) + 5 mV (JP1002) + board copper = 0.19 V, which agrees. The Pi throttles at 4.63 V +/-5 %, so the worst-case threshold is 4.86 V (rpi5.md item 4). The SPEC's ">= 5.0 V at 5 A" is met typically but not in the worst corner (L1). At ordinary loads of 2 to 3 A the worst corner is about 5.0 V.
- Load capacity. The bought Samsung 980 SSDs (`~/dome/dome_cad/bom/bom.json` line 212) plus a Pi 5 under load fit inside 5 A. I did not find a measured figure for the NVMe Base Duo switch chip (could-not-verify list).
- USB current limit. Back-powering through the header gives no USB-PD negotiation, so the Pi 5 assumes 3 A and limits USB to 600 mA. `usb_max_current_enable=1` is documented (`out/PI_SOFTWARE.md` section 1, D-030), which is correct (rpi5_docs_boot_flow.txt line 81). `PSU_MAX_CURRENT=5000` is not documented (L2).

**2. Starlink (U1201 BTG7016A-1EPW, direct from VBAT_SYS, no boost).**
- Voltage. The dish gets the bus minus the path drop. The Mini sheet says 12 to 48 V, 60 W maximum, 25 to 40 W average ([Starlink spec sheet](https://starlink.com/specifications?spec=5)). On a 13.0 to 14.6 V bus it is inside the sheet. Between about 12.3 and 12.8 V on the bank it falls under 12 V at the dish (L3). The switch has no hardware cut of its own. The dish only turns off when the Pi drops SL_SW_EN or the Pi rail cuts at 9.4 to 10.8 V.
- Current. RDS(on) is 18 mohm typical and 33 mohm maximum (p.35/36, txt lines 222-223). OCT R1204 30.1 k trips at 8.6 to 20 A. I2t curve 3 (R1205 21.5 k) carries 5.5 to 6.7 A for ever. That covers 60 W at 12 V (5.0 A). I checked the R values against the windows quoted in `calcs/starlink_hss.md`.
- IS scaling. kILIS is 6900 (txt line 227). The IS load is 1.00 k in parallel with (4.7 k + 1.30 k) = 857 ohm, above the 820 ohm minimum. AIN2 = I_L / 6900 x 857 x (1.30 / 6.00), which is **26.9 mV per amp**. A 6.7 A dish reads 0.180 V. The IS fault current (4.4 to 10 mA) reads 0.82 to 1.86 V. AIN2 stays at or under 3.16 V up to IS = VS = 14.6 V, so D1202 does not conduct in normal operation. I recomputed all of this; it matches `calcs/starlink_imon_v7.md`.
- Enable. SL_SW_EN (GPIO12) has a 4.7 k pull-down and a 4.7 k series resistor to IN. DEN is driven from a peak hold of the same line (D1205, C1212 22 nF, R1213 22 k). IN high is 2.43 V against VDI(TH) 2.0 V maximum, after the 0.35 V lift from IGND 7.4 mA in the 47 ohm RGND. DEN high is 2.11 V worst against 2.0 V (L4). With the Pi off, IN is at most 0.44 V against 0.8 V minimum, so the dish is OFF.
- Start-up. The dish only starts with the CLS PWM burst. That requirement is missing from the software specification (H1), and it is unproven on a real dish (M1).

**3. Pi-facing signals.**
- No board net can put more than 3.3 V on a Pi header pin. Every line J1001 carries to the header was traced: 1, 2, 3, 6, 7, 11, 12, 13, 16 and 17.
- Every enable line has a board pull-down: 2.2 k to 4.7 k.
- The I2C bus has the Pi's own 1.8 k pull-ups only (rpi5.md line 107).
- The charger is behind U106 TCA9517A. Both sides are high-impedance when either supply is off (tca9517a.txt lines 28-29). The B side (the Pi side) carries the static offset.
- I2C addresses, each read from its datasheet table:

| Address | Device | Source |
|---|---|---|
| 0x10 | PAC1954, ADDRSEL = GND | pac195x Table 6-1, txt line 2135 |
| 0x40 | INA237, A1 = A0 = GND | ina237 Table 7-2, txt line 982 |
| 0x48 | ADS1115, ADDR = GND | ads1115 Table 7-2, txt line 1291 |
| 0x6B | BQ25756, fixed | bq25756 txt line 2295 |

  No two collide, and no Pi-internal device sits on I2C1.
- GPIO map. These match the Pi header standard (`state/datasheets/rpi5.md` section 1 table, taken from the official GPIO page), `out/HARNESS.md` and the netlist:

| Signal | GPIO | Header pin |
|---|---|---|
| P1_CHG_EN | GPIO17 | 11 |
| P2_CHG_EN | GPIO27 | 13 |
| ICHG_A_EN | GPIO22 | 15 |
| AM_EN | GPIO23 | 16 |
| CHG_VABS | GPIO24 | 18 |
| SL_SW_EN | GPIO12 | 32, PWM0[0] (rp1 peripherals txt line 804) |
| BTN_LED | GPIO13 | 33 |
| SDA, SCL | GPIO2, GPIO3 | 3, 5 |

  Power and ground: +5 V on pins 2 and 4; GND on 6, 9, 14, 20, 25 and 30; 3V3 on pin 1.
- J1001 footprint. Pins 1 to 10 sit in the row 4.32 mm from the pegs, pins 11 to 20 in the far row, and pin 1 is at the end matching Molex circuit 1. This matches Molex SD-43045 p.1, PCB layout, which I rendered and read. So the moulded cavity numbers in HARNESS.md map to the right nets.
- J2 button. PWRBTN_A and PWRBTN_B go only to J1701.3/.4, D1701/D1704 (PESD5V0S1BL) and the J2 tail. A press shorts the two J2 pads. No other board net touches them.
- Pi off or STANDBY: every enable is at 0 V, PI_3V3 is unpowered, and no board path feeds PI_3V3 or a GPIO. The INA237 inputs are specified as independent of VS (ina237 txt lines 605-609).
- Pi booting: the worst pad pull-up of 37 k against the board pull-downs gives 0.21 to 0.44 V, under each part's off level (`calcs/gpio_map.md`; I re-ran it, see the checker section).

**4. Always-on rails and no-firmware behaviour.**
- There is no always-on rail on this board; the MCU was cut by D-029. Standing current with the Pi down and no PV is 0.84 mA typical and 1.33 mA maximum (`calcs/standing_v7.md`). The eight LM74700s are 77 % of it. A halted Pi (POWER_OFF_ON_HALT=1) adds about 3 mA at 5 V.
- No firmware: the Pi rail comes up by itself on any bus above 11.85 V (12.94 V worst), and the Pi boots by default.
- Dish, AudioMoth, docks and absorb leg are all off through their pull-downs.
- The charger domain (not audited here) holds 13.48 V at its pin ceiling.
- This is safe and useful: the computer recovers by itself when the bank recovers.

**5. Day-one blockers.**
- The Pi: none found, provided T16 in `out/BRINGUP.md` passes before a Pi is connected.
- The Starlink: it will not start if the software does what `out/PI_SOFTWARE.md` says (H1), and the start is unproven on a real dish (M1).

## Findings

### H1 (HIGH): `out/PI_SOFTWARE.md` is named as the Pi software specification, but it contains none of the Starlink rules. A dish started by setting GPIO12 high will latch U1201 off.
- **The document is the specification.** `state/CRITIC/2026-12-15_SUMMARY.md` section 4 says "Pi software: nothing exists yet. `out/PI_SOFTWARE.md` is the specification." BRINGUP "Before sealing" item 4 tests against it.
- **What it leaves out.** It has no CLS start and no IS check, and it does not reference `state/ARCHITECTURE_V7.md`. `grep -i "cls\|pwm\|starlink" out/PI_SOFTWARE.md` returns only lines 6 and 19 ("Starlink ... off", "drive ... SL_SW_EN ... low").
- **Where the rules actually are.** Only in `state/ARCHITECTURE_V7.md` lines 76-80 and calcs:
  - CLS PWM exactly 30 kHz, 50 % on GPIO12;
  - 5 ms low before a start;
  - latch reset with the line low for at least 100 ms;
  - fault when AIN2 > 0.70 V;
  - no AIN2 sample for 1 ms after the line goes low;
  - no dish start under about 11 V on the bank (`calcs/pi_uv_cut.md` section 5);
  - a fresh CLS burst after every Pi reboot.
- **What the datasheet requires.** BTG7016A-1EPW Rev. 1.11 section 7.2.3, p.31-32 (txt lines 1744-1750): "a current sense measurement must be performed before leaving CLS mode". This also has no firmware requirement and no retry limit (RISKS sheet 17 items 10, 17 and 19).
- **Why a plain GPIO-high start fails.** Normal turn-on slews at 0.16 to 0.39 V/us (p.35, txt line 1912). The charging current I = C x dV/dt reaches the 8.6 A minimum OCT trip:
  - at 22 uF of dish input capacitance at the fast corner;
  - at **54 uF at the slowest corner** (8.6 A / 0.16 V/us; my calc).
  A 60 W, 12 to 48 V input almost certainly has more than 54 uF. The OCT trip latches the output off (p.42).
- **Why it matters.** Whoever writes the image from the named specification gets a dish that never comes up. Remote access is the point of the station.
- **What would settle it:**
  - Add a "Starlink" section to `out/PI_SOFTWARE.md` that copies ARCHITECTURE_V7 lines 76-80. Add the CLS exit IS check with a numeric pass band and a retry limit inside tCLS 100 ms / nCLS_ACT 50 k (p.35).
  - Add the Starlink cut level in bank terms (L3).
  - Add the config lines the image needs: `dtparam=i2c_arm=on` for I2C1 on GPIO2/3, a PWM overlay for GPIO12, and GPIO2/3/12 drive strength (ARCHITECTURE_V7 line 81).
  - Add "dish cold start after a Pi power cycle" to BRINGUP "Before sealing" item 4 (RISKS sheet 17 item 15 already asks for it).

### M1 (MEDIUM): The Starlink start is unproven on a real dish, and the board has no other way to start it.
- **The dish numbers are unmeasured.** Its input capacitance and start-up current are NOT ON FILE (`calcs/starlink_hss.md` sections 5 and 9, bench B3 still open). By that calc, CLS charges up to about 780 uF under the 31 A IL(HOCT) minimum with 6 A of load (p.31, p.47). Above that it relies on thermal auto-restart.
- **There is no fallback.** There is no force-on and no bypass footprint. The fallback part BTS7008-1EPP cannot start more than about 146 uF (RISKS sheet 17 item 8).
- **The start depends entirely on firmware.** The DEN hold margin is 0.11 V worst (L4).
- **Why it matters.** If the Mini's input stage does not start cleanly under CLS, there is no Starlink. The fix would then need a board change after the order.
- **What would settle it.** The Mini is already owned. Before the order, put it on a bench supply at 13 V with a current probe and record the first 100 ms of current, which gives C x dV/dt and the boot surge. If the inrush stays under 8 A at a 0.39 V/us edge, or the input is soft-started inside the dish, the risk closes. If not, decide with the order whether to add a bypass footprint.

### M2 (MEDIUM): The Starlink and Pi-rail start behaviour near an empty bank is defined only in documents the image author may not read.
- **Why the bank matters.** `calcs/pi_uv_cut.md` section 5 shows a dish start can drop the Pi rail if the resting bank is under 10.97 V. ARCHITECTURE_V7 line 75 says "Boot under 12.0 V bank: refuse loads". Neither rule is in `out/PI_SOFTWARE.md`. Its section 5 covers only the Pi's own halt level.
- **Why it matters.** With the bank low after cloudy days, an ordinary scheduled dish wake can drop the Pi rail with no clean shutdown. That puts the NVMe at risk mid-write.
- **What would settle it.** Put both bank thresholds into `out/PI_SOFTWARE.md` section 5, read from U501 (INA237): no dish start under 12.0 V, no load start under 12.0 V at boot. Bench them in BRINGUP "Before sealing" item 4, third bullet.

### L1 (LOW): The Pi pins are 4.880 V worst-case at 5 A, which is under the SPEC's 5.0 V. The 18 mV margin to the Pi's 4.86 V floor rests on an assumed Pi-end contact resistance.
- **Evidence.** `calcs/pi_rail.md` 3a; D-038 item 4 calls it a requirement conflict and is still "PROPOSAL, not answered". `out/d107/intent_rules.txt` line 10 still reports it as an R4 FAIL. The Pi-end contact is now gold 90119-2110 (D-106 f), and its contact resistance is not on file (20 mohm ASSUMED).
- **Why it matters.** Only at a sustained 5 A in the worst corner. Typical is 5.06 V at 5 A.
- **What would settle it.** The T16 step 6 measurement on the first board at 5 A. Then the owner signs D-038's PWR-007 text, so the checker stops reporting it.

### L2 (LOW): `PSU_MAX_CURRENT=5000` is not in the bootloader configuration.
- **Evidence.** `out/PI_SOFTWARE.md` section 1 sets only `usb_max_current_enable=1`. The bootloader key "instructs the firmware to skip USB power-delivery negotiation and assume that it is connected to a power supply with the given current rating" (rpi5_docs_bootloader_config.txt lines 620-626).
- **Why it matters.** Without it the Pi still runs PD negotiation on every boot over a header feed that cannot answer, and logs the supply as 3 A. Peripherals stay limited if config.txt is ever replaced (for example by an OS reflash).
- **What would settle it.** Add `PSU_MAX_CURRENT=5000` to the EEPROM settings in `out/PI_SOFTWARE.md` section 1. Keep the config.txt line as well.

### L3 (LOW): The dish reaches its 12.0 V sheet minimum while the bank is still at about 12.2 to 12.8 V, and no Starlink cut level is defined in bank terms.
- **The path, bank to dish:**

| Element | Resistance |
|---|---|
| R501 | 1 mohm |
| U1201 | 18 to 33 mohm (txt lines 222-223) |
| JP1201 | 1 mohm |
| J1201 VH, two contacts | 0 to 20 mohm (10 mohm max each, jst_vh txt line 29) |
| VH 16 AWG lead | about 5 mohm |
| BOM_FLAT A17 cable, 1 m 18 AWG, both conductors | 42 to 49 mohm |
| Barrel and board copper | 5 to 35 mohm, ASSUMED |
| **Total** | **72 to 149 mohm** (my calc) |

- **Resulting bank level for 12.0 V at the dish:** 12.24 to 12.50 V at 40 W, and 12.36 to 12.75 V at 60 W. SPEC 1.5 states the dish cut as "< 12.0 V on load", which is too low to keep the dish inside its sheet.
- **Why it matters.** Only the bottom few percent of a LiFePO4 bank is affected. Below the sheet minimum the dish may reboot-cycle; nothing is damaged.
- **What would settle it.** A bank-side dish cut of about 12.5 V in PI_SOFTWARE.md, or an owner note that running under the sheet minimum is accepted. Cut the A17 cable as short as the enclosure allows.

### L4 (LOW): The DEN high level has 0.11 V of worst-case margin.
- **Evidence.** RP1 VOH minimum 2.9 V (rpi5.md line 111), less BAT54 VF up to 0.32 V (bat54ht1g p.2), less 25 uA x 4.7 k, less the 0.35 V RGND lift, gives 2.11 V against VDI(TH) maximum 2.0 V (btg7016a txt line 1043). During the 30 kHz burst it drops to 2.02 V. This is already RISKS R-025 and sheet 17 item 9.
- **Why it matters.** If DEN reads low, IS diagnosis is lost and the part can enter idle mode at light load, where protection is off (p.25). The dish start is not affected.
- **What would settle it.** The DEN scope test in `out/BRINGUP.md` ("Starlink DEN hold"), with the probe ground on U1201 pin 1 rather than board GND.

### L5 (LOW): D1201 (SS54) hot leakage is not bounded by its datasheet at the bus voltage, and the project's own calc verdict is "SHORT". The part was not changed.
- **Evidence.** `state/calcs/d1201_leakage.md`: maximum 50 mA at 40 V / 100 C, no maximum given at 14.6 V; runaway cannot be excluded for a worst part on 85 to 100 C copper. BOM_JLC line 45 still has C22452 SS54.
- **Why it matters.** At an ordinary 25 to 40 W dish load, U1201 dissipates 0.15 to 0.3 W and the local copper is far below 85 C, so a typical part is stable. Risk exists only at a sustained 5 A in a hot box.
- **What would settle it.** The hot-plate test of loose parts already in BRINGUP (D-085 items), done before field use.

## What I verified and found correct
- TPS56837:
  - pinout (Table 4-1, p.3) against the netlist pins of U1001;
  - divider and output range;
  - MODE row; EN UVLO levels; soft start;
  - L/C against Table 7-2;
  - input and output capacitor voltage ratings.
- LM74700 pinout and orientation of the ideal diode. Q1001 S = PI_5V_ANODE, D = +5V_PI, so the body diode points toward the Pi; EN is tied to ANODE.
- BTG7016A:
  - pin map (datasheet section 3.2) against U1201;
  - VS range 5 to 20 V normal (txt line 578);
  - RSENSE >= 820 ohm; IS scaling; IN and DEN default-off levels;
  - CLS parameters fVIN(CLS) 22 to 38 kHz, tCLS 100 ms max, nCLS_ACT 50 k (p.35).
- TPS2553DBVR:
  - EN is active high (txt line 153);
  - RILIM 52.3 k gives about 0.5 A (table row 49.9 k = 475 to 565 mA);
  - AudioMoth default off (R1402 4.7 k);
  - J1402 pin 1 (Pi VBUS) goes only to TP1402, so the AudioMoth never back-feeds the Pi's USB VBUS.
- I2C: addresses (table above); one pull-up set per bus; TCA9517A side assignment and unpowered behaviour.
- GPIO map and J1001 cavity map against the netlist, HARNESS.md and the header standard. J1001 footprint numbering against Molex SD-43045 p.1.
- PI_3V3 has no back-feed path with the Pi in STANDBY (HAT+ spec lines 145-146 requirement).
- Every load-domain part is fitted in BOM_JLC except C1211 / R1229 (placeholders, intended DNP). The links JP1002 and JP1201 are fitted. JP1001 is an open header.
- Panel button E-Switch PV0H240SS-331 (BOM_FLAT D18): green LED, about 2.8 V at 20 mA with no internal resistor ([DigiKey listing](https://www.digikey.com/en/products/detail/e-switch/PV0H240SS-331/5964417)). From PI_3V3 through R1701 100 ohm it gets roughly 5 to 7 mA, so it lights. BRINGUP already has a 47 ohm fallback.

## What I could not verify
- The Starlink Mini's input capacitance, start-up current and real minimum operating voltage (M1, L3). The official sheet gives only 12 to 48 V and 60 W.
- Pimoroni NVMe Base Duo (ASM1182e) power draw. The Pi 5's own load-step response at the harness. The 20 mohm Pi-end contact.
- Pi 5 GPIO reset pull states for the pins used (RISKS R-030 says the RP1 reset state "varies"). The design is checked against a worst-case pull-up, so this is not needed for safety.
- Pi 5 J2 pad voltage and pull-up (not published; BRINGUP T18 measures them).
- Thermal behaviour of U1001, U1201 and D1201 in the closed box (paper calcs only; BRINGUP "Before sealing" item 3).
- The energy budget: `calcs/energy_v6.md` uses 0.06 W for "NVMe" with a 2-SSD Duo, an estimate I could not check. Charger-domain items are out of scope.

## Checks of the checkers
- Re-ran `state/calcs/gpio_map.py` on a scratch copy of its inputs (`.venv/bin/python`). The output is byte-identical to the stored `gpio_map.md` and reports PASS.
- Seed 1: GPIO17's header pin changed from 11 to 12 in the B10 note copy. Result: "ERROR J1001.1: header pin 12 is GP18 in rpi5.md, not GPIO17", FAIL. Caught.
- Seed 2: R429's GND pin removed in the netlist copy. Result: "ERROR P1_CHG_EN: no pull-down to GND", FAIL. Caught.
- Limit: gpio_map.py reads `state/intent_netlist.yaml`, not the KiCad netlist. I covered that gap by parsing `out/d107/netlist.xml` directly for J1001 and every pull-down. They agree.
- Hand recomputations agree with the stored calcs: Pi buck output range, EN start/stop, harness drop, IS-to-AIN2 scale, TPS2553 limit, I2C addresses.
- Scratch files were in `out/tmp/critic/` and have been deleted.

## Scores (out of 10)
- Electrical correctness: 8. Every load-domain circuit I traced matches its datasheet. No wrong pin, address or level.
- Protection and safety: 7. Defaults are safe with the Pi off, booting or halted. There is no OV cut on +5V_PI (accepted, D-084 e). The dish start has no fallback.
- Thermal: 6. Calcs on paper only. The D1201 verdict is "SHORT" and was left as it is. The closed-box soak is still owed.
- Manufacturability: 7. All parts are JLC-fitted. Not otherwise in scope here.
- Testability and bring-up: 7. T16, T18 and the DEN scope test are good. A dish cold start is missing from the software acceptance tests.
- Documentation and traceability: 5. The software specification omits the Starlink rules (H1, M2). ARCHITECTURE_V7 line 86 still names J1001 as 43045-2001 (D-107 made it 43045-2000 tin). `idle_budget.md` is marked STALE but still sits in calcs.
- Schedule realism: 3. The board is not ordered on 20 Dec, the Pi software does not exist, and deployment is 4 Jan with the holidays in between.
