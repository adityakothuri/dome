# Open hardware references for Dome A (read before schematic capture)

Written 2026-12-01. Findings only: nothing in `state/intent/` or `state/SPEC.md` was changed.

## 0. How to read this file

- **FACT** = read from the cited source (URL, page or sheet). **INFERENCE** = my reading of it. **UNVERIFIED** = community or vendor claim with no stated measurement.
- How a schematic was read is stated per source:
  - *image* = the PDF page was rendered and read as a picture (connectivity seen);
  - *text* = `pdftotext` of the schematic PDF (values and references seen, connectivity not proven);
  - *summary* = the fetch tool's small model summarised an HTML page or KiCad file (lowest confidence).
- "Ours" refers to `state/intent/B*.yaml` as of 1 Dec 2026. Verdicts: **ours deliberate**, **n/a**, **CHECK** (possible gap).
- No file from any project was copied into the repo. The fetch tool cached eight PDFs (about 9 MB in total) in the session's own `tool-results` folder, outside the repo; nothing was cloned.
- TI EVM user guides were left to the other agent. One TI forum attachment (a schematic checklist, not an EVM guide) is listed in section 2.4 because it is a ready-made pre-capture checklist.
- Not repeated here: anything already in `state/datasheets/rp2350_minimal_design.md`, `rp2350a.md`, `rp2350b.md`, `rpi5.md`, `hat_plus.md`.

## 1. RP2350 boards (block B8 / B18, `B08_mcu.yaml`)

### 1.1 Raspberry Pi Pico 2 (official)

| | |
|---|---|
| URL | https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf (redirects to `pip-assets.raspberrypi.com/.../RP-008299-DS-3-pico-2-datasheet.pdf`) |
| Licence | Design: "made available openly, with no limitations", permission to "use, copy, modify, and/or distribute this design for any purpose" (section 1.1). Document text: CC BY-ND 4.0 |
| Revision | Datasheet build date 03/07/2026. Schematic title block: "Raspberry Pi Pico 2", dated Friday, July 19, 2024, MCU drawn as RP2350A0A2 |
| Read | Section 1.1 (text); Appendix B, Figure 11, PDF page 21 (image, whole sheet at low zoom plus a 500 dpi crop of the regulator / ADC / crystal area) |

Circuit as drawn (FACT, from the 500 dpi crop unless marked "low zoom"):

| Function | Parts and values |
|---|---|
| Core regulator | L2 3u3 with polarity dot; C19 4u7 and C20 4u7 (6.3 V X5R 20 %, M1005); sheet note "VREG SMPS components/layout critical ... Please use recommended components and PCB layout as specified in documentation" |
| VREG_AVDD | 3V3 through R17 33R to pin 46, C21 4u7; note "VREG_AVDD current = 200uA max" |
| **ADC supply** | 3V3 through **R7 200R** to net ADC_VREF (also header pin 35), then **R9 1R** to ADC_AVDD (pin 44) with **C13 4u7**; C6 100n on the adjacent IOVDD pin |
| ADC notes on the sheet (low zoom) | "ADC current = ~150uA. For best performance use external 3.0V shunt ref (e.g. LM4040). For lower offset (at expense of noise) connect VREF to 3V3 with lower resistance" |
| ADC pin leakage note (low zoom) | "ADC GPIO pins have diode to VDDIO (other GPIO do not). FET stops leakage through ADC3 pin diode into 3V3 net when 3V3 supply is off (VSYS present but 3V3_EN low)". The VSYS divider (R5 / R6, 100K) is gated by Q1 for this reason |
| Crystal | X1 12 MHz "Abracon ABM8-272-T3", C16 15p, C17 15p (25 V C0G 5 %), R14 1K in XOUT |
| USB | R12, R13 27R in series with D+ / D- |
| SWD | R18, R19 100R in series with SWDIO / SWCLK |
| DVDD | 100n at the DVDD pins (C12 shown) plus 4u7 (C9, low zoom) |
| Flash | W25Q32RVXHJQ, C18 4u7 + C15 100n; R4 on the CS line marked "NO-FIT"; R11 1K to the BOOTSEL switch (low zoom) |

Against ours:

| Item | Ours | Verdict |
|---|---|---|
| ADC_AVDD filter | R802 "TBD (no sourced value; 0R until calculated)" | **CHECK.** A sourced value now exists: 200R + 4.7 uF (Raspberry Pi's own board). But 150 uA x 200 ohm = 30 mV of offset on the ADC reference [my arithmetic from the sheet's numbers], and `port_switch.md` needs 0.2 V resolved at the port after a divider. Raspberry Pi's own note says lower resistance for lower offset or an external 3.0 V reference for best performance. Decide R802 with the port error budget in hand |
| ADC pads have a diode to IOVDD | Port and rail dividers reach GPIO40 to 47; `port_switch.md` buffers the port dividers with a TLV8802 | **CHECK** that every ADC pad is fed only from something that is off when +3V3_AON is off (dead battery, rail rising slowly from solar). Any divider straight from a battery-side node to an ADC pad back-feeds the 3.3 V rail through that diode |
| SWD series resistors | None ("no series resistors", B08 line 135, following the minimal design) | **CHECK**, low. Pico 2 and SparkFun both fit 100R. Cheap protection for a pad header a tech will probe |
| Crystal, load caps, 1k | Same part and values | ours deliberate |
| 27R USB, 33R + 4.7 uF VREG_AVDD, 3.3 uH polarised inductor, 4.7 uF x 2 | Same | ours deliberate |
| Flash CS pull-up | Footprint, DNP | Same as Pico 2 (NO-FIT). ours deliberate |

### 1.2 SparkFun IoT RedBoard RP2350 (RP2350B, QFN-80)

| | |
|---|---|
| URL | https://github.com/sparkfun/SparkFun_IoT_RedBoard-RP2350 ; schematic PDF read from https://cdn.robotshop.com/media/S/Spa/RB-Spa-2601/pdf/sparkfun_iot_redboard_rp2350_schematic.pdf (distributor copy) |
| Licence | Hardware CC BY-SA 4.0, code MIT (`LICENSE.md`, read) |
| Revision | v10, 2025-02-05, KiCad 8.0.9, 4 sheets |
| Read | All 4 sheets (text); sheet 2 "Core" left half (image) |

Circuit as drawn (FACT; pin numbers are the ones printed on that schematic):

| Function | Parts and values |
|---|---|
| Core regulator | L1 3.3uH between VREG_LX (63) and the 1.1V node that also takes VREG_FB (65) and DVDD (10); C10 4.7uF on 1.1V; C6 4.7uF on VREG_VIN (64) at 3.3V; label "1.4A" on the VREG_VIN net. Inductor part number not on the sheet (not read from a BOM) |
| VREG_AVDD (61) | R8 33 from 3.3V, C5 4.7uF |
| **ADC_AVDD (59)** | **R7 200** from 3.3V, **C3 4.7uF** |
| IOVDD, QSPI_IOVDD (69), USB_OTP_VDD (68) | Straight to 3.3V |
| Decoupling | 1.1V: C1 4.7uF, C2, C4 0.1uF. 3.3V: nine 0.1uF (C8, C11 to C18). All 0.1uF are 16 V 10 % |
| Crystal | Y1 12MHz, C7, C9 15pF 50 V 5 %, R10 1k in XOUT |
| Flash + PSRAM | W25Q128JVPIM with R16 10k pull-up on FLASH_CS; APS6404L PSRAM with R17 10k on its CS; 0.1uF each; R9 1k from QSPI_CS to the BOOT button |
| SWD | R11, R12 100 in series |
| USB-C | R1, R2 **5.1k** on CC1 / CC2; R3, R4 27 in series with D+ / D-; ESD array D2 DT1042-04SO; fuse F2 "6V/0.75A/1.5A" in VBUS; jumper JP1 between shield and GND |
| USB routing note on sheet | 1.6 mm board, 1 oz, Er 4.6, dielectric 0.2104 mm: 0.24 mm trace, 0.13 mm gap, 90.6 ohm (their stack, not ours) |
| Reset / buttons | RESET and USER lines with 10k pull-ups (R34, R35) and C36 0.1uF near the buttons (text only: which line C36 is on was not confirmed) |

Against ours:

| Item | Ours | Verdict |
|---|---|---|
| CC pull-downs | R1801 / R1802 "TBD (USB Type-C Rd; no source in the repo)" | **CHECK.** Two open boards fit 5.1k (this one and 1.3). The normative value still has to be cited from the USB Type-C specification before it goes in |
| ADC_AVDD filter | TBD | Second board using 200 ohm + 4.7 uF. See 1.1 |
| Flash CS pull-up | DNP | n/a: they fit 10k because two devices share the QSPI bus (flash + PSRAM). Ours has one device and the exact Winbond part the guide exempts |
| VBUS fuse | None seen in the B08 component list; VBUS is "not a supply of this board" (TP1801) | ours deliberate, provided VBUS really goes nowhere but the ESD part and a test point. Confirm at capture |
| Shield to GND | "shell-leg naming" still open on J1801 | **CHECK**, low: decide shell to GND directly or through a jumper / RC, and write the reason |

### 1.3 Pimoroni Pico Plus 2 (PIM724, RP2350B)

| | |
|---|---|
| URL | Schematic PDF, reseller copy: https://electrokit.com/upload/quick/60/6d/7672_Pimoroni_Pico_Plus_2_Schematic.pdf |
| Licence | **Not stated on the sheets.** Treat as reference only |
| Revision | "DATE GENERATED 29/08/2024", 3 sheets |
| Read | Sheet 2/3 (image). Sheet 1 (MCU) text only: no values in the text layer, **core regulator values not read** |

FACT (sheet 2): USB-C CC1 / CC2 each 5k1 to GND (R7, R9). Crystal with **10pF** x 2 (C24, C35) and R13 1k. Flash W25Q128JVPIQ, 100nF, CS pulled up with 10k; BOOT switch through R4 1k and diode D1 NSR0530HT1G (so the user switch can share the line). PSRAM APS6404L, CS pull-up R12 100k, 2.2uF. VSYS sense divider R17 150k / R16 75k gated by FET Q1 SSM3K35AMFV. VBUS to VSYS through D2 PMEG40T30ERX. LDO AP7366EA-33SN-7 with 2.2uF in and out.

Against ours: 10 pF load capacitors belong to their crystal, not ours (ours follows Raspberry Pi's ABM8-272-T3 values): n/a. A third design that gates an ADC divider with a FET: supports the CHECK in 1.1.

### 1.4 Pigweed "RP2350 Target Board" (Google)

URL: https://pigweed.googlesource.com/pigweed/hardware/testing/ (file `pcb/rp2350_target_board/power.kicad_sch` at commit dff3968). Rev "rev1-rc1", 2024-10-29. Licence not visible in the file (not read). Read: `power.kicad_sch` (summary, truncated). FACT: 3.3 V from a TLV62568DRL buck, L4 1uH (Murata DFE252012F-1R0M), C47 4.7uF in, C48 22uF out, divider R38 453K / R37 100K. The MCU sheet (`rp2350.kicad_sch`) was **not read**. Low value for us: n/a.

### 1.5 A4 stepping (official news post)

URL: https://www.raspberrypi.com/news/rp2350-a4-rp2354-and-a-new-hacking-challenge/ (29 July 2025; summary).

FACT: A4 is "only an update to the metal layers", "a drop-in replacement for A2"; "external resistors are no longer required to pull inputs low, though they may safely be retained in existing designs"; 5 V tolerance needs IOVDD powered ("otherwise the pad will be damaged"); "We have already ceased production of A2 ... and withdrawn the remaining inventory of A2 from channel"; about 30,000 A3 parts go into Pico 2 boards only. The stepping is printed on the package top.

Against ours: `rp2350b.md` section 5 already covers E9 and steppings from the datasheet (it says E9 is fixed in A3; the post says A3 was never sold as silicon, so in practice the choice is A2 or A4). The 8.2 k pull-downs in B01 / B04 / B12 stay valid on A4: ours deliberate. **CHECK** that the LCSC lot for C42415655 is A4 before relying on anything weaker than 8.2 k; reseller old stock is reported in the post's comments (UNVERIFIED).

### 1.6 Listed but not read

Olimex PICO2-XL / XXL (guessed repo URL returned 404), Adafruit Metro RP2350, Solder Party RP2350 Stamp XL, "Bells&Whistles" RP2350B board, Raspberry Pi's RP2350B minimal KiCad files (already used by `rp2350b.md`). "Hardware design with RP2350" was not re-read: `rp2350b.md` and `rp2350_minimal_design.md` already cite it page by page. Note only that the PDF now lives at `pip-assets.raspberrypi.com/.../RP-008280-DS-2-hardware-design-with-rp2350.pdf`; whether "DS-2" is a newer build than the copy in `refs/datasheets/` was not checked.

## 2. Solar chargers and BMS (B01, B02, B03, B04)

No open design using BQ25756, BQ25750 or BQ25758 was found (three searches). One BQ25798 hobby board exists (https://marek128b.github.io/ProjectsSite/projects2026/bq25798-battery-charger-mppt/index.html, "in testing", not read). The useful open references are discrete MPPT designs and a BMS.

### 2.1 Libre Solar MPPT 2420 HC

| | |
|---|---|
| URL | https://github.com/LibreSolar/mppt-2420-hc ; https://libre.solar/hardware/mppt-2420-hc.html ; schematic `build/mppt-2420-hc_schematic.pdf` |
| Licence | CERN-OHL-W v2 (title block) |
| Revision | Rev 0.2.3, 2021-01-06, KiCad 5.1.9, 6 sheets. Status "Prototype built and tested, development ongoing" |
| Read | All 6 sheets (text); sheet 2 "DC/DC", left half (image); issues #2 and #11; issue list (titles) |

Circuit as drawn (FACT):

| Sub-circuit | Parts and values |
|---|---|
| PV input surge | RV2 varistor 82V and C17 10nF across DCDC_HV+ / DCDC_HV-. No TVS, no PV fuse on this sheet (fuse F1 is on the battery side, sheet 1). Sheet 1 note: "MPPT: 60V 10A" |
| PV reverse polarity + night blocking | Q3 IPA045N10N3G in the **negative** PV lead (pin 2 to DCDC_HV-, pin 3 to the converter's negative rail). Gate fed from **LS_DRV through diode D7 SS14FL**, with R56 1M from gate to the converter-side rail. Caption: "Reverse polarity protection and PV reverse current blocking" (image) |
| Power stage | Q1, Q2 IPA045N10N3G (TO-220 FP), gate R1 / R2 3R3 each with an anti-parallel SS14FL (D14, D15); driver LM5107 with C10 100nF bootstrap; input C1, C2 560uF + C3 1uF + C4 100nF; L1 53uH (2 stacked MS-130060-2 cores, 21 turns); output C5, C27 680uF |
| Inductor current sense | R6 2m shunt, INA186 (U3), R8 / R9 10R input resistors with C11 / C15 1nF, REF from a DAC line (text) |
| Load switch | Q7 IPA045N10N3G high side, gate from a charge pump through T5 BC846B, D3 12V gate clamp, R61 1M; R62 2m shunt, INA186 (U5); comparator threshold from R49 10k / R50 8.2k; note "Comparator for short circuit protection, RC filter still to be tuned" (text) |
| CAN supply | Schottky diodes plus 500 mA polyfuses; note "Diodes necessary to prevent separate GND loops" |

Documented problems (FACT, from the tracker):
- Issue #2 (open since 14 Apr 2021, label bug): "As the ripple current increases with the output voltage, the inductor is driven into saturation and the core gets too warm (>80°C)." Fix found (two stacked cores) but "the board design would have to be updated to fit the inductor". https://github.com/LibreSolar/mppt-2420-hc/issues/2
- Issue #11 (18 Jun 2025, no reply): "There are no input and output AC-filtering." https://github.com/LibreSolar/mppt-2420-hc/issues/11
- Project page: "Battery reverse polarity (destructive, fuse is blown)"; PV reverse polarity good "for max. module open circuit voltage of around 70V".

Against ours:

| Item | Theirs | Ours | Verdict |
|---|---|---|---|
| Where the PV reverse FET sits | Negative lead | Q201 in the PV return (B02) | Same idea. ours deliberate |
| How its gate is driven | From the converter's low-side gate drive, so the FET is on **only while the converter switches**: it also opens the panel path at night | R201 100k from PV+, R202 1M, D202 12 V zener: on whenever PV+ is above the gate threshold, whichever side that voltage comes from | **CHECK.** Ours gives no night blocking by itself; `calcs/pv_input.md` section 4 relies on the boost-side high FET's body diode blocking battery to SW2, and marks that as "[inference from the pin description]". Close it from the BQ25756 datasheet's own reverse-current statement, or keep the bring-up night back-feed measurement as a named gate. With a battery-sourced PV node the gate would be held on |
| Surge part | 82 V varistor + 10 nF | 5 kW TVS 54 V stand-off + 10 A fuse | ours deliberate (`pv_input.md`). Theirs has no PV fuse |
| Sense amplifier filter | INA186, 10R + 1 nF | INA186, 10R + 10R + 22 nF (B04) | ours deliberate (`ina186.md` section 8) |
| Short-circuit comparator | "RC filter still to be tuned" on a tested prototype | Window trip, 6.2 us lag by calculation (`port_switch.md`) | **CHECK**: their note says the trip filter was a bench item. Keep C403 / comparator filter values on accessible, hand-solderable parts and put a trip-time scope test in BRINGUP |
| Inductor saturation at the high-ripple corner | Missed, found in test, never fixed on the PCB | L101 SRP1265A-100M | **CHECK** that `charger_bq25756.md` takes peak current at the worst ripple corner with the inductor's hot saturation figure, and that the footprint could take the next size up |
| Input / output EMI filter | None (complaint in #11) | C136 input damping capacitor (EVM C13) | n/a for certification; ours follows the EVM |

### 2.2 Libre Solar BMS C1

| | |
|---|---|
| URL | https://github.com/LibreSolar/bms-c1 ; schematic `build/bms-c1.pdf`; test report `testing/v0.3/README.md` |
| Licence | CERN-OHL-W v2 (hardware), CC BY-SA 4.0 (docs) |
| Revision | Schematic Rev 0.4.2, 2026-03-29, KiCad 9.0.7, 5 sheets. Test report is for v0.3 / v0.3.3 (2023) |
| Read | Sheet 4 "Power Part" (image, full sheet); sheets 1 to 5 keyword scan (text); test report (summary) |

Circuit as drawn (FACT, sheet 4): bq76952 driving a high-side back-to-back N-FET switch for 3 to 16 cells.

| Sub-circuit | Parts and values |
|---|---|
| Switch | Two groups of four IPT012N08N5 (Q2 to Q5 on the CHG gate, Q6 to Q9 on the DSG gate) joined at a middle node (CHG+, TP9), between BAT+ and PACK+ |
| Gates | 47 ohm per FET (R40 to R43, R47 to R50); per group a 16V zener (D14, D17) and a 10M resistor (R39, R52) from gate to source. CHG through R38 100. DSG through R44 100, D15 BAT46W to GND, R46 1k, then D16 BAT46W in parallel with R51 68k |
| Fast turn-off | Q10 BSS84 with D19 5.1V and R57 47 at the DSG gates: "Local turn-off circuit for higher speed/current" |
| Reversed charger | Q11 BSS123N, R58 470, R60 10k to PACK-, D20 BAT46W, R59 10M, D21 16V: "Protection against charger with reversed polarity" |
| **Bus pre-charge** | Q12 ZXMP10A17GTA (P-FET) from CHG+ through **R63 40 ohm** to PACK+; gate from PDSG through R61 68k with D23 75V to GND, D24 16V and R62 1M gate to source. Sheet notes: "Peak current: 60V / 40R = 1.5A", "Time constant for C_bus 5mF: 0.2s", "Dissipated energy: 9J", "Short circuit must be detected and interrupted within <100 ms to avoid overloading of the resistor", "Max. continuous current: 0.5 A" |
| Clamps | Battery side: D12 SMCJ70A, C39 47uF, C34 / C48 100nF. Pack (load) side: **D22 MURS360 from PACK- to PACK+** and C51 / C52 100nF. C49 + C50 100nF in series across the whole switch |
| Shunt | R45 300 micro-ohm, four-terminal, in BAT- (low side); NTC beside it |
| Timing note | "4x IPT015N10N5 with C_iss = 16nF: 64nF; Gate resistor: 47R; Time constant: R*C = 3us" |

Test report facts (v0.3, summary of the README): pre-discharge passed with the terminals open and with a 1200 uF capacitor; with the large capacitance the discharge FET came on late, only after the bus had reached pack voltage. Over-current trip tested at 13.3 A / 320 ms. At 69 A for 60 min the **shunt** was the hottest part (45.6 C, 27.6 K rise), FETs about 40 C. bq76952 needs long I2C clock stretching, and glitches on the pins at start-up needed a second read attempt.

Against ours (B03 load disconnect U601, B04 port switches U401 / U431, all LM74502 with back-to-back FETs):

| Item | Theirs | Ours | Verdict |
|---|---|---|---|
| Closing onto a capacitive or mismatched bus | Resistor pre-charge, 40 ohm, sized on the sheet | No pre-charge: firmware closes a port only within 0.2 V of the bus; "There is no path that brings a pack to within 0.2 V of the bus" (`port_switch.md` concern 6) | ours deliberate for pack-to-pack. **CHECK** the other case: U601 closing onto the discharged load-side capacitance (Pi buck input, Starlink switch input, spares). Is that inrush limited by the LM74502 gate slew alone, and is there a number for it in a calc? |
| Turn-off energy in the lead inductance | Freewheel diode on the pack side and a TVS on the battery side | D401 SMDJ15CA at the port, D301 SMDJ16A on the bus | **CHECK** that after a hardware trip (microseconds) both sides of every switch have a clamp: the port TVS is bidirectional (clamps both ways at 24.4 V), the bus side relies on D301 some distance away. A reviewer will ask for the turn-off energy number with the dock lead inductance |
| Gate clamp | 16 V zener + 10 M per FET group, 47 ohm per gate | LM74502 gate pins; discrete clamp Q304 on battery A | **CHECK** `lm74502.md` for the gate-source maximum of the chosen 60 V FET against the driver's output, and whether per-FET gate resistors are wanted with two FETs on one gate pin (theirs fits one per FET) |
| Shunt heating | Hottest part on their board | R401 / R431 (port), INA228 shunt | **CHECK** `thermal.md` treats the shunts as heat sources beside the FETs |
| Shunt position | Low side | Port shunts high side (INA186), battery monitor per `B03_hub.yaml` | ours deliberate |

### 2.3 Other MPPT designs (lower weight)

- **Libre Solar MPPT 2420 LC** wiki, https://github.com/LibreSolar/mppt-2420-lc/wiki/Hardware-Description (summary). FACT: "Texas Instruments CSD18540Q5B is used as both high and low side MOSFET"; night blocking by "an additional low-side CSD18540Q5B ... directly driven by the half bridge driver LS output". Same scheme as 2.1.
- **Fugu MPPT** (ESP32 synchronous buck), https://github.com/fl4p/fugu-mppt-doc (README, summary; licence not stated; schematic not read; cadlab.io page timed out). FACT from the README: connect the battery first, because the buck's boost action can raise the input and damage the board; loose battery contact can destroy it; avoid fast-rising input voltage. Firmware issue #2 reports less ringing after a MOSFET change (title-level only, not read). For us: **CHECK**, low, that nothing in the BQ25756 configuration (reverse / OTG mode) can push energy into the PV node, and what the charger does if the battery connector opens while charging at 8 A (battery-absent overshoot against the 16 V bus TVS).

### 2.4 TI forum attachment: "BQ25756 Schematic Checklist" + layout guidelines (not open hardware, not an EVM guide)

URL: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/5086.BQ25756-Schematic-And-Layout-Checklist.pdf (6 pages, PDF created 6 Jan 2026, author field is a TI employee; text read). An older copy "2335.BQ25756-Schematic-Checklist.pdf" exists (not read). It is not in `refs/datasheets/`.

Checked line by line against `B01_charger.yaml` (component list only):

| Checklist line (FACT) | Ours | Verdict |
|---|---|---|
| RBAT_SNS "fixed at 5mΩ. Using a different value is not recommend" | R102 5 mohm | match |
| Sense filters 10 ohm + 100 nF each side, 470 nF differential (R22 / R25, C21 / C23, C35) | R103 to R106 10R; C115 470 nF | match on what was listed; **CHECK** the 100 nF common-mode capacitors exist on all four sense pins |
| FB top resistor "recommended to be 249kΩ" | R110 249k | match |
| RC filter 1.8 k + 100 nF on ICHG and ILIM_HIZ "if the ... resistor is greater than 5kΩ" | R137 / R138 1.8k | match. Note R117 (ILIM) is 2.87k, under 5k: filter optional there |
| REGN 4.7 uF; DRV_SUP 4.7 uF; BTST 100 nF each | C120, C121, C118, C119 | match |
| Gate resistors 0 ohm, tune by experiment; "**Don't add a gate to source pull down resistor**" to the two high-side FETs | R131 to R134 0R; no gate-source resistors seen on Q101 / Q104 | match. Keep it that way: the "gate pull-downs 8.2 k" in the block status must stay on the small signal FETs only. **CHECK** at capture |
| "/CE must be pulled High or Low, do not leave floating" | R122 4.7k down, R121 DNP up | match |
| "Short pin 33 and 32 together" (VAC), 1 uF close | C113 at pins 32 / 33 | **CHECK** both pins are on one net in the intent file |
| Pins 15, 16, 31: "Leave this pin NC, do not tie to ground" | `nc:` list | **CHECK** all three are in `nc`, none grounded |
| Inductor 2.2 / 10 / 15 uH (min / typ / max) | SRP1265A-100M, 10 uH | match |
| Bootstrap diodes: Schottky | PMEG (status line) | match |
| Layout: HIDRVx routed as a pair with SWx; do not run HIDRV next to LODRV; gate traces at least 20 mil; 1 to 2 A per 10 mil via at 1 oz; Kelvin taps "to the center of the pads" | Phase 5 | carry into the routing rules |

The checklist has small errors of its own (it prints pin 9 for both ICHG and ILIM_HIZ, and pin 25 for both LODRV1 and LODRV2): use it as a list of questions, take pin numbers from the datasheet only.

## 3. Powering and supervising a Pi 5 through the header (B10 / B11, `B10_pi.yaml`)

### 3.1 Raspberry Pi white paper "USB Power Delivery on Raspberry Pi 5" (official, new since `rpi5.md`)

URL: https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf . Release 1, 5 Mar 2026, build 17/03/2026, CC BY-ND. 12 pages, all read (text). Not cited anywhere in `rpi5.md`.

FACT (p.8 "Bypassing USB PD negotiation", p.7):
- "users may not wish to employ the USB-C power socket, preferring instead to supply power via the GPIO pins ... If USB PD is not present on the supply, the Raspberry Pi SBC will assume a 5V 3A supply by default. There are two ways to bypass the USB PD system."
- `PSU_MAX_CURRENT`: "instructs the firmware to skip USB Power Delivery negotiation and assume that it is connected to a power supply with the given current rating. Typically ... 3000 or 5000".
- `usb_max_current_enable=1`: "Informs the system to allow the USB ports to draw up to 1600mA (i.e. 1.6A) rather than 600mA." It "will be set automatically if the Raspberry Pi SBC has successfully negotiated 5V 5A with a PD power supply, or if PSU_MAX_CURRENT has been set to 5000."
- "On Raspberry Pi 5, USB boot will be disabled if 5V 5A is not available. Setting either PSU_MAX_CURRENT=5000 or usb_max_current_enable=1 will re-enable USB boot."
- p.7: without a 5 A supply the Pi limits "the total power available to the USB ports to 600mA".

What this closes in `rpi5.md` section 10 (NOT FOUND): an official statement that header power is a named use of these settings; the default assumption for a header-fed Pi (3 A supply, USB ports 600 mA); that `usb_max_current_enable=1` in config.txt alone lifts the USB limit. Still not in any official text: maximum input voltage, PMIC part, what protection sits on the header path.

For us: INT-008 can cite this paper. A replacement Pi without the EEPROM setting still boots from NVMe (PCIe, not USB) and only loses USB current: the AudioMoth's 5 V comes from our TPS2553, not from the Pi, so that case is benign. ours deliberate; **CHECK** that `rpi5.md` and BRINGUP name both settings and this source.

### 3.2 UUGear Witty Pi 5 HAT+ (the product our MCU replaces; hardware NOT open)

URL: https://www.uugear.com/doc/WittyPi5_UserManual.pdf, revision 1.04, 51 pages (text, keyword passages only). Firmware and software are stated open source (BSD-3-Clause per a news article, not verified; repository URL not found, a guessed one returned 404). No schematic is published: values below are from the manual's specification table.

FACT:
- "categorized as a Mode 1 Power HAT+. It can supply up to 5A"; ID EEPROM on ID_SD / ID_SC.
- "Witty Pi 5 no longer uses any GPIO pins other than SDA and SCL"; one I2C target at 0x51. Watchdog: "The software periodically polls a register over I2C ... After a predefined number of consecutive missed heartbeats, the firmware performs a forced power cycle".
- Settings: "Power cut delay after shutdown ... between shutting down the Raspberry Pi and cutting its power"; a register "Shutdown request: 0=none, 1=turn RPi off, 2=RPi is shutting down".
- Power: DC/DC TPS54540, MOSFET switch AO4805, "Two 'ideal' diodes that isolate VIN and VUSB channels", input 6 to 30 V.
- **Standby: "Witty Pi 5 itself consumes ~0.7mA during hibernation. When connected to Raspberry Pi, extra current will leak via the SDA and SCL pins, which makes the total standby current 2.5~3mA".**
- Pulls up button, RTC alarm and temperature alert lines "to Raspberry Pi's 3.3V rail" is mentioned for one pad (line 1102 of the text; context not read in full).

Against ours:

| Item | Witty Pi 5 | Ours | Verdict |
|---|---|---|---|
| I2C to a Pi that is switched off | Direct; measured cost 1.8 to 2.3 mA of leakage | PCA9306 isolator U-level on the Pi link (`i2c_isolation.md`) | ours deliberate, and this is a published number that justifies it against the 1 mA idle budget (PWR-010). Put it in DESIGN_RATIONALE |
| Power HAT+ class while using GPIO2 / 3 | Ships as "Mode 1 Power HAT+" and uses I2C1 | `hat_plus.md` CONCERN 1 reads the spec as forbidding GPIO 2 to 27 for the power classes | **CHECK**: a shipping product does exactly what CONCERN 1 worries about. It suggests I2C on GPIO2 / 3 is tolerated, but it is one vendor's reading, not a statement from Raspberry Pi. Our plan (`PSU_MAX_CURRENT` in the Pi's EEPROM) does not depend on it |
| Heartbeat | I2C register poll | Dedicated heartbeat GPIO + shutdown-request GPIO | ours deliberate (works when the I2C link is down). INFERENCE: an I2C-only fallback costs nothing in hardware |
| Delay between shutdown and power cut | User setting | SPEC 1.5 fixed 60 s | Firmware. n/a for the schematic |
| 5 V stage | TPS54540 + P-FET switch + ideal diodes | TPS56837 + LM74700 ideal diode | ours deliberate (`pi_rail.md`) |

### 3.3 Not found / not read for this topic

- An open KiCad design that feeds 5 A into the Pi 5 header with documented back-feed protection: none found. openUC2 "hatplus-for-raspberrypi-5" (a TPS54560 5 V 5 A buck sheet was reported by search) returned 404 on fetch: not read.
- Raspberry Pi forum statements on the header path ("pins 2 and 4 are connected to the input of the PMIC", "bypasses the onboard protection") appeared only as second-hand quotes in search results: **UNVERIFIED**, original thread not found.
- SunFounder PiPower 5, Waveshare UPS HAT (E), Suptronics X1202: closed hardware, not read.

## 4. Starlink Mini on direct 12 V (B12, `B12_starlink.yaml`, `calcs/starlink_direct.md`)

No open design and no published measurement with a stated method was found (four searches, two in extended mode). `starlink.com/specifications` is script-rendered and returned no text. Everything below is **UNVERIFIED**.

| Claim | Source | Status |
|---|---|---|
| Input 12 to 48 V DC, 60 W; average 25 to 40 W | Search-result snippets of starlink.com specification / support pages | Official wording, page itself not read |
| "startup can demand around 100W instantaneous power" vs "startup surge: up to 60 W for a few seconds" | Installer and 4WD sites (search snippets) | Conflicting, no method |
| Boot spike 55 to 65 W for 10 to 15 s; steady 32 to 38 W; idle 20 to 25 W; "official" input 20 to 56 V | https://lifirstpower.com/blogs/starlink-mini-insights/... (battery vendor, read) | No method, internally inconsistent, contradicts the 12 V minimum. Do not use |
| Reboot loops on 12 V with long or thin cable; "a minimum 12.4v is required"; "may need over 18V in some tests" | Vendor / forum snippets | Conflicting, no method |
| Third-party converters output 30 V 3.5 A from 9 to 28 V | Retail listings | Product claims |

Not found: DC plug dimensions and polarity from a primary source, input capacitance, inrush waveform, under-voltage lock-out and its hysteresis, behaviour on a brown-out (restart time, whether it latches off). The irv2.com thread returned 403.

For us: `starlink_direct.md` already says the dish's real minimum is "not on file" and defines bench tests B1 and B3. Nothing found here replaces them. **CHECK**: R1208 (under-voltage ladder) and the breaker setting must stay adjustable without rework until B1 and B3 are run, and D-022 (no boost) rests on an unmeasured assumption; the boost-bypass selector JP1201 is the fallback and should not be deleted when the netlist is updated for D-022.

## 5. Ideal-diode / back-to-back switches in open hardware (B03, B04, B10, B12)

No open KiCad design using LM74502, LM7480x, LM74910 or LTC4359 for paralleling battery packs was found (two searches; results were TI application notes and reference designs, which belong to the other agent). What was read:

- **Libre Solar BMS C1** (section 2.2): the best open example of a high-side back-to-back N-FET battery switch with pre-charge, clamps, fast turn-off and a reversed-charger guard, with the sizing written on the sheet.
- **SparkFun Ideal Diode Breakout**, https://docs.sparkfun.com/SparkFun_Ideal_Diode_Breakout/single_page (summary; hardware CC BY-SA 4.0 by SparkFun's standard licence, this board's file not opened; schematic PDF not read). A discrete P-FET + BJT-pair ideal diode, 20 V / 4.2 A. FACT from the guide: reverse leakage 50 to 560 uA depending on voltages; reverse voltage beyond -10 V damages the BJT; high dissipation at low input voltage because the FET is not fully enhanced. Relevance: this is the class of circuit our LM74700 / LM74502 parts replace; n/a except as a reminder that every ideal diode has a minimum voltage below which the FET is only partly on. **CHECK**, low: the always-on diode-OR (B07) and U1002 at start-up from a slowly rising solar-only rail.
- A user-posted KiCad schematic PDF "Ideal Diode Controller" (LM74810, TVS SMA6F43A) exists on the TI forum (https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/7608.LM74810.pdf): not read, no licence.

## 6. AudioMoth on USB (B14, `B14_audiomoth.yaml`)

| Source | Licence | Read | What it gave |
|---|---|---|---|
| https://www.openacousticdevices.info/open-source | Hardware CC BY ("All hardware developed by OAD is eventually made available under a Creative Commons Attribution license") | summary | AudioMoth 1.1.0 schematics, layout and parts are archived at doi:10.5258/soton/d0334 with the HardwareX article. Newer versions (1.2.0, Dev, USB Microphone) are not listed as published |
| https://github.com/OpenAcousticDevices (organisation page, 10 of 24 repositories shown) | MIT (firmware) | summary | No hardware repository visible. Firmware only |
| https://github.com/OpenAcousticDevices/AudioMoth-USB-Microphone | MIT | summary of README | "implements two different USB configurations with a different number of end-points in each". Nothing on current or power cycling |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC6387379 (journal article on AudioMoth; first 100,000 characters) | open access | summary | Battery-mode currents: "45 μA while sleeping, 20.94 mA when collecting samples, and 17.65 mA during analysis"; microSD writing "approximately 24 mA", up to 40 mA depending on the card; 22 uA standby with RTC |
| HardwareX paper PDF (eprints.soton.ac.uk/432474) | CC BY | **not read** (403) | The schematic with the USB / VBUS path is in this paper's files |

Not found: current drawn from VBUS in USB microphone mode; whether VBUS powers the whole device or only the USB side on 1.2.0; behaviour when VBUS is cycled (re-enumeration time, whether the switch position matters). A thesis figure "93.99 mA (310.17 mW)" appeared in search snippets with no context: UNVERIFIED.

For us: the block's open item "AudioMoth's real peak current is still not measured (tps2553.md CONCERN 5): IOSmin 448 mA must stay above it" stays open. INFERENCE: battery-mode peaks of 20 to 40 mA suggest the USB draw is far below 448 mA, but that is not a USB measurement. **CHECK**: measure VBUS current and a power-cycle on the real unit and firmware before fixing the TPS2553 limit resistor; fetch the 1.1.0 schematic from the DOI when a browser is available.

## 7. Things to check before schematic capture (most consequential first)

| # | Check | Source | Touches |
|---|---|---|---|
| 1 | Night back-feed on the PV side: Q201's gate is held on by any voltage on PV+, and the "body diode blocks" argument is marked as an inference in our own calc. Libre Solar drives the same FET from the converter's gate drive so it opens at night. Close it from the BQ25756 datasheet or make the night measurement a named bring-up gate | 2.1, https://github.com/LibreSolar/mppt-2420-hc (schematic sheet 2) | B02 Q201, R201, R202, D202; `calcs/pv_input.md` section 4; PRT-002 |
| 2 | Inrush when the load disconnect closes onto discharged load capacitance: no pre-charge path exists. The BMS C1 sizes one on the sheet (40 ohm, 1.5 A, 9 J). Put a number on ours | 2.2, https://github.com/LibreSolar/bms-c1 (`build/bms-c1.pdf` sheet 4) | B03 U601 and its FETs; B10 / B12 / B13 input capacitors |
| 3 | Turn-off energy after a microsecond hardware trip: a clamp or freewheel path on both sides of each port switch and the load disconnect, with the lead-inductance energy calculated | 2.2 (D12 SMCJ70A, D22 MURS360) | B04 D401 / D431, Q401; B03 D301; `port_switch.md` |
| 4 | ADC_AVDD filter value: 200 ohm + 4.7 uF is what Raspberry Pi and SparkFun fit, but it costs about 30 mV of reference offset at 150 uA. Choose R802 against the 0.2 V port-matching budget; consider the external reference Raspberry Pi suggests | 1.1 Pico 2 Appendix B; 1.2 | B08 R802, C-ADC; `port_switch.md` error budget; PWR-028 |
| 5 | ADC pads have a diode to IOVDD: no divider may feed GPIO40 to 47 from a live node while +3V3_AON is down or rising | 1.1 (sheet note), 1.3 (gated divider) | B08 U801 pins 49 to 58; B04 U464; B12 D1203; B13 U1303; B03 sense dividers |
| 6 | Run `B01_charger.yaml` against the TI schematic checklist: pins 32 / 33 shorted, pins 15 / 16 / 31 left open, 100 nF on all four sense pins, no gate-source resistor on the high-side FETs | 2.4, https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/5086.BQ25756-Schematic-And-Layout-Checklist.pdf | B01 U101, Q101, Q104, C113, R103 to R106 |
| 7 | Inductor saturation at the worst ripple corner, hot, with room on the footprint for a larger part (their miss was never fixed on the PCB) | 2.1, https://github.com/LibreSolar/mppt-2420-hc/issues/2 | B01 L101; `charger_bq25756.md` |
| 8 | Starlink minimum voltage, restart behaviour and inrush are unknown everywhere: keep R1208, the breaker setting and the boost-bypass selector changeable until bench tests B1 and B3 are done | 4 (nothing verified found) | B12 U1201, R1208, JP1201; D-022; `starlink_direct.md` |
| 9 | USB-C CC pull-downs: 5.1k on both open boards; cite the USB Type-C specification and fill R1801 / R1802. Decide shield-to-ground | 1.2, 1.3 | B08 / B18 R1801, R1802, J1801 |
| 10 | Pi 5 A allowance: cite the March 2026 white paper for `PSU_MAX_CURRENT=5000` and `usb_max_current_enable=1` on a header-fed Pi; update `rpi5.md` section 10 and BRINGUP | 3.1 | B10 / B11; INT-008; `rpi5.md` |
| 11 | I2C isolation to the Pi is justified by a published figure (2.5 to 3 mA standby with direct SDA / SCL on the Witty Pi 5 against 0.7 mA alone): keep the PCA9306, and check no other harness line (ID pull-ups, shutdown request) leaks the same way | 3.2, https://www.uugear.com/doc/WittyPi5_UserManual.pdf | B10 PCA9306, R-pull-ups, EEPROM supply; PWR-010 |
| 12 | Hardware trip filter needs bench tuning (Libre Solar's is still "to be tuned" on a tested board): keep the filter parts reachable and add a trip-time scope test | 2.1 (sheet 5) | B04 C403 / C433, comparators, U404 / U434 |
| 13 | Gate drive on paralleled / back-to-back FETs: per-FET gate resistor and gate-source clamp against the FET's VGS limit | 2.2 | B03 / B04 LM74502 gate nets, Q301 to Q304, Q401 |
| 14 | AudioMoth VBUS current and power-cycle behaviour are unpublished: measure before fixing the TPS2553 limit | 6 | B14 U1401, RILIM |
| 15 | Confirm the RP2350B lot is stepping A4; keep the 8.2 k pull-downs either way | 1.5 | B08 U801; every EN pull-down |
| 16 | SWD series resistors (100R on Pico 2 and SparkFun; ours has none) | 1.1, 1.2 | B18 J1802, MCU_SWCLK, MCU_SWDIO |
| 17 | Shunts as heat sources in the thermal calc (hottest part on the BMS C1 test) | 2.2 test report | B04 R401 / R431; B03 shunt; `thermal.md` |
| 18 | Charger behaviour if the battery connector opens while charging, and whether any reverse mode can drive the PV node | 2.3 | B01 U101 registers; B03 D301 |

## 8. Could not find or could not read

- Any open design with BQ25756 / BQ25750 / BQ25758; any open pack-paralleling design with LM74502 / LM7480x / LM74910 / LTC4359.
- Any open Pi 5 header-power (5 A) design with documented back-feed protection; openUC2 HAT+ PDF (404); Witty Pi 5 schematic (not published) and its firmware repository (URL not found); the Raspberry Pi forum thread behind the "header goes to the PMIC input" quote.
- Starlink Mini: no primary or measured data at all; official specification page not readable by the fetch tool; one forum thread 403.
- AudioMoth: HardwareX PDF (403), hardware files at the DOI (not fetched), USB current, power-cycle behaviour.
- RP2350B boards: Olimex (404), Adafruit, Solder Party, Bells&Whistles not read; Pimoroni sheet 1 values not read and no licence on the sheets; SparkFun inductor part number (BOM not read); Pigweed MCU sheet not read.
- Libre Solar MPPT 2420 HC issues other than #2 and #11 (titles only); Fugu2 schematic and its hardware test notes (cadlab timed out).
- "Hardware design with RP2350" was not re-read; whether the copy in `refs/datasheets/` is the current build was not checked.
