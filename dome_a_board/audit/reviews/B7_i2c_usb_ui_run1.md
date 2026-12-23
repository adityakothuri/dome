# B7 review, run 1: I2C, USB to the AudioMoth, UI, and the other rails

Reviewer: independent block reviewer (harsh audit), 18 Dec 2026.
Calcs: `audit/tools/calcs_B7.py`, run with `timeout 300 python3 audit/tools/calcs_B7.py`. Output lines are cited as [Cnn].
Datasheet pages are PDF pages, taken from the page markers in `refs/datasheets/txt/*.txt`.
"line N" means a line of the txt file.

## 1. Scope

Covered:
- Sub-netlist `audit/blocks/B7_i2c_usb_ui.txt`, plus the whole-board netlist `audit/blocks/ALL.txt` for every net that leaves the block.
- Schematic pages 2 (rail table), 15 (bank monitor), 16 (Pi supply / J1001) and 18 (AudioMoth + UI).
- `audit/raw/i2c_map.csv`, `power_pin_map.csv`, `erc.json` and `drc.json`.
- `out/HARNESS.md` and `out/PI_SOFTWARE.md`.
- `kicad/dome-a-core/dome-a-core.kicad_pcb`, read-only: stackup, USB traces, I2C trace lengths, footprint pads, zone fills.

Parts: U106 TCA9517A, U465 ADS1115, U501 INA237, U502 PAC1954, U1401 TPS2553, D1401 USBLC6-2SC6, Q1701 NX138BK, D1701–D1704 PESD5V0S1BL, J1401/J1402/J1701, R1701–R1703, R1401–R1404, C1403/C1404, and the J1001 GPIO lines.

Rails other than +5V_PI and the bank:
- PI_3V3 (from the Pi through J1001.11)
- CHG_REGN (the BQ25756 REGN LDO)
- AM_VBUS (TPS2553 output)
- the monitor supplies

Not covered:
- The BQ25756 itself (block B2) and the Starlink switch (block B5). Only their interface nets to this block are covered.
- The PV0 button and LED ring part: no datasheet is on file.
- The Pi 5 board schematic: not on file.

Env sensor: no env-sensor port exists on this board. No SHT*/ENV* parts or nets appear in `netlist.xml` or `bom.csv`, which is consistent with FACTS F7. `state/DECISIONS.md` line 316 moves the env sensor into the AudioMoth casing, on USB. Whether the owner expects a board port is an open question (section 6), not a design finding.

## 2. Rail table (other rails)

| Rail | Source | Loads (refs) | Current budget | Dissipation | Sequencing |
|---|---|---|---|---|---|
| PI_3V3 | Pi 5 3.3 V via J1001.11 (HARNESS.md). Off when the Pi halts with POWER_OFF_ON_HALT=1 (`docs_raspberry-pi_eeprom-bootloader.txt` l.62-71). | U106 VCCB + EN; U465 VDD + AIN3; U501 VS; U502 VDD + PWRDN; R416/R446 (NTC feeds); R1701 (LED ring); D1202 cathode (clamp); C155/C469/C502/C507; TP1003 [C97] | 21.1 mA normal; 41.7 mA with J1701.1 shorted [C36, C37]. Schematic p.2 assumes 0.05 A. The Pi 5 header 3V3 limit is not on file; CM5 regulator is 600 mA (`rpi5_cm5_datasheet.pdf` p.16) [C38]. | Negligible on board. R1701 is the hot spot on a short (B7-006). | Comes up with the Pi. Every I2C device on bus A is powered from it, so the monitors are never powered while the Pi is off (see section 4). |
| CHG_REGN | U101 REGN LDO, 4.8/5.0/5.2 V, current limit 70 mA min (`bq25756.pdf` p.11). On only with VAC > VAC_OK and charge enabled, or in reverse mode (p.21). Off in HIZ (p.22). | Gate drive via R127 to DRV_SUP; TS dividers R171/R119/R144/R146; R174/R175 (I2C pull-ups); R177/R178; U102/U104 VCC; U106 VCCA; C120/C139/C152/C154; TP105 | Static 4.0 mA worst [C48]. Gate drive 12.7 mA in buck mode, 25.3 mA in buck-boost [C49]. Worst total 29.4 mA against the 70 mA limit [C52]. | LDO 0.81 W worst in buck at 53.45 V [C50], 0.30 W in buck-boost [C52], against TI's 1 W limit (p.21). The designer's 4-FET bound gives 1.43 W [C53]. Table 6-1 (p.21-22) says only two FETs switch in buck mode. See B7-011. | Independent of the Pi. REGN rises at dawn or when the charger is enabled, and falls at dusk, in HIZ and possibly during MPPT sweeps. U106 joins and leaves bus A on its own as REGN crosses 0.8 V (B7-002). |
| AM_VBUS | U1401 TPS2553 from +5V_PI. EN = AM_EN (GPIO23); R1402 4.7 k keeps it off by default. | J1401.1 (AudioMoth via bulkhead); D1401.5; C1403 150 uF; C1404; R1404 4.7 k bleed; TP1401 | Current limit 448 to 562 mA over RILIM ±1 % [C55-C58]. AudioMoth draw is not on file (RISKS item 10). | U1401 43 mW at the limit [C59]. R1404 5.9 mW [C61]. | Off whenever the Pi is off or booting (pull-down). Bleed tau 0.85 s; about 2 s to reach 0.5 V [C60]. |
| AM_PI_VBUS | Pi USB-A VBUS, via J1402.1 | TP1402 only | none | none | Intentional: the AudioMoth is fed from U1401 so that the Pi can power-cycle it. No finding. |
| Monitor supplies | U465, U501 and U502 all on PI_3V3. U106 on PI_3V3 (B side) and CHG_REGN (A side). | (above) | U106 5 mA max (`tca9517a.pdf` p.7); INA237 1.1 mA (`ina237.pdf` p.6); PAC1954 0.535 mA (`pac195x.pdf` p.6); ADS1115 0.3 mA (`ads1115.pdf` p.6) [C30-C33] | negligible | ADS1115 needs about 50 us after VDD (`ads1115.pdf` p.37). PAC1954 needs 50 ms to first communication (`pac195x.pdf` p.6). Software must wait after Pi boot. Trivially met. |

GPIO drive budget: 9.2 mA total into the pull-downs, against 50 mA combined and 16 mA per pin (`rpi5_docs_gpio_header.txt` l.106) [C39]. OK.

## 3. Pin tables

### U106 TCA9517ADGKR (VSSOP-8). Source: `tca9517a.pdf` p.4 Table 4-1

| Pin | Datasheet name/function | Net | Datasheet requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | VCCA, A-side supply 0.9-5.5 V | CHG_REGN (4.8-5.2 V) | 0.9-5.5 V. VCCA is used only for the 0.3×VCCA reference and power-good; logic runs from VCCB. | OK (VCCA > VCCB is allowed: no ordering rule in the ROC). | p.4, p.5 ROC, p.2 l.75-76 |
| 2 | SCLA | CHG_SCL (R174 10 k to REGN; U101.1) | Pull-up to VCCA | OK | p.4 |
| 3 | SDAA | CHG_SDA (R175 10 k to REGN; U101.2) | Pull-up to VCCA | OK | p.4 |
| 4 | GND | GND | — | OK | p.4 |
| 5 | EN, active high, internal pull-up to VCCB | PI_3V3 (tied high) | EN should change state only when the bus is idle (p.12). Tied high, it never changes, but VCCA crossing 0.8 V has the same effect (p.16). | SUSPECT, see B7-002 | p.4, p.12, p.16 |
| 6 | SDAB | I2C_A_SDA | Pull-up to VCCB (Pi 1.8 k). B side must not face another buffer's B side or a rise-time accelerator. | OK: nothing else on bus A is a buffer. | p.2 l.71-74, p.4 |
| 7 | SCLB | I2C_A_SCL | same | OK | p.4 |
| 8 | VCCB, B-side and device supply 2.7-5.5 V | PI_3V3 | 2.7-5.5 V; 100 nF decoupling | OK: C155, 100 nF, about 1.2 mm from the pin (.kicad_pcb, C155 at 166.8, 25.21; U106 at 168.895, 23). C154 decouples VCCA. | p.5, p.16 |

### U465 ADS1115IDGSR (VSSOP-10 DGS). Source: `ads1115.pdf` p.3

| Pin | Name | Net | Requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | ADDR | GND | GND gives 1001000 = 0x48 | OK [C02] | p.20 Table 7-2 |
| 2 | ALERT/RDY | NC | Unused: leave unconnected or weak pull-up | OK | p.29 l.1913 |
| 3 | GND | GND | — | OK | p.3 |
| 4 | AIN0 | P1_NTC_ADC (R416 47 k from PI_3V3) | GND-0.3 to VDD+0.3; ±10 mA | OK: the source is PI_3V3, so it is 0 V when VDD is 0 V | p.4 |
| 5 | AIN1 | P2_NTC_ADC (R446 47 k from PI_3V3) | same | OK | p.4 |
| 6 | AIN2 | SL_IMON (R1208 4.7 k from SL_IS, R1212 1.3 k, D1202 to PI_3V3, C1204) | same | OK in normal operation (3.16 V max, designer calc `starlink_imon_v7.md`; BAT54 clamp). With PI_3V3 at 0 V and IS live, D1202 lets AIN2 sit one Schottky drop above VDD (above VDD+0.3). Current is at most (14.6-0.3)/4.7 k = 3.0 mA, under the 10 mA input-current rating. OK on the current clause; see section 4. | p.4; `bat54ht1g.pdf` p.2 |
| 7 | AIN3 | PI_3V3 | ≤ VDD+0.3 | OK (equal to VDD). Firmware must use FSR ±4.096 V. | p.4 |
| 8 | VDD | PI_3V3 | 2.0-5.5 V; 0.1 uF | OK: C469 about 1.4 mm from the pin | p.37 |
| 9 | SDA | I2C_A_SDA | VIL 0.3 VDD; abs max 5.5 V | OK [C17] | p.5 |
| 10 | SCL | I2C_A_SCL | same | OK | p.5 |

Footprint: TSSOP-10 3×3 P0.5. Pads 1.45 × 0.3 at a row pitch of 4.3, against TI's 4.4 (p.52). OK.

### U501 INA237AIDGSR (VSSOP-10). Source: `ina237.pdf` p.3

| Pin | Name | Net | Requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | A1 | GND | A1 = A0 = GND gives 0x40 | OK [C03] | p.18 Table 7-2 |
| 2 | A0 | GND | | OK | p.18 |
| 3 | ALERT | NC | May float if unused | OK | p.36 l.2053 |
| 4 | SDA | I2C_A_SDA | VIL 0.4 V max, VIH 1.2 V | WRONG on margin: see B7-003 [C14, C18, C19] | p.6 l.309-311 |
| 5 | SCL | I2C_A_SCL | same | WRONG on margin: B7-003 | p.6 |
| 6 | VS | PI_3V3 | 2.7-5.5 V, 0.1 uF | OK: C502 about 1.9 mm from the pin | p.3 |
| 7 | GND | GND | | OK | |
| 8 | VBUS | BAT_BANK | -0.3 to 85 V; valid with VS off | OK | p.3, p.12 l.608 |
| 9 | IN- | HUB_INN (R503 10 Ω to VBAT_SYS side) | CM -0.3 to 85 V, regardless of VS | OK | p.3, p.36 l.2015 |
| 10 | IN+ | HUB_INP (R502 10 Ω from BAT_BANK) | same; C501 100 nF differential filter | OK. Filter resistors are B-domain values; gain error is not assessed here. | p.3 |

### U502 PAC1954T-E/4MX (VQFN-16 + EP). Source: `pac195x.pdf` p.17 Table 3-1 (the -1 pinout per p.93)

| Pin | Name | Net | Requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | SLOW/ALERT1 (default SLOW input) | GND | Input; GND means normal sampling | OK. Firmware must not configure it as ALERT1 push-pull; it is open-drain (p.17). | p.17 |
| 2 | VDD | PI_3V3 | 2.7-5.5 V | OK: C507, about 3.3 mm from the part | p.6 |
| 3 | GND | GND | | OK | |
| 4 | SCL | I2C_A_SCL | VIL 0.8 V | OK [C16, C20] | p.7 |
| 5 | SDA | I2C_A_SDA | VIL 0.8 V; leakage ±0.5 uA powered or unpowered | OK | p.7 |
| 6 | ADDRSEL | GND | 0 Ω gives 0x10 | OK [C04] | p.34 Table 6-1 |
| 7/8 | SENSE3-/+ | P1_SNS_N/P | ≤ 40 V abs, 32 V safe; may come up before VDD | OK (pack voltages are block B3) | p.5, p.17 notes 3-4 |
| 9/10 | SENSE4-/+ | P2_SNS_N/P | same | OK | |
| 11/12 | SENSE1+/- | A1_SNS_P/N | same | OK | |
| 13/14 | SENSE2+/- | A2_SNS_P/N | same | OK | |
| 15 | GPIO/ALERT2 (default GPIO input, open-drain only) | GND | Input or open-drain | OK. The ERC warning (bidirectional pin on a power flag, `erc.json`) is benign. | p.17 |
| 16 | PWRDN, active low | PI_3V3 | VIH 1.3 V | OK: always on | p.7 |
| 17 | EP (not electrically connected) | GND | | OK | p.17 |

Footprint: EP 1.1 × 1.1 (datasheet 1.0-1.2, p.85). Pads 0.775 × 0.25 at ±1.4625 (land 0.30 × 0.80, C1 2.90, p.86). OK.

### U1401 TPS2553DBVR (SOT-23-6). Source: `tps2553.pdf` p.4

| Pin | Name | Net | Requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | IN | +5V_PI | ≤ 6.5 V recommended, 7 V abs; 0.1 uF close | OK: 5.245 V max (sheet 2). C1401 is 2.8 mm away. | p.5 |
| 2 | GND | GND | | OK | |
| 3 | EN (active high) | AM_EN (GPIO23, R1402 4.7 k pull-down) | VIH 1.1 V, VIL 0.66 V | OK; defaults off | p.5 |
| 4 | /FAULT (open drain) | NC | Optional | OK electrically; NIT B7-008 | p.4 |
| 5 | ILIM | R1401 52.3 k 1 % | 15-232 k | OK: 448-562 mA [C55-C58] | p.5, p.16-17 |
| 6 | OUT | AM_VBUS | | OK | p.4 |

### D1401 USBLC6-2SC6 (SOT-23-6). Source: `usblc6-2.pdf` p.1

| Pin | Name | Net | Requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | I/O1 | AM_DP | Line routed through I/O1 pins 1 → 6, with short tracks | Netlist OK. LAYOUT WRONG: D+ diode on a 2.8 mm stub, pins 1 and 6 dead-ended (B7-001) [C75] | p.1, p.4-5 |
| 2 | GND | GND | Short to the plane | OK: about 1.2 mm to a GND via | p.5 |
| 3 | I/O2 | AM_DM | same as I/O1 | Netlist OK. LAYOUT WRONG: D- diode on a 16.9 mm stub hanging off the Pi-side connector (B7-001) [C76] | p.4-5 |
| 4 | I/O2 | AM_DM | | as pin 3 | |
| 5 | VBUS | AM_VBUS | VRM 5.25 V | OK: 5.245 V max, margin 0 V [C73]; VBR 6 V min (p.2) | p.2 |
| 6 | I/O1 | AM_DP | | as pin 1 | |

### Q1701 NX138BKVL (SOT-23). Source: `nx138bk.pdf` p.2

| Pin | Name | Net | Requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | G | BTN_LED (GPIO13, R1703 2.2 k pull-down) | VGS(th) 0.5-1.5 V | OK: off state 0.19 V [C67]; on at 2.9 V or more [C68] | p.7 |
| 2 | S | GND | | OK | |
| 3 | D | UI_LED_D (R1702 0R to UI_LED_K) | RDS(on) 5 Ω max at 2.5 V | OK: 14 mA max | p.7 |

### D1701-D1704 PESD5V0S1BL (SOD882, bidirectional). Source: `pesd5v0s1bl.pdf` p.2 Table 2

| Ref | Pin 1 net | Pin 2 net | Requires | Verdict |
|---|---|---|---|---|
| D1701 | PWRBTN_A | GND | VRWM 5 V (p.4) | UNVERIFIABLE: J2 pad voltage not published (B7-007) |
| D1702 | UI_LED_K | GND | | OK: ≤ 3.465 V [C70] |
| D1703 | UI_LED_A | GND | | OK: ≤ 3.465 V [C69] |
| D1704 | PWRBTN_B | GND | | UNVERIFIABLE (B7-007) |

## 4. Back-powering, I2C map, levels (worked checks)

### Back-powering with the Pi off (PI_3V3 = 0 V)
- **J1001 GPIO lines** [C86-C96]. Every line has only pull-downs and FET gates on the board side:
  - LM74800 EN input current 200 nA max (`lm7480-q1.pdf` p.5).
  - No board source drives a Pi GPIO.
  - SL_SW_EN reaches SL_DEN_HOLD only through D1205, in the forward direction from the GPIO, so the hold capacitor cannot drive the GPIO back.
  - OK.
- **I2C_A_SDA/SCL.** The only board-side pull-ups are the Pi's own; all devices are on PI_3V3. U106 B pins are high-Z when unpowered and tolerate 5.5 V with VCCA and/or VCCB at 0 V (`tca9517a.pdf` p.1, p.11).
  - With REGN up and PI_3V3 at 0 V, U106 output drivers stay off (VCCB < 2.5 V, p.16).
  - VCCA-to-VCCB leakage inside U106 is not specified: UNKNOWN.
  - Bench test BT-4.
- **U465, U501, U502 with PI_3V3 off:**
  - INA237 inputs are rated 0-85 V with or without VS (`ina237.pdf` p.12, p.36).
  - PAC1954 SENSE pins may be live before VDD (`pac195x.pdf` p.17 note 3); digital leakage is ±0.5 uA unpowered (p.7).
  - ADS1115 AIN0/AIN1 are fed from PI_3V3, so they are 0 V.
  - ADS1115 AIN2 is 0 V unless BTG7016A IS sources current. IS is high-Z with DEN low (`btg7016a-1epw.pdf` p.57). DEN is held by D1205/C1212 for a while after SL_SW_EN drops.
  - Worst case, IS at VS 14.6 V into R1208 4.7 k: 3.0 mA through D1202 into the dead PI_3V3 rail. That is under the ADS1115 10 mA input rule (`ads1115.pdf` p.4), but it is a small back-feed of PI_3V3. Duration is set by the SL_DEN_HOLD RC (block B5). UNKNOWN whether IS sources current with IN low and DEN high. No finding; bench test BT-5.
- **USB.** With U1401 off, AM_VBUS is 0 V. The USBLC6 upper diodes would let a driven D+/D- feed AM_VBUS, but the host drives the lines only during a session, and the device drops off when VBUS goes. Negligible.
- **PWRBTN_A/B.** They carry only the Pi's own J2 pad potentials. The board adds just the ESD diodes (leakage 100 nA max at 5 V, `pesd5v0s1bl.pdf` p.4). See B7-007.

### I2C address map [C01-C08]

| Bus | Addr | Device | Strap | Source |
|---|---|---|---|---|
| A (Pi GPIO2/3, RP1 i2c1, 100 kHz default) | 0x10 | U502 PAC1954 | ADDRSEL = GND | `pac195x.pdf` p.34 |
| A | 0x40 | U501 INA237 | A1 = A0 = GND | `ina237.pdf` p.18 |
| A | 0x48 | U465 ADS1115 | ADDR = GND | `ads1115.pdf` p.20 |
| A, behind U106 (only while REGN is up) | 0x6B | U101 BQ25756 | fixed | `bq25756.pdf` p.35 |

- No collision.
- The Pi device tree puts no child device on i2c_arm (`refs/web/rpi/linux_rpi-6.12.y_bcm2712-rpi.dtsi` l.427-432). The Pi 5 board schematic is not on file, so "nothing else on GPIO2/3" is UNVERIFIED beyond the dtsi.
- The ADS1115 also answers general call (p.20): firmware must not issue general-call reset expecting only one device.

### Pull-ups, one place per segment
- **Segment B (bus A).** Only the Pi's fixed 1.8 k to 3.3 V on each line (`rpi5_docs_gpio_header.txt` l.99). There is no board pull-up on I2C_A (ALL.txt [C93, C94]). OK.
- **Segment A (charger).** Only R174/R175 10 k to CHG_REGN. OK.
- **Rise time.**
  - Bus A is about 110 pF (255 mm of board trace, 7-9 vias, four device pins, the 100 mm harness, the Pi side, all with assumed margins): 167-169 ns against 300 ns [C24-C27].
  - The 1.8 k pull-up sits inside the 1022-3196 Ω window [C25].
  - CHG side: 214-221 ns [C28, C29].
  - The Pi default is 100 kHz (dtsi l.431), where the standard-mode limit is 1000 ns, so the margin is larger still.
  - OK.

### Levels
- **A side.** VIH 0.7 × VCCA = 3.36-3.64 V (`tca9517a.pdf` p.5); a 10 k pull-up to REGN gives a full REGN high. A-side buffered low is 0.2 V max (p.7), against BQ25756 VIL 0.4 V max (`bq25756.pdf` p.13). OK.
  - Orientation is correct. The other way round, the B-side buffered low of 0.45-0.6 V would fail the BQ25756 VIL of 0.4 V.
- **B side.** See B7-003.
- **5 V tolerance.** Nothing above 3.465 V reaches a Pi GPIO.
  - CHG_REGN (5.2 V) is isolated by U106.
  - GPIO lines see only pull-downs and gates.
  - PWRBTN is not a GPIO.
  - OK.

## 5. Findings

### B7-001 MAJOR: D1401 USB ESD diodes are not flow-through; the D- diode hangs on a 16.9 mm stub off the Pi-side connector
- **Block/sheet/refs:** B7, sheet 18. D1401, J1401 (bulkhead side), J1402 (Pi side). Nets AM_DP, AM_DM.
- **Fact:**
  - Schematic p.18 note 8 says D1401 sits "at J1401 like ST Figure 14 … route the line through both pins, no stub".
  - ST says the tracks from data line to I/O pins and from GND to the GND pin "must be as short as possible". Their worked example shows 6 nH of track adding 144 V to the clamp voltage at IEC 61000-4-2 (`usblc6-2.pdf` p.4-5, l.192-265).
  - From the .kicad_pcb [C75, C76]:
    - **AM_DM:** main path J1401.2 → J1402.2 is 16.33 mm. A separate 16.94 mm branch leaves the J1402.2 pad and dead-ends on D1401 pins 3 → 4. Along copper, the nearest D- diode pin is 31.0 mm from the bulkhead pad and 14.7 mm from the Pi pad.
    - **AM_DP:** main path 18.12 mm, with a 2.83 mm branch that dead-ends on pins 1 → 6. The nearest pin is 8.0 mm from the bulkhead pad.
  - All F.Cu, 0.15 mm wide.
- **Conclusion:** An ESD strike on the bulkhead D- line (an outdoor, user-touched IP67 connector) reaches the Pi 5 USB pin over 16.3 mm of trace before it can reach the clamp, which sits a further 14.7 mm along a branch. The USBLC6 cannot clamp the D- line ahead of the Pi; its clamp voltage at the Pi pin is set by about 15-30 mm of trace inductance, against ST's 10 mm/6 nH bad example. D+ is degraded less (an 8 mm path to the diode). This breaks the designer's own note 8 and the datasheet layout rule. It may pass on the bench and fail with a field ESD event, damaging the Pi's USB port.
- **Unknown:**
  - The Pi 5's own ESD protection on the USB-A data pins (no Pi schematic on file).
  - The real inductance (the "~1 nH/mm" in [C85] is a rule of thumb, ASSUMED).
- **Evidence:** [C74-C76, C85]; `usblc6-2.pdf` p.4-5; schematic p.18 note 8; .kicad_pcb positions J1401 (37.1, 112.3), D1401 (44.25, 111.05) rot 90, J1402 (52.65, 112.3).
- **Fix:** Reroute both lines flow-through, with no stubs:
  - J1401.2 → D1401.3 → D1401.4 → J1402.2.
  - J1401.3 → D1401.1 → D1401.6 → J1402.3.
  - Move D1401 to within about 3 mm of J1401, with its pin 2 GND via at the pad.
  - Combine with B7-004's impedance fix.
- **Bench test that proves the fix:**
  1. Visual and DRC check of the rerouted copper: each line enters one I/O pin and leaves the paired pin.
  2. IEC 61000-4-2 ±8 kV contact discharge on the J1401 D+/D- pins, with the Pi and AudioMoth connected and running (10 pulses each polarity).
  3. Afterwards the AudioMoth re-enumerates and `lsusb`/`dmesg` show no port errors.

### B7-002 MAJOR: U106 connects and disconnects the charger segment at every REGN edge, with no bus-idle guarantee and no bus-recovery rule
- **Block/sheet/refs:** B7, sheets 6 and 16. U106, U101, CHG_REGN, I2C_A_SDA/SCL, out/PI_SOFTWARE.md.
- **Fact:**
  - U106 EN is tied to PI_3V3 and VCCA to CHG_REGN [netlist pin table].
  - TI: "EN should change state only when the global bus and repeater port are in an idle state" (`tca9517a.pdf` p.12). The drivers stay off until VCCA > 0.8 V and VCCB > 2.5 V (p.16), so a VCCA edge connects or disconnects the A side just as EN would.
  - REGN switches on only with VAC > VAC_OK and charge enabled, and switches off in HIZ (`bq25756.pdf` p.21-22). A full MPPT sweep "momentarily enters HIZ mode" (p.29), and PI_SOFTWARE.md section 3 requires EN_MPPT = 1.
  - PI_SOFTWARE.md has no rule for a stuck bus, a NACK at 0x6B, or nine-clock bus recovery.
- **Conclusion:**
  - REGN rises and falls at dawn, at dusk, under cloud dips at VAC_OK, and (UNKNOWN) on MPPT sweeps, all asynchronously to Pi traffic.
  - If the edge lands mid-byte, the A or B side can be left with SDA held low by a slave that saw half a transfer. That stalls bus A: the INA237, PAC1954 and ADS1115 the low-voltage policy and the dock NTC checks depend on (PI_SOFTWARE.md sections 4-5).
  - With the bus stuck and no recovery rule, the Pi loses bank voltage and NTC readings until a reboot.
  - Works on the bench, fails in the field.
- **Unknown:**
  - Whether REGN actually dips during an MPPT sweep. TI does not say if HIZ during a sweep turns REGN off; p.22 says HIZ disables REGN.
  - How often REGN edges hit traffic.
- **Evidence:** `tca9517a.pdf` p.12, p.16; `bq25756.pdf` p.21, p.22, p.29; out/PI_SOFTWARE.md sections 3-5. The designer lists the same open item as RISKS M4(c) (`state/RISKS.md` l.252), read after this finding was formed. A listed risk is not a mitigation.
- **Fix (minimum, software):** Add to PI_SOFTWARE.md and the I2C driver:
  - Treat NACK at 0x6B as "charger asleep" (normal).
  - On any timeout or SDA held low, do bus recovery: up to 9 SCL pulses via GPIO bit-bang, then STOP, then re-init all three monitors.
  - Read every monitor register twice, or check it for plausibility.
- **Fix (better, hardware):** Replace U106 with a hot-swap buffer that has stuck-bus recovery and connects only on idle. TCA4307 is in refs; its levels against the BQ25756 VIL of 0.4 V must be checked first. Alternatively, gate EN from a spare Pi GPIO so firmware connects the charger only when the bus is idle, and debounce REGN.
- **Bench test that proves the fix:**
  1. Loop i2c reads of 0x10/0x40/0x48/0x6B at 100 kHz.
  2. Meanwhile, toggle the PV input across VAC_OK with a programmable supply, 1000 cycles at random phase.
  3. Log stuck-bus events: zero unrecovered hangs, and every hang recovered within 100 ms.
  4. Repeat with MPPT enabled, and scope REGN during a sweep.

### B7-003 MAJOR: Bus-A low levels are out of spec on paper for the INA237 and leave no guaranteed margin at U106's B-side contention threshold
- **Block/sheet/refs:** B7, sheets 15 and 16. U501, U106, J1001 harness, Pi GPIO2/3.
- **Fact:**
  - INA237 VIL is 0.4 V max (`ina237.pdf` p.6 l.309-311).
  - Pi (RP1) VOL is 0.4 V max (`rpi5_cm5_datasheet.pdf` p.26 Table 8). Sink current here is 2.03 mA [C09-C10].
  - The ground offset between the Pi and the board at 5 A Pi return through six 22 AWG × 100 mm paths plus Micro-Fit contacts is 39 mV [C11-C12]. The contact values are 20 mΩ max from `molex_ps-43045-001` p.13; the Pi-end contact is ASSUMED.
  - U106 B-side buffered low is 0.45/0.52/0.60 V (`tca9517a.pdf` p.7).
  - U106 B-side VILC is 0.45 V and that value is typical only (p.7). TI requires every B-side device to pull below it (p.14).
- **Conclusion:**
  1. A Pi-driven low reaches U501 at up to 0.439 V, against a VIL of 0.40 V: −39 mV [C13-C14]. Even with zero offset the margin is 0 mV [C18].
  2. When the BQ25756 drives a low through U106, U501 sees 0.45-0.60 V, above its VIL, so it never sees that low [C19]. A misread START/STOP by U501 during charger reads is therefore possible.
  3. A Pi low of 0.439 V against U106's typical-only 0.45 V VILC: +11 mV with nothing guaranteed [C15]. Under heavy Pi load, writes to the charger can fail to propagate.
  - Works on the bench (typical VOL is far lower), but is out of spec by datasheet limits.
- **Unknown:**
  - The Pi 5 header GPIO VOL at 2 mA (only the CM5 limit is on file).
  - The Pi-end contact resistance.
  - INA237 hysteresis.
- **Evidence:** [C09-C19]; `ina237.pdf` p.6; `tca9517a.pdf` p.7, p.14; `rpi5_cm5_datasheet.pdf` p.26; `out/HARNESS.md` (100 mm, 22 AWG, six GND circuits). RISKS M4(a)(b) lists (1) and (3) (read after the finding).
- **Fix:** Either replace U501 with a bank monitor whose VIL is at least 0.6 V, or keep the INA237 and move the charger off bus A: put U106 on a second Pi I2C bus (for example i2c3 on GPIO6/7, if free), so bus A has no buffered lows. U501 cannot go on U106's A side, because that side is REGN-powered and dark at night. In either case, add no board pull-up on bus A: it would raise the sink current and the Pi VOL. Confirm the real Pi VOL with BT-7.
- **Bench test that proves the fix:**
  1. Run the Pi at a 5 A load (stress-ng plus NVMe).
  2. Scope I2C_A_SDA at U501 pin 4 against board GND.
  3. Measure the low level during Pi-driven and U106-driven lows.
  4. Pass: every low is ≤ 0.35 V at U501, and 10^6 transactions to 0x40 and 0x6B complete with zero CRC or plausibility errors.

### B7-004 MINOR: AM_DP/AM_DM are not a 90 Ω pair: about 136 Ω differential, 1.78 mm mismatch, 16.9 mm stub
- **Block/sheet/refs:** B7, sheet 18. AM_DP, AM_DM, J1401, J1402.
- **Fact:**
  - Both lines are 0.15 mm on F.Cu over the In1 GND plane (zone fill check: GND under every sampled point).
  - Stackup: h 0.2104 mm, er 4.4, t 0.07 mm.
  - Closest edge gap is 1.13 mm. Single-ended Z0 ≈ 68 Ω; Zdiff ≈ 136 Ω (IPC-2141 approximation) [C78].
  - Main-path mismatch is 1.78 mm (≈ 10 ps), against Raspberry Pi's 0.15 mm P/N match guideline [C77].
  - D- also carries a 16.9 mm dead-end stub [C76].
  - Schematic p.18 note 8 asks for a 90 Ω differential pair.
- **Conclusion:** The board violates its own note. For a full-speed (12 Mb/s) device it is harmless. For high speed (480 Mb/s), the stub (about 94 ps one-way) and the 136 Ω section cause reflections. The GH discrete-wire harnesses on both sides are uncontrolled anyway.
- **Unknown:** The AudioMoth USB speed (NOT ON FILE). If it is full-speed, this drops to NIT.
- **Evidence:** [C75-C84]; .kicad_pcb stackup and segments; `rpi5_cm5_datasheet.pdf` p.24 §4.2.2.
- **Fix:** Reroute as a coupled pair, about w 0.25 / s 0.20 mm on F.Cu (≈ 90 Ω by IPC-2141 [C82]; confirm with the JLC impedance calculator for this stackup). Match to within 0.15 mm, with flow-through ESD (B7-001).
- **Bench test that proves the fix:** Enumerate the AudioMoth and record its negotiated speed (`lsusb -t`). If it is high speed, run a 1 h bulk transfer of recordings with zero USB errors in dmesg. Optionally TDR the pair on a bare board.

### B7-005 MINOR: Two DRC hole-to-hole violations of the JLC rule in this block (I2C_A vias 0.450 mm, BTN_LED vias 0.493 mm, min 0.5 mm)
- **Block/sheet/refs:** B7 layout. I2C_A_SCL/I2C_A_SDA vias at (167.983, 23.325) and (167.993, 22.675). BTN_LED vias at (49.08, 30.33) and (49.56, 29.83).
- **Fact:** `audit/raw/drc.json`: "Drilled hole too close to other hole (rule 'Copper jlc: hole to hole' min 0.5000 mm; actual 0.4501 mm)" and "… actual 0.4931 mm". There is also a silk overlap between U106 and C154.
- **Conclusion:** These are warnings against the fab's own rule. The project rule is "never waive ERC/DRC", so they must be fixed. Drill breakout between adjacent I2C vias can short SDA to SCL.
- **Unknown:** Whether JLC would accept them.
- **Evidence:** `audit/raw/drc.json`.
- **Fix:** Spread each via pair to at least 0.5 mm hole-to-hole (move one via by ≥ 0.06 mm), then rerun DRC.
- **Bench test that proves the fix:** DRC clean. On the bare board, check SDA-to-SCL and BTN_LED isolation with a meter (> 10 MΩ).

### B7-006 MINOR: LED ring drive is unverified against the PV0 LED, and R1701 overloads on a harness short
- **Block/sheet/refs:** B7, sheet 18. R1701 100R 0603, Q1701, J1701.1/2.
- **Fact:**
  - The PV0 button datasheet is not in refs. The LED VF values (2.8 V for B/G/W, 1.8 V for R/Y/O at 20 mA) come only from DECISIONS D-089d.
  - LED current would be 12.6-14.2 mA for red and 3.2-4.7 mA for white [C62-C65].
  - With J1701.1 shorted to GND, R1701 dissipates 121 mW [C66]. The 0603WAF rating is not on file (typically 0.1 W at 70 °C, ASSUMED). Box air is 70 °C (sheet 18 note 7).
- **Conclusion:** A white or blue ring will be dim (about 4 mA). A harness short overloads R1701 by about 20 % at 70 °C. The resistor is only a fuse in the PI_3V3 path, so the Pi 3V3 survives (41.7 mA) [C37].
- **Unknown:** The PV0 LED colour, VF and max IF; the R1701 power rating.
- **Evidence:** [C62-C66]; `state/DECISIONS.md` l.763.
- **Fix:** Get the PV0 datasheet into refs. Size R1701 for the chosen colour. Use a 0805 (≥ 0.125 W) or a 1206 part so a short is survivable.
- **Bench test that proves the fix:** With the chosen ring, measure the LED current and brightness. Short J1701.1 to GND for 10 min at 70 °C; R1701 stays under its rated temperature (thermocouple) and still measures within 1 %.

### B7-007 MINOR: PWRBTN_A/B: Pi J2 pad voltages are unpublished, so the PESD5V0S1BL rating is unverifiable; long unscreened lines can false-trigger a shutdown
- **Block/sheet/refs:** B7, sheets 16 and 18. D1701, D1704, PWRBTN_A/B, J1001.14/15, J1701.3/4.
- **Fact:**
  - Raspberry Pi documents only "a Normally Open momentary switch bridging the two pads" (`rpi5_docs_power_button.txt` l.31). No pad voltage or current is published.
  - The diodes have VRWM 5 V, leakage 100 nA max and Cd 35-45 pF (`pesd5v0s1bl.pdf` p.4).
  - The board traces are 118 mm (A) and 187 mm (B, mostly In2), plus the harness and the button lead.
  - A short press shuts the Pi down. With POWER_OFF_ON_HALT=1 and no wake alarm, nothing restarts it (PI_SOFTWARE.md section 2).
- **Conclusion:** The pad voltage could exceed 5 V (unlikely) or one pad could be a high-impedance node sensitive to 90 pF plus leakage. Both are unverifiable. A coupled glitch that looks like a press halts the station.
- **Unknown:** The J2 pad voltages, source impedance and debounce.
- **Evidence:** [C71]; `rpi5_docs_power_button.txt` l.31; .kicad_pcb lengths.
- **Fix:** Measure the J2 pads before order. If either pad exceeds 3.6 V or has an impedance above 100 kΩ, change the ESD part or add series R. Keep the routing as is otherwise.
- **Bench test that proves the fix:**
  1. Measure the J2 pad open-circuit voltage and short-circuit current on a Pi 5 with a DMM.
  2. With the board fitted, run 1 h next to the dock switching and the Starlink on, plus ±8 kV ESD on the button bezel.
  3. Pass: zero spurious shutdowns.

### B7-008 NIT: U1401 /FAULT is unconnected
- **Fact:** U1401.4 is NC [netlist]. The open-drain fault output is optional (`tps2553.pdf` p.4).
- **Conclusion:** Software cannot tell an AudioMoth overcurrent from a USB disconnect.
- **Unknown:** None.
- **Evidence:** B7 netlist.
- **Fix:** Optional. Route /FAULT to a spare GPIO with a 10 k pull-up to PI_3V3, or accept.
- **Bench test:** Short AM_VBUS through 5 Ω; scope that the current limits and that /FAULT (if routed) asserts.

### B7-009 NIT: An AudioMoth power cycle needs about 2 s off; there is no software rule
- **Fact:** R1404 4.7 k with C1403 150 uF (+20 %) gives tau 0.85 s; AM_VBUS reaches 0.5 V after about 2.0 s [C60]. PI_SOFTWARE.md has no AudioMoth power-cycle timing.
- **Conclusion:** A quick AM_EN toggle will not reset a hung AudioMoth.
- **Unknown:** The AudioMoth brown-out threshold.
- **Evidence:** [C60].
- **Fix:** Add a rule to PI_SOFTWARE.md: AM_EN low for at least 3 s.
- **Bench test:** Scope AM_VBUS after AM_EN falls; confirm the AudioMoth re-enumerates after a 3 s off-time.

### B7-010 NIT: No test pads on I2C_A or CHG_SDA/SCL
- **Fact:**
  - I2C_A_SDA/SCL have no TP [C93-C94]; they are reachable only at J1001.2/3 (Micro-Fit) or the device pins.
  - CHG_SDA/SCL have no TP; they are reachable only at the R174/R175 0402 pads.
  - Other rails have TPs (TP1003, TP105, TP1401-1403).
- **Conclusion:** Debugging B7-002 and B7-003 on the bench needs scope access to both segments.
- **Unknown:** None.
- **Evidence:** ALL.txt.
- **Fix:** Add four TPs: I2C_A_SDA, I2C_A_SCL, CHG_SDA, CHG_SCL.
- **Bench test:** Scope both segments at the TPs.

### B7-011 NIT: The designer's REGN dissipation calc counts four switching FETs; TI Table 6-1 says two switch in buck mode
- **Fact:**
  - `state/calcs/charger_bq25756.md` l.217 has the REGN gate-drive budget over 1 W by up to 12 % (four FETs, 80 nC, 288 kHz, 52-53.45 V).
  - Table 6-1 (`bq25756.pdf` p.21-22): in buck mode only the buck HS and LS FETs switch, and the boost HS FET is on.
  - This audit's estimate is 0.81 W worst in buck at 53.45 V [C50]. Buck-boost occurs only with VAC near VBAT: 0.30 W [C52].
- **Conclusion:** The real worst case is below 1 W, but only by about 19 %, and that rests on Qg at 5 V VGS (ASSUMED 1.1 × the 4.5 V value; `bsc070n10ls5.pdf` p.4). The designer's document overstates the problem and has no closure.
- **Unknown:** Qg at 5 V; REGN-pin thermal behaviour (block B2).
- **Evidence:** [C49-C53].
- **Fix:** Correct the calc and pass it to block B2 for closure.
- **Bench test:** At VAC 53 V, max fsw and full charge current, measure the current into R127 (voltage across the 10 Ω) and the U101 case temperature.

### Checked and clean (no finding)
- Address map: no collision [C06].
- Pull-ups: one set per segment.
- Rise times [C24-C29].
- A-side levels.
- 5 V tolerance of the Pi GPIOs.
- GPIO drive budget [C39].
- PI_3V3 and CHG_REGN budgets [C36-C38, C48-C52].
- TPS2553 limit [C55-C59] and EN default.
- USBLC6 pin mapping and VBUS rating [C73].
- Q1701 drive and off state [C67-C68].
- UI_LED ESD ratings [C69-C70].
- U465/U501/U502 decoupling within about 3 mm; U465/U501/U502 footprints.
- PAC1954 SLOW/GPIO tie-offs.
- AM_PI_VBUS to TP only (intentional).
- Env-sensor port absent (FACTS F7).

## 6. Coverage against the error classes

| Class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | Every pin of U106, U465, U501, U502, U1401, D1401, Q1701 and D1701-4 checked against the datasheet pinout. |
| Wrong footprint/package | PARTIAL | Pad geometry checked for U465, U501 and U502 against the vendor land patterns. U106 VSSOP-8, U1401/D1401 SOT-23-6, Q1701 SOT-23 and D170x SOD882 checked by name and pin order only. JST GH footprints not checked against the JST drawing. |
| Voltage domain mismatch | COVERED | Pi 3.3 V vs REGN 5 V isolated by U106; levels in B7-003. |
| Absolute-max violation | COVERED | AIN, VBUS, SENSE, ESD VRWM, TPS2553 IN. PWRBTN is unverifiable (B7-007). |
| Missing pull-up/pull-down | COVERED | I2C, EN lines, BTN_LED, AM_EN. |
| Wrong power-up default | COVERED | AM off, LED off, U106 EN high, PAC1954 PWRDN high. |
| Sequencing | PARTIAL | REGN vs PI_3V3 covered (B7-002). Starlink IS hold window vs PI_3V3 off depends on block B5 values (UNKNOWN). |
| Back-powering | PARTIAL | All J1001 lines and I2C covered. U106 internal VCCA→VCCB leakage and BTG7016A IS with DEN held are UNKNOWN. |
| Current/thermal overload | COVERED | TPS2553, R1701, REGN LDO, Q1701. |
| Missing protection | COVERED | ESD on USB/UI. Layout defect in B7-001. |
| Power budget overrun | PARTIAL | Pi 5 header 3V3 capacity not on file. |
| I2C address collision | PARTIAL | Board devices covered; Pi-board devices only via the dtsi. |
| Connector mirror | PARTIAL | J1401/J1402/J1701/J1001 numbering matches out/HARNESS.md. The Pi USB-A-to-GH lead, the bulkhead pinout and the PV0 button pinout are off-board and not on file. |
| Mechanical mismatch | BLIND | J1701 to the PV0 button lead; GH harness retention; bulkhead. No drawings in this block's scope. |
| Missing test access | COVERED | B7-010. |

## 7. Bench tests for BLIND and PARTIAL items

| ID | Item | Test |
|---|---|---|
| BT-1 | Mechanical: J1701, J1401, J1402 | Fit the real PV0 button harness and the USB-A-to-GH lead. Ring out every pin from the button and the Pi USB-A plug to the board pads. Confirm latch engagement with a 10 N pull. |
| BT-2 | Pi 5 3V3 capacity | Load J1001.11 with 100 mA extra for 1 h at 70 °C ambient. PI_3V3 stays ≥ 3.2 V and the Pi stays up. |
| BT-3 | Pi-board I2C devices | On a bare Pi 5 with nothing on the header, run `i2cdetect -y 1`. Pass: no devices respond. |
| BT-4 | U106 back-feed | Pi unplugged, PV on (REGN up). Measure PI_3V3 at TP1003 (must be < 0.1 V) and the current into U106.8. |
| BT-5 | Starlink IS back-feed | Pi halted (PI_3V3 off) while the Starlink runs. Scope SL_IMON and PI_3V3 through the DEN hold window. Pass: PI_3V3 < 0.3 V, AIN2 current < 10 mA. |
| BT-6 | Footprints (GH, SOT-23-6, SOD882) | Solder-paste inspection on the first article: no tombstoning or bridging on D170x or D1401. X-ray of the U502 EP. |
| BT-7 | Pi GPIO VOL at 2 mA | Measure GPIO2/3 VOL with the 1.8 k pull-up and the board connected, at a 5 A Pi load (feeds B7-003). |

## 8. Open questions for the owner (not design findings)
1. **Env sensor.** It is now planned inside the AudioMoth casing on USB (DECISIONS l.316). That needs a hub or a second lead, and it would share the 448 mA minimum limit and the single GH USB lead. There is no board port (FACTS F7). Confirm this is acceptable.
2. **AudioMoth.** Its USB speed and peak current are NOT ON FILE. They decide B7-004's severity and whether 448 mA is enough.
3. **AudioMoth power while the Pi is halted.** AM_VBUS is off whenever the Pi is off. Should the AudioMoth keep recording on its own batteries?
