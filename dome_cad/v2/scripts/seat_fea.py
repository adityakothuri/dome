"""FEA of the wing's connecting sections (Adi, 14 Dec 2026: "do fea on the connecting sections to make sure it's not concentrated").
Solver: text-to-cad `cad step solve` (netgen C3D10 + CalculiX), as kit_fea.py. One case at a time (8 GB machine):

    source ~/dome/tools/cad_env.sh && .venv/bin/python v2/scripts/seat_fea.py C_UP W1 W2 W2b A_UP A_LUG

Cases (wing_L_base / A_base from v2/out/step/kitV, i.e. the last build):
  C_UP  the upper shank's seat, close up: a 16 mm coupon of the wing round the upper slot end. The shank's two contact lines are
        loaded as Hertz strips (width 2b from the line-contact formula for the seat's flank radius, mean pressure over it): no
        contact elements here, so the strip comes from contact theory and the FEA gives the 3D stress under and round it.
  W1    the whole wing locked at home: lock preload + magnets (205 N, +y) on the lock screw's head seat; held where it really
        touches, each contact its own roller (normal held, free to slide): the upper seat's two flanks, the lower neck, the two
        head rings (each split above / below the screw axis) and the two lands (split the same way). The reactions say how the
        load shares between the two screws, and a contact half that comes out in tension would lift (the wing could rock).
  W2/W2b W1 plus 4 g of the full wing (40 N) toward / away from the dish on the pack floor: the twist case (1.5 N m on the screw line).
  A_UP  A's upper pad: the 205 N seat load and the 4 g twist share on the insert bore.
  A_LUG A's lock lug: 170 N lock preload on its insert bore.
Writes v2/out/fea/<case>/ and v2/state/fea_seat.json. CAD only: nothing printed or load-tested."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "v2"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(V2 / "scripts"))
import fea_t2c as F  # noqa: E402
import kit_fea as KF  # noqa: E402  (sets F.OUT to v2/out/fea)

RF = json.loads((V2 / "layout" / "kit_refine.json").read_text())
WM, LK = RF["wing_mount"], RF["wing_lock"]
SEAT, SH = WM["SEAT"], WM["SH"]
K = KF.K
V = cq.Vector
ASA, STEEL = KF.ASA, F.STEEL
YS = (LK["ys_lower"], LK["ys_upper"])
DS, ZOFF = WM["DS"], 6.46                    # dish z = -d - ZOFF
z_of = lambda d: -d - ZOFF
ZS = z_of(DS)
A_HALF, PAD_T, KW = 115.8, WM["PAD_T"], WM["KW"]
PF = A_HALF + PAD_T                            # pad face
KW0, KW1 = PF + 0.3, PF + 0.3 + KW             # keyhole wall
R = SH["r"]                                    # shank radius 2.5
PRELOAD = 170.0                                # lock screw, head touches + 1/8 turn: 80..170 N (HAND_CALCS round 3), top of the range
MAGNETS = 35.3                                 # four pairs at 0.3 mm (HAND_CALCS 1)
W_SEAT = PRELOAD + MAGNETS                     # what the upper seat carries, wing at home (its own weight, if upright, takes 10 N off)
G4 = 4 * 9.81 * 1.01                           # 4 g of the full wing
E_STAR = 1.0 / ((1 - ASA["nu"] ** 2) / ASA["E_MPa"] + (1 - STEEL["nu"] ** 2) / STEEL["E_MPa"])
box = KF.box


def flank_r():
    """Radius of the upper seat's flanks: None for flat flanks (the 90 degree V of round 7)."""
    return SEAT.get("v_flank_r")


def hertz(load_per_flank, length, rf):
    """Line contact of the steel shank (R) on a flank of radius rf (concave, None = flat): half-width b, peak p0, mean, max von Mises
    under the surface (0.56 p0 for nu 0.35; Johnson, Contact Mechanics, 4.3)."""
    inv = 1.0 / R - (1.0 / rf if rf else 0.0)
    q = load_per_flank / length
    b = math.sqrt(4 * q / inv / (math.pi * E_STAR))
    p0 = 2 * q / (math.pi * b)
    return dict(q_N_per_mm=round(q, 2), b_mm=round(b, 3), p0_MPa=round(p0, 1), p_mean_MPa=round(math.pi / 4 * p0, 1), vm_sub_MPa=round(0.56 * p0, 1),
                R_eff_mm=round(1 / inv, 2))


def contacts():
    """The upper shank's two contact points and directions (dish frame), shank at home: 45 degrees either side of -y in (y, d)."""
    out = []
    for s in (1, -1):
        uy, ud = -math.sqrt(0.5), s * math.sqrt(0.5)
        P = (YS[1] + R * uy, DS + R * ud)
        out.append(dict(P_yd=P, u_yd=(uy, ud), P_yz=(P[0], z_of(P[1])), u_yz=(uy, -ud)))
    return out


def prism_yz(pts, x0, x1):
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(x0, y, z) for y, z in pts], close=True), [], V(x1 - x0, 0, 0))


def C_UP():
    """The upper seat close up (see the module docstring)."""
    w = KF.load("wing_L_base")
    y0, y1 = YS[1] - 12.0, YS[1] + 4.0
    cp = w.intersect(box(KW0 - 2.5, KW1 + 0.0, y0, y1, ZS - 8.0, ZS + 8.0))
    cp = max(cp.Solids(), key=lambda q: q.Volume())
    rf = flank_r()
    per_flank = W_SEAT / (2 * math.cos(math.radians(45)))
    hz = hertz(per_flank, KW, rf)
    b, h = hz["b_mm"], 0.6
    # each contact strip (width 2b) in three bands carrying the Hertz (elliptical) pressure in steps: the middle band (|s| < b/2) 0.957 p0 on
    # average, each side band 0.614 p0, so the load has no artificial jump from p_mean to zero at the strip's edges
    bands = [(-b / 2, b / 2, 0.9566), (b / 2, b, 0.3071), (-b, -b / 2, 0.3071)]
    skins, main, meta = [], cp, []
    for ci, c in enumerate(contacts()):
        (py, pz), (uy, uz) = c["P_yz"], c["u_yz"]
        ty, tz = -uz, uy                                         # along the flank, across the contact line
        for bi, (s0, s1, share) in enumerate(bands):
            pts = [(py + s0 * ty - 0.25 * uy, pz + s0 * tz - 0.25 * uz), (py + s1 * ty - 0.25 * uy, pz + s1 * tz - 0.25 * uz),
                   (py + s1 * ty + h * uy, pz + s1 * tz + h * uz), (py + s0 * ty + h * uy, pz + s0 * tz + h * uz)]
            sk = prism_yz(pts, KW0 - 3.0, KW1 + 1.0).intersect(cp)
            sk = max(sk.Solids(), key=lambda q: q.Volume())
            main = main.cut(sk)
            skins.append(sk)
            meta.append(dict(c=ci, mid=(py + (s0 + s1) / 2 * ty, pz + (s0 + s1) / 2 * tz), w=s1 - s0, F=per_flank * share / (math.pi / 2)))
    main = max(main.Solids(), key=lambda q: q.Volume())
    d = F.OUT / "C_UP"
    d.mkdir(parents=True, exist_ok=True)
    step = d / "C_UP_seat.step"
    a = cq.Assembly(name="seat")
    a.add(main, name="wing")
    for i, sk in enumerate(skins):
        a.add(sk, name=f"strip{i}")
    a.save(str(step))
    loads = []
    for i, mt in enumerate(meta):
        fs = F.faces(step, f"strip{i}")
        want = mt["w"] * KW
        ok = [f for f in fs if f["type"] in ("plane", "cylinder") and abs(f["area"] - want) < 0.3 * want]
        top = min(ok, key=lambda f: math.hypot(f["c"][1] - mt["mid"][0], f["c"][2] - mt["mid"][1]))
        assert math.hypot(top["c"][1] - mt["mid"][0], top["c"][2] - mt["mid"][1]) < 0.3, (i, top["c"], mt["mid"])
        loads.append({"faces": [top["ref"]], "type": "pressure", "pressure_MPa": round(mt["F"] / top["area"], 3)})
    fw = F.faces(step, "wing")
    # the keyhole wall is a plate carried on its edges by the wing beyond the head pocket: held at the coupon's cut planes 8 mm either
    # side of the axis in depth and at the upper block's lower end
    hold = KF._cut_planes(fw, [(2, ZS - 8.0), (2, ZS + 8.0)]) + [f["ref"] for f in fw if f["type"] == "plane" and f["n"] == (0, -1, 0) and f["c"][1] < YS[1] - 9]
    assert len(hold) >= 3, hold
    refine = [{"center_mm": [x, c["P_yz"][0], c["P_yz"][1]], "radius_mm": 1.1, "size_mm": round(max(min(b / 3.0, 0.2), 0.08), 3)}
              for c in contacts() for x in (KW0 + 0.95, KW0 + KW / 2, KW1 - 0.95)]
    st = {"parts": {"wing": {"material": ASA}, **{f"strip{i}": {"material": ASA} for i in range(len(skins))}},
          "fixtures": [{"faces": hold, "type": "fixed"}], "loads": loads, "margin": 2, "contact_tolerance_mm": 0.001,
          "mesh": {"size_mm": 1.2, "refine": refine}}
    KF.fresh("C_UP")
    r = F.solve("C_UP", step, st)
    r.update(seat="gothic arch, flank r %.2f" % rf if rf else "90 degree V, flat flanks", seat_load_N=round(W_SEAT, 1), per_flank_N=round(per_flank, 1),
             hertz=hz, nominal_bearing_MPa=round(W_SEAT / (2 * R * KW), 1), need="peak von Mises (Gauss points) under 32 MPa / 2 (ASA across layers, SF 2)")
    pk = r.get("peak_gauss_MPa") or 0
    r["concentration_vs_nominal"] = round(pk / r["nominal_bearing_MPa"], 2) if pk else None
    r["pass"] = bool(pk and ASA["yield_MPa"] / pk >= 2.0)
    return r


# ------------------------------------------------------------------ whole wing ---------------------------------------------------------
def _patch_halves(x0, x1, yc, zc, r_out, void):
    """Two thin slabs (x0..x1) of a disc r_out round (yc, zc), less the slot void, split above / below the screw axis with a 0.2 mm gap."""
    disc = KF.box(x0, x1, yc - r_out, yc + r_out, zc - r_out, zc + r_out).intersect(cq.Solid.makeCylinder(r_out, x1 - x0, V(x0, yc, zc), V(1, 0, 0)))
    disc = disc.cut(void)
    return [disc.intersect(box(x0 - 1, x1 + 1, yc - 9, yc + 9, zc + 0.1, zc + 9)), disc.intersect(box(x0 - 1, x1 + 1, yc - 9, yc + 9, zc - 9, zc - 0.1))]


def wing_model(tag):
    """The wing plus 0.2 mm contact slabs where the heads and lands bear (split above / below the axis), as one solid."""
    w = KF.load("wing_L_base")
    wb = w.BoundingBox()
    m = w
    for ys in YS:
        void = box(KW0 + 0.5, KW1 - 0.5, ys - 8, ys + 8, ZS - 6, ZS + 6).cut(w)      # the slot's section through the wall (a prism along x)
        heads = _patch_halves(KW1, KW1 + 0.2, ys, ZS, SH["head_r"], _through(void, KW1 - 0.5, KW1 + 0.5))
        lands = [box(PF - 0.2, PF, ys - WM["PAD_H"] - 0.25, ys - WM["PAD_H"] + SEAT["land_flat"] - 0.05, ZS + 0.1, ZS + SEAT["land_d_half"]),
                 box(PF - 0.2, PF, ys - WM["PAD_H"] - 0.25, ys - WM["PAD_H"] + SEAT["land_flat"] - 0.05, ZS - SEAT["land_d_half"], ZS - 0.1)]
        for s in heads + lands:
            m = m.fuse(s)
    m = m.clean()
    return KF.save(f"{tag}_wing", m), wb


def _through(void, x0, x1):
    """The slot void (a prism along x through the wall) stretched to x0..x1."""
    vb = void.BoundingBox()
    cut = void.intersect(box(vb.xmin + 0.1, vb.xmin + 0.2, vb.ymin - 1, vb.ymax + 1, vb.zmin - 1, vb.zmax + 1))
    pr = cut.translate(V(x0 - (vb.xmin + 0.1), 0, 0))
    n = int(math.ceil((x1 - x0) / 0.1)) + 1
    out = pr
    for k in range(1, n):
        out = out.fuse(pr.translate(V(0.1 * k, 0, 0)))
    return out.clean()


def _wing_case(tag, extra_loads=()):
    step, wb = wing_model(tag)
    fs = F.faces(step)
    near = lambda f, y, z, tol: abs(f["c"][1] - y) < tol and abs(f["c"][2] - z) < tol
    fx, names = [], []
    up = YS[1]
    # upper seat flanks: the faces the shank touches at home (V flanks or arcs), one roller each
    for i, c in enumerate(contacts()):
        (py, pz) = c["P_yz"]
        cand = [f for f in fs if f["type"] in ("plane", "cylinder") and KW0 + 2 < f["c"][0] < KW1 - 2 and math.hypot(f["c"][1] - py, f["c"][2] - pz) < 1.2 and f["area"] < 40]
        assert cand, ("no flank face near", py, pz)
        f = min(cand, key=lambda f: math.hypot(f["c"][1] - py, f["c"][2] - pz))
        fx.append({"faces": [f["ref"]], "type": "roller"})
        names.append(f"upper seat flank {'+d' if i == 0 else '-d'}")
    # lower neck: its two flats at the shank's own width (depth only), one roller (the shank pushes on one or the other)
    neck = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] in ((0, 0, 1), (0, 0, -1)) and KW0 + 2 < f["c"][0] < KW1 - 2 and abs(abs(f["c"][2] - ZS) - R) < 0.05 and abs(f["c"][1] - (YS[0] + 0.6)) < 1.2]
    assert len(neck) == 2, neck
    fx.append({"faces": neck, "type": "roller"})
    names.append("lower neck (depth)")
    for ys, nm in ((YS[1], "upper"), (YS[0], "lower")):
        for half, zc in (("+d side", ZS - 2.4), ("-d side", ZS + 2.4)):
            hd = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (1, 0, 0) and abs(f["c"][0] - (KW1 + 0.2)) < 0.05 and abs(f["c"][1] - ys) < 4.6 and (f["c"][2] - ZS) * (zc - ZS) > 0]
            ld = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (-1, 0, 0) and abs(f["c"][0] - (PF - 0.2)) < 0.05 and abs(f["c"][1] - (ys - WM["PAD_H"])) < 1.5 and (f["c"][2] - ZS) * (zc - ZS) > 0]
            assert hd and len(ld) == 1, (nm, half, len(hd), len(ld))
            # one face per screw half holds x (two rigid faces would pinch the wall over its own micron-size Poisson growth, which the real
            # steel shank and printed pad take up): the land, both ways. Pushing (+x) = the land carries it; pulling (-x) = the head does.
            fx.append({"faces": ld, "type": "roller"})
            names.append(f"{nm} land / head, {half}")
    seat = [f for f in fs if f["type"] == "plane" and f["n"] == (0, -1, 0) and abs(f["c"][0] - 120.3) < 0.5 and abs(f["c"][2] + 48.46) < 0.5 and f["c"][1] < -190 and 15 < f["area"] < 40]
    assert len(seat) == 1, [(f["area"], f["c"]) for f in seat]
    loads = [{"faces": [seat[0]["ref"]], "type": "force", "vector_N": [0, round(W_SEAT, 2), 0]}]
    loads += [dict(l, faces=[_floor(fs)]) for l in extra_loads]
    refine = [{"center_mm": [(KW0 + KW1) / 2, c["P_yz"][0], c["P_yz"][1]], "radius_mm": 3.5, "size_mm": 0.6} for c in contacts()[:1]] + \
             [{"center_mm": [(KW0 + KW1) / 2, YS[0], ZS], "radius_mm": 3.5, "size_mm": 0.8}]
    # contacts push, they never pull: solve, drop every head or land half that comes out pulling, solve again (active set by hand), up to 4 times
    active = list(range(len(fx)))
    for it in range(5):
        st = {"material": ASA, "fixtures": [fx[i] for i in active], "loads": loads, "margin": 2, "mesh": {"size_mm": 4.0, "refine": refine}}
        KF.fresh(tag)
        r = F.solve(tag, step, st)
        res = json.loads((F.OUT / tag / "result.json").read_text())
        reac = dict(zip(active, _reactions(res)))
        pull = []
        if not pull:
            break
        active = [i for i in active if i not in pull]
    r["active_set_rounds"] = it + 1
    r["contacts"] = [dict(where=names[i], reaction_N=reac.get(i), **({"open": True} if i not in active else {})) for i in range(len(fx))]
    flank = [names[i] for i in active if "flank" in names[i] and reac[i][1] > 0.5]
    up_share = sum(math.hypot(*reac[i]) for i in active if "upper" in names[i])
    lo_share = sum(math.hypot(*reac[i]) for i in active if "lower" in names[i])
    held = [f for i in active for f in fx[i]["faces"]] + [seat[0]["ref"]] + [l["faces"][0] for l in loads[1:]]
    r["body_peak_MPa"] = body_peak(tag, held, 0.6)
    r.update(flank_pulling=flank, contact_force_upper_lower_N=[round(up_share, 1), round(lo_share, 1)], seat_load_N=round(W_SEAT, 1),
             need="body stress 0.6 mm or more from the contact faces: SF >= 2 (ASA across layers); every contact pushing")
    r["pass"] = bool(r["body_peak_MPa"] and ASA["yield_MPa"] / r["body_peak_MPa"]["MPa"] >= 2.0 and not flank and r.get("ok") is not None)
    return r


def body_peak(case, refs, inset):
    """Peak nodal von Mises at least `inset` mm from the named faces (the contacts and load faces, where a held or loaded model peaks)."""
    import numpy as np
    import vtk
    from scipy.spatial import cKDTree
    from vtk.util.numpy_support import vtk_to_numpy as n
    d = F.OUT / case
    res = json.loads((d / "result.json").read_text())
    nf = res["measurements"]["named_faces"]
    ords = {nf[r]["ordinal"] for r in refs if r in nf}
    raw = (d / "result.glb").read_bytes()
    import struct
    jl = struct.unpack("<I", raw[12:16])[0]
    gl = json.loads(raw[20:20 + jl])
    binary = raw[20 + jl + 8:]
    prim = gl["meshes"][0]["primitives"][0]["attributes"]

    def arr(name, w):
        acc = gl["accessors"][prim[name]]
        view = gl["bufferViews"][acc["bufferView"]]
        return np.frombuffer(binary, np.float32, acc["count"] * w, view.get("byteOffset", 0) + acc.get("byteOffset", 0)).reshape(-1, w).astype(float)
    scale = gl["meshes"][0]["extras"]["deformation_scale"]
    at = arr("POSITION", 3) - scale * arr("_DISPLACEMENT", 3)
    at = np.c_[at[:, 0], -at[:, 2], at[:, 1]] * 1000.0
    face = arr("_FACE", 1)[:, 0].round().astype(int)
    pts = at[np.isin(face, [o - 1 for o in ords])]                  # the glb's face ids count from 0, the refs' ordinals from 1
    rd = vtk.vtkXMLUnstructuredGridReader()
    rd.SetFileName(str(d / "result.vtu"))
    rd.Update()
    g = rd.GetOutput()
    P = n(g.GetPoints().GetData())
    vm = n(g.GetPointData().GetArray("von_mises"))
    far = cKDTree(pts).query(P)[0] > inset
    k = int(np.argmax(np.where(far, vm, -1)))
    return dict(MPa=round(float(vm[k]), 2), at_mm=[round(float(v), 2) for v in P[k]], inset_mm=inset, contact_points=int(len(pts))) if far.any() else None


def _floor(fs):
    f = max((f for f in fs if f["type"] == "plane" and f["n"] == (0, 0, -1) and f["c"][2] > 0), key=lambda f: f["area"])
    return f["ref"]


def _reactions(res):
    m = res.get("measurements", {})
    for key in ("fixtures", "supports"):
        if key in m:
            return [tuple(round(v, 2) for v in s.get("reaction_N", (0, 0, 0))) for s in m[key]]
    out = []
    for k in ("fixtures", "supports"):
        if k in res:
            return [tuple(round(v, 2) for v in s.get("reaction_N", (0, 0, 0))) for s in res[k]]
    return out


def W1():
    return _wing_case("W1")


def W2(sign=1):
    return _wing_case("W2" if sign > 0 else "W2b", [{"type": "force", "vector_N": [0, 0, sign * round(G4, 2)]}])


def A_pad(case, ys, force):
    b_ = KF.load("A_base")
    bb = b_.BoundingBox()
    x0, y0, y1 = 100.0, ys - 25.0, ys + 25.0
    m = b_.intersect(box(x0, bb.xmax + 1, max(y0, bb.ymin + 0.01), min(y1, bb.ymax - 0.01), bb.zmin - 1, bb.zmax + 1))
    m = max(m.Solids(), key=lambda q: q.Volume())
    step = KF.save(f"{case}_pad", m)
    fs = F.faces(step)
    return m, step, fs, (x0, y0, y1, bb)


def A_UP():
    """A's upper pad: the seat load (205 N +y) plus the 4 g twist share (20 N in d) on the insert bore; 50 mm of A round it held at its cuts."""
    m, step, fs, (x0, y0, y1, bb) = A_pad("A_UP", YS[1], None)
    bore = [f for f in fs if f["type"] == "cylinder" and 113.5 < f["c"][0] < 121.5 and abs(f["c"][1] - YS[1]) < 1.0 and f["area"] > 50]
    hold = KF._cut_planes(fs, [(0, x0), (1, y0), (1, y1)])
    assert bore and len(hold) >= 2, (len(bore), len(hold))
    st = {"material": ASA, "fixtures": [{"faces": hold, "type": "fixed"}], "loads": [{"faces": [f["ref"] for f in bore], "type": "force", "vector_N": [0, round(W_SEAT, 1), round(G4 / 2, 1)]}],
          "margin": 2, "mesh": {"size_mm": 2.0, "refine": [{"center_mm": [PF - 2, YS[1], ZS], "radius_mm": 6, "size_mm": 0.8}]}}
    return KF._run("A_UP", step, st, 2.0, dict(load_N=[0, round(W_SEAT, 1), round(G4 / 2, 1)]))


def A_LUG():
    """A's lock lug on the lower pad: the lock preload (170 N, -y, the screw pulls the lug toward the wing's bottom end) on its insert bore."""
    m, step, fs, (x0, y0, y1, bb) = A_pad("A_LUG", YS[0], None)
    bore = [f for f in fs if f["type"] == "cylinder" and abs(f["c"][0] - 120.3) < 1.0 and abs(f["c"][2] + 48.46) < 1.0 and f["area"] > 20]
    hold = KF._cut_planes(fs, [(0, x0), (1, y1)] + ([(1, y0)] if y0 > bb.ymin + 0.01 else []))
    assert bore and len(hold) >= 2, ([(f["type"], f["area"], f["c"]) for f in fs if f["type"] == "cylinder" and abs(f["c"][0] - 120.3) < 3], len(hold))
    st = {"material": ASA, "fixtures": [{"faces": hold, "type": "fixed"}], "loads": [{"faces": [f["ref"] for f in bore], "type": "force", "vector_N": [0, -PRELOAD, 0]}],
          "margin": 2, "mesh": {"size_mm": 2.0, "refine": [{"center_mm": [120.3, YS[0] - 3, -48.46], "radius_mm": 6, "size_mm": 0.7}]}}
    return KF._run("A_LUG", step, st, 2.0, dict(load_N=[0, -PRELOAD, 0]))


CASES = {"C_UP": C_UP, "W1": W1, "W2": W2, "W2b": lambda: W2(-1), "A_UP": A_UP, "A_LUG": A_LUG}


def main(names):
    sp = V2 / "state" / "fea_seat.json"
    out = json.loads(sp.read_text()) if sp.exists() else {}
    for n in names:
        r = CASES[n]()
        out[n] = r
        print(n, json.dumps({k: r.get(k) for k in ("ok", "seat", "hertz", "peak_gauss_MPa", "peak_MPa", "sf", "disp_mm", "concentration_vs_nominal", "contacts",
                                                   "body_peak_MPa", "flank_pulling", "contact_force_upper_lower_N", "active_set_rounds", "mesh", "pass", "error", "findings")}, default=str))
        sp.write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1:] or list(CASES))
