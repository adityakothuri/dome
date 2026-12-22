# Dome v2 kit: how to make it

Status 1 Dec 2026. Source: `scripts/kit.py --V` (53 of 53 checks), parts in `out/step/kitV/`, Fusion assembly built by `scripts/fusion/kit_assembly_in_fusion.py`.
Everything here is from CAD and datasheets. Nothing has been printed, assembled, soaked or run hot. Items marked CHECK are not confirmed.

## 1. Parts you make

| Part | Qty | Size (mm) | Process | Material | Colour |
| --- | --- | --- | --- | --- | --- |
| A base | 1 | 232 x 236 x 47 | print | ASA (field) / PETG (fit prototype) | light grey |
| A lid | 1 | 232 x 236 x 2 | laser cut sheet, countersink, deburr | aluminium 5052 or 6061, 2.0 mm | black anodised |
| A gasket | 1 | lid outline, 0.6 thick | die or knife cut | silicone or EPDM sheet, Shore 40 to 50A | any |
| Latch plate | 1 | 160 x 227 x 4.2 | print | ASA (PA12 better: its latch arms flex) | any, hidden |
| Wing base | 2 (L, R mirror) | 84 x 154 x 70 | print | ASA | light grey |
| Wing lid | 2 | 73 x 147 x 1.6 | print | ASA | light grey |
| Kickstand | 1 | 203 x 230 x 10 | print | ASA | light grey or black |
| Side cover | 2 (L, R mirror) | 125 x 32 x 5, 11 g | print | ASA | as A base |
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
- Orientation: A base and wing bases dish side down; lids, kickstand and covers flat, outer face down; latch plate with the latch teeth up. Supports only where the print audit names them. CHECK: no slicing has been done for this version.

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
| Starlink DC and Ethernet leads | two split EPDM grommets in the plug tunnel walls |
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
| Tether | two 4 mm holes in each top corner of A | 3 mm cord to the tree, as Starlink asks for every mount |

## 6. Bought hardware (from the model)

- Heat-set inserts: M3 x 5.7 for the lid (5), the board (14) and the wing lids (4); M4 for the hinge leaves (4 in A, 4 in the kickstand); M2.5 x 4 for the Pi (4). All A2 or A4 stainless screws: the forest is wet.
- Hinges: 2 x Southco E6-10-224R-50 (constant torque).
- Batteries: 2 x BatterySpace LF-H1P6S4R2WRH-V1 in A; 1 x BatterySpace product 266 (18 AWG lead version) in each wing. 284 Wh for the kit.
- Foam: 1.5 mm closed-cell silicone pads on the lid over A's packs.
- Cable ties (2.5 mm) for the two tie saddles under the board's legs.

## 7. Order of assembly (checked in CAD only)

1. Inserts into A base, wing bases and kickstand (soldering iron, about 250 C for ASA).
2. Ports into A's walls: MC4 pair, USB-C, button, vent. Dock spring halves on their carrier boards.
3. Latch plate onto A's underside.
4. Pi stack onto its four bosses.
5. Board: lowers straight in, 14 screws, all reachable from the open back.
6. Plugs: Pi harness, Starlink, docks, PV, AudioMoth, button. Tie the dock leads to their saddles.
7. Packs in last; their two plugs.
8. Gasket, lid with its heat post, desiccant and foam pads; lid screws; hinge leaves and kickstand.
9. Wings: pack in, plug to the dock target, lid on with sealant and two screws.

## 8. Not verified, in order of risk

1. **Heat.** The board session estimates the box sheds about 11 W at 70 C inside and 45 C outside, and that a typical day puts 9 to 12 W into it. Its figure for Starlink and Pi together is 34 to 40 W; how much of that ends up inside A has to be measured. Thermocouple test in a closed box before any field use.
2. **The board does not yet fit its place.** The board session's layout has not passed on the frozen outline (see `pcb_envelope/board_envelope_v5.json`).
3. Water tightness of printed walls and every seal.
4. Real sizes of product 266 (no tolerance published), the USB-C part and the Pi's USB plug (no part number).
5. Hinge torque against the real kit weight; all masses are estimates.
6. Strength of the tether loops and the wing tongues (hand calculation only, no FEA, no pull test).
7. The dish latch was proven on your real dish with the v41 parts; this latch plate is that part trimmed, not re-tested.
