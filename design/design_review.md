# Dome A board: design review (checkpoint 1)

Date: 2026-10-28. Reviewer: Claude, acting as senior HW engineer. Spec read:
`design/prompt.md`, which is actually a PDF; the text was extracted with macOS PDFKit
(see `docs/toolchain_report.md` T3).

This replaces an uncommitted draft from the 2026-10-27 session. Its findings were
rechecked and folded in here.

**Source labels used below:**

- **[checked]**: I ran it, or a primary source (datasheet, repo at a pinned commit,
  official docs) was opened this session.
- **[mirror]**: read from a third-party copy of the primary document because the
  vendor site would not load. Recheck before relying on it.
- **[not checked]**: from memory or search snippets. Treat it as a hypothesis.
- **[calc]**: my own arithmetic.

Issues are ranked by **how badly they could break the station in the field**:

- **Critical:** the station dies or hardware is destroyed, and recovery needs a site
  visit.
- **High:** likely field failure, or serious damage to the battery.
- **Medium:** degraded function, or a likely bring-up failure.
- **Low:** spec gaps and paperwork.

---

## CRITICAL

### C1. An ideal diode on the battery and B-bus inputs would stop charging

**Problem.** The spec asks for "ideal-diode or P-FET style" reverse protection on the
battery and B-bus inputs. Charge current flows **into** the battery through those same
inputs. An ideal-diode controller (LM74700, LTC4359, LM7480 family) blocks reverse
current by design. TI's "Basics of Ideal Diodes" (SLVAE57B §5.1) [checked] says this
too: an ideal diode is the wrong part for loads that send energy back to the source.

Result: the MPPT could never charge the packs. The station runs down in days.

**Fix.**

- **Battery and B-bus:** use a *reverse-polarity* controller that does **not** block
  reverse current. One option is TI **LM74500-Q1** + N-FET (3.2–65 V, −65 V reverse; its
  page says it "does not have reverse current blocking") [checked]. The other is the
  P-FET or low-side N-FET from TI SLVA139 [checked].
- **One FET per input**, so a reversed B pack is isolated from the healthy A pack
  instead of shorting across it through board copper.
- **PV:** keep an ideal-diode (unidirectional) stage there. See C4 for its voltage
  rating problem.

### C2. Starlink "fail-safe ON" defeats the low-voltage disconnect, and that ends in a BMS trip

**Problem.** Block 5 says Starlink must default ON in hardware whenever the MCU is
unpowered or in reset. The low-voltage disconnect (LVD) exists to cut loads *before*
the BMS trips.

Suppose the MCU hangs, browns out, or sits in a reset loop at night. Then the hardware
default keeps a 25–40 W load running until the BMS trips. That is exactly the
"manual wake-up" failure the spec is trying to avoid.

**Fix.**

- Add a **hardware battery supervisor**: a comparator with hysteresis, about 11.6 V
  off and 12.8 V on, independent of the MCU. AND it into both the Starlink enable and
  the Pi rail enable.
- Fail-safe then reads: "ON unless the battery is critically low, MCU alive or not."
- Keep the firmware LVD (12.0–12.4 V, with graceful Pi shutdown) above the hardware
  threshold. The hardware cut is the backstop.
- Enable the MCU's own independent watchdog (see C5).

### C3. Recovery from a tripped BMS or a dead bus is not designed

**Problem.** "Automatic recovery, no button press, ever" assumes the board is alive
when the sun comes up. After a deep discharge, the bus can be at 0 V for two reasons:
the A-pack BMS opened, or every pack is flat. In either case:

- The MCU's LDO hangs off the battery bus, so the MCU is dead.
- The LT8491 needs enabling and configuration, so nothing starts charging.
- A tripped LiFePO4 BMS often needs a charge voltage at its terminals to wake up
  [not checked for this pack].

So a single bad night can strand the station.

**Fix.**

- **Aux supply diode-ORed from PV and from the battery bus**, so the MCU and LT8491
  bias come up from PV alone. Use a wide-input LDO or small buck rated for PV Voc plus
  surge (≥ 60 V; final value set by the C4 clamp).
- **LT8491 defaults in its EEPROM** [checked: settings are EEPROM-backed]. It then
  starts charging at our voltages with no MCU help.
- **Confirm the LT8491 behaviour with the battery absent and present.** Its datasheet
  [mirror] treats a disconnected battery as a fault that stops charging. We must
  confirm it will still drive the terminals to wake a sleeping BMS. If it won't, add a
  current-limited "BMS wake" path from the aux rail. This is the top bring-up test.
- **"PV-only cold start with the BMS tripped"** becomes a required test in the test
  plan.

### C4. PV surge: no single TVS satisfies both the LT8491 and LM74700 ratings

**Problem.** The Congo basin has some of the highest lightning density on Earth, and
the PV cable runs down a tree. The ratings conflict:

| Item | Value |
|---|---|
| PV design range (spec) | to 50 V |
| LT8491 VIN abs max | 80 V [mirror, Rev 0] |
| LM74700-Q1 ANODE abs max | ±65 V. Its datasheet says the TVS "must be less than" 65 V [checked] |
| SMCJ48A (Bourns) clamp | 77.4 V @ 19.4 A [checked]: under 80 V, but over 65 V |
| SMCJ51A clamp | 82.4 V [checked]: over 80 V |

Any TVS that doesn't conduct at a 46 V Voc clamps well above 65 V. An LM74700 on PV
will therefore die on the first decent surge. LM74610 (42 V max) fails outright on
Voc [checked]. LTC4359 is listed at −40 V reverse [mirror], so a reversed panel
string could kill it.

**Fix.**

- Set the design limit to **Voc(max) = 46 V** (2 × 12 V-class panels; there is never
  real cold in Salonga). Use an **SMCJ48A-class** TVS, clamp ≤ 77.4 V.
- Make every PV-side part **≥ 100 V**: FET, controller, caps, aux LDO. Candidates for
  the PV reverse stage:
  - an **80–100 V-rated ideal-diode/OR-ing controller** [candidates not yet checked]; or
  - the classic solar-controller **low-side N-FET (100 V) in the PV return**.
- Night backfeed: with switching stopped, a 4-switch buck-boost has no body-diode path
  from VOUT back to VIN [calc]. The reverse stage is still needed for a reversed panel,
  because without it the input low-side FET's body diode shorts the panel string.
- Add an **external PV surge arrester** (DIN or inline SPD) at the cable entry. An
  on-board TVS cannot absorb a nearby strike.
- Fuse and input caps rated ≥ 100 V DC.

### C5. The MCU is a single point of failure with no remote update path

**Problem.** The MCU owns every power rail and is unattended for months. With an SWD
or USB header only, a firmware bug (LVD math, scheduling, a lock-up) means a site visit.

**Fix.**

- **Remote firmware update from the Pi.** The STM32G0 ROM bootloader supports UART and
  I2C [not checked for G0 specifically]. The Pi can drive BOOT0/NRST through the
  buffered interface, or the MCU can run a dual-bank/A-B bootloader fed over the Pi
  link. Spare Pi GPIOs exist: the spec uses 2, 3, 4, 8, 14, 15, 17, 26 and 27.
- **Independent watchdog (IWDG) always on**, and **brown-out reset** enabled.
- Hardware defaults on every enable pin are chosen to fail safe, together with the C2
  supervisor.

### C6. Connectors that can mate with the wrong port

**Problem.** "No connector should be able to mate reversed" covers polarity, not the
wrong port. If PV, battery, B-bus and Starlink-out share a connector family:

- A PV plug in the battery jack puts **44 V on a 14.6 V bus**. That kills the Pi buck,
  the MCU LDO and the INA226 (36 V operating, 40 V abs max [checked]).
- A battery plug in the Starlink-out jack back-drives the buck-boost output.

**Fix.**

- **Different connector family or keying per function**:
  - battery and B-bus: same type;
  - PV: a different family;
  - Starlink out: a third.
- Silkscreen and cable labels.
- The bus TVS (C4/H6) is a backstop only.

---

## HIGH

### H1. Charge current vs. pack rating

**Problem.** One pack holds about 99 Wh / 12.8 V ≈ 7.7 Ah [calc]. A 10 A charge into
the A pack alone (no B packs docked) is about 1.3 C. Small LiFePO4 packs often allow
about 0.5 C [not checked for your pack]. B packs carry no presence signal, so the board
can't know how many are on the bus.

**Fix.**

- Default LT8491 charge-current limit = one pack's BMS limit.
- Firmware may raise it only from a deployment-time "pack count" setting.
- **Needs from you:** the A-pack BMS continuous charge rating.

### H2. Battery temperature: the NTC must be mandatory

**Problem.** The ambient spec is 0–60 °C in a sealed box. LiFePO4 charge limits are
usually around 45 °C [not checked for your pack]. The spec makes the NTC optional, and
the LT8491 default charge window is 0–50 °C [mirror].

**Fix.**

- **Mandatory 10 k (β 3380) NTC on the A pack**, read by the LT8491 TEMPSENSE pin, with
  its window reprogrammed to the pack limit (likely 0–45 °C).
- A firmware cutoff as a second layer.
- B packs have no sensor. Document that they're assumed to be at A-pack temperature.

### H3. Thermal: about 10 W of loss in a sealed box at 60 °C, not 2 W

**Problem.** The spec plans for about 2 W of MPPT loss. Midday worst case [calc,
typical efficiencies, not from datasheets]:

| Converter | Power | Efficiency | Loss |
|---|---|---|---|
| MPPT | 144 W | 97 % | ~4.5 W |
| Starlink buck-boost | 60 W | 94 % | ~3.8 W |
| Pi buck | 25 W | 92 % | ~2.2 W |

That is about 10 W on 54 × 85 mm, plus shunt and FET conduction loss. Parts will run at
roughly 90–110 °C. The LT8491 is rated to a 125 °C junction [mirror].

**Fix.**

- Put **all three** converters' hot parts on the heat-wall edge.
- Exposed copper on both sides at that edge, with stitching vias and a gap pad.
- 4 layers, 2 oz outer copper.
- A per-converter thermal estimate at checkpoint 3.
- Derate MLCCs (X7R/X7S) at 85+ °C.
- No electrolytic capacitors.

### H4. I2C ownership and back-powering the Pi

**Problem.**

- The spec puts the DS3231M, both INA226s and the LT8491 on the **Pi's** I2C1. The MCU
  must use those same devices while the Pi is off. Two masters on one bus is a
  well-known source of lock-ups.
- Every board signal tied to an unpowered Pi feeds it through its GPIO protection
  diodes. That covers I2C, UART TX, shutdown, interrupt and GPIO8. Raspberry Pi has no
  official statement on this [checked: none found].
- SPARROW optionally adds `dtoverlay=i2c-rtc,ds3231`
  (`setup script/sparrow_setup.sh` L850 prompt, L309 write, @f790f3d [checked]). The Pi
  kernel would then own the DS3231 alarm registers the MCU uses to wake the Pi.

**Fix.**

- **Private bus:** the MCU is the only master for the LT8491, both INA226s and the
  DS3231M.
- **Pi bus (I2C1):** BME688 and SHTC3 (breakout), plus the MCU as a **target**. The MCU
  mirrors telemetry and RTC data. The STM32G031 has two I2C blocks [mirror].
- **Buffer every Pi-facing line**, powered from Pi pin 1 (3.3 V), so it goes
  high-impedance when the Pi is off. Use an I2C buffer for I2C, and 1T45/LVC-class parts
  for GPIOs.
- **Do not** enable the `i2c-rtc,ds3231` overlay. The Pi 5 has its own RTC [checked].
- Pi bus addresses: BME688 0x76/0x77, SHTC3 0x70, MCU 0x2A (proposed), plus 0x51 if we
  choose to emulate the Witty Pi (see M5). No clashes.
- Private bus addresses: LT8491 from {0x10, 0x19, 0x20, 0x29} [mirror], INA226
  0x40/0x41 [checked], DS3231M 0x68 [not checked].

### H5. LVD thresholds on a flat LiFePO4 curve, and reconnect cycling

**Problem.**

- A 12.0–12.4 V cut under a 3–4 A Starlink load can trip at a fairly high real state
  of charge.
- As soon as PV starts, terminal voltage jumps to charge level. "Reconnect at 13.0 V"
  then reconnects at almost any charge, and the loads cycle on and off.
- The energy budget is tight: 25–40 W of Starlink against 2 × 100 W of panels under
  canopy. LVD and recovery will be the **most-used** code path, not a corner case.

**Fix.**

- Current-compensated thresholds, using the INA226 reading.
- Reconnect only after ≥ 13.0 V held for N minutes at near-zero net discharge, or
  after a coulomb-counted gain, plus a minimum off time.
- Set SPARROW's Starlink threshold (currently `>= 20.0` at
  `starlink/starlink_sleep_schedule.py` L318/L324 [checked]) **above** the board LVD,
  e.g. 12.6 V, so software sleeps Starlink before hardware cuts it.

### H6. Starlink converter sizing and fuse

**Problem.** The spec asks for 15 V at ≥ 60 W (4 A) with a 5 A output fuse. Starlink
Mini peaks are described as "above 40 W" (spec) and up to about 60 W [not checked].

- At 60 W the converter has no headroom.
- At 75 W, a 5 A fast fuse sits right at its rating.
- From a 10 V bus, a 15 V / 5 A output needs about 8.1 A of inductor current
  [calc, agent]. That is over the TPS55289's 8 A limit [checked].

**Fix.**

- Design for **15 V / 5 A (75 W)**, with converter current limit about 5.5 A and a
  **slow-blow 6.3 A** output fuse.
- **LM5176** (55 V operating / 60 V abs max, external FETs, Altium EVM files,
  LCSC C442493) [checked].
- Bench-confirm with the real Mini.

### H7. The Pi watchdog's hard power cycle can corrupt the SD card and loop forever

**Problem.**

- A hard cut during writes corrupts the SD card or SSD.
- The Pi may not send heartbeats during a long boot (fsck, Docker pulls).
- A Pi that never comes up becomes an endless boot loop that drains the battery.

**Fix.**

- The watchdog first asserts shutdown request (GPIO4), waits for halt or a timeout,
  then cuts power.
- Boot grace period of about 5–10 min before heartbeat monitoring starts.
- Exponential back-off after repeated failures, plus a daily retry.
- Every action reason logged to a register the Pi can read. Witty Pi 5 has the same
  idea ("last action reason") [checked].

---

## MEDIUM

### M1. Board area, height and flat underside: feasibility risk

This is the biggest schedule risk, not a field risk.

**Problem.** The board must hold:

- three switching converters (two of them 4-switch buck-boost types, with 10 A and
  5 A inductors);
- three reverse-polarity stages;
- two Kelvin shunts;
- five TVS/fuse sets;
- four field power connectors, USB-C and a 40-pin IDC;
- a 2032 holder;
- the MCU, RTC and aux supply.

All of this goes on one side of 54 × 85 mm.

- A 2×20 shrouded IDC is about 56 mm long [not checked], so it must run along the
  85 mm edge.
- Mated plugs and cable bend radius count against 14 mm. Any vertical connector is
  likely over that, so use right-angle connectors throughout.
- "No protruding leads" conflicts with through-hole power connectors and the IDC.

**Fix.**

- Run a placement feasibility pass first in checkpoint 2.
- SMD or press-fit connectors wherever they exist.
- 0.3 mm insulating sheet on the tray, and a protrusion check in the mechanical gate.
- If it doesn't fit, drop in this order:
  1. on-board sensor footprints;
  2. the separate switch connector (merge it into an aux header);
  3. a second stacked board.

### M2. Pi 5 USB current: PD source vs. config route

**Problem / facts [checked: Raspberry Pi docs at 7376533, white paper RP-009856-WP-1]:**

- Without a 5 A supply, the Pi 5 limits its USB ports to **600 mA**, and USB boot is
  disabled. The AudioMoth and XBee are USB-powered from the Pi.
- `usb_max_current_enable=1` lifts the port limit to 1.6 A. EEPROM
  `PSU_MAX_CURRENT=5000` skips PD negotiation.
- USB Type-C R2.0 §4.8.1.1: a receptacle source **shall not** advertise more than 3 A
  unless it discovers an e-marked 5 A cable over PD. §4.8.1.2: a **captive** cable may
  be advertised up to its rating [checked].
- No open-source 5 V/5 A PD *source* reference design was found [checked: none found].
  TPS25750's 5 V switch is 3 A only [checked].

**Fix / recommendation: the config route.**

- Rp = 10 kΩ, advertising 3 A [checked: Type-C R2.0 Table 4-24].
- 5.15–5.2 V buck output to cover cable drop.
- A short, heavy cable.
- `usb_max_current_enable=1` **and** `PSU_MAX_CURRENT=5000` in the setup notes.
- Pi buck: **LM61460** (36 V operating / 42 V abs max, 6 A) [checked].

### M3. Shutdown-handshake details

**Problem [checked: overlays README at f2491b7, Pi docs]:**

- `gpio-shutdown` defaults to GPIO3 (SCL). It must be set with `gpio_pin=4`.
- `gpio-poweroff` defaults to GPIO26 (matches the spec). There is no Pi 5-specific
  statement that it works.
- If `POWER_OFF_ON_HALT=1`, the Pi's PMIC turns all rails off at halt. The
  halt-complete signal may then disappear along with 3.3 V.
- GPIO8 is SPI0 CE0, so `dtparam=spi=on` would fight the Starlink line.

**Fix.**

- Treat **either** GPIO26 asserted **or** Pi 3.3 V (pin 1) collapsing as "halted",
  plus a timeout fallback.
- Document `gpio_pin=4` and SPI-off.
- Bench-verify on a Pi 5.

### M4. VE.Direct emulation details

**Problem [checked: VE.Direct Protocol PDF (history to 3.34), SPARROW at f790f3d]:**

- GPIO14/15 on a Pi 5 need `dtoverlay=uart0-pi5`. `serial0`/`ttyAMA10` is the debug
  connector. The device name for the GPIO14/15 UART wasn't confirmed, so bench-check
  it (likely `ttyAMA0`).
- SPARROW only uses PPV, H20, H22, V and IL (`sparrow/rest_client.py` L138–175). It
  does not verify the checksum.
- **SPARROW bug:** `rest_client.py` L184 treats H20/H22 as kWh. They are 0.01 kWh, so
  stored yields are 100× too high.
- **SPARROW writes HEX-mode settings to the "Victron"**
  (`sparrow/controller_settings.py` L168–173). Its defaults are for 24 V: absorption
  27.2 V, float 26.8 V, load on/off 24.08/22.08 V.
- IL (load current) is not directly measured. Starlink has INA226 #2, but the Pi rail
  has no sensor.

**Fix.**

- The MCU emits a text frame only and **ignores HEX writes**. It never lets software
  set charge voltages.
- Remove or disable `controller_settings.py` in the SPARROW change list.
- Fix the H20/H22 unit bug in that list too.
- Compute IL = LT8491 output current − battery current.
- PID: pick a SmartSolar model with a load output, since IL and LOAD are only valid on
  those [checked]. Exact PID choice [not checked], e.g. 0xA053 75|10.

### M5. The SPARROW setup script hard-requires a device at 0x51

**Problem [checked, sparrow_setup.sh @f790f3d]:**

- `detect_wittypi5()` probes 0x51 and `exit 1`s if nothing answers (L328–335, exit at
  L333).
- It then writes register 17 = 0 and exits if readback ≠ 0 (L339–352, exit at L350).
- The calls at L859–862 are unconditional.
- The spec says to avoid 0x51.

**Fix (pick one):**

- (a) Remove L859–862 plus the WP5 variables at L121–125. This is what the spec asks:
  document the lines.
- (b) Have the MCU answer a minimal Witty Pi 5 register subset at 0x51: reg 0 =
  firmware ID, and reg 17 = DEFAULT_ON_DELAY, R/W [checked: Witty Pi 5 firmware
  `src/i2c.h`, BSD-3]. SPARROW then runs unmodified.

I recommend (a), with (b) as a cheap fallback.

### M6. No on-board fuse on the B-bus, and fuse replaceability

**Problem.**

- The spec fuses the battery, PV and Starlink, but not the B-bus. That input can carry
  three packs × 15 A.
- SMD fuses on the board can't be replaced in the field.

**Fix.**

- 15 A fuse on the B-bus input, with copper sized for the combined path.
- Prefer **inline replaceable** fuses in the battery and PV leads, and keep on-board
  SMD fuses as last-resort protection.

### M7. Parts rated for 60 °C ambient

**Problem.**

- A CR2032 is often rated to only +60 °C [not checked]. A BR2032 typically goes to
  +80–85 °C [not checked].
- Electrolytics have short life at these temperatures.

**Fix.**

- **BR2032** in an SMD 2032 holder. Keystone 3034 is about 4.1 mm tall [not checked].
- Ceramic and polymer capacitors only.
- Check every part against 85 °C local temperature.

### M8. ESD and surge on off-board wires

**Problem.** The vandal switch/LED (4 wires) and the Qwiic sensor cable leave the board
and are touched or exposed.

**Fix.**

- ESD diodes and series resistors on those lines.
- Specify the switch's LED voltage. Ring-LED switches come in 3/6/12 V variants.

### M9. Running from PV with no battery present

**Problem.** "Survive battery disconnected with PV present" is required. But the MPPT
alone can't carry the Starlink boot peak, so the bus will collapse and the loads will
brown-out cycle.

**Fix.**

- Firmware only enables loads when a battery is present, detected by INA226 behaviour
  and LT8491 status.
- Bus TVS SMBJ/SMCJ16A–18A (clamp 26–29 V [checked]). Every bus-side part must be rated
  ≥ 30 V.
- Note: INA226 is 36 V operating / 40 V abs max [checked], so it is fine on the bus but
  **cannot** sit on the PV side.

---

## LOW / spec gaps

- **L1. Heat-edge location is not given in board coordinates.** "Right wall" must map
  to x = 54 or x = 0 (and which way the board faces). **Need from you.**
- **L2. `design/prompt.md` is a PDF.** Rename it to `.pdf` or replace it with the real
  Markdown (toolchain report T3).
- **L3. "Thermal relief rules for high-current pads."** Use solid or wide-spoke
  connections on power pads. Standard thermals choke 15 A. JLC reflow handles solid
  connections.
- **L4. SPARROW change list is incomplete.** It also needs:
  - a heartbeat daemon (GPIO17);
  - `gpio-shutdown,gpio_pin=4` and `gpio-poweroff`;
  - `uart0-pi5`;
  - USB current settings;
  - removal of the Witty Pi step;
  - `controller_settings.py` disabled;
  - the H20 unit fix.
- **L5. Quiescent budget.** Figures [mirror/checked]:

  | Item | Current |
  |---|---|
  | STM32G031 Stop 1 | ~3.7 µA |
  | INA226 shutdown | 0.5 µA each |
  | LT8491 shutdown | ≈ 0; not switching 2.65 mA |
  | DS3231M | [not checked] |

  The LT8491 must be in shutdown at night, or it alone breaks the 1–2 mA target.
- **L6. The Pi 5's own RTC is unused.** Fine. Note that its battery connector expects a
  rechargeable cell [checked], if anyone fits one.
- **L7. Energy budget** (outside board scope) will be included at checkpoint 2.

---

## Decisions recorded (2026-10-28)

- **Protection changes C1–C4: approved**, provided they don't make the engineering too
  complex. Taken to mean the simplest proven form of each:
  - C1: one LM74500-Q1 + N-FET per battery input (one IC + one FET each).
  - C2: one voltage-detector/comparator IC with hysteresis, ANDed into the two enables.
  - C3: a diode-OR of PV and the bus into one wide-input regulator, with LT8491 defaults
    held in its EEPROM. A separate BMS-wake circuit only if bench tests show it's needed.
  - C4: Voc limit 46 V, SMCJ48A, parts on the PV side rated ≥ 100 V, an external
    arrester, and the low-side N-FET reverse stage (the simplest option).
- **C6 connectors:** the panels' own PV adapters plug straight into the Dome. The PV
  input uses that connector type at the enclosure wall, with a short pigtail to a
  PV-only board connector. It is a different family from battery and Starlink, so no
  cross-mating. **Open:** confirm the adapter type (MC4?). An MC4 can't sit on the board
  within 14 mm.
- **Toolchain:** standing OK to install and fix anything needed. venv rebuilt, PyYAML
  and poppler installed, spec renamed to `prompt.pdf`.

## Decisions still needed before checkpoint 2

1. A-pack BMS charge-current limit, charge temperature window, and how its BMS wakes
   after a trip (H1, H2, C3).
2. OK to use reverse-polarity FETs that conduct both ways (LM74500-class or P-FET) on
   battery and B-bus, with an ideal diode only on PV (C1)?
3. OK to add a hardware supervisor that overrides Starlink fail-safe ON at critical
   voltage (C2)?
4. OK to add a PV-fed aux supply for cold start (C3)?
5. PV limit Voc = 46 V, all PV-side parts ≥ 100 V, and an external surge arrester (C4)?
6. Remote MCU firmware update from the Pi (C5): OK to use one or two spare Pi GPIOs?
7. Distinct connector families per function (C6). Do you already have connectors on the
   packs or panels we must match?
8. Split I2C (private MCU bus plus a buffered Pi bus), with no DS3231 overlay (H4)?
9. Starlink output 15 V / 75 W with LM5176, fuse 6.3 A slow-blow (H6)?
10. Pi power by the config route (M2), not a PD source?
11. SPARROW 0x51: remove the setup lines (recommended) or emulate (M5)?
12. MCU: STM32G0 (recommended: µA-level stop current, no external flash or crystal)
    or RP2350 (same family as Witty Pi 5, but higher sleep current and more parts)?
13. 4 layers with 2 oz outer copper (H3, M1)?
14. Which board edge is the heat wall (L1)?
