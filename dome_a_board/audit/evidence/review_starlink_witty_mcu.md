# Pin-by-pin audit: starlink, witty_out, mcu sheets (+ sensor breakout)

Date 2026-11-03. Read-only review at the working tree on `main` (9b9f5d8 + uncommitted routing work).
Sources: design/prompt.md (Rev B.1), design/board.yaml, design/blocks/{starlink,witty_out,mcu,power_in,mppt,sensor_breakout}.yaml,
build/netlist.net and build/dome_sensor/netlist.net (parsed to pin->net with a script; every connection below was
read from the netlist, not the YAML), docs/calcs/{starlink,mcu}.md, docs/power_tree.md, docs/pin_map.md,
docs/i2c_map.md, docs/connectors.md, docs/connector_table.md, docs/review_checkpoint2.md,
docs/review_logic_2026-11-02.md, refs/lm5176.txt, refs/lt8491.txt.

Tags: [netlist] read in build/netlist.net; [DS] datasheet (local refs/ or URL given); [calc] my arithmetic;
UNVERIFIED = not proven from a primary source in this review.

External facts used (web, this review):
- SN74AXC4T774 SCES898C (https://www.ti.com/lit/ds/symlink/sn74axc4t774.pdf): PW pinout 1 DIR1, 2 DIR2, 3-6 A1-A4, 7 DIR3, 8 DIR4, 9 ~OE (active low, "pull OE high to place all outputs in tri-state", ref. VCCA), 10 GND, 11-14 B4-B1, 15 VCCB, 16 VCCA (Fig 4-1/Table 4-1); DIR high = A->B (Table 7-1); "71 kOhm typical integrated weak pull-downs on all data I/Os" (§7.3.9); VCC isolation: either VCC < 100 mV -> both ports Hi-Z; Ioff ±4 uA (85 C); ICCB 10 uA max with VCCA = 0. TI also recommends OE tied to VCCA through a pull-up for power sequencing.
- TCA9803 SCPS267B (https://www.ti.com/lit/ds/symlink/tca9803.pdf): §9.3.5 "SCLA and SDAA ... high impedance state when either VCCA or VCCB fall below their UVLO"; §9.3.6 "protection circuitry to prevent current from flowing to the VCC pins"; B pins stay on their current source with VCCA off; EN ref. VCCA with 150-450 k internal pull-up; "Do NOT connect [SDAB/SCLB] to VCCB through a pull-up". ICCB 52/90 uA (both high).
- Witty Pi 5 manual rev 1.03 (https://www.uugear.com/doc/WittyPi5_UserManual.pdf): p.36 "only exposes one I2C slave device to Raspberry Pi ... 0x51 (configurable)"; RX8025T RTC and TMP112 are on its internal bus behind the RP2350 (virtual registers), NOT on the Pi bus; p.12 uses no GPIO other than SDA/SCL; VIN 6-30 V on KF350-2P (p.8); standby "~0.7 mA ... extra current will leak via the SDA and SCL pins, which makes the total standby current 2.5~3 mA".
- Raspberry Pi GPIO doc (github.com/raspberrypi/documentation .../gpio-on-raspberry-pi.adoc): "GP2 (SDA) and GP3 (SCL) have fixed 1.8 kOhm resistors" to 3.3 V. Pi 5 (RP1) per-pin power-on pulls: UNVERIFIED (doc says only "most GPIOs have a default pull").
- SiS443DN S13-1708 Rev C (https://www.vishay.com/docs/63253/sis443dn.pdf): -40 V, VGS ±20 V, RDS(on) 11.7 mOhm max @ -10 V, 16.0 mOhm max @ -4.5 V, VGS(th) -1 to -2.3 V, Qg 90 nC typ @ -10 V.
- JST GH (https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) 1.0 A / 50 V; JST SH (eSH.pdf) 1.0 A / 50 V; JST PA 3 A / 250 V (secondary mirror). Molex 43045: 8.5 A/contact 2-circuit, ~6.5 A 6-circuit 18 AWG per docs/connectors.md (PS-43045 not re-opened: UNVERIFIED here).
- UNVERIFIED (st.com unreachable, recalled): STM32G0 FLASH_OPTR factory nBOOT_SEL = nBOOT1 = nBOOT0 = 1; EMPTY flag evaluated only at option-byte load (POR / OBL_LAUNCH); GPIO reset state analog except PA13 (pull-up) / PA14 (pull-down).
- AN2606 Rev 62 §41 Tables 89/90 (mirror https://embedded.fel.cvut.cz/sites/default/files/procesory/STM32/Nastroje/en.CD00167594___AN2606_STM32_Boot.pdf): G03x/G04x bootloader = USART1 (remapped to PA11/PA12 on UFQFN28), USART2 PA2/PA3, I2C1 PB6/PB7, I2C2 PB10/PB11; **no SPI**; I2C target "0b1010110x" = **0x56**; Table 3 pattern 11: empty main flash with nBOOT_SEL = nBOOT0 = 1 boots the bootloader (confirmed); Table 90: bootloader V5.1/V5.2 "if PA3 stays to low level, system is stuck in the USART2 detection sequence", fixed in V5.3.
- UNVERIFIED: Starlink Mini 12-48 V, 25-40 W average, 100 W supply recommended, no published inrush/peak figure; fuse I2t curves (0452005, SCT1032) not re-read; BME688 0x76/0x77 by SDO, SHTC3 0x70, Qwiic 1 GND 2 3V3 3 SDA 4 SCL (SparkFun convention, recalled).

---

## 0. Summary

| Severity | Count |
|---|---|
| BLOCKER | 0 |
| MAJOR | 2 |
| MINOR | 15 |

## Findings

### BLOCKER
None found. Every IC pin on the three sheets and the breakout was checked against the netlist and the datasheet pin tables (LM5176 from refs/lm5176.txt; AXC4T774, TCA9803, SiS443DN from TI/Vishay PDFs above; the rest per docs/library_audit.md and the KiCad official symbols).

### MAJOR

**MJ-1 U501 remote-update path is dead on arrival until an SWD session changes option bytes; a blank board can stick in the ROM bootloader.** (U501, U504 ch4, R518, U506)
- Evidence: BOOT0 is PA14 via R518 from Pi GPIO26. With factory nBOOT_SEL = 1 (UNVERIFIED, believed factory value; docs/calcs/mcu.md §3.1 also lists it as open) the BOOT0 pin is ignored, so GPIO26 does nothing. A blank part boots the ROM bootloader through the empty check; the EMPTY flag is (UNVERIFIED) only re-evaluated at POR/OBL, so if the first image is ever written over UART/I2C from the Pi, a GPIO4 NRST pulse can leave the MCU in the bootloader. The MCU is always-on (PV OR bus) and cannot be power-cycled remotely. Firmware does not exist yet, so this is the state every board will ship in unless the production step is written down.
- Fix (no copper change): make the first flash an SWD (TC2030) step that writes nBOOT_SEL = 0, nBOOT1 = 1, BOOT_LOCK = 0, BOR, then OBL_LAUNCH; add to the bring-up plan "GPIO26 + GPIO4 enters bootloader, GPIO4 alone returns to app". For any Pi-side flash use `stm32flash -g 0x08000000` (Go) instead of relying on NRST. Firmware must also keep a software jump-to-bootloader command as the secondary path.

**MJ-2 SUP_OK arms only at 13.37 V typ (12.91-13.95 V worst case), above LiFePO4 rest voltage: on a battery-only install nothing (Witty Pi/Pi or Starlink) turns on.** (U105, R104/R105/R106/R107; gates Q202 via R203 and U401 EN via D404)
- Evidence: power_in.yaml R105 note and review_checkpoint2 H3 "Fixed" (raised from 12.79 V). A 4S LiFePO4 rests at about 13.0-13.4 V across most of its SOC (about 13.5 V only when fully charged); with worst-case tolerance (13.95 V) even a full rested pack may never arm SUP_OK. The loads then wait for PV to push the bus toward absorption (14.4 V). Under a rainforest canopy that can be days, and the field technician sees a "dead" system at install. The H3 intent (re-arm only while charging) is fine for recovery after a trip, but it also applies at first power-up.
- Fix (smallest): a field "arm" input, e.g. a pushbutton/jumper pad that briefly pulls PWRIN_SENSE (TPS3701 INA) above 0.4055 V, or a momentary pull-up on PWRIN_SUP_FB, latching SUP_OK high through the existing hysteresis. Alternatively document "install in sun only" and test it. Owner sign-off needed since H3 was a deliberate decision.

### MINOR

| # | Ref | Finding | Evidence | Smallest fix |
|---|---|---|---|---|
| MN-1 | R205, Q203, D18 | Witty Pi output is ON whenever SUP_OK is high, including with no firmware / MCU in reset; spec D18 "MCU holds it off until a battery is confirmed" is not hardware-enforced | Netlist: WP_OFF has only R205 100k pull-down; already accepted as review_checkpoint2 M6 (D4 over D18) | None (accepted). Firmware: drive WP_OFF high at boot until INA226 #1 shows a battery, if D18 is still wanted |
| MN-2 | WPOUT_VOUT, J401.3 | No TVS/clamp on the Witty Pi output, while the Starlink output has D405. The cable leaves the board; a cable short/fuse clearing or ESD on J401.3 only meets C202 100 nF and the Q201 body diode | Netlist WPOUT_VOUT = C202, F201, J401.3, TP201 only | Add SMBJ16A (same part as D405/D101) WPOUT_VOUT->GND |
| MN-3 | U510, MCU_PI_3V3, R522/R523 | Witty Pi 5 leaks current out of SDA/SCL when the Pi is off (manual: "extra current will leak via the SDA and SCL pins"). Through U510's rail diodes (and the Pi's own) this lifts MCU_PI_3V3, so PC14 "Pi alive" can read high with the Pi off and the translators' VCCA leaves isolation | Witty Pi 5 manual p.8; netlist U510.5 = MCU_PI_3V3 | Firmware: require heartbeat (GPIO17) not just Pi-alive (D12 already does). Bench item PI-N2 stays; optionally move U510 rail pin to +3V3 or drop it |
| MN-4 | U504 pin 9 ~OE | Tied to GND; TI recommends OE pulled up to VCCA so outputs stay Hi-Z while VCCA ramps. During Pi power-up the B side may glitch (SL_REQ, HB, RX, BOOT0_DRV) | TI SCES898C power-sequencing note | Harmless today (BOOT0 only sampled at reset and NRST is released by U506). No change, or a 0402 footprint to allow OE pull-up option |
| MN-5 | U501 PA3, U504 B3 | With the Pi off, U504's 71 k pull-down holds PA3 (USART2_RX) low. A blank/bootloader MCU with bootloader V5.1/V5.2 then hangs in USART2 detection (AN2606 Table 90) and ignores I2C until reset. Safety states are unaffected (pins stay Hi-Z). Also confirmed: no SPI in the G03x bootloader, and USART1 is remapped onto pads 18/19 (private I2C_SCL driven push-pull high in the bootloader, analysed harmless in calcs/mcu.md §3.4) | AN2606 Rev 62 Tables 89/90; netlist PA3 = MCU_UART_RX = U504.12 | Pi update script: power the Pi first, then pulse NRST before talking to the bootloader (already the D1 sequence). Read the bootloader version at bring-up |
| MN-6 | U503, Pi I2C bus | The board MCU (or its bootloader, which clock-stretches) shares the Pi bus with the Witty Pi 5 (watchdog/shutdown). A hung target holding SDA/SCL low through the TCA9803 blocks the Witty Pi. EN is tied to VCCA, so the Pi cannot isolate the MCU | Netlist U503.5 = MCU_PI_3V3 | Pi software: on I2C timeout pulse GPIO4 (NRST). Firmware: I2C target timeout. Optional: EN from a spare Pi-driven line |
| MN-7 | R420/U401 ISNS | The average current limit (5.4-7.1 A) regulates, it does not hiccup; a partial short (e.g. 1-2 Ohm) draws up to 7.1 A forever and F401 (6.3 A T, 1.13 x In) may never clear | LM5176 DS: hiccup only on the cycle-by-cycle limit | Firmware: cut SL_OFF if INA226 #2 > 5.5 A for > 2 s |
| MN-8 | U402, U103 | INA226 power-on default is continuous conversion (330 uA typ each). With no firmware the board draws ~1.1 mA from the bus instead of ~0.35 mA | INA226 DS (Iq 330/420 uA, power-down 0.5/2 uA, values in calcs/starlink.md §5.15) | Firmware puts both in power-down between reads (already planned) |
| MN-9 | U301 via U302 | With no firmware the LT8491 runs on factory EEPROM defaults; only the MCU can reach the private bus, so the EEPROM table (calcs/mppt.md §9) cannot be written from the Pi | Netlist: U302 A side = I2C_SDA/SCL (MCU only) | Production step: program LT8491 EEPROM with a bring-up firmware before deployment. Factory defaults UNVERIFIED |
| MN-10 | Pi GPIO8 | GPIO8 is SPI0 CE0; if SPARROW enables SPI0 the Pi drives it as a chip select | Pi header map | Add "do not enable SPI0 / w1-gpio on GPIO4" to the SPARROW change list |
| MN-11 | Test points | No TP on WPOUT_SW (cannot tell blown F201 from an off switch), SL_VLOAD, MCU_PI_SDA/SCL, INA2_ALERT, MCU_AUX_OR/EN. No on-board power LED (acceptable for night Iq) | Netlist | Add bottom-side pads (no BOM cost) |
| MN-12 | docs | Stale: docs/power_tree.md shows "J201 Micro-Fit" for the Witty output and "J102" for the B-bus (both now J401 / J101) and labels LM5169P "U501" (it is U502); docs/calcs/mcu.md §4 still describes a 40-pin Conn_02x20 J501 with 8 GND pins (now GH-12 with 2 GND) | grep | Regenerate/correct text |
| MN-13 | U602 pad 5 | SHTC3 die pad left unconnected | sensor netlist | Check Sensirion DS (UNVERIFIED whether VSS or float is recommended); tie to GND if allowed |
| MN-14 | D404 | Hot reverse leakage from SUP_OK (5 V) into EN shifts the backup UVLO down (known SL-N2) | calcs/starlink.md §3 | None |
| MN-15 | SL_PGOOD | LM5176 PGOOD state in shutdown undocumented; R512 may read high while off (known) | DS | Firmware qualifies with SL_OFF/INA226 |


---

## 3. Default-state truth table (most important)

Signals: SL_OFF high = Starlink OFF (Q405 pulls EN low); WP_OFF high = Witty output OFF (Q203 pulls WPOUT_EN low).
Hardware rule [netlist]: Starlink ON = SUP_OK high AND SL_OFF low AND VBUS > 9.95 V UVLO. Witty ON = SUP_OK high AND WP_OFF low.
SUP_OK = push-pull 0/5 V, high only after VBUS > 13.37 V typ for ~1 s; low below 11.57 V (after ~0.8 s); low (R110 1 M) if its 5 V LDO is dead.

| Case | SL_OFF | WP_OFF | LT_I2C_EN | MPPT_TRIM | Starlink (SUP_OK high) | Witty Pi out (SUP_OK high) | Either, SUP_OK low |
|---|---|---|---|---|---|---|---|
| (a) MCU unpowered (+3V3 dead) | 0 V via R412 100k | 0 V via R205 100k | ~0 V (U302 VCCA = 0, buffer off; private bus dead anyway) | 0 V / floating, network DNP | **ON** | **ON** | OFF |
| (b) NRST held low (Pi GPIO4 or C511 POR) | Hi-Z (analog) -> R412 -> low | Hi-Z -> R205 -> low | Hi-Z -> TCA9801 internal 150-450 k pull-up -> **enabled** (R513 DNP) | Hi-Z (no load fitted) | **ON** | **ON** | OFF |
| (c) Blank flash: ROM bootloader via empty check (nBOOT_SEL factory 1) | Hi-Z -> low (PB0 not a bootloader pin) | Hi-Z -> low (PB1) | Hi-Z -> enabled | Hi-Z (PA6 is not a bootloader pin; AN2606 lists no SPI for G03x) | **ON** | **ON** | OFF |
| (d) Pi off or ribbon unplugged, MCU running app | firmware: no heartbeat -> drive low (D12) | firmware: low (except last-resort cycle) | firmware | firmware | **ON** | **ON** | OFF |
| (d') Pi off, MCU blank/reset | as (b)/(c) | as (b)/(c) | enabled | Hi-Z | **ON** | **ON** | OFF |

Pi-side signals with the Pi off: U504 Hi-Z by VCC isolation; its 71 k pull-downs hold MCU_SL_REQ, MCU_HB, MCU_UART_RX, MCU_BOOT0_DRV low (low SL_REQ = "ON" request, consistent with fail-safe; BOOT0 = 0 also via PA14 internal pull-down). U506 Hi-Z (Ioff) -> NRST stays high on its internal pull-up -> MCU runs. U505 A outputs Hi-Z.

Conclusions:
- Starlink fail-safe ON holds in every MCU state, overridden only by SUP_OK low (supervisor) and the UVLO. Meets spec block 5.
- The Witty Pi output **does turn on with no firmware**: as soon as SUP_OK goes high (bus > ~13.37 V for ~1 s, plus ~24 ms gate delay and a 3.4 ms Miller ramp). The "MCU holds it off until a battery is confirmed" part of D18 exists only in firmware (MN-1, accepted M6).
- Both loads stay OFF on a battery-only power-up whose bus is below the 12.91-13.95 V arm threshold (MJ-2).
- STM32G0 GPIO reset state is analog/Hi-Z except PA13/PA14 (UNVERIFIED from RM0444 this session, consistent with DS note 5 cited in calcs). The design does not depend on any MCU pull, only on the external R412/R205/R520/R525/R519 resistors, so the result is the same even if a pin were input-floating.


---

## 1. Pin-by-pin (netlist)

### U401 LM5176PWPR (HTSSOP-28) [netlist vs refs/lm5176.txt pin table]

| Pin | Name | Net | Check |
|---|---|---|---|
| 1 | EN/UVLO | SL_EN | R411 316k from VBUS, R413 41.2k, C412 1 nF, Q405 drain, D404 anode. OK |
| 2 | VIN | SL_VIN | D401 B5819W from VBUS + R401 10R + C401 100 nF (EVM D3/R9/C17; required because BIAS is used). OK |
| 3 | VISNS | SL_VISNS | R402 2k from VBUS. OK |
| 4 | MODE | SL_MODE | R405 93.1k -> CCM + hiccup (DS pin table: 93.1k). OK |
| 5 | DITH | SL_DITH | R406 0R to GND (dither off), C407 DNP. OK |
| 6 | RT/SYNC | SL_RT | R403 33.2k -> 247 kHz. OK |
| 7 | SLOPE | SL_SLOPE | C408 270 pF C0G. OK |
| 8 | SS | SL_SS | C409 220 nF. OK |
| 9 | COMP | SL_COMP | R407 6.49k + C410 33 nF, C411 820 pF. OK |
| 10 | AGND | GND | OK (star at R404 is a layout item) |
| 11 | FB | SL_FB | R408 178k (from SL_FB_INJ via R409 10R) / R410 10k. OK |
| 12 | VOSNS | SL_VOUT | + C404 100 pF. OK |
| 13/14 | ISNS-/ISNS+ | SL_ISNSN / SL_ISNSP | R422/R421 100R from SL_VLOAD / SL_VOUT, C426 330 nF across. Polarity correct (+ = converter side of R420). OK |
| 15/16 | CSG/CS | SL_CSG / SL_CS | R419 100R from GND (R404 ground pad), R418 100R from SL_RS, C419 47 pF. OK |
| 17 | PGOOD | SL_PGOOD | R512 1M to +3V3, MCU PC15. Abs max 8.5 V, OK |
| 18-21 | SW2/HDRV2/BOOT2/LDRV2 | | R416/R417 0R to Q403/Q404 gates; C406 220 nF; D403 K=BOOT2 A=VCC. OK |
| 22 | PGND | GND | OK |
| 23 | VCC | SL_VCC | C402 4.7 uF; D402/D403 anodes. OK |
| 24 | BIAS | SL_VOUT | C403 220 nF. OK (VOUT 15 V > 8 V switchover, < 40 V) |
| 25-28 | LDRV1/BOOT1/HDRV1/SW1 | | R415/R414 0R to Q402/Q401; C405 220 nF; D402. OK |
| 29 | PowerPAD | GND | OK |

Power stage [netlist]: Q401 D=VBUS S=SW1; Q402 D=SW1 S=SL_RS; Q403 D=SL_VOUT S=SW2; Q404 D=SW2 S=SL_RS; L401 SW1-SW2;
R404 SL_RS-GND; R420 SL_VOUT-SL_VLOAD; F401 SL_VLOAD-SL_OUT; D405 K=SL_OUT; J401 1,4=SL_OUT 2,5,6=GND 3=WPOUT_VOUT.
All correct. Decoupling: CIN 4x10 uF + 100 nF (C418 82 uF DNP), COUT 6x10 uF ceramic + 2x100 uF polymer.

### U402 INA226 #2 (MSOP-10)
1 A1=GND, 2 A0=+3V3 -> 0x41 (DS Table 6-2 "1000001"); 3 ALERT=INA2_ALERT (R511 100k pull-up, PB8); 4 SDA / 5 SCL = private
bus; 6 VS=+3V3 with C429 100 nF; 7 GND; 8 VBUS=SL_OUT (after F401, so a blown fuse is visible); 9 IN-=SL_INA_N (R424 10R
from SL_VLOAD); 10 IN+=SL_INA_P (R423 10R from SL_VOUT); C430 100 nF differential. OK. CAL = 0.00512/(0.25 mA x 8 mOhm) = 2560 [calc].

### Q405 / D404 / R412 (Starlink enable)
Q405 2N7002 G=SL_OFF, S=GND, D=SL_EN; R412 100k SL_OFF->GND; D404 BAT54WS K=SUP_OK, A=SL_EN. Correct wired-AND.

### Witty Pi switch (witty_out)
Q201 SiS443DN S(1-3)=VBUS, G(4)=WPOUT_GATE, D(5)=WPOUT_SW; R201 470k VBUS-gate; C203 470 nF VBUS-gate; C201 10 nF gate-drain;
R202 220k gate->WPOUT_PD; Q202 BSS138 G=WPOUT_EN S=GND D=WPOUT_PD; R203 100k SUP_OK->WPOUT_EN; R204 1M WPOUT_EN->GND;
Q203 BSS138 G=WP_OFF D=WPOUT_EN; R205 100k WP_OFF->GND; F201 WPOUT_SW->WPOUT_VOUT; C202 100 nF; J401.3. Correct.

### U501 STM32G031G8U6 (UFQFPN28) [netlist]
1 PC14=MCU_PI_ALIVE, 2 PC15=SL_PGOOD, 3 VDD=+3V3 (C509 100 nF + C510 4.7 uF), 4 VSS=GND, 5 PF2-NRST=MCU_NRST (C511 100 nF,
U506 OD, J503.3, TP507), 6 PA0=MCU_SUP_OK (U507), 7 PA1=MPPT_STATUS (R347 10k series, R514 1M pd), 8 PA2=MCU_UART_TX
(USART2_TX, R519 100k pu, U505 B1), 9 PA3=MCU_UART_RX (U504 B3), 10 PA4=MCU_SL_REQ (U504 B1), 11 PA5=MCU_HB (U504 B2),
12 PA6=MPPT_TRIM (R348 DNP only), 13 PA7 NC, 14 PB0=SL_OFF, 15 PB1=WP_OFF, 16 PA8=MCU_LED_PWM, 17 PC6=MCU_PI_ALERT
(R520 100k pd, U505 B2), 18 PA11=I2C_SCL, 19 PA12=I2C_SDA (I2C2 AF6), 20 PA13=SWDIO, 21 PA14-BOOT0=MCU_SWCLK
(R518 2.2k from U504 B4, J503.4, TP508), 22 PA15=LT_I2C_EN, 23 PB3=INA1_ALERT, 24/25 PB4/PB5 NC, 26 PB6=MCU_I2C1_SCL,
27 PB7=MCU_I2C1_SDA (U503 B side), 28 PB8=INA2_ALERT. Unused pins NC: OK (analog by default, lowest leakage).
Decoupling per DS Fig 13: OK. No VDDA/VREF+ pins on this package.

### U502 LM5169PDDAR
1 GND, 2 VIN=MCU_AUX_VIN (C501/C502 2.2 uF 100 V + C503 100 nF), 3 EN/UVLO (R502 3.3M / R503 768k: on 7.95 V, off 7.42 V),
4 RT=R504 20.5k (402 kHz), 5 FB (R506 357k / R507 205k -> 3.29 V; Type-3 ripple R505/C505/C506), 6 PGOOD=GND
(allowed by DS pin table per calcs), 7 BST (C504 2.2 nF to SW), 8 SW -> L501 47 uH -> +3V3 (C507/C508 2x10 uF), 9 EP=GND. OK.
D501 BAV23C A1=PV_POS, A2=VBUS, K=MCU_AUX_OR -> R501 10R -> MCU_AUX_VIN. OK.

### U503 TCA9803 (Pi I2C buffer)
1 VCCA=MCU_PI_3V3, 2 SCLA=MCU_PI_SCL, 3 SDAA=MCU_PI_SDA, 4 GND, 5 EN=MCU_PI_3V3, 6 SDAB=MCU_I2C1_SDA, 7 SCLB=MCU_I2C1_SCL,
8 VCCB=+3V3. Decoupling C513/C514 (A), C515/C516 (B). No B-side pull-ups (correct for TCA980x). OK.

### U504 SN74AXC4T774 (Pi -> MCU)
[netlist] 1 DIR1, 2 DIR2, 7 DIR3, 8 DIR4 = MCU_PI_3V3 (A->B); 3 A1=GPIO8, 4 A2=GPIO17, 5 A3=TXD, 6 A4=GPIO26; 9 ~OE=GND;
10 GND; 14 B1=MCU_SL_REQ, 13 B2=MCU_HB, 12 B3=MCU_UART_RX, 11 B4=MCU_BOOT0_DRV; 15 VCCB=+3V3; 16 VCCA=MCU_PI_3V3.
C517 (A) / C518 (B). Pinout matches TI Table 4-1 exactly; ~OE active low tied to GND = always enabled, DIRx high = A->B: correct. The 71 k internal pull-downs (verified) define B1-B4 low when the Pi is off (VCC isolation makes the outputs Hi-Z and the pull-downs hold them).

### U505 SN74LVC2T45 (MCU -> Pi)
1 VCCA=MCU_PI_3V3, 2 A1=MCU_PI_RXD, 3 A2=MCU_PI_GPIO27, 4 GND, 5 DIR=GND (B->A), 6 B2=MCU_PI_ALERT, 7 B1=MCU_UART_TX,
8 VCCB=+3V3. C519/C520. Inputs defined in MCU reset by R519 (TX idle high) and R520 (alert low). OK.

### U506 SN74LVC1G07 (GPIO4 -> NRST, open drain)
2 A=MCU_PI_GPIO4 (R521 10k to Pi 3V3), 4 Y=MCU_NRST, 5 VCC=MCU_PI_3V3 (C521), 3 GND, 1 NC. OK.

### U507 SN74LVC1G17 (SUP_OK 5 V -> 3.3 V)
2 A=MCU_SUP_OK_IN (R515 10k from SUP_OK, R526 1M pd), 4 Y=MCU_SUP_OK -> PA0, 5 VCC=+3V3 (C512). OK.

### LED ring: F501 PTC VBUS->J502.1; J502.2 -> Q501 AO3400A drain; gate R524 100R from PA8, R525 100k pd. OK.

### U510 USBLC6-2SC6 on MCU_PI_SDA/SCL with rail pin 5 = MCU_PI_3V3. OK (see finding on back-power).

### Sensor breakout [build/dome_sensor/netlist.net]
J601 1 GND, 2 +3V3, 3 SDA, 4 SCL; U601 BME688 1 GND, 2 CSB=+3V3 (I2C), 3 SDI=SDA, 4 SCK=SCL, 5 SDO=+3V3 (0x77), 6 VDDIO,
7 GND, 8 VDD; U602 SHTC3 1 VDD, 2 SCL, 3 SDA, 4 VSS, 5 (die pad) unconnected; C601-C603 100 nF; R603/R604 DNP.
J504 (main board) 1 GND, 2 MCU_PI_3V3, 3 MCU_PI_SDA, 4 MCU_PI_SCL: matches J601 pin for pin and the Qwiic convention.

---

## 2. LM5176 15 V / 5 A recomputation [calc from refs/lm5176.txt EC table]

- fsw = 1/(33.2k x 116 pF + 190 ns) = 247.5 kHz (EC check: RT 40k -> 207 kHz vs 200 typ).
- VOUT = 0.8 x (1 + 178/10) = 15.04 V; worst case (VREF 0.788-0.812 V, 1 % R) 14.54-15.56 V. Inside the Mini's 12-48 V.
- Inductor 6.8 uH, boost ripple dI = Vin x D/(L fsw), D = 1 - Vin/15.04; Iin = P/(0.93 Vin):

| Vin | D | dI p-p | Ipk @ 40 W | Ipk @ 60 W | Ipk @ 75 W |
|---|---|---|---|---|---|
| 9.5 V | 0.368 | 2.08 A | 5.6 A | 7.8 A | 9.5 A (10.1 A with L -20 %, eta 0.9) |
| 10 V | 0.335 | 1.99 A | 5.3 A | 7.5 A | 9.1 A |
| 11.57 V (SUP_OK off) | 0.231 | 1.59 A | 4.5 A | 6.4 A | 7.8 A |
| 12.8 V | 0.149 | 1.13 A | 3.9 A | 5.6 A | 6.9 A |
| 14.6 V | 0.029 | 0.25 A | 3.1 A | 4.6 A | 5.7 A |

  Boost peak limit VCS(BOOST) 100/120/140 mV (HTSSOP 96 min over temp) / 10 mOhm = 9.6-14 A. Isat 18 A > 14 A: no
  saturation even at the worst-case limit. Between 9.5 V and 10 V at a full 75 W the peak meets the minimum limit
  (hiccup possible) but SUP_OK has already cut Starlink at 11.57 V, so this is not a real operating point. OK.
- RSENSE R404 10 mOhm: buck valley 66/80/94 mV -> 6.6-9.4 A. Fine (buck only during >15 V surges).
- Output average limit R420 8 mOhm: VSNS 43/50/57 mV -> 5.4 / 6.25 / 7.1 A. Meets "5 A" as a minimum. OK.
- Slope: C = gm x L/(Rs x Acs) = 2 uS x 6.8 uH/(10 mOhm x 5) = 272 pF -> 270 pF. OK (SL-N1 bench item to try 220 pF stands).
- Compensation 6.49k/33 nF/820 pF: fz 743 Hz, fp 30 kHz, fc ~4 kHz < fRHP/3 (9.4 kHz at 9.5 V). Reproduced the
  calcs' numbers; bench-tune at R409/TP407.
- Soft-start: 220 nF x 0.8 V / ISS (3.75-6.35 uA) = 28-47 ms. Inrush into our 230 uF: 0.1 A; a 1 mF Mini input adds
  0.43 A. Mini input capacitance unknown (UNVERIFIED). OK.
- EN/UVLO: rise = 1.22 x (1 + 316/41.2) - 2 uA x 316k = 9.95 V, fall 8.95 V. Below the 11.57 V supervisor: backup only. OK.
  Shutdown is EN < 0.4 V (DS pin table); D404 + LVC1G17 VOL gives about 0.15-0.24 V at 46 uA (BAT54 VF max 0.24 V @ 0.1 mA). OK, margin 0.16 V.
- FETs BSC059N04LS6: 40 V vs 26 V bus TVS clamp (65 %); VGS 7.35 V from VCC. OK.
- COUT ripple current: 5 A x sqrt(15.04/9.5 - 1) = 3.8 A rms at 9.5 V (2.1 A at 12.8 V) over 6 x 1210 X7R = 0.35-0.65 A each. OK.
- F401 SCT1032 6.3 A T: continuous ~4.3 A at 60 C (0.75 x 0.9). Mini 25-40 W = 1.7-2.7 A at 15 V; a 60 W boot spike = 4.0 A
  for seconds; a time-lag fuse at 0.65 x In does not melt. OK. A sustained 7.1 A CC-limited partial short (1.13 x In) is
  never cleared by the fuse; the converter must carry 107 W-equivalent current indefinitely (see MINOR SL-3).
- Inrush at turn-on is limited by SS and by the 5.4-7.1 A average limit, not by the fuse. OK.

## 4. Witty Pi output (Q201 SiS443DN + F201 0452005)
- Load 2.9 A worst (26 W at 10 V). Q201 VGS = -VBUS x 470/690: -6.8 V @ 10 V, -8.7 V @ 12.8 V, -9.9 V @ 14.6 V, -17.7 V @ 26 V clamp; within ±20 V [DS]. RDS(on) between 11.7 (-10 V) and 16 mOhm (-4.5 V) max -> <= ~14 mOhm at -6.8 V, hot ~19 mOhm -> 0.16 W at 2.9 A [calc]. VDS -40 V vs 26 V clamp: OK.
- F201 5 A Slo-Blo: 5 x 0.75 x 0.97 = 3.6 A usable at 60 C > 2.9 A. OK. Breaking 300 A @ 32 VDC (M2 resolved).
- Turn-on delay: SUP_OK ~1 s (R108+R109, C113) + C203/(R201||R202) ~24 ms to VGS(th) + Miller ramp ~3.4 ms to 12.8 V. H1 (gate-source C203 = 47 x C201) holds VGS ~0.55 V on a 26 V step: OK.
- Turn-off is slow (R201 470k): linear for ~25 ms per review M1; designer cites SOA check in calcs/power_in.md 4.3b (not re-read).
- Back-feed: Q201 body diode conducts only if WPOUT > VBUS. Witty Pi 5 can also be fed by its USB-C; whether its VIN terminal then back-drives is UNVERIFIED (would only charge the bus through the body diode, harmless). Reverse polarity: J401 is a single keyed housing; wrong polarity can only happen at the Witty Pi KF350 end (field wiring check).
- TVS: none on the output (MN-2). Bus TVS SMBJ16A (26 V clamp) protects the input side and stays under the Witty Pi 30 V max.


## 5. Pi interface (J501 GH-12)
- docs/pin_map.md, mcu.yaml harness and the netlist agree pin for pin: 1->Pi1 3V3, 2->3 SDA, 3->5 SCL, 4->6 GND, 5->8 TXD, 6->10 RXD, 7->9 GND, 8->24 GPIO8, 9->11 GPIO17, 10->13 GPIO27, 11->7 GPIO4, 12->37 GPIO26. Pins 2/4 (5 V) and 27/28 not wired. OK. GH rating 1 A / 50 V: fine.
- All Pi-facing nets are 3.3 V and touch only: A sides powered from the Pi's own 3V3 (U503 Hi-Z below UVLO and no current into VCC [TCA9803 §9.3.5/9.3.6]; U504 VCC isolation + Ioff; U505 VCC isolation + Ioff), U506 (Ioff), R521/R522 to the Pi's own rail, U510 rail = Pi 3V3. No path from board +3V3 to the Pi: verified in the netlist (MCU_PI_3V3 has no connection to +3V3). Residual: MN-3 (Witty Pi SDA/SCL leakage).
- Pull-ups exactly once per bus: Pi bus = Pi 1.8 k only (R516/R517 and R603/R604 DNP; Witty Pi pull-ups not stated in its manual, UNVERIFIED); MCU side of U503 none (correct, current source); private bus R508/R509 4.7 k only; LT8491 segment none (TCA9801 B source). OK. Firmware must keep PB6/PB7 internal pull-ups off.
- GPIO8 active low: passes non-inverted to PA4; firmware maps LOW = ON and follows it only with heartbeat (D12). AXC pull-down vs Pi boot pull-up gives ~1.9 V at boot (known L5). GPIO17 heartbeat -> PA5 (TIM2 ETR capable). GPIO27 alert active high from PC6 via U505, R520 keeps it low in reset. UART: Pi TXD -> U504 A3/B3 -> PA3 (USART2_RX, the bootloader port); PA2 -> U505 B1/A1 -> Pi RXD with R519 idle-high. NRST: GPIO4 -> U506 open drain, R521 10 k keeps it released while the Pi boots. BOOT0: GPIO26 -> U504 B4 -> R518 2.2 k -> PA14 (see MJ-1).


## 6. I2C address map and conflicts

| Bus | Device | 7-bit address | Source |
|---|---|---|---|
| Private (MCU I2C2 master) | INA226 #1 battery (U103) | 0x40 (A0 = A1 = GND) | netlist |
| Private | INA226 #2 Starlink (U402) | 0x41 (A1 = GND, A0 = VS) | netlist, INA226 Table 6-2 |
| Private, behind TCA9801 U302 | LT8491 (U301) | 0x10 (CA = 100 k pull-up to AVDD, LT8491 DS Table 24) | netlist, refs/lt8491.txt |
| Pi I2C-1 | Witty Pi 5 MCU (RP2350) | 0x51 (configurable) | Witty Pi 5 manual p.36 |
| Pi I2C-1 | Witty Pi RX8025T RTC, TMP112 | **not on the Pi bus** (internal bus, virtual registers) | manual p.36 |
| Pi I2C-1 | BME688 (U601) | 0x77 (SDO = VDDIO) | sensor netlist |
| Pi I2C-1 | SHTC3 (U602) | 0x70 (fixed) | sensor netlist |
| Pi I2C-1 | Board MCU application target (I2C1 via U503) | 0x2A | board.yaml |
| Pi I2C-1 | Board MCU ROM bootloader (only while in bootloader) | 0x56 | AN2606 Rev 62 Table 89 ("0b1010110x") |
| Pi ID bus (GPIO0/1) | Witty Pi HAT+ EEPROM | 0x50 | not wired on this board |

No conflicts on either bus. (If the Witty Pi address is ever reconfigured, avoid 0x2A/0x56/0x70/0x77.)


## 7. LM5169P aux supply and board quiescent current
- D501 BAV23C 250 V common cathode (PV_POS, VBUS) -> R501 10 R -> CIN 2 x 2.2 uF 100 V + 100 nF. U502 LM5169P (120 V abs max per calcs/library audit; >= 100 V rule met), UVLO 7.95/7.42 V, 402 kHz, 47 uH Isat 0.95 A >= 0.94 A peak limit, VOUT 1.2 x (1 + 357/205) = 3.29 V (3.24-3.37 V with tolerance and ripple offset). 150 mA budget vs ~3 mA day load: ample. PFM sleep Iq 10 uA (calcs, DS checked by designer). OK.
- Board night current from the battery (Starlink off, Pi off, Witty output on, firmware putting INA226s in power-down, MCU in Stop 1):

| Item | Typ uA | Max uA | Basis |
|---|---|---|---|
| LM74500 x2 (U101, U102) | 160 | 260 | power_in, review_checkpoint2 night table |
| Supervisor: TPS3701 ~5.5 + R104/R105 12.9 + R106/R107 1.5 + TPS70950 1-1.4 + SUP_OK loads R110/R203+R204/R515+R526 (3 x ~5) | ~35 | ~45 | [calc] |
| Witty gate divider R201+R202 (13.3 V/690 k) | 19 | 26 | [calc] |
| INA226 #1 VBUS pin (830 k) | 16 | 18 | INA226 DS |
| LM5176 EN divider R411 into Q405/D404 (13.3/316 k) + LM5176 shutdown 2.6 (10 max) | 45 | 56 | refs/lm5176.txt |
| R412 when firmware holds SL_OFF high (33 uA at 3.3 V, bus-equivalent at ~70 % PFM) | 12 | 14 | [calc]; 0 if SUP_OK holds it off |
| +3V3 rail ~81 uA typ / ~156 uA max (STM32 Stop 3.7-26, TCA9803 ICCB 52/90, AXC ICCB <= 10, LVC2T45 <= 2, LVC1G17 <= 10, FB divider 5.9, INA226 x2 pd 1-4, TCA9801 small) -> via LM5169P incl. 10 uA Iq + 3.2 uA UVLO divider | 44 | 90 | calcs/mcu.md §6 |
| SMBJ16A D101 leakage, C324 leakage, LT8491 output pins | ~5 | ~30 | estimate |
| **Total** | **~0.34 mA** | **~0.54 mA** | inside the 1-2 mA target |

  - No firmware (MCU in ROM bootloader at HSI16 ~1.5-2 mA, both INA226 converting 2 x 330 uA): +3V3 ~2.5 mA -> ~0.8 mA bus-equivalent -> board ~1.1 mA. Still under 2 mA.
  - LED ring off (else ~0.2 mA at 1 % blink).
- Drain: 0.34 mA x 12.8 V = 4.4 mW = 0.105 Wh/day. On 3 x 84 Wh = 252 Wh: 0.042 %/day, ~6.5 years to empty (ignoring self-discharge); with the A pack (~96 Wh, 348 Wh total) ~9 years. Worst case 0.54 mA: 0.17 Wh/day, ~4 years on 252 Wh. The Witty Pi 5's own standby (0.7 mA, 2.5-3 mA with the SDA/SCL leak per its manual) is 5-9 x larger than this board.


## 8. Sensor breakout
- BME688 VDD/VDDIO and SHTC3 VDD on the cable 3.3 V (both 1.6x-3.6 V parts, UNVERIFIED ranges recalled); 100 nF each. CSB = VDDIO -> I2C; SDO = VDDIO -> 0x77. Pull-ups DNP: the bus relies on the Pi's 1.8 k. OK.
- Qwiic pinout J601 1 GND, 2 3V3, 3 SDA, 4 SCL = J504 1 GND, 2 MCU_PI_3V3, 3 MCU_PI_SDA, 4 MCU_PI_SCL. Match.
- J504 powers the breakout from the **Pi's 3.3 V** (MCU_PI_3V3), not the board +3V3, and the lines are the Pi bus on the A side of U503. Everything on that cable is off with the Pi, and nothing from board +3V3 reaches it: no back-power path. SH is non-latching (secure with RTV, per connectors.md); 1 A / 50 V rating fine.


## 9. Missing items
- Connectors vs spec table: battery + B-bus = J101 (combined Mini-Fit Jr), PV = J301, Starlink + Witty out = J401 (shared plug, D25 deviation from "two keyed connectors"), switch LED = J502, Pi = J501 GH-12 (replaces the 40-pin IDC, checkpoint 2 decision), NTC = J302, Qwiic = J504, SWD = J503 TC2030 pads. All present.
- Test points: rails covered (VBAT, VBUS, PV_POS, +3V3, AUX_VIN, PI_3V3, V5SUP, SL_VOUT, SL_OUT, SL_VCC, WP_VOUT, LDO33, INTVCC, VOUT1). Gaps in MN-11.
- LEDs: no on-board status/power LED; only the external ring via J502. Acceptable for night current.

