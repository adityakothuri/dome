"""Reads the PCB session's floorplan (~/dome-a-pcb/state/placement/layout_*.json) for the enclosure: band depth D, screw posts,
rests, and the heat parts it asks the lid for (stepped charger-FET blocks, inductor pedestals). Board frame Xb / Yb (mm, Yb 0 = band
lower edge) to A's frame: x = Xb - 87, y = Yb - 54.5. Read-only: never writes into the PCB session's files."""
from __future__ import annotations

import json
from pathlib import Path

X0, Y0 = -87.0, -54.5
PCB = Path.home() / "dome-a-pcb" / "state" / "placement"


def to_a(xb, yb):
    return (xb + X0, yb + Y0)


def _rect(r):
    (x0, y0), (x1, y1) = to_a(r["xb0"], r["yb0"]), to_a(r["xb1"], r["yb1"])
    return (x0, x1, y0, y1)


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


def load(path, extra_pedestals=("L1001",)):
    lay = json.loads(Path(path).read_text())
    out = dict(file=str(path), D=float(lay["board"]["h"]), superseded=lay.get("SUPERSEDED"),
               posts=[(s["id"], *to_a(s["xb"], s["yb"])) for s in lay["screws"]],
               rests=[(r["id"], *to_a(r["xb"], r["yb"])) for r in lay["rests"]], heat=[])
    for st in lay.get("lid_steps", []):                       # one machined block, two levels: inner over the FETs, outer over the ceramics round them
        out["heat"].append(dict(name="step_" + "_".join(st["fets"]), levels=[(_rect(st["outer"]), st["outer"]["clear_mm"], st["outer"]["pad_mm"]),
                                                                           (_rect(st["inner"]), st["inner"]["clear_mm"], st["inner"]["pad_mm"])]))
    for i, pd in enumerate(lay.get("pedestals", [])):
        out["heat"].append(dict(name=f"pedestal_{i}", levels=[(_rect(pd), pd["clear"], 1.0)]))
    for ref in extra_pedestals:                               # optional (board session, 3 Dec: helps L1001, its one accepted over-limit case)
        if any(ref in json.dumps(pd) for pd in lay.get("pedestals", [])):
            continue                                          # the file carries it (board session, 4 Dec): read, never computed
        p = part_rect(lay, ref)
        if p:
            x0, x1, y0, y1 = p["rect"]
            out["heat"].append(dict(name=f"pedestal_{ref}", optional=True, levels=[((x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5), p["h"] + 0.75, 0.75)]))
    return out


if __name__ == "__main__":
    import sys
    r = load(sys.argv[1] if len(sys.argv) > 1 else PCB / "layout_V16b_D84.json")
    print(json.dumps(r, indent=1))
