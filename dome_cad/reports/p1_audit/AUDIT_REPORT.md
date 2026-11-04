# Dome P1 pre-handoff audit (TEDxBoston)

Audit date: 3 Nov 2026. Design audited: Dome P1 rev 4 as found; rev 5 to 8 after the fixes and changes below (rev 6: screwed pack lids; rev 7 to 8: the kickstand, at Adi's request, is now a Switch 2-style back panel on two friction hinges). Source of truth: `scripts/layout_p1.py`.

## Verdict: GO WITH FIXES

The CAD can be printed and assembled after one small fix, which is done (rev 5). What can still stop a working demo on stage is not the CAD:

1. **The batteries must be ordered now.** Lead time is 5 to 10 business days.
2. **The custom PCB must be ordered by about 6 Nov**, or a backup power path built from bought modules is needed.
3. **A's battery needs a thermistor (NTC) fitted.** Without one, the PCB's charger refuses to charge, so the "it charges" part of the demo fails.

Everything else is MAJOR or MINOR: it works for a 1 to 2 hour demo, with handling rules, and should be fixed for the Congo version.

What the evidence covers:
- **Checked:** the CAD (`reports/audit_p1.md`: 180 checks passed on rev 4 as found, 184 on rev 5 with the new harness zones, all pass; plus the new checks in `validity_interference.md`), hand calculations, vendor pages and the PCB project's files.
- **Not done:** nothing has been printed, weighed, wired or tested. Every mass except the bricks and the dish is an estimate.

### The decisions behind the audit (Adi, 3 Nov)

- The A-to-pack link is audited as built: Anderson Powerpole, not the brief's IP67 magnetic pogo connector. The pogo connector stays in the field design (v53). This is logged as a deliberate P1 change, not a failure.
- The batteries are 84 Wh (prototype, BatterySpace 266) and 97 Wh (field, custom), not 99 Wh. Both are under the 100 Wh airline limit. Accepted.
- The two side packs are mirror images (L and R), not one shared part. Accepted, with the reason given below.
- TEDx uses 3 bricks: A + 2 side packs.

---

## 1. Requirements trace

| # | Requirement (brief) | Where it is met | Evidence | Status |
|---|---|---|---|---|
| R1 | A holds a Raspberry Pi 5 | `PI` zone 90 x 62 x 40, hung from the top floor over the tail; posts at `PI_HOLES` | audit_p1 "zone clear", "drops in"; extra §3: posts on the 58 x 49 pattern (**was 81 x 55 in rev 4, fixed**) | PASS (rev 5) |
| R2 | Witty Pi 5 HAT+ | in the same stack envelope | UUGear: 65 x 56 x 19 mm, the HAT+ footprint. Stack height 31 to 33 mm (estimate) inside a 40 mm zone | PASS (real stack height UNVERIFIED) |
| R3 | NVMe Base + SSD | in the same stack | Pimoroni: 7 mm M2.5 standoffs, HAT footprint holes. Overall height not published | UNVERIFIED (measure the stack) |
| R4 | One 99 Wh LiFePO4 pack in A | `A_BRICK`: BatterySpace product 266, 84 Wh, 140 x 56 x 65, 816 g, UN38.3 passed | vendor page (fetched 3 Nov); audit_p1 brick fit and drop-in checks | PASS (84 Wh by decision) |
| R5 | Custom PCB (MPPT, distribution, Starlink power, sensor) | 94 x 66 + tab on a 3 mm aluminium plate in the cover | the PCB's populated envelope at 9b9f5d8 placed rigidly: 0 mm3 against everything | PASS (CAD fit). The board itself does not exist yet |
| R6 | USB port for an external AudioMoth | 12 mm USB-C bulkhead on the rear face, x 31 | audit_p1 port body + nut clear | PASS (bulkhead part number not chosen) |
| R7 | Physical power button | 12 mm IP67 LED switch, rear face, x 14 | audit_p1 port check | PASS (part number not chosen) |
| R8 | Starlink adapter is its own replaceable part | `step/dome_p1_adapter.step`: separate part, 4 x M3 countersunk | extra §1: one valid solid | PASS |
| R9 | A mounts through the adapter (trapezoid plate + kickstand-slot key) | v41 interface grafted into A's tip: rails, nose blocks, divot latch, release key | audit_p1: 0 mm3 against the Starlink STEP, slide-in sweep clear; v41 audit (latch, key, rails) | PASS in CAD. UNVERIFIED on a real dish |
| R10 | Two B packs slide onto the sides | 45° dovetail along +y, 0.4 mm clearance | audit_p1: slide path clear over 168 mm, held in every direction except back along the slide | PASS |
| R11 | B = bought pack + printed case + connector + inline fuse, no electronics | `PACK_BRICK`, `PACK_FUSE`, Powerpole block | audit_p1 pack checks | PASS, with the connector changed by decision (Powerpole, not IP67 pogo) |
| R12 | B cannot fall off | block bottoms on the pocket end face; one flush M4 x 30 screw into an insert | audit_p1 "held by A", "pack screw" | PASS |
| R13 | Both B packs identical and swappable | L and R are mirror prints | see §4. One shared part would need a rail and a block on both sides | FAIL by design (accepted) |
| R14 | Three batteries in parallel, charged from solar through the MPPT | J101 A+ and B-bus inputs; 2 x 10 A blade block; PV into J301 | PCB connector table; CAD plug rooms | PASS (CAD). Charging needs the NTC (**BLOCKER B2**) |
| R15 | Kickstand holds dish + A + 2 packs at the operating angle without tipping | rev 8: back panel on two Southco E6-10-220-50 friction hinges on a hinge bar; any angle 20 to 40° | audit_p1: panel clear at 20/35/50° and folded, rests on the tail edge + panel edge, stable (margins 37 to 109 mm); hinges hold with SF 2.2 (20°), 3.1 (35°), 3.6 (40°) | PASS in CAD (hinge torque from the catalogue: UNVERIFIED until the parts arrive) |
| R16 | Kickstand does not flex | 6 mm panel, 149 x 126 mm | extra §7: panel bending 1.8 MPa at 35° (SF 16); worst case before the hinges slip SF 5 | PASS |
| R17 | Real B-rep CAD, STEP; STL only as export | CadQuery, every part STEP, STL from `export_print_set.py` | pipeline | PASS |
| R18 | One valid solid per printed part | 14 parts | audit_p1 §1, extra §1 | PASS |
| R19 | Layout table is the single source; interference every build | `layout_p1.py` → JSON | audit_p1: 0 mm3 for every pair and zone | PASS |
| R20 | Connector bodies modelled as parts | Powerpole housings, port bodies + nuts, J101/J301 plug rooms, PCB envelope | audit_p1 | PASS |
| R21 | Reserved zones for cable runs (CAD rule 3) | **none in rev 4**. Rev 5 adds harness channels and risers | audit_p1 zone checks (rev 5) | PASS (rev 5) |
| R22 | Fillets last | build scripts | radii are applied in the plan sketch (R_V), not as late fillets; no fillet ops | PASS |
| R23 | Built, wired and running in 3 weeks | schedule §6 of HANDOFF | depends on BLOCKERS B3 and B4 | AT RISK |

---

## 2. Issues

### BLOCKER

**B1. Pi stack posts do not match the Pi's holes.** FIXED in rev 5.
- **Where:** `scripts/build_p1_cq.py`, the A shell posts.
- **Before:** posts sat 3.5 mm in from the corners of the 90 x 62 envelope. That gives 81 x 55 mm spacing, and no board in the stack has that pattern.
- **After:** posts at `PI_HOLES` in `layout_p1.py`: the Pi 5's 58 x 49 M2.5 pattern, board placed with its USB/RJ45 end toward the plug room.
- **Check:** extra §3 passes, and audit_p1 re-ran clean (184 of 184).

**B2. A's brick has no thermistor, so the charger will not charge.** Not a CAD issue. Fix by purchase and assembly.
- **The problem:** J302 on the PCB expects a 10 k NTC (B 3380; B 3435 is fine). The PCB session confirmed from its design (`docs/calcs/mppt.md`) that an open or missing NTC makes the LT8491 report a battery-disconnect fault and not charge.
- **The gap:** BatterySpace 266 lists no thermistor lead.
- **Fix:** tape a 10 k B3380 epoxy-bead NTC on a JST GH 2-pin lead to A's brick. The PCB session will name the part.
- **CAD:** room exists. J302 is vertical with 5.1 mm above the mated plug for the lead to turn, which is tight, so use a pre-bent lead.
- **Also needed for any charging** (PCB audit, dome_a_board a6f2ac4): each board's LT8491 must be programmed once on the bench. A factory-fresh chip does not start charging on its own.

**B3. Schedule: the PCB is not fabricated.**
- **Where it stands:** routing is at checkpoint 4 and will be outsourced.
- **Time needed:** 4-layer fab + assembly + shipping is about 10 to 14 days (estimate).
- **Fix:** order by about 6 Nov.
- **Backup:** see HANDOFF "If the PCB is late". It uses bought modules: an MPPT controller, a 5 V buck to the Witty Pi, and the Mini fed straight from the bus through a fuse and switch. The Mini takes 12 to 48 V DC.

**B4. Schedule: the batteries.**
- **Lead time:** BatterySpace product 266 is 5 to 10 business days ($109 to $121 each, from the vendor page).
- **Fix:** order 4 (3 + 1 spare) on 4 Nov. The other 84 Wh 4S2P listings from BatterySpace have different sizes, so there is no drop-in backup.

### MAJOR

**M1. No cable-run zones.** FIXED in rev 5 (zones only, no geometry change).
- **The gap:** the brick fills the plan between the board's front plugs (J401 Witty Pi out, J501 Pi link, J504 Qwiic) and the Pi stack, and rev 4 reserved no path for those leads.
- **Fix:** rev 5 reserves two channels (dish x ±51..64, 3.5 to 22 mm up from the underside, under the brick's ends) and two risers behind the brick (y -140..-129, up to h 12, clear of the adapter-screw bosses at (±60, -140)).
- **Check:** each is clear of every part and zone. The channels keep 0.5 mm from the cover; the risers come within 0.3 mm of the shell, which is fine because cables can lie against a wall. The 13 x 18 mm section suits 18 AWG and GH-type leads (bend radius about 10 mm).

**M2. Pack fuses can't be replaced.** FIXED in rev 6 (Adi asked for reversible packs, 3 Nov).
- **The problem:** each pack's 10 A inline fuse sits under a bonded lid, so a blown fuse means cutting the lid. The brief asks for an accessible fuse.
- **For TEDx:** acceptable. A's 2 x 10 A blade block also protects each pack's lead on A's side, and that block is reachable by removing the cover.
- **Fix (rev 6):** the lid is screwed down with 4 x M3 x 8 countersunk screws into inserts in corner bosses: two in the rear lead room, two in an 8 mm room added at the pack's front. The pack grows from 164 to 172 mm; the brick stays where it was. The heads sit flush on the dish side, on 3 mm pads. The Powerpole housings are held with a drop of CA instead of epoxy, so a wrong orientation can be undone.
- **Field version:** add a gasket under the lid and pot the housings.

**M3. Kickstand strength.** REPLACED in rev 8.
- **Rev 4 (legs):** the bracket lug printed standing up and bent across its layers: SF 0.5 to 1.1 under a 50 N hand press.
- **Rev 7 (easel plate + tie links):** passed every check, but Adi found it not sleek enough.
- **Rev 8 (now):** a Switch 2-style back panel on two bought Southco E6-10-220-50 constant-torque hinges (2.3 N m each). Folded, it is A's back face.
  - At rest the hinges hold with SF 2.2 at 20°, 3.1 at 35° and 3.6 at 40°.
  - Every printed part has SF 5 or more. The panel prints flat, so its bending runs along its layers.
  - Under a 50 N press on the dish the hinges slip and the panel folds slowly. That caps the load, so nothing breaks.
- **UNVERIFIED:** hinge torque and leaf hole positions come from Southco's catalogue. Measure the real hinge and adjust `STAND["hw"]` in the layout before printing the bar and panel.

**M4. Stand angle limits.**
- **Tipping:** at 40° a push of 8.9 N (about 0.9 kg of force) at the dish's top edge tips it backward; at 35°, 11 N; at 20°, 20 N. The rev 4 legs went to 50°, where it took only 5 N, so rev 9 stops at 40°.
- **Cables (rev 9, found by Adi):** on the stand A rests on its rear edge, so the rear face, with all five ports, looks down at the table. At the old port height (15 mm) the gland nuts touched the table at 35° and no cable fitted. **Fixed in rev 9:** the ports moved up to 33 mm, as high as the Pi stack inside allows. The audit now models what sticks out of each port (gland domes, the PV cable start, a swivel antenna base, a right-angle USB-C plug) and checks it against the table. It clears by 8.6 mm or more at 35° and by 5.4 mm at 40°; cables fit up to 43.7°.
- **For TEDx:** stand at 35°, use a right-angle USB-C lead and a swivel antenna, and never go past 40° with cables in.

**M5. Thermal (estimate, not tested).**
- **Heat load:** the closed box holds about 7 W idle (Pi 4 W, SSD 1 W, board 2 W) to about 12 W in a typical demo (adding charging and the Starlink converter). The busy worst case is about 18 W.
- **Heat leaving:** the outer area is 0.088 m2 (cover and walls; the top floor faces the dish).
- **Temperature, typical 12 W:** inside air ends about 50 K above the room once it settles. The box has about 1.7 kJ/K of thermal mass, mostly the brick, so it heats slowly (time constant about 2 h).
  - At 1 h: about +20 K, roughly 42 °C in a 22 °C hall.
  - At 2 h: about +32 K, roughly 54 °C.
- **What that means:**
  - The Pi 5 on a passive heatsink in 54 °C air will approach its 80 to 85 °C throttle point.
  - The charger stops charging if A's brick passes 45 °C (the NTC window). The brick lags the air, so expect that only near the end of 2 hours.
  - Nothing is damaged: ASA softens near 95 °C, and the PCB is rated for 60 °C ambient.
- **Fine for TEDx:** 1 hour. For 2 hours, run a soak test first (HANDOFF day 17).
- **The PCB's own parts** (PCB audit, with the 3.0 mm pad): the hottest FET reaches about 58 °C indoors and about 93 °C in a 60 °C box, against a 150 °C rating. Fine.
- **Congo field version:** needs work: sun load, 35 °C air, and a 3.0 mm gap pad (the PCB plan assumed 1.5) all reduce margin.

**M6. Reversed polarity is prevented only by careful assembly.**
- **The gap:** Powerpole housings are genderless, the colour is not a key, and a stacked pair can be potted upside down in its window. A pack built that way mates with + on -. Because the two packs share the B-bus, a reversed pack shorts against the good pack and the 10 A fuses blow.
- **Fix (procedure):** before the first mate, meter every Powerpole face (red = +12.8 V) on A and on each pack, and mark "RED UP" on each block.
- **Proposed:** an embossed "+" by each window, and a key rib in the window (needs a test print).

**M8. Docking a low pack can blow its sealed fuse.** Procedure fix, not CAD.
- **The problem (PCB audit, a6f2ac4):** a pack at 12.0 V docked onto packs at 13.6 V pushes 11 to 17 A for tens of seconds. Its 10 A fuse may open, and that fuse is under the bonded lid (M2).
- **Why the fuses matter:** the pack's PCM trips only at 90 to 110 A (vendor table; the 16 A figure is just the rating). So the fuses are the real fault protection. Keep them fitted.
- **Rule:** charge all packs full, and dock only when the packs are within 0.5 V of each other, with the loads off.
- **Powerpole contacts:** use 30 A or 45 A. 15 A contacts are marginal for this surge.

**M7. Several bought parts have assumed sizes and no part numbers yet.**
- **Assumed:** the switch, the USB-C bulkhead, the M12 vent and glands, the RP-SMA bulkhead, the 2-way blade block, the inline fuse holders, the sensor breakout, and the Pi stack height.
- **Checked against vendor sources:** the brick (BatterySpace page), the Powerpole housing (7.9 x 7.9 x 24.6, mated 41.2, Anderson drawing as reproduced by distributors), the Pi 5 (mechanical drawing) and the Witty Pi (UUGear).
- **Fix:** buy them on day 1 and measure before printing the A shell.

### MINOR

- **m1. Rear cover screws are under the folded panel.** The four rear cover screws can only be reached with the panel opened. Fitting order is in HANDOFF.
- **m2. Pack walls and lids are 1.6 mm,** under the brief's 2 mm structural rule. They pass the 1.2 mm (3-line) print rule. Proposal: 2.0 mm walls make each pack 0.8 mm wider, so it would stick out 7.2 mm past the dish edge instead of 6.4, and the pack-top clearance to the dish would need re-checking. Not done.
- **m3. L and R packs are not interchangeable.** The dovetail lip and the Powerpole block are on the pack's inboard side, so a pack only fits one side of A. One shared part would need a lip and a block on both long sides (wider, heavier, a second Powerpole pair). Two mirror prints are simpler. Accepted.
- **m4. Seated play.** The v41 audit found 0.79 mm in y and 0.72 mm in z, so A is not in "constant contact": the strap or the kickstand load takes it up. Add 1 mm EPDM foam tape on the adapter's dish face if it rattles.
- **m5. Live sockets.** With a pack off, A's corner Powerpole sockets are live (fused 10 A). The contacts are recessed in the housings, 26 mm into the pocket. For carrying and flying, pull the two 10 A B-bus fuses.
- **m6. Sideways stiffness.** Resolved in rev 8: the panel is 149 mm wide, so it is far stiffer sideways than the old legs.
- **m7. Release is a two-hand job.** Remove A by pushing the release key in, then sliding A out. It is not obvious to a stranger, so add an arrow and "PUSH KEY, SLIDE OUT" on the adapter (a print label or a sticker).
- **m8. The Pi posts are only 2 mm thick,** so an M2.5 screw gets 2 mm of thread. That's fine for 200 g. Use thread-forming M2.5 x 6 with a drop of threadlocker suitable for plastics, or bond M2.5 nuts on top.
- **m9. SWD needs flashing early.** The J503 SWD (Tag-Connect) pad is covered by the brick once A is assembled, so flash the MCU before the cover goes on.
- **m10. Stale files.** All superseded or stale, none used by P1:
  - `requests/2026-10-29_pcb_area_and_interface.md` (v41)
  - CLAUDE.md §8 (v42 board)
  - `board.yaml` frame and heat text (v53)
  - Fixed in rev 5: audit_p1's PCB commit label (fb0cbd7 → 9b9f5d8) and its "ten M3 screws" text (it is eight, four of them through the brackets).
- **m11. Thin spots (inherited).** The cover's cord-seal lip (0.53 mm), the adapter's key-channel wall (1.0 mm) and the key tine tips. All are allowed and named in audit_p1. Print the adapter first as a test.

### What the Starlink attachment does (Phase 5)

- **Fit:** zero interference with the official Mini STEP, the slide-in path is clear, and it uses the ports rather than blocking them (DC and Ethernet leave through the well cover glands). The official STEP shows no buttons or vents in the recess A covers. Whether the Mini uses that face to shed heat is UNVERIFIED; Starlink's own kickstand covers the same area.
- **Retention:** two latch teeth (9 x 2 mm root, printed across the layers) in the divots, plus the rails under the flank lips.
- **Pull-off force (estimate):** the teeth shear at about 150 N each across the layers (8 to 10 MPa x 18 mm2), so about 300 N to rip A off along the slide. Nobody will pull it off by accident, and the release key frees it with no force.
- **UNVERIFIED** on a real dish. First print: the adapter alone, clicked onto the stage Mini.

### Mass budget (labelled)

| Item | g | Source |
|---|---|---|
| Starlink Mini | 1100 | Starlink spec (without its own kickstand) |
| 3 x BatterySpace 266 | 2448 | vendor, 816 each |
| Pi 5 + NVMe Base + SSD + Witty Pi + heatsink | 200 | estimate |
| PCB populated | 90 | estimate |
| Harness, fuses, glands, switch, screws, inserts | 160 | estimate |
| Pack Powerpoles, fuses, leads (2) | 80 | estimate |
| Aluminium heat plate | 58 | CAD volume x 2.7 g/cm3 |
| Printed parts (A shell 142, cover 42, adapter 36, packs 2 x 70, back panel 77, hinge bar 22, well cover 3) | about 460 | CAD volume x 1.07 g/cm3 x 65 % (assumed infill) |
| **Total** | **4520** | about 3.4 kg without the dish. Weigh it after assembly |

### Stability at each setting, both packs on (extra §6)

| Dish angle | CoG height / in front of tail edge | Tips backward at | Push at the top edge to tip it back | Forward | Sideways |
|---|---|---|---|---|---|
| 20° | 89 / 92 mm | 46° | 19 N | 68° | 51° |
| 35° (stage) | 109 / 66 mm | 31° | 10 N | 63° | 46° |
| 40° | 113 / 58 mm | 27° | 9 N | 53° | 45° |

How to read it: "tips backward at 31°" means the table would have to slope 31° toward the tail before it falls over. A flat table has 31° of margin.
- **One pack only:** within 2° of the both-packs figures backward and forward; sideways drops to 37° at 35°.
- **A alone, no packs:** sideways drops to 29° at 35°.

---

## 3. Change log

| # | File | Before | After | Why |
|---|---|---|---|---|
| 1 | `scripts/layout_p1.py` | no Pi hole data; posts derived from the envelope corners (81 x 55) | `PI_BOARD`, `PI_HOLES`: 85 x 56 board, holes 58 x 49 at (-42.5 / 15.5, -183.8 / -134.8) | B1: the Pi could not be screwed on |
| 2 | `scripts/build_p1_cq.py` | posts and their pilot holes at the envelope corners | posts and pilots at `L.PI_HOLES` | B1 (the build reads the layout; no numbers in the build) |
| 3 | `scripts/layout_p1.py` `ZONES` | 13 zones, no cable runs | + harness channel R/L, harness riser R/L | M1, CAD rule 3 |
| 4 | `scripts/audit_p1.py` | label "dome_a_board fb0cbd7"; text "ten M3 screws" | "9b9f5d8 (3 Nov)"; "eight M3 screws (four through the kickstand brackets)" | m10: stale text (the envelope was re-checked at 9b9f5d8) |
| 5 | new `scripts/audit_p1_extra.py` | none | export vs rebuild, clearance, Pi pattern, 2 mm walls, tool access, 3D tipping, kickstand loads | the brief's Phases 2, 3, 6 |
| 6 | new `scripts/render_p1_audit_views.py` | none | rail section, link section, exploded, plan with zones, side view with CoG | the brief's views |
| 7 | rebuilt | `step/dome_p1_*.step`, `stl/`, `stl/print/`, `reports/dome_layout_p1.json`, assembly STEPs | rev 5 | rebuild from the layout |
| 8 | `scripts/layout_p1.py` (rev 6) | `PACK_FRONT` -29, lid bonded with MS polymer | `PACK_LID_ROOM` 8, `PACK_FRONT` -21, `PACK_LID` (4 screws, bosses, pads, countersinks); brick position unchanged | M2: fuses reachable, packs reversible |
| 9 | `scripts/build_p1_cq.py` (rev 6) | flat bonded lid | corner bosses with 45° cones (no support), insert holes; lid pads, Ø3.4 holes, 90° countersinks | M2 |
| 10 | `audit_p1.py`, `export_print_set.py`, `render_p1_views.py` text | "bonded lid", 6 Powerpole housings, epoxy potting | screwed lid, 8 housings (4 red + 4 black), CA for TEDx | match rev 6 |
| 11 | `scripts/layout_p1.py`, `build_p1_cq.py` (rev 7) | legs + brackets (`KICK`, `PROP`) | `STAND`: plate hinged at A's tip, two tie links into J-slots in two side rails | Adi: a plate, not legs (moved to `step/superseded_rev4_legs/`) |
| 12 | `scripts/layout_p1.py`, `build_p1_cq.py` (rev 8) | rev 7 easel | `STAND`: back panel on two E6 friction hinges, hinge bar on the four front cover screws (M3 x 12 button heads) | Adi: sleek, like the Switch 2 (rev 7 parts moved to `step/superseded_rev7_easel/`) |
| 13 | `scripts/layout_p1.py` | no PCB link zones | `harness link R/L` at x ±38.5..51, y -61.5..-55 | PCB session fit pass (3 Nov) |
| 14 | `audit_p1.py`, `audit_p1_extra.py` | kickstand checks for the legs | panel clearance at every setting and folded, hinge clear of screws, ground contact, stability, friction-hinge torque SF, panel and insert strength; Starlink latch identical to v41 and A held in all six directions | rev 8 and the brief's Phase 5 |
| 15 | `make_p1_pdf.py` | 17-page guide for rev 2 | rewritten hand-off guide for rev 8 (`reports/Dome_P1_prototype.pdf`) | Adi: a professional hand-off |
| 16 | `scripts/layout_p1.py` (rev 9) | ports at u 15; stand checked at 20 / 35 / 50° | ports at u 33 with outside keep-outs (`out`), `CABLE_MAX_TILT` 43.7°; stand checked at 20 / 35 / 40° | Adi: the rear ports faced the table on the stand |
| 17 | `scripts/audit_p1.py` | ports checked inside A only | + outside plugs and cables against A, packs, kickstand panel and the table at every setting | catch this every build |
