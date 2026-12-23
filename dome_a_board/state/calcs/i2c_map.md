# I2C map (netlist V7 + D-044, 3 Dec 2026; SNS-004)

Regenerated for V7 (critic 2026-12-03_schematic_readiness M2): the V5 map (RP2350 master, RV-3028, CAT24C32, bus C) is history in git.
Addresses are from the datasheet notes named in the last column; none is from memory. `intent_rules.py` R3 resolves every strap from the netlist and fails a collision; this page is what capture reads.

## Bus A: the only bus. Master: the Pi 5 (I2C1 on GPIO2 / GPIO3)

- Wiring (V7, critic M5 / D-033): straight from the Pi's GPIO2 (SDA, header pin 3) and GPIO3 (SCL, header pin 5) over the harness J1001 circuits 2 and 3 (`gpio_map.md`). The PCA9306 isolator U1003 and its parts are removed.
- Pull-ups: the Pi's own **fixed 1.8 k** to its 3.3 V on GPIO2 / GPIO3 (`datasheets/rpi5.md` line 107, [DOC-GPIO]; the HAT+ spec says "~2K", `hat_plus.md` section 2). None on this board: one pull-up set per bus (ground truth 6 item 4). R1011 / R1012 are removed.
- Bus voltage: 3.3 V, the Pi's rail. Every device on the bus is supplied from PI_3V3 or has open-drain I2C pins rated to 6 V, so no pin sees more than its supply + 0.3 V (table).
- Sink current: 3.3 V / 1.8 k = 1.83 mA per line [calc], under the 3 mA of standard mode and under each device's VOL row (INA228 VOL 0.4 V at 3 mA, `ina228.md` p.6).

| Device | Block | Address | How set | Supply / pin limit | Source |
|---|---|---|---|---|---|
| INA237 (D-060; was INA228) U501 (bank shunt R501: load current, bank voltage) | B3 / B5 | **0x40** | A1 (pin 1) = GND, A0 (pin 2) = GND | VS = PI_3V3; SDA / SCL abs max 6 V | `datasheets/ina228.md` pin table (p.3), Table 7-2 (p.19) |
| ADS1115 U465 (wing NTCs AIN0 / AIN1, Starlink IS AIN2, rail AIN3) | B4 | **0x48** | ADDR (pin 1) = GND | VDD = PI_3V3; digital pins VDD + 0.3 V | `datasheets/ads1115.md` section 7 (Table 7-2, p.20) |
| PAC1954 U502 (charge current of the four pack charge paths, D-044) | B3 / B5 | **0x10** | ADDRSEL (pin 6) = GND (0 ohm row) | VDD = PI_3V3; SMBus pins abs max 6 V, fixed levels VIH 1.35 V / VIL 0.8 V; leakage +/-0.5 uA powered or unpowered | `datasheets/pac1954.md` section 7 (Table 6-1, p.34; pins Table 3-1, p.17; p.5, p.7) |
| BQ25756 U101 (charger) | B1 | **0x6B** | fixed, no option | open-drain SDA / SCL, abs max 6 V; powered from PV (REGN), not from PI_3V3. **D-051: behind the TCA9517A U106 (A side, CHG_SDA / CHG_SCL, 10 k to REGN); answers only while REGN is up** | `datasheets/bq25756.md` section 7, pin table rows 1, 2 (p.3), abs max (p.6) |

**Collisions: none** (0x10, 0x40, 0x48, 0x6B). D-044: the PAC1954's address range is 0x10 to 0x1F (p.34), clear of the others; it answers the general call only for REFRESH_G (p.23), which the firmware does not use. Removed in V7: INA228 U103 at 0x41 (charge monitor; the BQ25756 IBAT ADC replaces it, `bq25756.md` line 201), SHT40 at 0x44 (B15 moved to `state/intent/removed/`).

Powered states (why the isolator is not needed, critic M5 "lost: nothing electrical found"):
- Pi off or halted: PI_3V3 is off, so the pull-ups and U501 / U465 are unpowered and the bus sits at 0 V. The BQ25756 may be powered from PV; its SDA / SCL are open drain and only sink (p.3), so it drives nothing into the unpowered Pi.
- Pi on, no sun: the BQ25756 is unpowered with 3.3 V on its open-drain SDA / SCL through the Pi's pull-ups. That state is the same as in V6 (the isolator was on whenever PI_3V3 was up). Its pin behaviour unpowered is NOT ON FILE (critic: "could not verify"); bench item.

## No other bus

- The HAT ID bus (ID_SD / ID_SC, GPIO0 / GPIO1) is not used since V6c (no ID EEPROM; `gpio_map.md` rule 2).
- Nothing on bus A leaves the board except the harness to the Pi.

## Firmware notes (Pi side)

- Address scan expected: 0x10, 0x40, 0x48, 0x6B (D-044 added 0x10). The PAC1954 is ready 50 ms after the Pi's 3.3 V comes up (p.7); its results update only on a REFRESH / REFRESH_V and are stable 1 ms later (p.23). The ADS1115 answers the general-call reset (`ads1115.md` section 7) and does not stretch the clock.
- The charger's own status (charge state, faults, power good) is read from its registers; its INT / STAT1 / STAT2 / PG pins are not connected (V7).


## D-051 / D-060 (4 Dec 2026)
- The charger is on its own segment behind U106 TCA9517A (B side on bus A, A side to the charger, VCCA = REGN, VCCB = PI_3V3): high-impedance on both sides when either supply is off (tca9517a.txt p.1, p.16). Same address space: 0x10, 0x40, 0x48, 0x6B, no collision. The buffer's B side puts a 0.45 to 0.6 V low on bus A when the charger answers (p.7): under the Pi's VIL 0.8 V; every bus-A device must pull below VILC 0.45 V (p.14): the Pi (VOL 0.4 V max, drive strength set to maximum by firmware) and the INA237 / PAC1954 / ADS1115.
- Night with the Pi on: the charger is absent from the scan (REGN off); the rest of bus A is untouched.
- U501 is INA237 (pin-for-pin, same A1 / A0 table: 0x40).
