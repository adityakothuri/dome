# Dome A board: design review

Rev 2, 2026-10-28. Applies to spec **Rev B** (`design/prompt.md`). The Witty Pi 5 HAT+
now stays on the Pi; section W covers what that changes. Rev 1 issues are kept below,
with their status updated. Reviewer: Claude.

Source tags:

| Tag | Meaning |
|---|---|
| **[checked]** | I ran it, or I opened a primary source this session (datasheet, repo at a pinned commit, official manual) |
| **[mirror]** | A third-party copy of the primary document, because the vendor site wouldn't load |
| **[not checked]** | From memory or search snippets |
| **[calc]** | My own arithmetic |

Witty Pi 5 sources:

- User manual rev 1.03, PDF dated 2026-06-17, https://www.uugear.com/doc/WittyPi5_UserManual.pdf
- `uugear/Witty-Pi-5-Firmware` @ `ea7645a1` (fw v1.7)
- `uugear/Witty-Pi-5-Software` @ `a2ffccb9`

All three are [checked]. Manual page numbers below are PDF page numbers.

Severity is how badly an issue could break the station in the field:

- **Critical:** the station dies, or a site visit is needed.
- **High:** likely field failure, or battery damage.
- **Medium:** degraded function, or a bring-up failure.
- **Low:** spec gaps.

---

## W. Witty Pi 5 HAT+ integration (new in Rev 2)

### W1. Which old block-4 features the Witty Pi covers

| Old block-4 feature | Covered by Witty Pi 5? | Evidence [checked] | Left on our board |
|---|---|---|---|
| Pi 5 V supply | **Yes.** 6–30 V VIN on a KF350-2P terminal, TPS54540 buck to 5.25 V, up to 5 A, "Mode 1 Power HAT+" | Manual pp. 5, 12, 14 | A fused battery output to its VIN (W2) |
| RTC + backup cell | **Yes.** RX8025 RTC (±3.8–5 ppm) with a CR2032 | Manual pp. 5, 12; fw `src/rtc.c` | Nothing |
| Scheduled Pi on/off | **Yes.** Schedule scripts run on the Witty Pi itself | Manual p. 5; fw `src/script.c` | Nothing |
| Clean shutdown handshake | **Yes, over I2C.** The `wp5d` daemon polls the shutdown register 0x47. Power is cut `POWER_CUT_DELAY` (default 15 s) after the Pi's 3.3 V drops | Manual p. 16; fw `src/i2c.h`, `src/power.c` (`GPIO_PI_HAS_3V3`) | Nothing. **No GPIO 4/26 handshake is needed** |
| Pi hardware watchdog | **Yes, over I2C heartbeat.** After `WATCHDOG` consecutive missed heartbeats it forces a power cycle. **Off by default (0)** | Manual pp. 16, 23; fw `conf.h` `CONF_WATCHDOG` | Setup note: enable it (W4c) |
| Low-voltage cutoff for the Pi | **Yes, on its VIN.** `LOW_VOLTAGE` (0.1 V steps) triggers a safe shutdown, **only when source priority = VIN** | Manual pp. 7, 22; fw `power.c` L547–570 | Setup note: `PS_PRIORITY` = VIN |
| Recovery after a low-voltage cutoff | **Yes.** It restarts the Pi when VIN rises above `RECOVERY_VOLTAGE`. **This only works if the Witty Pi stays powered** | Manual p. 22; fw `power.c` `vin_recoverable` | Drives the W2 recommendation |
| Recovery after total power loss | **Yes.** `DEFAULT_ON_DELAY` (reg 0x11) starts the Pi when power returns. SPARROW's setup writes it to 0, meaning immediately | fw `main.c` L375–381; SPARROW `sparrow_setup.sh` L339 | Nothing |
| Button | **Yes.** SWITCH/GND pads; one tap toggles the Pi on or off. Its LED pad is "not yet used in firmware" | Manual p. 35 | Nothing. A vandal switch, if wanted, wires to the Witty Pi pads |
| Over-temperature shutdown | **Bonus.** TMP112 sensor with `OVER_TEMP_ACTION` | Manual p. 7; fw `conf.h` | Setup note: shut down the Pi at about 75 °C board temperature |

**Gaps that stay on our board.** The Witty Pi cannot see or control any of these:

1. Starlink rail: enable, low-voltage disconnect, fail-safe ON, and GPIO 8/heartbeat
   gating.
2. Hardware critical-voltage supervisor. It protects the BMS from *all* loads, including
   the Witty Pi itself.
3. Cold-start aux supply from PV (C3).
4. MPPT, both INA226s, battery NTC charge inhibit, and VE.Direct emulation.

### W2. The Witty Pi supply output, and whether it should skip our low-voltage disconnect

**Facts [checked]:**

- Its VIN is 6–30 V on a KF350-2P screw terminal (3.5 mm pitch). Our bus runs
  10–14.6 V, which is well inside that.
- Its own draw is about 0.7 mA in hibernation. The manual says leakage through SDA/SCL
  raises total standby to **2.5–3 mA** with a Pi attached. Measured over USB; VIN not
  stated.
- With the Pi at full load (5.25 V × 5 A ≈ 26 W, about 90 % efficiency, 10 V bus), the
  input draws about **2.9 A** [calc].

**Recommendation: yes, it should skip the firmware low-voltage disconnect, but stay
behind the hardware critical supervisor.**

The voltage ladder below is a proposal, still open as decision D3.

| Bus voltage (falling) | Who acts | Action |
|---|---|---|
| about 12.6 V | SPARROW software | Sleeps Starlink (`starlink_sleep_schedule.py`) |
| about 12.2 V | Our MCU (firmware LVD) | Cuts the Starlink rail |
| about 12.0 V | Witty Pi `LOW_VOLTAGE` | Clean Pi shutdown. The Witty Pi then hibernates at a few mA and keeps watching VIN |
| about 11.5 V | Our hardware supervisor | Cuts the Starlink rail **and** the Witty Pi output. Protects the BMS during long dark spells |

Recovery:

- **Normal case:** the bus rises above `RECOVERY_VOLTAGE` (about 13.2 V; that only
  happens while charging). The Witty Pi then boots the Pi by itself, with clean
  sequencing and its schedule still intact.
- **Deep case:** the supervisor or BMS has cut everything. When the bus returns (the C3
  cold-start path), the Witty Pi powers up and `DEFAULT_ON_DELAY = 0` boots the Pi.

Why:

- If our firmware LVD cut the Witty Pi, every low-voltage event would become a hard power
  loss. Its own recovery logic and schedule would never run.
- If nothing could cut it, about 3 mA would drain a deeply discharged pack into a BMS
  trip. 3 mA × 12.8 V × 24 h ≈ 0.9 Wh/day [calc]: small, but not zero over a long dark
  spell.

Implementation:

- One P-FET (or load-switch) high-side switch. Its gate is driven by the supervisor AND
  an optional MCU "last resort" line (decision D4).
- Fuse 5 A slow-blow [calc].
- Wire ≥ 18 AWG with ferrules into the KF350.
- A locking 2-pin connector on our side.

### W3. GPIO check against our pin map

The Witty Pi 5 uses only these Pi header lines [checked]: "Witty Pi 5 no longer uses any
GPIO pins other than the I²C interface" (manual p. 37; earlier Witty Pi 4 used GPIO 4).

- **GPIO 2/3, I2C1:** shared. It is a target at 0x51.
- **ID_SD/ID_SC (GPIO 0/1, pins 27/28):** its HAT+ ID EEPROM (manual p. 16).
- **5 V and GND:** it *powers* the Pi through the header.
- The `wp5` software and `wp5d` daemon contain no GPIO access: I grepped
  `Witty-Pi-5-Software` and found none.

| Our signal | Rev A pin | Conflict? | Rev B action |
|---|---|---|---|
| I2C1 | GPIO 2/3 | Shared bus, no address clash | Bus = Witty Pi 0x51, BME688 0x76/0x77, SHTC3 0x70, MCU 0x2A. DS3231 0x68 removed |
| Shutdown request | GPIO 4 | No (the Witty Pi doesn't use it), but now redundant | **Removed.** The Witty Pi shuts the Pi down over I2C |
| Halt complete | GPIO 26 | No, but redundant | **Removed** |
| Heartbeat | GPIO 17 | No | **Kept.** Our MCU needs it to decide when to follow GPIO 8. The Witty Pi's heartbeat goes over I2C, where our MCU can't see it |
| Interrupt/alert | GPIO 27 | No | Kept |
| Starlink enable | GPIO 8 | No | Kept |
| UART | GPIO 14/15 | No | Kept |
| ID EEPROM | GPIO 0/1 | **Would conflict** if we used them | **Reserved, not connected** |
| 5 V | pins 2/4 | **Would conflict.** They carry the Witty Pi's 5 V output | **Not connected on our board.** Using pins 2/4 was already forbidden; now it's mandatory |

Mechanical: the ribbon plugs onto the Witty Pi's stacking header, not the Pi. Check the
total stack height (Pi + Witty Pi + IDC plug) against the enclosure. That's outside
this board [not checked].

### W4. New risks from keeping the Witty Pi

- **a. Humidity rating (High).** The manual rates it for "0~80%RH, no condensing" and
  −30–80 °C [checked]. A sealed rainforest box will exceed 80 % RH and may condense, and
  the Witty Pi is not conformal coated.
  - **Fix:** coat the Witty Pi ourselves, masking the USB-C, KF350, header, button and
    flash/RTC battery contacts. Put desiccant in the box. Decision D5.
- **b. Witty Pi coin cell (Medium).** It uses a CR2032 [checked]. CR2032s are often
  rated only to +60 °C [not checked], so at 60 °C ambient the cell's life is short. If
  the cell is dead and VIN is cut, the clock is lost after a supervisor/BMS cut, and the
  schedule runs wrong until the Pi gets network time.
  - **Fix:** fit a BR2032 (same size) in the Witty Pi.
- **c. Watchdog off by default, and it hard-cycles the Pi (Medium).** `WATCHDOG` defaults
  to 0 [checked]. When it fires, it forces a power cycle with no clean shutdown, which
  risks SD corruption (old H7).
  - **Fix:** enable it with a generous miss count (several minutes). Add it to the
    SPARROW setup notes. Use read-only root / overlayfs on the Pi if possible
    [suggestion].
- **d. USB current for AudioMoth/XBee (Medium).** The Pi is powered via the header, not
  USB-C PD. Pi docs say the 1.6 A USB limit is enabled if the supply "claims 5A" or if
  `usb_max_current_enable=1` is set [checked, Rev 1]. Whether the Witty Pi's HAT+ EEPROM
  claims 5 A is not stated in its manual [not checked].
  - **Fix:** set `usb_max_current_enable=1` in config.txt regardless.
- **e. Bus TVS vs. the Witty Pi's 30 V input (Medium).** SMBJ18A clamps at 29.2 V, too
  close; SMBJ16A clamps at 26.0 V [checked, Bourns].
  - **Fix:** use the SMBJ16A class on the bus. The fused output also limits fault
    current.
- **f. Screw terminal in a field box (Low).** The KF350 is a basic screw terminal.
  - **Fix:** ferrules, strain relief, and a retorque note in the assembly doc.
- **g. Quiescent budget (Low).** The Witty Pi's standby (0.7–3 mA) is separate from our
  board's 1–2 mA target. Night total with the Pi off is about 2–5 mA, or 0.6–1.5 Wh/day
  [calc]. Acceptable.
- **h. Recovery cycling on a flat LiFePO4 curve (Medium; same issue as H5).** The Witty
  Pi's recovery is a single threshold.
  - **Fix:** set `RECOVERY_VOLTAGE` to a value reached only while charging (about
    13.2 V), and keep it ≥ 1 V above `LOW_VOLTAGE`.

---

## CRITICAL

### C1. An ideal diode on the battery/B-bus would block charging. **Approved fix.**

Charge current flows *into* the battery through those same inputs. TI SLVAE57B §5.1
[checked]: an ideal diode is the wrong part when energy flows back toward the source.

**Fix [approved]:**

- One LM74500-Q1 + N-FET per input (it "does not have reverse current blocking"
  [checked]), or the P-FET from SLVA139.
- An ideal diode only on PV.

### C2. Starlink fail-safe ON defeats the low-voltage disconnect. **Approved fix, scope updated.**

**Problem.** An MCU hang at night with Starlink forced ON drains the pack into a BMS trip.

**Fix [approved]:** a hardware supervisor (about 11.5 V off, about 12.8 V on). It now
gates both the **Starlink rail** and the **Witty Pi output** (W2), and overrides
fail-safe ON.

### C3. Recovery from a dead bus or tripped BMS. **Approved fix.**

**Fix [approved]:**

- PV/bus diode-OR into one wide-input regulator for the MCU and LT8491 bias.
- LT8491 defaults held in its EEPROM.
- A separate BMS-wake circuit only if bench tests show the LT8491 won't wake a sleeping
  BMS.
- The Witty Pi then restarts the Pi through `DEFAULT_ON_DELAY = 0` (W1).

**Still the top bring-up test.**

### C4. PV surge vs. part ratings. **Approved fix.**

SMCJ48A clamps at 77.4 V [checked], which is above the LM74700's 65 V. LM74610 (42 V)
fails [checked].

**Fix [approved]:**

- Voc limit 46 V.
- SMCJ48A on PV.
- Every PV-side part rated ≥ 100 V.
- 100 V low-side N-FET for the PV reverse stage.
- External surge arrester at the MC4 entry.
- Night backfeed: a 4-switch buck-boost that has stopped switching has no body-diode
  path from VOUT to VIN [calc]. Confirm against the LT8491 datasheet.

### C5. The MCU is a single point of failure with no remote update path. **Open, decision D1.**

**Problem.** A firmware bug in the Starlink, LVD or MPPT logic would need a site visit.

**Fix:**

- STM32G0 ROM bootloader over the existing UART, with the Pi driving NRST and BOOT0
  through the now-free GPIO 4 and GPIO 26 (buffered).
- IWDG and brown-out reset always on.

### C6. Connectors that can mate into the wrong port. **Partly decided.**

**Problem.** A PV plug in the battery jack puts 44 V on the bus. That kills the INA226
(40 V abs max [checked]), the Witty Pi input (30 V) and the MCU regulator.

**Decided:** PV = MC4 bulkhead on the wall + pigtail to a locking, PV-only board
connector.

**Open:** connector families for battery/B-bus, Starlink out and the Witty Pi out.
Decision D2.

---

## HIGH

### H1. Charge current vs. pack rating. **Resolved by D14 (8 A ceiling).**

The LT8491 has no firmware current limit: RSENSE2 caps battery + load.

Default 0.5 C ≈ 4 A, changeable in firmware; hardware sized for 10 A [approved].

Open point: how the firmware changes the LT8491 current limit (register vs. sense
resistor / CTRL pin) [not checked]. To be confirmed from the datasheet at checkpoint 2.

### H2. Battery temperature. **Resolved.**

A mandatory 2-wire NTC input on the A pack goes to the LT8491 temperature input. The
window is 0–45 °C, changeable in firmware, and the MCU enforces the same limit
[approved]. The LT8491 default window is 0–50 °C [mirror], so it must be reprogrammed.

B packs have no sensor; they're assumed to be at A-pack temperature.

### H3. Thermal: about 8 W of loss in a sealed 60 °C box. **D6 decided; heat edge = bottom wall (y = 85).**

The Pi buck is gone, which removes about 2.2 W [calc]:

| Source | Calculation | Loss |
|---|---|---|
| MPPT, at the 4 A default | 4 A × 14.4 V ≈ 58 W | about 1.8 W |
| MPPT, at 10 A | | about 4.5 W |
| Starlink buck-boost | | about 3.8 W |

Midday total is about 6–8 W [calc, typical efficiencies]. Note that the Witty Pi now
dissipates its own buck loss near the Pi.

**Fix:**

- All converter hot parts on the heat edge (edge TBD by you).
- Exposed copper and a gap pad there.
- 4 layers with 2 oz outer copper.
- No electrolytic capacitors.

### H4. I2C ownership and back-powering the Pi. **Open, decision D7.**

The DS3231 is gone. The MCU still needs the LT8491 and INA226s while the Pi is off, and
the Witty Pi (0x51) is now a second device the Pi talks to.

**Fix:**

- **Private bus,** with the MCU as the only master: LT8491 (one of 0x10/0x19/0x20/0x29
  [mirror]) and INA226 0x40/0x41 [checked].
- **Pi bus:** Witty Pi 0x51, BME688, SHTC3, and the MCU as a target at 0x2A, behind a
  buffer powered from Pi 3.3 V.
- **Buffer every Pi-facing line,** so nothing back-powers a Pi that is off.
- The Witty Pi manual already reports 2.5–3 mA leaking via SDA/SCL into the Pi (W4g), so
  we must not add to it.

### H5. Low-voltage disconnect thresholds and reconnect cycling. **Open, decision D3.**

**Problem.** The LiFePO4 voltage curve is flat. Charging lifts the terminal voltage
straight away, so a simple reconnect threshold cycles on and off.

**Fix:**

- Current-compensated thresholds.
- Reconnect only after holding the voltage for a set time at near-zero net discharge.
- A minimum off time.
- Set the SPARROW threshold above the board LVD.
- See the W2 ladder for the proposed voltages.

### H6. Starlink converter sizing and fuse. **Open, decision D8.**

**Problem.** 60 W leaves no headroom. A 15 V / 5 A output from a 10 V bus needs about
8.1 A of inductor current [calc], over the TPS55289's limit [checked].

**Fix:** LM5176, 15 V / 5 A (75 W), current limit about 5.5 A, 6.3 A slow-blow fuse.

### ~~H7. Pi watchdog hard power cycle~~: moved to the Witty Pi configuration (W4c).

---

## MEDIUM

### M1. Board area, height and flat underside: feasibility risk

Rev B frees a lot of area: no 5 V buck, USB-C, RTC, coin cell or switch connector. What
remains:

- the MPPT and the Starlink buck-boost;
- three polarity stages;
- two shunts;
- the TVS/fuse sets;
- the PV, battery, B-bus, Starlink-out and Witty Pi-out connectors;
- the NTC input;
- the IDC header (about 56 mm long [not checked], so it runs along the 85 mm edge);
- the MCU and aux regulator.

**Fix:**

- Placement feasibility pass first at checkpoint 2.
- Right-angle connectors.
- SMD or press-fit parts wherever possible.
- A protrusion check in the mechanical gate.

### ~~M2. Pi 5 USB-C / PD~~: removed with block 3

The remaining USB-current point is in W4d.

### ~~M3. Shutdown handshake~~: removed

The Witty Pi does it over I2C (W1).

### M4. VE.Direct emulation details. **Open, decision D9.**

Checked against VE.Direct Protocol (history to 3.34) and SPARROW @f790f3d:

- GPIO 14/15 need `dtoverlay=uart0-pi5`. Confirm the device name on the bench.
- SPARROW uses only PPV, H20, H22, V and IL, and doesn't check the checksum.
- **SPARROW bug:** `rest_client.py` L184 treats H20/H22 as kWh. The protocol defines them
  in 0.01 kWh, so stored yields are 100× too high.
- **SPARROW writes 24 V HEX-mode settings** (`controller_settings.py` L168–173).
- **Fix:**
  - The MCU sends text frames only and ignores HEX writes.
  - Disable `controller_settings.py`.
  - Fix the H20/H22 unit.
  - Compute IL = LT8491 output current − battery current.
  - Pick a PID for a SmartSolar model that has a load output.

### ~~M5. SPARROW setup needs 0x51~~: resolved

0x51 is a real Witty Pi, and the setup script stays as is.

The script also writes reg 17 (`DEFAULT_ON_DELAY`) = 0 [checked]. That gives the
"boot when power returns" behaviour W2 relies on.

### M6. B-bus fuse and fuse replaceability. **Open, decision D10.**

**Fix:**

- 15 A fuse on the B-bus input.
- Replaceable inline fuses in the battery and PV leads.
- On-board SMD fuses as the last resort.

### M7. Parts at 60 °C ambient

Our coin cell is gone (the Witty Pi's cell is covered in W4b).

**Fix:**

- Ceramic and polymer capacitors only.
- Check every part against 85 °C local temperature.

### M8. ESD and surge on off-board wires

The switch is gone. Lines that still leave the board:

- the Qwiic sensor cable;
- the battery NTC wires;
- the ribbon.

**Fix:** ESD diodes and series resistors on the NTC and Qwiic lines.

### M9. Running on PV with no battery

The MPPT can't carry a Starlink boot peak on its own.

**Fix:**

- The MCU enables Starlink only when a battery is present.
- The Witty Pi will boot the Pi on PV-only power (it can't tell the difference). That's
  acceptable, because the Pi alone (≤ 26 W) is within MPPT output at midday
  [calc; to bench-test].

---

## LOW / spec gaps

- **L1.** Heat edge in board coordinates. **You will decide.**
- **L2.** Spec format. **Done:** `prompt.md` is now real Markdown (Rev B), and the
  original stays as `prompt.pdf`.
- **L3.** Use solid or wide-spoke connections on high-current pads.
- **L4.** The SPARROW change list now needs:
  - the GPIO 17 heartbeat service;
  - `uart0-pi5`;
  - `usb_max_current_enable=1`;
  - the Witty Pi settings: VIN priority, `LOW_VOLTAGE`, `RECOVERY_VOLTAGE`, `WATCHDOG`,
    over-temperature;
  - `controller_settings.py` disabled;
  - the H20 unit fix;
  - the Starlink threshold.

  The Witty Pi setup lines **stay**.
- **L5.** Our quiescent budget: STM32G031 Stop 1 about 3.7 µA [mirror], INA226 shutdown
  0.5 µA each [checked], LT8491 must be in shutdown at night (2.65 mA when not switching
  [mirror]).
- **L6.** Energy budget at checkpoint 2.

---

## Decisions recorded

| Date | Decision |
|---|---|
| 2026-10-28 (turn 2) | C1–C4 approved in their simplest form. PV = MC4. Toolchain installs: standing OK |
| 2026-10-28 (turn 3) | **Witty Pi 5 HAT+ stays.** Block 3 and the RTC/coin cell/handshake/button removed from block 4 |
| 2026-10-28 (turn 3) | MC4 wall bulkhead + pigtail to a locking board connector **approved** |
| 2026-10-28 (turn 3) | Battery defaults: 0.5 C ≈ 4 A, charge 0–45 °C, changeable in firmware, plus a mandatory battery NTC input |
| 2026-10-28 (turn 3) | MCU = **STM32G0** |
| 2026-10-28 (turn 3) | SPARROW setup script unchanged (0x51 is real) |
| 2026-10-29 | Owner delegated Q1–Q4 and D1–D20 ("answer yourself; use the CAD for question 1"). Answers and reasoning: `docs/plan.md` §1–2 |
| 2026-10-29 | Heat edge = **y = 85, the bottom wall** (measured in the v41 enclosure CAD) |
| 2026-10-29 | D1–D13, D15–D20 final at my pick. D14 revised. D21–D24 added (below) |

## Decisions D1–D24 (final, 2026-10-29; delegated by the owner)

| # | Decision | My pick | One-line reason |
|---|---|---|---|
| D1 | Remote MCU firmware update (C5) | **Yes:** STM32 UART bootloader, Pi drives NRST/BOOT0 via the freed GPIO 4 / GPIO 26 (buffered) | Avoids a site visit for any firmware bug, using pins and a UART we already have |
| D2 | Connector families (C6) | **Three distinct locking families:** one for battery + B-bus (≥ 15 A), one for Starlink out + Witty Pi out (keyed differently from each other), one for the PV pigtail. Exact parts picked at checkpoint 2 after height checks | Nothing can mate into the wrong port, and you only stock three families |
| D3 | Voltage ladder (W2/H5): SPARROW 12.6 V, MCU Starlink LVD 12.2 V, Witty Pi `LOW_VOLTAGE` 12.0 V / `RECOVERY_VOLTAGE` 13.2 V, hardware supervisor 11.5 V off / 13.3 V on, plus a reconnect dwell and minimum off time | **Approve these as starting values** (all but the supervisor are firmware/config changes) | Sheds the biggest load first, keeps the Pi longest, and stops the BMS from tripping |
| D4 | Witty Pi output | **Skip the firmware LVD; switched only by the hardware supervisor, plus an MCU "last resort" power cycle after hours with no heartbeat** | Keeps the Witty Pi's own recovery and schedule alive, and still protects the BMS and can unstick a hung Witty Pi |
| D5 | Conformal coat the Witty Pi and fit a BR2032 in it (W4a/b) | **Yes** | Rated only to 80 % RH non-condensing; a CR2032 at 60 °C is marginal |
| D6 | Layer count / copper (H3, M1) | **4 layers, 2 oz outer** | Heat spreading and a solid ground plane under two switchers, on a small board |
| D7 | I2C split (H4) | **Private MCU bus (LT8491, INA226 ×2) + MCU as a buffered target on the Pi bus** | No multi-master hangs, and no back-powering of an unpowered Pi |
| D8 | Starlink converter (H6) | **LM5176, 15 V / 5 A (75 W), 6.3 A slow-blow fuse** | Headroom for boot peaks at a 10 V bus; Altium EVM files available; on LCSC |
| D9 | VE.Direct (M4) | **Text frames only, ignore HEX writes; PID of a SmartSolar with a load output (e.g. 0xA053, 75/10) [not checked]; add the SPARROW fixes to the change list** | SPARROW's HEX writes carry 24 V settings that must never reach our charger |
| D10 | Fusing (M6) | **15 A on the B-bus; replaceable inline fuses in the battery and PV leads; SMD fuses on the board as the last resort** | The B-bus can carry 3 × 15 A, and blown fuses must be field-replaceable |
| D11 | Bus TVS (W4e) | **SMBJ16A class (26 V clamp)** | Stays below the Witty Pi's 30 V input limit |
| D12 | Starlink gating (block 5) | **The MCU follows GPIO 8 only while the GPIO 17 heartbeat is present *and* Pi 3.3 V is up; otherwise Starlink ON** | Survives the Pi's GPIO 8 boot pull-up, a crash, and an unplugged ribbon |
| D13 | Sensor breakout base | **SparkFun BME688 + SHTC3 Qwiic designs (CC BY-SA 4.0)** | Has PDF schematics; the license only needs attribution and share-alike on the breakout files |
| D14 | Charge-current control (audit A1) | **Final: RSENSE2 = 8 A total-output ceiling (6.2 mΩ; built with the stocked 6 mΩ = 8.3 A); power stage sized for 10 A; IMON_OUT trim footprint not fitted.** Change the resistor if the chosen pack is rated under 1 C | No pack datasheet exists; 8 A matches the enclosure's cap and the 10 A B-port rating |
| D15 | Key-part sourcing (A6) | **Order LT8491 + LM74500 now; SLVA139 P-FET as plan B** | 4 and 0–1 in stock |
| D16 | Supervisor / Witty Pi switch (A8) | **TPS3701 + P-FET switch + 5 A fuse** | 1.4 mA less night current than an eFuse, and one threshold for both loads |
| D17 | LT8491 I2C (A3) | **LT8491 behind a powered-off-high-Z buffer** | Otherwise the bus hangs every night |
| D18 | No-battery gating (A5) | **Supervisor turn-on delay, plus the MCU holds the Witty Pi output until a battery is confirmed** | The LT8491 can't feed loads without a battery |
| D19 | VE.Direct LOAD/IL (K4) | **LOAD = Starlink state; IL = all load current** | SPARROW computes load power as V × IL |
| D20 | MCU package (A6) | **STM32G031G8U6** | 8,476 in stock vs 89 |
| D21 | Vandal switch LED ring | **MCU-driven via one N-FET, 2-pin connector**; switch contacts go to the Witty Pi | Field status without opening the box |
| D22 | Board outline | **3 mm 45° chamfer at (0,0)**; holes unchanged | The corner sits 0.15 mm inside the right wall in the v41 CAD |
| D23 | B-port fuses (off-board 3-way block) | **10 A per port**; board B-bus input stays 15 A | Each magnetic port is rated 10 A |
| D24 | B-port soft-start switches | **Not on rev 1** | Keeps B packs and the board simple; charge packs full before docking |
| D25 | Board area (checkpoint 2 feasibility: 132 % fill) | **Approved 2026-10-29:** Pi link = 12-pin locking JST GH + harness (was 40-pin IDC); test points = bare pads on the bottom layer; battery + B-bus in one Mini-Fit Jr 2×4 (J101); Starlink + Witty Pi out in one Micro-Fit 2×3 (J401); **plus an L-shaped board extension into the enclosure's centre bay** (requested from the CAD side: `../dome_cad/requests/2026-10-29_pcb_area_and_interface.md`) | Without the extension the board is still at 104 % fill |
| D26 | Review H2: reversed pack hot-plugged onto a live bus | **Accepted (waived), 2026-10-29:** keyed Mini-Fit housings plus a polarity check on every harness at assembly; the fuses are the backstop | The alternative input stage adds complexity for a case the connectors already prevent |

| D27 | PV clamp margin and the LT8491's 80 V rating (logic review 2026-11-02, MPPT 1 and 6; review M4) | **Accepted:** SMCJ48CA stays (VC 77.4 V at 19.4 A vs LT8491 VIN 80 V / SW1 81 V). The LT8491 is the one PV-side part below the ≥ 100 V rule; no 100 V MPPT controller with the same function exists in this family. A lower TVS (SMCJ43/45CA) would sit under or at the 46 V cold Voc | The external arrester at the wall takes real lightning energy, so D301 only sees the residual. C343 damps hot-plug ringing. Bench: hot-plug a real cable at 46 V and capture VIN/SW1 |
| D28 | Charging needs the battery NTC (logic review, MPPT 3) | **Intended:** with J302 open the LT8491 reads "battery disconnected" and does not charge, so B packs are not charged without A's NTC lead | Fail-safe for a lost sensor in a 60 °C box; field harness keeps the NTC with A's pack |
| D29 | Starlink output rating (logic review, Starlink S1) | **Restated:** 4.3 A continuous at 60 °C (65 W at 15 V); 75 W only as short peaks. F401 6.3 A T stays (the SCT1032 family stops at 6.3 A) | Starlink Mini draws 2–2.7 A; the current limit (5.4–7.1 A, hiccup) handles overloads before the fuse |
| D30 | Single point: the supervisor's 5 V rail or buffer U106 failing (logic review, Starlink N4) | **Accepted:** SUP_OK then reads low, so the Witty Pi output and Starlink stay OFF until repair | Fails toward protecting the batteries; both parts are low-stress (≤ 30 V, µA loads). Bench: verify SUP_OK low with U104 removed |
| D31 | C324 rating vs the 26 V bus clamp (logic review, MPPT 2) | **Changed:** EEHZC1V470P 47 µF 35 V (was EEHZC1E101XP 100 µF 25 V; Panasonic ZC technical data gives no surge rating) | Same rule as C331 (review L1). ESR 60 mΩ damps more per µF; output loop is bench-verified anyway |
| D32 | Routing method (checkpoint 4) | **Power copper by script; Freerouting for the rest.** Power paths, the hot loops, GND entry vias, heat vias and the Kelvin tap stubs are scripted from `design/routing.yaml` as pours, tracks and vias. Freerouting 2.4.1 (Java 25, headless) routes the remaining nets: signals, gate drive, thin branches of power nets and the Kelvin pairs (as their own temporary nets, so they cannot join a pour). Every Freerouting result is audited by `check_route.py`. | The spec allows an autorouter for low-speed signals after the power routing. Gate drive is included because its nets are short 2-pin runs and the audit checks layer and length. Recorded so a reviewer can object. |
| D33 | Heat vias (pre-routing review B1, 2026-11-03) | **Vias only join copper of the same net.** GND exposed pads go to In1 and B.Cu. DC-net FET tabs go to own-net In2 islands (0.21 mm above B.Cu GND). Switch-node tabs and inductor pads get no vias. | heat_plan.md asked for vias under every FET tab; for the switch nodes that would spread SW copper onto inner layers (EMI) and, onto B.Cu, short to the GND pour. Q303 is the warmest switch FET, at an estimated +25 K. |
| D34 | Battery-path copper (pre-routing review B2) | **Sized for 15 A** (spec), not the 11 A worst load: 4.2 mm on 2 oz, or pours. | prompt.md: "Power traces and copper sized for 15 A continuous on the battery path". |
| D35 | High-voltage spacing (pre-routing review B3, S1) | **0.5 mm** between the PV/SW1 group (PWR_PV + HV_SIG) and every other net, for tracks, pours, vias and pad-to-copper. Pad to pad stays with the land patterns. | IPC-2221 B4 (under mask, 31-100 V) is 0.13 mm and A6/A7 (terminations) 0.4-0.5 mm; humid tropical site. |
