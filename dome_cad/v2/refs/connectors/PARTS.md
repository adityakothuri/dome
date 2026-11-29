# Bought parts: verified dimensions

Researched 28 Nov 2026. Every number has a source and a status:

- **datasheet**: read in the manufacturer's datasheet, drawing or official page (or a distributor page quoting it).
- **derived**: arithmetic on datasheet numbers (the sum is shown).
- **assumed**: typical value, not found in a manufacturer document. Measure before relying on it.

Nothing here was measured on a real part. Machine-readable copy: `parts.json`. Saved documents are in the subfolders (untrusted downloads, only read).

---

## 1. Mill-Max Maxnetic magnetic spring-loaded connector, 6 position (4 mm pitch, 878 / 879 series)

**Not sealed.** No IP rating appears in any datasheet, product page or press release. The pins are pressed into an open nylon / PPS insulator and the magnets sit in open pockets. Treat both halves as IP00 and seal round them (pot the back, gasket the face, or keep them inside the sealed joint).

Any spring-loaded half mates with any target half. One half is always "male" (a 6 mm wide boss, 3.16 tall) and the other "shrouded" (an 8 mm wide body with a 6.30 wide, 4.32 deep recess).

### Part numbers (X = positions, 2 to 6; 6-position shown)

| Half | Part number | Housing | Termination | Contacts | Source | Status |
| --- | --- | --- | --- | --- | --- | --- |
| Spring | 878-22-006-00-011101 | male (boss) | solder cup, 16 AWG max | pins stand 2.29 above the boss | [datasheet](https://www.mill-max.com/products/datasheet/878-22-006-00-011101) | datasheet |
| Spring | 878-22-006-10-011101 | male (boss) | through-hole tail Ø1.02 x 3.18 | pins stand 2.29 above the boss | [datasheet](https://www.mill-max.com/products/datasheet/878-22-006-10-011101) | datasheet |
| Spring | 879-22-006-00-011101 | shrouded | solder cup | pin tips 2.03 below the rim (inside the recess) | [datasheet](https://www.mill-max.com/products/datasheet/879-22-006-00-011101) | datasheet |
| Spring | 879-22-006-10-011101 | shrouded | through-hole tail | as above | [datasheet](https://www.mill-max.com/products/datasheet/879-22-006-10-011101) | datasheet |
| Spring | 879-22-006-30-011101 | shrouded | SMT (Ø2.29 pad foot, 0.41 below the body) | as above | [datasheet](https://www.mill-max.com/products/datasheet/879-22-006-30-011101) | datasheet |
| Target | 879-20-006-00-011000 | shrouded | solder cup | **pads recessed 3.53 below the rim** | [datasheet](https://www.mill-max.com/products/datasheet/879-20-006-00-011000) | datasheet |
| Target | 879-20-006-10-011000 | shrouded | through-hole tail | recessed | [datasheet](https://www.mill-max.com/products/datasheet/879-20-006-10-011000) | datasheet |
| Target | 878-20-006-00-012000 | male (boss) | solder cup | pads 0.25 proud of the boss top | [datasheet](https://www.mill-max.com/products/datasheet/878-20-006-00-012000) | datasheet |
| Target | 878-20-006-10-011000 | male (boss) | through-hole tail | pads on the boss top | [datasheet](https://www.mill-max.com/products/datasheet/878-20-006-10-011000) | datasheet |

Pairs listed by Mill-Max ("Mates with"): 878-22 spring + 879-20 target; 879-22 spring + 878-20 target ([product pages](https://www.mill-max.com/products/spring-loaded/pogo-pin-header-strip/878/00-011101)). There is no SMT target and no SMT male spring half in the catalogue.

**Which half has no protruding contacts:** the shrouded target 879-20-006-00-011000 (pads 3.53 mm down a 6.30 mm wide slot, finger-safe against flat objects, not against a wire end). Put it on the side that is live when unmated (the battery pack). The shrouded spring half 879-22 also keeps its pin tips 2.03 mm below the rim.

### Electrical and mechanical

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Pitch | 4.00 mm (0.1575 in), single row | datasheet drawing | datasheet |
| Current per pin | **9 A max at 30 °C rise** (datasheet); **7.2 A "de-rated, single pin in free air"** (press release). Use 7.2 A or less; 3 pins per pole = 21.6 A by that figure, before derating for 3 adjacent loaded pins | [datasheet note 6](https://www.mill-max.com/products/datasheet/878-22-006-00-011101), [PR710](https://www.mill-max.com/sites/default/files/external/assets/2024-03/pr710_-_expanded_line_of_4mm_maxneticr_connectors_ms_1.pdf) | datasheet |
| Target half current | "Application specific" (not rated on its own) | 879-20 datasheet | datasheet |
| Contact resistance | 25 mΩ max per pin | datasheet | datasheet |
| Rated voltage | 100 V RMS / 150 V DC | datasheet | datasheet |
| Pin stroke (max) | 2.29 mm (0.090 in); mid stroke 1.14 mm | datasheet | datasheet |
| Working travel when mated, 878-22 + 879-20 | 1.92 mm = 2.29 - (3.53 pad depth - 3.16 boss height), with the flange seated on the shroud rim | drawing dims | derived |
| Working travel when mated, 879-22 + 878-20 | 1.38 mm = 2.29 - (4.32 - 3.16 - 0.25) | drawing dims | derived |
| Spring | no. 62 "low force" stainless (force curve is a link on the datasheet, not read) | datasheet | datasheet |
| Cycle life | 100,000 to 1,000,000 cycles at mid stroke | datasheet | datasheet |
| Magnet pull (separation) | 636 g (6.2 N) average, 454 g (4.5 N) minimum; attracts from up to 12.7 mm | [PR706](https://www.mill-max.com/sites/default/files/external/assets/2022-08/pr706_-_maxnetictm_spring-loaded_connectors_ms.pdf) | datasheet |
| Magnets | one N and one S per half (polarised, so it mates one way round); force drops with heat | datasheet drawing + note | datasheet |
| Temperature | -55 to +80 °C | datasheet | datasheet |
| Plating | 20 µin gold on pins, 10 µin on springs | datasheet | datasheet |
| Insulator | Nylon 4/6 (878-22, 878-20-..-00, 879-22-..-00) or PPS (others) | datasheet | datasheet |
| IP rating | none stated | all of the above | datasheet (absence) |

### Body sizes (mm)

Length L = 18 + 4 x (N - 1): edge to magnet 4, magnet to first pin 5, pins at 4, mirrored. Derived from the drawing's chain dimensions; the drawing gives no overall length.

| N | L (derived) |
| --- | --- |
| 2 | 22 |
| 3 | 26 |
| 4 | 30 |
| 5 | 34 |
| 6 | **38** |

| Half | L x W x H of the insulator | Behind the insulator | Notes | Status |
| --- | --- | --- | --- | --- |
| 878-22-006-00 (male spring, cup) | 38 x 8 x 6.91 (3.75 flange + 3.16 boss; boss 6 wide, 24 long) | solder cups 6.05 (Ø2.21, wire hole Ø1.70, cup 4.70 deep) | pins 2.29 above the boss; 15.24 overall free; 12.95 boss top to cup end | datasheet (L derived) |
| 878-22-006-10 (male spring, PCB) | 38 x 8 x 6.91 | tails Ø1.02 x 3.18 | 9.60 above the board to the pin tips | datasheet |
| 879-22-006-00 (shrouded spring, cup) | 38 x 8 x 10.92 | solder cups 6.05 | 16.97 overall; recess 6.30 wide x 4.32 deep | datasheet |
| 879-22-006-30 (shrouded spring, SMT) | 38 x 8 x 10.92 | 0.41 standoff | 11.33 above the board | datasheet |
| 879-20-006-00 (shrouded target, cup) | 38 x 8 x 7.62 | solder cups 8.00 (cup 4.70 deep) | 15.62 overall; recess 6.30 x 4.32; pad Ø3.18 | datasheet |
| 879-20-006-10 (shrouded target, PCB) | 38 x 8 x (not read) | tails Ø1.02 x 3.18 | 11.33 above the board (table value) | datasheet |
| 878-20-006-00 (male target, cup) | 38 x 8 x 6.91 (boss 6 wide, 3.16) | solder cups 6.05 | pad Ø2.39, 7.16 above the back face | datasheet |

Mated stack, 878-22-006-00 + 879-20-006-00 (both solder cup): insulator back to insulator back 3.75 + 7.62 = **11.37**; cup end to cup end 12.95 + 15.62 - 3.16 = **25.41** (derived). Footprint 38 x 8.

### Price and stock (Digi-Key UK, 28 Nov 2026, ex VAT)

| Part | Qty 1 | Qty 13 | Stock | Source |
| --- | --- | --- | --- | --- |
| 878-22-006-00-011101 | £20.08 | £16.75 | 44 | [Digi-Key](https://www.digikey.co.uk/en/products/detail/mill-max-manufacturing-corp/878-22-006-00-011101/22237152) |
| 879-20-006-00-011000 | £17.37 | £14.50 | 84 | [Digi-Key](https://www.digikey.co.uk/en/products/detail/mill-max-manufacturing-corp/879-20-006-00-011000/21326157) |
| 879-22-006-00-011101 | £22.03 | £18.39 | 118 | [Digi-Key](https://www.digikey.co.uk/en/products/detail/mill-max-manufacturing-corp/879-22-006-00-011101/22237163) |
| 878-20-006-00-012000 | £15.67 | £13.07 | 76 | [Digi-Key](https://www.digikey.co.uk/en/products/detail/mill-max-manufacturing-corp/878-20-006-00-012000/22237159) |

Lead time 4 weeks when out of stock. Mouser price and stock not read (site blocks automated requests).

### Other Maxnetic sizes

- 4 mm pitch: 2, 3, 4, 5, 6 positions only (lengths above).
- New 2.54 mm pitch line (Oct 2025), series 872 / 873 (single row, 2 to 10) and 874 / 875 (double row, 4 to 10): 5.2 A per pin (de-rated), 20 mΩ, 22 AWG max cups, stack height 10.9 mm, separation force 726 g (2 positions) down to 259 g (10 positions) ([PR717](https://www.mill-max.com/sites/default/files/external/assets/2025-10/pr717_-_.100_pitch_maxneticr_connector_lineup_ms_0.pdf)). Weaker hold and thinner wire: the 4 mm line suits power better.

**STEP models:** Mill-Max serves them only to logged-in users: `https://www.mill-max.com/products/3d-model/get-model/878-22-006-00-011101` (same pattern for each part number). Not downloaded. Datasheets and press releases are in `millmax_maxnetic/`.

---

## 2. Amphenol DuraSwap (battery swap connector)

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Halves | Battery socket AU10171110-..., vehicle plug AU10171111-... | [datasheet (archived 15 Nov 2025)](https://web.archive.org/web/20251115162301/https://cdn.amphenol-cs.com/media/wysiwyg/files/documentation/datasheet/inputoutput/duraswap.pdf) | datasheet |
| Contacts | 2 power + 6 signal, one housing size for every rating | datasheet | datasheet |
| Part number code | AU1017111**X**-**R**26**CL**LF: X 0 socket / 1 plug; R rated current A 70 A, B 50 A, C 25 A; C cable A 2.5 mm² (14 AWG, 25 A), B 10 mm² (50 A), C 16 mm² (70 A), H silicone 10 mm², Z bus bar; L length A 0.20 m, J 0.10 m, G 0.35 m, E 1.00 m, H 1.50 m | datasheet | datasheet |
| Smallest variant | 25 A: AU10171110-C26A?LF / AU10171111-C26A?LF (same body, thinner wire). Not seen in distributor stock | datasheet code table | derived |
| Stocked variant | 50 A, 0.2 m leads: AU10171110-B26BALF (£31.17, 491 in stock), AU10171111-B26BALF (£30.58, 1,387) | [Digi-Key socket](https://www.digikey.co.uk/en/products/detail/amphenol-icc-fci/AU10171110-B26BALF/22035938), [plug](https://www.digikey.co.uk/en/products/detail/amphenol-icc-fci/AU10171111-B26BALF/22035937) | datasheet |
| Signal current | 3 A | Digi-Key attribute | datasheet |
| Voltage | 120 V DC rated (Digi-Key); 500 V DC withstand | Digi-Key, datasheet | datasheet |
| IP rating | IP67 mated and unmated | datasheet | datasheet |
| Blind-mate tolerance | ±1 mm (datasheet; Digi-Key's highlight page says ±2 mm), guide pins, one-way mating | datasheet | datasheet |
| Mating cycles | 10,000 | datasheet | datasheet |
| Temperature | -20 to +90 °C | datasheet | datasheet |
| Panel fixing | metal bushes for screws | datasheet | datasheet |
| Body size, panel cutout, mating force | **not in the datasheet.** They are in Amphenol specs GS-12-1897 / GS-20-0863 and the customer drawings, which the Amphenol site did not serve (403). The earlier project note of 72 x 25 x 26 for the panel gap has no source here | - | not verified |

**STEP:** Digi-Key lists EDA / CAD models at `https://www.digikey.com/en/models/22035938` and `/22035937` (needs a browser session; not downloaded). Datasheet copy in `amphenol_duraswap/`.

---

## 3. MC4 panel-mount pair (Stäubli) and the M12 gland alternative

| Item | Socket receptacle PV-ADBP4-S2 | Plug receptacle PV-ADSP4-S2 | Source | Status |
| --- | --- | --- | --- | --- |
| Thread | M12 x 1.5 | M12 x 1.5 | [MC4 catalogue p. 11](https://www.staubli.com/content/dam/ecs/catalogs-brochures/RE/SOL-MC4-11014112-en.pdf) | datasheet |
| Overall length | 49.7 | 52.0 | catalogue drawing | datasheet |
| Length outside the panel (flange side) | **34.8** | **37.1** | catalogue drawing | datasheet |
| Length inside (threaded part, with nut) | **14.9** | **14.9** | catalogue drawing | datasheet |
| Body diameter | Ø18.8 | Ø18.8 | catalogue drawing | datasheet |
| Panel hole | Ø12.5 +0.2 / -0.4, deburred; 25 mm minimum pitch between two | same | [MA275 p. 7](https://www.staubli.com/content/dam/ecs/technical-documentation/assembly-instructions/RE/PV_MA275-en.pdf) | datasheet |
| Wall thickness | 2 to 6 mm | same | MA275 | datasheet |
| Nut | supplied; torque typically 2 N m with PV-WZ-Torque-Set. Across-flats size not printed | same | MA275 | datasheet (AF not verified; M12 x 1.5 thin nuts are usually 15 to 17 AF) |
| Contact / wire | -UR/2,5: 2.5 mm² (14 AWG), crimp opening 4.0; -UR/6: 4 to 6 mm² (12 / 10 AWG), 5.8; /10: 10 mm², 6.5. Contact is crimped then pushed in from inside | same | catalogue p. 11, MA275 | datasheet |
| Order numbers | 32.0076P0001-UR (2.5), 32.0078P0001-UR (6) | 32.0077P0001-UR (2.5), 32.0079P0001-UR (6) | catalogue | datasheet |
| Rated current (85 °C) | 22.5 A (2.5 mm²), 39 A (4 mm²), 45 A (6 mm²) | same | MA275 p. 10 | datasheet |
| IP rating | IP66 / IP68 (1 m, 1 h) **mated**, with the flat gasket outside; **IP2X unmated**: fit sealing caps PV-BVK4 / PV-SVK4 | same | MA275 | datasheet |
| Mating cycles | 100 | same | catalogue | datasheet |

| Mating cable connector | Value | Source | Status |
| --- | --- | --- | --- |
| PV-KBT4 (cable socket) length | about 60, Ø18.8 | catalogue p. 3 | datasheet |
| PV-KST4 (cable plug) length | about 62, Ø18.8 | catalogue p. 3 | datasheet |
| Cable OD range | I: 5.0 to 6.0; X: 5.5 to 7.4; II: 7.0 to 8.8 | catalogue | datasheet |
| Straight cable needed behind the gland | 20 mm minimum before any bend | MA275 p. 3 | datasheet |
| Outside the panel with a cable connector mated | about 80 = 34.8 + 62 - about 17 engagement (engagement length is not dimensioned), then 20 straight + the bend: allow **about 125 mm** square to the wall | - | assumed |
| 4 mm² (12 AWG) PV cable H1Z2Z2-K | OD 5.4 to 6.6 depending on maker (Prysmian Tecsun 6.0 to 6.6); minimum bend radius fixed 4 x OD (about 26 mm), 5 x OD (Helukabel) ; flexing 5 to 15 x OD | [Prysmian](https://www.prysmian.com/sites/www.prysmian.com/files/media/documents/Tecsun-PV-_H1Z2Z2-K.pdf), [Lapp](https://products.lappgroup.com/online-catalogue/power-and-control-cables/special-applications/photovoltaic/h1z2z2-k-optimized-version.html) | datasheet (per maker) |
| Unlocking tool PV-MS (32.6024, plastic, 2 pcs) / PV-MS-PLS (32.6058, metal) | needed to release the latch; size not printed in the tools catalogue. Leave room for a fork about 20 mm wide pushed along the connector | [tools catalogue](https://www.staubli.com/content/dam/spot/SOL-PVTools-11014090-en.pdf) | size not verified |
| Right-angle MC4 | Stäubli lists none (catalogue has straight couplers, branch plugs and panel receptacles only). No right-angle MC4 from a named maker was found; a search returned only right-angle SAE adapters | catalogue, web search | not found |

**Pigtail alternative: M12 x 1.5 cable gland, Lapp SKINTOP ST-M 12x1.5 (53111000)**

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Thread / thread length | M12 x 1.5 / 8.0 mm | [Lapp 53111000](https://www.lapp.com/en/de/skintop-st-m/skintop-str-m/p/53111000) | datasheet |
| Overall length | 30.0 mm (so about 22 outside the wall before the cable) | Lapp | datasheet |
| Spanner size | 15 mm | Lapp | datasheet |
| Clamping range | 3.5 to 7 mm (a 4 mm² PV cable at 5.4 to 6.6 fits) | Lapp | datasheet |
| IP rating | IP66, IP68 (5 bar, 30 min), IP69 | Lapp | datasheet |
| Hole | Ø12.2 to 12.5 clearance with lock nut, or tapped M12 x 1.5 | - | assumed |
| Temperature | -40 to +100 °C static, polyamide, CR / NBR seal | Rapid listing | datasheet |

Catalogue and assembly instructions are in `staubli_mc4/`. STEP: Stäubli's product pages offer CAD only through their portal (not checked, not downloaded).

---

## 4. M8 4-pin IP67 female bulkhead with leads

Pick: **Phoenix Contact 1456093, SACC-DSI-M8FS-4CON-M10/0,5** (rear mount: the body goes in from inside, O-ring flange on the inner wall, nut outside). Source for every row unless noted: [Phoenix 1456093 sheet (2014 issue, RS copy)](https://nonprod.docs.rs-online.com/e21c/0900766b812c29ce.pdf).

| Item | Value | Status |
| --- | --- | --- |
| Mounting thread | M10 x 0.75 | datasheet |
| Panel hole | Ø10.1 ±0.1 with one anti-rotation flat at 9.1 (+0.1), 0.5 x 45° chamfer | datasheet |
| Panel thickness | drawing prints "≥4"; probably means up to 4. Check on the current sheet | datasheet (ambiguous) |
| Rear of flange to mating face | 15 | datasheet |
| Thread length, O-ring seat to front | 10 | datasheet |
| Outside the wall, unmated | 10 - wall (7 for a 3 mm wall) | derived |
| Inside the wall, without leads | 5 (flange and potted back) | derived |
| Spanner sizes | flange hex 12, nut 11, front flats 9 | datasheet |
| Rating | 4 A at 40 °C, 30 V, IP67 | datasheet |
| Leads | 4 x 0.25 mm² (24 AWG) TPE, 0.5 m, brown / white / blue / black | datasheet |

Alternative: Phoenix 1453452, SACC-DSI-M 8FS-4CON-M12/0,5 (rear mount, M12 x 1 thread, 4 A, 60 V DC, IP67, 0.5 m 24 AWG, 1 to 1.5 N m; no drawing on its sheet) ([sheet](https://docs.rs-online.com/52ce/0900766b812bb227.pdf)). The M8-threaded flush type (1453481) is male, not female.

**Mating M8 4-pin male cable plug (Phoenix SAC-4P overmoulded)**

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Right-angle plug | 23.9 along the mating axis, 27.9 along the cable exit, body Ø7.5, knurl Ø10 | [1415578 sheet](https://docs.rs-online.com/2d50/A700000013577783.pdf) | datasheet |
| Straight plug length | 38.7, knurl Ø10 | [Phoenix 1681787](https://www.phoenixcontact.com/us/products/1681787/pdf) | search snippet, not opened |
| Cable OD (PVC) | 4.40 ±0.15 | 1415578 sheet | datasheet |
| Minimum bend radius | PVC fixed 5 x OD = 22; PUR moving 40 | 1415578 sheet; 1681787 snippet | datasheet / snippet |
| Outside a 3 mm wall, straight plug | 7 + 38.7 = about 46 to the cable exit, + 22 bend = **about 68** (86 with a flexing PUR cable) | - | derived, upper bound (thread overlap of about 5 mm ignored) |
| Outside a 3 mm wall, right-angle plug | 7 + 23.9 = **about 31** above the wall, 28 sideways | - | derived, upper bound |

Part numbers: 1681787 straight male with free end (PUR), 1681813 angled male with free end (PUR), 1415578 angled male to straight female 1.5 m PVC. STEP: on the Phoenix product pages (`https://www.phoenixcontact.com/us/products/1456093`); the site returned 403 to scripts, login requirement unknown.

---

## 5. IP67 USB bulkhead

No 12 mm round sealed USB-C bulkhead with a readable datasheet was found. The smallest verified part needs a Ø16 hole.

| Item | Multicomp Pro MP002445 (USB-C, 100 mm cable to a USB-C plug) | Amphenol LTW UC-31PMFY-SC7001 (USB-C, FPC tail) | Bulgin PX0843/A (USB-A, 132 mm lead) |
| --- | --- | --- | --- |
| Source | [sheet](https://www.farnell.com/datasheets/3170550.pdf) | [drawing](https://www.farnell.com/cad/2647432.pdf) | [2010 catalogue pages](https://www.farnell.com/datasheets/1864207.pdf) (low resolution) |
| Panel cutout | Ø16.0 ±0.1, two flats 14.9 ±0.1 | Ø20.8 ±0.1, one flat at 19.4 ±0.1 | Ø27.18 to 27.70 with a key |
| Thread / nut | 5/8"-27 UNS; hex 20.6 AF, 23.8 across corners | 13/16"-28 UN; hex 25.4 AF, 29.3 across corners | flange Ø38.1 |
| Panel thickness | 0.8 to 3.0 | 4.0 max | 0.8 to 5.2 |
| Length | 21.0 overall housing, then about 15 strain relief; split outside / inside not dimensioned | 22.0 overall, 16.0 threaded, about 6 on the flange side | about 16.4 behind the flange |
| Tail | Ø4.8 cable 100 ±25 to a USB-C plug (overmould 25 x 12.25 x 6.4) | FPC 47 to a 44-pin connector | 132 mm lead to a 5-way crimp housing |
| IP | IP67 (cap sold separately; unmated without the cap not stated) | IP67 unmated (on the drawing) | IP68 mated or with cap PX0733 (20.6 deep, Ø38) |
| Status | datasheet | datasheet | datasheet |

Others: MP002443 is the jack-only version (PCB header tail), MP002444 the 90° one; RS PRO 0707068 is the same family (5 A, IP67, cap 0707078). Bulgin PXP4043/C (rear mount USB-C, IP66 / 68 / 69K, cap PXP4083) and PX0472/C/A (front mount, 150 mm lead to USB-A): cutouts and depths were not in the sheets that opened.

**For the AudioMoth (micro-B, USB 2.0 = 4 wires):** the smallest sealed port is the M8 4-pin bulkhead of section 4 (Ø10.1 hole) with a made-up M8-to-micro-B lead. That cable is unshielded and not 90 Ω, so keep it short and test it. The other small option is a USB cable straight through an M12 gland (section 3). If a real USB port is wanted, MP002445 (Ø16 hole) is the smallest verified. This paragraph is a recommendation, not a datasheet fact.

---

## 6. 12 mm IP67 momentary switch with LED ring

Pick: **E-Switch PV0H240SS-331** (high actuator, solder lugs, stainless, green ring). Source: [PV0 datasheet, rev 16 Mar 2026](https://configured-product-images.s3.amazonaws.com/Datasheets/PV0.pdf). All rows datasheet.

| Item | Value |
| --- | --- |
| Thread | M12 x 0.75 |
| Panel cutout | Ø12.00 +0.20 / -0.00 |
| Panel thickness | 1 to 6 |
| Bezel | Ø14.0, 1.5 high; button Ø9.0; ring Ø7.4 |
| Height above the panel | 3.0 (high actuator), 1.5 (flat actuator) |
| Depth behind the bezel underside | 18.0 ±1.0 to the switch lug tips, **19.0 ±1.0** to the LED lug tips (subtract the wall for depth inside; add wire and bend, about 10) |
| Terminals | 2 switch + 2 LED solder lugs, 0.5 x 2.0 |
| Rating | 2 A, 36 V DC, SPST momentary, 50 mΩ |
| LED | 2.8 V at 20 mA (blue / green / white), 1.8 V at 20 mA (red / yellow / orange); needs a series resistor |
| Sealing / temperature | IP67, -40 to +85 °C |
| Nut torque / force / travel | 0.6 N m, 4 N, 1.5 mm |

- Wire-lead version: PV0HW40SS-341 (blue ring): body 15.4 behind the bezel, then 300 mm 22 AWG leads.
- The 2018 PV0 sheet says IP65 and -20 to +55 °C; only the current revision says IP67.
- Nut across-flats and thickness are not dimensioned.
- **STEP downloaded** (no login): `eswitch_pv0_step/PV0H240xx-3xx.stp`, `PV0HW40xx-3xx.stp`, plus the datasheet. From `https://configured-product-images.s3.amazonaws.com/stp3dmodels/`.

---

## 7. Breather vents

**Gore PolyVent screw-in.** Source: [Gore screw-in datasheet](https://kr.gore.com/system/files/2025-04/gore-ptv-screwin-datasheet-en.pdf). All rows datasheet; outside height = overall - thread length (derived). Note PMF100318 is the M12 x 1 Standard, not an M6 part.

| | XS PMF100600 | Standard PMF100318 (M12x1) | Standard PMF100320 (M12x1.5) | High Airflow PMF100585 | High Airflow PRO PMF300680 |
| --- | --- | --- | --- | --- | --- |
| Thread | M6 x 0.75 | M12 x 1 | M12 x 1.5 | M12 x 1.5 | M12 x 1.5 |
| Airflow at 70 mbar, ml/min | 300 | 450 | 450 | 4000 | 7600 |
| Cap diameter | 11.2 | 17 | 17 | 17 | 18.2 |
| Overall / thread length | 11.5 / 7 | 10.55 / 5 | 15.55 / 10 | 15.55 / 10 | 13.25 / 8 |
| Height outside the wall | 4.5 | 5.55 | 5.55 | 5.55 | 5.25 |
| Spanner | 10 | 16 | 16 | 16 | 16 |
| Tapped hole | M6 x 0.75, 90° chamfer to Ø8.8 | M12 x 1, 60° to Ø14.3 | M12 x 1.5, 60° to Ø14.3 | same | same |
| Plain hole with counter nut | Ø6.2 ±0.1 (nut M10510-017) | none | Ø12.2 ±0.1 (nut M10510-009) | Ø12.2 | Ø12.2 |
| Torque, N m | 0.3 | 0.7 | 0.7 | 0.7 | 1.0 |

IP65 / 66 / 67 / 68 (2 m, 1 h), IP69K except the XS. PA body, silicone O-ring, oleophobic ePTFE, -40 to +125 °C. Grey versions: PMF100319, 100321, 100586, 300681. Water entry pressure and a wall-thickness range are not given; inside protrusion = thread length - wall.

**Gore adhesive vents.** Source: [Gore VE7 / VE8 / VE9 sheet](https://docs.rs-online.com/ecc1/A700000016005812.pdf). Datasheet. Typical airflow at 70 mbar.

| ID x OD | VE8 (acrylic, 0.31 thick, inside only) | VE7 (silicone, 0.34, black) | VE9 (silicone, 0.34, white) |
| --- | --- | --- | --- |
| 2.0 x 5.0 | VE80205, 104 ml/min | VE70205, 9 | - |
| 3.3 x 7.6 | VE80308, 282 | VE70308, 25 | VE90308, 98 |
| 5.5 x 10.2 | VE80510, 784 | VE70510, 69 | VE90510, 273 |
| 8.0 x 14.0 | VE80814, 1659 | VE70814, 146 | VE90814, 578 |
| 8.9 x 19.1 | VE80919, 2053 | VE70919, 180 | VE90919, 715 |
| 12.5 x 21.5 | VE81221, 4050 | VE71221, 356 | VE91221, 1411 |

VE8 inside: IP64 / IP67. VE7 / VE9: inside IP64 / 67 / 68, outside IP64 to IP68. Hole under the vent: Ø1 mm minimum, inside the vent's ID, concentric within 0.8.

**Amphenol LTW screw vent M12.** Source: [LTW brochure](https://www.farnell.com/datasheets/2328173.pdf). Datasheet.

| Item | Value |
| --- | --- |
| Thread | M12 x 1.5 |
| Cap diameter | Ø17.1 |
| Overall / thread length | 15.8 / 10.0 (5.8 outside, derived) |
| Airflow at 70 mbar | N8001 over 1000 ml/min, N8002 over 3000, O8001 over 550, O8002 over 1000 |
| Water entry pressure | over 60 kPa |
| IP | IP68 (2 m, 60 min); IP69K except N8002 |
| Part numbers | VENT-PS1NBK-N8001 (black, no nut), VENT-PS1YBK-N8001 (black, with nut); N / Y coding from a distributor snippet |

Nut size and the recommended hole are not given for the LTW vent.

---

## 8. BatterySpace packs

Both pages were read from Internet Archive copies (the live site refused the connection). Photos were not archived, so **the face the leads leave from could not be seen**: ask BatterySpace or look at the live page.

| Item | (a) CU-K157, product 5024 | (b) CU-JAS351, product 3094 | Status |
| --- | --- | --- | --- |
| Title | LiFePO4 26650 Battery: 12.8V 6.6Ah (84.5Wh, 7A rate, 2X4S/S, Flat, 26650-3300), UN38.3 passed | LiFePO4 18650 Battery: 12.8V 4500 mAh (57.6Wh, 7A rate, 2x6S/S), UN38.3 passed | datasheet |
| URL | [page](https://www.batteryspace.com/LiFePO4-26650-Battery-12.8V-6.6Ah-84Wh-7A-rate-2X4S/S-Flat-26650-3300.aspx) ([archive 18 Apr 2026](http://web.archive.org/web/20260418125322/https://www.batteryspace.com/LiFePO4-26650-Battery-12.8V-6.6Ah-84Wh-7A-rate-2X4S/S-Flat-26650-3300.aspx)) | [page](https://www.batteryspace.com/lifepo4-18650-battery-12-8v-4500-mah-57-6wh-7a-rate-2x6s-s-flat.aspx) ([archive 14 Jun 2026](http://web.archive.org/web/20260614043830/https://www.batteryspace.com/lifepo4-18650-battery-12-8v-4500-mah-57-6wh-7a-rate-2x6s-s-flat.aspx)) | - |
| Cells | 8 x 26650 3300 mAh, 4S2P, one layer (2 x 4 side by side) | 12 x 18650 1500 mAh, 4S3P, one layer (2 x 6 side by side) | datasheet |
| Size L x W x H | **137 x 110 x 28 mm** | **132 x 109 x 19 mm** (5.20 x 4.30 x 0.75 in) | datasheet (nominal, no tolerance given; PVC wrapped) |
| Mass | 880 g | 520 g | datasheet |
| Leads | 6 wires: charge pair 8 in (203 mm) 18 AWG, discharge pair 8 in 18 AWG, fuel-gauge pair 8 in 26 AWG, open ends | 3 wires: 12 in (305 mm) 20 AWG red / black / white (white is the 10 k NTC), no connector | datasheet |
| Lead exit face | not stated | not stated | not verified |
| Protection | PCB 7 A limit + 7.3 A polyswitch | PCB 12 A limit + 7 A polyswitch + 10 k NTC | datasheet |
| Max discharge | 7.0 A (PCB) | 7.3 A (polyswitch) | datasheet |
| Charge | standard 1.32 A, **max 3.4 A**, to 14.6 V | standard 4.5 A, max 5.625 A, CC-CV to 14.6 V, stop at 225 mA | datasheet |
| Cut-off | 8 V | 9.2 V | datasheet |
| Temperature | charge 0 to 45 °C, discharge -20 to 60 °C | charge -10 to 45 °C, discharge -20 to 60 °C | datasheet |
| Cycle life | not stated | over 1000 cycles to 80 % | datasheet |
| UN38.3 | passed (in the title) | passed (in the title) | datasheet |
| Price / lead time | $136.79, build to order, 5 business days, no returns | $121.90, build to order, 5 business days, no returns | datasheet (archive dates) |

A different 4S3P 18650 listing exists ("Custom LiFePO4 18650 Battery: 12.8V 4500 mAh (57.6Wh, 14A rate)", $133.40, [page](https://www.batteryspace.com/Custom-LiFePO4-18650-Battery-12.8V-4500-mAh-57.6Wh-14A-rate.aspx)); its shape was not read. The 132 x 109 x 19 pack is CU-JAS351.

---

## 9. Board connectors: Molex Mini-Fit Jr, Micro-Fit 3.0, JST GH

molex.com refused scripted downloads; Molex drawings were read from RS / Farnell copies.

**Mini-Fit Jr (4.2 mm pitch)**

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Receptacle 39-01-2020 (2 circuits) | 5.40 wide x 9.60 across rows (11.60 with latch) x 19.60 long | [Molex 5557 catalogue page](https://www.farnell.com/datasheets/78295.pdf) | datasheet |
| Receptacle 39-01-2040 (4 circuits, 2 x 2) | 9.60 x 9.60 (11.60 with latch) x 19.60 long | same | datasheet |
| Vertical header 39-28-1023 / -1043 | 12.8 ±0.3 above the PCB; 9.6 across rows; 5.4 / 9.6 long; tail 3.5 | [SD-5566-002](https://docs.rs-online.com/a728/A700000014359318.pdf) | datasheet |
| Mated height above the PCB, vertical | **not found.** Between 19.6 and 32.4; about 23 to 26, plus 12.7 of straight wire | - | assumed |
| Wire free length behind the housing | 12.7 minimum | [AS-5557-001](https://docs.rs-online.com/3f8d/A700000014359338.pdf) | datasheet |
| Right-angle header (5569 dual row) | body 12.80 deep x 10.00 high; tail 3.5 | [Molex 5569 catalogue page](https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/MX5569D%20Connector%20(MOLEX).pdf) | datasheet for the flanged version; assumed same body for 39-30-1020 / -1040 |
| Right-angle: plug length beyond the board edge | **not found** (header overhang and engagement not dimensioned). Upper bound: 19.6 housing + 12.7 wire = 32 beyond the header mouth | - | not verified |
| Current per circuit | 16 / 18 AWG: 9 A (2 to 3 circuits), 8 A (4 to 6); 20 AWG: 7 A / 6 A | [PS-5556-001](https://www.farnell.com/datasheets/328793.pdf) | datasheet |

**Micro-Fit 3.0 (3.0 mm pitch)**

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Receptacle 43025-0200 | 3.86 wide x 6.86 across rows (7.57 with latch) x 14.00 long | [SD-43025-001](https://www.farnell.com/cad/2673247.pdf) | datasheet |
| Receptacle 43025-0400 | 6.85 x 6.86 (7.57) x 14.00 long | same | datasheet |
| Vertical header 43045-02xx / -04xx (peg, through-hole) | 9.91 above the PCB; 7.37 deep; 6.65 / 9.65 long; tail 3.18 | [SD-43045-010](https://docs.rs-online.com/655b/A700000014531989.pdf) | datasheet (table covers -0227..-0229, -0427..-0429; -0212 / -0412 not in it) |
| **Mated height above the PCB, vertical** | **17.64** (receptacle stands 7.73 above the header) | [Molex 43045-0429 sheet](https://docs.rs-online.com/8771/A700000013692906.pdf) | datasheet |
| Right-angle 43045-0400, mated height | 10.29 | [SD-43045-001](https://docs.rs-online.com/fca4/A700000008910316.pdf) | datasheet |
| Right-angle 2 circuits, mated height | 10.06 | [43045-0223 sheet](https://docs.rs-online.com/fd61/A700000014857160.pdf) | datasheet for -0223 |
| Right-angle: plug beyond the header mouth | about 7.7 (same engagement as vertical), plus wire | - | derived / assumed |
| Right-angle: header depth and board-edge offset | not found | - | not verified |
| Current | 8.5 A max per contact | Molex sheets above | datasheet |

**JST GH (1.25 mm), 4-pin.** Source: [JST GH datasheet](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf). Datasheet.

| Item | Value |
| --- | --- |
| Housing GHR-04V-S | 6.25 wide x 4.15 x 5.7 long |
| Top-entry header BM04B-GHS-TBT | 8.25 x 4.25 deep x 4.05 high; **mated height 7.3** above the PCB |
| Side-entry header SM04B-GHS-TB | 8.25 x 4.05 deep x 4.25 high; mated 7.15 from header rear to housing end, 4.35 high |
| Plug beyond the side-entry header front | about 3.1 (7.15 - 4.05), plus the wire bend (derived) |
| Current | 1.0 A at 26 AWG; wire 30 to 26 AWG |

STEP: Molex part pages list `<partnumber>_stp.zip` (site not reachable by script, login status unknown). JST not checked.

---

## 10. Raspberry Pi 5 on Pimoroni NVMe Base / NVMe Base Duo

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Pi 5 board | 85 x 56; holes 58 x 49, 3.5 from the edges, Ø2.7; USB / RJ45 overhang the edge by 3 | [Pi 5 mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf) | datasheet |
| Pi 5 PCB thickness, USB / RJ45 height, underside clearance | **not on the official drawing.** USB stack about 16 above the board top, PCB about 1.4 to 1.6 | - | assumed (measure, or take from the Pi 5 STEP) |
| NVMe Base (single) | 87.6 x 56.0, R3 corners, PCB 1.6, M.2 socket 3.2 high, **7 mm standoffs** | [Pimoroni drawing](https://cdn.shopify.com/s/files/1/0174/1800/files/nvme-hat-drawing.pdf?v=1714386681) | datasheet |
| NVMe Base kit | 4 x 7 mm M2.5 standoffs, bolts, 4 rubber feet, 35 mm flex; SSD 2230 to 2280 | [The Pi Hut](https://thepihut.com/products/nvme-base-for-raspberry-pi-5-nvme-base) | datasheet (retailer) |
| NVMe Base SSD position | on the top side of the base, between the base and the Pi | [Pimoroni guide](https://learn.pimoroni.com/article/getting-started-with-nvme-base) | datasheet |
| NVMe Base Duo kit | **4 x 12 mm M2.5 standoffs**, 2 x 5 mm M2 SSD standoffs, 4 x 20 mm pass-through bolts, 4 feet; two M-key slots, 2230 to 2280 | [Core Electronics listing](https://core-electronics.com.au/pimoroni-nvme-base-duo-for-raspberry-pi-5-pim704.html) | datasheet (retailer) |
| Duo SSD position | both drives on 5 mm standoffs on the top side, facing the Pi | [Pimoroni Duo guide](https://learn.pimoroni.com/article/getting-started-with-nvme-base-duo) | datasheet |
| Duo board size and thickness | not found (the project's 87.5 x 56 comes from retailer listings) | - | not verified |
| Stack, single Base, bottom of base PCB to top of USB, no feet | about 26 = 1.6 + 7 + 1.5 + 16 | - | derived from assumed Pi heights |
| Stack, Duo, no feet | about 31 = 1.6 + 12 + 1.5 + 16 | - | derived from assumed Pi heights |
| Rubber feet height | not found | - | not verified |
| Raspberry Pi M.2 HAT+ | on top of the Pi, 16 mm spacers, 65 x 56.5, 2230 / 2242 | [product brief](https://datasheets.raspberrypi.com/m2-hat-plus/raspberry-pi-m2-hat-plus-product-brief.pdf) | datasheet |
| Lowest profile | the single NVMe Base (adds 8.6 under the Pi PCB) is the lowest with real numbers. A top-mounted HAT cannot go lower than the 16 mm USB stack. Geekworm X1001 / X1003 and Pineboards HatDrive heights not found | - | not verified |

**STEP downloaded** (no login): `pimoroni_nvme_base_step/nvme-base-model.step` (18 MB) and the drawing PDF. No Duo model found.

---

## 11. Starlink Mini

Source unless noted: [Starlink Mini specification sheet](https://starlink.com/public-files/specification_sheet_mini_x.pdf). Datasheet.

| Item | Value |
| --- | --- |
| Dish | 298.5 x 259 x 38.5 mm |
| Mass | 1.10 kg; 1.16 kg with kickstand |
| DC input | 12 to 48 V, 60 W max, 25 to 40 W average; USB PD needs 100 W (20 V 5 A) with Starlink's USB-C to barrel cable |
| DC plug | centre positive, 5.5 OD x 2.5 pin; plug body Ø13.3 x 34.45 long |
| Operating temperature | -30 to +50 °C |
| Rating | IP67 with the DC cable and Starlink plug fitted; not IP67 with a plain RJ45 cable |
| Field of view | 110° |
| Kickstand | 132 x 61 x 25 mm |
| Orientation | "software assisted manual orienting" |

Tilt: no official tilt angle exists. The [install guide](https://www.starlink.com/public-files/installation_guide_mini_kit.pdf) only says the app raises an alert when the dish should be turned and gives an alignment tool; its sky-view figure shows 110° and a 20° elevation limit. The mobility mount guide puts it flat on a horizontal surface and says "tethering should be used in all cases". A Starlink support article (seen as search snippets only) says to set it up tilted on the kickstand, point at the part of the sky the app shows, with no alert within 5°. The kickstand's angle in degrees is not published, and flat mounting of a stationary Mini is not confirmed.

---

## 12. Inline fuse for the B pack

| Item | Value | Source | Status |
| --- | --- | --- | --- |
| Littelfuse FHM sealed MINI holder | 56 ±1.5 long between wire exits; cover dims 17.0 / 22 / 14 (axes not clear on the drawing); IP67 with cover; 32 V DC | [FHM sheet](https://www.farnell.com/datasheets/3185899.pdf) | datasheet |
| 0FHM0003ZXJS | 18 AWG TXL leads, 94 mm each side; 10 A (2019 sheet) or 20 A (2022 sheet) | same, [2022 sheet](https://www.farnell.com/datasheets/3767641.pdf) | datasheet (sheets disagree) |
| 0FHM0001ZXJ / 0FHM0003ZXJB | 14 AWG 107 mm / 16 AWG 93 mm, 20 A | FHM sheet | datasheet |
| 0FHM0003ZXJT-F5 | 18 AWG, 94 mm, ships with a 5 A fuse | FHM sheet | datasheet |
| Low-profile MINI fuse (Littelfuse 0891) | 10.9 x 3.8 x 8.73 overall, 58 V, 2 to 30 A | [0891 sheet](https://www.farnell.com/datasheets/2288831.pdf) | datasheet |
| 0891 opening times | 110 %: 100 h minimum; 135 %: 0.75 to 120 s; 200 %: 0.15 to 5 s | same | datasheet |
| Standard MINI fuse (0297) | body 10.9 x 3.8 x 8.8, about 16.3 with blades, 32 V | distributor snippets | not verified |
| Low-profile MINI in an FHM holder | made for tuning-fork terminals; fit not confirmed | - | not verified |

**Rating for 7 A max discharge, 4.5 A charge, 20 AWG leads.** Littelfuse's rule: run a fuse at no more than 75 % of its rating at 25 °C ([Fuseology guide](https://info.littelfuse.com/hubfs/Fuseology%20Design%20Guide.pdf)).

- **7.5 A MINI** if the real continuous load is 5.6 A or less: carries the 4.5 A charge at 60 %, protects 20 AWG (Molex rates 20 AWG at 6 to 7 A in a Mini-Fit).
- **10 A MINI** if the pack really runs at 7 A continuously (7 / 0.75 = 9.3 A). It opens at 13.5 A in 0.75 to 120 s, so the pack's own 7 A PCB / polyswitch trips first and the fuse only covers a hard short; keep the 20 AWG run short.
- A 5 A fuse is too small (holds 3.75 A by the rule, below the 4.5 A charge).
- For CU-K157 (max charge 3.4 A, 18 AWG leads) the same 7.5 A or 10 A choice applies.
