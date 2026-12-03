# Dome A core board, netlist V7

3 Dec 2026, branch `overnight/2026-12-01`. PROPOSAL / UNVERIFIED (no bench test of the battery circuit; D-029, D-032 to D-035 are not signed by Adi).
V7 = V6g + critic `state/CRITIC/2026-12-03_schematic_readiness.md` C1, M1, M2, M4, M5, M7. **363 parts, 339 fitted, 162 nets** (V6g: 390 / 364 / 177). V7 calcs (3 Dec): **364 / 340 / 163** (R161 and CHG_ACOV_MID, D-036).
`ARCHITECTURE_V6.md` stays as the record of V6; where they differ, this file is current. The J1001 table there is still right except circuits 2 / 3, which are now bus A itself (I2C_A_SDA / I2C_A_SCL).

## Blocks

| Block | Parts (fitted) | What it does | V7 change |
|---|---|---|---|
| B01 charger | 130 (114) | BQ25756 solar MPPT onto CHG_BUS; 13.5 V hold / 14.2 V absorb (Pi line); 2.2 A no-firmware ceiling (R114 22.6 k); A1 NTC on TS, A2 NTC through comparator U102 | U103 charge monitor, R123 to R126, Q106 / R115 / R116 removed; INT / STAT / PG open; 0.1 % resistors have MPN + LCSC; V7 calcs: R109 24.6 k = 24.3 k + new R161 300 R (D-036, stock) |
| B02 PV input | 11 (11) | panel header, fuse F201, TVS, reverse FET | F201 chosen (0451010.MRL); R201 CRCW-HP 200 V |
| B03 A packs + bank | 60 (58) | per A pack: fuse, crowbar, Dd pair + Dc (LM74700, Dc on with the charger rail); bank shunt R501 + INA228 U501 | load disconnect U601 / Q601 / Q602 and 5 parts + TP601 removed; VLOAD = VBAT_SYS |
| B04 docks | 72 (70) | per dock: fuse, crowbar, Dd pair; **charge path = LM74800 + back-to-back pair, EN from the Pi, off by default**; wing NTC inputs + ADS1115 | C1 fix (D-032): +Q408 / Q438, +C416 / C446, EN pull-down 2.7 k |
| B10 Pi | 40 (40) | TPS56837 5 V buck with hardware low-voltage cut, ideal diode, 20-circuit harness J1001 | PCA9306 and its 4 parts, TP1006, R1011 / R1012 removed; R1020 1.05 k (V7 calcs, D-037: Pi pins 4.871 V worst at 5 A; was 100 R, D-034) |
| B12 Starlink | 27 (25) | BTG7016A switch, sense to ADS1115, TVS, JST VH header | VLOAD -> VBAT_SYS (net name only) |
| B14 AudioMoth | 14 (14) | TPS2553 USB power switch, USB pass-through | R1403 removed, FAULT open |
| B17 button | 9 (7) | panel button to the Pi's J2 pads, LED ring | none |
| B15 SHT40 | removed | | moved to `state/intent/removed/` |

## Power path (V7)

PV -> F201 -> TVS / reverse FET -> BQ25756 -> JP101 -> **CHG_BUS** -> Dc (LM74700, always on with the rail) -> PK_A1, PK_A2; -> **LM74800 pairs (Pi on / off)** -> P1_PK, P2_PK.
Every pack node -> its Dd pair -> **BAT_BANK** -> R501 (INA228) -> **VBAT_SYS** -> Pi buck, Starlink switch, Dd EN feeds, CE divider. No load disconnect: plug-in inrush is shown harmless (`calcs/load_inrush_v7.md`).

## Dock charge path (D-032)

| | State |
|---|---|
| Pi off, halted, booting | EN under 0.3 V (2.7 k pull-down, Pi pad bound 0.25 V): both FETs off, **blocked both ways**; an empty dock header is dead (PRT-004) |
| Pi on, line high | LM74800: ideal diode CHG_BUS -> dock (no reverse current) + switch on |
| Temperature | the Pi switches the path on only with the wing NTC (ADS1115) in the charge window; now effective because off really blocks (`calcs/pack_isolation_v7.md` 5) |
| Checks | R23 (pack isolation, twelve pins of each LM74800), new R27 (walked with every gate off), seeds V7a to V7f |

## Bus A (M2, M5)

Pi GPIO2 / GPIO3 on J1001 circuits 2 / 3, Pi's own 1.8 k pull-ups, devices INA228 0x40, ADS1115 0x48, BQ25756 0x6B (`calcs/i2c_map.md`). GPIO map: `calcs/gpio_map.md` (script-checked).

## What the Pi software must do (changes from V6 only)

- Read the charge current from the BQ25756 IBAT ADC (no U103).
- Read charger status from its registers (STAT / INT / PG pins are not wired).
- For 8 A charging: write ICHG with EN_ICHG_PIN = 0 (no hardware 8 A option); never above 8 A.
- Drive P1_CHG_EN / P2_CHG_EN high only inside the wing NTC window; low otherwise (that is now a real cut).

## Calcs on V7 (3 Dec 2026, "calcs V7" commits)

`calcs/trace_widths.py`, `thermal.py`, `protection_coordination.py`, `charger_bq25756.py` and `pi_rail.py` (section 3a) are re-run on V7. Bus widths for the floorplanner: `calcs/bus_widths_v7.md`. BAT_BANK, VBAT_SYS, GND and the four pack nodes are typed 12.7 A (was 12.6, D-037). Not re-run yet: `energy_v6.py`, `idle_budget.py`. The floorplan (`layout_FINAL.json`) still has the V6 boxes: `state/placement/BLOCK_SIZES_V7.md` gives the new part sums (B01 +1 part, R161).
