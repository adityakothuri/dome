# Dome A core board, netlist V7

3 Dec 2026, branch `overnight/2026-12-01`. PROPOSAL / UNVERIFIED (no bench test of the battery circuit; D-029, D-032 to D-035 are not signed by Adi).
V7 = V6g + critic `state/CRITIC/2026-12-03_schematic_readiness.md` C1, M1, M2, M4, M5, M7. **363 parts, 339 fitted, 162 nets** (V6g: 390 / 364 / 177). V7 calcs (3 Dec): **364 / 340 / 163** (R161 and CHG_ACOV_MID, D-036).
**D-045 (3 Dec 2026, owner: panels in SERIES, long 10 AWG run): 370 parts, 346 fitted, 167 nets**: the series-string PV parts are back (D201 5.0SMDJ54CA 54 V, ACUV / ACOV divider R108 63.4 k, R109 24.3 k + R161 300 R; D-043 withdrawn); cable and hot-plug in `calcs/pv_cable.md`; an external DC surge arrester at the cable entry is required. **D-044 (3 Dec 2026): 369 parts, 345 fitted, 166 nets**: a 5 mohm shunt in each pack charge path (R317, R337, R423, R453) and a PAC1954 charge-current monitor U502 (+C507) at 0x10. `ARCHITECTURE_V6.md` stays as the record of V6; where they differ, this file is current. The J1001 table is below (V7 calcs, D-038); the V6 table is history.

## Blocks

| Block | Parts (fitted) | What it does | V7 change |
|---|---|---|---|
| B01 charger | 130 (114); D-045 restores R161 | BQ25756 solar MPPT onto CHG_BUS; 13.5 V hold / 14.2 V absorb (Pi line); 2.2 A no-firmware ceiling (R114 22.6 k); A1 NTC on TS, A2 NTC through comparator U102 | U103 charge monitor, R123 to R126, Q106 / R115 / R116 removed; INT / STAT / PG open; 0.1 % resistors have MPN + LCSC; V7 calcs: R109 24.6 k = 24.3 k + new R161 300 R (D-036, stock) |
| B02 PV input | 11 (11) | panel header, fuse F201, TVS, reverse FET | F201 chosen (0451010.MRL); R201 CRCW-HP 200 V |
| B03 A packs + bank | 64 (62) | per A pack: fuse, crowbar, Dd pair + Dc (LM74700, Dc on with the charger rail); bank shunt R501 + INA228 U501; **D-044: A charge-path shunts R317 / R337, monitor U502 PAC1954 + C507** | load disconnect U601 / Q601 / Q602 and 5 parts + TP601 removed; VLOAD = VBAT_SYS |
| B04 docks | 74 (72) | per dock: fuse, crowbar, Dd pair; **charge path = LM74800 + back-to-back pair, EN from the Pi, off by default**; wing NTC inputs + ADS1115; **D-044: dock charge-path shunts R423 / R453** | C1 fix (D-032): +Q408 / Q438, +C416 / C446, EN pull-down 2.7 k |
| B10 Pi | 40 (40) | TPS56837 5 V buck with hardware low-voltage cut, ideal diode, 20-circuit harness J1001 | PCA9306 and its 4 parts, TP1006, R1011 / R1012 removed; R1020 909 R and J1001 six GND (V7 calcs, D-038: Pi pins 4.880 V worst at 5 A, 5.232 V max; was 100 R, D-034) |
| B12 Starlink | 27 (25) | BTG7016A switch, sense to ADS1115, TVS, JST VH header | VLOAD -> VBAT_SYS (net name only) |
| B14 AudioMoth | 14 (14) | TPS2553 USB power switch, USB pass-through | R1403 removed, FAULT open |
| B17 button | 9 (7) | panel button to the Pi's J2 pads, LED ring | none |
| B15 SHT40 | removed | | moved to `state/intent/removed/` |

## Power path (V7)

PV (series string, 36 V Vmp, 52 V cold Voc, 6 A Isc, ASSUMED; D-045) -> F201 -> 54 V TVS / reverse FET -> BQ25756 -> JP101 -> **CHG_BUS** -> shunt R317 / R337 -> Dc (LM74700, always on with the rail) -> PK_A1, PK_A2; -> shunt R423 / R453 -> **LM74800 pairs (Pi on / off)** -> P1_PK, P2_PK. The four shunts read charge current only (the paths are one way); U502 reads them (D-044).
Every pack node -> its Dd pair -> **BAT_BANK** -> R501 (INA228) -> **VBAT_SYS** -> Pi buck, Starlink switch, Dd EN feeds, CE divider. No load disconnect: plug-in inrush is shown harmless (`calcs/load_inrush_v7.md`).

## Dock charge path (D-032)

| | State |
|---|---|
| Pi off, halted, booting | EN under 0.3 V (2.7 k pull-down, Pi pad bound 0.25 V): both FETs off, **blocked both ways**; an empty dock header is dead (PRT-004) |
| Pi on, line high | LM74800: ideal diode CHG_BUS -> dock (no reverse current) + switch on |
| Temperature | the Pi switches the path on only with the wing NTC (ADS1115) in the charge window; now effective because off really blocks (`calcs/pack_isolation_v7.md` 5) |
| Checks | R23 (pack isolation, twelve pins of each LM74800), new R27 (walked with every gate off), seeds V7a to V7f |

## Bus A (M2, M5)

Pi GPIO2 / GPIO3 on J1001 circuits 2 / 3, Pi's own 1.8 k pull-ups, devices PAC1954 0x10 (D-044), INA228 0x40, ADS1115 0x48, BQ25756 0x6B (`calcs/i2c_map.md`). GPIO map: `calcs/gpio_map.md` (script-checked).

## What the Pi software must do (changes from V6 only)

- Read the total charge current from the BQ25756 IBAT ADC and each pack's charge-path current from U502 (PAC1954, 0x10; D-044).
- Read charger status from its registers (STAT / INT / PG pins are not wired).
- **Charge-current loop (D-044, replaces the D-039 3.00 A total):** every 100 ms REFRESH_V to U502, wait 1 ms, read VSENSE1..4_AVG (5 mohm shunts). Thresholds on the reading: A1 / A2 3.00 A, docks 2.85 A (worst true 89.7 % / 89.1 % of 3.45 / 3.3 A over a 2.44 % + 20 mA budget). All readings 0.15 A under: ICHG_REG +0.05 A, up to 7.50 A (top 7.80 A). A reading over by up to 0.10 A: -0.10 A. Over by more, a read failure, or start: ICHG_REG = 2.80 A (safe total: one pack may take all of it). ICHG_REG is always written before EN_ICHG_PIN = 0. Before a commanded load-off: lower ICHG_REG by the measured load first, wait 2 periods, then switch. Before a halt: 2.80 A, then WATCHDOG = 00. Details: `calcs/charge_sense.md` section 5.
- **Pi watchdog (D-040):** `kernel_watchdog_timeout` non-zero and `BOOT_WATCHDOG_TIMEOUT` set; the charge loop kicks it (16 s hardware maximum). A hung Pi then resets and the 2.7 k pull-downs drop both dock charge lines. The charge service drives P1_CHG_EN / P2_CHG_EN low first on start.
- **Charger watchdog (D-040, figure changed by D-044):** kick it after each good loop cycle; set WATCHDOG = 00 only with ICHG_REG <= 2.80 A. A hung loop then lets it expire (40 s) and the ICHG pin's 2.2 A rules.
- **EN_TS never cleared; TS thresholds and EN_JEITA left at POR (D-040).** Clearing EN_TS disables the A1 NTC and U102's A2 gate and survives the charger watchdog until dawn. An open A1 NTC stops charging: field visit.
- Drive P1_CHG_EN / P2_CHG_EN high only inside the wing NTC window; low otherwise (that is now a real cut).

## Pi harness J1001 (V7 calcs, 3 Dec 2026, D-038)

Molex 43045-2001, 20 circuits; bottom row 1 to 10, top row 11 to 20, circuit k + 10 above k (confirm on the footprint). 22 AWG, one wire per terminal, no splice.

| Circuit | Net | Pi end | Circuit | Net | Pi end |
|---|---|---|---|---|---|
| 1 | P1_CHG_EN | GPIO17, pin 11 | 11 | PI_3V3 | 3V3 |
| 2 | I2C_A_SDA | GPIO2, pin 3 | 12 | CHG_VABS | GPIO24, pin 18 |
| 3 | I2C_A_SCL | GPIO3, pin 5 | 13 | AM_EN | GPIO23, pin 16 |
| 4 | GND | GND | 14 | PWRBTN_A | J2 pad (soldered) |
| 5 | GND | GND | 15 | PWRBTN_B | J2 other pad (soldered) |
| 6 | P2_CHG_EN | GPIO27, pin 13 | 16 | BTN_LED | GPIO13, pin 33 |
| 7 | SL_SW_EN | GPIO12, pin 32 | 17 | SL_DEN | GPIO22, pin 15 |
| 8 | GND | GND | 18 | GND | GND |
| **9** | **GND (V7 calcs; was empty)** | GND | **19** | **GND (V7 calcs; was +5V_PI)** | GND |
| **10** | **+5V_PI (V7 calcs; was empty)** | 5 V, pin 2 or 4 | 20 | +5V_PI | 5 V, pin 2 or 4 |

- Six GND circuits (Pi GND pins 6, 9, 14, 20, 25, 30, 34, 39 offer eight), two +5 V (the Pi has two). +5 V sits in one column (10 / 20); its only row neighbours are GND (9, 19): D-016 F1 kept. Per circuit at the 9.8 A buck limit: +5 V 4.9 A (owner exception, R18), GND 1.63 A.
- Pi pins: 4.880 V worst at 5 A, 5.232 V at no load (`calcs/pi_rail.md` 3a). PWR-007 conflict: D-038.

## Calcs on V7 (3 Dec 2026, "calcs V7" commits)

`calcs/trace_widths.py`, `thermal.py`, `protection_coordination.py`, `charger_bq25756.py` and `pi_rail.py` (section 3a) are re-run on V7. Bus widths for the floorplanner: `calcs/bus_widths_v7.md`. Net currents unchanged (bank 12.6 A). Not re-run yet: `energy_v6.py`, `idle_budget.py`. The floorplan (`layout_FINAL.json`) still has the V6 boxes: `state/placement/BLOCK_SIZES_V7.md` gives the new part sums (B01 +1 part, R161).
