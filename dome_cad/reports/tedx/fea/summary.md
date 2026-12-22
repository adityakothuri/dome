# TEDx kickstand FEA

text-to-cad `cad step solve` (netgen + CalculiX), PETG E 1460 MPa, yield 32 MPa. CAD only; nothing printed.

| case | peak von Mises (MPa) | safety factor | needed | max deflection (mm) | result |
| --- | --- | --- | --- | --- | --- |
| leg_bend | 11.0625 | 3.038 | 2.0 | 2.454324 | PASS |
| leg_side | 1.2012 | 26.674 | 1.5 | 0.157323 | PASS |
| leg_bend_rev | 11.0625 | 3.038 | 2.0 | 2.454324 | PASS |
| ear_pry | 16.9397 | 1.654 | 1.5 | 0.094442 | PASS |
| ear_lift | 9.403 | 3.017 | 1.5 | 0.053884 | PASS |
| ear_pry_abuse | 28.5857 | 0.98 | 0.0 | 0.15937 | info only |

Leg as a column (weak axis, fixed-free): buckles at 604 N; worst axial load 46.0 N (half the 4.29 kg kit + half a 50 N press): SF 13.1.
Each M4 insert / nut sees at most 346 N when the hinge slips (2.7 N m over the 3.9 mm heel arm). heat-set M4 inserts and M4 nuts are normally stronger than this in PETG; not tested here.
