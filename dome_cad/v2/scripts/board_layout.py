"""Reads the PCB session's floorplan (~/dome-a-pcb/state/placement/layout_*.json) for the enclosure: band depth D, screw posts,
rests, and the heat parts it asks the lid for (stepped charger-FET blocks, inductor pedestals). Board frame Xb / Yb (mm, Yb 0 = band
lower edge) to A's frame: x = Xb - 87, y = Yb - 54.5. Read-only: never writes into the PCB session's files.

V19 (handoff 5 Dec 2026, ~/dome-a-pcb/out/cad_V19/HANDOFF_TO_CAD.md) adds, when the layout names an outline file and the PCB session
has written its CAD package next to it (out/cad_<option>/board_model_<option>.json):
  outline   the board polygon (outline file, "D" / "D-8" filled in), corner radius R 1.0 at every vertex (handoff s2, MEC-006)
  screws    with the hole spec and the brass-standoff flag per post (D-081)
  connectors body box, height, mating face, plug direction, plug room (+ h range) per header
  keepouts  the cable keep-out volumes (PV plug and leads, Ethernet route, post S20 circle, Pi plug room, AudioMoth notch)
  parts     every part's body box and height (435 for V19), for the clash checks against the lid's blocks
The model file is cross-checked against the layout (posts, rests, D, outline) and refused if they disagree."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

X0, Y0 = -87.0, -54.5
_BUNDLED = Path(__file__).resolve().parents[1] / "pcb_inputs"            # copy of the few files needed, for a computer without the board repo
PCB_ROOT = Path(os.environ["DOME_PCB_ROOT"]) if os.environ.get("DOME_PCB_ROOT") else next((p for p in (Path(__file__).resolve().parents[3] / "dome_a_board", Path.home() / "dome-a-pcb", _BUNDLED) if (p / "state" / "placement").exists()), _BUNDLED)
PCB = PCB_ROOT / "state" / "placement"


def to_a(xb, yb):
    return (xb + X0, yb + Y0)


def _rect(r):
    (x0, y0), (x1, y1) = to_a(r["xb0"], r["yb0"]), to_a(r["xb1"], r["yb1"])
    return (x0, x1, y0, y1)


def rect_a(r4):
    """[xb0, yb0, xb1, yb1] -> enclosure (x0, x1, y0, y1)"""
    return _rect(dict(xb0=r4[0], yb0=r4[1], xb1=r4[2], yb1=r4[3]))


def part_rect(lay, ref):
    """Body rectangle and height of one part, from its module file (modules at rot 0 only; anything else returns None)."""
    for m in lay["modules"]:
        f = PCB / "modules" / f"{m['module']}.json"
        if not f.exists():
            continue
        md = json.loads(f.read_text())
        for p in md.get("parts", []):
            if p.get("ref") == ref:
                if m.get("rot", 0) != 0 or p.get("rot", 0) != 0 or m.get("mirror"):
                    return None
                # module x runs against Xb (board session, 4 Dec: L1001 is at Xb 173.3 = 166 + 22.38 - 15.05, not 166 + 15.05)
                cx, cy = m["xb"] + md["bounding_box"]["w"] - p["x"], m["yb"] + p["y"]
                w, l = p["w"], p["l"]
                return dict(rect=_rect(dict(xb0=cx - w / 2, yb0=cy - l / 2, xb1=cx + w / 2, yb1=cy + l / 2)), h=p["h"], part=p["part"])
    return None


def _num(v, D):
    if isinstance(v, (int, float)):
        return float(v)
    return float(eval(str(v), {"__builtins__": {}}, {"D": D}))   # "D" or "D-8" in the outline file


def load(path, extra_pedestals=("L1001",)):
    path = Path(path).expanduser()
    if not path.exists() and (PCB / path.name).exists():
        path = PCB / path.name
    raw = path.read_bytes()
    lay = json.loads(raw)
    out = dict(file=str(path), sha256=hashlib.sha256(raw).hexdigest(), D=float(lay["board"]["h"]), superseded=lay.get("SUPERSEDED"),
               posts=[(s["id"], *to_a(s["xb"], s["yb"])) for s in lay["screws"]],
               rests=[(r["id"], *to_a(r["xb"], r["yb"])) for r in lay["rests"]], heat=[])
    for st in lay.get("lid_steps", []):                       # one machined block, two levels: inner over the FETs, outer over the ceramics round them
        out["heat"].append(dict(name="step_" + "_".join(st["fets"]), levels=[(_rect(st["outer"]), st["outer"]["clear_mm"], st["outer"]["pad_mm"]),
                                                                           (_rect(st["inner"]), st["inner"]["clear_mm"], st["inner"]["pad_mm"])]))
    for i, pd in enumerate(lay.get("pedestals", [])):
        out["heat"].append(dict(name=f"pedestal_{pd.get('ref', i)}", levels=[(_rect(pd), pd["clear"], 1.0)]))
    for ref in extra_pedestals:                               # optional (board session, 3 Dec: helps L1001, its one accepted over-limit case)
        if any(ref in json.dumps(pd) for pd in lay.get("pedestals", [])):
            continue                                          # the file carries it (board session, 4 Dec): read, never computed
        p = part_rect(lay, ref)
        if p:
            x0, x1, y0, y1 = p["rect"]
            out["heat"].append(dict(name=f"pedestal_{ref}", optional=True, levels=[((x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5), p["h"] + 0.75, 0.75)]))
    # ---- V19: outline and the CAD package
    of = lay.get("outline_file")
    if of and (PCB_ROOT / of).exists():
        ol = json.loads((PCB_ROOT / of).read_text())
        D = out["D"]
        out["outline_name"] = ol.get("name")
        out["outline_xb_yb"] = [(_num(a, D), _num(b, D)) for a, b in ol["polygon"]]
        out["outline"] = [to_a(a, b) for a, b in out["outline_xb_yb"]]
        opt = lay.get("option", "").split("_")[0]
        mf = PCB_ROOT / "out" / f"cad_{opt}" / f"board_model_{opt}.json"
        if mf.exists():
            m = json.loads(mf.read_text())
            # the model is the PCB session's machine-readable handoff; refuse it if it disagrees with the layout it was made from
            bad = []
            if abs(m["board"]["D"] - D) > 1e-6:
                bad.append("D")
            if [(s["id"], s["xb"], s["yb"]) for s in m["screws"]] != [(s["id"], s["xb"], s["yb"]) for s in lay["screws"]]:
                bad.append("screws")
            if [(r["id"], r["xb"], r["yb"]) for r in m["rests"]] != [(r["id"], r["xb"], r["yb"]) for r in lay["rests"]]:
                bad.append("rests")
            if [tuple(map(float, p)) for p in m["board"]["outline_xb_yb"]] != out["outline_xb_yb"]:
                bad.append("outline")
            if bad:
                raise SystemExit(f"{mf} disagrees with {path} on: {', '.join(bad)}")
            out["model_file"] = str(mf)
            out["thickness"] = m["board"]["thickness_mm"]
            out["corner_r"] = 1.0                             # handoff s2: V10 draws no radius; the KiCad outline rounds every vertex to R 1.0 (MEC-006)
            out["screws"] = [dict(s, x=to_a(s["xb"], s["yb"])[0], y=to_a(s["xb"], s["yb"])[1]) for s in m["screws"]]
            out["connectors"] = m["connectors"]
            out["keepouts"] = m["cable_keepouts"]
            out["height_limits"] = m.get("height_limits", [])
            out["parts"] = m["parts"]
            out["panel_tabs"] = m.get("panel_tabs", [])
            out["fiducials"] = m.get("fiducials", [])
    return out


if __name__ == "__main__":
    import sys
    r = load(sys.argv[1] if len(sys.argv) > 1 else PCB / "layout_V19_D89.75.json")
    print(json.dumps({k: (v if k not in ("parts",) else f"{len(v)} parts") for k, v in r.items()}, indent=1)[:6000])
