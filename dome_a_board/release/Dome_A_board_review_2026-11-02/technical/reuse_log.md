# Reuse log

Started 2026-10-28 (checkpoint 1). These are **first-pass** audits:

- Provenance, license, availability, and the key ratings against our spec.
- Full audit steps 3–7 (errata, a line-by-line datasheet match, recomputing every
  value, footprint checks) happen per block at checkpoint 2, before anything is built
  on the design.
- "What was reused" and "Changes made" are empty until we actually reuse something.

Source labels:

- **[checked]**: primary source opened this session.
- **[mirror]**: a third-party copy of the primary document, because the vendor site
  would not load.
- **[could not open]**: not accessed. Contents not assumed.
- **[snippet]**: search-result text only.

**Access problems this session:** analog.com, st.com, mikroe.com, keyelco.com, the
Littelfuse datasheet site and lcsc.com stock data all timed out or returned 403. No
LCSC stock level could be confirmed for any part. Every ADI-part audit needs a retry.

## Rev B update (2026-10-28)

The Witty Pi 5 HAT+ now stays on the Pi (spec Rev B). These rows below are
**no longer used on this board**. They are kept for history; do not build on them:

- Pi 5.1 V / 5 A buck (LM61460, LM61495, LMR51450)
- Pi USB-C power / PD
- RTC (DS3231M) and its Adafruit layout reference
- Coin cell + holder

The Witty Pi 5 row changes from "logic reference" to "**bought module**". We use its
documented behaviour and register map, and copy no code.

## Main table

| Block | Source + URL | Revision/commit | License | What was reused | Changes made | Audit verdict | Notes |
|---|---|---|---|---|---|---|---|
| MPPT | ADI LT8491 datasheet: https://www.analog.com/en/products/lt8491.html **[could not open]**; read via mirror https://www.rlocman.ru/i/File/2020/03/25/LT8491.pdf | Rev 0 (mirror). Current revision unknown | ADI datasheet (no reuse restrictions on application circuits known [not checked]) | — | — | **PASS WITH CHANGES** (provisional) | Ratings below. Changes: reprogram TBAT window; set VS3 float; get current revision and errata from ADI; confirm battery-absent and BMS-wake behaviour (design_review C3) |
| MPPT demo board | DC2703A-A-KIT: DigiKey listing https://www.digikey.co.uk/en/products/detail/analog-devices-inc/DC2703A-A-KIT/13404940 [checked: Active]; ADI design files **[could not open]** | Design-files ZIP 2020-08-14, demo manual Rev 0 [snippet] | Unknown (ADI page not opened) | — | — | **NOT ASSESSED** | Need the schematic and layout for the switching-loop layout. Retry analog.com. Input 17–54 V [snippet] |
| PV reverse / backfeed | TI LM74700-Q1: https://www.ti.com/product/LM74700-Q1; EVMs LM74700DDFEVM (SNOU177), LM74700EVM (SNOU153) | Datasheet SNOSD17G, Dec 2020 [checked]; EVM guides not opened | TI datasheet; EVM under TI Evaluation T&Cs [not opened for this EVM] | — | — | **FAIL for PV** | ANODE ±65 V abs max. The TVS that tolerates 46 V Voc clamps at 77.4 V (design_review C4). Need an 80–100 V controller or a low-side 100 V N-FET. Fine on ≤ 30 V rails |
| PV reverse (alt) | TI LM74610-Q1: https://www.ti.com/product/LM74610-Q1 | Rev B, Jun 2016 [checked] | TI | — | — | **FAIL** | 42 V max is below 46 V Voc |
| PV reverse (alt) | ADI LTC4359: product page **[could not open]**; mirror https://www.radiolocman.com/datasheet/data.html?di=402157; demo boards DC1502A/DC1676A [mirror] | Rev C [mirror] | Unknown | — | — | **NOT ASSESSED** | Mirror says 4–80 V, reverse −40 V. A reversed 46 V string would exceed that. Probably FAIL; confirm from the primary source |
| Battery / B-bus polarity (bidirectional) | TI LM74500-Q1: https://www.ti.com/product/LM74500-Q1; EVM LM74500Q1EVM | Dec 2020 [checked page] | TI; EVM under TI Evaluation T&Cs | — | — | **PASS WITH CHANGES** | 3.2–65 V, −65 V reverse, "no reverse current blocking", which suits charge in/out. Changes: FET sized for 15 A at 60 °C, one stage per input. LCSC C5219210 [snippet] |
| Battery polarity (alt) | TI SLVA139 "Reverse Current/Battery Protection Circuits": https://www.ti.com/lit/an/slva139/slva139.pdf; TI SLVAE57B "Basics of Ideal Diodes": https://www.ti.com/lit/an/slvae57b/slvae57b.pdf | Jun 2003; Rev B Oct 2021 [checked] | TI app notes | — | — | **PASS** (as a reference) | P-FET high-side or N-FET low-side. SLVAE57B §5.1 confirms an ideal diode is wrong for bidirectional energy flow |
| Battery polarity (rejected) | TI LM7480-Q1: https://www.ti.com/product/LM7480-Q1 | Rev C Dec 2020 [page checked; datasheet text not read] | TI | — | — | **FAIL** for this use | Blocks reverse current, so it would block charging |
| TVS | Bourns SMCJ/SMBJ: https://www.bourns.com/docs/Product-Datasheets/smcj.pdf, .../smbj.pdf | REV 09/20 [checked] | Datasheet | — | — | **PASS WITH CHANGES** | PV: SMCJ48A, clamp 77.4 V @ 19.4 A (requires ≥ 100 V parts downstream). Bus: SMBJ/SMCJ16A–18A, clamp 26–29 V. Littelfuse equivalent **[could not open]** |
| INA226 ×2 | TI INA226: https://www.ti.com/lit/ds/symlink/ina226.pdf; INA226EVM (SBOU113) | SBOS547C [checked]; EVM guide not opened | TI; EVM page lists firmware/GUI only, no hardware files [checked] | — | — | **PASS** | 0–36 V bus, 40 V abs, ±81.92 mV shunt, 0x40–0x4F, shutdown 0.5 µA. Shunts [calc]: 2 mΩ (≥ 2 W) battery, 10 mΩ Starlink. Bus side only, never PV. LCSC C49851 (easyeda2kicad fetch OK) |
| Starlink buck-boost | TI LM5176: https://www.ti.com/product/LM5176; LM5176EVM-HP, Altium CAD zip SNVR491 | SNVSAI1D, Aug 2021 [checked] | TI; EVM under TI Standard T&Cs for Evaluation Items [checked] | — | — | **PASS WITH CHANGES** | 4.2–55 V, 60 V abs. EVM is 12 V/12 A, so recompute for 15 V/5 A. TI suggests LM51770/LM51772 as newer: compare at checkpoint 2. LCSC C442493 (stock not shown) |
| Starlink buck-boost (alt) | TI TPS55289: https://www.ti.com/product/TPS55289; TPS55289EVM (user guide SLVUCF2 only) | SLVSGA9A, Aug 2022 [checked] | TI | — | — | **PASS WITH CHANGES** (not preferred) | Integrated, so smaller. But 30 V VIN (35 V abs), output off by default until an I2C write (breaks hardware fail-safe ON), and 8 A inductor limit (only 60 W at a 10 V bus). Not on LCSC [snippet] |
| Starlink buck-boost (alt) | TI LM5177: https://www.ti.com/product/LM5177; LM5177EVM-HP (layout zip SNVR526A only) | SNVSBU4F, Jan 2025 [checked] | TI | — | — | **PASS WITH CHANGES** (backup) | 3.5–60 V, 85 V abs. Not found on LCSC. TI names LM51770 as drop-in |
| Starlink buck-boost (alt) | ADI LT8390 / LT8390A, demo DC2598A **[could not open]** | — | — | — | — | **NOT ASSESSED** | analog.com unreachable |
| Pi 5.1 V / 5 A buck | TI LM61460: https://www.ti.com/tool/LM61460EVM (user guide SNVU621) | SNVSBD5D, Jul 2022 [checked] | TI | — | — | **PASS WITH CHANGES** | 3–36 V, 42 V abs, 6 A. EVM is 5 V/6 A; recompute for 5.15–5.2 V. JLC C1855832 (Q1 variant, Extended). Note: "LMR33650" does not exist (TI 404) |
| Pi buck (alt) | TI LM61495 (SNVSBZ4A) / LMR51450 (SLUSEP7) | [checked] | TI | — | — | PASS (oversized) / PASS WITH CHANGES (no margin at 5 A) | Backups only |
| Pi USB-C power | USB Type-C Spec R2.0: https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf; Raspberry Pi white paper RP-009856-WP-1 | Aug 2019; Mar 2026 [checked] | USB-IF spec; RPi white paper CC BY-ND | — | — | **PASS WITH CHANGES** | Rp 10 kΩ = 3 A. config.txt `usb_max_current_enable=1` + EEPROM `PSU_MAX_CURRENT=5000`. **No open 5 V/5 A PD-source reference found.** TPS25751D 5 A path [snippet only] |
| MCU (if STM32G0) | ST AN5096 **[could not open]** (Rev 3, Feb 2021 [snippet]); STM32G031 datasheet DS12992 Rev 4 [mirror: https://docs.rs-online.com/a139/A700000014517906.pdf]; Nucleo-G031K8 schematic MB1455 [snippet: st.com.cn] | — | ST Open Platform License for Nucleo [snippet] | — | — | **NOT ASSESSED** | Stop1 3.7 µA typ, Standby 0.6 µA [mirror]. Two I2C peripherals [mirror]. Retry st.com |
| MCU (if RP-series) | Raspberry Pi "Hardware design with RP2040" RP-008279-DS-2 + Minimal-KiCAD.zip (RPI-RP2040-MINIMAL_R3-S1); RP2350 RP-008280-DS-2 + Minimal-KiCAD.zip (RPI-RP2350A-MINIMAL_R4-S1) | as listed [checked] | **MIT**, © 2026 Raspberry Pi Ltd [checked LICENSE.txt]; "guidance only" | — | — | **PASS** (as a reference) | Keep the MIT notice. RP2040 dormant 0.18 mA typ (core only) [checked]. RP2350 figure not extracted |
| RTC | ADI DS3231M datasheet **[could not open]**; DigiKey highlight [checked]: ±5 ppm, SO-8/16, 2.3–5.5 V | — | — | — | — | **NOT ASSESSED** | Lifecycle, VBAT current and 0x68 address not confirmed from primary. LCSC C107410 (DS3231MZ+TRL) |
| RTC layout reference | Adafruit DS3231 breakout: https://github.com/adafruit/Adafruit-DS3231-Precision-RTC-Breakout-PCB | 1d60495b, 2021-08-04 [checked] | **CC BY-SA 3.0** | — | — | **PASS WITH CHANGES** (layout reference only) | Eagle. The files name "DS3231" /SO, **not DS3231SN** as the spec says. CR1220 cell. Copying layout triggers attribution + share-alike |
| Sensor breakout: BME688 | SparkFun Qwiic Environmental Sensor BME688: https://github.com/sparkfun/Qwiic_Environmental_Sensor_BME688 | 5edfc65e, 2022-05-05 [checked] | **CC BY-SA 4.0** (hardware) | — | — | **PASS WITH CHANGES** | Eagle (needs a KiCad redraw; CLI cannot import schematics). ADR jumper selects 0x76/0x77. Breakout must carry attribution + CC BY-SA |
| Sensor breakout: BME688 (alt) | Adafruit BME680 PCB (used for the BME688 product 5046): https://github.com/adafruit/Adafruit-BME680-PCB | 2d1e857d, 2022-02-08 [checked] | CC BY-SA 3.0 | — | — | PASS WITH CHANGES (backup) | No BME688-specific repo exists |
| Sensor breakout: SHTC3 | SparkFun Humidity Sensor SHTC3: https://github.com/sparkfun/SparkFun_Humidity_Sensor_SHTC3; Adafruit SHTC3 PCB: https://github.com/adafruit/Adafruit-SHTC3-PCB | 89ecc1a1 2020-05-08; 762d5a5d 2020-06-16 [checked] | CC BY-SA 4.0; CC BY-SA 3.0 | — | — | **PASS WITH CHANGES** | Fixed 0x70. Prefer SparkFun (has a PDF schematic, Qwiic) |
| BME688 part | Bosch BME688 product page [checked]; datasheet BST-BME688-DS000 (encrypted PDF, **could not read**) | — | — | — | — | **NOT ASSESSED** | −40–85 °C, LGA-8 3×3, 1.71–3.6 V. Not in the KiCad libs; compare pinout with BME680 once the datasheet is readable |
| Env 3 Click (replaced) | MikroE Environment 3 Click schematic v101 (SparkFun-hosted copy): https://cdn.sparkfun.com/assets/5/f/c/9/4/Schematic-19113-Environment_3_Click.PDF | v101 [checked] | No license stated; reference only | — | — | Reference only | mikroe.com 403 |
| Relay 3 Click (replaced) | MikroE Relay 3 Click doc (third-party copy https://static.chipdip.ru/lib/992/DOC011992482.pdf) | — | — | — | — | **NOT ASSESSED** | Schematic not found. Two SRD-05VDC relays; NC is the coil-off default. Reference only; we're replacing it |
| Coin cell + holder | Panasonic CR2032/BR2032 datasheets (encrypted, **could not read**); Keystone 3034 **[could not open]** | — | — | — | — | **NOT ASSESSED** | BR2032 −30/+80–85 °C, CR2032 +60 °C [snippet]. Keystone 3034 ~4.06 mm tall [snippet] |
| Witty Pi 5 HAT+ (bought module; logic reference) | UUGear Witty-Pi-5-Firmware: https://github.com/uugear/Witty-Pi-5-Firmware; Witty-Pi-5-Software: https://github.com/uugear/Witty-Pi-5-Software | ea7645a1 (2026-10-19, fw v1.7); a2ffccb9 (2026-10-19, v5.3.1) [checked] | **BSD-3-Clause**, © 2025 UUGear | — | — | **PASS WITH CHANGES** (logic reference) | RP2350, pico-sdk 2.2.0. Register map in `src/i2c.h` (0x51; reg 0x11 DEFAULT_ON_DELAY). Keep the copyright and disclaimer; no endorsement use. Open issue #4 (hot-standby status) not relevant. Reuse is logic only |
| Witty Pi 5 HAT+ user manual | UUGear: https://www.uugear.com/doc/WittyPi5_UserManual.pdf | Rev 1.03, PDF dated 2026-06-17 [checked] | © 2026 Dun Cat B.V. (UUGear); documentation, no reuse of content | Interface facts only | — | **PASS** (as integration reference) | VIN 6–30 V on a KF350-2P terminal; I2C only (plus ID_SD/ID_SC for its HAT+ EEPROM); 0.7 mA hibernation, 2.5–3 mA with the Pi attached; −30–80 °C, 0–80 % RH non-condensing (design_review W4a) |
| SPARROW (software changes) | microsoft/SPARROW: https://github.com/microsoft/SPARROW | f790f3dc626a (2026-10-16) [checked] | **MIT** © Microsoft | — | — | n/a (change list) | Line refs in design_review H4, H5, M4, M5. Found two bugs or hazards: H20/H22 ×100, and HEX writes of 24 V settings |
| VE.Direct protocol | Victron "VE.Direct Protocol": https://www.victronenergy.com/upload/documents/VE.Direct-Protocol-3.32.pdf | History to 3.34 (2025-04-14) [checked] | Victron public document | — | — | **PASS** (reference) | 19200 8N1, 1 s blocks, checksum = mod-256 sum of the block equals 0, ≤ 22 fields. IL/LOAD only on load-output models |
| Pi 5 config facts | raspberrypi/documentation @7376533; raspberrypi/firmware overlays README @f2491b7 | [checked] | CC BY-SA 4.0 (docs) [not checked] | — | — | n/a | gpio-shutdown default GPIO3; gpio-poweroff default GPIO26; `uart0-pi5` for GPIO14/15; POWER_OFF_ON_HALT behaviour |

## Audit pass 2 (2026-10-28): supersedes the matching rows above

| Block | Source + URL | Revision/commit | License | What was reused | Changes made | Audit verdict | Notes |
|---|---|---|---|---|---|---|---|
| MPPT | LT8491 datasheet [mirror]: https://www.radiolocman.com/datasheet/pdf.html?di=168165; Mouser listing https://www.mouser.com/datasheet/2/609/LT8491-1775983.pdf | **Rev 0 (Jan 2020)**; a snippet says no newer revision; no errata section | ADI datasheet | — | — | **PASS WITH CHANGES** | Abs max 80 V, TBAT default 0–50 °C and I2C 0x10/0x19/0x20/0x29 confirmed. **Changes:** (1) charge limit is hardware only (RSENSE2) and caps battery + load (audit_report A1); (2) one-time EEPROM programming, since the factory default doesn't auto-charge (A2); (3) I2C pulled down when unpowered, so isolate it (A3); (4) fit the SWENO night disconnect (A4); (5) MODE high (DCM); (6) ≤ 100 kHz I2C with clock stretching. Stock **4** (C3682882) |
| MPPT demo | DC2703A-A-KIT demo manual [mirror]: https://static.chipdip.ru/lib/537/DOC030537583.pdf | Rev 0 | ADI evaluation terms: "FOR EVALUATION PURPOSES ONLY", no redistribution | — | — | **PASS WITH CHANGES** (topology/parts reference only) | 17–54 V in, 14.2 V / 16.6 A out. L1 Würth 7443641000 10 µH 30 A. FETs BSC028N06NS / BSC016N06NS / BSC010NE2LSI. Design ZIP not obtained (analog.com unreachable) |
| Starlink buck-boost | LM5176EVM-HP user guide https://www.ti.com/lit/pdf/snvu547; LM5176 https://www.ti.com/lit/ds/symlink/lm5176.pdf | SNVU547 May 2017; SNVSAI1D Aug 2021 [checked] | TI evaluation terms | — | — | **PASS WITH CHANGES** | Schematic + BOM in the guide. EN/UVLO: < 0.4 V shutdown, > 1.22 V run. EVM 6–36 V → 12 V/12 A; recompute for 15 V/5 A. Newer LM51772 (I2C, SNVSC22D) noted, not preferred: it adds I2C dependence. Stock 5,178 |
| Battery polarity | LM74500-Q1 https://www.ti.com/lit/ds/symlink/lm74500-q1.pdf; EVM SNOU172 https://www.ti.com/lit/pdf/snou172 | SNOSDB7 / SNOU172, Dec 2020 [checked] | TI | — | — | **PASS WITH CHANGES** | No reverse blocking (confirmed). IQ 80 µA, shutdown 0.9 µA. FETs ≤ 60 V. **Stock 0–1**; plan B is the SLVA139 P-FET (D15) |
| PV reverse | TI SLVAE57B §4.4 Fig. 4-8; SLVA139 Fig. 2; Infineon BSC070N10NS5 datasheet Rev 2.3 | [checked] | App notes / datasheet | — | — | **PASS WITH CHANGES** | Low-side N-FET, 100 V 7 mΩ (C534364, 18,361 in stock) + BZT52C12 gate zener. Bidirectional TVS or TVS after the FET. PV− must stay floating |
| Supervisor | TI TPS3701 https://www.ti.com/lit/ds/symlink/tps3701.pdf | [checked] | TI | — | — | **PASS WITH CHANGES** | 1.8–36 V, 7 µA, resistor hysteresis. C132788, 25,708 in stock. TPS3700 fails (18 V); TPS3762 has no stock |
| Witty Pi switch (alt) | TI TPS1663 SLVSET9G | Apr 2026 [checked] | TI | — | — | PASS WITH CHANGES (not preferred) | 60 V, 0.6–6 A limit, UVLO. **1.38 mA Iq** when on. C1849461 |
| Aux supply | TI LM5169P https://www.ti.com/lit/ds/symlink/lm5169.pdf; LM5169PEVM | SNVSBS7B Dec 2024 [checked] | TI | — | — | **PASS** | 120 V abs max, 10 µA PFM, 3.3 V direct. C5439798, 2,034 in stock. A 100 V LDO fails (about 1.7 W) |
| Pi I2C isolation | TI TCA9803 https://www.ti.com/lit/ds/symlink/tca9803.pdf | SCPS267B Feb 2020 [checked] | TI | — | — | **PASS WITH CHANGES** | Pi on the A side (powered-off high-Z). No external pull-ups on the B side. C2687966, 6,068 in stock. TCA9517A rejected (1.5 mA) |
| Pi GPIO isolation | SN74AXC4T774 (SCES898C), SN74LVC2T45 (SCES516N), SN74LVC1G07 | [checked] (1G07 powered-off behaviour not checked) | TI | — | — | **PASS WITH CHANGES** | Ioff confirmed. NRST open-drain. Defined pulls when the Pi is off |
| MCU | STM32G031 DS12992 Rev 4 [mirror: https://docs.rs-online.com/a139/A700000014517906.pdf]; AN2606 Rev 61 [mirror] | Jun 2025 / Jan 2024 | ST | — | — | **PASS WITH CHANGES** | Bootloader on USART1/2 and I2C1/2. On UFQFN28, USART1 is remapped to PA11/PA12. G031G8U6 C432211, 8,476 in stock (K8T6 only 89). AN5096 and the Nucleo license still not assessed |
| BME688 | Bosch BST-BME688-DS000-03 https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme688-ds000.pdf | rev 1.3, Feb 2024 [checked] | Bosch datasheet | — | — | **PASS WITH CHANGES** | 0x76/0x77 via SDO (must not float). LGA-8 3×3. −40–85 °C. Vent airflow required. C3664478, 5,092 in stock |

## Layout references (2026-11-02, before routing)

| Block | Source + URL | Revision/commit | License | What was reused | Changes made | Audit verdict | Notes |
|---|---|---|---|---|---|---|---|
| MPPT power-stage layout | LT8705 datasheet "Circuit Board Layout Checklist" + Fig. 13a (pp. 35-36), via the dtsheet.com mirror https://dtsheet.com/doc/419081/liner-lt8705 (PDF https://s1.dtsheet.com/store/data/000419081.pdf); text saved in `refs/lt8705_layout.txt` [checked] | 8705p (pre-ADI Linear revision; current ADI revision unknown, analog.com unreachable) | Datasheet | Inline FET row order COUT/M4/M3/RSENSE/M2/M1/CIN (Fig. 13a); checklist rules (plane, SW copper cuts, Kelvin sense pairs, bypass placement) | Inductor on the top side under the row (board is top-side only); gate traces 12-30 mm; CSP/CSN pair ~27-31 mm | **PASS WITH CHANGES** | The LT8491 DS p.76 refers to this checklist. Bullet-by-bullet status in `docs/placement/mppt.md` |
| MPPT power-stage layout | DC2703A-A-KIT demo manual Rev 0, Fig. 5 "Top Side" photo (p.12), chipdip mirror https://static.chipdip.ru/lib/537/DOC030537583.pdf [checked] | Rev 0 | ADI evaluation terms (reference only) | Grouping only: M2, RSENSE and M3 adjacent; M1 beside M2, M4 beside M3; CIN/COUT ceramics beside them | Our inductor is top-side (theirs is not on the top side); 4 FETs in a row instead of a column | **PASS WITH CHANGES** (reference only) | Design ZIP / Gerbers still **not obtained** (analog.com unreachable); only the photo was used |
| Starlink power-stage layout | LM5176EVM-HP user guide SNVU547 Figs. 25-30 (6 layers), https://www.ti.com/lit/pdf/snvu547 [checked] | May 2017 | TI evaluation terms | Checked against our starlink placement: inductor between the SW1/SW2 pours, buck and boost hot loops closing on a central GND, as ours | None (placement already matched) | **PASS** | Our deviations (boot/VCC caps 3-8 mm, ~20 mm gate traces) are recorded in `docs/placement/starlink.md` |

## Retry list (sources not reached)

1. analog.com: LT8491 product page (to confirm Rev 0 is still current), DC2703A design
   ZIP.
2. st.com: AN5096 latest, Nucleo-G031K8 (MB1455) schematic and license.
3. Bosch HSMI handling guide for the BME688.
4. The surge-arrester type for floating PV (audit_report A7).
