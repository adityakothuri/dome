# Lid seal (A-7). Calc, 29 Nov 2026. Nothing printed or tested.

Face seal: cord in a groove in the base's wall top, flat lid on it. Parker O-Ring Handbook, static face seal ranges: 15 to 30 % squeeze, fill under 85 to 90 %.

| | Value | Source |
|---|---|---|
| Cord | 1.5 mm silicone, 40 Shore A | choice (softer cord = less load on the lid) |
| Groove | 2.1 wide x 1.15 deep | `layout.json` seal |
| Squeeze | (1.5 - 1.15) / 1.5 = 23 % | |
| Fill | 1.77 mm2 cord / 2.42 mm2 groove = 73 % | |
| Print tolerance | groove depth +/- 0.1 gives 17 to 30 % squeeze | assumed FDM +/- 0.1 on a top face |
| Groove corner radius | 9.6 mm centreline (12 mm outline corner) | at least 3 x cord = 4.5 |
| Seal length | about 800 mm, one joint (butt, glued with silicone adhesive) or a moulded ring | |

Why 13 screws: the cord pushes back with about 0.15 N per mm at this squeeze (40 Shore, estimate from Parker's load charts for 1.78 mm cord, scaled). Between two screws the lid edge is a beam under that line load: bow = 5 q L^4 / (384 E I). For 0.1 mm of bow (which costs about 7 % squeeze):
- printed 2.4 mm ASA lid edge with a small rim (EI about 7e5 N mm2): span 85 to 95 mm
- 1.5 mm aluminium lid, 20 mm strip (EI about 3.9e5): about 80 mm; the sheet is stiffer than a strip, so this is the low end

So spans stay under 95 mm (longest is 93), which takes 13 screws on a 800 mm perimeter. Six screws (the prompt's target) give 160 mm spans and about 1 mm of bow: it leaks. The screws are inside the seal line, each with a bonded sealing washer, into blind inserts.

Open: the load figure is an estimate; measure the lid gap between screws on the first print with feeler gauges, and dunk-test.
