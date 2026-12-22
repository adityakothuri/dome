"""Kickstand FEA for the TEDx kit (TEDX_DESIGN.md 10.4 / 18), solved with text-to-cad (`cad step solve`: netgen + CalculiX).

The leg can never see more bending at its root than the hinge passes on: the Southco E6-10-224R-50 slips at 1.6 N m one
way and 2.7 N m the other. So the design load is the hinge's larger slip torque, not the kit's weight (which loads each
hinge to only 0.37-0.47 N m, see reports/tedx/checks.md).

  leg_bend   2.7 N m at the root = 18 N across the tip (150 mm), held at the two M4 insert bores
  leg_side   20 N sideways knock on the tip (weak axis), held at the insert bores
  ear_pry    leg folding (the direction the kit's weight pushes): the fixed leaf heels on its knuckle-side edge, 3.9 mm
             from the screws. RULE: mount each hinge so its 1.6 N m side resists folding -> 410 N on the two M4 nuts,
             the same 410 N down on the pad; A's wall (the coupon's cut faces) held
  ear_pry_abuse  the same with the hinge the wrong way round (2.7 N m): reported, not required
  ear_lift   leg opening: 2.7 N m with the heel at the leaf's far edge (11.1 mm): 243 N on the nuts

Material: Bambu PETG Basic, E 1460 MPa, yield 32 MPa (lowest published tensile, also used across layers).
Run (one at a time; 8 GB machine):  source ~/dome/tools/cad_env.sh && .venv/bin/python scripts/tedx_fea.py all
Writes reports/tedx/fea/<case>/ and reports/tedx/fea/summary.{json,md}.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fea_t2c as F  # noqa: E402  (faces, pick, solve, PETG)

LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
lg, Dv, P = LAY["derived"]["leg"], LAY["derived"], LAY["params"]
F.OUT = ROOT / "reports" / "tedx" / "fea"
ST = ROOT / "step" / "tedx"
PETG = F.PETG
T_SLIP = P["HINGE"]["torque_rev_Nm"]            # 2.7 N m, the larger slip torque
z = lambda f: -6.46 - f  # noqa: E731


def fresh(case):
    """F.solve reads result.json if it exists: move an old one aside so a failed solve can never report a stale result"""
    r = F.OUT / case / "result.json"
    if r.exists():
        r.replace(r.with_name("result_prev.json"))


def stand_step(rail_only=False):
    """FEA model of the stand. The logo pocket is filled back in (netgen cannot map its sub-mm faces) and the part is split
    at the head's inner end and re-fused WITHOUT merging faces, so each head's leaf seat is its own face (no notch).
    rail_only: one rail + its head with the plate and gusset cut away: the conservative model for bending (the plate only
    adds stiffness and starts 40 mm from the root)."""
    import cadquery as cq
    out = F.OUT / ("rail_model.step" if rail_only else "stand_model.step")
    src = ST / "tedx_stand.step"
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        sd, hd = P["STAND"], lg["head"]
        f1 = Dv["TOP"] + sd["gap"]
        top = f1 + sd["plate_t"]
        bx = lambda b: cq.Solid.makeBox(b[1] - b[0], b[3] - b[2], b[5] - b[4], cq.Vector(b[0], b[2], z(b[5])))  # noqa: E731
        s_ = cq.importers.importStep(str(src)).val()
        yc, w = (lg["y0"] + 5.0 + sd["y_top"]) / 2, P["LOGO"]["a_w"]
        s_ = s_.fuse(cq.Solid.makeBox(w + 4, w * 18 / 98 + 4, 1.0, cq.Vector(-w / 2 - 2, yc - w * 9 / 98 - 2, z(top)))).clean()
        if rail_only:
            s_ = s_.intersect(bx([hd[0] - 0.1, hd[1] + 0.1, -300, 50, 40, f1]), tol=1e-4)
            s_ = s_.cut(bx([hd[0] - 1, lg["x0"], -300, hd[2], 40, 120]), tol=1e-4)
            s_ = max(s_.Solids(), key=lambda q: q.Volume())
        a_ = s_.intersect(bx([-300, 300, hd[2], 100, 0, 200]), tol=1e-4)
        b_ = s_.intersect(bx([-300, 300, -400, hd[2], 0, 200]), tol=1e-4)
        s_ = a_.fuse(b_)                                 # no clean(): the seam at y = hd[2] stays, splitting the underside face
        F.OUT.mkdir(parents=True, exist_ok=True)
        cq.exporters.export(cq.Workplane().add(s_), str(out))
    return out


def near(f, x=None, y=None, zz=None, tol=0.6):
    c = f["c"]
    return all(v is None or abs(c[i] - v) < tol for i, v in enumerate((x, y, zz)))


def leg(case, vec, rail_only=True):
    step = stand_step(rail_only)
    fresh(case)
    fs = F.faces(step)
    hd = lg["head"]
    bores = [f["ref"] for f in fs if f["type"] == "cylinder" and any(abs(abs(f["c"][0]) - x) < 0.5 for x in lg["leaf_holes"][0]) and f["area"] < 200]
    tip = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, -1, 0) and abs(f["c"][1] - lg["y0"]) < 0.3]
    seat = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 0, 1) and abs(f["c"][2] - z(lg["f0"])) < 0.05
            and hd[2] - 0.1 < f["c"][1] < hd[3] + 0.1]                      # the head's face on the steel leaf (clamped by the two screws)
    n = 1 if rail_only else 2
    assert len(bores) == 2 * n and len(tip) == n and len(seat) >= n, (bores, tip, seat)
    st = {"material": PETG, "fixtures": [{"faces": bores + seat, "type": "fixed"}],
          "loads": [{"faces": [t], "type": "force", "vector_N": vec} for t in tip], "margin": 2, "mesh": {"size_mm": 2.5 if rail_only else 4.0}}
    return F.solve(case, step, st)


def ear(case, arm_mm, torque=None):
    step = ST / "tedx_coupon_ear.step"
    fresh(case)
    fs = F.faces(step)
    T = (torque or T_SLIP) * 1000.0 / arm_mm
    A = Dv["A_HALF"]
    hold = [f["ref"] for f in fs if f["type"] == "plane" and ((f["n"] == (-1, 0, 0) and abs(f["c"][0] - (A - 4.0)) < 0.2)
                                                             or (f["n"] == (0, -1, 0) and abs(f["c"][1] - (P["TY"] - 13.5)) < 0.2))]
    fl = lg["fixed_leaf"]
    pad = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 0, -1) and abs(f["c"][2] - z(fl[4])) < 0.1 and f["area"] > 300]
    yy = lg["knuckle"][0] + lg["leaf_holes"][1]
    seats = [f["ref"] for f in fs if f["type"] == "plane" and f["n"] == (0, 0, 1) and abs(f["c"][1] - yy) < 1.0
             and any(abs(f["c"][0] - x) < 1.0 for x in lg["leaf_holes"][0]) and f["area"] < 80]
    assert hold and len(pad) == 1 and len(seats) == 2, (hold, pad, seats)
    st = {"material": PETG, "fixtures": [{"faces": hold, "type": "fixed"}],
          "loads": [{"faces": [s], "type": "force", "vector_N": [0, 0, -T / 2]} for s in seats]
          + [{"faces": pad, "type": "force", "vector_N": [0, 0, T]}], "margin": 2, "mesh": {"size_mm": 3.0}}
    r = F.solve(case, step, st)
    r["nut_pull_N_each"] = round(T / 2, 1)
    return r


CASES = {
    "leg_bend": lambda: leg("leg_bend", [0, 0, -T_SLIP * 1000 / lg["length"]]),
    "leg_bend_rev": lambda: leg("leg_bend_rev", [0, 0, T_SLIP * 1000 / lg["length"]]),
    "leg_side": lambda: leg("leg_side", [10.0, 0, 0], rail_only=False),          # 20 N sideways in total, 10 N on each rail tip
    "ear_pry": lambda: ear("ear_pry", 3.9, P["HINGE"]["torque_Nm"]),          # hinge mounted so its 1.6 N m side resists folding (the rule)
    "ear_pry_abuse": lambda: ear("ear_pry_abuse", 3.9),                        # info: hinge the wrong way round, 2.7 N m on the short arm
    "ear_lift": lambda: ear("ear_lift", 11.1),
}
NEED = {"leg_bend": 2.0, "leg_bend_rev": 2.0, "leg_side": 1.5, "ear_pry": 1.5, "ear_lift": 1.5, "ear_pry_abuse": 0.0}


def analytic():
    """hand checks that need no mesh"""
    E, w, h, L = PETG["E_MPa"], lg["w"], lg["h"], lg["length"]
    I_weak = h * w ** 3 / 12
    p_cr = math.pi ** 2 * E * I_weak / (2 * L) ** 2            # cantilever column, K = 2
    m = 4.29                                                    # kg, tedx_build mass table (dish 1.16, 4 packs 2.0, shells, Pi, hardware)
    axial = 9.81 * m / 2 + 50.0 / 2                             # half the weight + half a 50 N hand press, straight down a leg (upper bound)
    return dict(leg_buckling_N=round(p_cr), leg_axial_worst_N=round(axial, 1), buckling_sf=round(p_cr / axial, 1),
                hinge_slip_Nm=[P["HINGE"]["torque_Nm"], T_SLIP], insert_pull_each_N=round(T_SLIP * 1000 / 3.9 / 2),
                insert_note="heat-set M4 inserts and M4 nuts are normally stronger than this in PETG; not tested here")


def main(which):
    out = {}
    names = list(CASES) if which == ["all"] else [] if which == ["report"] else which
    F.OUT.mkdir(parents=True, exist_ok=True)
    sp = F.OUT / "summary.json"
    if sp.exists():
        out = json.loads(sp.read_text()).get("cases", {})
    for n in names:
        r = CASES[n]()
        out[n] = r
        print(n, {k: r.get(k) for k in ("ok", "peak_MPa", "peak_gauss_MPa", "sf", "disp_mm", "applied_N", "error")})
        sp.write_text(json.dumps(dict(cases=out, analytic=analytic()), indent=1, default=str))
    an = analytic()
    L = ["# TEDx kickstand FEA", "", "text-to-cad `cad step solve` (netgen + CalculiX), PETG E 1460 MPa, yield 32 MPa. CAD only; nothing printed.", "",
         "| case | peak von Mises (MPa) | safety factor | needed | max deflection (mm) | result |", "| --- | --- | --- | --- | --- | --- |"]
    for n, r in out.items():
        sf = r.get("sf")
        L.append(f"| {n} | {r.get('peak_gauss_MPa') or r.get('peak_MPa')} | {sf} | {NEED.get(n)} | {r.get('disp_mm')} | "
                 f"{'info only' if not NEED.get(n) else 'PASS' if sf and sf >= NEED[n] else '**FAIL**'} |")
    L += ["", f"Leg as a column (weak axis, fixed-free): buckles at {an['leg_buckling_N']} N; worst axial load {an['leg_axial_worst_N']} N "
          f"(half the 4.29 kg kit + half a 50 N press): SF {an['buckling_sf']}.",
          f"Each M4 insert / nut sees at most {an['insert_pull_each_N']} N when the hinge slips (2.7 N m over the 3.9 mm heel arm). {an['insert_note']}."]
    (F.OUT / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:] or ["all"])
