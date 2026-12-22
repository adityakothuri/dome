"""Repair plate for a stripped hinge hole in A's ear (17 Nov, Adi: an M4 insert forced into the 4.5 mm pad hole fell through).
An M4 x 30 goes down through the hinge leaf, the pad and the damaged hole; this plate sits under the ear's ceiling and holds an
M4 nut, so the screw clamps the leaf against the plate and the hole's size no longer matters. The plate is 11.7 x 18 x 5:
its short side lies 0.3 mm from the ear's outer wall, so it cannot turn while the screw is tightened.
Run: .venv/bin/python scripts/tedx_ear_repair.py -> stl/print/tedx/tedx_ear_repair_plate.stl, print_tedx_P1P/00j_ear_repair_plate.gcode.3mf (2 plates)"""
import shutil, subprocess, sys
from pathlib import Path
import cadquery as cq
import trimesh
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tedx_print_audit as TA
P = TA.PRESETS
T, REC = 5.0, 2.6                      # plate thickness, nut recess (M4 nut 3.2 tall stands 0.6 proud)
plate = (cq.Workplane("XY").box(11.7, 18.0, T, centered=(False, True, False)).translate((-8.0, 0, 0))   # hole 3.7 from the wall-side edge
         .faces(">Z").workplane(origin=(0, 0, T)).hole(4.4)
         .faces(">Z").workplane(origin=(0, 0, T)).polygon(6, 7.3 / 0.866).cutBlind(-REC)                 # 7.3 across flats
         .edges("|Z").chamfer(0.6))
assert plate.val().isValid() and len(plate.solids().vals()) == 1
cq.exporters.export(plate, str(TA.STL / "_ear_plate_one.stl"), tolerance=0.01, angularTolerance=0.1)
m = trimesh.load(TA.STL / "_ear_plate_one.stl")
m2 = m.copy(); m2.apply_translation([0, 24, 0])
both = trimesh.util.concatenate([m, m2])
both.export(TA.STL / "tedx_ear_repair_plate.stl")
(TA.STL / "_ear_plate_one.stl").unlink()
print("one plate", m.extents.round(2).tolist(), "watertight", m.is_watertight)
o = TA.OUT / "ear_repair_plate_bed"; o.mkdir(parents=True, exist_ok=True)
r = subprocess.run([TA.ORCA, "--load-settings", f"{P / 'printer.json'};{P / 'petg_plain.json'}", "--load-filaments", str(P / "filament-1.json"),
                    "--arrange", "1", "--slice", "0", "--min-save", "--outputdir", str(o), "--export-3mf", "ear_repair_plate.gcode.3mf",
                    str(TA.STL / "tedx_ear_repair_plate.stl")], capture_output=True, text=True, timeout=900)
(o / "orca.log").write_text(r.stdout + r.stderr)
for folder in (TA.PLATES, TA.ROOT / "print_tedx_P1P_fast_0.20"):
    shutil.copy(o / "ear_repair_plate.gcode.3mf", folder / "00j_ear_repair_plate.gcode.3mf")
print("00j", TA.parse_gcode(o / "plate_1.gcode"))
