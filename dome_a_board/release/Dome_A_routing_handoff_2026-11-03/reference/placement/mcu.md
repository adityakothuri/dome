# mcu sheet placement (checkpoint 3)

Region x 44-94, y 44-66 (board mm, y0 = rear, y66 = plug edge). Source: design/placement/mcu.yaml.
All parts on top except the 16 test points (bottom). Used courtyard box (top): x 44.1-93.3, y 44.2-65.9.

## Groups and why

- **Aux buck (LM5169P), top band y 44-53, x 57-93.** Input enters at top-left (D501 BAV23C at x 59,
  next to mppt/power_in), then R501 -> C502/C501 (1210, VIN pads on a common row y 48.1) -> C503 0603
  straddling U502 pins 1 (GND) / 2 (VIN), about 1.5 mm from the pins. U502 is turned 270 so VIN/EN/RT
  face the input and SW/BST/FB face right. C504 (BST) sits between pins 7/8; L501 is 3 mm from the SW
  pin; COUT C507/C508 at the L501 output on the far right. FB divider R507/R506 is at the FB pin, with
  the Type-3 ripple network (R505/C505/C506) between L501 and FB. EN/RT resistors (R502-R504) are at the
  left pin row. The SW node and inductor are about 30 mm from the MCU and the I2C pull-ups.
  Datasheet: LM5169 not in refs/; I followed the KiCad footprint pinout and docs/calcs/mcu.md.
- **MCU U501, left, x 48-55, y 48-53.** The control pins face the x 44 edge (starlink/witty) and the y 44
  line (mppt). C509 100 nF is at VDD/VSS pins 3/4 (~1.3 mm) and C510 4.7 uF next to it. C511 (NRST) is
  below-left. There is no crystal (HSI/LSI only). The pull-ups are in two rows above the MCU (I2C R508/R509,
  INA alerts R510/R511, SL_PGOOD R512, LT_I2C_EN R513 DNP, PI_ALIVE R522/R523). Below the MCU: R514
  (MPPT_STATUS), R519/R520 (UART TX / PI_ALERT).
- **SWD J503 (Tag-Connect, top, exempt from the THT rule)** is right of the MCU at (58.6, 50.4), next to
  SWDIO/SWCLK (pins 20/21). It is reachable from the top. Keep its leg holes clear on the bottom.
- **SUP_OK buffer (U507, C512, R515, R526)** is at the left edge, x 44-48, y 53-59, where SUP_OK enters.
- **Pi buffers** sit in a row directly behind J501 (y 52-59): U503 TCA9803 (above GH pins 2/3), U505
  LVC2T45 (RXD/GPIO27), U504 AXC4T774 (GPIO8/17/TXD/26), U506 1G07 + R521 (GPIO4, pin 11). Each buffer
  has its decoupling at its VCCA/VCCB pins. The A (Pi) sides face J501, so the Pi lines are 3-6 mm long.
- **Plug edge, y 59.4-66:** J504 Qwiic (x 46-54), with U510 USBLC6 directly behind it at 3 mm (DNP
  pull-ups R516/R517 alongside); J501 GH-12 (x 55-75); J502 PA-2 (x 78.5-84.5, rot 180, mating face +y,
  pads at y 57.7, pegs at y 59.8, all in the front pocket, >= 5.1 mm from the (89,61) boss). Q501 and
  R524/R525 are left of J502, and F501 PTC (VBUS feed) is to its right, above the boss.
- **Test points (bottom):** two rows at y 58.6 / 61.6, x 45-62.5, under J504/J501. This is outside the
  bottom gap pad (y 11-57), so they stay probe-able. Row 1: +3V3, GND, NRST, SWCLK, UART TX/RX, HB,
  SL_REQ. Row 2: I2C SDA/SCL, SUP_OK, SL_OFF, WP_OFF, PI_ALERT, PI_3V3. TP502 (AUX_VIN) is at (88, 51.5),
  right of the gap pad.

## Cross-region exits (board mm)

| Net | Exit | Toward |
|---|---|---|
| SUP_OK | R515 pad 1 (45.5, 57.4) -> x 44 | power_in / left |
| SL_PGOOD | R512 (49.9, 46.9) / U501 pin 2 (50.1, 49.5) -> x 44, y ~47-49 | starlink |
| INA2_ALERT | R511 (52.1, 46.9) -> x 44, y ~47 | starlink/witty |
| INA1_ALERT | R510 (54.3, 46.9) -> x 44 / y 44 | power_in |
| I2C_SDA / I2C_SCL | R508/R509 (52.1 / 54.3, 44.65) -> y 44 at x ~52-54 (mppt TCA9801) and x 44 at y ~45 | mppt, power_in, starlink |
| SL_OFF, WP_OFF | U501 pins 14/15 (53.5-54.0, 52-52.5) -> under the MCU -> x 44, y ~52-53 | starlink / witty_out |
| LT_I2C_EN | U501 pin 22 (53.5, 48.5) / R513 (55.5, 46.9) -> y 44 at x ~55 | mppt |
| MPPT_STATUS | U501 pin 7 (50.0, 52.0) / R514 -> y 44 at x ~48-50 (left of the MCU) | mppt |
| MPPT_TRIM | U501 pin 12 (52.5, 52.4) -> y 44 at x ~56-57 (between J503 and D501) | mppt |
| PV_POS / VBUS (aux) | D501 pads (58.6, 45.05) / (58.6, 46.95) -> y 44 at x ~58 | mppt / power_in |
| VBUS (LED ring) | F501 pad 1 (87.2, 55.0) -> y 44 at x ~88 | power_in |
| +3V3 | C507/C508 (90-92, 46) and the MCU; owned here, exits at y 44 near x 52 and x 44 | all sheets |

## Open items

- U503 (VSSOP-8 3x3, 0.65 mm pitch) and U505 (VSSOP-8 2.3x2, 0.5 mm pitch) each report 6 pad-to-pad
  clearance errors inside the footprint itself (0.15 mm vs the board's 0.2 mm). Placement can't fix
  this. It needs a footprint-level or net-class clearance rule (e.g. 0.15 mm for these pads).
