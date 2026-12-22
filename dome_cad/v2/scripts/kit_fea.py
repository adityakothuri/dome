"""FEA for the Dome v2 kit (variant V), the critic's S tests (v2/CRITIC.md). Solver: text-to-cad `cad step solve` (netgen + CalculiX).
Run one case at a time (8 GB machine):  source ~/dome/tools/cad_env.sh && .venv/bin/python v2/scripts/kit_fea.py S1 [S2 ...]
Reads v2/out/step/kitV/, writes v2/out/fea/<case>/ and v2/state/fea_summary.json. CAD only: nothing printed or load-tested."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "v2"
sys.path.insert(0, str(ROOT / "scripts"))
import fea_t2c as F  # noqa: E402

import os
KIT = os.environ.get("DOME_KIT", "kitV")
K = V2 / "out" / "step" / KIT
F.OUT = V2 / "out" / "fea"
F.OUT.mkdir(parents=True, exist_ok=True)
V = cq.Vector
ASA = {"name": "ASA (yield across layers)", "E_MPa": 2379, "nu": 0.35, "yield_MPa": 32, "density_t_per_mm3": 1.07e-9}
AL = {"name": "5052-H32", "E_MPa": 70300, "nu": 0.33, "yield_MPa": 193, "density_t_per_mm3": 2.68e-9}
LIDMAT = ASA if os.environ.get("LID", "asa" if KIT == "kitF" else "al") == "asa" else AL   # 19 Dec 2026: kitF's lid is printed ASA
T_SLIP = 2.7                                         # N m, Southco E6-10-224R-50, the larger of its two slip torques
RIM_N_PER_MM = 0.2                                   # gasket reaction: closed-cell silicone at 25 % squeeze, about 0.077 MPa on a 2.6 mm land
HEAT_N = 85.0                                        # board V19 handoff s5: the lid's heat pads push about 25 N nominal, 85 N worst (ENCLOSURE_PAD_FORCES.md)
PAD_MPA = 0.03                                       # pack pads: SOFT foam only (Poron 4701-30 class at 40 % squeeze); a firm sponge would be 3 times this
load = lambda n: cq.importers.importStep(str(K / f"{n}.step")).val()
box = lambda x0, x1, y0, y1, z0, z1: cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def fresh(case):
    r = F.OUT / case / "result.json"
    if r.exists():
        r.replace(r.with_name("result_prev.json"))


def save(name, sld):
    p = F.OUT / f"{name}.step"
    cq.exporters.export(cq.Workplane(obj=sld), str(p))
    return p


def S1():
    """Lid seal: the lid held at its screws and along its bottom edge by the base's hook lip (the 1 mm chamfer under the lip)."""
    lid, pads = load("A_lid"), load("ref_battery_pads")
    bb = lid.BoundingBox()
    fin = max((f for f in lid.Faces() if f.geomType() == "PLANE" and f.normalAt().z > 0.99), key=lambda f: f.Area())
    zin = fin.Center().z                                   # the plate's inside face (a printed lid has ribs and a hinge band on its back)
    zout = max((f for f in lid.Faces() if f.geomType() == "PLANE" and f.normalAt().z < -0.99), key=lambda f: f.Area()).Center().z
    ytop = fin.BoundingBox().ymax
    m = lid
    for s in pads.Solids():
        b = s.BoundingBox()
        m = m.fuse(box(b.xmin, b.xmax, b.ymin, b.ymax, zin, zin + 0.2))
    heat = [load(p.stem) for p in sorted(K.glob("ref_heatblock_*.step"))]      # V19: machined blocks bonded to the lid; the pads under them push the lid off the board
    for s in heat:                                     # footprint patch 0.3 thick (0.2 for the pack pads) so the two kinds of patch are told apart
        b = s.BoundingBox()
        m = m.fuse(box(b.xmin, b.xmax, b.ymin, b.ymax, zin, zin + 0.3))
    step = save("S1_lid", m)
    fresh("S1")
    fs = F.faces(step)
    screws = [f["ref"] for f in fs if f["type"] in ("cylinder", "cone") and f["area"] > 5 and f["c"][1] <= ytop + 0.5 and f["c"][2] > zout - 2.0]   # screw holes; not the tether lugs' holes or the rib wells over the side screws
    lipf = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] is not None and f["n"][1] < -0.5 and f["n"][2] < -0.3 and abs(f["c"][1] - bb.ymin) < 3 and f["area"] > 100]   # the hook face: 45 degrees on the 2 mm lid, about 59 on the 3 mm printed one
    padf = [f for f in fs if f["type"] == "plane" and f["n"] == (0, 0, 1) and abs(f["c"][2] - (zin + 0.2)) < 0.05]
    heatf = [f for f in fs if f["type"] == "plane" and f["n"] == (0, 0, 1) and abs(f["c"][2] - (zin + 0.3)) < 0.05]
    rim = [f for f in fs if f["type"] == "plane" and f["n"] is not None and abs(f["n"][2]) < 0.99 and f["area"] > 20 and f["ref"] not in lipf and zout + 0.01 < f["c"][2] < zin - 0.01]   # edge faces of the plate only, not the ribs or the band
    per = 2 * ((bb.xmax - bb.xmin) + (bb.ymax - bb.ymin)) - 4 * 22 * (2 - math.sqrt(2)) * 0.5
    tot = RIM_N_PER_MM * per
    arim = sum(f["area"] for f in rim)
    assert len(screws) >= 10 and len(padf) == 4 and len(rim) >= 6 and len(lipf) == 1 and len(heatf) == len(heat), (len(screws), len(padf), len(rim), len(lipf), len(heatf), len(heat))
    loads = [{"faces": [f["ref"]], "type": "force", "vector_N": [0, 0, -tot * f["area"] / arim]} for f in rim]
    loads += [{"faces": [f["ref"]], "type": "force", "vector_N": [0, 0, -PAD_MPA * f["area"]]} for f in padf]
    aheat = sum(f["area"] for f in heatf)
    loads += [{"faces": [f["ref"]], "type": "force", "vector_N": [0, 0, -HEAT_N * f["area"] / aheat]} for f in heatf]
    st = {"material": LIDMAT, "fixtures": [{"faces": screws + lipf, "type": "fixed"}], "loads": loads, "margin": 3, "mesh": {"size_mm": 6.0}}
    r = F.solve("S1", step, st)
    r.update(rim_N=round(tot, 1), pads_N=round(sum(PAD_MPA * f["area"] for f in padf), 1), heat_pads_N=(HEAT_N if heatf else 0.0), heat_blocks=len(heatf), screws=len(screws), need="max displacement < 0.15 mm, SF >= 3")
    r["pass"] = bool(r.get("disp_mm") is not None and r["disp_mm"] < 0.15 and (r.get("sf") or 0) >= 3)
    if LIDMAT is ASA and r.get("disp_mm") is not None:
        # printed lid (kitF, 19 Dec): the seal is the rim, so the lift is measured on the gasket band (within 4 mm of the top and side edges;
        # the bottom edge is under the hook lip); the middle bows out over the packs, which only eases the pack pads by that much.
        import numpy as np
        from vtkmodules.vtkIOXML import vtkXMLUnstructuredGridReader
        from vtkmodules.util.numpy_support import vtk_to_numpy
        rd = vtkXMLUnstructuredGridReader(); rd.SetFileName(str(F.OUT / "S1" / "result.vtu")); rd.Update(); g = rd.GetOutput()
        P = vtk_to_numpy(g.GetPoints().GetData()); U = vtk_to_numpy(g.GetPointData().GetArray("displacement"))
        fb = fin.BoundingBox()
        dist = np.minimum.reduce([P[:, 0] - fb.xmin, fb.xmax - P[:, 0], fb.ymax - P[:, 1]])
        band = (dist < 4.0) & (dist > -0.01) & (P[:, 1] <= fb.ymax + 0.01)
        uz = np.abs(U[:, 2]); i = int(np.argmax(np.where(band, uz, 0)))
        sfg = round(ASA["yield_MPa"] / r["peak_gauss_MPa"], 2) if r.get("peak_gauss_MPa") else None
        r.update(rim_lift_mm=round(float(uz[i]), 3), rim_lift_at=[round(float(P[i, 0]), 1), round(float(P[i, 1]), 1)], centre_bulge_mm=r["disp_mm"], sf_gauss=sfg,
                 need="printed lid: rim lift < 0.15 mm on the gasket band, SF >= 3 at the Gauss points (the nodal peak is next to a rigid screw fixture), middle bow < 1.0 mm")
        r["pass"] = bool(r["rim_lift_mm"] < 0.15 and (sfg or 0) >= 3 and r["disp_mm"] < 1.0)
    return r


def _run(case, step, st, need_sf, extra=None):
    fresh(case)
    r = F.solve(case, step, st)
    r.update(extra or {}, need=f"SF >= {need_sf}")
    r["pass"] = bool((r.get("sf") or 0) >= need_sf)
    return r


def _cut_planes(fs, planes, tol=0.05):
    """faces lying on the coupon's cut planes: planes = [(axis index, value)]"""
    return [f["ref"] for f in fs if f["type"] == "plane" and any(abs(f["c"][i] - v) < tol and f["n"] is not None and abs(abs(f["n"][i]) - 1) < 1e-3 for i, v in planes)]


def S2(joint=True):
    """Kickstand rail at the hinge's slip torque: one rail and its hinge block, loaded at the plate end.
    joint=True (the reported case): the moving leaf is a 3 mm steel plate clamped to the block by two screws, a preloaded joint: the screw
    holes are held and the leaf's seat is held along its normal. joint=False holds the two 3.4 mm holes alone, which makes each hole carry
    half the hinge moment as a clamped pin; the solver flags that peak as a fixture singularity. Both are written to the summary."""
    st_ = load("stand")
    bb = st_.BoundingBox()
    y0 = -62.0
    m = st_.intersect(box(40.0, 130.0, y0, bb.ymax + 1, bb.zmin - 1, bb.zmax + 1))
    mb = m.BoundingBox()
    step0 = save("S2_rail_holes_only", m)
    fs0 = F.faces(step0)
    hy = [f["c"][1] for f in fs0 if f["type"] == "cylinder" and 20 < f["area"] < 250 and f["c"][1] > bb.ymax - 40]
    yh = sum(hy) / len(hy)                                         # hole row: 14 mm from the hinge axis; the leaf runs from 20 to 4 mm from it, the block ends 10.5 from it
    m = m.fuse(box(80.0 - 18.9, 80.0 + 18.9, yh - 6.0, min(yh + 3.5, mb.ymax), mb.zmax, mb.zmax + 0.2)) if joint else m
    step = save("S2_rail" if joint else "S2_rail_holes_only", m)
    fs = F.faces(step)
    holes = [f for f in fs if f["type"] == "cylinder" and 20 < f["area"] < 250 and f["c"][1] > bb.ymax - 40]
    seat = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 0, 1) and abs(f["c"][2] - (mb.zmax + 0.2)) < 0.05]
    end = _cut_planes(fs, [(1, y0)])
    assert len(holes) >= 2 and end and (len(seat) == 1 or not joint), (len(holes), len(end), len(seat))
    L = yh - y0
    Fz = T_SLIP * 1000.0 / L
    fx = [{"faces": [f["ref"] for f in holes], "type": "fixed"}] + ([{"faces": seat, "type": "roller"}] if joint else [])
    st = {"material": ASA, "fixtures": fx, "loads": [{"faces": end, "type": "force", "vector_N": [0, 0, -Fz]}], "margin": 2, "mesh": {"size_mm": 3.0}}
    return _run("S2" if joint else "S2_holes_only", step, st, 2.0, dict(lever_mm=round(L, 1), force_N=round(Fz, 1), model="preloaded joint: holes held, leaf seat held along its normal" if joint else "holes only"))


def S3(lid_holds=True):
    """Hinge bosses on A's top wall: the fixed leaf pried by the slip torque about its far edge, 6 mm from the screws: 225 N out of each
    M4 insert bore and the same 450 N pressed back onto the wall top under the leaf's edge (through the lid)."""
    b_ = load("A_base")
    bb = b_.BoundingBox()
    x0, y0 = 45.0, bb.ymax - 30.0
    m = b_.intersect(box(x0, bb.xmax + 1, y0, bb.ymax + 1, bb.zmin - 1, bb.zmax + 1))
    m = max(m.Solids(), key=lambda q: q.Volume())
    XH0, XH1 = (61.5, 98.5) if KIT == "kitF" else (62.0, 93.0)    # the fixed leaf's span (kitF: 37.8 wide on x 80)
    ys = (bb.ymax - 2.4, bb.ymax - 0.3)
    if m.intersect(box(XH0, XH1, bb.ymax - 1.0, bb.ymax, bb.zmin - 1, bb.zmax + 1)).BoundingBox().zmin < m.intersect(box(XH0, XH1, bb.ymax - 2.5, bb.ymax - 1.2, bb.zmin - 1, bb.zmax + 1)).BoundingBox().zmin - 0.5:
        ys = (bb.ymax - 2.5, bb.ymax - 1.2)                         # a fence stands on the wall's outer edge (kitF): the lid, and the leaf's heel through it, bear on the wall top inside it
    ztop = m.intersect(box(XH0, XH1, ys[0], ys[1], bb.zmin - 1, bb.zmax + 1)).BoundingBox().zmin     # wall top (lid side is -z)
    m = m.fuse(box(XH0, XH1, ys[0], ys[1], ztop - 0.2, ztop))      # where the leaf's far edge bears, through the lid
    step = save("S3_hinge_boss", m)
    fs = F.faces(step)
    bores = [f for f in fs if f["type"] == "cylinder" and 60 < f["area"] < 170 and abs(f["c"][1] - (bb.ymax - 6.6)) < 3.5 and any(abs(f["c"][0] - x) < 3.5 for x in (71.1, 88.9))]
    heel = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 0, -1) and abs(f["c"][2] - (ztop - 0.2)) < 0.05 and 60 < f["c"][0] < 95]
    hold = _cut_planes(fs, [(0, x0), (1, y0)])
    # MODEL LIMIT, stated: the hinge's 2.7 N m as a whole goes into the 2 mm aluminium lid the leaf is screwed through (about 200 times stiffer in
    # bending than this wall) and from there to all the lid's fixings. This case tests what is left for the print: the pull-out of the two
    # inserts from the boss block. So the top wall's outer face is held as well as the cut faces. Not proven here: the lid and base as an assembly.
    if lid_holds:                                                  # S3_nolid (printed lid, 19 Dec): the boss block and wall carry the whole pry, nothing held at the outer face
        hold += [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 1, 0) and abs(f["c"][1] - bb.ymax) < 0.05 and f["area"] > 200]
    assert len(bores) == 2 and len(heel) == 1 and len(hold) >= 3, (len(bores), len(heel), len(hold))
    pull = T_SLIP * 1000.0 / 6.0 / 2
    st = {"material": ASA, "fixtures": [{"faces": hold, "type": "fixed"}],
          "loads": [{"faces": [f["ref"]], "type": "force", "vector_N": [0, 0, -pull]} for f in bores] + [{"faces": heel, "type": "force", "vector_N": [0, 0, 2 * pull]}], "margin": 2, "mesh": {"size_mm": 2.5}}
    return _run("S3" if lid_holds else "S3_nolid", step, st, 2.0, dict(pull_per_insert_N=round(pull, 1)))


def S4():
    """Tether ear on the lid: 500 N on its hole, pulling straight out of the corner facet."""
    lid = load("A_lid")
    bb = lid.BoundingBox()
    x0, y0 = bb.xmax - 45.0, bb.ymax - 45.0
    m = lid.intersect(box(x0, bb.xmax + 1, y0, bb.ymax + 1, bb.zmin - 1, bb.zmax + 1))
    m = max(m.Solids(), key=lambda q: q.Volume())
    step = save("S4_tether_ear", m)
    fs = F.faces(step)
    r2 = math.sqrt(0.5)
    fct, hn = (18.5, 3.75) if (K / "ref_board_parts.step").exists() else (22.0, 4.5)   # board V19 build: A_FACET 18.5, hole 3.75 out (kit.py); before: 22, 4.5
    hc = (115.8 - fct / 2 + hn * r2, bb.ymax - fct / 2 + hn * r2)
    hole = [f for f in fs if f["type"] == "cylinder" and math.hypot(f["c"][0] - hc[0], f["c"][1] - hc[1]) < 1.0]
    hold = _cut_planes(fs, [(0, x0), (1, y0)])
    assert hole and len(hold) >= 2, (len(hole), len(hold), hc)
    st = {"material": LIDMAT, "fixtures": [{"faces": hold, "type": "fixed"}], "loads": [{"faces": [f["ref"] for f in hole], "type": "force", "vector_N": [500 * r2, 500 * r2, 0]}], "margin": 2, "mesh": {"size_mm": 1.5}}
    return _run("S4", step, st, 1.5)


def S4_lug():
    """Printed lid (kitF, 19 Dec): tether lug on the hinge band, 500 N on its hole, up the tree (+y) and 45 degrees out; held at the two
    M4 hinge-screw bores only (the leaf's clamp friction and the lid's other screws are ignored)."""
    lid = load("A_lid")
    bb = lid.BoundingBox()
    m = lid.intersect(box(50.0, 112.0, bb.ymax - 45.0, bb.ymax + 1, bb.zmin - 1, bb.zmax + 1))
    m = max(m.Solids(), key=lambda q: q.Volume())
    step = save("S4_lug", m)
    fs = F.faces(step)
    hole = [f for f in fs if f["type"] == "cylinder" and f["c"][1] > bb.ymax - 8.0 and abs(f["c"][0] - 80.0) < 1.0]
    bores = [f for f in fs if f["type"] == "cylinder" and any(abs(f["c"][0] - x) < 1.0 for x in (71.1, 88.9)) and f["c"][1] < bb.ymax - 8.0]
    assert hole and len(bores) == 2, (len(hole), len(bores))
    zb = max(f["c"][2] for f in fs if f["type"] == "plane" and f["n"] == (0, 0, -1) and f["c"][2] < bb.zmin + 6.0 and 60 < f["c"][0] < 100)  # band top (back is -z)
    leaf = [f for f in fs if f["type"] == "plane" and f["n"] == (0, 0, -1) and abs(f["c"][2] - zb) < 0.05 and 60 < f["c"][0] < 100 and f["c"][1] < bb.ymax - 10]
    bores = bores + leaf                                       # the steel leaf, clamped by the two M4 screws, holds the band top under it
    out = {}
    for tag, vec in (("up", [0.0, 500.0, 0.0]), ("diag", [500 * math.sqrt(0.5), 500 * math.sqrt(0.5), 0.0]), ("up_out", [0.0, 500 * math.sqrt(0.5), -500 * math.sqrt(0.5)])):
        st = {"material": ASA, "fixtures": [{"faces": [f["ref"] for f in bores], "type": "fixed"}], "loads": [{"faces": [f["ref"] for f in hole], "type": "force", "vector_N": vec}], "margin": 2, "mesh": {"size_mm": 1.5}}
        out[tag] = _run("S4_" + tag, step, st, 1.5)
    worst = min(out.values(), key=lambda r: r.get("sf") or 0)
    worst = dict(worst, cases={k: dict(sf=v.get("sf"), disp_mm=v.get("disp_mm"), peak_MPa=v.get("peak_MPa")) for k, v in out.items()})
    return worst


YS, DS = (-182.0, -64.0), 30.0                       # wing_mount.py: shoulder screws (A frame) and their depth
ZS = -DS - 6.46                                       # the screws' axis height in the exported (dish) frame


def _slots(fs):
    """Faces of the two keyhole slots the shoulder screws' shanks bear on: both sides and the closed end (the stop)."""
    sides = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] is not None and abs(abs(f["n"][2]) - 1) < 1e-3 and 121.4 < f["c"][0] < 127.3
             and abs(abs(f["c"][2] - ZS) - 2.7) < 0.05 and any(YS[i] - 0.5 < f["c"][1] < YS[i] + 15.5 for i in (0, 1))]
    ends = [f["ref"] for f in fs if f["type"] == "cylinder" and 121.4 < f["c"][0] < 127.3 and f["area"] < 60 and any(YS[i] - 3.0 < f["c"][1] < YS[i] + 0.1 for i in (0, 1))]
    return sides, ends


def S5(sign=-1):
    """Wing on its two shoulder screws (slide-and-click, 6 Dec): 50 N hand press on the wing's outer face (toward the tree for sign -1);
    the shanks hold it at the slot sides and slot ends."""
    w = load("wing_L_base")
    step = save("S5_wing", w)
    fs = F.faces(step)
    sides, ends = _slots(fs)
    outer = [f for f in fs if f["type"] == "plane" and f["n"] == (1, 0, 0) and f["area"] > 1500]
    assert len(sides) >= 4 and len(ends) >= 2 and outer, (len(sides), len(ends), len(outer))
    st = {"material": ASA, "fixtures": [{"faces": sides + ends, "type": "fixed"}], "loads": [{"faces": [outer[0]["ref"]], "type": "force", "vector_N": [0, 0, sign * 50.0]}], "margin": 2, "mesh": {"size_mm": 4.0}}
    return _run("S5" if sign < 0 else "S5b", step, st, 1.5, dict(slot_faces=len(sides) + len(ends)))


def S8():
    """A's lower shoulder-screw pad: half the strap's 200 N toward the tree and a quarter of A + dish hanging (10 N up) on the insert's
    bore; a 50 mm stretch of A's base round it, held at its cut faces."""
    b_ = load("A_base")
    bb = b_.BoundingBox()
    x0, y0, y1 = 100.0, YS[0] - 25.0, YS[0] + 25.0
    m = b_.intersect(box(x0, bb.xmax + 1, max(y0, bb.ymin + 0.01), y1, bb.zmin - 1, bb.zmax + 1))
    m = max(m.Solids(), key=lambda q: q.Volume())
    step = save("S8_pad", m)
    fs = F.faces(step)
    bore = [f for f in fs if f["type"] == "cylinder" and 113.5 < f["c"][0] < 121.5 and abs(f["c"][1] - YS[0]) < 1.0 and f["area"] > 50]
    hold = _cut_planes(fs, [(0, x0), (1, y1)] + ([(1, y0)] if y0 > bb.ymin + 0.01 else []))
    assert bore and len(hold) >= 2, (len(bore), len(hold))
    st = {"material": ASA, "fixtures": [{"faces": hold, "type": "fixed"}], "loads": [{"faces": [f["ref"] for f in bore], "type": "force", "vector_N": [0, 10.0, -100.0]}], "margin": 2, "mesh": {"size_mm": 2.0}}
    return _run("S8", step, st, 1.5)


def S6():
    """20 N sideways on the kickstand's foot, both hinge blocks held at their insert bores. The logo and the inset panel are filled back in
    (the mesher cannot map their sub-mm faces); that adds no strength where the stress is, at the rails."""
    st_ = load("stand")
    bb = st_.BoundingBox()
    col = st_.intersect(box(-1, 1, bb.ymin + 20, bb.ymin + 22, bb.zmin - 1, bb.zmax + 1)).BoundingBox()
    m = st_.fuse(box(bb.xmin + 12, bb.xmax - 12, bb.ymin + 12, -66.0, col.zmin + 0.05, col.zmax + 0.9)).clean()
    step = save("S6_stand", m)
    fs = F.faces(step)
    holes = [f["ref"] for f in fs if f["type"] == "cylinder" and 20 < f["area"] < 250 and f["c"][1] > bb.ymax - 40]
    foot = [f for f in fs if f["type"] == "plane" and f["n"] == (0, -1, 0) and abs(f["c"][1] - bb.ymin) < 0.3]
    assert len(holes) >= 4 and foot, (len(holes), len(foot))
    foot = max(foot, key=lambda f: f["area"])
    st = {"material": ASA, "fixtures": [{"faces": holes, "type": "fixed"}], "loads": [{"faces": [foot["ref"]], "type": "force", "vector_N": [20.0, 0, 0]}], "margin": 2, "mesh": {"size_mm": 5.0}}
    return _run("S6", step, st, 1.5)


def S7():
    """Strap bar on the wing: 200 N from the strap, pulling the bar toward the tree."""
    w = load("wing_L_base")
    bb = w.BoundingBox()
    fsw = None
    x0 = bb.xmax - 12.0
    solids = w.intersect(box(x0, bb.xmax + 1, -400, 400, bb.zmin - 1, bb.zmax + 1))
    bar_y = None
    m = w.intersect(box(x0, bb.xmax + 1, -175.0, -75.0, bb.zmin - 1, bb.zmax + 1))
    m = max(m.Solids(), key=lambda q: q.Volume())
    step = save("S7_strap_bar", m)
    fs = F.faces(step)
    barf = sorted([f for f in fs if f["type"] == "plane" and f["n"] == (0, 0, 1) and f["c"][0] > bb.xmax - 4.5 and 50 < f["area"] < 200], key=lambda f: -f["c"][2])[:1]   # the bar's face away from the tree, where the strap bears
    hold = _cut_planes(fs, [(0, x0), (1, -175.0), (1, -75.0)])
    assert len(barf) == 1 and len(hold) >= 3, ([(round(f["area"], 1), [round(float(v), 1) for v in f["c"]]) for f in fs if f["type"] == "plane" and f["c"][0] > bb.xmax - 3.5], len(hold))
    st = {"material": ASA, "fixtures": [{"faces": hold, "type": "fixed"}], "loads": [{"faces": [barf[0]["ref"]], "type": "force", "vector_N": [0, 0, -200.0]}], "margin": 2, "mesh": {"size_mm": 2.5}}
    return _run("S7", step, st, 1.5)


def S7b():
    """Strap bar on the side cover (A used alone): 200 N toward the tree. The cover hangs on A's two shoulder screws (slide-and-click,
    6 Dec): held at its slot sides and slot ends."""
    w = load("cover_L")
    bb = w.BoundingBox()
    step = save("S7b_cover", w)
    fs = F.faces(step)
    sides, ends = _slots(fs)
    barf = sorted([f for f in fs if f["type"] == "plane" and f["n"] == (0, 0, 1) and f["c"][0] > bb.xmax - 4.5 and 50 < f["area"] < 200], key=lambda f: -f["c"][2])[:1]
    assert len(sides) >= 4 and len(ends) >= 2 and barf, (len(sides), len(ends), len(barf))
    st = {"material": ASA, "fixtures": [{"faces": sides + ends, "type": "fixed"}], "loads": [{"faces": [barf[0]["ref"]], "type": "force", "vector_N": [0, 0, -200.0]}], "margin": 2, "mesh": {"size_mm": 2.5}}
    return _run("S7b", step, st, 1.5)


CASES = {"S1": S1, "S2": S2, "S2_holes_only": lambda: S2(False), "S3": S3, "S4": (S4_lug if KIT == "kitF" else S4), "S5": S5, "S5b": lambda: S5(1), "S6": S6, "S7": S7, "S7b": S7b, "S8": S8}


def main(names):
    sp = V2 / "state" / "fea_summary.json"
    out = json.loads(sp.read_text()) if sp.exists() else {}
    for n in names:
        r = CASES[n]()
        out[n] = r
        print(n, {k: r.get(k) for k in ("ok", "need", "peak_gauss_MPa", "peak_MPa", "sf", "disp_mm", "applied_N", "reaction_N", "mesh", "pass", "error")})
        sp.write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1:] or list(CASES))
