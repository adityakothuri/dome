# Placement: starlink (LM5176) and witty_out

Files: `design/placement/starlink.yaml`, `design/placement/witty_out.yaml`. Board mm, y0 = rear.
Region starlink x 0–44, y 20–66; witty_out x 0–44, y 40–66 (shared).

## Power stage and hot loops

DS SNVSAI1D Fig. 10-1, turned 90° so the power flows from the top (VIN) to the bottom (VOUT):

```
 x:  3......16   16.2.....23.4   23.5..........33   33.9....39.1  39.3..44
 y20  C418(DNP)   QH1  Q401       C413 C415 (CIN)   D401 Q405 D404 ... EN/UVLO
      ---------   QL1  Q402       C417 R418/R419/C419
      L401        QL2  Q404       R404 (RSENSE)      U401 (rot 180)  analog parts
      (SW1 top,   QH2  Q403       C420 C422 (COUT)   gate/boot parts
y44   SW2 bottom)                  C421 C423
```

- FET column at x 19.8, pitch 5.95 mm. Every SW node faces L401 (left). Every VIN, RS and VOUT
  terminal faces right, toward the caps and RSENSE.
- **Buck hot loop:** C413/C414/C417 VBUS pads sit 1 mm from the Q401 drain tab. Loop: CIN →
  Q401 → SW1 → Q402 → source pins → R404 RS pad → R404 GND pad → CIN GND pads.
  All of it is inside x 17–31, y 21–32.
- **Boost hot loop:** the mirror image. C420/C421 VOUT pads sit next to the Q403 drain tab.
  Loop: Q404 → RS → R404 → GND → COUT GND → Q403. Inside x 17–31, y 32–43.
- **R404** (2512) sits between the Q402 and Q404 sources. One RS pour serves both legs.
  Its GND pad (30.4, 32.1) is 2.2 mm from U401 PGND pin 22, and that pad is the AGND/PGND
  star (DS 10.1).
- **L401** pads: SW1 (9.5, 31.2) lines up with the Q402 drain tab; SW2 (9.5, 42.3) lines up
  with the Q403 source pins. The SW copper is x 11–17 only, with no other parts in it.
- **CS/CSG:** R418/R419/C419 sit between C417 and U401. CS and CSG are U401 pins 16/15 at the
  top-left. The Kelvin pair runs about 5 mm from the R404 pads without crossing SW1 or SW2.
- **U401** is rot 180, so the gate-drive pins (15–28) face R404 and the FETs, and the analog
  pins (1–14) face right.
  - The COMP/FB/RT/SS/SLOPE/MODE/DITH/VISNS/VOSNS/ISNS filter parts are in 4 columns at
    x 40–43.5, next to their pins and away from the SW nodes and L401.
  - Gate resistors, boot caps/diodes, VCC and BIAS caps are below U401 (y 37.5–42.5),
    3–8 mm from their pins.
  - The high-side gates (Q401/Q403 pin 4) are on the SW side of each FET, so HO1/HO2 are
    long (about 20 mm). Route each one paired with its SW return on an inner layer.
- **Output:** R420 (VOUT 24.0 → VLOAD 30.0, y 46.6) → F401 (VLOAD pad 33.4 → SL_OUT pad 25.0,
  y 51.0) → J401 pin 4 (21.5, 50.75) and pin 1 (21.5, 55.35). D405 sits on SL_OUT at (30.1, 57).
  - C427/C428 (VLOAD bulk) are at x 35–44, y 42–66, with their VLOAD pads facing F401.
  - C424/C425 are extra COUT under Q403.
  - INA226 U402 is at (31.3, 63.5) rot 180, with its I2C/ALERT pins on the right.
- **J401** is at (18.5, 53.05) rot 180: mating face +y, courtyard to y 65.94.

## VBUS entry and control-net exits

- **VBUS in (LM5176):** the CIN/QH1 VBUS pads are at x 24.4–29.2, y 21.8–25.1, right at the
  region's top edge. Please deliver VBUS straight down across y = 20 at **x 24–33** (from
  power_in), or as an inner-layer pour from (44, 20) running west along y 20–22.
  The top layer at x 33–44, y 20–22.5 is taken by D401/D404/R411.
- **VBUS in (Witty):** C418 VBUS pad at (2.6, 24.6). From there a lane at x 0.5–2.7 runs down
  the board edge to Q201 at (6.4, 45–46.6). An inner-layer VBUS pour also works.
- **Exits to mcu (x > 44, y > 44):**
  - SL_OFF: Q405 gate (36.4, 25.5) and R412 (38.5, 25.0).
  - SUP_OK: D404 anode (39.0, 21.3).
  - SL_PGOOD: U401 pin 17 (32.65, 29.1); also TP404.
  - These three leave down the right edge at x ≈ 44, y 37–44.
  - I2C_SCL/SDA, INA2_ALERT, +3V3: U402 pins 5/4/3/2 at x 33.4, y 62.5–64.0. They leave east
    under C428 at y ≈ 62–65.
  - Witty SUP_OK (R203, 6.4/51.0) and WP_OFF (Q203 gate 2.1/54.05; R205 6.4/53.8) are at the
    far left. Route them east on an inner layer, along y ≈ 57–59, under J401.

## Parts over the gap pad (x 9.5–85.5, y 11–57)

- Fully over it: Q401–Q404 (drain tabs), R404, R420, C413–C417, C420–C425, U401, F401, C427.
- L401: only the inner half of each pad (x 9.5–12). The FET column could not move further
  right without pushing U401's analog parts out of the region. The SW copper pours carry
  L401's heat to the FETs.
- Off the pad: J401 and the bulk/INA parts at y > 57, the witty parts at x < 9.5, and C418 (DNP).
- Most starlink test points are bottom pads under the gap pad, so they can be probed on the
  bench only.

## Open items / requests

1. **U401 footprint (blocks change, not placement):** `..._ThermalVias` HTSSOP-28 has PTH
   via pads in its EP. These trip "THT leads only over the plate pockets" (18 errors).
   Fix: change `design/blocks/starlink.yaml` U401 to
   `Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP3.4x9.5mm` (same land and courtyard) and
   add the EP vias at checkpoint 4. Otherwise the rule needs to exempt via-in-pad.
2. **power_in:** deliver VBUS at x 24–33 along y = 20, as described above, and a VBUS feed at
   x ≈ 1–3 for C418 and the Witty switch.
3. **mcu:** SL_OFF/SUP_OK/SL_PGOOD arrive at about (44, 37–44). I2C/ALERT/+3V3 arrive at
   about (44, 62–65). WP_OFF/SUP_OK for the Witty arrive along y ≈ 57–59 from the left.
4. The region is about 80 % full by courtyard area. If the power stage gets more width, move
   L401 fully onto the gap pad and bring C402/C405/C406 closer to the U401 pins.
