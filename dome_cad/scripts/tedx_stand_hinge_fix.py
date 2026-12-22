"""Kickstand rebuilt round the real Southco E6-10-224R-50 (18 Nov 2026). Southco catalogue p. 372, read from the drawing itself:
medium hinge 38 (along the barrel) x 40, leaves 3 thick, 4 holes dia 4.5: on each leaf 17.8 apart and 10 from the side edges, the
two rows 28 apart (14 each side of the axis); the back is flat and the 10 mm barrel stands wholly on the other side, so the axis is
5 mm above the mounting face. tedx_layout.py had 28 along the barrel and 8.9 from the axis, and the axis in the leaf's mid-plane.
This script patches the stand STEP (old insert holes filled, a 45-degree relief under each hinge head for the plain leaf's web, new
5.6 x 10 insert holes at 14 from the axis and +-8.9 from the ear centre) and swings it about the real axis against A, the lid, the
wing, the hinge's fixed half and its screw heads.
Run: .venv/bin/python scripts/tedx_stand_hinge_fix.py [check]  -> step/tedx/tedx_stand.step, stl/print/tedx/tedx_stand.stl, 09_stand"""
import json, shutil, subprocess, sys
from pathlib import Path
import cadquery as cq
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tedx_build as B
import tedx_print_audit as TA
z, ROOT = B.z, TA.ROOT
L = json.loads((ROOT / "tedx/layout.json").read_text()); lg = L["derived"]["leg"]
XC = lg["x_c"]; X0, X1 = XC - 19.0, XC + 19.0
KY = lg["knuckle"][0]                                    # axis y (-23)
PAD = lg["fixed_leaf"][4]                                # mounting plane = pad top (f 60.43)
AX = PAD + 5.0                                           # real axis height
TOPL = PAD + 3.0                                         # leaf top
HX = [XC - 8.9, XC + 8.9]                                # hole x
D_H, D_WEB = 14.0, 11.5                                  # holes from the axis; the plain leaf's sloped block ends 10 to 11 from the axis (catalogue side view about 10.0, Adi's photo nearer 10.9): the bevel starts at 11.5 and cuts 0.3 mm into the bores' rims
LOGO_W = 160.0                                           # was 100; the plate is 204 x 105, the rails start at x 88


def box(b):
    return cq.Solid.makeBox(b[1] - b[0], b[3] - b[2], b[5] - b[4], cq.Vector(b[0], b[2], z(b[5])))


def yprism(pts, x0, x1):
    return cq.Workplane("YZ").polyline([(y, z(f)) for y, f in pts]).close().extrude(x1 - x0).translate((x0, 0, 0)).val()


def cyl(x, y, f_lo, f_hi, r):
    return cq.Solid.makeCylinder(r, f_hi - f_lo, cq.Vector(x, y, z(f_hi)))


def patch(stand):
    for sx in (1, -1):
        m = (lambda s: s) if sx == 1 else (lambda s: s.mirror("YZ"))
        for xx in lg["leaf_holes"][0]:                                           # fill the old insert holes
            stand = stand.fuse(m(cyl(xx, KY - lg["leaf_holes"][1], TOPL, TOPL + 10.3, 3.0)))
        yb = KY - D_WEB                                                          # relief for the web: 45 degrees up toward the barrel
        stand = stand.cut(m(yprism([(yb, TOPL - 0.1), (KY - 4.0, TOPL - 0.1), (KY - 4.0, TOPL + (D_WEB - 4.0)), ], X0 - 0.5, X1 + 0.5)))
        for xx in HX:                                                            # new insert holes: M4 x 8.1, 5.6 x 9
            stand = stand.cut(m(cyl(xx, KY - D_H, TOPL - 0.1, TOPL + 9.0, 2.8)))      # 9 deep, not 10: a 10 mm hole's floor came within 0.4 mm of the block's 45-degree outer ramp
    # logo (Adi, 18 Nov: bigger): fill the 100 mm one and cut it LOGO_W wide, same depth, same centre
    from svg_logo import logo_cutter
    P_ = L["params"]; ptop = L["derived"]["TOP"] + P_["STAND"]["gap"] + P_["STAND"]["plate_t"]
    yc = (lg["y0"] + 5.0 + P_["STAND"]["y_top"]) / 2
    w0 = P_["LOGO"]["a_w"]
    stand = stand.fuse(box([-w0 / 2 - 2, w0 / 2 + 2, yc - w0 * 0.1 - 2, yc + w0 * 0.1 + 2, ptop - P_["LOGO"]["a_d"] - 0.05, ptop])).clean()
    cS, _ = logo_cutter(LOGO_W, P_["LOGO"]["a_d"], (0.0, yc, z(ptop)), (-1, 0, 0), (0, 0, -1))
    stand = stand.cut(*cS.Solids())
    return stand.clean()


def hinge_fixed(head_h=2.2, head_r=3.8):
    """fixed half on the right ear: armed leaf, its two side arms (straight taper, a little bigger than the real curved web), the barrel, screw heads"""
    s = [box([X0, X1, KY + 5.0, KY + 20.0, PAD, TOPL]),
         cq.Solid.makeCylinder(5.0, 38.0, cq.Vector(X0, KY, z(AX)), cq.Vector(1, 0, 0))]
    for a, b in ((X0, X0 + 4.8), (X1 - 4.8, X1)):
        s.append(yprism([(KY, PAD), (KY + 20.0, PAD), (KY + 20.0, TOPL), (KY, PAD + 10.0)], a, b))
    heads = [cyl(xx, KY + D_H, TOPL, TOPL + head_h, head_r) for xx in HX]
    return s, heads


def hinge_moving():
    """moving half: plain leaf, its web (triangle to 10 from the axis), the two screw heads under it"""
    return [box([X0, X1, KY - 20.0, KY - 5.0, PAD, TOPL]), yprism([(KY - 10.0, TOPL), (KY - 4.0, TOPL), (KY - 4.0, TOPL + 4.0)], X0 + 5.0, X1 - 5.0)] + \
           [cyl(xx, KY - D_H, PAD - 2.2, PAD, 3.8) for xx in HX]


def main():
    S = ROOT / "step/tedx"
    src = S / "tedx_stand_pre_hingefix.step"
    if not src.exists():
        shutil.copy(S / "tedx_stand.step", src)
    stand = patch(cq.importers.importStep(str(src)).val())
    assert stand.isValid() and len(stand.Solids()) == 1, len(stand.Solids())
    env = {k: cq.importers.importStep(str(S / f"tedx_{k}.step")).val() for k in ("A_base", "A_lid", "wing_base", "wing_lid")}
    piv = cq.Vector(0, KY, z(AX))
    fixed, heads = hinge_fixed()
    mov = hinge_moving()
    rows = []
    vol = lambda a, b: max(a.intersect(b).Volume(), 0.0)
    # folded
    f0 = {k: round(vol(stand, v), 2) for k, v in env.items()}
    f0["hinge fixed half"] = round(sum(vol(stand, h) for h in fixed), 2)
    f0["hinge moving half"] = round(sum(vol(stand, h) for h in mov[:2]), 2)
    f0["fixed screw heads"] = round(sum(vol(stand, h) for h in heads), 2)
    rows.append(("folded", f0))
    for al in ([90, 95, 100, 105, 108, 110, 112, 115, 120]):
        st = stand.rotate(piv, piv + cq.Vector(1, 0, 0), al)
        mv = [m_.rotate(piv, piv + cq.Vector(1, 0, 0), al) for m_ in mov]
        r = {k: round(vol(st, v) + sum(vol(m_, v) for m_ in mv), 2) for k, v in env.items()}
        r["hinge fixed half"] = round(sum(vol(st, h) for h in fixed[:1] + fixed[2:]) + sum(vol(m_, h) for m_ in mv[1:] for h in fixed[:1] + fixed[2:]), 2)
        r["fixed screw heads (button)"] = round(sum(vol(st, h) + sum(vol(m_, h) for m_ in mv) for h in heads), 2)
        rows.append((al, r))
    for a, r in rows:
        print(a, {k: v for k, v in r.items()}, flush=True)
    if "check" in sys.argv:
        return
    cq.exporters.export(cq.Workplane().add(stand), str(S / "tedx_stand.step"))
    bb = stand.BoundingBox()
    B_out = stand.translate(cq.Vector(-bb.center.x, -bb.center.y, -bb.zmin))
    cq.exporters.export(cq.Workplane().add(B_out), str(TA.STL / "tedx_stand.stl"), tolerance=0.01, angularTolerance=0.1)
    print("stand", round(stand.Volume() / 1000, 1), "cm3", [round(v, 1) for v in (bb.xlen, bb.ylen, bb.zlen)])


if __name__ == "__main__":
    main()
