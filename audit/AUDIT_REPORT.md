# Dome A board: pre-fabrication audit

Date: 2026-11-03. Auditor: Claude (Opus 5.5), for Adi.
Design audited: commit 9b9f5d8 (start) through 6a49f97 (after the fixes below).
Target: TEDx demo in the Dome P1 enclosure, about 23 Nov 2026.
Scope (set by Adi on 3 Nov): routing is outsourced. This audit covers four things:
- whether the logic is sound;
- whether every part needed is present;
- whether the board will work;
- whether it agrees with the P1 enclosure CAD.

Copper, Gerbers, drill files and the CPL file will come from the routing house. Section 7 lists what to check when they arrive.

Tags used below:
- **PASS:** shown with evidence: a datasheet page, a netlist net, or a calculation.
- **FAIL:** wrong as it stands.
- **UNVERIFIED:** I could not prove it.

---

## 1. Verdict

**ORDER AFTER FIXES.** The schematic is sound, and nothing is miswired. Every IC pin on all five sheets and on the sensor breakout was checked against the netlist and the datasheet pin tables. Three blockers stand between this design and a working demo:

1. **The solar charger chip (LT8491, U301) is almost out of stock.** JLCPCB/LCSC have 1 left, and the board needs 1 per board. Buy it elsewhere and send it to JLCPCB yourself, or this board cannot be assembled. (BLOCKER B1)
2. **A factory-new LT8491 does not charge.** It must be programmed once over I2C on the bench before the demo. There is no firmware yet to do it, so it needs a USB-to-I2C adapter and the register table. (BLOCKER B2)
3. ~~Four decisions before routing~~ **Done 3 Nov:** charge current 6.2 A (C6), turn-on 13.06 V (C7), Witty Pi TVS in the harness (C9), wake path skipped for TEDx (Q4 b).

**The 3-week timeline is the biggest risk, more than the circuit.** Outsourced routing, then 4-layer 2 oz fab and assembly, then shipping, then bring-up takes about 16 to 24 days if nothing slips. The demo is 20 days away. Build the bypass harness in BRINGUP.md section 9 now, in parallel, so the demo does not depend on this board arriving on time.

## 2. What I checked and how

| Gate | Result | Evidence |
|---|---|---|
| ERC (`kicad-cli sch erc --severity-all`) | **0 errors, 0 warnings, 0 waivers** | `out/erc.json`, re-run after each fix |
| Symbol pins vs footprint pads | **348 parts, 0 mismatches** | `scripts/check_pins.py` |
| Netlist vs design source | **170 nets, 0 missing, 0 extra** | `scripts/check_netlist.py` |
| Sensor breakout ERC / pins / netlist | **0 / 0 / 0** | `make breakout` |
| Schematic regenerates byte-identical from source | **PASS** | clean copy of HEAD, all 6 sheets identical |
| PCB DRC with schematic parity (placement only) | **0 errors, 0 parity issues** on the rebuilt board (branch `audit/pcb-field-sync`, FIT_CHECK.md §3). The board file on main still shows 6 parity issues, field values only, until that branch is merged. Warnings: 420 silkscreen, 9 DRU canary, 2 padstack. 499 unconnected (expected, not routed) | `kicad-cli pcb drc --schematic-parity --severity-all` |
| Placement gate | **348 placed, 0 staged, 0 errors** | `scripts/check_place.py` |
| 3D height gate | **295 models, 0 violations, 0 without a model.** Tallest J101 13.0 mm (limit 15.5 mm in the rear strip) | `scripts/check_3d.py` |
| Pin-by-pin datasheet review | All 5 sheets plus the breakout; 2 independent reviewers | `audit/evidence/` notes |
| External specs and stock | Pack, panel, Starlink Mini, Pi 5, Witty Pi 5, sensors; live JLCPCB/LCSC stock for all 158 LCSC numbers | `audit/evidence/evidence_external.md` |

Waived DRC warnings, with reasons:
- **Silkscreen overlap / over copper / edge (420):** cosmetic. They come from reference designators on a dense board. The routing house should move or hide them during routing.
- **"DRU canary" assertion (9):** deliberate. This rule exists only to prove the custom rule file loaded (`kicad/dome_a.kicad_dru` line 11).
- **Padstack (2), J502:** the two plastic-peg holes are drawn as plated pads with no copper. Harmless, but ask the routing house to make them NPTH (MINOR m9).

## 3. Requirements trace

Sources: your brief (the pasted audit prompt) and the spec `design/prompt.md` Rev B.1. Where they disagree, the row says so.

| Requirement | Where satisfied (sheet, ref, net) | Evidence | Status |
|---|---|---|---|
| MPPT solar charging for LiFePO4 | mppt: U301 LT8491, L301, Q302-Q305, R303/R313/R322; net PV_POS to VBUS | Absorb 14.40 V (14.23-14.58 V) from R332-R336, LT8491 DS p.46 formula. Float 13.51 V. Input limit 8.42 A, output ceiling 8.28 A | **PASS with B2** (EEPROM must be programmed) |
| Correct LiFePO4 profile: 14.4 V absorb, 13.5-13.6 V float, no temperature compensation | U301 EEPROM table, `docs/calcs/mppt.md` §9 | Float was never reached (CFG_TERMINATE = 0x00). **Fixed to 0x30** (change log C4) | **PASS after fix** |
| Charge current safe for the pack | R322 (RSENSE2) now 8 mΩ: 6.21 A typ (5.7-6.6 A) total output | Pack page: max charge 6.6 A (1C). Was 6 mΩ / 8.28 A = 1.25C | **PASS after fix** (C6) |
| PV input covers panel Voc with margin | J301, F301, D301 SMCJ48CA, Q301; all PV parts rated 100 V | Board parts PASS at 100 V. SPARROW panel Voc 24.5 V, so 2 in series give 49 V at 25 °C and 55.5 V at -10 °C. That exceeds the 46 V design limit and the TVS standoff | **FAIL in the field, PASS for TEDx** (M2, Q5) |
| Power distribution to the Pi side | witty_out: Q201 P-FET, F201 5 A, J401 pin 3 (+) / 6 (GND) to Witty Pi VIN | Witty Pi VIN 6-30 V (manual rev 1.03 p.9); bus 10-14.6 V | **PASS** |
| Power to the Starlink Mini | starlink: U401 LM5176 15.04 V (14.54-15.56 V), R420, F401 6.3 A T, D405, J401 pins 1,4 / 2,5 | Mini input 12-48 V, 60 W (Starlink spec sheet p.2). Limit 5.4-7.1 A | **PASS** |
| A switch the Pi controls to turn Starlink on and off | Pi GPIO 8 to J501.8 to U504 to MCU, then SL_OFF to the LM5176 EN | The hardware path exists, but the MCU decides, and **there is no MCU firmware yet** | **UNVERIFIED** (no firmware; MAJOR M4) |
| Starlink default state at power-up | R412 100k pull-down on SL_OFF; Starlink ON whenever SUP_OK is high | Truth table, section 5.4. Spec says fail-safe ON; your brief asks whether it should start OFF | **PASS to spec, needs your call** (Q6) |
| Environmental sensor | Separate breakout `kicad_dome_sensor` (BME688 0x77, SHTC3 0x70) on J504 Qwiic, Pi I2C1 | Addresses: Bosch/Sensirion datasheets. Powered from the Pi's 3.3 V, so no back-power path | **PASS** (the breakout must also be ordered) |
| Battery chaining: A + 2 side packs in parallel | J101: A on pins 4/8 and 3/7, B-bus on 1/5 and 2/6; F101/F102 20 A; U101/U102 LM74500 + Q101/Q102 | Docking inrush, section 5.2 | **PASS with a field rule** (M3) |
| Reverse polarity on battery and B-bus | U101/U102 LM74500 + BSC014N06NS (conducts both ways once polarity is right) | LM74500 DS; reviewer netlist check | **PASS** |
| Reverse polarity on PV | Q301 BSC070N10NS5 low-side, gate clamp D302 | Reviewer netlist check | **PASS** |
| PV backfeed at night blocked | LT8491 4-switch stage off; Q301 | Reviewer section 4 | **PASS** |
| TVS on external connectors | D301 (PV), D101 (bus), D405 (Starlink out), D307 (NTC), U510 (Qwiic) | **No TVS on the Witty Pi output** (J401.3) | **PARTIAL** (MINOR m1, Q3) |
| Overcurrent protection on each output | F401 (Starlink), F201 (Witty), LM5176 average limit 5.4-7.1 A | A partial short at 5.5-7 A is never cleared by F401 (it regulates instead). Needs a firmware cutoff | **PASS with firmware note** |
| Hardware critical-voltage supervisor | U105 TPS3701, R104-R107, U106; SUP_OK gates both loads | Off 11.26 V (10.89-11.64), on 13.06 V (12.60-13.62) with R105 = 32.4k | **PASS after fix** (C7) |
| Battery-only startup (spec bring-up test) | Same | A full pack resting at about 13.3 V is above the new 13.06 V typ turn-on (worst-case corner 13.62 V still above it) | **PASS typical after fix** (C7) |
| PV-only cold start, bus at 0 V | D501 diode-OR, U502 LM5169P, U301 wakes at 7.55 V | Reviewer section 2.3. Needs the EEPROM UV_S0 = 0 (factory value blocks it) | **PASS after B2** |
| Battery NTC charge stop above 45 °C | J302, R344 18.2k, U301 TEMPSENSE; EEPROM TBAT_MAX 45 °C | 0 °C reads 0.608 AVDD, 45 °C reads 0.212 AVDD. **An open NTC means no charging** | **PASS; the NTC must be fitted** (M6) |
| GPIO at 3.3 V, no back-powering the Pi | U503 TCA9803, U504 SN74AXC4T774 (Ioff), U505, U506 open drain; Pi side powered from Pi pin 1 | Reviewer section 5; TI datasheets | **PASS** |
| I2C pull-ups present once per bus | Private bus: R508/R509 4.7k (mcu sheet). Pi bus: the Pi's own 1.8k | Pi 5 docs: 1.8k fixed on GPIO2/3. Witty Pi pull-ups not documented | **PASS** (Witty Pi UNVERIFIED) |
| No I2C address conflict | Private: 0x10, 0x40, 0x41. Pi: 0x51, 0x2A (0x56 in bootloader), 0x70, 0x77 | Witty Pi manual: its RTC and TMP112 are on its internal bus, not the Pi bus | **PASS** |
| Quiescent current | Whole board | 0.34 mA typical (0.54 mA worst) with firmware; about 1.1 mA with no firmware | **PASS** (target under 1-2 mA) |
| Test points on every rail | TP101-TP107, TP301-TP315, TP401/402, TP5xx (bottom-side pads) | Missing: WPOUT_SW, SL_VLOAD, MCU_PI_SDA/SCL, PWRIN_A_IN/B_IN | **PARTIAL** (MINOR m2) |
| Board fits the P1 enclosure | 94 x 66 + 20 x 5 tab; holes (5,5), (89,5), (5,61), (89,61); 14 mm / 15.5 mm height | CAD session confirmed 3 Nov: geometry unchanged in P1, 0 mm³ clash | **PASS** (INTERFACE_SHEET.md) |
| Reused open-source designs logged with license | `design/reuse_log.md` | Section 6 | **PASS** |

## 4. Issues, ranked

### BLOCKER

| # | Ref | Issue | Fix | Status |
|---|---|---|---|---|
| B1 | U301 | **LT8491EUKJ#PBF: 1 in stock at JLCPCB/LCSC** (C3682882, checked 3 Nov). The other two LT8491 listings have 0. No pin-compatible substitute exists. | Buy 5 to 6 from Analog Devices, Digi-Key or Mouser today and consign them to JLCPCB ("parts from global sourcing" or "consigned parts"). Their stock is UNVERIFIED. **This is the longest-lead item; do it first.** | Open, needs purchase |
| B2 | U301 | **A factory-new LT8491 does not charge.** BOOT_INIT_CHRG_EN = 0 (DS p.29) reloads at every power-up. Other factory defaults are also wrong: UV_S0 5.04 V (won't charge into an open pack), TBAT_MAX 50 °C, Stage 3 (float) off. Only the MCU can reach this I2C bus, and there is no firmware. | One-time bench programming over TP505/TP506 with a 3.3 V USB-I2C adapter while the MCU is held in reset (BRINGUP.md section 4, register table in `docs/calcs/mppt.md` §9). Long term, add it to the MCU firmware. | Open, procedure written |
| B3 | U502 | **LM5169PDDAR: 0 in stock** at JLCPCB and LCSC. | **Fixed.** LM5169PQDDARQ1 (C5665169, 83 in stock): same PFM / 0.65 A / hiccup option, same DDA package and pinout (TI SNVSBZ3A Table 6-1 vs SNVSBS7B Table 5-1). | **Fixed (C1)** |

### MAJOR

| # | Ref | Issue | Fix | Status |
|---|---|---|---|---|
| M1 | R322 | Charge ceiling 8.28 A (7.6-8.8 A) is 1.25-1.33C into one 6.6 Ah pack. The pack page allows 6.6 A, and BatterySpace sells a 3 A charger for it. With all three packs docked it is fine (2.8 A each). | R322 to 8 mΩ (6.2 A typ, the part already used for R420, C509729). CFG_RSENSE2 = 0x0320. | **Fixed (C6)** |
| M2 | D301, PV input | SPARROW panels (ECO-WORTHY 100 W, Voc 24.5 V per the 2025 datasheet) in series give 49 V at 25 °C and 55.5 V at -10 °C. That is above the 46 V design limit and the SMCJ48CA 48 V standoff, so the TVS would conduct on cold mornings. 100 V parts are still safe. A bigger TVS (54 V) clamps at 87 V, above the LT8491's 80 V abs max, so that is not a fix. | Field: wire the 2 panels in **parallel** (Voc 24.5 V, Vmp 20.2 V; the charger works from 10 V up) or use a 1-panel-in-series string. **No effect on TEDx** (bench supply indoors). | **Decision Q5** |
| M3 | J101, off-board fuses | Docking an empty side pack (12.0 V) into full ones (13.6 V) drives 11-17 A into it for tens of seconds. Its 10 A blade (and the non-replaceable 10 A fuse under the bonded lid) may blow. Board parts carry 5.6-7.7 A and survive. At a 0.5 V difference it is 3.5-5.4 A: no problem. | Rule: charge all packs full and dock them within 0.5 V of each other, loads off. It goes in BRINGUP.md and HANDOFF.md. Long term: a precharge lead or soft-start. | Documented |
| M4 | U501, no firmware | Pi control of Starlink (GPIO 8), the LVD, telemetry, VE.Direct and EEPROM programming all need MCU firmware, and none exists (`firmware/` is missing). With a blank MCU, Starlink and the Witty Pi output are simply ON whenever SUP_OK is high. That is safe, but the Pi cannot switch Starlink. | Minimum demo firmware: follow GPIO 8 while the GPIO 17 heartbeat is present, plus the 5.5 A Starlink cutoff. Otherwise demo with Starlink always on. First flash over SWD (Tag-Connect TC2030 + ST-Link), not from the Pi. | Open (Q7) |
| M5 | U105, R105 | Loads turn on only above 13.37 V typ (12.91-13.95 V). A resting, fully charged LiFePO4 pack sits at about 13.3 V, so **with batteries alone, the Pi and Starlink may never turn on** until a charger lifts the bus. This fails the spec's "battery-only startup" test and affects the indoor demo. | R105 31.6k to 32.4k (0402WGF3242TCE, C26974, already on the BOM as R339) gives 13.05 V on / 11.26 V off typ; no footprint change. | **Fixed (C7)** |Applied. | **Fixed (C7)** |
| M6 | J302, P1 | The BatterySpace pack has no thermistor lead, and an open NTC means the charger refuses to charge. | Tape a 10k B3380 (B3435 OK) NTC to A's brick on a JST GH 2-pin lead. Or, bench only, fit R345 (10k, DNP) to fake 25 °C. | Documented (BRINGUP, INTERFACE) |
| M7 | U101/U102 | **Conditional:** if a pack's protection circuit opens after deep discharge and its terminal drops to near 0 V, the LM74500 (needs 3.9 V to start) keeps the FET off, and its body diode blocks charge current into that pack. The pack is never recharged. Whether this PCM behaves that way is UNVERIFIED. | Bench test: over-discharge one pack, measure the terminal. If it is near 0 V, add a 2.2 kΩ + diode wake path per input (new parts). Not needed for TEDx. | **Decision Q4** |
| M8 | R102, R103 | BOM error. The value says 10 Ω, but the ordered part (C25086) is 1 Ω. JLCPCB places by LCSC number, so 1 Ω would be fitted, and the INA226 input protection on a hot-plugged bus would be lost. | **Fixed:** 0402WGF100JTCE C25077 (10 Ω). | **Fixed (C2)** |

### MINOR

| # | Ref | Issue | Fix |
|---|---|---|---|
| m1 | J401.3 | No TVS on the Witty Pi output (the Starlink output has D405). | Add SMBJ16A WPOUT_VOUT to GND (same part as D101/D405). New footprint, so decide before routing (Q3) |
| m2 | Test points | Missing: WPOUT_SW (blown F201 vs switch off), SL_VLOAD, MCU_PI_SDA/SCL, INA2_ALERT, PWRIN_A_IN/B_IN. | Bottom-side pads, no BOM cost. Ask the routing house to add them |
| m3 | C329 | LT8491 LDO33 cap: 4.7 µF 10 V 0603 gives about 3 µF at 3.3 V, below the 4.7 µF datasheet minimum. | **Fixed:** 10 µF 10 V X5R 0603, C19702, a JLC basic part (C3) |
| m4 | R306 | 8.06k 0402 (C25923): 5 in stock. | **Fixed:** Yageo RC0402FR-078K06L C276278, 163,000 in stock (C1) |
| m5 | D301/U301 | Surge: SMCJ48CA clamps at 77.4 V at 19.4 A vs the LT8491's 80 V abs max (2.6 V margin). | Keep the external PV arrester mandatory (spec) |
| m6 | U301 | Absorb voltage can reach 14.58 V on reference tolerance, 0.02 V under the 14.6 V max. | Bench-measure; trim R333 if high |
| m7 | U301 / TA03 | Polarity of the CSP/CSN sense resistor connections and the inductor peak current limit vs 23 A saturation were not provable from the text-only reference. | Visual check against the DC2703A schematic PDF before routing (routing house checklist) |
| m8 | F301 | 0451010 10 A at up to 8.42 A continuous (84 %) if the panels are paralleled. Littelfuse suggests 75 % continuous. | Fine for series panels (Isc 5.2 A). Revisit if Q5 = parallel |
| m9 | J502 | Peg holes drawn as plated pads with no copper (DRC padstack warning). | Routing house: make them NPTH |
| m10 | U504, U510, U503 | Pi-side quirks: the Witty Pi leaks current onto SDA/SCL when the Pi is off (manual p.8), so "Pi alive" can read high; a hung MCU can hold the Pi I2C bus; a blank bootloader can hang on USART2 with the Pi off. | Firmware uses the heartbeat, not the 3.3 V sense. The Pi recovers with an NRST pulse (GPIO 4). Documented in BRINGUP |
| m11 | Docs | Out of date: `docs/power_tree.md` (J102/J201/U501 names), `docs/calcs/mcu.md` §4 (40-pin header), `docs/board_definition.md` (54 x 85), `out/build_report.md` (checkpoint 2), board.yaml dish frame (+142 vs P1 +127.5, documentation only). | Clean up after routing. No effect on the board |
| m12 | U602 (breakout) | SHTC3 die pad left unconnected. Whether it should be grounded is UNVERIFIED. | Check the Sensirion DS; tie to GND if allowed |
| m13 | GPIO 8 | GPIO 8 is SPI0 CE0. If SPARROW enables SPI0, the Pi will drive it. | SPARROW change list: keep SPI0 off |
| m14 | Pack data | Spec assumed 96-99 Wh (7.7 Ah) packs; the TEDx packs are 84 Wh (6.6 Ah). Runtime and C-rate figures in older docs are optimistic. | POWER_BUDGET.md uses 84 Wh |

## 5. Key engineering results

### 5.1 Charger (U301), from the netlist and LT8491 datasheet equations

| Item | Value |
|---|---|
| Absorb (VS2) | 14.40 V typ, 14.23-14.58 V |
| Float (VS3) | 13.51 V typ, 13.35-13.68 V (reached only with the C4 fix) |
| Input current limit (R303 6 mΩ) | 8.42 A |
| Output ceiling (R322 8 mΩ), battery + loads | 6.21 A typ, 5.7-6.6 A; trickle 1.55 A |
| PV wake / charge start | U301 wakes at 7.55 V; charging starts above 10.0 V (9.6-10.4 V) |
| Bench demo, 30-36 V at 2-3 A CC | About 4.9-7.3 A into the battery, expected to work. UNVERIFIED: ADI does not document CC-limited supplies in solar mode |
| L301 15 µH | Ripple 3.26 A at 36 V; peak 11.9 A at 10 A out vs Isat 23 A |

### 5.2 Docking a side pack (three 84 Wh packs, about 3 x 20 mΩ cells per string plus wiring)

| Case | Current into the docking pack | Pack PCM (trips at 90-110 A) | 10 A blade fuse | Board |
|---|---|---|---|---|
| 0.5 V difference | 3.5-5.4 A | no trip | holds | fine |
| 12.0 V into 13.6 V | 11.3-17.3 A for tens of seconds | no trip | **may open** | fine (5.6-7.7 A through F101/F102 20 A) |

The PCM over-current trip is 90-110 A (PCM datasheet table), not the 16 A on the listing. That means **the fuses are the real fault protection**, so they must be in place.

### 5.3 Supervisor (U105)

Off below 11.26 V (10.89-11.64), on above 13.06 V (12.60-13.62), with about 1 s of delay each way (R105 = 32.4k, C7).

### 5.4 What the loads do with no firmware (truth table)

Starlink is ON when SUP_OK is high, SL_OFF is low and VBUS is above 9.95 V. The Witty Pi output is ON when SUP_OK is high and WP_OFF is low.

| Case | Starlink | Witty Pi output |
|---|---|---|
| MCU unpowered | ON | ON |
| MCU held in reset | ON | ON |
| Blank MCU (ROM bootloader) | ON | ON |
| Pi off or harness unplugged | ON | ON |
| SUP_OK low (bus below 11.57 V) | **OFF** | **OFF** |

Pull-downs R412 and R205 set this. It matches the spec's fail-safe ON. **The Pi can only turn Starlink off once firmware exists.**

## 6. Reused designs

From `design/reuse_log.md`; the reviewers cross-checked it and found it accurate.

| Block | Source | License | Changes |
|---|---|---|---|
| MPPT | ADI LT8491 DS Rev 0, TA03 (p.82), DC2703A demo board | Vendor reference, use permitted | Values recomputed for 4S LiFePO4 / 8 A; DC2703A parts (Schottkys, snubber, EXTVCC transistors) added where TA03 lacks them; layout per the LT8705 checklist |
| Battery polarity | TI LM74500-Q1 DS Fig 9-4/9-5 | Vendor reference | Two channels, BSC014N06NS FETs |
| Supervisor | TI TPS3701 DS Fig 22 | Vendor reference | Hysteresis network and 5 V push-pull buffer are original glue |
| Current monitors | TI INA226 DS Fig 6-3 | Vendor reference | 2 mΩ / 8 mΩ shunts, Kelvin routing |
| Starlink converter | TI LM5176 DS design procedure + LM5176EVM-HP | Vendor reference | 15 V / 5 A recomputed |
| Aux supply | TI LM5169 DS | Vendor reference | 3.3 V, diode-OR input |
| MCU | ST STM32G031 DS, AN5096, Nucleo-G0 | ST reference (BSD-3 for software) | Pi interface buffers original |
| Sensor breakout | SparkFun BME688 / SHTC3 Qwiic | CC BY-SA 4.0 (attribution + share-alike apply) | Two sensors on one board |
| Witty Pi 5 | UUGear manual 1.03, firmware ea7645a1 | Reference only, not copied into the board | None |

## 7. Routing house hand-off: what must come back, and what we check

Give them:
- `kicad/` (schematic + placed PCB);
- `design/routing.yaml`;
- `docs/routing/ROUTING_GUIDE.md`;
- `docs/heat_plan.md`;
- this report.

They must deliver, and we check before ordering:

1. **DRC with `kicad/dome_a.kicad_dru` and schematic parity:** 0 errors, 0 unconnected. Silk warnings cleaned up.
2. **Copper for the current paths**, 2 oz outer, 20 K rise:

   | Path | Current | Target width (IPC-2221, in `design/routing.yaml`) |
   |---|---|---|
   | Battery | 15 A | 4.2 mm |
   | PV | 8.4 A | 2.0 mm |
   | MPPT out | 8.4 A | 2.0 mm |
   | Starlink | 8.6 A | 2.0 mm |
   | Witty | 3 A | 1.0 mm |

   Plus via counts per layer change from `routing.yaml`. Ask them to show an IPC-2152 check. I have not done one (UNVERIFIED).
3. **Hot loops** as in `docs/routing/ROUTING_GUIDE.md` and LT8705 Fig 13a / DC2703A. **Kelvin sense traces** for R101, R303, R313, R322, R404, R420. **Confirm the R313 CSP/CSN polarity** against the DC2703A schematic (m7).
4. **Thermal via arrays** under the FET tabs and the U301/U401/U502 pads. Solid GND on the bottom under the gap pad. At least 2 cm² of pour for the rear-strip parts.
5. **The board stays top-side only.** Test points are bare bottom pads; add the missing ones (m2). Make the J502 pegs NPTH (m9).
6. **Polarity silkscreen next to J101, J301, J401 and J302** (BAT+, B+, PV+, PV-, SL 15V, WITTY+). The generator does not add these today. (MINOR, ask them.)
7. **Outputs:** Gerbers, drill files, JLC BOM and CPL, from the routed board. **Re-run `scripts/check_3d.py` and the DRC here before paying.**

## 8. Change log

| # | File | Before | After | Reason |
|---|---|---|---|---|
| C1 | `design/blocks/mcu.yaml` U502 | LM5169PDDAR, C5439798 | LM5169PQDDARQ1, C5665169 | 0 stock. Same die option, package and pinout (TI datasheets compared) |
| C1 | `design/blocks/mppt.yaml` R306 | 0402WGF8061TCE, C25923 | RC0402FR-078K06L, C276278 | 5 in stock; same value / 1 % / 0402 |
| C2 | `design/blocks/power_in.yaml` R102, R103 | 0402WGF100KTCE, C25086 (1 Ω) | 0402WGF100JTCE, C25077 (10 Ω) | MPN did not match the 10 Ω value |
| C3 | `design/blocks/mppt.yaml` C329 | 4.7 µF 10 V X7R 0603, C18185770 | 10 µF 10 V X5R 0603, C19702 | Effective capacitance below the LT8491 minimum; same footprint |
| C4 | `docs/calcs/mppt.md` §9 | CFG_TERMINATE 0x00 | 0x30 | Float stage was never entered (LT8491 DS, CFG_TERMINATE 0x4A) |
| C5 | `design/board.yaml` | | comment only | Notes that the LM5169P import is the symbol source; the fitted part is the Q1 grade |
| C6 | `design/blocks/mppt.yaml` R322; `docs/calcs/mppt.md` §9 | 6 mΩ PA2512FKF7T0R006E, C728325; CFG_RSENSE2 0x0258 | 8 mΩ PMR100HZPFU8L00, C509729; 0x0320 | Q1: 8.28 A was 1.25C into one 6.6 Ah pack. Same 2512 footprint, no placement change |
| C7 | `design/blocks/power_in.yaml` R105 | 31.6k, C11463 | 32.4k, C26974 | Q2: a resting full pack never reached the 13.37 V turn-on. Same footprint |
| C8 | `kicad/dome_a.kicad_pcb` | footprint fields from 9b9f5d8 | rebuilt with `make pcb` | Schematic parity after C1-C7 (FIT_CHECK.md §3) |
| C9 | Witty Pi TVS (Q3) | none | P6KE16A axial across the Witty Pi's screw terminal, in the harness | No free board area within 18 mm of J401 for even an SMA part (courtyard scan); at the terminal it protects better anyway |

All of these are commits 2340a95 and 6a49f97. Gates after each: ERC 0/0/0, pins 0 mismatches, netlist 0/0.

**No footprint or net changed, so the placed PCB is still valid.** The routing house must run "Update PCB from Schematic" to pull in the new part numbers. The committed `kicad/dome_a.kicad_pcb` (placement only) is the hand-off input.

Side effect to know about: the schematic rebuild rewrote `kicad/dome_a.kicad_pro` to its generated form. That dropped the uncommitted copy Freerouting had saved there. The file is generated, and `make pcb` recreates it. The uncommitted routing work in `kicad/dome_a.kicad_pcb`, `design/routing/` and `scripts/route_pcb.py` was not touched.
