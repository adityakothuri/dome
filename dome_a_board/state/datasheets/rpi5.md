# Raspberry Pi 5 (Raspberry Pi Ltd) : the load of blocks B10 (Pi 5 V back-power) and B11 (HAT+ ID EEPROM), far end of the Pi harness

Retrieved 2026-11-29. Sources are Raspberry Pi Ltd's own published documents only. Nothing here is from memory. Where the official documents are silent it is listed under NOT FOUND, and they are silent on most of the electrical limits we wanted.

This is a bought board, not an IC, so the template is adapted (as in `hat_plus.md`): sources, 40-pin table, power facts with quotes, then CONCERNS and NOT FOUND.

## 0. Sources and how each is cited

PDFs (page = the `=== PAGE N ===` marker in the text file, cited as (p.N)):

| Tag | Document | URL | Local copy |
|---|---|---|---|
| [PB] | "Raspberry Pi 5" product brief, "Published November 2026" (p.1), 8 pages | https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-product-brief.pdf | `refs/datasheets/rpi5_product_brief.pdf`, `txt/rpi5_product_brief.txt` |
| [MD] | "Drawing: Raspberry Pi 5" mechanical drawing, 1 page | https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf (same file as https://pip.raspberrypi.com/documents/RP-008347-DS) | `refs/datasheets/rpi5_mechanical_drawing.pdf`, `txt/rpi5_mechanical_drawing.txt` |
| [PSU] | "Raspberry Pi 27W USB-C Power Supply" product brief, "Published October 2023" (p.1), 12 pages | https://datasheets.raspberrypi.com/power-supply/27w-usb-c-power-supply-product-brief.pdf | `refs/datasheets/rpi5_27w_psu_product_brief.pdf`, `txt/rpi5_27w_psu_product_brief.txt` |
| [HAT] | "Raspberry Pi HAT+ Specification", build-date 2024-12-05 | https://pip.raspberrypi.com/documents/RP-008281-DS | already in repo: `refs/datasheets/hat_plus_spec.pdf`; all its facts are in `state/datasheets/hat_plus.md` and are only cross-referenced here |
| [RP1] | "RP1 Peripherals", build-date 2023-11-07, build-version b9b6f74-clean, 94 pages | https://pip.raspberrypi.com/documents/RP-008370-DS (listed in the portal's Raspberry Pi 5 category) | `refs/datasheets/rpi5_rp1_peripherals.pdf`, `txt/rpi5_rp1_peripherals.txt` |
| [PMIC] | White paper "Extra PMIC features: Raspberry Pi 4, Raspberry Pi 5, and Compute Module 4", 2024-07-09, 8 pages | https://pip.raspberrypi.com/documents/RP-004340-WP | `refs/datasheets/rpi5_pmic_features_whitepaper.pdf`, `txt/rpi5_pmic_features_whitepaper.txt` |
| [CM5] | "Raspberry Pi Compute Module 5" datasheet, 39 pages. **A different product.** Used only as a labelled sister-product data point, never as a Pi 5 limit | https://pip.raspberrypi.com/documents/RP-008180-DS | `refs/datasheets/rpi5_cm5_datasheet.pdf`, `txt/rpi5_cm5_datasheet.txt` |

HTML documentation pages (cited by section heading):

| Tag | Page | URL | Local text |
|---|---|---|---|
| [DOC-GPIO] | Raspberry Pi hardware, "40-pin GPIO header" | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio | `refs/datasheets/txt/rpi5_docs_gpio_header.txt` |
| [DOC-PSU] | Raspberry Pi hardware, "Power supply" | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply | `txt/rpi5_docs_power_supply.txt` |
| [DOC-BTN] | Raspberry Pi hardware, "Power button" | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-button | `txt/rpi5_docs_power_button.txt` |
| [DOC-BL] | Raspberry Pi hardware, "Raspberry Pi bootloader configuration" | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#raspberry-pi-bootloader-configuration | `txt/rpi5_docs_bootloader_config.txt` |
| [DOC-FLOW] | Raspberry Pi hardware, "EEPROM boot flow" | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#eeprom-boot-flow | `txt/rpi5_docs_boot_flow.txt` |
| [DOC-USB] | Raspberry Pi hardware, "Universal Serial Bus (USB)" | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#universal-serial-bus-usb | `txt/rpi5_docs_usb.txt` |
| [DOC-RTC] | Raspberry Pi hardware, "Real Time Clock (RTC)" | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#real-time-clock-rtc | `txt/rpi5_docs_rtc.txt` |
| [DOC-CFG] | config.txt, "Monitoring voltage" | https://www.raspberrypi.com/documentation/computers/config_txt.html#monitoring-voltage | `txt/rpi5_docs_config_txt_monitoring.txt` |
| [DOC-SBC] | Classic single-board computers, "Raspberry Pi 5" | https://www.raspberrypi.com/documentation/computers/sbcs.html | `txt/rpi5_docs_sbcs_pi5.txt` |
| [DOC-GS] | Getting started, "Recommended power supply" | https://www.raspberrypi.com/documentation/computers/getting-started.html | `txt/rpi5_docs_getting_started_power.txt` |

**How the HTML text was obtained (read this before trusting a quote).** www.raspberrypi.com answers `curl` with a Cloudflare 403, so the pages could not be saved directly. The local text files are Raspberry Pi Ltd's own AsciiDoc source for those pages, from their repository github.com/raspberrypi/documentation (branch master, commit fe7c672 of 2026-11-23); the exact source file is named on line 2 of each text file. The live raspberrypi.com pages were then read with a page-fetch tool on 2026-11-29 and the quotes below were confirmed present under the stated headings: the whole 40-row pin table (pin, name, type), and every quote in sections 2 to 7 from [DOC-GPIO], [DOC-PSU], [DOC-BTN], [DOC-BL], [DOC-CFG], [DOC-SBC], [DOC-GS]. These were **not** individually confirmed on the live page and rest on the source file only: the [DOC-USB] quotes, the [DOC-RTC] quote, the [DOC-FLOW] sentence about the power button replacing GPIO 3, and the "stable 5 V DC input" sentence from the page introduction. (The live page was confirmed to mention `usb_max_current_enable=1` in the Raspberry Pi 5 boot differences section.) The official pinout figure was downloaded from the live site (https://www.raspberrypi.com/documentation/computers/images/GPIO-Pinout-Diagram-2.png) and looked at; it agrees with the table.

## 1. The 40-pin GPIO header

### 1.1 Layout

- "a 40-pin general-purpose input/output (GPIO) header, distributed across two rows of 20 pins, with standard 2.54 mm pin pitch" ([DOC-GPIO], opening paragraph).
- "On *classic SBCs* and *Zero* models, Pin 1 is located in the lower-left corner of the header; pin 40 is located at the diagonally opposite, upper-right corner of the header." ([DOC-GPIO], "Pin layout"). In the official figure the odd pins 1 to 39 are one row and the even pins 2 to 40 the other; pins 1 and 2 are at the end of the header nearest the board corner away from the USB/Ethernet connectors (figure "Raspberry Pi pinout diagram", [DOC-GPIO], "Pin layout").
- "Physical pin numbers (1 to 40) don't match the logical GPIO identifiers used in code. For example, `GP17` is physically located at pin 11 on a Raspberry Pi board." ([DOC-GPIO], "GPIO pin labels and positions").
- Counts: Power 4: "`3V3` (2)", "`5V` (2)"; Ground 8; GPIO 26 ("`GP2` to `GP27`"); ID EEPROM 2 ("`GP0` and `GP1`") ([DOC-GPIO], "Pin types", table "Pin types, quantity, and purpose").
- "NOTE: GPIO pins 0 and 1, sometimes named `GPIO 0 (ID_SD)` and `GPIO 1 (ID_SC)`, respectively, are reserved for special-purpose use. Physically, these pins correspond with pins 27 and 28 on a Raspberry Pi board." ([DOC-GPIO], "Pin types").
- [PB] says only "Raspberry Pi standard 40-pin GPIO header" (p.3). [MD] carries board dimensions only: no pin numbers, no pin 1 mark, no header position that came through as text (p.1).

### 1.2 Full pin table

Columns "Pin", "Name", "Typical function" are verbatim from the table "Pin names, types, and typical functions" ([DOC-GPIO], "Pin functions"). "Figure label" is the label printed against that pin number in the official figure "Raspberry Pi pinout diagram" (same section, image GPIO-Pinout-Diagram-2.png). "RP1 I2C / UART function" is from [RP1] Table "GPIO function selection" (p.16 for GPIO 0 to 21, p.17 for GPIO 22 to 27), only the columns relevant to us (a2 UART and a3 I2C, plus a4 for GPIO 14/15); it is the only official place that gives the I2C controller **number**.

| Pin | Name | Figure label | Typical function (verbatim) | RP1 I2C / UART function (p.16) |
|---|---|---|---|---|
| 1 | 3V3 | 3V3 power | Transmits power as output to attached peripherals at 3.3 V | |
| 2 | 5V | 5V power | Provides 5 V power output to peripherals, or accepts 5 V power input to power a Raspberry Pi (for example, through a PoE+ HAT or third-party HAT) | |
| 3 | GP2 | GPIO 2 (SDA) | Serial Data Line (SDA); transmits data to and from an I2C device; this pin has a 1.8 kΩ on-board pull-up resistor to 3.3 V | I2C1_SDA (a3); UART1_CTS (a2) |
| 4 | 5V | 5V power | Provides 5 V power output to peripherals, or accepts 5 V power input to power a Raspberry Pi (for example, through a PoE+ HAT or third-party HAT) | |
| 5 | GP3 | GPIO 3 (SCL) | Serial Clock Line (SCL); provides a clock signal that synchronises communication between your Raspberry Pi and an I2C device; this pin has a 1.8 kΩ on-board pull-up resistor to 3.3 V | I2C1_SCL (a3); UART1_RTS (a2) |
| 6 | GND | Ground | Completes an electrical circuit connected to power | |
| 7 | GP4 | GPIO 4 (GPCLK0) | `GPCLK0`; clock output | I2C2_SDA (a3); UART2_TX (a2) |
| 8 | GP14 | GPIO 14 (TXD) | Transmit Data (TXD); sends serial (UART) data to a connected device | UART0_TX (a4); I2C3_SDA (a3); UART4_CTS (a2) |
| 9 | GND | Ground | Completes an electrical circuit connected to power | |
| 10 | GP15 | GPIO 15 (RXD) | Receive Data (RXD); receives serial (UART) data from a connected device | UART0_RX (a4); I2C3_SCL (a3); UART4_RTS (a2) |
| 11 | GP17 | GPIO 17 | SPI chip enable (`CE1`) | |
| 12 | GP18 | GPIO 18 (PCM_CLK) | PCM clock or SPI chip enable (CE0) | |
| 13 | GP27 | GPIO 27 | (blank) | |
| 14 | GND | Ground | Completes an electrical circuit connected to power | |
| 15 | GP22 | GPIO 22 | (blank) | I2C3_SDA (a3) (p.17) |
| 16 | GP23 | GPIO 23 | (blank) | I2C3_SCL (a3) (p.17) |
| 17 | 3V3 | 3V3 power | Transmits power as output to attached peripherals at 3.3 V | |
| 18 | GP24 | GPIO 24 | (blank) | |
| 19 | GP10 | GPIO 10 (MOSI) | MOSI; sends data from your Raspberry Pi to a SPI device | I2C1_SDA (a3); UART3_CTS (a2) |
| 20 | GND | Ground | Completes an electrical circuit connected to power | |
| 21 | GP9 | GPIO 9 (MISO) | MISO; receives data from a SPI device | I2C0_SCL (a3); UART3_RX (a2) |
| 22 | GP25 | GPIO 25 | (blank) | |
| 23 | GP11 | GPIO 11 (SCLK) | Serial clock (`SCLK`); provides a clock signal for SPI | I2C1_SCL (a3); UART3_RTS (a2) |
| 24 | GP8 | GPIO 8 (CE0) | SPI chip enable (`CE0`) | I2C0_SDA (a3); UART3_TX (a2) |
| 25 | GND | Ground | Completes an electrical circuit connected to power | |
| 26 | GP7 | GPIO 7 (CE1) | SPI chip enable (`CE1`) | I2C3_SCL (a3); UART2_RTS (a2) |
| 27 | GP0 | GPIO 0 (ID_SD) | I2C (`ID_SD`); used to identify a HAT | I2C0_SDA (a3); UART1_TX (a2) |
| 28 | GP1 | GPIO 1 (ID_SC) | I2C (`ID_SC`); used to identify a HAT | I2C0_SCL (a3); UART1_RX (a2) |
| 29 | GP5 | GPIO 5 | (blank) | I2C2_SCL (a3); UART2_RX (a2) |
| 30 | GND | Ground | Completes an electrical circuit connected to power | |
| 31 | GP6 | GPIO 6 | (blank) | I2C3_SDA (a3); UART2_CTS (a2) |
| 32 | GP12 | GPIO 12 (PWM0) | Pulse Width Modulation (`PWM0`) output | I2C2_SDA (a3); UART4_TX (a2) |
| 33 | GP13 | GPIO 13 (PWM1) | Pulse Width Modulation (`PWM1`) output | I2C2_SCL (a3); UART4_RX (a2) |
| 34 | GND | Ground | Completes an electrical circuit connected to power | |
| 35 | GP19 | GPIO 19 (PCM_FS) | PCM frame sync (`PCM_FS`) or MISO (receives data from a SPI device) | |
| 36 | GP16 | GPIO 16 | SPI chip enable (`CE2`) | |
| 37 | GP26 | GPIO 26 | (blank) | |
| 38 | GP20 | GPIO 20 (PCM_DIN) | PCM (`PCM_DIN`); audio data in | |
| 39 | GND | Ground | Completes an electrical circuit connected to power | |
| 40 | GP21 | GPIO 21 (PCM_DOUT) | PCM (`PCM_DOUT`); audio data out | |

Summary for the harness, all from the table above:

- **5V: pins 2 and 4** (two pins only).
- **3V3: pins 1 and 17.**
- **GND: pins 6, 9, 14, 20, 25, 30, 34, 39** (eight pins).
- **GPIO2 (SDA): pin 3. GPIO3 (SCL): pin 5.** These are RP1 function I2C1_SDA / I2C1_SCL ([RP1] p.16). The names "SDA1" / "SCL1" are not used in any official document read; the official names are "SDA" / "SCL" ([DOC-GPIO]) and "I2C1_SDA" / "I2C1_SCL" ([RP1]).
- **GPIO0 (ID_SD): pin 27. GPIO1 (ID_SC): pin 28.** RP1 function I2C0_SDA / I2C0_SCL ([RP1] p.16). Agrees with `hat_plus.md` section 4.1 (ID_SD = GPIO0 = data, ID_SC = GPIO1 = clock).
- **GPIO14 (TXD): pin 8. GPIO15 (RXD): pin 10.** RP1 function UART0_TX / UART0_RX ([RP1] p.16).

### 1.3 Electrical facts about the pins

- "`GP2` (SDA) and `GP3` (SCL) have fixed 1.8 kΩ resistors. You can control pull-up or pull-down configuration for other pins through software." ([DOC-GPIO], "Inputs"). The pin table says "1.8 kΩ on-board pull-up resistor to 3.3 V" (pins 3 and 5). The HAT+ spec says "~2K ohm" ([HAT] p.5, see `hat_plus.md`). Use 1.8 kΩ.
- "WARNING: Raspberry Pi GPIO pins operate at 3.3 V and aren't 5 V tolerant. Only the 5 V power pins are designed to supply 5 V power. Never apply 5 V directly to a GPIO pin because this can cause permanent damage to your Raspberry Pi's SoC." ([DOC-GPIO], "Inputs").
- "An individual GPIO pin can supply up to 16 mA to an attached device, and all GPIO pins combined can supply a maximum total current of 50 mA." ([DOC-GPIO], "Outputs"). Same numbers in [DOC-PSU], "Typical power requirements": "GPIO pins (combined) | 50 mA maximum", "GPIO pin (individual) | Up to 16 mA". These are signal-pin limits, not the 5V / 3V3 / GND power pins.
- "There are two 5 V pins and two 3.3 V pins in the 40-pin GPIO header, as well as a number of ground (`GND`) pins. These pins can't be reconfigured. The remaining pins are general-purpose 3.3 V pins, high outputs are set to 3.3 V and inputs are 3.3 V-tolerant." ([DOC-GPIO], "Voltage specifications").
- RP1 (Pi 5) GPIO levels, table "Voltage specifications for GPIO pins on RP1 products" ([DOC-GPIO], "RP1 products"): VIL 0 to 0.8 V; VIH 2.0 to 3.3 V; input leakage max 3 µA; VOL max 0.4 V; VOH min 2.9 V; pull-up 37 / 55 / 86 kΩ (min / typ / max); pull-down 35 / 55 / 98 kΩ.
- Power-on state: "Following a power-on reset, GPIO pins are generally configured as inputs. The default pull states are also applied ... Most GPIOs have a default pull applied." ([DOC-GPIO], "Power-on states"). The per-pin default pull for RP1 is not in this page (it points at the BCM2835 datasheet, which is not the Pi 5's chip).
- 3V3 and 5V pins are for "compatible, low-current peripherals" ([DOC-GPIO], "Pin types" table, Power row, "Primary purpose"). No number is given.

## 2. Powering a Pi 5 through the 5V header pins

What the official documents say, all of it:

1. The 5V pins are a documented power input: pins 2 and 4 each "Provides 5 V power output to peripherals, or accepts 5 V power input to power a Raspberry Pi (for example, through a PoE+ HAT or third-party HAT)" ([DOC-GPIO], "Pin functions" table).
2. Nominal voltage: "All models require a 5.1V supply, but the current required generally increases according to model." ([DOC-PSU], "Power supply", first paragraph). Elsewhere: "all boards are powered by a stable 5 V DC input" (Raspberry Pi hardware page introduction, https://www.raspberrypi.com/documentation/computers/raspberry-pi.html, source file raspberry-pi/introduction.adoc; source file only, not re-checked on the live page), and "5 V at 5 A; 5 V at 3 A limits peripherals to 600 mA" for "Raspberry Pi 5 and Raspberry Pi 500" ([DOC-GS], "Recommended power supply" table) with "NOTE: The recommended voltage requirements shown here are measured at the plug, not the supply. Allow for voltage loss in the cable, especially if your power supply cable is removable." ([DOC-GS], same section).
3. Power class: "5V/5A DC power via USB-C, with Power Delivery support" ([PB] p.3). "The PMIC supports a 5 V at 5 A (25 W) profile to accommodate USB devices that use more power." ([DOC-SBC], "Raspberry Pi 5", feature list). Recommended PSU current capacity for Raspberry Pi 5: "5.0A"; maximum total USB peripheral current draw "1.6A (600mA if using a 3A power supply)"; typical bare-board active current "800mA" ([DOC-PSU], "Typical power requirements" table).
4. Lower limit, three statements:
   - "On all models of Raspberry Pi since the Raspberry Pi B+ (2014) except the Zero range, there is low-voltage detection circuitry that will detect if the supply voltage drops below 4.63 V (±5%). This will result in an entry being added to the kernel log." ([DOC-PSU], "Power supply warnings").
   - "If the voltage drops below 4.63 V (±5%), the Arm cores and the GPU are throttled back, and a message indicating the low voltage state is added to the kernel log." ([DOC-CFG], "Monitoring voltage").
   - "It is essential to keep the supply voltage above 4.8 V for reliable performance." ([DOC-CFG], "Monitoring voltage").
   - Arithmetic on the first two (mine): 4.63 V ±5% is 4.40 V to 4.86 V.
   - Consequence stated: "Low quality power supplies can corrupt storage or cause unpredictable behaviour within the Raspberry Pi." ([DOC-PSU], "Power supply warnings").
5. Upper limit: **NOT FOUND for the Pi 5.** No document read gives a maximum voltage for the 5V pins or the USB-C input, or an overvoltage threshold. The only overvoltage wording is that the PMIC reports a reset reason: "reset_event:: The PMIC reset reason, for example, watchdog, over- or under-voltage, over-temperature" ([DOC-PSU], "Power supplies and Raspberry Pi OS"); no level is given.
6. Sister product only (Compute Module 5, **not** the Pi 5 board, same PMIC family is not stated anywhere): CM5 5V input pins are "4.75 V to 5.25 V main power input" ([CM5] p.20); "The 5 V rail should rise monotonically to at least 4.75 V and remain above this level during operation." ([CM5] p.16); bring-up check "The voltage should remain above 4.75 V (including noise), ideally, staying above 4.9 V." ([CM5] p.29). This is the nearest official number to a Pi 5 input window; it is not a Pi 5 specification.
7. Protection and what is bypassed:
   - The only "bypass" statements are about measurement and about USB hubs. Measurement: "The PMIC has built-in ADCs that, among other things, can measure the supply voltage `EXT5V_V`." and "You can't see USB current or anything else connected directly to 5V, because this bypasses the PMIC." ([DOC-PSU], "Power supplies and Raspberry Pi OS").
   - USB back-powering: "The USB specification requires that USB devices must not supply current to upstream devices. If a USB device does supply current to an upstream device, then this is called back-powering. ... We don't recommended this because power supplied to the Raspberry Pi through the hub bypasses the protection circuitry built into the Raspberry Pi, leaving it vulnerable to damage in the event of a power surge." ([DOC-PSU], "Back-powering"). This paragraph is about powered USB hubs. It does **not** mention the 40-pin header.
   - What protection sits between the 5V header pins and the board, and whether header power bypasses it: **NOT FOUND.** No Pi 5 schematic is published (section 8).
   - The add-on side rule is in the HAT+ spec: "A Power HAT+ must only source current and tolerate accidental use while connected to USB-C power." ([HAT] p.10, see `hat_plus.md` section 3).
8. Current through the header when back-powered: the only official figures are the supply requirement, "Power HAT+s must be able to supply at least 3A at 5.1V, but we strongly recommend that Power HAT+s should support 5A at 5.1V." ([HAT] p.13, see `hat_plus.md`). No document states what current the two 5V header pins, the header, or the board's 5 V input path are rated to carry (section 5).
9. Hot-plug note: "Connecting a HAT can reset the PMIC. Always disconnect your device from the power supply before connecting a HAT." ([DOC-BTN], "Restart").

## 3. The official 27 W supply

- "Delivering a maximum of 5.1V, 5A, it supports USB PD (Power Delivery), so Raspberry Pi 5 can communicate with it and select the most appropriate power profile. This enables Raspberry Pi 5 to increase the USB current limit automatically from the default 600mA to 1.6A" ([PSU] p.2).
- "Output: 5.1V, 5A; 9V, 3A; 12V, 2.25A; 15V, 1.8A (Power Delivery)" ([PSU] p.3).
- "Cable: 1.2m 17AWG, white or black" ([PSU] p.3). Input "100 – 240Vac" (p.3).
- Output voltage tolerance: **NOT FOUND** (not in the brief). Ripple and noise: **NOT FOUND**. Load regulation, voltage at the plug under 5 A, hold-up: **NOT FOUND**. The brief has only the lines above, dimensions (p.4 to p.8) and safety text (p.9).
- "NOTE: No Raspberry Pi models support USB-PPS." ([DOC-PSU], "Recommended power supplies").

## 4. How the Pi 5 decides it may use the 5 A budget

Default behaviour (USB-C): "Raspberry Pi 5 provides 1.6 A of power to downstream USB peripherals when connected to a power supply capable of 5 A at +5 V (25 W). When connected to any other compatible power supply, Raspberry Pi 5 restricts downstream USB devices to 600 mA of power." ([DOC-PSU], "Typical power requirements", NOTE). "If the Raspberry Pi 5 firmware detects such a supply, it increases the USB current limit for peripherals to 1.6A, providing 5 W of extra power for downstream USB devices, and 5 W of extra onboard power budget." and "NOTE: The power budget is shared between the USB ports and the fan header." ([DOC-USB], "Raspberry Pi 5"; source file only, not re-checked on the live page).

The settings, exact names:

1. **`PSU_MAX_CURRENT`** (bootloader EEPROM configuration, edited with `sudo rpi-eeprom-config --edit`). Full official text: "Raspberry Pi 5 only. If set, this property instructions the firmware to skip USB power-delivery negotiation and assume that it is connected to a power supply with the given current rating. Typically, this is either set to `3000` or `5000` for either a low- or high-current capable power supply. Default: `""`" ([DOC-BL], "Configuration properties", "`PSU_MAX_CURRENT`"). So the SPEC's `PSU_MAX_CURRENT=5000` is the documented form. The text does not mention header power; it only says PD negotiation is skipped and the rating is assumed.
2. **`usb_max_current_enable`** (`/boot/firmware/config.txt`). The official pages do not define it in the config.txt reference. It appears in three places:
   - "USB boot is disabled by default when connected to a 3A power supply. Set `usb_max_current_enable=1` in `/boot/firmware/config.txt` to enable USB boot. Alternatively, you can press the power button a single time on a failed USB boot to temporarily enable `usb_max_current_enable` and continue booting. However, this setting will not persist after a reboot if enabled by pressing the power button." ([DOC-FLOW], "Differences on Raspberry Pi 5").
   - "To check the current status of power output to the USB ports on your Raspberry Pi 5, run: `$ vcgencmd get_config usb_max_current_enable`" ([DOC-PSU], "Typical power requirements").
   - "If the firmware sees a MODE1 Power HAT+, it automatically sets usb_max_current_enable=1." ([HAT] p.10, see `hat_plus.md`).
3. **HAT+ power declaration**: EEPROM address class "Power (MODE1)" and the overlay property `hat_current_supply` under `/chosen/power` ([HAT] p.7, p.8, p.10). All quotes are in `hat_plus.md` sections 3 and 4.6.
4. What the OS sees afterwards: "The bootloader passes information about the power supply through device-tree `/proc/device-tree/chosen/power`. Users will typically not read this directly." with entries "max_current:: The max current in mA", "uspd_power_data_objects:: A dump of the PDOs – debug for advanced users", "usb_max_current_enable:: Whether the current limiter was set to high or low", "usb_over_current_detected:: Whether any USB over current occurred during boot before transferring control to the OS", "reset_event:: The PMIC reset reason, for example, watchdog, over- or under-voltage, over-temperature" ([DOC-PSU], "Power supplies and Raspberry Pi OS"). These are the read-back points for a bench test.

What a header-powered Pi 5 does with **no** setting and no HAT+ EEPROM (what current it assumes, whether it warns, whether it limits USB to 600 mA): **NOT FOUND** as an explicit statement. The closest is the "any other compatible power supply ... 600 mA" note above, which is written about USB-C supplies.

## 5. Header pin current rating

**NOT FOUND.** No official document read gives a current rating for the 40-pin header contacts, for the 5V pins (2, 4), the GND pins or the 3V3 pins (1, 17). The only current figures attached to the header are the signal-pin limits (16 mA per pin, 50 mA combined, [DOC-GPIO] "Outputs") and "low-current peripherals" for the power pins ([DOC-GPIO] "Pin types"). [MD] and [PB] do not name the header part.

## 6. Power button, J2, off states

- "When you plug your Raspberry Pi into power for the first time, it will automatically turn on and boot into the operating system without having to push the button." ([DOC-BTN], "Power button").
- "If the Raspberry Pi board is turned off, but still connected to power, pressing the power button restarts the board." ([DOC-BTN], "Restart").
- "To force a hard shutdown, press and hold the power button." ([DOC-BTN], "Hard shutdown").
- "If you run Raspberry Pi OS Lite without a desktop, press the power button a single time to initiate a shutdown." ([DOC-BTN], "Power button", NOTE).
- J2: "The J2 jumper is located between the RTC battery connector and the board edge. This breakout allows you to add your own power button to Raspberry Pi 5 by adding a Normally Open (NO) momentary switch bridging the two pads. Briefly closing this switch will perform the same actions as the onboard power button." ([DOC-BTN], "Add your own power button"). **J2 is two pads on the Pi board, not a pin of the 40-pin header.**
- Wake: "The power button is used to wake up from PMIC `STANDBY` or `HALT` instead of `GPIO 3`." ([DOC-FLOW], "Differences on Raspberry Pi 5").
- Off-state power: "By default, the Raspberry Pi 5 consumes around 1 W to 1.4 W of power when turned off. ... `POWER_OFF_ON_HALT=1` ... This should drop the power consumption when powered down to around 0.01 W." ([DOC-PSU], "Decrease Raspberry Pi 5 wattage when turned off").
- `POWER_OFF_ON_HALT`: "If `1` and `WAKE_ON_GPIO=0` then `sudo halt` will switch off all PMIC outputs. This is lowest possible power state for halt but might cause problems with some HATs because 5V will still be on." and "On Raspberry Pi 5 and later, and on Raspberry Pi 500 and later, this places the PMIC in `STANDBY` mode where all outputs are switched off. There is no need to set `WAKE_ON_GPIO` and pressing the dedicated power button boots the device." Default "`1` on Compute Modules since CM5 and Keyboard models; otherwise `0`" ([DOC-BL], "`POWER_OFF_ON_HALT`").
- `WAIT_FOR_POWER_BUTTON`: "If this property and `POWER_OFF_ON_HALT` are both set to `1` then the bootloader will immediately power-off and wait for the power to be pressed on the first boot after the power supply has been removed. This means that instead of booting immediately after power-loss the system will wait for the power button to be pressed." Default "`0`" ([DOC-BL], "`WAIT_FOR_POWER_BUTTON`").
- RTC wake: "You can set a wake alarm, which switches the board to a very low-power state (approximately 3 mA)." ([DOC-RTC]; source file only).
- The signal name "PWR_BTN" does not appear in any Pi 5 document read. The Compute Module 5 datasheet calls its equivalent pin "PWR_BUT": "Pull low briefly to power on or off; hold low for more than 5 seconds to force CM5 to shut down." ([CM5] p.15, Table 3). That is CM5, not the Pi 5 J2 pads.

## 7. Other facts used below

- Operating temperature "0°C to 70°C" ([PB] p.3).
- "This product should be operated in a well ventilated environment, and if used inside a case, the case should not be covered." ([PB] p.5).
- "The connection of incompatible devices to Raspberry Pi 5 may affect compliance, result in damage to the unit, and invalidate the warranty." ([PB] p.5).
- [PMIC] contains no voltage thresholds. It documents only `vcgencmd measure_temp pmic` for Pi 5 and two ADC commands that are "CM4 only" (p.5), and says on Pi 5 "the ADCs are wired up to the USB-C power connector on CC1 and CC2" (p.4).

## 8. Pi 5 schematics

**Not published.** The product information portal's Raspberry Pi 5 category (https://pip.raspberrypi.com/categories/892-raspberry-pi-5, read 2026-11-29) lists: bumper product brief, case product brief, PCIe connector standard, mechanical drawing, product brief, image signal processor specification, M.2 HAT+ product brief, RP1 peripherals, two STEP models, plus Compliance and PCN subcategories. No schematic. The documentation page [DOC-SBC] links schematics for Pi 4B, 3B+, 3A+, 3B, A+ and B+ but for the Pi 5 links only the mechanical drawing (confirmed on the live page). A portal search for "schematic" returns none for the Pi 5.

## 9. CONCERNS for Dome A

Plan checked: 5.1 to 5.2 V at up to 5 A into the 5V header pins through a harness of up to 100 mm; ID EEPROM on ID_SD / ID_SC; an I2C link on GPIO2 / GPIO3.

1. **5 A goes through two header pins, and no official current rating exists for them.** The only 5V pins are 2 and 4 ([DOC-GPIO] table). At 5 A that is 2.5 A per contact if they share perfectly, more on one if a crimp is poor. Raspberry Pi publishes no rating for the header contacts (section 5), so the 80% connector derating rule in `_BRIEF.md` cannot be checked against a Pi-side number at all. The rating must come from the crimp housing / terminal maker for a 2.54 mm square-pin contact, and both 5V positions must be populated, each on its own wire. Return current has eight GND pins (6, 9, 14, 20, 25, 30, 34, 39); populate at least as many GND circuits as 5V circuits, and choose GND pins 6 and 9 (next to the 5V pins) first.
2. **No published maximum input voltage for the Pi 5, so "5.2 V" has no official ceiling to be checked against.** The Pi 5 documents say "5.1V supply" ([DOC-PSU]) and nothing about a maximum (section 2 item 5). The only official window is the sister CM5's "4.75 V to 5.25 V" ([CM5] p.20). Against that, a 5.2 V setpoint leaves 50 mV (under 1%) of headroom, which a buck's feedback tolerance, ripple and load-release overshoot can use up. Until a Pi 5 number is found, treat 5.25 V at the header as the working ceiling, keep the setpoint at 5.1 V nominal, and prove worst-case tolerance plus ripple plus transient stays under 5.25 V in `calcs/`. Raising the setpoint to cover harness drop is not supported by any Pi 5 document.
3. **Undervoltage threshold can be as high as 4.86 V, and Raspberry Pi says keep above 4.8 V.** 4.63 V ±5% = 4.40 to 4.86 V ([DOC-PSU], [DOC-CFG]); below it the "Arm cores and the GPU are throttled back" and storage corruption is warned of. The SPEC's floor of 5.0 V at the header at 5 A gives 0.14 V above the worst-case threshold. From a 5.1 V setpoint that is a 100 mV budget at 5 A, i.e. 20 mΩ total for eFuse on-resistance, board copper, both crimp contacts each way, wire out and back, and the Pi's two 5V pins. That is tight for a 100 mm harness with two contacts per polarity; the drop calculation is a gating item, and concern 2 limits how much setpoint can be added to fix it. Where the Pi measures this threshold (at the header or after its own input path) is not stated.
4. **What protects the Pi on the header path is unknown; assume nothing does.** The documents confirm header power is an accepted input ([DOC-GPIO] pins 2 and 4) but say nothing about any protection on that path, and no Pi 5 schematic is published (section 8). The only bypass statement in the docs is about USB hubs ("bypasses the protection circuitry built into the Raspberry Pi", [DOC-PSU] "Back-powering"). Our board must therefore supply everything itself: overvoltage clamp or cut-off below the ceiling in concern 2, short-circuit limit, reverse-current blocking, and surge / hot-plug damping. None of the TPS25947 thresholds can be checked against a Pi number because none is published.
5. **"Tolerate accidental USB-C" cannot be verified from documents.** With no schematic, it is unknown whether the Pi's USB-C VBUS and the header 5V pins are the same node or separated by a switch. The eFuse reverse blocking (B10) is the right defence, but its behaviour with a 27 W supply (5.1 V, [PSU] p.3) plugged into a harness-powered Pi must be bench-tested; the supply and our rail are both nominally 5.1 V, so the reverse-blocking comparator will sit at its threshold.
6. **The 5 A current allowance is a setting stored in each Pi, not something our board guarantees.** The documented route is bootloader EEPROM `PSU_MAX_CURRENT=5000` ([DOC-BL]); the text describes it as skipping USB-PD negotiation and does not mention header power, so it is documented-but-indirect for our case. It lives in the Pi's bootloader EEPROM: a replacement Pi in the field without it set falls back to whatever the undocumented header default is (probably the 600 mA USB limit of "any other compatible power supply", [DOC-PSU], but that is not stated for header power). The HAT+ EEPROM route has the class contradiction already recorded in `hat_plus.md` CONCERN 1. Action: set both `PSU_MAX_CURRENT=5000` and `usb_max_current_enable=1` in the Pi image / provisioning script, and confirm on a real Pi 5 by reading `/proc/device-tree/chosen/power/max_current` and `vcgencmd get_config usb_max_current_enable` ([DOC-PSU]).
7. **Telling the Pi it has 5 A removes its own caution.** With `PSU_MAX_CURRENT=5000` the firmware will "assume that it is connected to a power supply with the given current rating" ([DOC-BL]). If our rail cannot actually hold 5.0 V at the header at 5 A (concern 3), the Pi will draw it anyway and brown out. The setting and the drop budget stand or fall together.
8. **GPIO2 / GPIO3 carry fixed 1.8 kΩ pull-ups to the Pi's 3.3 V** ([DOC-GPIO], pins 3 and 5), a little stiffer than the "~2K" the HAT+ spec gives. Each line needs 3.3 V / 1.8 kΩ = 1.83 mA sunk for a low before any pull-up of ours is added, and the pull-ups hang on a rail that is unpowered when our MCU has the Pi switched off. This confirms `hat_plus.md` CONCERN 4 with the exact value: do not join these two pins directly to the MCU's main sensor bus; isolate, and add no second pull-up on the Pi side of the isolator.
9. **Pi GPIOs are not 5 V tolerant and VIH max is 3.3 V** ([DOC-GPIO] "Inputs", RP1 table). Every harness signal (I2C, ID lines, heartbeat, shutdown request) must be 3.3 V logic referenced to the Pi's own 3V3 (pins 1, 17), and a 5 V to signal short in the 2x20 housing is fatal to the Pi: by the odd / even row numbering, pin 3 (GPIO2/SDA) is directly across from pin 4 (5V) and pin 1 (3V3) is directly across from pin 2 (5V). The crimp housing has 5 A power contacts one 2.54 mm pitch from the I2C data line and from the 3V3 rail. Inspect and insulate accordingly.
10. **ID pins: pin 27 = GPIO0 = ID_SD, pin 28 = GPIO1 = ID_SC** ([DOC-GPIO]). They are at the far end of the header from the power pins (pins 2, 4), so a harness that brings 5V, GND, I2C and the ID lines populates positions spread over rows 1 to 14 of the 2x20; a short 2x3 or 2x5 housing at the pin 1 end cannot reach them. The Pi-end housing has to be the full 2x20 (as the SPEC already says) or two housings.
11. **The 3V3 pin has no published current rating** (only "low-current peripherals", [DOC-GPIO]). `hat_plus.md` CONCERN 3 recommends powering the ID EEPROM, its pull-ups and the isolator's Pi side from the Pi's 3V3. That load is a few mA and is the normal HAT arrangement, but there is no official number to derate against; keep it to the EEPROM, pull-ups and one buffer.
12. **The power-button line is not on the 40-pin header.** The SPEC's Pi harness lists a "power button" signal. The only official external power-button connection is J2, "two pads" between the RTC battery connector and the board edge ([DOC-BTN]); nothing on the 40-pin header is documented as a power button on the Pi 5 (GPIO3 wake is explicitly replaced by the power button, [DOC-FLOW]). So it is a separate two-wire connection soldered or pinned to J2, not a position in the 2x20 housing, and Raspberry Pi publishes no electrical detail for J2 (which pad is ground, voltage on the other pad, pull-up value, debounce / press time). Only "Normally Open (NO) momentary switch bridging the two pads" is given, so the safe implementation is an isolated contact (small relay or opto / FET proven on the bench), not a direct MCU pin.
13. **Power-on behaviour is what we want only if one setting is left alone.** A Pi 5 boots by itself when power is applied ([DOC-BTN]), which is how our MCU starts it by enabling the 5 V rail. If `WAIT_FOR_POWER_BUTTON=1` and `POWER_OFF_ON_HALT=1` are both set, it will instead "wait for the power button to be pressed" after power loss ([DOC-BL]) and the dome would stay dead without J2 wired. Keep `WAIT_FOR_POWER_BUTTON` at its default 0, and state it in the image checklist.
14. **A halted Pi 5 still draws 1 to 1.4 W by default** ([DOC-PSU]). On a solar battery that is 24 to 34 Wh a day wasted if the MCU leaves the 5 V rail on after shutdown. Either the MCU cuts the rail after the shutdown handshake (the plan) or `POWER_OFF_ON_HALT=1` is set (about 0.01 W). No official figure says how long 5 V must stay up after `halt` before it is safe to cut.
15. **The official supply gives no tolerance or ripple figure** ([PSU] p.2, p.3: only "5.1V, 5A"), so there is no official ripple or regulation target for the B10 buck. The targets have to be our own (concerns 2 and 3 bound them: stay between 4.86 V worst-case warning and 5.25 V CM5 ceiling, at the header, including ripple).
16. **Temperature.** The Pi 5 is rated "0°C to 70°C" ([PB] p.3) and "should be operated in a well ventilated environment" ([PB] p.5). The sealed box design ambient of 45 °C is inside the range with 25 °C to spare on paper, but the Pi is the one part in the box that does not meet the -40 to +85 °C rule in `_BRIEF.md`, and a sealed enclosure is not "well ventilated". Not a board issue; it belongs in RISKS.md.
17. **Two labelling oddities in the official pin table** (not errors that affect our pins, but do not copy them blindly): pin 11 (GP17) is described as "SPI chip enable (`CE1`)" and pin 26 (GP7) is also "`CE1`"; pin 12 (GP18) says "SPI chip enable (CE0)" and pin 24 (GP8) is also "`CE0`" ([DOC-GPIO] table). The figure labels GPIO 17 with no function. If a heartbeat or shutdown-request GPIO is chosen from these, take its function from [RP1] p.16, not from this column.

## 10. NOT FOUND

In no official Raspberry Pi document read (list in section 0):

- Maximum input voltage, absolute maximum, or overvoltage threshold for the Pi 5's 5 V input (header or USB-C). Only the CM5 figure "4.75 V to 5.25 V" exists, for a different product.
- A minimum operating voltage for the Pi 5 other than the 4.63 V (±5%) warning / throttle level and the "above 4.8 V" advice; the voltage at which the Pi 5 PMIC resets or shuts down; hysteresis; where on the board the threshold is measured.
- Any current rating for the 40-pin header contacts, the 5V pins, the GND pins or the 3V3 pins. Any limit on current that may be fed in through the header.
- Any statement of what protection (fuse, switch, ideal diode, TVS) exists between the 5V header pins and the rest of the Pi 5, or between the header 5V and USB-C VBUS; whether the two are the same node. The docs' "bypasses the protection circuitry" sentence is about USB hubs only.
- Raspberry Pi 5 schematics, full or reduced (not on datasheets.raspberrypi.com links in the docs, not in the portal's Pi 5 category).
- The PMIC part number and any PMIC datasheet figure.
- What a header-powered Pi 5 assumes for supply current when neither `PSU_MAX_CURRENT`, `usb_max_current_enable` nor a HAT+ EEPROM is present.
- A definition of `usb_max_current_enable` in the config.txt reference pages (it is only mentioned in the boot-flow, power-supply and HAT+ texts quoted in section 4). Whether `usb_max_current_enable=1` alone raises the limit when powered from the header.
- Any explicit statement that `PSU_MAX_CURRENT` applies to (or is the recommended method for) header / HAT power.
- 27 W supply: output voltage tolerance, ripple and noise, load regulation, transient response, overcurrent trip point.
- Pi 5 inrush current, input capacitance on the 5 V rail, required rise time or monotonic-rise requirement (the CM5 datasheet has one for CM5: [CM5] p.16).
- Pi 5 current draw at boot / idle / stress in the docs' workload table (the table stops at Raspberry Pi 4B); only "800mA" typical bare-board active current and "5.0A" recommended PSU capacity are given.
- The names "SDA1" / "SCL1" and "PWR_BTN" (official names: "SDA" / "SCL", "I2C1_SDA" / "I2C1_SCL"; CM5 uses "PWR_BUT").
- J2 electrical details: pad pitch, which pad is ground, open-circuit voltage, pull-up value, minimum / maximum press time, hold time for hard shutdown (the Pi 5 page says only "press and hold"; "more than 5 seconds" is the CM5 datasheet).
- Per-pin power-on default pull direction for the Pi 5's GPIOs (the docs point at the BCM2835 datasheet, which is not the Pi 5's I/O chip).
- How long 5 V must remain after `sudo halt` before power may be removed from a Pi 5.
- Header part number, pin plating or pin length; pin 1 position as a dimension on the mechanical drawing (the drawing text has board dimensions only).
