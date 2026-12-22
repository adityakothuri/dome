# Dome TEDx kit: parts list

Copied unchanged from Dome_Construction.md, sections R1 and R2. The older rev13 PDF (bom/Dome_P1_BOM.pdf) is out of date; do not use it.

## R1. What is not on any shopping list

I checked every step of the build against shopping plan v5 (9 Nov) and your "already have" list. `bom/Dome_P1_BOM.pdf` is **out of date**: it describes the older rev13 build (three 84 Wh bricks, a boost converter, a heat plate). Don't use it. The lists in R2 replace it.

Everything the design needs is on the shopping plan or on hand **except items 2 to 6 below** (item 1 is already fixed). I can't see what has actually arrived, so tick the boxes in R2 with the parts in your hands.

| # | Gap | Why it matters | What to do |
| --- | --- | --- | --- |
| 1 | **Fixed in the CAD on 12 Nov, nothing to buy.** The Pi stack could not be screwed to A's four posts: the NVMe Base's bolts go in from underneath, so their heads sat where the posts' screws were meant to go | You would have found this at step 8 with the Pi in your hand | The A base now has two screw posts and two pocket posts (step 6, with a picture). The stack is held by two M2.5 × 6 screws and uses only the hardware that came with the NVMe Base and the Witty Pi |
| 2 | **Solder** (and ideally a 2-pin 2.54 mm header). Shopping plan v5 removed solder, flux and header strip; on 10 Nov you chose to solder the power button | The button needs 4 solder joints (2 on the Witty Pi's P2 pads, 2 on the button lugs) | Get a small reel of rosin-core solder. The header is optional: the two wires can be soldered straight into the P2 holes. **If you can't solder in time**, use the no-solder fallback in step 5: the kit works without the button |
| 3 | **USB-A male to USB-C female** cable or adapter, about 15 cm | The panel socket has a male USB-C plug inside and your CableCreation cable is also male: they don't connect. Only the AudioMoth link needs this | Order one today. The rest of the kit works without it |
| 4 | **A crimper for the butt splices.** The TRIcrimp only does Powerpole contacts. The Klein 11061 strips and cuts but has no crimp die | 8 butt splices carry battery current | Look at a TICONN splice. A metal tube inside = crimp type: you need an insulated-terminal crimper (any ratcheting red / blue / yellow one). A ring of solder inside = solder-seal type: the heat gun alone does it |
| 5 | **Small hand tools:** needle-nose pliers, flush cutters, a craft knife, a small flat file, scissors | Pulling supports, trimming brims, cutting foam and cord, the battery-pocket fallback in step 14h | Check your toolbox. The iFixit kit has tweezers and a spudger but no file or cutters |
| 6 | **Isopropyl alcohol** (70 % or more) and lint-free wipes, plus dish soap | VHB tape only holds on clean plastic; the print bed needs washing before the logo plates | Household items; get them out now |

Smaller things to confirm, none of which stop the build:

- **Charger.** The plan said "only if your battery doesn't come with one". The LF-H packs come with nothing. Confirm you bought the 14.6 V 5 A LiFePO4 charger.
- **Starlink DC cable.** It is listed as a 5.5 × 2.1 mm plug; the Mini's socket is 5.5 × 2.5. Try it in the Mini today (step 0).
- **MOCAP M12 plug.** The plan noted it needs an O-ring. If the pack has none, a ring of butyl tape under its flange seals it.
- **Insert tips.** They fit Hakko-style irons only. Screw one onto your iron now.
- **AudioMoth.** Your own list says "double-check you actually ordered it".
- **Filament drying.** PETG must be dry for a clean surface. If you have no dryer, R5 shows how to dry the spool on the printer's bed.
- **Powerpole count.** You use **6 pairs**, not 4: two on A's ears, two in the wings, one on the charger lead, one on the bench lead. The 10-set bag covers it with 4 spare.

## R2. Kitting list: put every item on the table and tick it

Status: **Bought** = on shopping plan v5. **Have** = on your "already have" list. **Get** = not on any list (see R1). Quantities are what the build uses; your packs hold more.

### Batteries and charging

| ☐ | Item | Uses | Status |
| --- | --- | --- | --- |
| ☐ | BatterySpace LF-H1P6S4R2WRH-V1, 12.8 V 4.5 Ah, 110 × 39 × 71 mm, bare 18 AWG leads | 4 | Ordered, arriving last |
| ☐ | LiFePO4 charger, 14.6 V 5 A | 1 | Bought: **confirm** |

### Starlink, compute and control

| ☐ | Item | Uses | Status |
| --- | --- | --- | --- |
| ☐ | Starlink Mini, activated, with its own power supply and cable (for setup) | 1 | Have |
| ☐ | Starlink Mini DC cable, 25 cm, bare-ended | 1 (+1 spare) | Bought: **test the plug** |
| ☐ | Raspberry Pi 5 8 GB | 1 | Have |
| ☐ | Pimoroni NVMe Base **Duo** with its kit: 4 × 12 mm standoffs, 4 long bolts, flat cable | 1 | Have |
| ☐ | NVMe SSD with Raspberry Pi OS and your code on it | 1 | Have |
| ☐ | Witty Pi 5 HAT+ with its 4 × 11 mm standoffs and 8 screws | 1 | Have |
| ☐ | CR2032 coin cell (Witty Pi clock) | 1 | Have |
| ☐ | Copper heatsink set for Pi 5 (CPU block 17 × 17 × 5) | 1 | Bought |
| ☐ | MIKROE Relay 3 Click | 1 | Have |
| ☐ | Adafruit BME688 | 1 | Have |
| ☐ | Adafruit 4397 STEMMA QT to female-socket cable, 150 mm | 1 (+1) | Bought |
| ☐ | ELEGOO female-female jumper wires, 20 cm | 3, plus 1 cut in half for the button | Bought |
| ☐ | AudioMoth and case | 1 | **Confirm** |
| ☐ | Pi setup gear: Pi power supply, keyboard, mouse, monitor, micro-HDMI cable | | Have |

### Power wiring

| ☐ | Item | Uses | Status |
| --- | --- | --- | --- |
| ☐ | Littelfuse FHAC0001ZXJ inline fuse holder with cover | 6 (9 bought) | Bought |
| ☐ | ATO fuse 10 A (0287010.PXCN) | 4 (8 bought) | Bought |
| ☐ | ATO fuse 5 A (0287005.PXCN) | 2 (3 bought) | Bought |
| ☐ | ATO fuse 7.5 A | 0: do not fit it anywhere | Bought, spare |
| ☐ | WAGO 221-415 five-way lever connectors | 4 | Bought |
| ☐ | Silicone wire 14 AWG, red and black | about 1 m each (bus links, both ears, both wings, charger and bench leads) | Bought |
| ☐ | Silicone wire 16 AWG, red and black | about 0.2 m each (F2 extension, Witty Pi -) | Bought |
| ☐ | Silicone wire 18 AWG, red (and a little black) | about 0.4 m red (the relay's two wires), 0.1 m black | Have: **confirm** |
| ☐ | TICONN heat-shrink butt splices (blue, 16-14 AWG size) | 12 (5 in A, 3 in each wing, 1 spare) | Bought |
| ☐ | Adhesive heat shrink, 3:1 | a few pieces | Bought |
| ☐ | Anderson Powerpole 30 A sets (red + black housing, 2 contacts, roll pin) | 6 pairs | Bought |
| ☐ | Zip ties, small | about 10 | Have |

### Ports and seals

| ☐ | Item | Uses | Status |
| --- | --- | --- | --- |
| ☐ | E-Switch PV0H240SS 12 mm push button, with its nut | 1 (+1) | Bought |
| ☐ | IP67 USB-C panel-mount extension, 0.3 m, with its nut | 1 | Bought |
| ☐ | USB-A male to USB-C female cable, about 15 cm | 1 | **Get** |
| ☐ | Right-angle USB-C to micro-USB cable, 25 cm (outside, to the AudioMoth) | 1 | Bought |
| ☐ | Amphenol VENT-PS1YBK-N8001 M12 vent, each with its nut | 2 fitted, the 3rd gives up its nut | Bought |
| ☐ | MOCAP M12 × 1.5 sealing plug | 1 | Bought |
| ☐ | Silicone cord 1.5 mm, soft (Shore 40-50A) | 0.7 m | Bought |
| ☐ | Adhesive EVA foam sheet, 3 mm | 2 gasket rings | Bought |
| ☐ | Second Skin butyl tape | a little | Bought |
| ☐ | Silica gel packets, 5 g | 4 | Bought |
| ☐ | USB-C dust plug | 1 | Bought |

### Screws, inserts and the kickstand

| ☐ | Item | Uses | Where | Status |
| --- | --- | --- | --- | --- |
| ☐ | CNC Kitchen insert M3 × 5.7 | 10 | A lid 4, wing lids 4, wing locks 2 | Bought |
| ☐ | CNC Kitchen insert M4 × 8.1 | 4 | Kickstand hinge heads | Bought |
| ☐ | CNC Kitchen insert M2.5 × 4 | 2 | The two narrow Pi posts | Bought |
| ☐ | M3 × 16 button head | 4 | A lid | Bought |
| ☐ | M3 × 10 countersunk | 6 | Wing lids 4, wing locks 2 | Bought |
| ☐ | M4 × 8 button head | 4 | Hinges' free leaves to the kickstand plate | Bought |
| ☐ | M4 hex nut | 4 | Under A's ears | Bought |
| ☐ | M4 × 16 screw, any head | 4 | Hinges to A's ears (the M4 × 8 are too short through the ear) | **Get** |
| ☐ | M4 washer | 4 | Under A's ears, between roof and nut | **Get** |
| ☐ | Slim Cat6 Ethernet patch cable, about 30 cm (1 ft), plugs with small boots | 1 | Pi to the Starlink Mini | **Get** |
| ☐ | Southco E6-10-224R-50 hinge | 2 (+1) | Kickstand | Bought |
| ☐ | 3M Bumpon SJ5023 feet | 4 | Stand tips and A's bottom edge | Bought |
| ☐ | M2.5 × 6 button head | 2 | NVMe Base to the two narrow Pi posts | Bought |
| ☐ | M3 × 8 countersunk, M4 × 30 | 0 | Spares | Bought |

### Tape, glue and filament

| ☐ | Item | Uses | Status |
| --- | --- | --- | --- |
| ☐ | Generic PETG, grey, 1.75 mm | about 990 g printed. The part-used spool (about 500 g) prints the hidden parts; **buy 1 more kg, same brand and colour**, for the wing bases, lids and stand | **Get 1 kg** |
| ☐ | 3M VHB 5952 tape, 3/4 in | fuse holders, WAGOs, sensor, packs | Bought |
| ☐ | Loctite Super Glue Gel Control | adapter, nuts, relay, Powerpoles, Pi stack | Bought |
| ☐ | Kapton tape | under the WAGOs on the Witty Pi | Bought |
| ☐ | Isopropyl alcohol and lint-free wipes, dish soap | cleaning before every tape or glue joint | **Get** |

### Tools

| ☐ | Tool | For | Status |
| --- | --- | --- | --- |
| ☐ | Soldering iron + heat-set insert tips (M2.5, M3, M4) | inserts | Have + Bought: **check the tips fit** |
| ☐ | Solder, rosin core | power button | **Get** |
| ☐ | Powerwerx TRIcrimp | Powerpole contacts | Bought |
| ☐ | Crimper for insulated butt splices (or solder-seal splices) | 8 splices | **Check / Get** |
| ☐ | Klein 11061 wire stripper | all wiring | Bought |
| ☐ | Heat gun | heat shrink | Bought |
| ☐ | Hex keys: 2 mm (M3), 2.5 mm (M4) | all screws | Bought |
| ☐ | iFixit screwdriver kit | Witty Pi and relay terminals, Pi stack | Bought |
| ☐ | Digital calipers | step 0, gauge, batteries | Bought |
| ☐ | Drill bits 1 to 10 mm, used by hand | easing a tight hole | Bought |
| ☐ | Multimeter | polarity and voltage checks | Bought |
| ☐ | Bench supply 30 V 5 A | testing before the batteries arrive | Bought |
| ☐ | Needle-nose pliers, flush cutters, craft knife, small flat file, scissors | supports, brims, foam, fallbacks | **Check / Get** |
| ☐ | Bambu Lab P1P, 0.4 mm nozzle, textured PEI plate | printing | Have |

