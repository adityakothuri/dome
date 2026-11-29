# Dock loads (B-5). Concept sizing, 29 Nov 2026. No dock geometry is modelled yet, nothing printed.

Load case (prompt 4.4): B pack 0.64 kg (assumed) x 5 g = 31 N in any direction, plus 50 N of hand prying. Safety factor 2 or more. Magnets (6 N) are ignored.

Allowables: ASA on FDM 45 MPa tensile (typical datasheet) x 0.5 for layer bonding = 22 MPa. MJF PA12 48 MPa.

| Case | Load path | Number | Result |
|---|---|---|---|
| Straight pull-off, 81 N | latch tooth in bending, 12 x 3 mm section, 2 mm offset | 9 MPa | SF 2.4 ASA, 5.3 PA12 |
| Sideways (along the wall), 81 N | two alignment pins, 6 mm | 1.4 MPa shear | SF 9 |
| **Prying: 50 N at B's far end, 128 mm from the dock** | 6.4 N m about the edge of the docking face | see below | **sets the design** |

Prying is what matters. With one latch at mid-thickness the lever is only 12 mm, so the latch sees 514 N: a 12 x 3 mm printed hook fails (SF 0.4). Printed alignment pins fail too (64 MPa in an 8 mm pin).

What works on paper:
- Retention at **both face edges** of the docking face, 22 mm apart: each side then sees 291 N.
- A latch tooth 30 mm wide x 3.3 thick (section modulus 54 mm3) carries that at 11 MPa: SF 2.0 in ASA, 4.4 in PA12.
- On the other edge a fixed tongue along the docking face (100 x 2.5 mm) takes the same 291 N in bearing at about 1 MPa.
- Alignment pins only locate (and take the sideways 81 N); they are not asked to carry the prying.

Conflict to solve in the CAD: the prompt wants B to approach straight toward the wall (so the spring pins are not dragged). A fixed tongue that hooks means a tilt-in motion. Options: two sprung latches (one at each face edge, straight approach), or a tongue that enters straight and only bears up and down, with the two latches taking pull-off. I will model the two-latch version first.

A's wall behind the dock is 2.6 mm with 4.1 mm for the carrier; 291 N on a latch keeper needs the wall thickened locally to about 5 mm over 40 mm, which the 8.8 / 9.4 mm gaps allow.
