"""Connector and fastener hole audit (rev12; runs on rev11 too for the baseline).

Every connector, gland, vent, bulkhead, switch, Powerpole and screw in the layout tables gets a registry entry built
FROM THE LAYOUT (not typed by hand), with the bought part's hole spec. Each entry is then found in the B-rep:

  round holes   scripts/hole_inventory.py lists every concave cylinder/cone axis in the part; the entry must match an
                axis (parallel, within 0.3 mm) carrying a bore in the spec's diameter range. Checked: diameter, through
                or blind depth, ligament (least distance from the hole's faces to any unrelated face of the part:
                seal groove, outer wall, other hole) >= 1.2 mm (three 0.4 mm lines), and that every part on one fastener
                axis is coaxial within 0.2 mm (bar -> cover -> shell insert; adapter -> shell; lid -> base; pack -> A).
  openings      Powerpole windows and wire holes, the sensor STEMMA slot, the Starlink DC slot: the bought part's
                body (or the cable's section) swept through the opening must not touch the part (overlap < 0.05 mm3).
  completeness  any connector in the layout tables without an entry, or an entry without a hole, FAILS.

    .venv/bin/python scripts/audit_holes.py rev12      # or rev11
Writes reports/<rev>/holes_audit.md and .json.
"""
from __future__ import annotations

import importlib
import json
import math
import sys
from pathlib import Path

import numpy as np

REV = sys.argv[1] if len(sys.argv) > 1 else "rev12"
sys.path.insert(0, str(Path(__file__).resolve().parent))
importlib.import_module(f"{REV}_layout")                    # patches layout_p1 / rev10_layout first
import cadquery as cq                                       # noqa: E402
import build_A_v41_cq as A                                  # noqa: E402
import build_p1_cq as M                                     # noqa: E402
import layout_A_v41 as LA                                   # noqa: E402
import layout_p1 as L                                       # noqa: E402
import rev10_layout as R                                    # noqa: E402
import hole_inventory as HI                                 # noqa: E402
from OCP.BRepExtrema import BRepExtrema_DistShapeShape      # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP = ROOT / "step" / REV
TAG = {"rev11": "p1r11", "rev12": "p1r12", "rev13": "p1r13"}[REV]
OUT = ROOT / "reports" / REV if REV in ("rev12", "rev13") else ROOT / "reports" / "rev12" / "t2c" / f"{REV}_baseline"
LIG_MIN = 1.2            # mm: three 0.4 mm extrusion lines (FDM min supported wall, ISO/ASTM 52910 class guidance)
AX_TOL = 0.3             # mm: registry axis to B-rep axis
COAX_TOL = 0.2           # mm: parts on one fastener axis

# --- hole specs of the bought parts (diameter mm; FDM allowance +0.2..+0.6 over the part's panel cutout) ---
SPEC = {
    "M12 x 1.5 (vent / gland)": (12.2, 12.7, "M12 x 1.5 thread: panel hole >= 12.2 (Amphenol LTW VENT-PS1 drawing: 12.2 +0.2)"),
    "12 mm bulkhead (switch / USB-C)": (12.1, 12.7, "12 mm panel cutout (E-Switch PV series 12 mm; USB-C panel extension '12 mm cutout' listing)"),
    "RP-SMA bulkhead": (6.5, 7.0, "1/4-36 UNS (6.35) thread: 6.5-6.6 typ."),
    "M16 x 1.5 (blank plug)": (16.2, 16.7, "M16 x 1.5 thread: panel hole >= 16.2"),
    "M3 clearance": (3.3, 3.6, "ISO 273 medium 3.4"),
    "M4 clearance": (4.4, 4.8, "ISO 273 medium 4.5"),
    "M3 x 5.7 insert": (3.9, 4.1, "CNC Kitchen M3 x 5.7 standard: 4.0 hole, >= 6.7 deep"),
    "M4 x 8.1 insert": (5.5, 5.7, "CNC Kitchen M4 x 8.1 standard: 5.6 hole, >= 9.1 deep"),
    "M2.5 x 4 insert": (3.5, 3.7, "CNC Kitchen M2.5 x 4 standard: 3.6 hole, >= 5.0 deep"),
    "M12 vent cap clearance": (21.0, 30.0, "vent cap about 19-20 dia (measure on arrival)"),
    "22 mm": (21.0, 30.0, ""),
}
CSK_M3 = (6.0, 7.0)      # ISO 10642 M3 head 5.54-6.72


def ld(n):
    p = STEP / f"dome_{TAG}_{n}.step"
    return cq.importers.importStep(str(p)).val()


def to_d(shape_h):
    return A.oriented(A.to_dish(shape_h))


def z_of_h(h):
    return -9.5 - h


# ------------------------------------------------------------------ registry (from the layout tables) ---------------
def registry():
    reg = []

    def rnd(id_, what, part, p, d, spec, through=True, depth=None, lig=LIG_MIN, axis_group=None, note=""):
        reg.append(dict(id=id_, kind="round", what=what, part=part, p=list(map(float, p)), d=list(map(float, d)), spec=spec,
                        through=through, depth=depth, lig=lig, group=axis_group, note=note))

    # rear ports (A shell rear face, axis along +y)
    port_spec = {"breather vent M12": "M12 x 1.5 (vent / gland)", "PV gland M12": "M12 x 1.5 (vent / gland)",
                 "RP-SMA bulkhead (camera WiFi)": "RP-SMA bulkhead", "power switch 12 mm IP67 LED": "12 mm bulkhead (switch / USB-C)",
                 "AudioMoth USB-C 12 mm": "12 mm bulkhead (switch / USB-C)"}
    for pt in L.PORTS:
        h = L.h_of(L.Y_TAIL, pt["u"])
        rnd(f"port: {pt['name']}", pt["name"], "a_shell", (pt["x"], L.Y_TAIL, z_of_h(h)), (0, 1, 0), port_spec[pt["name"]])
    # sensor vent through the cover; cap clearance through the stand bar
    v = R.SENSOR_VENT
    rnd("sensor vent M12 (cover)", v.get("part", "M12 membrane vent"), "a_cover", (v["x"], v["y"], 0), (0, 0, 1), "M12 x 1.5 (vent / gland)")
    rnd("sensor vent cap (stand bar)", "vent cap clearance", "stand_bar", (v["x"], v["y"], 0), (0, 0, 1), "M12 vent cap clearance", lig=1.2)
    # well cover: blanked M16 (Ethernet)
    for g in LA.GLANDS:
        rnd(f"well cover: {g['name']}", "M16 x 1.5 sealing plug", "well_cover", (g["x"], g["y"], 0), (0, 0, 1), "M16 x 1.5 (blank plug)")
    # cover screws: bar (front four) -> cover -> shell insert
    front = [(x, y) for x, y in L.COVER_SCREWS if y > -60.0]
    for x, y in L.COVER_SCREWS:
        grp = f"cover screw ({x:.2f}, {y:.2f})"
        if (x, y) in front:
            rnd(f"{grp}: stand bar", "M3 x 16 ISO 7380 button head", "stand_bar", (x, y, 0), (0, 0, 1), "M3 clearance", axis_group=grp)
        rnd(f"{grp}: cover", "M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear)", "a_cover", (x, y, 0), (0, 0, 1), "M3 clearance", axis_group=grp)
        rnd(f"{grp}: shell insert", "M3 x 5.7 heat-set insert", "a_shell", (x, y, 0), (0, 0, 1), "M3 x 5.7 insert", through=False, depth=6.7, axis_group=grp)
    # adapter screws: adapter csk -> shell insert
    for x, y in L.BOSSES_ADAPTER:
        if y < L.Y_SPLIT:
            grp = f"adapter screw ({x:.1f}, {y:.1f})"
            rnd(f"{grp}: adapter", "M3 x 8 ISO 10642 csk", "adapter", (x, y, 0), (0, 0, 1), "M3 clearance", axis_group=grp)
            rnd(f"{grp}: shell insert", "M3 x 5.7 heat-set insert", "a_shell", (x, y, 0), (0, 0, 1), "M3 x 5.7 insert", through=False, depth=6.7, axis_group=grp)
    # Pi stack posts
    for x, y in L.PI_HOLES:
        rnd(f"Pi post ({x:.1f}, {y:.1f})", "M2.5 x 6 into an M2.5 x 4 heat-set insert", "a_shell", (x, y, 0), (0, 0, 1), "M2.5 x 4 insert", through=False, depth=5.0)
    # pack screw (M4 x 30 along the block into A's insert), both sides
    t = L.THUMB
    for sx, side in ((1, "r"), (-1, "l")):
        hh = L.D - t["n"]
        grp = f"pack screw {side.upper()}"
        rnd(f"{grp}: pack block", "M4 x 30 ISO 4762", f"b_side_{side}", (sx * t["x"], 0, z_of_h(hh)), (0, 1, 0), "M4 clearance", axis_group=grp)
        rnd(f"{grp}: A insert", "M4 x 8.1 heat-set insert", "a_shell", (sx * t["x"], 0, z_of_h(hh)), (0, 1, 0), "M4 x 8.1 insert", through=False, depth=9.1, axis_group=grp)
    # pack lid screws: lid csk -> base insert
    for sx, side in ((1, "r"), (-1, "l")):
        for x, y in L.PACK_LID["screws"]:
            grp = f"pack lid {side.upper()} ({sx * x:.1f}, {y:.1f})"
            rnd(f"{grp}: lid", "M3 x 8 ISO 10642 csk", f"b_side_{side}_lid", (sx * x, y, 0), (0, 0, 1), "M3 clearance", axis_group=grp)
            rnd(f"{grp}: base insert", "M3 x 5.7 heat-set insert", f"b_side_{side}", (sx * x, y, 0), (0, 0, 1), "M3 x 5.7 insert", through=False, depth=6.7, axis_group=grp)
    # hinge leaf screws into captured nuts (bar side; the panel side is at the panel's angle, matched by pattern below)
    k = L.STAND
    py, _ = k["hinge"]
    hw = k["hw"]
    for sx in (1, -1):
        cx = sx * sum(hw["x"]) / 2
        for dx in (-hw["holes_dx"], hw["holes_dx"]):
            rnd(f"hinge screw bar ({cx + dx:.1f})", "M4 x 8 ISO 7380 into captured M4 nut", "stand_bar", (cx + dx, py + hw["holes_du"], 0), (0, 0, 1), "M4 clearance")
    reg.append(dict(id="hinge screws panel (4, Southco 17.8 x 28 pattern)", kind="pattern", what="M4 x 8 into captured M4 nuts",
                    part="stand_panel", spec="M4 clearance", count=4, pitch=(hw["holes_dx"] * 2, None)))
    # openings: Powerpole windows + wire holes, STEMMA slot, Starlink DC slot
    p = L.PP
    for sx, side in ((1, "r"), (-1, "l")):
        mir = (lambda s: s) if sx == 1 else (lambda s: s.mirror("YZ"))
        reg.append(dict(id=f"Powerpole A {side.upper()}: housing in its window", kind="body", part="a_shell",
                        body=to_d(mir(M.pp_housing("a"))), what="Anderson PP15/45 pair (housing)"))
        reg.append(dict(id=f"Powerpole A {side.upper()}: wire hole through the back lip", kind="body", part="a_shell",
                        body=to_d(mir(M.pp_box(-1.7, L.PP_A["s"][1] - 0.5, L.PP_A["s"][1] + p["lip"] + 0.5))), what="2 x 14 AWG leads"))
        lip_s = L.PP_B["s"][0] - p["lip"]
        reg.append(dict(id=f"Powerpole B {side.upper()}: housing in its window", kind="body", part=f"b_side_{side}",
                        body=to_d(mir(M.pp_housing("b"))), what="Anderson PP15/45 pair (housing)"))
        reg.append(dict(id=f"Powerpole B {side.upper()}: wire hole through the back lip", kind="body", part=f"b_side_{side}",
                        body=to_d(mir(M.pp_box(-1.7, lip_s - 0.5, L.PP_B["s"][0] + 0.5))), what="2 x 14 AWG leads"))
    sc = R.J["sensor_chamber"]
    sl = sc["slot"]
    x1 = sc["outer"][1]
    cab = M.box(x1 - 3.0, x1 + 1.0, sl["y"] - 2.5, sl["y"] + 2.5, L.h_of(0, sl["u"] + 1.25), L.h_of(0, sl["u"] - 1.25))
    reg.append(dict(id="sensor STEMMA QT cable slot (chamber +x wall)", kind="body", part="a_cover", body=to_d(cab),
                    what="STEMMA QT / Qwiic cable, plug body passes before fitting (cable 1.0 x 4 flat; checked 5 x 2.5)"))
    if "well_cover_slot" in R.J.get("fixes", {}):
        ws = R.J["fixes"]["well_cover_slot"]
        cab = M.box(ws["x"][0] + 0.75, ws["x"][1] - 0.75, ws["y"][0] + 0.75, ws["y"][1] - 0.75, LA.WELL["h1"] - 5, LA.WELL["h1"] + 10)
        reg.append(dict(id="Starlink DC pigtail slot (well cover)", kind="body", part="well_cover", body=to_d(cab),
                        what="Starlink Mini DC lead, butyl-sealed (6.5 x 10.5 section checked)"))
    return reg


def expected_connectors():
    """What must have an entry: every connector named in the layout tables."""
    names = [f"port: {pt['name']}" for pt in L.PORTS]
    names += ["sensor vent M12 (cover)", "sensor vent cap (stand bar)"]
    names += [f"well cover: {g['name']}" for g in LA.GLANDS]
    names += [f"Powerpole {ab} {s}: housing in its window" for ab in "AB" for s in "RL"]
    names += [f"Powerpole {ab} {s}: wire hole through the back lip" for ab in "AB" for s in "RL"]
    names += ["sensor STEMMA QT cable slot (chamber +x wall)", "Starlink DC pigtail slot (well cover)"]
    return names


# ------------------------------------------------------------------ checks ------------------------------------------
def overlap(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float("nan")


def hole_ligament(shape, faces):
    """least distance from the hole's faces to any face that neither touches them along an edge nor at a vertex"""
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
    emap = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, emap)
    adj = []
    for f in faces:
        for e in f.Edges():
            if emap.Contains(e.wrapped):
                adj += list(emap.FindFromKey(e.wrapped))
    hv = [v.wrapped for f in faces for v in f.Vertices()]
    comp = cq.Compound.makeCompound(faces)
    hb = comp.BoundingBox()
    best, at = math.inf, None
    for g in shape.Faces():
        if any(g.wrapped.IsSame(f.wrapped) for f in faces) or any(g.wrapped.IsSame(a) for a in adj):
            continue
        gb = g.BoundingBox()
        gap = max(gb.xmin - hb.xmax, hb.xmin - gb.xmax, gb.ymin - hb.ymax, hb.ymin - gb.ymax, gb.zmin - hb.zmax, hb.zmin - gb.zmax, 0)
        if gap > min(best, 5.0):
            continue
        ds = BRepExtrema_DistShapeShape(comp.wrapped, g.wrapped)
        if not ds.IsDone():
            continue
        val = ds.Value()
        if val < 0.02 and any(v.IsSame(w.wrapped) for v in hv for w in g.Vertices()):
            continue            # tangent neighbour meeting at a vertex (fillet run-out), not a ligament
        if val < best:
            pt = ds.PointOnShape2(1)
            best, at = val, (round(pt.X(), 2), round(pt.Y(), 2), round(pt.Z(), 2), g.geomType())
    return best, at


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    reg = registry()
    parts = sorted({e["part"] for e in reg})
    shapes = {n: ld(n) for n in parts}
    inv = {n: HI.inventory(s, with_ligament=False) for n, s in shapes.items()}
    rows, axes = [], {}
    for e in reg:
        s = shapes[e["part"]]
        if e["kind"] == "body":
            vv = overlap(e["body"], s)
            ok = vv < 0.05
            rows.append(dict(id=e["id"], part=e["part"], what=e["what"], ok=ok,
                             result=f"opening clear (overlap {vv:.3f} mm3)" if ok else f"BLOCKED: {vv:.2f} mm3 of the part is in the way"))
            continue
        if e["kind"] == "pattern":
            lo, hi, _ = SPEC[e["spec"]]
            hs = [h for h in inv[e["part"]] if h.through and any(lo / 2 - 0.05 <= sg[1] <= hi / 2 + 0.05 for sg in h.segs if sg[0] == "cyl")]
            ok = len(hs) >= e["count"]
            if ok:
                ligs = [hole_ligament(s, h.faces)[0] for h in hs]
                ok = min(ligs) >= LIG_MIN
            rows.append(dict(id=e["id"], part=e["part"], what=e["what"], ok=ok,
                             result=f"{len(hs)} through holes in range" + (f", least ligament {min(ligs):.2f}" if hs else "")))
            continue
        lo, hi, src = SPEC[e["spec"]]
        p, d = np.array(e["p"]), np.array(e["d"]) / np.linalg.norm(e["d"])
        cand = [h for h in inv[e["part"]] if abs(abs(h.d.dot(d)) - 1) < 1e-3 and h.dist(p) < AX_TOL]
        segs = [(h, sg) for h in cand for sg in h.segs if sg[0] == "cyl"]
        if not segs:
            rows.append(dict(id=e["id"], part=e["part"], what=e["what"], ok=False, result="NO HOLE on this axis"))
            continue
        nominal = (lo + hi) / 4
        h, sg = min(segs, key=lambda hs: abs(hs[1][1] - nominal))
        dia = 2 * sg[1]
        msgs, ok = [f"dia {dia:.2f} (spec {lo}-{hi})"], lo - 1e-6 <= dia <= hi + 1e-6
        if not ok:
            msgs.append("DIAMETER OUT OF SPEC")
        if e["through"]:
            if not h.through:
                ok = False
                msgs.append("NOT THROUGH")
            else:
                msgs.append("through")
        else:
            depth = sum(s_[4] - s_[3] for s_ in h.segs if s_[0] == "cyl" and abs(s_[1] - sg[1]) < 1e-3)
            msgs.append(f"depth {depth:.1f} (>= {e['depth']})")
            if depth < e["depth"] - 1e-6:
                ok = False
                msgs.append("TOO SHALLOW")
        lig, at = hole_ligament(s, h.faces)
        msgs.append(f"ligament {lig:.2f}" + (f" to {at[3].lower()} at ({at[0]}, {at[1]}, {at[2]})" if at else ""))
        if lig < e["lig"]:
            ok = False
            msgs.append(f"LIGAMENT < {e['lig']}")
        csk = [s_ for s_ in h.segs if s_[0] == "cone"]
        if csk:
            msgs.append(f"countersink dia {2 * csk[0][2]:.2f}")
        if e["group"]:
            axes.setdefault(e["group"], []).append((e["part"], h.p, h.d))
        rows.append(dict(id=e["id"], part=e["part"], what=e["what"], ok=ok, result="; ".join(msgs), source=src))
    # coaxial chains
    for g, lst in axes.items():
        ref = lst[0]
        off = max(np.linalg.norm((q - ref[1]) - (q - ref[1]).dot(ref[2]) * ref[2]) for _, q, _ in lst[1:]) if len(lst) > 1 else 0.0
        rows.append(dict(id=f"{g}: coaxial", part=" -> ".join(x[0] for x in lst), what="fastener axis", ok=off <= COAX_TOL,
                         result=f"axes within {off:.3f} mm"))
    # completeness
    have = {r["id"] for r in rows}
    for n in expected_connectors():
        if n not in have:
            rows.append(dict(id=f"registry: {n}", part="-", what="connector in the layout", ok=False, result="NO ENTRY: connector without a checked hole"))
    n_fail = sum(not r["ok"] for r in rows)
    lines = [f"# Connector and fastener hole audit, Dome P1 {REV}", "",
             f"`scripts/audit_holes.py {REV}` on `step/{REV}/`. Registry built from the layout tables; every connector named "
             "there must have an entry and every entry a hole. Ligament: least distance from the hole's faces to any unrelated "
             f"face of the part, minimum {LIG_MIN} mm (three 0.4 mm lines).", "",
             f"**{len(rows)} checks, {n_fail} failures.**", "",
             "| Check | Part | Bought part | Result | |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['part']} | {r['what']} | {r['result']} | {'PASS' if r['ok'] else '**FAIL**'} |")
    lines += ["", "Hole specs: " + "; ".join(f"{k}: {v[0]}-{v[1]} ({v[2]})" for k, v in SPEC.items() if v[2])]
    (OUT / "holes_audit.md").write_text("\n".join(lines) + "\n")
    (OUT / "holes_audit.json").write_text(json.dumps(rows, indent=1, default=str))
    print(f"{len(rows)} checks, {n_fail} failures -> {OUT / 'holes_audit.md'}")
    for r in rows:
        if not r["ok"]:
            print("  FAIL", r["id"], "|", r["result"])
    return n_fail


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
