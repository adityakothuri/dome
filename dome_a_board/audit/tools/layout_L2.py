#!/usr/bin/env python3
"""Harsh audit, block L2 (DFM, mechanical, connectors, bring-up).
Read-only parser of kicad/dome-a-core/dome-a-core.kicad_pcb (no pcbnew, no kicad-cli).
Run from the repo root:
    timeout 300 python3 audit/tools/layout_L2.py [section ...]
Sections: summary conn dfm edge mask paste vip holes heights bom tp drc erc mech all
Every section prints its inputs, the rule and its source, and the result.
"""
import csv, json, math, re, sys, os
from collections import defaultdict, Counter

PCB = "kicad/dome-a-core/dome-a-core.kicad_pcb"

# ---------------- s-expression parser ----------------
def tokenize(s):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in " \t\r\n":
            i += 1
        elif c == "(":
            yield "("; i += 1
        elif c == ")":
            yield ")"; i += 1
        elif c == '"':
            j = i + 1; buf = []
            while s[j] != '"':
                if s[j] == "\\":
                    buf.append(s[j + 1]); j += 2
                else:
                    buf.append(s[j]); j += 1
            yield ("S", "".join(buf)); i = j + 1
        else:
            j = i
            while j < n and s[j] not in ' \t\r\n()"':
                j += 1
            yield s[i:j]; i = j

def parse(s):
    stack = [[]]
    for t in tokenize(s):
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t[1] if isinstance(t, tuple) else t)
    return stack[0][0]

def kids(node, name):
    return [k for k in node[1:] if isinstance(k, list) and k and k[0] == name]

def kid(node, name):
    r = kids(node, name)
    return r[0] if r else None

def f(x):
    return float(x)

# ---------------- load ----------------
_cache = {}
def load():
    if "b" in _cache:
        return _cache["b"]
    txt = open(PCB).read()
    b = parse(txt)
    _cache["b"] = b
    return b

def rot(x, y, deg):
    a = math.radians(deg)
    # KiCad: y axis down, rotation counter-clockwise on screen => x' = x cos + y sin, y' = -x sin + y cos
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)

def footprints():
    if "fps" in _cache:
        return _cache["fps"]
    b = load()
    out = []
    for fp in kids(b, "footprint"):
        lib = fp[1]
        at = kid(fp, "at"); fx, fy = f(at[1]), f(at[2]); fr = f(at[3]) if len(at) > 3 else 0.0
        layer = kid(fp, "layer")[1]
        props = {p[1]: p[2] for p in kids(fp, "property")}
        attr = kid(fp, "attr")
        attrs = attr[1:] if attr else []
        pads = []
        for p in kids(fp, "pad"):
            num, ptype, shape = p[1], p[2], p[3]
            pat = kid(p, "at"); px, py = f(pat[1]), f(pat[2]); pr = f(pat[3]) if len(pat) > 3 else fr
            sz = kid(p, "size"); sx, sy = f(sz[1]), f(sz[2])
            dr = kid(p, "drill")
            drill = None
            if dr:
                vals = [v for v in dr[1:] if not isinstance(v, list)]
                if vals and vals[0] == "oval":
                    drill = (f(vals[1]), f(vals[2]) if len(vals) > 2 else f(vals[1]))
                elif vals:
                    drill = (f(vals[0]), f(vals[0]))
            lay = kid(p, "layers"); layers = lay[1:] if lay else []
            net = kid(p, "net")
            netname = (net[-1] if net else "")
            gx, gy = rot(px, py, fr)
            pm = kid(p, "solder_paste_margin"); pmr = kid(p, "solder_paste_margin_ratio")
            mm = kid(p, "solder_mask_margin")
            rr = kid(p, "roundrect_rratio")
            prim = kid(p, "primitives")
            pads.append(dict(num=num, type=ptype, shape=shape, lx=px, ly=py, x=fx + gx, y=fy + gy,
                             rot=pr, sx=sx, sy=sy, drill=drill, layers=layers, net=netname,
                             paste_margin=f(pm[1]) if pm else None,
                             paste_ratio=f(pmr[1]) if pmr else None,
                             mask_margin=f(mm[1]) if mm else None,
                             rratio=f(rr[1]) if rr else None, custom=prim is not None))
        fpm = kid(fp, "solder_paste_margin"); fpr = kid(fp, "solder_paste_ratio") or kid(fp, "solder_paste_margin_ratio")
        model = kid(fp, "model")
        graphics = []
        for g in fp[1:]:
            if isinstance(g, list) and g and g[0] in ("fp_line", "fp_rect", "fp_circle", "fp_poly", "fp_arc"):
                gl = kid(g, "layer")
                graphics.append((g[0], gl[1] if gl else "", g))
        out.append(dict(ref=props.get("Reference", "?"), lib=lib, x=fx, y=fy, rot=fr, layer=layer,
                        props=props, attrs=attrs, pads=pads,
                        fp_paste_margin=f(fpm[1]) if fpm else None,
                        fp_paste_ratio=f(fpr[1]) if fpr else None,
                        model=model[1] if model else None, graphics=graphics))
    _cache["fps"] = out
    return out

def fp_by_ref():
    return {fp["ref"]: fp for fp in footprints()}

def tracks():
    b = load()
    segs = []
    for s in kids(b, "segment"):
        st, en, w, l = kid(s, "start"), kid(s, "end"), kid(s, "width"), kid(s, "layer")
        net = kid(s, "net")
        segs.append(dict(x1=f(st[1]), y1=f(st[2]), x2=f(en[1]), y2=f(en[2]), w=f(w[1]), layer=l[1],
                         net=net[-1] if net else ""))
    for s in kids(b, "arc"):
        st, en, w, l = kid(s, "start"), kid(s, "end"), kid(s, "width"), kid(s, "layer")
        net = kid(s, "net")
        segs.append(dict(x1=f(st[1]), y1=f(st[2]), x2=f(en[1]), y2=f(en[2]), w=f(w[1]), layer=l[1],
                         net=net[-1] if net else "", arc=True))
    return segs

def vias():
    b = load()
    out = []
    for v in kids(b, "via"):
        at, sz, dr = kid(v, "at"), kid(v, "size"), kid(v, "drill")
        net = kid(v, "net"); lay = kid(v, "layers")
        out.append(dict(x=f(at[1]), y=f(at[2]), size=f(sz[1]), drill=f(dr[1]), net=net[-1] if net else "",
                        layers=lay[1:] if lay else [], raw=v))
    return out

def edge_segments():
    """Edge.Cuts primitives as polyline segments (arcs sampled)."""
    b = load()
    segs = []
    def add_arc(sx, sy, mx, my, ex, ey, n=16):
        # circle through 3 points
        ax, ay, bx, by, cx, cy = sx, sy, mx, my, ex, ey
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-12:
            segs.append((sx, sy, ex, ey)); return
        ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
        uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
        r = math.hypot(ax-ux, ay-uy)
        a0 = math.atan2(ay-uy, ax-ux); a1 = math.atan2(by-uy, bx-ux); a2 = math.atan2(cy-uy, cx-ux)
        def norm(a):
            while a < 0: a += 2*math.pi
            return a
        # go from a0 to a2 through a1
        da2 = norm(a2 - a0); da1 = norm(a1 - a0)
        if da1 > da2:
            da2 = da2 - 2*math.pi
        pts = [(ux + r*math.cos(a0 + da2*i/n), uy + r*math.sin(a0 + da2*i/n)) for i in range(n+1)]
        for i in range(n):
            segs.append((pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1]))
    for g in b[1:]:
        if not (isinstance(g, list) and g and g[0] in ("gr_line", "gr_arc", "gr_rect", "gr_poly", "gr_circle")):
            continue
        l = kid(g, "layer")
        if not l or l[1] != "Edge.Cuts":
            continue
        if g[0] == "gr_line":
            st, en = kid(g, "start"), kid(g, "end")
            segs.append((f(st[1]), f(st[2]), f(en[1]), f(en[2])))
        elif g[0] == "gr_arc":
            st, md, en = kid(g, "start"), kid(g, "mid"), kid(g, "end")
            add_arc(f(st[1]), f(st[2]), f(md[1]), f(md[2]), f(en[1]), f(en[2]))
        elif g[0] == "gr_rect":
            st, en = kid(g, "start"), kid(g, "end")
            x0, y0, x1, y1 = f(st[1]), f(st[2]), f(en[1]), f(en[2])
            segs += [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
        elif g[0] == "gr_poly":
            pts = [(f(p[1]), f(p[2])) for p in kid(g, "pts")[1:] if p[0] == "xy"]
            for i in range(len(pts)):
                a, c = pts[i], pts[(i+1) % len(pts)]
                segs.append((a[0], a[1], c[0], c[1]))
        elif g[0] == "gr_circle":
            c, e = kid(g, "center"), kid(g, "end")
            cx, cy = f(c[1]), f(c[2]); r = math.hypot(f(e[1])-cx, f(e[2])-cy)
            n = 32
            for i in range(n):
                a0, a1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n
                segs.append((cx+r*math.cos(a0), cy+r*math.sin(a0), cx+r*math.cos(a1), cy+r*math.sin(a1)))
    return segs

def pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L = dx*dx + dy*dy
    t = 0 if L == 0 else max(0, min(1, ((px-x1)*dx + (py-y1)*dy) / L))
    return math.hypot(px - (x1 + t*dx), py - (y1 + t*dy))

def seg_seg(a, b):
    # min distance between two segments (no intersection test needed for our use beyond endpoints)
    return min(pt_seg(a[0], a[1], *b), pt_seg(a[2], a[3], *b), pt_seg(b[0], b[1], *a), pt_seg(b[2], b[3], *a))

def dist_to_edge(px, py, E):
    return min(pt_seg(px, py, *s) for s in E)

def pad_corners(p):
    hx, hy = p["sx"]/2, p["sy"]/2
    pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    out = []
    for (x, y) in pts:
        gx, gy = rot(x, y, p["rot"])
        out.append((p["x"] + gx, p["y"] + gy))
    return out

def pad_poly_segments(p, grow=0.0):
    hx, hy = p["sx"]/2 + grow, p["sy"]/2 + grow
    if p["shape"] == "circle":
        r = p["sx"]/2 + grow
        n = 24
        pts = [(p["x"] + r*math.cos(2*math.pi*i/n), p["y"] + r*math.sin(2*math.pi*i/n)) for i in range(n)]
    else:
        pts = []
        for (x, y) in [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]:
            gx, gy = rot(x, y, p["rot"]); pts.append((p["x"] + gx, p["y"] + gy))
    return [(pts[i][0], pts[i][1], pts[(i+1) % len(pts)][0], pts[(i+1) % len(pts)][1]) for i in range(len(pts))]

def point_in_pad(px, py, p, grow=0.0):
    dx, dy = px - p["x"], py - p["y"]
    # undo pad rotation
    lx, ly = rot(dx, dy, -p["rot"])
    if p["shape"] == "circle":
        return math.hypot(lx, ly) <= p["sx"]/2 + grow
    if p["shape"] == "oval":
        a, b = p["sx"]/2 + grow, p["sy"]/2 + grow
        if a >= b:
            c = a - b
            return pt_seg(lx, ly, -c, 0, c, 0) <= b
        c = b - a
        return pt_seg(lx, ly, 0, -c, 0, c) <= a
    return abs(lx) <= p["sx"]/2 + grow and abs(ly) <= p["sy"]/2 + grow

def pad_pad_gap(p, q):
    """Edge-to-edge gap of two pads (polygon approximation; circles/ovals as polygons)."""
    A, B = pad_poly_segments(p), pad_poly_segments(q)
    return min(seg_seg(a, b) for a in A for b in B)

# ================= sections =================
def sec_summary():
    fps = footprints()
    E = edge_segments()
    xs = [s[0] for s in E] + [s[2] for s in E]; ys = [s[1] for s in E] + [s[3] for s in E]
    print("== summary ==")
    print(f"footprints {len(fps)}, tracks {len(tracks())}, vias {len(vias())}, edge segments {len(E)}")
    print(f"outline bbox x {min(xs):.3f}..{max(xs):.3f} ({max(xs)-min(xs):.3f} mm), y {min(ys):.3f}..{max(ys):.3f} ({max(ys)-min(ys):.3f} mm)")

def sec_conn():
    """Connector pin-1 location, pad geometry, silk pin-1 marker, rotation."""
    print("== conn: connector footprints (global KiCad coords, y down) ==")
    by = fp_by_ref()
    for ref in sorted([r for r in by if re.match(r"^(J\d|JP1001|F3|F4)", r)], key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r)))):
        fp = by[ref]
        print(f"{ref}: {fp['lib']}  at ({fp['x']:.3f},{fp['y']:.3f}) rot {fp['rot']:.0f} layer {fp['layer']} attrs {fp['attrs']} model={os.path.basename(fp['model'] or '')}")
        for p in sorted(fp["pads"], key=lambda p: (p["num"] == "", p["num"])):
            d = f" drill {p['drill'][0]:.2f}" if p["drill"] else ""
            print(f"   pad {p['num']:>3} {p['type']:<15} {p['shape']:<9} local ({p['lx']:7.3f},{p['ly']:7.3f}) global ({p['x']:8.3f},{p['y']:8.3f}) size {p['sx']:.2f}x{p['sy']:.2f}{d} net {p['net']}")

def sec_pins_local():
    print("== local pad map per connector footprint (lib coords before rotation) ==")
    seen = set()
    for fp in footprints():
        if not re.match(r"^J\d", fp["ref"]) or fp["lib"] in seen:
            continue
        seen.add(fp["lib"])
        pads = [p for p in fp["pads"] if p["num"]]
        print(fp["lib"], [(p["num"], p["lx"], p["ly"]) for p in pads])

def sec_dfm():
    print("== dfm: tracks, vias, holes against JLCPCB 6-layer capability ==")
    T = tracks()
    byl = defaultdict(list)
    for t in T:
        byl[t["layer"]].append(t["w"])
    for l, ws in sorted(byl.items()):
        c = Counter(round(w, 3) for w in ws)
        print(f"  {l}: {len(ws)} segments, min width {min(ws):.3f} mm; widths<0.15: {sum(1 for w in ws if w < 0.15 - 1e-6)}; hist {sorted(c.items())[:8]}")
    V = vias()
    c = Counter((round(v["size"], 3), round(v["drill"], 3)) for v in V)
    print(f"  vias {len(V)}: (pad, drill) counts {sorted(c.items())}")
    ar = [(v["size"] - v["drill"]) / 2 for v in V]
    print(f"  via annular ring min {min(ar):.3f} mm (count at min {sum(1 for a in ar if abs(a-min(ar))<1e-6)})")
    blind = [v for v in V if v["layers"] and set(v["layers"]) != {"F.Cu", "B.Cu"}]
    print(f"  non-through vias: {len(blind)}")
    # pad holes
    holes = []
    for fp in footprints():
        for p in fp["pads"]:
            if p["drill"]:
                holes.append((fp["ref"], p["num"], p["drill"], p["sx"], p["sy"], p["type"]))
    pth = [h for h in holes if h[5] == "thru_hole"]
    npth = [h for h in holes if h[5] == "np_thru_hole"]
    print(f"  PTH pads {len(pth)}, NPTH {len(npth)}")
    rings = []
    for (r, n, d, sx, sy, t) in pth:
        ring = (min(sx, sy) - max(d)) / 2
        rings.append((ring, r, n, d, sx, sy))
    rings.sort()
    print("  smallest PTH annular rings (ring, ref, pad, drill, pad size):")
    for x in rings[:12]:
        print(f"     {x[0]:.3f} {x[1]}.{x[2]} drill {x[3]} pad {x[4]:.2f}x{x[5]:.2f}")
    dc = Counter(round(max(h[2]), 3) for h in holes)
    print(f"  pad drill sizes {sorted(dc.items())}")
    # hole-to-hole spacing (vias + pads)
    allh = [(v["x"], v["y"], v["drill"], "via", v["net"]) for v in V]
    for fp in footprints():
        for p in fp["pads"]:
            if p["drill"]:
                allh.append((p["x"], p["y"], max(p["drill"]), f"{fp['ref']}.{p['num']}", p["net"]))
    # grid hash
    grid = defaultdict(list)
    for i, h in enumerate(allh):
        grid[(int(h[0] // 2), int(h[1] // 2))].append(i)
    worst = []
    for i, h in enumerate(allh):
        gx, gy = int(h[0] // 2), int(h[1] // 2)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grid[(gx + dx, gy + dy)]:
                    if j <= i: continue
                    g = allh[j]
                    d = math.hypot(h[0]-g[0], h[1]-g[1]) - h[2]/2 - g[2]/2
                    if d < 0.30:
                        worst.append((d, h[3], g[3], h[4], g[4], h[2], g[2], h[0], h[1]))
    worst.sort()
    print(f"  hole-to-hole edge gaps under 0.30 mm: {len(worst)} (JLC 6-layer via-to-via hole spacing: see capability file)")
    for w in worst[:15]:
        same = "same net" if w[3] == w[4] else "DIFFERENT nets"
        print(f"     {w[0]:.3f} mm  {w[1]} ({w[5]}) / {w[2]} ({w[6]})  {same} {w[3]} | {w[4]} at ({w[7]:.2f},{w[8]:.2f})")

def sec_edge():
    print("== edge: copper and parts near the board edge ==")
    E = edge_segments()
    # tracks
    T = tracks()
    rows = []
    for t in T:
        d = min(pt_seg(t["x1"], t["y1"], *s) for s in E)
        d2 = min(pt_seg(t["x2"], t["y2"], *s) for s in E)
        dd = min(d, d2) - t["w"] / 2
        if dd < 0.5:
            rows.append((dd, "track", t["layer"], t["net"], t["x1"], t["y1"]))
    for v in vias():
        dd = dist_to_edge(v["x"], v["y"], E) - v["size"] / 2
        if dd < 0.5:
            rows.append((dd, "via", "all", v["net"], v["x"], v["y"]))
    pads_near = []
    for fp in footprints():
        for p in fp["pads"]:
            if not any(l.endswith(".Cu") or l == "*.Cu" for l in p["layers"]):
                continue
            segs = pad_poly_segments(p)
            dd = min(min(pt_seg(s[0], s[1], *e) for e in E) for s in segs)
            if dd < 0.5:
                pads_near.append((dd, f"{fp['ref']}.{p['num']}", p["net"], p["x"], p["y"]))
    rows.sort(); pads_near.sort()
    print(f"  tracks/vias with copper under 0.5 mm from the edge (endpoint test; JLC: >= 0.3 mm for routed boards): {len(rows)}")
    for r in rows[:20]:
        print(f"     {r[0]:.3f} {r[1]} {r[2]} {r[3]} at ({r[4]:.2f},{r[5]:.2f})")
    print(f"  pads under 0.5 mm from the edge: {len(pads_near)}")
    for r in pads_near[:20]:
        print(f"     {r[0]:.3f} {r[1]} {r[2]} at ({r[3]:.2f},{r[4]:.2f})")
    # zones: filled polygons
    b = load()
    zrows = []
    for z in kids(b, "zone"):
        net = kid(z, "net_name") or kid(z, "net")
        nn = net[-1] if net else ""
        for fpoly in kids(z, "filled_polygon"):
            l = kid(fpoly, "layer")[1]
            pts = [(f(p[1]), f(p[2])) for p in kid(fpoly, "pts")[1:] if p[0] == "xy"]
            # sample every 4th point for speed, then all near ones
            best = (9e9, None)
            for (x, y) in pts:
                d = dist_to_edge(x, y, E)
                if d < best[0]:
                    best = (d, (x, y))
            zrows.append((best[0], l, nn, best[1]))
    zrows.sort(key=lambda r: r[0])
    print("  zone fill nearest the edge, per (layer, net) fill polygon, smallest 15:")
    for r in zrows[:15]:
        print(f"     {r[0]:.3f} {r[1]} {r[2]} at ({r[3][0]:.2f},{r[3][1]:.2f})")
    # parts (courtyard / body) near the edge
    print("  footprints whose pads come within 3.0 mm of the edge (JLC assembly clearance for SMT near edges without rails):")
    near = []
    for fp in footprints():
        if not fp["pads"]:
            continue
        dmin = min(min(min(pt_seg(s[0], s[1], *e) for e in E) for s in pad_poly_segments(p)) for p in fp["pads"])
        if dmin < 3.0 and not fp["ref"].startswith(("TP", "H", "MH", "FID", "NT")):
            near.append((dmin, fp["ref"]))
    near.sort()
    print("     " + ", ".join(f"{r}:{d:.2f}" for d, r in near))
    print(f"     count {len(near)}")

def sec_mask():
    print("== mask: solder-mask dams between pads of different nets (pad_to_mask_clearance from the board setup) ==")
    b = load()
    setup = kid(b, "setup")
    pmc = kid(setup, "pad_to_mask_clearance")
    mmw = kid(setup, "solder_mask_min_width")
    exp = f(pmc[1]) if pmc else 0.0
    print(f"  board pad_to_mask_clearance {exp} mm; solder_mask_min_width {mmw[1] if mmw else 'unset'}")
    JLC_EXP = 0.05  # JLC opens mask 0.05 mm per side by default (state/datasheets/jlcpcb_capabilities.md: cite)
    rows = []
    for fp in footprints():
        sm = [p for p in fp["pads"] if p["type"] == "smd" and any("Mask" in l for l in p["layers"])]
        for i in range(len(sm)):
            for j in range(i + 1, len(sm)):
                p, q = sm[i], sm[j]
                if math.hypot(p["x"] - q["x"], p["y"] - q["y"]) > (max(p["sx"], p["sy"]) + max(q["sx"], q["sy"])):
                    continue
                g = pad_pad_gap(p, q)
                mp = p["mask_margin"] if p["mask_margin"] is not None else exp
                mq = q["mask_margin"] if q["mask_margin"] is not None else exp
                dam = g - mp - mq
                if dam < 0.25:
                    rows.append((dam, g, fp["ref"], p["num"], q["num"], p["net"], q["net"]))
    rows.sort()
    agg = defaultdict(list)
    for r in rows:
        agg[r[2]].append(r)
    print(f"  pad pairs with a copper gap under 0.25 mm (dam = gap - mask expansions): {len(rows)} in {len(agg)} footprints")
    for ref, rs in sorted(agg.items(), key=lambda kv: kv[1][0][0]):
        r = rs[0]
        print(f"     {ref}: {len(rs)} pairs, smallest copper gap {r[1]:.3f} mm (pads {r[3]}/{r[4]}, {r[5]} | {r[6]}); with JLC +{JLC_EXP} per side the dam is {r[1]-2*JLC_EXP:.3f}")

def sec_paste():
    print("== paste: exposed pads / large pads and their paste apertures ==")
    rows = []
    for fp in footprints():
        for p in fp["pads"]:
            if p["type"] != "smd":
                continue
            area = p["sx"] * p["sy"]
            haspaste = any("Paste" in l for l in p["layers"])
            if area >= 6.0:
                rows.append((area, fp["ref"], p["num"], p["sx"], p["sy"], haspaste, p["paste_margin"], p["paste_ratio"], fp["fp_paste_margin"], fp["fp_paste_ratio"], p["net"], p["custom"]))
    rows.sort(reverse=True)
    print("  ref.pad  size  paste?  pad_margin pad_ratio fp_margin fp_ratio net")
    for r in rows[:60]:
        print(f"     {r[1]}.{r[2]} {r[3]:.2f}x{r[4]:.2f} ({r[0]:.1f} mm2) paste={r[5]} pm={r[6]} pr={r[7]} fpm={r[8]} fpr={r[9]} {r[10]} {'custom' if r[11] else ''}")
    # paste-only pads (aperture windows) in the same footprint
    for fp in footprints():
        po = [p for p in fp["pads"] if p["type"] == "smd" and p["layers"] and all("Paste" in l for l in p["layers"])]
        if po:
            print(f"   {fp['ref']}: {len(po)} paste-only windows, total {sum(p['sx']*p['sy'] for p in po):.2f} mm2")

def sec_vip():
    print("== vip: vias inside SMD pads ==")
    V = vias()
    grid = defaultdict(list)
    for i, v in enumerate(V):
        grid[(int(v["x"]//3), int(v["y"]//3))].append(i)
    hits = []
    for fp in footprints():
        for p in fp["pads"]:
            if p["type"] != "smd":
                continue
            r = max(p["sx"], p["sy"])
            gx, gy = int(p["x"]//3), int(p["y"]//3)
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    for i in grid[(gx+dx, gy+dy)]:
                        v = V[i]
                        if point_in_pad(v["x"], v["y"], p, grow=v["size"]/2):
                            inside = point_in_pad(v["x"], v["y"], p, grow=-v["drill"]/2)
                            hits.append((fp["ref"], p["num"], v["drill"], inside, v["net"] == p["net"], v["net"], p["net"]))
    c = Counter((h[2]) for h in hits)
    print(f"  via/pad overlaps: {len(hits)}; hole fully inside pad: {sum(1 for h in hits if h[3])}; drills {dict(c)}")
    bad = [h for h in hits if not h[4]]
    print(f"  overlaps with a DIFFERENT net: {len(bad)}")
    for h in bad[:10]:
        print("     ", h)
    refs = Counter(h[0] for h in hits)
    print("  parts with via-in-pad:", ", ".join(f"{r}:{n}" for r, n in sorted(refs.items())))
    # vias of each drill class (for the POFV remark)
    vc = Counter(round(v["drill"], 2) for v in V)
    print(f"  via drill classes {dict(vc)}")
    # thermal holes that are pads (pad type thru_hole with small drill inside footprints)
    small = [(fp["ref"], p["num"], p["drill"]) for fp in footprints() for p in fp["pads"] if p["drill"] and max(p["drill"]) <= 0.35]
    print(f"  footprint pad holes <= 0.35 mm: {len(small)} {Counter(r for r,_,_ in small)}")

def sec_holes():
    print("== holes: mounting holes and their keep-outs ==")
    by = fp_by_ref()
    E = edge_segments()
    for fp in footprints():
        if fp["ref"].startswith(("H", "MH")) or "MountingHole" in fp["lib"]:
            p = fp["pads"][0] if fp["pads"] else None
            print(f"  {fp['ref']} {fp['lib']} at ({fp['x']:.3f},{fp['y']:.3f}) pads {[(q['num'], q['type'], q['sx'], q['drill'], q['net'], q['layers']) for q in fp['pads']][:2]} edge {dist_to_edge(fp['x'], fp['y'], E):.2f}")
            # anything within 3.5 mm radius
            near = []
            for g in footprints():
                if g is fp: continue
                for q in g["pads"]:
                    dd = math.hypot(q["x"]-fp["x"], q["y"]-fp["y"]) - max(q["sx"], q["sy"])/2
                    if dd < 3.5:
                        near.append((round(dd, 2), g["ref"], q["num"]))
            for v in vias():
                dd = math.hypot(v["x"]-fp["x"], v["y"]-fp["y"]) - v["size"]/2
                if dd < 3.5:
                    near.append((round(dd, 2), "via", v["net"]))
            for t in tracks():
                if t["layer"] not in ("F.Cu", "B.Cu"): continue
                dd = pt_seg(fp["x"], fp["y"], t["x1"], t["y1"], t["x2"], t["y2"]) - t["w"]/2
                if dd < 3.5:
                    near.append((round(dd, 2), "track " + t["layer"], t["net"]))
            print(f"     inside the 7.0 mm keep-out circle (r 3.5): {sorted(near)[:6]}")

def sec_tp():
    print("== tp: test points and their nets ==")
    tps = [fp for fp in footprints() if fp["ref"].startswith("TP")]
    print(f"  TP footprints on the board: {len(tps)}")
    for fp in sorted(tps, key=lambda f: int(re.sub(r'\D', '', f['ref']))):
        print(f"   {fp['ref']}: {[(p['num'], p['net'], p['type']) for p in fp['pads']]} at ({fp['x']:.1f},{fp['y']:.1f}) mask={[l for l in fp['pads'][0]['layers'] if 'Mask' in l]}")

def sec_heights():
    print("== heights: 3D model presence per footprint, through-hole parts ==")
    tht = [fp for fp in footprints() if "through_hole" in fp["attrs"]]
    print("  through-hole footprints:", ", ".join(f"{fp['ref']}" for fp in tht))
    bot = [fp["ref"] for fp in footprints() if fp["layer"] == "B.Cu"]
    print("  bottom-side footprints:", bot)

def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))

def sec_bom():
    print("== bom: BOM_JLC.csv / CPL_JLC.csv against the board ==")
    bom = read_csv("out/fab/BOM_JLC.csv")
    cpl = read_csv("out/fab/CPL_JLC.csv")
    print("  BOM columns:", list(bom[0].keys())); print("  CPL columns:", list(cpl[0].keys()))
    bom_refs = {}
    for row in bom:
        for r in re.split(r"[,\s]+", row.get("Designator", "")):
            if r:
                bom_refs[r] = row
    cpl_refs = {row["Designator"]: row for row in cpl}
    fps = fp_by_ref()
    # netlist DNP
    import xml.etree.ElementTree as ET
    root = ET.parse("audit/raw/netlist.xml").getroot()
    dnp = set(); allc = {}
    for c in root.iter("comp"):
        ref = c.get("ref")
        props = {p.get("name"): p.get("value") for p in c.iter("property")}
        allc[ref] = c
        if "dnp" in props:
            dnp.add(ref)
    fitted = [r for r in allc if r not in dnp and not re.match(r"^(TP|NT|FID|H\d|MH)", r)]
    print(f"  netlist parts {len(allc)}, DNP {len(dnp)}, fitted (excl. TP/NT/FID/H) {len(fitted)}")
    print(f"  BOM refs {len(bom_refs)}, CPL rows {len(cpl_refs)}")
    handfit = {"F301", "F321", "F401", "F431", "J201", "J1001"}
    miss_bom = sorted(set(fitted) - set(bom_refs) - handfit)
    miss_cpl = sorted(set(fitted) - set(cpl_refs) - handfit)
    print(f"  fitted, not hand-fit, missing from BOM: {miss_bom}")
    print(f"  fitted, not hand-fit, missing from CPL: {miss_cpl}")
    print(f"  in BOM but DNP: {sorted(set(bom_refs) & dnp)}; in CPL but DNP: {sorted(set(cpl_refs) & dnp)}")
    print(f"  in BOM not CPL: {sorted(set(bom_refs) - set(cpl_refs))}; in CPL not BOM: {sorted(set(cpl_refs) - set(bom_refs))}")
    print(f"  in BOM/CPL but not on the board: {sorted((set(bom_refs)|set(cpl_refs)) - set(fps))}")
    # LCSC consistency netlist vs BOM
    mism = []
    for r, row in bom_refs.items():
        c = allc.get(r)
        if c is None: continue
        fields = {fl.get("name"): (fl.text or "") for fl in c.iter("field")}
        lc = fields.get("LCSC", "")
        blc = row.get("LCSC Part #") or row.get("LCSC") or ""
        if lc and blc and lc.strip() != blc.strip():
            mism.append((r, lc, blc))
    print(f"  LCSC mismatches netlist vs BOM: {mism}")
    # CPL position / rotation vs board
    def num(s): return float(re.sub(r"[^0-9.\-]", "", s))
    devs = []
    rotdiff = Counter()
    for r, row in cpl_refs.items():
        fp = fps.get(r)
        if not fp: continue
        mx, my = num(row["Mid X"]), num(row["Mid Y"])
        # KiCad pos files: y negated
        d = min(math.hypot(mx - fp["x"], my + fp["y"]), math.hypot(mx - fp["x"], my - fp["y"]))
        crot = num(row["Rotation"])
        dr = (crot - fp["rot"]) % 360
        rotdiff[(fp["lib"].split(":")[-1], round(dr))] += 1
        if d > 0.05:
            devs.append((round(d, 3), r, fp["lib"].split(":")[-1], mx, my, fp["x"], fp["y"]))
        if row.get("Layer", "").lower() not in ("top", "t"):
            print("   CPL non-top:", r, row.get("Layer"))
    devs.sort(reverse=True)
    print(f"  CPL positions off the footprint origin by > 0.05 mm: {len(devs)}")
    for d in devs:
        print("     ", d)
    print("  CPL rotation minus board rotation, by footprint (nonzero only):")
    for (lib, dr), n in sorted(rotdiff.items()):
        if dr % 360:
            print(f"     {lib}: +{dr} x{n}")
    # BOM lines where the footprint in BOM differs among designators
    return bom_refs, cpl_refs

def sec_drc():
    print("== drc: warnings in audit/raw/drc.json ==")
    d = json.load(open("audit/raw/drc.json"))
    for key in ("violations", "unconnected_items", "schematic_parity"):
        items = d.get(key, [])
        print(f"  {key}: {len(items)}")
        c = Counter((it.get("type"), it.get("severity")) for it in items)
        for k, n in sorted(c.items()):
            print(f"     {k}: {n}")
    for i, it in enumerate(d.get("violations", [])):
        objs = "; ".join(f"{x.get('description','')} @({x.get('pos',{}).get('x')},{x.get('pos',{}).get('y')})" for x in it.get("items", []))
        print(f"  [{i+1}] {it.get('severity')} {it.get('type')}: {it.get('description')} :: {objs}")

def sec_erc():
    print("== erc: audit/raw/erc.json ==")
    d = json.load(open("audit/raw/erc.json"))
    for sh in d.get("sheets", []):
        for it in sh.get("violations", []):
            objs = "; ".join(x.get("description", "") for x in it.get("items", []))
            print(f"  {sh.get('path')} {it.get('severity')} {it.get('type')}: {it.get('description')} :: {objs}")

SECTIONS = dict(summary=sec_summary, conn=sec_conn, pins=sec_pins_local, dfm=sec_dfm, edge=sec_edge, mask=sec_mask,
                paste=sec_paste, vip=sec_vip, holes=sec_holes, tp=sec_tp, heights=sec_heights, bom=sec_bom,
                drc=sec_drc, erc=sec_erc)


# ---------------- mechanical: board vs the CAD handoff model (V19) ----------------
def to_board_frame(x, y):
    """KiCad (x right, y down) -> board frame Xb (grows left) / Yb (up).
    Offsets derived from H13 (85.8, 89.0) = S13 (124.2, 21) and H14 (221.5, 32.75) = S14 (-11.5, 77.25)."""
    return 210.0 - x, 110.0 - y

def sec_mech():
    print("== mech: routed board against out/cad_V19/board_model_V19.json ==")
    m = json.load(open("out/cad_V19/board_model_V19.json"))
    E = edge_segments()
    # outline vertices
    verts = set()
    for s in E:
        verts.add((round(s[0], 3), round(s[1], 3))); verts.add((round(s[2], 3), round(s[3], 3)))
    pcb_xb = sorted({(round(to_board_frame(*v)[0], 2), round(to_board_frame(*v)[1], 2)) for v in verts})
    model = [tuple(p) for p in m["board"]["outline_xb_yb"]]
    worst = 0
    for (xb, yb) in model:
        d = min(math.hypot(xb - a, yb - b) for a, b in pcb_xb)
        worst = max(worst, d)
    print(f"  outline: model has {len(model)} vertices; worst distance from a model vertex to a PCB edge vertex {worst:.3f} mm "
          f"(the PCB outline has {len(pcb_xb)} distinct vertices: R 1.0 corner arcs, so up to ~0.3-0.4 mm is the fillet)")
    # mounting holes
    by = fp_by_ref()
    for s in m["screws"]:
        best = min((math.hypot(to_board_frame(fp['x'], fp['y'])[0] - s['xb'], to_board_frame(fp['x'], fp['y'])[1] - s['yb']), fp['ref'])
                   for fp in footprints() if "MountingHole" in fp["lib"])
        print(f"  screw {s['id']} ({s['xb']}, {s['yb']}): nearest hole {best[1]} off by {best[0]:.3f} mm; model hole {s['hole_finished_mm']} pad {s['pad_dia_mm']} keep-out {s['keepout_dia_mm']}")
    # connectors pin 1
    for c in m["connectors"]:
        fp = by.get(c["ref"])
        p1 = [p for p in fp["pads"] if p["num"] == "1"][0]
        xb, yb = to_board_frame(p1["x"], p1["y"])
        d = math.hypot(xb - c["pin1"][0], yb - c["pin1"][1])
        print(f"  {c['ref']}: pin 1 PCB ({xb:.2f}, {yb:.2f}) net {p1['net']} | model ({c['pin1'][0]}, {c['pin1'][1]}) net {c['pin1'][2]}: off {d:.3f} mm, rot {fp['rot']:.0f}")
    # parts: centre of pads vs model body box centre
    mp = {p["ref"]: p for p in m["parts"]}
    moved, missing = [], []
    for fp in footprints():
        r = fp["ref"]
        if not fp["pads"] or r.startswith(("H", "FID", "NT")):
            continue
        if r not in mp:
            missing.append(r); continue
        xb, yb = to_board_frame(fp["x"], fp["y"])
        p = mp[r]
        inside = (min(p["xb0"], p["xb1"]) - 0.6 <= xb <= max(p["xb0"], p["xb1"]) + 0.6 and min(p["yb0"], p["yb1"]) - 0.6 <= yb <= max(p["yb0"], p["yb1"]) + 0.6)
        if not inside:
            cx, cy = (p["xb0"] + p["xb1"]) / 2, (p["yb0"] + p["yb1"]) / 2
            moved.append((round(math.hypot(xb - cx, yb - cy), 2), r, p["height_mm"]))
    print(f"  footprints on the PCB not in the V19 model: {missing}")
    moved.sort(reverse=True)
    print(f"  footprints whose origin lies outside their V19 model body box (+0.6 mm): {len(moved)}")
    for x in moved[:30]:
        print("     ", x)
    gone = sorted(set(mp) - set(by))
    print(f"  V19 model parts not on the PCB: {gone}")
    # height limit zones
    for hl in m["height_limits"]:
        x0, y0, x1, y1 = hl["rect"]
        hits = [(p["ref"], p["height_mm"]) for p in m["parts"] if not (p["xb1"] < x0 or p["xb0"] > x1 or p["yb1"] < y0 or p["yb0"] > y1) and p["height_mm"] > hl["max_h"]]
        print(f"  height limit {hl['what']} rect {hl['rect']} max {hl['max_h']}: parts over it {hits}")
    print(f"  tallest parts: {m['tallest'][:6]}")

SECTIONS["mech"] = sec_mech


def sec_lid():
    """Parts under the lid heat blocks / pedestals (V19 model rectangles), and mask openings for COATING.md."""
    print("== lid: parts under the lid blocks; F/B.Mask graphics ==")
    m = json.load(open("out/cad_V19/board_model_V19.json"))
    heights = {p["ref"]: p["height_mm"] for p in m["parts"]}
    def bbox(fp):
        xs, ys = [], []
        for p in fp["pads"]:
            for (x, y) in pad_corners(p):
                xb, yb = to_board_frame(x, y); xs.append(xb); ys.append(yb)
        return min(xs), min(ys), max(xs), max(ys)
    regions = []
    for st in m["lid_steps"]:
        i, o = st["inner"], st["outer"]
        regions.append((st["name"] + " inner", (i["xb0"], i["yb0"], i["xb1"], i["yb1"]), i["clear_mm"] - i["pad_mm"], st["fets"]))
        regions.append((st["name"] + " outer", (o["xb0"], o["yb0"], o["xb1"], o["yb1"]), o["clear_mm"] - o["pad_mm"], st["fets"]))
    for pd in m["pedestals"]:
        regions.append((pd["ref"] + " pedestal", (pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]), pd["clear"] - 1.0, [pd["ref"]]))
    for name, (x0, y0, x1, y1), hmax, own in regions:
        hits, nets = [], set()
        for fp in footprints():
            if not fp["pads"]: continue
            a, b2, c, d = bbox(fp)
            if c < x0 or a > x1 or d < y0 or b2 > y1: continue
            hits.append((fp["ref"], heights.get(fp["ref"])))
            nets |= {p["net"].split("/")[-1] for p in fp["pads"] if p["net"]}
        over = [(r, h) for r, h in hits if (h is None or h > hmax + 1e-6) and r not in own]
        print(f"  {name}: limit {hmax:.2f} mm; parts {hits}; over limit {over}; nets {sorted(nets)}")
    b = load()
    n = 0
    for g in b[1:]:
        if isinstance(g, list) and g and g[0].startswith("gr_"):
            l = kid(g, "layer")
            if l and l[1] in ("F.Mask", "B.Mask"):
                n += 1
    zm = [z for z in kids(b, "zone") if any("Mask" in str(x) for x in (kid(z, "layer") or kid(z, "layers") or [])[1:])]
    print(f"  board-level graphics on F/B.Mask: {n}; zones on a mask layer: {len(zm)} (0 and 0 = no bare copper under the lid blocks)")

SECTIONS["lid"] = sec_lid

if __name__ == "__main__":
    args = sys.argv[1:] or ["all"]
    if args == ["all"]:
        args = list(SECTIONS)
    for a in args:
        SECTIONS[a]()
        print()
