# I2C map (Phase 2 draft; SNS-004, MCU-011)

Addresses are from the datasheet files named in the last column. No address here is from memory.

## Bus A: MCU bus (always-on 3.3 V, RP2350 is the only master)
One pull-up pair, to +3V3_AON. Every device's pin limit is VDD + 0.3 V or 6 V abs max, so all pull-ups go to the same always-on rail.

| Device | Block | Address | How set | Source |
|---|---|---|---|---|
| INA228 | B5 | 0x40 | A1 = GND, A0 = GND (16 options, 0x40 to 0x4F) | `datasheets/ina228.md` (Table 7-2; all 16 rows re-checked by the critic) |
| SHT40-AD1P | B15 | 0x44 | fixed for the -A variants | `datasheets/sht40.md` |
| ADS1115 (wing-pack NTC inputs, added 2026-11-30, D-018) | B4 | 0x48 | ADDR pin to GND (GND 0x48, VDD 0x49, SDA 0x4A, SCL 0x4B) | `datasheets/ads1115.md` section 7 (Table 7-2, p.20); `calcs/wing_ntc.md` |
| RV-3028-C7 | B9 | 0x52 | fixed | `datasheets/rv-3028-c7.md` |
| BQ25756 | B1 | 0x6B | fixed, no option | `datasheets/bq25756.md` |
| Env port: BME688 | B16 (off-board) | 0x76 or 0x77 | SDO strap on the sensor board | NOT VERIFIED: no BME688 datasheet file yet |
| Env port: SHTC3 | B16 (off-board) | 0x70 | fixed | NOT VERIFIED: no SHTC3 datasheet file yet |

Collisions on bus A: none among the five on-board devices (0x40, 0x44, 0x48, 0x52, 0x6B). The INA228's 16 strap options span 0x40 to 0x4F, so 0x48 is free only while the INA228 stays strapped at 0x40. The ADS1115 does not stretch the clock and has no reset pin; it answers the general-call reset (`ads1115.md` section 7). The two off-board sensor addresses must be confirmed from their datasheets before SNS-004 can pass.

Off-board segment (decided 2026-11-29 with the GPIO map): the RP2350 has only two I2C controllers and the second is the Pi link, so the env sensor cable sits on bus A behind its own PCA9306 isolator (same part as the Pi link), enabled by ENV_EN together with the port's switched 3.3 V. With the port off the cable is disconnected from bus A; with it on, a shorted cable can stall bus A until firmware drops ENV_EN (firmware rule: I2C timeout, then port off). SDA/SCL also get series resistors and an ESD array (PRT-010).

## Bus B: Pi ID bus (ID_SD / ID_SC, Pi GPIO0 / GPIO1)
Only the HAT ID EEPROM. Powered and pulled up (3.9 k) from the Pi's own 3.3 V, which reaches the board on a new harness wire (D-009 item 4).

| Device | Block | Address | Source |
|---|---|---|---|
| CAT24C32 | B11 | 0x50 (A2 = A1 = A0 = GND) | `datasheets/cat24c32.md`, `datasheets/hat_plus.md` |

## Bus C: Pi to MCU link (Pi I2C1, GPIO2 / GPIO3)
The Pi is master and has its own pull-ups of about 2 k to its 3.3 V. The MCU is a slave on this link, on a separate RP2350 I2C peripheral from bus A, so the Pi being off or hung can never stall the charger/monitor bus. Isolation part or series-resistor scheme: pending `datasheets/i2c_isolation.md`. MCU slave address: firmware-defined, to be fixed with the firmware port (must avoid 0x50 to 0x57 by convention).
