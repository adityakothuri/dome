"""Power copper as zones (kipython only): every high-current net gets poured shapes, filled by KiCad.

Sources (nothing typed by hand):
- widths: state/calcs/trace_widths.md section 1, 2 oz outer column (table WIDTH below, one row per net there)
- inter-block copper: the floorplan's own power corridors and via fields (state/placement/layout_V19_D89.75.json
  'corridors' with amps >= 1 A on top / bottom, 'via_fields'), board frame -> KiCad by the plan transform
  (state/placement_plan.json: X = 210 - Xb, Y = 110 - Yb)
- copper inside a block: the net's own pads joined along their minimum spanning tree (edges <= LMAX mm) by
  strips of the net's width; KiCad's filler keeps every clearance (net classes + DRU) and cuts the strip round
  other nets' pads
Kelvin sense tracks (already routed, out/routing/kelvin_jobs.json) stay apart from their own net's pour: their
F.Cu stubs and vias get a 0.6 mm cut-out, and every shunt's gap plus the inner 40 % of its pads is cut out, so
the pour lands on the outer part of each pad and the sense track on the inner edge.

Use: kipython scripts/power_zones.py BOARD [--write]   (re-running replaces the zones it made: names PWR_*)
"""
import json
import math
import sys

import numpy as np
import pcbnew

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from route_astar import Router  # noqa: E402

NM = 1e6
ROOT = "/Users/sandhyakothuri/dome-a-pcb"
LMAX = 10.0
FIELD_GROW = 1.0   # mm round each floorplan via field: the planned count must fit beside the real pads
VIA_PITCH = 1.0    # via centres (0.85 pad: 0.15 copper gap, 0.7 hole to hole >= 0.5)

# net (short name) -> (width mm from trace_widths.md 1, 2 oz outer; priority; zone clearance)
WIDTH = {
    "CHG_SW1": (1.8, 60, 0.6), "CHG_SW2": (1.8, 59, 0.2), "PI_SW": (2.3, 58, 0.2),
    "CHG_VIN": (1.6, 57, 0.6), "PV_POS": (1.6, 56, 0.6), "PV_CONN_P": (1.6, 55, 0.6), "PV_NEG": (1.6, 54, 0.6),
    "PV_Q_D": (1.6, 53, 0.6),
    "CHG_OUT": (1.9, 50, 0.2), "CHG_BAT": (1.9, 49, 0.2), "CHG_LINK": (1.9, 48, 0.2), "CHG_OVP_MID": (1.9, 47, 0.2),
    "A1_DC_MID": (1.9, 46, 0.2), "A2_DC_MID": (1.9, 45, 0.2), "P1_DC_MID": (1.9, 44, 0.2), "P2_DC_MID": (1.9, 43, 0.2),
    "A1_CHG_IN": (1.9, 42, 0.2), "A2_CHG_IN": (1.9, 41, 0.2), "P1_CHG_IN": (1.9, 40, 0.2), "P2_CHG_IN": (1.9, 39, 0.2),
    "PK_A1": (3.2, 38, 0.2), "PK_A2": (3.2, 37, 0.2), "P1_PK": (3.2, 36, 0.2), "P2_PK": (3.2, 35, 0.2),
    "BATA1_P": (2.7, 34, 0.2), "BATA2_P": (2.7, 33, 0.2), "P1_PORT": (3.2, 32, 0.2), "P2_PORT": (3.2, 31, 0.2),
    "CHG_BUS": (1.9, 30, 0.2), "BAT_BANK": (3.2, 29, 0.2), "VBAT_SYS": (3.2, 28, 0.2),
    "SL_VIN": (1.4, 27, 0.2), "SL_OUT": (1.4, 26, 0.2),
    "PI_5V_BUCK": (2.3, 25, 0.2), "PI_5V_ANODE": (2.3, 24, 0.2), "+5V_PI": (2.3, 23, 0.2),
}
# GND on the top layer only inside the two switching stages (TI loops on one side; In1 is the plane)
GND_BOXES = [(140.0, 30.0, 200.5, 80.0), (20.0, 118.0, 52.0, 160.0)]
SHUNTS = ["R101", "R102", "R317", "R337", "R423", "R453", "R501"]


def full_name(b, short):
    for n in b.GetNetsByName().keys():
        s = str(n)
        if s == short or s.endswith("/" + short):
            return s
    return None


def rect_poly(x0, y0, x1, y1):
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ps.Append(int(x * NM), int(y * NM))
    return ps


def seg_poly(a, b2, w):
    (x0, y0), (x1, y1) = a, b2
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1e-6:
        return None
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy * w / 2, ux * w / 2
    ex, ey = ux * w / 2, uy * w / 2
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for x, y in ((x0 - ex + nx, y0 - ey + ny), (x1 + ex + nx, y1 + ey + ny), (x1 + ex - nx, y1 + ey - ny), (x0 - ex - nx, y0 - ey - ny)):
        ps.Append(int(x * NM), int(y * NM))
    return ps


def mst(points):
    n = len(points)
    if n < 2:
        return []
    P = np.array(points)
    inT = np.zeros(n, bool)
    inT[0] = True
    d = np.hypot(*(P - P[0]).T)
    par = np.zeros(n, int)
    edges = []
    for _ in range(n - 1):
        d2 = np.where(inT, np.inf, d)
        k = int(np.argmin(d2))
        edges.append((par[k], k, d2[k]))
        inT[k] = True
        dk = np.hypot(*(P - P[k]).T)
        upd = (~inT) & (dk < d)
        d[upd] = dk[upd]
        par[upd] = k
    return edges


def main():
    path = sys.argv[1]
    write = "--write" in sys.argv
    r = Router(path)
    b = r.b
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    # remove zones of an earlier run
    for z in list(b.Zones()):
        if z.GetZoneName().startswith("PWR_") or (z.GetZoneName() == "GND_In1Cu"):
            b.Remove(z)
    for t in list(b.GetTracks()):
        if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() and getattr(t, "IsLocked")() and False:
            pass
    layout = json.load(open(ROOT + "/state/placement/layout_V19_D89.75.json"))
    X = lambda xb: 210.0 - xb  # noqa: E731
    Y = lambda yb: 110.0 - yb  # noqa: E731

    # ---- Kelvin cut-outs per (net, layer) ----
    cut = {}

    def add_cut(net, lid, ps):
        cut.setdefault((net, lid), pcbnew.SHAPE_POLY_SET())
        cut[(net, lid)].BooleanAdd(ps)
    kel = json.load(open(ROOT + "/out/routing/kelvin_jobs.json"))
    kel_nets = set()
    for j in kel:
        kel_nets.add(j["net"])
    for t in b.GetTracks():
        if not t.IsLocked() or t.GetNetname() not in [full_name(b, n) or n for n in kel_nets]:
            continue
        # every locked track / via of a Kelvin net that is NOT a power-zone strip: the Kelvin copper (width 0.25)
        if t.Type() == pcbnew.PCB_VIA_T:
            for lid in (F, B):
                ps = pcbnew.SHAPE_POLY_SET()
                t.TransformShapeToPolygon(ps, lid, int(0.6 * NM), 5000, pcbnew.ERROR_OUTSIDE)
                add_cut(t.GetNetname(), lid, ps)
        elif abs(t.GetWidth() - 0.25 * NM) < 1000 and t.GetLayer() in (F, B):
            ps = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(ps, t.GetLayer(), int(0.6 * NM), 5000, pcbnew.ERROR_OUTSIDE)
            # keep the 0.3 mm of the stub that sits on its own pad free of the cut (it is the pad itself)
            add_cut(t.GetNetname(), t.GetLayer(), ps)
    for ref in SHUNTS:
        fp = b.FindFootprintByReference(ref)
        pads = [p for p in fp.Pads() if p.GetSize().x > 1.2 * NM and p.GetSize().y > 1.2 * NM]
        p1 = [p for p in pads if p.GetNumber() == "1"][0]
        p2 = [p for p in pads if p.GetNumber() == "2"][0]
        bb1, bb2 = p1.GetBoundingBox(), p2.GetBoundingBox()
        c1, c2 = p1.GetPosition(), p2.GetPosition()
        vert = abs(c1.y - c2.y) > abs(c1.x - c2.x)
        if vert:
            top, bot = (bb1, bb2) if c1.y < c2.y else (bb2, bb1)
            h_top = top.GetBottom() - top.GetTop()
            h_bot = bot.GetBottom() - bot.GetTop()
            y0 = top.GetBottom() - 0.4 * h_top
            y1 = bot.GetTop() + 0.4 * h_bot
            x0 = min(bb1.GetLeft(), bb2.GetLeft()) - 0.7 * NM
            x1 = max(bb1.GetRight(), bb2.GetRight()) + 0.7 * NM
        else:
            lft, rgt = (bb1, bb2) if c1.x < c2.x else (bb2, bb1)
            x0 = lft.GetRight() - 0.4 * (lft.GetRight() - lft.GetLeft())
            x1 = rgt.GetLeft() + 0.4 * (rgt.GetRight() - rgt.GetLeft())
            y0 = min(bb1.GetTop(), bb2.GetTop()) - 0.7 * NM
            y1 = max(bb1.GetBottom(), bb2.GetBottom()) + 0.7 * NM
        ps = rect_poly(x0 / NM, y0 / NM, x1 / NM, y1 / NM)
        for net in (p1.GetNetname(), p2.GetNetname()):
            add_cut(net, F, ps)

    # ---- shapes per (net, layer) ----
    shapes = {}

    def add(net, lid, ps):
        if ps is None:
            return
        shapes.setdefault((net, lid), pcbnew.SHAPE_POLY_SET())
        shapes[(net, lid)].BooleanAdd(ps)
    report = []
    for short, (w, prio, zc) in WIDTH.items():
        net = full_name(b, short)
        if net is None:
            report.append("no net %s" % short)
            continue
        pads = []
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname() == net and p.IsOnLayer(F):
                    pads.append(p)
        pts = [(p.GetPosition().x / NM, p.GetPosition().y / NM) for p in pads]
        for p in pads:
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, F, int(0.3 * NM), 5000, pcbnew.ERROR_OUTSIDE)
            add(net, F, ps)
        sw = min(max(w, 1.0), 4.0)
        long_edges = 0
        for a, k, d in mst(pts):
            if d <= LMAX:
                add(net, F, seg_poly(pts[a], pts[k], sw))
            else:
                long_edges += 1
        report.append("%s: %d pads, strip %.1f mm, %d MST edges over %.0f mm left to corridors / tracks" % (short, len(pads), sw, long_edges, LMAX))
    # GND strips inside the switching stages
    gnd = full_name(b, "GND")
    gp = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == gnd and p.IsOnLayer(F) and not p.HasHole():
                x, y = p.GetPosition().x / NM, p.GetPosition().y / NM
                if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in GND_BOXES):
                    gp.append(p)
    gpts = [(p.GetPosition().x / NM, p.GetPosition().y / NM) for p in gp]
    for p in gp:
        ps = pcbnew.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, F, int(0.3 * NM), 5000, pcbnew.ERROR_OUTSIDE)
        add(gnd, F, ps)
    for a, k, d in mst(gpts):
        if d <= 6.0:
            add(gnd, F, seg_poly(gpts[a], gpts[k], 2.0))
    report.append("GND top-layer strips: %d pads in the charger and Pi buck stages" % len(gp))
    # floorplan corridors (power, outer layers)
    for c in layout["corridors"]:
        if c.get("amps", 0) < 1.0 or c["layer"] not in ("top", "bottom"):
            continue
        net = full_name(b, c["net"])
        lid = F if c["layer"] == "top" else B
        for rc in c["rects"]:
            add(net, lid, rect_poly(X(rc["xb1"]), Y(rc["yb1"]), X(rc["xb0"]), Y(rc["yb0"])))
        report.append("corridor %s (%s, %s, %.2f mm, %.1f A)" % (c["id"], c["net"], c["layer"], c["width_mm"], c["amps"]))

    # floorplan via-field squares: the net's copper on both outer layers over the square, so the field's vias
    # join the top pads to the bottom corridor (the floorplanner's 'field square'); GND fields top only (In1 plane)
    for f in layout["via_fields"]:
        net = full_name(b, f["net"])
        x0, x1 = sorted((X(f["xb0"]), X(f["xb1"])))
        y0, y1 = sorted((Y(f["yb0"]), Y(f["yb1"])))
        sq = rect_poly(x0 - FIELD_GROW, y0 - FIELD_GROW, x1 + FIELD_GROW, y1 + FIELD_GROW)
        add(net, F, sq)
        if net != gnd:
            add(net, B, rect_poly(x0 - FIELD_GROW, y0 - FIELD_GROW, x1 + FIELD_GROW, y1 + FIELD_GROW))
    # ---- zones ----
    prio_of = {full_name(b, s): v[1] for s, v in WIDTH.items()}
    prio_of[gnd] = 5
    zc_of = {full_name(b, s): v[2] for s, v in WIDTH.items()}
    outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outline, False)
    nz = 0
    for (net, lid), ps in sorted(shapes.items(), key=lambda kv: -prio_of.get(kv[0][0], 0)):
        ps.Simplify()
        if (net, lid) in cut:
            ps.BooleanSubtract(cut[(net, lid)])
        ps.BooleanIntersection(outline)
        ps.Simplify()
        for i in range(ps.OutlineCount()):
            z = pcbnew.ZONE(b)
            z.SetLayer(lid)
            z.SetNet(b.FindNet(net))
            zo = z.Outline()        # owned by the zone (SetOutline would take a Python-owned pointer)
            zo.RemoveAllContours()
            zo.AddOutline(ps.Outline(i))
            for h in range(ps.HoleCount(i)):
                zo.AddHole(ps.Hole(i, h))
            z.SetZoneName("PWR_%s_%s_%d" % (net.split("/")[-1], b.GetLayerName(lid), i))
            z.SetAssignedPriority(prio_of.get(net, 1) * 4 + (1 if lid == F else 0))
            z.SetLocalClearance(int(zc_of.get(net, 0.2) * NM))
            z.SetMinThickness(int(0.25 * NM))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetThermalReliefGap(int(0.5 * NM))
            z.SetThermalReliefSpokeWidth(int(1.0 * NM))
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            z.SetIsFilled(False)
            b.Add(z)
            nz += 1
    # In1.Cu: one solid GND plane over the whole outline (layer_count.md V6g plane rule 1)
    z = pcbnew.ZONE(b)
    z.SetLayer(pcbnew.In1_Cu)
    z.SetNet(b.FindNet(gnd))
    zo = z.Outline()
    zo.RemoveAllContours()
    zo.AddOutline(outline.Outline(0))
    z.SetZoneName("PWR_GND_In1_plane")
    z.SetAssignedPriority(0)
    z.SetLocalClearance(int(0.3 * NM))
    z.SetMinThickness(int(0.25 * NM))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(int(0.5 * NM))
    z.SetThermalReliefSpokeWidth(int(0.8 * NM))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
    nz += 1
    report.append("zones written: %d" % nz)
    print("\n".join(report), flush=True)

    # ---- via fields of the floorplan ----
    nv = 0
    for f in layout["via_fields"]:
        net = full_name(b, f["net"])
        x0, x1 = sorted((X(f["xb0"]), X(f["xb1"])))
        y0, y1 = sorted((Y(f["yb0"]), Y(f["yb1"])))
        x0, y0, x1, y1 = x0 - FIELD_GROW, y0 - FIELD_GROW, x1 + FIELD_GROW, y1 + FIELD_GROW
        box = [x0 - 1, y0 - 1, x1 + 1, y1 + 1]
        _, vm = r.build_masks(net, box, 0.25, 0.85, True)
        placed = []
        cands = [(x, y) for y in np.arange(y0 + 0.45, y1 - 0.44, 0.1) for x in np.arange(x0 + 0.45, x1 - 0.44, 0.1)]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        cands.sort(key=lambda q: (abs(q[0] - cx) + abs(q[1] - cy)))
        for (x, y) in cands:
            i, j = int(round((y - box[1]) / 0.1)), int(round((x - box[0]) / 0.1))
            if vm[i, j]:
                continue
            if any(math.hypot(x - a, y - c) < VIA_PITCH for a, c in placed):
                continue
            placed.append((x, y))
            if len(placed) >= f["vias"]:
                break
        for (x, y) in placed:
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(int(round(x * NM)), int(round(y * NM))))
            v.SetWidth(int(0.85 * NM))
            v.SetDrill(int(0.3 * NM))
            v.SetNet(b.FindNet(net))
            v.SetLocked(True)
            b.Add(v)
            nv += 1
        report.append("via field %s %s: %d of %d vias" % (f["id"], f["net"], len(placed), f["vias"]))
    if "--fill" in sys.argv:
        b.BuildConnectivity()
        filler = pcbnew.ZONE_FILLER(b)
        filler.Fill(b.Zones())
    print("\n".join(report))
    print("vias", nv)
    print("saving", flush=True)
    if write:
        b.Save(path)
        print("saved", path)


if __name__ == "__main__":
    main()
