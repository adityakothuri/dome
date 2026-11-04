# Library audit (checkpoint 2, step 2.4)

Parts not in the KiCad 10.0.7 libraries are imported from LCSC/EasyEDA by
`scripts/import_lcsc.py` (list in `design/board.yaml` → `lcsc_imports`). The script:

- points every 3D model at the STEP file via `${KIPRJMOD}/../lib/dome.3dshapes` (T4);
- turns EasyEDA's "unspecified" pin types into "passive". Without that, ERC flags every
  connection to these parts. It also means ERC cannot check their supply pins, so the
  schematic review covers those by hand.

Every part's symbol pin numbers are checked against its footprint pad numbers on every
build (`scripts/check_pins.py`, `make check`). That gate covers the official-library
parts too.

## Imported parts

| Part | LCSC | Symbol pin map vs datasheet | Footprint vs package drawing | 3D | Verdict |
|---|---|---|---|---|---|
| LT8491EUKJ#PBF | C3682882 | **Match**: all 58 pins + exposed pad 65 (GND) against the "Pin Functions" section, Rev 0. Pins 26, 30, 34, 39, 43 and 47 don't exist (HV spacing), and the symbol omits them | **Match**: UKJ64(58), 7 × 11 mm, 0.5 mm pitch. Long lands on pins 2–11 and 48–51 (1.80 mm) and on 42 and 44–46 (1.50/1.55 mm), plus the notched exposed pad, agree with the recommended land pattern (DS p. 81, LTC DWG 05-08-1922). Checked by pad-size grouping and by eye on a render | STEP present | **PASS** |
| LM74500QDDFRQ1 | C5219210 | **Match**: 1 EN, 2 GND, 3 NC, 4 VCAP, 5 SOURCE, 6 GATE, 7–8 NC (DS pin table) | SOT-23-8 0.65 mm pitch (DDF): pitch and pad count match. Land sizes not measured | STEP present | **PASS** (land sizes to check at checkpoint 3) |
| TPS3701DDCR | C132788 | **Match**: 1 OUTA, 2 GND, 3 INA, 4 INB, 5 VDD, 6 OUTB | SOT-23-6 (DDC): pitch and count match | STEP present | **PASS** |
| LM5169PDDAR | C5439798 | **Match**: 1 GND, 2 VIN, 3 EN/UVLO, 4 RT, 5 FB, 6 PGOOD, 7 BST, 8 SW, 9 EP | SO-8 PowerPAD (DDA): 1.27 mm pitch, exposed pad present | STEP present | **PASS** |
| SN74AXC4T774PWR | C1849453 | **Match**: 1–2 DIR1–2, 3–6 A1–A4, 7–8 DIR3–4, 9 ~OE, 10 GND, 11–14 B4–B1, 15 VCCB, 16 VCCA | TSSOP-16, 0.65 mm pitch | STEP present | **PASS** |
| BME688 | C3664478 | **Match**: 1 GND, 2 CSB, 3 SDI, 4 SCK, 5 SDO, 6 VDDIO, 7 GND, 8 VDD (Bosch DS pin table) | LGA-8, 3 × 3 mm, 0.8 mm pitch | STEP present | **PASS** (sensor breakout only) |

## Official-library parts

Symbols and footprints come from KiCad 10.0.7, and the pin/pad gate checks them on every
build. FETs must use numbered `Transistor_FET` symbols, never the generic `Device:Q_*`
symbols, whose letter pin numbers have no matching pads.

Connector footprints are picked in `docs/connectors.md` and audited there.
