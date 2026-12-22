# Dome TEDx kit: build guide

**A** (the centre box) latches to the back of a Starlink Mini. Two **wings** slide on beside it, one battery each. A **kickstand plate** folds out of the back of A.

![The finished kit on the back of the Mini](reports/tedx/guide/g00_kit.jpg)

## The plan on one page

The batteries arrive last. So you build and test the whole kit **without them**, on the bench supply. When they arrive they only have to be checked, joined and switched on.

| Phase | What you do | Time | Batteries needed |
| --- | --- | --- | --- |
| **1. Build it** | Steps 0 to 12: inserts, glue, ports, Pi, wiring, wings, stand | about 8 hours over 2 days | No |
| **2. Prove it works** | Step 13: every wire and function tested on the bench supply | about 2 hours | No |
| **3. Battery day** | Step 14: check each pack, join it, switch on | about 45 minutes | Yes |

### Three rules

1. Do the steps in order. Each one ends with a **Check**. Tick every box before you go on.
2. **All fuses stay out** until a step tells you to fit one.
3. If a check fails and the fix under it does not work, stop and tell Claude what you see.

### Words used

- *Up the dish*: toward the dish's top edge, where the Starlink plugs are.
- *Back*: the side facing away from the dish. You work from the back, with the lids off.
- *Board side* of a battery: the end with the small green circuit board under the wrap, where the leads come out.
- *+BUS* and *-BUS*: the two groups of orange lever connectors that every red wire and every black wire meets at.

The pictures are views of the CAD with labels, not photos. In the top-down pictures you are looking at the back of the kit, with the dish's top edge at the top of the picture.

![All the parts, pulled apart](reports/tedx/guide/e01_exploded.jpg)

The parts list, print settings and wire lengths are in the **Reference** section at the back.

# Phase 1. Build it (no batteries needed)

## Step 0. Five quick checks on parts you have (20 minutes)

| # | Check | Pass | If it fails |
| --- | --- | --- | --- |
| 1 | Stack the Pi 5 on the NVMe Base with the Witty Pi on top, on their own standoffs. Measure from the underside of the NVMe Base board to the top of the Witty Pi | 42.5 mm or less with the NVMe Base **Duo** and its 12 mm standoffs (up to 43.5 is fine) | Tell Claude the number |
| 2 | Measure the Relay 3 Click: board plus the blue relays | 17 mm or less | Tell Claude the number |
| 3 | Plug the Starlink DC cable into the Mini | Seats firmly, no wobble | It is a 2.1 mm plug: swap it for a 5.5 × 2.5 cable |
| 4 | Find the four **long bolts** in the NVMe Base kit. Measure a head | 5.2 mm across or less, 2.6 mm tall or less | Tell Claude the sizes |
| 5 | Screw a heat-set tip onto your cold soldering iron | It fits | Get tips that fit your iron |

## Step 1. Clean up the prints (45 minutes)

![The printed parts, spread apart](reports/tedx/guide/g01_printed_parts.jpg)

From left to right: right wing (base, lid), A (base with the adapter under it, lid in front, the kickstand plate in front of that), left wing (base, lid). The blue part is the release key.

**You need:** needle-nose pliers, craft knife, calipers, isopropyl alcohol and a wipe.

**Do**

1. Pull the supports off the three bases. Grip each trunk with the pliers and rock it off.
2. Pick the last bits out of the Powerpole windows, the port holes, the wing's slot and **the battery pockets of both wings**. Run a fingertip over each pocket floor: it must be smooth.
3. If a part has a brim, run the knife flat along the bottom edge.
4. Wipe every part with isopropyl alcohol.
5. Measure the battery pockets with the calipers, at the top rim:

| Part | Measure | Should be |
| --- | --- | --- |
| A base, each battery pocket | width, beside the Pi | 40.4 mm |
| A base, each battery pocket | length | 114.2 mm |
| Each wing base | pocket width | 73.4 mm |

6. If you printed the gauge (`00g_pack_gauge`): stand it in each of A's pockets (72.5 tall, the end with two holes up the dish) and lay it flat in each wing. Put the lid on each time.

**Check**

- ☐ Every part sits flat on the table without rocking.
- ☐ The adapter's two latch arms flex and spring back. The key's two tines slide in the adapter's channels.
- ☐ No pocket is more than 0.3 mm smaller than the table.
- ☐ Gauge (if printed): drops to the floor with a light push, and each lid sits flat on top of it.

**If it goes wrong:** a pocket is small or the gauge binds. Tell Claude the number now, while there is still time to fix one part.

## Step 2. Heat-set inserts (1 hour, including practice)

An insert is a small brass nut with ridges on the outside. You melt it into a printed hole with the soldering iron. The plastic sets round the ridges, and you then have a metal thread that a screw can go in and out of many times.

![The four moves](reports/tedx/guide/d05_insert.svg)

**You need:** soldering iron, the three insert tips (M2.5, M3, M4), all the inserts, pliers or tweezers, the calipers (their steel jaw is your cold flat metal), one M3 screw, one M4 screw, one M2.5 screw, the craft knife.

### 2a. Set up

1. Screw the **M3 tip** onto the iron while it is **cold**.
2. Set the iron to **230 °C**. Wait until it gets there.
3. Work at a table with a window open. Put the part down so the hole points **straight up** and the part cannot slide.
4. Lay out the inserts, the tweezers and the calipers within reach of your free hand.
5. The tip and the insert stay hot for a minute. Never touch either with your fingers. Move inserts with the tweezers.

### 2b. The move

1. Stand the insert on the hole with the tweezers, **narrow end down**. It sits in the hole's mouth by itself.
2. Lower the iron's tip into the insert. Hold the iron **upright**, like a pen pointing at the floor.
3. Count **3 seconds** without pushing. The plastic starts to soften.
4. Now let the **weight of the iron** sink it. Add only a light touch. It takes about 5 seconds. Look from the side as it goes, to keep the iron upright.
5. **Stop when the top of the brass is level with the plastic.** Lift the iron straight up and out.
6. At once, press the flat of the caliper jaw on top of the insert and hold for **5 seconds**. This sets it level and square.
7. Leave it alone for 1 minute.

### 2c. Practise first

Do not start on the real parts. Practise on the **two scrap wing bases** (the ones with the rough undersides). Each has two real M3 holes, in the two bosses on its outer side. If you printed coupons `00b` and `00d`, they each have one more.

Count your M3 inserts first: the real parts need **10**. Practise only with the spares.

- ☐ Three practice inserts in a row came out level, upright, and took a screw by hand.

### 2d. The real parts

Put a tick on the part with a marker after each insert, so you never miss one.

![Inserts in the A base](reports/tedx/guide/g02_inserts_A.jpg)

| Order | Part | Tip | Insert | How many | Which holes |
| --- | --- | --- | --- | --- | --- |
| 1 | Right wing base | M3 | M3 × 5.7 | 2 | The two round bosses on the outer side, at the rim |
| 2 | Left wing base | M3 | M3 × 5.7 | 2 | Same |
| 3 | A base | M3 | M3 × 5.7 | 4 | The four lid bosses: two at the top wall, two at the bottom wall |
| 4 | A base | M3 | M3 × 5.7 | 2 | One in the top of each ear's finger (the block that sticks out sideways from each ear) |
| 5 | A base | **M2.5** | M2.5 × 4 | 2 | The two **narrow** Pi posts only |
| 6 | Kickstand plate | **M4** | M4 × 8.1 | 4 | Two in each hinge head, from the flat side that faces the hinge |

**Every hole that gets an insert is in this table. Any other hole stays empty.** Two places look like insert holes and are not:

- **The two wide Pi posts.** Their holes are pockets for bolt heads.
- **The two holes in the raised pad on top of each ear.** They are not used at all (step 3).

To change tips: switch the iron off, wait until it is cold, swap the tip, heat up again.

The M4 inserts are bigger and take longer: count 5 seconds before they start to sink.

**Check, for every insert**

- ☐ Level with the plastic (run a fingernail across it: no step up, and no more than a hair down).
- ☐ Upright: a screw turned in by hand stands straight, not leaning.
- ☐ The screw turns in by hand for at least four turns.
- ☐ Count: 10 × M3, 2 × M2.5, 4 × M4 fitted.

**If it goes wrong**

| What you see | Fix |
| --- | --- |
| It went in crooked | Put the iron back in for 3 seconds, straighten it, press flat again |
| It stands proud of the plastic | Iron in for 3 seconds, let it sink the rest, press flat |
| It went too deep | Try the screw. If the screw still bites, leave it. If not: turn a screw two turns into the cold insert, reheat the insert by holding the iron on the screw head for 10 seconds, and pull up gently with pliers until it is level |
| Plastic inside the thread | Turn the screw all the way through once, by hand. It clears the thread |
| A ring of plastic has risen round the insert | Let it cool, then slice it off level with the knife |
| The insert spins or pulls out later | Take it out, put a drop of Loctite gel in the hole, press the cold insert back in, leave it an hour |

## Step 3. Hinges onto the ears (30 minutes)

The kickstand's two hinges bolt onto the raised pad on top of each ear. **The two holes printed in each pad are in the wrong place** (a mistake in the design, found 18 Nov), so you drill two new ones, using the hinge itself to mark them. The hinge covers the old holes.

Each hinge has a flat back and two leaves. One leaf has two arms that wrap round the ends of the barrel: that leaf goes on the ear. The plain leaf is for the kickstand plate (step 11).

**You need:** 2 hinges, drill with a 3/16 in (4.8 mm) bit, marker, 4 × M4 × 16 screws, 4 × M4 washers, 4 × M4 nuts, a strip of card about 1 × 12 cm, masking tape, torch.

**Do**

1. Lay a hinge opened flat on the ear, **flat back down**, barrel parallel to A's top wall, on the side of the pad that faces A's bottom end.
2. Slide the leaf with the arms onto the raised pad. The pad is the same size as the leaf: line up their edges all round.
3. Hold it still and mark the pad through the leaf's two holes.
4. Take the hinge off. Drill straight down at each mark. The bit breaks through into the ear after about 6 mm.
5. Poke a hole near one end of the card strip. Tape a washer and then a nut over it, washer on top.
6. Put the hinge back. Push a screw down through the leaf and the new hole. Slide the strip into the ear through the opening in A's side wall, press it up, and turn the screw by hand until it catches the nut. Snug, hand-tight.
7. Pull the strip out. Do the second hole, then the other ear.

**Check**

- ☐ Both hinges sit flat on their pads, barrel along A's top wall.
- ☐ All four screws are snug, each with a washer and a nut under the ear's roof.

**If it goes wrong:** if a new hole runs into an old one, carry on: the leaf on top and the washer underneath both span the gap. If supports are still inside the ear, warm it with the heat gun for 5 seconds and twist them out with needle-nose pliers first. The hinges are stiff by design and you never need to move them by hand.

## Step 4. Glue the adapter under A (15 minutes, then 1 hour clamped)

The adapter is the thin plate with the two latch arms. It becomes A's bottom layer. **This joint is permanent**, so do the dry fit carefully.

![Adapter under A](reports/tedx/guide/e02_adapter.jpg)

**You need:** adapter, A base, Loctite gel, isopropyl alcohol, the release key, something heavy and flat (books).

**Do**

1. Wipe both mating faces with isopropyl alcohol.
2. Dry-fit the adapter into the bottom of the A base, **latch teeth pointing away from A** (toward the dish). It must sit flush all round.
3. Take it off. Run a thin line of Loctite gel round the adapter's **edge only**.
4. **No glue on the two latch arms, the slots round them, or the two key channels.**
5. Press together, check it is flush, and put the weight on for 1 hour.

**Check**

- ☐ Press each latch arm with a fingertip: it moves and springs back.
- ☐ The release key slides into its channels and runs freely.

**If it goes wrong:** an arm is stuck. Work the knife tip along the slot round it until it frees.

## Step 5. Ports and the power button (45 minutes)

All five go into A's bottom face from outside, with their nuts inside.

![The ports on A's bottom face](reports/tedx/guide/g05_ports.jpg)

**You need:** power button, 2 vents, MOCAP M12 plug, the nut from the third (spare) vent, USB-C panel socket, pliers, one female-female jumper wire, heat shrink, soldering iron and solder.

**Do: the button's wires first**

1. On the Witty Pi find the row of 7 empty holes marked **P2**. Two of them are **SWITCH** and **GND**, but the labels are printed on the back of the board. From the top: **GND** is the one **square** pad, at the end of the row next to the coin cell and the "P2" text. **SWITCH** is the **third** hole from that end (GND, one hole skipped, SWITCH).
2. Cut one jumper wire in half. Strip 5 mm from each cut end.
3. Solder the two wires into the SWITCH and GND holes (or solder a 2-pin header there and push the jumper's sockets onto it).
4. Slide a piece of heat shrink onto each wire. Solder one wire to each of the button's two lugs. Shrink the tubes over the joints. Either way round works.

**Do: fit the ports, in this order**

| Order | Position | Part | Note |
| --- | --- | --- | --- |
| 1 | Bottom row, right | USB-C panel socket | Coil its cable in the space behind it |
| 2 | Bottom row, middle | M12 vent | Hand-tight plus a quarter turn with pliers on the nut |
| 3 | Top row, left | Power button | |
| 4 | Top row, middle | M12 vent | Don't cover the caps |
| 5 | Top row, right | MOCAP M12 plug with its O-ring (or a ring of butyl tape under its flange) | Hold it with the spare vent's nut |

The bottom row goes in first because the top row sits over its nuts. Slide each outer nut in from the middle of the box: a lid boss overhangs the two outer positions.

**Check**

- ☐ All five are tight and none turns in its hole.
- ☐ Meter on continuity across the button's two wires: beeps only while the button is pressed.

**If you cannot solder:** fit the button unwired so the hole is closed. In step 13c set the Witty Pi's **Default state when powered** to **ON**. The Pi then boots whenever the kit gets power, and you shut it down from software. The kit still works.

## Step 6. Well cap, Starlink cable and the Pi (1 hour)

![Well cover and Pi stack](reports/tedx/guide/g03_pi.jpg)

**You need:** well cap (the 19 Nov print, with the wide slot), Starlink DC cable, slim Ethernet cable about 30 cm long, butyl tape or Loctite gel, Pi 5, NVMe Base kit with SSD, Witty Pi with its standoffs and screws, coin cell, copper heatsink, 2 × M2.5 × 6 screws, small screwdriver.

**Do: the well cap and cable**

Two cables go through the cap: the Starlink's power cable and an Ethernet cable from the Pi to the Starlink. The Pi's own WiFi is kept free for the camera traps' hotspot.

1. **First test the Ethernet cable in the Mini, before anything else.** Pull the rubber plug out of the Mini's rectangular port and push one end of the cable in. It must click and stay in when you tug it. The port is a deep 13 × 10 mm opening: a plug with a fat rubber boot will not go in. If it doesn't click, get a slimmer cable.
2. The well cap is a small open box with a wide slot in its roof. Feed the Starlink power cable's **bare end** up through the slot from the open side. Leave the plug and about 6 cm of cable underneath.
3. Feed one end of the Ethernet cable **down** through the same slot from the roof side. Turn the plug on its side to pass it. Leave that plug and about 6 cm of cable underneath.
4. Stand the cap on A's floor over the rectangular hole, open side down, open end against A's top wall. The two notched feet go toward the Pi.
5. Fix it with a thin bead of butyl (or two dabs of Loctite gel) under its walls.
6. Both plugs now hang out through the opening in A's top wall. Do **not** pack butyl round the cables in the slot yet: that happens in step 15, after A has been on the dish once.
7. The Ethernet cable's other end goes into the Pi's Ethernet socket once the Pi is in (below). Do that **before** fuse holder F6 is stuck down in step 7: F6 stands over that socket.

**Do: the Pi stack**

A has four posts. Two are narrow with a brass insert (**screw posts**). The two on the other diagonal are wide with a 5.6 mm hole (**pocket posts**).

![Pi stack on its posts](reports/tedx/guide/d01_pi_mount.svg)

1. Stick the copper heatsink on the Pi's CPU. Fit the SSD and the flat cable to the NVMe Base as Pimoroni describes. Fit the coin cell to the Witty Pi.
2. Push a **long bolt** up through the NVMe Base at each of the two **pocket** corners. Spin one of the NVMe Base kit's standoffs (12 mm on the Base **Duo**) down onto each, finger-tight.
3. Turn the NVMe Base so the end the Pi's USB sockets will be over points **up the dish**. Lower it: the two bolt heads drop into the pocket posts.
4. Fix the other two corners to the screw posts with **2 × M2.5 × 6**, straight down into the inserts. Snug, not tight.
5. On the bench, fit a **Witty Pi 11 mm standoff** on top of the Pi at each of the two screw-post corners, with a Witty Pi screw up from underneath.
6. Lower the Pi over the two long bolts. Plug in the flat cable. Spin the other two 11 mm standoffs onto the long bolts' ends.
7. Push the Witty Pi onto the 40-pin header. Fit its four top screws.

**Check**

- ☐ The stack does not rock or lift when you tug it gently.
- ☐ The USB and Ethernet sockets face up the dish.
- ☐ The Starlink plug reaches out through A's top wall.

## Step 7. Stick down the fuse holders, relay, sensor and WAGOs (45 minutes)

**All fuses stay out.** Wipe each surface with isopropyl alcohol before VHB tape goes on, and press each taped part for 10 seconds.

![Where the electronics sit](reports/tedx/guide/g04_electronics.jpg)

**You need:** 4 fuse holders (F1, F2, F5, F6), Relay 3 Click, 3 jumper wires, 2 pieces of red 18 AWG wire (150 mm and 130 mm), BME688 with its STEMMA cable, 4 WAGOs, VHB tape, Kapton tape, Loctite gel, zip ties, a marker.

**Do: prepare the relay on the bench first.** Once it is in A you cannot reach its pins or the ends of its terminals.

![Relay terminals](reports/tedx/guide/d04_relay.svg)

1. Strip 6 mm from both 18 AWG wires. Put the 150 mm one in relay 1's **COM** terminal and the 130 mm one in relay 1's **NC** terminal. Tighten and tug.
2. Bend each wire **straight up, right at the terminal's mouth**.
3. Push three jumpers onto the relay board's pins: **5V**, **GND**, and relay 1's control pin (the pin in the mikroBUS **RST** position; marked RL1 or REL1 on some boards).

**Do: place everything**

| Order | Part | Where | How |
| --- | --- | --- | --- |
| 1 | Relay 3 Click | Top-left in the picture, in the printed cradle, pins **down**, terminal end toward A's top wall | Rest its two short ends on the cradle's rails with a dab of Loctite gel on each. Tuck the two red wires into the recess in the wall |
| 2 | F2 holder | Top strip, far right in the picture, standing on edge, cap toward the lid | VHB on its side, against A's side wall |
| 3 | F5 holder | Next to F2 | VHB to F2's side |
| 4 | F1 holder | Beside the relay, on the Pi side of the cradle's wall | VHB to the cradle wall, top level with F2 |
| 5 | BME688 | Under F1, on edge against the same cradle wall | Plug the STEMMA cable in first, then VHB |
| 6 | 4 × WAGO | On top of the Pi stack, in two piles of two, back to back. Front pile on the flat tops of the USB sockets; rear pile on the Witty Pi behind it | Don't stick them yet: set them in place to check the fit, then fit them during step 8a. In each pile the **bottom** WAGO is **+** and the **top** one is **-** (the batteries' black wires go into the top one on battery day). Mark them with the marker |
| 7 | F6 holder | Top strip, next to F5 on its Pi side, standing on edge, cap toward the lid. It stands over the Pi's USB end and does not touch it | VHB to F5's side |

Write F1, F2, F5, F6 on the holders' caps with the marker.

**Check**

- ☐ Nothing stands above A's rim.
- ☐ Every taped part resists a firm tug.
- ☐ The relay's two terminal screws can still be reached from above.

## Step 8. Wire A (2 to 3 hours)

Take this slowly. Make one joint, tug it, then the next.

**The three kinds of joint**

- **WAGO lever:** strip 11 mm. Lift the orange lever fully. Push the wire in until it stops. Close the lever. Tug.
- **Butt splice:** first see step 9a to learn which kind you have. Strip 7 mm.
- **Screw terminal** (relay, Witty Pi): strip 6 mm, twist the strands, no solder, tighten firmly, tug.

![Power wiring](reports/tedx/guide/w01_power.png)

**You need:** 14, 16 and 18 AWG wire, wire stripper, butt splices, crimper, heat gun, 2 Powerpole pairs, TRIcrimp, meter, zip ties. Every cut length is in the wire table in the Reference section.

### 8a. The two buses

A WAGO's levers are on its top face, so the bottom WAGO of a pile cannot be opened once the top one is stuck on. Wire each pile from the bottom up.

1. Join the two **+** WAGOs with 80 mm of red 14 AWG. Put every other **+** wire of steps 8b and 8e into them too (fuse leads, ear reds), close the levers and tug each wire.
2. Stick the two **+** WAGOs down: the front one with VHB on the USB sockets' tops, the rear one on a strip of Kapton tape on the Witty Pi, then VHB.
3. Stick a **-** WAGO on top of each with VHB. Join the two **-** WAGOs with 80 mm of black 14 AWG.

### 8b. Fuse holders to +BUS

1. F1, F5 and F6: one lead of each into a **+** WAGO (front block, the top-wall side).
2. F2's lead is too short. Butt-splice 50 mm of red 16 AWG onto it, then into a **+** WAGO.
3. F1 and F2 each have one lead left over. Leave it about 60 mm long, pointing at where the top end of its battery will be. Strip 7 mm and wrap the bare end in tape. These are the **battery pigtails** (step 9).

### 8c. The two ears

![Powerpole pairs](reports/tedx/guide/d02_powerpole.svg)

1. Cut 14 AWG red and black: **180 mm each for the right ear, 160 mm each for the left**.
2. Crimp a Powerpole contact on one end of each with the TRIcrimp.
3. Push the contacts into housings until they click. **Red on top**, the same on both ears. Do not glue them yet.
4. Run the wires along A's top wall, down the middle and round to the rear WAGOs. Red into **+**, black into **-**.

### 8d. Starlink, through the relay

1. F5's top lead → butt splice → the relay's **COM** wire (fold the 18 AWG end double so it fills the splice).
2. Find the Starlink cable's **+** wire: meter on continuity, it is the one joined to the **centre pin** of the plug.
3. Relay's **NC** wire → butt splice → Starlink cable **+**.
4. Starlink cable **-** → a **-** WAGO.

### 8e. Pi power and the signals

![Signal wiring](reports/tedx/guide/w02_signals.png)

1. F6's bottom lead → back over the Pi to the Witty Pi's **VIN +** screw terminal. The run is about 77 mm and the lead is 90 mm, so it only just reaches: if it is tight, butt-splice 40 mm of 16 or 18 AWG red onto it. An 18 AWG end also goes into the terminal more easily.
2. Witty Pi **VIN -** → 90 mm of black → a **-** WAGO (rear block).
3. **Nothing plugs into the Pi's own USB-C power socket.**
4. Relay jumpers onto the header standing up from the Witty Pi: **5V → pin 2, GND → pin 6, relay control → pin 24**.
5. BME688: **red → pin 1, blue → pin 3, yellow → pin 5, black → pin 9**.
6. Button: its two wires are already on SWITCH and GND (step 5).
7. USB: the USB-A plug into the Pi's USB socket nearest the relay. Its USB-C female end onto the panel socket's cable.

Pin 1 is the corner pin nearest the Pi's microSD end, on the inner row. Odd numbers run along the inner row, even numbers along the outer row.

![Wiring routed in CAD, seen from the open back](reports/tedx/guide/f01_wiring_fusion.png)

8. Tidy the harness over the Pi with zip ties. Keep wires off the tops of the fuse holders: the lid sits 0.3 mm above them.

**Check**

- ☐ Every joint has been tugged.
- ☐ No fuse is fitted.
- ☐ Meter on continuity, **+** WAGO to **-** WAGO: **no beep**.
- ☐ Meter on each ear's Powerpole: red contact beeps to **+** WAGO, black to **-** WAGO.
- ☐ Nothing stands above the rim. The lid lies flat when you set it on.

**If it goes wrong:** the meter beeps between + and -. A red wire is in a - block or a bare end is touching. Take wires out one at a time until the beep stops.

## Step 9. Battery pigtails (30 minutes)

A pigtail is a short wire that waits for a battery lead. There are **six** to prepare, plus two free lever clamps. On battery day each pack lead goes into one of them.

| Where | Battery lead | Goes into |
| --- | --- | --- |
| A, right pack | red | F1's free lead (pigtail) |
| A, right pack | black | a free **-** WAGO clamp, front block |
| A, left pack | red | F2's free lead (pigtail) |
| A, left pack | black | a free **-** WAGO clamp, front block |
| Each wing | red | F3 / F4's free lead (pigtail, step 10) |
| Each wing | black | the wing Powerpole's black wire (pigtail, step 10) |

### 9a. Which splices do you have?

Look into the end of one TICONN splice.

- **A metal tube inside: crimp type.** Push the wire in to the middle stop. Crimp once on each side of the middle with the insulated-terminal crimper. Tug. Then heat with the heat gun until the sleeve shrinks and glue shows at both ends.
- **A ring of solder inside: solder-seal type.** Push both wires in so the bare ends overlap under the solder ring. Heat with the heat gun until the solder ring melts and flows, and the two coloured rings seal. No crimper.

A thin 18 AWG wire in a blue (16-14) crimp splice: fold the stripped end back on itself first.

### 9b. Practise

Make **two complete practice splices** on scrap wire, 18 AWG into one end and 16 AWG into the other. Pull each hard. If one pulls apart, make two more.

### 9c. Leave the pigtails ready

1. Check each pigtail end is stripped 7 mm and reaches where the battery's top end will be.
2. Label each with tape and marker: **F1 +**, **F2 +**.
3. Keep each bare end wrapped in tape. You use the bare ends for testing in step 13. The splices go on at the end of step 13.
4. Leave two **-** WAGO clamps in the front block empty. Mark them **PACK -**.

**Check**

- ☐ Two practice splices made and pull-tested.
- ☐ F1 + and F2 + pigtails labelled, stripped, taped.
- ☐ Two empty clamps marked PACK -.

## Step 10. The wings, without batteries (1 hour)

![Inside a wing](reports/tedx/guide/g07_wing.jpg)

**You need, per wing:** fuse holder (F3 for the right wing, F4 for the left), Powerpole pair, 14 AWG red and black (70 mm each), 1 butt splice, VHB, 3 mm EVA foam, scissors.

**Do, for each wing**

1. Crimp Powerpole contacts onto the two 70 mm wires. Housings **red on top**, matching A's ears.
2. Stick the fuse holder upright with VHB where the picture shows. Write F3 or F4 on its cap.
3. Butt-splice one of the holder's leads to the Powerpole's **red** wire.
4. The holder's other lead is the wing's **+ pigtail**. The Powerpole's **black** wire is the wing's **- pigtail**. Strip 7 mm from each, label them, wrap each bare end in tape.
5. Cut the lid gasket: four straight strips of EVA foam, 3 mm wide, to sit on the ledge round the inside of the rim. They butt at the corners.

**Do: set the Powerpoles' depth, once per side**

1. Lay A on the bench.
2. Push the wing's Powerpole and the ear's Powerpole together by hand until they click.
3. Lower the wing on and slide it up the dish until it stops, with the mated pair sitting loose in both windows.
4. Put one small drop of Loctite gel where each housing meets its window. Wait 5 minutes. Slide the wing off.

**Check**

- ☐ Each wing slides on and off A smoothly and the Powerpoles mate by themselves.
- ☐ Meter on the wing: Powerpole black beeps to the - pigtail.
- ☐ Fit the wing's 10 A fuse for a moment: Powerpole red beeps to the + pigtail. Take the fuse out again.

## Step 11. Kickstand plate (20 minutes)

![Hinge and stand](reports/tedx/guide/g08_hinge.jpg)

**You need:** kickstand plate, 4 × M4 × 8 screws, 2.5 mm hex key, 4 Bumpon feet. The hinges are already on the ears (step 3). Use the kickstand plate printed from the 18 Nov file: an older one has its insert holes in the wrong place.

**Do**

1. Lay the plate on the back of A, logo out, so each hinge block sits on top of a hinge's free leaf. The block's two brass inserts line up with the leaf's two holes.
2. Lift the plate's foot end a little so you can reach under each free leaf. Screw up through the leaf into the block: 2 × M4 × 8 each. Hand-tight.
3. Stick a Bumpon on each rail tip and two on A's bottom edge.

**Check**

- ☐ Folded, the plate lies flat on the back of A with the logo out.
- ☐ It swings open and holds any angle between 90° and about 115°. It stops against the hinge at about 119°: don't force it past that.

**If it goes wrong:** the kit sinks on the stand. One hinge is the wrong way round: turn that hinge end for end.

## Step 12. Bench lead and charger lead (20 minutes)

**You need:** 2 Powerpole pairs, 14 AWG red and black (about 300 mm each), bench supply, charger, meter.

**Do**

1. **Bench lead:** crimp a Powerpole pair onto a red and a black 14 AWG wire, red on top. The other ends go to the bench supply's + (red) and - (black).
2. **Charger lead:** cut the plug off the charger's cable. Crimp a Powerpole pair onto it, red on top.
3. Switch the charger on. Meter on its Powerpole: the **red** contact must read **+14.6 V** against black. If it reads minus, swap the two contacts between the housings.
4. Set the bench supply to 13.0 V. Meter on the bench lead's Powerpole: red must read **+13.0 V**.

**Check**

- ☐ Bench lead: red is +.
- ☐ Charger lead: red is +.

# Phase 2. Prove it works (still no batteries)

## Step 13. The full test on the bench supply (about 2 hours)

At the end of this step everything in the kit has been proven except the batteries themselves.

### 13a. Meter checks, power off

- ☐ + WAGO to - WAGO: **no beep**.
- ☐ Fit fuse F1 (10 A). The **F1 +** pigtail beeps to the + WAGO. Take F1 out.
- ☐ Fit fuse F2 (10 A). The **F2 +** pigtail beeps to the + WAGO. Take F2 out.
- ☐ Each empty **PACK -** clamp: a scrap wire pushed in beeps to the other - WAGO.

### 13b. First power

1. Bench supply: **13.0 V, current limit 5 A**. Output off.
2. Fit fuses **F5 and F6** (5 A each). F1 to F4 stay out.
3. Plug the Starlink cable into the Mini.
4. Plug the bench lead into one ear. Switch the output on.

- ☐ The Starlink starts (the relay is closed when it rests).
- ☐ Press the button: the Pi boots.
- ☐ The supply shows less than 5 A and holds 13.0 V.

**If it goes wrong:** the supply drops to 0 V at once. There is a short. Switch off and repeat 13a.

### 13c. Set up the Pi (once)

With a screen and keyboard, or over SSH. Copy the folder `pi_setup/` to the Pi and run:

        cd pi_setup
        bash setup_pi.sh
        wp5
        sudo reboot
        cd pi_setup && bash test_kit.sh

In `wp5`, under **Other Settings**, set **Power source priority: V-IN first**. Set **Default state when powered: ON** only if the button is not wired.

The two scripts have not been run on a real Pi yet, so read what they print. They do these things, which you can also do by hand:

1. `sudo raspi-config` → Interface Options → **I2C** → enable.
2. Install the Witty Pi software: `sudo apt install ./wp5_latest.deb` (the file is in the folder).
3. Add this line to the end of `/boot/firmware/config.txt`, then reboot. It keeps the Starlink on while the Pi boots:

        gpio=8=op,dl

- ☐ `i2cdetect -y 1` shows **51** (Witty Pi) and **77** (BME688).
- ☐ `pinctrl set 8 op dh` clicks the relay and the Starlink goes **off**. `pinctrl set 8 op dl` brings it back.
- ☐ With the Ethernet cable in the Mini, the Pi is online through it: `ip addr show eth0` shows an address and `ping -c 3 1.1.1.1` answers. The Pi's WiFi stays free for the camera traps' hotspot. Your own software starts.
- ☐ Press the button while the Pi runs: it shuts down cleanly and the Witty Pi's light goes out.
- ☐ Plug the AudioMoth cable into the USB-C panel socket: the Pi sees it.

**If the relay does not click:** the control jumper is on the wrong pin of the relay board. Move it to the next control pin and try again.

**Optional:** lower the supply slowly from 14 V and note where the Starlink reboots (expect about 11.5 to 12 V). In `wp5` set the low-voltage threshold a little above that.

Shut the Pi down. Switch the supply off. Unplug the bench lead.

### 13d. Prove each wing, live

This sends power the way a wing battery will: into the wing's pigtails, through its fuse and Powerpole, into A.

1. Supply output **off**. Use the bench supply's own clip leads: **+** clip onto the bare end of the wing's **+ pigtail**, **-** clip onto the wing's **- pigtail**. Wrap tape round each clip so the two cannot touch.
2. Fit the wing's 10 A fuse (F3 or F4).
3. Slide the wing onto A until it stops.
4. Switch the output on.

- ☐ Right wing: the Starlink starts and the Pi boots on the button.
- ☐ Left wing: the same.
- ☐ Wiggle the wing gently: the Starlink stays on.

Switch off. Take the wing's fuse out. Slide the wing off.

**If it goes wrong:** nothing powers up through a wing. Its Powerpole is glued too far back: free it and set the depth again (step 10).

### 13e. Mechanical checks

- ☐ **Latch:** set A on the flat recess on the back of the Mini about 25 mm short of the top. Slide it up until both latches click. Tug it down: it does not move.
- ☐ **Release:** push the release key in at A's bottom edge. A slides off.
- ☐ **Wings:** each slides on 12 mm and stops. With the wing lid on, the M3 × 10 lock screw reaches the insert in A's finger and tightens.
- ☐ **Stand:** with A and both wings on the dish, the kit stands with the plate opened to about 105° without sinking.
- ☐ **Lids:** the A lid and both wing lids sit flat with their screws in.

### 13f. Get ready for the batteries

1. Take **all fuses out**. Put F1 to F4 (10 A) in a cup beside the kit. F5 and F6 can go back in.
2. **Crimp-type splices:** crimp one end of a splice onto each of the six pigtails (F1 +, F2 +, and + and - in each wing). Do **not** shrink them yet. The open end waits for the battery lead.
3. **Solder-seal splices:** leave the pigtails bare and taped. Lay one splice beside each.
4. Take the wing lids and A's lid off and keep their screws in a cup.
5. Lay out: meter, calipers, crimper, heat gun, wire stripper, VHB tape, masking tape, marker, the cord and the gaskets.

- ☐ Fuses F1 to F4 out.
- ☐ Six pigtails ready, labelled. Two PACK - clamps empty.
- ☐ Tools laid out.

**The kit is now ready. Everything after this needs the batteries.**

# Phase 3. Battery day

## Step 14. Check, fit and switch on (about 45 minutes)

Work on a clear table. **Never let a pack's two bare lead ends touch each other.** Keep a piece of tape on each until the moment you join it.

### 14a. Health check: each pack, before it touches the kit

Put a strip of masking tape on each pack and write on it as you go.

| # | Check | Good | Stop |
| --- | --- | --- | --- |
| 1 | Look at it | Wrap whole, no dents, no stains, no smell | Any dent, split wrap, wet patch or sweet smell: do not use it |
| 2 | Leads | Insulation whole. Red and black. Bare ends not touching | Bare wire showing along a lead: tape it, tell Claude |
| 3 | Meter on DC volts, red probe on red lead | **+12.8 to +13.6 V**. Write it on the tape | A minus sign: the colours are swapped. Do not fit it. Tell Claude |
| 4 | Low reading | 12.0 to 12.8 V: usable, but charge it alone first (14b) | Under 10 V or 0 V: do not fit it. Tell Claude |
| 5 | Calipers at the fattest point | About 110 × 39 × 71. No side over **111.6 × 39.6 × 72.5** | A side over that: see 14h |
| 6 | Hold it for a minute | Stays at room temperature | Getting warm by itself: put it outside on a hard surface, do not use it |

Put the two **thinnest** packs (the 39 side) in A, where the room is tightest. Write A-R, A-L, W-R, W-L on the tapes.

### 14b. Match the voltages

- ☐ All four packs are within **0.2 V** of each other.

If one is lower: bench supply at **14.4 V, current limit 2 A**, + to its red lead and - to its black lead, until it matches the others. Never leave it charging unattended. Packs at different voltages push a large current into each other the moment they connect.

### 14c. A's two packs

![The two packs in A](reports/tedx/guide/g06_batteries_A.jpg)

Both go the same way round: standing on edge, **board side up** (toward the lid), **leads at the top end** (up the dish).

For each pack, right then left:

1. Stick one strip of VHB on the big face that will touch the **outer wall**. Leave its liner on for now.
2. Hold the pack just above its pocket. Untape its **red** lead. Push it into the waiting splice on **F1 +** (right) or **F2 +** (left). Crimp, tug.
3. Shrink that splice with the heat gun **now, while the pack is still outside the box**. Point the heat away from the pack.
4. Untape its **black** lead. Push it into an empty **PACK -** lever clamp. Close the lever. Tug.
5. Peel the VHB liner. Lower the pack in so its bottom end sits about 1 mm off the bottom wall. Press it against the outer wall.

- ☐ Both packs sit on the floor and below the rim.

### 14d. The wing packs

Each lies flat, **board side toward A**, leads at the top end. The left wing's pack is the right one turned over.

For each wing:

1. VHB on the long narrow side that will touch the outer wall. Liner on.
2. Red lead into the splice on the wing's **+ pigtail**. Crimp, tug, shrink.
3. Black lead into the splice on the wing's **- pigtail**. Crimp, tug, shrink.
4. Peel the liner. Lay the pack in and press it against the outer wall.

- ☐ Each pack lies flat and below the ledge.

### 14e. Switch on, one pack at a time

This proves each pack and its wiring by itself. Fuse F6 in, **F5 out** (no Starlink yet). Wings off.

| # | Do | Good |
| --- | --- | --- |
| 1 | Fit **F1** only. Meter + WAGO to - WAGO | Reads pack A-R's voltage from its tape |
| 2 | Press the button. Let the Pi boot. Watch the meter for 1 minute | Drops no more than 0.3 V below the tape's number. Shut the Pi down with the button |
| 3 | Take F1 out. Fit **F2** only. Repeat 1 and 2 | Reads pack A-L's voltage, drops no more than 0.3 V |
| 4 | Take F2 out. Fit F3 in the right wing and slide it on. Repeat 1 and 2 | Reads W-R's voltage, drops no more than 0.3 V |
| 5 | Slide the right wing off. Fit F4 in the left wing and slide it on. Repeat 1 and 2 | Reads W-L's voltage, drops no more than 0.3 V |

**If it goes wrong:** the meter reads 0 with a fuse in. That pack's splice or its fuse is not making contact: tug the joints, look at the fuse.

### 14f. Everything together

1. Pi shut down. Fit **F1 and F2**. Slide on both wings (F3 and F4 in). Meter the + and - WAGOs and note the number. Fit **F5**.
2. The Starlink starts. Press the button: the Pi boots.
3. Let it run for **15 minutes** with the lids off.

- ☐ The meter stays within **0.5 V** of the number you noted for the 15 minutes.
- ☐ Touch each pack: none is warmer than the others.
- ☐ No splice or fuse holder is warm.

### 14g. Close up and charge

![Lid seal](reports/tedx/guide/d03_seal.svg)

1. **A:** lay the 1.5 mm cord dry in the groove round the rim, cut so its ends butt at the top wall. Two silica gel packets in. Lid on. 4 × M3 × 16 (2 mm hex key), tightened gently in a cross. Stop when a screw goes firm.
2. **Each wing:** EVA gasket on the ledge, a silica gel packet in, lid on, 2 × M3 × 10 countersunk.
3. **Charge:** take one wing off. Plug the charger into that ear. It charges A's two packs and the other wing together. When its light goes green, put that wing back, take the other one off, and charge again through the other ear.
4. **Never charge one pack alone with the charger.** One pack must not see more than 3.45 A, and the charger gives 5 A.
5. Do not charge with the Starlink running in a closed box: it gets warm.

- ☐ Charger light green on both wing swaps.

### 14h. If a pack is snug

Do not force it and do not reprint.

| Where | Fix |
| --- | --- |
| A, across | File the two corner facets of the top band beside that pocket (gains 0.5 mm). Leave the VHB off if it still rubs |
| Wing, across | Leave the VHB off (gains 0.8 mm). The foam gasket and the lid hold the pack |
| Wing, along | Peel the fuse holder and stick it 1 to 2 mm further up |
| Any pocket, too tall | Close the lid on its gasket with the screws just snug for the day |

The most each pocket takes: **A 114 × 40.3 × 73.2**. **Wing 112.2 × 73.4 × 40.5** (72.6 across with the VHB on).

# Using the kit

## Step 15. Put it on the dish

![Wings slide on](reports/tedx/guide/g09_wing_on.jpg)

1. **A:** plug the Starlink DC cable into the **round** port on the Mini and the Ethernet cable into the **rectangular** one. Set A on the flat recess about 25 mm short of the top. Slide it up until **both latches click**. Tug it down: it must not move.
2. The first time only: now pack butyl tape round the two cables in the well cap's slot.
3. **Each wing:** lower it on beside A, 12 mm lower than its final place. Slide it up the dish until it stops. The Powerpole mates as it goes.
4. Fit the **M3 × 10 lock screw** through each wing lid into A's finger. **A wing without its lid and lock screw slides off when the kit is upright.**
5. Fold the stand down over the screws.
6. **To take A off:** remove the wings, push the release key in at A's bottom edge, slide A down.

![Standing on its kickstand](reports/tedx/img/tedx_r5_stand.jpg)

## Step 16. Day-to-day

| You want | Do this |
| --- | --- |
| Start the Pi | Press the button |
| Shut the Pi down cleanly | Press the button again and wait for the Witty Pi's light to go out |
| Starlink off while the Pi runs | The Pi sets GPIO 8 high |
| **Everything off** (travel, storage, overnight) | A's lid off, pull F1 and F2, unplug both wings. With only the Pi shut down, **the Starlink stays on and empties the batteries in about 6 hours** |

- **Stand:** swing the plate out to about 105° for the stage (the dish then leans about 34° from the floor). It can go to about 115°; it stops against the hinge at about 119°, so don't force it past that. Don't lean on the dish.
- **Run time:** about 5 to 6 hours with the Starlink on all the time. Estimate, not measured.
- **Heat:** PETG softens near 70 °C. Keep the kit out of hot cars and direct sun.

## Step 17. TEDx day checklist

- ☐ All four packs charged the night before (charger light green on both wing swaps).
- ☐ Fuses in: F1 to F4 10 A, F5 and F6 5 A. Spare fuses in your bag.
- ☐ Lid screws and wing lock screws snug. The stand folds flat and holds its angle.
- ☐ Bring: charger, release key, 2 mm and 2.5 mm hex keys, multimeter, spare fuses, the AudioMoth cable, VHB, zip ties, the Mini's own power supply as a backup.
- ☐ On stage: stand open. Press the button about 2 minutes before you need the Pi.
- ☐ Afterwards: shut down with the button, then pull F1 and F2 and unplug the wings.

## If something doesn't work

| Symptom | Check |
| --- | --- |
| Nothing powers up | Fuses F1 to F4. Wing Powerpoles fully home. Meter the + and - WAGOs |
| Pi doesn't boot, Starlink does | F6. The Witty Pi's VIN screws. The button's wires on SWITCH and GND. Try the small button on the Witty Pi itself |
| Starlink doesn't start | F5. DC plug seated in the Mini. Relay wires on COM and NC (not NO). Bus above 12 V |
| Starlink goes off when the Pi boots | The `gpio=8=op,dl` line is missing from config.txt (step 13c) |
| A wing gives no power | Its fuse (F3 / F4). Powerpole glued too far back: set its depth again (step 10) |
| A wing slides off | Its lid and lock screw are not fitted (step 15) |
| Can't reach A's lid screws or a wing's lock screw | Swing the stand open: the plate covers them when folded |
| Lid won't close | A wire over a fuse holder, or a pack sitting high |
| Kit sinks on the stand | A hinge is the wrong way round (step 11) |

## What has and hasn't been proven

**Checked in CAD, slicer and FEA:** every part is one valid solid and fits the P1P. Nothing collides. 93 build checks pass. The battery pockets were re-checked on 16 Nov in the CAD and in the sliced g-code against the vendor's size for the LF-H1P6S4R2WRH-V1.

**Not proven until you do it:** this guide's steps have not been carried out by anyone. No printed part has been measured. The battery size is the vendor's figure plus a calculated worst case. The two Pi scripts have not been run on a Pi. The relay's control pin and the config.txt line come from the vendors' documents and are confirmed by your test in step 13c. Heat and run time are estimates. The latch has only been checked against Starlink's CAD model: step 13e is the real test. The wing bases, the adapter and the kickstand plate changed on 15 and 16 Nov and those versions have not been printed.

# Reference

Everything below is for looking things up. You do not need to read it to build the kit.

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


## Printing on the Bambu Lab P1P

## R3. The files: quality where it shows, standard where it doesn't

Every file is already sliced for the P1P with a 0.4 mm nozzle, **generic PETG** (the slicer's Generic PETG profile for the P1P) and the textured PEI plate. You don't change any setting: open the file and print it. **Print from `print_tedx_P1P/`.**

**14 Nov: every part is now on the Standard settings (0.20 mm layers), about 35 h and 940 g for the whole set.** Adi chose speed after a 27 h Quality print was lost to a tangled spool. The 0.10 mm Quality files described below are kept in `print_tedx_P1P_quality_0.10/`; the table and the Quality column in R4 describe those files, not the ones in `print_tedx_P1P/`. Strength is unchanged: both sets have 4 walls (1.7 mm) and 1.0 mm top and bottom skins. Looks: the lids and the stand print with their outside face on the textured plate, so that face is identical; the wing and A base side walls show 0.20 mm layer lines, most on the angled facets.

| What | Parts | Settings | Why |
| --- | --- | --- | --- |
| **Seen from outside** | both wing bases, both wing lids, the A lid, the kickstand plate | **Quality: 0.10 mm layers**, slow outer walls | These are the faces, facets and chamfers people look at. Thin layers remove the stepping on angled faces |
| **Hidden** | the adapter, the well cover, the release key, the battery gauge | **Standard: 0.20 mm layers** | Nobody sees them. (The A base moved to Quality on 16 Nov: its port wall and the top 15 mm of its side walls are in view. The 0.20 mm, 11 h version is still in `print_tedx_P1P_fast_0.20/` if time runs out) |
| **Test coupons** | each coupon uses the settings of the part it is cut from | wing and lid coupons at Quality; A-base coupons at Standard | So each coupon tests the fit **and** the settings of its real part |

**Total: about 63 hours of printing and 980 g of PETG.**

The A base shows too: its bottom face with the ports, its top edge, and the top 15 mm of its side walls above the wings. It sits right beside the 0.10 mm wings, where a 0.20 mm wall has a visibly different sheen, so since 16 Nov it is on the Quality settings as well (27 h instead of 11 h). If the schedule gets tight, print the 0.20 mm base from `print_tedx_P1P_fast_0.20/`: it fits and works identically.

If you run out of time, `print_tedx_P1P_fast_0.20/` has every part at Standard (about 35 hours). The two folders hold the same models in the same orientation with the same supports, so you can take any part from either.

Why 0.10 mm and not something in between: the design's small heights (0.6 mm seal tongue, 0.4 mm logo, 1.8 mm groove) all sit on a 0.2 mm grid. 0.10 and 0.20 both land on it exactly; 0.12 or 0.16 would round those features.

## R4. The settings, in full

You don't need to enter these; they are baked into the files. They are here so you can check a file in the slicer preview and so nobody "improves" one by accident.

| Setting | Quality (parts you see) | Standard (hidden parts) |
| --- | --- | --- |
| Layer height | **0.10 mm** (first layer 0.20) | 0.20 mm |
| Walls | 4 loops (1.7 mm), classic wall generator | 4 loops |
| Top / bottom | 1.0 mm each (7 or more layers), monotonic lines | 5 layers each (1.0 mm) |
| Infill | **25 % gyroid** | 20 % crosshatch |
| Outer wall speed | **45 mm/s** | 60 mm/s |
| Inner wall speed | 120 mm/s | flow-limited (about 170 mm/s) |
| Infill / solid infill speed | 150 mm/s | flow-limited |
| Top surface speed | 80 mm/s | 200 mm/s |
| First layer speed | 35 mm/s | 50 mm/s |
| Acceleration | 6000 mm/s², outer wall 3000 | 10000, outer wall 5000 |
| Avoid crossing walls | on (fewer string marks on the walls) | off |
| Seam | aligned (it hides on the parts' corners) | aligned |
| Nozzle | 255 °C, all layers | same |
| Bed | 80 °C, **textured PEI** | same |
| Part cooling fan | 40 % on normal layers, rising toward 90 % only on small, fast layers and overhangs; off for the first 3 layers | same |
| Flow ratio / max flow | 0.95 / 12 mm³/s (Generic PETG profile; the Quality parts stay under 6) | same; the fast inner walls run at this limit |
| Elephant-foot compensation | 0.15 mm | same |
| Supports | tree, automatic, 40° threshold, on the wing bases. Gap to the part 0.2 mm, 2 interface layers | same on the A base, gap 0.25 mm |
| Brim | 3 mm outer brim on the wing bases and their coupon; none on the lids or the stand | 3 mm on the A base and its ear coupon; none on anything else |

Why these give quality **and** strength in PETG:

- **Thin layers** press each new line harder into the one below, so the layers bond better and the 45° chamfers print as a smooth slope.
- **Slow outer walls with low acceleration** remove ringing next to corners and keep the gloss even. Fast-then-slow PETG shows up as shiny and dull bands.
- **255 °C with the fan at 40 %** on these large parts is the strong end of PETG's range. More fan looks slightly crisper but weakens the bond between layers.

**Your spool is generic grey PETG, so check its label.** If the printed nozzle range does not include 255 °C (some brands say 220 to 250), tell Claude the range before printing: the temperature is baked into each file. Grey shows layer lines, seams and blobs more than black does, which is why the outside parts are at 0.10 mm; it also shows the logo better.
- **Four walls** make every wall in this design solid plastic; infill only fills the thick bosses and the ears.
- **Gyroid** infill is equally strong in every direction and never crosses itself, so the nozzle doesn't knock the part.

**Checked against what other people report (12 Nov).** I looked for PETG advice specific to Bambu printers. The guides and forum threads agree on the points these files already follow: 70 to 80 °C on textured PEI with no glue; a hot nozzle with the fan held to roughly 30 to 50 % and never at full, because full cooling breaks layer bonding; slow outer walls (the best-looking results reported are around 40 to 60 mm/s); and dry filament above everything else. Nothing I found argued for a change to these files. Bambu's own filament pages block automated reading, so the temperatures here are from the slicer's Generic PETG profile for the P1P, not from that page. Sources: [petgusa.com](https://petgusa.com/pages/best-petg-settings-bambu), [adpindustries.com](https://adpindustries.com/blog/how-to-print-petg-bambu-lab/), [Bambu forum, PETG on a P1S](https://forum.bambulab.com/t/bambu-p1s-print-issues-with-petg/68930), [OrcaSlicer seam settings](https://www.orcaslicer.com/wiki/print_settings/quality/quality_settings_seam).

I left two popular tweaks out on purpose. Scarf seams can hide the seam further, but they need tuning per filament and these parts have corners for the seam to hide on. Ironing would only affect surfaces that face inside the box.

## R5. Prepare the printer (30 minutes, once)

1. **Dry the filament.** This matters more than any slicer setting. Wet PETG strings, pops and prints with a rough, dull skin.
   - In a dryer: 65 °C for 6 to 8 hours.
   - No dryer: put the spool flat on the P1P's bed, cover it with its own cardboard box, set the bed to 80 °C for 8 to 12 hours, and turn the spool over halfway.
   - Print straight from the dryer or a sealed box with silica gel if you can. A long print in humid air picks the water back up.
2. **Wash the textured PEI plate** with dish soap and hot water, dry it with a clean towel, and don't touch the surface afterwards. No glue stick: PETG grips textured PEI well on its own. The backs of the lids and the stand print face down on this plate, so its texture is the finish people see.
3. **Check the nozzle.** Look for old plastic stuck to its outside and wipe it off hot with a dry cloth. If the last filament was a different colour, push 100 mm of PETG through first.
4. **Calibrate for this spool.** The P1P has no automatic flow sensor. In Bambu Studio open the **Calibration** tab and run **Flow Dynamics** (manual line method) and **Flow Rate** with the filament set to Generic PETG, then save the result to the spool. It takes about 20 minutes and removes bulging corners and rough top surfaces.
5. **Keep draughts away.** The P1P is open: no fan, open window or air-conditioning vent blowing across it. A room at 20 to 28 °C is ideal. A big cardboard box over the printer (not touching the moving parts) is a cheap way to keep the long base prints from warping; leave the front open a little.
6. **Leave bed levelling on** when you send each print. Leave timelapse off: it parks the nozzle and leaves marks.

## R6. Sending a file

1. Open the `.gcode.3mf` file in **Bambu Studio** (installed on this Mac on 12 Nov, version 2.9.1; sign in and add your P1P the first time) or OrcaSlicer. It opens straight into the sliced preview.
2. Scrub the preview's layer slider once. You should see the part in the orientation the table below says, with green tree supports only on the three bases and on coupons `00d` and `00e`.
3. Click **Print plate**. In the dialog choose **Textured PEI Plate**, tick bed levelling, and send.
   - Or copy the file to the printer's microSD card and start it from the P1P's screen.
4. **Do not** re-orient, scale, or re-slice. If Bambu Studio offers to "repair" or "auto-orient", say no.

## R7. The plates

Everything in `print_tedx_P1P/`. **Bold = Quality settings.**

| File | Part | Lies on the bed | Layers | Time | PETG |
| --- | --- | --- | --- | --- | --- |
| `00a_coupon_ports` | test piece from the A base: port holes | as the A base | 0.20 | 56 min | 8 g |
| `00b_coupon_seal_base` | test piece from the A base: lid seal groove | rim up | 0.20 | 22 min | 2 g |
| `00c_coupon_seal_lid` | test piece from the A lid: lid seal tongue | back face down | 0.20 | 16 min | 2 g |
| `00d_coupon_ear` | test piece from the A base: ear, Powerpole window, hinge pad | as the A base, tree supports | 0.20 | 2 h 0 min | 38 g |
| `00e_coupon_wing_notch` | test piece from the wing base: wing slide | as the wing base, tree supports | 0.20 | 1 h 30 min | 21 g |
| `00f_coupon_wing_lid` | test piece from the wing lid: lock screw | back face down | 0.20 | 16 min | 4 g |
| `00g_pack_gauge` | battery gauge | on its 111.6 × 72.5 face | 0.20 | 1 h 29 min | 36 g |
| `00h_coupon_stand_hinge` | **out of date, don't print:** it has the old, wrong hinge holes | as the stand, no supports | 0.20 | 37 min | 15 g |
| `00i_coupon_wing_hollow` | test piece from a wing base: the underside flat and the hollow over the dish (added 16 Nov, optional) | as the wing base | 0.20 | 34 min | 10 g |
| `01_A_base` | A base (its port wall and upper side walls show) | dish side down, tree supports | 0.20 | 10 h 54 min | 288 g |
| `02_wing_R_base` | right wing base | dish side down, supports under the hollow (dense interface), no brim, first layer 50 mm/s | 0.20 | 5 h 7 min | 120 g |
| `03_wing_L_base` | left wing base (own file: its logo is not mirrored) | as the right wing base | 0.20 | 5 h 5 min | 121 g |
| `04_A_lid` | A lid | back face (logo) down | 0.20 | 2 h 10 min | 80 g |
| `05_wing_R_lid` | right wing lid | back face down | 0.20 | 51 min | 25 g |
| `06_wing_L_lid` | left wing lid | back face down | 0.20 | 52 min | 25 g |
| `07_adapter` | adapter plate with the two latch arms; its top face shows below the dish's bottom edge | flat face down, latch teeth up, top face ironed | 0.20 | 3 h 24 min | 67 g |
| `08_well_cover` | well cap (hidden). **Re-made 19 Nov** with a wide slot for the power cable and an Ethernet cable: reprint it if yours has the narrow slot | roof down, open side up | 0.20 | 25 min | 7 g |
| `09_stand` | kickstand plate (**re-made 18 Nov** with the hinge holes in the right place and the logo 160 mm wide: reprint it if yours is older) | back face (logo) down, rails up, no supports (rail ends and hinge heads lie on the bed) | 0.20 | 3 h 0 min | 106 g |
| `10_release_key` | release key | flat face down, so both tines lie on the bed | 0.20 | 24 min | 9 g |

**Total: about 40 h and 985 g.** 16 Nov: the wing bases had part of their underside 0.1 mm above the bed, so it printed as a bridge in the air; it now lies on the bed, and the hollow over the dish has a denser support interface (better, not bed-smooth). The adapter's top face is ironed. 15 Nov: the first `09_stand` had its rail ends and hinge heads in the air: they printed as string with no supports, and rough on supports. The stand was changed so those faces reach the plate's outer face and lie on the bed (a 45 degree ramp runs down to each hinge); it prints with no supports. Have at least 1.5 kg of the grey so one part can be reprinted.

**Spool planning.** A 1 kg spool does not cover everything. Before each long print, weigh the spool: it needs the part's weight plus 50 g, plus about 250 g for the empty Bambu spool itself. The P1P pauses when the filament runs out and lets you load the second spool, but a spool change in a visible wall can leave a faint line, so start each wing base on a spool that can finish it.

## R8. Print order

| Order | Print | Why |
| --- | --- | --- |
| 1 | `07_adapter`, `08_well_cover`, `10_release_key` (2 h) | Test the latch on the real Mini first (below). If the latch doesn't work, nothing else should be printed |
| 2 | The six coupons `00a` to `00f` (8 h) and the gauge `00g` (1.5 h) | Try every fit on small pieces before the long prints (coupon table below). **Each coupon uses the settings of its real part, so the wing coupon also tests its part's settings** |
| 3 | `01_A_base` (11 h) | Start it when you can be near the printer for the first 30 minutes |
| 4 | `04_A_lid`, then try the gauge in A (step 1) | |
| 5 | `02` and `03` wing bases (4.5 h each), `05` and `06` wing lids, gauge again | Only after the wing coupon passes the check below |
| 6 | `09_stand` | |

**Latch test (after order 1):** hold the adapter against the back of the Mini, latch teeth toward the dish, about 25 mm below its final place, and slide it up the dish until both teeth click. Push the release key in from the bottom edge: it must let go. If it doesn't click, or doesn't release, stop and tell Claude.

**Settings go / no-go (after order 2).** The Quality settings have been sliced, not printed. `00e_coupon_wing_notch` is the proof: it is a slice of the real wing base, with tree supports, a chamfer, thin walls and a 3-hour run. Look at it under a bright light:

| Look for | Good | If not |
| --- | --- | --- |
| Outer walls | even sheen, no blobs or pimples, seam a thin line on a corner | Blobs or strings all over: the spool is wet. Dry it again and reprint the coupon before blaming the settings |
| Chamfered faces | smooth slope, no gaps between layers | Gaps or curling edges: tell Claude |
| Supported faces (underside, the slot) | supports snap off; the face under them is rough but whole | Supports welded on, or the face torn: tell Claude (the support gap can be opened without touching anything else) |
| Size | it slides onto the ear coupon and the lid coupon's screw reaches, as in the coupon table | More than 0.3 mm tight: tell Claude |

If the coupon is clean, print the rest. If it isn't and there's no time to sort it out, the all-Standard set in `print_tedx_P1P_fast_0.20/` is the fallback (Bambu's stock 0.20 mm Strength settings with small changes).

## R9. While it prints

- **Watch the first layer** of every plate. It should be a closed, slightly squashed sheet with no gaps between lines and no ridges. If lines are round and separate, or the nozzle ploughs, stop, wash the plate again and restart.
- **Look in at 15 minutes, then every few hours.** The P1P has no failure detection. A corner lifting off the bed in the first hour will not fix itself: stop and restart with the plate re-washed and the draught shield on.
- **Don't open a window or move the printer** during the base prints.

## R10. After each print: finishing for a clean look

1. **Let the bed cool below 35 °C before touching the part.** Hot PETG bonds hard to PEI and a part pulled early can warp or take the plate's coating with it. Then flex the plate; the part pops off.
2. **Supports** (bases only): grip each tree trunk with needle-nose pliers and rock it off. Pick the last bits out of the Powerpole windows, the port holes and the wing's slot with the pliers' tips.
3. **Brim** (bases only): run the craft knife flat along the bottom edge, then scrape the edge once with the back of the blade to break the burr.
4. **Strings and wisps:** pass the heat gun over the part from 15 cm away for 2 seconds. They shrink away. Don't linger: PETG softens at 70 °C.
5. **Don't sand a visible face.** Sanding leaves a dull, paler patch that never matches the printed sheen. Scrape an edge with a blade instead.
6. **Wipe with isopropyl alcohol** to take fingerprints off the textured faces.
7. **Check each part:**
   - it sits flat on a table without rocking (a base that rocks has warped: tell Claude before going on);
   - the latch arms on the adapter flex and spring back; the key's two tines slide in the adapter's channels;
   - the lids' logo is crisp. If the logo is filled in, the bed was dirty or the nozzle too low: reprint that lid (it is one of the short prints).

---

### Coupon checks (only if you printed the coupons)

| Coupon | Try this | It should |
| --- | --- | --- |
| `00a_coupon_ports` | Push both vents, the button, the USB-C socket and the M12 plug through their holes and fit their nuts | Go through without force; nuts tighten against the pad inside; caps don't touch each other |
| `00b` + `00c` seal | Press an M3 insert into the base piece. Lay a bit of cord in the groove. Screw the lid piece on with an M3 × 16 | Close flat with the cord just squeezed; screw head sits in its pocket |
| `00d_coupon_ear` | Push a Powerpole pair into the window. Drop 2 M4 nuts into the hex pockets from underneath. Screw a hinge leaf on with 2 × M4 × 8. Press an M3 insert into the finger | Powerpole slides in snugly; screws bite the nuts; leaf sits flat |
| `00e` + `00f` wing | Slide the wing piece 12 mm onto the ear piece. Fit the M3 × 10 lock screw through the lid piece | Slide smoothly and stop; the screw reaches the finger's insert |

If a hole is tight, open it gently with a drill bit turned by hand. If something is more than about 0.5 mm off, tell Claude before printing the big parts.

If a hole is tight, open it gently with a drill bit turned by hand.

## R11. Wire lengths

Each wire was routed through the free space in the CAD and checked against every wall and part. Cut lengths include the stripped ends and a little slack. The full list is in `reports/tedx/WIRING.md`.

| Wire | From → to | Wire to use | Cut |
| --- | --- | --- | --- |
| +BUS link, -BUS link | front WAGO → rear WAGO, over the top | 14 AWG red, black | 80 mm each |
| F1, F5, F6 to +BUS | holder lead → front + WAGO | holder's own lead | as supplied (90 mm) |
| F2 to +BUS | holder lead → front + WAGO | holder's lead + 16 AWG red | add 50 mm |
| Pack R and L, + | pack's red lead → F1 / F2 bottom lead | pack's own lead | trim to fit (16 mm run) |
| Pack R and L, - | pack's black lead → front - WAGO | pack's own lead | trim to fit (33 / 67 mm run) |
| F5 to relay COM | F5 top lead → relay 1 COM | 18 AWG red pigtail | 150 mm |
| Relay NC to Starlink + | relay 1 NC → Starlink cable + | 18 AWG red | 130 mm |
| Starlink - | Starlink cable - → front - WAGO | the cable's own wire | 41 mm run |
| F6 to Witty Pi VIN + | holder bottom lead → VIN + | holder's own lead, extended 40 mm if tight | 77 mm run |
| Witty Pi VIN - | VIN - → rear - WAGO | 16 or 18 AWG black | 90 mm |
| Right ear + and - | Powerpole → rear WAGOs | 14 AWG red, black | 180 mm each |
| Left ear + and - | Powerpole → rear WAGOs | 14 AWG red, black | 160 mm each |
| Relay jumpers (3) | relay pins → Witty Pi header | Dupont jumpers | 100 mm or longer |
| BME688 | sensor → Witty Pi header | STEMMA QT cable | 150 mm as supplied (69 mm run) |
| Button pair | button lugs → SWITCH and GND | thin hook-up wire | 70 mm each |
| USB | panel socket → Pi | its own 0.3 m cable | coil the spare in the bottom strip |
| Wing: Powerpole + | Powerpole → F3 / F4 lead | 14 AWG red | 70 mm |
| Wing: Powerpole - | Powerpole → pack's black lead | 14 AWG black | 70 mm |
| Wing: F3 / F4 to pack + | holder lead → pack's red lead | their own leads | 81 mm run |

**WAGO positions:** the lower block of each pair is +BUS, the upper is -BUS (19 Nov: swapped, so the packs' black leads can go into the upper one on battery day; the routed lengths in `WIRING.md` were worked out the other way up and differ by about 8 mm). Front blocks take wires from the top-wall side (F1, F2, F5, F6, both pack blacks, Starlink -). Rear blocks take wires from the Pi side (both ears, Witty Pi -). The full list with routed lengths is in `reports/tedx/WIRING.md`.
