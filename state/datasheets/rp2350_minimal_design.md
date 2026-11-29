# RP2350A Minimal Design (Raspberry Pi Ltd) : block B8, reference circuit to copy

Source: `refs/datasheets/rp2350_hw_design.pdf`, "Hardware design with RP2350", Release 3, build date 20/08/2026, build 06a7f75e58a1 (p.2) (text: `refs/datasheets/txt/rp2350_hw_design.txt`).
Schematic: Figure 15, "Full schematic of the Minimal Design for RP2350A", REF RPI-RP2350A-MINIMAL_R4, schematic/BOM revision S1, PCB revision R4, dated 2026-07-03 (p.21).
Every fact carries its page as (p.N) where N is the `=== PAGE N ===` marker (PDF page index; the printed footer number is N minus 1).
The schematic text extraction is scrambled, so page 21 was rendered at 400 dpi and read as an image; the component values were then cross-checked against the text lines of p.21 and the prose. Nothing here is from memory.
A few cross-references to the RP2350 datasheet are marked (DS p.N), PDF page index of `refs/datasheets/rp2350_datasheet.pdf`.

This is a design guide, not an IC datasheet, so the template is adapted: component list first, then the guide's reasoning and layout advice in its order, then concerns.

## 1. What the minimal design is

- A 2-layer board, all parts on the top side, 0402 passives because of the 0.4 mm QFN pitch (p.5).
- Blocks: 5 V to 3.3 V linear regulator, crystal, flash, USB, GPIO headers, plus BOOTSEL and RUN buttons and an SWD connector (p.4).
- Two versions, RP2350A (QFN-60) and RP2350B (QFN-80), sharing reference designators; R13 (and R11, U4, C20, C21, C22) exist only on the QFN-80 board (p.5, p.12, p.23). This file lists the **RP2350A** version.
- KiCad source files are published by Raspberry Pi (p.4). Copying the regulator area from those files is what the guide asks for (p.8).

## 2. Component list (RP2350A version, Figure 15, p.21)

Package codes on the schematic: M1005 = 0402, M2012 = 0805 (metric names as printed) (p.21; 0402 = 1005 metric stated p.8).

### 2.1 MCU

| Ref | Value / part | Connects between |
|---|---|---|
| U1 | RP2350A (QFN-60, pad 61 = GND) | See the pin connections in 2.9 (p.21) |

### 2.2 Core regulator (on-chip switcher, external parts) (p.6, p.7, p.8, p.21)

| Ref | Value / part | Connects between |
|---|---|---|
| L1 | 3.3 uH, schematic note "2.1A"; **Abracon AOTA-B201610S3R3-101-T**, 0806 (2016 metric), polarity dot (p.8, p.21) | VREG_LX (U1 pin 48) and +1V1. **Pad 1 (dot end) = +1V1, pad 2 = VREG_LX** (p.7 Figure 4) |
| C7 | 4.7 uF, 0402, 6.3 V, X5R, 20 % | +1V1 and GND (regulator output capacitor). Pad 1 +1V1, pad 2 GND on the regulator's ground island (p.7, p.21) |
| C6 | 4.7 uF, 0402, 6.3 V, X5R, 20 % | +3V3 (VREG_VIN, pin 49) and GND (regulator input capacitor) (p.7, p.21) |
| R3 | 33 ohm, 0402, 1 %, 63 mW | +3V3 and VREG_AVDD (pin 46) (p.8, p.21) |
| C9 | 4.7 uF, 0402, 6.3 V, X5R, 20 % | VREG_AVDD (pin 46) and GND (p.8, p.21) |

Regulator pin wiring (p.21, checked on the rendered schematic):
- Pin 50 VREG_FB to +1V1 (same node as L1 pad 1 and C7).
- Pin 49 VREG_VIN to +3V3 (same node as C6).
- Pin 48 VREG_LX to L1 only.
- Pin 47 VREG_PGND to the GND node at the bottom of C7 and C6.
- Pin 46 VREG_AVDD to the R3 / C9 junction.

The guide's recap: "C6, C7, and C9 - 4.7uF (0402, 1005 metric); L1 - Abracon AOTA-B201610S3R3-101-T (0806, 2016 metric); R3 - 33 ohm (0402, 1005 metric)" (p.8).

### 2.3 Decoupling (p.9, p.21)

| Ref | Value | Rail | Note |
|---|---|---|---|
| C8, C10, C11 | 100 nF, 0402, 25 V, X7R, 10 % | +1V1 to GND | Three, one per DVDD pin (pins 6, 23, 39) |
| C12 | 100 nF, 0402, 25 V, X7R, 10 % | +3V3 to GND | Shared by pin 53 (USB_OTP_VDD) and pin 54 (QSPI_IOVDD): the one deviation from "a 100 nF capacitor per power pin" (p.9) |
| C13, C14, C15, C16, C17, C18 | 100 nF, 0402, 25 V, X7R, 10 % | +3V3 to GND | Six more, for the remaining 3.3 V pins |
| C19 | 10 uF, 0805, 16 V, X5R, 10 % | +3V3 to GND | Bulk |

- Counts: 3 x 100 nF on +1V1; 7 x 100 nF (C12 to C18) + 1 x 10 uF on +3V3 (p.21).
- 3.3 V pins on U1 in this schematic: IOVDD 1, 11, 20, 30, 38, 45; ADC_AVDD 44; USB_OTP_VDD 53; QSPI_IOVDD 54; VREG_VIN 49 (has C6) (p.21). That is 9 pins fed by 7 x 100 nF. The schematic does not say which capacitor serves which pin apart from C12 (p.9). Pins 44 and 45 are drawn joined to one +3V3 symbol (p.21).
- **ADC_AVDD has no filter in this design**: pin 44 is tied directly to +3V3 (p.21).

### 2.4 Crystal (p.14, p.15, p.21)

| Ref | Value / part | Connects between |
|---|---|---|
| X1 | 12 MHz, **Abracon ABM8-272-T3**, 4-pad | Pad 1 to XIN (U1 pin 21), pad 3 to the crystal side of R2, pads 2 and 4 to GND (p.21) |
| C3 | 15 pF, 0402, 50 V, C0G, 5 % | XIN (X1 pad 1) and GND |
| C4 | 15 pF, 0402, 50 V, C0G, 5 % | X1 pad 3 and GND (crystal side of R2) |
| R2 | 1 k, 0402, 1 %, 63 mW | X1 pad 3 and XOUT (U1 pin 22) |

- Crystal: +/-30 ppm, ESR max 50 ohm, load capacitance 10 pF (p.14).
- Load capacitance sum as the guide does it: 15 pF and 15 pF in series = 7.5 pF, plus an assumed 3 pF parasitic = 10.5 pF, "close enough to the target of 10 pF" (p.14).
- R2 1 k prevents over-driving the crystal at IOVDD = 3.3 V. With a lower IOVDD the drive falls and a smaller resistor is needed (p.14).
- "Any deviation from the crystal circuit shown here, or with an IOVDD level other than 3.3 V, will require extensive testing" (p.14). "We highly recommend using this crystal along with the accompanying circuitry" (p.14). Same crystal as Pico and Pico 2 (p.14).
- A CMOS clock into XIN is the alternative to a crystal (p.14).

### 2.5 Flash and BOOTSEL (p.11, p.12, p.21)

| Ref | Value / part | Connects between |
|---|---|---|
| U3 | W25Q128JVSIQ (schematic) / "W25Q128JVS", 128 Mbit (16 MB) | Pin 1 /CS = FLASH_SS; pin 2 DO_IO1 = QSPI_SD1; pin 3 /WP_IO2 = QSPI_SD2; pin 4 GND = GND; pin 5 DI_IO0 = QSPI_SD0; pin 6 CLK = QSPI_SCLK; pin 7 /HOLD_IO3 = QSPI_SD3; pin 8 VCC = +3V3 |
| C2 | 100 nF, 0402, 25 V, X7R, 10 % | U3 VCC (+3V3) and GND |
| R10 | 0 ohm, 0402 ("+50mR", 63 mW) | QSPI_SS (U1 pin 60) and FLASH_SS (U3 pin 1). Fitted |
| R9 | 0 ohm, 0402. **DNF** (crossed out) | GPIO0 and FLASH_SS. Fit instead of R10 to use U3 as a second memory on GPIO0 (XIP_CS1n) with an RP2354 (p.12) |
| R1 | 10 k, 0402, 1 %, 63 mW. **DNF** (crossed out) | FLASH_SS and +3V3 (pull-up on flash CS) |
| R6 | 1 k, 0402, 1 %, 63 mW | QSPI_SS (U1 pin 60 side of R10) and net ~USB_BOOT (SW1) |
| SW1 | Push button, part 434133025816, "BOOTSEL Button" | ~USB_BOOT (contacts 3, 4) and GND (contacts 1, 2) |

- U1 pin to net: 55 QSPI_SD3, 56 QSPI_SCLK, 57 QSPI_SD0, 58 QSPI_SD2, 59 QSPI_SD1, 60 QSPI_SS (p.21).
- 128 Mbit "is the largest memory size that RP2350 can support"; a smaller flash may be used (p.11).
- QSPI pins "should be wired directly to the flash, using short connections" (p.11).
- R1: the flash needs CS at its own supply level during power-up; the RP2350's QSPI_SS defaults to a pull-up but is not guaranteed for a short time at switch-on. "R1 is marked as DNF ... as we have found that with this particular flash device, the external pull-up is unnecessary. However, if a different flash is used, it may become important to be able to insert a 10 k resistor here" (p.11).
- R6: QSPI_SS is a boot strap. If it reads 0 during boot the chip enters BOOTSEL (USB mass storage). The 1 k "allows the QSPI_SS pin to safely over-drive the applied pull-down when the RP2350 starts booting" (p.11). Press SW1, then reset (toggle RUN) to enter BOOTSEL (p.12).
- Schematic note: "If using RP2354 (internal flash), remove R10. R9 can be fit to use U3 as secondary memory." (p.21)
- Place R1, R6, R9, R10 close to the flash chip (p.12).
- Flash command support needed by the bootrom: 03h serial read with 24-bit addressing at about 1 MHz for the probe; for programming, 02h page program, 05h status read, 06h write enable, 20h 4 kB sector erase (p.12, p.13).
- XIP caution: a flash left in a continuous-read mode that does not accept the bootrom's fixed exit sequence will not boot after an RP2350 reset without a flash power cycle. The exit sequence is listed (p.13).

### 2.6 USB (p.16, p.21)

| Ref | Value / part | Connects between |
|---|---|---|
| R7 | 27 ohm, 0402, 1 %, 63 mW | USB_DP (U1 pin 52) and USB_D+ (J1 pin 3) |
| R8 | 27 ohm, 0402, 1 %, 63 mW | USB_DM (U1 pin 51) and USB_D- (J1 pin 2) |
| J1 | Micro-USB, 10103594-0001LF | Pin 1 VCC = VBUS; pin 2 D- ; pin 3 D+ ; pin 4 ID = not connected; pin 5 GND; shield pins 6 to 11 = GND |

- No external pull-ups or pull-downs: "these are built in to the I/Os" (p.16).
- Schematic note: "Make sure R7 and R8 are close to RP2350" (p.21).
- No ESD protection, no VBUS detection and no CC resistors are shown: the connector is Micro-USB, not USB-C (p.21). Dome A's service connector is USB-C, so the CC pull-downs and any ESD part are outside this guide (see CONCERN 4).

### 2.7 Power input (p.8, p.9, p.21)

| Ref | Value / part | Connects between |
|---|---|---|
| U2 | NCP1117ST33T3G, 3.3 V fixed LDO, up to 1 A | Pin 3 IN = VBUS; pin 1 GND = GND; pins 2 and 4 OUT = +3V3 |
| C1 | 10 uF, 0805, 16 V, X5R, 10 % | VBUS and GND (LDO input) |
| C5 | 10 uF, 0805, 16 V, X5R, 10 % | +3V3 and GND (LDO output) |

Not copied to Dome A: our 3.3 V comes from the always-on buck (B7). The guide itself says a switching regulator is a valid choice here and points to the Pico 2 (p.8).

### 2.8 RUN, SWD, headers (p.17, p.18, p.19, p.21)

| Ref | Value / part | Connects between |
|---|---|---|
| SW2 | Push button, part 434133025816, "RUN Button" | RUN (U1 pin 26, contacts 3, 4) and R4 (contacts 1, 2) |
| R4 | 1 k, 0402, 1 %, 63 mW | SW2 and GND |
| J4 | JST SM03B-SRSS-TB(LF)(SN), right angle, "JST Debug Connector" | Pin 1 = SWCLK (U1 pin 24); pin 2 = GND; pin 3 = SWD (U1 pin 25 SWDIO); shell pins 4, 5 = GND |
| J2 | 2x18 header TSW-118-07-L-D | Pin 2 = +3V3; pins 4, 6, 8 ... 34 = GPIO0 to GPIO15 in order; pin 36 = GND; all odd pins = GND |
| J3 | 2x18 header TSW-118-07-L-D | Pins 1, 3, 5, 7 = GPIO29_ADC3, GPIO28_ADC2, GPIO27_ADC1, GPIO26_ADC0; pins 9 to 27 odd = GPIO25 down to GPIO16; pin 29 = RUN; pin 31 = SWD; pin 33 = SWCLK; pin 35 = GND; all even pins = GND |
| MH1 to MH4 | NPTH mounting holes, 2.75 mm | Mechanical |

- RUN: no external pull-up and no capacitor; the button pulls RUN to GND through 1 k (p.21). Buttons are optional (p.4, p.19).
- SWD: no series resistors or pulls on SWCLK / SWD (p.21). J4 matches the Raspberry Pi Debug Probe and is optional (p.18, p.19).
- The headers put a ground beside every IO "to maintain a low impedance ground, and also to provide plenty of potential return paths" (p.17).

### 2.9 U1 pin-to-net list as drawn (p.21)

| Pin | Symbol name | Net |
|---|---|---|
| 1 | IOVDD | +3V3 |
| 2 to 5 | GPIO0 to GPIO3 | GPIO0 to GPIO3 |
| 6 | DVDD | +1V1 |
| 7 to 10 | GPIO4 to GPIO7 | GPIO4 to GPIO7 |
| 11 | IOVDD | +3V3 |
| 12 to 15 | GPIO8 to GPIO11 | GPIO8 to GPIO11 |
| 16 to 19 | GPIO12 to GPIO15 | GPIO12 to GPIO15 |
| 20 | IOVDD | +3V3 |
| 21 | XIN | XIN |
| 22 | XOUT | XOUT |
| 23 | DVDD | +1V1 |
| 24 | SWCLK | SWCLK |
| 25 | SWDIO | SWD |
| 26 | RUN | RUN |
| 27 to 29 | GPIO16 to GPIO18 | GPIO16 to GPIO18 |
| 30 | IOVDD | +3V3 |
| 31 to 37 | GPIO19 to GPIO25 | GPIO19 to GPIO25 |
| 38 | IOVDD | +3V3 |
| 39 | DVDD | +1V1 |
| 40 to 43 | GPIO26_ADC0 to GPIO29_ADC3 | GPIO26_ADC0 to GPIO29_ADC3 |
| 44 | ADC_AVDD | +3V3 |
| 45 | IOVDD | +3V3 |
| 46 | VREG_AVDD | VREG_AVDD (R3 / C9) |
| 47 | VREG_PGND | GND |
| 48 | VREG_LX | VREG_LX (L1) |
| 49 | VREG_VIN | +3V3 |
| 50 | VREG_FB | +1V1 |
| 51 | USB_DM | to R8 |
| 52 | USB_DP | to R7 |
| 53 | USB_OTP_VDD | +3V3 |
| 54 | QSPI_IOVDD | +3V3 |
| 55 | QSPI_SD3 | QSPI_SD3 |
| 56 | QSPI_SCLK | QSPI_SCLK |
| 57 | QSPI_SD0 | QSPI_SD0 |
| 58 | QSPI_SD2 | QSPI_SD2 |
| 59 | QSPI_SD1 | QSPI_SD1 |
| 60 | QSPI_SS | QSPI_SS |
| 61 | GND (exposed pad) | GND |

## 3. Why the parts are what they are (guide's reasoning)

- RP2350 replaces the RP2040's 100 mA linear regulator with a 200 mA switching regulator that "requires some very specific circuitry, and no little care taken with the layout. It is highly recommended that you closely follow our layout and component selections" (p.5).
- Regulator pins: VREG_VIN (3.3 V in), VREG_LX (switch node), VREG_FB (monitors the output), VREG_PGND (own ground return), VREG_AVDD (analogue supply, "very sensitive to noise") (p.6).
- "As large currents are switched from VREG_VIN to VREG_LX, a large capacitor (C6) close to the input is required" (p.6).
- VREG_PGND "must connect to the main GND, [but] it must be done in such a way that all the large switching currents return directly to the PGND pin, without disturbing the rest of the GND too much" (p.6).
- Inductor polarity: "the regulator performance could be massively improved if the inductor is 'the right way round'". A wrong-way inductor's field "interferes with the regulator output capacitor (C7), which in turn upsets the control circuitry within RP2350" (p.7).
- Small inductors have no orientation mark and are random along a reel; no suitable marked 0806 part existed, so Raspberry Pi had Abracon make "a 3.3 uH part with a dot to indicate polarity, and importantly, come on a reel with them all aligned the same way. The AOTA-B201610S3R3-101-T are (or will very shortly) be made available to the general public from distributors." (p.8)
- "if you choose not to use our example, then you do so at your own risk" (p.8).
- VREG_AVDD "only draws around 200 uA, an RC filter of 33 ohm and 4.7 uF is adequate" (p.8).

## 4. Layout advice, in the guide's order

1. **Regulator first.** Mirror the Pico 2 / minimal-board regulator layout (Figure 4, p.7). What Figure 4 shows (rendered): L1 directly above the chip's top edge with pad 1 (+1V1, dot) on the left and pad 2 (VREG_LX) on the right, VREG_LX dropping straight down to pin 48; C7 (pad 1 +1V1, pad 2 GND) between L1 and the chip; C6 (pad 1 +3V3, pad 2 GND) between C7 and the chip; two +1V1 vias to the left of C7; two GND vias to the right of C7 / C6; R3 and C9 in a column to the right with C9's GND pad on its own GND via; pin 47 joins the C6 / C7 ground island (p.7).
2. Keep large switching currents returning directly to VREG_PGND; C6 close to VREG_VIN (p.6).
3. Use the exact parts: C6, C7, C9 4.7 uF 0402; L1 the Abracon part 0806; R3 33 ohm 0402 (p.8). More detail is in the datasheet's "External Components and PCB layout requirements" (p.8; that is DS p.410 to p.414).
4. **Decoupling close to the power pins**, 100 nF each. Pins 53 and 54 share C12 because "the components and layout of the regulator take precedence" on that side (p.9). The guide admits its capacitors are "slightly further away from the chip than is optimal" as a 2-layer, single-sided trade-off that "could have the effect of limiting the maximum speed"; a 4-layer board with parts on both sides removes the need for it (p.10).
5. **Flash**: QSPI wired directly, short, to keep signal integrity and reduce crosstalk; R1, R6, R9, R10 close to the flash (p.11, p.12).
6. **Crystal**: keep traces short, parasitic capacitance small (p.14).
7. **USB**: 27 ohm resistors close to the chip; route D+ / D- as a 90 ohm differential pair over solid, uninterrupted ground. On the guide's 1 mm thick 2-layer board that is 0.8 mm tracks with a 0.15 mm gap (p.16). Thicker boards or other stack-ups need the geometry recalculated; full speed "can be quite forgiving" (p.16).
8. **IO headers**: plenty of grounds on IO connectors for return paths (p.17).
9. **Debug**: SWD on a header and optionally the 3-pin JST for the Raspberry Pi Debug Probe (p.18, p.19).
10. **Buttons**: BOOTSEL and RUN are optional but recommended; BOOTSEL must exist in some form (button or header) if USB boot is wanted (p.19).

## 5. CONCERNS for Dome A

1. **Inductor availability and orientation.** L1 must be the Abracon AOTA-B201610S3R3-101-T and must be placed dot-to-+1V1 (p.7, p.8). The guide only says the part "are (or will very shortly) be made available" (p.8). Confirm LCSC / JLCPCB stock and that the assembler preserves tape orientation (the footprint needs a pad-1 / dot mark and a rotation check in the assembly preview). A generic 3.3 uH 0806 is not an accepted substitute.
2. **DVDD decoupling differs from the datasheet.** This design fits 3 x 100 nF on +1V1 (p.21). The RP2350 datasheet asks for 100 nF on the two DVDD pins nearest the regulator and 4.7 uF on the furthest one, pin 23 (DS p.401, p.413). Copy this schematic but change the pin-23 capacitor to 4.7 uF.
3. **This is a 2-layer reference; Dome A is 4-layer.** The datasheet adds a rule the guide does not mention: on 4+ layer boards cut away the copper directly beneath the LX / VREG_LX node on layer 2 (DS p.412, p.413). Our layer 2 is solid GND, so a deliberate cut-out is needed there. The USB trace geometry (0.8 / 0.15 mm, p.16) is also only valid for the guide's stack.
4. **USB-C is not covered.** The guide uses Micro-USB with VBUS feeding an LDO (p.8, p.21). Dome A's service USB-C needs CC pull-downs, ESD protection and a decision on whether VBUS may power the 3.3 V rail; none of that can be taken from this document.
5. **No reset supervision.** RUN has only the chip's internal pull-up and a button (p.21). With a rail that rises slowly from solar alone, add a supervisor or RC on RUN; the guide gives no guidance (see `rp2350a.md` CONCERN 10).
6. **ADC_AVDD unfiltered.** Pin 44 sits directly on the digital +3V3 (p.21). Acceptable for the guide; for our battery and port voltage measurements, noise from the 3.3 V buck goes straight into the ADC reference. The guide offers no ADC filter values, so any filter is our own design choice.
7. **Flash CS pull-up R1 is DNF only "with this particular flash device"** (p.11). If the flash is not exactly W25Q128JVS (for example an LCSC alternative), fit the 10 k. Keep the footprint either way.
8. **Decoupling map is not explicit.** 9 pins on +3V3 share 7 x 100 nF and only the C12 pairing is documented (p.9, p.21). Take the capacitor-to-pin placement from the published KiCad board, not from the schematic.
9. **Regulator output capacitor rating.** C7 is 4.7 uF 6.3 V X5R 0402 at 1.1 V and C6 / C9 are the same part at 3.3 V (p.21): 3.3 V is 52 % of 6.3 V, inside the 80 % rule. X5R is rated to 85 C, the same as our required upper limit, with no margin.

## 6. NOT FOUND

- Inductor DCR and saturation current requirements (these are in the datasheet, DS p.413, not in this guide). The guide gives only the part number and the "2.1A" schematic annotation (p.21).
- ESR / ESL requirements for C6, C7 (datasheet only, DS p.413).
- Any ADC_AVDD filter, ADC reference or analogue layout advice.
- Any advice on a reset supervisor, RUN capacitor, or brown-in behaviour.
- USB-C wiring, ESD protection, VBUS sensing.
- The crystal specification table referred to on p.15 ("which has the following specifications:") did not survive in the text and is not visible as text on that page; the values are in the datasheet (DS p.508) and partly in prose (p.14).
- Which 100 nF capacitor belongs to which 3.3 V pin, apart from C12.
- 4-layer stack-up guidance.
- Errata or GPIO leakage: the guide says nothing about RP2350-E9. Its only remark on GPIO default state is "the default state of GPIO0 is to be pulled low at power-up" (p.12) and "GPIOs default to pull-downs at power-up" (p.23, RP2350B schematic note).
