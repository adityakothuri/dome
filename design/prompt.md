# Dome "A board": KiCad CLI design prompt (Rev B)

> **Rev B, 2026-10-28.** This file supersedes `design/prompt.pdf` (Rev A, the original).
> Main change: the **Witty Pi 5 HAT+ stays** as a separate module on the Pi. It handles
> Pi power regulation, the RTC, scheduling, Pi shutdown and the Pi watchdog. The old
> block 3 (5 V buck, USB-C, USB PD) is removed. Block 4 keeps only what the Witty Pi
> does not cover. Decisions approved at checkpoint 1 are folded in and marked
> **[approved]**. The reasoning is in `design/design_review.md`; the full change list is
> at the end of this file.
>
> **Rev B.1, 2026-10-29.** The owner delegated the open questions and D1–D20; the answers
> are in `docs/plan.md` and folded in below as **[decided]**. Heat edge, board frame and a
> corner chamfer come from the enclosure CAD (`../dome_cad`, v41).

## ROLE AND GOAL

You are a senior hardware engineer working entirely from the command line with
KiCad's `kicad-cli`, KiCad's Python API (`pcbnew`), and Python scripts. Design a single
custom PCB ("A board") that replaces **three** separate off-the-shelf parts in a
solar-powered wildlife monitoring station:

- a Victron SmartSolar MPPT charge controller;
- a MikroElektronika Pi 3 Click Shield with a Relay 3 Click (switches Starlink power);
- an Environment 3 Click (BME688 sensor).

The **Witty Pi 5 HAT+** (UUGear) stays, mounted on the Pi. This board supplies it with
battery power.

Produce a KiCad project (schematic + 2-layer or 4-layer layout), BOM, 3D STEP of the
assembled board, pin map, and a bring-up test plan. Question any requirement below
that looks wrong and explain your reasoning before designing around it.

The biggest rule of this project: **DO NOT INVENT CIRCUITS YOU CAN REUSE.** Wherever a
proven open-source design, vendor reference design, or evaluation board exists for a
block, use it as the starting point, adapt it to our specs, and audit it before
building on it (see "REUSE POLICY" and "AUDIT PROCEDURE" below). Original design work is
only for the glue between blocks and for anything with no usable reference.

## TOOLCHAIN (KiCad CLI workflow)

### Version and capability check (do this first)

- Run `kicad-cli version` and record it. Target KiCad 9 or newer. Pin that version for
  the whole project and write it in the README. *(Pinned: 10.0.7.)*
- Before using ANY `kicad-cli` subcommand or flag, run `kicad-cli <command> --help` and
  confirm the flag exists in this version. Do not use flags from memory.
- Confirm `import pcbnew` works in the Python that ships with KiCad. Record the path.
- `kicad-cli` checks and exports; it does not draw schematics or place parts. Say
  plainly which authoring method you will use (below) and what it can and cannot do.
- If a step genuinely needs the KiCad GUI (for example importing an Eagle file, if the
  CLI cannot), stop and tell me exactly what to click; do not fake it.

### Authoring method

- **Single source of truth:** keep a design file (`design/board.yaml` or JSON) that
  lists blocks, parts, nets, connector pinouts, I2C addresses, board outline, mounting
  holes, keep-outs, and placement zones. Every schematic and layout file is regenerated
  from it by scripts. Never hand-patch generated files; change the source and rebuild.
- **Schematic:** generate real, human-readable `.kicad_sch` files (hierarchical, one
  sheet per block) using a Python generator (for example kicad-skip, SKiDL, or direct
  S-expression writing; pick one, justify it, and stick with it). I must be able to open
  and read the schematic in KiCad, so a netlist alone is not enough.
- **Layout:** build `.kicad_pcb` with the pcbnew Python API, in this order:
  1. board outline;
  2. mounting holes;
  3. footprint placement from the design file;
  4. copper zones for power;
  5. routing.

  Route all high-current and power paths (battery, PV, Starlink, Witty Pi supply,
  switching loops) explicitly by script, as zones or wide tracks. An autorouter
  (Freerouting via Specctra DSN/SES) is allowed for low-speed signals only, and only
  after power routing is done.
- **Libraries:** prefer the official KiCad libraries. For LCSC parts not in them, use
  easyeda2kicad to pull symbol, footprint and 3D model by LCSC number, then audit every
  one of them (pin numbers, pad sizes, 3D model alignment) against the datasheet. Keep
  all project-specific symbols, footprints and 3D models in a project-local library so
  the repo is self-contained.

### Required build gates (run every build, in a Makefile or script)

1. `kicad-cli sch erc`: zero errors. Every waived warning is listed with a reason.
2. `kicad-cli pcb drc` (with schematic parity check enabled if the version supports it)
   using a JLCPCB-matched `.kicad_dru` rule file: zero errors, zero unconnected items.
3. Exports, all from `kicad-cli`: schematic PDF, BOM (CSV with LCSC numbers), Gerbers,
   drill files, pick-and-place, and a STEP of the populated board.
4. STEP check: every footprint has a 3D model (list any missing and fail the build),
   and the exported board fits the envelope 54 × 85 mm, max 14 mm above the top surface,
   nothing below the bottom surface.
5. Mechanical check: script-verify the outline, the four M3 holes at (4,4), (50,4),
   (4,81), (50,81), and that no part is on the bottom side.

A build that fails any gate is not a deliverable. Report the gate results in a short
build report every time.

### Repo layout

| Directory | Contents |
|---|---|
| `design/` | `board.yaml` (source of truth), `reuse_log.md`, `design_review.md`, this prompt |
| `scripts/` | schematic + layout generators, checks, exports |
| `lib/` | project symbols, footprints, 3D models |
| `kicad/` | generated `.kicad_pro` / `.kicad_sch` / `.kicad_pcb` |
| `out/` | gerbers, drill, BOM, CPL, PDF, STEP, `build_report.md` |
| `firmware/` | MCU firmware outline |
| `docs/` | pin map, I2C table, power tree, test plan, SPARROW change list |

### Checkpoints (stop and wait for my OK at each)

1. Design review + list of chosen reference designs with audit results.
2. Block diagram, power tree, and full schematic (ERC clean).
3. Placement only, before any routing (show a top-view render and the heat-edge plan).
4. Routed board, DRC clean, all exports, before anything is ordered.

## REUSE POLICY

For each block, search for an existing open-source or vendor reference design first.
Use them in this order of preference:

1. The chip vendor's own evaluation board or reference design (schematic, layout, BOM)
   and the datasheet's typical application circuit.
2. Well-maintained open-source hardware from known sources (Raspberry Pi Ltd, Adafruit,
   SparkFun, MikroElektronika schematics, Microsoft SPARROW repo).
3. Other public designs (GitHub, forums), only if 1 and 2 have nothing, and with extra
   scrutiny.

Starting points to check (verify each one exists and is current; do not trust this
list blindly):

- **MPPT:** Analog Devices LT8491 datasheet application circuits and its demo board
  documentation and design files.
- **MCU:** STM32G0 **[approved]**. ST AN5096 and the Nucleo-G0 schematics.
- **Witty Pi 5:** UUGear's open-source Witty Pi 5 firmware, software and user manual,
  as the reference for its I2C register behaviour, low-voltage and recovery logic, and
  what it covers. The module itself is bought, not redesigned.
- **Relay 3 Click:** MikroE's published schematic, for reference only. We are replacing
  the relays with a regulated, enable-controlled Starlink output (block 5).
- **BME688 / SHTC3:** Adafruit and SparkFun open-source breakout designs; Qwiic /
  STEMMA QT connector convention.
- **INA226:** TI datasheet and EVM (high-current shunt layout, Kelvin sensing).
- **Reverse polarity:** TI LM74500-class (conducts both ways) for battery and B-bus.
  For PV, a 100 V-rated stage; a low-side N-FET is approved. See block 2.
- **15 V 60–75 W Starlink buck-boost:** vendor EVM designs for whichever controller you
  pick (for example TI LM5176/LM5177 or ADI LT8390 class).

### Stitching rules

- Each reused design becomes its own hierarchical sheet with clear interface nets, so
  blocks stay separable and auditable.
- Keep the reference's proven parts of the layout (switching loop placement, ground
  return, sense routing) as close to the original as the board outline allows. Say
  where and why you had to deviate.
- Recalculate every component value for OUR specs. Eval board defaults will not match
  (different input range, current, battery chemistry).
- Log everything in `design/reuse_log.md` (format below).

## AUDIT PROCEDURE (required before using any external design)

Do not build on an external design until it passes this audit. Write the result into
`design/reuse_log.md`.

1. **Provenance:** who published it, URL, revision or commit hash, date. Official
   vendor or Raspberry Pi Ltd sources rank highest.
2. **License:** record it. Note obligations (for example CC BY-SA requires attribution
   and share-alike; some vendor files are "reference only"). Flag anything that blocks
   reuse.
3. **Errata and issues:** check the vendor errata, the latest datasheet revision, and
   the repo's open issues. List known bugs and whether they affect us.
4. **Datasheet match:** compare the reference schematic against the CURRENT datasheet
   typical application. Any difference must be explained.
5. **Spec match:** recompute values for our requirements (18 to 46 V PV, 4S LiFePO4
   14.4 V absorption, charge current per block 1, 0 to 60 °C ambient). Check voltage,
   current, power and temperature ratings of every part with derating at 60 °C.
6. **Parts:** confirm every part is active (not EOL) and in LCSC/JLCPCB stock, or list an
   in-stock alternate with a pin-compatibility note.
7. **Footprints and symbols:** verify pin numbering and land patterns against the
   datasheet, especially anything from easyeda2kicad or a random library.
8. **Verdict:** PASS, PASS WITH CHANGES (list them), or FAIL (fall back to the datasheet
   application circuit and say so).

`reuse_log.md` table columns: Block | Source + URL | Revision/commit | License | What was
reused | Changes made | Audit verdict | Notes

Never claim a design was "verified" or "tested" unless you actually ran the check. If
you could not access a source, say so instead of guessing its contents.

## PROJECT CONTEXT

The station is "the Dome": a compact, travel-ready version of Microsoft SPARROW
(open-source solar AI wildlife station). A Raspberry Pi 5 (8 GB) runs AI models on
camera trap photos and audio, and uploads results via a Starlink Mini.

**Deployment:** Salonga National Park, DRC (equatorial rainforest), strapped to a tree,
unattended for months. Hot, very humid, no one nearby to fix anything. Reliability and
automatic recovery matter more than features.

**Enclosure "A"** mounts on the back of the Starlink Mini. Inside A:

- one 12.8 V LiFePO4 battery (labeled 96 to 99 Wh);
- the Pi 5 with a **Witty Pi 5 HAT+** stacked on its 40-pin header;
- this board.

Up to three identical battery packs ("B packs") dock to A and connect in parallel on the
same 12 V bus (max 4 batteries total; manufacturer parallel limit). Each B pack is only a
bought LiFePO4 pack, its printed casing, and a 4-pin magnetic connector (2 pins per pole,
10 A per port). Per-port fuses (10 A [decided D23]) sit in a 3-way block inside A, off this
board; their combined lead is this board's B-bus input.

- B packs have **NO** electronics: no ESP32, no per-pack monitoring, no data link.
- All battery monitoring happens on this board (INA226 #1 measures the combined bus).
- Do not add B-pack signal pins, comms, or presence detect.

**Things the Pi handles itself (NOT on this board):** AudioMoth microphone (USB),
Ethernet to the Starlink Mini, WiFi hotspot to the cameras, XBee radio (USB).

**Things the Witty Pi 5 handles (NOT on this board):**

- Pi 5 V supply (its own 6–30 V input DC/DC, up to 5 A, Mode 1 Power HAT+);
- RTC with coin cell;
- on/off scheduling;
- clean Pi shutdown (over I2C);
- Pi watchdog (I2C heartbeat);
- Pi low-voltage shutdown and recovery on its VIN;
- the user button (its SWITCH pad).

## MECHANICAL CONSTRAINTS (hard limits)

- **Board outline:** 54 × 85 mm rectangle with a **3 mm 45° chamfer at the (0,0) corner**
  [decided D22]; without it the corner sits 0.15 mm inside the enclosure's right wall.
- **Board frame [decided]:** KiCad top view with the top of the screen toward the
  Starlink ports. KiCad x = 71 − dish x, KiCad y = −61 − dish y (dish frame of
  `dome_cad`). The y = 85 edge lies on the bottom wall; x = 0 faces the right diagonal
  wall; x = 54 faces the centre bay (fuse block, then the Pi).
- **Mounting:** 4 × M3 holes, 4 mm in from each corner: (4,4), (50,4), (4,81), (50,81),
  measured from one board corner.
- **Height:** max 14 mm above the board top, including parts and mated plugs. Tallest
  expected part is the MPPT inductor at about 12 mm. Above the board there is 15 mm to
  the lid.
- **ALL components on the TOP side.** The underside sits about 0.5 mm above a tray and
  must be flat (no bottom-side parts, no protruding leads; trim or use SMD).
- The board sits on a 2 mm tray, above the battery, beside the Pi.
- **Heat edge [decided]: the y = 85 edge** (54 mm, flush against the bottom wall; the
  only edge with a wall along its whole length, measured in the CAD). Place the hot
  parts of all converters (inductors, power MOSFETs, sense resistors) there, with edge
  copper for a gap pad. The wall is printed ASA, so this is a weak heat path; copper
  spreading and the loss budget do most of the work. Expect several watts of total
  loss at midday (see design review H3). Edge allocation for connectors is in
  `docs/plan.md` §3.
- Model connector bodies in the 3D STEP (not just footprints), so the enclosure CAD
  (CadQuery, B-rep) can check clearances. Use manufacturer STEP models where available.
  Also export a simple keep-out envelope STEP (board + max part height) for early
  enclosure work.

## ELECTRICAL BLOCKS

### 1. MPPT solar charger (replaces Victron)

- **PV input:** two 100 W, 12 V-class panels in series. Vmp about 36 V, Voc up to about
  44 V. **Design limit Voc(max) = 46 V [approved].** Design input range 18 to 46 V; every
  PV-side part rated ≥ 100 V [approved].
- **Controller:** LT8491-class buck-boost MPPT with I2C telemetry (or justify an
  alternative). Start from the vendor reference design (see REUSE POLICY). Store working
  charge settings in the LT8491 EEPROM so it charges with no MCU help (cold start, see
  block 4).
- **Battery:** 4S LiFePO4, 12.8 V nominal, 10 to 14.6 V operating range. Absorption
  14.4 V (max 14.6 V), float 13.5 to 13.6 V, no temperature compensation (lithium).
- **Charge current [decided D14]:** the LT8491 has no firmware current limit, and its
  limit covers battery + load together (audit A1).
  - **8 A total-output ceiling set by RSENSE2** (6 mΩ stocked value gives 8.3 A; about 1 C into a lone A pack). It
    changes by swapping one resistor, with no respin.
  - Power stage (inductor, FETs) sized for 10 A.
  - Firmware-changeable: charge voltages, temperature window, charge enable.
  - An MCU trim of IMON_OUT has a footprint, not fitted (bench evaluation only).
  - Charge window **0 to 45 °C**, changeable in firmware.
  - No pack datasheet yet: if the chosen pack's maximum charge is under 1 C, change
    RSENSE2 before assembly.
- **Battery temperature sensor input (mandatory):** a 2-wire NTC input for a sensor on
  the A pack, wired to the LT8491's temperature input so the hardware stops charging
  above 45 °C even if the MCU is down. The MCU also reads it and enforces the same limit.
  The box can reach 60 °C.
- **Must:**
  - block PV backfeed at night;
  - survive PV disconnected with battery present;
  - survive battery disconnected with PV present (no damage, no overvoltage on the
    battery bus).

### 2. Battery bus and monitoring

- **One bus:** A's battery + B-bus input in parallel. Fuses:

  | Path | Fuse |
  |---|---|
  | Battery | 15 A |
  | B-bus input | 15 A (per-port 10 A fuses are off-board, D23) |
  | PV | 10 A |
  | Starlink output | per block 5 |
  | Witty Pi output | per block 3 |

- **Reverse polarity protection.** A miswired connector already reversed polarity once
  during prototyping; the board must survive it on every input.
  - **Battery and B-bus [approved]:** one protection stage per input that blocks reverse
    polarity but **conducts in both directions** once polarity is correct (charge
    current flows into the battery). LM74500-class controller + N-FET, or P-FET. **No
    ideal diode here**; it would block charging.
  - **PV [approved]:** 100 V-rated low-side N-FET (or 80–100 V controller), plus night
    backfeed blocking.
- **TVS surge protection** on PV and on the battery bus.
  - PV: SMCJ48A class.
  - Bus: clamp below the lowest bus-side rating. The Witty Pi input is 30 V max, so the
    bus TVS is SMBJ16A class (26 V clamp).
  - An **external PV surge arrester** at the MC4 cable entry **[approved]** (lightning
    region; on-board TVS alone is not enough).
- **INA226 (or similar) on the battery lead:** bidirectional current and voltage, sized
  for at least 20 A through the shunt path.
- **Second INA226 on the Starlink output**, so we can measure Starlink power draw
  (needed for field power studies).
- **Low-voltage disconnect for Starlink** (replaces the Victron load output): cut the
  Starlink rail at about 12.0 to 12.4 V, reconnect at about 13.0 V (thresholds
  configurable in firmware). The point is to cut loads BEFORE the battery BMS trips; a
  tripped BMS puts the battery to sleep.
  - The Pi's own low-voltage shutdown is done by the Witty Pi (block 3).
- **Hardware critical-voltage supervisor [approved]:** a comparator with hysteresis,
  independent of the MCU, that cuts both the Starlink rail and the Witty Pi output at a
  critical voltage (about 11.5 V). It overrides the Starlink fail-safe ON.

### 3. Witty Pi 5 supply (replaces old block 3)

- A **fused, polarity-protected battery-bus output** to the Witty Pi 5 HAT+ VIN.
  - Witty Pi side: KF350-2P screw terminal, 3.5 mm pitch, rated 6–30 V DC.
  - Our board side: a locking, keyed 2-pin connector.
  - The Witty Pi powers the Pi 5 through the header; its DC/DC gives 5.25 V, up to 5 A.
- **[decided D4/D16/D18]** It skips the firmware LVD. TPS3701 supervisor + P-FET
  high-side switch + 5 A fuse. The switch has a turn-on delay, and the MCU holds it off
  until a battery is confirmed. It is also cut for an MCU "last resort" power cycle
  after hours with no heartbeat.
- **Do NOT** route Pi power through our 40-pin ribbon. Pins 2/4 on the ribbon carry the
  Witty Pi's 5 V and must be left unconnected on this board.

### 4. Board MCU (Witty Pi covers the rest)

- Small always-on microcontroller: **STM32G0 [approved]**, on a low-quiescent 3.3 V
  regulator. Target this board's quiescent current under 1 to 2 mA with Starlink off
  (the Witty Pi's own standby draw of about 0.7–3 mA is separate).
- **Cold-start aux supply [approved]:** the MCU and LT8491 bias come from PV **or** the
  battery bus (diode-OR into one wide-input regulator rated for the PV side). The board
  must restart from PV alone after the bus has collapsed.
- **MCU duties:**
  - LT8491 configuration and telemetry;
  - INA226 reads;
  - VE.Direct emulation;
  - Starlink control, low-voltage disconnect and fail-safe;
  - battery temperature check;
  - status to the Pi.
- **Removed from this board** (now done by the Witty Pi): DS3231M RTC, coin cell,
  scheduled Pi power cycling, shutdown handshake, Pi watchdog, vandal switch and button.
  The enclosure's vandal switch contacts wire to the Witty Pi's SWITCH/GND pads, not to
  this board.
- **Switch LED ring [decided D21]:** the MCU drives the vandal switch's LED ring through
  one N-FET on a 2-pin connector (status blink codes).
- **Remote firmware update [decided D1]:** STM32 ROM UART bootloader. The Pi drives NRST
  (open-drain buffer) and BOOT0 via GPIO 4 / GPIO 26.

### 5. Starlink power switch (replaces Relay 3 Click)

- **Supply:** Starlink Mini input range is 12 to 48 V DC, draw about 25 to 40 W, with boot
  spikes above 40 W. A 12.8 V LiFePO4 bus can sag to 10 V, so feed Starlink from a
  buck-boost regulated to about 15 V with an enable pin. **[decided D8]** LM5176, 15 V /
  5 A (75 W), 6.3 A slow-blow fuse.
- **Starlink Mini connector:** 5.5 × 2.1 mm barrel (5521), centre positive [web,
  secondary; measure the real jack]. A cable with a molded plug passes through the M12
  collar gland and ends in a crimp housing at this board.
- **Control from the Pi:** BCM GPIO 8 (header pin 24). Existing SPARROW software drives
  it **active low**: GPIO 8 LOW = Starlink ON, HIGH = Starlink OFF.
- **Fail-safe ON:** if the Pi is off, crashed, or the ribbon is unplugged, Starlink must
  stay ON (the original design used the relay's normally-closed contact for this, so
  remote access is never lost).
  - GPIO 8 has a default pull-up at Pi boot.
  - The MCU owns the enable. It follows GPIO 8 only while the Pi heartbeat (GPIO 17) is
    present, and defaults to ON otherwise.
  - The enable must also default to ON in hardware if the MCU itself is unpowered or in
    reset.
  - **Exception [approved]:** the hardware critical-voltage supervisor (block 2)
    overrides fail-safe ON.
- Output fuse, current sense (INA226 #2), and soft-start to limit inrush.

### 6. Environment sensing (replaces Environment 3 Click)

- BME688 (I2C 0x76 or 0x77) and optionally SHTC3 (0x70). SPARROW's software already
  auto-detects both at these addresses.
- The enclosure vent is on the opposite wall from this board, so put the sensors on a
  tiny separate breakout. It is its own small KiCad board in the same project, built
  through the same gates, and connected by a short I2C cable (Qwiic / STEMMA QT JST-SH
  4-pin) so it can sit at the vent.
- Keep footprints on the main board as an option.
- Base the breakout on an audited open design.
- Do NOT conformal coat the BME688 / SHTC3 sensing openings (mask them).

## PI INTERFACE (one 40-pin ribbon to the Pi 5 header, via the Witty Pi's stacking header)

The Witty Pi 5 uses **only** the following header pins (manual rev 1.03: "no longer uses
any GPIO pins other than the I²C interface"):

- I2C1 (GPIO 2/3), shared;
- ID_SD/ID_SC (GPIO 0/1, pins 27/28) for its HAT+ ID EEPROM;
- 5 V and GND pins, to power the Pi.

Our pin map, with no conflicts:

| Pin | Signal | Direction | Notes |
|---|---|---|---|
| 3 / 5 (GPIO 2/3) | I2C1 | shared | Devices: Witty Pi 5 (0x51), BME688 (0x76/0x77), SHTC3 (0x70), board MCU as target (free address; 0x2A proposed). No DS3231 on this bus. Check for clashes. |
| 8 / 10 (GPIO 14/15) | UART | board ↔ Pi | VE.Direct, see below |
| 24 (GPIO 8) | Starlink enable | Pi → board | Active low, see block 5 |
| 11 (GPIO 17) | Heartbeat | Pi → board | Used by the MCU to decide whether to follow GPIO 8 |
| 13 (GPIO 27) | Interrupt / alert | board → Pi | |
| 27 / 28 (GPIO 0/1) | Reserved | — | ID_SD/ID_SC belong to the Witty Pi's HAT+ EEPROM. Not connected on this board. |
| 2 / 4 | 5 V | — | Carries the Witty Pi's 5 V. **Not connected on this board.** |
| 1 / 17 | 3.3 V | — | Logic reference and Pi-alive sense only |
| GND pins | Ground | — | As needed |

- GPIO 4 (pin 7) and GPIO 26 (pin 37) are now free. They previously carried the shutdown
  handshake. **[decided D1]** They now drive MCU NRST and BOOT0 (buffered) for remote
  firmware update.
- **VE.Direct on the UART:** the MCU outputs VE.Direct TEXT protocol frames at 19200 baud
  8N1, once per second, so SPARROW's existing Victron code works unchanged.
  - Required fields: V (battery mV), I (battery mA), VPV (PV mV), PPV (PV W), CS (charge
    state), IL (load mA), LOAD (ON/OFF), H20 (yield today, 0.01 kWh), H22 (yield
    yesterday, 0.01 kWh), plus PID, FW, SER#, and a valid Checksum line per the Victron
    VE.Direct text protocol.
  - SPARROW then just points its VE_DIRECT_PORT setting at the Pi 5 UART0 device.
  - Use Victron's published VE.Direct protocol document as the reference, not memory.
- Use level-safe connections (Pi GPIO is 3.3 V only, not 5 V tolerant), and nothing may
  back-power an unpowered Pi.
- Encode this pin map in the design source file and generate `docs/pin_map.md` from it.

## CONNECTORS (choose specific, field-rated parts; locking where possible)

| Connector | Rating / type | Notes |
|---|---|---|
| Battery in | 15 A | |
| B-bus in | 15 A | Power only: two conductors, no signal pins |
| PV in | 10 A | **[approved]** The panels use **MC4**. An MC4 bulkhead goes on the enclosure wall, with a short pigtail to a **locking** board connector of a PV-only family |
| Starlink DC out | 5 A, locking | Cable to the Mini's 5521 barrel jack (see block 5). Same family as the Witty Pi output, keyed differently (D2) |
| Switch LED | 2-pin | Vandal switch LED ring, MCU-driven (D21) |
| Witty Pi power out | 2-pin, locking | To the Witty Pi KF350 terminal |
| 40-pin IDC header | | Pi ribbon |
| Battery NTC | 2-pin | |
| JST-SH sensor breakout | 4-pin | |
| SWD/programming header | | For the MCU |

Removed: USB-C power out, switch contacts (now at the Witty Pi), CR2032 holder.

- Polarized, keyed connectors only. No connector should be able to mate reversed, or
  mate into a different function's socket (PV, battery, Starlink and Witty Pi use
  distinct families or keying).
- Every connector needs a manufacturer 3D model in the STEP export.

## ENVIRONMENT AND RELIABILITY

- **Conformal coat the whole board** (MG Chemicals 422B or similar). Define coating
  keep-outs on a dedicated User layer: connectors, sensor openings, test points. Export
  that layer as a PDF/SVG coating mask drawing.
- **Rainforest humidity and heat:** design for 0 to 60 °C ambient inside the box.
  - Power traces and copper sized for 15 A continuous on the battery path (2 oz copper
    preferred). Show the current-capacity calculation.
  - Thermal relief rules for high-current pads.
- Add test points for every rail and key signal for bring-up.

## SOFTWARE NOTES TO DELIVER WITH THE BOARD

- **Starlink threshold:** SPARROW currently keeps Starlink OFF below 20.0 V battery
  (written for its 24 V battery). This must change to a 12 V value, above the board's
  Starlink LVD, in `starlink_sleep_schedule.py`.
- **Witty Pi setup stays:** SPARROW's setup script probes the Witty Pi 5 at I2C 0x51.
  0x51 is now a real Witty Pi, so **the setup script stays as is**. Document the Witty Pi
  settings to apply:
  - power source priority = VIN;
  - low-voltage and recovery thresholds;
  - watchdog enable;
  - default-on.
- **config.txt:** document any config.txt changes (UART0 on GPIO 14/15, USB current).
- **MCU firmware outline:**
  - LT8491 configuration;
  - INA226 reads;
  - VE.Direct emulation;
  - Starlink low-voltage disconnect with hysteresis;
  - Starlink fail-safe and heartbeat gating;
  - battery temperature;
  - status register for the Pi.
- Reuse logic from UUGear's open Witty Pi 5 firmware where it fits, with attribution and
  license noted in the reuse log.

## MANUFACTURING

- Prefer JLCPCB / LCSC stock parts for assembly, with alternates listed.
- Use JLCPCB's published capabilities for the chosen layer count and copper weight in
  the `.kicad_dru` rule file.
- 2 or 4 layers (justify). Show a power budget and thermal estimate.

## DELIVERABLES

1. Short design review first: list any problems with these requirements, plus the
   toolchain capability report (KiCad version, what the CLI and Python API can and
   cannot do here).
2. Reuse log with audit results for every external design used.
3. Block diagram and power tree with currents and losses.
4. Design source file + generator scripts + build script (Makefile).
5. Generated KiCad project: schematic, layout, `.kicad_dru` design rules.
6. Build report showing ERC and DRC results (zero errors) and all gate checks.
7. Fabrication outputs from `kicad-cli`: Gerbers, drill, pick-and-place, PDF.
8. BOM with LCSC part numbers and alternates.
9. 3D STEP of the populated board (connector bodies modeled) + keep-out envelope.
10. Pi pin map and I2C address table.
11. Firmware outline and SPARROW software change list.
12. Bring-up and test plan, including:
    - a reverse-polarity test on each input;
    - PV-only and battery-only startup;
    - PV-only cold start with the bus at 0 V;
    - Starlink low-voltage disconnect and recovery;
    - Witty Pi low-voltage shutdown and recovery through this board's output;
    - charge stop above 45 °C at the NTC input;
    - a 24-hour soak test.

## OUT OF SCOPE

AudioMoth, XBee, Ethernet, WiFi, cameras, Iridium, and the Witty Pi 5 hardware itself.
Don't add them.

---

## Change log: Rev A (`prompt.pdf`) → Rev B

| Area | Change |
|---|---|
| Role and goal | Replaces 3 parts, not 4. The Witty Pi 5 HAT+ stays |
| Block 3 | 5.1 V/5 A buck, USB-C power out and USB PD removed. Replaced by a fused Witty Pi supply output |
| Block 4 | RTC, coin cell, shutdown handshake, Pi watchdog, scheduled Pi power cycling and vandal switch removed (Witty Pi covers them). Cold-start aux supply added. MCU = STM32G0 |
| Block 1 | Voc limit 46 V, PV parts ≥ 100 V. Default charge 0.5 C ≈ 4 A and 0–45 °C, firmware-changeable. Mandatory battery NTC input |
| Block 2 | Battery and B-bus polarity protection conducts both ways (no ideal diode). B-bus 15 A fuse. Bus TVS limited by the Witty Pi's 30 V input. External PV arrester. Hardware critical-voltage supervisor. LVD now covers Starlink; the Pi LVD is the Witty Pi's |
| Pi interface | GPIO 4 / GPIO 26 handshake removed. GPIO 0/1 reserved. Pins 2/4 not connected. DS3231 removed from I2C; Witty Pi 0x51 added |
| Connectors | USB-C, switch/LED and CR2032 removed. Witty Pi output and battery NTC added. PV = MC4 bulkhead + pigtail to a locking board connector |
| Software notes | The SPARROW Witty Pi setup lines stay (0x51 is real) |
| Mechanical | Heat edge applies to all converters; edge TBD |

## Change log: Rev B → Rev B.1 (2026-10-29)

| Area | Change |
|---|---|
| Mechanical | Heat edge = y = 85 (bottom wall), from the CAD. Board frame defined. 3 mm corner chamfer at (0,0) |
| Block 1 | Charge current: 8 A ceiling by RSENSE2, not firmware-set (D14) |
| Blocks 3–5 | D1, D4, D8, D16, D18 folded in. Switch LED ring driven by the MCU (D21) |
| Context | B packs carry no fuse; per-port 10 A fuses in A's 3-way block (D23) |
| Connectors | Starlink output defined (Mini = 5521 barrel). Switch LED 2-pin added |
