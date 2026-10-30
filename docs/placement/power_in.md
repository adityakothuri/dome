# power_in sheet placement (checkpoint 3)

Region x 0-44, y 0-20 (board mm, y0 = rear edge). Source: design/placement/power_in.yaml.
All parts are on top except the 10 test points (bottom). The top courtyards used span x 0.7-43.9, y 0.3-19.9.
check_place: 0 errors, 0 warnings. Nothing spills past y 20, because starlink fills y 20-26 across x 0-44.

## J101 (Molex 39-28-1083, vertical, THT)

- Origin (pin 1) is at (26.0, 10.7), **rot 180**. All 8 pads sit inside the REAR_J101 pocket: x 12.05-27.35, y 3.55-12.35.
  The courtyard is x 10.2-29.2, y 1.5-13.45.
- Rot 180 puts the long courtyard side (the housing/latch side) toward the rear edge. That leaves a 6.3 mm
  band at y 13.7-20 under J101 for the B-bus power line.
- Pin positions:
  - Pins 1-4 are the row at y 10.7 (toward the board centre). Pins 5-8 are the row at y 5.2 (toward the rear edge).
  - Columns, left to right: **B+ (4/8) at x 13.4**, GND (3/7) at x 17.6, GND (2/6) at x 21.8, **A+ (1/5) at x 26.0**.
  - The B column faces down into the band. The A column faces right into the right-hand block.

## Current path

- **B-bus (band under J101):** J101 4/8 (13.4) → F102 (pad 1 directly below, 13.5/15.65) → B_IN (18.5) →
  Q102 sources (21.35, 14.7-17.2) → drain (25.3, 16.6) → C105 → R101 VBAT pad (33.5, 13.1).
  U102 sits under F102, with its gate pin about 5 mm from Q102 pin 4. C103 and C104 are beside it.
- **A-pack (right block):** J101 1/5 (26.0) → F101 (30.7 → 35.6, y 2.15) → Q101.
  Q101 is rot 270: its sources are on top (33.4-35.9, 4.9) and its drain pad (34.0, 8.85) points down onto the R101 VBAT pad.
  U101/C101/C102 sit next to F101's A_IN pad. The U101 gate trace goes to Q101 pin 4 (32.1, 4.9) on an inner layer.
- **Shunt and TVS:**
  - R101 (2512) is vertical: VBAT pad at the top (33.5, 13.1), VBUS pad at the bottom (33.5, 19.0).
  - D101's cathode is at (38.1, 17.6). C106 (VBAT) is beside the Q101 drain.
- **Heat:** Q102 and R101 sit on the gap pad (y ≥ 11). Q101 (y 4.2-11.4) is mostly behind the gap pad's edge,
  so it relies on its drain pour toward R101. It dissipates about 0.2 W.

## INA226 #1

- U103 is at (38.8, 13.4), just right of R101.
- The Kelvin pins (10 SH_P / 9 SH_N at (40.9, 12.4 / 12.9)) are under R102/R103/C107, at x 41-43, y 6-11.
- Kelvin traces run from the inner pad edges of R101 to R102 (VBAT) and R103 (VBUS), about 8-10 mm, as a pair on an inner layer.
- C108 sits at VS pin 6.

## Supervisor (left block, x 0.7-11.7, y 9.6-19.9)

- **Column 1:** U104 LDO, U105 TPS3701, U106 buffer.
- **Grid to the right:** the divider and hysteresis parts (R104-R108, C112, R109), C109/C110 (LDO), C111, and C113/C114/R110.
- **VBUS:** reaches this block as a thin trace or inner-layer trace from the R101 VBUS pad.

## Exits (board mm)

| Net | Exit | Toward |
|---|---|---|
| VBUS | R101 pad 2 (33.5, 19.0; pad x 31.8-35.2) crosses y 20 at x ~31-33. Also D101 K (38.1, 17.6) and TP102 (36, 19) | starlink CIN C413/C415 (x 24-29, y 21.8) |
| VBUS ↔ mppt | Must be an **inner-layer pour along y 14-20** from x 44 to R101/D101. The top layer there holds U103/D101 | mppt junction (44, ~17) |
| VBAT | Internal only (Q101/Q102 drains, C105/C106, R101 top). TP101 is at (30.2, 10.5) | INA226 Vbus pin 8 |
| SUP_OK | U106 pin 4 (4.14, 19.15) / R110 (6.1, 19.0) cross y 20 at x ~4-6. To starlink D404 (39.0, 21.3) it runs about 35 mm east on an inner layer | witty R203 (6.4, 51), starlink D404, mcu |
| INA1_ALERT, I2C_SDA, I2C_SCL | U103 pins 3/4/5 (36.66, 13.4/13.9/14.4) → vias → inner layer → down/right | mcu (x 44-94, y 44-66) |
| +3V3 | U103 pin 6 / C108 (42.6, 14.2), from the right | mcu |

## Notes

- U102 is rot 90. Its bottom pads (B_IN/GATE) reach y 20.8, past the region edge. They clear starlink Q401 pad 1 by
  more than 0.2 mm (DRC clean), but the courtyard is inside the region.
- TPs on the bottom:
  - TP104-107 and TP103 are at x < 9.5, outside the gap pad, so they stay probe-able.
  - TP101 and TP109 are at y < 11, outside the gap pad.
  - TP102, TP108 and TP110 are under the gap pad, so they can only be probed on the bench.
