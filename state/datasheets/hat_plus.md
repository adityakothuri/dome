# Raspberry Pi HAT+ Specification (Raspberry Pi Ltd) : blocks B10 (Pi 5 V back-power) and B11 (HAT+ ID EEPROM)

Source: `refs/datasheets/hat_plus_spec.pdf`, "Raspberry Pi HAT+ Specification", build-date 2024-12-05, build-version 6df06cc-clean (p.1, p.2) (text: `refs/datasheets/txt/hat_plus_spec.txt`). 21 pages, all read.
Every fact carries its page as (p.N), where N is the `=== PAGE N ===` marker (PDF page index; the printed footer number is N minus 1).
Nothing here is from memory. Where the spec is silent it is listed under NOT FOUND, and there is a lot it is silent on.

This is a specification, not an IC datasheet, so the template is adapted: rules quoted verbatim, then a rule-by-rule "does it apply to a side carrier on a harness" table, then concerns.

## 1. Scope of the document

- The spec is for "add-on boards that sit on top of the Raspberry Pi and connect to the 40-pin connector" (p.4).
- The original HAT specification is deprecated; "All new HATs should follow the HAT+ specification" (p.4).
- "Only boards that follow the HAT+ specification can be marketed as HAT+ boards. Add-on boards that do not follow the specification can still be used, but cannot use HAT or HAT+ markings." (p.4)
- The 40-pin header "provides power (5V and 3.3V), ground pins, and 28 GPIO pins"; the GPIOs are "+3.3V digital I/O" with programmable pulls (p.4).

## 2. Power states and STANDBY (p.5)

Pi power states, verbatim:
- OFF: "No power connected to the board (unplugged)."
- WARM_STANDBY: "The Raspberry Pi is off, but all of the power rails are still enabled. Usually a result of a sudo halt or soft power-button-off operation."
- STANDBY: "The Raspberry Pi has the 5V rail powered, so the power management chip is powered, but no other power supplies on the PMIC and board are enabled. You can configure sudo halt or power-button-off using the EEPROM to enter this mode instead of WARM_STANDBY."
- SLEEP: "Some rails are off, notably the CPU core, and Linux is in suspend-to-RAM state."
- ACTIVE: "All rails are up and everything is running".

Requirements, verbatim:
- "HAT+ boards must not assume any particular sequencing timing between the 5V and 3.3V rails, and must be electrically compatible with the STANDBY state." (p.5)
- "HAT+ boards must be electrically compatible with the STANDBY power state, where the 5V power rail is powered, but the 3.3V rail is not powered. Raspberry Pi 4 and later models support the STANDBY state." (p.4)
- "If the HAT+ board is powered from the 40-way GPIO header, it must be electrically compatible with the STANDBY power state, where the 5V power rail is powered, but the 3.3V rail is unpowered." (p.13)

GPIO power-on state, verbatim (p.5):
- "The default power-on state for GPIO pins on the 40-way connector treats all pins as inputs with either a weak pad pull-up or pull-down. A HAT+ must tolerate weak pull-high or pull-low on any of the GPIO pins at any time. HAT+s must not assume simultaneous application or removal of these weak pulls."
- "If a HAT+ needs a specific pull state at power-on, provide an external pull rather than relying on the internal pad pull."
- "GPIO2 and GPIO3 are exceptions to the above rules. These pins have on-board ~2K ohm pulls to 3.3V."

## 3. Back-powering (supplying 5 V into the 40-pin header)

Everything the spec says, verbatim:

1. "If a HAT+ supplies power to the Raspberry Pi via the 5V GPIO pins, it is called a Power HAT+." (p.10)
2. "A Power HAT+ must only source current and tolerate accidental use while connected to USB-C power. Standard AC/DC power supplies, such as the Raspberry Pi 15W and 27W power supplies, also do not sink current." (p.10)
3. "If the board supplies power to the Raspberry Pi, the board is a Power HAT+. Power HAT+s must be able to supply at least 3A at 5.1V, but we strongly recommend that Power HAT+s should support 5A at 5.1V." (p.13)
4. "13W PoE HAT+s are an allowed exception to these minimum power requirements." (p.13)
5. EEPROM address classes for power (Table 1, p.7, p.8):
   - Suffix 10, "Power (MODE0)": "A HAT+ that provides sufficient power for a Raspberry Pi but not peripherals (~3A), that does not electrically connect to GPIOs 2-27. Power HAT+s are not backwards-compatible with older firmware."
   - Suffix 11, "Power (MODE1)": "A HAT+ that provides sufficient power for a Raspberry Pi and peripherals (~5A), that does not electrically connect to GPIOs 2-27. Power HAT+s are not backwards-compatible with older firmware."
   - Suffix 00, "Standard": "Any HAT+ that uses the typical HAT+ pins also used by legacy HATs, including HAT+s that also provide power. This class includes legacy HATs."
6. "Power HAT+ addresses determine how much power the host Raspberry Pi attempts to draw from the HAT+. Firmware treats the address as variable input to the associated overlay." (p.8)
7. "If the firmware detects a MODE0 Power HAT+, it applies the "mode0" DT parameter. If the firmware detects a MODE1 Power HAT+, it applies the "mode1" DT parameter. If the firmware sees a MODE1 Power HAT+, it automatically sets usb_max_current_enable=1." (p.10)
8. "Power HAT+s can describe their supplied power capabilities in their Device Tree overlay. To define this data in an overlay: 1. Define a Device Tree node, /chosen/power. 2. In that node, create a property (e.g. hat_current_supply) that holds a value in mA. Simple HAT+s can hard-code this into the overlay." (p.10)
9. Example overlay (p.10): node `power: power { hat_current_supply = <2500>; // mA };` under `/chosen`, with overrides `mode0 = <&power>, "hat_current_supply:0=3000";` and `mode1 = <&power>, "hat_current_supply:0=5000";`. "The default value of 2500 demonstrates how to encode a fixed value." (p.11)

What "must only source current and tolerate accidental use while connected to USB-C power" means for hardware: the board's 5 V output must never sink current from the Pi's 5 V rail, and nothing must break if the Pi's own USB-C supply is plugged in while our board is also supplying 5 V. **The spec does not say how** (no ideal diode, no eFuse, no reverse-current figure is named). See CONCERN 2.

## 4. ID EEPROM

### 4.1 Pins and pull-ups

- "At boot time, Raspberry Pi firmware probes the ID_SD and ID_SC pins to look for an EEPROM at one of the allowed EEPROM addresses." (p.7)
- "IMPORTANT: The only permitted connections to the ID_SC and ID_SD (GPIO0 and GPIO1) pins are an ID EEPROM and the required 3.9K ohm pull-up resistors to 3.3V. These pins are reserved solely for board detection and identification. Do not connect anything else to these pins." (p.6)
- "It has a suitable ID EEPROM attached to the ID_* pins, using 3.9K ohm pull-ups to 3.3V, conforming to the HAT+ ID EEPROM specification." (p.13)
- Which is which: the tools appendix creates the bit-banged bus with `i2c_gpio_sda=0 i2c_gpio_scl=1` (p.19), so **ID_SD (data) = GPIO0, ID_SC (clock) = GPIO1**. (The p.6 sentence lists the names in the opposite order to the GPIO numbers; the p.19 command is the unambiguous one.)
- These pins "can be driven by I2C0" on the Pi (p.19).

### 4.2 Device requirements, verbatim (p.8)

- "Use a 24Cxx 3.3V I2C EEPROM. Do not use 5V-only EEPROM."
- "Use 16-bit addressable EEPROM. Do not use EEPROMs with 8-bit addressing."
- "Use EEPROM with a write protect (WP) pin that protects the entire device memory."
- "Do not use EEPROM that performs I2C clock stretching."
- "Do not use a paged EEPROM where the I2C lower address bits select the EEPROM page."
- "Your EEPROM only needs to support 100kHz I2C mode."
- "EEPROM size depends on the size of vendor-defined data, including vendor and device tree overlay name strings."
- "The restrictions above exclude many smaller I2C EEPROMs. Check datasheets carefully when choosing EEPROMs for your HAT+."
- Recommended part: "the OnSemi CAT24C32 which is a 32Kb (4KB) device. This device has an internal pull-down, hence the stiff (1K ohm) pull-up." (p.8)
- Warning: "On some devices, the write protect pin does not write-protect the entire array. We have observed this behaviour in some Microchip variants, for example; avoid using these." (p.9)

### 4.3 Write protect (p.8)

"To make testing as easy as possible, connect the EEPROM write protect pin to a test point on the board pulled-up to 3.3V with a 1K ohm resistor. During board test and probe, you can write to the EEPROM by driving the write protect pin low."

### 4.4 Address (p.7, p.8)

- "Permitted EEPROM I2C addresses use the form 101_00XY, where the XY suffix defines the class of the HAT+." (p.7)
- Worked out from that form (7-bit address 1010 0XY): XY = 00 gives 0x50 (Standard), 01 gives 0x51 (Stackable), 10 gives 0x52 (Power MODE0), 11 gives 0x53 (Power MODE1). Only 0x50 appears as a hex number in the spec (`-a=0x50`, and the `i2cdetect` output showing 50) (p.19); the other three hex values are my conversion of the binary form.
- "Stackable": "Any HAT+ that only uses the ID_* pins and does not electrically connect to GPIOs 2-27." (p.7)
- "You can connect one HAT+ from each class to a host Raspberry Pi at a time": one Standard or legacy, one Stackable, one Power (p.8).

### 4.5 Contents (p.7, p.16, p.17)

What the EEPROM provides (p.7): product UUID (required); product ID (optional, zero if unused); product version (optional, zero if unused); vendor name string (required); product description string (required); Device Tree overlay name string (**"recommended"** on p.7); other user data (optional).

Structure (Table 2, p.16): HEADER (required), ATOM1 vendor info atom (required), ATOM2 Device Tree overlay name atom (**"required"** in Table 2), further atoms optional.

HEADER (Table 3, p.16):

| Bytes | Field | Value |
|---|---|---|
| 4 | signature | 0x52, 0x2D, 0x50, 0x69 ("R-Pi" in ASCII) |
| 1 | version | "should be 0x02 for HAT+ specification" |
| 1 | reserved | 0 |
| 2 | numatoms | total number of atoms |
| 4 | eeplen | total length in bytes of all EEPROM data including this header |

ATOM (Table 4, p.16, p.17): 2 bytes type, 2 bytes count (incrementing), 4 bytes dlen (length of data + crc16), N bytes data (N = dlen - 2), 2 bytes crc16 of the entire atom (type + count + dlen + data).

Atom types (Table 5, p.17): 0x0000 invalid; 0x0001 vendor info; 0x0002 do not use; 0x0003 device tree overlay name; 0x0004 manufacturer custom data; 0x0005 do not use; 0x0006 to 0xfffe reserved; 0xffff invalid.

Vendor info atom data (Table 6, p.17): 16 bytes uuid; 2 bytes pid; 2 bytes pver; 1 byte vslen; 1 byte pslen; X bytes vstr (ASCII vendor string); Y bytes pstr (ASCII product string).

Overlay name: "HAT+ boards only contain the name of the device tree overlay. Raspberry Pi firmware then fetches this from /boot/firmware/overlays on the filesystem." Recommended form `manufacturername-hatplusname`; names starting `rpi-` are reserved; strings need no terminating zero (p.16). "The firmware loads the Device Tree overlay named in the EEPROM. This overlay determines all pin configuration and driver information for a HAT+." (p.7)

Tools: `eepmake` builds the .eep from a text file; `eepflash.sh -w -t=24c32 -a=0x50 -f=eeprom.eep` writes it over a software I2C bus on GPIO0/1 (bus 9); write protect must be disabled to flash and re-enabled after (p.18, p.19).

### 4.6 What makes a Pi 5 allow full current, per this spec

The spec gives exactly two mechanisms, both tied to the **Power class addresses**:
1. EEPROM at the MODE1 address (suffix 11): "If the firmware sees a MODE1 Power HAT+, it automatically sets usb_max_current_enable=1." (p.10)
2. The overlay named in the EEPROM declares `/chosen/power` with `hat_current_supply` in mA, set to 5000 by the `mode1` override in the example (p.10).

The EEPROM data itself holds no current field: it holds only the header, the vendor atom and the overlay name (p.16, p.17). The spec never mentions `PSU_MAX_CURRENT` (see NOT FOUND and CONCERN 1).

## 5. 40-pin header pin numbers

The spec contains **no pinout table** and no physical pin numbers. What it does state:

| Signal | What the spec says | Physical pin number |
|---|---|---|
| 5V | "5V GPIO pins" (p.10); header "provides power (5V and 3.3V)" (p.4) | NOT FOUND |
| 3.3V | Same (p.4) | NOT FOUND |
| GND | "ground pins" (p.4) | NOT FOUND |
| ID_SD | GPIO0 (p.6, p.19) | NOT FOUND |
| ID_SC | GPIO1 (p.6, p.19) | NOT FOUND |
| I2C1 SDA / SCL | Not named as I2C1 anywhere. Only: "GPIO2 and GPIO3 ... have on-board ~2K ohm pulls to 3.3V" (p.5) | NOT FOUND |
| GPIO numbering | "28 GPIO pins" (p.4); ID pins are GPIO0 and GPIO1 (p.6); the remaining user GPIOs are referred to as "GPIOs 2-27" (p.7, p.8). Numbering is the Broadcom GPIO number, not the header position | NOT FOUND |

The header itself: "40-pin (2x20-way) 0.1-inch-pitch GPIO header" (p.4).
**The harness pinout cannot be taken from this document.** It needs a second source (the Raspberry Pi 5 pinout / mechanical documentation), which is not in `refs/datasheets/`.

## 6. Electrical and mechanical minimums (p.13, p.14)

"A board can only be called a HAT+ if it adheres to the following minimum electrical requirements" (p.13):
- "It plugs into the Raspberry Pi 40-way GPIO header."
- STANDBY compatibility if powered from the header (quoted in section 2).
- ID EEPROM on the ID_* pins with 3.9 k pull-ups to 3.3 V.
- "Mechanically, the board can plug into the 40-way GPIO header and can be mechanically attached to the Raspberry Pi using at least one of the mounting holes on the SBC."
- Power HAT+ current rule (quoted in section 3).

Mechanical (p.14): must connect to the 40-way header including ID_* pins; at least one mounting hole aligned with a Pi mounting hole. Recommendations: do not foul the PoE headers; stacking header, spacers and screws, at least 15 mm board-to-board, 16 mm ideal, to clear the Active Cooler; do not block camera, display and PCIe flex connectors.

Marking (p.12): compliant boards "should display the HAT+ word mark"; should use "HAT+" in the name; model-specific HAT+s "must clearly indicate the supported models both on the board and in product documentation."

## 7. Rule-by-rule: does it apply to Dome A (side carrier, short wire harness, not stacked)?

The spec has **no provision for an off-board or cabled add-on**. It never mentions cables, harnesses, wire length, or voltage drop. The judgements below are mine, from what each rule protects.

| # | HAT+ rule (page) | Applies to Dome A? | Why / what to do |
|---|---|---|---|
| 1 | Must only source current on 5 V; tolerate accidental USB-C power on the Pi (p.10) | **Yes, fully** | Electrical, independent of mounting. The TPS25947 eFuse with reverse-current blocking (B10) is our means; the spec names none |
| 2 | Supply at least 3 A at 5.1 V, recommended 5 A at 5.1 V (p.13) | **Yes** | SPEC already targets 5.1 V at 5 A. The spec gives no tolerance and no point of measurement; with a harness the voltage that matters is at the Pi header (SPEC 1.3 asks for >= 5.0 V at 5 A there) |
| 3 | STANDBY compatible: 5 V present, Pi 3.3 V absent, no assumed sequencing (p.4, p.5, p.13) | **Yes, and it is harder for us** | Our MCU side has its own always-on 3.3 V, so every signal wire to the Pi (I2C, heartbeat, shutdown request, power button, ID pull-ups) can back-feed the Pi's 3.3 V domain while the Pi is in STANDBY or fully off. See CONCERN 3 |
| 4 | Tolerate weak pull-up or pull-down on any GPIO at any time; add external pulls if a state is needed at power-on (p.5) | **Yes** | The heartbeat and shutdown-request lines must read sensibly on the MCU while the Pi is booting or off. External pull on our side |
| 5 | GPIO2 / GPIO3 have ~2 k pull-ups to the Pi's 3.3 V (p.5) | **Yes (fact about the Pi)** | If the Pi's I2C1 is wired to our bus, those 2 k pull-ups are on the Pi's 3.3 V rail and vanish (and load the bus) when the Pi is off. See CONCERN 4 |
| 6 | Only an ID EEPROM and 3.9 k pull-ups to 3.3 V on ID_SD / ID_SC; nothing else (p.6) | **Yes** | No test connectors, no MCU tap, no ESD part with real capacitance beyond what is needed. Harness adds wire capacitance; 100 kHz only (p.8) so this is tolerable |
| 7 | EEPROM device rules: 24Cxx, 3.3 V, 16-bit addressing, full-array WP pin, no clock stretching, not paged, 100 kHz (p.8) | **Yes** | SPEC says "24C32"; the recommended part is OnSemi CAT24C32 (p.8). Avoid Microchip variants whose WP does not cover the whole array (p.9) |
| 8 | WP to a test point, pulled up to 3.3 V with 1 k (p.8) | **Yes** | Keep the test point reachable after conformal coating |
| 9 | EEPROM address 101_00XY sets the class (p.7, p.8) | **Yes, and it forces a choice** | Power classes require "does not electrically connect to GPIOs 2-27". Our harness connects I2C and control GPIOs. See CONCERN 1 |
| 10 | EEPROM contents: header, vendor atom, overlay-name atom (p.16, p.17) | **Yes** | Needed for the firmware to act on the board at all |
| 11 | Overlay with /chosen/power hat_current_supply (p.10) | **Yes if we rely on the EEPROM route** | The overlay file must exist in /boot/firmware/overlays on the Pi's disk (p.7, p.16). It is software we must ship on the Pi image |
| 12 | "It plugs into the Raspberry Pi 40-way GPIO header" (p.13) | **Only via the harness** | A crimp housing on a harness is not what the spec describes. Not a compliance route |
| 13 | Mechanically attached using at least one Pi mounting hole (p.13, p.14) | **No** | Side carrier. Consequence: the board **cannot be called or marked a HAT+** (p.4, p.13) |
| 14 | Stacking header, 15 to 16 mm spacers, keep clear of PoE header, camera / display / PCIe flex (p.14) | **No** (stacking). The "do not block connectors" intent still applies to the harness plug and its retention clip | The NVMe base uses the PCIe flex; the 2x20 crimp housing and clip must not foul it |
| 15 | HAT+ word mark and naming (p.12) | **No**, and must not be used | Not a compliant HAT+ |
| 16 | One HAT+ per class at a time (p.8) | **Yes** | Whatever address we choose is then taken; the NVMe base is not on the 40-pin header so no clash is expected, but check it carries no ID EEPROM |
| 17 | 13 W PoE exception (p.13) | No | Not PoE |

## 8. CONCERNS for Dome A

1. **The Power HAT+ class and our control wiring contradict each other.** MODE1 (suffix 11, 0x53 by conversion) is the only thing in this spec that makes the firmware "automatically" set `usb_max_current_enable=1` (p.10). But both Power classes are defined as a board "that does not electrically connect to GPIOs 2-27" (p.7, p.8). The SPEC's Pi harness carries I2C SDA/SCL, a heartbeat GPIO, a shutdown-request GPIO and a power-button GPIO, all in the GPIO 2 to 27 range. By the table, a board that uses those pins and also provides power is class "Standard" (suffix 00, 0x50), "including HAT+s that also provide power" (p.7), and the spec describes **no** automatic current enable for the Standard class. Options, each needing a decision in DECISIONS.md: (a) use the MODE1 address anyway and accept non-conformance to the class definition (the spec does not say what the firmware does with GPIO 2 to 27 in that class); (b) Standard address plus an overlay declaring `/chosen/power` `hat_current_supply = <5000>` (p.10 shows the mechanism only for Power HAT+s); (c) the SPEC's `PSU_MAX_CURRENT=5000` bootloader setting, which this spec does not mention at all. None of these is confirmed by this document. Must be tested on a real Pi 5 before the board is ordered, or the design must not depend on the EEPROM (keep the bootloader setting as the guaranteed path).
2. **No back-feed implementation or number is specified.** The only requirement is "must only source current and tolerate accidental use while connected to USB-C power" (p.10). There is no reverse-current limit, no voltage tolerance on 5.1 V, no inrush or soft-start figure, no statement of what the Pi does when both supplies are present. The eFuse's reverse-blocking threshold and response time cannot be checked against this spec; they must be checked against the TPS25947 datasheet and a bench test with a 27 W USB-C supply plugged into a harness-powered Pi.
3. **STANDBY / Pi-off back-feed through signal wires.** The rule is that the board must be compatible with 5 V present and Pi 3.3 V absent, with no assumed sequencing (p.5, p.13). Dome A goes further: the Pi is often completely unpowered while our 3.3 V MCU rail is alive. Any line driven or pulled high from our always-on 3.3 V into a Pi GPIO then feeds the Pi's 3.3 V rail through its pad protection. Affected: ID pull-ups, I2C pull-ups, the shutdown-request output, the power-button line. The spec's "3.9K ohm pull-up resistors to 3.3V" (p.6, p.13) does not say whose 3.3 V. On a stacked HAT it is the Pi's 3.3 V header pin. **The SPEC's harness list has no Pi 3.3 V wire** (it lists 5.1 V, GND, I2C, ID_SD/ID_SC, heartbeat, shutdown request, power button). Without it, the EEPROM and its pull-ups would have to run from our always-on rail, which back-feeds a dead Pi through GPIO0/1. Recommendation: add the Pi's 3.3 V to the harness as a reference (EEPROM VCC, ID pull-ups, WP pull-up, and the supply side of any level/isolation buffer on the control lines), and make every MCU-to-Pi output open-drain or buffered from that rail.
4. **Sharing I2C with the Pi.** GPIO2/3 have about 2 k pull-ups to the Pi's 3.3 V on the Pi itself (p.5). If the harness joins those to the MCU's single I2C bus (SPEC: "One I2C bus mastered by the MCU"), then with the Pi off the bus sees 2 k to an unpowered rail on each line, which drags the bus down and back-feeds the Pi; with the Pi on there are two masters. The spec does not address this. The MCU-to-Pi link needs either a separate I2C port on the MCU (RP2350 has two controllers) with the MCU as a target of the Pi, or a bus isolator powered from the Pi's 3.3 V.
5. **Voltage at the Pi, not at our board.** The spec says "5A at 5.1V" (p.13) for a board sitting directly on the header. Over a harness of up to 100 mm, the drop in wire plus two crimp contacts per circuit at 5 A comes off that. The spec gives no minimum voltage, so there is no number here to design the drop against; the SPEC's own >= 5.0 V at the header is the working limit and needs the Pi 5's real brown-out figure from another source.
6. **Header pin numbers are not in this document** (section 5). The harness pinout, including how many 5 V and GND pins exist and where, must come from a separate Raspberry Pi 5 pinout reference that is not yet in `refs/datasheets/`. Do not draw the harness from memory.
7. **The overlay-name atom is "recommended" on p.7 and "required" in Table 2 on p.16.** Treat it as required. It also means a custom overlay file must be present on every Pi image we deploy (p.7, p.16); if it is missing, what the firmware does is not stated.
8. **EEPROM part choice.** The recommended CAT24C32 "has an internal pull-down" on WP, "hence the stiff (1K ohm) pull-up" (p.8); the 1 k then draws current continuously through that internal pull-down whenever its 3.3 V is present (value of the pull-down not given here). If this is fed from our always-on rail it counts against the 1 mA idle budget; fed from the Pi's 3.3 V (CONCERN 3) it costs nothing when the Pi is off. A generic LCSC "24C32" must be checked for: full-array WP, no clock stretching, 16-bit addressing (p.8), and it must not be a Microchip variant with partial write protect (p.9).
9. **Not a HAT+.** With no mounting-hole attachment (p.13, p.14) the board cannot be called or marked HAT+ (p.4). This has no electrical effect; it only means no wordmark on the silkscreen and that compliance cannot be claimed in documentation.

## 9. NOT FOUND

- Any 40-pin header pinout: physical pin numbers for 5 V, 3.3 V, GND, ID_SD, ID_SC, GPIO2/GPIO3 or any other GPIO; the number of 5 V and GND pins; the name "I2C1".
- Any ideal-diode, eFuse, "zero volt diode" or reverse-current requirement, circuit, or limit for back-powering. Only "must only source current" (p.10).
- 5 V tolerance or minimum voltage at the header; ripple; inrush or capacitance limits; current rating of the header pins.
- `PSU_MAX_CURRENT`, bootloader EEPROM config, or any statement about how a Pi 5 decides its USB current limit other than `usb_max_current_enable=1` for MODE1 (p.10).
- What the firmware does when a Power-class address is used by a board that does connect to GPIOs 2 to 27.
- Minimum EEPROM size. Only "size depends on the size of vendor-defined data" and the recommended 32 Kb part (p.8).
- Which 3.3 V the ID pull-ups and EEPROM must be powered from, and any maximum load on the Pi's 3.3 V pin.
- Any allowance or rule for a board connected by cable / harness, cable length, or capacitance on the ID lines.
- CRC-16 polynomial and byte order for the atom CRC, and endianness of the multi-byte fields (the tools generate them; the spec text does not define them) (p.16, p.17).
- Any requirement on power-down sequencing (how long 5 V must stay up after a shutdown request).
- Mechanical drawings' dimensions were not extracted (Figures 2 to 4, p.14, p.15, are images) and do not apply to a side carrier.
