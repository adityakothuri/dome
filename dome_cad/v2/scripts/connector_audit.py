"""Connector usability audit (enclosure mega prompt 3.1), block level.

For every external connector, in every pose, four zones are built along the port axis
and tested against the kit (dish slab, A, both B packs), the ground and a 250 mm tree:
  plug    the mating plug body, seated
  stroke  the plug pulled back by its mating stroke (straight path)
  bend    the cable behind the plug out to its minimum bend radius (or a finger, for the button)
  hand    25 mm all round the plug's grip length; for MC4, room for the unlocking tool
A zone fails if any point of it is inside an obstacle. Zones are sampled on a 3 mm grid.

Poses (kit frame: x, y, d; d = mm behind the recess floor):
  P1  standing upright on a table on its lowest face (what the kit rests on with no stand)
  P2a strapped flat to a vertical trunk (250 mm), outer face on the bark
  P2b the same on a trunk leaning back 25 degrees (dish face tilted to the sky)
  P3  lying sky face down on the ground
  P4  carried / packed: nothing may stand proud of the kit's own outline

Run: .venv/bin/python v2/scripts/connector_audit.py
Writes v2/state/connector_audit.md and .json, v2/out/views/ports_<option>.png
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

V2 = Path(__file__).resolve().parent.parent
C = json.loads((V2 / "layout" / "ports.json").read_text())
HAND = C["hand_mm"]
T_OUT = 36.9
TREE_R = 125.0
STEP = 3.0


def frame(dirv):
    a = np.array(dirv, float)
    a /= np.linalg.norm(a)
    u = np.array([0, 0, 1.0])                       # d direction is always square to the ports here
    v = np.cross(a, u)
    return a, u, v


def box_pts(at, dirv, s0, s1, half_u, half_v, shrink=0.2):
    """Sample points of a box running s0..s1 along the port axis, +-half_u in d, +-half_v across."""
    a, u, v = frame(dirv)
    n = lambda lo, hi: np.linspace(lo, hi, max(2, int((hi - lo) / STEP) + 2))
    S, U, Vv = np.meshgrid(n(s0 + shrink, s1), n(-half_u, half_u), n(-half_v, half_v), indexing="ij")
    return np.array(at, float) + S[..., None] * a + U[..., None] * u + Vv[..., None] * v


def in_boxes(P, boxes):
    hit = np.zeros(P.shape[:-1], bool)
    for b in boxes:
        hit |= ((P[..., 0] > b[0]) & (P[..., 0] < b[1]) & (P[..., 1] > b[2]) & (P[..., 1] < b[3]) &
                (P[..., 2] > b[4]) & (P[..., 2] < b[5]))
    return hit


def obstacles(opt):
    k = C["kit"]
    A = k[opt["A"]]
    bl, br = list(k["B_left"]["box"]), list(k["B_right"]["box"])
    if "B_y" in opt:
        bl[2:4] = opt["B_y"]
        br[2:4] = opt["B_y"]
    kit = A + [k["dish"]["box"], bl, br]
    ymin = min(b[2] for b in kit)
    xs = [b[0] for b in A] + [b[1] for b in A]
    xc = (min(xs) + max(xs)) / 2
    return kit, ymin, xc


def pose_hit(pose, P, kit, ymin, xc):
    hit = in_boxes(P, kit)
    if pose == "P1":
        hit |= P[..., 1] < ymin                      # table under the lowest face
    elif pose in ("P2a", "P2b"):
        hit |= (P[..., 0] - xc) ** 2 + (P[..., 2] - (T_OUT + TREE_R)) ** 2 < TREE_R ** 2
    elif pose == "P3":
        hit |= P[..., 2] < -13.0                     # ground under the sky face
    return hit


GRAV = {"P1": (0, -1, 0), "P2a": (0, -1, 0), "P2b": (0, -0.906, 0.423), "P3": (0, 0, -1)}


def audit(opt_id):
    opt = C["options"][opt_id]
    kit, ymin, xc = obstacles(opt)
    rows = []
    for p in opt["ports"]:
        g = C["plugs"][p["plug"]]
        r = g["dia"] / 2
        at, dv = p["at"], p["dir"]
        zones = {
            "plug": box_pts(at, dv, 0, g["len"], r, r),
            "stroke": box_pts(at, dv, g["len"], g["len"] + g["stroke"], r, r),
        }
        tail = g.get("finger", g["bend_r"] + g["cable_od"]) if (g.get("finger") or g["bend_r"]) else 0
        if tail:
            cr = max(g["cable_od"] / 2, 8.0 if g.get("finger") else g["cable_od"] / 2)
            zones["bend"] = box_pts(at, dv, g["len"] + g["stroke"], g["len"] + g["stroke"] + tail, cr, cr)
        if g["grip"]:
            s0 = max(0.0, g["len"] - g["grip"])
            zones["hand"] = box_pts(at, dv, s0, g["len"] + g["stroke"], r + HAND, r + HAND)
        if g["tool"]:
            zones["tool"] = box_pts(at, dv, 0, 25.0, r, r + g["tool"])
        for pose in ("P1", "P2a", "P2b", "P3", "P4"):
            res = {}
            if pose == "P4":
                # packed: the bulkhead (or gland) must not stand proud of the kit's bounding box
                proud = np.array(at, float) + np.array(dv, float) * (37.1 if p["plug"] == "mc4" else g["len"] if g.get("pigtail") else 7.0)
                xs0, xs1 = min(b[0] for b in kit), max(b[1] for b in kit)
                inside = xs0 <= proud[0] <= xs1 and ymin <= proud[1]
                rows.append(dict(opt=opt_id, n=p["n"], pose=pose, plug="y", stroke="-", hand="-", tool="-", bend="-", drip="-",
                                 ok=bool(inside), note="protected inside the kit's outline" if inside else "bulkhead stands proud of the bottom face: it snags and takes the kit's weight when set down"))
                continue
            for zn, P in zones.items():
                res[zn] = not bool(pose_hit(pose, P, kit, ymin, xc).any())
            if g.get("pigtail"):
                # the MC4 is on a 200 mm lead: mated in free air once the gland's exit and bend are clear
                res["hand"] = res["plug"] and res.get("bend", True)
                res["tool"] = res["hand"]
            a = np.array(dv, float) / np.linalg.norm(dv)
            drip = float(np.dot(a, GRAV[pose])) > 0.3 or pose == "P3" or bool(p.get("roofed"))
            yn = lambda k: "-" if k not in res else ("y" if res[k] else "n")
            fails = [k for k, v in res.items() if not v]
            rows.append(dict(opt=opt_id, n=p["n"], pose=pose, plug=yn("plug"), stroke=yn("stroke"), hand=yn("hand"), tool=yn("tool"),
                             bend=yn("bend"), drip="y" if drip else "n", ok=not fails and drip,
                             note=("clear" if not fails else "blocked: " + ", ".join(fails)) + ("" if drip else "; water runs toward the joint")))
    return rows


def draw(opt_id, path):
    opt = C["options"][opt_id]
    kit, ymin, xc = obstacles(opt)
    fig, ax = plt.subplots(figsize=(11, 7.5))
    k = C["kit"]
    for nm, b, c in [("dish", kit[-3], "#dddddd"), ("B", kit[-2], "#cdb7e6"), ("B", kit[-1], "#cdb7e6")] + [("A", b, "#9b72cf") for b in k[opt["A"]]]:
        ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=c, ec="k", lw=0.8, alpha=0.8))
    ax.axhline(ymin, color="saddlebrown", lw=3)
    ax.text(-270, ymin - 9, "table (P1)", color="saddlebrown", fontsize=8)
    for p in opt["ports"]:
        g = C["plugs"][p["plug"]]
        a, u, v = frame(p["dir"])
        at = np.array(p["at"], float)
        def quad(s0, s1, hw):
            c = [at + s0 * a - hw * v, at + s1 * a - hw * v, at + s1 * a + hw * v, at + s0 * a + hw * v]
            return [(q[0], q[1]) for q in c]
        r = g["dia"] / 2
        if g["grip"] and not g.get("pigtail"):
            ax.add_patch(Polygon(quad(max(0, g["len"] - g["grip"]), g["len"] + g["stroke"], r + HAND), fc="none", ec="#cc5500", ls="--", lw=0.9))
        ax.add_patch(Polygon(quad(0, g["len"], r), fc="#333333", ec="k", alpha=0.85))
        tail = g.get("finger", g["bend_r"] + g["cable_od"]) if (g.get("finger") or g["bend_r"]) else 0
        if tail:
            ax.add_patch(Polygon(quad(g["len"], g["len"] + g["stroke"] + tail, max(g["cable_od"] / 2, 2)), fc="#2e8b57", ec="none", alpha=0.7))
        e = at + (g["len"] + g["stroke"] + tail + 6) * a
        ax.text(e[0], e[1], p["n"], fontsize=7, ha="center", va="top", rotation=90 if abs(a[0]) < 0.1 else 0)
    ax.set_xlim(-285, 210)
    ax.set_ylim(ymin - 110, -20)
    ax.set_aspect("equal")
    ax.set_title(f'{opt_id}: {opt["title"]}\nSeen from behind the dish, standing on the table. Black = plug, green = cable out to its bend radius (or a finger), dashed = 25 mm hand zone', fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    allrows, md = [], []
    md.append("| Option | Connector | Pose | Plug fits | Stroke clear | Hand zone | Unlock tool | Cable bend | Drips away | Result | Note |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    summ = {}
    for o in C["options"]:
        rows = audit(o)
        allrows += rows
        draw(o, V2 / "out" / "views" / f"ports_{o}.png")
        for r in rows:
            md.append(f'| {r["opt"]} | {r["n"]} | {r["pose"]} | {r["plug"]} | {r["stroke"]} | {r["hand"]} | {r["tool"]} | {r["bend"]} | {r["drip"]} | {"PASS" if r["ok"] else "**FAIL**"} | {r["note"]} |')
        for r in rows:
            summ.setdefault(o, {}).setdefault(r["n"], {})[r["pose"]] = r["ok"]
    (V2 / "state" / "connector_audit_table.md").write_text("\n".join(md) + "\n")
    (V2 / "state" / "connector_audit.json").write_text(json.dumps(allrows, indent=1))
    print("option  connector        " + "  ".join(["P1", "P2a", "P2b", "P3", "P4"]))
    for o, d in summ.items():
        for n, ps in d.items():
            print(f'{o:6s}  {n:15s}  ' + "   ".join("ok" if ps[p] else "X " for p in ["P1", "P2a", "P2b", "P3", "P4"]))


if __name__ == "__main__":
    main()
