# Dome v2 kit: how to make it

Status 5 Dec 2026, rebuilt to board V19 (outline V10, band depth 89.75, 8 posts with brass standoffs at S20 / S13, 6 supports; `state/BOARD_V19_REPLY.md`). Source: `scripts/kit.py --V --layout=~/dome-a-pcb/state/placement/layout_V19_D89.75.json` (80 of 80 checks), parts in `out/step/kitV/`, Fusion assembly built by `scripts/fusion/kit_assembly_in_fusion.py`.
Everything here is from CAD and datasheets. Nothing has been printed, assembled, soaked or run hot. Items marked CHECK are not confirmed.

## 1. Parts you make

| Part | Qty | Size (mm) | Process | Material | Colour |
| --- | --- | --- | --- | --- | --- |
| A base | 1 | 232 x 234 x 47 | print | ASA (field) / PETG (fit prototype) | light grey |
| A lid | 1 | 232 x 234 x 2, four machined 6061 heat blocks bonded under it (two stepped FET blocks, L101 and L1001 pedestals, from the board layout) with gap pads (Bergquist TGP 3000ULM: 1.0 / 2.0 / 1.5 mm sheet; dielectric rating CHECK), two tether ears on the top corners | laser cut sheet; then 1 mm x 45 degree chamfer on the back edge all round (the bottom edge's chamfer is what sits under the base's lip), countersink 6 holes, deburr | aluminium 5052-H32, 2.0 mm | black anodised |
| A gasket | 1 | lid outline, 1.0 thick squeezed to 0.6 | die or knife cut | closed-cell silicone sponge (NOT solid sheet: the lid's fixings were checked for a sponge's 0.2 N per mm) | any |
| Latch plate | 1 | 160 x 227 x 4.2 | print | ASA (PA12 better: its latch arms flex) | any, hidden |
| Wing base | 2 (L, R mirror) | 84 x 154 x 70 | print | ASA | light grey |
| Wing lid | 2 | 73 x 147 x 1.6 | print | ASA | light grey |
| Kickstand | 1 | 205 x 230 x 10 | print, lid-side face down (logo up) | ASA | light grey or black |
| Side cover | 2 (L, R mirror) | 126 x 37 x 17, 14 g, with a strap bar | print on edge, as the A base | ASA | as A base |
| Desiccant clips | 2 | small | print, bond to the lid | ASA | any |

All printed parts fit a 256 mm bed. About 1.1 kg of filament if printed solid; less with infill.

## 2. Material: ASA for the field, PETG only to check fit

- **ASA** for anything that goes to Salonga. It holds its shape to about 95 C and resists UV. PETG softens near 65 to 70 C, and the board session's estimate is that the air inside A can reach about 70 C on a hot day.
- **Your P1P is open-frame.** ASA warps without a closed, warm chamber. Three ways, in order of preference for field units:
  1. Order the printed parts in **MJF PA12 (nylon), dyed**. Fully fused walls, so no leak paths along layer lines, and the latch arms last longer. This is the best choice for the sealed parts (A base, wing bases).
  2. Print ASA on the P1P inside an enclosure (a tent or box that keeps the chamber near 45 to 60 C), filament dried.
  3. Print ASA at a print service or on an enclosed printer.
- **PETG on the P1P as it is** is right for the first fit prototype (does the board drop in, do the plugs reach, does it latch on the dish). Do not field it.
- ASA settings as a starting point: 0.2 mm layers, 4 walls, 5 top and bottom layers, nozzle 260 C, bed 100 C. Not tuned on your machine.
- Orientation: A base, wing bases and side covers dish side down; wing lids back face down; kickstand lid-side face down (logo up); latch plate with the latch teeth up. Supports and slicing results per part are in `state/print_audit.json`.

## 3. Colour

- **Shells: light grey ASA.** The wings stand out past the dish's edge and can sit in direct sun; a light colour takes in roughly a third of the sun's heat that black does, and it matches the dish. The renders show graphite; say the word and I re-render in light grey.
- **Lid: black anodised aluminium.** The lid is the box's radiator and faces the tree, in the dish's shadow. In shade a black anodised face gives off heat better than bare metal.
- Not white for the shells: it shows mould and laterite dust within weeks. Not black for the shells: hottest in sun.

## 4. Sealing

| Joint | Seal |
| --- | --- |
| A lid | 0.6 mm flat gasket on the wall top and boss tops; M3 countersunk screws with thread sealant or sealing washers |
| Wing lid | bead of MS polymer on the rim plus two M3 screws |
| Wing to A | 1.6 mm EPDM foam ring round the dock nose, squeezed to 1.2 |
| Side cover to A (A alone) | the same foam ring |
| Starlink DC and Ethernet leads | two flanged push-in grommets in 7.8 mm round holes in the plug tunnel walls, plus a bead of RTV. The cables are threaded first and their inside plugs fitted after (an RJ45 will not pass). DC lead: one jacketed 2-core cable, 5 mm. Grommet part number: OPEN |
| Pressure | Gore PolyVent PMF100600 (M6) on the left wall |
| Inside | 5 g silica gel sachet under the lid; conformal coat on the board |

FDM layer lines can weep. Before trusting a printed A in rain: 30 minutes under 300 mm of water with paper inside. Not done.

## 5. Ports and what plugs or caps them

| Port | Part | When nothing is plugged in |
| --- | --- | --- |
| Solar, right wall | Staubli MC4 panel receptacles PV-ADBP4-S2 and PV-ADSP4-S2 | Staubli MC4 sealing caps, one for each gender. CHECK part numbers (catalogue lists PV-BVK4 and PV-SVK4) |
| AudioMoth USB-C, left wall | Multicomp Pro sealed USB-C, 16 mm cut-out. NOT SETTLED: MP002443 is the bare socket; MP002445 / MP002446 are pre-wired with 100 mm leads | the family's screw-on sealing cap. CHECK it is included or order it |
| Power button, left wall | E-Switch PV0 series, 12 mm, lit ring, IP67 | sealed by itself |
| Vent, left wall | Gore PMF100600 | never cover it |
| Wing docks, both sides | Mill-Max Maxnetic 6 position (spring half in A, target in the wing) | the printed side cover with its foam ring |
| Tether | an ear with a 5.5 mm hole on the lid at each top corner | 3 to 4 mm cord to the tree, as Starlink asks for every mount |
| Strap | a bar on each wing's outer face, and on each side cover when A is used alone | 25 mm strap: thread each end round a bar and back on itself. The strap goes round the tree only, never across the dish's face |

## 6. Bought hardware (from the model)

- Heat-set inserts: M3 x 5.7 for the lid (6), the board (6 ASA posts S14..S19, plus 2 in the floor pedestals at S20 / S13; its 6 supports take no screw), the wing lids (4), the wing lock tabs (2) and the side cover screws (4); M4 for the hinge leaves in A (4). The kickstand's four hinge screws are 4 mm x 10 thread-forming screws for plastic into 3.4 mm pilot holes (an insert there would leave a 0.7 mm wall); M2.5 x 4 for the Pi (4). All A2 or A4 stainless screws: the forest is wet.
- Brass hex standoffs (board posts S20 / S13, where the board runs 93 to 95 C at 70 C box air, over ASA's HDT): 2 x M3, 5 mm AF, 18 mm, male 6 mm / female, into the floor inserts. Part number OPEN. Board screws: 8 x M3 x 6 A4, button or pan head (6.0 mm head max, no washer).
- Hinges: 2 x Southco E6-10-224R-50 (constant torque).
- Batteries: 2 x BatterySpace LF-H1P6S4R2WRH-V1 in A; 1 x BatterySpace product 266 (18 AWG lead version) in each wing. 284 Wh for the kit.
- Foam: 1.5 mm closed-cell silicone pads on the lid over A's packs.
- Cable ties (2.5 mm) for the two tie saddles under the board's legs.

## 7. Order of assembly (checked in CAD only)

1. Inserts into A base, wing bases and kickstand (soldering iron, about 250 C for ASA).
2. Ports into A's walls: USB-C, then the vent. The MC4 pair and the button overhang the board's edge (board V19), so they go in at step 5b (its nut is 1 mm from the button's: thin open spanners). Dock spring halves on their carrier boards: bed each flange in RTV silicone against the wall and fix the carrier with two M2.5 x 5 thread-forming screws; pot the back of the spring half (the connector itself has no IP rating).
3. Latch plate onto A's underside.
4. Pi stack onto its four bosses.
5. Brass standoffs into the S20 / S13 floor inserts (before the board). Lay the Ethernet cable on its route under the band (past S20 at 8.5 mm, then along Yb 28.5 to the grommet). Board: lowers straight in, 8 M3 x 6 screws, all reachable with a straight driver from the open back.
5b. MC4 receptacles and the button, from outside through the wall; nuts inside (the nut sits 5 mm outside the board edge).
6. Plugs: Pi harness (20-way Micro-Fit, on the left leg's inner edge), Starlink, both packs, docks, PV, and the small top-entry plugs (pack and wing temperature sensors, button, AudioMoth in and AudioMoth to the Pi's USB). The button's pair runs in the Pi harness and is soldered to the Pi 5's J2 power-button pads (do this before the Pi goes in). Tie the dock leads to their saddles.
7. Packs in last; their two plugs.
8. Gasket; lid with its heat post, desiccant and four soft foam pads: tilt its bottom edge in under the base's lip, lower it, then the six lid screws and the hinge leaves with the kickstand.
9. Wings: pack in, plug to the dock target, lid on with sealant and two screws. Each wing locks to A with one M3 screw through its tab. A alone: a side cover each side, two M3 x 8 each, with the same foam ring as a wing.

## 8. Not verified, in order of risk

1. **Heat.** The board session estimates the box sheds about 11 W at 70 C inside and 45 C outside, and that a typical day puts 9 to 12 W into it. Its figure for Starlink and Pi together is 34 to 40 W; how much of that ends up inside A has to be measured. Thermocouple test in a closed box before any field use.
2. **The board fits in CAD only.** A is built to board V19 (round 39): outline, posts, supports, plug rooms and cable keep-outs all check, with 18 mm of travel for every plug. The board itself is not routed or made. The Starlink plug (JST VHR-2N) is modelled at an assumed size, and where J2 sits on the Pi 5 is also assumed.
3. Water tightness of printed walls and every seal.
4. Real sizes of product 266 (no tolerance published), the USB-C part and the Pi's USB plug (no part number).
5. Hinge torque against the real kit weight; all masses are estimates.
6. Strength of the tether loops and the wing tongues (hand calculation only, no FEA, no pull test).
7. The dish latch was proven on your real dish with the v41 parts; this latch plate is that part trimmed, not re-tested.
