"""Concept CAD for Dome v53 (30 Oct 2026): v52's adjustable wedge, with A sized for everything it holds and two side
packs that slide on from the back along rails. Simple massing plus fit checks, for approval before detailing.

What changed from v52, and why (Adi, 30 Oct: "A needs to be big enough to hold everything it needs to hold ... the
battery packs have to slide on the sides"; A holds one bought 99 Wh pack, 142 x 85 x 25):
  * A is 156 wide (+-78) from y -68 back to its tail, not a 112 spine plus a full-width strip. The 99 Wh pack stands
    across A's tail; the Pi stack, PCB, fuse block and harness have real room.
  * Nothing sits behind the side packs, so each pack slides on from the back along a rail on A's side wall, the last
    30 mm under the dish, and clicks home. Spring contacts on A's wall wipe onto gold pads on the pack's inner face.
  * B3 is dropped (two packs + A's own pack = 3 x 99 Wh).

Frames: dish frame (x across, +y to the dish top edge, +z sky); h = -9.5 - z (depth below A's adapter plate).
Run: .venv/bin/python scripts/concept_v53.py  -> step/concept/dome_v53_concept*.step, reports/concept_v53.md
"""
import math
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "step" / "concept"

# ---- wedge (as v52 rev 3) ----
Y_THIN, Y_THICK, Z_TOP = -2.0, -149.5, -6.6
D_THIN, D_THICK = 62.0, 96.0
SLOPE = (D_THICK - D_THIN) / (Y_THIN - Y_THICK)
BASE_ANGLE = math.degrees(math.atan(SLOPE))


def z_under(y):
    return Z_TOP - (D_THIN + (Y_THIN - y) * SLOPE)


def h_under(y):
    return -9.5 - z_under(y)


# ---- plan ----
A_X = 78.0                      # A's half width from y Y_FULL back
Y_TAIL = -192.5                 # A's and the packs' back face
TIP = [(-43.5, -2.0), (43.5, -2.0)]
Y_FULL = -2.0 - (A_X - 43.5) * 147.0 / 76.5          # where the v41 trapezoid reaches +-78
GAP, X_OUT = 1.0, 127.0
PACK_Y = (Y_TAIL, -46.5)
SLIDE = 105.0                   # the pack runs under the dish for this much of its slide (front end from the dish edge home)
WALL, TOP_FLOOR, COVER_T = 2.0, 2.0, 3.0

# ---- A's contents (dish x, y; h measured down from A's adapter plate) ----
PCB = dict(x=(-47.0, 47.0), y=(-133.0, -67.0), base=5.5 + COVER_T, t=1.6, parts=14.0)
PI = dict(x=(-48.0, 40.0), y=(-130.5, -74.5), h=(4.0, 40.0), plug=(40.0, 54.0))
BRICK = dict(x=(-71.0, 71.0), y=(-171.0, -146.0), h=(3.0, 88.0))
FUSE = dict(x=(54.0, 76.0), y=(-130.0, -108.0), h=(10.0, 70.0))
HARNESS = dict(x=(-76.0, 76.0), y=(-146.0, -133.0), h=(40.0, 78.0))
PORTS = [dict(name=n, x=x, h=60.0, r=6.0, body=18.0) for n, x in
         (("power switch", -60.0), ("PV gland", -30.0), ("breather", 0.0), ("AudioMoth USB-C", 30.0), ("RP-SMA", 60.0))]
LEG = dict(hinge_y=-30.0, l=108.0, w=90.0, t=4.0, pocket=4.5)
CELL = dict(d=21.2, l=70.2, slot=22.2, slotl=71.3, layer=22.6)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def hbox(x0, x1, y0, y1, h0, h1):
    return box(x0, x1, y0, y1, -9.5 - h1, -9.5 - h0)


def under_cut(shape, y0, y1, inset=0.0):
    """Keep the part of shape above the underside plane (minus inset)."""
    prof = [(y0 - 5, z_under(y0 - 5) + inset), (y1 + 5, z_under(y1 + 5) + inset), (y1 + 5, 100), (y0 - 5, 100)]
    keep = cq.Workplane("YZ", origin=(-200, 0, 0)).polyline(prof).close().extrude(400).val()
    return shape.intersect(keep)


def a_plan():
    return [TIP[0], TIP[1], (A_X, Y_FULL), (A_X, Y_TAIL), (-A_X, Y_TAIL), (-A_X, Y_FULL)]


def prism(pts, z0, z1, r=0.0):
    w = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)
    if r:
        w = w.edges("|Z").fillet(r)
    return w.val()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
    rows = []

    def check(ok, what, detail):
        rows.append(f"| {what} | {'pass' if ok else '**FAIL**'} | {detail} |")
        print(("ok   " if ok else "FAIL ") + what + ": " + detail)

    # ---- A: wedge body cut by the dish (0.5 clearance), and its usable interior ----
    half = box(0, 200, -300, 200, -300, 300)
    dish_r = dish.intersect(half)                                   # OCC fails on the STEP's left half: mirror the right
    dish_s = dish_r.fuse(dish_r.mirror("YZ"))
    a = under_cut(prism(a_plan(), -150, Z_TOP, r=6.0), Y_TAIL, Y_THIN).intersect(half)
    a = max(a.cut(dish_r.translate(cq.Vector(0, 0, -0.5))).Solids(), key=lambda s: s.Volume())
    a = a.fuse(a.mirror("YZ")).clean()
    dish = dish_s
    inner = [(p[0] * (1 - 2 * WALL / abs(p[0])) if abs(p[0]) > 0 else 0, p[1]) for p in a_plan()]
    inner = [(-41.5, -4.0), (41.5, -4.0), (A_X - WALL, Y_FULL), (A_X - WALL, Y_TAIL + WALL), (-A_X + WALL, Y_TAIL + WALL),
             (-A_X + WALL, Y_FULL)]
    cav = under_cut(prism(inner, -200, -9.5 - TOP_FLOOR), Y_TAIL, Y_THIN, inset=COVER_T)
    cav = cav.cut(hbox(-100, 100, -62.0, 10, -20, 24.0))                       # v41 dish interface in the tip, h < 24
    cav = cav.cut(under_cut(box(-48.5, 48.5, -146, -27, -200, 0), -146, -27, inset=0).cut(
        under_cut(box(-48.5, 48.5, -146, -27, -200, 0), -146, -27, inset=LEG["pocket"] + 2.0)))   # leg pocket floor
    zones = {
        "99 Wh pack 142 x 85 x 25": hbox(*BRICK["x"], *BRICK["y"], *BRICK["h"]),
        "Pi 5 + NVMe Base + Witty Pi 5 (88 x 56 x 36)": hbox(*PI["x"], *PI["y"], *PI["h"]),
        "Pi plug room (right-angle RJ45, USB-A)": hbox(*PI["plug"], *PI["y"], *PI["h"]),
        "fuse block 60 x 22 x 22": hbox(*FUSE["x"], *FUSE["y"], *FUSE["h"]),
        "battery harness / J101 plug band": hbox(*HARNESS["x"], *HARNESS["y"], *HARNESS["h"]),
    }
    y0, y1 = PCB["y"]
    pcb = cq.Workplane("YZ", origin=(PCB["x"][0], 0, 0)).polyline(
        [(y0, z_under(y0) + PCB["base"]), (y1, z_under(y1) + PCB["base"]),
         (y1, z_under(y1) + PCB["base"] + PCB["t"] + PCB["parts"]), (y0, z_under(y0) + PCB["base"] + PCB["t"] + PCB["parts"])]
    ).close().extrude(PCB["x"][1] - PCB["x"][0]).val()
    zones["PCB 94 x 66 + 14 mm parts (on the heat plate)"] = pcb
    for p in PORTS:
        zones[f"port: {p['name']}"] = cq.Solid.makeCylinder(p["r"] + 1, p["body"], cq.Vector(p["x"], Y_TAIL + WALL, -9.5 - p["h"]),
                                                            cq.Vector(0, 1, 0))
    names = list(zones)
    for n in names:
        out_v = zones[n].cut(cav).Volume()
        check(out_v < 1.0, f"A holds the {n}", f"{out_v:.1f} mm3 outside A's usable interior")
    worst = 0.0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = zones[names[i]].intersect(zones[names[j]]).Volume()
            worst = max(worst, v)
            if v > 0.5:
                check(False, f"{names[i]} vs {names[j]}", f"{v:.1f} mm3")
    check(worst <= 0.5, "A's contents clear of each other", f"worst {worst:.2f} mm3")
    pi_bot = PI["h"][1]
    room = min(-9.5 - z_under(y) - COVER_T - (PCB["base"] - COVER_T) - PCB["t"] - PCB["parts"] - pi_bot
               for y in (PI["y"][0], PI["y"][1]))
    check(room >= 3.0, "PCB parts to Pi stack", f"{room:.1f} mm at the tightest end")
    v_ad = a.intersect(half).intersect(dish_r).Volume()
    check(v_ad < 50.0, "A clear of the dish (right half; A is symmetric)", f"{v_ad:.1f} mm3 (boolean noise below 50)")

    # ---- side packs: slide on from the back; top cleared by the dish over the last 30 mm of the slide ----
    plan_r = [(A_X + GAP, PACK_Y[0]), (X_OUT, PACK_Y[0]), (X_OUT, PACK_Y[1]), (A_X + GAP, PACK_Y[1])]
    pack = under_cut(prism(plan_r, -150, Z_TOP, r=0.0), *PACK_Y)      # top flush with A's (the dish's back plane)
    d = 0.0
    while d <= SLIDE + 0.1:                                          # the whole run under the dish, 0.6 / 1.2 clearance
        for dz in (-0.6, -1.2):
            pack = pack.cut(dish_r.translate(cq.Vector(0, d, dz)))
        d += 5.0
    pack = max(pack.Solids(), key=lambda s: s.Volume())
    # cells: 2 columns x 2 rows along y, as many layers as fit, parallel to the underside
    cells = []
    xin0 = A_X + GAP + 1.6
    for col in range(2):
        for row in range(2):
            ya = PACK_Y[0] + 1.6 + row * CELL["slotl"]
            yb = ya + CELL["l"]
            for k in range(4):
                xc = xin0 + CELL["slot"] / 2 + col * CELL["slot"]
                ym = (ya + yb) / 2
                zc = z_under(ym) + 1.6 + 0.2 + CELL["d"] / 2 + 0.5 + k * CELL["layer"]
                c = cq.Solid.makeCylinder(CELL["d"] / 2, CELL["l"], cq.Vector(xc, ya, zc), cq.Vector(0, 1, 0))
                c = c.rotate(cq.Vector(xc, ym, zc), cq.Vector(xc + 1, ym, zc), BASE_ANGLE)
                shell_in = pack.intersect(c).Volume() > c.Volume() - 1.0
                inner_ok = c.intersect(dish_r.translate(cq.Vector(0, 0, -2.2))).Volume() < 1e-3
                if shell_in and inner_ok:
                    cells.append(c)
    check(len(cells) >= 8, "side pack holds 8 cells (99 Wh)", f"{len(cells)} cell slots fit (2 columns x 2 rows, layers to the dish)")
    for dy in (0.0, -2.5, -10.0, -32.5, -60.0, -97.5):
        v = pack.translate(cq.Vector(0, dy, 0)).intersect(dish_r).Volume() + pack.translate(cq.Vector(0, dy, 0)).intersect(a).Volume()
        check(v < 50.0, f"slide-on path, pack {abs(dy):.0f} mm back", f"{v:.1f} mm3 against the dish and A (boolean noise below 50)")

    # ---- leg (folded) for the picture ----
    hy = LEG["hinge_y"]
    leg = cq.Workplane("YZ", origin=(-LEG["w"] / 2, 0, 0)).polyline(
        [(hy - LEG["l"], z_under(hy - LEG["l"])), (hy, z_under(hy)), (hy, z_under(hy) + LEG["t"]),
         (hy - LEG["l"], z_under(hy - LEG["l"]) + LEG["t"])]).close().extrude(LEG["w"]).val()

    asm = cq.Assembly(name="dome_v53_concept")
    grey = lambda g: cq.Color(g, g, g)  # noqa: E731
    asm.add(cq.Workplane().add(dish), name="starlink_mini", color=grey(0.86))
    asm.add(cq.Workplane().add(a), name="dome_A", color=grey(0.13))
    asm.add(cq.Workplane().add(pack), name="B1_right", color=grey(0.22))
    asm.add(cq.Workplane().add(pack.mirror("YZ")), name="B2_left", color=grey(0.22))
    asm.add(cq.Workplane().add(leg), name="kick_leg", color=cq.Color(0.55, 0.57, 0.6))
    asm.save(str(OUT / "dome_v53_concept.step"))
    inside = cq.Assembly(name="dome_v53_concept_inside")
    inside.add(cq.Workplane().add(a.cut(hbox(-200, 200, -300, 20, -30, 300).cut(under_cut(box(-300, 300, -300, 20, -300, 300), -300, 20, inset=COVER_T)))),
               name="A_cover_only", color=grey(0.3))
    colours = [(0.2, 0.45, 0.85), (0.2, 0.7, 0.3), (0.6, 0.85, 0.6), (0.85, 0.2, 0.2), (0.9, 0.6, 0.1), (0.9, 0.8, 0.2)]
    for i, (n, z) in enumerate(zones.items()):
        inside.add(cq.Workplane().add(z), name=n.split(" ")[0] + f"_{i}", color=cq.Color(*colours[min(i, len(colours) - 1)]))
    for i, c in enumerate(cells[:8]):
        inside.add(cq.Workplane().add(c), name=f"cell_{i}", color=cq.Color(0.2, 0.45, 0.85))
    inside.add(cq.Workplane().add(pack), name="B1_right", color=cq.Color(0.3, 0.3, 0.3))
    inside.save(str(OUT / "dome_v53_concept_inside.step"))
    bb = cq.Compound.makeCompound([dish, a, pack, pack.mirror("YZ")]).BoundingBox()
    env = f"{bb.xlen:.0f} wide x {bb.ylen:.0f} long x {bb.zlen:.0f} deep (dish face to underside at the tail)"
    print("envelope", env)
    lines = ["# Concept v53: A sized for its contents, side packs slide on (CAD massing, not detailed)", "",
             f"A: {2 * A_X:.0f} wide from y {Y_FULL:.0f} to its tail at y {Y_TAIL:.0f}; wedge {D_THIN:.0f} to {D_THICK:.0f} mm "
             f"deep; envelope {env}.", "", "| Check | Result | Detail |", "|---|---|---|"] + rows
    (ROOT / "reports" / "concept_v53.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
