"""Shared geometry helpers for L1_layout_power (run with .venv/bin/python; reads audit/tools/_L1_cache/geom.json)."""
import json, math
from collections import defaultdict
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
G = json.load(open("audit/tools/_L1_cache/geom.json"))
FP = {f["ref"]: f for f in G["fps"]}

def poly(d):
    try:
        return Polygon(d["o"], d["h"]).buffer(0)
    except Exception:
        return None

def short(n):
    return n.split("/")[-1]

def arc_pts(s, m, e, n=12):
    (x1, y1), (x2, y2), (x3, y3) = s, m, e
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-9:
        return [s, e]
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / d
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    a1, a2, a3 = (math.atan2(p[1] - uy, p[0] - ux) for p in (s, m, e))
    def norm(a): return a % (2 * math.pi)
    # go from a1 to a3 through a2
    ccw = norm(a2 - a1) < norm(a3 - a1)
    span = norm(a3 - a1) if ccw else -norm(a1 - a3)
    return [(ux + r * math.cos(a1 + span * k / n), uy + r * math.sin(a1 + span * k / n)) for k in range(n + 1)]

def track_geom(t):
    pts = arc_pts(t["s"], t["m"], t["e"]) if "m" in t else [t["s"], t["e"]]
    return LineString(pts).buffer(t["w"] / 2, cap_style=1)

_cache = {}
def net_copper(net, layer, with_tracks=True, with_zones=True, with_pads=True, with_vias=True):
    """Union of all copper of `net` on `layer` (zone fills + tracks + pads + via pads)."""
    key = (net, layer, with_tracks, with_zones, with_pads, with_vias)
    if key in _cache:
        return _cache[key]
    parts = []
    if with_zones:
        for z in G["zones"]:
            if z["net"] == net and layer in z["fill"]:
                parts += [p for p in (poly(d) for d in z["fill"][layer]) if p is not None]
    if with_tracks:
        parts += [track_geom(t) for t in G["tracks"] if t["net"] == net and t["layer"] == layer]
    if with_pads:
        for f in G["fps"]:
            for p in f["pads"]:
                if p["net"] == net and layer in p["poly"]:
                    parts += [q for q in (poly(d) for d in p["poly"][layer]) if q is not None]
    if with_vias:
        for v in G["vias"]:
            if v["net"] == net and layer in v["flashed"]:
                parts.append(Point(v["x"], v["y"]).buffer(v["d"] / 2))
    u = unary_union(parts) if parts else Polygon()
    _cache[key] = u
    return u

def pad_geom(ref, num, layer="F.Cu"):
    f = FP[ref]
    ps = [poly(d) for p in f["pads"] if p["num"] == str(num) and layer in p["poly"] for d in p["poly"][layer]]
    ps = [p for p in ps if p is not None]
    return unary_union(ps) if ps else None

def pads_of(ref, net=None, num=None):
    return [p for p in FP[ref]["pads"] if (net is None or short(p["net"]) == net or p["net"] == net) and (num is None or p["num"] == str(num))]

def vias_in(geom, net=None):
    return [v for v in G["vias"] if (net is None or v["net"] == net) and geom.intersects(Point(v["x"], v["y"]).buffer(v["d"] / 2))]

def full_net(name):
    names = {t["net"] for t in G["tracks"]} | {z["net"] for z in G["zones"]} | {p["net"] for f in G["fps"] for p in f["pads"]}
    if name in names:
        return name
    c = [n for n in names if n.split("/")[-1] == name]
    assert len(c) == 1, (name, c)
    return c[0]
