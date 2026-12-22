"""Solder jig for the dock's two Maxnetic halves (Adi, 16 Dec 2026: the connector as easy as possible). A block with one pocket: the spring
half (878-22-006) or the target (879-20-006) lies in it face down, solder cups up, held square while the six leads are soldered.
A "+" is cut at one end and a "-" at the other: the end with the paint dot (the LID end, see kit_refine.json dock.pin_map) goes at "+".
Run from dome_cad/: .venv/bin/python v2/scripts/dock_jig.py  ->  v2/out/step/tools/dock_solder_jig.step / .stl"""
import cadquery as cq
V = cq.Vector
box = lambda x0, x1, y0, y1, z0, z1: cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
BODY = (38.0, 8.0)             # both halves: 38 x 8 body
BOSS = (24.0, 6.0, 5.45)       # spring half: boss 3.16 + pins 2.29 proud of its face
CL = 0.25
H = 12.0
j = box(-32, 32, -14, 14, 0, H)
j = j.cut(box(-BODY[0] / 2 - CL, BODY[0] / 2 + CL, -BODY[1] / 2 - CL, BODY[1] / 2 + CL, H - 3.0, H + 1))          # body sunk 3.0
j = j.cut(box(-BOSS[0] / 2 - 0.5, BOSS[0] / 2 + 0.5, -BOSS[1] / 2 - 0.4, BOSS[1] / 2 + 0.4, H - 3.0 - BOSS[2] - 1.0, H))   # boss and pins, 1 mm spare
for x in (-24.0, 24.0):                                                                                    # finger notches to lift the part out
    j = j.cut(box(x - 3.0, x + 3.0, -14.1, 14.1, H - 3.0, H + 1).cut(box(-BODY[0] / 2 - CL, BODY[0] / 2 + CL, -BODY[1] / 2 - CL, BODY[1] / 2 + CL, 0, H + 1)))
j = j.cut(box(24.0, 30.0, 8.5, 9.7, H - 0.6, H + 1)).cut(box(26.4, 27.6, 6.1, 12.1, H - 0.6, H + 1))       # "+"
j = j.cut(box(-30.0, -24.0, 8.5, 9.7, H - 0.6, H + 1))                                                       # "-"
for i in range(6):                                                                                         # a tick beside each cup, 4 mm apart
    j = j.cut(box(-10 + 4 * i - 0.4, -10 + 4 * i + 0.4, -9.5, -6.5, H - 0.6, H + 1))
j = j.clean()
assert len(j.Solids()) == 1 and j.isValid()
cq.exporters.export(cq.Workplane(obj=j), "v2/out/step/tools/dock_solder_jig.step")
cq.exporters.export(cq.Workplane(obj=j), "v2/out/step/tools/dock_solder_jig.stl", tolerance=0.02, angularTolerance=0.1)
print("dock_solder_jig:", round(j.Volume() / 1000, 1), "cm3, 64 x 28 x 12, prints as drawn (pocket up), no supports")
