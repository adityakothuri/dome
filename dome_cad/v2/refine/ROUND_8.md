# Round 8 (14 Dec 2026): FEA of the wing's connecting sections

Adi: "make sure to do fea analysis on the connecting sections to ensure that it's not concentrated."

Script: `scripts/seat_fea.py` (text-to-cad `cad step solve`: netgen C3D10 + CalculiX 2.23, ASA E 2379 MPa, nu 0.35, yield 32 MPa across layers). Results: `out/fea/<case>/` (stress.png, result.vtu) and `state/fea_seat.json`. This is CAD-only FEA: nothing was printed or load-tested.

## Loads

- **Lock preload plus magnets, 205 N along the slide.** The lock is head-touch plus 1/8 turn, 80 to 170 N (top of the range taken), and the four magnet pairs add 35 N. All of it goes into the upper seat. This is the constant load.
- **4 g rock: 40 N of the full 1.01 kg wing**, toward or away from the dish, on the pack floor. That is 1.5 N m about the screw line, added on top of the preload.

## What the FEA found, and the two changes

### 1. The upper seat's flat 90 degree V (round 7) concentrated the load

The steel shank touches each flat flank on a line. Under 205 N the contact strip is 0.35 mm wide (Hertz) on the 5.7 mm wall.

- FEA `C_UP_round7_V`: peak 70 MPa, 9.7 times the nominal bearing stress (205 / (5.0 x 5.7) = 7.2 MPa). That is over ASA's 32 MPa, so the seat would dent and the preload would creep away.

**Change:** `SEAT.v_flank_r` 2.7. Each flank is now an arc of radius 2.7 round the 2.5 shank (a gothic arch, as in ball-screw grooves).

- It still touches at 45 degrees either side of the slide, so the seat still locates exactly and self-centres.
- The cusp clears the shank by 0.055 mm.
- If a print comes out up to 0.2 mm tight on the arc radius, the arc still hugs the shank.
- The contact widens to 1.3 mm (Hertz p0 25 MPa, 14 MPa under the surface).
- FEA `C_UP` loads each contact as three bands stepped to the elliptical Hertz pressure. Results:
  - 18 MPa along the middle of the wall;
  - 21 MPa at the two wall faces, where the contact line ends;
  - about 3 times nominal, against 9.7 times before.

### 2. The pad lands were short

In the 4 g rock each land half took 60 to 90 N on a 1.0 mm strip.

**Change:** `SEAT.land_flat` 2.0 (was 1.0). The average land pressure in the rock is now 5 to 7.5 MPa.

Neither change adds a part or an assembly step.

## Results (build with both changes, 106 / 106 checks pass)

| Case | What | Result |
| --- | --- | --- |
| C_UP | upper seat close up, 205 N | 18 MPa mid-wall, 21 at the wall faces (Gauss-point peak 23 at a band edge). SF 1.8 / 1.5 at the top of the preload range; about 2 at a mid-range preload (stress goes as the square root of the load) |
| W1 | whole wing locked, 205 N | Upper flanks 136 N / 112 N, both pushing. Lower neck 21 N. Side contacts 0 to 15 N. Seat contacts average 5 to 6 MPa |
| W2, W2b | locked + 4 g rock, each way | Both screws carry the rock: side contact 62 to 89 N on every half, upper and lower. No seat contact pulls (nothing lifts, so no rocking). Lands average 5 to 7.5 MPa |
| A_UP | A's upper pad, 205 N + 20 N on the insert bore | 14 MPa, SF 2.1 |
| A_LUG | A's lock lug, 170 N on its insert bore | 14 MPa 1 mm from a knife-edge vertex where the lug meets the pad face (the raw peak there is a single node); 10 MPa 1 mm from the wall-to-floor corner. SF about 2.3 |

## How to read the raw peaks (so nobody chases them)

- **Supports are rigid in the solver.** The whole-wing cases hold each contact face rigidly and the solver reports 125 to 160 MPa there. Those peaks sit on the edge of a support, or in a zero-radius inside corner of the CAD at the foot of the lower land. There they fall from 77 to 58, 21, 13 and 7 MPa at 0, 0.3, 0.6, 1 and 2 mm (W1).
- **The 4 g rock adds 25 to 40 MPa beside the lands.** At 1 to 2 mm from the foot of the lower land these are the edges of the rigid land support. The real pad is ASA like the wing, so it gives. The lands' average pressure (above) is the number to use.
- **Printed corners are not sharp.** A 0.4 mm nozzle rounds them.
- **The flanks were held as whole faces in the whole-wing cases.** That over-stiffens the upper slot end, which shows 15 to 22 MPa 1 to 3 mm from the cusp under the 4 g rock. The close-up C_UP is the realistic seat model.
- **Side contacts in the whole-wing cases.** Each screw half is held sideways on its land face, which can push or pull: a pull there means the head carries it, not the land. Holding the head and the land both, rigidly, pinches the wall over its own micron-size Poisson growth and reports fake forces of about 45 N.

## Honest limits

- There are no contact elements. The seat's contact strip comes from Hertz theory, and the other contacts are rigid supports.
- ASA at 55 C in the box is weaker than the 32 MPa used here, by about a fifth. The seat's 1.5 at the wall faces is then about 1.2 at the top of the preload range. If that matters, the lever is the preload (1/16 turn past head-touch, about 80 N, gives about 1.3 times more margin on the seat stress). The magnets alone already hold the wing.
- FDM tolerance is about ±0.1 mm. The arch tolerates 0.2 mm tight on its radius before the contact moves to the arc ends.
- No reviewer has looked at this round.
