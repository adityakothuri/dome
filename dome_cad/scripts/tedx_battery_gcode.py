"""Battery pockets measured in the sliced g-code (the toolpaths the printer ran), not in the CAD.
Every extruded line near a pack is sampled and compared with the pack box from tedx/layout.json.
Run: .venv/bin/python scripts/tedx_battery_gcode.py  -> reports/tedx/battery_gcode.json"""
import json, math, re, sys, zipfile
from pathlib import Path
import numpy as np
import trimesh
ROOT = Path(__file__).resolve().parent.parent
L = json.loads((ROOT / "tedx/layout.json").read_text())
PL = ROOT / "print_tedx_P1P"
SKIP = ("Support", "Support interface", "Support transition", "Brim", "Skirt", "Custom", "Prime tower")
NUM = re.compile(r"([XYZEIJ])(-?\d*\.?\d+)")


def read(plate):
    """-> array of samples [x, y, ztop, zbot, halfwidth, is_support]"""
    with zipfile.ZipFile(PL / f"{plate}.gcode.3mf") as zf:
        txt = zf.read("Metadata/plate_1.gcode").decode("utf8", "ignore")
    x = y = 0.0
    zt, lh, w, feat = 0.2, 0.2, 0.42, ""
    out = []
    for ln in txt.splitlines():
        if not ln: continue
        if ln[0] == ";":
            if ln.startswith("; FEATURE: "): feat = ln[11:].strip()
            elif ln.startswith("; LINE_WIDTH: "): w = float(ln[14:])
            elif ln.startswith("; Z_HEIGHT: "): zt = float(ln[12:])
            elif ln.startswith("; LAYER_HEIGHT: "): lh = float(ln[16:])
            continue
        c = ln[:3]
        if c not in ("G1 ", "G0 ", "G2 ", "G3 "): continue
        a = dict(NUM.findall(ln.split(";")[0]))
        nx, ny = float(a.get("X", x)), float(a.get("Y", y))
        e = float(a.get("E", 0))
        if e > 0 and (nx != x or ny != y or "I" in a) and feat not in ("Custom",):
            sup = feat in SKIP
            ow = feat in ('Outer wall', 'Overhang wall')
            if c in ("G2 ", "G3 ") and ("I" in a or "J" in a):
                cx, cy = x + float(a.get("I", 0)), y + float(a.get("J", 0))
                r = math.hypot(x - cx, y - cy)
                a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
                if c == "G2 ":
                    if a1 >= a0: a1 -= 2 * math.pi
                else:
                    if a1 <= a0: a1 += 2 * math.pi
                n = max(2, int(abs(a1 - a0) * r / 0.2) + 1)
                for t in np.linspace(a0, a1, n):
                    out.append((cx + r * math.cos(t), cy + r * math.sin(t), zt, zt - lh, w / 2, sup, ow))
            else:
                d = math.hypot(nx - x, ny - y)
                n = max(2, int(d / 0.2) + 1)
                for t in np.linspace(0, 1, n):
                    out.append((x + (nx - x) * t, y + (ny - y) * t, zt, zt - lh, w / 2, sup, ow))
        x, y = nx, ny
    return np.array(out)


def to_print(box, part):
    """layout box [x0,x1,y0,y1,f0,f1] (dish frame) -> same box in the part's print frame (STL frame, bed z 0)"""
    x0, x1, y0, y1, f0, f1 = box
    cx, cy, flip, zoff = part
    if flip:                          # rotated 180 deg about x: y -> -y, f -> z
        return [x0 - cx, x1 - cx, -y1 - cy, -y0 - cy, f0 + zoff, f1 + zoff]
    return [x0 - cx, x1 - cx, y0 - cy, y1 - cy, zoff - f1, zoff - f0]


def measure(P, b, bed, open_up):
    """P samples, b pack box in the print frame, bed = xy offset of the STL on the plate"""
    b = [b[0] + bed[0], b[1] + bed[0], b[2] + bed[1], b[3] + bed[1], b[4], b[5]]
    m = (P[:, 0] > b[0] - 25) & (P[:, 0] < b[1] + 25) & (P[:, 1] > b[2] - 25) & (P[:, 1] < b[3] + 25)
    Q = P[m]
    model, sup = Q[Q[:, 5] == 0], Q[Q[:, 5] == 1]
    res = {}
    infoot = lambda S, g: (S[:, 0] > b[0] + g) & (S[:, 0] < b[1] - g) & (S[:, 1] > b[2] + g) & (S[:, 1] < b[3] - g)
    if open_up:
        # base: the floor is the highest plastic under the pack's footprint that lies at or below the pack's bottom (+0.25)
        fl = model[infoot(model, 1.0) & (model[:, 2] <= b[4] + 0.25)]
        floor = float(fl[:, 2].max()) if len(fl) else None
        res["floor_print_vs_cad"] = None if floor is None else round(floor - b[4], 3)
        zb = max(b[4], floor or b[4]); zt_ = 1e9          # everything above the floor is in the way of the pack going in
    else:
        # lid: the pack comes up from below (print z high); ceiling = highest plastic over the footprint's middle
        ce = model[infoot(model, 6.0)]
        ceil = float(ce[:, 2].max()) if len(ce) else None
        res["lid_room_over_pack"] = None if ceil is None else round(b[4] - ceil, 3)
        zb, zt_ = (ceil or 0) + 1e-3, 1e9
    S = model[(model[:, 2] > zb + 1e-3) & (model[:, 3] < min(zt_, 1e9))]
    if not open_up:
        S = S[S[:, 3] >= b[4] - 1e-3] if False else S
    # only plastic that overlaps the pack's height
    lo, hi = (zb, b[5]) if open_up else (b[4], b[5])
    S = S[(S[:, 3] < hi - 1e-3) & (S[:, 2] > lo + 1e-3)]
    xc, yc = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
    iny = (S[:, 1] > b[2] + 0.5) & (S[:, 1] < b[3] - 0.5)
    inx = (S[:, 0] > b[0] + 0.5) & (S[:, 0] < b[1] - 0.5)
    def room(sel, val):
        v = val[sel]
        return round(float(v.min()), 3) if len(v) else None
    res["x-"] = room(iny & (S[:, 0] < xc), b[0] - (S[:, 0] + S[:, 4]))
    res["x+"] = room(iny & (S[:, 0] > xc), (S[:, 0] - S[:, 4]) - b[1])
    res["y-"] = room(inx & (S[:, 1] < yc), b[2] - (S[:, 1] + S[:, 4]))
    res["y+"] = room(inx & (S[:, 1] > yc), (S[:, 1] - S[:, 4]) - b[3])
    # where along the height the tightest spot of each side is
    for k, sel, val in (("x-", iny & (S[:, 0] < xc), b[0] - (S[:, 0] + S[:, 4])), ("x+", iny & (S[:, 0] > xc), (S[:, 0] - S[:, 4]) - b[1]),
                        ("y-", inx & (S[:, 1] < yc), b[2] - (S[:, 1] + S[:, 4])), ("y+", inx & (S[:, 1] > yc), (S[:, 1] - S[:, 4]) - b[3])):
        if sel.any():
            i = np.argmin(np.where(sel, val, 1e9))
            res[k + "_at_z"] = round(float(S[i, 2]), 2)
    su = sup[infoot(sup, 0.0) & (sup[:, 2] > lo + 1e-3) & (sup[:, 3] < hi - 1e-3)]
    res["support_samples_in_pack_space"] = int(len(su))
    return res


def to_stl_frame(P, stl):
    """the slicer may turn the part on the plate: find the quarter turn that puts the g-code's walls on the STL's section,
    and return the samples in the STL's own frame"""
    from scipy.spatial import cKDTree
    m = trimesh.load(stl)
    M = P[P[:, 5] == 0]
    g = np.array([(M[:, 0].min() + M[:, 0].max()) / 2, (M[:, 1].min() + M[:, 1].max()) / 2])
    s = np.array([(m.bounds[0][0] + m.bounds[1][0]) / 2, (m.bounds[0][1] + m.bounds[1][1]) / 2])
    O = M[M[:, 6] == 1]
    tot = np.zeros(4)
    for zc in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
        zz = round(m.bounds[1][2] * zc / 0.2) * 0.2
        sec = m.section(plane_origin=[0, 0, zz - 0.1], plane_normal=[0, 0, 1])
        lay = O[np.abs(O[:, 2] - zz) < 0.01][:, :2]
        if sec is None or not len(lay): continue
        pts = np.vstack([np.linspace(sec.vertices[a], sec.vertices[b], 12) for e in sec.entities for a, b in zip(e.points[:-1], e.points[1:])])[:, :2]
        tree = cKDTree(pts)
        for kk in range(4):
            c, sn = math.cos(-kk * math.pi / 2), math.sin(-kk * math.pi / 2)
            tot[kk] += float(np.mean(np.abs(tree.query((lay - g) @ np.array([[c, -sn], [sn, c]]).T + s)[0] - 0.21) < 0.08))   # outer wall centre line is 0.21 inside the outline
    scores = (tot / 6).round(3).tolist()
    k = int(np.argmax(tot))
    c, sn = math.cos(-k * math.pi / 2), math.sin(-k * math.pi / 2)
    P = P.copy()
    P[:, :2] = (P[:, :2] - g) @ np.array([[c, -sn], [sn, c]]).T + s
    Mx = P[P[:, 5] == 0]
    return P, dict(turn_deg=90 * k, match=scores, gcode_size=[round(float(Mx[:, i].max() - Mx[:, i].min()), 2) for i in (0, 1)] + [round(float(Mx[:, 2].max()), 2)], stl_size=m.extents.round(2).tolist())


# part frames: (x centre, y centre after the flip, flipped?, z offset) from the STEP bounding boxes (tedx_build.py export)
A_base = (0.0, 84.36, True, -3.0)            # z_print = f - 3.0
A_lid = (0.0, -91.3, False, 80.0)            # z_print = 80 - f
W_base = (114.3, 91.3, True, -0.5)           # trimmed STL: bottom at f 0.5
W_lid = (114.3, -91.3, False, 56.93)
JOBS = [("01_A_base", "tedx_A_base", A_base, True, [("pack_AR", L["A"]["pack_AR"]["box"]), ("pack_AL", L["A"]["pack_AL"]["box"])]),
        ("04_A_lid", "tedx_A_lid", A_lid, False, [("pack_AR", L["A"]["pack_AR"]["box"]), ("pack_AL", L["A"]["pack_AL"]["box"])]),
        ("02_wing_R_base", "tedx_wing_base", W_base, True, [("pack_B", L["B"]["pack_B"]["box"])]),
        ("05_wing_R_lid", "tedx_wing_lid", W_lid, False, [("pack_B", L["B"]["pack_B"]["box"])])]
out = {}
for plate, stl, frame, up, packs in JOBS:
    P = read(plate)
    P, info = to_stl_frame(P, ROOT / f"stl/print/tedx/{stl}.stl")
    out[plate] = info
    for nm, box in packs:
        out[plate][nm] = measure(P, to_print(box, frame), [0, 0], up)
    print(plate, json.dumps(out[plate]), flush=True)
    del P
(ROOT / "reports/tedx/battery_gcode.json").write_text(json.dumps(out, indent=1))
