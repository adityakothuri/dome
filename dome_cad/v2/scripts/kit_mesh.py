"""Meshes of every kit part (and the dish) for rendering: v2/out/step/kit/*.step -> v2/out/mesh/*.stl, true dish frame, mm."""
import json
import sys
from pathlib import Path
import cadquery as cq

V2 = Path(__file__).resolve().parents[1]
import os
NAME = os.environ.get("KIT", "kit")
KIT, OUT = V2 / "out" / "step" / NAME, V2 / "out" / ("mesh" if NAME == "kit" else f"mesh_{NAME}")
OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.stl"):
    if old.name != "dish.stl" and "--dish-only" not in sys.argv:
        old.unlink()
man = json.loads((KIT / "manifest.json").read_text())
for k in (man if "--dish-only" not in sys.argv else []):
    s = cq.importers.importStep(str(KIT / f"{k}.step")).val()
    s.exportStl(str(OUT / f"{k}.stl"), 0.03, 0.15)
if NAME == "kit" and ("--no-dish" not in sys.argv or not (OUT / "dish.stl").exists()):
    d = cq.importers.importStep(str(V2.parent / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    d.exportStl(str(OUT / "dish.stl"), 0.08, 0.2)
print(len(list(OUT.glob("*.stl"))), "meshes")
