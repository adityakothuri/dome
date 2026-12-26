# Dome v2 flat kit: build guide

17 Dec 2026, updated 19 Dec (white ASA; hinge-web relief on the stand; grommet seats in the A base) and 20 Dec (Adi: the whole enclosure is printed, the A lid too; nothing is cut from aluminium). Kit: `kit.py --V --flat`, parts in `v2/out/step/kitF/`, print plates in `v2/print_kitF_P1S_ASA/`, parts list in `refine/BOM_FLAT.md`.

**Status, plainly:** checked in CAD (114 of 114 build checks), by FEA (seal, hinge mount, tether, stand, wings) and in the slicer. Nothing has been printed, assembled, soaked or run hot. Every step below is untested by a person. Section 12 lists what is still assumed.

## 1. What the kit is

| Unit | What it is | Shaped for the Starlink? |
|---|---|---|
| **A** | flat-bottomed box: Pi, board, two packs, printed lid, kickstand | no |
| **Wings (2)** | flat-bottomed boxes, one pack each; slide onto A's sides | no |
| **Adapter** | ribbed block that fills the dish's recess, with two side rails and two lips under the dish's bottom edge | yes |
| **Latch plate** | thin plate with the two click arms (the part that clicked on the dish at TEDx) | yes |

A different dish needs a new adapter and latch plate only.

Size on the dish: 404 wide x 233 tall (245 with the lid's two tether lugs). Behind the dish's recess floor: A's lid 73 mm (its ribs and lugs 80 to 83, all under the folded stand), wings 81 mm, folded stand 87 mm (91 at its hinge blocks). The printed lid made A 1 mm deeper than the aluminium one.

**How a wing goes on:** hold it against A's side 12 mm low, the two steel screw heads drop into the two big holes (each now has a cone round it, so they find the holes by feel), slide it up 12 mm. Four magnet pairs pull it home and hold it; the gold connector pins meet face to face on the way. One screw from below locks it for transport.

## 2. Choices made for a real deployment, and why

| Question | Choice | Why | Change it if |
|---|---|---|---|
| Plastic | **ASA** on the borrowed P1S (closed chamber) | holds its shape to about 95 C, UV stable; PETG softens at 65 to 70 C and the air in A can reach about 70 C | never PLA or PETG for a field unit |
| Colour | **white ASA for every printed part** (Adi, 19 Dec 2026: the spool on the P1S is white; the plates are sliced with a white filament colour, settings unchanged) | one colour, one spool | white runs much cooler in the sun than the black planned on 17 Dec, which helps the wings (packs must not charge above 45 C). It shows dirt; wipe with soapy water. |
| Not carbon-fibre ASA | plain ASA | CF grades are stiffer but more brittle, and the latch arms and keyhole walls have to flex and take knocks; CF also wants a hardened nozzle | |
| A's lid | **printed, white ASA** (`15_A_lid`, Adi 20 Dec: no aluminium to cut). A 3 mm plate with a 7 mm rib down each side, a 5 mm raised band across the top that the two hinges bolt through (it replaces the aluminium spacers), and a tether lug at each hinge. The six screw countersinks are printed | plastic bends more than aluminium, so the ribs keep the gasket squeezed: by FEA the lid's edge lifts at most 0.11 mm where 0.15 is allowed; the middle bows 0.5 mm over the packs, under the folded stand | the lid no longer spreads heat: see Heat below |
| Strength of the prints | 5 wall loops (A's 2.6 mm walls print solid), 25 % crosshatch, 6 top and 5 bottom layers, 265 C nozzle, part fan capped at 40 %, chamber fan at 30 % | an ASA print fails between layers first; hotter and less fan is what bonds layers | |
| Shrinkage | the plates are already scaled 1.005 in X and Y | ASA shrinks about 0.5 % as it cools; the circuit board does not, so without this its eight screws would be 0.9 mm off | the fit coupon tells you if this spool differs (section 4) |
| Holding the wings | 2 shoulder screws + 4 magnet pairs + 1 lock screw per wing | no moving printed parts to wear | |
| Electrical link to the wings | Mill-Max Maxnetic, 6 pins, leads soldered to its cups and plugged into the board | 9 A per pin by its datasheet, two pins per pole | |
| Ports | each one named on the wall in engraved letters: **POWER**, **AUDIO**, **SOLAR + / -** | so nobody plugs by guesswork in the forest | fill the letters with a white paint marker and wipe the surface: they then read from a distance |
| What covers each opening | USB-C socket: its screw cap. Solar leads: MC4 caps when no panel is on. Dock pins on A with a wing off: the side cover. Starlink cords: grommets plus sealant | nothing is left open to rain or insects | |
| Rain | lid on a foam gasket, IP68 glands, sealed button, vent with a membrane, blind insert holes everywhere | | FDM walls can weep along layer lines: do the dunk test in section 11 before trusting a printed A |
| Heat | the board cools its own parts through its copper (its thermal calc counts no lid blocks, `dome-a-pcb/state/calcs/thermal.md`); the Pi gets a low stick-on heatsink on its processor (15 x 15 mm or smaller, 10 mm tall at most: the cable bundles pass 10.5 mm above it). No aluminium parts. | a printed lid cannot take heat away, so the blocks and the Pi post were dropped (20 Dec) | the box's inside air runs warmer than with a metal lid. The sun test (section 11, step 3) decides whether a field unit needs more; for the bench and TEDx-style indoor use it does not matter. A plastic lid also lets the Pi's WiFi out |
| Falling | two tether lugs on the lid's hinge band (4 mm cord holes, past A's top edge; FEA: 500 N on one lug, factor 1.8 or more in every direction), strap bars on both wings, lock screws, thread locker on the shoulder screws | | |

## 3. Order first (lead times)

Everything is in `refine/BOM_FLAT.md` with links. Order in this sequence because of delivery time:

Nothing is made by a service any more: every enclosure part is printed (20 Dec).

1. **DigiKey order** (connectors, fuses, button, sensors).
2. **Amazon order** (screws, inserts, magnets, glue, cables, tools, the Pi heatsink).
3. The Southco hinges.

## 4. Printing: Bambu P1S, white ASA

Ready-sliced plates are in **`v2/print_kitF_P1S_ASA/`**. Open one in Bambu Studio and press Print. P1S, 0.4 nozzle, textured PEI plate, generic ASA.

| Plate | Part | Time | Plastic | Supports to pull out |
|---|---|---|---|---|
| `00_fit_coupon` | fit coupon (print first) | 1 h 14 min | 22 g | a few tufts under the nut pads |
| `01_latch_plate` | latch plate, teeth up | 1 h 43 min | 54 g | none |
| `02_adapter` | adapter, flat A-side down | 8 h 49 min | 212 g | small tufts at the rail tips |
| `03_A_base` | A base, flat floor down (brim on layer 1: trim it with a knife) | 16 h 31 min | 304 g | one block filling the plug tunnel (54 x 78 x 12, pull it out from the open bottom); pin-sized plugs in the four screw holes to poke out |
| `04_wing_L_base` | left wing base | 8 h 24 min | 147 g | in the mount recesses on the side that faces A, under the strap bar |
| `05_wing_R_base` | right wing base | 8 h 21 min | 147 g | as the left |
| `06_wing_L_lid` | left wing lid | 0 h 51 min | 18 g | none |
| `07_wing_R_lid` | right wing lid | 0 h 51 min | 18 g | none |
| `08_stand` | kickstand, logo up (brim: cut it off) | 6 h 46 min | 126 g | a few specks at the hinge blocks; check the 45 degree relief beside each hinge block is clean (the hinge's web sits there) |
| `09_dock_pod` | left dock pod | 0 h 27 min | 6 g | a thin web in the open chamber |
| `10_dock_pod_R` | right dock pod | 0 h 27 min | 6 g | as the left |
| `11_cover_L` | left side cover (A used without wings) | 4 h 53 min | 83 g | as the wing |
| `12_cover_R` | right side cover | 4 h 54 min | 83 g | as the wing |
| `13_release_key` | release key | 0 h 23 min | 7 g | none |
| `14_dock_solder_jig` | solder jig for the dock connectors | 0 h 34 min | 12 g | none |
| `15_A_lid` | A's lid, inside face down, ribs and lugs up | 6 h 19 min | 165 g | none; no brim (with one it would not fit the bed) |

One kit without the fit coupon and the side covers: about 56 hours of printing and 1.20 kg of ASA. Everything on the list: 68 hours, 1.39 kg. Buy two 1 kg spools.

**Changed on 20 Dec, reprint these if you printed them before:** `03_A_base` (its top-wall fence is notched where the lid's two tether lugs pass), `02_adapter` (four drain notches that sat in solid ribs were sealed holes; they are filled), and the new `15_A_lid`. Every other plate is unchanged from 19 Dec, so `01_latch_plate` and the wings, stand and covers can be printed as they are.

**Finish (20 Dec, Adi: a middle ground between strength, speed and looks):** the parts seen from outside (`03`, `04`-`08`, `11`, `12`, `15`) print at 0.16 mm layers with a slower outer wall between inner walls (inner-outer-inner, 40 mm/s, 2000 mm/s2), a scarf seam and slower top skins; walls, temperature, fan and shell thickness are the same, so strength is unchanged. Hidden and functional parts (`01`, `02`, `09`, `10`, `13`, `14`) stay at 0.20 mm. About 11 h more than all-0.20.

Every plate was checked in its g-code: P1S, ASA, 265 C, 5 walls, 25 % infill, nothing printed outside the bed or in the nozzle-wipe corner, and the parts come out 0.5 % oversize in X and Y on purpose (the fit coupon's bar is drawn 120.00 and sliced 120.60).

Before any long print:
- **Dry the ASA** (80 C, 4 h or more). Wet ASA splits between layers.
- **Door and top cover closed.** Heat the bed to 100 C and wait 15 minutes so the chamber is warm.
- **Clean textured plate**, a thin film of glue stick under the big parts.
- **Air:** ASA fumes smell and irritate. Print in a room you can air out, not a bedroom.
- **Start the A base on a full spool** (304 g; the parts before it use most of one).
- If a corner of the A base lifts in the first 10 layers, stop and restart: a warped box will not take its lid.

**Print order (each step proves the next):**

*Skipping the fit coupon (Adi, 19 Dec):* fine. Print `01_latch_plate` first instead. It is a real part, and it doubles as the shrink check. When it is cold, measure its width between the two long straight edges (the 209 mm and 93 mm flats), with the caliper jaws about 2 mm up from the bed face, above the first layer with calipers: it is drawn **141.0 mm**. Anything from 140.8 to 141.2 is fine, so go on. Outside that, the spool shrinks differently from the 0.5 % allowed for: re-slice with `ASA_XY_SCALE=<1.005 x 141.0 / your measurement>` before the A base, otherwise the eight board screws will not line up. The inserts, nuts, magnets and shoulder screws then get their first try in the real parts. Their holes are the datasheet sizes listed in `v2/state/FIT_VERIFY_19DEC.md`.


1. **`00_fit_coupon`** (1 h 15 min). Then:
   - Measure the bar's length with calipers. It should be **120.0 mm** (119.7 to 120.3 is fine). If it is outside that, the spool shrinks differently: re-slice with `ASA_XY_SCALE=<1.005 x 120 / your measurement>` (command at the end of this section) before printing anything big.
   - Set one M3, one M4 and one M2.5 insert in its three holes (section 5). They should sink flush and hold a screw.
   - Drop the gland's brass nut and the button's nut into their two slots behind the wall. Each should sit flat and not turn. Push a gland, the button, the vent and the USB-C socket through their holes.
   - Push a magnet into the side pocket. It should go in with finger pressure.
   - Screw a shoulder screw into a scrap and run it down the keyhole slot: head through the big hole, shank along the slot to the narrow end.
2. **`01_latch_plate` and `02_adapter`.** Screw them together with four loose M3 x 30 and click them onto the real dish. The key (`13_release_key`) must release them. This proves the dish fit before 12 hours go into A.
3. `14_dock_solder_jig`, `09` and `10_dock_pod`: then you can start soldering the dock connectors while the big parts print.
4. **`03_A_base`**, then the wings, lids, stand and covers.

To re-slice everything yourself (from `dome_cad/`): `DOME_KIT=kitF .venv/bin/python v2/scripts/slice_p1s_asa.py` (add part names to do only some; `ASA_XY_SCALE=1.006` in front changes the shrink allowance).

## 5. Preparing the parts

**Heat-set inserts** (soldering iron with an insert tip, about 250 C for ASA; push straight until flush, let it cool before touching):

| Where | Insert | Count |
|---|---|---|
| A: lid bosses 6, board posts 6, floor pedestals 2, lock lugs 2 | M3 x 5.7 | 16 |
| A: underside of the floor, for the adapter screws (from outside) | M3 x 5.7 | 4 |
| A: side walls, for the dock pod screws (from outside) | M3 x 5.7 | 4 |
| Each wing base: lid screws | M3 x 5.7 | 2 per wing |
| A: hinge bosses 4, shoulder-screw pads 4 | M4 x 8.1 | 8 |
| A: Pi posts | M2.5 | 4 |

**Magnets** (16; 8 per side: 4 in A's pads, 4 in the wing). Stack all the magnets in one stick and mark the same face of each with a paint pen as you take them off. Every magnet in A goes in **marked face out**; every magnet in a wing goes in **marked face in**. A dab of epoxy in the pocket, push flush, wipe. Check each pair attracts before the epoxy sets.

**Lid:** the countersinks are printed; nothing to drill. Run each 3.4 mm hole through with a 3.4 mm drill by hand if a screw binds. Stick the 2 x 1 mm foam tape round the inside face's edge (the flat face that was on the bed).

**Pi heatsink:** stick it on the Pi's processor before the Pi goes into A (BOM A35: 15 x 15 mm or smaller, 10 mm tall at most; the lid is 21 mm above the chip but the Pi's cable bundles pass at 10.5 mm).

**Letters:** run a white oil paint marker over POWER, AUDIO, SOLAR, + and -, wait a minute, wipe the surface with a cloth barely damp with alcohol. Paint stays in the letters.

## 6. The dock connectors (do these on the bench while A prints)

Each side has a Mill-Max Maxnetic pair: the **spring half** (878-22-006-00-011101) goes in a dock pod on A, the **target** (879-20-006-00-011000) goes in the wing. Six gold cups on the back of each take the wires. The connector carries current only; the wing hangs on the screws and magnets.

**Wire order, the same on all four parts.** Six cups in a row. Starting from the end that will be nearest the **lid**:

| Cup | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Wire | red (+) | red (+) | thin (NTC) | thin (NTC) | black (-) | black (-) |

Red and black never sit next to each other, so a solder blob between neighbours cannot short the pack.

**Which end is the lid end:** hold a spring half and a target together. They snap face to face one way round only (each has a north and a south magnet). While they are together, put a paint dot on the same end of both. The dot end is cup 1 and goes toward the lid.

### 6a. Spring half and pod (A side), twice

Leads (bought with the terminal already crimped on, see the BOM): 1 red and 1 black 16 AWG Mini-Fit lead, 2 JST GH leads (cut a 305 mm double-ended GH lead in half to get two).

1. Put the spring half in the solder jig face down, dot end at the "+" mark. The cups point up.
2. Red lead: strip 6 mm, split the strands into two equal bundles, twist each, tin them. Solder one bundle into cup 1 and the other into cup 2. Black lead the same into cups 5 and 6. One GH lead into cup 3, one into cup 4 (either way round).
3. Meter: red to black open circuit; red to each thin wire open circuit.
4. Masking tape on the table. Lay the pod on it mating face down. Push the spring half into the pod's mouth from the open side until its face touches the tape, dot end toward the pod's lid end (the pod's two screw holes are at the other, lower half).
5. Bend the leads once toward the open side.
6. Fill the chamber round the cups with neutral-cure RTV silicone and smooth it level. Leave 24 h. Peel the tape.

### 6b. Target (wing side), twice

1. Target face down in the jig, dot end at "+".
2. The pack's red lead goes through the 10 A fuse (soldered in line at the pack, covered with adhesive heat shrink), then split in two into cups 1 and 2. The pack's black lead split into cups 5 and 6. The temperature bead's two wires into cups 3 and 4.
3. Meter check as above. Then measure the pack voltage across the target's outer pads: about 13 V, **plus at the dot end**.
4. Bed the target in the wing's pocket with RTV, dot end toward the wing's lid, face flush with the pocket's rim.

### 6c. In A

1. Push each pod's four terminals through the small window in A's side wall from outside (bare terminals pass; a plug housing would not).
2. Thin bead of RTV round the window, press the pod on, fix it **from outside** with 2 x M3 x 10 button heads.
3. Inside A, click the red terminal into cavity 2 and the black into cavity 1 of a Mini-Fit 2-way housing. Click the two GH terminals into a 2-way GH housing.
4. Left pod to **J431** and **J432**, right pod to **J401** and **J402**, but only after step 5.
5. Polarity check, once per side, before that plug ever goes into the board: hang the finished wing on A and meter the loose Mini-Fit plug. About 13 V, **cavity 2 plus**.

## 7. The other cables

| Cable | How |
|---|---|
| **Solar** | Cut a 3 ft MC4 extension pair in half. One half's red lead and the other half's black lead go through the two glands (right wall), MC4 ends outside. Inside, butt-splice each to a pre-crimped 16 AWG Mini-Fit lead: **red to cavity 3, black to cavity 1** of the 6-way housing, into **J201**. The gland marked + on the wall is the upper one. |
| **Starlink power** | Meter the dish's original cable first and write down which part of the barrel plug is plus. Cut a third-party Starlink Mini DC cable about 400 mm from one plug. Push the cut end through the grommet in the tunnel's end wall from outside. Inside, splice to the two-wire VH lead (red +, black -) into **J1201**. |
| **Ethernet** | Take a right-angle Cat6 patch cable. The right-angle plug goes in the Pi. Cut the other plug off, push the cut end out through the grommet in the tunnel's side wall, and crimp a pass-through RJ45 plug on it (order T568B: white-orange, orange, white-green, blue, white-blue, green, white-brown, brown, with the clip facing away from you). Test it with the tester from the crimp kit before closing A. |
| **AudioMoth USB-C** | Screw the sealed USB-C socket into the left wall. Its tail plugs into the USB-C screw-terminal adapter; from there four wires go to the 5-way GH plug at **J1401** (1 VBUS red, 2 D- white, 3 D+ green, 4 GND black). |
| **Pi USB data** | USB-A pigtail in a Pi USB port; its four wires to the 7-way GH plug at **J1402** (same colours, cavities 1 to 4). Thin wires: join them with the white solder-seal sleeves and the mini heat gun. |
| **Button** | Solder four 22 AWG wires to the button's lugs (two for the switch, two for the light ring, marked + and -), heat shrink each, and join them to GH leads for **J1701** (1 LED +, 2 LED -, 3 and 4 the switch). |
| **A's packs** | Each pack's own red and black leads get a Mini-Fit terminal: splice a short pre-crimped 18 AWG lead on. **Red in cavity 3, black in cavity 1** of a 4-way housing; **J301** and **J321**. Tape one temperature bead to each pack: **J101**, **J102**. |
| **Pi harness** | 20-way Micro-Fit to the Pi's 40-pin header: the board project's `out/HARNESS.md` has the pin table. This is the one harness worth having made (a cable shop, or Molex's cable creator). |

Seal both grommets with a bead of RTV inside and out once the cables are in. The grommet is McMaster 1061T168 (11.1 mm flange, for a 2.38 mm panel): since 19 Dec each 8 mm hole has a round seat cut on both faces (wall 2.3 there) so the flanges lie flat.

## 8. Assembly order

1. **Adapter onto A.** A floor up. Adapter on it (flat to flat), latch plate on the adapter (teeth away from A). Four M3 x 30 countersunk screws through plate and adapter into A's floor inserts.
2. **Wall parts, all from outside:** drop each nut into its printed slot inside A, then screw the part in from outside: two solar glands (right wall), button and USB-C socket (left wall). The vent goes in with its nut inside (10 mm nut driver).
3. **Dock pods** (6c).
4. **Shoulder screws:** 4, a drop of plastic-safe thread locker, snug.
5. **Pi stack** on its four posts (Base Duo, four M2.5 standoffs, Pi on top).
6. **Two brass standoffs** into the floor pedestals.
7. **Board:** straight down onto the posts, 8 x M3 x 6, each until the head touches, then an eighth of a turn.
8. **Plug every lead in** (section 7). Tighten the glands.
9. **Side covers on** (A's dock pins are live once the packs are in).
10. **Packs in**, plug each in after its polarity check.
11. **Lid on**, silica gel sachet inside, 6 x M3 x 8 countersunk. The four side screws sit at the bottom of open slots in the side ribs. Snug only: the lid bottoms on printed stops, more torque just strips the inserts.
12. **Hinges and stand:** the Southco hinge's two leaves are different. The leaf with **two arms round the barrel ends** goes on the lid's raised band (M4 x 16 through the leaf, the 5 mm band and the lid into A's inserts; the band replaces the old aluminium spacers). The **plain leaf with the sloped web** next to the barrel goes on the stand, web side against the stand, so the web sits in the 45 degree relief beside each hinge block (19 Dec fix: before it the stand would have stood on the web). Flat backs down on both. Four thread-forming screws into the stand.
13. **Wings:** lid bonded with MS polymer and two screws; cover off A, wing on 12 mm low, slide up until the magnets pull it home, lock screw in from below.

## 9. Onto the dish

1. Stand next to the dish with the kit. Plug the Starlink power cord and the Ethernet cord into the dish. Both cords come out of A's underside in the open channel in the middle of the adapter.
2. Set the adapter on the recess floor about 25 mm below its final place, cords tucked into the channel.
3. Slide the kit up toward the ports until both latches click. The dish's bottom edge now sits on the adapter's two lips.
4. To remove: push the release key in at the bottom edge between the two lips, slide the kit down.

It is easier with the dish face down on a table and with the wings off A (half the weight).

## 10. First power-up

Follow the board project's `out/BRINGUP.md`. In short: no packs in; check the Pi harness pin 1 mark; one pack at a time; every pack's polarity metered at its plug before it goes into the board.

## 11. Tests before the forest

1. **Dunk:** A closed, paper towel inside, glands plugged, 30 minutes under 300 mm of water. Dry paper = pass. If it weeps through a wall, brush thin epoxy over the inside of that wall.
2. **Sprinkler:** whole kit on the dish, wings on, 30 minutes of hose spray from above and the sides. Open A and both wing docks: dry.
3. **Heat:** closed kit in full sun, 2 hours, charging. Read the pack and board temperatures from the Pi.
4. **Hang:** a week on a tree, strap and tether on (the cord goes through the two lugs on the lid's top edge).

## 12. Still assumed (measure when the part arrives)

- Button nut: CAD has 14.0 across flats x 2.5 thick. The maker's drawing does not give it.
- Gland nut: CAD has 15.0 x 3.0 (brass). A nylon nut is bigger and will not fit the slot.
- USB-C socket nut thickness (20.6 across flats is from the drawing).
- Under the Pi's NVMe Base Duo: CAD leaves 5.9 mm.
- Starlink barrel plug polarity.
- Whether a stretched silicone grommet seals a 5.8 mm Ethernet cable well enough alone (RTV is in the steps for that reason).
- The printed lid's seal and lugs are FEA results, not tests: the sprinkler test (section 11) is what proves the seal.
- Pi heatsink: the envelope is from the CAD; pick one that fits it (see the BOM).
- No strength simulation was run on the adapter; its loads are small by hand calculation (10.5 N per insert against about 300 N typical).
