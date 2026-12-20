# Dome v2 flat kit: parts to buy (17 Dec 2026)

One kit = A + 2 wings + adapter. Quantities are per kit; most packs hold enough for several kits.

**How far each link was checked.** I could not open Amazon, Newark, Zoro or McMaster product pages from here (they block automated readers), so:

- **opened** = the product page was read tonight (price, stock and the numbers quoted are from the page or its datasheet). DigiKey's US site blocks automated readers too, so its parts were read on DigiKey's Mexico site, which shows the same product pages and USD prices; the links below are the US addresses of those same pages;
- **listing** = seen live with a price in a shop's search results tonight, page itself not opened;
- **search** = the link came from a web search; price, stock and size were not confirmed. Click it before you rely on it.

Every size in the "must be" column is what the CAD is built for. **Measure the marked parts when they arrive, before you print the A base** (the fit coupon makes this a five-minute job).

## 0. Already owned or ordered (not priced here)

Starlink Mini and its two cables · the board itself is section 1b (**not ordered yet**: order pack `~/dome-a-pcb/out/fab/`, rev of 19 Dec 2026, board D-104 / D-105 / D-106) · 2 side packs, 84 Wh (bought) · 2 A packs (BatterySpace LF-H, 57.6 Wh) · Raspberry Pi 5 + Pimoroni NVMe Base Duo + SSDs · AudioMoth · solar panel with MC4 leads.

## 1. Made to order

| Part | Qty | Where | File to upload | Notes | Checked |
|---|---|---|---|---|---|
| A lid, 2.0 mm (0.080 in) 5052 aluminium, black anodised | 1 | [SendCutSend](https://sendcutsend.com/materials/5052-aluminum/) | `v2/out/laser/A_lid_2mm_5052.dxf` | 231.6 x 231.3 mm, 12 holes. They anodise this thickness but **do not countersink it** ([their rule: 0.125 in minimum](https://sendcutsend.com/guidelines/countersinking/)), so you countersink 6 holes by hand (guide section 5). Minimum order about $29 (from a search snippet) | opened (rules); price comes from their quote page |
| Heat parts: 2 stepped FET blocks, 2 inductor pedestals, 1 Pi post, 6061 | 1 set | any online CNC shop that quotes from a STEP file (for example [JLCCNC](https://jlccnc.com/)) | the 5 files in `v2/out/cnc/` | sizes 20 x 11.1 x 15.1, 20 x 8.2 x 15.1, 15 x 13.8 x 9.6, 12.5 x 11.3 x 12.1, 17 x 15 x 19.5 mm. No price obtained: it comes from the upload quote | not quoted |
| ASA, 1.75 mm, 1 kg: **white** (Adi has it loaded, 19 Dec) | 2 spools | already bought | | one kit is about 1 kg; the second spool covers coupons and a failed print | Bambu opened; Polymaker search |

## 1b. The board: JLC order, and the parts JLC cannot fit (19 Dec 2026, board D-106)

Quantities in this section are for **all 5 assembled boards**, not per kit. Every JLC-fitted part was in JLC's live assembly stock for 5 boards on 19 Dec (`~/dome-a-pcb/out/d105/jlc_stock_19dec.json`). The DigiKey lines were read on DigiKey's Mexico mirror on 19 Dec (same pages, USD).

| # | Part | Qty | Unit | Link | Notes | Checked |
|---|---|---|---|---|---|---|
| B1 | JLCPCB: 6-layer PCB x 10 + assembly x 5 (357 parts, 150 lines) | 1 order | from JLC's quote | upload `~/dome-a-pcb/out/fab/dome-a-core_gerbers_jlc.zip`, `BOM_JLC.csv`, `CPL_JLC.csv` | form settings and the order remark: `~/dome-a-pcb/out/ORDER_NOTES.md` sections 2 to 4 | stock opened 19 Dec |
| B2 | Keystone 3557-2 fuse holder (F301, F321, F401, F431) | 22 (4 per board + 2) | $1.31, $0.99 at 10+ | [DigiKey 36-3557-2-ND](https://www.digikey.com/en/products/detail/keystone-electronics/3557-2/2137305) | soldered by the helper (1.8 mm holes) | opened, 236,884 in stock |
| B3 | Molex 0039301060, Mini-Fit Jr 6-way right-angle header (J201, solar) | 6 | $1.04 | [DigiKey WM1353-ND](https://www.digikey.com/en/products/detail/molex/0039301060/561080) | mates with D5 + D6 | opened, 11,190 in stock |
| B4 | Molex **0430452002**, Micro-Fit 3.0 2 x 10 right-angle header, 30 u" gold (J1001, Pi) | 6 | $6.20 | DigiKey 23-0430452002-ND (search the part number) | the drawn part 43045-2001 (15 u" gold) shows **0 in stock** at DigiKey; -2002 is the same Molex drawing SD-43045 and footprint with thicker gold, so it mates with the gold D13 terminals (board D-106). If -2001 is back in stock, either is fine | opened (summary), 999 in stock |
| B5 | Molex 0901560142, C-Grid III 2-way housing (Pi J2 button tail) | 5 (one per Pi) | $0.37 | DigiKey WM8017-ND (search the part number) | takes the 90119 terminals of D14; plugs onto the 2 J2 pins (B6) | opened, 7,013 in stock |
| B6 | 2.54 mm male header pins for each Pi's J2 | 2 pins per Pi | | Adafruit 5938 press-fit strip ([page](https://www.adafruit.com/product/5938)), **out of stock 19 Dec**; otherwise any 2.54 mm break-away male header strip | with 5938 out of stock: the helper solders 2 ordinary header pins into the Pi's J2 while soldering B2 to B4 (one extra minute) | opened |
| B7 | Infineon BTG7016A-1EPW, spare Starlink switch (U1201) | 15 | | LCSC C22394341 | spares only, not fitted (board D-084 g) | stock opened 19 Dec |

Board parts subtotal (B2 to B5): about $67, plus JLC's quote (B1) and shipping. A helper solders B2, B3, B4 (six parts per board, about 15 minutes) and B6.

## 2. DigiKey (one order)

| # | Part | Qty | Unit | Link | Must be | Checked |
|---|---|---|---|---|---|---|
| D1 | Mill-Max 878-22-006-00-011101, Maxnetic spring half, solder cup | 2 | $26.87 | [DigiKey](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/878-22-006-00-011101/22237152) | 38 x 8 x 6.9 mm body, 4.0 mm pitch (datasheet: matches the pod) | opened, 40 in stock |
| D2 | Mill-Max 879-20-006-00-011000, Maxnetic target, shrouded | 2 | $23.25 | [DigiKey](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/879-20-006-00-011000/21326157) | 38 x 8 x 7.6 mm (matches the wing pocket). Not the -10- version | opened, 74 in stock |
| D3 | Molex 39-01-2020 housing, 2-way Mini-Fit Jr (docks) | 2 | $0.27 | [DigiKey](https://www.digikey.com/en/products/detail/molex/0039012020/61315) | | opened |
| D4 | Molex 39-01-2040 housing, 4-way (A packs) | 2 | $0.31 | [DigiKey](https://www.digikey.com/en/products/detail/molex/0039012040/61376) | | opened |
| D5 | Molex 39-01-2060 housing, 6-way (solar) | 1 | $0.37 | [DigiKey](https://www.digikey.com/en/products/detail/molex/0039012060/61379) | | opened |
| D6 | Molex 45750-3112, Mini-Fit Plus HCS crimp terminal, 16 AWG, tin, loose | 10 | not priced | search DigiKey for the part number | docks J401 / J431 (4) and solar J201 (2), 4 spare. **HCS, not standard Mini-Fit:** the docks carry up to 12.6 A and the pre-crimped 215341 leads were listed at 9 A; HCS 16 AWG is 12.5 A in a 2-circuit housing (Molex PS-45750 p.9, `~/dome-a-pcb/state/datasheets/connectors.md`). Crimp with Molex 63819-0900, or have the cable shop that makes the Pi harness (D13) crimp them. Plus 16 AWG stranded wire, red and black, about 1 m each | part number from the Molex drawing; page not opened (board D-104) |
| D7 | Molex 45750-1112, Mini-Fit Plus HCS crimp terminal, 18-20 AWG, tin, loose | 8 | not priced | search DigiKey for the part number | A packs J301 / J321 (4), crimped straight onto the pack's own 18 / 20 AWG leads (`out/HARNESS.md`), 4 spare. Same crimp tool or cable shop as D6 | part number from the Molex drawing; page not opened (board D-104) |
| D8 | JST VHR-2N housing (Starlink output) | 1 | $0.10 | [DigiKey](https://www.digikey.com/en/products/detail/jst-sales-america-inc/VHR-2N/608624) | | opened |
| D9 | JST ASVHSVH16K152, VH lead crimped both ends, 16 AWG, 152 mm | 2 | $0.69 | [DigiKey](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASVHSVH16K152/6009482) | cut in half if you like; black only, so tag the + one red | opened |
| D10 | JST GH housings: GHR-02V-S x 4, GHR-05V-S, GHR-06V-S, GHR-07V-S | 7 | $0.10 to $0.16 | [02](https://www.digikey.com/en/products/detail/jst-sales-america-inc/GHR-02V-S/807814) · [05](https://www.digikey.com/en/products/detail/jst-sales-america-inc/GHR-05V-S/807817) · [06](https://www.digikey.com/en/products/detail/jst-sales-america-inc/GHR-06V-S/807818) · [07](https://www.digikey.com/en/products/detail/jst-sales-america-inc/GHR-07V-S/807819) | | opened |
| D11 | JST AGHGH28K305, GH lead crimped both ends, 28 AWG, 305 mm | 12 | $0.58 | [DigiKey](https://www.digikey.com/en/products/detail/jst-sales-america-inc/AGHGH28K305/6009450) | cut each in half: 24 single-ended leads | opened, 235,516 in stock |
| D12 | Molex 43025-2000 housing, 20-way Micro-Fit (Pi harness) | 1 | $1.21 | [DigiKey](https://www.digikey.com/en/products/detail/molex/0430252000/531408) | | opened |
| D13 | Molex 43030-0008 terminal, **gold**, 20-24 AWG | 25 | $0.23 | [DigiKey](https://www.digikey.com/en/products/detail/molex/0430300008/1132448) | gold only (the board's header is gold). These need a crimp tool: this is the harness to have made by a cable shop | opened |
| D14 | Molex 90142-0040, 2 x 20 housing for the Pi header, + **gold** 90119-2110 terminals, 22-24 AWG (board D-106 f: was tin 90119-0109; the Pi's header plating is not published, so match the usual gold header) | 1 + 20 | $2.54 + not priced | [housing](https://www.digikey.com/en/products/detail/molex/0901420040/760765) · terminals: search DigiKey for 0901192110 | **Key it (board D-104):** fill cavity 34 from the mating face with a drop of epoxy, and clip pin 34 (a spare GND, not used by the harness) off the Pi header. Then the plug will not seat rotated or shifted along the header. Pin 1 paint mark and the beep check in `out/BRINGUP.md` stay. **Retention:** once the plug is on and checked, run a bead of the neutral-cure silicone (A27) along the seam between the housing and the base of the Pi's header on two sides; it peels off for service, so no clip part is needed. The 2-way J2 tail housing is B5 | opened |
| D15 | Littelfuse 0891010.NXS, 10 A low-profile MINI blade fuse | 4 (+2 spare) | $0.59 | [DigiKey](https://www.digikey.com/en/products/detail/littelfuse-inc/0891010.NXS/2046667) | low-profile shape, 58 V | opened |
| D16 | Littelfuse 0251010.MXL, 10 A PICO II axial fuse (one per wing pack) | 2 (+2) | $1.31 | [DigiKey](https://www.digikey.com/en/products/detail/littelfuse-inc/0251010-MXL/700757) | soldered in line, 3.2 x 7.1 mm body | opened |
| D17 | TEWA TT05-10KC8-1S-T105-1500, 10 k temperature sensor on a 1.5 m lead | 4 | $5.71 | [DigiKey](https://www.digikey.com/en/products/detail/tewa-sensors-llc/TT05-10KC8-1S-T105-1500/10264792) | 10 k +/- 1 %, B 3435 (the board wants B 3380 to 3435). Head size not checked | opened, 1,347 in stock |
| D18 | E-Switch PV0H240SS-331, 12 mm lit push button, solder lugs | 1 | $13.84 | [DigiKey](https://www.digikey.com/en/products/detail/e-switch/PV0H240SS-331/5964417) | hole 12.0, bezel 14 x 1.5, thread M12 x 0.75 (datasheet: matches). **Nut size not in the datasheet: measure it** (CAD 14.0 across flats x 2.5). The wire-lead version is not sold singly | opened, 928 in stock |

DigiKey subtotal: about $165 before the D6 / D7 change to HCS terminals (not priced yet). The board parts (section 1b, about $67 for 5 boards) go in the same DigiKey order.

## 3. Other shops (exact parts with published sizes)

| # | Part | Qty | Price | Link | Must be | Checked |
|---|---|---|---|---|---|---|
| O1 | Southco E6-10-224R-50 constant-torque hinge | 2 | $28.44 each | [Southco](https://southco.com/en_us_int/e6-10-224r-50) | four 4.5 mm holes on 17.8 x 28 mm, leaf 3 mm (catalogue drawing: matches). Torque 1.6 N m one way, 2.7 the other; the stand's check already uses 1.6. Painted aluminium, no outdoor rating given | search (price and "in stock" from the snippet); drawing opened |
| O2 | WISKA ESKV 12 cable gland, M12 x 1.5, black, clamps 3 to 7 mm | 2 | about $0.87 | [Zoro](https://www.zoro.com/wiska-m12x15-wstpabk-70-10066120/i/G7903272) | thread 8 mm or longer | search |
| O3 | WISKA EMMU 12 brass lock nut (part 10063141) | 2 | about $0.19 | [Zoro](https://zoro.com/wiska-lock-nut-m12-150-nickel-plated-brass-nickel-10063141/i/G7903053) | **15 mm across flats, 2.8 thick** (maker's datasheet: fits the printed slot, which is 15.0 x 3.0). Not the nylon nut, and not WISKA 10063210 (4.7 thick) | datasheet opened; shop page search |
| O4 | Vent, M6 x 1, with nut and seal: McMaster 5715N12 | 1 | not shown | [McMaster vents](https://www.mcmaster.com/products/vents/thread-type~metric/) | goes in the plain 6.2 mm hole with its nut inside. (Gore's PMF100600 has no US seller) | catalogue page opened; nut size not shown |
| O5 | Silicone grommet for a 5/16 in hole, 3/16 in bore, 3/32 in groove: McMaster 1061T168 (pack of 10) | 1 pack | not shown | [McMaster grommets](https://www.mcmaster.com/grommets/for-hole-diameter~5-16/) | both cord holes are 8.0 mm. The Starlink power cord (about 5 mm) fits; the Ethernet cable stretches it, so seal both with RTV | catalogue page opened |
| O6 | Block magnet 10 x 4 x 2 mm, N52, nickel, magnetised through the 2 mm (100) | 16 used | $15.95 | [BuyNeoMagnets](https://www.buyneomagnets.com/p/10mm-x-4mm-x-2mm-thick-neodymium-block-magnet-n52-strong10x4x2mm-rare-earth-rectangular-magnets-for-sale/) | exactly this size and direction. Seller's shipping origin not established; rated to 80 C | opened |
| O7 | Sealed USB-C socket with tail: Multicomp Pro MP002445, plus its cap MP002451 | 1 + 1 | $49.65 + $8.68 | Newark, search the part numbers ([datasheet](https://www.farnell.com/datasheets/3170550.pdf)) | fits the round 16.2 mm hole; nut 20.6 across flats (datasheet: matches the slot). Ends in a USB-C plug, so no soldering. **This is the dearest small part: see the cheaper option A9** | datasheet opened; prices from an aggregator |
| O8 | Shoulder screw, 5 mm shoulder x 6 long, M4 thread: McMaster 92981A146 | 4 | not shown | [McMaster](https://www.mcmaster.com/product/92981A146/) | head 9 x 4, thread 9 long (drawing: fits since tonight's change, the hole takes up to 9.5). Black-oxide steel: wipe with oil, or use A8 | opened |
| O9 | M2.5 heat-set inserts, 4 long | see A4 | | | | |

## 4. Amazon (one order)

Prices are from search results where shown; "n/c" = not captured.

| # | Part | Qty used | Pack / price | Link | Must be | Checked |
|---|---|---|---|---|---|---|
| A1 | M3 countersunk socket screws, stainless, assortment incl. x 8 and x 30 | 6 x M3x8, 4 x M3x30 | 640 pcs, $8.99 | [B0FHHK3S49](https://www.amazon.com/dp/B0FHHK3S49) | 90 degree heads, 6.0 mm head. If the kit's M3 x 30 count is short: [30 x M3x30, $6.49](https://www.amazon.com/dp/B0H3GP9XYW) | listing |
| A2 | M3 button-head socket screws, stainless, assortment incl. x 6, x 8, x 10 | 8 x M3x6, 4 x M3x8, 8 x M3x10 | 580 pcs, $9.99 | [B0D46D9D42](https://www.amazon.com/dp/B0D46D9D42) | | listing |
| A3 | M2 / M2.5 / M3 button-head assortment (for 4 x M2.5 x 6) | 4 | 480 pcs, n/c | [Elantek](https://www.amazon.com/Elantek-Metric-304-Stainless-Button-Assortment/dp/B0BC91JFV7) | must include M2.5 x 6 (the snippet says 20) | search |
| A4 | M2.5 heat-set inserts, **4 long, 3.5 outside diameter** | 4 | 150 pcs, $8.98 | [B0D3VHXQH5](https://www.amazon.com/dp/B0D3VHXQH5) | the Pi posts have 3.2 mm holes, made for the 3.5 mm insert. Not the 4.6 mm wide kind (CNC Kitchen, ruthex) | listing |
| A5 | ruthex M3 inserts RX-M3x5.7 (100) | 26 | $9.99 | [B08BCRZZS3](https://www.amazon.com/dp/B08BCRZZS3) | 5.7 long, 4.6 wide, for a 4.0 hole (maker's table: matches) | listing; sizes opened at 3DJake |
| A6 | ruthex M4 inserts RX-M4x8.1 (50) | 8 | $10.99 | [B07YSV66Y5](https://www.amazon.com/clp/B07YSV66Y5) | 8.1 long, for a 5.6 hole (matches) | search; sizes opened at 3DJake |
| A7 | M4 x 16 button-head socket screws, stainless (100) | 4 | n/c | [Fullerkreg](https://www.amazon.com/M4-0-70-Button-Stainless-Fullerkreg-Plastic/dp/B07H196F89) | head 7.6 x 2.2 | search |
| A8 | Shoulder bolts, stainless, 5 mm shoulder x 6, M4 (15) | 4 | $3.99 | [NACX B0D32D1VBW](https://www.amazon.com/dp/B0D32D1VBW) | **measure: head 9.0 wide and 4.0 high or less, thread 9.5 long or less.** Stainless, so better in the wet than O8 if they measure right | listing; head and thread not stated |
| A9 | Cheaper USB-C socket: IP67 panel-mount USB-C extension, 16 mm hole, 0.2 m | 1 | n/c | [B0FK52G5S2](https://www.amazon.com/Extension-Transfer-Charging-Embedded-Automation/dp/B0FK52G5S2) | the hole fits; **its nut size is not published**. The printed slot holds a hex nut 18.5 to 20.6 mm across flats. If its nut is another size, snip off the small printed pad and tighten by hand | search |
| A10 | USB-C socket to 5 screw terminals (so the tail needs no soldering) | 1 | n/c | [Qaoquda B099JV6J15](https://www.amazon.com/Qaoquda-Terminal-Solderless-Converter-Extension/dp/B099JV6J15) | must be the 5-terminal (data) version, not 2-terminal | search |
| A11 | #8 x 3/8 in pan-head sheet-metal screws, stainless | 4 | hardware store | | for the stand's hinge leaves (3.4 mm pilot holes, 8.5 deep). The drawing names a 4 x 10 mm plastics screw (EJOT PT K40x10; [Accu, 4 x 10 Polyfix](https://accu-components.com/us/30-degree-thread-profile-torx-pan-head-self-tapping-screws/371092-SHP30-4-10-A2)), which is hard to buy in small packs | not sourced on Amazon |
| A12 | M3 brass standoff, male-female, 18 mm body, 5 mm across flats | 2 | n/c | [Harwin R30-3001802](https://www.amazon.com/Standoffs-Spacers-18mm-5mmA-NICKEL/dp/B00HKI9WKO) | 18 body, 6 stud, 5 across flats | search |
| A13 | M2.5 brass standoff, male-female, 12 mm body, 6 mm stud (25) | 4 | n/c | [PATIKIL](https://www.amazon.com/PATIKIL-Standoff-Motherboard-Quadcopter-Computers/dp/B0FHQ9VGNB) | 12 + 6 | search |
| A14 | Aluminium flat bar 3/16 x 3/4 in (for two hinge spacers 38 x 19) | 1 short piece | hardware store | | 4.76 thick instead of 5.0 and 19 wide instead of 20: both fine (it only spaces the hinge off the lid). Drill two 4.5 mm holes 17.8 apart using the hinge as the template | not sourced |
| A15 | MC4 12 AWG extension pair, 3 ft red + black | 1 | n/c | [WindyNation](https://www.amazon.com/WindyNation-Gauge-Black-Extension-Connector/dp/B01D7VBEQM) | cable must be 7 mm or thinner for the gland: **measure** | search |
| A16 | MC4 caps (3 pairs) | 1 | n/c | [KarlKers](https://www.amazon.com/KarlKers-Connector-Weather-Resistant-Connectors/dp/B0CG4FBZDV) | | search |
| A17 | Starlink Mini DC cable, 1 m, 18 AWG | 1 | n/c | [B0HF4KGH16](https://www.amazon.com/Starlink-Accessories-Replacement-Charging-Waterproof/dp/B0HF4KGH16) | you cut it; **meter the polarity** of the dish's own cable first (Starlink's sheet gives 12 to 48 V but not the plug's polarity) | search |
| A18 | Cat6 patch cable with one right-angle plug, round, about 1 m | 1 | n/c | [Tripp Lite N204-S03-BL-RA](https://www.amazon.com/Tripp-Lite-Ethernet-Gigabit-N204-S03-BL-RA/dp/B084D6DQ89) | this one is slim (4.0 mm, 28 AWG): easy through the grommet, but its thin wires need care in the crimp. Which way the angle points on a Pi 5 is not confirmed: the -UD version has one of each | search; spec sheet opened |
| A19 | RJ45 pass-through crimp kit with plugs and tester | 1 | n/c | [B0C2S8W7KS](https://www.amazon.com/RJ45-Crimp-Tool-termination-including/dp/B0C2S8W7KS) | for the one plug on the dish end | search |
| A20 | USB-A plug with 4 bare wires, 0.5 m (2) | 1 | n/c | [ELNONE](https://www.amazon.com/ELNONE-2Pcs-Short-Pigtail-Wire/dp/B0CKPV3MZR) | | search |
| A21 | Solder-seal sleeves incl. the white 26-24 AWG size (100) | ~12 | n/c | [Ariktec](https://www.amazon.com/connectors-Connectors-Heat-Terminals-Insulated-Automotive-26-24-Ariktec/dp/B07H6V1PLY) | for the thin signal wires; fold a 28 AWG wire double so it fills the sleeve | search |
| A22 | Adhesive heat-shrink butt splices, 22-16 and 16-14 AWG (120) | ~10 | n/c | [Ftimda](https://www.amazon.com/Heat-Shrink-Butt-Connectors-Waterproof/dp/B0FS174MVS) | | search |
| A22b | Step-down adhesive heat-shrink butt splices, 12-10 AWG to 16-14 AWG (joins the 12 AWG MC4 leads, A15, to the 16 AWG harness lead into J201) | 2 | n/c | search "step down butt connector 12-10 to 16-14" | the J201 terminal (D6) takes 16 AWG only | not sourced |
| A23 | Adhesive-lined heat shrink, black, 3:1 (130) | | n/c | [B07CNFZD6Q](https://www.amazon.com/Dual-Wall-Adhesive-Marine-Shrink/dp/B07CNFZD6Q) | | search |
| A24 | 16 AWG silicone wire red + black; 22 AWG silicone wire, 6 colours | | n/c | [16 AWG](https://www.amazon.com/BNTECHGO-Silicone-Flexible-Strands-Stranded/dp/B017TFR664) · [22 AWG](https://www.amazon.com/Electric-Flexible-Silicone-different-Electronic/dp/B07G2JWYDW) | | search |
| A25 | Foam tape 1 mm thick x 3 mm wide, black (lid gasket) | 1 m | n/c | [Moohehe](https://www.amazon.com/clp/B0F3142CXM) | the design calls for 2 mm wide; none was found, so trim this to 2 mm with a blade where it overhangs | search |
| A26 | Silicone foam sheet 1/16 in, 12 x 12 in (dock rings, pack pads) | 1 | n/c | [USA Sealing](https://www.amazon.com/FDA-Silicone-Foam-Sheet-Adhesive/dp/B084GZYRJ6) | **the softest you can get.** This one is 9 psi at 25 % squeeze, about six times stiffer than the design's 10 kPa: cut the dock rings narrow (2 mm wide) so they cannot hold a wing off its magnets, and check the wing snaps fully home | search |
| A27 | Permatex 81158 black silicone, 3 oz (neutral cure) | 1 | about $6 | [Amazon](https://www.amazon.com/Permatex-81158-Silicone-Adhesive-Sealant/dp/B000AL6WLA) | neutral (oxime) cure per its data sheet: safe on electronics | search; data sheet opened |
| A28 | Adhesive sealant for the wing lids: Chemlink M-1 black, 10 oz | 1 | $11 to $19 | [Amazon](https://www.amazon.com/Chemlink-Structural-Adhesive-Sealant-Cartridge/dp/B071DNFK1X) | a moisture-cure polyether (the same family as "MS polymer") | search |
| A29 | 5-minute epoxy, syringe (magnets) | 1 | about $6 to $8 | [J-B Weld ClearWeld](https://www.jbweld.com/product/clearweld-syringe) | | search |
| A30 | Vibra-Tite VC-3 thread locker (safe on plastic) | 1 | n/c | [Amazon](https://www.amazon.com/Vibra-TITE-VC-3-Threadmate/dp/B008D6GHY6) | not ordinary blue thread locker: it cracks ASA | search |
| A31 | 3 mm Dyneema cord (tether), silica gel 5 g packs, 2.5 mm black cable ties | | n/c | [cord](https://us.amazon.com/Strand-Braided-Dyneema-Fracture-Strain/dp/B0F5M1TW7P) · [silica gel](https://www.amazon.com/Desiccant-Packets-Moisture-Absorber-Dehumidifiers/dp/B01NBQEYTJ) · [ties](https://www.amazon.com/GTSE-Black-Small-Strength-Nylon/dp/B0862FSL2K) | | search |
| A32 | Thermal pads 100 x 100 mm, 0.5 / 1 / 1.5 / 2 mm set | 1 | n/c | [OLCANA](https://www.amazon.com/OLCANA-Silicone-Efficient-Conductivity-Resistant/dp/B0DHR7VFTV) | soft, 3 W/mK or better (6 claimed) | search |
| A33 | White oil-based paint marker, extra fine | 1 | n/c | [Sharpie](https://www.amazon.com/Sharpie-Oil-Based-Paint-Marker-Extra/dp/B00E1NY42C) | fills the engraved letters | search |
| A34 | Polyimide tape 10 mm | 1 | n/c | [Amazon](https://www.amazon.com/VCHOMY-Sublimation-Polyimide-Temperature-Insulation/dp/B0C9PP3GK2) | taping the temperature beads to the packs | search |

## 5. Tools (if you do not have them)

| Tool | Link | Checked |
|---|---|---|
| Heat-set insert tips M2 to M8 for a 900M / Hakko T18 type iron | [Ktehloy](https://us.amazon.com/clp/B0G8JZLMKH) | search |
| Temperature-controlled soldering iron (if none): an 80 W kit with insert tips | [B0DH2G2MC3](https://www.amazon.com/clp/B0DH2G2MC3) (contents not confirmed) | search |
| Ball-end hex keys 1.5 to 10 mm | [Bondhus 69499](https://www.amazon.com/Bondhus-69499-L-Wrench-ColorGuard-Finish/dp/B00FBFI53S) | search |
| Digital calipers, 150 mm | [Neoteck](https://www.amazon.com/Neoteck-inch-Digital-Caliper-Full-Metal/dp/B07F1RCR6Q) | search |
| 90 degree countersink, 3/8 in | [B07N31YQ89](https://www.amazon.com/Degree-Speed-Steel-Flute-Countersink/dp/B07N31YQ89) | search |
| Mini heat gun | [QWORK](https://www.amazon.com/QWORK-Shrink-Shrinking-Wrapping-Embossing/dp/B09NDCCW29) | search |
| Multimeter, 5 and 10 mm nut drivers, flush cutters, wire stripper | any | |
| **Crimping (board D-106 g), pick one:** (a) Molex 63819-0900 hand crimp tool: every Mini-Fit HCS terminal (D6, D7: A packs, docks, solar). Not priced; Molex tools are dear. (b) A local electronics or battery repair shop crimps D6 / D7 (the A-pack ends must be done where the packs are). The Pi harness (D12, D13, D14, B5) goes to a cable shop as one finished cable either way (Molex 63819-0000 + a C-Grid tool if done yourself). GH and VH leads come pre-crimped (D9, D11) | Molex 63819-0900: search DigiKey for the part number | tool from `~/dome-a-pcb/state/datasheets/connectors.md` crimp table (ATS-638190900 p.1); page not opened |

## 6. Rough cost of one kit

| Group | About |
|---|---|
| DigiKey | $165 |
| Hinges | $57 |
| USB-C socket (Multicomp with cap) | $58 (about $15 with the cheaper option A9) |
| Magnets, glands, vent, grommets, shoulder screws | $35 |
| Amazon fasteners, inserts, standoffs | $70 |
| Cables, splices, glue, foam, pads | $110 |
| Filament | $40 |
| Lid and heat parts | not quoted (lid: expect the shop's minimum, about $30 to $40) |
| **Total without lid, heat parts and tools** | **roughly $480 to $540** (about half of it are packs you will reuse for the next kits) |

## 7. What I could not confirm (do not skip)

1. Any Amazon price, stock or size beyond what a listing's title says.
2. The button's nut and the USB-C socket's nut thickness: not in either datasheet.
3. The cheap shoulder bolts' head and thread (A8).
4. Which way the right-angle Ethernet plug points on a Pi 5, and whether the crimp kit's plugs grip 28 AWG wire.
5. Starlink Mini plug polarity.
6. No truly extra-soft 1.6 mm silicone foam was found; the dock ring's stiffness matters (A26).
7. Prices for the lid, the five heat parts, the McMaster items and anything from Zoro.
8. The Pi power-button header (Adafruit 5938) was out of stock; the board's notes allow two ordinary header pins soldered to the Pi's J2 pads instead.
