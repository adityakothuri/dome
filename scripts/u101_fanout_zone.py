"""D-088 A: add the U101 fan-out rule area (kipython). Use: kipython scripts/u101_fanout_zone.py ABS_BOARD [--margin 1.5]
A copper rule area named U101_FANOUT (no keep-outs, all copper layers) = U101's F.Courtyard bounding box + margin.
The matching DRU rule 'D-088 U101 fan-out zone' (dome-a-core.kicad_dru) uses it with A/B.intersectsArea().
Idempotent: an existing U101_FANOUT area is replaced. Board loaded from and saved to the project path only."""
import sys, pcbnew
path = sys.argv[1]
m = float(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 1.5
b = pcbnew.LoadBoard(path)
for z in list(b.Zones()):
    if z.GetIsRuleArea() and z.GetZoneName() == "U101_FANOUT":
        b.Remove(z)
u = b.FindFootprintByReference("U101")
bb = u.GetCourtyard(pcbnew.F_CrtYd).BBox()
x0, y0 = bb.GetLeft() - int(m * 1e6), bb.GetTop() - int(m * 1e6)
x1, y1 = bb.GetRight() + int(m * 1e6), bb.GetBottom() + int(m * 1e6)
z = pcbnew.ZONE(b)
z.SetIsRuleArea(True)
z.SetZoneName("U101_FANOUT")
ls = pcbnew.LSET()
for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
    ls.AddLayer(l)
z.SetLayerSet(ls)
for f in ("SetDoNotAllowTracks", "SetDoNotAllowVias", "SetDoNotAllowPads", "SetDoNotAllowFootprints", "SetDoNotAllowZoneFills"):
    getattr(z, f)(False)
o = z.Outline()
o.NewOutline()
for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
    o.Append(x, y)
b.Add(z)
b.Save(path)
print("U101_FANOUT", [round(v / 1e6, 3) for v in (x0, y0, x1, y1)])
