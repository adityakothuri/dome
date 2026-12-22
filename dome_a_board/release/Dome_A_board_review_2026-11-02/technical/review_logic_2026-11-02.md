# Independent logic review, round 2 (2026-11-02)

Three independent reviewers, one per area, at commit 21e1be4. Each read the spec, the block YAML, the
calcs, the datasheet text in `refs/` and the generated netlist (`build/netlist.net`), and formed
findings **before** reading `docs/review_checkpoint2.md` or `design/audit_report.md`.

| Area | Blockers | Should-fix | Notes |
|---|---|---|---|
| MPPT (LT8491) | 0 | 2 | 5 |
| Starlink (LM5176) + Witty Pi output | 0 | 2 | 5 |
| Battery bus (power_in) + MCU | 0 | 3 (1 already waived, D26) | 5 |

**Verified correct by all three:** every IC pin against its datasheet pin table, all FET/diode/connector
polarities in the netlist, all divider and current-limit values recomputed from the datasheet
equations, the fail-safe truth tables (MCU dead, supervisor low, PV dark, battery absent, LT8491
unpowered), I2C addresses (no clashes), voltage ratings against the 26 V bus clamp and 46 V PV
(exceptions below), and every datasheet-required support part present.

## Findings and what was done

| # | Area | Finding | Disposition |
|---|---|---|---|
| MPPT-1 | mppt | PV TVS clamp 77.4 V leaves 2.6 V to the LT8491 80 V limit (known as M4) | Accepted, D27; hot-plug bench test |
| MPPT-2 | mppt | C324 25 V on a bus that clamps at 26 V | **Fixed:** EEHZC1V470P 35 V (D31) |
| MPPT-3 | mppt | No charging (B packs too) without A's NTC | Intended, D28 |
| MPPT-4 | mppt | Charger runs loads alone with the battery gone (known) | Bench check |
| MPPT-5 | mppt | Gate-drive descriptions said "10 V"; real 7.7–8.8 V (still full turn-on) | **Fixed** (text) |
| MPPT-6 | mppt | LT8491 is an 80 V part under a ≥ 100 V PV rule | Waiver, D27 |
| MPPT-7 | mppt | 14.4 V target can reach 14.58 V from tolerance (known, calcs §4) | Bench trim check |
| SL-S1 | starlink | F401 6.3 A T supports ~4.3 A continuous at 60 °C, not 5 A | **Restated** rating, D29 |
| SL-S2 | witty/starlink | Witty cable gauge stated 18 vs 20 AWG | **Fixed:** 18 AWG everywhere |
| SL-N1 | starlink | Slope cap at the dead-beat value; DS suggests smaller for transition region | Bench: try 220 pF |
| SL-N2 | starlink | D404 hot leakage can shift the backup UVLO (only while SUP_OK high) | Note; harmless direction |
| SL-N3 | docs | Stale numbers (12.8 V recovery, R412 text, 70 ms delay) | **Fixed** |
| SL-N4 | power_in | Supervisor 5 V rail or buffer failure keeps loads OFF | Accepted, D30 |
| SL-N5 | spec | Witty + Starlink share one keyed plug J401 (spec asked for two) | Already decided (D25); pinout checked safe |
| PI-SF1 | docs | SUP_OK turn-on stated 12.8 V; fitted parts give 13.37 V | **Fixed** (board.yaml, power_in.yaml) |
| PI-SF2 | docs | MCU calcs assumed R513 fitted; it is DNP, so the LT8491 buffer is enabled in reset/bootloader | **Fixed:** safety case rewritten (harmless; bench check added) |
| PI-SF3 | power_in | Reversed pack onto a live bus is not blocked (known H2) | Waived, D26 (keyed housings + harness check) |
| PI-N1 | power_in | Delay RC loads the hysteresis node (latches correctly) | Note |
| PI-N2 | mcu | Witty Pi I2C pull-ups may back-power the Pi 3.3 V sense net | Bench check |
| PI-N3 | firmware | INA226 #1 calibration value not written down | **Fixed:** CAL 2048 in calcs |
| PI-N4 | mcu | D501 surge on PV hot-plug near its rating | Bench check (PV bulk slows the edge) |
| PI-N5 | firmware | Pi GPIO8 mid-rail at boot; UART RX low when Pi off (known L5/L6) | Firmware |

## Added to the bring-up test plan

1. PV hot-plug at 46 V with the real cable: scope VIN and SW1 (MPPT-1).
2. Battery removed, NTC connected: charger output stability with load only (MPPT-4).
3. Charge voltage at absorb, trim if > 14.5 V (MPPT-7).
4. LM5176 slope cap 270 vs 220 pF in the VIN ≈ VOUT region (SL-N1).
5. SUP_OK with U104 removed reads low; loads off (D30).
6. MCU held in the UART bootloader: LT8491 still answers afterwards (PI-SF2).
7. MCU_PI_3V3 with the Pi off and the Witty Pi fitted (PI-N2).
8. D501 current on PV hot-plug (PI-N4).
