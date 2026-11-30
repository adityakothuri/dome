# B1 charger (BQ25756) programming resistors

Constants are from `state/datasheets/bq25756.md` (section and datasheet page in the script comments). Choices marked PROPOSAL go to Gate 1.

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

PROPOSAL (needs approval, changes PWR-003): a fixed resistor sets a one-pack ceiling that is safe with no firmware; the MCU switches a second resistor in parallel to reach the SPEC's 8 A when more packs are docked.

| State | Resistor | Ceiling min / typ / max (A), IC tolerance and 1% resistor |
|---|---|---|
| default, RICHG1 = 16.5 k | 16.5 k | 2.88 / 3.03 / 3.18 |
| MCU FET on, RICHG1 parallel RICHG2 = 10 k (6.226 k) | 6.226 k | 7.63 / 8.03 / 8.44 |
| SPEC as written, single 6.19 k | 6.19 k | 7.68 / 8.08 / 8.49 |

- Default ceiling worst case 3.18 A against the A pack's 3.3 A maximum charge (PR-CU-R567, DECISIONS D-018; vendor page, not measured): inside, by 4 %; it is 2.3 times that pack's 1.32 A standard rate. Wing packs (LF-H): 2.25 A standard, 3.45 A maximum. With all three packs connected the sum of the maxima is 10.2 A, with A alone 3.3 A, with A and one wing 6.75 A: the 8 A firmware ceiling is only allowed with all three packs; firmware must set the ceiling from the packs it detects. Option for Adi: lower the no-firmware default to about 1.3 A (A's standard rate).
- RBAT_SNS dissipation at 8 A: 0.32 W; at the over-current comparator's 24 A minimum trip it is 2.9 W briefly. A 2512 1 W part is at 32% at 8 A (rule is 50% for sense parts, SNS-005 style).
- Both options allowed by RICHG's recommended range, 0 to 100 kohm.

## 3. Input current limit: ILIM_HIZ pin (PWR-014)

With RAC_SNS = 5 mohm, KILIM scales to 19.2 / 20.0 / 20.8 A x kohm (datasheet p.29). ILIM = KILIM / RILIM.

Target about 7 A: above the string's short-circuit current (6 A) so it never fights MPPT, and at or below 80% of the 10 A PV fuse (8 A).

- RILIM = 2.87 k 1% gives 6.62 / 6.97 / 7.32 A. Max 7.32 A vs 8 A: OK. Min 6.62 A vs Isc 6 A: OK.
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


### 4b. Variant if the 54 V PV TVS is approved (D-011): ACOV must sit between cold Voc and 54 V

PWR-001 wants ACOV above the cold Voc (51.64 V, design 52 V) and below the TVS stand-off. With a 54 V part the window is 2.4 V wide, so the divider needs 0.1 % resistors from the E192 series and the target is 53.0 V.

| Resistor | Value |
|---|---|
| R1 (VAC to ACUV) | 1 M 0.1% |
| R2 (ACUV to ACOV) | 63.4 k 0.1% |
| R3 (ACOV to PGND) | 24.6 k 0.1% |

| Threshold | Min | Typ | Max |
|---|---|---|---|
| ACOV, IC reference spread only (V) | 52.37 | 53.07 | 53.34 |
| ACOV, plus 0.1 % resistors, worst case (V) | 52.26 | 53.07 | 53.45 |
| ACOV, plus 1 % resistors, worst case (V) | 51.32 | 53.07 | 54.41 |
| ACUV, charging stops below (V) | 13.54 | 13.60 | 13.67 |
| Input-regulation floor, no firmware (V) | 14.81 | 14.96 | 15.11 |

- With 0.1 % resistors the ACOV minimum stays above the 51.64 V cold Voc and the maximum under 54 V. With 1 % resistors it does not: the minimum falls below the cold Voc, which would lock the charger out on the coldest mornings.
- The margin between cold Voc and the ACOV minimum is about 0.5 V. If the real panel's temperature coefficient is worse than the assumed -0.35 %/C the charger stops at dawn on the coldest days until the string voltage sags under load. This is the price of the lower TVS; it only bites in the Dallas burn-in case, not at Salonga (47.6 V).
- `state/intent/B01_charger.yaml` currently carries the section 4 values (64.9 k / 22.6 k). It takes these values if D-011 is approved.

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

| VAC (V) | VBAT (V) | fSW (kHz) | Ripple p-p (A) | Inductor DC (A) | Peak (A) |
|---|---|---|---|---|---|
| 36 | 13.0 | 212 (slowest) | 3.92 | 8.00 | 9.96 |
| 52 | 14.6 | 212 (slowest) | 4.95 | 8.00 | 10.48 |
| 58 | 14.6 | 212 (slowest) | 5.15 | 8.00 | 10.58 |
| 29 | 14.6 | 212 (slowest) | 3.44 | 8.00 | 9.72 |
| 15 | 9.2 | 212 (slowest) | 1.68 | 8.00 | 8.84 |
| 15 | 14.6 | 212 (slowest) | 0.18 | 8.00 | 8.09 |
| 14 | 14.6 | 212 (slowest) | 0.44 | 8.59 | 8.81 |

- Rows span the whole operating window: from the ACUV cut-off (13.6 V, boost mode) to the ACOV cut-off (58 V). Worst peak 10.6 A at the slowest switching frequency. Required saturation current at 1.25 x: **13.2 A** (PWR-015).
- In boost mode the inductor carries the input current, which the 7 A input limit caps below the figure shown.
- L/DCR window for 10 uH: DCR between 7.9 and 60 mohm.
- Candidate from the EVM family in stock: IHLP6767GZER100M11 (listing: 10 uH, 8.89 mohm, 17 A / 19 A). Its datasheet file is still to be written; listing numbers are not evidence. 8.89 mohm gives L/DCR = 1.12, inside the window.
- Part height for this 17 mm inductor family must be checked against the 8.0 mm limit agreed with CAD.

