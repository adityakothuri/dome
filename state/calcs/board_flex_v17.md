# Board flex under the lid pads, floorplan V17 (4 Dec 2026)

**Inputs.**
- Layout: `state/placement/layout_V17_D89.75.json`. Posts S3, S4, S13, S8, S9. Rests R1..R5; R5 at (21.9, 73.8) is new, under the charger's lid zone.
- Pad forces: `state/placement/ENCLOSURE_PAD_FORCES.md`, worst case 85 N asked.

**Method.** The critic's model (overnight_5 M2), re-implemented in `state/calcs/board_flex_v17.py`:
- Kirchhoff plate, finite-difference energy on a 2 mm grid; 1.6 mm FR-4, E 20 GPa, nu 0.15.
- Posts clamped over r 3.5 mm. Rests one-sided over r 2 mm, released if they would pull.
- Pads are springs, E 105 kPa x A / t, preloaded by their squeeze, and lose contact when the board moves away.

The worst case doubles the pad modulus and uses a 40 % squeeze. The upper bound applies 85 N as a fixed force. Every figure is an ASSUMPTION carried from those two files, not a measurement. Raw output: `state/calcs/board_flex_v17_result.txt`.

| Case | Pad force delivered | Max deflection | S4 reaction | R5 reaction | U101 (QFN) | C108 / C112 (CHG_VIN MLCC) | C113 (PV_POS 1206, soft) | Q101 |
|---|---|---|---|---|---|---|---|---|
| Nominal, with R5 | 23.3 N | **0.09 mm** | 5.2 N | 10.4 N | 440 ue | 137 / 142 ue | 112 ue | 147 ue |
| Worst, with R5 | 58.6 N | **0.22 mm** | 12.4 N | 26.4 N | 1063 ue | 340 / 355 ue | 271 ue | 353 ue |
| 85 N fixed, with R5 | 85.0 N | 0.33 mm | 19.6 N | 37.1 N | 1622 ue | 491 / 515 ue | 411 ue | 533 ue |
| Nominal, no R5 | 20.0 N | 0.24 mm | 11.5 N | - | 747 ue | 202 / 207 ue | 291 ue | 208 ue |
| Worst, no R5 | 46.2 N | 0.49 mm | 25.2 N | - | 1547 ue | 419 / 433 ue | 593 ue | 433 ue |

For comparison, V16b with no rest (critic overnight_5 M2): 0.25 mm nominal and 0.50 mm worst; S4 took 11 N and 25 to 28 N.

**What R5 does.**
- It halves the deflection.
- It halves S4's load.
- It lowers the strain at the CHG_VIN and PV ceramics by about a third.
- The lid pads keep contact: 23 N of the 25 N asked is delivered nominal (V16b: 19 N).

The place was chosen by a sweep over the positions the rest filters allow (3 mm from every PV-voltage pad and clear of joints). The sweep scored the largest strain at U101, C108, C109, C112, C113 and C126; the force-weighted centre of the lid contacts is not allowed.

**Not improved: U101.** The strain near the QFN stays 440 ue nominal and about 1060 ue worst. U101's body is 5 mm from post S4's clamp, and the model's clamped ring concentrates curvature there. That is a model limit as much as a board one: a real post is a screw boss, not a rigid ring.

The critic's other two remedies stand as open items:
- move S4 or U101 10 mm apart (S4 is the enclosure's post, and U101's place is the charger module's);
- have the enclosure confirm the pad squeezes.

No citable sustained-strain limit is on file, so these figures are reported, not judged (as the critic did).
