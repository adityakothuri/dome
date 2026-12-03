# Dome A core board, netlist V6: what is left after the owner's cuts (D-029)

2 Dec 2026, overnight branch. PROPOSAL / UNVERIFIED: no part of the battery circuit is bench-tested, D-029 is relayed and still to be confirmed by Adi. Netlist: 699 parts / 346 nets (V5) -> 389 parts / 178 nets (V6) -> **398 parts / 183 nets, 374 fitted (V6b, after critic `state/CRITIC/2026-12-02_v6_netlist.md`)**. Built from `state/intent/B*.yaml`; B07 and B08 moved to `state/intent/removed/`.

## Blocks after the cuts

| Block | Parts (fitted) | What it does |
|---|---|---|
| B01 charger | 142 | BQ25756 solar MPPT charger onto the charger rail CHG_BUS; A1 NTC on TS, A2 NTC through a hardware window comparator (U102, on REGN); charge monitor INA228 U103 (V6b: VBUS behind R160 2.00 k, reversed-pack current limit); disable link JP102 (now pulled up from the bus) |
| B02 PV input | 11 | panel fuse, TVS, reverse FET |
| B03 A packs | 68 | per A pack: header -> fuse -> pack node with a crowbar TVS -> two discharge ideal diodes + one charge ideal diode (LM74700). Bank shunt + INA228. Load disconnect U601, now always on |
| B04 docks | 68 | per dock: header -> fuse -> pack node with a crowbar TVS -> the same isolation cell; the charge diode's EN is a Pi line (default off; V6b: 33.2 k series resistor R430 / R460 at the EN pin). Wing NTC inputs, ADS1115 |
| B10 Pi | 58 | TPS56837 5 V buck with a hardware low-voltage cut on EN (starts ~11.85 V, stops ~10.44 V; V6b: 1 uF EN filter C1018 against the dish start-up dip), ideal diode, 20-circuit Pi harness, I2C isolator, HAT ID EEPROM. V6b: **recovery timer** U1004 TPL5010 + U1005 TPS70933 (7 parts, ~72 mm2 ESTIMATE): power-cycles the Pi if it has not touched bus A for 1.77 to 3.95 h (`calcs/wake_timer.md`) |
| B12 Starlink | 24 | BTG7016A-1EPW smart high-side switch (latching trip 8.6 to 20 A, I2t curve), IN and DEN from the Pi, sense to the ADS1115; output TVS, link, header. V6b: header J1201 is a JST VH (no pack plug fits); force-on jumper JP1203 / R1228 removed |
| B14 AudioMoth | 14 | TPS2553 USB power switch (EN from the Pi), USB data pass-through |
| B15 SHT40 | 2 | inside humidity / temperature |
| B17 button | 11 | panel button + LED on Pi GPIOs (put to the owner) |

Removed: B07 always-on 3.3 V (26 parts) and B08 MCU / RTC / service USB / debug (74) entirely; B03 162 -> 68 (both LM74502 stages, the a3 sense / stage-off / test loads); B04 161 -> 66 (port switches, trip, sense, references, port dividers, the a3 gated recovery bypass; +2 fuses, +2 pull-downs); B12 39 -> 26 (LM74910 and breaker out, BTG7016A and its Figure 54 parts in); B10 57 -> 50 (heartbeat / shutdown / 3.3 V-present circuits out, EN divider and PG test pad in). No always-on rail is needed: nothing the owner asked for has to run on 3.3 V with the Pi off (charging, both A NTC gates and the Pi buck run from the charger's REGN or the bus).

## With the Pi off (halted, `POWER_OFF_ON_HALT=1`)
- Pi 5 V is ON whenever the bus is above the cut (the RTC wake alarm needs it, `raspberry_pi_5_power.md` 3); the Pi's own 3.3 V is OFF, so every board I2C part and pull-up on it is unpowered.
- Solar charges both A packs with no host: CE held low by R122; hold voltage 13.5 V (absorb needs the Pi); 2.2 A pin ceiling (NOT VERIFIED at 22.6 k); both A NTC gates work (REGN).
- Docks: charge diodes OFF (pull-downs), so docks are **not charged** and empty dock pins are dead. Dock packs still feed the loads through their discharge diodes.
- Starlink OFF, AudioMoth OFF (pull-downs). Discharge diodes and load path stay enabled (standing current below).
- V6b recovery timer: runs from VLOAD; if the Pi has not touched bus A for 1.77 h it may, and after 3.95 h it will, cut the Pi's 5 V for about 320 ms; the Pi then boots (`calcs/wake_timer.md`).

## What the Pi must do in firmware, and what happens if it does not
| Duty | If it doesn't |
|---|---|
| Set `POWER_OFF_ON_HALT=1`, set an RTC wake alarm before every halt | halted Pi draws ~1 to 1.4 W (WARM_STANDBY); no alarm = station dark until a visit (see "Put to the owner") |
| Charger: write ICHG / limits, EN_MPPT, keep watchdog serviced or disabled knowingly; drive CHG_VABS for absorb | charger runs on POR defaults and pins: hold 13.5 V, pin-limited current; packs never fully charged |
| Enable a dock's charge diode only with a wing present (wing NTC reads a plausible temperature) and inside 0 to 45 C | docks not charged (safe), or an empty dock live at the charger voltage (PRT-004) if enabled blindly |
| Starlink: IN high with DEN high; read IS on ADS1115 AIN2; reset a latched trip by IN low 40 to 100 ms | dish off (safe); DEN low under ~1 A puts the switch in idle with protections off (btg7016a-1epw.md p.25) |
| Read INA228 x2, ADS1115, SHT40; halt cleanly before the hardware cut (~10.4 V) | the hardware cut drops the Pi without a clean shutdown |
| V6b: touch bus A at least every 1.77 h while awake; set every RTC alarm within 104 min of the last bus-A read (`calcs/wake_timer.md` 2) | the recovery timer power-cycles the Pi (that is its job) |
| V6b: start the dish only on a bank resting at 11.0 V or more (`calcs/pi_uv_cut.md` 5) | a dish start on a lower bank can still trip the Pi's hardware cut |
| V6b: place the awake windows in daylight with the dock charge diodes on (`calcs/energy_v6.md` 3) | the docks are never recharged; the bank is the A pair alone |

## OPEN
J1001 43045-2001 LCSC number and the CAD envelope (+9 mm width); Pi GPIO default pulls after reset (pull-downs sized for pull-UP); Pi 3.3 V header load allowance (now ~25 mA incl. the button LED); BTG7016A against the dish start-up surge (bench); body-diode surge rating of the charge FETs (reversed pack, `calcs/reversed_pack_v6.md`); TPS56837 EN threshold extremes and Ip / Ih spread (`calcs/pi_uv_cut.md`); V6b bench items: a 320 ms 5 V cut restarts a halted Pi 5 (TPL5010 tRSTn has a typical value only), C1018 leakage against the 1 uA EN current, the VH header against real Mini-Fit plugs (test B7). CVSGND to the device GND pin was confirmed by the critic on the rendered p.77.

## Put to the owner (V6b, short; each with my recommendation)
1. **Confirm D-029 item by item in your own words** (critic H1: it is still "relayed"). Recommend: confirm; everything below rests on it.
2. **Pi 5 V ON by default**: only the hardware low-voltage cut (and the recovery timer, item 3) can turn it off, so the RTC alarm can wake the Pi. Reverses "Pi 5 V off by default" (MCU-008) for this rail. Recommend: accept.
3. **Recovery timer (agent's pick)**: TPL5010 + TPS70933, 7 parts, about 72 mm2 (ESTIMATE). Cuts the Pi's 5 V for about 320 ms if the Pi has not touched bus A for 1.77 to 3.95 h; so every halt must be at most about 104 min (a quiet day is a chain of short sleeps, about 1 Wh/day). It is the only way back from a hung or alarm-less Pi without a site visit; J2 (power-button pads) was not used because its electrical details are not published. Recommend: **yes**.
4. **Starlink header J1201 becomes a JST VH (agent's pick, D-027 line V6b)** so a wing-pack plug cannot mate with it (with the Mini-Fit, a wing pack there was unfused and chargeable from the bank). Cost: the switch's slow-overload ceiling 8.3 A is 104 % of the VH's derated 8.0 A (R18 fails), 16 AWG dish lead, tin contacts. Recommend: accept.
5. **Reversed pack** (`calcs/reversed_pack_v6.md` section 6 is the text to sign): the fuse or the pack's protection ends it; on the way, day or night, the pack's charge FET body diode, the charge monitor U103 (now with R160 on VBUS), the charger's SRP / SRN and the charger polymers are taken past their ratings for about a millisecond. Recommend: accept, and blow one sacrificial board on the bench before deployment.
6. **Starlink force-on jumper dropped** (it could not start the dish: CLS start needs a PWM burst). REL-009 is then not met for the dish; JP1001 still forces the Pi rail on. Recommend: accept.
7. **Docks charge only while the Pi is awake** (D-029 item 2) and the wing temperature limit is in Pi software only. Firmware must put its awake windows in daylight, or the bank is the A pair alone (`calcs/energy_v6.md` 3). Recommend: accept with that firmware rule.
8. **Small protective additions (agent's picks):** EN filter C1018 (a dish start on a bank above 11.0 V no longer drops the Pi), 33.2 k series resistors R430 / R460 on the Pi lines to the dock EN pins, R160 on U103 VBUS. Recommend: accept.
9. **BTG7016A stock is 70 at JLC** (under REL-011's 500; the fallback loses the I2t protection). Recommend: pre-buy or consign enough for 5 boards plus spares now.
10. **Cut what protects nothing:** load disconnect U601 + Q601 / Q602 (8 parts, always on), panel button + LED B17 (11 parts; it cannot wake a Pi 5), HAT ID EEPROM (6 parts; config.txt covers it). Recommend: cut all three; the freed harness circuit 15 becomes a dedicated timer pet line (stronger than the bus-A pet).
11. **Standing current about 0.9 mA** (mostly the 8 enabled discharge-diode controllers and the Pi EN divider). Recommend: accept for now.
