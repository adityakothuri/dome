# REF3312 and REF3325 (Texas Instruments REF33xx) : block B4, 1.25 V zero-current reference for the port amplifiers and 2.5 V source for the trip thresholds

Source: `refs/datasheets/ref33xx.pdf`, document SBOS392I, August 2007, revised April 2026 (text: `refs/datasheets/txt/ref33xx.txt`). Fetched as `ti.com/lit/ds/sbos392i/sbos392i.pdf`; the `symlink/ref3312.pdf` address returned an error page.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. **[calc]** marks my arithmetic.

Job: both parts are shared by the two ports. REF3312 drives the REF pins of both INA186 (replaces the op-amp buffer asked for in `ina181.md` CONCERN 2). REF3325 feeds a 100 k / 806 k / 100 k string that makes the two comparator thresholds. Circuit: `state/calcs/port_switch.md`.

## 1. Package and ordering
- Family (p.3): REF3312 1.25 V, REF3318 1.8 V, REF3320 2.048 V, REF3325 2.5 V, REF3330 3.0 V, REF3333 3.3 V.
- Packages (p.1): SOT-23-3 (DBZ) 2.92 x 2.37 mm; SC70-3 (DCK) 2.00 x 2.10 mm; UQFN-8 (RSE) 1.5 x 1.5 mm. No exposed pad on DBZ.
- Orderable (p.23, p.24): REF3312AIDBZR (marking R33A), REF3325AIDBZR (marking R33D); SOT-23 (DBZ) 3, reel 3000, MSL 2, -40 to 125 C.
- JLCPCB assembly stock, live lookup 2026-11-29 (TI parts only; Tokmas and HGSEMI listings under the same name are copies and are not counted):

| Part | LCSC | Package | Stock |
|---|---|---|---|
| **REF3312AIDBZR** | C183104 | SOT-23 | 26,038 |
| **REF3325AIDBZR** | C69039 | SOT-23 | 12,101 |
| REF3325AIDCKR | C139629 | SC-70-3 | 14,862 |
| REF3318AIDBZR | C115877 | SOT-23 | 4,883 |

## 2. Pin table (every pin, no gaps): DBZ / DCK, Table 5-1 (p.4, checked on the rendered page)
| Pin | Name | Datasheet function (p.4) | Datasheet requirement | Planned connection on Dome A |
|---|---|---|---|---|
| 1 | IN | Input supply voltage | 1 uF to 10 uF supply bypass recommended (p.12, p.13); low-ESR 1 uF ceramic at IN (p.19) | +3V3 always-on, 1 uF |
| 2 | OUT | Output voltage | Total capacitive load 0.1 uF to 10 uF (p.7, p.12) | REF3312: REF pins of both INA186, 1 uF. REF3325: top of the threshold string, 1 uF |
| 3 | GND | Ground | | GND |

## 3. Absolute maximum ratings (p.5)
Input voltage 7.5 V; output voltage 5 V; output short-circuit current 180 mA; junction 150 C. ESD: HBM +/-4000 V, CDM +/-1000 V, MM +/-200 V (p.5).

## 4. Recommended operating conditions (p.5)
VIN from VOUT + 0.2 V to 5.5 V ("The minimum supply voltage for the REF3312 is 1.7V"); output current -5 mA to +5 mA.

## 5. Key electrical values we design with (p.6, p.7; columns checked on the rendered pages)
Conditions: 25 C, VIN = 5 V, no load.

| Parameter | Min | Typ | Max | Page |
|---|---|---|---|---|
| Output, REF3312 / REF3325 | | 1.25 V / 2.5 V | | p.6 |
| Initial accuracy | -0.15 % | | +0.15 % | p.6 |
| Temperature drift, -40 to 85 C | | 9 ppm/C | 30 ppm/C | p.6 |
| Line regulation, VIN = VOUT + 0.2 V to 5.5 V | -50 ppm/V | 6 ppm/V | 50 ppm/V | p.6 |
| **Load regulation, ILOAD = +/-5 mA** (sourcing and sinking) | -50 ppm/mA | 6 ppm/mA | 50 ppm/mA | p.6 |
| Long-term stability, first 1000 h | | 55 ppm | | p.6 |
| Thermal hysteresis | | 90 ppm | | p.6 |
| Dropout, ILOAD = +/-5 mA | | 110 mV | 160 mV | p.6 |
| Dropout, +/-2 mA, -40 to 85 C | | | 70 mV | p.6 |
| Short-circuit current, sourcing and sinking | | 35 mA | | p.6 |
| Capacitive load | 0.1 uF | | 10 uF | p.7 |
| Turn-on settling to 0.1 %, CL = 1 uF | | 2 ms | | p.7 |
| Operating voltage, no load | VOUT + 0.005 V | | 5.5 V | p.7 |
| **Supply current** | | **3.9 uA** | **5 uA** (25 C), **6.5 uA** (-40 to 85 C), 8.5 uA (-40 to 125 C) | p.7 |

Minimum input for the specified performance **[calc]**: REF3312 1.7 V (p.5); REF3325 2.5 + 0.2 = 2.7 V (p.5, p.7).

## 6. Default state at power-up
No enable pin. The output follows the input up; settling 2 ms typ with 1 uF (p.7). Below the minimum input the output is below nominal (dropout region, p.6). Neither reference can turn a port on.

## 7. I2C
None.

## 8. Reference schematic and design procedure
- Basic connection: 1 uF to 10 uF on IN, 0.1 uF to 10 uF on OUT (p.12, p.13, p.19).
- Dome A **[calc]**: threshold string 100 k / 806 k / 100 k from the REF3325 output draws 2.5 V / 1006 k = 2.5 uA; taps at 2.2515 V and 0.2485 V. Reference error on a trip point: 0.15 % + 30 ppm/C x 60 C = 0.33 %, which is 8 mV on 2.5 V and 4 mV on 1.25 V, about 0.1 A at 100 mV/A.

## 9. Layout guidelines (p.19)
1 uF low-ESR ceramic at IN, 0.1 uF to 10 uF ceramic at OUT, both close to the pins.

## 10. Thermal (p.5)
DBZ: RthetaJA 313.1 C/W. Dissipation is microwatts.

## 11. CONCERNS for Dome A
1. **The REF3325 needs 2.7 V of supply** (p.5). Between 2.7 V and the lowest legal rail there is margin only because the port latch is cleared by a supervisor at 2.857 V minimum (`tps3840.md`, PL29). If the supervisor variant changes, re-check: below 2.7 V the thresholds sag with the rail and the discharge-direction trip moves outward.
2. **A capacitor is required on the output, 0.1 uF to 10 uF** (p.7). The INA186 REF pins and the string are light loads; fit 1 uF and do not add more than 10 uF in total.
3. **"Sink and source" is specified to +/-5 mA** (p.5, p.6), which is what makes it usable on the INA186 REF pin without an op-amp. The REF pin's own current is not specified in the INA186 datasheet, so the load on the REF3312 is unknown but cannot plausibly approach 5 mA.
4. **Fast input steps:** p.19 warns about the IN pin being "rapidly moved" with a capacitive load (text not fully read). The always-on rail ramps in milliseconds; not expected to matter.
5. Checked, no issue: 3.3 V input is 44 % of 7.5 V (p.5); supply current 6.5 uA max each over -40 to 85 C (p.7); -40 to 125 C (p.7); leaded SOT-23.

## 12. NOT FOUND
- Output impedance against frequency as a number (figures not read).
- Behaviour with the input below the minimum, as a table value.
- Supply current at 3.3 V input specifically (table is at 5 V).
