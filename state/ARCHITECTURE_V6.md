# Dome A core board, netlist V6: what is left after the owner's cuts (D-029)

2 Dec 2026, overnight branch. PROPOSAL / UNVERIFIED: no part of the battery circuit is bench-tested, D-029 is relayed and still to be confirmed by Adi. Netlist: 699 parts / 346 nets (V5) -> 389 parts / 178 nets (V6) -> 398 parts / 183 nets, 374 fitted (V6b, after critic `state/CRITIC/2026-12-02_v6_netlist.md`) -> 392 parts / 182 nets, 366 fitted (V6c, DECISIONS D-030: HAT EEPROM cut, panel button to the Pi's J2 pads, dedicated timer pet) -> **390 parts / 177 nets, 364 fitted (V6d, D-030 V6d line: recovery timer REMOVED (9 parts, 5 nets), J1001 circuit 13 empty; 7 test pads added on rails and EN lines that had none, rule R25)**. Built from `state/intent/B*.yaml`; B07 and B08 moved to `state/intent/removed/`.

## Blocks after the cuts

| Block | Parts (fitted) | What it does |
|---|---|---|
| B01 charger | 143 (V6d: + TP114 on CE) | BQ25756 solar MPPT charger onto the charger rail CHG_BUS; A1 NTC on TS, A2 NTC through a hardware window comparator (U102, on REGN); charge monitor INA228 U103 (V6b: VBUS behind R160 2.00 k, reversed-pack current limit); disable link JP102 (now pulled up from the bus) |
| B02 PV input | 11 | panel fuse, TVS, reverse FET |
| B03 A packs | 68 | per A pack: header -> fuse -> pack node with a crowbar TVS -> two discharge ideal diodes + one charge ideal diode (LM74700). Bank shunt + INA228. Load disconnect U601, now always on |
| B04 docks | 68 | per dock: header -> fuse -> pack node with a crowbar TVS -> the same isolation cell; the charge diode's EN is a Pi line (default off; V6b: 33.2 k series resistor R430 / R460 at the EN pin). Wing NTC inputs, ADS1115 |
| B10 Pi | 47 | TPS56837 5 V buck with a hardware low-voltage cut on EN (starts ~11.85 V, stops ~10.44 V; V6b: 1 uF EN filter C1018 against the dish start-up dip), ideal diode, 20-circuit Pi harness, I2C isolator. V6c: HAT ID EEPROM removed (6 parts). **V6d: recovery timer REMOVED** (U1004 TPL5010, U1005 TPS70933, R1024 to R1027, C1019 to C1021; critic v6b H2 / M1; `calcs/wake_timer.md` kept as history); test pads TP1005 (PI_5V_EN) and TP1006 (PI_ISO_EN) added |
| B12 Starlink | 27 (V6d: + TP1203 SL_IN, TP1204 SL_DENP, TP1205 SL_OUT) | BTG7016A-1EPW smart high-side switch (latching trip 8.6 to 20 A, I2t curve), IN and DEN from the Pi, sense to the ADS1115; output TVS, link, header. V6b: header J1201 is a JST VH (no pack plug fits); force-on jumper JP1203 / R1228 removed |
| B14 AudioMoth | 15 (V6d: + TP1403 AM_EN) | TPS2553 USB power switch (EN from the Pi), USB data pass-through |
| B15 SHT40 | 2 | inside humidity / temperature |
| B17 button | 9 (7) | V6c (D-030): panel power button as a bare contact on two harness circuits to the Pi's J2 pads (on from halted / off, short press = clean shutdown); LED ring from Pi GPIO13 via Q1701, R1701 / R1702 (values wait for the PV0 datasheet); ESD footprints D1701 / D1704 on the J2 lines NOT FITTED (OPEN) |

Removed: B07 always-on 3.3 V (26 parts) and B08 MCU / RTC / service USB / debug (74) entirely; B03 162 -> 68 (both LM74502 stages, the a3 sense / stage-off / test loads); B04 161 -> 66 (port switches, trip, sense, references, port dividers, the a3 gated recovery bypass; +2 fuses, +2 pull-downs); B12 39 -> 26 (LM74910 and breaker out, BTG7016A and its Figure 54 parts in); B10 57 -> 50 (heartbeat / shutdown / 3.3 V-present circuits out, EN divider and PG test pad in). No always-on rail is needed: nothing the owner asked for has to run on 3.3 V with the Pi off (charging, both A NTC gates and the Pi buck run from the charger's REGN or the bus).

## With the Pi off (halted, `POWER_OFF_ON_HALT=1`)
- Pi 5 V is ON whenever the bus is above the cut (the RTC wake alarm needs it, `raspberry_pi_5_power.md` 3); the Pi's own 3.3 V is OFF, so every board I2C part and pull-up on it is unpowered.
- Solar charges both A packs with no host: CE held low by R122; hold voltage 13.5 V (absorb needs the Pi); 2.2 A pin ceiling (NOT VERIFIED at 22.6 k); both A NTC gates work (REGN).
- Docks: charge diodes OFF (pull-downs), so docks are **not charged** and empty dock pins are dead. Dock packs still feed the loads through their discharge diodes.
- Starlink OFF, AudioMoth OFF (pull-downs). Discharge diodes and load path stay enabled (standing current below).
- V6d: **no recovery timer.** A Pi that halts without a valid RTC alarm (or hangs) stays off / hung until someone presses the panel button (halted) or cycles power: owner exception (D-030 V6d line).

## What the Pi must do in firmware, and what happens if it does not
| Duty | If it doesn't |
|---|---|
| Set `POWER_OFF_ON_HALT=1`, set an RTC wake alarm before every halt | halted Pi draws ~1 to 1.4 W (WARM_STANDBY); no alarm = station dark until the panel button is pressed (V6d: no recovery timer; owner exception, D-030) |
| Charger: write ICHG / limits, EN_MPPT, keep watchdog serviced or disabled knowingly; drive CHG_VABS for absorb | charger runs on POR defaults and pins: hold 13.5 V, pin-limited current; packs never fully charged |
| Enable a dock's charge diode only with a wing present (wing NTC reads a plausible temperature) and inside 0 to 45 C | docks not charged (safe), or an empty dock live at the charger voltage (PRT-004) if enabled blindly |
| Starlink: IN high with DEN high; read IS on ADS1115 AIN2; reset a latched trip by IN low 40 to 100 ms | dish off (safe); DEN low under ~1 A puts the switch in idle with protections off (btg7016a-1epw.md p.25) |
| Read INA228 x2, ADS1115, SHT40; halt cleanly before the hardware cut (~10.4 V) | the hardware cut drops the Pi without a clean shutdown |
| V6c: keep the Pi's own power-button handling (a J2 press = shutdown request; the panel button is wired to J2, not to a GPIO); keep `WAIT_FOR_POWER_BUTTON=0` (`raspberry_pi_5_power.md` 4) | a press does nothing while running / the Pi waits for a press after every power loss |
| V6b: start the dish only on a bank resting at 11.0 V or more (`calcs/pi_uv_cut.md` 5) | a dish start on a lower bank can still trip the Pi's hardware cut |
| V6b: place the awake windows in daylight with the dock charge diodes on (`calcs/energy_v6.md` 3) | the docks are never recharged; the bank is the A pair alone |

## Pi harness J1001 (V6c, D-030)

Molex 43045-2001 (Micro-Fit 3.0 dual row right angle, 20 circuits, 15 u" gold; UF3-RA p.1 chart), LCSC number not on file (TBD, OPEN). Bottom row (board side) 1 to 10, top row 11 to 20, circuit k + 10 above k (confirm on the footprint). Pi GPIO / header pin from `rpi5.md` section 1.

| Circuit | Net | Pi end | Circuit | Net | Pi end |
|---|---|---|---|---|---|
| 1 | P1_CHG_EN | GPIO17, pin 11 | 11 | PI_3V3 | 3V3, header 3.3 V |
| 2 | PI_SDA | GPIO2, pin 3 | 12 | CHG_VABS | GPIO24, pin 18 |
| 3 | PI_SCL | GPIO3, pin 5 | 13 | **empty** (V6d; V6c: PI_TMR_PET, removed with the timer) | - |
| 4 | GND | GND | 14 | **PWRBTN_A** (V6c, was ID_SC) | **J2 pad (soldered)** |
| 5 | GND | GND | 15 | **PWRBTN_B** (V6c, was BTN_N) | **J2 other pad (soldered)** |
| 6 | P2_CHG_EN | GPIO27, pin 13 | 16 | BTN_LED | GPIO13, pin 33 (PWM1) |
| 7 | SL_SW_EN | GPIO12, pin 32 | 17 | SL_DEN | GPIO22, pin 15 |
| 8 | AM_EN | GPIO23, pin 16 | 18 | GND | GND |
| 9 | empty (under +5 V) | - | 19 | +5V_PI | 5 V |
| 10 | empty (under +5 V) | - | 20 | +5V_PI | 5 V |

- **Count (V6d):** 17 used (9 Pi GPIO lines + PI_3V3 + 2 J2 lines + 3 GND + 2 +5 V) + 2 empty under +5 V + circuit 13 empty = **20**. The 43045 family comes in even counts 2 to 24 (UF3-RA p.1 chart); 20 is the smallest that keeps the D-016 F1 rule (nothing above or below +5 V). Circuit 13 is free: it could carry a third +5 V (see `calcs/protection_coordination.md` C7: the Pi buck limit puts up to 4.9 A on each of the two +5 V circuits) only if the nothing-above/below rule is ruled on.
- **Panel button wiring:** button contact 1 -> J1701.3 -> PWRBTN_A -> J1001.14 -> harness -> J2 pad; contact 2 -> J1701.4 -> PWRBTN_B -> J1001.15 -> harness -> other J2 pad. Nothing fitted on either line on the board (rules.yaml R24); neither line touches board GND. The button must be a momentary NO contact ("a Normally Open (NO) momentary switch bridging the two pads", `refs/web/rpi/docs_raspberry-pi_power-button.txt` line 30). Press with the Pi halted / off but powered: it starts (line 17; [FLOW] line 78). Short press while running: clean shutdown (Pi OS Lite, line 13). Press and hold: hard shutdown (line 23). J2 polarity does not matter for a bare contact.
- **Pi end of the button lead (harness / J2 job, not this board):** two wires from J1001 circuits 14 / 15 leave the Micro-Fit plug as a separate tail and are **soldered to the J2 pads** (the documentation's own method: a switch "bridging the two pads"). A plugged end is OPEN: J2's pad pitch / type is not given in any Raspberry Pi document on file (the docs page shows only a photo, `j2.jpg`, not saved; `rpi5.md` section 10, `raspberry_pi_5_power.md` section 9), so no mating part can be named. **J2 pitch / type: OPEN** (measure on a Pi 5).
- **Lead wire gauge:** signal level. Recommend **26 AWG** with Molex 43030-0005 (gold, 26 to 30 AWG, chain) or 43030-0011 (loose) at the plug: thin enough to solder to small pads of unknown size. Alternative 24 AWG with 43030-0002 (gold, 20 to 24 AWG), the terminal of the other circuits (CON-010). Gauge ranges from the Molex 43030 drawing (UF3-TERM p.1, `refs/datasheets/txt/molex_sd-43030_microfit_terminal.txt`; `connectors.md` slot 4 terminal row).
- **J2 electrical details NOT published** (which pad is ground, pad voltage, pull-up, press time): **bench check B-J2**: measure both pads to Pi GND (open-circuit volts, short-circuit current) on a Pi 5; press through the full harness from halted (wakes), running (shuts down), hold (hard off); look for false presses with BTN_LED PWM running on the neighbouring circuit 16.

## OPEN
J1001 43045-2001 LCSC number and the CAD envelope (+9 mm width); Pi GPIO default pulls after reset (pull-downs sized for pull-UP); Pi 3.3 V header load allowance (now ~25 mA incl. the button LED); V6c (D-030): J2 pad levels and pitch (bench B-J2 above), ESD on the J2 lines (D1701 / D1704 footprints not fitted until B-J2 shows both pads at or under 5 V to GND with a stiff pull-up: PESD5V0S1BL VRWM 5 V, 100 nA, 45 pF, `pesd5v0s1bl.md` Table 6 p.4), the PV0 button datasheet (LED voltage / current for R1701 / R1702, momentary NO variant, contact rating at signal level), Pi end of the button lead plugged or soldered (soldered unless J2's pitch is measured); BTG7016A against the dish start-up surge (bench); body-diode surge rating of the charge FETs (reversed pack, `calcs/reversed_pack_v6.md`); TPS56837 EN threshold extremes and Ip / Ih spread (`calcs/pi_uv_cut.md`); V6b bench items: C1018 leakage against the 1 uA EN current, the VH header against real Mini-Fit plugs (test B7) (V6d: the 320 ms timer-cut bench item is gone with the timer). CVSGND to the device GND pin was confirmed by the critic on the rendered p.77.

## Put to the owner (V6b, short; each with my recommendation)
1. **Confirm D-029 item by item in your own words** (critic H1: it is still "relayed"). Recommend: confirm; everything below rests on it.
2. **Pi 5 V ON by default**: only the hardware low-voltage cut can turn it off (V6d: the recovery timer of item 3 is removed), so the RTC alarm can wake the Pi. Reverses "Pi 5 V off by default" (MCU-008) for this rail. Recommend: accept.
3. **Recovery timer: REMOVED in V6d (agent's call for simplicity; critic v6b H2: one part could keep the Pi off for good, M1: restart unproven).** Owner exception to sign: **a Pi that halts without a valid RTC alarm, or hangs, stays off until someone presses the panel button (or power is cycled): no automatic recovery** (D-030 V6d line). Firmware must set an RTC alarm before every halt and keep its own watchdog on.
4. **Starlink header J1201 becomes a JST VH (agent's pick, D-027 line V6b)** so a wing-pack plug cannot mate with it (with the Mini-Fit, a wing pack there was unfused and chargeable from the bank). Cost (corrected V6d, critic v6b M4): **the switch can hold 8.3 A indefinitely** (I2t curve 1 does not trip below it), which is 104 % of the VH's derated 8.0 A for as long as the overload lasts (R18 fails; `calcs/protection_coordination.md` C5-cont), with the switch junction near 149 C in 70 C air (`calcs/thermal.md`); 16 AWG dish lead, tin contacts. Recommend: accept, or I2t curve 2 / a Pi software trip on IS.
5. **Reversed pack** (`calcs/reversed_pack_v6.md` section 6 is the text to sign): the fuse or the pack's protection ends it; on the way, day or night, the pack's charge FET body diode, the charge monitor U103 (now with R160 on VBUS), the charger's SRP / SRN and the charger polymers are taken past their ratings for about a millisecond. Recommend: accept, and blow one sacrificial board on the bench before deployment.
6. **Starlink force-on jumper dropped** (it could not start the dish: CLS start needs a PWM burst). REL-009 is then not met for the dish; JP1001 still forces the Pi rail on. Recommend: accept.
7. **Docks charge only while the Pi is awake** (D-029 item 2) and the wing temperature limit is in Pi software only. Firmware must put its awake windows in daylight, or the bank is the A pair alone (`calcs/energy_v6.md` 3). Recommend: accept with that firmware rule.
8. **Small protective additions (agent's picks):** EN filter C1018 (a dish start on a bank above 11.0 V no longer drops the Pi), 33.2 k series resistors R430 / R460 on the Pi lines to the dock EN pins, R160 on U103 VBUS. Recommend: accept.
9. **BTG7016A stock is 70 at JLC** (under REL-011's 500; the fallback loses the I2t protection). Recommend: pre-buy or consign enough for 5 boards plus spares now.
10. **Cut what protects nothing:** load disconnect U601 + Q601 / Q602 (8 parts, always on): still put to the owner. V6c (D-030, relayed): HAT ID EEPROM cut (done); the panel button is KEPT (owner) and made to work: item 12.
11. **Standing current about 0.9 mA** (mostly the 8 enabled discharge-diode controllers and the Pi EN divider). Recommend: accept for now.
12. **V6c panel button to the Pi's J2 (agent's pick per D-030, needs Adi):** a bare NO contact on J1001 circuits 14 / 15, harness tail soldered to J2; on from halted / off, short press = clean shutdown; LED ring from GPIO13 kept; GPIO26 sense dropped (the Pi's own button handling sees the press; a sense would load J2). ESD on the J2 lines OPEN (footprints not fitted). Recommend: accept, and run bench B-J2 before fitting the ESD parts; buy the PV0 in its momentary variant.
13. **V6d test pads (agent's pick, critic v6b M9):** TP1005 PI_5V_EN, TP1006 PI_ISO_EN, TP114 CHG_CE_PIN, TP1403 AM_EN, TP1203 SL_IN, TP1204 SL_DENP, TP1205 SL_OUT (bare probe pads, as every TP on the board); rule R25 now holds a pad on every rail and every IC enable line. Recommend: accept.
14. **V6d calcs (re-run on this netlist; `overnight/checks/V6D_SUMMARY.txt`):** the bus has no limiter (four fuses at 110 % = 44 A into 15 A copper); J301 / J321 (9.5 A) are below their 10 A fuses' holding current; the Pi buck limit (up to 9.8 A) is above J1001's two +5 V circuits and the 5 A rail copper; the dish overload corner against the A fuse is open. Each needs a ruling or a part change (`calcs/protection_coordination.md` section 4).
