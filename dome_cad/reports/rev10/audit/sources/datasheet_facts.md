# Datasheet facts used by the rev10 audit (collected 6 Nov 2026)

Each number below comes from the linked document. Items marked "derived" are arithmetic done for the audit; items marked "chart" were read by eye from a plotted figure (±10-15 %). Stock figures are snapshots from 6 Nov 2026. Mouser, Arrow, McMaster, US Digi-Key, MIKROE and Littelfuse block automated fetching, so stock is only from the sources named.

## Electrical

### Mean Well RSDW60F-24
Source: [RSDW60 spec, 2024-04-30](https://www.meanwell.com/Upload/PDF/RSDW60/RSDW60,RDDW60-SPEC.PDF)

**Input and efficiency**
- Input range: 9-36 V (F models), surge 50 V for 100 ms.
- UVLO: "24Vin: 8Vdc".
- Efficiency: 92 % typ at 24 V input only. Full-load input current is 2.85 A at 24 V in. No efficiency is given at 12 V or 9 V.

**Remote on/off (pin 3, referenced to −Vin)**
- ON: R.C to −Vin above 3 to 12 V, or open.
- OFF: R.C to −Vin below 1.2 V, or shorted.

**Load and capacitors**
- No external capacitors are needed for Class A. The Class B filter is C1 10 µF + L1 1.5 µH + C2 10 µF.
- Max capacitive load: 2000 µF.
- No minimum load.

**Derating (F models)** (chart, p6)
- 100 % up to 50 °C, 50 % at 75 °C, 25 % at 85 °C.
- About 80 % at 60 °C (derived).
- Tcase 110 °C max.

**Protection and fusing**
- Overload: 125-210 % of rated power, auto-recovery.
- Short circuit: continuous, auto-recovery.
- Input fuse: "24Vin models: 12A delay time Type".

**Physical**
- Mass 37.6 g, 50.8 × 25.4 × 10.5 mm.
- Pins: 1 +Vin, 2 −Vin, 3 Remote, 4 +Vout, 5 −Vout, 6 Trim.

**Stock**
- Digi-Key ([ZA page](https://www.digikey.co.za/en/products/result?keywords=RSDW60F-24)): Active, 0 in stock, 14 due 9 Nov and 4 due 13 Nov, 17-week lead time.
- [OnlineComponents](https://www.onlinecomponents.com/en/productdetail/mean-well/rsdw60f24-54406688.html): **0 in stock**, 19-week factory lead time, and the page says "Item discontinued". The 33 the BOM relies on are gone.
- [Findchips](https://www.findchips.com/search/RSDW60F-24): RS, TME and Neutron show 0.

### TRACO TEN 60-2415WIN
Source: [datasheet, Oct 2026](https://www.tracopower.com/sites/default/files/products/datasheets/ten60win_datasheet.pdf)

**Input and efficiency**
- Input 9-36 V. UVLO 7 / 8 / 8.8 V (min / typ / max).
- Efficiency: 92 % typ at nominal input.

**Remote**
- "passive = on".
- On: 3-12 V or open.
- Off: 0-1.2 V or short, referenced to −Vin.
- Pin current ±0.5 mA. Off-state input current 3 mA.
- This is the same logic as the RSDW60.

**Load, protection and fusing**
- Max capacitive load 2000 µF. No minimum load.
- Current limit 150 % typ.
- Input fuse: "24 Vin models: 10'000 mA (fast acting)".

**Physical and derating**
- 33 g. Same pinout and footprint as the RSDW60.
- Older datasheet derating: 2.5 %/K above 50 °C, i.e. 75 % at 60 °C (derived) ([older sheet](https://storage.sea.com.ua/tech_info/TRACOPOWER/ten60win.pdf)).

**Stock**
- Digi-Key ([ZA page](https://www.digikey.co.za/en/products/result?keywords=TEN%2060-2415WIN)): Active, **118 in stock**, 410 factory stock.
- Newark: 16 (via Findchips).

### MIKROE Relay 3 Click (MIKROE-3357)
**Drive**
- Relay 1 is on mikroBUS RST, relay 2 on CS ([manual copy](https://static.chipdip.ru/lib/992/DOC011992482.pdf)).
- Each relay has a MOSFET driver. The MIKROE driver sets the pin HIGH for on ([relay3.c L50-80](https://github.com/MikroElektronika/mikrosdk_click_v2/blob/master/clicks/relay3/lib_relay3/src/relay3.c)).
- Gate pull-downs: the schematic was blocked, so this is NOT VERIFIED.

**Coil and contacts**
- Coil: 0.4 W at 5 V (manual). SRD-05VDC-SL-C coil 71-89 mA ([Songle mirror](https://www.circuitbasics.com/wp-content/uploads/2015/11/SRD-05VDC-SL-C-Datasheet.pdf)).
- Terminals rated 6 A, 28 V DC.

**Lifecycle**
- Digi-Key ZA: Active, 13 in stock.
- RS: discontinued. SparkFun: retired.

### UUGear Witty Pi 5 HAT+
Source: [user manual rev 1.03](https://www.uugear.com/doc/WittyPi5_UserManual.pdf)

**Power**
- VIN 6-30 V on a KF350-2P screw terminal. No terminal current rating is given.
- Output up to 5 A.
- About 0.7 mA in hibernation (on USB 5 V).

**Pi pins used**
- It uses **only GPIO 2/3 (I2C, address 0x51) and GPIO 0/1 (HAT ID)**.
- There is no GPIO 4 or GPIO 17 signal.

**External switch and LED (unpopulated 7-pin header P2)**
- SWITCH: RP2350 GPIO3, pulled up. Wire the switch from SWITCH to GND.
- LED: RP2350 GPIO2 through 2.2 kΩ at 3.3 V, "not yet used in firmware".

### Microsoft SPARROW
Source: [SPARROW](https://github.com/microsoft/SPARROW), commit f790f3d, `starlink/starlink_sleep_schedule.py`.
- L72: `PIN_RELAY = 8  # BCM 8 > mikroBUS CS > Relay 2 coil & LED`.
- L76: the pin is set up as an output, starting LOW.
- L189-195: `turn_on_starlink()` writes LOW.
- L197-203: `turn_off_starlink()` writes HIGH.
- L390-392: `GPIO.cleanup()` runs on exit.
- README L93: MIKROE-3357. README L87: Pi 3 Click Shield.

### Starlink Mini
Source: [official spec sheet](https://api.starlink.com/public-files/specification_sheet_mini.pdf)
- Input 12-48 V, 60 W. Average 25-40 W.
- No official boot or inrush figure.
- One informal measurement saw ">40 W peaks for the first minute or two" ([wirelessmoves](https://blog.wirelessmoves.com/2025/01/starlink-mini-part-2-power-and-performance.html)).

### Wire ampacity
Source: [Remington hook-up wire chart](https://www.remingtonindustries.com/content/Remington%20Copper%20Hook-Up%20Wire%20Ampacity%20Charts.pdf), 200 °C insulation column, 30 °C ambient.

| AWG | Single, free air | Bundled (2-3 conductors) |
|---|---|---|
| 14 | 54 A | 36 A |
| 16 | 35 A | 25 A |
| 18 | 28 A | 20 A |
| 22 | 16 A | 10 A |

Ambient correction: ×0.94 at 51-60 °C.

### Littelfuse ATO 257 series
Source: [catalogue](https://www.farnell.com/datasheets/5428.pdf)

**Opening times**

| Load | Opening time |
|---|---|
| 110 % | 100 h minimum |
| 135 % | 0.75-600 s |
| 200 % | 0.15-5 s |
| 350 % | 0.08-0.5 s |

**Ratings**
- Interrupting rating 1000 A at 32 V DC ([2006 sheet](https://projectlab2019.phas.ubc.ca/projectlab.engphys.ubc.ca/wp-content/phys253/files/datasheets-elec/bladefuse0257010PXPV_10A_BatteryFuse.pdf)).
- 10 A part: 7.7 mΩ cold, I²t 115 A²s.

### Littelfuse FHAC0001ZXJ inline holder
Source: [series datasheet](https://static.chipdip.ru/lib/165/DOC013165828.pdf)
- 20 A max fuse, 16 AWG GXL leads, 32 V DC, IP67.
- The 14 AWG sibling is FHAC0003ZXJB (25 A).

### BatterySpace product 266
Source: [product page](https://www.batteryspace.com/12.8V-6.6Ah-84Wh-16A-rate-for-Diving-light.aspx)
- "1 x PCM (16A limited)": OC > 16 A, OV > 15.6 V, UV < 9.2 V, short circuit.
- No thermistor is listed.
- Max charge 6.6 A. Cells: 8 × LFP-26650-3300.
- Lead time 5-10 business days. No stock status is shown.

### Southco E6-10-220-50
Source: [E6 catalogue page](https://files.southco.com/static/Literature/e6-ct.en.pdf) (page image read by the audit)

**Size**
- Medium hinge: **38 along the pin × 40 across** (both leaves). Leaf **3 mm** thick, knuckle Ø8.5.

**Holes**
- **4 × Ø4.5 through holes, pattern 17.8 ± 0.2 along the pin × 28 ± 0.2 across the pin** (two holes per leaf, rows 14 from the axis).
- Recommended mounting holes Ø5.2.

**Torque and loads**
- 2.3 N·m symmetric torque, ±20 % over 20,000 cycles.
- Max static load 155 N radial and 155 N axial.

**Stock**
- Digi-Key: no results.
- Zygology (UK): 117 in stock ([link](https://zygology.com/hinges/positioning/constant-torque-hinge-symmetric-e6--10--220--50)).
- Mouser and McMaster: not obtained.

### Anderson Powerpole PP15/45
Sources: [DS-PP15/45](https://www.andersonpower.com/content/dam/app/ecommerce/product-pdfs/DS-PP1545.pdf), [catalogue](https://www.wagneronline.com.au/attachments/Datasheets/Anderson-PP.pdf)
- The housings are genderless, and colour is only a visual aid.
- Standard housings carry no polarity keying. A pair assembled in the opposite order still mates red to black (derived).

## Mechanical

### ASA filament
**Polymaker PolyLite ASA, TDS V5.1** ([PDF](https://cdn.shopify.com/s/files/1/0603/6609/files/PolyLite_ASA_TDS_V5.1.pdf))

| Property | XY | Z |
|---|---|---|
| E | 2379 MPa | 1965 MPa |
| σt | 43.8 MPa | 32 MPa |
| Elongation at break | 6.7 % | 1.65 % |

- Flexural strength 73.4 MPa, flexural modulus 3206 MPa.
- Density 1.13 g/cm³. HDT 102.6 °C at 0.45 MPa, 100.2 °C at 1.8 MPa. Tg 97.8 °C.

**Prusament ASA** ([TDS](https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-prusament-prod/2024/05/bc8551ef-tds_prusament-asa_2024_en.pdf))
- E 1.6 GPa, yield 42 MPa.
- Interlayer adhesion 11 ± 1 MPa.
- HDT 93 °C at 0.45 MPa, 86 °C at 1.8 MPa.

**Bambu ASA, TDS V3** ([PDF](https://cdn.shopify.com/s/files/1/0645/5876/0155/files/Bambu_ASA_Technical_Data_Sheet.pdf))
- XY σt 37 MPa, Z σt 31 MPa. Specimens were annealed before testing.

**Ineos Luran S 777K** ([PDF](https://protolabs.com/media/43bexs4t/luran-s-777k.pdf))
- Yield strain 3.3 %.
- 1000 h creep modulus 1400 MPa (vs 2300 MPa short-term).
- k 0.17 W/m·K.

### Material behaviour and design limits
- **ν for FDM ABS:** 0.36-0.38 ([Cantrell 2017](https://web.mae.ufl.edu/rapidpro/pages/3D%20Printing%20Paper%20Final%20Manuscript.pdf)). The audit uses 0.36 for ASA.
- **Strength at 60 °C:** about 73 % of the 20 °C value for FDM ABS ([Stratasys ABS-M30](https://www.stratasys.com/contentassets/065cae15c9ab4729b2d9edfff21ad367/wp_fdm_absm30materialproperties_en_0114_web.pdf)). The audit assumes 65 % strength and 80 % modulus for ASA at 60 °C, because ASA's Tg is lower than ABS-M30's.
- **Snap-fit strain:** amorphous materials can take about 70 % of yield strain for a single snap and about 60 % of that for repeated use ([Bayer guide](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf)). With a 3.3 % yield strain that is 2.3 % single and 1.4 % repeated (derived).

### Heat-set inserts
- **CNC Kitchen M3 × 5.7:** OD 4.6, hole 4.0, min wall 1.6 ([3DJake](https://3djake.uk/cnc-kitchen/threaded-inserts-m3-standard)).
- **CNC Kitchen M4:** OD 6.3, hole 5.6, min wall 2.1 ([3DJake](https://www.3djake.uk/cnc-kitchen/threaded-inserts-m4-standard)).
- **Pull-out, M3 in PLA:** 1.78 kN, torque-out 3-4 N·m ([CNC Kitchen](https://www.cnckitchen.com/blog/threaded-inserts-for-3d-prints-cheap-vs-expensive)).
- **PEM IUTA in moulded ABS:** M3 730 N / 1.6 N·m, M4 963 N / 4.1 N·m ([PEM M3](https://www.pemnet.com/products/product-finder/iuta-m3/), [PEM M4](https://www.pemnet.com/eu/products/product-finder/iuta-m4/)).
- **Boss and hole sizing (Spirol):** boss 2-3 × insert OD; hole depth ≥ insert length + 2 pitches ([Spirol](https://www.spirol.com/resources/white-papers/how-to-design-the-proper-hole-for-heat-ultrasonic-inserts/)).

### 6061-T6
Source: [ASM/MatWeb copy](https://quickparts.com/wp-content/uploads/2024/05/Aluminum-6061.pdf)
- E 68.9 GPa, ν 0.33.
- Yield 276 MPa, UTS 310 MPa.
- k 167 W/m·K.

### Adhesives and tapes
**3M 8805** ([data sheet](https://static.chipdip.ru/lib/771/DOC011771218.pdf))
- k 0.6 W/m·K.
- Overlap shear on bare Al: about 0.83 MPa at RT, about 0.11 MPa at 70 °C (chart).
- Static shear: 500 g on 1 in² at 70 °C.

**VHB 5952** ([data sheet](https://www.strouse.com/hubfs/3M%20VHB%205952%20TDS.pdf))
- Dynamic shear 550 kPa, tensile 480 kPa.
- Design value 85 kPa for dynamic loads, 57 cm²/kg for static loads.

**MS polymer (Soudal Fix ALL High Tack)** ([TDS](https://www.fslplymouth.co.uk/resources/files/tds-soudal-fix-all-high-tack-9900186-english-soudal-uk.pdf))
- Tensile 3.2 MPa.
- MS-type lap shear about 2.3-2.5 MPa (Bostik ISR 70-03 / 70-05).

### O-ring cord compression
Source: [Parker O-ring handbook, Fig 2-4](https://mfc.arizona.edu/sites/default/files/2022-02/parker_o-ring_handbook.pdf) (chart)
- 1.78 mm cord, 60 Shore A, 20 % squeeze: 0.44-1.1 N/mm.
- Scaled to 1.5 mm cord (×0.84): 0.37-0.93 N/mm (derived).

### Drag coefficient
- Square flat plate: Cd 1.17 ([Engineering ToolBox](https://www.engineeringtoolbox.com/drag-coefficient-d_627.html)).
- 3D flat plate: Cd 1.28 ([Wikipedia/NASA](https://en.wikipedia.org/wiki/Drag_coefficient)).

### Screw torque
- A2-70 metal-to-metal: M3 0.8 N·m, M4 1.85 N·m ([Designwerk](https://serviceportal.designwerk.com/wp-content/uploads/DW_009BAIAZD-EN.pdf)).
- No manufacturer gives a torque for screws into inserts in printed parts.
