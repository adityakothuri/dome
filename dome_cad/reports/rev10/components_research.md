# Dome A rev 10: component datasheet research

Researched 6 Nov 2026 for the TEDxBoston build (parts must be in the US by about 18 Nov 2026). Every number has a source link. **ESTIMATE** marks a number that could not be sourced, with the reason. Retailer figures are marked as retailer figures. Prices and stock are snapshots from the date of research and change daily.

Sources fetched directly (PDF text extracted, not just search snippets): Raspberry Pi 5 mechanical drawing and product brief, Active Cooler product brief, Witty Pi 5 user manual, Genasun GV-5-MOD specification, Mean Well RSD-60 / DDR-60 / SD-50 specs, Starlink Mini spec sheets (Network Innovations, GoMomentum QSG), Anderson Powerpole catalogue, BatterySpace product pages.

---

## 1. Raspberry Pi 5 (8 GB)

| Item | Value | Source |
| --- | --- | --- |
| Board L x W | 85 x 56 mm | [RPi 5 mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf) |
| Mounting holes | 4 holes, 58 x 49 mm pattern, 3.5 mm from the left and bottom edges; drawing calls out Ø2.7 holes (M2.5) with 6 mm keep-out pads | same drawing |
| Port overhang | RJ45 / USB stack sticks out 3 mm past the 85 mm board edge | same drawing (side view) |
| Height of tallest part (RJ45 / USB 3 stack) above board | **ESTIMATE about 16 mm.** The official drawing gives no heights. Measure the official STEP (below) or a physical board | none official |
| Board-edge ports | USB-C power and 2 x micro-HDMI on the long bottom edge (centres 11.2, 25.8, 39.2 mm from the left edge); 2 x USB 3, 2 x USB 2, RJ45 on the right short edge; 40-pin header along the top long edge | same drawing |
| Official STEP | "RaspberryPi5-step" ZIP on the Raspberry Pi Product Information Portal, Raspberry Pi 5 category | [pip.raspberrypi.com cat. 892](https://pip.raspberrypi.com/categories/892-raspberry-pi-5) |
| Power input | 5 V / 5 A over USB-C with PD | [RPi 5 product brief (Nov 2026)](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-product-brief.pdf) |
| Idle power (measured) | 8 GB (C1 stepping): **3.2 W**; 4 GB C1: 3.3 W; 2 GB D0: 2.4 W | [Jeff Geerling, Dec 2024](https://www.jeffgeerling.com/blog/2024/new-2gb-pi-5-has-33-smaller-die-30-idle-power-savings/) |
| Sustained load (stress-ng, measured) | 8 GB: **9.8 W**; 2 GB D0: 8.9 W | same |
| Other measured figures | about 3.0 W idle headless; up to 8.8 W full load (third-party blog, lower confidence) | [raspberry.tips](https://raspberry.tips/en/faq/raspberry-pi-power-consumption-update-2026-all-models-compared) |
| Heat dissipated | equal to board input power (about 3 to 10 W), not counting USB peripherals; NVMe adds its own (section 2) | derived |
| Throttle temps | soft throttling from **80 °C**, harder at **85 °C** (clock drops 2.4 to 1.5 GHz) | [Raspberry Pi blog, "Heating and cooling Raspberry Pi 5"](https://www.raspberrypi.com/news/heating-and-cooling-raspberry-pi-5/) |
| Uncooled behaviour | about 65 °C idle; climbs to just above 85 °C under sustained load and stays throttled (open bench) | same |
| Operating temp | 0 to 70 °C ambient | product brief |
| Mass | **ESTIMATE about 46 g** (commonly quoted, no official figure found) | none official |
| List price | 8 GB **$175** (product brief published Nov 2026). 16 GB $385, 4 GB $110 | product brief |

Note: newer 8 GB boards may ship with the D0 stepping (lower idle). Geerling measured C1 for 8 GB.

## 2. Pimoroni NVMe Base (PIM699) and a 2 TB 2280 SSD

| Item | Value | Source |
| --- | --- | --- |
| Board size | 87.5 x 56 mm (retailer figure) | [Botland PIM699](https://botland.store/raspberry-pi-5-gpio-extensions-and-hat/24391-nvme-base-expansion-board-for-raspberry-pi-5-pimoroni-pim699-769894024881.html) |
| Mounting | under the Pi on **4 x 7 mm M2.5 standoffs**; long bolts supplied for pass-through mounting with a HAT on top | [Core Electronics kit list](https://core-electronics.com.au/catalog/product/view/sku/PIM699) |
| SSD sizes | M-key 2230 to **2280** (2280 fits) | Core Electronics, [Best Buy listing](https://www.bestbuy.com/product/pimoroni-pim699-raspberry-pi-5-m-2-hat-nvme-base-pcie-extension-board-m-2-2230-to-2280-supported/J3J292TRZ8) |
| Stack height (Pi + Base) | **ESTIMATE about 7 mm + 1.6 mm PCB + SSD under the Base.** The Base hangs below the Pi, so the drive faces down. Pimoroni's drawing PNG / STEP is linked from its product page but the page could not be fetched (rate limited) | [Pimoroni product page](https://shop.pimoroni.com/products/nvme-base) |
| Connection | PCIe FFC to the Pi 5 PCIe connector; leaves the 40-pin header free, so a HAT (Witty Pi) can sit on top | Core Electronics kit list |
| Price | $29.95 (Best Buy US); about $16 at Micro Center (ambiguous listing) | Best Buy, [Micro Center](https://www.microcenter.com/quickview/677106/pimoroni-nvme-base-for-pi-5) |
| Firmware | Pi 5 bootloader 2023-12-06 or newer; PCIe Gen 3 is experimental (`dtparam=pciex1_gen=3`) | Pimoroni via [Pi Hut listing](https://thepihut.com/collections/raspberry-pi-hats/products/nvme-base-for-raspberry-pi-5-nvme-base) |
| Compatibility | Pimoroni lists WD Black SN770 as tested ("worked fine, YMMV") but warns other WD drives with SanDisk controllers give variable results; Crucial P3 listed as working; Samsung 970 EVO Plus and some 980 sizes flagged as problem drives | same, [Pimoroni forum](https://forums.pimoroni.com/t/rpi5-does-not-recognize-my-ssd-nvme-base/24101) |

| 2 TB 2280 SSD | Value | Source |
| --- | --- | --- |
| Samsung 990 EVO Plus 2 TB (MZ-V9S2T0) | active avg read 4.6 W, write 4.2 W; idle 60 mW (PS3), 5 mW (L1.2); 80.15 x 22.15 x 2.38 mm, 9 g | [Samsung 990 EVO Plus datasheet (Farnell)](https://www.farnell.com/datasheets/4411543.pdf), [KitGuru review](https://www.kitguru.net/components/ssd-drives/simon-crisp/samsung-ssd-990-evo-plus-2tb-ssd-review/all/1) |
| WD Black SN770 2 TB | max about 5 W (SmartHDD) / 5.4 W (Alza); sleep 3.3 mW; no official idle figure found | [SmartHDD](https://smarthdd.com/database/WD_BLACK-SN770-2TB/731100WD), [Alza](https://www.alza.cz/EN/wd-black-sn770-nvme-2tb-d6994487.htm) |
| On a Pi 5 | the Pi's single Gen 2 lane caps throughput, so real draw will sit well under these desktop figures. **ESTIMATE 1 to 3 W active** (no measured Pi 5 figure found) | none |

## 3. UUGear Witty Pi 5 HAT+

| Item | Value | Source |
| --- | --- | --- |
| Size | **65 x 56 x 19 mm**, 28 g (board only) | [Witty Pi 5 user manual](https://www.uugear.com/doc/WittyPi5_UserManual.pdf), [UUGear product page](https://www.uugear.com/product/witty-pi-5/) |
| Mounting | HAT+ footprint; 4 x **M2.5 x 11 mm** copper standoffs and 8 screws supplied; plugs on with a 2x20 stacking header | manual sections 3 and 5 |
| Input | **VIN 6 to 30 V DC** on a **KF350-2P screw terminal** (3.5 mm pitch; not XH); or 5 V on USB-C (VUSB). The two inputs are OR-ed through ideal diodes | manual section 2 |
| Output to Pi | **up to 5 A** at 5 V (Mode 1 Power HAT+), via TPS54540 buck | manual section 2 |
| Quiescent | about 0.7 mA board alone in hibernation (USB 5 V, firmware 1.5+); 2.5 to 3 mA total with a Pi attached (I2C leakage). Earlier listings said ~8 mA | manual; [Pi Hut](https://thepihut.com/collections/uugear/products/witty-pi-5-hat-real-time-clock-and-power-management-for-raspberry-pi), [CNX](https://www.cnx-software.com/2026/01/19/witty-pi-5-hat-a-raspberry-pi-rp2350-based-power-scheduler-with-time-temperature-and-voltage-based-triggers/) |
| Converter efficiency | not stated by UUGear. **ESTIMATE about 90 %** at 12.8 V in, 5 V 2 A out (typical TPS54540 class). Loss about 1 W at a 10 W Pi load | none |
| Extra features | RP2350 MCU, RX8025T RTC (CR2032 holder), TMP112 temperature sensor, VIN voltage monitoring with low-voltage shutdown, I-OUT monitoring | manual |
| Operating range | -30 to 80 °C, 0 to 80 % RH non-condensing | manual |
| Stacking with NVMe Base | compatible in principle: the NVMe Base mounts **under** the Pi on the PCIe FFC and leaves the 40-pin header free; the Witty Pi goes **on top**. Neither UUGear nor Pimoroni mentions the other. Power the Pi only through the Witty Pi | inference from both kit lists |
| Active Cooler under it | **no**: 11 mm standoffs vs the cooler's 13.7 mm height (section 12) | derived |
| Price | €39 (UUGear); $59.95 (Adafruit #6449) | UUGear, [Adafruit](https://adafruit.com/product/6449) |
| STEP | [uugear.com/repo/WittyPi5/WittyPi5.step](https://www.uugear.com/repo/WittyPi5/WittyPi5.step) | UUGear product page |

## 4. BatterySpace 12.8 V 6.6 Ah LiFePO4 pack (16 A, UN38.3 passed)

The matching listing is "LiFePO4 26650 Battery: 12.8V 6.6Ah (84Wh, 16A rate, 26650-3300) - UN38.3 Passed", sold under Dive Light Batteries. It is the only 6.6 Ah 16 A listing that is 140 x 56 x 65. The other 16 A 6.6 Ah listings (aluminium box, CMB, offset) are a different size and **not** UN38.3 tested.

| Item | Value | Source |
| --- | --- | --- |
| Cells | 8 x LFP-26650-3300, 4S2P | [BatterySpace listing](https://www.batteryspace.com/12.8V-6.6Ah-84Wh-16A-rate-for-Diving-light.aspx) |
| Size | **140 x 56 x 65 mm** | same |
| Mass | **816 g** | same |
| Voltage | 12.8 V nominal, 14.6 V peak, 9.2 V cut-off | same |
| Capacity | 6.6 Ah, 84.48 Wh | same |
| Max discharge | 16 A (PCM limit; "load should be less than 147.2 W") | same |
| PCM trips | overcharge > 15.6 V, over-discharge < 9.2 V, over-current > 16 A, short | same |
| Max charge current | 6.6 A | same |
| Temperatures | charge 0 to 45 °C, discharge -20 to 60 °C, storage -10 to 35 °C | same |
| Leads (options) | LFP-4S2P-14A: 6" 18 AWG open wires; CU-J394: 12" 14 AWG open leads; **LFP-4S2P-14A-V1: 6" 14 AWG with Anderson connector** | same |
| UN38.3 | passed (stated in the title) | same |
| Price / lead time | $109.02 to $120.69; **5 to 10 business days** | same |

Note: the option part number reads "-14A", but the listing says 16 A everywhere else. Ask which PCM is fitted.

## 5. BME688 breakouts

| Item | Pimoroni PIM575 | Adafruit #5046 | Source |
| --- | --- | --- | --- |
| Size | about 19 x 19 x 5 mm including the connector (retailer figure) | **25.5 x 17.6 x 4.6 mm**, 1.7 g | [Pimoroni](https://shop.pimoroni.com/products/bme688-breakout), [RobotShop](https://www.robotshop.com/products/bme688-4-in-1-air-quality-breakout-gas-temperature-pressure-humidity), [Adafruit 5046](https://www.adafruit.com/product/5046) |
| Holes | **ESTIMATE**: Pimoroni Breakout Garden boards have one or two mounting holes; size not found | not given on the product page | none |
| Connectors | Qw/ST (JST-SH 4-pin) plus a 0.1" header | 2 x STEMMA QT plus a 0.1" header | same |
| Supply | 3.3 V (works with 5 V hosts on Pimoroni; **ESTIMATE**, check) | 3.3 V regulator and level shifting, 3.3 or 5 V hosts | Adafruit |
| Price | about $15 (**ESTIMATE**, Pimoroni page rate limited) | $19.95, in stock | Adafruit |

| BME688 sensor (Bosch) | Value | Source |
| --- | --- | --- |
| Sleep current | 0.15 µA typ | [Bosch BME688 datasheet](https://cdn.sparkfun.com/assets/0/a/b/6/7/BME688_Datasheet.pdf) |
| Heater | 9 to 13 mA (12 typ) at 320 °C target; 15 to 18 mA peak in the first ms | same |
| T/H/P only | 2.1 to 3.7 µA at 1 Hz; gas ULP mode 90 µA; LP mode 0.9 mA | same |
| Self-heating | heater duty raises the local temperature. Use the BSEC library's compensation, or read T/H before the gas phase. Adafruit recommends a 48 h burn-in, then 30 min warm-up per use | Adafruit 5046 |
| Power | negligible (well under 0.05 W even at full heater duty) | derived |

## 6. MIKROE Relay 3 Click vs Relay Click

| Item | Relay 3 Click (MIKROE-3357) | Relay Click (MIKROE-1370) | Source |
| --- | --- | --- | --- |
| Relays | 2 x **Songle SRD-05VDC-SL-C**, SPDT, electromechanical (not solid-state) | 2 x **Omron G6D-1A-ASI 5DC**, SPST-NO, electromechanical | [SparkFun (retired)](https://www.sparkfun.com/products/19858), [Digi-Key MIKROE-3357](https://www.digikey.com/en/products/detail/mikroelektronika/MIKROE-3357/9921755); [Pakronics 1370](https://www.pakronics.com.au/products/relay-click-mikroe-1370) |
| Board load rating | up to **28 V DC / 7 A** (MIKROE copy on SparkFun and Mouser); screw terminals **6 A** (South African distributor) | **5 A at 30 V DC** / 250 V AC | SparkFun, [Mouser](https://www.mouser.com/new/mikroe/mikroelektronika-mikroe-3357-click/), [Dizzy](https://classic.dizzy.co.za/store.asp?item=1355); [RS 8209858](https://uk.rs-online.com/web/p/products/8209858) |
| Relay datasheet rating | SRD-05VDC-SL-C: 10 A 28-30 V DC per Songle-sourced listings (15 A in LCSC listings; conflicting) | not fetched | [LCSC C35449](https://lcsc.com/product-detail/Power-Relays_Ningbo-Songle-Relay-SRD-05VDC-SL-C_C35449.html), [Scribd copy](https://www.scribd.com/document/338945224/SRD-05VDC-SL-C-Datasheet-pdf) |
| Control | GPIO: RST pin = relay 1 (RE1), CS pin = relay 2 (RE2), each through a MOSFET | GPIO: PWM pin = RL1, CS pin = RL2 | SparkFun; Pakronics |
| Supply / coil | 5 V only; about **0.4 W per energised coil** (about 80 mA at 5 V) | 5 V only | Dizzy, SparkFun |
| Board size | 57.15 x 25.4 mm (mikroBUS L size). Holes: **ESTIMATE**, standard click boards have two corner holes; size not sourced | **ESTIMATE** 42.9 x 25.4 mm (M size); not sourced | Dizzy |
| Status | discontinued at RS and SparkFun; Digi-Key region pages show Active | | RS, SparkFun, Digi-Key |

**Can it switch the Starlink feed?** Yes on paper. 1.7 A at 24 V and 3.3 A at 12.8 V are both under the 6 A terminal limit and the 7 A / 28 V DC board rating, with margin. Caveats: it is electromechanical, so holding it on costs about 0.4 W around the clock while Starlink runs, which is a lot next to a 3 W Pi idle. The relay is not sealed (a humidity risk). Switch on the low-current side if possible (the boost converter's input at 12.8 V draws more current than its 24 V output, so switching the 24 V side halves the current). Relay Click (5 A, 30 V DC) also covers both cases. A high-side MOSFET load switch on the custom PCB has no holding cost and is the better field choice.

## 7. Genasun / Sunforge GV-5-MOD-LFP

| Item | Value | Source |
| --- | --- | --- |
| Size | **83.2 x 48.8 x 12.2 mm** (3.275 x 1.880 x 0.480 in) in the spec; the datasheet table says 8.32 x 4.78 x 1.22 cm. **Conflict:** 1.88 in = 47.8 mm, so 47.8 is right and 48.8 is a typo | [GV-5-MOD Specification](https://cdn.shopify.com/s/files/1/0062/2959/0114/files/GV-5-MOD_Specification.pdf), [GV-5-MOD datasheet 2018](https://cdn.shopify.com/s/files/1/0062/2959/0114/files/GV-5-MOD_Datasheet-2018.pdf) |
| Mass | about 28 g | spec |
| Connector | Sullins **SBH11-NBPC-D12-SM-BK**, 24-pin 2x12 shrouded polarised header, 0.100" pitch, gold. Mates: SFH11-PBPC-D12-ST-BK (PCB TH), SFH210-PPPC-D12-ID-BK (IDC ribbon) | spec |
| Mounting | support the far end at the mated connector height, about **12.7 mm** (0.5"). Two holes: **3.18 mm and 2.29 mm** dia (the spec prints 0.125" next to 2.29 mm, which do not match), with a 5 mm keep-out radius round each (Keystone 9022 / 9067 spacers) | spec |
| Pinout | 1 red LED out, 2 green LED out, 3-6 load +, 7 charge-profile select, 8 LED function, 9-12 load -, 13-16 battery -, 17-20 battery + **and** panel +, 21-24 panel - | spec |
| **4S LFP needs pin 7 tied to load -** | for GV-5-MOD-LFP the **default profile is 3S (CV 10.7 V)**; the **secondary profile is 4S (CV 14.2 V)**, selected by tying pin 7 to load - (pins 9-12). Left floating, it will charge a 4S pack only to 10.7 V | spec table |
| PV input | 0 to **27 V max**; recommended max panel Voc at STC **22 V**; max Isc 5 A; rated panel power 50 W (3S) / **65 W (4S)** | spec table |
| Charge | 5 A rated output, CC/CV, CV 14.2 V (4S) | spec table |
| Load output | 5 A continuous, 10 A peak, MOSFET-switched with LVD; 4S LVD / reconnect **11.0 / 12.0 V**. Above 5 A, wire loads straight to the battery | spec |
| Efficiency | 96 to 99.85 % typ (4S LFP); MPPT tracking 99+ %, 15 Hz | spec table |
| Self-consumption | 150 µA operating, 125 µA standby | spec table |
| Temp | -40 to 85 °C; full power to 45 °C ambient (16 V in, 13 V out), current limited above | spec |
| Fuse | battery fused at the battery, 10 A or less | spec |
| Price / stock | Digi-Key lists the sibling GV-5-MOD-PB at **$80.00** (ships from Sunforge, about 2 days). No Digi-Key LFP page was found; Sunforge's own store lists "5 A PCB module, dual firmware CC/CV LFP 10.7 V / 14.2 V" as in stock | [Digi-Key GV-5-MOD-PB](https://www.digikey.com.mx/en/products/detail/genasun/GV-5-MOD-PB-MPPT/13884035), [Build The Power (Sunforge)](https://buildthepower.com/products/5-a-pcb-module-5-a-lvd-load-output-dual-firmware-cc-cv-lfp-10-7-v-for-3s-lifepo4-or-14-2-v-for-4s-lifepo4) |
| 3D model | the spec refers to "GV-5-MOD mechanical drawings and solid models"; no direct link found | spec |

## 8. Starlink Mini power, and the 12 V to 24 V boost

### Starlink Mini (official spec sheet, as reproduced by resellers)

| Item | Value | Source |
| --- | --- | --- |
| Input rating | **12 to 48 V DC, 60 W** | [GoMomentum Mini QSG](https://university.gomomentum.com/wp-content/uploads/2025/06/Starlink-Mini-Kit-Specifications-QSG.pdf), [Network Innovations sheet](https://www.networkinnovations.com/hubfs/docs/product/starlink/NI-Starlink-Mini.pdf) |
| USB-C PD | 100 W, 20 V / 5 A minimum (with Starlink's USB-C to barrel cable) | same |
| Average power | **25 to 40 W** | same |
| Peak | 60 W (rating). Third parties: "27 W typical, 60 W max" (Powertec sheet); "up to 75 W at start-up or snow melt" (US Mobile, unofficial) | [Powertec](https://portal.powertec.com.au/print/pdf/node/263), [US Mobile](https://www.usmobile.com/blog/starlink-mini/) |
| DC plug | Starlink cable drawing: plug body **13.3 mm OD x 34.45 mm**, contact **5.5 x 2.5 mm**. **Conflict:** several vendors say 5.5 x 2.1 mm. Use Starlink's own cable | GoMomentum QSG p.7; [Trio](https://www.trioflatmount.com/collections/starlink-mini-products/products/mini12vpowercable) |
| Mass | 1.10 kg; 1.16 kg with kickstand; 1.53 kg with kickstand and 15 m cable | QSG |
| Size | 298.5 x 259 x 38.5 mm | QSG |
| Environment | IP67 Type 4 with the DC cable and Starlink plug fitted (not with a standard RJ45); -30 to 50 °C | QSG |
| Note | the 12 V lower limit sits inside the battery's 10 to 14.6 V range, so the dish can drop out on a low pack. A boost to 24 V keeps it in range and quarters the I²R loss in the lead (vendor: "difficult to use at 12 V due to voltage drop") | Trio |

At 24 V: 25 to 40 W average is **1.0 to 1.7 A**; 60 W peak is 2.5 A. Battery side at 12.8 V and 90 %: **2.2 to 3.5 A** average, 5.2 A peak (6.7 A peak at 10 V).

### Boost options (all must run from 10 to 14.6 V in)

| Option | In range | Out | Rating | Efficiency | Size / mass | Enable | Price / stock | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Mean Well RSD-60G-24** (railway, semi-potted, isolated) | **9 to 36 V** (UVLO on 8.3 V, off 6.3 V) | 24 V ±2 %, adj. none | **60 W / 2.5 A**, 100 % load across the input range (only the 5 V model derates); 105 to 135 % OLP | **90 % typ** (at 24 V in); a 9 V curve is plotted but not tabulated | **128 x 60 x 25 mm**, 0.29 kg (packed) | **no remote on/off**: switch its input | Digi-Key **$42.60** (1 pc), stock varied (139 to 424 on regional pages; Future: 0, 17 wk; e-Sonic 45) | [RSD-60 spec](https://www.meanwell.com/Upload/PDF/RSD-60/RSD-60-SPEC.PDF), [Digi-Key](https://www.digikey.com/en/products/detail/mean-well-usa-inc/RSD-60G-24/7706259), [e-Sonic](https://www.e-sonic.com/en/mean-well/rsd60g24-49702986.html) |
| Mean Well DDR-60G-24 (DIN rail) | 9 to 36 V | 24 V (21.6 to 28 adj.) | 60 W, but **derates to 85 % (51 W) at ≤ 18 V in** | 91 % typ | 52.5 x 90 x 54.5 mm, 216 g | no | not checked | [DDR-60 spec](https://www.meanwell.com/Upload/PDF/DDR-60/DDR-60-SPEC.PDF) |
| Mean Well SD-50A-24 | 9.2 to 18 V | 24 V (23 to 30 adj.) | 50.4 W (too small for a 60 W peak) | 74 % | 159 x 97 x 38 mm, 0.43 kg | no | not checked | [SD-50 spec](https://www.meanwell.com/Upload/PDF/SD-50/SD-50-SPEC.PDF) |
| Pololu U3V50F24 (bare board) | 2.9 to 24 V | 24 V | **5 A input max** (about 55 W out at 12 V, less at 10 V); thermally limited, no continuous figure | 80 to 95 % (family) | **15 x 48 x 10.4 mm, 7.5 g** | **yes, EN pin** (< 1 mA off) | $31.95, "Rationed" | [Pololu 2569 specs](https://www.pololu.com/product/2569/specs) |
| Generic IP67 potted 12 to 24 V 5 A (unbranded, sold as "LYMCY", etc.) | 10 to 22 V (varies by seller: 8-16, 10-16, 10-22, 9-20) | 24 V | 120 W / 5 A claimed | 93 to 97 % claimed | about **74 x 74 x 32 mm, about 100 g**, 5 mm mounting holes | no | cheap, Amazon / Newegg, days | [Zaitronics](https://zaitronics.com.au/products/12v-to-24v-5a-dc-dc-boost-converter-voltage-booster-module-ip67), [Newegg](https://www.newegg.com/lymcy-12t24-5a/p/2VH-010E-000Y7) (retailer claims only) |

Heat at 30 W out: RSD-60G-24 about 3.3 W (90 %); generic module about 1.5 to 2.5 W if its claims are true; Pololu about 2 to 4 W on a 7.5 g board (it will run hot inside a sealed box).

No Pololu U3V70 variant reaches 24 V (the family tops out at 20 V adjustable). [Pololu U3V70x](https://www.pololu.com/category/243/u3v70x-step-up-voltage-regulators)

## 9. AudioMoth and the USB-C bulkhead

| Item | Value | Source |
| --- | --- | --- |
| AudioMoth size | 58 x 48 x 15 mm, 3 x AA | [Open Acoustic Devices](https://www.openacousticdevices.info/audiomoth) |
| USB connector | **micro-USB (USB micro-B)** | [RFCx FAQ](https://help.rfcx.org/devices/field-recorders/faq/), [ECO²SCAPE handbook](https://cle.geo.tu-dresden.de/wp-content/uploads/2024/09/ECO²SCAPE_AudioMoth_handbook_english.pdf) |
| USB power | the AudioMoth **USB Microphone** variant runs on USB power alone (no batteries), streams audio to Windows / Mac / Linux incl. Raspberry Pi; no SD card | [GroupGets AudioMoth USB Microphone](https://groupgets.com/products/audiomoth-usb-microphone) |
| Current draw | **ESTIMATE about 10 to 30 mA** (well under 0.2 W). No official figure found; the config app computes energy per schedule | none |
| Mass | **ESTIMATE**: not published | none |

So the cable from A to the AudioMoth is USB-C (bulkhead) to micro-B, not USB-C to USB-C.

| 12 mm-class IP67 USB-C bulkhead | Value | Source |
| --- | --- | --- |
| Amphenol LTW UC-00PMFY-SC7001 | USB 3.1 Type-C receptacle, front-fastened, threaded, IP67 unmated, -40 to 85 °C, FPC termination. Thread size and behind-panel depth not in the fetched text: **ESTIMATE about 20 to 25 mm behind the panel** with the FPC | [Digi-Key](https://www.digikey.ca/en/products/detail/amphenol-ltw/UC-00PMFY-SC7001/9561519), [e-Sonic](https://www.e-sonic.com/en/amphenol-ltw/uc00pmfysc7001-55029673.html) |
| Bulgin PX0472/C/C (400 series) | IP67 / IP68, single-hole front mount with rear nut | [TME datasheet](https://www.tme.eu/Document/4f740ff2f31f5c81d82d65c9826204bc/PX0472CC.pdf) |
| Amphenol ICC MUSBRM5CB30 | IP67, flange mount, zinc shell, -40 to 105 °C, 1500 cycles | [Digi-Key](https://www.digikey.com.br/en/products/detail/amphenol-cs-commercial-products/MUSBRM5CB30/28254682) |

## 10. Anderson Powerpole PP15/45

| Item | Value | Source |
| --- | --- | --- |
| Housing front | **7.9 x 7.9 mm** (0.31 in) | [Anderson Powerpole catalogue (Wagner copy)](https://www.wagneronline.com.au/attachments/Datasheets/Anderson-PP.pdf) |
| Housing length | **24.6 mm** (0.97 in) per housing | same |
| Mated pair length | **41.2 mm** (1.62 in), so the halves overlap 2 x 24.6 - 41.2 = **8.0 mm** (matches P1's 8.0 mm engagement). The 8.4 mm figure is the dovetail side dimension. One RS copy prints 26.6 mm for the housing (conflict; 0.97 in = 24.6 mm) | same; [RS copy](https://nonprod.docs.rs-online.com/441d/0900766b8009935e.pdf) |
| Rating | 0 to 55 A per pole (UL), 600 V, depends on wire gauge and contact | same |
| Contacts | 15 A class: 20-16 AWG (262G1 / 269G2); 30 A class: 16-12 AWG (261G1 / 1331); 45 A class: 14-10 AWG (261G2). Tin: 1,500 mating cycles; silver for hot-plug | same |
| Housings | 1327 (red), 1327G6 (black) standard; 1327FP finger-proof (finger-proof and standard do not mate) | same |
| For 14 AWG | use **30 A contacts (1331 / 261G1, 16-12 AWG)** or 45 A (261G2, 14-10 AWG) | same |

## 11. Small parts

| Part | Value | Source |
| --- | --- | --- |
| Inline ATO/ATC holder: Littelfuse FHAC0001ZXJ | 20 A, 32 V, splash-waterproof with cover, **16 AWG** leads (not 14 AWG). Body about 19.1 x 5.1 x 18.8 mm (sibling listing; check) | [Farnell](https://ie.farnell.com/littelfuse/fhac0001zxj/fuse-holder-20a-32v-wire-leaded/dp/2762072), [Digi-Key](https://www.digikey.com/en/products/detail/littelfuse-commercial-vehicle-products/FHAC0001ZXJ/2004062) |
| 14 AWG inline holder | **ESTIMATE**: buy a 14 AWG / 30 A sealed ATC holder (many generic). Not sourced from a manufacturer | none |
| 2-way blade fuse block | **ESTIMATE**: not sourced (no 2-way ATO block datasheet found in time). A PCB-mount ATO clip pair (e.g. Keystone 3557-2) is an alternative | none |
| M12 breather vent: Amphenol LTW VENT-PS1YBK-N8001 | M12 x 1.5, with nut, ePTFE membrane, > 1000 ml/min at 7 kPa, IP69K (listing). Sibling NBK (no nut): 15.8 mm long, IP68, -40 to 125 °C | [Master Electronics](https://masterelectronics.com/en/amphenol-ltw/ventps1ybkn8001-49995419.html), [Digi-Key](https://www.digikey.com/en/products/detail/amphenol-ltw/VENT-PS1YBK-N8001/7898285) |
| M12 cable gland: Lapp SKINTOP MS-M 12x1.5 (53112000) | clamps 3 to 7 mm (some listings 3.5 to 7), 16 mm A/F, about 26.5 mm long, IP68 / IP69, -40 to 100 °C, nickel-plated brass | [Bürklin 53112000](https://www.buerklin.com/en/p/lapp/cable-glands/53112000/12H6850/), [Lapp](https://e.lapp.com/in/p/brass-cable-glands/skintop-ms-m-xl-12x1-5-53112005) |
| 12 mm IP67 vandal switch with LED | CIT FH series: 12 mm, momentary **IP67**, latching only **IP60**. APEM IP series 12 mm, IP67, momentary. TE Alcoswitch 12 mm, IP67, 100 mA at 24 V DC. Bulgin MAV0120 12 mm IP67 momentary, ring LED 12 V. Behind-panel depth: **ESTIMATE about 20 to 25 mm** with solder tabs (not read from a drawing) | [CIT FH](https://citrelay.com/view_switch.php?series=FH), [Bulgin MAV0120](https://www.bulgin.com/us/products/stainless-steel-illuminated-vandal-resistant-ip67-push-button-switch-mav0120-series-flush-button-12v-dc-red-led-ring.html), [TE 12 mm](https://www.digikey.sg/en/product-highlight/t/te-connectivity-alcoswitch/12-mm-anti-vandal-switch) |
| RP-SMA IP67 bulkhead | Amphenol RF 901-series IP67 SMA / RP-SMA bulkhead jacks (e.g. 901-10811 / 901-10793), O-ring sealed, panel up to 3.0 mm. Body dims not read | [Amphenol RF IP67 bulkhead datasheet](https://www.amphenolrf.com/de-de/assets/file/4068774502/) |

Use a **momentary** switch: the latching versions found are not IP67, and the Witty Pi already gives soft on/off.

## 12. Thermal

| Item | Value | Source |
| --- | --- | --- |
| 3 mm gap pad | Bergquist Gap Pad TGP 3000 (3000S30): **3.0 W/m-K** (ASTM D5470), standard thickness to 3.175 mm | [Henkel TGP 3000](https://www.henkel-adhesives.com/ca/en/product/thermal-gap-pad-materials/bergquist_gap_padtgp3000.html) |
| Pad resistance | R = t / (k·A) = 0.003 m / (3 W/m-K x 0.0039 m²) = **0.26 K/W** over the P1 pad area (89 x 44 mm); bulk only, contact resistance adds. Generic silicone pads sold as "3 mm" are often 1 to 6 W/m-K (unverified seller claims) | derived |
| Active Cooler | **63.5 x 42.5 x 13.7 mm**, 5 V fan on the Pi's 4-pin header, 8000 rpm, 1.09 CFM; fan on 60 °C, full speed 75 °C | [Active Cooler product brief](https://datasheets.raspberrypi.com/cooling/raspberry-pi-active-cooler-product-brief.pdf), RPi blog |
| Active Cooler under a HAT | **does not fit under the Witty Pi** on its 11 mm standoffs. PiShop: HATs with **16 mm** standoffs clear it; a user needed about 23.5 mm header height | [PiShop](https://www.pishop.us/product/highpi-pro-5h-case-for-raspberry-pi-5/), [Core forum](https://forum.core-electronics.com.au/t/adafruit-dc-and-stepper-motor-hat-compatibility-with-pi/22867) |
| Active Cooler, fan unplugged | throttles after about 200 s of load: passive cooling is not enough for sustained heavy load in free air | RPi blog |
| Low-profile passive options | Pi Hut 105875 low-profile aluminium (clips into the cooler holes, pads for CPU / RAM / PMIC, "leaves room for HATs"): height **not published**, **ESTIMATE about 5 to 8 mm**. Copper chip heatsink set: 5.0 mm thick. Joy-iT RB-HEATSINK5 is 15 mm with a fan (too tall) | [Pi Hut](https://thepihut.com/products/low-profile-heatsink-for-raspberry-pi-5), [PiShop copper set](https://www.pishop.us/product/set-of-heatsinks-for-raspberry-pi-5-4-pack-copper/) |
| SoC to case path | none designed in yet. In a sealed box the SoC heat (up to about 6 to 8 W at load) has to reach the shell through a heatsink plus a pad or a spreader to the lid. Expect throttling under sustained load; keep the duty cycle low | derived |

---

## Open questions / ESTIMATES

1. **Pi 5 tallest part height** (RJ45 / USB stack): not on the official drawing. Measure the official STEP from pip.raspberrypi.com (about 16 mm assumed).
2. **Pi 5 mass**: about 46 g assumed, no official figure.
3. **NVMe Base stack height and the drive's clearance**: Pimoroni's dimension PNG and STEP could not be fetched (rate limited). Download them from the product page before fixing the Pi stack height. Standoffs are 7 mm.
4. **SSD on a Pi 5**: no measured Pi 5 power figure for a 2 TB drive. 1 to 3 W assumed. The 990 EVO Plus is not on Pimoroni's tested list, and the SN770 is listed as "worked, YMMV".
5. **Witty Pi 5 efficiency**: not published. About 90 % assumed.
6. **Witty Pi 5 + NVMe Base**: no vendor statement on running the two together. It works in principle (header free, FFC below), but test before the demo.
7. **BatterySpace PCM**: the title says 16 A and the option code says "-14A". Ask which is fitted. Confirm the Anderson option's lead length (6") and housing colour.
8. **GV-5-MOD-LFP**: tie **pin 7 to load -** for 4S. Floating it charges a 4S pack only to 10.7 V. Confirm the hole sizes (3.18 / 2.29 mm vs 0.125") on the mechanical drawing. Get an LFP price and stock from Sunforge.
9. **Relay 3 Click**: the 6 A terminal vs 7 A board rating conflict; the relay datasheet says 10 A (vendors also say 15 A). Each coil holds about 0.4 W. The board is discontinued at RS and SparkFun, so check Digi-Key stock.
10. **Starlink barrel size**: Starlink's cable drawing says 5.5 x 2.5 mm, but vendors say 5.5 x 2.1. Use Starlink's own cable, or measure.
11. **Starlink peak**: rated 60 W; one unofficial source says 75 W at start-up / snow melt. A 60 W converter has 105 to 135 % OLP headroom (RSD-60), so short peaks to about 63 to 81 W are tolerated in constant-current mode.
12. **USB-C bulkhead depth, vandal switch depth, RP-SMA body, 2-way fuse block**: not read from drawings. The figures in the table are ESTIMATES.
13. **AudioMoth current**: not published. About 10 to 30 mA assumed.
14. **Pimoroni BME688 holes and price**: Pimoroni's page was rate limited.

## Recommended picks

**Boost converter: Mean Well RSD-60G-24.** Reasons:
- It is the only sourced option rated for the full 60 W across the whole 10 to 14.6 V battery range (9 to 36 V input, no input derating for the 24 V model). Its 105 to 135 % constant-current overload covers short Starlink peaks.
- Efficiency is 90 % typ, so it dissipates about 3 W at a 30 W average.
- It is semi-potted and railway-rated (vibration, -40 to 55 °C at full load). Input reverse-polarity MOSFET and input fuse are built in. It is a real datasheet part from Digi-Key ($42.60) that should arrive by 18 Nov.

Costs: 128 x 60 x 25 mm and about 0.29 kg, and there is **no enable pin**, so switch it with a relay or high-side switch. Switch the 24 V output side (half the current), or the input; the RSD-60 has inrush limiting.

If 128 x 60 x 25 will not fit in A, the fallback is the **Pololu U3V50F24** (15 x 48 mm, 7.5 g, EN pin), but only for average loads: its 5 A input limit caps it at about 55 W at 12 V and less at 10 V. Avoid the unbranded 74 x 74 mm potted modules for the demo; their specs are seller claims only.

**SSD: Samsung 990 EVO Plus 2 TB** for power and mass (idle 60 mW / 5 mW L1.2, 4.2 to 4.6 W active on a desktop, 9 g, single-sided 2.38 mm, an official datasheet). Risk: it is not on Pimoroni's tested list. If you need a tested drive, the **WD Black SN770 2 TB** is on Pimoroni's tested list ("worked fine, YMMV"), but its idle power is not documented. Order one of each if the budget allows, and keep the one that enumerates on the Pi 5.
