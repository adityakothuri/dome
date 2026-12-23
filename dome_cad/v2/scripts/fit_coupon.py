"""Fit coupon for the flat kit (17 Dec 2026): a 35-minute print that answers, on this printer and this spool, the questions that would
otherwise be found out on the 12-hour A base. Run from dome_cad/: .venv/bin/python v2/scripts/fit_coupon.py
Writes v2/out/step/tools/fit_coupon.step and v2/out/print_kitF/fit_coupon.stl (bed face at z 0).

What is on it (sizes read from kit_refine.json and kit.py, so it follows the kit):
- a bar exactly 120.00 mm long between its end faces: measure it with calipers -> shrinkage;
- vertical insert holes: M3 (4.0 x 6.5), M4 (5.6 x 8.6), M2.5 (as the Pi posts), each in a boss like the kit's;
- a magnet pocket (10 x 4 x 2 magnet, the kit's clearance) opening sideways as in A's pads;
- a wall 2.6 thick, standing as A's side wall prints, with the gland hole (12.3) and its nut slot, the button hole (12.1) with its
  spot face and nut slot, the vent hole (6.2), the USB-C hole (16.2) and one engraved letter;
- a keyhole (big hole with its lead-in, slot, neck) for the shoulder screw.
"""
from __future__ import annotations

import json
ARIAL_BOLD = next((p for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf") if __import__("os").path.exists(p)), "")  # same font on Mac, Windows, Linux; engraved labels change size without it
from pathlib import Path

import cadquery as cq

V2 = Path(__file__).resolve().parents[1]
RF = json.loads((V2 / "layout" / "kit_refine.json").read_text())
V = cq.Vector
PN, WM, MG = RF["panel_nuts"], RF["wing_mount"], RF["magnets"]
M25_R = float(RF.get("pi_insert", {}).get("hole_r", 1.6))
M25_DEPTH = float(RF.get("pi_insert", {}).get("depth", 4.6))
WALL = 2.6


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(at, d, r, l):
    return cq.Solid.makeCylinder(r, l, V(*at), V(*d))


def main():
    L, W, H = 120.0, 16.0, 14.0
    s = box(0, L, 0, W, 0, H)
    # insert holes from the top, as the lid bosses and posts print
    for x, r, dp in ((12.0, 2.0, 6.5), (26.0, 2.8, 8.6), (39.0, M25_R, M25_DEPTH)):
        s = s.cut(cyl((x, W / 2, H + 0.01), (0, 0, -1), r, dp + 0.01))
    # magnet pocket: opens on the +y side face, 2 mm (magnetised) dimension along x, as in A's pads
    mx, md, my = MG["size"]            # 4 across, 10 in depth, 2 along the slide
    c = MG["clear"]
    s = s.cut(box(52.0, 52.0 + mx + 2 * c, W - my - c, W + 0.1, 2.0, 2.0 + md + 2 * c))        # 4.2 wide, 10.2 tall, 2.1 deep, open sideways
    # keyhole for the shoulder screw: through the bar's thickness is too deep, so a 5.7 mm web like the wing's keyhole wall
    sh = WM["SH"]; kw = WM["KW"]; li = WM.get("lead_in", 0.0)
    kx = 72.0
    s = s.cut(box(kx - 8, kx + 20, -0.1, W + 0.1, kw, H + 0.1))                                    # leave a kw-thick web
    s = s.cut(cyl((kx + 11.8, W / 2, -0.1), (0, 0, 1), sh["head_r"] + 0.3, kw + 0.2))             # big hole
    if li:
        s = s.cut(cq.Solid.makeCone(sh["head_r"] + 0.3 + li, sh["head_r"] + 0.3, li, V(kx + 11.8, W / 2, -0.01), V(0, 0, 1)))
    s = s.cut(box(kx, kx + 11.8, W / 2 - 2.7, W / 2 + 2.7, -0.1, kw + 0.1))                        # slot
    s = s.cut(cyl((kx, W / 2, -0.1), (0, 0, 1), sh["r"] + 0.05, kw + 0.2))                         # neck end at the shank's size
    # standing wall with the panel holes: it stands on the bar's -y side so the holes print as they do in A (axis level)
    wl, wh = 96.0, 38.0
    wall = box(100.0 - wl, 100.0, -WALL, 0.0, 0, wh)
    s = s.fuse(wall)
    zc = 24.0
    holes = [(16.0, 6.15, "mc4"), (38.0, 6.05, "button"), (56.0, 3.1, None), (78.0, 8.1, None)]
    for x, r, kind in holes:
        s = s.cut(cyl((x, -WALL - 0.1, zc), (0, 1, 0), r, WALL + 0.2))
        if kind == "button":
            s = s.cut(cyl((x, -WALL - 0.01, zc), (0, 1, 0), 7.75, 1.5))                            # bezel spot face, outside
        if kind:
            af, t = PN[kind]["af"], PN[kind]["t"]
            top = zc - af / 2 - PN["clear"]
            hw = af / 2 / 0.866 * 0.5 + PN["side"]
            y_l = t + PN["lip_gap"]
            lip_h = max(0.6, min(2.0, af / 2 + PN["clear"] - r - 0.3))
            pad = box(x - hw, x + hw, -0.05, y_l + PN["lip_w"], H - 0.01, top).fuse(box(x - hw, x + hw, y_l, y_l + PN["lip_w"], top - 0.01, top + lip_h))
            s = s.fuse(pad)
    try:
        t_ = cq.Workplane("XZ", origin=(93.5, -WALL + 0.5, 9.0)).text("A", 5.5, 0.51, fontPath=ARIAL_BOLD, halign="center", valign="center").val()
        s2 = s.cut(t_)
        if s2.isValid() and len(s2.Solids()) == 1:
            s = s2
    except Exception as e:                                           # noqa: BLE001
        print("letter skipped:", e)
    s = s.clean()
    assert s.isValid() and len(s.Solids()) == 1, (s.isValid(), len(s.Solids()))
    bb = s.BoundingBox()
    assert abs(bb.xlen - 120.0) < 1e-6, bb.xlen
    out = V2 / "out" / "step" / "tools"; out.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(cq.Workplane(obj=s), str(out / "fit_coupon.step"))
    p = s.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    cq.exporters.export(cq.Workplane(obj=p), str(V2 / "out" / "print_kitF" / "fit_coupon.stl"), tolerance=0.02, angularTolerance=0.15)
    print(dict(size=[round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)], cm3=round(s.Volume() / 1000, 1)))


if __name__ == "__main__":
    main()
