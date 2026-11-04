# External evidence for Dome A pre-fab audit

Collected 2026-11-03. Every number has a source. Anything not confirmed is marked **UNVERIFIED**, with what was tried. Downloaded copies of the PDFs are in `scratchpad/dl/`.

---

## 1. BatterySpace product 266: 12.8 V 6.6 Ah 84 Wh LiFePO4 pack ("16 A rate")

Source A is the product page: https://www.batteryspace.com/12.8V-6.6Ah-84Wh-16A-rate-for-Diving-light.aspx (fetched 2026-11-03).

| Item | Value | Source |
|---|---|---|
| Cells / config | LFP-26650-3300, 8 cells, 4S2P | A |
| Nominal V | 12.8 V | A |
| Peak (charge) V | 14.6 V | A |
| Cut-off V | 9.2 V | A |
| Capacity / energy | 6.6 Ah, 84.48 Wh | A |
| **Max charge current** | **6.6 A** (1C) | A |
| Recommended charge | No figure given. The page offers a 3.0 A smart charger with a 3.1 h estimate | A |
| Continuous discharge | 16 A max ("load should be less than 147.2 W") | A |
| Peak discharge | No figure on the page | A |
| PCM | 1 x PCM, "16 A limited": overcharge >15.6 V, over-discharge <9.2 V, "over drain" >16 A, short-circuit protected | A |
| Charge / discharge / storage temp | 0–45 °C / −20–60 °C / −10–35 °C | A |
| Cycle life | >1000 cycles to 80 % at 0.2C | A |
| UN38.3 | "UN38.3 Passed" in the title | A |
| Parallel connection | **No statement on the page** | A |
| Size / weight | 140 x 56 x 65 mm, 816 g | A |

**PCM datasheet.** The product page links PCM ProdID=5175. Its spec PDF is https://www.batteryspace.com/prod-specs/5175.pdf, page 1. The table there is an image; I read it directly. The model printed in the table is **PCM-B04S30-190(LFP)**, while the 5175 product page names it "PCM-LFP12.8V16A".

| PCM item | Value |
|---|---|
| Charging voltage | 14.6 V CC/CV |
| Current consumption | ≤20 µA |
| Max continuous discharge | 16 A |
| Overcharge detect / delay / release | 3.90 ±0.025 V per cell (15.6 V per pack) / 0.5–1.5 s / 3.80 ±0.05 V |
| Over-discharge detect / delay / release | 2.30 ±0.08 V (9.2 V per pack) / 50–150 ms / 2.3 ±0.05 V |
| **Over-current detect** | **90–110 A** (0.3 V ±0.025 V sense), delay 5–15 ms, release "Auto Release" |
| Short circuit | Exterior short, 200–500 µs, "Auto Release" |
| Resistance | ≤50 mΩ |
| Balancing | Balances after full charge (5175 product page text) |

> **Discrepancy / red flag.** The pack page says the PCM trips on "over drain >16 A". The PCM datasheet puts the over-current trip at **90–110 A**, so 16 A is only the continuous rating. With three packs in parallel, nothing in the packs limits a fault below about 90 A per pack. The board's fuses (F101/F102 20 A) are the real overcurrent protection.
>
> **Recovery.** Both OC and short circuit are "Auto Release" (datasheet). Neither source says what the release condition is (load removal or charger).

**Cell LFP-26650-3300.** Sources: the spec PDF https://www.batteryspace.com/prod-specs/2385.pdf, section 3 (page 1), and the cell product page https://www.batteryspace.com/lifepo4-26650-rechargeable-cell-3-2v-3300-mah-19-8a-rate-10wh---un38-3-passed-ndgr.aspx.

| Item | Value |
|---|---|
| Nominal / charge cut-off | 3.2 V / 3.65 V |
| Capacity | 3300 mAh nominal, 3200 mAh minimum, at 0.2C |
| Standard charge | 0.2C CC to 3.65 V, CV to 0.05C, about 7 h |
| **Max charge** | **2C** (spec PDF item 8). The product page says "3.3 A Max." (1C) |
| Max continuous discharge | 10 A (spec PDF). The product page says 9.9 A (3C) |
| Discharge cut-off | 2.0 V |
| Charge temp | 0–45 °C |
| Cycle life | ≥2000 (0.5C/0.5C, to 80 %) |
| Impedance | ≤20 mΩ AC 1 kHz |

> **What this means for the board's charge ceiling.** The pack page, which is what governs here, allows 6.6 A per pack. The board's RSENSE2 ceiling is **8.3 A**, so **8.3 A is above the 6.6 A pack limit when only one pack is connected** (the "lone A pack" case in design/prompt.md section 1). Three packs in parallel (19.8 A) are fine. The cell sheet's 2C would allow 13.2 A per 2P pack, but the pack page limit (6.6 A) is lower, and the PCM is a 16 A part, so use 6.6 A. Note that design/prompt.md line 274 says: "if the chosen pack's maximum charge is under 1 C, change RSENSE2". This pack is exactly 1C (6.6 A), but 8.3 A is about 1.26C.

---

## 2. SPARROW solar panel and power BOM

**Panel model.** The SPARROW README BOM table (https://github.com/microsoft/SPARROW/blob/main/README.md, Power section) lists "100 Watt Monocrystalline Solar Panel (at least 2 required working in a 24V matrix)", qty 2, as **ECO-WORTHY 100 Watt Solar Panel US-L02M100-B-1**.
- The newer BOM PDF (aka.ms/sparrowbom, which redirects to https://github.com/microsoft/SPARROW/blob/main/documentation/SPARROW_Bill_of_Materials_-_BOM.pdf, page 2) says only "12V solar panels, qty 2, wired in series to create a 24V array".
- The Assembly Guide V1.2 (https://github.com/microsoft/SPARROW/blob/main/documentation/SPARROW_Assembly_and_Setup_Guide.pdf, page 15) says: "The solar panels should be connected in a 24 Volt array (2x 12v solar panels working in series)."

**Panel datasheet values. The sources conflict, so both are listed.**

| Source | SKU shown | Pmax | Vmp | Imp | Voc | Isc | TC Voc | TC Isc |
|---|---|---|---|---|---|---|---|---|
| eco-worthy.com product page, **Wayback snapshot 2025-07-14** (http://web.archive.org/web/20250714214832/https://www.eco-worthy.com/products/100w-12v-monocrystalline-solar-panel). This snapshot carries **SKU US-L02M100-B-1**, the exact SPARROW SKU | US-L02M100-B-1 | 100 W | 20.2 V | 4.95 A | **24.5 V** | 5.20 A | −(0.38 ±0.01) %/°C | (0.10 ±0.01) %/°C |
| eco-worthy.com same URL, **live 2026-11-03**. The page now sells SKU US-L02M100TM-1M and is labelled "Bifacial" | US-L02M100TM-1M | 100 W | 19.5 V ±3 % | 5.13 A | 22.7 V ±3 % | 5.55 A | −(0.38 ±0.01) %/°C | (0.10 ±0.01) %/°C |
| Web search snippet of the ca.eco-worthy.com page titled "SKU: L02M100-B-1". I could not fetch it myself (HTTP 429/404) | L02M100-B-1 | 100 W | 19.5 V | – | 22.7 V | 5.55 A | – | – |
| ECO-WORTHY Shopify datasheet (https://cdn.shopify.com/s/files/1/0253/9752/6580/files/12V_100W_120W_170W_195W_Datasheet_5f6a7a23-54eb-41cc-9053-8de77f92babd.pdf, page 2). This is a **different 100 W module** (980 x 535 mm), so it is not the SPARROW part | (none) | 100 W | 18 V | 5.55 A | 21.6 V | 6.11 A | values are images | |

Output tolerance is ±3 % in every case. Operating temperature is −40 to +85 °C.

**Two panels in series, cold Voc.** Formula: Voc(T) = Voc_STC x [1 − TC x (T − 25)].

| Basis | 25 °C | 0 °C | −10 °C | −10 °C with +3 % tolerance | −20 °C |
|---|---|---|---|---|---|
| Voc 24.5 V, TC −0.38 %/°C (US-L02M100-B-1, 2025 page) | 49.0 V | **53.7 V** | **55.5 V** | **57.2 V** | 57.4 V |
| Voc 24.5 V, TC −0.39 % (worst TC) | 49.0 V | 53.8 V | 55.7 V | 57.4 V | 57.6 V |
| Voc 22.7 V, TC −0.38 % (current page / CA snippet) | 45.4 V | **49.7 V** | **51.4 V** | **53.0 V** | 53.2 V |

> **RED FLAG.** Every basis puts two series panels **above the board's 46 V design limit** at 0 °C and at −10 °C. With the 24.5 V figure for the exact SPARROW SKU, the limit is exceeded even at 25 °C STC (49 V). The 100 V PV part ratings still leave margin: worst case is about 59 V at −20 °C plus tolerance. But anything sized to "46 V max" is wrong for this case: input clamps or TVS (D301 in the BOM is an SMCJ48CA, whose 48 V standoff is **below** the 50–57 V cold Voc, so it may conduct or overheat on a cold, bright morning. Check its VBR in the datasheet), any OVLO set point, and the LT8491 VIN-related resistor dividers. The board's spec text ("Voc up to about 44 V", design/prompt.md line 258) does not match this panel.

**SPARROW BOM: other power items** (README Power and "Brain" sections; BOM PDF page 2; Assembly Guide pages 16–19, 31–32):
- **Victron:** "24V 15A (at least) MPPT solar charge controller with load output control and usb interface", given as **Victron SmartSolar MPPT 100V/20A SCC110020160R**. The data link is a **VE.Direct to USB interface ASS030530010** to the Pi. The guide wires the system loads (WAGO distribution) to the Victron **Load output** (Guide section 6.3.2 steps 1–4).
- **Relay:** the README calls it "I2C Relay Board… at least one SRD-5VDC-SL-C relay", MIKROE-3357. The BOM PDF and Guide name it **Relay 3 Click** in mikroBUS socket 1 of a Pi 3 Click Shield. Guide page 19: "two SRD-5VDC-SL-C relays… require 5V across their coils while consuming about 0.4W while active. They allow up to 28VDC across the connected load, while conducting up to 7A. The board is used as a remote ON/OFF switch to manage power to Starlink." Wiring uses COM 2 (Guide page 32).
- **Battery:** README lists "24V 50Ah or 100Ah LiFePO4", ECO-WORTHY 24V 100Ah US-L13070402010-1. BOM PDF: "Use one 24V battery or two 12V batteries in series. A 24V 100Ah bank is recommended." **SPARROW is a 24 V system, while Dome A is 12.8 V 4S.**
- **Pi power:** Witty Pi 5 HAT+ ("accepts roughly 6V to 30V DC and provides stable 5V to the Pi", BOM PDF page 1 and Guide page 19).
- **Starlink feed:** SPARROW runs the Mini straight from the 24 V load bus through the relay, using a 5.5 x 2.1 mm female pigtail (README Build section: "Tonton 16AWG DC Power Pigtails… 5.5mm x 2.1mm DC Female Plug").
- **Sensors:** README lists BME688 I2C board, SHTC3 I2C board, DS3231M (MIKROE-3770). The BOM PDF lists Environment 3 Click (BME688) as optional.

---

## 3. Starlink Mini

Source: the official spec sheet https://api.starlink.com/public-files/specification_sheet_mini.pdf. The starlink.com specification and support pages are JavaScript-rendered and returned no text to my fetch.

| Item | Value | Page |
|---|---|---|
| Input rating | **12–48 V, 60 W** | "MINI" spec page (page 2) |
| Power consumption | **Average 25–40 W** | page 2 |
| USB PD requirement | 100 W, 20 V/5 A minimum, with the Starlink USB-C to barrel jack cable accessory | page 2 |
| Operating temp | −30 to 50 °C | page 2 |
| Environmental | IP67 Type 4 with the DC cable and Starlink Plug installed | page 2 |
| Power supply | 100–240 V ~1.6 A; PSU IP66 | page 4 |
| DC cable connector | Drawing on the "STARLINK CABLE" page (page 7): plug **5.5 mm OD, 2.5 mm ID**, 13.3 mm x 34.45 mm overmold, **centre positive** polarity symbol | page 7 |
| Peak power | **UNVERIFIED.** Third-party guides say "up to 60 W at startup" (search results, not official). The official sheet gives only the 60 W input rating | — |

> **Discrepancy on the barrel size.** The official drawing labels the inner diameter **2.5 mm**. Third-party sellers (Outcamp, Newegg listings, BCF/Laser ChargeCore) and SPARROW's BOM all say **5.5 x 2.1 mm**, and design/prompt.md line 369 uses a 5521. **Measure the actual cable before committing the board-side connector.**
>
> **Board 15 V / 5 A (75 W).** This is inside 12–48 V and above the 60 W input rating, so it is fine.

---

## 4. Raspberry Pi 5 power

Source: Raspberry Pi docs source `documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc` (https://github.com/raspberrypi/documentation, master branch). It renders at https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply. The rendered site was behind a Cloudflare challenge.
- Table, Raspberry Pi 5 row: **recommended PSU 5.0 A**; max total USB peripheral current **"1.6A (600mA if using a 3A power supply)"**; **typical bare-board active current 800 mA**.
- Text: "Raspberry Pi 5 provides 1.6 A of power to downstream USB peripherals when connected to a power supply capable of 5 A at +5 V (25 W). When connected to any other compatible power supply, Raspberry Pi 5 restricts downstream USB devices to 600 mA of power." The status check is `vcgencmd get_config usb_max_current_enable`.
- Recommended PSU: the 27 W USB-C supply (5.1 V 5 A).
- **Measured power (not official):** Jeff Geerling, https://www.jeffgeerling.com/blog/2024/new-2gb-pi-5-has-33-smaller-die-30-idle-power-savings/: 8 GB C1 stepping about **3.2 W idle, about 9.8 W at stress-ng**; 2 GB D0 about 2.4 W idle and 8.9 W stress.
- **NVMe adapter:** the official M.2 HAT+ is "capable of supplying up to 3A to connected M.2 devices" (https://www.raspberrypi.com/products/m2-hat-plus/). Pimoroni NVMe Base (https://shop.pimoroni.com/products/nvme-base) has **no power figure** on the page, only a list of drives that "needed extra power". **UNVERIFIED** for its current limit.
- **Typical SSD:** Samsung 980 datasheet Rev 1.1 (mirror: https://download.axilogi.com/Samsung/Datasheet/Samsung_NVMe_SSD_980.pdf, spec table page 3) gives active average read 3.7 / 4.3 / 4.5 W and write 3.2 / 4.2 / 4.6 W for 250 GB / 500 GB / 1 TB, idle 45 mW, L1.2 5 mW. So budget about 4.5 W for a 1 TB Gen3 SSD under load. The task's 2.5–3.5 W estimate is low for this drive.
- **Budget estimate (derived):** Pi 5 8 GB stressed 9.8 W + SSD 4.6 W + Witty Pi DC/DC losses comes to about 15–17 W at 5 V, or about 1.3–1.5 A from 12.8 V at about 90 % efficiency. Idle is about 3.5–4 W.

---

## 5. Witty Pi 5 HAT+

Source: UUGear user manual rev 1.03 (2026-06-17), https://www.uugear.com/doc/WittyPi5_UserManual.pdf.

| Item | Value | Manual location |
|---|---|---|
| Power in | DC 5 V via USB-C (VUSB), **or DC 6–30 V via KF350-2P screw terminal (VIN)** | section 2 Specifications, page 9 |
| DC/DC | TPS54540; output designed for 5.25 V | page 9; section 4 page 11 |
| Output current | **Up to 5 A** for the Pi and peripherals | page 9 |
| Standby | About 0.7 mA (Witty Pi alone, hibernation, firmware ≥1.5, USB-powered). **2.5–3 mA total** when on a Pi, because of SDA/SCL leakage | page 9 |
| MCU | RP2350, I2C slave at **0x51** (configurable via register 16) | section 13 FAQ, page 36; section 11 page 35 |
| RTC | **RX8025T-UB, on the internal I2C bus, not on the Pi bus**. "only exposes one I2C slave device to Raspberry Pi… 0x51". The RTC registers are virtual registers 80–95 behind 0x51 | page 9; page 36; register table pages 37–42 |
| Temp sensor | **TMP112, also internal**. No address appears on the Pi bus | page 9; page 36 |
| Internal-bus pads | I-SDA/I-SCL: "not the same as the I²C bus on the Raspberry Pi" | section 10, page 33 |
| GPIO used | **Only SDA/SCL (GPIO2/3)** plus ID_SD/ID_SC for the HAT+ EEPROM | section 4 page 12; FAQ page 43 |
| Operating env | −30 to 80 °C, 0–80 % RH | page 9 |
| Pull-ups on the Pi I2C bus | **UNVERIFIED.** The manual does not say. The SDA/SCL leakage note suggests the RP2350 side loads the bus when the Pi is off. UUGear does not publish a schematic | — |

i2cdetect output in the manual shows only 0x51 on bus 1, so no 0x32 or 0x48 appears on the Pi bus.

---

## 6. Sensors

**BME688.** Bosch datasheet BST-BME688-DS000-03 rev 1.3 (02/2024), https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme688-ds000.pdf.
- VDD 1.71–3.6 V and VDDIO 1.2–3.6 V (page 2 key features; Table 1 electrical specs).
- Interface: I²C up to 3.4 MHz and SPI up to 10 MHz.
- Section 6.2 (page 46): "7-bit device address is 111011x… SDO to GND → 0x76; SDO to VDDIO → 0x77… SDO pin cannot be left floating."
- Section 6.1: CSB must be tied to VDDIO for I²C.
- The SDA/SCL pads "are not pure open-drain", with ESD diodes to VDDIO. Do not power the part down while the bus is up.

**SHTC3.** Sensirion datasheet Version 4, December 2022, https://sensirion.com/media/documents/643F9C8E/63A5A436/Datasheet_SHTC3.pdf.
- VDD 1.62–3.6 V, typical 3.3 V (Table 4, page 3); absolute max −0.3 to +4 V.
- I²C Normal / Fast / Fast-Mode-Plus (section 4).
- **Address 0x70** (Table 8, section 5.1, page 6).

**Address check (derived):** the Pi bus will hold 0x51 (Witty Pi), 0x76 or 0x77 (BME688), 0x70 (SHTC3) and the board MCU (0x2A proposed). There is no clash.

---

## 7. Raspberry Pi 5 I2C1 pull-ups

Source: `gpio-on-raspberry-pi.adoc` in github.com/raspberrypi/documentation, rendered in the same raspberry-pi.html page.
- "`GP2` (SDA) and `GP3` (SCL) have fixed 1.8 kΩ resistors."
- Pin table: "this pin has a 1.8 kΩ on-board pull-up resistor to 3.3 V".

---

## 8. JLCPCB / LCSC stock (queried 2026-11-03, about 23:47 UTC)

**Method:**
- **JLC stock:** JLCPCB parts API `POST https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList` (same as `scripts/jlc_search.sh`), searched by C number, exact componentCode match. Fields used: stockCount, componentLibraryType (base = basic, expand = extended), and the 1-piece price in USD.
- **LCSC stock:** `https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=Cxxxx`, field stockNumber.

Neither site blocked automated access. All 158 distinct LCSC numbers in `out/bom_draft_dome_a.csv` were found. 28 are basic and 130 extended. LCSC productCycle is "normal" for every part (the C54731 lookup errored). For JLC assembly, the **JLC stock** column is the one that matters; LCSC stock is a separate warehouse.

### Key parts named in the brief

| LCSC | Part | JLC stock | LCSC stock | Lib | 1-pc USD | In BOM? |
|---|---|---|---|---|---|---|
| C3682882 | LT8491EUKJ#PBF | **1** | **1** | extended | 19.93 | U301 |
| C5219210 | LM74500QDDFRQ1 | 2923 | 2903 | extended | 1.82 | U101 U102 |
| C132788 | TPS3701DDCR | 25651 | 25651 | extended | 0.67 | U105 |
| C5439798 | LM5169PDDAR | **0** | **0** | extended | 2.66 | U502 |
| C1849453 | SN74AXC4T774PWR | 2942 | 1172 | extended | 1.23 | U504 |
| C3664478 | BME688 | 4909 | 4909 | extended | 11.53 | **not in the BOM** (the sensor is off-board) |
| C265094 | S02B-PASK-2(LF)(SN) | 3563 | 3560 | extended | 0.13 | J502 |

### Problems

| LCSC | Part | Issue | Possible alternates (JLC search, same day; **check pinout and specs before swapping**) |
|---|---|---|---|
| **C5439798** | LM5169PDDAR (U502) | **0 at JLC, 0 at LCSC: blocker** | LM5169PQDDARQ1 **C5665169** (SO-PowerPAD-8, stock 83, automotive grade of the same die); LM5168PDDAR C5751958 (stock 161; lower-current sibling per the shared TI LM5168/9 datasheet title "0.65-A/0.3-A", which LCSC shows for C5439798); LM5169PNGUR C44749402 (WSON, 50, different footprint) |
| **C3682882** | LT8491EUKJ#PBF (U301) | **Stock 1**. Exactly one unit for a 1-up build, no spare, and it could be gone by order time. LT8491IUKJ#PBF C673860: 0. LT8491EUKJ#TRPBF C3682456: 0 | Consider consigning or pre-ordering the part |
| **C25923** | 0402WGF8061TCE 8.06 kΩ (R306) | **Stock 5** at JLC, 0 at LCSC | WR04X8061FTL C170359 (6939); RC0402FR-078K06L C276278 (199 548) |
| C2677616 | TCA9801DGKR (U302) | Stock 62 (low) | — |
| C3911455 | XAL1510-153MED (L301) | Stock 133 | — |
| C178571 | EEEFK2A330P (C343) | JLC 213, LCSC 84 | — |
| C2041326 | SRP1265A-6R8M (L401) | JLC 302, LCSC 0 | — |
| C161690 | BM02B-GHS-TBT (J302) | 340 | — |

Minor MPN text differences are cosmetic: C240833 is "39301080", C587578 is "430450609", C20526 is "MMBT3904(RANGE:100-300)", and C133672 is "SMBJ16A-TR" while the BOM says "SMBJ16A".

### Full table: every distinct LCSC number in out/bom_draft_dome_a.csv

| LCSC | BOM MPN | JLC model | Refs | BOM qty | JLC stock | LCSC stock | Lib | JLC 1-pc USD | Flag |
|---|---|---|---|---|---|---|---|---|---|
| C240833 | 39-30-1080 | 39301080 | J101 | 1 | 6657 | 6657 | extended | 0.7282 |  |
| C178980 | 0451020.MRL | 0451020.MRL | F101 F102 | 2 | 24960 | 24960 | extended | 0.3779 |  |
| C14663 | CC0603KRX7R9BB104 | CC0603KRX7R9BB104 | C102 C104 C107 C109 C111 C202 | 6 | 38530985 | 450 | basic | 0.0083 |  |
| C5219210 | LM74500QDDFRQ1 | LM74500QDDFRQ1 | U101 U102 | 2 | 2923 | 2903 | extended | 1.8155 |  |
| C64705 | CL10B224KB8NNNC | CL10B224KB8NNNC | C101 C103 C312 C313 | 4 | 213335 | 121300 | extended | 0.011 |  |
| C113391 | BSC014N06NS | BSC014N06NS | Q101 Q102 | 2 | 29992 | 29992 | extended | 1.5154 |  |
| C77102 | GRM32ER71H106KA12L | GRM32ER71H106KA12L | C105 C106 C319 C320 C321 C322 C323 | 7 | 141354 | 105375 | extended | 0.381 |  |
| C154685 | LR2512-23R002F4 | LR2512-23R002F4 | R101 | 1 | 27968 | 27965 | extended | 0.19 |  |
| C25086 | 0402WGF100KTCE | 0402WGF100KTCE | R102 R103 | 2 | 85570 | 0 | extended | 0.0041 |  |
| C49851 | INA226AIDGSR | INA226AIDGSR | U103 U402 | 2 | 22531 | 20636 | extended | 0.6839 |  |
| C1525 | CL05B104KO5NNNC | CL05B104KO5NNNC | C108 C114 C337 C339 C340 C341 C509 C5... | 16 | 34119061 | 3570500 | basic | 0.0031 |  |
| C133672 | SMBJ16A | SMBJ16A-TR | D101 D405 | 2 | 9674 | 9670 | extended | 0.2219 |  |
| C96028 | TPS70950DBVR | TPS70950DBVR | U104 | 1 | 6008 | 6008 | extended | 0.5478 |  |
| C98195 | CL21B475KAFNNNE | CL21B475KAFNNNE | C110 C113 C327 C328 C402 | 5 | 200413 | 168780 | extended | 0.0458 |  |
| C132788 | TPS3701DDCR | TPS3701DDCR | U105 | 1 | 25651 | 25651 | extended | 0.6708 |  |
| C26083 | 0402WGF1004TCE | 0402WGF1004TCE | R104 R110 R204 R302 R512 R514 R526 R523 | 8 | 2685631 | 907400 | basic | 0.0015 |  |
| C11463 | 0402WGF3162TCE | 0402WGF3162TCE | R105 | 1 | 132354 | 111900 | extended | 0.0014 |  |
| C14442 | CL05B102KB5NNNC | CL05B102KB5NNNC | C112 C318 C412 | 3 | 1429403 | 1364000 | extended | 0.0033 |  |
| C22276 | 0402WGF1504TCE | 0402WGF1504TCE | R106 R107 | 2 | 19960 | 9200 | extended | 0.0026 |  |
| C25741 | 0402WGF1003TCE | 0402WGF1003TCE | R108 R203 R205 R325 R329 R346 R412 R5... | 14 | 7593853 | 865600 | basic | 0.0013 | DNP |
| C25767 | 0402WGF2203TCE | 0402WGF2203TCE | R109 R202 | 2 | 442009 | 340300 | extended | 0.0013 |  |
| C7836 | SN74LVC1G17DBVR | SN74LVC1G17DBVR | U106 | 1 | 28423 | 25770 | extended | 0.1718 |  |
| C142539 | SIS443DN-T1-GE3 | SIS443DN-T1-GE3 | Q201 | 1 | 9284 | 8897 | extended | 1.3022 |  |
| C25790 | 0402WGF4703TCE | 0402WGF4703TCE | R201 | 1 | 166521 | 0 | extended | 0.0031 |  |
| C100042 | CC0603KRX7R9BB103 | CC0603KRX7R9BB103 | C201 | 1 | 2109801 | 1562000 | extended | 0.0051 |  |
| C13967 | CL21B474KBFNNNE | CL21B474KBFNNNE | C203 | 1 | 582197 | 204860 | basic | 0.0206 |  |
| C82045 | BSS138LT1G | BSS138LT1G | Q202 Q203 | 2 | 503308 | 503320 | extended | 0.0425 |  |
| C66503 | 0452005.MRL | 0452005.MRL | F201 | 1 | 12297 | 12295 | extended | 0.3049 |  |
| C160355 | S2P-VH(LF)(SN) | S2P-VH(LF)(SN) | J301 | 1 | 2149 | 2020 | extended | 0.1639 |  |
| C44479 | 0451010.MRL | 0451010.MRL | F301 | 1 | 23990 | 23990 | extended | 0.2385 |  |
| C151287 | SMCJ48CA | SMCJ48CA | D301 | 1 | 4127 | 4125 | extended | 0.2487 |  |
| C534364 | BSC070N10NS5 | BSC070N10NS5 | Q301 Q302 Q303 | 3 | 10265 | 8214 | extended | 0.5921 |  |
| C149504 | 0805W8F1003T5E | 0805W8F1003T5E | R301 | 1 | 2871886 | 1043000 | basic | 0.006 |  |
| C173429 | BZT52C12 | BZT52C12 | D302 | 1 | 291041 | 287400 | extended | 0.0163 |  |
| C576517 | GRM32EC72A106KE05L | GRM32EC72A106KE05L | C301 C302 C303 C304 C305 C306 C307 | 7 | 60718 | 0 | extended | 0.7479 |  |
| C728325 | PA2512FKF7T0R006E | PA2512FKF7T0R006E | R303 R322 | 2 | 6782 | 6782 | extended | 0.3805 |  |
| C86054 | GRM32ER72A225KA35L | GRM32ER72A225KA35L | C308 | 1 | 18456 | 12050 | extended | 0.2734 |  |
| C178571 | EEEFK2A330P | EEEFK2A330P | C343 | 1 | 213 | 84 | extended | 0.7135 |  |
| C25077 | 0402WGF100JTCE | 0402WGF100JTCE | R304 R320 R321 R323 R401 R409 R423 R424 | 8 | 2983438 | 530600 | basic | 0.0012 |  |
| C105526 | CL10B474KO8NNNC | CL10B474KO8NNNC | C309 C325 | 2 | 101630 | 82200 | extended | 0.0112 |  |
| C107059 | CC0603KRX7R0BB103 | CC0603KRX7R0BB103 | C310 C326 | 2 | 783465 | 669000 | extended | 0.0059 |  |
| C17512 | 0805W8F1963T5E | 0805W8F1963T5E | R305 | 1 | 4112 | 4100 | extended | 0.0032 |  |
| C25923 | 0402WGF8061TCE | 0402WGF8061TCE | R306 | 1 | 5 | 0 | extended | 0.0017 | **JLC stock <50** low (<200) |
| C17422 | 0805W8F1103T5E | 0805W8F1103T5E | R307 | 1 | 76472 | 49300 | extended | 0.0031 |  |
| C25872 | 0402WGF2152TCE | 0402WGF2152TCE | R308 | 1 | 300433 | 300400 | extended | 0.0012 |  |
| C17873 | 0805W8F9532T5E | 0805W8F9532T5E | R309 | 1 | 1415 | 1400 | extended | 0.0041 |  |
| C22065 | 0402WGF3481TCE | 0402WGF3481TCE | R310 | 1 | 31270 | 31200 | extended | 0.0013 |  |
| C270591 | 0402WGF5901TCE | 0402WGF5901TCE | R311 | 1 | 4929 | 4900 | extended | 0.0016 |  |
| C106858 | CC0603KRX7R8BB105 | CC0603KRX7R8BB105 | C311 C330 | 2 | 118585 | 49860 | extended | 0.0235 |  |
| C270651 | 0402WGF1181TCE | 0402WGF1181TCE | R312 | 1 | 30694 | 27600 | extended | 0.0007 |  |
| C3682882 | LT8491EUKJ#PBF | LT8491EUKJ#PBF | U301 | 1 | 1 | 1 | extended | 19.9311 | **JLC stock <50** low (<200) |
| C3911455 | XAL1510-153MED | XAL1510-153MED | L301 | 1 | 133 | 124 | extended | 13.5137 | low (<200) |
| C3039672 | BSC026N04LS | BSC026N04LS | Q304 Q305 | 2 | 25158 | 25158 | extended | 0.7069 |  |
| C185817 | RLM25FEER005 | RLM25FEER005 | R313 | 1 | 62927 | 62920 | extended | 0.053 |  |
| C22936 | 0603WAF100KT5E | 0603WAF100KT5E | R314 R317 | 2 | 627553 | 243700 | basic | 0.0031 |  |
| C21189 | 0603WAF0000T5E | 0603WAF0000T5E | R315 R316 | 2 | 20125855 | 10828200 | basic | 0.0022 |  |
| C5354735 | CMMR1U-02 TR PBFREE | CMMR1U-02 TR PBFREE | D303 D304 | 2 | 6013 | 6013 | extended | 0.5429 |  |
| C107674 | DFLS1100-7 | DFLS1100-7 | D305 D306 | 2 | 15571 | 15570 | extended | 0.3041 |  |
| C46193 | 25121WF120KT4E | 25121WF120KT4E | R318 | 1 | 2320 | 2320 | extended | 0.042 |  |
| C107203 | CC1206KRX7R0BB102 | CC1206KRX7R0BB102 | C314 | 1 | 59114 | 59000 | extended | 0.0443 |  |
| C26404 | CL05B332KB5NNNC | CL05B332KB5NNNC | C316 C317 C505 | 3 | 120691 | 11420 | extended | 0.0068 |  |
| C269281 | EEHZC1V470P | EEHZC1V470P | C324 | 1 | 6479 | 6340 | extended | 0.3592 |  |
| C23020 | 0603WAF390KT5E | 0603WAF390KT5E | R324 | 1 | 18882 | 18800 | extended | 0.0033 |  |
| C18185770 | TCC0603X7R475K100CT | TCC0603X7R475K100CT | C329 | 1 | 335638 | 322050 | extended | 0.0174 |  |
| C82079 | BSS84LT1G | BSS84LT1G | Q306 Q308 | 2 | 121688 | 121680 | extended | 0.046 |  |
| C20526 | MMBT3904 | MMBT3904(RANGE:100-300) | Q307 Q309 | 2 | 2847206 | 2371900 | basic | 0.0117 |  |
| C25875 | 0402WGF2612TCE | 0402WGF2612TCE | R326 R330 | 2 | 38589 | 38500 | extended | 0.0021 |  |
| C25764 | 0402WGF2003TCE | 0402WGF2003TCE | R327 R331 | 2 | 3805570 | 3031900 | basic | 0.0013 |  |
| C22859 | 0603WAF100JT5E | 0603WAF100JT5E | R328 | 1 | 6080590 | 1187120 | basic | 0.0021 |  |
| C91185 | CC0805KKX7R9BB105 | CC0805KKX7R9BB105 | C331 | 1 | 260720 | 180040 | extended | 0.0348 |  |
| C861262 | RT0603BRD07261KL | RT0603BRD07261KL | R332 | 1 | 4100 | 4100 | extended | 0.0537 |  |
| C19684079 | PTFR0603B2K43P9 | PTFR0603B2K43P9 | R333 | 1 | 3913 | 3910 | extended | 0.1168 |  |
| C5382621 | PTFR0603B22K1P9 | PTFR0603B22K1P9 | R334 | 1 | 4899 | 4895 | extended | 0.1145 |  |
| C861095 | RT0603BRD07121KL | RT0603BRD07121KL | R335 | 1 | 5525 | 5420 | extended | 0.0479 |  |
| C107100 | CC0603KRX7R9BB823 | CC0603KRX7R9BB823 | C332 | 1 | 239895 | 232400 | extended | 0.0103 |  |
| C5382615 | PTFR0603B22K6N9 | PTFR0603B22K6N9 | R336 | 1 | 2020 | 2020 | extended | 0.1634 |  |
| C25766 | 0402WGF2102TCE | 0402WGF2102TCE | R337 | 1 | 200170 | 200100 | extended | 0.0012 |  |
| C307436 | CL05B822KB5NNNC | CL05B822KB5NNNC | C333 | 1 | 29916 | 29900 | extended | 0.0266 |  |
| C62742 | 0402WGF9762TCE | 0402WGF9762TCE | R338 | 1 | 6111 | 6100 | extended | 0.0012 |  |
| C26974 | 0402WGF3242TCE | 0402WGF3242TCE | R339 | 1 | 17852 | 17800 | extended | 0.0017 |  |
| C25889 | 0402WGF3011TCE | 0402WGF3011TCE | R340 | 1 | 27896 | 27800 | extended | 0.0011 |  |
| C84705 | CL05B472KB5NNNC | CL05B472KB5NNNC | C334 | 1 | 134475 | 117900 | extended | 0.0044 |  |
| C270579 | 0402WGF8451TCE | 0402WGF8451TCE | R341 | 1 | 11195 | 10800 | extended | 0.0007 |  |
| C15195 | CL05B103KB5NNNC | CL05B103KB5NNNC | C335 | 1 | 5736358 | 1600000 | basic | 0.0039 |  |
| C307445 | CL05C221JB5NNNC | CL05C221JB5NNNC | C336 | 1 | 105221 | 99300 | extended | 0.0065 |  |
| C11425 | 0402WGF2493TCE | 0402WGF2493TCE | R342 | 1 | 6420 | 0 | extended | 0.0041 |  |
| C53398 | 0402WGF5362TCE | 0402WGF5362TCE | R343 | 1 | 6293 | 0 | extended | 0.0016 |  |
| C107098 | CC0603KRX7R9BB683 | CC0603KRX7R9BB683 | C338 | 1 | 431468 | 405600 | extended | 0.0035 |  |
| C161690 | BM02B-GHS-TBT(LF)(SN) | BM02B-GHS-TBT(LF)(SN) | J302 | 1 | 340 | 340 | extended | 0.1733 |  |
| C25859 | 0402WGF1822TCE | 0402WGF1822TCE | R344 | 1 | 40752 | 38900 | extended | 0.0012 |  |
| C96512 | ESD9B3.3ST5G | ESD9B3.3ST5G | D307 | 1 | 75219 | 68840 | extended | 0.0448 |  |
| C25744 | 0402WGF1002TCE | 0402WGF1002TCE | R347 R515 R521 R410 | 4 | 15803708 | 0 | basic | 0.0028 |  |
| C2677616 | TCA9801DGKR | TCA9801DGKR | U302 | 1 | 62 | 62 | extended | 1.2399 | low (<200) |
| C442493 | LM5176PWPR | LM5176PWPR | U401 | 1 | 5163 | 4994 | extended | 3.308 |  |
| C8598 | B5819W SL | B5819W SL | D401 | 1 | 939245 | 470560 | basic | 0.0263 |  |
| C1591 | CL10B104KB8NNNC | CL10B104KB8NNNC | C401 C417 | 2 | 3559117 | 1183200 | extended | 0.0075 |  |
| C4109 | 0402WGF2001TCE | 0402WGF2001TCE | R402 | 1 | 10691322 | 8529600 | basic | 0.0019 |  |
| C5137500 | FCC0603B224K500CT | FCC0603B224K500CT | C403 | 1 | 42900 | 41150 | extended | 0.0122 |  |
| C1546 | 0402CG101J500NT | 0402CG101J500NT | C404 | 1 | 2849532 | 655400 | basic | 0.003 |  |
| C109218 | BAS316,115 | BAS316,115 | D402 D403 | 2 | 188118 | 182900 | extended | 0.0138 |  |
| C21120 | CL10B224KA8NNNC | CL10B224KA8NNNC | C405 C406 C409 | 3 | 928353 | 268450 | basic | 0.0093 |  |
| C122548 | 0402WGF3322TCE | 0402WGF3322TCE | R403 | 1 | 653738 | 631000 | extended | 0.001 |  |
| C25925 | 0402WGF9312TCE | 0402WGF9312TCE | R405 | 1 | 8924 | 8700 | extended | 0.001 |  |
| C17168 | 0402WGF0000TCE | 0402WGF0000TCE | R406 R414 R415 R416 R417 | 5 | 10210347 | 1928300 | basic | 0.001 |  |
| C1532 | 0402B223K500NT | 0402B223K500NT | C407 | 1 | 562650 | 145000 | basic | 0.0049 | DNP |
| C501825 | 0402CG271J500NT | 0402CG271J500NT | C408 | 1 | 10307 | 10300 | extended | 0.0064 |  |
| C25916 | 0402WGF6491TCE | 0402WGF6491TCE | R407 | 1 | 87726 | 86600 | extended | 0.0014 |  |
| C507072 | 0402B333K500NT | 0402B333K500NT | C410 | 1 | 116513 | 108300 | extended | 0.0032 |  |
| C307452 | CL05C821JB5NNNC | CL05C821JB5NNNC | C411 | 1 | 13367 | 12200 | extended | 0.0227 |  |
| C26995 | 0402WGF1783TCE | 0402WGF1783TCE | R408 | 1 | 1980 | 1900 | extended | 0.0009 |  |
| C25777 | 0402WGF3163TCE | 0402WGF3163TCE | R411 | 1 | 13892 | 4200 | extended | 0.0026 |  |
| C26978 | 0402WGF4122TCE | 0402WGF4122TCE | R413 | 1 | 36481 | 28200 | extended | 0.0012 |  |
| C8545 | 2N7002 | 2N7002 | Q405 | 1 | 4156398 | 3565250 | basic | 0.0173 |  |
| C124205 | BAT54WS-7-F | BAT54WS-7-F | D404 | 1 | 101009 | 101005 | extended | 0.1117 |  |
| C138687 | CL32B106KBJNNNE | CL32B106KBJNNNE | C413 C414 C415 C416 C420 C421 C422 C4... | 10 | 143054 | 56981 | extended | 0.3271 |  |
| C188358 | 35SVPF82M | 35SVPF82M | C418 | 1 | 713 | 688 | extended | 1.6712 | DNP |
| C534356 | BSC059N04LS6 | BSC059N04LS6 | Q401 Q402 Q403 Q404 | 4 | 1773 | 1773 | extended | 0.6954 |  |
| C2041326 | SRP1265A-6R8M | SRP1265A-6R8M | L401 | 1 | 302 | 0 | extended | 1.1399 |  |
| C509727 | PMR100HZPFU10L0 | PMR100HZPFU10L0 | R404 | 1 | 2728 | 2720 | extended | 0.1075 |  |
| C25076 | 0402WGF1000TCE | 0402WGF1000TCE | R418 R419 R421 R422 R524 | 5 | 6061149 | 1453600 | basic | 0.0012 |  |
| C1567 | 0402CG470J500NT | 0402CG470J500NT | C419 | 1 | 489293 | 88100 | basic | 0.0044 |  |
| C509729 | PMR100HZPFU8L00 | PMR100HZPFU8L00 | R420 | 1 | 1968 | 1965 | extended | 0.3396 |  |
| C107070 | CC0603KRX7R8BB334 | CC0603KRX7R8BB334 | C426 | 1 | 63069 | 56100 | extended | 0.0155 |  |
| C136279 | 25SVPF100M | 25SVPF100M | C427 C428 | 2 | 800 | 411 | extended | 0.6938 |  |
| C307331 | CL05B104KB54PNC | CL05B104KB54PNC | C429 C430 | 2 | 20568537 | 858700 | basic | 0.009 |  |
| C19712567 | SCT1032T6.3A250V | SCT1032T6.3A250V | F401 | 1 | 2118 | 2100 | extended | 0.0934 |  |
| C587578 | 43045-0609 | 430450609 | J401 | 1 | 2843 | 2843 | extended | 1.0644 |  |
| C68977 | BAV23C | BAV23C | D501 | 1 | 15168 | 15160 | extended | 0.0284 |  |
| C17903 | 1206W4F100JT5E | 1206W4F100JT5E | R501 | 1 | 1127357 | 296100 | basic | 0.0049 |  |
| C55151 | CL32B225KCJSNNE | CL32B225KCJSNNE | C501 C502 | 2 | 17391 | 17391 | extended | 0.2574 |  |
| C113803 | CC0603KRX7R0BB104 | CC0603KRX7R0BB104 | C503 | 1 | 17190 | 2950 | extended | 0.0115 |  |
| C34154 | 0805W8F3304T5E | 0805W8F3304T5E | R502 | 1 | 10568 | 10500 | extended | 0.0042 |  |
| C27017 | 0402WGF7683TCE | 0402WGF7683TCE | R503 | 1 | 8218 | 8200 | extended | 0.0017 |  |
| C57105 | 0402WGF2052TCE | 0402WGF2052TCE | R504 | 1 | 28448 | 28400 | extended | 0.0011 |  |
| C5439798 | LM5169PDDAR | LM5169PDDAR | U502 | 1 | 0 | 0 | extended | 2.6585 | **JLC stock <50** **INSUFFICIENT** |
| C84703 | CL05B222KB5NNNC | CL05B222KB5NNNC | C504 | 1 | 97797 | 71750 | extended | 0.0068 |  |
| C54731 | SWPA4030S470MT | SWPA4030S470MT | L501 | 1 | 13071 | ERR | extended | 0.0584 |  |
| C17866 | 0805W8F9102T5E | 0805W8F9102T5E | R505 | 1 | 53389 | 53300 | extended | 0.0026 |  |
| C1572 | 0402CG560J500NT | 0402CG560J500NT | C506 | 1 | 483711 | 468700 | extended | 0.0021 |  |
| C27005 | 0402WGF3573TCE | 0402WGF3573TCE | R506 | 1 | 26052 | 26000 | extended | 0.0015 |  |
| C26997 | 0402WGF2053TCE | 0402WGF2053TCE | R507 | 1 | 14356 | 14300 | extended | 0.0005 |  |
| C95841 | CL21B106KOQNNNE | CL21B106KOQNNNE | C507 C508 | 2 | 149304 | 63320 | extended | 0.1057 |  |
| C432211 | STM32G031G8U6 | STM32G031G8U6 | U501 | 1 | 9882 | 9882 | extended | 1.194 |  |
| C76639 | C2012X7R1A475KT000N | C2012X7R1A475KT000N | C510 | 1 | 4669 | 4660 | extended | 0.0694 |  |
| C25900 | 0402WGF4701TCE | 0402WGF4701TCE | R508 R509 | 2 | 14104226 | 6503400 | basic | 0.002 |  |
| C10425 | SN74LVC1G17DCKR | SN74LVC1G17DCKR | U507 | 1 | 34050 | 33510 | extended | 0.0775 |  |
| C265421 | SM12B-GHS-TB(LF)(SN) | SM12B-GHS-TB(LF)(SN) | J501 | 1 | 10671 | 8679 | extended | 0.4871 |  |
| C2687966 | TCA9803DGKR | TCA9803DGKR | U503 | 1 | 5986 | 5934 | extended | 1.0169 |  |
| C49210445 | TCC0402X7R105K160AT | TCC0402X7R105K160AT | C513 C515 | 2 | 73160 | 70100 | extended | 0.0082 |  |
| C1849453 | SN74AXC4T774PWR | SN74AXC4T774PWR | U504 | 1 | 2942 | 1172 | extended | 1.2268 |  |
| C25879 | 0402WGF2201TCE | 0402WGF2201TCE | R518 | 1 | 3556709 | 1786800 | basic | 0.0011 |  |
| C15741 | SN74LVC2T45DCUR | SN74LVC2T45DCUR | U505 | 1 | 95964 | 92630 | extended | 0.2142 |  |
| C7830 | SN74LVC1G07DCKR | SN74LVC1G07DCKR | U506 | 1 | 23628 | 22800 | extended | 0.26 |  |
| C20797 | SMD1206P005TF | SMD1206P005TF | F501 | 1 | 142830 | 140500 | extended | 0.075 |  |
| C160404 | SM04B-SRSS-TB(LF)(SN) | SM04B-SRSS-TB(LF)(SN) | J504 | 1 | 59724 | 48300 | extended | 0.2152 |  |
| C7519 | USBLC6-2SC6 | USBLC6-2SC6 | U510 | 1 | 30188 | 28715 | extended | 0.18 |  |
| C265094 | S02B-PASK-2(LF)(SN) | S02B-PASK-2(LF)(SN) | J502 | 1 | 3563 | 3560 | extended | 0.1335 |  |
| C20917 | AO3400A | AO3400A | Q501 | 1 | 914631 | 356475 | basic | 0.0891 |  |

---

## Items I could NOT verify

1. **Exact panel Voc for US-L02M100-B-1.** The 2025 snapshot of the B-1 page says 24.5 V; the CA "L02M100-B-1" page snippet and the current US page say 22.7 V. ECO-WORTHY's site returned HTTP 429 and 404 to direct fetches. Read the label on the actual panels.
2. **PCM recovery details.** The datasheet says "Auto Release" for OC and short circuit, but gives no release condition or timing. Over-discharge release is 2.3 V per cell, about the same as detect, so it is unclear whether charging is needed. No vendor statement on **parallel connection** of packs.
3. **Recommended charge current for pack 266.** None is stated. The cell sheet says standard 0.2C; the pack page shows only a 3 A charger example.
4. **Starlink Mini peak and inrush power** and the **barrel ID**: the official drawing says 2.5 mm, third-party sources say 2.1 mm. starlink.com support pages are JavaScript-only and returned no text.
5. **Witty Pi 5 I2C pull-ups on the Pi-side SDA/SCL.** Not in the manual, and no schematic is published.
6. **Pimoroni NVMe Base current limit.** No figure on the product page.
7. **Pi 5 typical and load power** are from Geerling's measurements, not an official Raspberry Pi spec. The official docs give only 800 mA bare-board active current.
8. **Samsung 980 power** is from a third-party mirror of the Samsung datasheet; samsung.com was not fetched.
9. **Alternates in section 8** (LM5169PQDDARQ1, the R306 substitutes) are stock-checked only. Pin compatibility and specs are not verified.
