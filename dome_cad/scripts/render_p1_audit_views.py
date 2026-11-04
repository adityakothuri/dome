"""Views for the Dome P1 pre-handoff audit (reports/p1_audit/img/). Each one answers one question. Flat-shaded B-rep
tessellations in VTK (render_p1_views' renderer), not photoreal renders.

  rail_section    Does the dovetail lip engage its groove, with clearance, when the pack is home?   (cut at y -100)
  link_section    Do the Powerpole halves meet coaxially with the block on its stop?                (cut at the link's x)
  exploded        What goes in, in what order, along which axis?
  plan_zones      Is every bought part inside its reserved box, clear of the others?                (underside, cover off)
  side_cog        Where is the centre of mass at 35 deg, and how far is it from the tail edge and the feet?

Run after build_p1_cq.py and audit_p1_extra.py:  .venv/bin/python scripts/render_p1_audit_views.py [view ...]
"""
import json
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_p1 as L        # noqa: E402
import render_p1_views as R  # noqa: E402
from assemble_p1 import contents  # noqa: E402
from audit_p1 import B_zones  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
R.IMG = ROOT / "reports" / "p1_audit" / "img"
A_PARTS = ("a_shell", "a_cover", "adapter", "heat_plate", "well_cover")


def slab_cut(shape, axis, at, t=0.6, x0=-400.0):
    """Thin slice of shape at axis = at (dish frame), for a section view. The dish is cut on its right half only (x0 0):
    OCC booleans on the left half of the Starlink STEP fail (CLAUDE.md 5)."""
    if axis == "y":
        b = cq.Solid.makeBox(400 - x0, t, 400, cq.Vector(x0, at - t / 2, -300))
    else:
        b = cq.Solid.makeBox(t, 800, 400, cq.Vector(at - t / 2, -500, -300))
    try:
        return shape.intersect(b)
    except Exception:
        return None


def section(name, axis, at, focal, direction, up, labels, zoom):
    v = R.View(1800, 1300)
    parts = [(n, c) for n, c in R.SYSTEM if not n.startswith("stand")]
    for n, c in parts:
        s = slab_cut(R.part(n), axis, at)
        if s is not None and s.Volume() > 1e-3:
            v.add(s, c, edges=True)
    for n, s, c in contents():
        if n.startswith("powerpole"):
            s2 = slab_cut(s, axis, at)
            if s2 is not None and s2.Volume() > 1e-3:
                v.add(s2, R.RED)
    d = slab_cut(R.dish(), axis, at, t=0.6, x0=0.0)
    if d is not None:
        v.add(d, R.DISH, edges=False)
    for t, p in labels:
        v.label(t, p)
    v.camera(focal, direction, up=up, zoom=zoom)
    v.save(name, margin=620)


def rail_section():
    y = -100.0
    z_rail = -9.5 - (L.D - L.RAIL["u"])
    section("rail_section", "y", y, (L.A_X + 20, y, -9.5 - L.D / 2), (0, -1, 0), (0, 0, -1),
            [(f"Dovetail lip (pack) in A's groove, {L.RAIL['cl']} mm clearance per face", (L.A_X - 1.5, y, z_rail)),
             ("A's side wall, 5 mm along the rail band", (L.A_X - 3.0, y, -9.5 - 10)),
             ("Side pack wall 1.6 mm, brick upright inside", (L.X_OUT - 0.8, y, -9.5 - L.D / 2)),
             ("Starlink Mini (section)", (100.0, y, -9.0)),
             ("A's underside cover", (40.0, y, -9.5 - L.D + 1.5))], zoom=2.3)


def link_section():
    x = L.CONN["x"]
    section("link_section", "x", x, (x, L.Y_TAIL + 25, -9.5 - L.D + 20), (1, 0, 0), (0, 0, -1),
            [("Pack's Powerpole pair in its block", (x, L.Y_TAIL + L.PP_B["s"][0] + 6, -9.5 - L.D + L.CONN["n"])),
             ("A's Powerpole pair, potted behind the pocket end face", (x, L.Y_TAIL + L.PP_A["s"][1] - 6, -9.5 - L.D + L.CONN["n"])),
             ("Block front face on the pocket end face (the stop)", (x, L.Y_TAIL + L.CONN["s_face"], -9.5 - L.D + 33)),
             ("Rear face: flat, no flange", (x, L.Y_TAIL, -9.5 - L.D + 8)),
             ("M4 pack screw axis above the housings", (x, L.Y_TAIL + 15, -9.5 - L.D + L.THUMB["n"]))], zoom=2.4)


def exploded():
    R.exploded()


def plan_zones():
    v = R.View(1900, 1500)
    v.add(R.part("a_shell"), R.PRINTED, opacity=0.15, edges=False)
    z = B_zones()
    cols = [R.BLUE, R.GREEN, (0.55, 0.8, 0.55), R.ORANGE, (0.95, 0.7, 0.4), (0.8, 0.5, 0.2), (0.9, 0.85, 0.6), (0.9, 0.85, 0.6),
            (0.9, 0.85, 0.6), R.METAL, R.YELLOW, R.RED, R.PURPLE, (0.2, 0.75, 0.8), (0.2, 0.75, 0.8), (0.1, 0.55, 0.65), (0.1, 0.55, 0.65)]
    short = {"A brick": "A's brick 140 x 65 x 56", "Pi stack": "Pi 5 stack 90 x 62 x 40", "Pi plug room": "Pi plug room",
             "PCB + 14 mm parts": "PCB 94 x 66, 14 mm parts", "heat plate": "Heat plate 100 x 72 x 3",
             "B-bus fuse block (2 x 10 A)": "2 x 10 A pack fuses", "inline 15 A battery fuse": "15 A fuse (A's brick)",
             "sensor breakout (BME688 + SHTC3)": "Sensor breakout", "J101 plug room (battery A + B-bus)": "J101 plug room",
             "J301 plug room (PV)": "J301 plug room (PV)", "front plug room (J401, J504, J501, J502)": "Front plug room (Starlink, Pi link)",
             "harness channel R": "Harness channel (rev 5)", "harness channel L": "Harness channel (rev 5)",
             "harness riser L": "Harness riser behind the brick (rev 5)"}
    for (zn, s), c in zip(z.items(), cols):
        sd = R.to_d(s)
        v.add(sd, c, opacity=0.55 if zn in ("A brick", "heat plate") else 0.9)
        if zn in short:
            bb = sd.BoundingBox()
            v.label(short[zn], (bb.center.x, bb.center.y, bb.zmin))
    for x, y in L.PI_HOLES:
        v.add(cq.Solid.makeCylinder(3.0, 3.0, cq.Vector(x, y, -9.5 - 4.0)), (0.1, 0.1, 0.1))
    v.label("Pi posts on the 58 x 49 pattern (rev 5)", (L.PI_HOLES[2][0], L.PI_HOLES[2][1], -9.5 - 4.0))
    v.camera((0, -120, -60), (0, 0, -1), up=(0, 1, 0), zoom=1.15)   # from the underside, cover off: dish x is mirrored
    v.save("plan_zones", margin=600)


def side_cog():
    nums = json.loads((ROOT / "reports" / "p1_audit" / "extra_numbers.json").read_text())
    st = nums["stability"][f"{L.PROP_TILT:.0f}/both packs"]
    xc, sc, dc = st["cg"]
    sf = st["s_feet"]
    v = R.View(1900, 1300)
    g = lambda s: R.ground(s)  # noqa: E731
    v.add(g(R.dish()), R.DISH, tol=0.4)
    for n, c in R.SYSTEM:
        v.add(g(R.part(n)), c)
    floor = cq.Solid.makeBox(600, 700, 2, cq.Vector(-300, -200, -2.0))
    v.add(floor, (0.9, 0.92, 0.94), edges=False)
    # the ground frame of render_p1_views.ground puts the tail edge on the x axis at y 0, z 0; check the feet's side
    plate = g(R.part("stand_panel"))
    foot_y = plate.BoundingBox().ymax - L.STAND["edge_r"]
    sgn = 1.0 if foot_y > 0 else -1.0
    cog = cq.Solid.makeSphere(9.0, cq.Vector(xc + 160, sgn * sc, dc))
    v.add(cog, R.RED, edges=False)
    v.add(cq.Solid.makeCylinder(1.2, dc, cq.Vector(160 + xc, sgn * sc, 0)), R.RED, edges=False)
    for yy in (0.0, sgn * sf):
        v.add(cq.Solid.makeSphere(6.0, cq.Vector(160, yy, 0)), R.BLUE, edges=False)
    a = st["angles"]
    v.label(f"Centre of mass ({st['mass_kg']:.2f} kg): {dc:.0f} mm up, {sc:.0f} mm in front of the tail edge", (160 + xc, sgn * sc, dc))
    v.label(f"Tail edge contact: tips backward at {a['backward']:.0f} deg", (160, 0, 0))
    v.label(f"Panel edge, {sf:.0f} mm from the tail edge: tips forward at {a['forward']:.0f} deg", (160, sgn * sf, 0))
    v.camera((0, sgn * 120, 110), (1, 0, 0), up=(0, 0, 1), zoom=1.0)
    v.save("side_cog", margin=640)
    return foot_y


VIEWS = dict(rail_section=rail_section, link_section=link_section, exploded=exploded, plan_zones=plan_zones, side_cog=side_cog)

if __name__ == "__main__":
    for k in sys.argv[1:] or VIEWS:
        VIEWS[k]()
