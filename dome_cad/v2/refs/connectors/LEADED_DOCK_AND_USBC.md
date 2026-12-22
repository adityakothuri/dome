# Leaded magnetic dock connector and outside-screwed sealed USB-C: parts research

Researched 15 Dec 2026, web only. Nothing was bought, fitted or measured. Every number below comes from the cited URL. "Derived" means my arithmetic from cited numbers, and NOT VERIFIED means I could not confirm it from a readable source. Drawing dimensions were read off the PDF drawings, rendered to images; they are as printed, in mm.

---

## Task 1: magnetic dock connector with leads already fitted to both halves

Need: 10 A continuous per pole at 50 °C ambient with margin, 2 NTC pins, axial (head-on) mating, flange or panel mount, sealed when mated, and both halves sold with flying leads (no soldering or potting).

### Summary

| Rank | Candidate (both halves) | Contacts | Power rating | Leads fitted | Sealing | Mount | Stock / price | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1** | **Rosenberger RoPD C003-B1-xxx-y (plug) + C003-BB-xxx-y (jack)** | 2 power + 4 signal | ≤ 25 A DC (pins 5-6); signal pins 3 A, 12 V | yes, FLRY 2 x 2.5 mm² + 4 x 0.35 mm², any length from 50 mm | IP64 / IP67 mated; plug IP65 unmated | square 4-hole flange, M3 countersunk screws from the front | catalogue part; C003-B1-150-C €12.12 (Epirsa); C003-BB price not found | **Recommended** |
| 1b | Rosenberger RoPD C001-11-xxx-y (plug) + C001-10-xxx-y (jack) | as above | ≤ 10 A DC | yes, 2 x 1.0 mm² (18 AWG) + 4 x 0.35 mm² | as above | same bodies' flanges as above | C001-10-500-C €25.40, C001-11-3000-C €15.39 (Epirsa) | Same family, but no current margin |
| 2 | Amphenol Ltd Stingray 7, cable assemblies CAWM...B00 (one end unterminated) | 5 contacts + USB pair (7 terminals) | 5 A per contact | yes (overmoulded cable, B00 = free end) | IP68 (2 h at 2 m) mated and unmated | wall-mount plate, 4 holes; cable leaves sideways along the face | not found at distributors (military range) | Sealed, but only 10 A per pole with 2 contacts and 22 AWG; no margin |
| 3 | Johoty custom waterproof magnetic pogo connector with cable | 1 to 4 pins (page), multi-pin custom | page says 10 A; elsewhere ≤ 50 A; conflicting | custom "solder cable" option | IP67 / IP68 claimed | custom | custom; samples from 5 sets, about 2 weeks | Custom part, no datasheet |
| 4 | Mill-Max Maxnetic 878-22-006 + 879-20-006 (current design) | 6 | 9 A max at 30 °C rise; 7.2 A derated, per pin | **no** (solder cup / tail / SMT only) | none stated | none (bare body) | stocked | Fails the "leads fitted" requirement |
| 5 | Split: Rosenberger MagCode PowerSystem port M2S111/112 + clip M2K211/212, NTC through a separate connector | 2 power | 10 A at +60 °C | **no** (clip has screw terminals; port has 6.3 mm tabs) | port front IP6K9K; clip IP40 | port Ø28 round cut-out | not checked | Fails leads and sealing; listed only because it is a 2-pole magnetic part rated 10 A |

Rejected: Multicomp Pro MP002495 / MP009810 family (5 A, 2 contacts, and "the connection itself is not waterproof"), CFE 0366 magnetic cable (6 A, no IP rating given), TE magnetic pogo cable assemblies (up to 2 A, no IP rating). Sources are in "Rejected" below.

### 1. Rosenberger RoPD cable assemblies (recommended)

RoPD (Rosenberger Power Data) is a magnetic, self-mating, pin-and-socket connector made for swapping e-bike batteries. Its cable assemblies come from the factory with wire leads, and the flange halves screw onto a panel from the front.

**Part numbers** ([flyer p. 9](https://www.rosenberger.com/fileadmin/content/headquarter/Downloads/Hybrid_Connectors/AUTO_RoPD_RoDC_Flyer_2023.pdf)):

| Role | 25 A version | 10 A version | Connector body |
| --- | --- | --- | --- |
| Battery panel plug, straight, 4-hole flange (male) | C003-B1-xxx-y | C001-11-xxx-y | M4S102-16C003A5-y / M4S102-16C001A5-y |
| Battery panel jack, straight, 4-hole flange (female) | C003-BB-xxx-y | C001-10-xxx-y | M4K110-16C003B5-y / M4K110-16C001B5-y |
| Protection cap, plug | M4Z003-000 | | |
| Protection cap, jack | 170-108-00000 | | |

- `xxx` is the cable length in mm, measured as "A". Tolerance is ±3 for 50-100 mm, ±5 for 100-1000 mm, and ±10 for 1001-2000 mm.
- `y` is the magnetic coding, B, C, D or Z. Both halves must carry the same letter.
- Example order: C003-B1-150-C.
- Sources: [C003-B1 datasheet](https://products.rosenberger.com/_ocassets/db/C003-B1-XXX-Y_DB.pdf), [C003-BB datasheet](https://products.rosenberger.com/_ocassets/db/C003-BB-XXX-Y_DB.pdf), [C001-11 datasheet](https://products.rosenberger.com/_ocassets/db/C001-11-XXX-Y_DB.pdf), [C001-10 datasheet](https://products.rosenberger.com/_ocassets/db/C001-10-XXX-Y_DB.pdf).

**Electrical** (cable assembly datasheets above):

| Item | Value |
| --- | --- |
| Pins | 1-4 signal; 5-6 power. Leads: 1 green, 2 blue, 3 orange, 4 brown, 5 red, 6 black |
| Power current | ≤ 25 A DC (C003) / ≤ 10 A DC (C001) |
| Power contact resistance | ≤ 7 mΩ |
| Power voltage | ≤ 60 V DC |
| Signal pins | 3 A per pin, 12 V, ≤ 40 mΩ initial |
| Insulation resistance | ≥ 100 MΩ |
| Lead sizes | Power: 2.5 mm² = AWG 14 (C003) or 1.0 mm² = AWG 18 (C001). Signal: 0.35 mm² = AWG 22. FLRY PVC, rated -40 to +105 °C for 3000 h |
| Operating temperature | -40 to +65 °C |

At 50 °C the C003 pair runs at 10 A against a 25 A rating. The C001 pair runs at 10 A against a 10 A rating, so it has no margin. No derating curve is published for either.

**Mechanical / environmental:**

| Item | Value | Source |
| --- | --- | --- |
| Locking | magnetic. Disengagement force min. 20 N; Maxnetic is 4.5 N min | C001-10 / C001-11 datasheets |
| Mating cycles | min. 2500 | same |
| Sealing | IP64 / IP67 mated (DIN EN 60529). Plug unmated IP65 | datasheets; [flyer p. 8](https://www.rosenberger.com/fileadmin/content/headquarter/Downloads/Hybrid_Connectors/AUTO_RoPD_RoDC_Flyer_2023.pdf) |
| Jack unmated | not stated | NOT VERIFIED |
| Mounting screws | "M3, countersunk head, non magnetic", 25 N·cm | C001-10 / C001-11 p. 3 |
| Panel cut-out, plug | Ø 25 mm | flyer p. 8 |
| Mounting depth | 20 mm with or without fastener ring | flyer p. 8 |
| Panel jacks | "square flange, flexibly seated" (floats to take up misalignment) | [rosenberger.com/product/ropd](https://www.rosenberger.com/product/ropd/) |
| Vibration (connector datasheet) | 3 axes, 6 h, 10-180 Hz, 12.38 m/s² | [M4S109 datasheet](https://mouser.com/datasheet/2/704/M4S109_400B5_Y-2935401.pdf) |

**Dimensions** (C001-11 and C001-10 datasheets, p. 2):

| Half | Flange | Hole pattern | Holes | Body behind flange | Overall |
| --- | --- | --- | --- | --- | --- |
| Plug | 28.5 square | 22 square | Ø3.2 with 90° countersink to Ø5.7 | Ø24.7 and Ø21.75 | 18.8 long; flange 3.25 |
| Jack | 38 square | 31 square | Ø3.3 with 90° countersink to Ø5.7 | Ø34.8 / Ø34.33 | depth (19) and (10) ref; flange 3.7; (7.25) ref |

The C003 bodies carry different part-number suffixes (…C003…), and I did not open their drawings, so their flanges are NOT VERIFIED to match. Cable leaves the rear of both halves, straight out.

**Price / stock:**

| Part | Price | Source |
| --- | --- | --- |
| C003-B1-150-C | €12.12 | Epirsa (Spain) |
| C003-B1-1000-C | €18.72 | Epirsa |
| C001-10-500-C | €25.40 ex tax; stock not shown | [Epirsa](https://epirsa.com/en/ropd/ropd-cable-assembled-c001-10-500-c.html) |
| C001-11-3000-C | €15.39 | Epirsa |
| C003-MC-300 (round-flange plug, related) | $32.68 at 100; not stocked; 13 weeks; active | [Digi-Key](https://www.digikey.com/en/products/detail/rosenberger/C003-MC-300/7927201) |
| C003-BB (jack) | not found | NOT VERIFIED |

The flyer says "further or customized versions and codings on request" ([flyer p. 9](https://www.rosenberger.com/fileadmin/content/headquarter/Downloads/Hybrid_Connectors/AUTO_RoPD_RoDC_Flyer_2023.pdf)).

**What it means for the Dome dock** (my reading; not a datasheet fact):

- **Hot-plug warning, the main issue.** Every RoPD datasheet says: "Power supply to Pins 5 & 6 must be deactivated unless they are completely plugged in. Power to pins 5 & 6 must only be activated upon full insertion of signal pins 1 – 4! Misuse may damage contact!"
  - The wing pack and A's bus are both live when the wing docks. RoPD expects the power path switched on only after the signal pins mate.
  - Either the board gates the wing power path, for example enabled by the NTC pair or a loop on spare pins 3-4, or the wing docks against the warning.
  - The board session removed port switches, so this needs a decision.
- **Wire sizes do not match the PCB connectors.** RoPD's 2.5 mm² power leads are larger than the 16 AWG the Mini-Fit Jr header is sized for, and its 0.35 mm² signal leads are larger than JST GH wire. Plan a short splice (butt splice or lever connector) to 16 AWG and to GH-size wire at each end. The C001 version's 1.0 mm² (18 AWG) power leads may crimp straight into Mini-Fit Jr; I did not check the terminal part number (NOT VERIFIED).
- **Size.** The jack's 38 mm flange and Ø34.8 body are much larger than the Maxnetic, so the dock pods would need redesign.
- **Panel seal.** No panel gasket is shown under either flange. Plan an O-ring or sealant bead between flange and printed wall (NOT VERIFIED).
- **Which half goes where.** Rosenberger names the plug the "battery panel plug" and the jack the "panel jack", which suggests the plug on the wing and the jack on A. The plug is IP65 unmated, and caps exist for both halves.

### 2. Amphenol Ltd Stingray 7 (sealed; borderline current)

Source: [Stingray 7 catalogue, April 2023](https://www.amphenol.co.jp/military/catalog/Stingray7.pdf).

| Item | Value |
| --- | --- |
| Contacts | "5A per contact (5 contacts)". Terminals J1-J7: two groups labelled "5A Power/Signal" and one "Data USB 2.0 or Signal". Which terminals are in which group is NOT VERIFIED (the table layout is ambiguous) |
| Per pole | 2 contacts per pole gives 10 A (derived): no margin over the fuse |
| Voltage | 8-36 V |
| Contact resistance | < 20 mΩ |
| Mating durability | > 10,000 |
| Separation force | axial 43 N; peel 7 N |
| Sealing | IP68, 2 h at 2 m. Product page claims "IP68 sealing mated and unmated" (catalogue p. 4) |
| Temperature | -55 to +85 °C |
| Contact arrangement | first-mate, last-break, so the interface stays passive until fully mated (catalogue p. 4). This suits live docking |
| Leads | Overmoulded cable assemblies `CAWM` + end A + end B + wiring + length in inches. End B `B00` = unterminated (catalogue pp. 18-19). Power conductors 22 AWG (p. 14) |
| Wall-mount female WMFxxx-00RX27 (p. 8) | plate 35.6 x 35.6; holes on 29.6 x 29.6; slot / hole width .138 in (3.5); length with cable boot 56.6; height 15.1 / 15.6 |
| Cable exit | runs along the mounting face, not through it, so it needs a separate gland into the box (from the drawing) |
| Price, stock, lead time | not found (NOT VERIFIED) |

### 3. Johoty custom waterproof magnetic pogo connector (custom order)

Source: [johotypro.com product page](https://www.johotypro.com/product/magnetic-pogo-pin-connector/); [johoty.com waterproof page](https://johoty.com/product/special-pogo-pin/waterproof-magnetic-connector).

| Item | Value |
| --- | --- |
| Current | Title says "10A"; spec table says "≤50A"; another line says "5A per pin". Conflicting |
| Sealing | "IP50 to IP67, IP68 waterproof, custom"; mated or unmated not stated |
| Magnet force | 4 to 8 N |
| Life | ≥ 10,000 cycles |
| Contact resistance | ≤ 50 mΩ per pin |
| Terminations | includes "solder cable" and wire harness forming; gauge and length not stated |
| Orders | samples from 5 sets, 2 weeks; small batch from 100 pcs |
| Not given | part numbers, drawings, flange options, price (NOT VERIFIED) |

This is the only route to a small Maxnetic-sized part with leads fitted, but every number would need a drawing and a test.

### 4. Mill-Max Maxnetic (current design, for comparison)

- Values are from `PARTS.md` section 1 in this folder, which cites the [878-22-006 datasheet](https://www.mill-max.com/products/datasheet/878-22-006-00-011101) and [PR710](https://www.mill-max.com/sites/default/files/external/assets/2024-03/pr710_-_expanded_line_of_4mm_maxneticr_connectors_ms_1.pdf):
  - 9 A max at 30 °C rise; 7.2 A derated per pin.
  - 25 mΩ.
  - 4.5 N minimum separation.
  - -55 to +80 °C.
  - No IP rating.
- Terminations are solder tail, solder cup, through-hole and SMT only. Mill-Max's [Maxnetic engineering note](https://www.mill-max.com/engineering-notebooks/maxnetic-connector-technology) was quoted this way in search results; the page itself returned 403. No pre-wired Maxnetic was found.
- Mill-Max does sell pre-wired spring pins (809 / 819 / 867 series, e.g. [867-22-002-70-501010](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/867-22-002-70-501010/11496857), 2.54 mm pitch), but these are not magnetic.

### 5. Rosenberger MagCode PowerSystem (split option, weak)

Source: [MagCode flyer](https://rna.rosenberger.com/fileadmin/content/headquarter/Downloads/Power_Connectors/AUT_MagCode_Flyer_2023.pdf).

| Item | Value |
| --- | --- |
| Parts | port M2S111-3XX (12 V) / M2S112-3XX (24 V); clip M2K211-1AE / M2K212-1AE |
| Contacts | 2 power contacts, energised only when the clip's magnets move a plate in the port |
| Current | 10 A at +60 °C (PowerSystem). The Pro version reaches 25 A at +70 °C but adds a mechanical twist lock |
| Terminations | port: 6.3 mm flat tab or solder; clip: screw terminals, max 1.5 mm² |
| Sealing | port front (installed) IP6K9K; clip IP40 mated and unmated |
| Mounting | port Ø28 cut-out; mounting depth 20 mm |
| Life | > 10,000 cycles without load; 4000 cycles at 15 A |

It fails the leads requirement and the clip is only IP40. The NTC would need a second connector.

### Rejected

- **Multicomp Pro magnetic circular, MP002495 / MP002496 / MP009810.** 2 contacts, 5.0 A, 18 AWG. The datasheet states: "While the panel mount connector and cable connectors are individually IP67 rated … the connection itself is not waterproof." Panel nut mount, 0.8-4 mm panel. Sources: [range sheet V2.2](https://www.farnell.com/datasheets/4796932.pdf), [MP002495 sheet](https://www.farnell.com/datasheets/3986567.pdf).
- **CFE 0366 magnetic cable series.** DC 24 V 6 A; 50,000 cycles; no IP rating or part numbers on the page. Source: [cfeconn.com](https://www.cfeconn.com/markets-applications/led-lighting/outdoor-lighting-magnetic-cable-series).
- **TE magnetic pogo cable assemblies.** 5 pins, "customized up to 2A"; no IP rating. Source: [te.com](https://www.te.com/en/products/cable-assemblies/copper-cable-assemblies/multimedia-cable-assemblies/magnetic-pogo-pin-cable-assemblies.html).

---

## Task 2: sealed USB-C panel socket fixed by screws from outside

Need: USB 2.0 is enough, IP67 (with cap is fine), fixed into a 2.6 mm printed wall with screws from the outside (no nut inside), and ideally a pigtail with free ends for a JST GH 5-pin (VBUS, D-, D+, GND).

**Finding: none of the sealed USB-C parts I could verify had all three of IP67, outside screws and a pre-wired pigtail.** Every verified pigtail part uses a rear nut. The one verified part that takes screws from outside, with nothing inside to reach, has PCB tails.

### Summary

| Rank | Part | Fixing | Inside termination | IP | Price / stock | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| **1** | **Amphenol MUSBR-M1C1-M1 (Digi-Key MUSBRM1C1M0x) / MUSBR-M5C1-Mx** | 2 screws from **outside**, M2.5 x 0.45 (M option) into 5.0 mm-deep threads in the connector body; holes 18.50 apart | 24-pin PCB tails (right angle M1, vertical M5): needs a small breakout PCB | IP67 between mating face and PCB side; gasket seals to the panel's inside face | MUSBRM1C1M06 £14.13, 44 in stock; MUSBRM1C130 (2-56 thread) CA$30.45, 4377 in stock | **Recommended** if a tiny adapter board is acceptable |
| 2 | GT Contact (Lucid Electronics) GT11C200-03-xx | **hex nut inside**, 5/8"-27 UNS | **free-end cable**, 100-2000 mm | IP67 | not found | Best pigtail; needs a captive nut pocket printed in the wall |
| 3 | GT Contact GT11C401-01-xx-C / Multicomp Pro MP002445 | hex nut inside | cable to a USB-C **plug** | IP67 | not found / see PARTS.md | Pigtail ends in a plug; needs a USB-C breakout inside |
| 4 | Amphenol Socapex USB3CFTV22G | square flange | solder | IP68 | £312.69, 10 in stock | Too expensive |

Rejected:

- **Amphenol LTW UC-00PFFP-QS8001.** Despite the drawing title "front fastened", its M2 x 10 screws go in from inside into posts on the enclosure floor ([drawing p. 2](https://www.amphenolltw.com/upload/prod_files/USB/2D/UC-00PFFP-QS8001.pdf)).
- **Neutrik NAUSBC-5G-FL.** D-size flange with fly lead, but IP20 and -15 to +60 °C ([datasheet](https://www.neutrik.com/en/product/nausbc-5g.pdf)).
- **Bulgin PX0472/C.** Single-hole front mount with a fixing nut on the rear (search result quoting the [TME datasheet](https://www.tme.eu/Document/4f740ff2f31f5c81d82d65c9826204bc/PX0472CC.pdf); not opened).

### 1. Amphenol MUSBR rugged USB Type-C (recommended, with a breakout board)

Sources: [drawing P-MUSBR-M1C1-XX rev F](https://www.farnell.com/cad/3132173.pdf), [MUSBR datasheet](https://www.farnell.com/datasheets/2574441.pdf).

The connector sits behind the wall on its own small PCB. Its die-cast body is threaded, so the two screws go through the wall from outside into it. Nothing inside needs to be held or reached once the board is in place.

| Item | Value |
| --- | --- |
| Ordering code | `MUSBR-M1C1-XY`: X = 3 (#2-56 UNC) or M (M2.5 x 0.45); Y = 0 (no dust cover), 1 (grey cover supplied), 5 (black cover supplied). M5C1 is the vertical version |
| Loose covers | MUSBR-2M5C-004BP (grey), MUSBR-2M5C-014BP (black) |
| Fixing | "5.00 [.197] deep threaded holes"; "Mounting screws (not supplied)" drawn on the outside of the customer panel |
| Screw length | not stated. Derived: M2.5 x 6 gives 3.4 mm thread engagement in a 2.6 mm wall, M2.5 x 7 gives 4.4 mm; both are shorter than the 5.0 mm thread |
| Panel cut-out (outside view) | slot 10.55 x 5.55 with R1.25 corners, plus 2 x Ø2.80 ±0.08 holes on 18.50 centres |
| Body | flange 23.50 ±0.25 x 8.80 ±0.25; 22.50 ref wide; 12.45 ref tall; 14.95 ref deep. Mating nose 2.60 ±0.30 (drawing p. 1) |
| Panel thickness | max not stated (NOT VERIFIED) |
| Sealing | "IP67 for seal between mating area and PCB side of connector. Gasket provides seal to inside face of enclosure panel." Gasket is conductive silicone |
| Electrical | VBUS (A4, A9, B4, B9) collectively 5 A max; B5 1.25 A; other positions 0.25 A each; contact resistance 40 mΩ max initial |
| Temperature | -40 to +105 °C |
| Shell | die-cast zinc, matte tin over nickel; contacts gold 0.76 µm |
| Stock | MUSBRM1C1M06 £14.13, 44 in stock, 14-week lead ([Digi-Key UK](https://www.digikey.co.uk/en/products/detail/amphenol-icc-commercial-products/MUSBRM1C1M06/13985169)); MUSBRM1C130 CA$30.45, 4377 in stock ([Digi-Key CA](https://www.digikey.ca/en/products/detail/amphenol-cs-commercial-products/MUSBRM1C130/5877551)) |
| "-M06" suffix | the drawing lists only cover options 0, 1 and 5, so its cover option is NOT VERIFIED |

Things to check:

- **Wall thickness.** The nose (2.60 ±0.30) must reach the outer face through a 2.6 mm wall, or a USB-C plug overmould may bottom on the wall before it fully engages. If it falls short, counterbore the outside around the slot (NOT VERIFIED).
- **Breakout board.** It needs a 24-pin through-hole footprint (drawing p. 2), two 5.1 k CC resistors (see the CC note), and a JST GH 5-pin. That is soldering on a small PCB, which the brief wanted to avoid.

### 2. GT Contact GT11C200-03-xx (pigtail, but nut inside)

Source: [GT11C200-03-XX drawing](https://www.lucidelectronics.com/wp-content/uploads/2025/04/GT11C200-03-Z3.pdf); listing at [lucidelectronics.com/product/usb-c](https://www.lucidelectronics.com/product/usb-c/).

| Item | Value |
| --- | --- |
| Product | USB 3.1 Type-C plastic panel jack (C2 size), lock, with cable |
| Cable | free cut end, plus a photo of the braid termination. Lengths: -Z1 100 (+25), -Z2 200, -Z3 300 … -01 1000 (+50), -02 2000 (+100) |
| Conductor sizes | in the cable callout, not legible (NOT VERIFIED). It is a full USB 3.1 cable, so only 4 of its wires are used (plus CC, see below) |
| Sealing | IP67 |
| Panel | thickness 0.8 to 3.0 mm. Cut-out Ø16.0 ±0.1 with a 14.9 ±0.1 flat. Thread 5/8"-27 UNS; thermoplastic hex nut |
| Torque | 9-10 kgf·cm |
| Cap | mating cap GT1C1210X2 |
| Front | 20.6 x 23.8 |
| Depth | 21.0 to the end of the boot; 7.0 / 5.0 ref |
| Hex nut size | not given (NOT VERIFIED) |
| Price / stock | not found (NOT VERIFIED) |

How to use it without reaching inside (my suggestion):

1. Print a hex pocket on the inside of the 2.6 mm wall that holds the nut and stops it turning.
2. Feed the free wire end in from outside through the hole and the nut.
3. Turn the connector body itself into the captive nut. This twists the pigtail a few turns, which is fine with free ends.
4. Measure the nut first; a printed 5/8"-27 thread is not recommended.

### 3. Pigtail to a USB-C plug (nut inside)

- **GT11C401-01-xx-C** ([drawing](https://www.lucidelectronics.com/wp-content/uploads/2025/04/GT11C401-01-Z2-C.pdf)):
  - IP67; panel 0.8 to 3.0 mm.
  - Cut-out Ø16.0 ±0.1 with a 14.9 ±0.1 flat; 5/8"-27 UNS thermoplastic hex nut; torque 9-10 kgf·cm.
  - Silicone cap included.
  - Cable 100 to 2000 mm ending in a Type-C plug, overmould 25.0 long, 12.25 OD.
  - Front Ø20.0; depth 21.0 / 17.7.
- **Multicomp Pro MP002445** (see `PARTS.md`, [sheet](https://www.farnell.com/datasheets/3170550.pdf)):
  - Ø16.0 cut-out with two 14.9 flats.
  - 100 mm cable to a USB-C plug.
  - IP67; cap sold separately.
- Both would need a USB-C receptacle breakout inside, so they are worse than option 2.

### 4. Amphenol Socapex USB3CFTV22G

Square-flange USB-C receptacle, IP68, solder termination, 5 A / 20 V, 500 cycles. £312.69, 10 in stock, 18 weeks ([Digi-Key UK](https://www.digikey.co.uk/en/products/detail/amphenol-pcd/USB3CFTV22G/18635431); [datasheet](https://www.amphenol-socapex.com/sites/default/files/media/document/2023-07/USB3CF%20TV_datasheet.pdf), not opened). Flange size and front or rear mounting are NOT VERIFIED. Listed only for completeness; the price rules it out.

### Unverified lead

TRU Components TC-12770468 (Conrad 3192617) is listed as an "IP67 USB Type-C panel mount socket, 4-hole flange", supplied with 4 screws and 4 nuts. With heat-set inserts, the nuts would not be needed. Search-result text only: the Conrad page returned 403. Its rear termination, flange size and hole spacing are all NOT VERIFIED. It is worth opening its datasheet from the [Conrad page](https://www.conrad.com/en/p/usb-type-c-panel-mount-socket-4-hole-flange-tc-12770468-tru-components-content-1-pc-s-3192617.html) by hand.

### Note on the 4-wire inside connection (USB-C CC pins)

This is my engineering note, not a datasheet fact. A USB-C receptacle wired only as VBUS, D-, D+ and GND will:

- work with a C-to-A cable, because that cable carries its own 56 k pull-up;
- not work with a C-to-C cable, because nothing terminates CC1 / CC2.

The fix depends on which way the port runs:

- **Device port** (Dome is powered or read from outside): 5.1 k from each of CC1 and CC2 to GND.
- **Host port** (Dome powers an AudioMoth or USB stick): a pull-up on CC1 and CC2 instead (56 k to 5 V is the usual default-current value).

With a free-end pigtail (option 2), fit the resistors at the pigtail end or on the PCB, using the GH's spare 5th pin. With MUSBR (option 1), they go on the breakout board.

---

## Recommendation

- **Dock connector: Rosenberger RoPD C003-B1-xxx-y (plug, on the wing) + C003-BB-xxx-y (jack, on A), same coding letter.**
  - It is the only catalogue magnetic connector found that is sold with leads on both halves, carries power and signal in one body, is rated IP67 mated, screws on with M3 countersunk screws from the front, and has 2.5x current margin (25 A against the 10 A fuse).
  - Use 2 of its 4 signal pins for the NTC. Use the other 2 for a "fully mated" loop if the board can gate the power path, which the datasheet's hot-plug warning asks for.
  - C001-11 / C001-10 is the 18 AWG, 10 A version: no margin, but no splice needed on the power side.
- **USB-C: Amphenol MUSBR-M1C1-M1 (or M5C1 vertical)** if a small breakout PCB (USB-C, two 5.1 k CC resistors, JST GH) is acceptable. It is the only verified IP67 USB-C part fixed by screws from the outside into the connector itself, with nothing to reach inside.
  - If a pre-wired pigtail matters more than "no nut", use **GT Contact GT11C200-03-Z2** (200 mm free-end cable) with its nut captured in a printed hex pocket.

## Not verified

- RoPD:
  - derating at 50 °C (none published);
  - the C003 body flange dimensions (only the C001 drawings were read);
  - jack unmated IP rating;
  - a flange-to-panel seal;
  - C003-BB price and stock; Mouser / Digi-Key stock of C001 / C003 flange parts.
- RoPD mating with both sides live. The datasheet forbids powered pins 5-6 before the signal pins have mated; actual contact damage is not quantified.
- 18 AWG (C001) crimping into the PCB's Mini-Fit Jr terminal, and 0.35 mm² into JST GH. Both need checking against the terminal part numbers on the board BOM.
- Stingray 7: price, availability, the terminal-to-group map, and whether two 5 A contacts per pole are allowed in parallel.
- Johoty: every number (marketing page with conflicting values; no drawing).
- Mill-Max having no pre-wired Maxnetic: from search-result text of a Mill-Max page that returned 403.
- MUSBR:
  - maximum panel thickness;
  - whether the 2.60 mm nose reaches through a 2.6 mm printed wall for full plug engagement;
  - screw length (my arithmetic);
  - the "-M06" suffix's cover option.
- GT11C200-03: hex nut size, cable conductor sizes, price and stock, and a distributor.
- TRU Components TC-12770468: everything except the listing title.
- No part here has been fitted, tested wet, or measured.
