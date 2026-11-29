# SPEC (frozen copy of section 1 of design/DOME_A_PCB_MEGA_PROMPT.md, taken 2026-11-28)

Change only via state/DECISIONS.md + human approval.

## 1. WHAT THIS BOARD IS (ground truth)

**One-line summary:** a 4-layer, L-shaped side-carrier board that sits beside a Raspberry Pi 5 + NVMe stack inside Dome A's trapezoid shell, connects to the Pi by one latching harness, acts as the hub for every wire in the box, and replaces the Witty Pi 5, the Relay 3 Click, the Genasun solar controller, the Starlink step-up box and all the Wago/fuse wiring. It charges a 4S LiFePO4 battery bank from solar, runs a supervisor MCU that decides what gets power and when, and feeds the Pi, the Starlink Mini, the AudioMoth and spare outputs.

**Stays OFF this board:** the Pi 5 and its NVMe base (bought), the outside environmental sensor (BME688 + SHTC3 on a tethered board in a radiation shield; this board only has its connector), the battery cells (bought packs with their own BMS).

### 1.1 System context (verify any number marked *assumed* before relying on it)

| Item | Value |
|---|---|
| Battery chemistry | 4S LiFePO4, 12.8 V nominal, bus range ~9.2 to 14.6 V |
| A pack (inside Dome A) | BatterySpace CU-K157 flat, 12.8 V 6.6 Ah, 84 Wh. Max charge ~3.4 A |
| B packs (clip onto A's sides, up to 3) | BatterySpace 12.8 V 4.5 Ah 57.6 Wh, 18650. Standard charge 4.5 A, max 5.6 A, CC/CV to 14.6 V, cutoff 225 mA, over-discharge cutoff 9.2 V, charge temp -10 to 45 °C, discharge 7.3 A max (polyswitch). 20 AWG leads |
| B packs have NO electronics | Just cells + BMS + fuse + connector. All port intelligence lives on this board |
| Solar | Two panels wired in SERIES at the tree. *Assumed* 2 × 100 W "12 V" panels: Vmp ~36 V, Imp ~5.5 A, Voc ~44 V for the string. Replace with real panel datasheet values (OPEN) |
| Solar entry | MC4 panel-mount bulkheads on A's underside, then a short 16 AWG lead to this board |
| Pi 5 + NVMe | 5.1 V, up to 5 A (25 W) |
| Starlink Mini | Accepts 12 to 48 V DC. Up to ~60 W peak (*verify*). Fed at 30 V so it never browns out as the battery sags |
| AudioMoth | USB powered and USB data to the Pi |
| Max board load at worst case | ~9 A from the battery bus at 10.5 V. Battery-side copper and connectors rated 15 A |

### 1.2 Blocks and starting part choices

These are **starting choices, not gospel**. For each one: pull the current datasheet, confirm every rating against this system, confirm LCSC stock. If a part is wrong, unsuitable or unavailable, propose a substitute in `state/DECISIONS.md` with the reason. **Never silently swap a part.**

| # | Block | Starting part | Job | Must verify |
|---|---|---|---|---|
| B1 | Solar MPPT charger | TI **BQ25756** (VQFN-36, 5 × 6 mm, 0.5 mm pitch, LCSC C19272232), 4 external N-FETs, inductor, 5 mΩ battery sense resistor | Buck-boost charge 4S LiFePO4 from the series string with full-sweep MPPT | Input 4.2 to 70 V. 1 to 16 cell LiFePO4. Datasheet requires 5 mΩ RBAT_SNS when using the ICHG pin. Load must sit in parallel with the battery for MPPT. Copy TI's BQ25756EVM power-stage layout |
| B2 | PV input protection | TVS + 10 A fuse + reverse-polarity/backfeed blocking (ideal diode controller such as LM74700 + N-FET) | Survive lightning surge on a long tree cable, wrong polarity, night backfeed | TVS standoff ≥ 1.1 × worst-case cold string Voc AND clamp voltage ≤ BQ25756 VAC abs max. Show the calculation |
| B3 | Battery port A | Mini-Fit Jr 4-pin (2+/2−) + battery-side TVS + field-replaceable 15 A fuse | Main pack in | Charger output lands on the battery side of the load disconnect so it can ALWAYS charge |
| B4 | B-pack side ports | One high-side switch per port (e.g. TI TPS1HB08 family) + ADC voltage sense on the port side | Connect a B pack only after it is fully seated and within ~0.2 V of the bus. Keeps A's exposed contacts dead when nothing is attached. Current-limits a short | Rating at 14.6 V bus, current limit setting, reverse current behaviour when the port is the higher-voltage side. Port count: default 3 (OPEN: 2 side ports with chaining vs 3 direct) |
| B5 | Battery monitor | TI **INA228** + 1 mΩ 2512 shunt | Coulomb counting of net battery current (charge minus loads), bus voltage, die temp as enclosure temp | Shunt power at 15 A, Kelvin routing, I2C address |
| B6 | Load disconnect | TI LM74502 + 2 back-to-back N-FETs | Master cut for all loads, controlled by MCU. Reverse-polarity protection for loads | Bidirectional blocking, gate drive, quiescent current |
| B7 | Always-on 3.3 V | TI **TPS62933** (3.8 to 30 V in, ~12 µA IQ) | Powers MCU, RTC, INA228, SHT40, env sensor port. Fed from battery OR solar (diode-OR) so sunlight alone can wake the MCU after a dead battery | Light-load efficiency, IQ |
| B8 | Supervisor MCU | Raspberry Pi **RP2350A** + W25Q128 flash + 12 MHz crystal | Replaces the Witty Pi 5 brain. Port the open-source Witty Pi 5 firmware. Schedules, low-voltage rules, frozen-Pi watchdog, port control, charger config over I2C | Minimal RP2350 hardware design guide compliance (regulators, decoupling, crystal load caps, BOOTSEL, SWD) |
| B9 | RTC | Micro Crystal **RV-3028-C7** + CR2032 holder | Keeps time for years on a coin cell | I2C address, backup switchover |
| B10 | Pi 5 V supply | TI **TPS56637** (28 V in, 6 A) set to 5.1 V, then TI **TPS25947** eFuse | Back-powers the Pi through the Pi harness into its 40-pin header 5 V pins (HAT+ back-power rules apply even though this is not a stacked HAT). eFuse blocks backfeed if someone plugs USB-C into the Pi | Raspberry Pi HAT+ spec for back-powering. Enable pin controlled by MCU |
| B11 | HAT+ ID | 24C32 EEPROM on ID_SD/ID_SC | Lets the Pi 5 draw full 5 A for USB/NVMe | HAT+ spec EEPROM contents and pull-ups |
| B12 | Starlink 30 V | High-side switch (TPS1HB08 family) BEFORE a boost controller (TI **LM5123-Q1** or equivalent) to 30 V | A boost that is off still passes battery voltage through, so the switch goes first | Boost output range ≥ 30 V at ≥ 2.2 A, efficiency, inductor saturation current. If LM5123 cannot do it, pick a boost controller that can and log why |
| B13 | Spare 12 V outputs ×2 | TI **TPS2HB16** dual high-side switch | Camera, IR light, fan later. Current sense to MCU ADC | Ratings |
| B14 | AudioMoth USB power | TI **TPS2553** USB power switch | MCU can power-cycle a hung AudioMoth. USB data from a Pi USB port arrives via a 4-pin internal header and passes to a USB-A receptacle | USB 2.0 D+/D- routing as a 90 Ω diff pair, short |
| B15 | Inside humidity | Sensirion **SHT40** | Enclosure health: rising humidity = failing seal. Keep it AWAY from heat sources (milled slots, thin copper, per Sensirion design guide) | I2C address vs others |
| B16 | Outside env sensor port | 4-pin JST-GH (Qwiic pinout) with TPS22916 load switch on 3.3 V | Off-board BME688 + SHTC3 in a radiation shield, matching SPARROW | Address collision check with BME688/SHTC3 |
| B17 | UI | Power button + RGB status LED via JST-GH 4-pin to an IP67 panel button | Physical power button, status | |
| B18 | Debug | USB-C for RP2350 flashing, SWD pads, test points on every rail (PV, BAT, 30 V, 5 V, 3.3 V) | Field diagnosis without opening everything | |

### 1.3 Interconnect architecture (commercial-grade: no Wagos, no splices, no loose terminals)

**ARCHITECTURE DECISION (locked, Nov 28):** The Raspberry Pi 5 and its NVMe base stay as a separate, bought stack. This board is an **L-shaped side carrier** beside the Pi in the same plane (section 1.4). CM5 integration is recorded as Rev B only.

**THE BOARD IS THE HUB.** Every power path in Dome A starts or ends on this PCB. The battery bus, the ground, the fusing and the switching all live in copper on this board. Inside the enclosure there are **no lever nuts (Wagos), no screw-terminal splices, no butt splices, no inline fuse holders and no soldered pigtails**. Every wire is a **crimped, keyed, latching, wire-to-board connector** at the board end, and either a sealed bulkhead or a crimped, latching connector at the other end. This is how commercial products are built: the wiring harness is a separate, documented, replaceable part that plugs in one way only.

**Connector rules:**
- **Power (battery, B ports, PV, Starlink, spare 12 V, Pi 5 V):** latching, polarized, crimp-terminal, wire-to-board power connectors from one family (starting choice: **Molex Mini-Fit Jr** for the battery bus and B ports, **Molex Micro-Fit 3.0** for lower-current power). Size every circuit to ≤ 80% of the terminal's rated current at 45 °C for the wire gauge used, using the manufacturer's derating table. Use **two terminals per polarity** wherever one is not enough (e.g. the main battery bus at up to 15 A). Gold or tin plating: one plating per mating pair, never mixed. Verify LCSC stock or plan to hand-fit only the through-hole housings after JLCPCB assembly (log it).
- **Signals (I2C, button, LED, sense, USB data):** latching, keyed **JST GH** (1.25 mm) or equivalent.
- **No unlatched headers or friction-fit connectors** for anything that leaves the board, except the Pi 40-pin header end of the Pi harness (below), which gets a retention method.
- **Field-replaceable protection:** the main battery path gets one board-mounted, field-replaceable fuse (mini blade fuse in a PCB holder, or equivalent) in addition to the electronic current limits, so a tech can restore a station with a spare fuse. Everything else is protected electronically (eFuses, high-side switches with current limit).
- **Every board connector** is a different size or key where a mix-up is possible (e.g. PV vs battery vs Starlink can't be swapped). Plugging any harness into the wrong socket must be mechanically impossible.

**Board connectors (model every body as a part, not just its holes):**

| Board connector | Mates with | Carries | Notes |
|---|---|---|---|
| Mini-Fit Jr 4-pin (2+ / 2−) | A pack harness | Battery bus, up to 15 A | Main battery entry. Fuse holder right behind it |
| 3 × Mini-Fit Jr 2-pin (or 4-pin if current needs 2 per pole) | B-port harnesses from the side connectors (Mill-Max Maxnetic 6-pin, 3+/3−, or Amphenol DuraSwap; OPEN) | One B pack each, ≤ 7 A | Each behind its own high-side switch |
| Micro-Fit 3.0 2-pin | MC4 bulkhead inner leads (16 AWG) | PV in, series string ~36 V, ≤ 6 A | Unique key so it can't take a battery plug |
| Micro-Fit 3.0 2-pin | Starlink harness | 30 V out, ≤ 2.5 A | Different pin count or key from PV |
| 2 × Micro-Fit 3.0 2-pin | Spare harnesses | Switched 12 V | |
| **Pi harness** (see below) | Pi 5 40-pin header | 5.1 V up to 5 A + I2C + ID EEPROM lines + control GPIOs | |
| JST GH 4-pin | Env sensor harness to an **M8 4-pin IP67 bulkhead** on the shell | 3.3 V switched, I2C | The outside sensor plugs into the M8, like commercial outdoor sensors |
| JST GH 4-pin | IP67 panel button with LED ring | Button, LED | |
| USB-A (power switched by board) + JST GH 4-pin data input | AudioMoth via an **IP67 USB bulkhead** on the shell; data from a Pi USB port via short internal cable | USB 2.0 | |
| USB-C | Service only (MCU flashing) | | Not exposed outside the shell |
| CR2032 holder | | RTC backup | Retention clip; coin cell retained against vibration |

**The Pi harness (board ↔ Pi 5), because the Pi is separate:**
- Board end: one latching connector (e.g. Micro-Fit 3.0 dual-row) carrying: 5.1 V on two circuits, GND on at least three circuits, I2C SDA/SCL, ID_SD/ID_SC (HAT EEPROM lives on THIS board and is reached over the harness), Pi heartbeat GPIO, Pi shutdown-request GPIO, and the power-button GPIO.
- Pi end: a 2 × 20 **crimp housing** (2.54 mm, e.g. Molex C-Grid or equivalent) with only the needed positions populated, plus a printed retention clip or latch in the enclosure so it cannot back off the header under vibration.
- 5 V goes into the Pi's 5 V header pins (back-powering per the Raspberry Pi HAT+ / Pi 5 power guidance). The Pi's EEPROM config must set `PSU_MAX_CURRENT=5000` (or the HAT+ EEPROM must declare it) so the Pi allows full USB/NVMe current. Size wire and terminal so the voltage at the Pi header stays ≥ 5.0 V at 5 A; compute the drop and, if needed, raise the buck setpoint within the Pi's limits.
- The NVMe base stays connected to the Pi by its own PCIe ribbon, untouched.

**Harness deliverable (`out/HARNESS.md` + drawings):** for every harness: name, both connector part numbers, terminal part numbers, wire gauge and colour, length, pinout table, current rating, strain relief and routing notes. Harnesses must be buildable by a harness shop (JLCPCB/PCBWay cable assembly) or by hand with one ratchet crimp tool. Include a list of the crimp tools required.

**Ground and current flow:** one star ground on the board. The battery negative passes through the INA228 shunt **on the board**, so every amp in or out is counted. No load or charger returns current to a pack except through the board.

### 1.4 Board shape and mechanical rules

**The whole point of this board is to shrink Dome A.** The board's outline is NOT fixed at the Pi's rectangle. It comes from the enclosure, and you must choose it on purpose.

**Reference form factor (from Adi):** a PeakDo-style trapezoid pack that latches into the Starlink Mini's kickstand recess: about 260 mm base, 150 mm tall, 38 mm thick, a flat battery along the base, one trapezoid/L-shaped PCB filling the narrowing upper area, MC4-style bulkheads and the power button on the base edge, and cables exiting up into the recess. Dome A follows this look, but it also has to hold a Pi 5 + NVMe stack. **Default layout to evaluate first:** battery bar along the base (≤ 180 × 60 × 27 mm so its top corners clear the slanted walls), Pi 5 + NVMe above it on one side with ports facing up toward the recess, and this board as an **L-shape** filling the other side plus a strip across the top (~5,800 mm² available in that layout). A HAT stacked on the Pi is likely too tall for a 38 mm shell; confirm with the envelope's measured stack height before ruling it out.

**Port zoning (decided Nov 28):** the Starlink Mini's back slopes away toward its edges, so Dome A's slanted side walls are short and sit over a falling surface. Ports go where the shell is tall, flat and drip-safe:
- **Bottom-left corner of the base edge, facing down:** the two MC4 solar bulkheads.
- **Bottom-right corner of the base edge, facing down:** the IP67 power button, the M8 env sensor bulkhead and the IP67 USB (AudioMoth).
- **Top, into the kickstand recess:** the Starlink cable and any Pi-side cables, as in the reference.
- **Slanted sides, mounted as high (as close to the thick centre) as possible:** the B-pack docks only. The B shells get a sloped underside that follows the dish's back, so they sit flush on the slope; the electrical contact mates horizontally into A's side wall.
- Consequence for the battery: shorten the base battery bar to **~160 mm**, centred, so both bottom corners are free for the bulkheads plus their internal depth and harness bend radius. The PCB's battery, B-port, PV and button/sensor connectors sit on the board edges nearest these zones.
- No port faces up or out of the large rear face (water pools and runs there).

**Source of truth for shape:** the CAD agent's layout JSON. Before Phase 4, obtain from it (or ask the human to run Appendix A) a file `refs/pcb_envelope/` containing:
- the free volume inside Dome A where electronics can go, after the battery, the Pi 5 + NVMe stack, the MC4 bulkheads, the side ports and the Starlink adapter are placed (as a DXF outline per height layer, plus a STEP),
- Dome A's rounded-trapezoid shell profile and wall thickness,
- the positions of enclosure bosses/standoffs the board can screw to,
- the connector openings in the shell (MC4, B-port sides, Starlink cable, M8 env sensor bulkhead, IP67 USB bulkhead, IP67 button),
- the maximum component height allowed on each side of the board, per region,
- the heat path (which wall or plate conducts heat out).

**DECIDED (Nov 28): side carrier.** The board is a custom-shaped side carrier (an L or trapezoid following the shell, with notches and rounded corners as needed) in the same plane as the Pi 5 + NVMe stack, connected to the Pi by the Pi harness (section 1.3). Do not re-open this decision. Rejected for Rev A: a HAT stacked on the Pi (too tall for a ~38 mm shell) and a CM5 carrier (too much risk for one spin before Jan 4). Record in DECISIONS.md what Rev A does to make a Rev B CM5 board easy (same shell, same connector positions, same harnesses).

**Sizing the L-shape:** use the envelope to make the board as large as the free area allows (target ~5,800 mm² in the default layout) and spend the area on wider power copper, spread-out hot parts, the fallbacks and test points, not on cramming. Must respect the battery-beside-electronics rule (nothing sits on top of the battery). Present the final outline inside the envelope (plan view + side section) at **HUMAN GATE 1**.

**Shape rules:**
- Any outline JLCPCB can route is allowed: non-rectangular, rounded corners (≥ 1 mm radius), notches for bosses or cables. Keep at least one straight edge for assembly handling, or add breakaway rails if JLCPCB requires them for assembly.
- Mounting holes line up with the enclosure bosses from the envelope (M2.5 or M3, plated, ground-tied only if the enclosure design wants it).
- Every connector sits at the edge facing its shell opening, so cables run straight with no loops inside the box.
- Top-side power-stage parts ≤ 5 mm tall unless the envelope allows more in that region. List every part taller than 5 mm with its position.
- The Pi harness connector sits on the board edge nearest the Pi's 40-pin header, so the harness is as short as possible (target ≤ 100 mm).
- Battery-bus connectors (A pack, B ports) sit nearest the battery and side ports; PV and Starlink connectors nearest their shell openings. Power copper runs from connector to block without crossing the board twice.
- Leave space for harness strain relief: no connector may face a wall closer than its mating plug length plus the wire's minimum bend radius.
- Hot parts (charger FETs and inductor, boost, buck) on top side, spread out, with thermal vias into inner planes.
- SHT40 thermally isolated (slots, keep-away from hot parts, minimal copper).
- Board will be conformally coated: keep connector mating areas and test points clear and mark coating keep-outs on a fab layer.
- 4 layers: Signal / solid GND / Power / Signal. 2 oz outer copper (confirm JLCPCB option and cost).
- ENIG finish.

### 1.5 Power behaviour the hardware must support (firmware runs it, hardware must allow it)

| State | Starlink | Pi | Hardware hook needed |
|---|---|---|---|
| > 20% SoC | On by day. At night: 15 min every 2 h + 1 h nightly update window | On | Starlink switch EN from MCU |
| 10 to 20% | Woken only to upload detections | On | Same |
| < 10% or < 12.0 V on load | Off | MCU warns Pi via GPIO, waits 60 s, cuts 5 V | Pi-shutdown-request GPIO, Pi-heartbeat GPIO, 5 V EN |
| < 11.0 V | Off | Off | Load disconnect EN |
| Recovery | Off until Pi up | Boots when charging AND > 25% for 10 min | MCU alive from solar alone (B7 diode-OR) |
| Every power-up | **All loads default OFF** until the MCU decides | | Pull-downs on every EN pin. Verify each switch's default state |

Charger firmware settings the hardware must allow: EN_TERM = 0 (MCU ends charge using INA228), charge to 14.2 to 14.4 V then hold ~13.5 V, charge current = ~2 A × packs connected (8 A hard ceiling set by the ICHG resistor), stop charging below 0 °C or above 45 °C via a pack NTC on the TS pin.

---

