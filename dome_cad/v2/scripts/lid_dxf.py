"""A's aluminium lid as a laser-cutting file (17 Dec 2026). Run from dome_cad/ after kit.py: DOME_KIT=kitF .venv/bin/python v2/scripts/lid_dxf.py
Writes v2/out/laser/A_lid_2mm_5052.dxf (mm, 1:1): the lid's full outline and every through hole, taken from the face that sits on the
gasket (the largest face, before the back edge's chamfer and the countersinks). Also prints the hole table for the order notes and writes
a print STL of the same lid (v2/out/print_kitF/A_lid_bench.stl, outer face down) for bench work before the metal lid arrives."""
from __future__ import annotations

import json
import os
from pathlib import Path

import cadquery as cq

V2 = Path(__file__).resolve().parents[1]
KIT = os.environ.get("DOME_KIT", "kitF")
lid = cq.importers.importStep(str(V2 / "out" / "step" / KIT / "A_lid.step")).val()
bb = lid.BoundingBox()
faces = [f for f in lid.Faces() if f.geomType() == "PLANE" and abs(abs(f.normalAt().z) - 1) < 1e-6]
inner = max((f for f in faces if abs(f.Center().z - bb.zmax) < 0.05), key=lambda f: f.Area())      # dish frame: +z is toward the dish, so zmax is the lid's inside face
wp = cq.Workplane("XY").add(inner.translate(cq.Vector(0, 0, -inner.Center().z)))
out = V2 / "out" / "laser"; out.mkdir(parents=True, exist_ok=True)
cq.exporters.exportDXF(wp.wires().toPending(), str(out / "A_lid_2mm_5052.dxf"))
holes = []
for w in inner.innerWires():
    es = w.Edges()
    b = w.BoundingBox()
    kind = "round" if all(e.geomType() == "CIRCLE" for e in es) and abs(b.xlen - b.ylen) < 0.01 else "shape"
    holes.append(dict(kind=kind, x=round((b.xmin + b.xmax) / 2, 2), y=round((b.ymin + b.ymax) / 2, 2), dia=round(b.xlen, 2) if kind == "round" else None,
                      size=None if kind == "round" else [round(b.xlen, 2), round(b.ylen, 2)]))
ob = inner.outerWire().BoundingBox()
info = dict(outline=[round(ob.xlen, 2), round(ob.ylen, 2)], thickness=round(bb.zlen, 2), holes=holes, area_cm2=round(inner.Area() / 100, 1), mass_g_5052=round(lid.Volume() * 2.68 / 1000, 0))
(V2 / "state" / f"lid_laser_{KIT}.json").write_text(json.dumps(info, indent=1))
print(json.dumps(info))
p = lid.translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))            # outer face (zmin) on the bed
cq.exporters.export(cq.Workplane(obj=p), str(V2 / "out" / f"print_{KIT}" / "A_lid_bench.stl"), tolerance=0.02, angularTolerance=0.15)
