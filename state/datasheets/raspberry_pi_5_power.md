# Raspberry Pi 5 (Raspberry Pi Ltd): off states, RTC wake alarm, watchdog, power-on paths (D-029: the Pi is the only computer)

Written 2026-12-02 for D-029 item 7. Companion to `rpi5.md` (header pinout, 5 V input, PSU_MAX_CURRENT), which is not repeated here. Every fact below is quoted from a saved Raspberry Pi Ltd source and cited as `[tag] line N` (line number in the saved text file) or `(p.N)` for PDFs. Nothing is from memory. **[calc]** = my arithmetic. **[inference]** = my reading of two or more quoted statements together, not a sentence Raspberry Pi wrote. Anything with no official statement is in NOT FOUND (section 9).

## 0. Sources (all under `refs/web/rpi/`)

| Tag | What | Saved file | Origin |
|---|---|---|---|
| [RTC] | Docs page "Real Time Clock (RTC)" | `docs_raspberry-pi_rtc.txt` | AsciiDoc source of raspberrypi.com/documentation/computers/raspberry-pi.html#real-time-clock-rtc, github.com/raspberrypi/documentation commit dca9d9c (2026-12-02) |
| [PSU] | Docs page "Power supply" | `docs_raspberry-pi_power-supplies.txt` | same repo and commit |
| [BL] | Docs page "Raspberry Pi bootloader configuration" | `docs_raspberry-pi_eeprom-bootloader.txt` | same |
| [FLOW] | Docs page "EEPROM boot flow" | `docs_raspberry-pi_bootflow-eeprom.txt` | same |
| [BTN] | Docs page "Power button" | `docs_raspberry-pi_power-button.txt` | same |
| [CFG] | Docs page "config.txt: boot options" | `docs_config_txt_boot.txt` | same |
| [REF] | Docs page "Configuration reference" (device-tree `/chosen/power`) | `docs_configuration_reference.txt` | same |
| [GPIO] | Docs page "GPIO on Raspberry Pi" | `docs_raspberry-pi_gpio-on-raspberry-pi.txt` | same |
| [HAT] | Raspberry Pi HAT+ Specification (PDF text, page markers) | `hat_plus_spec.txt` | copy of `refs/datasheets/txt/hat_plus_spec.txt` (RP-008281-DS) |
| [PB] | Raspberry Pi 5 product brief (PDF text, page markers) | `rpi5_product_brief.txt` | copy of `refs/datasheets/txt/rpi5_product_brief.txt` |
| [WDT] | Linux watchdog driver used on Pi 5, Raspberry Pi kernel tree | `linux_rpi-6.12.y_drivers_watchdog_bcm2835_wdt.c` | github.com/raspberrypi/linux branch rpi-6.12.y |
| [RTCDRV] | Linux RTC driver for the Pi 5 RTC | `linux_rpi-6.12.y_drivers_rtc_rtc-rpi.c` | same tree |
| [DT-DS] [DT-RPI] | Pi 5 device trees (`bcm2712-ds.dtsi`, `bcm2712-rpi.dtsi`) | `linux_rpi-6.12.y_bcm2712-ds.dtsi`, `linux_rpi-6.12.y_bcm2712-rpi.dtsi` | same tree |

Kernel and device-tree files are Raspberry Pi Ltd's own published code, used only where the documentation is silent; they describe behaviour of the current software, not a hardware guarantee. **No Raspberry Pi engineer forum post was found that adds a number** (two searches; forums.raspberrypi.com did not appear in results). Third-party measurements (blogs) were seen in search results and are **not used**.

## 1. The Pi 5's power states (the vocabulary)

[HAT] p.5, "2.1 Raspberry Pi Power States":
- "OFF: No power connected to the board (unplugged)."
- "WARM_STANDBY: The Raspberry Pi is off, but all of the power rails are still enabled. Usually a result of a sudo halt or soft power-button-off operation."
- "STANDBY: The Raspberry Pi has the 5V rail powered, so the power management chip is powered, but no other power supplies on the PMIC and board are enabled. You can configure sudo halt or power-button-off using the EEPROM to enter this mode instead of WARM_STANDBY."
- [HAT] p.5, 2.2: "Historically, Raspberry Pi devices shut down via sudo halt transition to the WARM_STANDBY state with both the 5V and 3.3V rails still powered. Raspberry Pi 4 and later support a new STANDBY state that only powers the 5V rails."

## 2. Current / power when halted

| State | Official figure | Source | At 5.1 V [calc] |
|---|---|---|---|
| Halted, default EEPROM (`POWER_OFF_ON_HALT=0`) = WARM_STANDBY | "consumes around 1 W to 1.4 W of power when turned off" | [PSU] line 190, section "Decrease Raspberry Pi 5 wattage when turned off" | 196 to 275 mA |
| Halted with `POWER_OFF_ON_HALT=1` = STANDBY | "This should drop the power consumption when powered down to around 0.01 W." | [PSU] line 197 | about 2.0 mA |
| Halted for an RTC wake alarm, with `POWER_OFF_ON_HALT=1` and `WAKE_ON_GPIO=0` | "a very low-power state (approximately 3 mA)" | [RTC] line 10 (settings on lines 21 to 27) | 3 mA x 5.1 V = 15 mW |

- `POWER_OFF_ON_HALT`: "If `1` and `WAKE_ON_GPIO=0` then `sudo halt` will switch off all PMIC outputs. ... On Raspberry Pi 5 and later ... this places the PMIC in `STANDBY` mode where all outputs are switched off." Default "`0`" for the Pi 5 ("`1` on Compute Modules since CM5 and Keyboard models; otherwise `0`") ([BL] lines 62 to 71).
- `WAKE_ON_GPIO`: "This setting is not relevant for Raspberry Pi 5 and later ... because the dedicated power button can always be used to wake from `HALT` or `STANDBY`." Default `0` ([BL] lines 51 to 60).
- **Design figure for Dome A: 3 mA at 5.1 V in the wake-alarm state** (the larger of the two official numbers; both are rounded "around / approximately", no maximum, no temperature). UNVERIFIED as a limit: no maximum exists. Bench item.
- **Not included in any official figure:** the NVMe base, SSD, AudioMoth or anything else hung on the Pi's own 5 V. Whether the Pi 5 removes power from its PCIe connector / USB ports in STANDBY: the STANDBY definition says "no other power supplies on the PMIC and board are enabled" ([HAT] p.5), so [inference] PMIC-fed rails are off, but which supplies feed the PCIe FFC is NOT FOUND (no Pi 5 schematic, `rpi5.md` section 8).

## 3. The RTC and its wake alarm

- Battery connector: "The Raspberry Pi 5 includes an RTC module. This can be battery powered through the J5 (BAT) connector on the board." ([RTC] line 5). [PB] p.3: "Real-time clock (RTC), powered from external battery".
- No battery needed for the alarm itself: "The RTC is still usable even when there's no backup battery attached to the J5 connector." ([RTC] line 45). [inference] With Dome A's 5 V held on through halt, the RTC runs from the 5 V input; the J5 cell only matters when 5 V is removed.
- Battery type: "The official battery part is a rechargeable lithium manganese coin cell, with a pre-fitted two-pin JST-SH plug" ([RTC] line 52). "We don't recommend using a primary (non-rechargeable) lithium cell for the RTC. The RTC backup current consumption is higher than most dedicated RTC modules and results in a short service life." ([RTC] line 54). "Don't use a Lithium Ion cell for the RTC." ([RTC] line 56).
- **Current from the RTC battery: "Since the current draw when powered down measures in single-digit µA, the retention time measures in months."** ([RTC] line 52). No exact figure, no maximum.
- Charger: "The RTC is equipped with a constant-current (3 mA) constant-voltage charger. Charging of the battery is disabled by default." ([RTC] lines 60 to 62). Range reported by sysfs: 1.3 V to 4.4 V ([RTC] lines 66 to 69). Enable with `dtparam=rtc_bbat_vchg=3000000` in `/boot/firmware/config.txt` ([RTC] line 76). Device tree default `trickle-charge-microvolt = <0>` ([DT-RPI] line 45).
- **How to set the alarm:** `echo +600 | sudo tee /sys/class/rtc/rtc0/wakealarm` then `sudo halt`; "This command halts the board into a very low-power state, then wakes and restarts after 10 minutes." ([RTC] lines 31 to 38). EEPROM must hold `POWER_OFF_ON_HALT=1` and `WAKE_ON_GPIO=0` ([RTC] lines 13 to 27).
- **What it wakes from:** the halted "very low-power state" above ([RTC] line 10: "When the alarm time is reached, the board powers back on."). [inference] It cannot wake a board whose 5 V input is absent: there is nothing to power on. Whether it also works from WARM_STANDBY (`POWER_OFF_ON_HALT=0`) is not stated.
- **Resolution / minimum interval:** the driver passes the alarm to firmware as whole seconds (`rtc_tm_to_time64`, [RTCDRV] line 108) and marks the RTC `RTC_FEATURE_ALARM_WAKEUP_ONLY` ([RTCDRV] line 238): [inference] the alarm is for waking from off only, 1 s granularity. **A minimum interval, and the behaviour if the alarm time has already passed when the halt completes, are NOT FOUND.** Firmware rule until a bench test: set the alarm at least 120 s ahead (ASSUMED margin, no source), and read it back before halting.

## 4. What the 5 V input sees in the off state, and the ways back on

- The PMIC keeps drawing in STANDBY: "the 5V rail powered, so the power management chip is powered" ([HAT] p.5). Figure: section 2 (about 2 to 3 mA at 5.1 V).
- **Ways the Pi 5 powers back on:**
  1. **RTC alarm** (section 3), from the halted low-power state.
  2. **Power button / J2:** "If the Raspberry Pi board is turned off, but still connected to power, pressing the power button restarts the board." ([BTN] line 17). "The power button is used to wake up from PMIC `STANDBY` or `HALT` instead of `GPIO 3`." ([FLOW] line 78). J2 is two pads, "Briefly closing this switch will perform the same actions as the onboard power button" ([BTN], "Add your own power button"). J2 electrical details: NOT FOUND (`rpi5.md` concern 12).
  3. **5 V removed and reapplied:** "When you plug your Raspberry Pi into power for the first time, it will automatically turn on and boot into the operating system without having to push the button." ([BTN] line 7). **Exception:** with `WAIT_FOR_POWER_BUTTON=1` and `POWER_OFF_ON_HALT=1` "the bootloader will immediately power-off and wait for the power to be pressed on the first boot after the power supply has been removed" ([BL] line 78). Default `0`. Keep it 0.
  4. **GPIO3 does NOT wake a Pi 5** [inference from [FLOW] line 78 and [BL] line 56]. A board line to GPIO3 is not a wake path.
- How long 5 V must stay after `halt` before it may be cut: NOT FOUND (`rpi5.md` section 10).
- PMIC reset reasons readable after boot: `/proc/device-tree/chosen/power/power_reset`, "Raspberry Pi 5 only. A bit field indicating the reason why the PMIC was reset": bit 0 over voltage, 1 under voltage, 2 over temperature, 3 enable signal, 4 watchdog ([REF] lines 1070 to 1089).

## 5. Watchdog

- **Kernel watchdog:** `kernel_watchdog_timeout` (config.txt): "If set to a non-zero value (in seconds), this property enables a hardware watchdog timer that is handed over to the operating system (OS) at boot. If the OS does not regularly "kick" or reset the watchdog, the system will be reset after the specified timeout." Default 0 ([CFG] lines 244 to 262). "On Raspberry Pi OS _Bookworm_, the `RuntimeWatchdogSec` parameter is **not enabled by default**" ([CFG] line 253).
- **Bootloader watchdog:** `BOOT_WATCHDOG_TIMEOUT` (EEPROM, "only supported on Raspberry Pi 4 and 5", [CFG] line 255): "If the OS is not started within the specified time, the watchdog will reset the system." "The bootloader watchdog is automatically cancelled as soon as the Arm CPU is started." ([BL] lines 159 to 168). With both set, "the bootloader will seamlessly hand over from the bootloader watchdog to the kernel watchdog" ([CFG] line 255).
- **Reset or power cycle?** The docs say only "reset". The hardware is the SoC's PM block (`pm: watchdog@7d200000`, `compatible = "brcm,bcm2712-pm"`, [DT-DS] lines 122 to 123; `watchdog: &pm`, [DT-RPI] line 112), driven by `bcm2835_wdt`, which on expiry requests `PM_RSTC_WRCFG_FULL_RESET` ([WDT] lines 33, 72). The PMIC lists "Watchdog" as a reset reason (bit 4, [REF] line 1088), so [inference] a watchdog event reaches the PMIC. **Whether that removes power from the Pi's 5 V-fed peripherals (USB ports, NVMe) is NOT FOUND.** Treat it as a SoC reset, not a guaranteed power cycle of everything on the Pi.
- **Longest timeout:** `PM_WDOG_TIME_SET 0x000fffff` in units of 1/65536 s (`WDOG_TICKS_TO_SECS(x) ((x) >> 16)`), [WDT] lines 29, 38, 161 to 162: 1048575 / 65536 = 16.0 s maximum hardware period [calc]. systemd re-arms within that.
- **Can it recover from the PMIC-off (STANDBY) state? No** [inference]: in STANDBY "no other power supplies on the PMIC and board are enabled" ([HAT] p.5), so the SoC and its PM watchdog are unpowered; the bootloader watchdog runs only during boot. From STANDBY only the RTC alarm, the button / J2, or a 5 V cycle bring it back (section 4).
- **Consequence for Dome A (no MCU, D-029):** a Pi that halts without a valid alarm set, or whose alarm is missed, stays off until a person presses J2 or the 5 V is cycled. Nothing on the board as now described cycles the Pi's 5 V on its own. See CONCERNS 1.

## 6. 3V3 rail and GPIO in the off state; back-powering

- In STANDBY the Pi's 3.3 V is off: HAT+ boards "must be electrically compatible with the STANDBY power state, where the 5V power rail is powered, but the 3.3V rail is not powered" ([HAT] p.4, lines 147 to 148); "If the HAT+ board is powered from the 40-way GPIO header, it must be electrically compatible with the STANDBY power state, where the 5V power rail is powered, but the 3.3V rail is unpowered." ([HAT] p.13). "HAT+ boards must not assume any particular sequencing timing between the 5V and 3.3V rails" ([HAT] p.5).
- So **header pins 1 and 17 (3V3) are unpowered in STANDBY and OFF; every GPIO is then an unpowered pad** [inference from the above].
- Limits on the pads: "Raspberry Pi GPIO pins operate at 3.3 V and aren't 5 V tolerant ... Never apply 5 V directly to a GPIO pin" ([GPIO] line 96); "inputs are 3.3 V-tolerant" ([GPIO] line 375). GPIO2 / GPIO3 carry fixed 1.8 kohm pull-ups to the Pi's 3.3 V (`rpi5.md` section 1.3), which then hang on a dead rail.
- **What current an unpowered pad may take from a driven line (back-powering through GPIO): NOT FOUND.** The only rule is "electrically compatible with STANDBY". Design rule for Dome A: nothing on the board drives or pulls a Pi GPIO high from a rail that is alive while the Pi's 3.3 V is off; board-side enables have pull-downs and are driven only by the Pi.
- At power-on: "the default power-on state for GPIO pins on the 40-way connector treats all pins as inputs with either a weak pad pull-up or pull-down. A HAT+ must tolerate weak pull-high or pull-low on any of the GPIO pins at any time. ... If a HAT+ needs a specific pull state at power-on, provide an external pull" ([HAT] p.5, 2.3). [inference] Every enable the Pi drives on Dome A needs an external pull-down; with the Pi halted those enables read low and every load they control (dish, AudioMoth) is off.

## 7. Boot current and inrush

- Official figures only: Raspberry Pi 5 "Recommended PSU current capacity 5.0A", "Maximum total USB peripheral current draw 1.6A (600mA if using a 3A power supply)", "Typical bare-board active current consumption 800mA" ([PSU] lines 78 to 83, table "Typical power requirements"). 800 mA x 5.1 V = 4.1 W typical active, bare board [calc].
- **Boot current profile, peak at boot, inrush into the 5 V input, input capacitance: NOT FOUND** in any Raspberry Pi document read (also `rpi5.md` section 10). The CM5's rise-time rule ("rise monotonically to at least 4.75 V", `rpi5.md` 2.6) is a different product.

## 8. CONCERNS for Dome A (Pi is the only computer)

1. **No independent recovery path.** The Pi's watchdog cannot act from STANDBY (section 5). If firmware halts without setting a valid alarm (bug, full disk, corrupt clock), or the PMIC latches off on an under-voltage event (bit 1, section 4), the station stays dark until someone presses J2 or 5 V is cycled. Options for the owner, none drawn: (a) a hardware timer that pulses J2 or the buck EN once per N hours unless the Pi says otherwise (a new block: must be put to Adi, D-029 item 6); (b) accept, with firmware discipline (alarm set and read back before every halt; `kernel_watchdog_timeout` + `BOOT_WATCHDOG_TIMEOUT` set) and a field-visit procedure.
2. **The 5 V rail must stay on through halt** for the alarm to work (section 3: it wakes from a powered low-power state). So the Pi buck (TPS56837) and everything in front of it (load path, pack isolation discharge controllers) stay energised 24 h. Their standing current is the real "Pi off" cost: see `calcs/energy_v6.md`.
3. **Official off-state figures are "around" / "approximately" with no maximum and no temperature.** 2 to 3 mA at 5.1 V. A bench figure in the box at 60 C, with the NVMe base and harness fitted, is needed before PWR-010 or the energy budget can rest on it.
4. **RTC backup cell:** only matters if 5 V is ever removed. Official advice is the rechargeable Li-Mn cell with charging enabled; a primary cell gives "a short service life" ([RTC] line 54). If 5 V is never removed, the cell is optional ([RTC] line 45).
5. **GPIO3 is not a wake input on the Pi 5** (section 4 item 4). Any old plan to wake the Pi by pulling GPIO3 is void.
6. **Default-off loads depend on board pull-downs, not on the Pi**: with the Pi halted its pads are unpowered inputs (section 6).

## 9. NOT FOUND (official sources searched: all of section 0)

- A maximum (or temperature-dependent) figure for STANDBY / wake-alarm current; what the NVMe base and USB devices draw in STANDBY.
- Minimum wake-alarm interval; behaviour when the alarm time is already past at halt; whether the alarm works from WARM_STANDBY.
- Exact RTC backup current ("single-digit µA" only).
- Whether a watchdog reset power-cycles the 5 V peripherals; the PMIC's own watchdog (if any) and its timeout.
- J2 pad electrical details; how long 5 V must remain after `halt`.
- GPIO back-power current limits for an unpowered pad.
- Boot current profile, inrush, input capacitance of the Pi 5's 5 V input.
- Any Raspberry Pi engineer forum post adding numbers to the above (searched twice, none surfaced).
