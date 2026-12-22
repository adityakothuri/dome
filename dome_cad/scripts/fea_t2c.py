"""Stress cases for the rev12 production audit, solved with text-to-cad (`cad step solve`: netgen C3D10 + CalculiX 2.23).

Faces are picked by geometry from `cad step solve <step>` (type, centre, normal, area), not by number, so a case reruns on
a rebuilt part. Run with the isolated text-to-cad env (`source ~/dome/tools/cad_env.sh`; `cad` on PATH):

    .venv/bin/python scripts/fea_t2c.py k7            # one case, or: all
Results: reports/rev12/t2c/fea/<case>/{study.json,result.json,stress.png,displacement.png,result.vtu}, summary.json.

Material (rev11 FEA, reports/rev11/audit/fea/fealib.py): ASA PolyLite E 2379 MPa, nu 0.35; yield 32 MPa across layers
(the conservative value for any load that opens layer lines), 43.8 in-plane; x 0.65 at 60 C. Aluminium 6061-T6 E 68.9 GPa.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
import os
REV = os.environ.get("FEA_REV", "rev12")               # rev12 (ASA) or rev13 (final PETG print)
TAG = {"rev12": "p1r12", "rev13": "p1r13"}[REV]
OUT = ROOT / "reports" / "rev12" / "t2c" / "fea" if REV == "rev12" else ROOT / "reports" / REV / "fea"
ST = ROOT / "step" / REV
ASA = {"name": "ASA PolyLite (yield across layers)", "E_MPa": 2379, "nu": 0.35, "yield_MPa": 32, "density_t_per_mm3": 1.07e-9}
STEEL = {"name": "A2 stainless / zinc steel leaf", "E_MPa": 193000, "nu": 0.29, "yield_MPa": 210, "density_t_per_mm3": 7.9e-9}
PETG = {"name": "Bambu PETG Basic (E X-Y; lowest published tensile as yield)", "E_MPa": 1460, "nu": 0.38, "yield_MPa": 32,
        "density_t_per_mm3": 1.27e-9}   # Bambu PETG Basic TDS V2.0 (E 1460 X-Y / 1120 Z); tensile 32 +-4 (retailer listing) as yield; nu assumed
AL = {"name": "6061-T6", "E_MPa": 68900, "nu": 0.33, "yield_MPa": 240, "density_t_per_mm3": 2.7e-9}
PRINT = PETG if os.environ.get("FEA_MAT", "ASA" if REV == "rev12" else "PETG") == "PETG" else ASA
ASA = PRINT   # every case below uses ASA as "the printed material"
LINE = re.compile(r"^\s+(?P<ref>\S.*?/face \d+)\s+(?P<area>[\d.]+) mm\^2\s+at \((?P<c>[^)]*)\)\s+(?P<type>\w+)(?:, normal (?P<n>\([^)]*\)|\S+))?")


def faces(step: Path, occurrence: str | None = None) -> list[dict]:
    cmd = ["cad", "step", "solve", str(step)] + (["--occurrence", occurrence] if occurrence else [])
    txt = subprocess.run(cmd, capture_output=True, text=True).stdout
    out = []
    for ln in txt.splitlines():
        m = LINE.match(ln)
        if not m:
            continue
        n = m["n"].rstrip(",") if m["n"] else None
        if n:
            n = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}.get(n) or \
                tuple(float(v) for v in n.strip("()").split(","))
        out.append(dict(ref=m["ref"], area=float(m["area"]), c=np.array([float(v) for v in m["c"].split(",")]), type=m["type"], n=n))
    if not out:
        raise RuntimeError(f"no faces listed for {step}:\n{txt[:2000]}")
    return out


def pick(fs, type_=None, near=None, tol=0.6, n=None, area=None, z=None):
    r = []
    for f in fs:
        if type_ and f["type"] != type_:
            continue
        if near is not None and np.linalg.norm(f["c"][:2] - np.array(near[:2])) > tol:
            continue
        if z is not None and abs(f["c"][2] - z) > 0.05:
            continue
        if n is not None and (f["n"] is None or np.dot(f["n"], n) < 0.99):
            continue
        if area is not None and not (area[0] <= f["area"] <= area[1]):
            continue
        r.append(f["ref"])
    return r


def solve(case: str, step: Path, study: dict) -> dict:
    d = OUT / case
    d.mkdir(parents=True, exist_ok=True)
    (d / "study.json").write_text(json.dumps(study, indent=1))
    p = subprocess.run(["cad", "step", "solve", str(step), "--study", str(d / "study.json"), "--out", str(d), "--json"],
                       capture_output=True, text=True)
    (d / "stderr.log").write_text(p.stderr)
    r = json.loads((d / "result.json").read_text()) if (d / "result.json").exists() else json.loads(p.stdout or "{}")
    m = r.get("measurements", {})
    s = dict(case=case, ok=r.get("ok"), peak_MPa=m.get("max_von_mises_MPa"), peak_gauss_MPa=m.get("max_von_mises_gauss_MPa"),
             sf=m.get("safety_factor"), disp_mm=m.get("max_displacement_mm"), applied_N=m.get("applied_force_N"),
             reaction_N=m.get("reaction_force_N"), mesh=m.get("mesh"), refined=m.get("refined"),
             findings=[(f.get("code"), f.get("severity")) for f in r.get("findings", [])], error=r.get("error"))
    (d / "summary.json").write_text(json.dumps(s, indent=1, default=str))
    return s


def groove_opening(vtu: Path, z_floor: float = -94.3) -> dict:
    """seal-gap opening (mm, away from the shell = -z) of the groove-floor nodes, by region"""
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy
    r = vtk.vtkXMLUnstructuredGridReader()
    r.SetFileName(str(vtu))
    r.Update()
    g = r.GetOutput()
    P = vtk_to_numpy(g.GetPoints().GetData())
    U = vtk_to_numpy(g.GetPointData().GetArray("displacement"))
    sel = np.abs(P[:, 2] - z_floor) < 0.05
    p, uz = P[sel], -U[sel, 2]
    reg = {"all": np.ones(len(p), bool), "sides (|x|>60, -130<y<-55)": (np.abs(p[:, 0]) > 60) & (p[:, 1] < -55) & (p[:, 1] > -130),
           "tail (y<-180)": p[:, 1] < -180, "front (y>-15)": p[:, 1] > -15}
    out = {k: round(float(uz[m].max()), 3) for k, m in reg.items() if m.any()}
    k = int(np.argmax(uz))
    out["worst_at"] = [round(float(v), 1) for v in p[k, :2]]
    return out


# ------------------------------------------------------------------ cases --------------------------------------------
def k7(pressure=0.58, tag=""):
    """cover seal: cord reaction on the groove floor (0.93 N/mm over the 1.6 mm groove = 0.58 MPa, the rev11 upper bound;
    0.37 N/mm = 0.23 MPa lower), cover held at its screws only (no plate, no hinge bar: the worst case)"""
    import cadquery as cq
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import importlib; importlib.import_module(f"{REV}_layout")
    import layout_p1 as L
    step = ST / f"dome_{TAG}_a_cover.step"
    fs = faces(step)
    groove = pick(fs, "plane", n=(0, 0, 1), z=-94.3, area=(500, 5000))
    seats = []
    for x, y in L.COVER_SCREWS:
        cone = pick(fs, "cone", near=(x, y))
        seats += cone if cone else pick(fs, "cylinder", near=(x, y), area=(20, 60))
    assert len(groove) == 1 and len(seats) == len(L.COVER_SCREWS), (groove, seats)
    st = {"material": ASA, "fixtures": [{"faces": seats, "type": "fixed"}],
          "loads": [{"faces": groove, "type": "pressure", "pressure_MPa": pressure}],
          "checks": [{"kind": "displacement", "limit_mm": 0.3}], "margin": 2}
    s = solve("k7_cover_seal" + tag, step, st)
    s["groove_opening_mm"] = groove_opening(OUT / ("k7_cover_seal" + tag) / "result.vtu")
    (OUT / ("k7_cover_seal" + tag) / "summary.json").write_text(json.dumps(s, indent=1, default=str))
    return s


CASES = {"k7": k7, "k7_low": lambda: k7(0.23, "_low")}


def k7_bar(pressure=0.58, tag=""):
    """K7 with the hinge bar on the cover's front strip (bonded: the cord pushes the cover INTO the bar, so the contact
    is in compression), held at the bar's four screw bores and the cover's countersunk seats"""
    import cadquery as cq
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import importlib
    R12 = importlib.import_module(f"{REV}_layout")
    import layout_p1 as L
    d = OUT / ("k7_cover_bar" + tag)
    d.mkdir(parents=True, exist_ok=True)
    step = d / "cover_bar.step"
    a = cq.Assembly(name="k7bar")
    a.add(cq.importers.importStep(str(ST / f"dome_{TAG}_a_cover.step")).val(), name="cover")
    a.add(cq.importers.importStep(str(ST / f"dome_{TAG}_stand_bar.step")).val(), name="bar")
    a.save(str(step))
    fc, fb = faces(step, "cover"), faces(step, "bar")
    groove = pick(fc, "plane", n=(0, 0, 1), z=-94.3, area=(500, 5000))
    seats = []
    for x, y in L.COVER_SCREWS:
        if (x, y) in R12.FRONT_SCREWS:
            seats += pick(fb, "cylinder", near=(x, y), area=(10, 200))
        else:
            seats += pick(fc, "cone", near=(x, y))
    st = {"parts": {"cover": {"material": ASA}, "bar": {"material": ASA}}, "fixtures": [{"faces": seats, "type": "fixed"}],
          "loads": [{"faces": groove, "type": "pressure", "pressure_MPa": pressure}],
          "checks": [{"kind": "displacement", "limit_mm": 0.3}], "margin": 2}
    s = solve("k7_cover_bar" + tag, step, st)
    s["groove_opening_mm"] = groove_opening(d / "result.vtu")
    (d / "summary.json").write_text(json.dumps(s, indent=1, default=str))
    return s


CASES.update({"k7_soft": lambda: k7(0.14, "_soft"),
              "k7_bar": k7_bar, "k7_bar_low": lambda: k7_bar(0.23, "_low"), "k7_bar_soft": lambda: k7_bar(0.14, "_soft")})


def k1_panel():
    """K1 kickstand panel (folded frame) with the two Southco leaves modelled as 3 mm steel plates bonded over their contact
    patch (x 19..57 each side, y -80..-66, on the panel's leaf face z -102) and held rigid there (as rev11 K1's rigid patch);
    loaded at the rounded foot with the largest force the hinges pass before they slip: N = 2 x 2.7 N m x 1.2 / 120.1 mm =
    54 N at beta 22.1 deg -> 50.0 N toward the cover side (+z), 20.3 N along the panel (+y), plus 10 N sideways (x)."""
    import math
    import cadquery as cq
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    d = OUT / "k1_panel"
    d.mkdir(parents=True, exist_ok=True)
    pstep = d / "panel_folded.step"
    if not pstep.exists():
        import importlib
        importlib.import_module(f"build_{REV}_cq")
        import build_p1_cq as M
        import build_A_v41_cq as A
        if REV == "rev12":
            pan = A.oriented(A.to_dish(M.build_stand_panel(180.0)))
        else:   # the logo's small B-spline faces break netgen's face mapping: a 0.8 mm pocket over the logo's whole bounding
                # box instead (removes more than the logo: conservative)
            B13 = importlib.import_module("build_rev13_cq")
            pan = A.oriented(A.to_dish(B13._PANEL11(180.0))).cut(cq.Solid.makeBox(100.0, 22.4, 0.8, cq.Vector(-50.0, -141.2, -102.0)))
        cq.exporters.export(cq.Workplane().add(pan), str(pstep))
    step = d / "panel_leaves.step"
    a = cq.Assembly(name="k1")
    a.add(cq.importers.importStep(str(pstep)).val(), name="panel")
    for sx, nm in ((1, "leaf_r"), (-1, "leaf_l")):
        x0, x1 = sorted((sx * 19.0, sx * 57.0))
        a.add(cq.Solid.makeBox(x1 - x0, 14.0, 3.0, cq.Vector(x0, -80.0, -105.0)), name=nm)
    a.save(str(step))
    fp = faces(step, "panel")
    foot = [f["ref"] for f in fp if f["type"] == "cylinder" and f["area"] > 1000]
    leaves = [f["ref"] for nm in ("leaf_r", "leaf_l") for f in faces(step, nm) if f["n"] == (0, 0, -1)]
    assert len(foot) == 1 and len(leaves) == 2, (foot, leaves)
    N = 2 * 2.7 * 1.2 * 1000 / 120.1
    b = math.atan(48.7 / 120.1)
    st = {"parts": {"panel": {"material": ASA}, "leaf_r": {"material": STEEL}, "leaf_l": {"material": STEEL}},
          "fixtures": [{"faces": leaves, "type": "fixed"}],
          "loads": [{"faces": foot, "type": "force", "vector_N": [10.0, round(N * math.sin(b), 2), round(N * math.cos(b), 2)]}],
          "margin": 2}
    return solve("k1_panel", step, st)


def k2_bar():
    """K2 captured-nut pockets in the hinge bar (rev11 K2): at hinge slip each leaf screw pulls its nut toward the leaf with
    270 N; the leaf, clamped on the bar's outer face, takes it back through the 3.1 mm skin between pocket and outer face
    (a pry is a couple: the bar as a whole sees only the hinge's net force). Outer face held, 270 N on each pocket floor."""
    step = ST / f"dome_{TAG}_stand_bar.step"
    fs = faces(step)
    outer = pick(fs, "plane", n=(0, 0, -1), area=(3000, 6000))
    floors = pick(fs, "plane", n=(0, 0, 1), area=(25, 35))
    assert len(outer) == 1 and len(floors) == 4, (outer, floors)
    st = {"material": ASA, "fixtures": [{"faces": outer, "type": "fixed"}],
          "loads": [{"faces": [f], "type": "force", "vector_N": [0, 0, -270.0]} for f in floors], "margin": 2}
    return solve("k2_bar_nuts", step, st)


def k4_pack(side_force=50.0):
    """K4 side pack pried sideways: 50 N pulling the pack's far (front) end away from A (+x). The pack is held where A holds
    it: the dovetail lip's two 45 deg flanks (bearing on the groove's lips) and the M4 screw bore in the connector block."""
    step = OUT / "k4_pack_pry" / "pack_healed.step"     # rev12 pack, coplanar faces merged (netgen failed on the raw STEP)
    if not step.exists():
        import cadquery as cq
        from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
        raw = cq.importers.importStep(str(ST / f"dome_{TAG}_b_side_r.step")).val()
        if REV != "rev12":   # logo -> a 0.4 mm pocket over its bounding box (conservative; netgen can't map the logo faces)
            raw = cq.importers.importStep(str(ROOT / "step" / "rev12" / "dome_p1r12_b_side_r.step")).val().cut(
                cq.Solid.makeBox(0.4, 90.2, 20.4, cq.Vector(136.0, -151.8, -69.9)))
        u = ShapeUpgrade_UnifySameDomain(raw.wrapped, True, True, True)
        u.Build()
        k = cq.Shape.cast(u.Shape())
        for f in [f for f in k.Faces() if f.geomType() == "CONE"]:   # blunt the lid-boss cone apexes (netgen fails on them)
            bb = f.BoundingBox()
            k = k.cut(cq.Solid.makeCylinder(0.5, 1.2, cq.Vector(bb.center.x, bb.center.y, bb.zmin - 0.6)))
        step.parent.mkdir(parents=True, exist_ok=True)
        cq.exporters.export(cq.Workplane().add(k), str(step))
    fs = faces(step)
    flanks = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] is not None and abs(abs(f["n"][2]) - 0.71) < 0.02
              and f["n"][0] > 0.6 and f["area"] > 300]
    screw = [f["ref"] for f in fs if f["type"] == "cylinder" and abs(f["c"][0] - 71.0) < 0.3 and f["area"] > 200]
    front = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 1, 0) and f["c"][1] > -22 and f["area"] > 3000]
    assert len(flanks) == 2 and len(screw) == 1 and len(front) == 1, (flanks, screw, front)
    st = {"material": ASA, "fixtures": [{"faces": flanks + screw, "type": "fixed"}],
          "loads": [{"faces": front, "type": "force", "vector_N": [side_force, 0, 0]}], "margin": 2,
          "mesh": {"size_mm": 3.0}}
    return solve("k4_pack_pry", step, st)


CASES.update({"k1": k1_panel, "k2": k2_bar, "k4": k4_pack})


def k4_pack_lid(side_force=50.0):
    """K4 with the lid on (as used: four M3 screws close the box). Lid bonded to the wall tops (it sits on them; bonding
    overstates the four-screw joint), same fixtures and load as k4."""
    import cadquery as cq
    d = OUT / "k4_pack_lid"
    d.mkdir(parents=True, exist_ok=True)
    base = OUT / "k4_pack_pry" / "pack_healed.step"
    step = d / "pack_lid.step"
    a = cq.Assembly(name="k4lid")
    a.add(cq.importers.importStep(str(base)).val(), name="base")
    a.add(cq.importers.importStep(str(ST / f"dome_{TAG}_b_side_r_lid.step")).val(), name="lid")
    a.save(str(step))
    fs = faces(step, "base")
    flanks = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] is not None and abs(abs(f["n"][2]) - 0.71) < 0.02
              and f["n"][0] > 0.6 and f["area"] > 300]
    screw = [f["ref"] for f in fs if f["type"] == "cylinder" and abs(f["c"][0] - 71.0) < 0.3 and f["area"] > 200]
    front = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 1, 0) and f["c"][1] > -22 and f["area"] > 3000]
    assert len(flanks) == 2 and len(screw) == 1 and len(front) == 1, (flanks, screw, front)
    st = {"parts": {"base": {"material": ASA}, "lid": {"material": ASA}}, "fixtures": [{"faces": flanks + screw, "type": "fixed"}],
          "loads": [{"faces": front, "type": "force", "vector_N": [side_force, 0, 0]}], "margin": 2,
          "mesh": {"size_mm": 3.0}, "contact_tolerance_mm": 0.3}
    return solve("k4_pack_lid", step, st)


CASES.update({"k4_lid": k4_pack_lid})


if __name__ == "__main__":
    want = sys.argv[1:] or ["all"]
    for name, fn in CASES.items():
        if "all" in want or name in want:
            print(json.dumps(fn(), indent=1, default=str))
