# Dome A rev10: calculation report

6 November 2026. Rev10 drops the custom PCB and replaces it with modules you can buy. Every number here comes from `scripts/calc_rev10.py`, which reads `rev10/layout.json` and the rev10 STEP files. The full working is in `calc_numbers.json` and the raw tables are in `calc_tables.md`.

These are hand calculations on real CAD geometry. Nothing was simulated, printed or measured. Where a number is an estimate, it says so.

## 0. The short version

- **Everything fits in rev9's shell.** The parts, their plug and cable room, and a 25 % wiring allowance use **69 %** of A's inside space. That leaves 597 cm³ free, so no dimension of A grows.
- **The new power path:**
  - 12.8 V battery bus → **Mean Well RSDW60F-24** boost to 24 V → Starlink Mini.
  - The **Relay 3 Click** turns the boost on and off through its remote pin.
  - The **Witty Pi 5 HAT+** powers the Pi straight from 12.8 V, so no separate 5 V converter is needed.
- **Heat is fine for TEDx, not yet for the Congo.**
  - In a 22 °C room the Pi chip sits around 61 °C. Throttling starts at 80 °C.
  - It only throttles if you hold it at full load for most of an hour.
  - In 35 °C field shade, the air inside A reaches about 60 °C. That is above the battery's 45 °C charging limit.
- **Power:** one day of the current Starlink schedule uses about **324 Wh** with the Pi on all day, or **214 Wh** if the Witty Pi sleeps it between jobs.
  - A + 2B holds about 228 Wh usable, so with no sun it lasts **17 h** (Pi always on) or **26 h** (Pi scheduled).
  - The 5 A GV-5 charger can bring in about 221 Wh a day. That only covers the scheduled-Pi case.
- **Stability:** on the kickstand on a 10° slope, the system stays upright at 20°, 35° and 40° in every direction. The tightest margin is 39 mm.

## 1. Rev9 audit (step 1)

- **Your rev9 file matches the repo exactly.**
  - `Dome_P1_rev9_full_assembly.step` is byte-identical to the repo's `step/dome_p1_ground.step`.
  - It holds 23 parts plus 2 grouping nodes, which are the 25 products you counted.
  - Every bounding box matches your table to 0.0 mm. Details are in `rev9_input_audit.md`.
- **Why your sizes looked big:** the file is tilted 35° on the stand, so each box is drawn around a tilted part. The brick measures 140.6 x 85.8 x 83.6 that way, but it is really 140 x 56 x 65. The audit gives both sizes for every part.
- **Usable inside space:** 1998 cm³ in rev9, measured with real solid booleans (the box minus every printed part and the open corner pockets). Rev10's wider plate and the sensor chamber's walls take 50 cm³ of that, leaving **1949 cm³**.
- **Existing checks:** both rev9 audits re-ran clean, with all 184 checks passing and no failures. Things that were already marginal:
  - The side-pack walls are 1.6 mm, under the 2 mm rule, which was a deliberate choice.
  - Three inherited thin spots: the cord-seal lip, the adapter's key channel and the key tips.
  - The rev9 cable risers sat 0.3 mm from the shell.
  - Four of the cover screws are hidden under the folded panel.
- **Not caught by rev9: the battery leads have almost no room.**
  - The brick's protection board, where the leads come out, is at one 56 x 65 end.
  - In A, that end faces the side wall with only **3.3 mm** of space.
  - Thick 14 AWG leads cannot bend in that gap. The thin 18 AWG lead option (about 2 mm thick) can.
  - So rev10 orders the 18 AWG version, reserves the gap as a wire zone, and uses a 10 A main fuse to suit that wire size.

## 2a. Volume budget

| | cm³ | What it means |
|---|---|---|
| Usable inside space | **1949** | All the air inside A once the parts are in |
| Component envelopes | 936 | Brick 517, Pi stack 218, GV-5 reserve 64, bus + fuses 55, optional WiFi 34, relay 32, boost 14, sensor 2 |
| Keep-outs | 146 | Plug rooms, lead ends, the GV-5 ribbon, the Starlink lead, the sensor chamber, the rear port bodies |
| Wiring allowance (25 %) | 270 | The brief's rule of thumb. The lanes actually reserved in the layout total 59 cm³ |
| **Needed** | **1352** | (components + keep-outs) x 1.25 |
| **Packing efficiency** | **69 %** | Needed ÷ space |
| Free | 597 | |

**In plain words:** about two thirds of A's inside is spoken for, once you count generous room for wires. The last third is spread out in pockets rather than in one block, but the parts aren't crammed.

## 2b. Three layouts

| Layout | Fit | Heat | CG | Cables | Assembly | Total /25 |
|---|---|---|---|---|---|---|
| **A. Power bay in the tip (chosen)** | 5 | 4 | 4 | 3 | 5 | **21** |
| B. Pi stack beside the brick | 1 | 3 | 3 | 4 | 3 | 14 |
| C. Vertical stack along the adapter axis | 1 | 2 | 2 | 4 | 2 | 11 |

- **A** (chosen) keeps rev9's battery and Pi positions.
  - The boost converter, and later the GV-5, sit on the aluminium plate under the brick.
  - The bus and fuses go in the empty tip, the free space forward of the brick. So does the sensor chamber, which is printed as part of the cover.
  - The relay sits in the tail bay under the Pi.
- **B** needs 152 mm of inside width and A has 147.2, so A would grow 4.8 mm on each side. The whole system would then reach 22 mm past each dish edge.
- **C** needs 116 mm of inside depth and A has 81, so A would grow 35 mm deeper. That pushes the dish farther from the ground and puts the Pi against the dish's warm back.

**Why A:** it is the only option that fits without growing the shell, and the shell, adapter and packs are already designed and audited. The boost's heat goes straight out through the metal plate. Every new module sits on the cover, so taking the cover off brings them all out together, still connected by their wires.

## 2c. Thermal

**Power draw** (sources in `components_research.md`):
- **Pi 5:** about 3.2 W idle and 9.8 W at full load, measured by Jeff Geerling. It starts throttling at 80 °C and throttles harder at 85 °C.
- **Boost converter:** loses about 3.6 W while Starlink draws 32.5 W (90 % efficient from 12.8 V).

**Model:** two temperatures are tracked, the air inside A and the aluminium plate.
- **Walls:** heat crosses the walls at about 3.4 W/m²K. That is still air inside, 3 mm of ASA, then still air outside.
- **Area that sheds heat:** 0.063 m², measured from the CAD. That is the cover minus the plate window, plus the rear face, plus the tip, plus half of the sides (the packs cover them).
- **Dish back:** runs 10 to 15 °C above the air and leaks some heat into A's top.
- **Chip temperature:** inside air + 70 % of the Pi's power x 6 K/W for a low-profile heatsink.

| Case | Inside air | Plate | Pi chip | Throttles? | Brick over 45 °C? |
|---|---|---|---|---|---|
| TEDx, 22 °C, Pi typical, Starlink on | 42 °C | 57 °C | **61 °C** | no | no |
| TEDx, Pi at full load for an hour | 56 °C | 69 °C | 97 °C | yes | yes |
| Field 35 °C shade, Starlink off | 55 °C | 48 °C | 74 °C | no | **yes** |
| Field 35 °C shade, Starlink on, panel folded | 60 °C | 88 °C | 79 °C | close | **yes** |
| Field, full load + Starlink + charging | 78 °C | 134 °C | 119 °C | yes | yes |
| Sun on a black cover at 35 °C | 78 °C | 124 °C | 97 °C | yes | yes |
| Same, cover printed white | 68 °C | 90 °C | 87 °C | yes | yes |

How to read it:
- **TEDx is safe.**
  - The inside of A takes about **42 minutes** to warm up (its time constant), so a few minutes of heavy demo load barely moves it.
  - Only a full hour at full load reaches the throttle point. If you want a margin anyway, cap the CPU at 2.0 GHz in `config.txt`.
- **The field version needs work before January.**
  - **Pi chip:** even if A's inside stayed at 35 °C, the chip alone would sit at 76 °C at full load. To stay under 80 °C at full load, the heatsink would have to be about 2 x better (2.9 K/W) than a stick-on one. That needs a metal path from the chip to the outside of A.
  - **Battery:** the inside air sits above the 45 °C charging limit in 35 °C shade. So charging must stop when A is hot. The Relay 3 Click's spare second relay can open the PV line for that (see `VALIDATION.md`).
  - **Plate:** when the kickstand panel is folded on a tree, it covers the plate, and the plate reaches about 88 °C while Starlink runs. The boost's case is rated to 110 °C, so it survives, but its heat soaks into A. For the field, the panel needs a window over the plate, or the panel stays open.
  - **Direct sun on the cover** is the worst case of all. Keep A shaded, and print field covers in white or light grey.
- **Vent membrane:** it only balances pressure. It moves almost no heat.
- **Thermal pad:** use a 0.5 mm conductive adhesive pad under the boost (about 0.4 K/W). The plate's 3 mm aluminium spreads the heat well enough.

## 2d. Power

| Item | Typical W | Peak W | Source |
|---|---|---|---|
| Raspberry Pi 5 8 GB | 3.2 idle (4.5 average with jobs) | 9.8 | measured (Jeff Geerling) |
| Samsung 990 EVO Plus 2 TB | 0.06 | 3.0 | datasheet idle; on-Pi figure ESTIMATE |
| Witty Pi 5 HAT+ quiescent | 0.04 | 0.04 | UUGear manual |
| AudioMoth over USB | 0.1 | 0.15 | ESTIMATE |
| USB WiFi dongle (camera link, optional) | 0.8 | 1.5 | ESTIMATE |
| BME688 | 0.01 | 0.06 | Bosch datasheet |
| Relay coil (only while Starlink is on) | 0.4 | 0.4 | MIKROE |
| **Starlink Mini** | **32.5** (25 to 40) | **60** | Starlink spec |
| Boost loss | 3.6 | 8.2 | Mean Well 92 %; 90 % assumed at 12.8 V |
| GV-5 (after TEDx) | 0.002 | 2.6 | Genasun spec |

**Schedule:**
- **Upload slots:** a 15-minute slot every 2 hours is 12 x 15 min = 3 h.
- **Nightly window:** add the 1-hour nightly update window, which is never cut. That gives **4.0 h** of Starlink a day. If a slot lands inside the nightly window it gets absorbed, so 4.0 h is the worst case.
- **Boot time:** the dish needs about 3 minutes to find satellites, so the Pi turns it on 3 minutes early. That adds 13 x 3 min = **0.65 h** a day.

**Daily energy (Wh):**

| | Starlink | Pi side | Relay + standby | **Total** |
|---|---|---|---|---|
| Pi on 24 h, Starlink 32.5 W | 168 | 152 | 4 | **324** |
| Pi scheduled by the Witty Pi | 168 | 43 | 4 | **214** |
| Pi on 24 h, Starlink 40 W | 207 | 152 | 4 | 362 |

**Runtime with no sun** (90 % of each battery's label is usable):

| Batteries | Usable Wh | Pi always on | Pi scheduled |
|---|---|---|---|
| A alone, 84 Wh prototype | 76 | 5.6 h | 8.5 h |
| A + 2B, prototype | 228 | **16.9 h** | **25.5 h** |
| A + 3B, prototype | 304 | 22.6 h | 34.1 h |
| A + 2B, 97 Wh field bricks | 263 | 19.5 h | 29.4 h |
| A + 3B, field bricks | 350 | 26.0 h | 39.2 h |

**Solar** (post-TEDx risk):
- The GV-5 charges at up to 5 A, which means a 65 W panel at most. In 4 sun-hours (an estimate for open sky) that brings in about **221 Wh a day**.
- That is 102 Wh short of the always-on day, and 7 Wh ahead of the scheduled day.
- So in the field, either the Pi sleeps between jobs, or the charger moves up to a 10 A class (GV-10 or similar) with a bigger panel.
- P1 has two pack docks. A third B would need a new dock.

**Converter sizing:**
- **12 V to 5 V:** the Witty Pi 5 HAT+ does this job. It takes 6 to 30 V in and gives 5 V at up to 5 A, which is 25 W. The worst case is 14.9 W (Pi full load + SSD + AudioMoth + WiFi + relay coil), so it has **1.7 x** headroom. No separate buck is needed. Set `usb_max_current_enable=1`, because the Pi can't detect a 5 A USB-C supply on the GPIO feed.
- **12 V to 24 V:** the RSDW60F-24 is rated 60 W, against 40 W average and 60 W peak. It holds 125 to 210 % overload for start-up. At a flat 10 V battery it draws **6.8 A**, so its input fuse is 10 A.

**Wires and fuses** (drop is at peak current, out and back):

| Circuit | Fuse | Wire | Peak A | Drop | Wire rating |
|---|---|---|---|---|---|
| A brick to bus | 10 A | 18 AWG (brick lead) | 9.0 | 0.09 V (0.7 %) | 16 A |
| Bus to Powerpole L / R | 10 A each | 14 AWG | 9.0 | 0.05 V | 32 A |
| Bus to boost | 10 A | 16 AWG | 6.7 | 0.02 V | 22 A |
| Boost to Starlink | none (the converter limits its own current) | 18 AWG | 2.5 | 0.05 V | 16 A |
| Bus to Witty Pi | 5 A | 18 AWG | 2.4 | 0.03 V | 16 A |
| Bus to GV-5 battery (later) | 7.5 A | 16 AWG | 5.0 | 0.02 V | 22 A |
| PV to GV-5 (later) | 7.5 A | 16 AWG | 5.0 | 0.03 V | 22 A |

Every fuse is above its peak current and below its wire's rating, and no wire loses more than 0.7 % of the voltage.

## 2e. Mass, centre of gravity, tipping

- **Masses:**
  - Starlink Mini + A + 2 packs: **4.44 kg** (4.51 kg with the kickstand panel).
  - Starlink Mini + A alone: 2.59 kg.
  - The Mini weighs 1.10 kg according to its spec sheet.
  - Each brick is 816 g (vendor figure).
  - Printed parts are counted at 65 % of solid ASA.
- **Tipping on a 10° slope:**
  - What tips it is the centre of gravity: a 10° slope slides its shadow on the ground 16 to 24 mm toward the downhill side. The stand stays up as long as that shadow stays inside the footprint between A's tail edge and the panel's foot.
  - It stays inside in every direction at 20°, 35° and 40°, with and without packs.
  - The tightest case is 40° with packs, backward over the tail edge: **39 mm** to spare. Sideways the least is 50 mm, forward at least 118 mm.
- **Load on the adapter key:**
  - On the stand, the dish's weight pushes along the dish face toward its tail with 3.7 N at 20°, 6.2 N at 35° and 6.9 N at 40°. The v41 nose blocks take that against the dish's port-pocket wall, not the latch.
  - On a tree with the dish's top edge up, it is 10.8 N.
  - The rest of the weight, 8 to 10 N on the stand, presses the dish flat onto A. These are small loads for the v41 interface.

## 2f. Wiring

**Every cable:**

| Cable | Route | Length | Ends | Service loop | Min bend radius |
|---|---|---|---|---|---|
| Brick + / - | Down the 3.3 mm end gap, along channel L, into the bus | 230 mm | Brick's 18 AWG lead → main fuse → WAGO | 120 mm | 6 mm (18 AWG ≈ 3 x OD) |
| B left feed | Bus → tip lane → channel L → riser L → Powerpole L | 330 mm | WAGO → 10 A fuse → Powerpole 30 A contacts | 120 mm | 10 mm (14 AWG) |
| B right feed | Bus → tip lane → channel R → riser R → Powerpole R | 380 mm | as above | 120 mm | 10 mm |
| Boost in | Bus → boost input pins | 90 mm | WAGO → 10 A fuse → soldered to the pins | 0 (both on the cover kit) | 8 mm (16 AWG) |
| Starlink 24 V | Boost output pins → plate's left strip → tip → well-cover gland | 160 mm inside + 340 outside | Soldered → Starlink barrel plug | 120 mm | 6 mm |
| Witty Pi feed | Bus → channel L → riser L → Witty Pi screw terminal | 300 mm | WAGO → 5 A fuse → KF350 terminal | 120 mm | 6 mm |
| Relay control | Witty Pi pass-through header → relay | 200 mm | Dupont jumpers (5 V, GND, GPIO) | 120 mm | 3 mm |
| Relay to boost remote | Relay NC contact → channel L → boost pins 3 + 2 | 250 mm | Screw terminal → soldered | 120 mm | 4 mm (22 AWG) |
| BME688 | Sensor chamber slot → channel R → riser R → Pi | 200 mm | Qwiic / STEMMA QT 4-pin | 120 mm | 5 mm |
| AudioMoth | USB-C bulkhead → Pi USB-A | 150 mm | USB-C (panel) to USB-A | none | 25 mm (5 x OD) |
| Camera WiFi (optional) | RP-SMA bulkhead → WiFi dongle | 100 mm | RG178 pigtail | none | 18 mm |
| Power switch | Switch → Witty Pi button and LED pins | 150 mm | 4 x 24 AWG | none | 3 mm |
| PV (after TEDx) | PV gland → tail lane → GV-5 | 260 mm | Gland → 7.5 A fuse → GV-5 breakout | 120 mm | 8 mm |

**Service loops and plugging in:**
- The service loop is what lets the cover lie open beside A: every lead from the cover kit to the shell carries 120 mm of slack.
- Every plug can be fitted and removed with the cover off:
  - The cover kit modules face up once the cover lies beside A.
  - The Pi stack's underside is 95 % reachable through the open bottom. The rear 18 mm sits behind the port bodies, so put the Witty Pi's screw terminal and the relay header pins in the front 44 mm of the stack.
