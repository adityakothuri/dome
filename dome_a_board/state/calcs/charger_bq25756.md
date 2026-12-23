# B1 charger (BQ25756) programming resistors

Constants are from `state/datasheets/bq25756.md` (section and datasheet page in the script comments). Choices marked PROPOSAL go to Gate 1.

## Changes in this revision (2026-12-03, D-045: panels back in SERIES)

1. **Owner, 3 Dec 2026: the panels are wired in SERIES** (they hang in trees with a long 10 AWG run to the box). Section 4b is the netlist again (R108 63.4 k, R109 24.3 k + R161 300 R, 0.1 %); 4c (parallel) is history. Section 3 and section 6 re-run for the series string (36 V Vmp, 52 V cold Voc, 6 A Isc, ASSUMED) at the D-044 ceiling (7.50 A, top 7.80 A). Cable: `calcs/pv_cable.md`.

## Earlier revision (2026-12-03, D-044: per-pack charge sense)

1. **Section 2:** the D-039 3.00 A total rule is SUPERSEDED. Each pack charge path now has a 5 mohm shunt read by a PAC1954 (U502); the Pi holds every pack at its own limit by measurement and may raise ICHG_REG to **7.50 A** (top 7.80 A, under the 8.03 A rows every part is already checked at). Safe total with no measurement 2.80 A. Numbers: `calcs/charge_sense.md`. 2. **Pack identities (owner, 3 Dec 2026):** A1 / A2 are LF-H1P6S4R2WRH-V1 (2.25 A standard / 3.45 A maximum), the docks are PR-CU-R567 (1.32 / 3.3 A). Section 7 was written with the names the other way round; its tables are kept as history and its conclusion (the 2.2 A pin is under both maxima even with all of it in one pack) holds either way. Nothing else changed.

## Earlier revision (2026-12-03, D-043: panels in parallel)

1. **Section 4c (new): ACUV / ACOV for the parallel array, now the netlist values** (R108 66.5 k, R109 45.3 k, R161 removed); 4b is history. Section 3: input limit kept, checked against the 3.00 A ceiling. Section 6: inductor table re-run for 10.9 to 29.7 V. Nothing else changed.

## Earlier revision (2026-11-30, D-018)

1. **New section 7:** three no-firmware defaults for the ICHG resistor (about 3.0 A, 2.2 A, 1.3 A) against pack A alone, A + one wing and all three packs, with the PV power at each and a recommendation. No value in sections 1 to 6 is changed and the intent block is not touched.
2. Section 2 text already carries the D-018 pack limits (previous revision). The 9.2 V row of the section 6 ripple table is the old pack's cut-off; with the 8 V cut-off the same row gives a lower peak than the worst row, so the inductor requirement stands (`low_voltage.md` section 2).

## 1. Charge voltage: FB divider with an MCU-switched leg (PWR-002, PWR-017)

Problem (F-10): the VFB_REG register only spans 1.504 to 1.566 V (3.96%), so 14.2 to 14.4 V and a 13.5 V hold cannot both be reached by register. PROPOSAL: the fixed divider gives the **13.5 V hold** at the POR code, so a blank or hung MCU can never overcharge; the MCU turns on a small N-FET that adds a resistor in parallel with RBOT to raise the target to the 14.2 V absorb level, then trims with VFB_REG.

Formula (datasheet eq. 10): RBOT = RTOP x VFB / (VBAT - VFB) - RFBG, so VBAT = VFB x (1 + RTOP / (RBOT + RFBG)).

| Item | Ideal | Chosen | Result |
|---|---|---|---|
| RTOP | | 249 k 0.1% | TI's value |
| RBOT (always fitted) | 31.93 k | 32 k 0.1% | hold = 13.476 V at POR code |
| RSW (in parallel when the MCU FET is on) | 526.9 k | 523 k 1% | absorb = 14.205 V at POR code |

| State | VFB_REG code | Target (V) | Worst case, +/-0.5% VFB and +/-0.1% resistors (V) |
|---|---|---|---|
| hold (FET off, default) | min 1.504 | 13.195 | 13.106 to 13.297 |
| hold (FET off, default) | POR 1.536 | 13.476 | 13.385 to 13.579 |
| hold (FET off, default) | max 1.566 | 13.739 | 13.646 to 13.845 |
| absorb (FET on) | min 1.504 | 13.909 | 13.815 to 14.018 |
| absorb (FET on) | POR 1.536 | 14.205 | 14.109 to 14.316 |
| absorb (FET on) | max 1.566 | 14.483 | 14.385 to 14.596 |

- Absorb range by register with the FET on: 13.91 to 14.48 V, which covers the SPEC's 14.2 to 14.4 V.
- Highest voltage any register value can command: about 14.57 V. The B pack's CC/CV limit is 14.6 V (SPEC 1.1): inside it. Firmware must still cap VFB_REG.
- PWR-002 asks for +/-0.5%: the IC alone is +/-0.5% (0 to 85 C junction), so the total with 0.1% resistors is about +/-0.7%. The requirement cannot be met as worded by any divider; flagged for Gate 1 (it can be trimmed per board with VFB_REG in 2 mV steps = 0.13%).
- The FET's leakage when off pulls the hold voltage up slightly; with a 2N7002-class part (leakage to be taken from its datasheet) this is far below 0.1%. The FET gate has a pull-down (MCU-008).

## 2. Charge current ceiling: ICHG pin (PWR-003, F-09)

Formula (eq. 4): ICHG_MAX = KICHG / RICHG, KICHG = 48 / 50 / 52 A x kohm with the required 5 mohm RBAT_SNS. The pin also sets precharge (20%) and termination (10%) maxima.

**D-044 (3 Dec 2026, owner instruction 'i need these to just charge properly'): the 3.00 A total of D-039 below is SUPERSEDED.** Each of the four charge paths has its own 5 mohm shunt (R317, R337, R423, R453) read by U502 (PAC1954, 0x10). The Pi holds each path reading at or under 3.00 A (A packs) / 2.85 A (docks), i.e. at most 89.7 % / 89.1 % of 3.45 / 3.3 A worst case over a 2.44 % + 20 mA accuracy budget, and raises ICHG_REG up to **7.50 A** total (top 7.50 x 1.03 x 1.01 = 7.80 A, under the 8.03 A at which every charger, FET and copper row is already checked). Safe total whenever the loop cannot measure: ICHG_REG 2.80 A (top 2.97 A = 86 % / 90 % of the A / dock maximum). Loop, load steps and the hung-Pi case: `calcs/charge_sense.md` sections 4, 5.

**History, D-039 (final fixes, critic 2026-12-04 H2): the firmware ceiling is 3.00 A total, not 8 A.** With the packs on file one pack can take the whole output (`two_pack_a.md` 3.2), so ICHG_REG <= 3000 mA (top 3.18 A) and EN_ICHG_PIN cleared only after it is written; the 2.2 A pin ceiling below is safe on its own. The 8 A figures in this file are the charger's capability and the bound for a firmware that breaks the rule, not an allowed state.

**V7 (3 Dec 2026, critic 2026-12-03 M1 / M5; DECISIONS D-033):** the netlist value is **R114 = 22.6 k** (pack_isolation_a3.md revision 2, the about-2.2 A option of section 7), and the GPIO-switched second resistor (Q106, R115, R116) is REMOVED. The 8 A ceiling of PWR-003 is reached only by the Pi writing the ICHG register with EN_ICHG_PIN = 0 (owner exception on the charger ceiling); there is no hardware 8 A ceiling any more. This section was 16.5 k / 3.03 A until V7 (git history).

| State | Resistor | Ceiling min / typ / max (A), IC tolerance and 1% resistor |
|---|---|---|
| no firmware (the only hardware state), RICHG = R114 | 22.6 k | 2.10 / 2.212 / 2.32 |
| for reference, SPEC as written, single 6.19 k (not fitted) | 6.19 k | 7.68 / 8.08 / 8.49 |

- No-firmware ceiling worst case 2.32 A, all of it in one pack: 67% of an A pack's 3.45 A maximum (LF-H, owner 3 Dec 2026) and 70% of a dock's 3.3 A (PR-CU-R567): inside both (D-044 check). A charger watchdog expiry returns ICHG_REG to 20 A and EN_ICHG_PIN to 1 (bq25756.md p.39, p.44), so a hung Pi falls back to this pin ceiling within 40 s (p.42); the docks are cut by the Pi watchdog and the EN pull-downs. KICHG at 22.6 k is NOT VERIFIED: TI tests it at 10 k, 5 k and 3.33 k only (bq25756.md 5.2, p.8): bench step (EVM). LF-H: 2.25 A standard, 3.45 A maximum (D-018 vendor pages, records; the PACKS table of section 7, where it is still called the wing pack).
- RBAT_SNS dissipation at 8 A: 0.32 W; at the over-current comparator's 24 A minimum trip it is 2.9 W briefly. A 2512 1 W part is at 32% at 8 A (rule is 50% for sense parts, SNS-005 style).
- 22.6 k is inside RICHG's recommended range, 0 to 100 kohm (p.7).

## 3. Input current limit: ILIM_HIZ pin (PWR-014)

With RAC_SNS = 5 mohm, KILIM scales to 19.2 / 20.0 / 20.8 A x kohm (datasheet p.29). ILIM = KILIM / RILIM.

Target about 7 A, at or below 80% of the 10 A PV fuse (8 A) and of the PV header's derated 8 A.

- RILIM = 2.87 k 1% gives 6.62 / 6.97 / 7.32 A. Max 7.32 A vs 8 A: OK.
- **D-045, series string (Isc about 6 A, ASSUMED):** min 6.62 A is above the string's Isc, so the limit never fights MPPT: OK. At the D-044 ceiling (7.50 A, top 7.8 A) the input needs 3.40 A at the 36 V Vmp into 14.6 V (buck, 93% ASSUMED) [calc]: the sun, not the limit, is what binds. The limit can bind only near the input-regulation floor of section 4b (15 V, a half-shaded string), where the string cannot give more than its Isc anyway. Window for the rule check: the string Isc 6.0 to 8.0 A (restored). Kept at 2.87 k (agent's pick).
- RAC_SNS dissipation at 7.3 A: 0.27 W.
- Never pull this pin above 3.7 V: that forces HIZ (datasheet p.10).

## 4. Input window: ACUV / ACOV divider (PWR-001, PWR-013)

Formulas (eq. 1, 2): VACOV = VREF_ACOV x (R1 + R2 + R3) / R3; VACUV = VREF_ACUV x (R1 + R2 + R3) / (R2 + R3). The input-regulation floor with no firmware is the ACUV pin at VACUV_DPM (1.21 V), i.e. 1.21 / 1.10 x VACUV.

PROPOSAL: ACOV about 57 V (above the 52 V cold Voc so a cold dawn does not lock the charger out, well under the internal 72 V OVP and under 80% of 80 V parts = 64 V). Input-regulation floor about 15 V, so the charger keeps working when one panel is fully shaded and bypassed (string Vmp halves to about 15 to 18 V), which is the normal case under canopy.

| Resistor | Value |
|---|---|
| R1 (VAC to ACUV) | 1 M 1% |
| R2 (ACUV to ACOV) | 64.9 k 1% |
| R3 (ACOV to PGND) | 22.6 k 1% |

| Threshold | Min | Typ | Max (IC reference spread only) |
|---|---|---|---|
| ACOV, charging stops above (V) | 57.0 | 57.7 | 58.0 |
| ACUV, charging stops below (V) | 13.61 | 13.67 | 13.75 |
| Input-regulation floor, no firmware (V) | 14.89 | 15.04 | 15.19 |

- ACOV min 57.0 V vs cold Voc 52 V: clear by 5.0 V (1% resistors move it about +/-2%, still clear).
- Divider current at 36 V: 33 uA from the panel, none from the battery.
- Trade-off to decide at Gate 1: with no firmware (EN_MPPT = 0 at power-up, F-10) the charger pulls the string down to this 15 V floor, far below its 36 V maximum-power point, so fallback harvest is roughly 40% of full. A 30 V floor would give near-full fallback harvest but would stop the charger tracking a half-shaded string. Recommended: the low floor, because firmware MPPT is the normal mode and shade is the normal condition.


### 4b. HISTORY since D-064 (4 Dec 2026, see 4d): variant if the 54 V PV TVS is approved (D-011): ACOV must sit between cold Voc and 54 V

PWR-001 wants ACOV above the cold Voc (51.64 V, design 52 V) and below the TVS stand-off. With a 54 V part the window is 2.4 V wide, so the divider needs 0.1 % resistors from the E192 series and the target is 53.0 V.

| Resistor | Value |
|---|---|
| R1 (VAC to ACUV) | 1 M 0.1% |
| R2 (ACUV to ACOV) | 63.4 k 0.1% |
| R3 (ACOV to PGND) | 24.6 k 0.1%, built as R109 24.3 k + R161 300 ohm in series, both 0.1 % (V7 calcs) |

| Threshold | Min | Typ | Max |
|---|---|---|---|
| ACOV, IC reference spread only (V) | 52.37 | 53.07 | 53.34 |
| ACOV, plus 0.1 % resistors, worst case (V) | 52.26 | 53.07 | 53.45 |
| ACOV, plus 1 % resistors, worst case (V) | 51.32 | 53.07 | 54.41 |
| ACUV, charging stops below (V) | 13.54 | 13.60 | 13.67 |
| Input-regulation floor, no firmware (V) | 14.81 | 14.96 | 15.11 |

- With 0.1 % resistors the ACOV minimum stays above the 51.64 V cold Voc and the maximum under 54 V. With 1 % resistors it does not: the minimum falls below the cold Voc, which would lock the charger out on the coldest mornings.
- The margin between cold Voc and the ACOV minimum is about 0.5 V. If the real panel's temperature coefficient is worse than the assumed -0.35 %/C the charger stops at dawn on the coldest days until the string voltage sags under load. This is the price of the lower TVS; it only bites in the Dallas burn-in case, not at Salonga (47.6 V).
- `state/intent/B01_charger.yaml` carries these values since D-016 F4 (R107 1 M, R108 63.4 k, R3 = R109 + R161); D-043 replaced them for parallel panels and **D-045 (3 Dec 2026, owner: series) restores them**: these are the netlist values again. Re-checked for D-045: cold Voc 51.64 V (design 52 V, `pv_cold_voc.md`) against the ACOV minimum 52.26 V, the TVS stand-off 54 V against the maximum 53.45 V: PASS, with the 0.5 V margin above.
- **V7 calcs (3 Dec 2026): R3 as a stocked pair.** The single 24.6 k 0.1 % part has 15 in stock at JLC (live lookup 3 Dec 2026); no other 24.6 k 0.1 % part is stocked (TNPW060324K6BEEA listed, no stock). R3 = 24.3 k (RT0603BRD0724K3L, C136968, stock 23715) + 300 ohm (RT0603BRD07300RL, C705763, stock 6169), both 0.1 %: sum 24.6 k, exactly the E192 value. Worst case both parts +0.1 % (or both -0.1 %) moves the sum by +/-0.1 %, the figure the 0.1 % row above already carries, so the ACOV window is unchanged. Rejected: a single stocked E192 value for R3 with R2 re-cut (24.3 k or 24.9 k): R1 stays 1 M, so moving R3 moves ACUV by about 2 V either way (15.8 V or 11.9 V instead of 13.6 V) to keep ACOV centred.


### 4d. THE NETLIST SINCE D-064 (4 Dec 2026, solar audit H1): ACUV low enough for one shaded panel at 80 m, ACOV unchanged in place

R1 = R107 1 M (kept), R2 = R108 **130 k** (TNPW0603130KBEEA, C2089521), R3 = R109 **26.1 k** (RT0603BRD0726K1L, C728586; R161 removed), all 0.1 %. Worst case over the reference spread and all eight resistor corners [calc]:

| Threshold | Min | Typ | Max |
|---|---|---|---|
| ACOV, charging stops above (V) | 52.34 | 53.15 | 53.52 |
| ACOV release (VREF_ACOV - 50 mV) (V) | 50.13 | 50.94 | 51.31 |
| ACUV, charging stops below (V) | 8.10 | 8.15 | 8.21 |
| ACUV restart (VREF_ACUV + 50 mV) (V) | 8.47 | 8.52 | 8.58 |
| Input-regulation floor, no firmware / hardware floor (V) | 8.86 | 8.96 | 9.07 |

- **Shading (H1):** one panel bypassed, the lit panel hot (Vmp 14.0 V, `pv_config.md` 1, ASSUMED), bypass diode 0.7 V (ASSUMED: no panel datasheet), 80 m of 10 AWG at Imp 5.5 A (3.17 V, `pv_cable.md` 1): **10.13 V at the box**, above the floor maximum 9.07 V by 1.07 V and above the ACUV maximum 8.21 V. Was: ACUV 13.54 to 13.67 V, floor 14.81 to 15.11 V, so this case gave zero.
- **TVS ordering:** ACOV minimum 52.34 V > cold Voc 51.64 V (margin 0.70 V, was 0.62 V); ACOV maximum 53.52 V < 54.0 V stand-off (PWR-001) and < 57.9 V, the TVS breakdown minimum at -10 C (0.1 %/C ASSUMED). Rule R29 holds it.
- **Cold-morning hysteresis (M1):** a string that trips ACOV restarts only below the release point, 50.13 to 51.31 V: 4.2 % under the trip, set by the IC's 50 mV on 1.2 V, not by the divider. An open string's Voc falls that far after about 12 C of cell warming (-0.35 %/C ASSUMED). The design string (51.64 V at -10 C) never reaches the trip.
- **Firmware:** REG0x08 VAC_DPM = **8.84 V** (LSB 20 mV), at or under the floor minimum 8.86 V, so the sweep's lower window never sits above the hardware floor (bq25756.txt Table 6-12: 'the Full Sweep method uses this limit as the lower search window'; p.20: the device regulates to the higher of VAC_DPM and the pin). Was 24.0 V.
- Surge on the pins: ACUV 11.76 V and ACOV 1.97 V at the 87.1 V clamp, under the 85 V absolute maximum.
- Q201 gate at a 9 V box voltage: 0.91 x 9 = 8.2 V (R201 / R202 divider, under the 12 V zener): on.
- **Bypass diodes (critic 2026-12-04_D062_D067 L5):** the case above takes one 0.7 V bypass diode. A 100 W panel often has 2 or 3 in series across a full shadow: 1.4 to 2.1 V, so the box sees about 8.7 to 9.4 V at Imp on 80 m when hot. That can sit at or under the 9.07 V floor maximum: the charger then holds the floor on the lit panel's current-source side and loses part of its power, but does not stop (ACUV 8.10 to 8.21 V; TCR included 8.05 to 8.25 V). The panel datasheet (R-002) settles it.
- No firmware (EN_MPPT = 0): the charger pulls the string to this floor only when the light is too weak for the 2.2 A pin ceiling; fallback harvest in weak light is lower than with the 15 V floor. With MPPT running it does not matter.

### 4c. HISTORY: panels in parallel (D-043, superseded by D-045 on 3 Dec 2026; not the netlist)

Owner instruction: the two panels are wired in parallel. Window for ACOV (PWR-001): above the cold Voc 25.82 V (`pv_cold_voc.md`, 23 V panel ASSUMED) and below the new TVS stand-off 33 V (`pv_input.md` section 2). Target for ACUV: low enough that the input-regulation floor (1.1 x ACUV) sits under a hot panel's Vmp. R1 stays 1 M 0.1 %; R2 and R3 are stocked 0.1 % Yageo RT parts (live JLC lookup 3 Dec 2026).

| Resistor | Value | Part, stock |
|---|---|---|
| R1 = R107 (VAC to ACUV) | 1 M 0.1% | RT1206BRD071ML C309662 (unchanged) |
| R2 = R108 (ACUV to ACOV) | 66.5 k 0.1% | RT0603BRD0766K5L C861515, 1192 |
| R3 = R109 (ACOV to PGND) | 45.3 k 0.1%, one part (R161 removed) | RT0603BRD0745K3L C861415, 23231 |

| Threshold | Min | Typ | Max |
|---|---|---|---|
| ACOV, IC reference spread only (V) | 29.06 | 29.45 | 29.60 |
| ACOV, plus 0.1 % resistors, worst case (V) | 29.00 | 29.45 | 29.66 |
| ACOV, plus 1 % resistors, worst case (for comparison) (V) | 28.48 | 29.45 | 30.19 |
| ACUV, charging stops below (V) | 10.89 | 10.94 | 11.00 |
| Input-regulation floor, no firmware (V) | 11.91 | 12.03 | 12.15 |

- ACOV with 0.1 % parts: 29.00 to 29.66 V: 3.18 V over the cold Voc, 3.34 V under the stand-off: **PASS** (PWR-001). Even 1 % parts would pass (28.48 to 30.19 V); 0.1 % is kept because R107 is already 0.1 % and the parts are stocked.
- **Was the 13.6 V ACUV still right? No.** Its floor (14.96 V typ, 4b) sits at or above a hot panel's Vmp (14.0 to 15.8 V before cable drop, `pv_config.md` section 1, ASSUMED) and close to the 18 V Vmp at low light. The input limit is the higher of VAC_DPM and the ACUV-pin level (p.29), so with or without firmware the charger could not pull a hot panel down to its peak, and below 13.6 V it would stop altogether. The new floor is 11.91 to 12.15 V: under the hot Vmp, so MPPT (sweep from Voc down to VAC_DPM, 4.2 to 65 V, p.40) has the whole knee to work with. Charging now stops below 10.89 to 11.00 V.
- Below the battery the converter boosts (the same four FETs and inductor; boost equations p.61 to p.65). With no firmware (EN_MPPT = 0 at power-up) the panel is held near the 12.0 V floor: about 67 % of the 18 V Vmp and 76 to 86 % of a hot Vmp in voltage [calc]; with the series string the same fallback was about 40 %.
- Divider current at the 26 V cold Voc: 23 uA from the panel, none from the battery. Pin voltages at the 53.3 V clamp: ACUV 5.36 V, ACOV 2.17 V.
- Boost-region efficiency and stability with a 12.8 V battery: NOT ON FILE (no datasheet curve; `pv_config.md` section 8). Bench test T1 of `pv_config.md` section 14 before deployment.

## 5. Battery temperature window: TS divider for 0 to 45 C (PWR-006, F-11)

The register options for the hot cut-off are 50 / 55 / 60 / 65 C only, and registers are lost on a watchdog reset. So the divider is re-biased to put the IC's default hot threshold (34.375% of REGN, 'T5') at 45 C and its default cold threshold (73.25%, 'T1') at 0 C. No firmware needed for the SPEC's window.

NTC: 10 k, B = 3380 (ASSUMED: the old BOM's '10 k B3380 NTC on a lead'; resistance from the B equation, to be replaced by the part's own table). R(0 C) = 28.22 k, R(45 C) = 4.90 k.

Equations (6), (7): RT2 = 225.88 k, RT1 = 9.162 k. Chosen RT1 = 9.09 k 1% (REGN to TS), RT2 = 226 k 1% (TS to PGND).

| IC threshold (default) | % of REGN | Lands at (C) |
|---|---|---|
| T1 cold suspend | 73.25 | 0.2 |
| T2 cool (reduced current) | 68.25 | 6.3 |
| T3 warm (reduced voltage) | 44.75 | 32.4 |
| T5 hot suspend | 34.38 | 45.2 |

- With this bias the JEITA 'cool' band starts at 6 C and the 'warm' band at 32 C. In Salonga's 25 to 35 C the pack would sit in or near the warm band, where the default cuts the charge voltage to 97.6%. Firmware should clear EN_JEITA (the 0 to 45 C suspend window stays active without it). With no firmware the pack still charges, slightly low: safe.
- TS is biased from REGN, which is off without PV, so the divider draws nothing from the battery at night.
- Open: only ONE TS input exists, so only one pack's temperature can gate charging. SNS-007 (which pack, which wire) is a Gate 1 question; proposal: the A pack, since it is inside the box and always present.

## 6. Switching frequency and inductor (PWR-015)

RFSW = 133 k 1% gives 250 kHz (212 to 288 kHz), the value in TI's solar reference and on the EVM.

Buck-mode ripple (eq. 12): dI = VBAT x (1 - VBAT / VAC) / (fSW x L). Boost-mode (VAC below VBAT): dI = VAC x (1 - VAC / VBAT) / (fSW x L).

**D-045 (series string again):** the window is the ACUV cut-off (13.54 V) to the ACOV maximum (53.45 V), section 4b; the parallel rows of D-043 are in git history. Two output states: the D-044 firmware ceiling (7.50 A, top 7.8 A) and the 8 A capability. In normal sun the converter only bucks (Vmp 36 V); it nears the battery only with one panel bypassed (Vmp about 18 V).

| VAC (V) | VBAT (V) | Mode | Output (A) | fSW (kHz) | Ripple p-p (A) | Inductor DC (A) | Peak (A) |
|---|---|---|---|---|---|---|---|
| 53.45 | 14.6 | buck | 7.80 | 212 (slowest) | 5.01 | 7.80 | 10.30 |
| 53.45 | 14.6 | buck | 8.00 | 212 (slowest) | 5.01 | 8.00 | 10.50 |
| 52.00 | 14.6 | buck | 7.80 | 212 (slowest) | 4.95 | 7.80 | 10.28 |
| 52.00 | 14.6 | buck | 8.00 | 212 (slowest) | 4.95 | 8.00 | 10.48 |
| 36.00 | 13.0 | buck | 7.80 | 212 (slowest) | 3.92 | 7.80 | 9.76 |
| 36.00 | 13.0 | buck | 8.00 | 212 (slowest) | 3.92 | 8.00 | 9.96 |
| 36.00 | 14.6 | buck | 7.80 | 212 (slowest) | 4.09 | 7.80 | 9.85 |
| 36.00 | 14.6 | buck | 8.00 | 212 (slowest) | 4.09 | 8.00 | 10.05 |
| 18.00 | 14.6 | buck | 7.80 | 212 (slowest) | 1.30 | 7.80 | 8.45 |
| 18.00 | 14.6 | buck | 8.00 | 212 (slowest) | 1.30 | 8.00 | 8.65 |
| 15.00 | 9.2 | buck | 7.80 | 212 (slowest) | 1.68 | 7.80 | 8.64 |
| 15.00 | 9.2 | buck | 8.00 | 212 (slowest) | 1.68 | 8.00 | 8.84 |
| 14.81 | 14.6 | buck | 7.80 | 212 (slowest) | 0.10 | 7.80 | 7.85 |
| 14.81 | 14.6 | buck | 8.00 | 212 (slowest) | 0.10 | 8.00 | 8.05 |
| 13.54 | 14.6 | boost (input limit) | 7.80 | 212 (slowest) | 0.46 | 7.32 | 7.55 |
| 13.54 | 14.6 | boost (input limit) | 8.00 | 212 (slowest) | 0.46 | 7.32 | 7.55 |

- Worst peak 10.5 A (8 A capability) and 10.3 A at the D-044 ceiling, at the slowest switching frequency. Required saturation current at 1.25 x: **13.1 A** (PWR-015). L101 SRP1265A-100M, Isat 15.5 A, Irms 10 A (`B01_charger.yaml`): 85 % of Isat at the 1.25 x figure.
- FET current (buck): Q101 carries the input current, 3.40 A at the ceiling and 36 V, 0.07 W conduction at 125 C RDS(on) and about 50 % duty [calc]; thermal.md's 36 V / 8.03 A rows (all 'ok') bound it. Gate-drive budget (`bsc070n10ls5.md` concern 1, PREGN = (VAC - 5 V) x QG x fSW, four FETs counted): at the 36 V Vmp, 288 kHz, max QG 80 nC 0.71 W against 1 W; at the 52 V cold Voc 1.08 W and at the 53.45 V ACOV maximum 1.12 W: **over by up to 12 % on the worst stack (max QG, max fSW, cold dawn)**, inside at typical QG (0.75 W at 52 V, 250 kHz). The series-string concern of `bsc070n10ls5.md` 11.1 is back with D-045 (it closed under D-043) [calc].
- L/DCR window for 10 uH: DCR between 7.9 and 60 mohm.
- Candidate from the EVM family in stock: IHLP6767GZER100M11 (listing: 10 uH, 8.89 mohm, 17 A / 19 A). Its datasheet file is still to be written; listing numbers are not evidence. 8.89 mohm gives L/DCR = 1.12, inside the window.
- Part height for this 17 mm inductor family must be checked against the 8.0 mm limit agreed with CAD.

## 7. No-firmware charge-current default (RICHG1) for the D-018 packs: three options

Added 2026-11-30 for DECISIONS.md D-018 item 4. **D-044 status (3 Dec 2026): HISTORY for the pack names** (owner: A = two LF-H, docks = PR-CU-R567, the reverse of the labels below); the per-pack bounds are now held by measurement (section 2). **V7 status:** the about-2.2 A option (22.6 k) is in the netlist since revision 2 of pack_isolation_a3 (2 Dec); R115 / Q106 are removed in V7, so the R115 column below is history.

What the ICHG pin sets (`bq25756.md` 5.2): ICHG_MAX = KICHG / RICHG, KICHG 48 / 50 / 52 A x kohm (p.8), with 1 % on the resistor. **The datasheet tests KICHG at RICHG = 10 k, 5 k and 3.33 k only (5, 10 and 15 A).** All three options below use a larger resistor, so the +/-4 % is the datasheet's figure applied outside the points it was tested at; the register path is given as +/-3 % at 5 A and +/-5 % at 2 A, and precharge as +/-10 % at 1 A (p.8, p.9), which suggests the error grows as the current falls. An accuracy figure for the pin at 1 to 3 A is NOT FOUND; the last column widens the band to +/-5 % (2.2 and 3.0 A) and +/-10 % (1.3 A) as an indication only.

**What the current is.** RBAT_SNS (R102) sits between the converter and VBAT_SYS (`B01_charger.yaml`), so the ceiling is the charger's OUTPUT current: battery charge current plus whatever the loads take at that moment. With no firmware the loads are off (LOAD_EN pulled down) and the dock ports are open (PORTn_EN pulled down), so **the no-firmware case is all of the current into pack A alone**. The rows with wing packs apply when firmware has closed the ports and then stops setting ICHG_REG (a watchdog reset puts ICHG_REG back to its 20 A maximum, `bq25756.md` 5.2, so the pin is again the only limit).

### 7.1 Resistor values (E96, 1 %)

| Default | RICHG1 (R114) | Ceiling min / typ / max (A) | Indication with the wider band (A) | RICHG2 (R115) for the 8 A firmware ceiling | 8 A state min / typ / max (A) | Precharge (20 %) / termination (10 %) at typ (A) |
|---|---|---|---|---|---|---|
| about 3.0 A (present) | **16.5 k** | 2.88 / 3.03 / 3.18 | 2.85 to 3.21 (+/-5 %) | 10 k (parallel 6.226 k) | 7.63 / 8.03 / 8.44 | 0.61 / 0.30 |
| about 2.2 A | **22.6 k** | 2.10 / 2.21 / 2.32 | 2.08 to 2.35 (+/-5 %) | 8.66 k (parallel 6.261 k) | 7.59 / 7.99 / 8.39 | 0.44 / 0.22 |
| about 1.3 A (pack A's standard rate) | **38.3 k** | 1.24 / 1.31 / 1.37 | 1.16 to 1.45 (+/-10 %) | 7.5 k (parallel 6.272 k) | 7.58 / 7.97 / 8.37 | 0.26 / 0.13 |

- RICHG range allowed: 0 to 100 k (`bq25756.md` section 4, p.7): all three are inside.
- Precharge and termination follow the pin (20 % and 10 % of ICHG_MAX, p.24). A lower default lowers both; the precharge figure matters for a pack coming out of its 8 V cut-off (`low_voltage.md` section 3.5).

### 7.2 Against the packs

Split between packs on the bus: **in proportion to capacity (ASSUMED)**. Reason: same chemistry and cell count on one bus, so at equal state of charge equal C-rate keeps the cell voltages equal. It is not guaranteed: a pack that is emptier than the others, or has less resistance in its path (battery A has no port switch and shunt), takes more. So each cell also shows the bound **all of it into that one pack**. Figures are at the TOP of the tolerance band (max column of 7.1). Yardstick: 80 % of the pack's maximum charge current (the 16.1 current rule applied to the pack; the vendor gives no derating of its own).

| Default (top of tolerance) | Packs on the bus | Into pack A, split by capacity | Into each wing, split by capacity | Bound: all into pack A | Bound: all into one wing | Inside 80 % of every maximum even at the bound? |
|---|---|---|---|---|---|---|
| about 3.0 A (present): 3.18 A | A alone (the no-firmware case) | 3.18 A = 96 % of max, 2.4 x standard | - | 3.18 A = 96 % of max, 2.4 x standard | - | **no** |
| about 3.0 A (present): 3.18 A | A + one wing | 1.89 A = 57 % of max, 1.4 x standard | 1.29 A = 37 % of max, 0.6 x standard | 3.18 A = 96 % of max, 2.4 x standard | 3.18 A = 92 % of max, 1.4 x standard | **no** |
| about 3.0 A (present): 3.18 A | A + two wings | 1.35 A = 41 % of max, 1.0 x standard | 0.92 A = 27 % of max, 0.4 x standard | 3.18 A = 96 % of max, 2.4 x standard | 3.18 A = 92 % of max, 1.4 x standard | **no** |
| about 2.2 A: 2.32 A | A alone (the no-firmware case) | 2.32 A = 70 % of max, 1.8 x standard | - | 2.32 A = 70 % of max, 1.8 x standard | - | yes |
| about 2.2 A: 2.32 A | A + one wing | 1.38 A = 42 % of max, 1.0 x standard | 0.94 A = 27 % of max, 0.4 x standard | 2.32 A = 70 % of max, 1.8 x standard | 2.32 A = 67 % of max, 1.0 x standard | yes |
| about 2.2 A: 2.32 A | A + two wings | 0.98 A = 30 % of max, 0.7 x standard | 0.67 A = 19 % of max, 0.3 x standard | 2.32 A = 70 % of max, 1.8 x standard | 2.32 A = 67 % of max, 1.0 x standard | yes |
| about 1.3 A (pack A's standard rate): 1.37 A | A alone (the no-firmware case) | 1.37 A = 42 % of max, 1.0 x standard | - | 1.37 A = 42 % of max, 1.0 x standard | - | yes |
| about 1.3 A (pack A's standard rate): 1.37 A | A + one wing | 0.82 A = 25 % of max, 0.6 x standard | 0.56 A = 16 % of max, 0.2 x standard | 1.37 A = 42 % of max, 1.0 x standard | 1.37 A = 40 % of max, 0.6 x standard | yes |
| about 1.3 A (pack A's standard rate): 1.37 A | A + two wings | 0.58 A = 18 % of max, 0.4 x standard | 0.40 A = 11 % of max, 0.2 x standard | 1.37 A = 42 % of max, 1.0 x standard | 1.37 A = 40 % of max, 0.6 x standard | yes |

- **3.0 A:** inside pack A's 3.3 A maximum by 4 % at the top of tolerance (3 % on the wider band), 2.3 times its standard rate, and that is the normal no-firmware state (A alone), not a corner. With all three packs and an even split it is close to A's standard rate.
- **2.2 A:** 70 % of A's maximum at the top of tolerance (71 % on the wider band), 1.7 times its standard rate; 67 % of a wing's maximum and at a wing's standard rate (2.25 A) even if one wing took all of it.
- **1.3 A:** at A's standard rate; a full charge of A alone takes 5.1 h of full sun at the ceiling before taper, against 3.0 h at 2.2 A and 2.2 h at 3.0 A [calc: 6.6 Ah / ceiling].
- Highest E96 value-step that still keeps the top of tolerance inside 80 % of A's maximum (2.64 A): **20 k**, 2.38 / 2.50 / 2.63 A. Named so the edge is known; it leaves no room for the wider band.
- The 8 A state (CHG_ICHG_HI high) is unchanged in purpose by any of these: it is only allowed with all three packs (sum of maxima 10.2 A; A + one wing 6.75 A; A alone 3.3 A). Even split by capacity at the 8 A state's top of tolerance (8.39 A): 3.55 A into A (108 % of its maximum), 2.42 A into each wing (70 %): **over pack A's maximum on the assumed split**, so with these packs the 8 A state is for running loads from the charger, not for charging at 8 A; firmware must hold the battery share down with ICHG_REG. That is a finding for the SPEC's 8 A figure (PWR-003), whatever default is chosen.

### 7.3 PV power the charger can take at each default

Output power = battery voltage x ceiling. 14.2 V is the absorb target as asked; with no firmware the divider's default target is the 13.5 V hold level (section 1), shown as well. Panel: 198 W at its maximum-power point (SPEC 1.1, ASSUMED 2 x 100 W panels, OPEN there). With no firmware MPPT is off and the string is pulled to the 15 V input-regulation floor (section 4), where it gives roughly 40 % of full; canopy shade takes more. Charger efficiency is not in this file (about 96 % at 3 A in `thermal.md` section 1).

| Default | Ceiling min / typ / max (A) | Output power at 14.2 V, min / typ / max (W) | At the 13.5 V no-firmware hold level, typ (W) | Typ as a share of the 198 W panel | Share of about 40 % of it (79 W, no-firmware floor) |
|---|---|---|---|---|---|
| about 3.0 A (present), 16.5 k | 2.88 / 3.03 / 3.18 | 41 / 43 / 45 | 41 | 22 % | 54 % |
| about 2.2 A, 22.6 k | 2.10 / 2.21 / 2.32 | 30 / 31 / 33 | 30 | 16 % | 40 % |
| about 1.3 A (pack A's standard rate), 38.3 k | 1.24 / 1.31 / 1.37 | 18 / 19 / 19 | 18 | 9 % | 23 % |

- At every default the charger, not the panel, is the limit in full sun: the low ceiling leaves most of the panel unused until firmware raises it. How much sun reaches the panels under the canopy is NOT FOUND (no irradiance figure in the repo), so how often the panel is the limit instead cannot be said.
- Because the ceiling includes the loads, a board running its Pi at 5 A (about 27 W at the bus, `pi_rail.md`) with no ICHG_REG control would take all of a 1.3 A ceiling (18 W) and more: the battery would discharge in sunlight. At 2.2 A (30 W) it about breaks even; at 3.0 A (41 W) about 14 W is left for the battery. With firmware in charge this does not arise (it selects the 8 A state when loads run).

### 7.4 Recommendation for Adi

**22.6 k (about 2.2 A; 2.10 / 2.21 / 2.32 A), with R115 = 8.66 k for the 8 A state.** Reasons:

1. The no-firmware state charges pack A alone. 3.0 A puts that pack at 96 % of its vendor maximum at the top of tolerance, every sunny hour, with an accuracy figure that the datasheet does not give at this current. 2.2 A is 70 %: inside the project's 80 % rule with room for the wider band, and inside it for a wing pack even if one pack took everything.
2. 1.3 A is kindest to pack A but costs the fallback mode its usefulness: 18 W at the hold level, 5.1 h of full sun for one charge of A, a precharge current of only 0.26 A for a pack coming out of cut-off, and less than the Pi alone can draw. It is also the option furthest outside the resistor range the datasheet tested.
3. 2.2 A recharges A in about 3.0 h of full sun at the ceiling and is 1.7 times the vendor's standard rate: between "standard" and "maximum", where the vendor publishes no life figure (NOT FOUND). If Adi wants the vendor's standard rate honoured strictly with no firmware, 38.3 k is the answer and the cost is item 2.
4. Whichever is chosen, R115 has to change with it to keep the 8 A state (table 7.1), and R102 / JP101 / copper ratings do not change (they are sized for the 8 A state).

Not decided here: whether the no-firmware default should be "charge" at all (CE pull direction, D-009 against PWR-030, D-016 F11).

