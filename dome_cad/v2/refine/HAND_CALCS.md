# Hand calculations (refinement, 13 Dec 2026)

Hand calculations only, with every assumption stated. No simulation is claimed here. The older FEA in `out/fea/` (CRITIC_REPORT S1..S8) is not the basis for anything below.

## Material values (assumed)

| Value | Used | Basis |
| --- | --- | --- |
| ASA tensile, in the layer plane | 40 MPa | typical datasheet value; FDM parts reach 70 to 90 % of it |
| ASA tensile, across layers (z) | 20 MPa | half of the in-plane value, the usual FDM rule |
| ASA shear, in plane | 20 MPa | half of tensile |
| ASA bearing (static, short term) | 30 MPa | conservative |
| M3 heat-set insert pull-out in ASA | 500 N | CNC Kitchen-style tests give 700 to 1100 N in PLA / PETG for M3 x 5.7; 500 N taken for ASA and a hot box |
| M4 heat-set insert pull-out in ASA | 800 N | same source, scaled |
| Stainless A4-70 yield | 450 MPa | ISO 3506 |

## 1. B pack (wing) retention at 4 g

Mass of one wing, full: product 266 816 g (vendor) + wing base and lid about 152 cm3 x 1.07 g/cm3 = 163 g + target, fuse, NTC, leads about 30 g. **m = 1.01 kg.**
Design load: **F = 4 g x m = 4 x 9.81 x 1.01 = 39.6 N**, applied in each direction in turn. Required safety factor 3.

**Round 5 (Adi, 13 Dec): the magnets alone hold the wing up.** Four pairs of 10 x 4 x 2 mm N52 block magnets per wing meet face-on along the slide at the pads' undersides, 0.3 mm apart at home (the slot ends stay the stop).
- Pull per pair at 0.3 mm: **8.8 N**, from the closed-form charge model for two coaxial cuboids (Akoun and Yonnet 1984; `wing_mount.pair_pull`, checked against the point-dipole value at long range). Br 1.32 T assumed (N52 is 1.43 T at 20 C; taken down for about 55 C in the box and grade spread). At 0.5 mm it would be 7.4 N per pair.
- Four pairs: 35.3 N. Less the dock's foam ring pushing the wing off: 160 mm2 x 10 kPa = 1.6 N (extra-soft silicone sponge; the EPDM ring was replaced because a stiffer foam would eat the margin). The Maxnetic's own pull is not counted (its spring pins push back about as much at 0.2 mm short).
- Worst case, dish upright, wing weight all along the slide: 1.01 x 9.81 = 9.9 N. **SF 3.4** (the build check needs 2.5). On the stand (dish 29 to 42 degrees to the ground) the slide component is 4.8 to 6.6 N: SF 5 to 7.
- Every other direction is held by the shoulder heads and slots with no screw tightened (table below). So a wing with its lock screw out stays on by itself; a hard knock along the slide (over about 3.5 g with the dish upright) can still pull it off the magnets, which is what the lock screw is for.
- Magnets' own hold in their pockets: epoxy over the four side faces and the back, about 2 x (10 + 4) x 2 + 40 = 96 mm2; 8.8 N is under 0.1 MPa.
- Shoulder screws are now the catalogue size (head 9 x 4.0, thread M4 x 8, in M4 x 8.1 inserts in 8.5 mm holes, 1.1 mm of A's wall behind). The capacities in the table below are unchanged or higher (bigger head behind the same keyhole wall).

Load path: the two stainless shoulder screws in the wing's keyhole slots take every direction except "down the slide", which the lock screw takes. The Maxnetic connector stands 0.2 mm short of its mate at home and carries nothing.

| Direction | What carries it | Capacity | SF |
| --- | --- | --- | --- |
| Down the slide (wing tries to slide off, -y) | M3 x 10 lock screw in tension into the M3 x 5.7 insert in A's lock lug (5.9 mm engaged) | insert pull-out 500 N; screw A4-70 5.03 mm2 x 450 = 2260 N; lug root in shear on the wall (8 x 11) and on the pad (6 x 8): 136 mm2 x 20 MPa = 2720 N; lug bending at the wall: M = 39.6 x 5 = 198 N mm, Z = 11 x 8^2 / 6 = 117 mm3, 1.7 MPa | 500 / 39.6 = **12.6** |
| Up the slide (+y, toward home) | round 8: the upper shank in its slot's gothic-arch seat (two 2.7 mm flank arcs touching the 2.5 shank at 45 degrees either side; the lower slot's end is 0.3 past its shank, so only one stop), over the 5.7 mm wall | contact (Hertz, R_eff 33.8 mm): at the full 205 N (lock 170 + magnets 35) b = 0.64 mm, p0 25 MPa, 14 MPa under the surface; FEA C_UP 18 MPa mid-wall, 21 at the wall faces (round 7's flat V: 70 MPa, over yield) | at 205 N: **1.8** mid-wall, 1.5 at the wall faces; bulk crush 855 N: 4 |
| Away from A (+x, pulled off sideways) | both heads behind the 5.5 mm keyhole walls; then the M4 inserts in A's pads in pull-out | keyhole wall shear-out round the head: the head circle less the 5.4 slot opening, about 19.7 mm x 5.5 = 108 mm2 x 20 MPa = 2170 N per head; inserts 2 x 800 = 1600 N | 1600 / 39.6 = **40** |
| Toward A (-x) | round 8: the two pad lands on the pads (2.0 x 11 mm flat each, was 1.0), then 0.3 mm later the wing's inner face on A's side wall | lands 44 mm2 x 30 MPa = 1320 N; wall > 1000 mm2 | lands **33** |
| Twist about the screw line (the v1 failure: the pack rocked on one screw) | round 7: at each screw the head on the keyhole wall and the pad on its land, zero designed play, contact on each side of the axis about 2.3 mm out (half the head's ring); the upper shank's V over the 5.7 mm wall | per screw 20 mm2 x 30 MPa = 600 N x 2.3 mm = 1.4 N m; both 2.8 N m against the wing's own 1.01 kg at about 45 mm out = 0.45 N m | **6** FEA W2 / W2b (4 g rock, 1.5 N m, with the full preload): both screws share it (side contact 62 to 89 N on every half, upper and lower), every seat contact stays pushing, lands average 5 to 7.5 MPa |
| Toward the dish or away (+/- d) | both shanks across their slots (round 7: the upper in its V, the lower in a neck of its own 5.0 width, no designed play), 5.0 x 5.5 bearing; the shanks in bending | bearing 1650 N; shank bending at the pad face: M = 19.8 N x 6 mm = 119 N mm; M4 thread root (d3 3.14): Z = 3.04 mm3, 39 MPa vs 450 | bearing **41**, screw **11.5** |

Layer direction (A base prints dish side down, wing bases dish side down; layers are planes of constant depth d): every load above acts in the layer plane at the joint that carries it (x and y loads in the pads, slots and lug), except the +/- d load on the shanks, which puts the 5.5 mm keyhole wall in bearing, not in peel. No joint is loaded by peeling layers apart.

**Drop from waist height (1 m), stated honestly:** the impact load depends on the floor and on which corner lands; a 1 m drop on concrete gives tens of g for a few milliseconds and cannot be shown safe by a static hand calculation. What the design does: metal (shoulder screws, lock screw, brass inserts) carries the wing on A, so a drop that overloads it should crack a printed corner of the wing, not tear the inserts out of A. Not tested.

## 2. Repeat use (500 attach and remove cycles)

- Shoulder screws: fitted once with a plastic-safe thread locker (or a nylon patch), never removed in use. No thread wear.
- Lock screw: steel into a brass insert. Brass inserts are made for repeated assembly; 500 cycles of an M3 turned in until the head touches, then 1/8 turn (about 0.05 to 0.1 N m), is well inside normal service. No printed thread carries load.
- Captive collar: 1.5 mm of printed thread the screw is turned through on each removal. It only keeps the screw from falling out; if it wears loose, the screw still cannot fall out unless the user unscrews it fully through the collar, and the fix is a new wing print or a 3 mm O-ring under the head.
- Keyhole slots: smooth stainless shoulder (5.0) in a 5.4 slot, sliding under the wing's own weight only (about 10 N per screw, under 1 MPa contact). ASA wear at that pressure over 500 slides of 12 mm (6 m of sliding in total) is negligible.
- Dock: Mill-Max rates the Maxnetic spring pins for 100,000 to 1,000,000 cycles at mid stroke (datasheet, `refs/connectors/PARTS.md` section 1). The pins touch the target pads only in the last 1.9 mm of the slide and reach their working stroke at home (target 0.2 mm short of the flange).
- Magnets: the connector's own pair, one N and one S in each half (polarised, so it mates one way round), 4.5 N minimum / 6.2 N average pull (Mill-Max PR706). They are held by the connector's moulding and, behind it, by the silicone potting (spring half) and the RTV bedding (target).

## 3. Lid seam

**Round 6:** the gasket is now stock 2 x 1 mm foam tape. Taken at 0.4 N per mm at 40 % squeeze (a firm EVA; neoprene sponge is softer): 928 mm x 0.4 = 371 N, under 37 N per fixing, M3 insert SF over 10. Lid bow at twice the load below: 0.20 mm fixed-fixed, still under the 0.4 mm squeeze; pick the softer tape if you have the choice. Figures below are the round 4 sponge band.

- Sponge gasket 1.0 squeezed to 0.6 at about 0.2 N per mm of seal (MANUFACTURING.md figure for closed-cell silicone sponge). Seal line about 2 x (229 + 235) = 928 mm: **186 N** in total, shared by 6 lid screws, 4 hinge screws and the bottom lip: under 19 N per screw. M3 into an M3 insert: SF > 20.
- Lid bow between screws: the farthest seal point is 57 mm from a screw or the lip (CRITIC_REPORT G3), so the longest unsupported edge is about 114 mm. Edge strip 20 mm wide of 2.0 mm 5052 (E 69 GPa, I = 20 x 2^3 / 12 = 13.3 mm4) under 0.2 N/mm: fixed-fixed w = qL^4 / (384 E I) = 0.2 x 114^4 / (384 x 69000 x 13.3) = **0.10 mm**; simply supported (worst) 0.48 mm. The gasket is squeezed 0.4 mm, so the real bow (between the two) leaves it squeezed everywhere except, in the simply-supported limit, mid-span of the longest edge. The plate's two-way stiffness makes the real figure much closer to the fixed-fixed one.
- Water path at the seam (new in round 1): rain on the lid must cross the 0.2 mm gap, climb the 2.0 mm fence and cross the gasket; at the bottom edge the lid sits under a 45 degree lip.
- Twist: the lid is now located in x by the side fences and in y by the top fence and the bottom lip (0.2 clear), so a twist of the base is taken by the lid's edge against the fence before the screws see it.

## 4. Board posts

- Plug forces go into the six rests under the headers, not the posts. Worst case taken here: a 40 N Mini-Fit mating force (Molex: about 7 N per circuit for 2x3) on one header with its rest missing, shared by the two nearest posts: 20 N per post at the board, 30 mm above the floor.
- Old post r 3.5: I = pi r^4 / 4 = 118 mm4; M = 20 x 30 = 600 N mm; sigma = M r / I = **17.8 MPa** across layers (the post prints standing): SF 1.1.
- New post r 4.75 below the board: I = 400 mm4; sigma = **7.1 MPa**: SF 2.8 across layers, and the rests take the real load. With the rests: under 2 MPa.

## 5. Dish latch under a 4 g shock (A on the dish, wings on)

- Kit about 5.4 kg (CRITIC estimate). 4 g: 212 N.
- Lift off the dish (z): two v41 rails under the flank lips, each about 54 mm of lip; ASA in bearing over 2 x 54 x 3 mm = 324 mm2: 0.65 MPa. The rails are the v41 part that clicked on Adi's real dish.
- Along the dish (y): nose blocks against the port pocket's back wall and the two latch teeth; on a tree the strap carries the kit and A pushes into the pocket.
- Not verified on the real dish beyond the v41 click test.

## 6. Packs inside A

- Each LF-H about 520 g. 4 g: 20 N, held down by two 24 x 24 soft foam pads under the lid (2.5 mm soft silicone foam squeezed), sideways by the pack pocket's walls 0.3 mm round the worst-case pack. The load goes into the floor and walls, never into the board or the leads.

## Round 2 additions

### Tether ear (A lid, 2.0 mm 5052-H32)
Assumptions: 500 N drop-stop test load (critic S4) on one ear; 5052-H32 shear yield about 112 MPa, ultimate about 138 MPa, tensile yield 193 MPa; cord 3 mm in a 4.0 mm hole.
- Hole 4.0 mm, centre 3.0 mm out from the facet line, ear tip at 8.0: **3.0 mm ligament** (was 1.47).
- Shear-out: 2 x 2.0 x 3.0 x 112 = 1344 N at yield, 1656 N ultimate: **SF 2.7 at yield, 3.3 at ultimate** against 500 N.
- Net section across the hole: ear 14.8 wide there, (14.8 - 4.0) x 2.0 x 193 = 4170 N: SF 8.3.
- Below 3 at yield. Any yield would be local at the ligament; the cord stays held up to about 1.6 kN. Break both hole edges 0.5 mm so the cord is not cut.

### Hinge screws
Stack: 3.0 leaf + 5.0 spacer + 2.0 lid + 0.6 gasket = 10.6 mm. M4 x 16 leaves 5.4 mm in an M4 x 8.1 insert, set in a hole 8.6 deep (was 5.9: the insert did not fit). The build checks both.
- Stand load: 1.84 N m through two hinges, 4 screws at about 20 mm lever: about 46 N per screw against about 1 kN pull-out of an M4 x 8.1 insert in ASA: SF over 20.

### Dock pod retention (round 3: potting in the chamber and fill hole only; the mouth's 0.3 mm gap is left open so the body can rock)
- The magnet pair pulls the spring half out at 4.5 to 6.2 N each time a wing comes off. The cured silicone is a plug in a chamber 1.0 mm larger than the mouth; it must shear through 0.5 to 1.0 mm shoulders all round the 39 x 9 mouth before it can leave.
- Silicone Shore A 30 tensile strength is about 2 MPa, so a 1 MPa allowable over 0.5 mm x 95 mm of shoulder perimeter x 3.5 mm mouth length gives about 330 N against 6.2 N: SF over 50. The build checks that the plug runs into the pod when moved 0.6 mm either way.

### Lock screw torque (round 3)
Head touches, then 1/8 turn: about 0.05 to 0.1 N m, F = T / (0.2 d) = 80 to 170 N of preload: SF 3 or more on the 500 N insert pull-out with the box at 55 C, and 4 to 8 MPa under the head. The slot ends take the load; the screw only clamps. (Round 2 said 0.2 N m: 330 N, SF 1.5; too much.)

- The interface that can let go is the spring half against the silicone, not the plug against the pod. The carrier (8.4 wide) is narrower than the mouth (8.6), so the spring half is held by the six solder cups and their leads embedded about 8 mm deep, and by adhesion of primed silicone to the primed connector body and carrier (about 0.3 MPa over about 1100 mm2 = 330 N). Against the 6.2 N magnets: SF over 40. P3 primes the connector as well as the pod.

### Printed base against metal parts (round 3, review 2 MUST FIX)
The build reports the XY scale error of the printed A base that each printed-to-metal fit takes (check "scale"): the lid in its 0.5 mm fence 0.43 %; lid holes over the inserts 0.14 %; board holes 0.16 %; Pi holes 0.26 %. Uncompensated ASA / PETG shrink is 0.3 to 0.7 %, so the slicer's XY shrinkage compensation is mandatory (measured on the spool with a 200 mm bar), and two flat calibration coupons cut from the A base itself (the wall-top ring with the fence, stops and lid inserts; the board posts on a web) are printed and tried with the real lid and the real board before the 27 h print.

## Round 4 additions

### Heat: ASA base against the aluminium lid and the FR-4 board
Assumptions: ASA about 85e-6 /K, 5052 23e-6, FR-4 15e-6 in plane; assembled at 20 C, 55 C inside the box on stage or in sun.
- Lid: (85 - 23) x 35 x 1e-6 = 0.22 % between the boss pattern and the lid; over the 218.8 mm hole spread that is 0.12 mm a side at the outer bosses. The countersunk heads cannot slip, so the outer bosses bend: each is a 9 x 8.4 block on a gusset, about 0.12 mm at a stiffness of roughly 1 kN/mm, about 120 N on an insert good for 500 N (SF 4). Accepted; a daily cycle, watch the outer side bosses on the first units.
- Lid in the fence: 0.22 % + 0.1 % print residual = 0.32 % against the 0.43 % the 0.5 gap takes: fits hot.
- Board: (85 - 15) x 35 x 1e-6 = 0.25 %, about 0.25 mm across the outer posts. With the screws at head-touch + 1/8 turn (80 to 170 N clamp, friction about 0.3, so 25 to 50 N before the board slips in its 0.2 radial clearance), the post sees at most 50 N x 30 mm = 1.5 N m at the root, I = pi x 4.75^4 / 4 = 400 mm4, 1.5e3 x 4.75 / 400 = 17.8 MPa at the very worst, and the board slips first in practice. Brass standoffs S20 and S13 are the datum.

### Pack pads
- A: 2.5 mm soft pads over a 1.5 mm gap: 1.0 squeeze (40 %) at the nominal pack, 1.6 (64 %) at the 39.6 mm worst case; about 50 kPa x 576 mm2 x 4 = 115 N on the lid, carried by its stops, not the gasket.
- Wing: 1.5 mm pads over the 0.75 nominal gap: 50 % squeeze. A pack at the top of its tolerance leaves no gap: cut the pads to 1.0 or drop them for that pack (checked when the packs arrive).
