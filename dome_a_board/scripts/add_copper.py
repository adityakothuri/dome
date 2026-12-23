"""Add hand-drawn tracks / vias from a JSON list (kipython). Use: kipython scripts/add_copper.py ABS_BOARD ITEMS.json [--write]
ITEMS = [{"net": "...", "layer": "F.Cu", "width": 0.2, "pts": [[x,y],...]} | {"net": "...", "via": [x,y], "size": [0.85,0.3]}]
Items are locked. KiCad DRC (kicad-cli) is the judge; nothing is checked here. Board loaded from the project only."""
import json, sys, pcbnew
path, items = sys.argv[1], json.load(open(sys.argv[2]))
b = pcbnew.LoadBoard(path)
L = {b.GetLayerName(l): l for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)}
P = lambda p: pcbnew.VECTOR2I(int(round(p[0] * 1e6)), int(round(p[1] * 1e6)))
n = 0
for it in items:
    net = b.FindNet(it["net"])
    assert net is not None, it["net"]
    if "via" in it:
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(it["via"])); d, h = it.get("size", [0.85, 0.3])
        v.SetWidth(int(d * 1e6)); v.SetDrill(int(h * 1e6)); v.SetNet(net); v.SetLocked(True); b.Add(v); n += 1
        continue
    for a, c in zip(it["pts"], it["pts"][1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(a)); t.SetEnd(P(c)); t.SetWidth(int(it["width"] * 1e6))
        t.SetLayer(L[it["layer"]]); t.SetNet(net); t.SetLocked(True); b.Add(t); n += 1
print("added", n)
if "--write" in sys.argv:
    b.Save(path)
