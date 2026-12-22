# TEDX_DESIGN.md: Dome TEDx build, master CAD prompt and source of ground truth

Written 10 Nov 2026; updated the same day to the built and sliced `tedx-2`. Owner: Adi (Geologic Dome). Presentation: TEDx, about 23 Nov 2026.

**This file is the single source of truth for the TEDx build.** Where any other document disagrees, this file wins:
CLAUDE.md sections P1 rev10-rev13, the rev14 concepts, `bom/Dome_P1_BOM.pdf`, and the shopping plan PDF.
Section 14 lists every conflict this file resolves. The older rules that still hold (real B-rep CAD, checks, the v41
dish interface, P1P / PETG printing) are carried into this file explicitly, so nothing needs to be looked up elsewhere.

How to use this file: give the whole of it to the CAD session (Claude or a person) as its brief. Sections 1-12 are
the brief. Section 13 is the order of work; 16-18 cover printing, assembly and tests. Section 19 says what to hand back.

---

## 1. The job, in one paragraph

Build the CAD for **Dome**, a battery and compute kit that latches onto the back of a **Starlink Mini** dish. It has:
- **Dome A:** a centre enclosure holding **two BatterySpace LF-H packs standing on edge, one each side of the Raspberry Pi 5 stack**, and every electronic part.
- **Two Dome B wings:** one each side of A. Each holds **one LF-H pack lying flat**, drops on from behind and slides 12 mm up the dish to plug in.
- **A two-leg kickstand:** it folds flush into the step between A's back and the wings, and stands the dish at 19-41° on a table.

Above everything else: **minimise volume and protrusion** (depth behind the dish, hang below its bottom edge, width
past its sides) while never blocking the Starlink's ports, and using **only the parts already bought or on hand**
(section 4). Every gap is designed, every part is placed on purpose, and the result is checked in CAD before anyone prints.

## 2. Objectives, in priority order

When two objectives conflict, the higher one wins. Record every trade-off you make in the report (section 19).

1. **Minimum size.** Score each design by these, in this order, and report all of them every iteration:
   - **Depth:** the back face's height above the dish recess floor, `TOP`. The depth from the dish's sky face = `TOP + 13.0`.
   - **Hang:** how far the kit extends below the dish's bottom edge (y = -149.5).
   - **Width:** how far the kit extends past each dish side (|x| = 130).
   - **Bounding volume:** the kit's x-width × y-length × `TOP`.

   Today's baseline (section 6) is depth 92 / hang 33.5 / 26.7 past each side / 313.4 × 181.5 mm. Never make any of these worse without saying why. Find millimetres wherever a rule below allows it.
2. **Nothing is blocked.** The Starlink plug well and DC cable, every external port, every internal connector, and every fuse and screw terminal have a reserved access zone that stays empty (section 9).
3. **Only the purchased and on-hand parts** in section 4. Use all of them as specified so no purchase is wasted. Add nothing to the build.
4. **It prints and assembles.** Bambu P1P, PETG, 256 mm bed. Every part goes in from the back with its lid off. No soldering anywhere: crimp, WAGO, butt-splice, heat-set inserts only.
5. **It works.** Wiring per section 7, fused per section 7, inside the batteries' limits.
6. **It looks like a finished consumer product, angular first (SpaceX / Starlink).** Use one clean faceted massing and 45° chamfers. **Rounds are allowed only where they look better** (user, 10 Nov), for example a small edge break that feels machined. Keep one parting line per part, as few back-face fasteners as possible (flush or counterbored), the Geologic DOME logo, and graphite A with titanium-grey wings. Look comes after objectives 1-5, never before.

## 3. Rules that are not negotiable (carry into every script)

1. Real CAD only: CadQuery B-rep solids, STEP export. STL is only a print export from the solid. Never mesh-model.
2. Every printed part is exactly **one valid solid**. Check `isValid()` and count solids before `.val()`: `.val()` silently keeps only the first solid.
3. **One layout file is the single source of truth:** `tedx/layout.json`. It holds every component box, reserved zone and access zone. Scripts read it and never hard-code positions. To change a position, change the JSON and rebuild; never patch geometry.
4. Interference checks run every build:
   - parts vs housing;
   - parts vs parts;
   - parts vs reserved and access zones;
   - housing vs the Starlink STEP;
   - wall thickness (section 8);
   - the mounting paths (section 10.3).
5. Model connector bodies and their mating or plug room, not just their holes.
6. The Starlink adapter (v41 interface) is its own part.
7. Geometry first, fillets last. Audit before rendering. Never claim a print, a fit or a measurement that has not happened. Mark every dimension **V** (verified: datasheet or measured) or **A** (assumed: confirm with calipers).
8. Known OCC pitfalls on this project:
   - Booleans fail on the Starlink STEP's left half. Cut with the right half (x 0..140) and mirror about YZ.
   - `Workplane.cut(Workplane(Compound))` can give wrong results; use `Shape.cut(*solids)`.
   - The dish has overhangs (the flank lips) and paper-thin edges. Offset copies of the dish cannot keep a cavity 3 mm away from them. Use **heightfield columns** (dish surface + 3 mm laterally + 3.5 mm up, see `hf_columns` in `scripts/product_rev14.py`) for cavity floors over the dish.
   - A true `BRepOffsetAPI_MakeOffsetShape` of the dish fails.
9. This Mac has 8 GB of RAM. Run one heavy CAD job at a time. Do multi-tool booleans one tool at a time (`cut_seq`).

## 4. Parts: the only parts in the build

Everything below is bought or on hand. **Do not add parts.** Sizes marked **A** must be measured with the calipers before
the CAD is frozen (section 13, step 1).

### 4.1 Batteries (bought: 4)

| Item | Qty | Size and data | Where |
| --- | --- | --- | --- |
| BatterySpace **LF-H1P6S4R2WRH-V1** (product 12976), LiFePO4 18650 4S3P, 12.8 V nom (8.0-14.6 V), 4.5 Ah, 57.6 Wh, 500 g; PCM 7 A + 7 A PTC; charge 2.25 A std / 3.45 A max; UN38.3 | 4 | **110 × 39 × 71 mm** (vendor nominal, **A** ±1). 12 blue 18650 cells stand on the 71 axis, 6 along the 110, 2 across the 39, with a 1.8 mm board between the rows. Black PVC sleeve, open at the two 39 × 71 ends. PCM on the top cell ends. Leads: 6 in (152 mm) 18AWG red/black, leaving one 39 × 71 end at its top corner (photo). Model: `scripts/batteries_rev14.py build_LFH()` | 2 in A (on edge), 1 in each wing (flat) |

Vendor sheet (10 Nov, confirmed): 12 × LiFePO4 18650 1500 mAh in 4S3P, black PVC; 12.8 V nom, 14.6 V max charge, cut-off ≥ 8 V; 4500 mAh; 7 A PCB + 7 A polyswitch; charge 2.25 A std / **3.45 A max**; discharge 2.25 A std / 7 A max; 110 × 39 × 71; 500 g; V1 = 6" 18 AWG open leads. The design uses all of these.

**The packs arrive after the shells are printed, so every pocket is sized for the worst case, not the nominal (15.5).**
- **Fixing:** one strip of 3M VHB 5952 (1.1 mm thick) on the pack face against the **outer wall**:
  - in A, the 110 × 71 face;
  - in a wing, the 110 × 39 side.

  Nothing goes under or over a pack. No EVA is needed beside the packs.
- **Clearance per side:** 1.3 mm (A) / 1.5 mm (wings).
- **Over the top:** 1.5 mm in A and in the wings.

### 4.2 Compute, control and sensing (on hand)

| Item | Qty | Size | Notes |
| --- | --- | --- | --- |
| Raspberry Pi 5 8 GB + Pimoroni NVMe Base + SSD + **Witty Pi 5 HAT+** (top) + coin cell | 1 stack | envelope **62 × 92 × 37.5** (**V**: 85 × 56 board, ports 3 past the edge, 4 mm FFC loop at the PCIe end; NVMe Base under it) | Component side to the lid, GPIO header on +x, USB stacks at x +1.1 / +19, RJ45 at x -17.8, all facing +y (up the dish). Copper heatsink under the Witty Pi. 4 posts on the Pi 5 pattern **58 × 49** (holes in `derived.pi_holes`), M2.5 × 6 button heads into **M2.5 × 4 CNC Kitchen inserts in 4.0 mm holes**, posts 2.5 tall. Stack f 7.5..45, y -145.5..-53.5; lid underside f 77. The Pi's own USB-C is unused (the Witty Pi powers it) |
| Copper heatsink set for Pi 5 (PiShop.us, bought) | 1 set | CPU block 17 × 17 × 5 | under the Witty Pi |
| **MIKROE Relay 3 Click** (MIKROE-3357) | 1 | 57.15 × 25.4 × 17 (**V**) + **22 mm jumper room under it** (mikroBUS pins point down) | contacts rated **6 A** (screw terminals 6 A). Driven from the Pi with ELEGOO F-F jumpers. **Relay 1 NC** feeds the Starlink; **GPIO 8 HIGH turns the Starlink off** (Starlink on by default). |
| Adafruit **BME688** #5046 | 1 | **25.5 × 17.6 × 4.6** (**V**) | inside A next to the Pi's top end; reads the air the Pi heats; **no chamber**. Adafruit 4397 STEMMA QT to female-socket cable, 150 mm, onto the Pi's I2C pins. |
| AudioMoth + case | 1 | outside the kit | USB-C bulkhead, then the right-angle USB-C to micro-USB 25 cm cable outside |

### 4.3 Power wiring and protection (bought)

| Item | Qty | Use |
| --- | --- | --- |
| Littelfuse **FHAC0001ZXJ** inline ATO holder with cover | 6 + 3 spare | F1-F4 one per pack, at the pack; F5 Starlink; F6 Witty Pi (6 used). Envelope **50 × 17.2 × 29.2** with cover (**V**, datasheet), 16 AWG × 102 mm leads. Stands upright everywhere |
| Littelfuse fuses **10 A** (0287010.PXCN) | 4 + 4 | F1-F4 packs |
| Littelfuse **7.5 A** (028707.5PXCN) | 0 + 4 | spare. **F5 uses a 5 A** (below): 7.5 A is above the relay's 6 A rating |
| Littelfuse **5 A** (0287005.PXCN) | 2 + 1 | **F6 Witty Pi** and **F5 Starlink** (Mini draws 25-40 W = 2-3.5 A at 11-13 V; 5 A protects the 6 A relay) |
| **WAGO 221-415** (5-way) | as needed (25 bought) | + bus and - bus. Envelope per connector **29.9 × 18.6 × 8.3** (**V**, WAGO datasheet); two stacked over the Pi |
| BNTECHGO silicone wire **14 AWG** and **16 AWG** red/black; 18 AWG on hand | | bus and Starlink feed 14 AWG; Witty Pi and PV 16 AWG; pack leads 18 AWG (as supplied) |
| TICONN heat-shrink butt splices; HimaPro adhesive 3:1 heat shrink | | every joint (no solder) |
| **Anderson Powerpole** 30 A, unassembled (10 sets) + TRIcrimp | 2 pairs used, rest spare | one pair per wing: A half in A's ear, wing half in the wing (section 10). Also fit one pair on the charger lead. Housing pair **15.8 × 7.9 × 24.6** (**V**, PP15/45 family) |
| Starlink Mini DC cable, 25 cm (1 + 1) | 1 | **Purchase check:** the Mini's DC-in is 5.5 × **2.5**; this cable is listed as 5521 (**2.1** pin). Test-fit before building (section 15.3). Plug 34.45 long |
| LiFePO4 charger 14.6 V 5 A | 1 | charges the kit through A's Powerpole (section 7.4) |
| Bench supply 30 V 5 A, AstroAI meter | | bench tests (section 18) |

### 4.4 Ports and seals (bought)

| Item | Qty | Hole | Use |
| --- | --- | --- | --- |
| E-Switch **PV0H240SS** 12 mm momentary pushbutton | 1 + 1 | **12.4** | power / wake, to the Witty Pi switch header (see open question 12.2) |
| **IP67 USB-C panel-mount extension**, 0.3 m, 12 mm cutout | 1 | **12.4** | AudioMoth; cap with the USB-C dust plugs |
| Amphenol **VENT-PS1YBK-N8001** M12 vent | 2 + 1 | **12.4** (M12 × 1.5) | two breathers in A |
| **MOCAP M12 × 1.5 sealing plug** (+ O-ring) | 1 pack | **12.4** | blanks the **PV input hole**: plain 12.2 mm hole, plug held inside by the **spare vent's M12 × 1.5 nut** (no printed thread). MPPT in a later revision |
| **MOCAP M16 × 1.5 sealing plug** with O-ring | 1 pack | none | **spare.** The well cover has no M16 hole for TEDx (one less leak path and no printed thread); reprint the 14 min cover when Ethernet is added |
| **Second Skin butyl tape** | 1 | | seals the **Starlink DC cable slot** in the well cover (no gland) |
| **Silicone cord 1.5 mm, Shore 40-50A** | 1 m | | **A's lid seal only** (~0.66 m), 20 % squeeze. The wings use the EVA foam gasket |
| Silica gel 5 g packets | | | 2 in A, 1 per wing |

### 4.5 Fasteners and inserts (bought): where each one goes

| Item | Qty used | Where |
| --- | --- | --- |
| CNC Kitchen **M3 × 5.7** inserts | 4 (A lid) + 4 (wing lids) + 2 (wing locks) + spare | **4.0 mm** hole 7 deep, **plus a 3.2 mm tip-clearance hole 4 mm deeper** so no screw bottoms out |
| CNC Kitchen **M2.5 × 4** inserts | 4 | **4.0 mm** holes in the 2.5 mm Pi posts |
| CNC Kitchen **M4 × 8.1** inserts | 4 | 2 per kickstand leg, for the hinge's moving leaf (5.6 mm hole) |
| **M3 × 16 button head** ISO 7380 A2 | 4 | A lid. Counterbored 2 mm in the lid back, 6.0 mm through, 5.7 mm of thread in the insert |
| **M3 × 10 countersunk** ISO 10642 | 4 + 2 | wing lids (2 per wing, flush) and the **wing lock** (1 per wing, flush, under the folded leg) |
| **M3 × 8 countersunk** ISO 10642 | 0 | **spares.** The adapter is bonded (Loctite gel): v41's boss positions now sit under the packs |
| **M4 × 8 button head** ISO 7380 + **M4 hex nuts** DIN 934 | 4 + 4 nuts, 4 more screws | fixed hinge leaves to the ears (nuts captured in hex pockets under the ear top). Moving leaves to the legs (screws from below into the leg inserts; heads sit in the 3.5 mm gap) |
| **M2.5 × 6 button head** | 4 | Pi stack posts |
| **M4 × 30 socket head** | 0 | **no use in this layout (spares).** A through-bolt does not fit the 23 mm step |
| **3M Bumpon SJ5023** | 4+ | each leg tip, and two on A's bottom face (table contact on the stand) |

### 4.6 Kickstand (bought)

| Item | Qty | Use |
| --- | --- | --- |
| **Southco E6-10-224R-50** constant-torque hinge | 2 used + 1 spare | one per leg. **Leaves lie flat, side by side, when the leg is folded** (stacked leaves would need 6 mm more depth). Open size 38 × 40, leaves 38 × 15 × 3, knuckle Ø10, holes Ø4.5 at 28 (along x) × 17.8 (**V**, Southco catalogue). Torque **1.6 N·m** (2.7 reverse). Ear widened to **40 mm** to take it. Knuckle axis along x at y -23.0, f 61.43 |
| Legs | 2 | **printed PETG**, **14** × 16.5 section (FEA: 10 mm flexed 6-10 mm at the tip), **150 long**, long edges chamfered 1.5, a **38 × 14.5 × 8 head** that carries the moving leaf's two M4 × 8.1 inserts. **12 mm 45° chamfer on the pivot end** and 3 mm on the head so the leg swings 90-135° without touching the ear |

### 4.7 Print material, tape and tools (bought or on hand)
- Bambu PETG Basic black, 2 kg.
- Bambu P1P (open frame): PETG only, no ASA.
- VHB 5952, Loctite gel, Kapton tape, EVA foam 3 mm, adhesive zip-tie mounts, Dual Lock, zip ties.
- Insert tips, Klein stripper, heat gun, hex keys, iFixit kit, calipers, drill bits.

### 4.8 Not in the TEDx build (do not model as fitted)
- **Genasun GV-5-MOD-LFP MPPT: dropped from this print** (10 Nov audit). Its real size, 83.2 × 48.8 × 12.2, cannot sit over the Pi without raising A's back, because the fuse holders, WAGO bus and harness now use that space. Add it in a later revision; the PV hole stays, blanked by the MOCAP M12 plug.
- **Starlink Mini 12-30 V IP68 step-up** (after TEDx, 66 × 57 × 22): **reserve nothing**. It mounts outside A on the Starlink cable after TEDx, so it must not grow the box now.
- TRACO TEN 60, heat plate, RP-SMA / WiFi antenna, Ethernet cable, cable glands, status light pipe: all removed.

## 5. Coordinates, dish facts and the interface (all **V**, from the official Starlink STEP)

- **Dish frame** (from `references/Starlink_G4_Mini_Dish.stp`):
  - Origin at the dish centre; **x** across, **+y** toward the dish's top edge, **+z** toward the sky; the back faces -z.
  - Dish is 260 × 299, sky face at z +6.6, **bottom edge y = -149.5**, sides **|x| = 130**.
- **Heights:** `f` = mm above the recess floor (z -6.46); **z = -6.46 - f**. The dish is 13.02 thick at the recess.
- **Heightfield** of the dish back: `reports/dish_heightfield.npz` (1 mm grid). Use it for every floor:
  - `fl(box)` = (max dish height within the box grown 5 mm sideways) + 4.5, but never below `FLOOR` = 5 (adapter 3 + floor 2).
  - Anything over a slope sits at least 3 mm above the dish.
- **Recess:**
  - flat floor (f 0), trapezoid about 90 wide at the port end widening to 245 at the bottom edge;
  - flank walls about 21 mm tall at the port end, 10 at y -60, 4 at y -120;
  - flank lips overhang the recess 5.7-6.3 mm from y -4 to -56, and A slides under them;
  - the raised back beyond the flanks is about 5.3 mm (x 100-130).
- **Mounting rule found in rev14:** the dish surface under the wing area never rises when moving toward -y, so anything sliding **+y (up the dish)** clears it. Sliding along x collides by up to 8 mm.
- **Starlink ports:** two openings 12 × 10 at the recess top wall (y +12.5), facing -y. **Plug well** x -27..26, y -40..-5, f 0..12 (in the adapter). Its cover sits at f 12.3.
- **v41 interface (reuse unchanged):** A slides about 25 mm toward the ports onto the dish:
  - rails under the flank lips;
  - nose blocks under the port-pocket roof;
  - two cantilever latch teeth into the upper divots at (±23.55, -43.17);
  - a printed release key.

  Sources: `scripts/build_A_v41_cq.py`, `step/dome_A_v41_{adapter,base,release_key}.step`, `reports/dish_interface.json`. Grafted into the TEDx A in `scripts/tedx_build.py` (6.2). Verified in CAD only; first physical test in section 18, step 1.

## 6. The design: built and checked as `tedx-2` (10 Nov 2026)

**All positions live in `tedx/layout.json`, written by `scripts/tedx_layout.py`.** `scripts/tedx_build.py` reads only that file.
The numbers below are the current build for orientation. If they ever disagree with the JSON, the JSON wins; regenerate this table from it.

### 6.1 Massing (built: 81 / 81 checks, `reports/tedx/checks.md`)

| | Value | vs the rev14 kit |
| --- | --- | --- |
| Kit width | **305.8 mm** (22.9 past each dish side) | 313.4 |
| Kit length | **179.6 mm**, hangs **31.6 mm** below the dish's bottom edge | 181.5 / 33.5 |
| Depth from the dish's sky face | **93.0 mm** at A (back 80.0 above the recess floor); wings 69.9 | 92.0 |
| Bounding volume | **4.39 L** | 4.49 |
| Energy | 230.4 Wh (4 × LF-H) | |
| Kickstand | dish **40.7° to 18.7°** to the ground (legs 90-135°) | |

Depth is +0.5 mm on rev14 because each pack now has a real 1.0 mm top gap for vendor height tolerance.

| Part | Outline |
| --- | --- |
| **A** | x ±75.1, y -1.5 to -181.1, f 0.4 to 80.0. Walls 2.5, lid 2.5, **top wall 4.5** (latch end). Lid = everything above f 72.0 |
| **Ears** (A) | x ±(75.1..93.1), y -40.3..-1.5, up to f 56.43. Hold A's Powerpole half, the hinge's fixed leaf and the lock finger |
| **Wings** | x ±(75.7..152.9), same y as A, notched around the ear, up to f **56.43**. Walls 1.6. Lid = everything above f 50.43 |
| **Legs** | in the 23.1 mm step on top of each wing, flush with A's back |

### 6.2 Inside A: see `tedx/layout.json` "A"

Every part, zone and access zone is listed there, each with its box, a description and a src flag (A = assumed, V = verified).
- Two LF-H stand on edge, one each side of the Pi stack: x ±(32.3..71.3), y -177.3..-67.3, f 5..76. They sit on the flat recess floor. Starting higher puts them on the recess's slope and pushes the back to 93-96.
- Pack lead ends point **up the dish (+y)**; at the low end the pack is only 1.3 mm from the wall.
- **Top strip (y -61.6..-11.6), fuse holders upright, tops 0.3 under the lid:** F2 at x -71.4 (VHB to the side wall), F5 at x -53.1 (VHB to F2), F1 at x 25.7 (VHB to the relay cradle's wall).
- **Relay 3 Click:** top-right, x 46.0..71.4, in a **printed cradle** that is part of the A base: two end rails (the board's short ends rest on them at f 49.3) and a 1.2 mm side wall at x 44..45.2 up to f 59. 22 mm jumper room under the board; screwdriver column over its terminals.
- **BME688:** on edge against the cradle wall under F1: x 39.4..44.0, y -44..-18.5, f 29.5..47.1, STEMMA plug on the -y edge.
- **Over the Pi:** F6 (Witty VIN) at x -31..-13.8, y -125..-75, and **4 × WAGO 221-415** in two stacks back to back at x -11..18.9, y -91.6..-54.4 (each bus has 6 wires and a WAGO has 5 clamps, so each bus is two WAGOs joined by a 14 AWG link). Lever and wire access above and at both ends. The harness band (x -28.5..25.6) runs over the rest.
- **Pi USB-A plug room:** x 11..27, 40 mm past the Pi's +y edge, for the straight USB-A plug. It sits between F1 and the cable bay.
- **Starlink cable bay** over the plug well. The DC cable rises out of the butyl slot, turns -x at f 45 (R 13.5) and is spliced to F5's lead. The well cover has no other opening.
- **Bottom strip:** desiccant 28 × 20 × 10 at x 2..30, y -170..-150. The five ports (9.2) sit on a 1.2 mm inner pad.
- **No GV-5** (4.8).
- **v41 interface, grafted from the real v41 parts:**
  - Inside the v41 outline, A's bottom layer **is** the v41 adapter: latch arms, teeth that drop into the upper divots, and release-key channels.
  - Two nose blocks from the v41 base hook under the Starlink port-pocket roof.
  - The base floor has a 1.8 mm relief over each latch arm, with a 2 mm pad above it so the floor stays sealed.
  - The key channels run on to A's bottom edge (y -181.1).
  - The release key is the v41 key, 32 mm longer (`tedx_release_key`).
  - **The adapter is bonded to A's base** with Loctite gel at its perimeter and around the arms (keep the arms and slots glue-free). It cannot be screwed: v41's boss positions now sit under the packs.

### 6.3 Inside each wing: see `tedx/layout.json` "B"

- One LF-H lies flat with its PCM end toward A and its leads out of its **top** end.
- The F3 / F4 holder (50 × 17.2 × 29.2) stands upright above the pack's top end, x +17.3 from the wing's inner wall, with the desiccant packet between it and the ear. The Powerpole half is in the notch face. There is a desiccant pocket.
- Two lid bosses plus the lock column hold the lid.

### 6.4 B packs (wings): every consideration, and how this design answers it

| Consideration | Answer |
| --- | --- |
| Pack size tolerance (vendor ±1, **A**) | 1.5 mm clearance per side, 1.0 mm over the top. Measure all four packs, then fill with 3 mm EVA cut to size |
| Pack fixing | VHB 5952 on the pack's 110 × 71 face to the wing floor, plus the EVA. No straps |
| Floor over the dish | ≥ 1.2 mm everywhere (checked: the wing's inner third sits over the dish's raised back, the rest is off the dish) |
| Pack orientation | flat (39 tall). On edge it would stand 3-9 mm proud of A's back. The wing height follows the pack: `WT` = pack floor + 39 + 1.0 + 1.6 |
| Leads (6 in, 18 AWG, out of one 39 × 71 end) | the top end faces the fuse and the Powerpole, so the run is short. Butt-splice to the fuse holder lead; no solder |
| Protection | each pack has its own F3 / F4 10 A at its + lead, plus its own 7 A PCM. A fault in A cannot be fed unfused from a wing |
| Connection to A | Powerpole 30 A pair in the notch face, mating along +y. Faces 0.6 mm apart at home; 7.9 mm engagement inside the 12 mm slide. **Red to red, Anderson standard orientation; meter every face before the first mate** |
| Mounting | drop on from behind 12 mm low, slide 12 mm up the dish. Checked clear of the dish and A at every step. The wing sits past the dish edge for most of its width, so nothing scrapes |
| Retention | a finger on A's ear enters a slot in the wing during the last 12 mm. **One M3 × 10 countersunk** goes down through the wing's lock column into the finger's insert. Its head is flush, hidden under the folded leg. Carrying load: finger + screw + the Powerpole's grip; the strap takes field loads. The screw is in the lid: a wing without its lid slides off when the kit is upright (16 Nov). Wing underside starts at f 0.52 (16 Nov; was 0.4 with a 0.1 mm step that printed in the air) |
| Seal | **3 mm EVA foam gasket** (bought), cut to a 3 mm strip, stuck on a 3.0 mm land round the wall top. The lid's matching land sits 2.0 mm above it: 33 % compression, and a dark 2 mm reveal at the parting line. Cord is not used on the wings: the 1 m bought covers only A (~0.66 m). The finger slot and the Powerpole window break the seal line. Bed the Powerpole in epoxy, and seal the finger slot with a bead of Second Skin butyl. **Not IP-rated: a presentation build** |
| Lid fixings | 2 × M3 × 10 countersunk + the lock screw, flush with the back. They pass the 2 mm gasket gap, then 4.0 mm into the insert |
| Moisture | 5 g silica gel per wing, in its own pocket. No vent (small sealed volume) |
| Heat | the pack charges only at 0-45 °C. Light titanium-grey PETG; out of direct sun on stage. PETG softens around 70 °C: keep out of hot cars |
| Charging | **never charge a single wing alone at 5 A** (its maximum is 3.45 A). Charge with the wings on A, so the current splits over 4 packs |
| Handling | five 1.2 mm grip grooves across the low end of the lid (push here to slide on). About 0.5 kg pack + 0.1 kg shell per wing |
| Left / right | the left wing is the right one mirrored. Print both; the pack is the same, turned, not mirrored |
| Print | base floor down, lid back face down (PETG, P1P). Both fit 256 mm |
| Space | the big 34 mm facet on the top-outer corner removes the empty corner. All other chamfers are sized to the pack + clearance + wall |

## 7. Electrical (TEDx): netlist, fuses, gauges

### 7.1 Power
- **+BUS / -BUS:** WAGO 221-415 lever blocks in A, 14 AWG.
- **Packs:**
  - pack R (A) to F1 10 A, then +BUS;
  - pack L (A) to F2 10 A, then +BUS;
  - each wing pack to F3 / F4 10 A in the wing, through its Powerpole into A's ear, then 14 AWG to +BUS.
  - Pack leads are 18 AWG (as supplied). All negatives go to -BUS.
- **Starlink Mini:** +BUS to **F5 5 A** to **Relay 3 Click relay 1 COM**; **NC** to the Starlink DC cable (+); Starlink (-) to -BUS. 14 AWG to the splice with the 25 cm Starlink cable.
  - **GPIO 8 HIGH = Starlink off.** No boost: the Mini runs on 12-48 V straight off the 12.8 V bus.
- **Witty Pi 5 HAT+ VIN** (6-30 V): +BUS to **F6 5 A**, 16 AWG. The Witty Pi powers the Pi through the header; the Pi's USB-C is unused.
- **PV:** not wired for TEDx. The M12 hole is blanked by the MOCAP plug; the GV-5 and its fuse come in a later revision.

### 7.2 Signals (all to the Pi 5)
- **I2C** (GPIO2 SDA / GPIO3 SCL): BME688 via the STEMMA QT to female cable, plus the Witty Pi on the same bus.
- **Relay 3 Click:** jumpers for 3V3 / 5V, GND and the relay control lines. Relay 1's line is the one the code drives as **GPIO 8**.
- **Pushbutton:** to the Witty Pi switch header.
- **USB-A:** USB-C to USB-A 6 in, then the IP67 USB-C bulkhead, then the 25 cm right-angle USB-C to micro-USB, then the AudioMoth.
- **Network:** the Pi joins the Starlink Mini's WiFi (no Ethernet cable in the TEDx build).

### 7.3 Limits to design inside
- System maximum draw is **5.5 A** (Starlink 25-40 W plus the Pi). It is split over the packs; each PCM trips at 7 A.
- The relay and its terminals are rated 6 A, so F5 is **5 A** (a spare from the 5 A pack), not 7.5 A.
- **Starlink cut-off:** run the bench test (section 18, step 2). Set the Pi to switch relay 1 off a little above the dropout voltage, using the Witty Pi's voltage reading.

### 7.4 Charging (TEDx)
- Fit a **Powerpole pair to the 14.6 V 5 A charger lead**. Charge through A's ear Powerpole (one wing off). The current splits over the packs on the bus.
- **Never charge a single wing pack alone at 5 A.** Its maximum is 3.45 A; charge the wings attached to A.

## 8. Shells, walls and the angular style (the tightness rules)

| Rule | Value |
| --- | --- |
| **Style** | **Soft-faceted** (user, 10 Nov: "not too choppy / angular, but modern and futuristic"): flat faces and the big wing facet stay; **plan corners are rounded** (A bottom corners and wing bottom-outer corners up to R 7, sized from the parts inside; the facet's two ends blended with a 6 mm tangent). Back edges keep a 45° chamfer because the lids print back-face down |
| Back-edge chamfer | **one size on every back edge: the largest the tightest edge allows** (wall + clearance to the nearest part), between 1.5 and 6.0 mm. Built: **1.5 mm** (the top fuse holders sit 0.3 under the lid, so the back edge cannot take more). Computed by `max_back_chamfer` |
| Plan corners | A's bottom corners and the wings' bottom-outer corners get up to 3.0 mm. **Each wing's top-outer corner gets a big facet**, up to 34.0 mm (built 29.2: capped so an 8 mm top edge stays beside the ear notch), wherever the inside is empty. Lid-screw bosses never limit a chamfer (they merge with the wall) |
| Clearance | 0.5 mm part to part; LF-H **1.3 mm (A) / 1.5 mm (wings)** per side; 1.0 mm over pack tops |
| A walls / lid / top wall | 2.5 / 2.5 / **4.5**. The shells start at f 0.4: **nothing below the recess floor** (no divot fill, nothing hanging below the dish edge) |
| A floor over the dish | ≥ 2.0 everywhere, via heightfield columns (the dish's thin flank lips defeat offset cuts) |
| Wings | walls 1.6, floor ≥ 1.2 over the dish |
| Lid split | A at TOP - 8.0, wings at WT - 6.0. The lid carries the chamfered back edge, so the base is fully open for assembly |
| Seal | **A:** 1.5 mm cord in a 1.6 × 1.8 groove centred in a 3.4 mm rim band (wall 2.5 + 0.9). **Groove side walls 0.9 mm**: two 0.42 mm lines, printable. 1.0 × 0.6 tongue on the lid: 20 % squeeze, 92 % fill (limit 95). About 0.66 m of the 1 m bought. **Wings:** 3 mm EVA gasket, 3.0 mm lands, 2.0 mm gap, 33 % compression |
| Panel line | 0.6 × 0.6 engraved line on each lid, inset 10 (A) / 8 (wing), following the facets |
| Print | PETG on the P1P: see section 16 (sliced, every part fits) |

## 9. Access, ports and keep-outs (all checked as empty)

### 9.1 Inside
Each of these zones must stay empty:
- Starlink cable bay.
- Pi plug room.
- Relay terminal column, bus and fuse column.
- BME688 STEMMA plug.
- Witty Pi VIN terminal.
- Powerpole crimp and lead zones, in A's ears and in the wings.
- Each pack's lead exit.
- The wing fuse column.

### 9.2 Bottom-face port cluster (A, under the Pi, recessed 1.2 mm in a 61 × 40.5 bay)

**20 mm pitch across, 19.5 mm between rows.** The 17 mm spacing used before put the 17.3 mm MOCAP flange and the 17 mm vent caps 0.15 mm into each other. The wall behind the bay has a 1.2 mm inner pad, so the vents get their 2.0-3.5 mm panel. The PV hole is a printed M12 × 1.5 thread.

| Row | x -20 | x 0 | x +20 |
| --- | --- | --- | --- |
| top, f 35.5 | **PV in: MOCAP M12 plug** (MPPT later) | **M12 vent** | **pushbutton PV0H240SS** (18 behind the panel) |
| bottom, f 16 | **USB-C IP67 bulkhead** (AudioMoth; 24 deep inside) | **M12 vent** | solid wall (no opening) |

Five openings in total: four fitted for TEDx plus the PV port, plugged with the MOCAP M12. Shrink the bay to fit them. Inside, every body is 19 deep (vents 8). Outside
keep-outs, checked against the shells, wings, legs and dish:
- USB-C plug and cable 35 deep, 18 × 18;
- PV MOCAP plug head 20 deep, 18 × 18 (a gland and cable later);
- each vent cap 12 deep, 18 × 18;
- pushbutton finger 25 deep, 18 × 18.

All five used at once fit without touching (checked).

### 9.3 Mounted on the dish
Nothing in the kit may enter the Starlink port openings or the space their plugs and cable need (plug body ≤ 12 × 11 plus its bend).

## 10. Mechanisms

### 10.1 A to the dish
v41 slide-on latch, unchanged (section 5).

### 10.2 Wings to A
Drop the wing on from behind 12 mm low, then slide it 12 mm +y. The Powerpole mates in the ear, and the finger enters the wing.
Fit one **M3 × 10 countersunk** through the wing's lock column into the finger's insert. The folded leg hides it. Details: 6.4.

### 10.3 Paths that must be checked clear
- A sliding 25 mm.
- Each wing dropping on 12 mm low (60, 5 and 0 mm off the dish), then sliding up (6 mm, 1 mm, home). Each pose must clear the dish and A.
- The adapter's latch teeth ride on the dish until they drop into the divots. That is a designed flexure (v41: 1.1 % strain), so the check reports it rather than failing it.

### 10.4 Kickstand
- **Legs:** two PETG legs (**14** × 16.5, 150 long, 38 mm head, 12 mm pivot-end chamfer) on Southco E6 hinges. The leaves lie flat, side by side, when folded.
  - The fixed leaf sits on a pad on A's ear: 2 × M4 × 8 into captured nuts.
  - The moving leaf carries the leg: 2 × M4 × 8 into M4 inserts.
  - Folded, each leg lies in the step on its wing, flush with A's back, and still works with the wings removed.
- **Range, checked in CAD:** opens 90-135°. The dish then sits at **41° to 19°** to the ground, resting on A's bottom edge (Bumpons) and the leg tips (Bumpons).
  - The legs clear the dish, wings and A at every angle.
  - The centre of mass stays inside the feet: 38-74 mm margin, with 4.3 kg **estimated** masses.
  - Hinge load is 0.37-0.47 N·m per leg against the rated **1.6** (estimate; SF ≥ 3.4).
  - Leg bending is 6.7 MPa worst case (PETG about 50).

## 11. Look (applies only after sections 2-10 pass)
- **Angular:** flat faces, crisp 45° chamfers, facets that echo the Starlink dish's pyramid back. Small rounds only where they look better.
- **Colour:** A is the raised graphite block; the wings are titanium-grey, about 23 mm lower, with the 34 mm top-outer facet. The legs are light accent bars in the step.
- **Details:**
  - one parting line per part;
  - an engraved panel line following the facets;
  - the Geologic DOME logo, 0.6 mm deep on A's lid;
  - the port cluster in one chamfer-cornered recess;
  - fasteners flush or counterbored on the back faces only where nothing else fits: 4 on A, 2 + lock per wing.

## 12. Open questions (answer with measurements, don't guess)
1. The real dimensions (± tolerance) of the four LF-H packs and where their leads exit. Measure all four.
2. The four purchase checks in 15.3: Starlink DC plug (2.1 vs 2.5), the USB-C chain, the pushbutton and Witty Pi P2 (solder), F5.
3. Measure the Pi stack height with the Witty Pi and jumpers fitted (37.5 assumed to the Witty Pi's top; jumpers have their own zone).
4. Every other size is from a datasheet (15.1). Spot-check the FHAC0001ZXJ and the Relay 3 Click height when they arrive; update `tedx/layout.json` if they differ by more than 0.5 mm.

## 13. Order of work (state: `tedx-2` built with datasheet sizes, 81 / 81 checks; sliced for the P1P)

1. **Measure** (calipers): section 12, items 1, 3 and 4. Put the values in `scripts/tedx_layout.py` (PACK, PI, part boxes) with `src: "V"`.
2. Run, in order:
   - `scripts/tedx_layout.py`;
   - `scripts/tedx_build.py`: 81 checks, all must pass;
   - `scripts/tedx_print_audit.py`: re-slices into `print_tedx_P1P/`.

   Sizes, chamfers and plates update themselves.
3. **Print first:** coupon plates 07 (adapter) and 08 (well cover). Test the latch on the real Mini (section 18). Then 01-06 and 09-11.
4. **Minimise further** if the measurements allow. Report every change against 6.1:
   - pack clearance;
   - the 1.0 mm pack top gap;
   - the ear height;
   - the leg section.
5. Assemble per section 17 and test per section 18.

## 14. Conflicts this file resolves (it wins in every row)

| Older document says | TEDx truth |
| --- | --- |
| CLAUDE.md "P1 rev13 … BUILD THIS" | **Superseded.** Build this file's design. rev13 files are reference only |
| CLAUDE.md rev11 "Batteries are locked: BatterySpace product 266 … Never change them" | **Changed by Adi, 10 Nov:** 4 × LF-H1P6S4R2WRH-V1 |
| rev10/11: relay **NO** to the boost's remote pin; Starlink through a boost (RSDW60F-24 / TEN 60) | **No boost.** Relay 1 **NC** in the Starlink + feed; GPIO 8 HIGH = off; **F5 5 A** |
| rev11 15 A boost fuse; aluminium heat plate | removed |
| rev10-13 M12 gland (DC) / M16 gland (Ethernet) in the well cover | **butyl-sealed DC slot**; no M16 hole; no Ethernet cable |
| rev12 Pi post holes 3.6 mm | **4.0 mm** for CNC Kitchen M2.5 × 4 |
| rev12-13 ports: switch, PV gland, RP-SMA, AudioMoth USB-C, status LED | the five openings in 9.2 |
| rev7-13 kickstand: back panel on two hinges | two folding legs in the wing step, same Southco hinges |
| rounded edges (R_BACK fillets) in rev12-rev14 | **angular first**: 45° chamfers and facets; rounds only where they look better |
| this file's earlier draft: M3 × 8 wing lids, M3 × 16 + M4 × 30 wing lock | M3 × 10 countersunk wing lids and lock; M4 × 30 unused |
| `print_P1P_PETG/` (rev13 plates) | **superseded: print `print_tedx_P1P/`** |
| v41: adapter screwed to the base with 6 × M3 | **bonded** (Loctite gel); the M3 × 8 are spares |
| rev14 product / kit: Ethernet drop, slim Cat6, glands, GV-5 fitted, aluminium legs | per this file |
| this file's earlier drafts: GV-5 reserved over the Pi, F7 PV fuse, F5 7.5 A, fuse holder 45 × 17 × 13, WAGO 20.2 wide, hinge 2.3 N·m, legs 128 long, ports at 17 mm pitch | **GV-5 dropped; F5 5 A; real sizes per 15.1; legs 150; ports 20 mm pitch** |
| P1 ASA print settings (old BOM) | **PETG** on the P1P |
| Shopping plan v5 "battery: pick one, buy 3 + 1" | bought 4 × LF-H instead; nothing else changes |

## 15. Size and clearance audit (10 Nov 2026, datasheet sizes)

Every part box in `tedx/layout.json` now carries a datasheet size (**V**) except the LF-H tolerance, the Pi stack's real height and the desiccant packets. The layout box check finds **0 overlaps**. `scripts/tedx_build.py` passes **81 / 81**:
- every part, plug room and access column against the shells;
- parts against each other;
- the wing and A slide paths;
- the kickstand at 90 / 105 / 120 / 135°;
- the five port keep-outs, each alone and all at once.

None of the fixes below changed the outside except the battery height margin in 15.5 (+0.5 mm depth): width 305.8, length 179.6, hang 31.6, depth 93.0, 4.39 L.

### 15.1 Real sizes used

| Part | Size used (mm) | Source |
| --- | --- | --- |
| LF-H1P6S4R2WRH-V1 | 110 × 39 × 71, leads 152 (18 AWG) | vendor nominal; **measure** |
| Pi 5 + NVMe Base + Witty Pi 5 | 62 × 92 × 37.5; holes 58 × 49 | RPi mechanical drawing, Pimoroni, UUGear |
| FHAC0001ZXJ holder | 50 × 17.2 × 29.2 (upright), 16 AWG × 102 leads | Littelfuse datasheet |
| WAGO 221-415 | 29.9 × 18.6 × 8.3 each, 2 stacked | WAGO datasheet |
| Relay 3 Click | 57.15 × 25.4 × 17 + 22 jumper room (pins down) | MIKROE |
| BME688 #5046 | 25.5 × 17.6 × 4.6 + STEMMA plug 6 | Adafruit |
| Powerpole PP15/45 pair | 15.8 × 7.9 × 24.6; mated 41.2, engage 8 | Anderson |
| Southco E6-10-224R-50 | open 38 × 40, leaf 3, knuckle Ø10, holes 28 × 17.8, 1.6 N·m | Southco catalogue |
| Amphenol VENT-PS1YBK-N8001 | cap Ø17, 5.8 out, needs a 2.0-3.5 panel | Amphenol |
| MOCAP M12 / M16 plugs | flange 17.3 / 22.1, needs a female thread | MOCAP |
| PV0H240SS | 12 mm, 18 behind the panel + lugs | E-Switch |
| USB-A straight plug | 40 incl. first bend | CableCreation |
| Starlink DC plug | 34.45 long | Starlink spec |

### 15.2 What the audit changed

| Problem found | Fix |
| --- | --- |
| Fuse holders were a 45 × 17 × 13 guess; the real one is 50 × 17.2 × 29.2 | All six stand upright: three in A's top strip, F6 over the Pi, and one in each wing over the pack's top end. The wing desiccant moved between the holder and the ear |
| GV-5 (83 × 49 × 12) no longer fits over the Pi once the bus and fuses are real | **Dropped from this print** (you said only if it adds no space) |
| Pack leads exited at the low end, 1.3 mm from the wall | Packs turned: leads exit at the top end (62 mm run of 152) |
| The Pi's USB-A plug needs 40 mm | Pi moved down; a 40 mm plug room at x 11..27 |
| Relay pins point down | 22 mm jumper room under the board; relay pulled 0.6 mm in to clear A's seal band |
| F2 and the relay terminals clipped the 3.4 mm seal band | F2 moved to x -71.4, relay to 46.0..71.4, F1 to 28.6 |
| Ports at 17 mm pitch: caps overlapped by 0.15 mm, and the bay was too small for the keep-outs | **20 mm pitch, rows f 16 / 35.5**, bay 61 × 40.5, inner pad 63 × 42 |
| Vents need a 2.0-3.5 mm panel; the bay leaves 1.3 | 1.2 mm inner pad gives 2.5 |
| MOCAP plugs need female threads | superseded by section 20: PV plug held by the spare vent's nut; M16 hole removed |
| Southco hinge is 38 × 40 open; the ear was 18 wide | ear **40 wide**; leg gets a 38 mm head for the leaf screws |
| The leg's square end hit the ear past 105° | **12 mm 45° chamfer on the pivot end**, 3 mm on the head: clear to 135° |
| Wing Powerpole had no room to bend its wire | wing tongue moved to y -37.4: about 10 mm behind the housing |
| Hinge torque was assumed 2.3 N·m; the catalogue gives 1.6 | load is 0.47 max, so SF is still ≥ 3.4 |
| BME688 box touched the relay's jumper room | moved 0.5 mm |

### 15.3 Purchase checks (do these before the build day)

1. **Starlink DC cable (B0FS776PQ8)** is listed as 5521 (2.1 mm pin), but the Mini's input is 5.5 × 2.5. A 2.1 plug may not go in, or may sit loose. Try it in the Mini today. If it doesn't fit, return it for a 5525 cable; the CAD does not change.
2. **USB chain does not connect as bought.** The IP67 panel extension has a **male** USB-C inside, and the CableCreation cable is USB-A male to USB-C male: two males. The fix that adds nothing: plug the panel extension's inside USB-C into a **USB-C female to USB-A male** adapter if you have one, or replace the CableCreation cable with a USB-C female to USB-A male cable (15 cm). The CAD keeps the same 40 mm plug room and cable run either way.
3. **Power button: decided 10 Nov (Adi solders it).**
   - Solder a 2-pin header into the Witty Pi 5's P2.
   - Solder half an ELEGOO F-F jumper to each PV0H240SS lug, with heat shrink.
   - Plug the jumpers onto P2.
   - The button wakes the Pi or shuts it down cleanly. The hole and the 24 mm behind it are already in the CAD.
4. **F5 must be 5 A, not 7.5 A.** The relay and its terminals are rated 6 A. The Mini draws 2-3.5 A, so a spare 5 A fuse covers it.

### 15.4 Tightest gaps (all intended)

| Between | Gap | Why it is fine |
| --- | --- | --- |
| Packs and the walls / seal band | 1.0-1.3 mm | EVA shims; pack tolerance ±1 (measure) |
| Fuse holder tops and the lid | 0.3 mm | holders are held by VHB; the lid only touches them if a holder is mounted high |
| F1 and the relay | 0.2 mm | separate parts, both fixed; no motion |
| Pi stack and its plug / jumper zones | 0 mm | zones start at the Pi's edge by design |
| Leg at 135° and the ear | clear (0 mm³) | after the 12 mm end chamfer |
| Port keep-outs | ≥ 0.5 mm apart | 20 mm pitch |

### 15.5 Battery pockets: sized for packs you can't try first

The LF-H is 6 cells × 2 rows of 18650 standing on the 71 axis. Worst case from cell tolerance (Ø18.3 ± 0.2, 65.0 + 0.3 long), PVC wrap, nickel strip and PCM: about **111.6 × 39.6 × 72.5**.

| Pocket | Nominal pack | Largest pack it takes (probed on the printed solids, `scripts/tedx_battery_fit.py`) | What limits it |
| --- | --- | --- | --- |
| A, across (39) | 39 | **40.3** | the lid seal band on the outer side (0.3) and a lid-screw boss / the Pi on the inner side (1.0) |
| A, along (110) | 110 | **114** (right) / 116 (left) | low-end seal band (0.3), then the lead strip up to the relay cradle / F2 |
| A, height (71) | 71 | **73.2** | lid underside at 1.5 plus a 0.7 mm relief over each pack (lid skin 1.8, 1.2 under the panel line) |
| Wing, across (71) | 71 | **73.4** through the mouth, **72.6** sitting on its VHB | the gasket land steps back 1.2 beside the pack (0.3 of land left on the wall) |
| Wing, along (110) | 110 | **112.2** | low-end land (1.2) and the fuse holder (1.0, and it can move) |
| Wing, height (39) | 39 | **40.5** | lid underside |

**Found and fixed 10 Nov (final pass):** the wing's 3 mm gasket land stood 1.4 mm into the pocket on three sides, so the mouth was only 71.2 mm: a pack 0.3 mm over nominal would not have gone in, and the pack could not reach the VHB on the wall. The land now steps back beside the pack on the base and the lid. The foam strip overhangs the thinner land by about 1 mm there; it is soft. Build checks "battery worst case" hold a 111.6 x 39.6 x 72.5 pack against all four pockets.

**Re-checked 12 Nov (batteries arrive the night before Boston, no reprint possible):** the vendor page for product 12976 still gives 110 × 39 × 71, with no tolerance and no lead position. `scripts/tedx_battery_fit.py` re-run on the print solids gives the table above unchanged. No shell geometry changed.

| Pocket | Spare over nominal | Spare over the worst-case pack | Same, with the print 0.2 tight per side |
| --- | --- | --- | --- |
| A, across | 1.3 | 0.7 | 0.3 |
| A, along | 4.1 | 2.5 | 2.1 |
| A, height | 2.2 | 0.7 | 0.6 |
| Wing, across | 2.4 (1.6 on VHB) | 0.9 (0.1 on VHB) | 0.5 (leave the VHB off) |
| Wing, along | 2.2 | 0.6 | 0.2 (the fuse holder moves) |
| Wing, height | 1.5 | 0.9 | 0.8 |

**Re-checked 16 Nov (Adi: printing almost done, no more changes):** vendor page for LF-H1P6S4R2WRH still 110 × 39 × 71, 500 g, no tolerance given. `scripts/tedx_battery_fit.py` on the current solids: table above unchanged (the 16 Nov wing underside change did not touch the pocket). New `scripts/tedx_battery_gcode.py` -> `reports/tedx/battery_gcode.json` measures the pockets in the sliced g-code (every extruded line near each pack, part turned back from its plate rotation): A 114.2 × 40.45 × 73.2 (floor exact), wing 73.4 across, 40.43 tall (the wing's pack floor at print z 14.33 is off the 0.2 grid and prints 0.07 high), lid undersides 2.2 (A) and 1.5 (wing) over the nominal pack; all within 0.15 of the CAD probe. Tree supports stand inside the wing pocket in both the old and new wing-base slices: clean the pocket floor and walls. Nothing printed has been measured.

- **Battery gauge** (`scripts/tedx_gauge.py` → `step/tedx/tedx_pack_gauge.step`, plate `00g_pack_gauge`, 36 g, 1 h 26 min): an open tray with the worst-case outside, 111.6 × 39.6 × 72.5, printed on its 111.6 × 72.5 face. Two 4 mm holes in one end mark the two corners the leads can leave from. Try it in all four pockets, lids on, before and after wiring (`Dome_Construction.md` 3b).
- **Build checks** "battery worst case … print 0.2 tight per side" hold the worst-case pack grown 0.2 mm on every side against both bases and lids.
- **A across cannot be opened further:** the seal band beside the packs is already at the 0.85 mm minimum groove wall. More room means a wider A.
- **Fallbacks on the night** are in `Dome_Construction.md` step 13: file the band's corner facets (A), leave the VHB off (wing), move the fuse holder (wing).

**If a pack still comes in too tall:** its top is inside the **lid** part (A: above f 72; wings: above f 50.9). Only the lid would need reprinting (2 h / 49 min), never the base. Too wide or too long is covered by the table above.

**Which way each pack goes in** (the leads leave the end face at a corner, by the PCM):
- **A:** PCM up (toward the lid), leads at the end **up the dish (+y)**. Whichever side the lead corner falls on, both strips are reserved: `wires_lead_L` and `wires_lead_R` / `R2`, f 30 up to the lid.
- **Wings:** PCM toward A, leads at the +y end. The left wing's pack is the right one turned over, so its leads leave low instead of high. `leads_B` covers the full height.

**Wiring room now reserved and checked against the shells** (`wires_*` in `tedx/layout.json`):
- the pack lead strips;
- under F2 / F5 and under F1, for the spare 102 mm holder leads, the butt splices and the BME cable;
- a channel along the top wall, for the holder +y leads, across to the relay terminals;
- a drop down to the WAGO bus.

### 15.5b Parts audit, Pi posts and quality plates (12 Nov)

- **Pi posts changed in the CAD (12 Nov, before any print).** The NVMe Base's bolts enter from underneath, so four insert posts could not be assembled. Now: posts at (+24.5, -138) and (-24.5, -80) keep the 4.0 mm hole for an M2.5 × 4 insert and take M2.5 × 6 through the NVMe Base; posts at (-24.5, -138) and (+24.5, -80) are 8.4 mm across with a 5.6 × 3.0 pocket for the head of the kit's long bolt, which carries the 7 mm standoff, the Pi and the Witty Pi's 11 mm standoff. The posts are added after the half-mirror because they are not symmetric. Stack height unchanged (f 7.5). Head size assumed ≤ 5.2 × 2.6 (**A**, measure). Build 91 / 91, audit 58 / 58; only `tedx_A_base` changed and was re-sliced. **Not re-checked in Fusion** (Fusion was not running); the posts were probed on the STEP solid instead (holes empty, post rings present, one valid solid).
- **Not on any shopping list:** solder (power button), a USB-A male to USB-C female cable, a crimper for the butt splices (unless they are solder-seal), pliers / cutters / knife / file, isopropyl alcohol. The full kitting list is Part A of `Dome_Construction.md`.
- **Powerpole pairs used: 6** (2 ears, 2 wings, charger lead, bench lead).
- **Witty Pi 5 (from its manual):** VIN is a KF350 screw terminal; the external switch goes to the SWITCH and GND pads of the unpopulated 7-pin P2; "Default state when powered = ON" is the no-solder fallback. Add `gpio=8=op,dl` to config.txt so the Starlink stays on while the Pi boots.
- **Quality plates (12 Nov, Adi: quality only where it shows):** `scripts/tedx_quality_slice.py` slices the wing bases, the A lid, the wing lids, the stand and their three coupons (seal lid, wing notch, wing lid) at 0.10 mm layers (on the design's 0.2 mm Z grid), outer wall 45 mm/s, gyroid 25 %. The A base, adapter, well cover, key, gauge and the A-base coupons stay at 0.20 mm. Filament is **generic grey PETG** (Adi, 12 Nov), so every plate in both folders was re-sliced with the slicer's Generic PETG profile for the P1P (`reports/tedx/slice/presets_generic/`: 255 °C, bed 80 °C, max flow 12 mm³/s, fan 40-90 %); sections 4.7 and 16 still say Bambu PETG Basic black. `print_tedx_P1P/` holds this split: about 63 h, 980 g. `print_tedx_P1P_fast_0.20/` has everything at 0.20 mm (about 35 h). Unprinted: coupon `00e` is the go / no-go for the quality settings. Section 16's table describes the 0.20 mm set.

### 15.6 Power switch (decided 10 Nov)

- **Power button:** the PV0H240SS, soldered to the Witty Pi's P2 (15.3). It turns the Pi on and off. **No pull-out plug and no main switch.**
- **Relay stays NC:** Starlink is on unless the Pi holds GPIO 8 HIGH. For TEDx it stays on.
- **Field schedule (Starlink twice a day):** the Pi must stay awake, holding the relay, to keep Starlink off. If the Witty Pi powers the Pi down, the relay releases and Starlink comes on. Budget the Pi's 3-5 W around the clock for the field, or revisit NO later.
- **Fully off (transport, storage):** lid off, pull F1 and F2, unplug both wings.

### 15.5c Starlink plug path fixed (13 Nov, before the A base was printed)

Adi asked whether the Starlink cable has room. It did not. Three faults, all in section 6's plug well, all missed because `dc_plug_room` was excluded from the part-vs-shell check:

| Fault | Fix |
| --- | --- |
| A's top wall was solid between the relief (y -3.5) and the well (y -4.7) from f 3 up: the plug could not pass from the dish's port into the well | **Plug window** through the top wall, x ±17 (the adapter's cable window), f 0 to 14, corners 1.5 (`PLUG_WINDOW`) |
| The DC slot and plug zone were at x -10. In Starlink's STEP the **round DC jack is at x +7..+14** (centre f 6.5-7.1); the 13 × 10 opening at x -17..-4 is Ethernet | `dc_plug_room` moved to x 5..16; new `dc_cable_cross` zone under the cap; the slot and cable bay stay at x -10 |
| The flat well cover (f 9.8-12.3) had no ledge under it and sat inside the plug's envelope | **Well cap**: 57.6 × 36.1 × 11, stands on A's floor (f 5) round the well, clear inside to f 14, open toward the top wall, slot in the roof, feet notched over the 2 mm floor step at y -41 |

Two new build checks (93 total): cap vs A base and adapter, and a 12 dia × 34.5 plug swept from **either** port into the well. Only `tedx_A_base` and `tedx_well_cover` changed (every other STL is byte-identical); plates `01_A_base` (10 h 53 min, 289 g) and `08_well_cover` (24 min, 7 g) were re-sliced in both folders. The adapter (printed 13 Nov) is unchanged. Sections 6, 9 and 16 above still describe the old cover. Not re-checked in Fusion.

**Port and connector audit (13 Nov, Adi: "audit all ports"):** `scripts/tedx_port_audit.py` -> `reports/tedx/PORT_AUDIT.md`, 64 checks, 0 failures. It sweeps real bodies through the STEP solids instead of trusting zones: each rear port's hole size, 2.55 mm panel, flange seat, nut, body, reach to the nut and outside plug room; the Starlink plug on either port, during the 25 mm slide-on, and its cable through the cap; both Powerpole pairs in their windows with wire room; both wings over the 12 mm slide; every access zone inside A and the wings. Findings that are assembly rules, not faults: fit the lower-row ports before the upper row, and bring the outer nuts in from the centre (a lid boss overhangs them). Not settled by CAD: the DC plug's pin (2.1 vs 2.5), the USB chain's gender, the USB-C socket's nut size (17 AF assumed).

### 15.5d Wiring routed in CAD, datasheet re-check, relay and plug fixes (13 Nov, later)

**Wiring (`scripts/tedx_wiring_cad.py` -> `tedx/wiring.json`, `reports/tedx/WIRING.md`).** All 28 wires (A and a wing) are routed by A* on a 2 mm voxel grid of the real shells plus every component envelope, string-pulled, then checked every 0.5 mm against the exact STEP solids: 0 without a path, 0 touching anything. Cut lengths are in the guide (step 10). `scripts/fusion/tedx_electronics_in_fusion.py` draws them in Fusion with the electronics.

**Datasheet re-check (independent web pass; sources in the session log).** Confirmed: pack 110 x 39 x 71 (nominal, no tolerance), Pi 5, NVMe Base standoffs 7, Witty Pi 11 mm standoffs / KF350 / 6-30 V, WAGO 221-415, Relay 3 Click board 57.15 x 25.4 and 6 A terminals, BME688 25.5 x 17.6 x 4.6, Powerpole 24.6 long and 41.2 mated, Southco hinge, Amphenol vent (cap 17, 5.8 out, hole 12.2, panel 2.0-3.5), MOCAP plug, PV0H240SS (M12 x 0.75, cutout 12.0 +0.2, panel 1-6), CNC Kitchen hole sizes. Different or new:

| Item | Was | Is | Effect |
| --- | --- | --- | --- |
| FHAC0001ZXJ leads | 102 mm | **90 mm** (102 is the uncovered 0FHA) | F2's lead is short of +BUS by about 10 mm: extend it. F5 -> relay needs a pigtail anyway |
| FHAC0001ZXJ body | 50 x 17.2 x 29.2 | drawing: body 50 x 12 x 17.2, cover 20 long x 21.2 tall; closed height not dimensioned | 29.2 = 8 + 21.2 is plausible; every holder position has room below or beside it for up to 38 tall / 21 wide |
| NVMe Base | 85 long | **87.6** (2.6 past the Pi at the USB end, inside the connectors' 3 mm overhang) | none |
| PV0H240SS depth | 18 + terminals | 18 including terminals | model is on the safe side |
| Powerpole pair | 7.9 thick | 8.4 over the dovetail | windows are 8.8: 0.2 per side |
| Witty Pi KF350 | takes 16 AWG | generic KF350 is 24-18 AWG | guide: try 16, else an 18 AWG tail |
| Starlink DC plug overmold | up to 12 | unpublished; one guide says 13.3 | `PLUG_WINDOW` now x +-18.3, f 0-15; the cap is clear inside to f 15 (17 overall); passes a 13.5 plug by check and up to about 15 by geometry |
| USB-C panel socket | M12, 17 AF nut | unbranded, no drawing | the ports coupon is the check |

**Relay terminals (found by routing the wires).** The Relay 3 Click's two screw terminals take their wires from the END of the board (MIKROE manual photo). The board (57.15) fills the strip between A's top wall and pack R's pocket (61.3), so that end was 0.5 mm from the wall and no wire could go in. Moving, turning, tilting or standing the board up were all checked and do not fit (floor here is at f 27.3; pack R's tolerance and lead zone take the other end). Fix: `RELAY_POCKET`, a 2.9 mm recess in A's top wall (x 46.5-71, f 50-68, 1.6 mm of wall left, below the seal band), giving 3.4 mm; the two relay wires are **18 AWG, fitted on the bench and bent up at the terminal mouth** (guide step 10). The screws stay reachable from above. Fallback: solder the two wires to the terminal block's pins under the board.

Build 93 / 93, audit 58 / 58, port audit 64 / 64. Only `tedx_A_base` and `tedx_well_cover` changed again; `01_A_base` (10 h 54 min, 288 g) and `08_well_cover` (25 min, 7 g) re-sliced in both folders. The wing base STL's bytes vary from run to run (the mesher's fallback is not deterministic) but its volume (179.27 cm3), size and watertightness are identical, so the wing plates stand. `10_release_key` strung twice (the second time at 240 C, half speed, 4 mm brim): the cause was the export, not the settings. The key's STL lay with its tines at z 1.5..3 over empty bed (2265 mm2 of unsupported overhang in `print_audit.md`, which nothing gated on). `tedx_build.py` now flips it tines down (bed contact 3645 mm2, overhang 0), it is re-sliced with the standard `petg_plain` (24 min, 8.6 g, `reports/tedx/slice/release_key_v3/`), and `tedx_print_audit.py` fails any no-support part with a floating patch over 500 mm2 (the other parts' largest is 334, a groove roof). `presets_key/` is obsolete. Adi, 13 Nov: no wing / battery re-orientation; keep the layout as it is.

## 16. Printing on the Bambu Lab P1P (sliced and checked)

**Printer:** P1P, 0.4 mm nozzle, textured PEI plate, open frame. **Build volume 256 × 256 × 250 mm. Every part fits.**
**Material:** Bambu PETG Basic, black, 2 kg bought, **847 g used** (coupons included). PETG because the P1P has no enclosure (ASA warps). PETG softens near 70 °C: keep the kit out of hot cars.

**Settings:** OrcaSlicer 2.4.2 with the project presets in `reports/rev13/slice/presets`:
- 0.20 mm layers, 4 walls, 5 top / 5 bottom, 20 % infill;
- nozzle 255 °C, bed 70 °C, cooling as Bambu PETG;
- supports: `petg_shell` = tree (auto), 40° threshold, for the two bases; `petg_plain` = none, for everything else.

Dry the PETG (65 °C, 6 h) if the spool has been open. Clean the PEI with soap and water before the logo plate.

**Plates** (`print_tedx_P1P/NN_part.gcode.3mf`, open in Bambu Studio and send). About **32 h 59 min** of printing in total, coupons included:

| # | part | on the bed (mm) | lies | supports | time | g |
| --- | --- | --- | --- | --- | --- | --- |
| 00a | `coupon_ports` | 68.0 × 7.7 × 46.0 | as the A base (holes sideways) | none | 57m 12s | 8.35 |
| 00b | `coupon_seal_base` | 26.0 × 10.0 × 16.0 | rim up | none | 23m 47s | 1.81 |
| 00c | `coupon_seal_lid` | 26.0 × 15.0 × 8.6 | back face down | none | 16m 22s | 1.78 |
| 00d | `coupon_ear` | 44.0 × 49.4 × 58.5 | as the A base | tree, auto, 40° | 2h 8m 47s | 37.72 |
| 00e | `coupon_wing_notch` | 54.0 × 34.5 × 50.4 | as the wing base | tree, auto, 40° | 1h 36m 41s | 20.48 |
| 00f | `coupon_wing_lid` | 54.0 × 34.5 × 5.6 | back face down | none | 16m 43s | 4.2 |
| 01 | `A_base` | 230.2 × 193.5 × 69.0 | dish side down | tree, auto, 40° | 10h 52m 56s | 285.6 |
| 02 | `wing_R_base` | 77.2 × 179.6 × 50.5 | dish side down | tree, auto, 40° | 4h 39m 40s | 117.73 |
| 03 | `wing_L_base` | 77.2 × 179.6 × 50.5 | dish side down (own file: its logo is not mirrored) | tree, auto, 40° | 4h 37m 37s | 117.5 |
| 04 | `A_lid` | 150.2 × 179.6 × 8.6 | back face (logo) down | none | 2h 6m 12s | 83.61 |
| 05 | `wing_R_lid` | 77.2 × 179.6 × 5.6 | back face down | none | 49m 38s | 25.95 |
| 06 | `wing_L_lid` | 77.2 × 179.6 × 5.6 | back face down (mirror of R) | none | 49m 45s | 25.95 |
| 07 | `adapter` | 150.2 × 179.6 × 4.2 | flat (A-side) face down, latch teeth up | none | 1h 29m 54s | 61.85 |
| 08 | `well_cover` | 52.6 × 34.6 × 2.5 | flat | none | 13m 57s | 4.46 |
| 09 | `leg_R` | 38.0 × 150.0 × 16.5 | on its 10 mm side | none | 44m 34s | 21.22 |
| 10 | `leg_L` | 38.0 × 150.0 × 16.5 | on its 10 mm side (mirror of R) | none | 44m 33s | 21.22 |
| 11 | `release_key` | 86.0 × 154.9 × 3.0 | flat | none | 21m 46s | 7.86 |

**Print order:**
- **07 and 08 first** (2 h): fit the adapter onto the real Mini before anything else (section 18, step 1).
- **Then 01 A base** (9 h, overnight).
- **Then 02 / 03 wings** (4.6 h each), 04 the A lid, 05 / 06 the wing lids, 09 / 10 the legs, 11 the key.

**Print rules this design keeps** (checked or built in):
- Minimum wall 0.85 mm: two lines. The seal-groove side walls are 0.9.
- Overhangs over 45° only where the plate list says tree supports.
- Lids print back face down, so the logo and panel line are crisp.
- Countersinks open onto the bed (45° cone) and counterbores bridge.
- Hex nut pockets bridge from below.
- Slide and finger clearances are 0.4 mm for PETG.
- Insert holes are 4.0 (M3 / M2.5) and 5.6 (M4), each 7-10 deep, plus a 3.2 mm tip-clearance hole.

**After printing:**
- Remove the supports. Check the latch teeth and the tines on the key slide freely.
- Melt in the CNC Kitchen inserts at **230 °C for PETG**, pressing straight down with the heat-set tip.
- Ream the PP windows only if a housing will not push in.

Audit: `reports/tedx/print_audit.md`. To re-slice after a change, run `scripts/tedx_print_audit.py`.

## 17. Assembly (short form; the full picture guide is [`Dome_Construction.md`](Dome_Construction.md))

1. **Inserts:** heat-set all inserts:
   - A: 4 lid bosses and 4 Pi posts;
   - the ears: 2 finger inserts, plus 4 M4 nuts pressed into their hex pockets;
   - each wing: 2 lid bosses;
   - each leg: 2 × M4 × 8.1.
2. **Adapter:** bond it to A's base with Loctite gel round its perimeter. Keep glue off the latch arms, their slots and the key channels. Clamp for 1 h.
3. **Well cover:** fit it with the Starlink DC cable through the slot, and seal the slot with butyl.
4. **Ports:** fit the MOCAP M12 (PV), 2 vents, pushbutton and USB-C bulkhead with their nuts inside.
5. **A packs:**
   - Meter each pack; it should read 12.8-13.4 V.
   - Fit F1 / F2 holders on the + leads (fuses out).
   - Stand each pack on edge, PCM toward the lid, with VHB to the side wall and EVA shims.
6. **Electronics:**
   - Pi stack on its posts (copper heatsink on the CPU under the Witty Pi).
   - Relay 3 Click and the bus / fuse block in the top-left; BME688 top-right with STEMMA to the Pi.
   - Jumpers from the relay to the Pi (relay 1 control = GPIO 8).
   - Desiccant.
7. **Wiring:** per section 7, all WAGO or butt-splice:
   - DC cable +: F5 5 A, relay COM, NC, Starlink +;
   - Witty VIN: F6 5 A;
   - +BUS / -BUS.

   Fuses still out at this stage.
8. **A Powerpoles:** crimp A's Powerpole halves (TRIcrimp), red on top in Anderson's standard orientation, and push them into the ear windows from inside. Bed them in epoxy.
9. **Wings:**
   - Crimp the wing Powerpoles and pot them.
   - Fit the F3 / F4 holder on the pack + lead.
   - Pack flat, PCM toward A, on VHB + EVA. Desiccant. EVA gasket on the land.
   - Lid on with 2 × M3 × 10 countersunk.
10. **Fuses:** fit all fuses with everything still unplugged. Meter +BUS, then fit A's lid: cord in the groove, 4 × M3 × 16.
11. **Kickstand:**
    - Fixed leaves onto the ear pads with 2 × M4 × 8 each, into the captured nuts.
    - Legs onto the moving leaves with 2 × M4 × 8 each, from below into the leg inserts.
    - Bumpons on the leg tips and A's bottom edge.
12. **On the dish:**
    - Plug the DC cable into the Mini.
    - Set A on the recess 25 mm short and slide it up until both latches click.
    - Drop each wing on 12 mm low, slide it up until the Powerpole seats, and fit its M3 × 10 lock screw.
    - Fold the legs over it.

## 18. Tests before TEDx (in this order)

1. **Latch** (plates 07 + 08 + a short A-base coupon, or the full base): on the real Mini, A must slide on and click, the key must release it, and there must be no rattle. Record the dish's production year.
2. **Starlink bench:** power the Mini from the 30 V bench supply. Start at 14 V and lower it until the Mini reboots, and note that voltage. Set the Pi to open relay 1 (GPIO 8 HIGH) a little above it, using the Witty Pi's voltage reading.
3. **Polarity:** meter every Powerpole face before its first mate. Red to red.
4. **Fit:**
   - every pack drops in with its EVA;
   - each lid closes on its seal with no gap;
   - each wing slides on and locks;
   - the legs fold flush and hold 90-135°.
5. **Power-up:**
   - fuses in, wings off;
   - Witty Pi boots the Pi;
   - relay toggles the Starlink;
   - BME688 reads.

   Then wings on: the bus voltage stays equal, with no sparks at mating.
6. **Charge:** use the 14.6 V 5 A charger through an ear Powerpole with one wing off, so the current splits over the packs on the bus. Never charge a wing on its own.
7. **Runtime on stage:** Starlink + Pi from full charge. Expect about 4-5 h on 230 Wh at a 45-55 W draw. Check the pack temperature stays under 45 °C while charging.

## 19. Hand back (all present for `tedx-2`)
- `tedx/layout.json`: the ground-truth numbers. Its `decisions` list records every trade-off.
- `scripts/tedx_layout.py`, `scripts/tedx_build.py`, `scripts/tedx_print_audit.py`.
- `step/tedx/*.step`: every printed part (one valid solid each), left and right, plus `tedx_assembly.step` with reference boxes for the bought parts.
- `stl/print/tedx/`: print orientation. `print_tedx_P1P/`: sliced plates.
- `reports/tedx/checks.md` (81 / 81), `reports/tedx/numbers.json` (size against the 6.1 baseline), `reports/tedx/print_audit.md`.
- Renders: `reports/tedx/img/` (closed, below, back, lids off, wing mounting, on the stand, 3-view).
- BOM: section 4. Every bought part with its quantity used; spares are named.

## 20. Final audit (10 Nov 2026): look, branding, structure, print

State: **`tedx-2` final.** `scripts/tedx_build.py` 81 / 81; `scripts/tedx_audit.py` 59 / 59 (`reports/tedx/AUDIT.md`); kickstand FEA passes (`reports/tedx/fea/summary.md`); 17 plates sliced, 847 g, 32 h 59 min.
Outside size: 305.8 × 179.6 mm, hang 31.6, depth 93.0, 4.39 L.

**Run order:** `tedx_layout.py` → `tedx_build.py` → `tedx_fea.py all` (needs `source ~/dome/tools/cad_env.sh`) → `tedx_print_audit.py` → `tedx_audit.py` → `tedx_guide_renders.py` → `tedx_wiring_diagram.py`.

### 20.1 What changed in the final pass

| Area | Change | Why |
| --- | --- | --- |
| Look | Plan corners rounded; the wing facet's ends blended; leg tip chamfered | "not too choppy / angular" |
| Branding | Geologic DOME logo debossed 0.6 mm on A's lid (64 mm) and **0.4 mm on each wing's outer side** (88 mm; 1.2 mm of wall left). The left wing base is its own part so its logo is not mirrored | asked for |
| Leg | 10 → **14 mm wide** | FEA: tip flexed 6 mm under the hinge's slip load; now 2.6 mm |
| Hinge nuts | Nut pocket 3.4 → 3.0 deep: **2.5 mm of plastic over each nut** | FEA on the ear |
| **Hinge direction** | **Mount each hinge so the leg is easier to fold than to open** (its 1.6 N·m side resists folding) | ear SF 1.7 this way, 1.0 the other |
| PV port | Plain 12.2 hole; MOCAP M12 plug held by the **spare vent's nut** | printed sideways threads are unreliable |
| Well cover | **No M16 hole** | one less leak path; reprint the cover when Ethernet is added |
| Bus | **4 WAGOs** (2 per bus, linked) | 6 wires per bus, 5 clamps per WAGO |
| Mounting | **Printed relay cradle** in the A base; F5 taped to F2; F1 and the BME688 taped to the cradle wall | these parts had nothing to sit on |
| Checks | Every interference check now takes the worse of an exact and a fuzzy boolean | OCC silently returned "no overlap" at some positions on the dish-cut shells |
| STL | Every print file is exported as one watertight body | pin-hole seams at the dish-cut faces |
| Coupons | Six small test plates cut from the real parts (`00a`-`00f`) | catch a bad fit before the 10 h base |

### 20.2 Kickstand FEA (PETG, yield 32 MPa)

The hinge slips at 1.6 / 2.7 N·m, so that is the most a leg or an ear can ever see. The kit's own weight loads each hinge to only 0.37-0.47 N·m.

| Case | Load | Result |
| --- | --- | --- |
| Leg bending | 2.7 N·m at the root (18 N at the tip) | 11.3 MPa, SF 3.1, tip moves 2.6 mm |
| Leg, sideways knock | 20 N at the tip | 14.3 MPa, SF 2.3 |
| Ear, leg folding | 1.6 N·m on the 3.9 mm heel arm: 205 N per nut | 17.0 MPa, SF 1.7 |
| Ear, leg opening | 2.7 N·m on the 11.1 mm arm | 9.4 MPa, SF 3.0 |
| Ear, hinge the wrong way round (info) | 2.7 N·m on the 3.9 mm arm | 28.7 MPa, SF 1.0: local yield, hence the direction rule |
| Leg as a column | half the kit + half a 50 N press | buckles at 604 N: SF 13 |

### 20.3 Space pass

Nothing more can come off without breaking a rule above:
- **Depth** = floor 5 + pack 71 + 1.5 gap + lid 2.5. The 1.5 is the late-battery margin.
- **Hang** = pack 110 + 1.3 + wall, with the pack starting where the recess floor goes flat.
- **A width** = Pi 62 + 2 × (1.3 + 39 + 1.3 + 2.5).
- **Wing width** = pack 71 + 3.0 side play + 2 × 1.6. The 3.0 holds the 1.1 mm VHB and the worst-case pack (72.8).
- **Leg** stays inside the 23 mm step, so its extra 4 mm of width costs nothing.

### 20.4 Still not proven

Nothing is printed or measured. Pack size is the vendor's figure plus a calculated worst case. Heat (about 48 °C inside A in a 24 °C hall) and run time (about 5.6 h) are estimates. The latch is checked against Starlink's CAD only: print the adapter first and click it onto the real Mini.

## 21. Kickstand changed to a back plate (10 Nov 2026, user: "a plate on the back of A that comes out")

**This replaces the two separate legs everywhere above** (4.6, 6.1, 10.4, 16, 17, 20.2).

- **One printed part, `stand`:** a 3 mm plate lying 0.3 mm over A's lid, joined to two 14 × 16.9 rails that run in the steps beside A up to the same hinge heads as before. Hinges, ears, nuts and screws are unchanged. 15 Nov: past the plate's top edge the rails are carried out to the plate's outer face, and each hinge head (now 5 mm longer toward the foot) runs out to that face on its old 45° chamfer plane, so the part prints back face down with nothing in the air and no supports; swing clearance is unchanged (build: clear to 120°, 93 checks).
- **Plate:** x ±102.1, y -173.5 to -68.5. It cannot start higher: the hinge axis is 18 mm below A's back, so anything nearer the hinge swings into the lid before 135°.
- **Details:** square rail tops and a 3 mm gusset where the rails meet the plate (the first FEA showed a V-groove there). Logo debossed 0.6 mm on the plate; A's lid is now plain. 15 Nov: the plate's logo is 100 mm wide (was 64), 22.4 mm tall, centred at y -121; 2.4 mm of plate left behind it.
- **Depth:** +3.3 mm, so **96.3 mm** from the dish's sky face (93.0 without the plate). Width, length and hang are unchanged.
- **Range:** opens 90-135° clear of the lid, wings and dish (build check). Dish at 41° to 19°. It stands on the two rail tips, 190 mm apart, tied together by the plate.
- **Access:** folded, the plate covers A's two lower lid screws and the rails cover the wing lock screws: open the stand to reach them. Wings go on and off with the stand open.
- **FEA:** rail bending at the hinge's 2.7 N·m slip torque (one rail alone, plate ignored): 11.1 MPa, SF 3.0. 20 N sideways on the whole stand: 1.2 MPa, SF 26.7, 0.16 mm. Ear cases unchanged.
- **Print:** plate `09_stand`, back face (logo) down, rails up, no supports.
- **State:** build 81 / 81, audit 58 / 58, 16 plates, 902 g, 33 h 56 min.

## 22. Final pre-print audit with Fusion's tools (10 Nov 2026)

The assembly was built in Fusion through the Fusion MCP (`scripts/fusion/`: dish, every printed part, both hinges, a revolute joint for the stand, and the electronics and batteries as bodies) and audited with **Fusion's own kernel**, which is independent of the OpenCascade kernel the build checks use. It found four things the build had missed. All are fixed and re-verified in Fusion.

| Found by Fusion | Cause | Fix |
| --- | --- | --- |
| A's top wall cut **18 mm³ into the dish's left port boss** (adapter 2 mm³) | the dish is not symmetric at its port channel; the build cut and checked only the right half, mirrored | 2.0 mm relief across the port-channel zone (x -22.8..18.5) in A's top wall and the adapter; new build check against the **whole** dish |
| A base and A lid overlapped 9 mm³ | the two bottom lid-screw bosses were fused across the cord groove, so the lid's tongue hit them | groove cut again after the bosses; new base-vs-lid build check |
| Stand hit the fixed hinge leaves at 135° | the build checked the stand against A and the wings, not against the hinge | **range is now 90-120°**; the heads meeting the leaves at about 122° is the end stop; build check includes the hinges |
| 0.00-0.03 mm between the shells and the dish's steep walls | clearance was only cut above the dish, not sideways or under its lips, and some OpenCascade cuts were silent no-ops | **0.4 mm clearance cut in 13 directions**, each direction proven afterwards with retries (`dish_clear`) |

**Fusion results on the final parts** (`reports/tedx/fusion_audit.json`, `fusion_audit2.json`):
- 32 bodies, all valid solids.
- **Interference:** 59 overlapping-box pairs of fixed bodies (parts, dish, hinges, electronics, batteries) intersected with Fusion's kernel: **0 interferences**, 0 kernel errors. Self-test (stand pushed 15° into A) is detected, so "none" is real.
- **Stand sweep:** clear at 0, 90, 105, 115 and 120°; touches the hinge leaves at 124° (the stop).
- **Measured gaps:** stand plate to A's lid 0.29 mm; wing to A seam 0.4 mm; A to the dish 0.39 mm; wings to the dish 0.23 mm (the adapter rests on the recess floor by design).
- **Nudge test:** A's base and lid moved 0.3 mm in ±x, ±y and toward the dish: no contact. Each wing: no contact except 2.9 mm³ when pushed 0.3 mm away from A (0.23 mm of clearance there; the 0.4 mm seam to A takes it up).

**State:** build 84 / 84, audit 58 / 58, FEA passes, 16 plates, 901 g, 34 h 0 min. Size 305.8 × 179.6 mm, depth 96.3.

**Function checklist (all present):** latch onto the Mini with key release; two slide-on wings with Powerpole mating and a lock screw; fold-out kickstand 90-120° with a hard stop; power button to the Witty Pi; Starlink switched by the relay; BME688; USB-C for the AudioMoth; two vents; sealed lids; fuses on every pack and branch; charging through an ear; batteries fitted last.

**Honest grade:** this is a well-checked **FDM prototype with a product-like look**, not yet a consumer product. What separates it: printed PETG surfaces (layer lines, support marks on the dish side), visible screws, 0.3-0.4 mm seams, VHB-mounted electronics and hand-crimped wiring, splash protection only (the wings' foam gasket and the Powerpole windows are not waterproof), and no physical test yet. A consumer version would be moulded or MJF-printed, with a harness and a board in place of loose modules.
