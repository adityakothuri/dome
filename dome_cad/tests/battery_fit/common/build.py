"""Battery fit tests: build one variant from its layout.json.

Printed parts come from the rev10 builders (scripts/build_p1_cq.py, build_rev10_cq.py) pointed at the variant's table
by vfit.load(); the adapter and well cover are rev10's STEPs, unchanged (A's tip is the same in every variant). Bought
parts, batteries, leads and zones come from vfit.bought().

Writes <variant>/step/<part>.step (dish frame; each printed part re-imported and checked as one valid solid),
<variant>/step/assembly.step (every part, coloured; the Starlink STEP is not included: insert it at the origin), and
<variant>/build.json (part list with volumes, areas, masses, centres).

Run: .venv/bin/python tests/battery_fit/common/build.py <variant> [...]
"""
import json
import sys
import time
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vfit as V  # noqa: E402
import deep_builders as DB  # noqa: E402

A, M, B10, L = V.A, V.M, V.B10, V.L
T0 = time.time()


def log(m):
    print(f"[{time.time() - T0:6.1f}s] {m}", flush=True)


def export(shape_d, path):
    """STEP out, re-import, require one valid solid with positive volume."""
    from OCP.ShapeFix import ShapeFix_Shape
    f = ShapeFix_Shape(shape_d.wrapped)
    f.Perform()
    for t in (shape_d, cq.Shape.cast(shape_d.wrapped.Reversed()), cq.Shape.cast(f.Shape())):
        cq.exporters.export(cq.Workplane().add(t), str(path))
        back = cq.importers.importStep(str(path)).val()
        if back.Volume() > 0 and len(back.Solids()) == 1 and back.isValid():
            return back
    raise RuntimeError(f"{path.name}: STEP re-import is not one valid solid")


def printed_parts():
    """name -> solid in the h frame (adapter / well cover: loaded from rev10, already in the dish frame -> converted)."""
    P = {}
    log("A shell (rev10 builder, depth-following copy)")
    sh = DB.build_a_shell()
    for c in V.side_port_holes():
        sh = sh.cut(c)
    P["a_shell"] = A.largest(sh.clean(), "shell") if V.F.get("side_ports") else sh
    log("A cover + sensor chamber (rev10 builder)")
    c = DB.build_a_cover().fuse(B10.sensor_chamber())          # = build_rev10_cq.build_a_cover on the deep cover
    v = V.R.SENSOR_VENT
    c = c.cut(cq.Solid.makeCylinder(v["hole_r"], 10, cq.Vector(v["x"], v["y"], L.D - 6)))
    P["a_cover"] = A.largest(c.clean(), "cover")
    log("heat plate")
    P["heat_plate"] = M.build_heat_plate()
    log("side pack")
    sb, sl = DB.build_side_pack()
    for c in V.pack_extra_cuts():
        sb = sb.cut(c)
    sb = A.largest(sb.clean(), "pack base")
    P["b_side_r"], P["b_side_r_lid"] = sb, sl
    P["b_side_l"], P["b_side_l_lid"] = A.oriented(sb.mirror("YZ")), A.oriented(sl.mirror("YZ"))
    log("kickstand panel (folded) + hinge bar")
    P["stand_panel"] = M.build_stand_panel(L.STAND["phi_folded"])
    P["stand_bar"] = B10.build_stand_bar()
    for n in ("adapter", "well_cover"):
        P[n] = A.to_h(cq.importers.importStep(str(V.ROOT / "step" / "rev10" / f"dome_p1r10_{n}.step")).val())
    return P


def main(variant):
    V.load(variant)
    out = V.FIT / variant / "step"
    out.mkdir(parents=True, exist_ok=True)
    log(f"{variant}: A_X {L.A_X} D {L.D} X_OUT {L.X_OUT} PACK_FRONT {L.PACK_FRONT}")
    P = printed_parts()
    BO = V.bought()
    for n, (s, grp, m, col) in list(BO.items()):           # printed items that live with the bought ones (barrel clips)
        if grp == "printed":
            P[n.replace(": ", "_").replace(" ", "_").replace("(", "").replace(")", "")] = s
            del BO[n]
    rec = {"variant": variant, "printed": {}, "bought": {}}
    asm = cq.Assembly(name=f"battery_fit_{variant}")
    for n, s in P.items():
        d = V.to_d(s) if n not in ("adapter", "well_cover") else A.oriented(A.to_dish(s))
        back = export(d, out / f"{n}.step")
        rec["printed"][n] = dict(file=f"step/{n}.step", volume_mm3=back.Volume(), area_mm2=back.Area(), valid=back.isValid(),
                                 n_solids=len(back.Solids()), centre_h=list(A.to_h(back).Center().toTuple()),
                                 material="aluminium 3 mm" if n == "heat_plate" else "ASA (print)")
        asm.add(back, name=n, color=cq.Color(*(V.LPURPLE if "clip" in n else V.GREY), 1.0))
        log(f"  {n}: {back.Volume() / 1000:.1f} cm3, valid {back.isValid()}")
    for n, (s, grp, m, col) in BO.items():
        d = V.to_d(s)
        rec["bought"][n] = dict(group=grp, mass_g=m, volume_mm3=d.Volume(), centre_h=list(s.Center().toTuple()))
        asm.add(d, name=n.replace(":", "").replace("/", "_"), color=cq.Color(*col, 1.0))
    asm.save(str(out / "assembly.step"))
    (V.FIT / variant / "build.json").write_text(json.dumps(rec, indent=1))
    log(f"wrote {len(P)} printed STEPs + assembly.step ({(out / 'assembly.step').stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    for v in sys.argv[1:] or V.VARIANTS:
        main(v)
