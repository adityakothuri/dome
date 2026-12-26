"""Independent audit of the plates Adi actually prints (19 Dec 2026, white ASA on the P1S, no coupons).
Reads each v2/print_kitF_P1S_ASA/NN_part.gcode.3mf (the g-code inside it, not the slicer's log) and its scaled mesh, and gates every
problem met on earlier prints:
  - settings: P1S, ASA, 265 C nozzle, textured PEI at 100 C, 5 walls, white;
  - every extrusion inside the bed and outside the P1S's excluded first-layer zone;
  - FIRST LAYER: every flat face the part stands on is printed on layer 1 (TEDx: release key tines 1.5 mm up -> string);
  - the printed height equals the part's height;
  - sub-layer steps in the underside (TEDx wing: 0.1 mm step printed as a bridge in the air);
  - floating flat slabs on a part with no supports (TEDx stand hinge heads 3 mm up -> string);
  - shrink allowance really applied (outer size in the g-code = part x 1.005 in X and Y);
  - long bridges (24 Dec 2026): no bridge line over 20 mm without support under it (the A base's 54 mm tunnel roof had passed as OK);
  - the A base's own brim (kit_print_audit.bed_brim) is on layer 1, both sides.
Trapped supports are a separate gate (assembly_audit/trapped_supports.py with SLICE_DIR / MESH_DIR).
Run from dome_cad/: .venv/bin/python v2/scripts/plate_audit_p1s.py   -> v2/state/plate_audit_p1s.json"""
import json, re, sys, zipfile
from pathlib import Path
import numpy as np
import trimesh
sys.path.insert(0, "scripts")
import tedx_print_audit as TA

PLATES = Path("v2/print_kitF_P1S_ASA")
SCALED = Path("v2/out/slice_kitF_p1s_asa/_scaled")
XY = 1.005
CELL = 0.4
OWN_BRIM = {"A_base"}                       # brim is part of the sliced mesh, so its layer 1 is wider than the part: measure the part above it
LONG_BRIDGE = 20.0
WANT = dict(printer_model="Bambu Lab P1S", filament_type="ASA", nozzle_temperature="265", curr_bed_type="Textured PEI Plate", wall_loops="5")


def cfg(txt, key):
    m = re.search(rf"^; {key} = (.*)$", txt, re.M)
    return m.group(1).strip() if m else None


def parse(txt):
    z = 0.0; typ = ""; x = y = 0.0; e_abs = None
    segs = []                                   # (x0, y0, x1, y1, z, type)
    for line in txt.splitlines():
        if line.startswith("; FEATURE:"):
            typ = line.split(":", 1)[1].strip(); continue
        if line.startswith("; Z_HEIGHT:"):
            z = float(line.split(":", 1)[1]); continue
        if line.startswith(("G1 ", "G0 ", "G2 ", "G3 ")):
            m = dict((k, float(v)) for k, v in re.findall(r"([XYEIJ])([-\d.]+)", line))
            nx, ny = m.get("X", x), m.get("Y", y)
            if m.get("E", 0) > 0 and line.startswith("G1") and ("X" in m or "Y" in m):     # an E-only line is an un-retract, not a line of plastic
                segs.append((x, y, nx, ny, z, typ))
            elif m.get("E", 0) > 0 and line.startswith(("G2", "G3")):          # arcs (Bambu arc-fits every circle): chords of 5 degrees or less
                cx, cy = x + m.get("I", 0.0), y + m.get("J", 0.0)
                a0, a1 = np.arctan2(y - cy, x - cx), np.arctan2(ny - cy, nx - cx)
                rr = np.hypot(x - cx, y - cy)
                if line.startswith("G2"):
                    while a1 >= a0 - 1e-9: a1 -= 2 * np.pi
                else:
                    while a1 <= a0 + 1e-9: a1 += 2 * np.pi
                n = max(2, int(abs(a1 - a0) / np.radians(5)) + 1)
                aa = np.linspace(a0, a1, n)
                px, py = cx + rr * np.cos(aa), cy + rr * np.sin(aa)
                for i in range(n - 1):
                    segs.append((px[i], py[i], px[i + 1], py[i + 1], z, typ))
            x, y = nx, ny
    return segs


def raster(segs, lo, shape, w=0.45):
    g = np.zeros(shape, bool)
    for x0, y0, x1, y1, *_ in segs:
        n = max(2, int(np.hypot(x1 - x0, y1 - y0) / (CELL / 2)) + 1)
        xs, ys = np.linspace(x0, x1, n), np.linspace(y0, y1, n)
        i = ((xs - lo[0]) / CELL).astype(int); j = ((ys - lo[1]) / CELL).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < shape[0]) & (j < shape[1])
        g[i[ok], j[ok]] = True
    from scipy import ndimage
    return ndimage.binary_dilation(g, iterations=max(1, int(w / 2 / CELL + 0.5)))


def bridges_in_air(S, T):
    """total mm of bridge lines longer than LONG_BRIDGE that have support under less than 80 % of their length"""
    from scipy.spatial import cKDTree
    d = np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1])
    pts = lambda s, n: np.c_[np.linspace(s[0], s[2], n), np.linspace(s[1], s[3], n)]
    sup = np.char.startswith(T.astype(str), "Support")
    bad = 0.0; longest = 0.0
    for z in np.unique(S[(T == "Bridge") & (d > LONG_BRIDGE), 4]):
        br = S[(T == "Bridge") & (d > LONG_BRIDGE) & (S[:, 4] == z)]
        su = S[sup & (S[:, 4] < z) & (S[:, 4] > z - 0.75)]
        tree = cKDTree(np.vstack([pts(s, max(2, int(np.hypot(s[2] - s[0], s[3] - s[1])) + 1)) for s in su])) if len(su) else None
        for s in br:
            ln = float(np.hypot(s[2] - s[0], s[3] - s[1]))
            held = 0.0 if tree is None else float((tree.query(pts(s, int(ln) + 1))[0] < 1.5).mean())
            if held < 0.8:
                bad += ln; longest = max(longest, ln)
    return round(bad), round(longest, 1)


def bottom_raster(mesh, shape):
    """cells of the mesh's bed faces (z within 0.05 of the bottom), mesh XY in its own frame starting at 0"""
    n, c = mesh.face_normals, mesh.triangles_center
    zmin = mesh.bounds[0][2]
    f = np.where((n[:, 2] < -0.99) & (c[:, 2] < zmin + 0.05))[0]
    g = np.zeros(shape, bool)
    lo = mesh.bounds[0][:2]
    xs = (np.arange(shape[0]) + 0.5) * CELL + lo[0]; ys = (np.arange(shape[1]) + 0.5) * CELL + lo[1]
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    P = np.c_[X.ravel(), Y.ravel()]
    from matplotlib.path import Path as MP
    for t in mesh.triangles[f]:
        tri = MP(t[:, :2])
        bb0, bb1 = t[:, :2].min(0), t[:, :2].max(0)
        sel = (P[:, 0] >= bb0[0]) & (P[:, 0] <= bb1[0]) & (P[:, 1] >= bb0[1]) & (P[:, 1] <= bb1[1])
        if sel.any():
            ins = tri.contains_points(P[sel], radius=1e-9)
            idx = np.where(sel)[0][ins]
            g.ravel()[idx] = True
    return g


def audit(f):
    name = re.sub(r"^\d+_", "", f.name.replace(".gcode.3mf", ""))
    with zipfile.ZipFile(f) as z:
        gname = next(n for n in z.namelist() if n.endswith(".gcode"))
        txt = z.read(gname).decode(errors="ignore")
    r = dict(plate=f.name, part=name, problems=[])
    P = r["problems"]
    for k, v in WANT.items():
        got = cfg(txt, k)
        r[k] = got
        if got is None or (v not in got):
            P.append(f"{k} = {got}, want {v}")
    r["bed_C"] = cfg(txt, "textured_plate_temp"); r["colour"] = cfg(txt, "filament_colour"); r["support"] = cfg(txt, "enable_support")
    r["support_on_build_plate_only"] = cfg(txt, "support_on_build_plate_only")
    if r["bed_C"] and not r["bed_C"].startswith("100"):
        P.append(f"textured plate {r['bed_C']} C, want 100")
    if r["colour"] and r["colour"].upper() not in ("#F2F2F2", '"#F2F2F2"'):
        P.append(f"filament colour {r['colour']} (not the white set for this spool)")
    t = re.search(r"total estimated time: ([^\n;]+)", txt[:60000]); gr = re.search(r"filament used \[g\] = ([\d.]+)", txt[-200000:])
    r["time"] = t.group(1).strip() if t else "?"; r["grams"] = float(gr.group(1)) if gr else None
    segs = parse(txt)
    S = np.array([s[:5] for s in segs]); T = np.array([s[5] for s in segs])
    part = ~np.isin(T, ["Custom", "Prime tower", "Skirt", "Brim", "Wipe"]) & ~np.char.startswith(T.astype(str), "Support")
    body_seg = part & (S[:, 4] > S[part, 4].min() + 0.01) if name in OWN_BRIM else part      # the part itself, without its own brim
    mm, ln = bridges_in_air(S, T)
    r["bridge_in_air_mm"] = mm
    if mm:
        P.append(f"{mm} mm of bridge lines over {LONG_BRIDGE:.0f} mm long (longest {ln}) with no support under them")
    xs, ys = np.r_[S[:, 0], S[:, 2]], np.r_[S[:, 1], S[:, 3]]
    body = np.r_[part, part]
    r["xy_range"] = [round(float(xs[body].min()), 1), round(float(xs[body].max()), 1), round(float(ys[body].min()), 1), round(float(ys[body].max()), 1)]
    nc = np.r_[T != "Custom", T != "Custom"]
    allx, ally = xs[nc], ys[nc]                      # the start g-code's purge at the chute (y 265) is not on the bed
    if allx.min() < 1.0 or ally.min() < 1.0 or allx.max() > 255.0 or ally.max() > 255.0:
        P.append(f"extrusion within 1 mm of the bed edge or off it: x {allx.min():.1f}..{allx.max():.1f}, y {ally.min():.1f}..{ally.max():.1f}")
    ex = cfg(txt, "bed_exclude_area")
    if ex:
        pts = np.array([[float(a) for a in p.split("x")] for p in ex.split(",") if "x" in p])
        if len(pts):
            lo, hi = pts.min(0), pts.max(0)
            zs = np.r_[S[:, 4], S[:, 4]]
            inside = (allx > lo[0]) & (allx < hi[0]) & (ally > lo[1]) & (ally < hi[1])
            r["in_excluded_zone"] = int(inside.sum())
            if inside.any():
                P.append(f"{int(inside.sum())} extrusion points in the excluded zone {lo.tolist()}..{hi.tolist()}")
    # mesh (scaled, as sliced)
    mesh = trimesh.load(SCALED / f"{name}.stl")
    st = TA.mesh_stats(mesh)
    r["mesh"] = {k: st[k] for k in ("size", "bed_mm2", "float_patch_mm2", "sublayer_mm2", "watertight")}
    zmax = float(S[part, 4].max()); r["z_printed"] = round(zmax, 2); r["z_part"] = round(float(mesh.bounds[1][2] - mesh.bounds[0][2]), 2)
    if abs(zmax - r["z_part"]) > 0.25:
        P.append(f"printed height {zmax:.2f} vs part {r['z_part']:.2f}")
    if st["sublayer_mm2"] > 20:
        P.append(f"{st['sublayer_mm2']} mm2 of underside a fraction of a layer above the bed (prints as a bridge in the air)")
    if r["support"] != "1" and st["float_patch_mm2"] > 0:
        P.append(f"flat slab of {st['float_patch_mm2']} mm2 hangs in the air and the plate has no supports")
    # outer size in the g-code vs the part x 1.005 (shrink allowance really applied); outer wall only, all layers
    ow = body_seg                                        # every part extrusion (overhang walls carry the edge on chamfered parts)
    if ow.any():
        gx = np.r_[S[ow, 0], S[ow, 2]]; gy = np.r_[S[ow, 1], S[ow, 3]]
        gsize = sorted([float(np.ptp(gx)), float(np.ptp(gy))])
        msize = sorted(st["size"][:2])
        r["outer_xy_gcode"] = [round(v, 2) for v in gsize]; r["outer_xy_mesh"] = msize
        # the outer wall's centre line sits half a line (0.21) inside the part's face; a sharp corner pulls it in further, so allow 0.6.
        # Unscaled (shrink allowance lost) the big parts would be 1.1 to 1.3 mm short.
        if any(abs((b - 0.42) - a) > 0.6 for a, b in zip(gsize, msize)):
            P.append(f"outer size in the g-code {gsize} vs the scaled part {msize} less a line width")
    # first layer covers the part's bed faces
    z1 = float(np.min(S[part, 4]))
    l1 = [s for s, p in zip(segs, part) if p and abs(s[4] - z1) < 1e-3]
    a = np.array([s[:4] for s in l1])
    gx0, gy0 = min(a[:, 0].min(), a[:, 2].min()), min(a[:, 1].min(), a[:, 3].min())
    gx1, gy1 = max(a[:, 0].max(), a[:, 2].max()), max(a[:, 1].max(), a[:, 3].max())
    if name in OWN_BRIM:
        up = np.r_[S[body_seg & (S[:, 4] < 3.0), 0], S[body_seg & (S[:, 4] < 3.0), 2]]      # the floor's own sides, below the wider screw pads
        r["brim_left_right"] = [round(float(up.min() - gx0), 1), round(float(gx1 - up.max()), 1)]
        if min(r["brim_left_right"]) < 5.0:
            P.append(f"brim only {r['brim_left_right']} mm wide at the sides")
    mb = mesh.bounds
    shape = (int((mb[1][0] - mb[0][0]) / CELL) + 8, int((mb[1][1] - mb[0][1]) / CELL) + 8)
    bot = bottom_raster(mesh, shape)
    best = None
    for k in range(4):                              # the slicer may turn the part when it arranges it
        c_, s_ = np.cos(k * np.pi / 2), np.sin(k * np.pi / 2)
        R = np.array([[c_, -s_], [s_, c_]])
        allp = np.r_[S[body_seg, :2], S[body_seg, 2:4]] @ R.T                 # whole part's extent in the g-code <-> the mesh's extent
        lo = allp.min(0); hi = allp.max(0)
        if abs((hi - lo)[0] - (mb[1][0] - mb[0][0])) > 3 or abs((hi - lo)[1] - (mb[1][1] - mb[0][1])) > 3:
            continue
        rs = [(np.array([x0, y0]) @ R.T, np.array([x1, y1]) @ R.T) for x0, y0, x1, y1 in a]
        g = raster([(p[0] - lo[0], p[1] - lo[1], q[0] - lo[0], q[1] - lo[1]) for p, q in rs], (0.0, 0.0), shape)
        # mesh bottom cells referenced to the mesh's own min corner = the first layer's min corner (both are the part's extent)
        from scipy import ndimage
        best_k = None
        for di in range(-2, 3):
            for dj in range(-2, 3):
                gg = np.roll(np.roll(g, di, 0), dj, 1)
                cov = float((bot & gg).sum() / max(1, bot.sum()))
                if best_k is None or cov > best_k:
                    best_k = cov
        if best is None or best_k > best[0]:
            best = (best_k, k)
    r["layer1_cover"] = round(best[0], 3) if best else None
    if "--png" in sys.argv and best:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 8)); plt.imshow(bot.T, origin="lower", cmap="Greys", alpha=0.5)
        k = best[1]; c_, s_ = np.cos(k * np.pi / 2), np.sin(k * np.pi / 2); R = np.array([[c_, -s_], [s_, c_]])
        allp = np.r_[S[body_seg, :2], S[body_seg, 2:4]] @ R.T; lo = allp.min(0)
        for x0, y0, x1, y1 in a:
            p_, q_ = np.array([x0, y0]) @ R.T - lo, np.array([x1, y1]) @ R.T - lo
            plt.plot([p_[0] / CELL, q_[0] / CELL], [p_[1] / CELL, q_[1] / CELL], "r-", lw=0.3)
        plt.savefig(f"v2/out/l1_{name}.png", dpi=90)
    if best is None or best[0] < 0.92:
        P.append(f"first layer covers only {best and round(best[0] * 100, 1)} % of the faces the part stands on")
    r["ok"] = not P
    return r


if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    out = {}
    for f in sorted(PLATES.glob("*.gcode.3mf")):
        if only and not any(o in f.name for o in only):
            continue
        r = audit(f)
        out[f.name] = r
        print(("OK  " if r["ok"] else "BAD ") + f.name, r["time"], f"{r['grams']} g", "layer1", r["layer1_cover"], "| ".join(r["problems"]), flush=True)
    p = Path("v2/state/plate_audit_p1s.json")
    old = json.loads(p.read_text()) if p.exists() and only else {}
    old.update(out)
    p.write_text(json.dumps(old, indent=1))
