"""3D gate (run with .venv-cad/bin/python, which has cadquery/OCP).

Exports the populated board STEP (out/<project>.step, board frame: grid origin at the
board corner, STEP y = -board y, board bottom at z 0) and checks every component model:

- height above the board top against the enclosure limit: board.max_height_mm (14)
  everywhere, board.rear_top_entry_max_mm (28) for parts wholly inside y < the rear strip
  edge (the far edge of the rear THT pockets), capped there by the CAD room
  (board.height_profile_mm, interpolated at the part's front edge) less PROFILE_MARGIN. A part's `mated_height_mm` in the block YAML
  (plug + cable exit) overrides its model height when larger;
- the model's plan outline against the room beside the board: plug_room front edge
  (zones.plug_edge.room_mm) and 3 mm on the other three edges;
- the part of each THT model below the board (its leads) lies over that part's own THT pads
  (within LEAD_TOL): catches 3D models offset from their footprint, which would put the
  leads somewhere else in the envelope handed to CAD;
- every placed top-side part has a 3D model, or a `height_mm` (datasheet body height) in its
  YAML, in which case its courtyard box stands in for it.

Also writes out/<project>_envelope.step: the board STEP plus those stand-in boxes, the
keep-out envelope for the enclosure (dome_cad) clearance check.

Writes docs/heights.md (generated) and exits non-zero on a violation.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
KICAD_OUT = Path(os.environ.get("DOME_KICAD", ROOT / "kicad"))
OUT = Path(os.environ.get("DOME_OUT", ROOT / "out"))
BOARD_T = 1.6
SIDE_ROOM = 3.0
LEAD_TOL = 1.0                       # mm, lead box vs THT pad box
PROFILE_MARGIN = 1.5                 # mm kept below the Pi/plate in the rear strip


def label_name(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ""


def component_shapes(step):
    """{ref: [TopoDS_Shape, ...]} for every component in the board STEP."""
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    r.ReadFile(str(step))
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    tops = TDF_LabelSequence()
    st.GetFreeShapes(tops)
    shapes = {}
    for i in range(1, tops.Length() + 1):
        comps = TDF_LabelSequence()
        st.GetComponents_s(tops.Value(i), comps)
        for j in range(1, comps.Length() + 1):
            c = comps.Value(j)
            shapes.setdefault(label_name(c), []).append(st.GetShape_s(c))
    return shapes


def lead_offsets(step, tht_pads):
    """Refs whose model below the board (z < 0) is not over their THT pads, with the lead box."""
    import cadquery as cq
    below = cq.Solid.makeBox(1000, 1000, 50, cq.Vector(-500, -500, -50))
    shapes, bad = component_shapes(step), []
    for ref, pads in tht_pads.items():
        for sh in shapes.get(ref, []):
            cut = cq.Shape.cast(sh).intersect(below)
            if not cut.Solids():
                continue
            bb = cut.BoundingBox()
            x0, y0, x1, y1 = bb.xmin, -bb.ymax, bb.xmax, -bb.ymin
            px0 = min(p[0] for p in pads) - LEAD_TOL
            px1 = max(p[2] for p in pads) + LEAD_TOL
            py0 = min(p[1] for p in pads) - LEAD_TOL
            py1 = max(p[3] for p in pads) + LEAD_TOL
            if x0 < px0 or x1 > px1 or y0 < py0 or y1 > py1:
                bad.append((ref, (x0, y0, x1, y1)))
    return bad


def component_boxes(step):
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    r.ReadFile(str(step))
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    tops = TDF_LabelSequence()
    st.GetFreeShapes(tops)
    boxes = {}
    for i in range(1, tops.Length() + 1):
        comps = TDF_LabelSequence()
        st.GetComponents_s(tops.Value(i), comps)
        for j in range(1, comps.Length() + 1):
            c = comps.Value(j)
            b = Bnd_Box()
            BRepBndLib.Add_s(st.GetShape_s(c), b)
            if b.IsVoid():
                continue
            x0, y0, z0, x1, y1, z1 = b.Get()
            name = label_name(c)
            old = boxes.get(name)
            box = (x0, -y1, z0, x1, -y0, z1)          # back to board y (down)
            if old:
                box = tuple(min(a, b) for a, b in zip(old[:3], box[:3])) + tuple(max(a, b) for a, b in zip(old[3:], box[3:]))
            boxes[name] = box
    return boxes


def room_at(profile, y):
    """Room above the board top at board y, linear between the CAD profile stations."""
    pts = sorted((float(k.lstrip("y")), v) for k, v in profile.items())
    if y <= pts[0][0]:
        return pts[0][1]
    for (ya, ra), (yb, rb) in zip(pts, pts[1:]):
        if y <= yb:
            return ra + (rb - ra) * (y - ya) / (yb - ya)
    return pts[-1][1]


def envelope_step(board_step, fallback, out):
    """Board STEP plus plain boxes for parts without a model: the keep-out envelope for the CAD side."""
    import cadquery as cq
    assy = cq.Assembly(name="dome_a_envelope")
    assy.add(cq.importers.importStep(str(board_step)), name="board")
    for ref, (x0, y0, z0, x1, y1, z1) in fallback:
        box = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, -y1, z0))
        assy.add(box, name=f"{ref}_box", color=cq.Color(0.8, 0.3, 0.3))
    assy.save(str(out), exportType="STEP")


def main():
    data = json.loads((BUILD / "board.json").read_text())
    status = json.loads((BUILD / "placement_status.json").read_text())
    project, bd = data["project"], data["board"]
    W, H = bd["size_mm"]
    staged = set(status["staged"])
    step = OUT / f"{project}.step"
    OUT.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["kicad-cli", "pcb", "export", "step", "--grid-origin", "--subst-models", "-f",
                        "-o", str(step), str(KICAD_OUT / f"{project}.kicad_pcb")], capture_output=True, text=True)
    if not step.exists():
        sys.exit(f"check_3d: STEP export failed\n{r.stdout}\n{r.stderr}")
    boxes = component_boxes(step)
    courtyards, tht_pads = {}, {}
    for fp in json.loads((BUILD / "place_geom.json").read_text()):
        if not fp["bottom"] and not fp["staged"]:
            pads = [(q["at"][0] - q["w"] / 2, q["at"][1] - q["h"] / 2, q["at"][0] + q["w"] / 2, q["at"][1] + q["h"] / 2)
                    for q in fp["pads"] if q["tht"] and q["w"] > 0.9]
            if pads:
                tht_pads[fp["ref"]] = pads
        pts = [q for poly in fp["courtyard"] for q in poly]
        if pts:
            xs, ys = [q[0] for q in pts], [q[1] for q in pts]
            courtyards[fp["ref"]] = (min(xs), min(ys), max(xs), max(ys))
    fallback = []

    lim = bd.get("max_height_mm", 14)
    rear_lim = bd.get("rear_top_entry_max_mm", lim)
    rear_edge = max((p["y"][1] for n, p in bd.get("tht_pockets_mm", {}).items() if n.startswith("rear")), default=0)
    profile = bd.get("height_profile_mm", {})
    front_room = bd.get("zones", {}).get("plug_edge", {}).get("room_mm", SIDE_ROOM)
    rear_room = bd.get("zones", {}).get("rear_plug_edge", {}).get("room_mm", SIDE_ROOM)
    rows, bad, missing = [], [], []
    for b in data["blocks"]:
        for p in b["parts"]:
            ref = p["ref"]
            if ref.startswith("#") or not p.get("fp") or ref in staged:
                continue
            if ref.startswith("TP") and bd.get("test_points_on_bottom"):
                continue
            box = boxes.get(ref)
            if not box:
                # no 3D model (e.g. Molex connectors): courtyard box + datasheet body height
                hgt = p.get("height_mm") or p.get("mated_height_mm")
                if not hgt or ref not in courtyards:
                    missing.append(ref)
                    bad.append(ref)
                    continue
                cx0, cy0, cx1, cy1 = courtyards[ref]
                box = (cx0, cy0, BOARD_T, cx1, cy1, BOARD_T + float(hgt))
                fallback.append((ref, box))
            x0, y0, _, x1, y1, z1 = box
            h_model = z1 - BOARD_T
            h = max(h_model, float(p.get("mated_height_mm", 0)))
            limit = lim
            if y1 <= rear_edge:
                limit = rear_lim if not profile else round(min(rear_lim, room_at(profile, y1) - PROFILE_MARGIN), 1)
            margin = limit - h
            plan_ok = x0 >= -SIDE_ROOM and x1 <= W + SIDE_ROOM and y0 >= -rear_room and y1 <= H + front_room
            rows.append((margin, ref, b["sheet"], h_model, p.get("mated_height_mm"), limit, (x0, y0, x1, y1), plan_ok))
            if margin < 0 or not plan_ok:
                bad.append(ref)
    rows.sort()
    leads = lead_offsets(step, tht_pads)
    bad += [ref for ref, _ in leads]
    lines = ["<!-- Generated by scripts/check_3d.py. Do not edit. -->\n",
             "# Component heights and outline vs the enclosure (checkpoint 3)\n",
             f"- Limit: {lim} mm above the board top everywhere; {rear_lim} mm for parts wholly in "
             f"y < {rear_edge} (rear strip, top-entry plugs), capped by the CAD room at the part's front edge less "
             f"{PROFILE_MARGIN} mm. Mated height (plug + cable) counts where given.",
             f"- Plan: models may reach {front_room} mm past the front edge, {rear_room} mm past the rear edge "
             f"(plug faces) and {SIDE_ROOM} mm past the sides.",
             f"- {len(rows)} top-side parts checked ({len(fallback)} as courtyard boxes with a datasheet "
             f"height: {', '.join(r for r, _ in fallback) or 'none'}); {len(bad)} violations; "
             f"{len(missing)} parts with neither a model nor a height{': ' + ', '.join(missing) if missing else ''}.",
             f"- THT leads below the board vs own pads: {len(tht_pads)} parts checked, "
             + (", ".join(f"**{r} leads at x {b[0]:.1f}..{b[2]:.1f}, y {b[1]:.1f}..{b[3]:.1f} (model offset)**"
                          for r, b in leads) or "all over their pads") + ".\n",
             "| Ref | Sheet | Model height | Mated | Limit | Margin | Plan box (board mm) |", "|---|---|---|---|---|---|---|"]
    for margin, ref, sheet, hm, mated, limit, (x0, y0, x1, y1), ok in rows[:40]:
        lines.append(f"| {ref} | {sheet} | {hm:.1f} | {mated or ''} | {limit} | "
                     f"{'**' if margin < 0 else ''}{margin:.1f}{'**' if margin < 0 else ''} | "
                     f"{x0:.1f}..{x1:.1f}, {y0:.1f}..{y1:.1f}{'' if ok else ' **outside**'} |")
    if len(rows) > 40:
        lines.append(f"\n{len(rows) - 40} more parts with larger margins not listed.")
    docs = OUT if "DOME_OUT" in os.environ else ROOT / "docs"
    (docs / "heights.md").write_text("\n".join(lines) + "\n")
    envelope_step(step, fallback, OUT / f"{project}_envelope.step")
    tallest = max(rows, key=lambda r: r[3]) if rows else None
    print(f"check_3d: {step.name}; {len(rows)} models, {len(bad)} violations"
          + (f" ({', '.join(bad)})" if bad else "") + f", {len(missing)} without a model"
          + (f"; tallest {tallest[1]} {tallest[3]:.1f} mm" if tallest else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
