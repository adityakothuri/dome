"""Print set: every printable part of Dome v53 (A + two slide-on B packs) as an STL already in its print orientation (bed face at z 0,
centred on the origin), plus reports/print_list.md with quantities, orientation, bed contact and overhang summary.

Reads the verified STEPs in step/. Run after the builds:
    .venv/bin/python scripts/export_print_set.py
"""
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_B_v11 import face_nz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "stl" / "print"
X180 = ("x180", lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180))
ASIS = ("as modelled", lambda s: s)

# (file, qty per full system, print orientation, how it lies, supports)
import math
sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_v53 as L52  # noqa: E402

_UNTILT = ("untilt", lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), -L52.BASE_ANGLE))          # wedge plane flat, outer face down
_UNTILT_FLIP = ("untilt+x180", lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), -L52.BASE_ANGLE)
                .rotate(cq.Vector(), cq.Vector(1, 0, 0), 180))                                      # inner face down
_YM90 = ("y-90", lambda s: s.rotate(cq.Vector(), cq.Vector(0, 1, 0), -90))                       # mirrored part
_Y90 = ("y90", lambda s: s.rotate(cq.Vector(), cq.Vector(0, 1, 0), 90))                             # hook on its side
import layout_p1 as LP1  # noqa: E402
_PH = (LP1.STAND["hinge"][0], -9.5 - LP1.D - LP1.STAND["hinge"][1])                                  # plate hinge axis, dish frame
_PLATE_FLAT = ("panel folded", lambda s: s.rotate(cq.Vector(0, *_PH), cq.Vector(1, *_PH), LP1.STAND["phi"][LP1.PROP_TILT] - 180.0))

# (file, qty per full system, print orientation, how it lies, supports)
PARTS = [
    ("step/dome_v53_a_shell.step", 1, X180, "dish side down", "flank steps only (build plate only)"),
    ("step/dome_v53_a_cover.step", 1, _UNTILT, "outer face down", "in the leg pocket and barrel relief (flat 4.5 mm recess, inside A's footprint only)"),
    ("step/dome_v53_adapter.step", 1, ASIS, "base-side face down, latch teeth up", "none"),
    ("step/dome_A_v41_release_key.step", 1, X180, "flat, channel side up", "none"),
    ("step/dome_v53_b_side_r.step", 1, _UNTILT, "open rim down", "inside, under the dish-shaped top skin"),
    ("step/dome_v53_b_side_l.step", 1, _UNTILT, "open rim down", "inside, under the dish-shaped top skin"),
    ("step/dome_v53_b_side_r_lid.step", 1, _UNTILT, "outer face down", "none"),
    ("step/dome_v53_b_side_l_lid.step", 1, _UNTILT, "outer face down", "none"),
    ("step/dome_v53_leg_foot.step", 1, _UNTILT, "outer lip down (TPU 95A)", "none"),
]
# Dome P1 (simple prototype): python export_print_set.py p1
PARTS_P1 = [
    ("step/dome_p1_a_shell.step", 1, X180, "dish side down", "in the two rear-corner connector pockets, under the pocket housings and the Powerpole sleeves (open underside, easy to remove), and the v41 flank-rail steps"),
    ("step/dome_p1_a_cover.step", 1, ASIS, "outer face down", "none"),
    ("step/dome_p1_adapter.step", 1, ASIS, "base-side face down, latch teeth up", "none"),
    ("step/dome_A_v41_release_key.step", 1, X180, "flat, channel side up", "none"),
    ("step/dome_p1_well_cover.step", 1, ASIS, "plate down, lip up", "none"),
    ("step/dome_p1_b_side_r.step", 1, ASIS, "floor down", "under the connector block only (5 mm, build plate only)"),
    ("step/dome_p1_b_side_l.step", 1, ASIS, "floor down", "under the connector block only (5 mm, build plate only)"),
    ("step/dome_p1_b_side_r_lid.step", 1, X180, "dish side down (flat face, countersinks on the bed)", "none"),
    ("step/dome_p1_b_side_l_lid.step", 1, X180, "dish side down (flat face, countersinks on the bed)", "none"),
    ("step/dome_p1_stand_panel.step", 1, _PLATE_FLAT, "kickstand back panel: outer face down", "none"),
    ("step/dome_p1_stand_bar.step", 1, ASIS, "kickstand hinge bar: outer face down", "none"),
]
BOUGHT_P1 = ("Not printed (cut): heat plate, 100 x 72 x 3 aluminium sheet (6061 or similar) from step/dome_p1_heat_plate.step, "
             "four M3 tapped holes, bonded on the cover's inner face with MS polymer; 3.0-3.3 mm insulating gap pad 89 x 46; "
             "four M3 x 3 nylon spacers + M3 x 8 nylon screws for the PCB. "
             "Bought: 3 x LiFePO4 4S2P 26650 bricks 140 x 56 x 65 (field: 97 Wh custom, 8 x 3.8 Ah; "
             "prototype: BatterySpace product 266, 84 Wh, UN38.3 passed); 8 x Anderson Powerpole PP15/45 housings (4 red, 4 black "
             "as 2 pairs on A + 2 on the packs, plus spares) with 30 A or 45 A contacts (not 15 A); 2 x M4 x 30 ISO 4762 socket head screws "
             "(stainless, 3 mm hex key); M3 x 5.7 and M4 x 6 brass heat-set inserts; M3 x 10 ISO 10642 countersunk (cover, 4: the (+-69, -135) and (+-52.7, -187.5) holes), "
             "4 x M3 x 12 ISO 7380 button heads (the four front cover holes, through the kickstand hinge bar); kickstand: 2 x Southco "
             "E6-10-220-50 friction hinges, 8 x M4 x 8 button heads + washers, 8 x M4 x 4 short heat-set inserts; M3 x 8 countersunk (adapter, 4; pack lids, 8), M12 + M16 glands (well cover, Starlink DC + Ethernet); 1.5 mm silicone cord; inline ATO fuse holders (15 A in A, 10 A in each "
             "pack) and a 2-way blade block; 14 AWG silicone wire; a drop of CA to hold each Powerpole pair in its window (TEDx: reversible; pot with epoxy for the field); "
             "8 more M3 x 5.7 inserts for the pack-lid bosses; foam pads to take up brick slack; ports as v53 (M12 vent, M12 gland, 12 mm switch, 12 mm USB-C, RP-SMA).")
ASA = 1.07  # g/cm3


def load(spec):
    path, _, idx = spec.partition("#")
    shape = cq.importers.importStep(str(ROOT / path)).val()
    return shape.Solids()[int(idx)] if idx else shape


def main(which="v53"):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for spec, qty, (_, orient), how, sup in (PARTS_P1 if which == "p1" else PARTS):
        s = orient(load(spec))
        b = s.BoundingBox()
        s = s.translate(cq.Vector(-b.center.x, -b.center.y, -b.zmin))
        b = s.BoundingBox()
        bed = sum(f.Area() for f in s.Faces() if f.BoundingBox().zmax < 0.02)
        over = [f for f in s.Faces() if f.Area() > 0.3 and f.BoundingBox().zmax > 0.05 and -face_nz(f) > np.sin(np.radians(50))]
        name = Path(spec.partition("#")[0]).stem + ("_tray" if "#" in spec else "")
        fname = f"{name}{'_x' + str(qty) if qty > 1 else ''}.stl"
        cq.exporters.export(cq.Workplane().add(s), str(OUT / fname), tolerance=0.02, angularTolerance=0.1)
        rows.append((fname, qty, how, sup, f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}", bed, len(over), s.Volume() / 1000 * ASA))
        print(f"{fname}: {b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}, bed {bed:.0f} mm2, {len(over)} overhang faces")

    if which == "p1":
        write_list(rows, "# Print list: Dome P1 simple prototype (A + two slide-on side packs + kickstand)",
                   "Print the adapter and a short tip section of the A shell first and click them into a real Mini before "
                   "the full shell; then one side pack and check the slide and the Powerpole mate.", BOUGHT_P1,
                   ROOT / "reports" / "print_list_p1.md")
        return
    lines = ["# Print list: Dome v53 adjustable wedge (A + two slide-on side packs)", "",
             "STLs in `stl/print/` are already in print orientation (bed face at z 0). ASA: 0.2 mm layers, 4 walls, "
             "5 top/bottom, 260 / 100 °C, enclosure 60 °C, dried filament (CLAUDE.md 10). Overhangs here are faces steeper "
             "than 50° from vertical: bridges up to 11 mm (pocket roofs, connector windows, screw-seat rings), detail in "
             "`reports/audit_B_v11.md`.", "",
             "Print the adapter and A shell first and trial-fit them on the dish (slide-in, latch) before the packs.", "",
             "| File | Qty | Orientation | Supports | Size mm | Bed contact mm² | Overhang faces | Solid mass g |",
             "|---|---|---|---|---|---|---|---|"]
    for f, q, how, sup, size, bed, n, m in rows:
        lines.append(f"| `{f}` | {q or 'test'} | {how} | {sup} | {size} | {bed:.0f} | {n} | {m:.0f} |")
    lines += ["", "Solid mass is the solid volume at ASA density; at 4 walls / 5 shells / 15 % infill the printed parts weigh "
              "roughly 50 to 80 % of it.", "",
              "Not printed: leg plate (4 mm 6061, laser cut from step/dome_v53_leg_plate.step); heat insert (6061-T6, "
              "machined from step/dome_v53_heat_insert.step, black anodised, 4 x M3 tapped blind, bonded in the cover "
              "with MS polymer); hinge knuckle and the two barrel halves (6061-T6, machined, hard anodised, from "
              "step/dome_v53_hinge_*.step: 36 square dog teeth on the knuckle's left face and the left half's right "
              "face); bought: M6 x 60 A4 socket cap screw, 30 mm knurled M6 thumbwheel (stainless), M6 wave spring, "
              "2 x M4 x 30 A4 cap screws + M4 brass inserts (knuckle), 2 x M4 x 30 A4 (tongue cross bolts), "
              "24 LiFePO4 26650 4.0 Ah cells + 3 printed holders + 3 4S BMS, connectors "
              "(2 plugs + 2 sockets, potted in epoxy), fuses, inserts, screws, 1.5 mm insulating gap pad, 1.5 mm silicone "
              "cord, MS polymer for the pack lids and the insert."]
    (ROOT / "reports" / "print_list.md").write_text("\n".join(lines) + "\n")
    print("wrote reports/print_list.md")


def write_list(rows, title, first, bought, path):
    lines = [title, "", "STLs in `stl/print/` are already in print orientation (bed face at z 0). ASA: 0.2 mm layers, 4 walls, "
             "5 top/bottom, 260 / 100 °C, enclosure 60 °C, dried filament (CLAUDE.md 10). Overhangs are faces steeper than "
             "50° from vertical (bridges over insert holes, windows and pockets).", "", first, "",
             "| File | Qty | Orientation | Supports | Size mm | Bed contact mm² | Overhang faces | Solid mass g |",
             "|---|---|---|---|---|---|---|---|"]
    for f, q, how, sup, size, bed, n, m in rows:
        lines.append(f"| `{f}` | {q} | {how} | {sup} | {size} | {bed:.0f} | {n} | {m:.0f} |")
    lines += ["", "Solid mass is the solid volume at ASA density; at 4 walls / 5 shells / 15 % infill the printed parts weigh "
              "roughly 50 to 80 % of it.", "", bought]
    path.write_text("\n".join(lines) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main(*sys.argv[1:2])
