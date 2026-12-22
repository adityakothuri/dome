# Hardware BOM (refinement round 4, 13 Dec 2026; flat kit rows 16 Dec)

> **17 Dec 2026: for the flat kit use `BOM_FLAT.md`** (every part with a shop link and what was and was not confirmed). This file is the older list.

**Flat kit (`kit.py --V --flat`, 16 Dec 2026) differs from the rows below only where a row says "flat kit".** Build guide: `BUILD_GUIDE_FLAT.md`.

Per kit: A + 2 wings. Side covers (A used alone) listed separately. All screws A4 (316) stainless: the forest is wet. Sizes marked ASSUMED are drawn in the CAD and must be confirmed when ordering.

## Screws (3 sizes; 8 line items)

| # | Item | Qty | Where | Drive |
|---|---|---|---|---|
| S1 | M3 x 8 countersunk, ISO 10642 | 10 (flat kit: 6) | A lid 6, latch plate 4 (flat kit: lid only) | 2.0 hex |
| S1b | M3 x 30 countersunk, ISO 10642 (flat kit only) | 4 | through the latch plate and the adapter into A's floor inserts | 2.0 hex |
| S2 | M3 x 6 button, ISO 7380 | 8 | board | 2.0 hex |
| S3 | M3 x 8 button, ISO 7380 | 4 | wing lids 4 | 2.0 hex |
| S4 | M3 x 10 button, ISO 7380 | 6 | wing lock screws 2 (captive); dock pods 4, from OUTSIDE into inserts in A's side walls (15 Dec) | 2.0 hex |
| S5 | M2.5 x 6 button, ISO 7380 | 4 | Pi onto the M2.5 standoffs (assembly step 5) | 1.5 hex |
| S6 | M4 x 16 button, ISO 7380 | 4 | hinge fixed leaves, through spacer and lid into A | 2.5 hex |
| S7 | Shoulder screw, shoulder 5 x 6, thread M4 x 8, head 9 x 4.0 (catalogue part, e.g. McMaster / Ganter / Elesa; round 5) | 4 | wing mount, in A's side pads, thread locker | 2.5 hex |
| S8 | 4 mm x 10 thread-forming screw for plastics (EJOT PT K40 x 10 or similar) | 4 | hinge moving leaves into the kickstand | T20 |

Side covers (A used alone): 2 more S4 (each cover carries its own captive lock screw). The covers use the same shoulder screws and lug inserts on A.

## Brass heat-set inserts (3 sizes)

| # | Item | Qty | Where |
|---|---|---|---|
| I1 | M3 x 5.7, knurled, for a 4.0 mm hole | 28 (+12 for the calibration coupons) | A: lid 6, board posts 6, floor pedestals 2, latch-plate pads 4 (flat kit: the same 4, set from outside in A's flat floor, for the adapter screws), lock lugs 2, dock pod screws 4 (in A's side walls, set from outside; 15 Dec); wing lids 2 x 2 |
| I2 | M4 x 8.1 knurled, for a 5.6 mm hole (hinge bosses 8.6 deep, shoulder pads 8.5 deep) | 4 + 4 (+4 M4 x 8.1 for the lid-ring coupon) | A: hinge bosses 4, shoulder-screw pads 4 |
| I3 | M2.5 x 4 | 4 | Pi posts |

## Other metal

| Item | Qty | Notes |
|---|---|---|
| Brass hex standoff M3, 5 AF x 18, male 6 / female | 2 | board posts S20, S13. Part number open |
| M2.5 male-female hex standoff, 12 mm body, 5 mm male thread (brass or steel) | 4 | Pi stack: male end through the NVMe Base Duo into the post inserts, Pi screwed on top (replaces Pimoroni's standoffs; ASSEMBLY_AUDIT B3). Part number open |
| Aluminium post 17 x 17 from square bar, Pi processor to lid (in the CAD as `pi_post`) | 1 | **OPEN (ASSEMBLY_AUDIT I1): in the CAD, in no step until confirmed** |
| Southco E6-10-224R-50 constant-torque hinge | 2 | kickstand |
| 5 mm aluminium hinge spacer, 37.8 x 20, two 4.5 holes | 2 | cut from plate |

## Connectors, magnets, fuses

| Item | Qty | Notes |
|---|---|---|
| Mill-Max Maxnetic spring half 878-22-006-00-011101 (6 pos, solder cup) | 2 | in the dock pods on A (L and R pods are mirror prints, not interchangeable). Dock leads (16 Dec): cups counted from the lid end are + + NTC NTC - -; one 16 AWG lead per pole with its strands split between the two cups (`kit_refine.json` dock.pin_map, BUILD_GUIDE_FLAT.md section 4). Its two magnets (one N, one S) key the mating; the holding is done by the block magnets below |
| Block magnet 10 x 4 x 2 mm, NdFeB N52, Ni-Cu-Ni, magnetised through the 2 mm (stock size; buy 20 for spares) | 16 | 8 per side: 4 in A's pads (upper and lower screw pads, two in the middle magnet pad), 4 facing them in the wing. Epoxy in. Every A magnet the same pole out, every wing magnet the opposite pole up. Not in the side covers |
| Extra-soft closed-cell silicone sponge 1.6 mm, 10 kPa or less at 25 % squeeze | small sheet | the dock's foam ring round each target (a stiffer EPDM ring would push the wing off its magnets) |
| Mill-Max Maxnetic target 879-20-006-00-011000 (6 pos, shrouded, solder cup) | 2 | in the wings (the live side: pads recessed 3.53 mm) |
| Littelfuse 0251010.MXL (10 A, PICO II) | 2 | one on each wing pack's + lead |
| 10 k NTC bead with 2-core lead | 2 | taped to each wing pack |
| M12 x 1.5 cable gland with lock nut, IP68, for 4 to 8 mm cable (15 Dec; replaces the Staubli panel receptacles) | 2 | right wall: one solar-cable tail through each, Adi's cable-end MC4 connectors on the outside ends. Lock nut 15 AF x 3 ASSUMED: measure before printing A |
| 4 mm2 solar cable, red and black, about 0.3 m each | 2 | the two tails |
| Sealed USB-C bulkhead, Multicomp Pro MP002443 family (16 mm cut-out) | 1 | left wall, AudioMoth. Exact part open (MANUFACTURING.md 5) |
| E-Switch PV0H240SS-331 (12 mm, lit ring, IP67) | 1 | left wall |
| Gore PolyVent PMF100600 (M6) | 1 | left wall |
| Flanged push-in grommets for 5 mm (DC) and the Ethernet cable | 2 | tunnel walls. Part number open |

## Crimp terminals and housings (board side; the board's HARNESS.md is the master)

| Item | Where |
|---|---|
| Molex Mini-Fit Jr receptacle housings 39-01-2020 (2 circuit) x 2, 39-01-2040 (4 circuit) x 2, 39-01-2060 (6 circuit, PV) x 1, with Mini-Fit female crimp terminals (16 to 18 AWG) | docks R / L, packs A1 / A2, PV |
| Molex Micro-Fit 3.0 receptacle 43025-2000 (20 circuit) with Micro-Fit female crimp terminals | Pi harness |
| JST VHR-2N with SVH-21T-P1.1 terminals | Starlink DC |
| JST GH housings GHR-02V-S x 4, GHR-05V-S, GHR-06V-S, GHR-07V-S, with SSHL-002T-P0.2 terminals | NTCs, button, AudioMoth |

## Seals and consumables

| Item | Qty |
|---|---|
| Self-adhesive closed-cell foam tape, 2 mm wide x 1 mm thick (EVA or neoprene; sold for phone screens), about 1 m (lid gasket) | 1 roll |
| 2.5 mm soft closed-cell silicone foam pads 24 x 24, on the lid over A's packs (1.0 squeeze at the nominal pack) | 4 |
| 1.5 mm soft closed-cell silicone foam pads 40 x 40, on each wing lid over its pack (cut thinner if the real pack is oversize) | 4 |
| RTV silicone sealant, neutral cure (hardware store tube): dock pods, pod-to-A bead | 1 tube |
| MS polymer adhesive sealant (wing lids, heat blocks) | 1 cartridge |
| RTV silicone (dock target bedding, pod bead, grommets) | 1 tube |
| Plastic-safe thread locker (cyanoacrylate-based or non-anaerobic; not standard anaerobic: it cracks ASA) | 1 |
| 3 mm Dyneema cord or Starlink drop-stop cord (tether, through the lid's 4 mm ear holes) | 1 |
| 5 g silica gel sachet | 1 |
| 2.5 mm cable ties | 2 |
| Bergquist TGP 3000ULM gap pad 1.0 / 1.5 / 2.0 mm | as cut |

## Removed in round 1

Catch sliders (4), catch clips (4), catch springs (4), M2.5 x 6 thread-forming clip screws (4), M3 x 6 thread-forming pod screws (4): 20 parts gone. Added: 2 lock screws (+2 for the covers) and 6 M3 inserts (2 lugs, 4 in the pods).
