# I2C map (Phase 2 draft; SNS-004, MCU-011)

Addresses are from the datasheet files named in the last column. No address here is from memory.

## Bus A: MCU bus (always-on 3.3 V, RP2350 is the only master)
One pull-up pair, to +3V3_AON. Every device's pin limit is VDD + 0.3 V or 6 V abs max, so all pull-ups go to the same always-on rail.

| Device | Block | Address | How set | Source |
|---|---|---|---|---|
| INA228 U501 (bank shunt R501: load current, bank voltage) | B5 | 0x40 | A1 = GND, A0 = GND (16 options, 0x40 to 0x4F) | `datasheets/ina228.md` (Table 7-2; all 16 rows re-checked by the critic) |
| INA228 U103 (charge monitor across JP101: charge current, charger rail voltage). PROPOSAL / UNVERIFIED, added 2026-12-02 (`calcs/pack_isolation_a3.md` revision 2, section 7) | B1 | 0x41 | A1 (pin 1) = GND, A0 (pin 2) = VS | `datasheets/ina228.md` Table 7-2 (p.19): GND, VS = 1000001 = 0x41; computed from the strap pins by `calcs/pack_isolation_a3.py` (check K5) and by rule R3 |
| SHT40-AD1P | B15 | 0x44 | fixed for the -A variants | `datasheets/sht40.md` |
| ADS1115 U465 (wing-pack NTC inputs AIN0 / AIN1, added 2026-11-30, D-018; AIN2 reads the A2 pack NTC divider tap CHG_TS2_ADC since 2026-12-02, proposal; AIN3 the 3.3 V rail) | B4 | 0x48 | ADDR pin to GND (GND 0x48, VDD 0x49, SDA 0x4A, SCL 0x4B) | `datasheets/ads1115.md` section 7 (Table 7-2, p.20); `calcs/wing_ntc.md` |
| RV-3028-C7 | B9 | 0x52 | fixed | `datasheets/rv-3028-c7.md` |
| BQ25756 | B1 | 0x6B | fixed, no option | `datasheets/bq25756.md` |

Collisions on bus A: none among the six on-board devices (0x40, 0x41, 0x44, 0x48, 0x52, 0x6B). The two INA228s take two of that part's 16 strap options (0x40 to 0x4F); 0x44 (SHT40) and 0x48 (ADS1115) are inside the same range, so neither INA228 may be re-strapped to 0x44 or 0x48: rule R3 resolves both straps from the netlist and fails a collision. The ADS1115 does not stretch the clock and has no reset pin; it answers the general-call reset (`ads1115.md` section 7).

No off-board segment: the outside environmental sensor port left the board on 2026-12-02 (D-028 item 2; the sensor is a USB device on the Pi side). Nothing on bus A leaves the board, and the bus has no isolator.

## Bus B: Pi ID bus (ID_SD / ID_SC, Pi GPIO0 / GPIO1)
Only the HAT ID EEPROM. Powered and pulled up (3.9 k) from the Pi's own 3.3 V, which reaches the board on a new harness wire (D-009 item 4).

| Device | Block | Address | Source |
|---|---|---|---|
| CAT24C32 | B11 | 0x50 (A2 = A1 = A0 = GND) | `datasheets/cat24c32.md`, `datasheets/hat_plus.md` |

## Bus C: Pi to MCU link (Pi I2C1, GPIO2 / GPIO3)
The Pi is master and has its own pull-ups of about 2 k to its 3.3 V. The MCU is a slave on this link, on a separate RP2350 I2C peripheral from bus A, so the Pi being off or hung can never stall the charger/monitor bus. Isolation part or series-resistor scheme: pending `datasheets/i2c_isolation.md`. MCU slave address: firmware-defined, to be fixed with the firmware port (must avoid 0x50 to 0x57 by convention).
