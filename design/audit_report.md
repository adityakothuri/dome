# Pre-plan audit (understanding + consistency + references)

2026-10-28. Purpose: confirm we fully understand the board before writing the real
checkpoint-2 plan.

Inputs:

- `docs/board_definition.md`: what I believe the board is.
- Spec Rev B (`design/prompt.md`).
- `design/design_review.md` Rev 2.
- Two reference-audit passes run this session (sources below).

Source tags:

| Tag | Meaning |
|---|---|
| **[checked]** | Primary document opened this session |
| **[mirror]** | Vendor document read from a distributor or mirror copy (URL given) |
| **[calc]** | My own arithmetic |
| **[not checked]** | From a snippet, or inferred |

**Network note:** analog.com and st.com still time out from this Mac at the TCP level.
ADI and ST documents were read from distributor copies. Stock figures come from the
JLCPCB parts API on 2026-10-28 (same C-numbers as LCSC).

---

## 1. Understanding check

`docs/board_definition.md` states the board in one place:

- purpose;
- what is not on it;
- blocks;
- power tree with currents;
- operating modes;
- the Starlink truth table;
- pin and I2C maps;
- connectors;
- constraints;
- the energy picture.

**Please read it.** If any line is wrong, that's a misunderstanding to fix before
planning.

The three functions you reminded me of are all present:

| Function | Block |
|---|---|
| MPPT | 1 |
| Starlink switch ("relay") | 5 |
| Environment sensor | 6 |

## 2. Consistency audit of the documents

| # | Finding | Severity | Action |
|---|---|---|---|
| K1 | Spec block 1 says the charge current is "changeable in firmware". The LT8491 has **no runtime current-limit control** (see A1) | **High**; contradicts an approved decision | Reopened as decision D14 |
| K2 | `reuse_log.md` retry list still names DS3231M, LTC4359 and BR2032, which are obsolete under Rev B | Low | Fixed in this commit |
| K3 | Spec block 5 still says "at least 60 W (4 A)", while D8 proposes 75 W | Low; already flagged as open | None until D8 is decided |
| K4 | The spec never says what VE.Direct **LOAD / IL** mean on our board. On the Victron they meant its load output | Medium | New decision D19 |
| K5 | The spec says the MCU "reads" the battery NTC, but the NTC divider belongs to the LT8491 (AVDD-referenced). A second reader would load the node | Low | Read the LT8491's battery temperature over I2C instead of wiring the MCU to the node (to confirm the register exists at checkpoint 2) |
| K6 | The Starlink Mini end of the Starlink cable (its DC input connector) is not specified anywhere | Medium | **Needs info from you** (Q3) |
| K7 | The spec and the review otherwise agree. No leftovers of RTC, USB-C, GPIO 4/26 or the handshake were found outside the history and change-log sections (grep, this session) | — | — |

## 3. Reference-design audits (updated)

Full rows are in `reuse_log.md`. Summary:

| Block | Reference | Rev / date | Verdict | Key finding |
|---|---|---|---|---|
| MPPT IC | LT8491 datasheet [mirror: radiolocman, Mouser listing] | **Rev 0 (Jan 2020)**; a search snippet says it is still the latest; no errata | **PASS WITH CHANGES** | See A1–A6 below |
| MPPT demo | DC2703A-A-KIT demo manual [mirror: chipdip copy "Downloaded from Arrow"] | Rev 0 | **PASS WITH CHANGES** (topology and parts reference only) | 17–54 V in, 14.2 V out, 10 A in / 16.6 A out. Würth 10 µH 30 A inductor. Terms: "FOR EVALUATION PURPOSES ONLY", no redistribution. Design ZIP not obtained |
| Starlink buck-boost | LM5176 SNVSAI1D + LM5176EVM-HP SNVU547 [checked] | Aug 2021 / May 2017 | **PASS WITH CHANGES** | EN/UVLO <0.4 V shutdown, >1.22 V run, 60 V abs max, so a supervisor can drive it. EVM is 6–36 V in, 12 V/12 A out. TI flags LM51772 (I2C, SNVSC22D) as newer; see D8 note |
| Battery polarity | LM74500-Q1 SNOSDB7 + EVM SNOU172 [checked] | Dec 2020 | **PASS WITH CHANGES** | "no reverse current blocking" confirmed; 12 V example with DMT6007LFG. **Stock risk: 0–1 at LCSC** (D15) |
| PV reverse | TI SLVAE57B §4.4 Fig. 4-8, SLVA139 Fig. 2 [checked]; FET BSC070N10NS5 (100 V, 7 mΩ) [checked] | 2021 / 2003 | **PASS WITH CHANGES** | Low-side N-FET + 12 V zener. **TVS must not sit across the input ahead of the FET** if unidirectional (A7). PV− must never be bonded elsewhere |
| Supervisor | TPS3701 [checked] (36 V, 7 µA); alternatives: LM5176 EN/UVLO + eFuse UVLO | — | **PASS WITH CHANGES** | D16 |
| Witty Pi out switch | TPS1663 SLVSET9G [checked] (60 V, 0.6–6 A limit, UVLO) | Apr 2026 | **PASS WITH CHANGES** | **1.38 mA Iq when on**, and UVLO hysteresis only about 0.8 V at the bus. D16 |
| Aux cold-start supply | LM5169P SNVSBS7B [checked] (120 V abs max, 10 µA PFM) | Dec 2024 | **PASS** | An LDO from 46 V burns about 1.7 W [calc], so it has to be a buck. Stock 2,034 |
| Pi isolation (I2C) | TCA9803 SCPS267B [checked] | Feb 2020 | **PASS WITH CHANGES** | "Powered-off high impedance I2C bus pins on A-side". The Pi must be on the A side. The B side needs **no external pull-ups**, so it gets a dedicated MCU I2C port |
| Pi isolation (GPIO) | SN74AXC4T774, SN74LVC2T45 [checked] | 2022 / 2024 | **PASS WITH CHANGES** | Ioff / VCC isolation confirmed. NRST needs an open-drain buffer. Add defined pulls on inputs that float when the Pi is off |
| MCU | STM32G031 DS12992 Rev 4 [mirror: RS]; AN2606 Rev 61 [mirror] | Jun 2025 / Jan 2024 | **PASS WITH CHANGES** | ROM bootloader on USART1/2 and I2C1/2 confirmed. On UFQFN28 the bootloader USART1 is remapped to PA11/PA12. AN5096 and the Nucleo license are still **not assessed** (st.com unreachable) |
| BME688 | BST-BME688-DS000-03 rev 1.3 [checked] | Feb 2024 | **PASS WITH CHANGES** | 0x76 (SDO = GND) / 0x77; SDO must not float. −40–85 °C. Needs a real vent path; mask from coating |
| INA226 | SBOS547C [checked, Rev 1 audit] | — | **PASS** | Stock 45,704 |

## 4. New engineering issues found by this audit

They are ranked by field impact. Each has my pick; none is applied.

### A1. The LT8491 cannot set battery charge current from firmware (High, contradicts K1)

**Facts [mirror, LT8491 Rev 0]:**

- The output limit is set only by `RSENSE2 = 0.0497/IOUT(MAX)` (plus RIMON_OUT/RIOW).
- No register or pin changes it at runtime. `CFG_RSENSE2` only scales telemetry.
- The datasheet says the "load should be directly connected to the battery terminals".
  So the limit caps **battery + load**, not battery alone.

**Consequences:**

| If RSENSE2 is set for… | Effect |
|---|---|
| 4 A | Total solar output is about 56 W. With Starlink on (about 30 W), the battery gets only about 1–2 A, and full sun is wasted |
| 10 A | With one pack and loads off, the pack can see up to about 10 A ≈ 1.3 C [calc] |

**Options:**

- **(a)** Size RSENSE2 for the pack's true maximum charge current plus the minimum
  expected load. Needs the pack datasheet.
- **(b)** Size RSENSE2 for 10 A total, and accept that the BMS's own charge
  over-current trip is the backstop. Bad if that trip latches.
- **(c)** MCU-controlled trim: a PWM/DAC current injected into the LT8491 IMON_OUT node
  lowers the effective limit at runtime, from the INA226 battery current. This is **not**
  a datasheet-described circuit, so it's original design and needs bench work.
- **(d)** The MCU stops and starts charging when battery current exceeds the limit. That
  is crude bang-bang control, and the LT8491 restarts MPPT every time.

**My pick: (a) once the pack datasheet arrives.** Until then, design RSENSE2 for 10 A,
since the hardware must handle it anyway. Leave a DNP footprint for option (c), so it
can be added without a respin.

**Decision D14.** This changes your approved "changeable in firmware" wording.

### A2. The LT8491 doesn't charge standalone out of the box (High, but easy)

**Facts [mirror]:**

- Factory `BOOT_INIT_CHRG_EN = 0x00`: "Don't start charging automatically".
- All resistor-value registers ship as 0x0000, "Must be configured by user".
- Stage 3 (float) ships disabled.
- After an EEPROM write, the settings load automatically at power-up.

**Fix:** a one-time EEPROM programming step at bring-up, done by our MCU firmware and
verified by a readback test. Values:

- resistor registers;
- `INIT_CHRG_EN = 1`;
- Stage 3 on, VS3 = 93.75 %;
- `TBAT_MAX = 45 °C`;
- `UV_S0 = 0x00`. The datasheet suggests this for packs with protection circuits; it
  lets the charger push into a BMS-opened pack, which is our C3 BMS-wake path.

This goes in the test plan. No decision needed.

### A3. An unpowered LT8491 drags our I2C bus down at night (High)

**Facts [mirror]:**

- "When the LT8491 is unpowered, the VDD pin voltage will drop and may pull down on the
  SDA and SCL pins."
- VDD comes from VIN (PV) or EXTVCC.

**Problem.** At night, with PV dark, the private bus would hang. The INA226 reads and
the night LVD depend on that bus.

**Options:**

- **(a)** Put the LT8491 on its own I2C segment behind an isolating buffer, or a second
  MCU I2C port with its own pull-ups, enabled only when PV is present.
- **(b)** Power EXTVCC from the aux supply. That costs night current and needs the
  EXTVCC minimum checked.

**My pick: (a), a separate segment.** The STM32G031 has only two I2C ports, and the Pi
side uses one. So the LT8491 and INA226s share I2C2, with the LT8491 behind a
powered-off-high-Z buffer (TCA9803-class). **Decision D17.**

### A4. LT8491 battery-side drain at night (Medium)

**Facts [mirror]:**

- 305 kΩ inside EXTVCC.
- The VBAT feedback divider.
- About 25 µA of sense-pin bias.
- The datasheet offers a SWENO-driven disconnect (Figs 30/31).

**Fix:** fit the SWENO disconnect, as the datasheet shows. Night battery drain from the
LT8491 then approaches zero. Part of the checkpoint 2 schematic; no decision needed.

### A5. Running with no battery (Medium)

**Facts [mirror]:** "the LT8491 is not designed to provide power directly to a load
without the presence of a battery." The low-VBAT halt is at < 31 % of VS2.

**Problem.** In a cold start after a BMS trip, the bus is just the LT8491 output. Once
it rises above the supervisor's 12.8 V turn-on, the Witty Pi output switches on and
loads it.

**Fix:**

- The supervisor's turn-on threshold plus a delay (RC on the enable) gives the BMS time
  to close first.
- The MCU additionally holds the Witty Pi output off until a battery is confirmed: the
  INA226 sees charge current accepted.
- Fail-safe: if the MCU is dead, the supervisor alone decides, which is today's
  behaviour.

**Decision D18.**

### A6. Sourcing risk for the two key ICs (High, schedule)

**Facts [JLC API]:**

| Part | Stock |
|---|---|
| **LT8491 (C3682882)** | **4** |
| **LM74500 (C5219210)** | **0–1** |
| STM32G031K8T6 | 89 |
| STM32G031G8U6 | 8,476 |

**Fix:**

- Order the LT8491 and LM74500 now, through JLC global sourcing or as consigned parts,
  before layout is frozen.
- For battery polarity, keep the SLVA139 P-FET as a drop-in plan B.
- Use the STM32G031**G8U6**, and note the bootloader USART1 remaps to PA11/PA12 on that
  package.

**Decision D15** (and D20 for the MCU package).

### A7. PV TVS placement with the low-side reverse FET (Medium)

**Fix:**

- Use a **bidirectional SMCJ48CA** at the input, or keep a unidirectional TVS but place
  it after the FET.
- Install note: PV− must never be bonded to ground, chassis or the battery.
- The external surge arrester must be a type for floating (ungrounded) PV, protecting
  both poles to earth [not checked].

Part of the checkpoint 2 schematic; flagged for your awareness.

### A8. Supervisor and switch choice vs. night current (Medium)

**Option 1 (fewest parts):** no separate supervisor IC. LM5176 EN/UVLO for Starlink and
a TPS1663 eFuse UVLO for the Witty Pi.

- Costs about 1.4 mA of eFuse Iq while the Witty Pi is fed. That alone is most of our
  1–2 mA budget.
- Hysteresis is about 0.8 V, which needs a PGOOD feedback tweak.

**Option 2 (my pick):**

- **One TPS3701** at 7 µA, with resistor hysteresis, as the single supervisor.
- It drives LM5176 EN plus an N-FET → P-FET high-side switch for the Witty Pi.
- Overcurrent protection by a 5 A fuse.
- Two more small parts than Option 1, about 1.4 mA less, and one exact threshold for
  both loads.

**Decision D16.**

### A9. Ground return through the ribbon (Low–Medium)

**Problem.** The Pi's return current (up to about 3 A) splits between the Witty Pi VIN−
wire and the ribbon's GND pins, roughly by resistance. That's perhaps 30–50 % through
the ribbon [calc, rough]: about 0.2 A per GND conductor. That is within rating, but it
puts noise on the signal reference.

**Fix:**

- Short, heavy Witty Pi VIN− wire (≥ 18 AWG).
- Connect all 8 ribbon GNDs.
- Keep the signal buffers' references local.

No decision needed.

### A10. BME688 needs real airflow (Low)

**Facts [checked]:** the datasheet requires the vent-hole air path to be dimensioned
for exchange. Gas readings in a sealed box are meaningless.

**Fix:** the breakout sits at the enclosure vent (already in the spec). Mask it from
coating, and follow Bosch's handling guide (HSMI) [not read].

## 5. Requirements traceability (spec Rev B → design → verification)

| Requirement | Met by | Verified by (test plan item) | Status |
|---|---|---|---|
| PV 18–46 V MPPT, absorb 14.4 / float 13.5 V | LT8491 + EEPROM config (A2) | PV-only start; charge profile at the bench | Design OK; EEPROM step added |
| Charge 4 A default, firmware-changeable | LT8491 RSENSE2 | Charge-current test | **Conflict, A1 / D14** |
| Charge stop above 45 °C | NTC → LT8491 TBAT_MAX = 45 + MCU check | Heat the NTC on the bench | OK |
| Block PV backfeed at night | 4-switch stopped + DCM (MODE high) + low-side FET | Night reverse-current measurement | Datasheet silent; **measure on the bench** |
| Survive PV without battery | LT8491 + bus TVS + A5 gating | PV-only test | OK with A5 |
| Reverse polarity on battery, B-bus, PV | LM74500 ×2 (or P-FET), low-side FET | Reverse test on each input | OK; stock risk A6 |
| TVS on PV and bus | SMCJ48CA, SMBJ16A | Surge spot-check (optional) | OK |
| INA226 battery ≥ 20 A, INA226 Starlink | 2 mΩ / 10 mΩ shunts | Calibration test | OK |
| Starlink LVD + reconnect | MCU firmware | LVD/recovery test | Thresholds open, D3 |
| Critical cutoff independent of the MCU | TPS3701 (or UVLO) | Ramp the bus down with the MCU held in reset | Open, D16 |
| Witty Pi supply, fused | Switch + 5 A fuse | Witty Pi LVD/recovery test | Open, D4/D16/D18 |
| Cold start from PV, bus at 0 V | LM5169 aux + LT8491 EEPROM + UV_S0 = 0 | **Top bring-up test** | OK on paper |
| Starlink 15 V regulated, enable, soft-start, fail-safe ON | LM5176 + truth table | Fail-safe test (Pi off, ribbon pulled, MCU in reset) | Sizing open, D8 |
| Environment sensor at the vent | SparkFun-based breakout | I2C detect from SPARROW | Open, D13 |
| VE.Direct text, checksum | MCU firmware | Feed SPARROW the frames, plus a checksum check | LOAD/IL meaning open, D19 |
| Pi I/O never back-powers the Pi | TCA9803 + AXC/LVC buffers | Measure Pi pin current with the Pi off | OK |
| Remote MCU update | AN2606 bootloader via the Pi | Flash from the Pi | Open, D1 |
| Quiescent < 1–2 mA (board, Pi off) | Budget: LM5169 0.01 + STM32 Stop ~0.004 + INA226 ×2 0.001 + TCA9803 0.05 + TPS3701 0.007 ≈ **0.07 mA** + LED/pulls | Night current measurement | OK with Option 2 (A8) |
| 54 × 85, ≤ 14 mm, top-side, flat | Placement pass | STEP/STL and mechanical gates | Feasibility at checkpoint 2 |
| Heat edge | Placement | Thermal estimate + render | y = 85 (bottom wall), `docs/plan.md` Q1 |
| Conformal coat + mask layer | User layer | Mask PDF export | OK |
| Every connector modelled in STEP | Manufacturer models | STEP gate | Parts pending, D2 |

## 6. What is still needed before a true plan

> **Answered 2026-10-29** (delegated by the owner): see `docs/plan.md` §1–2. The text below is kept as the record of what was asked.

**From you (data):**

- **Q1. Heat edge:** x = 0 or x = 54.
- **Q2. A-pack datasheet,** at least the BMS max charge current and whether a charge
  over-current trip latches. This decides A1.
- **Q3. Starlink Mini DC input:** what connector or cable goes into the Mini, so we pick
  our output connector to match.
- **Q4.** Is ordering the LT8491 and LM74500 now (consigned to JLC) OK?

**From you (decisions):** D1–D13 (in `design_review.md`) plus new D14–D20 (below, and
added to that table).

| # | Decision | My pick | One-line reason |
|---|---|---|---|
| D14 | Charge-current control (A1) | RSENSE2 for 10 A now; set the final value from the pack datasheet; DNP footprint for an MCU trim of IMON_OUT | The LT8491 has no firmware current limit, and the pack rating decides |
| D15 | Key-part sourcing (A6) | Order LT8491 + LM74500 now; SLVA139 P-FET as plan B | 4 and 0–1 in stock |
| D16 | Supervisor / switch (A8) | TPS3701 + P-FET switch + 5 A fuse, not the TPS1663 eFuse | 1.4 mA less night current, and one threshold for both loads |
| D17 | LT8491 I2C (A3) | LT8491 behind a powered-off-high-Z buffer on the private bus | Otherwise the bus hangs every night |
| D18 | No-battery gating (A5) | Supervisor turn-on delay, plus the MCU holds the Witty Pi output until a battery is confirmed; supervisor-only if the MCU is dead | The LT8491 can't feed loads without a battery |
| D19 | VE.Direct LOAD/IL (K4) | LOAD = Starlink rail state; IL = Starlink + Witty Pi current (LT8491 IOUT − battery current) | SPARROW computes load power as V × IL; this gives it the real load |
| D20 | MCU package (A6) | STM32G031G8U6 (UFQFN28) | 8,476 in stock vs 89 for K8T6; enough pins (count at checkpoint 2) |
