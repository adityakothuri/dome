"""U101 (BQ25756, RRV VQFN-36) exposed-pad thermal vias to the In1 GND plane (kipython).
Use: kipython scripts/u101_thermal_vias.py ABS_BOARD [--write]
Pattern from state/datasheets/bq25756.md (p.81 example land pattern, 16 vias): across the 3.6 mm pad direction
+/-0.615 and +/-1.55 mm; along the 4.6 mm direction rows at 0 and +/-1.16 mm (four vias each) and +/-2.05 mm (the
two inner columns only). Datasheet drill 0.2 mm; this board's rules (min drill 0.3, annular 0.25, D-031 2 oz) give
0.85 / 0.3 mm vias: 0.89 mm row pitch keeps 0.59 mm hole to hole (>= 0.5). Net GND (pad 37 is PGND, p.5).
Datasheet p.81 note 5: vias under paste filled, plugged or tented -> order with via plugging / tenting (cost it).
The pad's long axis is found from its board bounding box, so the pattern follows the footprint rotation."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
u = b.FindFootprintByReference("U101")
ep = [p for p in u.Pads() if p.GetNumber() == "37"][0]
bb = ep.GetBoundingBox(); c = ep.GetPosition()
long_x = bb.GetWidth() > bb.GetHeight()
across = [-1.55, -0.615, 0.615, 1.55]
pts = [(a, r) for r in (0.0, 1.16, -1.16) for a in across] + [(a, r) for r in (2.05, -2.05) for a in (-0.615, 0.615)]
have = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and ep.HitTest(t.GetPosition())]
print("existing vias in pad", len(have), "pad bbox mm", round(bb.GetWidth() / 1e6, 2), round(bb.GetHeight() / 1e6, 2))
n = 0
for a, r in pts:
    dx, dy = (r, a) if long_x else (a, r)
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(int(c.x + dx * 1e6), int(c.y + dy * 1e6)))
    v.SetWidth(int(0.85e6)); v.SetDrill(int(0.3e6)); v.SetNet(ep.GetNet()); v.SetLocked(True); b.Add(v); n += 1
print("added", n, "vias, net", ep.GetNetname())
if "--write" in sys.argv:
    b.Save(sys.argv[1])
