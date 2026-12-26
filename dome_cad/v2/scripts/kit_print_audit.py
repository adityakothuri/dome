"""Print audit of the Dome v2 kit (variant V): the critic's P tests and G5 (v2/CRITIC.md).
Run: .venv/bin/python v2/scripts/kit_print_audit.py [part ...] [--no-slice] [--stl-only]
For each printed part: turns it to its print orientation, writes v2/out/print_kitV/<part>.stl, measures bed fit, overhangs, floating slabs
and parallel-wall thickness on the mesh, then slices it once with OrcaSlicer (generic PETG presets of the TEDx build: the fit prototype's
material; no ASA profile has been tuned on this printer). Writes v2/state/print_audit.json. Nothing is printed by this script."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "v2"
sys.path.insert(0, str(ROOT / "scripts"))
import tedx_print_audit as TA  # noqa: E402  (mesh_stats, slice_part, presets)

import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")      # DOME_KIT=kitF for the flat kit
K = V2 / "out" / "step" / KIT
STL = V2 / "out" / f"print_{KIT}"
STL.mkdir(parents=True, exist_ok=True)
TA.OUT = V2 / "out" / f"slice_{KIT}"
# part: (flip so the dish side is on the bed, preset, how it lies, supports expected)
PARTS = {
    "A_base": (True, "petg_shell", "dish side down", "under the dish-shaped underside, the rails and nose blocks and the two dock lugs; inside, the bosses stand on 45 degree gussets; the shoulder-screw pads stand on 45 degree gussets"),
    "wing_L_base": (True, "petg_shell_smooth", "dish side down", "under the dish-shaped underside, the open dock pocket and the 27 mm bridge under the strap bar; the keyholes, head pockets and the lock lug's channel bridge 4 to 15 mm, their recess roofs are 45 degrees"),
    "wing_R_base": (True, "petg_shell_smooth", "dish side down", "as the left wing"),
    "wing_L_lid": (False, "petg_plain", "back face down", "none"),
    "wing_R_lid": (False, "petg_plain", "back face down", "none"),
    "stand": (True, "petg_plain", "lid-side face down, logo up (back face down would leave the plate 4 mm in the air on its hinge heads)", "none"),
    "latch_plate": (False, "petg_plain_top", "A-side face down, latch teeth up", "none"),
    "adapter": (False, "petg_shell", "flat kit only: A-side face down (the flat face), pockets and rails up", "in the two grooves under the rails, from the bed, open to the side"),
    "cover_L": (True, "petg_shell", "dish side down, as the wing", "under the dish-shaped underside and the strap bar; keyholes as the wing"),
    "cover_R": (True, "petg_shell", "dish side down, as the wing", "as the left cover"),
    "dock_pod": ("side-", "petg_shell", "flange face (the face against A) down", "an 11 mm bridge over the potting chamber; none"),
    "A_lid": (True, "asa_plain", "inside face down (it is flat), the side ribs, hinge band and tether lugs up", "none"),
    "dock_pod_R": ("side", "petg_shell", "flange face (the face against A) down; the mirror of dock_pod, not interchangeable", "as dock_pod"),
}


def mesh_filled(s, lin=0.03, ang=0.15):
    """BRepMesh of the solid; faces the mesher drops (flat faces in the geometry inherited from the v41 dish-lock parts) are re-made by
    a fan in their own plane. Refuses a hole that is not flat within 0.05 mm, and a result that is not watertight or whose volume is
    more than 0.1 % off the solid's. Returns (mesh, list of re-made patches)."""
    import os
    import tempfile
    import networkx as nx
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    sh = s.copy().wrapped
    BRepMesh_IncrementalMesh(sh, lin, False, ang, True)
    tmp = tempfile.mktemp(suffix=".stl")
    StlAPI_Writer().Write(sh, tmp)
    m = trimesh.load(tmp, force="mesh")
    os.remove(tmp)
    m.merge_vertices(digits_vertex=4)
    e = m.edges_sorted
    u, c = np.unique(e, axis=0, return_counts=True)
    g = nx.Graph()
    g.add_edges_from(u[c == 1].tolist())
    V_, F_, made = [m.vertices], [m.faces], []
    nv = len(m.vertices)
    for comp in nx.connected_components(g):
        for cyc in nx.cycle_basis(g.subgraph(comp)):
            if len(cyc) < 3:
                continue
            pts = m.vertices[cyc]
            cen = pts.mean(0)
            _, sv, _ = np.linalg.svd(pts - cen)
            dev = float(sv[2] / np.sqrt(len(pts)))
            if dev > 0.05:
                raise ValueError(f"hole of {len(cyc)} edges is not flat ({dev:.3f} mm): not filled")
            V_.append(cen[None, :])
            F_.append(np.array([[cyc[i], cyc[(i + 1) % len(cyc)], nv] for i in range(len(cyc))]))
            area = float(sum(np.linalg.norm(np.cross(pts[i] - cen, pts[(i + 1) % len(pts)] - cen)) / 2 for i in range(len(pts))))
            made.append(dict(edges=len(cyc), mm2=round(area, 2), at=[round(float(v), 1) for v in cen]))
            nv += 1
    m = trimesh.Trimesh(np.vstack(V_), np.vstack(F_), process=True)
    trimesh.repair.fix_normals(m)
    vol = s.Volume()
    if not m.is_watertight:
        import stl_clean
        m = stl_clean.clean(m, vol)                                 # the remaining sub-0.01 mm seams and pin-holes
    if not m.is_watertight or abs(abs(m.volume) - vol) > 0.001 * vol:
        raise ValueError(f"mesh not sound after filling: watertight {m.is_watertight}, volume {abs(m.volume):.0f} against {vol:.0f}")
    return m, [q for q in made if q["mm2"] > 0.05]


def to_stl(name, flip):
    s = cq.importers.importStep(str(K / f"{name}.step")).val()
    if flip == "side":                                 # on its side: an x face on the bed (the catch: its profile prints flat)
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
    elif flip == "side-":                              # the other x face on the bed (the dock pod: the face against A)
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -90)
    elif flip == "flat_y":                             # a y face on the bed (the catch clip)
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90)
    elif flip:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    bb = s.BoundingBox()
    s = s.translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    p = STL / f"{name}.stl"
    m, made = mesh_filled(s)
    m.export(p)
    return p, made


def thin_walls(m, limit=1.2, samples=30000, seed=1):
    """parallel-wall thickness: from each sampled face a ray goes into the solid; if the first face it meets is roughly parallel
    (a wall, not a wedge tip or a chamfer), the distance is that wall's thickness. Returns the area share under `limit` and the thinnest found."""
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(m.faces), size=min(samples, len(m.faces)), replace=False, p=m.area_faces / m.area_faces.sum())
    o = m.triangles_center[idx] - m.face_normals[idx] * 0.02
    d = -m.face_normals[idx]
    loc, ray, tri = m.ray.intersects_location(o, d, multiple_hits=False)
    dist = np.linalg.norm(loc - o[ray], axis=1) + 0.02
    par = np.einsum("ij,ij->i", m.face_normals[tri], m.face_normals[idx[ray]]) < -0.95
    t = dist[par]
    thin = t < limit
    where = loc[par][thin]
    worst = sorted(zip(t[thin].round(2).tolist(), where.round(1).tolist()))[:5]
    return dict(walls_sampled=int(par.sum()), share_under_limit=round(float(thin.mean()) if len(t) else 0.0, 4), thinnest_mm=round(float(t.min()), 2) if len(t) else None, thinnest_at=worst)


def bed_brim(m, width, bed=256.0, edge=1.0, corner=(18.0, 28.0), thick=0.2):
    """The placed mesh with a brim of up to `width` mm joined to its first layer (24 Dec 2026). The slicer's own brim is one width all round, so
    on the A base it would leave the bed at the back and enter the nozzle-wipe corner. This one is cut to what is free: inside the bed by
    `edge`, clear of the wipe corner, not in the plug tunnel (support stands there), no slivers under 1.6 mm. Same height as layer 1."""
    import manifold3d as mf
    solid = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
    assert solid.status() == mf.Error.NoError, solid.status()
    foot = solid.slice(thick / 2)
    J = mf.JoinType.Round
    # the slicer tests the CONVEX outline against the wipe corner: the brim also stops at the 45 degree line of the facet at that corner
    v = m.vertices[m.vertices[:, 2] < thick]
    k = float((v[:, 0] + v[:, 1]).min()) - 0.5
    assert k > sum(corner) + 1.0, k
    # the plug tunnel is what the convex outline has and the foot has not; keep it and the strip in front of its mouth free, or the brim
    # there stops the support that has to stand on the bed under the tunnel's roof
    hull = foot.hull()
    free = mf.CrossSection.square((bed - 2 * edge, bed - 2 * edge)).translate((edge, edge)) - mf.CrossSection([[(0, 0), (k, 0), (0, k)]])
    tx0, ty0, tx1, ty1 = (hull - foot).offset(-5.0, J).offset(5.0, J).bounds()      # the four 4 mm screw holes drop out
    mouth = mf.CrossSection.square((tx1 - tx0, ty1 + 50.0)).translate((tx0, -50.0))
    ring = ((hull.offset(width, J) ^ free) - hull - mouth).offset(-0.8, J).offset(0.8, J)      # drop slivers
    ring = ring + ((ring.offset(1.0, J) ^ hull) - mouth)               # run 1 mm into the part so the union is one body
    out = (solid + mf.Manifold.extrude(ring.simplify(0.01), thick)).simplify(0.002).to_mesh()
    b = trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), process=True)
    assert b.is_watertight, "brim union is not watertight"
    return b, float((ring - hull).area())


def slice_placed(name, m, brim=0.0):
    """The A base on a 256 mm bed whose front-left corner (18 x 28 mm) the P1P / P1S keeps for its nozzle wipe. Auto-arrange finds no place for
    it. It fits one way: a faceted (top) corner at that bed corner. brim: width in mm of our own brim (bed_brim); 0 = none, as before 24 Dec 2026.
    The old reason for no brim (only 145 mm2 on the bed) ended with the flat kit: it now stands on 498 cm2 of flat floor, the shape that curls most in ASA."""
    import re
    import subprocess
    v = m.vertices
    b = m.bounds
    near = lambda cy: int(((abs(v[:, 0] - b[0][0]) < 6) & (abs(v[:, 1] - cy) < 6)).sum())
    if near(b[0][1]) > near(b[1][1]):                                 # square corners at low y: turn it round
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1]))
    b = m.bounds
    PX, PY = (14.0, 18.5) if b[1][1] - b[0][1] < 235.0 else (12.2, 16.0)   # board V19: A is 233.4 tall and its facet 18.5 (was 22): moved off the wipe corner (x + y of the facet 51.0 against the corner's 46)
    if b[1][0] - b[0][0] > 240.0:      # wing mount (6 Dec): the shoulder-screw pads make A 242.6 wide; centred in x. The pads are far from the faceted corner,
        PX = (256.0 - (b[1][0] - b[0][0])) / 2   # so the corner test is the facet's: (12.5 - PX) + (28 - PY) < 18.5 with the 5.5 mm pad offset. The g-code count below proves it

    m.apply_translation([PX - b[0][0], PY - b[0][1], -b[0][2]])
    p = STL / f"{name}_placed.stl"
    m.export(p)
    area = 0.0
    if brim:
        mb, area = bed_brim(m, brim)
        p = STL / f"{name}_placed_brim.stl"
        mb.export(p)
    pre = json.loads((TA.PRESETS / "petg_shell.json").read_text())
    pre["brim_type"] = "no_brim"
    TA.OUT.mkdir(parents=True, exist_ok=True)
    pp = TA.OUT / "petg_shell_nobrim.json"
    pp.write_text(json.dumps(pre, indent=1))
    o = (TA.OUT / name).resolve()
    o.mkdir(parents=True, exist_ok=True)
    for old in o.glob("*"):
        old.unlink()
    r = subprocess.run([TA.ORCA, "--load-settings", f"{TA.PRESETS / 'printer.json'};{pp.resolve()}", "--load-filaments", str(TA.PRESETS / "filament-1.json"), "--arrange", "0", "--slice", "0",
                        "--outputdir", str(o), "--export-3mf", f"{name}.gcode.3mf", str(p.resolve())], capture_output=True, text=True, timeout=3000)
    (o / "orca.log").write_text(r.stdout + r.stderr)
    g = o / "plate_1.gcode"
    res = dict(ok=r.returncode == 0 and g.exists(), placed_at=[PX, PY], brim=brim or False, brim_mm2=round(area))
    if g.exists():
        res.update(TA.parse_gcode(g))
        inx = n = 0
        for ln in g.open(errors="ignore"):
            if ln.startswith("G1") and " E" in ln:
                mx, my = re.search(r"X(-?[\d.]+)", ln), re.search(r"Y(-?[\d.]+)", ln)
                if mx and my:
                    n += 1
                    inx += float(mx.group(1)) < 18 and float(my.group(1)) < 28
        res.update(extruding_moves=n, moves_in_excluded_corner=int(inx))
        res["ok"] = res["ok"] and inx == 0
    return res


def main(argv):
    names = [a for a in argv if not a.startswith("--")] or list(PARTS)
    sp = V2 / "state" / "print_audit.json"
    out = json.loads(sp.read_text()) if sp.exists() else {}
    for n in names:
        flip, preset, lie, sup = PARTS[n]
        p, made = to_stl(n, flip)
        if "--stl-only" in argv:                                    # refine rounds: export only (the mesh audit needs more RAM than this Mac has with the A base)
            print(n, p, "faces re-made:", len(made), flush=True)
            continue
        m = trimesh.load_mesh(p)
        st = TA.mesh_stats(m)
        st.update(mesh_faces_remade=made, orientation=lie, supports_expected=sup, preset=preset, thin=thin_walls(m))
        if "--no-slice" not in argv:
            st["slice"] = slice_placed(n, m) if n == "A_base" else TA.slice_part(n, p, preset)
        out[n] = st
        print(n, json.dumps({k: st[k] for k in ("size", "fits", "bed_mm2", "overhang_mm2", "float_patch_mm2", "sublayer_mm2", "watertight")}), "thin", st["thin"]["share_under_limit"], st["thin"]["thinnest_mm"], "slice", st.get("slice"), flush=True)
        sp.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
