# Dome A board: board definition (what we are building)

Rev 1, 2026-10-28. Derived from spec Rev B (`design/prompt.md`), the design review
(Rev 2) and the decisions recorded there. This is the "do I understand the board" check.
If anything here is wrong, the spec or my reading of it is wrong; tell me before
checkpoint 2.

Status tags:

| Tag | Meaning |
|---|---|
| **[spec]** | Stated in the spec |
| **[approved]** | You approved it |
| **[decided Dn]** | Decided 2026-10-29 (delegated by the owner; see `design_review.md` D1–D24 and `docs/plan.md`) |
| **[TBD]** | Unknown; needs data |
| **[calc]** | My own arithmetic |

## 1. Purpose in one paragraph

A 54 × 85 mm power board inside enclosure "A" of the Dome, a solar Raspberry Pi 5
wildlife station in Salonga NP, DRC, unattended for months. It replaces **three** bought
parts:

| Bought part replaced | Function on our board |
|---|---|
| Victron SmartSolar MPPT | **Solar charger** (block 1) |
| MikroE Relay 3 Click | **Starlink power switch** (block 5): a regulated 15 V output with an enable, not a mechanical relay |
| MikroE Environment 3 Click | **Environmental sensor** (block 6): BME688 (+ SHTC3) on a small breakout at the vent |

It also owns the **battery bus**: protection, fuses, two current monitors, and a
hardware low-battery backstop. It **feeds the Witty Pi 5 HAT+**, which stays on the Pi
and runs Pi power, the RTC, schedules, shutdown and the watchdog. It **talks to the Pi**
over one 40-pin ribbon: Victron-compatible VE.Direct data, the Starlink control line,
I2C and status lines.

## 2. What is NOT on this board

| Item | Where it lives instead |
|---|---|
| Pi 5 V regulation, USB-C/PD, RTC + coin cell, Pi scheduling, Pi shutdown, Pi watchdog, Pi low-voltage cutoff and recovery, button | Witty Pi 5 HAT+ |
| AudioMoth, XBee, Ethernet, WiFi, cameras, Iridium | Pi / out of scope |
| B-pack electronics (none exist) | — |

## 3. Block list

| # | Block | Core parts (status) | Function |
|---|---|---|---|
| 1 | MPPT charger | LT8491 [spec]; 100 V FETs; inductor ≤ 12 mm tall | PV 18–46 V → 4S LiFePO4. Absorb 14.4 V, float 13.5 V. Charge current: 8.3 A total-output ceiling set by RSENSE2 = 6 mΩ (battery + load), power stage sized for 10 A [decided D14]. NTC charge window 0–45 °C [approved]. Settings in LT8491 EEPROM so it charges with no MCU [approved] |
| 1a | PV input protection | MC4 wall bulkhead + pigtail → locking PV-only board connector [approved]; 10 A fuse; SMCJ48A TVS; 100 V low-side N-FET reverse stage [approved]; external surge arrester at the wall [approved] | Survive lightning surges, reversed PV, PV with no battery |
| 2 | Battery bus | A-pack input + B-bus input, each: 15 A fuse + LM74500-class two-way polarity FET [approved]; SMBJ16A bus TVS [decided D11] | One 10–14.6 V bus. A reversed pack is isolated, not shorted |
| 2a | Monitoring | INA226 #1 (battery, 2 mΩ, ≥ 20 A path), INA226 #2 (Starlink, 10 mΩ) [spec] | V, I, P for VE.Direct and field power studies |
| 2b | Critical-voltage supervisor | One comparator/supervisor IC, about 11.5 V off / 13.3 V on [approved; values open D3] | Cuts the Starlink rail and the Witty Pi output, MCU or not. Protects the BMS |
| 3 | Witty Pi supply output | TPS3701 supervisor + P-FET high-side switch, 5 A slow-blow fuse [decided D16], locking 2-pin → Witty Pi KF350 (6–30 V) | Feeds the Pi via the Witty Pi. **Not** behind the firmware LVD; only the supervisor (+ MCU last resort) [decided D4] |
| 4 | MCU + aux supply | STM32G0 [approved]; cold-start supply diode-ORed from PV and bus, ≥ 100 V input [approved] | LT8491 config and telemetry, INA226 reads, VE.Direct out, Starlink control/LVD/fail-safe, battery temperature check, status to the Pi. Remote firmware update [decided D1] |
| 5 | Starlink output | LM5176 4-switch buck-boost, 15 V, 5 A / 75 W, current limit about 5.5 A, soft-start, 6.3 A slow-blow fuse [decided D8]; INA226 #2 | Replaces the Relay 3 Click with a regulated, enable-controlled output |
| 6 | Environment sensor | Separate breakout: BME688 (0x76/0x77) + SHTC3 (0x70), Qwiic JST-SH 4-pin; based on SparkFun designs [decided D13]; optional footprints on the main board [spec] | Air sensing at the vent; SPARROW auto-detects both |

## 4. Power tree with currents

All figures are [calc] from typical efficiencies. Real figures come at checkpoint 2.

```
PV (MC4, 2×100 W, Voc ≤46 V, Isc ≈6 A)
 └─ wall arrester ─ pigtail ─ [PV conn] ─ fuse 10 A ─ SMCJ48A ─ low-side NFET (rev.)
     └─ LT8491 buck-boost MPPT ── out ≤ 8 A (RSENSE2) battery + load ──┐
     └─ diode-OR ─┐                                                       │
                  ├─ aux regulator (≥100 V in) → 3.3 V, MCU + LT8491 bias │
BATTERY BUS ──────┘                                                       │
 A pack ─ [batt conn] ─ fuse 15 A ─ polarity FET ─┐                       │
 B bus  ─ [B conn]    ─ fuse 15 A ─ polarity FET ─┴─ shunt INA226#1 ─ BUS ┴─ SMBJ16A
   BUS ├─ supervisor (11.5 V off / 13.3 V on) ─ gates ─┬─ Starlink EN
       │                                               └─ Witty Pi switch EN
       ├─ LM5176 → 15 V, ≤5 A ─ shunt INA226#2 ─ fuse 6.3 A ─ [Starlink conn] → Starlink Mini
       │     input: typ 2.5 A (30 W @12.8 V), max ≈8 A (75 W @10 V)
       └─ P-FET switch ─ fuse 5 A ─ [Witty Pi conn] → Witty Pi VIN (KF350) → Pi 5 via header
             input: typ 0.6–0.9 A (Pi 6–10 W), max ≈2.9 A (26 W @10 V)
```

- **Battery path worst-case discharge:** about 8 A (Starlink) + 2.9 A (Pi) + board
  ≈ **11 A**. Worst-case charge is 8 A (RSENSE2 ceiling). The B-bus input can carry up to 3 packs'
  current, so it gets its own 15 A fuse.
- **Board loss at midday (MPPT about 4 A to the battery + Starlink 30 W):** about 2 + 2 = 4 W typical, and
  about 8 W at worst case (H3).

## 5. Operating modes

| Mode | Condition | What happens |
|---|---|---|
| Day, charging | PV up, bus 12.5–14.6 V | LT8491 does MPPT. Starlink follows SPARROW (GPIO 8). The Pi runs per the Witty Pi schedule |
| Night | PV dark | LT8491 in shutdown (Iq ≈ 0). MCU in Stop with periodic INA226 reads. Starlink per schedule |
| Starlink LVD | Bus < about 12.2 V (MCU firmware, current-compensated) | Starlink rail off. Reconnect after the bus is ≥ about 13.0 V held for a dwell time at near-zero discharge, plus a minimum off time [decided D3] |
| Pi low voltage | Bus < about 12.0 V at the Witty Pi VIN | The Witty Pi shuts the Pi down cleanly and hibernates (about 3 mA). It restarts the Pi when VIN > about 13.2 V [decided D3] |
| Critical | Bus < about 11.5 V | Hardware supervisor cuts Starlink and the Witty Pi output. Only our MCU and aux supply draw (target < 1–2 mA) |
| BMS tripped / bus dead | Bus ≈ 0 V | Board is dead until PV returns. Then the aux supply runs from PV, the LT8491 charges from its EEPROM defaults, and the bus recovers. The Witty Pi then powers up and `DEFAULT_ON_DELAY = 0` boots the Pi [approved C3; LT8491 BMS-wake behaviour TBD] |
| PV only, no battery | Battery unplugged | The MCU keeps Starlink off (it detects no battery). The Witty Pi may run the Pi from MPPT output at midday |
| Pi off, crashed, or ribbon unplugged | No heartbeat, or no Pi 3.3 V | Starlink stays ON (fail-safe), unless the LVD or supervisor says otherwise |

### Starlink enable truth table

| Supervisor (bus > 11.5 V) | MCU state | Heartbeat present AND Pi 3.3 V up | GPIO 8 | Firmware LVD | **Starlink** |
|---|---|---|---|---|---|
| No | any | any | any | any | **OFF** |
| Yes | unpowered or in reset | any | any | — | **ON** (hardware default) |
| Yes | running | no | any | not tripped | **ON** |
| Yes | running | yes | LOW | not tripped | **ON** |
| Yes | running | yes | HIGH | any | **OFF** |
| Yes | running | any | any | tripped | **OFF** |

### Witty Pi output

ON = supervisor OK **AND NOT** an MCU last-resort power-cycle pulse [decided D4]. The pulse
fires only after hours with no heartbeat.

## 6. Interfaces

### 40-pin ribbon (plugs onto the Witty Pi's stacking header)

| Pin | Pi signal | Use |
|---|---|---|
| 3/5 | GPIO 2/3 I2C1 | Witty Pi 0x51, BME688, SHTC3, our MCU as target (0x2A), via a buffer that isolates when the Pi is off [decided D7] |
| 8/10 | GPIO 14/15 | VE.Direct text at 19200 8N1, 1 Hz. The MCU ignores HEX writes [decided D9] |
| 24 | GPIO 8 | Starlink request, active low (SPARROW) |
| 11 | GPIO 17 | Heartbeat, Pi → board |
| 13 | GPIO 27 | Alert, board → Pi |
| 7 / 37 | GPIO 4 / 26 | Free; proposed MCU NRST / BOOT0 for remote update [decided D1] |
| 27/28 | ID_SD/ID_SC | **Not connected** (Witty Pi's HAT+ EEPROM) |
| 2/4 | 5 V | **Not connected** (Witty Pi's 5 V) |
| 1/17 | 3.3 V | Buffer supply and Pi-alive sense only |
| GND | GND | Signal reference |

### I2C buses

| Bus | Master | Devices |
|---|---|---|
| Pi bus | Pi | Witty Pi 0x51, BME688 0x76/0x77, SHTC3 0x70, MCU target 0x2A |
| Private bus | MCU (only) | LT8491 (0x10/0x19/0x20/0x29) and INA226 0x40/0x41 |

### Connectors

All locking and keyed; three distinct families [decided D2].

| Connector | Rating / type | Notes |
|---|---|---|
| PV pigtail | 10 A | PV-only family; MC4 at the wall |
| Battery | 15 A | Same family as B-bus |
| B-bus | 15 A | Same family as battery |
| Starlink out | 5 A | Shares a family with the Witty Pi output, keyed differently |
| Witty Pi out | 3–5 A | Shares a family with the Starlink output, keyed differently |
| Battery NTC | 2-pin | |
| Qwiic sensor | JST-SH 4-pin | |
| 40-pin IDC | Right-angle | Pi ribbon |
| SWD | | MCU programming |

## 7. Constraints (hard)

- 54 × 85 mm; M3 holes at (4,4) (50,4) (4,81) (50,81).
- ≤ 14 mm above the board, **including mated plugs**.
- All parts on the top side, with a flat underside.
- Outline 54 × 85 with a 3 mm chamfer at (0,0) [D22]. Heat edge = **y = 85**, flush on the bottom wall (measured in the v41 CAD), carrying all converter hot parts and a gap pad. Edge allocation: `docs/plan.md` §3.
- 0–60 °C ambient, rainforest humidity, whole board conformal coated with a mask layer.
- 15 A continuous copper on the battery path; 4 layers / 2 oz outer [decided D6].
- JLCPCB/LCSC assembly; all build gates (ERC, DRC + parity, exports, STEP envelope,
  mechanical) must pass.

## 8. Energy picture (context, not a board requirement)

All [calc]; the assumptions are marked.

**Battery:** 1–4 packs × 99 Wh = 99–396 Wh.

**Loads:**

| Load | Energy |
|---|---|
| Starlink, 30 W average when on | about 32 Wh per hour, including converter loss |
| Pi 5, 6–10 W | about 150–240 Wh/day if always on |

**PV:** 200 W nominal. At an assumed 4.5 peak-sun-hours [not checked for Salonga] and
75 % derate, that's about 675 Wh/day in open sky. Canopy shade on a tree could cut it
to a fraction of that [TBD].

**Conclusion:** Starlink cannot run 24/7. The duty schedule (SPARROW + Witty Pi)
decides survival. The LVD and recovery paths will run often, which is why they are
hardware-backed.
