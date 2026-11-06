"""Dome P1 rev10 assemblies and print set.

  step/rev10/Dome_P1_rev10_full_assembly.step   standing on the kickstand at PROP_TILT, ground at Z 0 (same pose as rev9's
                                                Dome_P1_rev9_full_assembly.step), every printed part + bought parts with
                                                connector bodies + reserved zones (GV-5, WiFi) as reference solids
  step/rev10/dome_p1r10_assembly.step           the same in the dish frame
  stl/print/rev10/*.stl                         every printed part in print orientation (bed face at z 0)
  reports/rev10/print_list_rev10.md             quantities, orientation, supports, size, bed contact, overhangs, mass

Run after build_rev10_cq.py: .venv/bin/python scripts/assemble_rev10.py
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev10_layout as R      # noqa: E402
import rev10_parts as RP      # noqa: E402
import layout_p1 as L         # noqa: E402
import export_print_set as EP  # noqa: E402
from assemble_v52 import colour  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ST10 = ROOT / "step" / "rev10"
PARTS = [("a_shell", 0.12), ("a_cover", 0.16), ("adapter", 0.10), ("heat_plate", (0.62, 0.64, 0.67)), ("well_cover", 0.14),
         ("sensor_box", (0.48, 0.27, 0.72)), ("b_side_r", 0.20), ("b_side_r_lid", 0.24), ("b_side_l", 0.20), ("b_side_l_lid", 0.24),
         ("stand_panel", 0.16), ("stand_bar", 0.16)]
RESERVED = ("GV-5-MOD MPPT (reserved)", "USB WiFi adapter (optional)")


def build(name, place):
    shapes = {n: cq.importers.importStep(str(ST10 / f"dome_p1r10_{n}.step")).val() for n, _ in PARTS}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    asm = cq.Assembly(name=name)
    asm.add(cq.Workplane().add(place(dish)), name="starlink_mini", color=cq.Color(0.86, 0.86, 0.86))
    for n, c in PARTS:
        asm.add(cq.Workplane().add(place(shapes[n])), name=n, color=colour(c))
    sub = cq.Assembly(name="contents")
    for n, (s, g, c) in RP.bought().items():
        if n == "GV-5-MOD (reserved)":
            continue
        sub.add(cq.Workplane().add(place(s)), name=n.replace(" ", "_").replace(":", "").replace("(", "").replace(")", "").replace(",", ""), color=cq.Color(*c))
    asm.add(sub, name="contents")
    res = cq.Assembly(name="reserved")
    Z = RP.zones()
    for n in RESERVED:
        res.add(cq.Workplane().add(place(Z[n][0])), name=n.split(" (")[0].replace(" ", "_").replace("-", "_"), color=cq.Color(0.48, 0.27, 0.72, 0.35))
    asm.add(res, name="reserved")
    out = ST10 / f"{name}.step"
    asm.save(str(out))
    print("wrote", out)


def print_set():
    X180 = EP.X180
    plate = EP._PLATE_FLAT
    flip = ("x180", lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180))
    parts = [
        ("step/rev10/dome_p1r10_a_shell.step", 1, X180, "dish side down", "in the two rear-corner connector pockets, under the pocket housings and the Powerpole sleeves, and the v41 flank-rail steps (as rev9)"),
        ("step/rev10/dome_p1r10_a_cover.step", 1, EP.ASIS, "outer face down", "none"),
        ("step/rev10/dome_p1r10_adapter.step", 1, EP.ASIS, "base-side face down, latch teeth up", "none"),
        ("step/dome_A_v41_release_key.step", 1, X180, "flat, channel side up", "none"),
        ("step/rev10/dome_p1r10_well_cover.step", 1, EP.ASIS, "plate down, lip up", "none"),
        ("step/rev10/dome_p1r10_sensor_box.step", 1, flip, "roof down, open rim and flange up (NEW)", "none"),
        ("step/rev10/dome_p1r10_b_side_r.step", 1, EP.ASIS, "floor down", "under the connector block only (5 mm, build plate only)"),
        ("step/rev10/dome_p1r10_b_side_l.step", 1, EP.ASIS, "floor down", "under the connector block only (5 mm, build plate only)"),
        ("step/rev10/dome_p1r10_b_side_r_lid.step", 1, X180, "dish side down", "none"),
        ("step/rev10/dome_p1r10_b_side_l_lid.step", 1, X180, "dish side down", "none"),
        ("step/rev10/dome_p1r10_stand_panel.step", 1, plate, "kickstand back panel: outer face down", "none"),
        ("step/rev10/dome_p1r10_stand_bar.step", 1, EP.ASIS, "hinge bar: outer face down", "none"),
    ]
    EP.OUT = ROOT / "stl" / "print" / "rev10"
    EP.PARTS_P1 = parts
    bought = ("Not printed (cut): heat plate, 124 x 72 x 3 aluminium sheet from step/rev10/dome_p1r10_heat_plate.step, deburred, no holes "
              "for TEDx, bonded on the cover's inner face with MS polymer. Everything bought is in reports/rev10/BOM.md.")
    orig = EP.write_list

    def wl(rows, title, first, _bought, path):
        orig(rows, "# Print list: Dome P1 rev10 (A + two slide-on side packs + kickstand)",
             "Changed from rev9: a_cover, stand_bar, and the new sensor_box. Every other part is identical to rev9: if you already printed those, keep them.",
             bought, ROOT / "reports" / "rev10" / "print_list_rev10.md")
    EP.write_list = wl
    EP.main("p1")


def main():
    build("dome_p1r10_assembly", lambda s: s)
    z0 = -9.5 - L.D
    th = L.PROP_TILT
    build("Dome_P1_rev10_full_assembly", lambda s: s.rotate(cq.Vector(0, L.Y_TAIL, z0), cq.Vector(1, L.Y_TAIL, z0), th).translate(cq.Vector(0, -L.Y_TAIL, -z0)))
    print_set()


if __name__ == "__main__":
    main()
