# I2C map (Phase 2 draft; SNS-004, MCU-011)

Addresses are from the datasheet files named in the last column. No address here is from memory.

## Bus A: MCU bus (always-on 3.3 V, RP2350 is the only master)
One pull-up pair, to +3V3_AON. Every device's pin limit is VDD + 0.3 V or 6 V abs max, so all pull-ups go to the same always-on rail.

| Device | Block | Address | How set | Source |
|---|---|---|---|---|
| INA228 | B5 | 0x40 | A1 = GND, A0 = GND (16 options, 0x40 to 0x4F) | `datasheets/ina228.md` (Table 7-2; all 16 rows re-checked by the critic) |
| SHT40-AD1P | B15 | 0x44 | fixed for the -A variants | `datasheets/sht40.md` |
| RV-3028-C7 | B9 | 0x52 | fixed | `datasheets/rv-3028-c7.md` |
| BQ25756 | B1 | 0x6B | fixed, no option | `datasheets/bq25756.md` |
| Env port: BME688 | B16 (off-board) | 0x76 or 0x77 | SDO strap on the sensor board | NOT VERIFIED: no BME688 datasheet file yet |
| Env port: SHTC3 | B16 (off-board) | 0x70 | fixed | NOT VERIFIED: no SHTC3 datasheet file yet |

Collisions on bus A: none among the four on-board devices (0x40, 0x44, 0x52, 0x6B). The two off-board sensor addresses must be confirmed from their datasheets before SNS-004 can pass.

Off-board segment: the env port leaves the box on a cable. Its SDA/SCL get series resistors and an ESD array (PRT-010), and its 3.3 V is switched. Open choice for the intent netlist: put the off-board segment directly on bus A (simple; a shorted cable can hold the whole MCU bus low) or on the MCU's second I2C peripheral (isolates it). Recommendation: a separate MCU I2C port for the off-board cable if the pin count allows it (it does on the RP2350B).

## Bus B: Pi ID bus (ID_SD / ID_SC, Pi GPIO0 / GPIO1)
Only the HAT ID EEPROM. Powered and pulled up (3.9 k) from the Pi's own 3.3 V, which reaches the board on a new harness wire (D-009 item 4).

| Device | Block | Address | Source |
|---|---|---|---|
| CAT24C32 | B11 | 0x50 (A2 = A1 = A0 = GND) | `datasheets/cat24c32.md`, `datasheets/hat_plus.md` |

## Bus C: Pi to MCU link (Pi I2C1, GPIO2 / GPIO3)
The Pi is master and has its own pull-ups of about 2 k to its 3.3 V. The MCU is a slave on this link, on a separate RP2350 I2C peripheral from bus A, so the Pi being off or hung can never stall the charger/monitor bus. Isolation part or series-resistor scheme: pending `datasheets/i2c_isolation.md`. MCU slave address: firmware-defined, to be fixed with the firmware port (must avoid 0x50 to 0x57 by convention).
