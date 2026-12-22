# Rev13 logo checks

**9 checks, 0 failures.** Orientation (reads correctly, not mirrored) was checked on `cad step snapshot` renders from outside: `reports/rev13/audit/img/`.

| Check | | Detail |
|---|---|---|
| logo stand_panel (folded): all 5 pieces cut, fully on the face | PASS | removed 749.1 mm3, logo area x depth 756.5 mm3, cutter inside the part 749.1 mm3 |
| logo stand_panel (folded): wall behind the logo >= 1.2 | PASS | least 5.20 mm over 446 points on the logo floor (median 5.20) |
| logo stand_panel: clear of the hinge leaves (y > -80) and the rubber-foot strip (y < -180) | PASS | logo y -141.2..-118.8, x -50.0..50.0 |
| logo b_side_r: all 5 pieces cut, fully on the face | PASS | removed 303.4 mm3, logo area x depth 306.4 mm3, cutter inside the part 303.4 mm3 |
| logo b_side_r: wall behind the logo >= 1.2 | PASS | least 1.20 mm over 446 points on the logo floor (median 1.20) |
| logo b_side_r: at least 5-10 mm inside the face edges | PASS | logo y -151.8..-61.7, z -69.9..-49.6 |
| logo b_side_l: all 5 pieces cut, fully on the face | PASS | removed 303.4 mm3, logo area x depth 306.4 mm3, cutter inside the part 303.4 mm3 |
| logo b_side_l: wall behind the logo >= 1.2 | PASS | least 1.20 mm over 446 points on the logo floor (median 1.20) |
| logo b_side_l: at least 5-10 mm inside the face edges | PASS | logo y -151.8..-61.7, z -69.9..-49.6 |
