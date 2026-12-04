# Dome A core board, netlist V7

**D-046 to D-060 (4 Dec 2026, fixes after the five overnight audits; agent's picks, not answered by Adi): 404 parts, 187 nets.** One OV barrier between the charger and CHG_BUS (U105, D-046); ICHG pin ceiling switched by the dock lines (D-047); A1 / A2 charge paths are LM74800 pairs gated by their own NTC window comparators, TS pin on a fixed divider (D-050); charger behind a TCA9517A on bus A (D-051); second PV TVS (D-055); INA237 (D-060). Power path now: charger -> JP101 -> CHG_LINK -> U105 / Q108 / Q109 -> CHG_BUS -> shunts -> four LM74800 pairs -> pack nodes.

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

## What the Pi software must do (D-046 to D-060 supersede the older lines; details in the calcs named)

### Charger init, on every charger POR (critic overnight_1 H2; bq25756.txt register pages)
The charger is unpowered every night and comes up at dawn with a POR: "all the registers are reset to default value" (p.20). It is reachable
only while REGN is up (U106 buffer, D-051). Detect a POR by polling EN_MPPT (REG0x1A bit 0, POR 0, written 1 here; not reset by the watchdog,
p.45) every loop; on 0 (or on the first ACK after a NACK) run, in this order, and read every register back:
1. REG0x02 ICHG_REG = 2.80 A (safe total) first.
2. REG0x18: EN_ICHG_PIN = 1 (POR value; NEVER write 0: the pin is the hardware ceiling of D-047), EN_ILIM_HIZ_PIN = 1 (POR).
3. REG0x14: EN_TERM = 0 (absorb is ended by CHG_VABS, below), VBAT_LOWV = 01b = 55 % (TI's LiFePO4 row, Table 6-5 p.25), EN_PRECHG = 1.
4. REG0x10 IPRECHG = 0.50 A (the pin caps it at 0.42 to 1.54 A anyway, D-047); REG0x12 ITERM left at POR (unused with EN_TERM = 0).
5. REG0x17: VRECHG = 00b (93 %, Table 6-5); EN_CHG = 1, EN_HIZ = 0, DIS_CE_PIN = 0, EN_CHG_BIT_RESET_BEHAVIOR = 1 (all POR). Never set EN_HIZ or clear EN_CHG: REGN would drop and the buffer would cut the link (the 40 s watchdog restores both).
6. REG0x15: WATCHDOG = 01b (40 s, POR), EN_CHG_TMR = 1 and CHG_TMR = 12 h (POR, a daily backstop), TOPOFF_TMR = 0.
7. REG0x19: EN_PFM = 0 (fixed frequency; TI recommends it with termination under 2 A, p.22, p.45).
8. REG0x08 VAC_DPM = 8.84 V (D-064, solar audit H1; was 24.0 V): at or under the hardware floor minimum 8.86 V (ACUV pin at VACUV_DPM, `calcs/charger_bq25756.md` 4d), so the full sweep's lower window (Table 6-12) reaches one shaded panel at the end of 80 m of cable (about 10 V at the box). The 'bad VAC_MPP' worry does not apply: the sweep picks the voltage of maximum current.
9. REG0x1A: EN_MPPT = 1 (POR 0: without it the input is held only at the 15 V ACUV floor), FULL_SWEEP_TMR = 01b (10 min), P_AND_O_TMR = 01b (POR).
10. Left at POR on purpose: VFB_REG (REG0x00, hold / absorb are set by the FB divider and CHG_VABS), the TS / JEITA registers REG0x1B / 0x1C (the TS pin is on a fixed mid-band divider since D-050, so no JEITA band is ever entered), EN_REV = 0.
11. Then start the loop; kick WD_RST after each good cycle.

### Charge-current loop (D-044, changed by D-047)
- Every 100 ms: REFRESH_V to U502, read VSENSE1..4. Thresholds A 3.00 A, docks 2.85 A. Up 0.05 A when all have 0.15 A to spare (ICHG_REG max 7.50 A; D-065: the pin caps the total at 7.02 to 7.66 A with any dock line high, 5.65 to 6.18 A with the A pair alone and ICHG_A_EN high, 2.10 to 2.32 A otherwise).
- **ICHG_A_EN (GPIO22, D-065):** high while the loop runs and both A paths read open (each A shunt reading at least 0.05 A, or the A pack voltages show a charging pack) after the first minute; low on start-up until ICHG_REG has been written and read back, before a halt, and when an A path reads under 0.30 A with the other A path at its threshold (a full A pack must not leave the other carrying the pair ceiling). The hardware chain also needs A1_CHG_EN and A2_CHG_EN (D-050 temperature gates).
- **Load through a pack node (audit M2):** the per-path limit applies to the path reading alone. A load drawn out of a pack node makes that pack's real charge current LOWER than its path reading (pack current = path - discharge out of that node), so the rule is conservative, never unsafe; discharge per node is not measured, so it cannot be relaxed safely. The cost: when one path is at its limit because a load is drawn through its node, ICHG_REG stops rising and the other paths are held too. Limit cycling is avoided by the 0.05 A step, the 0.10 A margin and the 100 ms period (several times the charger's response, which is NOT ON FILE: bench). `calcs/charge_sense.md` 8.
- **Over a threshold (critic overnight_2 M3):** proportional cut, ICHG_REG -= (excess + 0.10 A), not straight to 2.80 A; 2.80 A only at start, on a read failure, or when a path stays over for 1 s.
- **Do not move ICHG_REG while MPPT_STAT shows a sweep running** (critic overnight_1 M2). **Suspend every near-zero / threshold rule (dock-line drop under 0.30 A or near zero, ICHG_A_EN drop, charger fault check) while MPPT_STAT = 10b and for 2 s after it ends** (solar audit M2: the charger enters HIZ before each full sweep, bq25756.txt p.29 to p.30, so every path reads zero for the sweep).
- **Charger fault check (D-046):** if any path is over its threshold for 2 s with ICHG_REG at 2.80 A, or CHG_BUS (U502 VBUS) is dead in daylight while the charger reports VBAT high: charger fault. Switch both dock lines on (inside their window) to spread the current, alarm **'PV input fault: switch the PV isolator OFF, then unplug the PV (see FIELD_SERVICE)'** (D-066: never unplug live; `state/PV_ISOLATOR.md`).
- **PV input heater check (D-063, RISKS R-021):** in daylight with the charger reporting VAC under ACUV (or its input current IBUS near zero) while the string should be producing (dawn + 2 h to dusk - 2 h, other stations or the dock voltages rising yesterday), raise 'PV input fault: switch the PV isolator OFF'. A part failed resistive on the PV side holds VAC down and heats; nothing on the board can switch the string off.
- **Start order (fixes overnight_1 H3 second part):** write ICHG_REG = 2.80 A and read it back, THEN drive the dock lines low. Before any commanded dock-off: ICHG_REG -= that dock's reading + 0.10 A, wait 0.2 s, then the line low (the pin ceiling falls with it anyway, D-047).
- **Dock lines:** high only inside the wing NTC window AND while that dock's path reads 0.30 A or more after the first minute (a full dock does not keep its line, and so the pin ceiling, high). Drop the line on any change of that dock's NTC reading of more than 5 C between polls or a near-zero path reading with the line high (critic overnight_2 M2: reversed dock with EN high), and re-check before re-enabling.
- **Absorb exit (critic overnight_1 M4):** CHG_VABS high (14.2 V) from dawn until every active path reads under C/20 (A 0.22 A, docks 0.33 A) for 10 min, or 2 h, whichever first; then low (13.5 V hold). Re-enter next dawn. Expect a BAT_OVP flag at the absorb-to-hold step (+5.4 %, critic overnight_1 L1): clear it, do not treat it as a fault.
- Before a halt: ICHG_REG = 2.80 A, dock lines low, ICHG_A_EN low, then WATCHDOG = 00b.

### Watchdogs and boot
- `kernel_watchdog_timeout` = 5 s (bench-confirm it never trips in normal running; 16 s is the hardware maximum) and `BOOT_WATCHDOG_TIMEOUT` set. A hung Pi resets, the dock lines fall, the ICHG ceiling falls to 2.32 A max (D-047).
- Boot under 12.0 V bank (INA237): refuse loads, halt with an RTC alarm for daylight (critic overnight_3 M6: no boot-cycling near empty). Halt cleanly before 11.0 V.
- Set and read back an RTC alarm before every halt; bench a halt with no alarm to prove the recovery procedure (critic overnight_3 M9).
- The dish needs a fresh CLS burst after any Pi reboot (starlink_hss.md 5); do not reconfigure the bank-0 PWM period for the LED while a CLS burst runs (overnight_3 L5, L6).

### Measurements
- Bank: INA237 at 0x40 (D-060): 16-bit, no accumulators: integrate charge in software.
- Starlink IS on ADS1115 AIN2: +/-1.024 V range; fault when AIN2 > 0.70 V (D-056); on a fault drop SL_SW_EN before the next NTC conversion (D-068: DEN follows SL_SW_EN through a peak hold, falling 0.6 ms after it). Latch reset: SL_SW_EN low for at least 100 ms (tDELAY(LR) max, btg7016a p.42, p.47). **Dish start (D-068, hard-coded by D-077):** CLS PWM exactly 30 kHz, 50 % duty on GPIO12 (constants, not a range: at the datasheet's 22 kHz / 30 % corner the DEN droop equals the DEN hysteresis); GPIO12 at its strongest drive; the start routine refuses to start unless SL_SW_EN has been low for at least 5 ms (a constant; DEN address reset); no IS (AIN2) sample for 1 ms after SL_SW_EN goes low (DEN is still high then, so IS shows the OFF-state diagnosis, not the load).
- Input current (IAC ADC) is read on RAC_SNS 2 mohm since D-069: the datasheet's own scale (2 mA LSB, bq25756.txt line 872).
- Set the RP1 drive strength of GPIO2 / GPIO3 to its strongest setting (lower VOL on bus A, critic overnight_3 M1).

### Temperature
- A packs: hardware only (D-050). The Pi may read nothing; a pack out of window just does not charge.
- Docks: the Pi gates them on the wing NTCs (ADS1115 AIN0 / AIN1), 0 to 45 C.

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
| 7 | SL_SW_EN (IN, and DEN through the D-068 peak hold) | GPIO12, pin 32 | 17 | **ICHG_A_EN (D-065; was SL_DEN)** | GPIO22, pin 15 |
| 8 | GND | GND | 18 | GND | GND |
| **9** | **GND (V7 calcs; was empty)** | GND | **19** | **GND (V7 calcs; was +5V_PI)** | GND |
| **10** | **+5V_PI (V7 calcs; was empty)** | 5 V, pin 2 or 4 | 20 | +5V_PI | 5 V, pin 2 or 4 |

- Six GND circuits (Pi GND pins 6, 9, 14, 20, 25, 30, 34, 39 offer eight), two +5 V (the Pi has two). +5 V sits in one column (10 / 20); its only row neighbours are GND (9, 19): D-016 F1 kept. Per circuit at the 9.8 A buck limit: +5 V 4.9 A (owner exception, R18), GND 1.63 A.
- Pi pins: 4.880 V worst at 5 A, 5.232 V at no load (`calcs/pi_rail.md` 3a). PWR-007 conflict: D-038.

## Calcs on V7 (3 Dec 2026, "calcs V7" commits)

`calcs/trace_widths.py`, `thermal.py`, `protection_coordination.py`, `charger_bq25756.py` and `pi_rail.py` (section 3a) are re-run on V7. Bus widths for the floorplanner: `calcs/bus_widths_v7.md`. Net currents unchanged (bank 12.6 A). Not re-run yet: `energy_v6.py`, `idle_budget.py`. The floorplan (`layout_FINAL.json`) still has the V6 boxes: `state/placement/BLOCK_SIZES_V7.md` gives the new part sums (B01 +1 part, R161).
