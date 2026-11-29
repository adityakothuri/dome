# CRITIC report: intent netlist, MCU and load blocks (B8 to B18 group)

Date: 2026-11-29. Reviewer: independent critic subagent, artifacts only (no access to the designer's reasoning).

Audited: `state/intent/B08_mcu.yaml`, `B10_pi.yaml`, `B12_starlink.yaml`, `B13_spares.yaml`, `B14_audiomoth.yaml`, `B15_sht40.yaml`,
`B16_env.yaml`, `B17_ui.yaml`, `_shared.yaml`, and `state/calcs/gpio_map.md`.
Ground truth: `refs/datasheets/txt/*.txt` (page = `=== PAGE N ===` marker), `refs/datasheets/rp2350_datasheet.pdf` (page ranges only:
18, 401, 402, 413, 541 to 543, 1332 to 1343, 1359, 1360; "DS p.N" is the PDF page index, the printed footer is N minus 1),
`refs/datasheets/rp2350_hw_design.pdf` p.23 rendered and read as an image (regulator, crystal, flash, BOOTSEL, RUN), and the
Raspberry Pi documents behind `state/datasheets/rpi5.md`.

## Result in one paragraph

246 IC pins audited, all of them (16 ICs). **Pin numbers and pin names: 246 of 246 match the datasheet pin table of the package ordered.
No pin is on an electrically wrong net, no supply pin is on the wrong rail or above its absolute maximum, no SDA / SCL swap anywhere,
no reversed FET, diode or sense resistor, no required external part missing, every exposed pad and NC pin is treated as its datasheet
says.** No CRITICAL finding. The 17 findings are at circuit level: 2 HIGH, 9 MEDIUM, 6 LOW. 31 pin rows carry a finding reference
(the pin itself is right; the net it sits on has the problem described).

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 2 |
| MEDIUM | 9 |
| LOW | 6 |

## Checks that passed (so they are not repeated per pin)

- **RP2350B GPIO map**: all 48 GPIO to package-pin pairs in `B08_mcu.yaml` equal Table 1674 (DS p.1333, p.1334) and `gpio_map.md`.
  Functions exist on the pins used (Table 677, DS p.541, p.542): GPIO0 / 1 = I2C0 SDA / SCL (F3), GPIO2 / 3 = I2C1 SDA / SCL (F3),
  GPIO34 / 35 = UART0 TX / RX (F11), GPIO38 = PWM11 A (F4), GPIO40 to 47 = ADC0 to ADC7 (Table 1674).
- **RP2350B supplies** (Table 1679, DS p.1335): IOVDD 5, 15, 24, 29, 41, 50, 60, 76; DVDD 10, 32, 51; QSPI_IOVDD 69; USB_OTP_VDD 68;
  ADC_AVDD 59; VREG_AVDD 61; VREG_PGND 62; VREG_LX 63; VREG_VIN 64; VREG_FB 65; ground only on the pad. All as in the file.
- **Core regulator** against HW p.23 (image) and DS p.401, p.413: VREG_VIN + 4.7 uF, L 3.3 uH from VREG_LX to the 1.1 V node, 4.7 uF
  there, VREG_FB on that node, VREG_AVDD through 33 ohm + 4.7 uF, VREG_PGND to ground. DVDD decoupling 100 nF / 100 nF / 4.7 uF follows
  DS p.401 ("two DVDD pins closest to the regulator ... 100nF ... furthest ... 4.7uF").
- **QSPI order** against HW p.23 (image) and W25Q128JV p.6: SS to /CS 1 (through 0 ohm), SD1 to DO 2, SD2 to IO2 3, SD0 to DI 5,
  SCLK to CLK 6, SD3 to IO3 7. BOOTSEL: QSPI_SS, 1 k, button, GND. RUN: button, 1 k, GND. Crystal: pads 1 and 3, pads 2 and 4 to GND,
  15 pF each side, 1 k in XOUT. USB: 27 ohm in each line (DS p.1335). SWD pad order 1 SWCLK, 2 GND, 3 SWDIO as HW J4.
- **I2C direction**: bus A MCU GPIO0 SDA / GPIO1 SCL to RTC 4 / 3, SHT40 1 / 2, PCA9306 U1602 SDA2 5 / SCL2 6, cable SDA1 4 / SCL1 3 to
  J1601 3 / 4. Pi link MCU GPIO2 SDA / GPIO3 SCL to U1003 SDA2 5 / SCL2 6, SDA1 4 / SCL1 3 to PI_SDA / PI_SCL (Pi GPIO2 = SDA pin 3,
  GPIO3 = SCL pin 5, rpi5.md). ID EEPROM SDA 5 to ID_SD (GPIO0), SCL 6 to ID_SC (GPIO1). No swap.
- **Ideal diode** (LM74700 DBV p.3): ANODE 6 and EN 3 on the buck output, FET source there, FET drain and CATHODE 4 on +5V_PI, VCAP
  capacitor to ANODE. Body diode conducts buck to Pi and blocks Pi to buck. Correct. C1013 0.1 uF >= 10 x Ciss (6.02 nF max).
- **LM74910** (p.3, p.4, Figure 9-1 p.26): Q1 source on A / VLOAD, drain on C and VS; RSENSE between the common drain and Q2 drain;
  CS+ through RSET from the common-drain end, CS- on the Q2 end; ISCP through RISCP from the common drain; Q2 source on OUT; CAP
  capacitor to VS; SLEEP tied to EN (p.25); OV to ground (p.24); RTN pad floating (p.4). Values re-computed from eq. 3, 4, 5, 6, 7:
  breaker 12.0 A, fast trip 15.2 A, 156 mV/A, 0.99 ms, 1.54 s, UVLO 9.23 V falling / 10.06 V rising. All agree with the file.
- **LM5123** (p.4, p.5): RS between CIN and the inductor with CSP on the supply side and CSN on the inductor side; QL drain SW,
  source PGND; QH source SW, drain VOUT; HB capacitor to SW; BIAS 1 uF; VCC 4.7 uF; VREF 470 pF; VREF divider 30 k total = upper
  range (p.18); TRK 0.5 V x 60 = 30 V; RT 49.9 k = 434.6 kHz (eq. 6); UVLO/EN through 10 k (>= 5 k rule, p.18); PGOOD pulled to VCC
  not to 3.3 V (pin limit VOUT + 0.3 V, p.6); MODE and SYNC to ground; EP to ground.
- **Default OFF with the MCU absent or in reset**: TPS56837 EN 10 k down against 1 uA + 3 uA pull-up (p.5); LM74910 EN + SLEEP 10 k
  down against 200 nA + 160 nA leakage (p.7, p.9); LM5123 UVLO/EN 10 k down and BIAS dead; TPS16630 SHDN 10 k down against 10 uA
  (p.9, p.25) = 0.1 V under the 0.8 V threshold; TPS2553 EN 10 k down against 0.5 uA (p.6), both; LED-ring FET gate 10 k down;
  status LED on a pad that resets to pull-down. Every load ends up OFF. (Finding F1 is the one line whose reset state is wrong.)
- **Open-drain lines**: SP_FLT_N (2 x TPS16630 FLT, one 10 k), AUX_FLT_N (2 x TPS2553 FAULT, one 10 k in B14), SL_FLT_N, RTC_INT_N,
  PI_5V_PG, MCU_RUN (TPS3840DL + button + internal 50 k): only open-drain sources, one pull-up each.
- **Absolute maxima at the worst case**: VLOAD 26.0 V clamp against TPS56837 VIN 32 V, LM74910 A 70 V, TPS16630 IN / UVLO 67 V;
  SL_30V 33.7 V against LM5123 VOUT 65 V / SW 60 V and the 60 V FETs; +5V_PI 5.3 V against TPS2553 7 V; OVP pin of the TPS16630 to
  ground (5.5 V pin, never to IN); TPS3840 CT 5.5 V; PG pins 6 V with 3.47 V pull-up.

## Pin tables (every pin)


### U801: RP2350B, QFN-80 (rp2350_datasheet.pdf, PDF page index)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | GPIO4 | PI_HEARTBEAT | FINDING F3, F11 | DS p.1333 |
| 2 | GPIO5 | PI_SHDN_REQ_N | FINDING F1 | DS p.1333 |
| 3 | GPIO6 | PI_3V3_PRESENT | FINDING F3 | DS p.1333 |
| 4 | GPIO7 | PI_5V_EN | FINDING F3, F8 | DS p.1333 |
| 5 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 6 | GPIO8 | PI_5V_PG | FINDING F16 | DS p.1333 |
| 7 | GPIO9 | CHG_INT_N | OK | DS p.1333 |
| 8 | GPIO10 | CHG_STAT1 | OK | DS p.1333 |
| 9 | GPIO11 | CHG_STAT2 | OK | DS p.1333 |
| 10 | DVDD | MCU_DVDD | OK | DS p.1335 |
| 11 | GPIO12 | CHG_PG_N | OK | DS p.1333 |
| 12 | GPIO13 | CHG_CE_N | OK | DS p.1333 |
| 13 | GPIO14 | CHG_ICHG_HI | OK | DS p.1333 |
| 14 | GPIO15 | CHG_VABS | OK | DS p.1333 |
| 15 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 16 | GPIO16 | INA_ALERT_N | OK | DS p.1333 |
| 17 | GPIO17 | RTC_INT_N | OK | DS p.1333 |
| 18 | GPIO18 | LOAD_EN | OK | DS p.1333 |
| 19 | GPIO19 | PORT1_EN | OK | DS p.1333 |
| 20 | GPIO20 | PORT1_OC_N | OK | DS p.1333 |
| 21 | GPIO21 | PORT2_EN | OK | DS p.1333 |
| 22 | GPIO22 | PORT2_OC_N | OK | DS p.1333 |
| 23 | GPIO23 | SL_SW_EN | FINDING F3, F8 | DS p.1333 |
| 24 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 25 | GPIO24 | SL_BOOST_EN | FINDING F3, F8 | DS p.1333 |
| 26 | GPIO25 | SL_PG | OK | DS p.1333 |
| 27 | GPIO26 | SL_FLT_N | OK | DS p.1334 |
| 28 | GPIO27 | SP1_EN | FINDING F3, F8 | DS p.1334 |
| 29 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 30 | XIN | MCU_XIN | OK | DS p.1335 |
| 31 | XOUT | MCU_XOUT | OK | DS p.1335 |
| 32 | DVDD | MCU_DVDD | OK | DS p.1335 |
| 33 | SWCLK | MCU_SWCLK | OK | DS p.1335 |
| 34 | SWDIO | MCU_SWDIO | OK | DS p.1335 |
| 35 | RUN | MCU_RUN | FINDING F7 | DS p.1335 |
| 36 | GPIO28 | SP2_EN | FINDING F3, F8 | DS p.1334 |
| 37 | GPIO29 | SP_FLT_N | OK | DS p.1334 |
| 38 | GPIO30 | AM_EN | FINDING F3, F8 | DS p.1334 |
| 39 | GPIO31 | PORT1_ARM | FINDING F17 | DS p.1334 |
| 40 | GPIO32 | ENV_EN | FINDING F3, F8 | DS p.1334 |
| 41 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 42 | GPIO33 | AUX_FLT_N | OK | DS p.1334 |
| 43 | GPIO34 | DBG_UART_TX | OK | DS p.1334 |
| 44 | GPIO35 | DBG_UART_RX | OK | DS p.1334 |
| 45 | GPIO36 | LED_STATUS | OK | DS p.1334 |
| 46 | GPIO37 | BTN_N | OK | DS p.1334 |
| 47 | GPIO38 | BTN_LED | FINDING F3 | DS p.1334 |
| 48 | GPIO39 | PORT2_ARM | FINDING F17 | DS p.1334 |
| 49 | GPIO40_ADC0 | PORT1_VSENSE | OK | DS p.1334 |
| 50 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 51 | DVDD | MCU_DVDD | OK | DS p.1335 |
| 52 | GPIO41_ADC1 | PORT1_ISENSE | OK | DS p.1334 |
| 53 | GPIO42_ADC2 | PORT2_VSENSE | OK | DS p.1334 |
| 54 | GPIO43_ADC3 | PORT2_ISENSE | OK | DS p.1334 |
| 55 | GPIO44_ADC4 | SL_IMON | OK | DS p.1334 |
| 56 | GPIO45_ADC5 | SL_VOUT_SENSE | OK | DS p.1334 |
| 57 | GPIO46_ADC6 | SP1_IMON | FINDING F2, F9 | DS p.1334 |
| 58 | GPIO47_ADC7 | SP2_IMON | FINDING F2, F9 | DS p.1334 |
| 59 | ADC_AVDD | MCU_ADC_AVDD | FINDING F13 | DS p.1335 |
| 60 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 61 | VREG_AVDD | MCU_VREG_AVDD | OK | DS p.1335 |
| 62 | VREG_PGND | GND | OK | DS p.1335 |
| 63 | VREG_LX | MCU_VREG_LX | OK | DS p.1335 |
| 64 | VREG_VIN | +3V3_AON | OK | DS p.1335 |
| 65 | VREG_FB | MCU_DVDD | OK | DS p.1336 |
| 66 | USB_DM | MCU_USB_DM | OK | DS p.1335 |
| 67 | USB_DP | MCU_USB_DP | OK | DS p.1335 |
| 68 | USB_OTP_VDD | +3V3_AON | OK | DS p.1335 |
| 69 | QSPI_IOVDD | +3V3_AON | OK | DS p.1335 |
| 70 | QSPI_SD3 | MCU_QSPI_SD3 | OK | DS p.1334 |
| 71 | QSPI_SCLK | MCU_QSPI_SCLK | OK | DS p.1334 |
| 72 | QSPI_SD0 | MCU_QSPI_SD0 | OK | DS p.1334 |
| 73 | QSPI_SD2 | MCU_QSPI_SD2 | OK | DS p.1334 |
| 74 | QSPI_SD1 | MCU_QSPI_SD1 | OK | DS p.1334 |
| 75 | QSPI_SS | MCU_QSPI_SS | OK | DS p.1334 |
| 76 | IOVDD | +3V3_AON | OK | DS p.1335 |
| 77 | GPIO0 | I2C_A_SDA | OK | DS p.1333 |
| 78 | GPIO1 | I2C_A_SCL | OK | DS p.1333 |
| 79 | GPIO2 | I2C_PI_SDA | OK | DS p.1333 |
| 80 | GPIO3 | I2C_PI_SCL | OK | DS p.1333 |
| 81 | GND (exposed pad) | GND | OK | DS p.1336 |

### U802: W25Q128JVSIQ, SOIC-8 208 mil (w25q128jv)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | /CS | MCU_FLASH_SS | OK | p.6 |
| 2 | DO (IO1) | MCU_QSPI_SD1 | OK | p.6 |
| 3 | /WP (IO2) | MCU_QSPI_SD2 | OK | p.6 |
| 4 | GND | GND | OK | p.6 |
| 5 | DI (IO0) | MCU_QSPI_SD0 | OK | p.6 |
| 6 | CLK | MCU_QSPI_SCLK | OK | p.6 |
| 7 | /HOLD or /RESET (IO3) | MCU_QSPI_SD3 | OK | p.6 |
| 8 | VCC | +3V3_AON | OK | p.6 |

### U901: RV-3028-C7 (rv-3028-c7)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | CLKOUT | nc (left open) | OK | p.9 |
| 2 | INT | RTC_INT_N | OK | p.9 |
| 3 | SCL | I2C_A_SCL | OK | p.9 |
| 4 | SDA | I2C_A_SDA | OK | p.9 |
| 5 | VSS | GND | OK | p.9 |
| 6 | VBACKUP | MCU_RTC_VBACKUP | OK | p.9 |
| 7 | VDD | +3V3_AON | OK | p.9 |
| 8 | EVI | MCU_RTC_EVI | OK | p.9 |

### U1801: TPS3840DL30DBVR, SOT-23-5 (tps3840)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | RESET (active low, open drain) | MCU_RUN | OK | p.4 |
| 2 | VDD | +3V3_AON | FINDING F7 | p.4 |
| 3 | GND | GND | OK | p.4 |
| 4 | MR / NC | nc (left open) | OK | p.4 |
| 5 | CT | MCU_SUP_CT | OK | p.4 |

### U1001: TPS56837RPAR, VQFN-HR 10 (tps56837)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | EN | PI_5V_EN | FINDING F8 | p.3 |
| 2 | FB | PI_FB | FINDING F4 | p.3 |
| 3 | AGND | GND | OK | p.3 |
| 4 | PG | PI_5V_PG | OK | p.3 |
| 5 | SS | PI_SS | OK | p.3 |
| 6 | SW | PI_SW | OK | p.3 |
| 7 | BOOT | PI_BOOT | OK | p.3 |
| 8 | VIN | VLOAD | OK | p.3 |
| 9 | PGND | GND | OK | p.3 |
| 10 | MODE | PI_MODE | OK | p.3 |

### U1002: LM74700QDBVRQ1, SOT-23-6 DBV (lm74700-q1)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | VCAP | PI_OR_VCAP | OK | p.3 |
| 2 | GND | GND | OK | p.3 |
| 3 | EN | PI_5V_BUCK | OK | p.3 |
| 4 | CATHODE | +5V_PI | OK | p.3 |
| 5 | GATE | PI_OR_GATE | OK | p.3 |
| 6 | ANODE | PI_5V_BUCK | OK | p.3 |

### U1101: CAT24C32WI-GT3, SOIC-8 (cat24c32)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | A0 | GND | OK | p.1 (drawing, by position) |
| 2 | A1 | GND | OK | p.1 (drawing, by position) |
| 3 | A2 | GND | OK | p.1 (drawing, by position) |
| 4 | VSS | GND | OK | p.1 (drawing, by position) |
| 5 | SDA | PI_ID_SD | OK | p.1 (drawing, by position) |
| 6 | SCL | PI_ID_SC | OK | p.1 (drawing, by position) |
| 7 | WP | PI_ID_WP | OK | p.1 (drawing, by position) |
| 8 | VCC | PI_3V3 | OK | p.1 (drawing, by position) |

### U1003: PCA9306DCTR, SSOP-8 DCT, Pi link (pca9306)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | GND | GND | OK | p.4 |
| 2 | VREF1 | PI_3V3 | OK | p.4 |
| 3 | SCL1 | PI_SCL | OK | p.4 |
| 4 | SDA1 | PI_SDA | OK | p.4 |
| 5 | SDA2 | I2C_PI_SDA | FINDING F12 | p.4 |
| 6 | SCL2 | I2C_PI_SCL | FINDING F12 | p.4 |
| 7 | VREF2 | PI_ISO_VREF2 | OK | p.4 |
| 8 | EN | PI_ISO_EN | OK | p.4 |

### U1602: PCA9306DCTR, SSOP-8 DCT, env port (pca9306)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | GND | GND | OK | p.4 |
| 2 | VREF1 | ENV_3V3 | OK | p.4 |
| 3 | SCL1 | ENV_SCL_SW | OK | p.4 |
| 4 | SDA1 | ENV_SDA_SW | OK | p.4 |
| 5 | SDA2 | I2C_A_SDA | OK | p.4 |
| 6 | SCL2 | I2C_A_SCL | OK | p.4 |
| 7 | VREF2 | ENV_VREF2 | OK | p.4 |
| 8 | EN | ENV_ISO_EN | OK | p.4 |

### U1201: LM74910QRGERQ1, VQFN-24 RGE + pad (lm74910-q1)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | DGATE | SL_DGATE | OK | p.3 |
| 2 | A | VLOAD | OK | p.3 |
| 3 | SW | SL_LADDER | OK | p.3 |
| 4 | UVLO | SL_UVLO | OK | p.3 |
| 5 | OV | GND | OK | p.3 |
| 6 | EN | SL_SW_EN | OK | p.4 |
| 7 | SLEEP | SL_SW_EN | OK | p.4 |
| 8 | NC | nc (left open) | OK | p.4 |
| 9 | TMR | SL_TMR | OK | p.4 |
| 10 | IMON | SL_IMON_RAW | OK | p.4 |
| 11 | ILIM | SL_ILIM | OK | p.4 |
| 12 | FLT | SL_FLT_N | OK | p.4 |
| 13 | GND | GND | OK | p.4 |
| 14 | HGATE | SL_HGATE | OK | p.4 |
| 15 | OUT | SL_VIN | OK | p.4 |
| 16 | SLEEP_OV | nc (left open) | OK | p.4 |
| 17 | NC | nc (left open) | OK | p.4 |
| 18 | ISCP | SL_ISCP | FINDING F15 | p.4 |
| 19 | CS- | SL_SNS | FINDING F15 | p.4 |
| 20 | CS+ | SL_CSP_SW | FINDING F14 | p.4 |
| 21 | NC | nc (left open) | OK | p.4 |
| 22 | VS | SL_CD | OK | p.4 |
| 23 | CAP | SL_CAP | OK | p.4 |
| 24 | C | SL_CD | OK | p.4 |
| 25 | RTN (thermal pad) | nc (left open) | OK | p.4 |

### U1202: LM5123QRGRRQ1, VQFN-20 RGR + pad (lm5123-q1)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | CSP | SL_CSP | OK | p.4 |
| 2 | CSN | SL_CSN | OK | p.4 |
| 3 | VOUT/SENSE | SL_30V | FINDING F10 | p.4 |
| 4 | PGOOD | SL_PG | OK | p.4 |
| 5 | HO | SL_HO | OK | p.4 |
| 6 | SW | SL_SW | OK | p.4 |
| 7 | HB | SL_HB | OK | p.4 |
| 8 | BIAS | SL_VIN | OK | p.4 |
| 9 | VCC | SL_VCC | OK | p.4 |
| 10 | PGND | GND | OK | p.4 |
| 11 | LO | SL_LO | OK | p.4 |
| 12 | MODE | GND | OK | p.5 |
| 13 | UVLO/EN | SL_UVLO_EN | OK | p.5 |
| 14 | SYNC/DITHER/VH/CP | GND | OK | p.5 |
| 15 | RT | SL_RT | OK | p.5 |
| 16 | VREF/RANGE | SL_VREF | OK | p.5 |
| 17 | SS | SL_SS | OK | p.5 |
| 18 | TRK | SL_TRK | OK | p.5 |
| 19 | AGND | GND | OK | p.5 |
| 20 | COMP | SL_COMP | OK | p.5 |
| 21 | EP | GND | OK | p.5 |

### U1301: TPS16630PWPR, HTSSOP-20 + PowerPAD, spare 1 (tps1663)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | IN | VLOAD | OK | p.5 |
| 2 | IN | VLOAD | OK | p.5 |
| 3 | IN | VLOAD | OK | p.5 |
| 4 | N.C | nc (left open) | OK | p.5 |
| 5 | N.C | nc (left open) | OK | p.5 |
| 6 | P_IN | VLOAD | OK | p.5 |
| 7 | UVLO | VLOAD | OK | p.6 |
| 8 | OVP | GND | OK | p.6 |
| 9 | GND | GND | OK | p.6 |
| 10 | dVdT | SP1_DVDT | OK | p.6 |
| 11 | ILIM | SP1_ILIM | OK | p.6 |
| 12 | MODE | nc (left open) | OK | p.6 |
| 13 | SHDN | SP1_EN | OK | p.6 |
| 14 | IMON | SP1_IMON_RAW | FINDING F2, F9 | p.6 |
| 15 | FLT | SP_FLT_N | OK | p.6 |
| 16 | PGOOD | nc (left open) | OK | p.6 |
| 17 | N.C | nc (left open) | OK | p.6 |
| 18 | OUT | SP1_OUT | OK | p.6 |
| 19 | OUT | SP1_OUT | OK | p.6 |
| 20 | OUT | SP1_OUT | OK | p.6 |
| 21 | PowerPAD | GND | OK | p.6 |

### U1302: TPS16630PWPR, HTSSOP-20 + PowerPAD, spare 2 (tps1663)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | IN | VLOAD | OK | p.5 |
| 2 | IN | VLOAD | OK | p.5 |
| 3 | IN | VLOAD | OK | p.5 |
| 4 | N.C | nc (left open) | OK | p.5 |
| 5 | N.C | nc (left open) | OK | p.5 |
| 6 | P_IN | VLOAD | OK | p.5 |
| 7 | UVLO | VLOAD | OK | p.6 |
| 8 | OVP | GND | OK | p.6 |
| 9 | GND | GND | OK | p.6 |
| 10 | dVdT | SP2_DVDT | OK | p.6 |
| 11 | ILIM | SP2_ILIM | OK | p.6 |
| 12 | MODE | nc (left open) | OK | p.6 |
| 13 | SHDN | SP2_EN | OK | p.6 |
| 14 | IMON | SP2_IMON_RAW | FINDING F2, F9 | p.6 |
| 15 | FLT | SP_FLT_N | OK | p.6 |
| 16 | PGOOD | nc (left open) | OK | p.6 |
| 17 | N.C | nc (left open) | OK | p.6 |
| 18 | OUT | SP2_OUT | OK | p.6 |
| 19 | OUT | SP2_OUT | OK | p.6 |
| 20 | OUT | SP2_OUT | OK | p.6 |
| 21 | PowerPAD | GND | OK | p.6 |

### U1401: TPS2553DBVR, SOT-23-6, AudioMoth (tps2553)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | IN | +5V_PI | OK | p.4 |
| 2 | GND | GND | OK | p.4 |
| 3 | EN (active high) | AM_EN | OK | p.4 |
| 4 | FAULT | AUX_FLT_N | OK | p.4 |
| 5 | ILIM | AM_ILIM | OK | p.4 |
| 6 | OUT | AM_VBUS | OK | p.4 |

### U1601: TPS2553DBVR, SOT-23-6, env port (tps2553)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | IN | +3V3_AON | FINDING F5 | p.4 |
| 2 | GND | GND | OK | p.4 |
| 3 | EN (active high) | ENV_EN | OK | p.4 |
| 4 | FAULT | AUX_FLT_N | OK | p.4 |
| 5 | ILIM | ENV_ILIM | OK | p.4 |
| 6 | OUT | ENV_3V3 | FINDING F5 | p.4 |

### U1501: SHT40-AD1P-R2, DFN-4 (sht4x)

| Pin | Datasheet name | Net in the intent file | Verdict | Datasheet page |
|---|---|---|---|---|
| 1 | SDA | I2C_A_SDA | OK | p.17 |
| 2 | SCL | I2C_A_SCL | OK | p.17 |
| 3 | VDD | +3V3_AON | OK | p.17 |
| 4 | VSS | GND | OK | p.17 |

## Findings, sorted by severity

### CRITICAL
None found.

### HIGH

**F1. The Pi shutdown-request line sits in the undefined region (or reads "shutdown") whenever the MCU is in reset, blank or in BOOTSEL.**
- Evidence: `B10_pi.yaml` line 96 (R1015 1 k series), line 98 (R1016 **100 k** pull-up to PI_3V3), line 171 (net PI_SHDN_H);
  `B08_mcu.yaml` line 296 (GPIO5, pin 2); `gpio_map.md` row GPIO5.
- Datasheet: RP2350 Table 1674 (DS p.1333) "GPIO5 ... Reset State: Pull-Down". Pull-down resistance at IOVDD = 3.3 V is
  **36 to 113 kohm** (DS p.1338). In reset the line is a divider: 3.3 V x (RPD + 1 k) / (100 k + RPD + 1 k) = **0.89 V to 1.76 V**.
  The Pi reads VIL <= 0.8 V, VIH >= 2.0 V (rpi5.md section 1, RP1 table in `rpi5_docs_gpio_header.txt`). So an active-low
  "shut down now" request is neither high nor safely low for the whole time the MCU is held in reset (TPS3840 trip, RUN button, SWD
  reset, watchdog reboot, USB firmware load, blank chip). The Pi's own pad pull (35 to 98 kohm, default direction per pin NOT FOUND
  in the repo) is in parallel and can push it either way.
- Should be: a pull-up stiff enough to hold >= 2.0 V (better 2.4 V) against 36 k: about 4.7 k to PI_3V3, and then R1015 must drop
  to about 220 to 330 ohm so the driven low stays under 0.8 V (with 4.7 k and 1 k the low would be 0.58 V + VOL). Alternatively an
  open-drain transistor whose gate has the 10 k pull-down, so "MCU in reset" = released, like every other output on this board.

**F2. SP1_IMON and SP2_IMON reach non-fault-tolerant ADC pads with no clamp; the TPS16630 IMON pin can go to 5 V.**
- Evidence: `B13_spares.yaml` lines 40 to 44 (1 k + 100 nF only), lines 87, 88, 97, 98 (the file itself says "5 V internal clamp ...
  can exceed 3.3 V"); `B08_mcu.yaml` lines 336, 337 (pins 57, 58); `gpio_map.md` rows GPIO46 / 47 (no clamp) against rule 2 and
  against SL_IMON, which has D1202.
- Datasheet: RP2350 Table 1680 (DS p.1336) "Voltage at IO (Standard) ... maximum IOVDD + 0.5 V"; DS p.402 "the voltage on the ADC
  analogue inputs must not exceed IOVDD". TPS1663 p.7: IMON absolute maximum 5.5 V; IMON = I x 27.9 uA/A x R (p.9, p.24), so with
  26.7 k the pin passes 3.8 V at about 5.1 A typ (4.75 A worst) and the fast trip only acts at 2 x I(OL) = 6.7 A typ (p.8). Between
  the limit and the fast trip the pin is above IOVDD + 0.5 V until the limit loop settles (time not specified). Second case: the
  3.3 V rail collapsing while a spare output carries current (for example the env-cable short of F5): 2.2 V at 3 A on a pad whose
  limit has become 0.5 V, until SHDN falls.
- Size: the 1 k resistor limits the injected current to about 1 to 2 mA, so this is a rating violation, not a certain failure.
- Should be: the same Schottky clamp to +3V3_AON as on SL_IMON (two more parts), or R(IMON) chosen so that 2 x I(OL) stays under
  3.3 V (about 15 k), which also helps F9.

### MEDIUM

**F3. Pull-downs weaker than the RP2350-E9 limit: wrong on stepping A2.**
- Evidence: `B10_pi.yaml` line 94 (R1014 100 k on PI_HEARTBEAT), line 101 (R1018 100 k on PI_3V3_PRESENT); every enable pull-down
  is 10 k (R1007, R1211, R1220, R1304, R1314, R1402, R1602, R1703). `B08_mcu.yaml` line 17 only says "ask for stepping A4 (or A3)".
- Datasheet: erratum RP2350-E9, "Affects RP2350 A2" (DS p.1359, p.1360): with the input buffer enabled "the pad can source current
  ... typically around 120 uA. This leakage will hold the pad at around 2.2 V ... Alternatively an external pull-down of 8.2 kohm or
  less can be used."
- Effect on A2 silicon: the two 100 k inputs (they need the input buffer on to be read) can stick near 2.2 V = "Pi alive" when the
  harness is unplugged or the Pi is off. On the enable nets 120 uA x 10 k = 1.2 V, above the on-threshold of the LM74910 EN
  (1.05 V max), TPS2553 EN (1.1 V max), LM5123 EN (0.65 V) and at the TPS56837 EN threshold (1.18 V typ), if firmware ever enables the
  input buffer on an output pin while it is not driven. `gpio_map.md` rule 1 forbids that in firmware, hardware does not.
- Should be: either make the stepping a hard purchase and incoming-inspection item (marking RP2350B0A3 / A4), or use <= 8.2 k
  for the pull-downs so the board is safe with any stepping. The two 100 k parts must change in either case if A2 can arrive.

**F4. Proposed Pi rail set point is above the only published limit and above the SPEC.**
- Evidence: `B10_pi.yaml` line 20 (R1002 76.8 k: 5.208 V, 5.121 to 5.295 V), marked as a Gate 1 decision.
- Check: 0.6 x (1 + 76.8 / 10) = 5.208 V (TPS56837 eq. 6, p.18); reference 0.591 to 0.609 V (p.5) gives 5.13 to 5.29 V before
  resistor tolerance. SPEC 1.1 says 5.1 V. rpi5.md: no Pi 5 maximum is published; the sister CM5 figure is 4.75 to 5.25 V.
- Should be: 75.0 k (5.10 V, TI's own table uses 73.2 k for 5.0 V, p.19) unless the harness drop is proven to need more. The file
  already flags this; it is listed so the gate does not pass it by default.

**F5. The env-port current limit is as large as the whole always-on rail allowance, on the MCU's own rail.**
- Evidence: `B16_env.yaml` line 80 (ENV_3V3 i = 0.16 A, "A dead short draws that from +3V3_AON, the MCU's own rail"), R1601 210 k;
  `_shared.yaml` line 8 (+3V3_AON i = 0.15 A).
- Datasheet: TPS2553 p.6 table row 210 k: 110 / 130 / 150 mA; short-circuit response 2 us (p.7), during which the current is limited
  only by the 85 to 135 mohm switch and C1602. The TPS3840 releases reset only above 3.0 V + hysteresis and the RP2350 needs 3.135 V.
- Effect: a shorted sensor cable, the most likely field fault on this board, can pull the supervisor rail down and reset the MCU,
  which (F8) drops every load including the Pi.
- Should be: a lower limit (the sensors need a few mA; 232 k is the highest allowed value and still gives about 117 mA typ, so a TPS2553 cannot go
  much lower: consider a series resistor of some ohms in ENV_3V3 or a different limiter), and the rail budget in `_shared.yaml`
  updated to include it.

**F6. Harness pin choice puts +5 V next to the Pi's 3.3 V rail and next to ID_SD.**
- Evidence: `B10_pi.yaml` lines 75, 76, 148, 151, 154: J1001 pins 1, 2 = +5V_PI, pin 3 = PI_3V3, pin 4 = PI_ID_SD.
- In a 2 x 7 header pin 1 is beside pin 3 and pin 2 is beside pin 4. rpi5.md: "Raspberry Pi GPIO pins operate at 3.3 V and aren't
  5 V tolerant". One solder bridge or bent contact puts 5 V at 5 A capability on the Pi's 3.3 V rail or on GPIO0.
- Should be: ground circuits between the 5 V pair and every 3.3 V circuit (for example 1, 2 = 5 V; 3, 4 = GND).

**F7. Reset supervisor threshold is below the RP2350 minimum supply (already an open item in the file).**
- Evidence: `B08_mcu.yaml` lines 10 to 12, 114, 115 (TPS3840DL30).
- Datasheet: TPS3840 p.6: VIT- accuracy +/-1.5 %, so 2.955 to 3.045 V. RP2350 Table 1688 (DS p.1341, p.1342): VREG_AVDD and USB_OTP_VDD
  minimum 3.135 V. Between 2.955 and 3.135 V the MCU runs outside its specification with all enables still driven.
- Needs the human decision the file asks for; not closed by this audit.

**F8. Any MCU reset is a hard power cut of the Pi and of every other load.**
- Evidence: every enable is a GPIO with a pull-down (F-list above; `gpio_map.md` rule 1); DS p.540 / Table 1674: all GPIO return to
  high-impedance + pull-down on RUN low, brownout or debug reset.
- Effect: watchdog reboot, RUN button, supervisor trip or a firmware update over USB removes 5 V from a running Pi (no shutdown
  request is possible either, see F1) and drops the Starlink rail. This follows from the "OFF with a blank MCU" rule and may be
  intended, but nothing in these files says the reset case was weighed. If it is not wanted, the Pi enable needs a latch that only
  a deliberate MCU action clears (as the B4 ports already have).

**F9. Spare-output IMON source impedance is high for the RP2350 ADC.**
- Evidence: `B13_spares.yaml` lines 38 to 44: 26.7 k + 1 k into the ADC pin.
- Datasheet: RP2350 Table 1685 (DS p.1339): "ADC Input Impedance ... minimum 100 kohm". 27.7 k against 100 k reads up to 22 % low
  in the worst case; the 100 nF helps the sampling charge, not a resistive load. SL_IMON (5.3 k) is up to 5 % low, SL_VOUT_SENSE
  (0.9 k) under 1 %.
- Should be: a lower R(IMON) (TPS1663 allows >= 1 k, p.7) with the scale re-computed, or calibrate per board and say so.

**F10. With the input switch on and the boost not running, the Starlink output carries battery voltage through the QH body diode.**
- Evidence: `B12_starlink.yaml` line 203 ("Bus voltage minus a diode drop while the switch is on and the boost off").
- SPEC 1.1: the Starlink Mini accepts 12 to 48 V, so it can start and pull its full power (about 6 A at 10.5 V) through the body
  diode of Q1204 (about 4 to 5 W in one 5 x 6 mm FET) if the boost is late, disabled, or in UVLO / thermal shutdown while
  SL_SW_EN stays high. LM5123 p.4: the pin table offers no load disconnect; hardware has no interlock between SL_PG and SL_SW_EN.
- Should be: stated as a firmware interlock with a time limit (switch off if SL_PG is not high within x ms), or an output
  disconnect. Not a netlist error.

**F11. PI_HEARTBEAT pull-down is weaker than the Pi's own pad pull.**
- Evidence: `B10_pi.yaml` line 94, 95 (R1014 100 k; the file marks it UNVERIFIED).
- rpi5.md / RP1 table: pad pull-up 37 to 86 kohm. If the chosen Pi GPIO resets with a pull-up, the MCU sees 3.3 V x 100 / (100 + 37
  to 86 + 1) = 1.76 to 2.39 V: high or undefined until Linux drives the pin. The per-pin default is NOT FOUND in the repo.
- Should be: 10 k or lower (also needed for F3), or a Pi GPIO proven to reset pulled down.

### LOW

**F12. Weak back-feed into a dead +3V3_AON from a USB-C powered Pi.** `B10_pi.yaml` lines 84 to 87: the isolator is enabled by PI_3V3
alone, so with the board's always-on rail dead and the Pi powered, the Pi's 1.8 k pull-ups reach R1011 / R1012 (10 k each to the
dead rail) through the switch: about 0.5 mA total into the rail, and the Pi's bus high level falls to about 2.8 V. The MCU pads are
fault tolerant up to 3.63 V at IOVDD = 0 (DS p.1332, p.1336), so nothing is damaged. The opposite case (Pi off, board on) is clean:
EN = 0, switch open (PCA9306 p.1), PI_SHDN is open-drain only, heartbeat and 3V3-present are inputs. No path puts more than
3.3 V on a Pi GPIO in either case. One firmware-only guard remains: if GPIO5 were ever driven push-pull high with the Pi off,
3.3 mA would flow into an unpowered Pi pad through R1015.

**F13. ADC_AVDD filter resistor R802 has no value** (`B08_mcu.yaml` line 49, "TBD ... 0R until calculated"). HW p.23 ties ADC_AVDD
straight to +3V3; DS p.402 asks only for 100 nF at the pin. 0 ohm is a valid value; the line must stop saying TBD before capture.

**F14. RSET is 49.9 ohm, just under the stated range.** `B12_starlink.yaml` line 25. LM74910 p.31: "The recommended range of RSET is
50 ohm to 100 ohm". With 1 % tolerance it can be 49.4 ohm. Use 51.1 ohm and re-run the three equations, or accept in DECISIONS.md.

**F15. Current-sense pin differential limit at a hard short could not be shown safe.** `B12_starlink.yaml` line 21 (2 mohm; TI's
example uses 1 mohm, p.26). LM74910 p.5: "ISCP, CS+ to CS-: -0.3 V to 0.3 V". 0.3 V across 2 mohm is 150 A; the fast trip takes
5 us (p.22). Whether a dead short behind the switch can exceed 150 A in that time depends on harness and battery impedance that
are not in these files. The optional CISCP / CCS+ deglitch capacitors of Figure 9-1 are not fitted.

**F16. Documents disagree on the PI_5V_PG pull-up.** `gpio_map.md` row GPIO8 says 10 k; `B10_pi.yaml` line 58 fits 100 k (TPS56837
p.15 recommends 100 k). The intent file is right; the map needs the correction. Same kind: `gpio_map.md` rows GPIO41 / 43 say INA181,
B04 uses an INA186; rule 3 still says the env switch "is not chosen yet"; `B16_env.yaml` header lines 27, 28 quote a GPIO32 wording
that is no longer in the map.

**F17. Test pads TP803 / TP804 are described as "spare GPIO31 / GPIO39"** (`B08_mcu.yaml` lines 82, 83, 286 to 288) but sit on
PORT1_ARM / PORT2_ARM, which are in use (B04 latch clocks, `gpio_map.md` rows 31, 39). Only the role text is wrong.

## What I could not check, and why

- **Parts with no datasheet in the repo** (`ds: MISSING` or TBD): USB-C receptacle J1801 and its CC resistors (R1801 / R1802 have no
  value), USBLC6-2SC6 pin numbers (D1801, D1401, D1601 are by function only), 2N7002 (Q1701: threshold at a 3.3 V gate and pin
  order), PESD5V0S1BL, the clamp Schottkys D1202 / D1203 / D1201 / D1301 / D1302 (forward drop must stay under 0.5 V at the fault
  current for the ADC clamps to meet IOVDD + 0.5 V), sense resistors R1201 / R1212, crystal ABM8-272-T3 and inductor
  AOTA-B201610S3R3-101-T (taken from HW p.8, p.14, p.23 only), MWSA1004S, C1403, all connectors (J1001, J1201, J1301, J1302, GH
  headers: pin 1 position and numbering), coin-cell holder, buttons, LEDs.
- **Discrete FET pin numbers**: the intent uses D / G / S names, so source / drain orientation was checked by name and body-diode
  direction only (all correct); the package pin numbers of BSC014N04LS, SQJA36EP and NTMFS5C670NL were not audited here.
- **Raspberry Pi 5 internals**: per-pin reset pull direction, the tolerance of the Pi's 3.3 V rail, the maximum 5 V input, and
  whether the header 5 V and the USB-C input are one node are not published (rpi5.md section 10). The back-power analysis for
  "Pi on USB-C, board 5 V off" therefore rests on the LM74700 blocking alone (checked: source on the buck side, EN on ANODE, so
  the controller is off and the body diode blocks).
- **Qwiic pin order on J1601** (GND, 3V3, SDA, SCL): no repo document states it.
- **CAT24C32 pins 2 to 8**: the datasheet prints only the SOIC outline with names by position (p.1); the numbers follow from
  position, as the intent file says.
- **Loop stability, thermal and layout statements** in the calcs were not re-derived; only the pin-level values listed under
  "Checks that passed" were re-computed.
- **TPS16630 unused OVP to ground**: the datasheet gives no instruction for an unused OVP pin (the file says so); 0 V is inside the
  0 to 4 V range (p.7) and below the 1.2 V trip, so it is accepted as an inference, not a datasheet rule.
- Blocks B01, B02, B03, B04, B07 were out of scope; they were read only where a shared net needed its other end (ADC sources,
  pull-ups, PORTn_ARM).
