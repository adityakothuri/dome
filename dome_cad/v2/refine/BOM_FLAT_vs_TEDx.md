# Dome v2 flat kit: what to buy, after what you already have from TEDx (21 Dec 2026)

`BOM_FLAT.md` (20 Dec) is the full v2 parts list. This file checks every row of it against what you bought or had for the TEDx kit, and says what is left to buy. The row numbers (D1, O1, A1 ...) are the ones in `BOM_FLAT.md`; links and "must be" sizes are there.

**Sources for "have":** TEDx shopping plan v5 (`~/Downloads/Dome_P1_Shopping_Plan_v5.pdf`, 9 Nov, with pack sizes), the TEDx kitting list (`Dome_Construction.md` R2) and `TEDX_DESIGN.md` section 4. I can't see your shelf, so a part only counts as "have" if one of those says you bought it **and** it matches what v2 needs: same part, same size, same hole. A TEDx part that is close but not the same is marked **buy**, with the reason.

**Two kinds of "have":**
- **spare**: left over in the TEDx bags; nothing to take apart.
- **strip**: fitted in the built TEDx kit; you get it back when you take the kit apart. Section 0 of `BOM_FLAT.md` already assumes you will (the A packs, the Pi stack).

## 1. Don't buy these: you have them

| Row | v2 needs | What you have from TEDx | Status |
|---|---|---|---|
| O1 | Southco E6-10-224R-50 hinge × 2 | 3 bought: 1 spare + 2 on the TEDx stand. Same part number | **have** (1 spare + 1 strip; or 2 strip) |
| A1 (part) | M3 × 8 countersunk ISO 10642, 90°, × 6 (lid) | M3 × 8 countersunk ISO 10642 90° (100), none used at TEDx | **have, spare**. Buy only the M3 × 30 (the $6.49 30-pack in A1), not the 640-piece assortment |
| A3 | M2.5 × 6 button head × 4 | M2.5 × 6 button head stainless (1 pack); 2 are in the TEDx Pi stack | **have** (spare + strip) |
| A5 | M3 × 5.7 insert for a 4.0 mm hole, × 26 | CNC Kitchen M3 × 5.7 (100); 10 used at TEDx. Same size as the ruthex (4.0 hole) | **have, spare** (about 90) |
| A6 | M4 × 8.1 insert for a 5.6 mm hole, × 8 | CNC Kitchen M4 × 8.1 (50); 4 used on the stand, a few lost in the ear mix-up (17 Nov) | **have, spare** (40 or more) |
| A23 | Adhesive heat shrink, 3:1 | HimaPro adhesive-lined 3:1 (1 pack) | **have, spare** |
| A24 (part) | 16 AWG silicone wire, red + black | BNTECHGO 16 AWG red + black, 25 ft each; about 0.2 m used | **have, spare**. The 22 AWG half of A24 is still to buy |
| A31 (part) | Silica gel 5 g | Silica gel 5 g (1 pack), 4 used | **have, spare** |
| A34 | Polyimide (Kapton) tape | Kapton tape (1 pack) | **have, spare** |
| A35 | Pi 5 stick-on heatsink, 10 mm tall at most | PiShop.us copper set for Pi 5: CPU block 17 × 17 × 5. Probably still on the Pi | **have** (strip, with the Pi). 5 mm tall is well under the 10.5 mm the cable bundles leave. The BOM's "15 × 15" is wording, not a CAD limit: the CAD only reserves height, and the set is made for the Pi 5's chip |
| A40 | Right-angle USB-C to micro-USB, 25 cm (AudioMoth) | The same cable (B0H6VDPKWY) | **have** (spare or strip) |
| Tools | insert tips, soldering iron, hex keys, calipers, heat gun, multimeter, bench supply 30 V 5 A, drill bits | all bought or on hand for TEDx | **have**. Hex keys are plain, not ball-end: fine |

## 2. Probably have: check before you order

| Row | v2 needs | What TEDx had | Check |
|---|---|---|---|
| A7 | M4 × 16 **button head** × 4 (hinges through the lid band) | You got M4 × 16 for the TEDx ears on 18 Nov ("any head" then) | strip them from the ears **if they are button heads** (head about 7.6 × 2.2). Socket or pan heads: buy A7 |
| A22 | Adhesive heat-shrink butt splices, 22-16 **and** 16-14 AWG | TICONN heat-shrink butt splices (1 pack); the guide used the blue 16-14 size | if the pack also has the **red 22-18** size, you're covered. A22b (12-10 to 16-14 step-down) is still to buy either way |
| A31 (part) | 2.5 mm black cable ties | "zip ties, small" on hand | any small ties do |
| A37 | Rosin-core solder | Plan v5 dropped solder; the TEDx guide said get some for the button | if you soldered the TEDx button, you have it |
| A38 (part) | 99 % isopropyl alcohol | TEDx guide said get IPA for the VHB | the 70 % bottle cleans; 99 % is better before coating (A36) |
| A13 | M2.5 standoffs, male-female, 12 mm body + 6 mm stud, × 4 | The NVMe Base Duo's own kit: 4 × 12 mm standoffs (in the TEDx Pi stack) | strip them with the Pi. If they're male-female with a 6 mm stud, skip A13; if they're female-female, buy it |
| Tools | flush cutters, needle-nose pliers | TEDx guide: "check / get" | |

## 3. Close but not the same: buy the v2 part

| Row | v2 needs | TEDx part you have | Why it doesn't do |
|---|---|---|---|
| A4 | M2.5 × 4 insert, **3.5 mm wide**, for the v2 Pi posts' 3.2 mm holes | CNC Kitchen M2.5 × 4 (100), needs a **4.0** hole | too wide: it would split the post |
| D18 | E-Switch PV0H240SS-**331**, lit, 4 lugs (switch + light ring to J1701) | PV0H240SS, 1 spare, **not lit** (plan v5: "momentary, not lit") | no light ring. It fits the 12 mm hole and works as the switch, so it is a stopgap if the lit one is late; J1701's LED pins stay empty |
| A9 / O7 | Sealed USB-C socket for a **16.2 mm** round hole | IP67 USB-C extension for a **12 mm** cutout | too small for the hole, won't seal. Your 30 USB-C dust plugs **can** cap A9, so with A9 you don't need a cap |
| A17 | Starlink Mini DC cable, cut **about 400 mm** from a plug | 25 cm cables (1 + 1) | too short. Buy the plug size that fitted your Mini at TEDx step 0 (5.5 × 2.5 if the 2.1 was loose) |
| A18 | Cat6 with a **right-angle** plug at the Pi, about 1 m, one end cut | slim straight Cat6, about 30 cm (if you bought it on 19 Nov) | straight plug, too short |
| A20 | USB-A plug on 4 bare wires | CableCreation USB-C to USB-A, 6 in | you could cut it, but it may be USB 3 (more wires to sort). A20 is easier |
| O4 | Vent M6 × 1 (6.2 mm hole) | Amphenol M12 vents (2 + 1) | M12 doesn't fit the 6.2 mm hole |
| A29 | 5-minute epoxy (magnets) | Loctite super glue gel | CA is brittle on magnets; the design uses epoxy |
| A25 / A26 | 1 mm foam tape; soft silicone foam sheet | 3 mm EVA foam sheet | wrong thickness and stiffness for the lid seam and dock rings |
| Crimping | Molex 63819-0900 or a shop (Mini-Fit HCS, D6 / D7) | Powerwerx TRIcrimp | it only crimps Powerpole contacts |

## 4. Still to buy (nothing from TEDx covers them)

- **Board order:** B1 (JLC), B5, B6, B7.
- **DigiKey:** D1 to D17 (Maxnetic halves, Molex / JST housings and terminals, VH and GH leads, MINI and PICO fuses, NTC beads), and D18 (lit button; see section 3).
- **Other shops:** O2, O3 (WISKA glands and lock nuts), O4 (M6 vent), O5 (grommets), O6 (magnets), O7 or A9 (USB-C socket), O8 or A8 (shoulder screws).
- **Amazon:** M3 × 30 countersunk (part of A1), A2 (M3 button heads × 6, × 8, × 10: TEDx had only M3 × 16 buttons), A4, A8, A9 / A10, A11, A12, A13 (unless the Duo's standoffs do, section 2), A15, A16, A17, A18, A19, A20, A21, A22b, 22 AWG wire (part of A24), A25, A26, A27, A28, A29, A30, Dyneema cord (part of A31), A33, A36, A38 flux and wick, A39 if you have no helping hands, A41.
- **Filament:** white ASA (already bought, `BOM_FLAT.md` section 1). The grey PETG left from TEDx is for coupons only: the v2 kit is ASA.
- **Tools you didn't have for TEDx:** 5 and 10 mm nut drivers (the vent nut), the Molex crimp tool or a shop, and the bring-up bench extras (`BOM_FLAT.md` section 5: electronic load or power resistor, thermocouple meter, oscilloscope, 1 % resistors).

**What this saves:** the two hinges ($57), both insert packs (about $21) and the screw assortment you no longer need (about $2.50 net) have prices in `BOM_FLAT.md`; the rest (wire, heat shrink, heatsink, cable, Kapton, silica gel) has no price there. Roughly $100 or more off the $480 to $540 estimate.

## 5. TEDx parts with no place in v2

No row in `BOM_FLAT.md` uses these. They stay in the TEDx box (or keep the TEDx kit running as a demo):

Witty Pi 5 HAT+ · Relay 3 Click · BME688 (the Waveshare one) and its STEMMA QT cables · ELEGOO jumpers · WAGO 221-415 (about 21 left) · Littelfuse FHAC0001ZXJ holders and the ATO fuses (10, 7.5, 5 A) · Anderson Powerpoles and the TRIcrimp · Amphenol M12 vents · MOCAP M12 / M16 plugs · 1.5 mm silicone cord · butyl tape · 3 mm EVA sheet · VHB 5952 · Loctite gel · Bumpon feet · zip-tie mounts · 14 AWG and 18 AWG wire · M3 × 10 countersunk · M3 × 16 button · M4 × 8 button · M4 × 30 · M4 nuts · CNC Kitchen M2.5 inserts · the 14.6 V 5 A LiFePO4 charger (handy for topping up packs on the bench) · the other 2 LF-H packs (v2 uses 2 in A) · the CableCreation cable · 32 GB microSD.
