# Independent schematic review: checkpoint 2

Scope: design/blocks/*.yaml as rendered to build/nets.json (spot-checked: every IC and FET pin in nets.json
matches its YAML), against the datasheets listed in the brief and spec Rev B.1. Not reviewed: style, layout,
firmware (except where a hardware choice depends on it).

Tags: **[checked]** means verified against a datasheet, the netlist or a calculation shown here.
**[suspected]** means the reasoning holds but needs a datasheet figure I could not get, or a bench test.

Result: **0 Critical, 3 High, 7 Medium, 10 Low.** No wrong pin, swapped pin or reversed FET/diode was found on
any IC. The findings are about behaviour in fault and transient cases, and about ratings.

## Status after integration (2026-10-29)

| # | Status |
|---|---|
| H1 | **Fixed.** C203 470 nF gate-source capacitor on Q201 (calcs/power_in.md §4.3a) |
| H2 | **Accepted (D26).** Keyed Mini-Fit housings plus a harness polarity check at assembly |
| H3 | **Fixed.** Supervisor turn-on raised to 13.37 V typ (12.91–13.95 V worst case); R105 31.6 kΩ, R106/R107 1.5 MΩ (calcs §3.2a) |
| M1 | Open, bench check. Turn-off is now slower before the Miller plateau; SOA check at checkpoint 3 |
| M2, M3 | Open: fuse family to re-pick at checkpoint 3 from real datasheets (interrupting rating, 60 °C rerating). The replaceable inline fuses in the battery leads (D10) must carry the interrupting duty |
| M4 | Open: add a 100 V damping capacitor at the PV input (costs area; see the feasibility decision) |
| M5 | Open: re-pick M3/M4 for gate charge at checkpoint 3 |
| M6 | Accepted: with the MCU in reset the supervisor alone gates the Witty Pi output (the spec's MCU-dead rule) |
| M7 | Accepted: EEPROM programming is a mandatory bring-up step (audit A2); the test plan checks it |
| L1 | **Fixed.** C331 is now 1 µF 50 V |
| L7 | **Fixed.** Contract text says 100k |
| L8 | **Fixed.** U402 is on the same MSOP-10 footprint as U103 |
| L2–L6, L9, L10 | Open, low; tracked for checkpoint 3 and firmware |

### Checkpoint 3 re-picks (2026-10-30)

| # | Status |
|---|---|
| M1 | **Closed, no change.** SiS443DN turn-off (≤ 16 ms, ≤ 14.5 W avg, 40 W peak) is ≈ 40 % of the 60 °C-derated single-pulse rating (DS p.4) (calcs/power_in.md §4.3b). Bench-check VDS/ID at a trip |
| M2 | **Fixed (ratings stated).** F101/F102 0451020.MRL: 65 V, 400 A @ 32 VDC. F201 0452005.MRL: 125 V, 300 A @ 32 VDC (was 32 V / 50 A). F301 0451010.MRL is 125 V (YAML text corrected, DS-checked). Pack-level shorts rely on the inline lead fuses + BMS (D10); upgrade path 0456020.ER (1 kA) needs an import (C99552) |
| M3 | **Fixed.** 15 A gives 10.9 A at 60 °C (< 11 A), so F101/F102 → 20 A (14.6 A usable). The 15 A inline fuse still sets harness protection |
| M4 | **Fixed.** C343 EEE-FK2A330P 33 µF 100 V (0.70 Ω @ 100 kHz) on PV_POS–GND. Stock 249; hot-plug test still required |
| M5 | **Fixed.** Q304/Q305 → BSC026N04LS (Qg 32 nC vs 61 nC). INTVCC in buck-boost ≈ 19 mA typ / 24 mA max (was ≈ 27–30); M4 loss +0.13 W |
| L4 | **Fixed.** C324 MA25V100M6x6 (≤ 500 µA leakage) → Panasonic EEH-ZC1E101XP (≤ 25 µA), CP_Elec_6.3x7.7 |
| L9 | **Fixed.** R308 35.7 k → 21.5 k: LT8491 starts at 7.55 V typ (7.24–7.85 V) |
| Connectors | J101 → 39-28-1083 vertical (**rows are 5.5 mm apart: does not fit a 6 mm pocket; mated height ≈ 30.6 mm [assumed] vs the 28 mm limit**, calcs/power_in.md §1.6a). J301 → B2P-VH vertical THT (rear pocket, ≈ 25.5 mm mated). J302 → BM02B-GHS-TBT vertical SMD. J401 is SMD (no pocket) |

## Findings (ranked)

| # | Sev | Sheet | Refs / nets | What is wrong | Evidence | Fix | Tag |
|---|---|---|---|---|---|---|---|
| H1 | **High** | witty_out | Q201, C201, R201, WPOUT_GATE | **The Witty Pi output turns on by itself on any fast VBUS rise.** This bypasses SUP_OK and its 1 s delay. C201 (10 nF gate-drain) couples the gate to the output, which sits at 0 V. Ciss of Q201 is 4.37 nF, so on a battery hot-plug or a bus surge the gate stays near 0.28 x VBUS. That gives VGS ~ -0.72 x dVBUS (about -9 V for a 0 -> 13 V plug-in), far past VGS(th) of -1 to -2.3 V. Q201 then works as a source follower and charges the Witty Pi input from VBUS. The inrush is set only by the plug-in dV/dt (tens to hundreds of amps for microseconds through Q201 and F201), and the Witty Pi gets a power pulse while SUP_OK is low. The same happens with the output off and a 14 -> 26 V TVS-clamped surge on VBUS. | SiS443DN DS: Ciss 4370 pF, Crss 285 pF, VGS(th) -1 to -2.3 V. Netlist: C201 = WPOUT_GATE to WPOUT_SW; R201 470k is the only gate-source element. | Add a gate-source capacitor much larger than C201 (for example 100-220 nF from VBUS to WPOUT_GATE), so the divider holds VGS near 0 on a step. Rescale R202/C201 so the soft-start ramp stays the same; the larger Cgs only adds turn-on delay. Optionally add a 12-15 V zener G-S. Check by simulating a 0 -> 14.6 V step in 5 us with the output at 0 V. | [checked] by calc; [suspected] for the size of the pulse |
| H2 | **High** | power_in | U101/Q101, U102/Q102, J101/J102 | **Spec non-compliance: a reversed pack hot-plugged onto a live bus is not protected.** With A unplugged and the B-bus present, Q101 stays enhanced (the LM74500 is fed from SOURCE through the channel), so J101 sits at VBAT. Plugging in a reversed pack then shorts it, with about 26 V of driving voltage, through Q101 until F101 or the inline fuse opens. The same applies to the B input. The spec says "the board must survive it on every input". The designers' calc admits this (power_in.md section 1.6) but no decision waives it. | LM74500 DS: there is no reverse-current comparator and the charge pump runs while V(SOURCE) > POR. power_in.md lines 95-103. | Pick one: (a) record an explicit spec waiver (D-number) that relies on keying (D2) plus the fuse; or (b) change the input stage so an unplugged input is not live. For example, gate EN from a comparator on the connector side of a small series sense element, or use a controller with input-side reverse detection. In both cases also see M2 (fuse breaking capacity). | [checked] |
| H3 | **High** | power_in / witty_out / starlink | U105 TPS3701 hysteresis, R109/C113, SUP_OK | **The supervisor can cycle the loads at the bottom of discharge if the MCU is dead.** The off threshold is 11.50 V under load. The on threshold is 12.79 V, with only a ~1 s on-delay and no minimum off-time. A near-empty LiFePO4 at rest often sits around 12.8-13.0 V and drops below 11.5 V under the ~8-10 A of Starlink plus Pi. The result is a ~2 s on/off loop at night: Starlink and the Pi are repeatedly power-cycled and the pack is pushed toward a BMS trip. D3's "reconnect dwell and minimum off time" exists only in firmware; the hardware path that must work with the MCU dead has neither. | Thresholds recalculated: off 0.400 V node gives 11.50 V, on 0.4055 V gives 12.79 V. Delay tau = 320k x ~3.5 uF ~ 1.1 s (rising), 0.77 s (falling). | Add a long hardware minimum off-time (for example a second, slow RC or a retriggerable timer that holds SUP_OK low for minutes after a trip). Or raise the on threshold to about 13.3 V so it only re-arms when the battery is charging. Bench-test with a pack at 5 % SOC. | [checked] calc; [suspected] pack behaviour |
| M1 | Medium | witty_out | Q201, R201, C201 | **Slow turn-off keeps Q201 in linear mode for about 25 ms.** Turn-off gate current is only Vplateau/R201 ~ 2.5 V/470k ~ 5 uA into C201 + Crss, so dV/dt ~ 0.5 V/ms. The Witty Pi's DC/DC is a constant-power load, so its current rises as VIN falls (down to its ~6 V UVLO). That is roughly 10-20 W in Q201 for 20-25 ms on every supervisor trip or MCU last-resort cycle. | Calc from SiS443DN Crss and the R201/C201 values. SOA curve not read. | Check against the SiS443DN SOA at 10 ms / 12 V. If it is marginal, add a fast turn-off path (a PNP or a diode plus small resistor from VBUS to the gate when Q202 releases), or lower R201 to about 100k and rescale R202. | [suspected] |
| M2 | Medium | power_in / witty_out / mppt | F101, F102, F201, F301 | **Fuse breaking capacity and voltage are too low for a LiFePO4 fault.** 0451015/0451010 (NANO2 451, 10-15 A) are listed at 65 V and 50 A interrupting (300 A at 24 VDC in some sources). A LiFePO4 pack, or 2-4 in parallel, can source several hundred amps to kA into a short until its BMS opens. The H2 reversed-pack case and a Witty-out short through F201 (a 1206 fuse, typically 50 A at 32 V) both exceed these ratings. F301's YAML text says "125 V"; most listings say 65 V, which is still above the 46 V Voc. | Distributor listings (Littelfuse DS could not be fetched). | Confirm against the Littelfuse/Bourns PDFs. If 50 A is right, use higher-breaking-capacity parts (for example a 2410 HC / 456-series class, at least 300 A at 32 V) or state that the inline lead fuses (D10) plus the pack BMS are the primary interrupters. Correct F301's voltage rating in the YAML. | [suspected] |
| M3 | Medium | power_in | F101/F102 | **15 A fast fuses lose margin at 60 °C.** The design case is about 10-11 A discharge (Starlink 75 W boost from 11.5 V plus the Pi). Littelfuse guidance is 75 % of rating at 25 °C, then thermal rerating; at 60 °C that is roughly 0.75 x 0.9 x 15 ~ 10 A. Nuisance blow and ageing are possible exactly when the box is hot. | Rule of thumb; 451 rerating curve not obtained. | Get the 451 rerating curve. If the 60 °C figure is under 11 A, go to 20 A on board (the inline fuse still sets 15 A) or to a fuse with lower temperature derating. | [suspected] |
| M4 | Medium | mppt | C301-C307, PV_POS, U301 VIN | **PV input is ceramic-only (no damping), unlike the reference.** TA03 uses 3 x 33 uF electrolytic. Here, about 70 uF of low-ESR ceramic plus the PV cable inductance forms an underdamped LC. Hot-plugging a 46 V Voc panel can ring to nearly 2x Voc. The SMCJ48CA starts conducting at VBR 53 V min and clamps at 77.4 V at 19.4 A, which is only 2.6 V under the LT8491 VIN 80 V absolute maximum (SW1 81 V). The undamped input can also interact with the MPPT/input loop and low-power mode. | LT8491 abs max table (VIN 80 V, SW1 81 V); TA03 input caps; mppt.md section 2. | Add one damping element: a 100 V aluminium-polymer or electrolytic part (for example 33-47 uF with ESR around 0.1-0.5 ohm) on PV_POS, or an RC damper. Hot-plug test with a real cable length. | [suspected] |
| M5 | Medium | mppt | Q304/Q305 BSC014N04LS | **M3/M4 total gate charge is about 4x TA03's BSC042N03LSG.** In boost and buck-boost (dawn, dusk, low light) the INTVCC load becomes about (2 x 16 + 2 x ~55 nC) x 175 kHz + 2.65 mA ~ 27-30 mA. mppt.md section 5 only counts M1/M2 (12 mA). Slower TG2/BG2 edges with 1 ohm gate resistors also change the dead time from the reference. The power stage was not recomputed (the LT8705 DS was not obtained). | mppt.md lines 63 and 116; Qg of BSC014N04LS not read here. | Use a lower-Qg 40 V part (for example BSC026N04LS, already listed as the alternate) or confirm INTVCC dissipation and dead time against the LT8705 data sheet. | [suspected] |
| M6 | Medium | mcu / witty_out | WP_OFF R205, D18 | **D18 ("MCU holds the Witty Pi off until a battery is confirmed") cannot hold while the MCU is in reset or dead.** With PV and no battery (BMS open but NTC connected), the LT8491 lifts VBUS to 14.4 V, SUP_OK goes high after 1 s, and the Witty Pi and Starlink load the bus with no MCU arbitration. That collapses the bus and starts a cycle. The Pi can also hold the MCU in reset through GPIO4. | Netlist: R205 and R412 pull-downs; spec block 3 versus D4. | Accept and document this as a D4-over-D18 precedence decision, or give the hardware a battery-present qualifier. For example: SUP_OK AND (INA226-independent) VBAT-side presence, or require a short discharge-current signature. | [checked] logic |
| M7 | Medium | mppt | U301 TEMPSENSE / EEPROM | **The hardware 45 °C charge stop exists only once the EEPROM is written.** BOOT_TBAT_MAX defaults to 0x32 = 50 °C and BOOT_TBAT_MIN to 0 °C. The spec requires the hardware to stop above 45 °C with the MCU down. | LT8491 DS register table lines 1858-1859. | Add an EEPROM-programming step (TBAT_MAX = 45) to the bring-up and production plan, and verify it at test. | [checked] |
| L1 | Low | mppt | C331 (EXTVCC) | 25 V cap on EXTVCC, which follows VOUT1 = VBUS up to the 26 V TVS clamp. | YAML value vs D101 VC 26 V. | Use a 50 V 0603 1 uF. | [checked] |
| L2 | Low | power_in / starlink | U106 SUP_OK, D404, R110 | During the ~ms before the TPS70950 output is up, SUP_OK is Hi-Z with only 1M (R110) to GND. D404 then cannot hold EN low, so EN = VBUS x 41.2/357 (1.5 V at 13 V) and the LM5176 is briefly enabled at power-up. The 35 ms soft-start makes this harmless in practice. A dead TPS70950 or U106 removes the supervisor override for Starlink permanently. | Netlist; LM5176 VEN(OP) 1.22 V. | Accept it (soft-start masks the start-up window), or make the override survive an unpowered buffer. Holding EN below 0.4 V against 46 uA needs <= ~8 k on SUP_OK, which costs ~0.6 mA while SUP_OK is high. A better option is a small N-FET on EN whose gate is driven by an inverted copy of SUP_OK, pulled ON from VBUS. | [checked] |
| L3 | Low | power_in | R108/R109/C113, U105 OUTA | C113 charges through R108+R109, so OUTA's "high" level is below 5 V for about 3 s after every release. The hysteresis feedback is smaller during that time: the off threshold rises to about 11.8 V transiently. | Calc. | Buffer the delay network from the hysteresis node (feed R106/R107 from U106's input side, or take the RC from a separate pull-up). | [checked] calc |
| L4 | Low | power_in | C324 polymer on VBUS | Always-on aluminium-polymer leakage (spec class 0.1-0.2 CV ~ 250-500 uA max at rated V) is not in any night budget. Actual leakage at 13 V is usually far lower. | Part class spec. | Check the MA25V100M6x6 leakage spec; if it is large, use a hybrid or Panasonic SVPF/SEPF with a stated low leakage. | [suspected] |
| L5 | Low | mcu | U504 A1 (GPIO8) | The Pi's ~50k boot pull-up fights the AXC's 71k pull-down, giving about 1.9 V (mid-rail) on A1 until SPARROW drives GPIO8. That adds ICC and leaves B1 undefined. The MCU ignores it without a heartbeat (D12). | AXC4T774 DS section 7.x (71 kOhm pull-downs). | Firmware: ignore SL_REQ until the heartbeat has been present for N periods (already planned). No hardware change needed. | [checked] |
| L6 | Low | mcu | U504 B3 to PA3 | With the Pi off, UART RX is held low by the 71k pull-down. That is a continuous break condition, so expect framing/break interrupts. | AXC DS. | Firmware: disable USART2 RX while MCU_PI_ALIVE is low. | [checked] |
| L7 | Low | board.yaml | SL_OFF contract | The contract says "10k pull-down"; the starlink sheet uses R412 = 100k. | board.yaml vs starlink.yaml. | Update the contract text. | [checked] |
| L8 | Low | power_in / starlink | U103 vs U402 footprints | The same INA226AIDGSR is on MSOP-10 (U103) and TSSOP-10_3x3 (U402). | YAML. | Use one footprint, checked against the DGS land. | [checked] |
| L9 | Low | mppt | R307/R308 SHDN | The SHDN divider enables the LT8491 at 5.04 V, below its 6 V VIN minimum. The part may cycle LDO33 UVLO at dawn. | LT8491 EC: SHDN 1.234 V, VIN 6-80 V. | Raise the start point to about 7-8 V (R308 ~ 25k) unless TA03 behaviour is wanted. | [checked] |
| L10 | Low | mppt | U301 C/10 with loads | RSENSE2 carries battery plus load current, so with Starlink drawing 3 A the charger never sees C/10. Stage-2 termination and float transitions depend on configuration. | LT8491 DS "In-situ battery charging" (Fig 24). | Configure timers off and stage transitions that do not rely on C/10 (firmware/EEPROM note). | [checked] |

## Night quiescent current (battery bus; Starlink off, Pi off, Witty Pi output on, INA226s in power-down, MCU in Stop)

| Item | Typ | Max | Source |
|---|---|---|---|
| LM74500 U101 (+ U102 if a B pack was ever docked: the channel then stays on) | 80 (160) uA | 130 (260) uA | LM74500 DS 6.5 [checked] |
| Supervisor: R104/R105 12.4 uA, TPS3701, TPS70950 1.4 uA, 1G17, R110/R204/R526 paths | ~35 uA | ~45 uA | [checked] calc |
| Witty switch gate divider R201+R202 (output on) | 18.5 uA | 26 uA at 14.6 V | [checked] |
| Starlink: R411 into Q405/D404 + LM5176 shutdown 2.6 uA | 45 uA | 60 uA | LM5176 EC [checked] |
| R412 (SL_OFF high), bus-equivalent | 12 uA | 14 uA | [checked] |
| INA226 #1 Vbus pin (830 kOhm) | 16 uA | 18 uA | [checked] |
| +3V3 rail (MCU Stop, TCA9803 ICCB 52 uA, translators, FB divider), through LM5169P | ~44 uA | ~90 uA | mcu.md section 6; ICCB with VCCA = 0 assumed |
| LT8491 CSPOUT/CSNOUT in shutdown; C324 leakage | ? | ? | not specified (L4) |
| **Total** | **~0.25 mA (A only) / ~0.33 mA (A+B)** | **~0.6 mA** | Inside the 1-2 mA target |

If firmware leaves INA226 #1 converting, add about 0.13 mA bus-equivalent. The LED ring adds ~0.2 mA at a 1 % blink duty.

## Checked and found correct

**Pin-by-pin against datasheets**
- **LT8491 (all 58 used pins + EP)**:
  - Analog/sense pins: FBIR-FBIN, FBOR-FBOUT, IIR-IMON_IN, IOR via 3.01k (DS p.66), IOW via RIOW.
  - Supply and control: SWEN-SWENO with 200k pull-down, GATEVCC-INTVCC, VDD/AVDD-LDO33, MODE to INTVCC (DCM, < 7 V abs max), SYNC to GND, CA 100k pull-up (0x10, Table 24), GND 55/59/62/65.
  - NC/SRVO pins (35-38, 52, 60) left open as the DS allows.
  - Voltages: SHDN 11.3 V at 46 V and 19 V at the 77 V clamp (< 30 V abs max); VINR 3.06 V at the clamp (< VDD + 0.5).
  - Values: VS2 network gives VX3 = 14.400 V, N1 1.219, N2 0.806; FBIN network close to the DS eqs for VMAX ~ 50 V; RIMON_OUT/RIOW gives 8.28 A / 2.06 A; RIMON_IN gives 8.4 A; RT 249k gives 175 kHz.
  - LDO33 load (VDD 6.5 mA max + TCA9801 + NTC + STATUS) stays under the 12 mA minimum limit.
  - FB-divider (Fig 30) and EXTVCC (Fig 32) disconnect topologies match, including FET orientation.
- **LM5176**:
  - All 29 pins against Table 5-1.
  - UVLO: Eq. 1 gives 9.95 V rise, Eq. 2 gives 1.0 V hysteresis.
  - MODE: 93.1k x 20 uA = 1.86 V, which is CCM with hiccup.
  - FB: 0.8 x (1 + 178/10) = 15.04 V. RT 33.2k gives ~241 kHz.
  - ISNS: 43-57 mV / 8 mOhm = 5.4-7.1 A. Boost peak limit 100 mV / 10 mOhm = 10 A min, above the ~8 A peak at 11.5 V in, 5 A out.
  - EN pulled below 0.4 V by Q405 or D404 means true shutdown (2.6 uA).
- **LM74500 x 2**: pinout (DDF: 1 EN, 2 GND, 4 VCAP, 5 SOURCE, 6 GATE), EN tied to SOURCE allowed (EN abs max follows SOURCE), VCAP 220 nF >= 10 x Ciss, reversed pack gives SOURCE -13 V (within -65 V), FET VDS 26 V < 60 V.
- **TPS3701**: INA is the undervoltage comparator (OUTA low below 400 mV), so the polarity is correct. INB grounded keeps OUTB Hi-Z. VDD on VBUS (36 V). Thresholds 11.50 V / 12.79 V recalculated.
- **TPS70950**: DBV (non-A/B) pinout IN 1, GND 2, EN 3, NC 4, OUT 5. EN floating is allowed (300 nA internal pull-up). Output cap OK.
- **SN74LVC1G17 / 1G07** (SOT-23-5 and SC-70): 2 = A, 4 = Y, 3 = GND, 5 = VCC. Ioff and 5.5 V-tolerant inputs at VCC = 0 cover the SUP_OK 5 V into the 3.3 V MCU path.
- **LM5169P**: pinout, PGOOD to GND (DS allows it), EN on 7.95 V / off 7.42 V, FB 3.29 V, CBST 2.2 nF (<= 2.5 nF), tON at 77 V = 106 ns > 50 ns min, VIN 120 V.
- **STM32G031G8U6**:
  - Power: VDD 3, VSS 4, PF2-NRST 5 with 100 nF.
  - Peripherals: USART2 PA2/PA3 AF1 (bootloader port), I2C2 PA11/PA12 AF6, I2C1 PB6/PB7 AF6, TIM3_CH1 PA6, TIM1_CH1 PA8.
  - BOOT0 on PA14 (internal pull-down plus AXC 71k when the Pi is off).
- **TCA9801/TCA9803**:
  - Orientation: A = the side with external pull-ups (MCU private bus / Pi bus), B = current-source side with no pull-ups (LT8491 / MCU I2C1). This is correct per the pin table.
  - EN is referenced to VCCA. The A side goes Hi-Z when VCCB (LT8491 LDO33) is off at night, so the night bus hang (D17) is solved.
  - LT8491 VIL 0.65 V and VIH 2.25 V are compatible with the B side.
- **SN74AXC4T774**: DIR1-4 = VCCA means A -> B (Table 7-1), OE low = enabled, VCCA = Pi 3V3, VCCB = +3V3, A/B pin numbering matches.
- **SN74LVC2T45**: DIR = GND means B -> A (MCU -> Pi), A on the Pi rail.
- **INA226 x 2**:
  - Addresses 0x40 (A0 = A1 = GND) and 0x41 (A1 = GND, A0 = VS).
  - Vin+ on the source side of each shunt; 10 ohm + 100 nF filters.
  - Vbus = VBAT (#1) and SL_OUT (#2), both within 36 V.
  - ±40.96 A full scale on #1.

**Orientation (symbol pin to footprint pad to part)**
- **N-FETs**: all TDSON-8 FETs (Q101/Q102/Q301-Q305/Q401-Q404) use S S S G D, and the KiCad TDSON-8-1 has pads 1-4 plus tab 5 = drain. Every drain and source net is on the correct side (body diodes A_IN -> VBAT; PV- side, SW1 -> VIN1, SW2 -> VOUT1, etc.).
- **P-FET**: SiS443DN 1212-8, S = VBUS, body diode blocks VBUS -> output.
- **SOT-23 transistors**: BSS138, 2N7002, BSS84, MMBT3904 and AO3400A pinouts match.
- **Diodes**: every diode K/A was checked: D101, D302, D303/D304, D305/D306, D308, D401-D405, D501. D501 is BAV23C common cathode with pin 3 = K (Diodes Inc. DS drawing).
- **Other**: USBLC6-2SC6 pinout and polymer cap polarity are correct.

**Power-path cases**
- **Reversed panel**: Q301 is held off (gate forward-clamped to about -0.7 V), D301 is bidirectional at 48 V, and D501 is reverse-biased.
- **Night**: no back-feed. M4 and M1 body diodes block, EXTVCC and the FB divider are switched off, and D501 isolates PV.
- **PV-only cold start**: INTVCC comes from VIN, and the MCU runs from PV through D501 and the LM5169.
- **Battery only**: LT8491 is in SHDN (< 1 uA).
- **Reversed pack with the input dead**: blocked.
- **No battery with PV**: VBUS is regulated at 14.4 V by VS2, and the SMBJ16A covers load dump.

**Fail-safe paths and Pi isolation**
- Starlink and the Witty Pi are ON with the MCU unpowered or in reset (100k pull-downs, gate thresholds met), and SUP_OK low overrides both.
- The Pi side (J501, J504) is powered only from Pi 3V3. TCA9803, AXC, LVC2T45 and 1G07 are all Hi-Z/Ioff with VCC = 0, nothing on +3V3 drives Pi-side lines, and ribbon pins 2/4/27/28 are not connected.

**Ratings at 60 °C**
- **PV side**: all >= 100 V except LM5169 (120 V) and D501 (250 V). The 0805 resistors are rated 150 V. R318 dissipates 0.37 W in a 1 W part.
- **Bus side**: every part at or above the 26 V clamp except C331 (L1).
- **Gate drives**: VGS of the SiS443DN is -17.7 V at the 26 V clamp (±20 V rating).
- **Sense resistors**: R101 0.45 W at 15 A, R303/R322 0.42 W, R313, R404 and R420 below 0.7 W, all in 2-3 W parts.

## Not verified (needs data or bench)
- LT8705 power-stage equations: not obtained by the designers either.
- SiS443DN SOA, the Littelfuse 451 rerating and interrupting rating, and Bourns SF-1206S ratings: PDFs not retrieved.
- LT8491 CSPOUT/CSNOUT shutdown current.
- Real PV cable hot-plug ringing.
- LiFePO4 rest and under-load voltage near empty (H3).
