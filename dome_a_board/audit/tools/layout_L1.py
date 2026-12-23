#!/usr/bin/env python3
"""L1_layout_power audit: geometric checks of the routed board (read-only).
Stage 1 (KiCad python):   timeout 300 kipython audit/tools/layout_L1_export.py      -> audit/tools/_L1_cache/geom.json
Stage 2 (this file):      timeout 600 .venv/bin/python audit/tools/layout_L1.py > audit/tools/layout_L1_out.txt
Stage 3 (current paths):  timeout 900 .venv/bin/python audit/tools/layout_L1_paths.py > audit/tools/layout_L1_paths_out.txt
Sections: A stack-up and layer use, B hot loops, C switch nodes, D gate drive, E current sense (incl. Kelvin error by
DC solve), F exposed pads / ground pins, G ground return solve, H plane continuity under fast signals, J 4- and 2-layer
counterfactual (crossings).
Every printed line starts with a tag [A..J-nn] that the review cites.
"""
import sys, math
sys.path.insert(0, "audit/tools")
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from l1_geom import G, FP, LAYERS, poly, track_geom, short, full_net, pad_geom, net_copper
from l1_solve import solve, CU, SEQ, TOTAL_T

OUT = []
def say(tag, msg):
    print(f"[{tag}] {msg}")

def centroid(ref, nums, layer="F.Cu"):
    gs = [pad_geom(ref, n, layer) for n in nums]
    u = unary_union([g for g in gs if g is not None])
    return (u.centroid.x, u.centroid.y), u

def shoelace(pts):
    a = 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

# ---------------------------------------------------------------- A: stack-up and layer use
def sec_A():
    say("A-01", "stack-up from kicad/dome-a-core/dome-a-core.kicad_pcb (setup/stackup): " + "; ".join(f"{n} {typ} {th:.4f} mm" for n, typ, th in SEQ if typ != "Top Silk Screen" and typ != "Bottom Silk Screen"))
    say("A-02", f"copper layers {G['copper_layers']}; copper thickness: " + ", ".join(f"{l} {v[0]*1000:.1f} um" for l, v in CU.items()) + f"; sum of stack {TOTAL_T:.3f} mm; board thickness setting {G['board_thickness_mm']} mm")
    inner = [v[0] for l, v in CU.items() if l.startswith("In")]
    say("A-03", f"inner copper in the file {inner[0]*1000:.1f} um vs 17.5 um (0.5 oz) quoted by the brief / ORDER_NOTES; outer {CU['F.Cu'][0]*1000:.0f} um = 2 oz")
    # board area: In1 GND zone outline
    outl = [poly(d) for z in G["zones"] if z["net"] == "GND" and "In1.Cu" in z["layers"] for d in z["outline"]]
    board = unary_union([p for p in outl if p is not None])
    say("A-04", f"board area (In1 GND zone outline) {board.area:.0f} mm2; bbox {G['bbox']}")
    for l in LAYERS:
        zs = {}
        for z in G["zones"]:
            for d in z["fill"].get(l, []):
                p = poly(d)
                if p is not None:
                    zs[short(z["net"])] = zs.get(short(z["net"]), 0) + p.area
        tr = [t for t in G["tracks"] if t["layer"] == l]
        tl = {}
        for t in tr:
            tl[short(t["net"])] = tl.get(short(t["net"]), 0) + LineString([t["s"], t["e"]]).length
        vias_l = sum(1 for v in G["vias"] if l in v["flashed"])
        gnd = zs.get("GND", 0)
        say("A-05", f"{l}: zone fill {sum(zs.values()):.0f} mm2 in {len(zs)} nets (GND {gnd:.0f} mm2 = {100*gnd/board.area:.0f} % of board); "
                    f"{len(tr)} track segments, {sum(tl.values()):.0f} mm, {len(tl)} nets; via pads flashed {vias_l}")
        top = sorted(zs.items(), key=lambda x: -x[1])[:10]
        say("A-06", f"{l}: largest pours: " + ", ".join(f"{n} {a:.0f}" for n, a in top))
        topt = sorted(tl.items(), key=lambda x: -x[1])[:12]
        say("A-07", f"{l}: longest track nets (mm): " + ", ".join(f"{n} {a:.0f}" for n, a in topt))
    # power nets on inner signal layers
    for l in ("In2.Cu", "In3.Cu"):
        rows = {}
        for t in G["tracks"]:
            if t["layer"] == l and short(t["net"]) in ("BAT_BANK", "CHG_BUS", "VBAT_SYS", "PI_5V_BUCK", "CHG_OVP_MID", "+5V_PI", "PK_A1", "PK_A2", "P1_PK", "P2_PK", "CHG_VIN", "PV_POS", "CHG_OUT", "CHG_BAT"):
                n = short(t["net"]); L = LineString([t["s"], t["e"]]).length
                r = rows.setdefault(n, [0, 9, 0]); r[0] += L; r[1] = min(r[1], t["w"]); r[2] = max(r[2], t["w"])
        say("A-08", f"power-net tracks on {l} (0.5 oz): " + ("; ".join(f"{n} {v[0]:.1f} mm, w {v[1]:.2f}..{v[2]:.2f} mm" for n, v in rows.items()) or "none"))
    return board

# ---------------------------------------------------------------- B: hot loops
def loop(tag, name, pts_named):
    pts = [p for n, p in pts_named]
    a = shoelace(pts)
    per = sum(math.dist(p, q) for p, q in zip(pts, pts[1:] + pts[:1]))
    say(tag, f"{name}: loop through " + " -> ".join(f"{n}({p[0]:.2f},{p[1]:.2f})" for n, p in pts_named) + f"; enclosed area {a:.1f} mm2, perimeter {per:.1f} mm")
    # In1 GND under the loop polygon
    P = Polygon(pts).buffer(0)
    in1 = net_copper("GND", "In1.Cu", with_tracks=False, with_pads=False, with_vias=False)
    if P.area > 0:
        say(tag, f"{name}: In1.Cu GND plane covers {100*P.intersection(in1).area/P.area:.0f} % of the loop area (plane 0.21 mm under F.Cu, A-01)")
    return a

def sec_B():
    for r in ("Q101", "Q102", "Q103", "Q104", "U101", "L101", "U1001", "L1001"):
        f = FP[r]; say("B-01", f"{r} side {f['side']} at ({f['x']:.2f},{f['y']:.2f}) rot {f['rot']:.0f}")
    q101d, _ = centroid("Q101", [5, 6, 7]); q101s, _ = centroid("Q101", [1, 2, 3])
    q102d, _ = centroid("Q102", [8]); q102s, _ = centroid("Q102", [1, 2, 3])
    q104d, _ = centroid("Q104", [5, 6, 7]); q104s, _ = centroid("Q104", [1, 2, 3])
    q103d, _ = centroid("Q103", [8]); q103s, _ = centroid("Q103", [1, 2, 3])
    for cap in ("C112", "C108", "C109", "C110", "C111", "C156", "C157", "C158", "C159"):
        c1, _ = centroid(cap, [1]); c2, _ = centroid(cap, [2])
        loop("B-02", f"buck input loop with {cap} ({FP[cap]['val']})", [(f"{cap}.1 CHG_VIN", c1), ("Q101 D pins", q101d), ("Q101 S pins", q101s), ("Q102 D tab", q102d), ("Q102 S pins", q102s), (f"{cap}.2 GND", c2)])
    for cap in ("C126", "C123", "C122", "C124", "C125"):
        c1, _ = centroid(cap, [1]); c2, _ = centroid(cap, [2])
        loop("B-03", f"boost output loop with {cap} ({FP[cap]['val']})", [(f"{cap}.1 CHG_OUT", c1), ("Q104 D pins", q104d), ("Q104 S pins", q104s), ("Q103 D tab", q103d), ("Q103 S pins", q103s), (f"{cap}.2 GND", c2)])
    vin, _ = centroid("U1001", [8]); pg, _ = centroid("U1001", [9])
    for cap in ("C1010", "C1009", "C1015", "C1008", "C1007", "C1016"):
        c1, _ = centroid(cap, [1]); c2, _ = centroid(cap, [2])
        loop("B-04", f"TPS56837 input loop with {cap} ({FP[cap]['val']})", [(f"{cap}.1 VBAT_SYS", c1), ("U1001.8 VIN", vin), ("U1001.9 PGND", pg), (f"{cap}.2 GND", c2)])
    # distances of the caps to the pins they serve
    for cap, pin in (("C1010", "U1001.8"), ("C1009", "U1001.8"), ("C1002", "L1001.2")):
        r, n = pin.split(".")
        d = pad_geom(cap, 1).distance(pad_geom(r, n))
        say("B-05", f"edge gap {cap}.1 to {pin}: {d:.2f} mm")
    # bulk polymer caps: distance from the FET pins
    for cap, tgt in (("C104", q101d), ("C107", q101d), ("C127", q104d), ("C137", q104d)):
        c1, _ = centroid(cap, [1])
        say("B-06", f"polymer {cap} + pad centre is {math.dist(c1, tgt):.1f} mm from the FET pins it serves")

# ---------------------------------------------------------------- C: switch nodes
def sec_C():
    in1 = net_copper("GND", "In1.Cu", with_tracks=False, with_pads=False, with_vias=False)
    for n in ("CHG_SW1", "CHG_SW2", "PI_SW"):
        fn = full_net(n)
        tot = 0
        for l in LAYERS:
            c = net_copper(fn, l)
            if c.area > 0.01:
                tot += c.area
                extra = ""
                if l == "F.Cu":
                    cov = c.intersection(in1).area / c.area
                    extra = f"; In1 GND under it {100*cov:.0f} %"
                say("C-01", f"{n} copper on {l}: {c.area:.1f} mm2{extra}")
        pads = [(f['ref'], p['num'], round(pad_geom(f['ref'], p['num']).area, 1)) for f in G['fps'] for p in f['pads'] if p['net'] == fn and pad_geom(f['ref'], p['num']) is not None]
        say("C-02", f"{n} total copper {tot:.1f} mm2; pads on the node: {pads}")
        # signals on In2/In3 under the node
        F = net_copper(fn, "F.Cu")
        under = sorted({short(t['net']) for t in G['tracks'] if t['layer'] in ('In2.Cu', 'In3.Cu', 'B.Cu') and track_geom(t).intersects(F)})
        say("C-03", f"nets routed on In2/In3/B.Cu under the {n} F.Cu copper: {under}")
    # DNP parts that sit on switch nodes
    for r in ("D103", "D104", "R135", "R136", "C132", "C133", "TP102", "TP103"):
        f = FP[r]
        say("C-04", f"{r} ({f['val'][:40]}) pads " + ", ".join(f"{p['num']}:{short(p['net'])} {pad_geom(r, p['num']).area:.1f} mm2" for p in f['pads'] if p['net'] and pad_geom(r, p['num']) is not None))

# ---------------------------------------------------------------- D: gate drive
def tracks_of(n):
    fn = full_net(n)
    return [t for t in G["tracks"] if t["net"] == fn]

def sec_D():
    in1 = net_copper("GND", "In1.Cu", with_tracks=False, with_pads=False, with_vias=False)
    for n in ("CHG_HIDRV1", "CHG_LODRV1", "CHG_HIDRV2", "CHG_LODRV2", "CHG_Q101_G", "CHG_Q102_G", "CHG_Q103_G", "CHG_Q104_G", "CHG_BTST1", "CHG_BTST1_C", "CHG_BTST2", "CHG_BTST2_C", "CHG_DRV_SUP", "CHG_REGN"):
        tr = tracks_of(n)
        if not tr:
            say("D-01", f"{n}: no tracks"); continue
        L = sum(LineString([t['s'], t['e']]).length for t in tr)
        ws = [t['w'] for t in tr]
        lay = sorted({t['layer'] for t in tr})
        nv = sum(1 for v in G['vias'] if v['net'] == full_net(n))
        Lnarrow = sum(LineString([t['s'], t['e']]).length for t in tr if t['w'] < 0.508 - 1e-6)
        say("D-01", f"{n}: {L:.1f} mm of track on {lay}, width {min(ws):.2f}..{max(ws):.2f} mm, {Lnarrow:.1f} mm narrower than 0.508 mm (20 mil, bq25756.pdf p.71/p.72), {nv} vias")
    # pairing HIDRVx with its SWx pin trace; distance to LODRV
    for hi, sw, lo in (("CHG_HIDRV1", "CHG_SW1", "CHG_LODRV1"), ("CHG_HIDRV2", "CHG_SW2", "CHG_LODRV2")):
        hg = unary_union([LineString([t['s'], t['e']]) for t in tracks_of(hi) + tracks_of(hi.replace('HIDRV', 'Q10') )] ) if False else unary_union([LineString([t['s'], t['e']]) for t in tracks_of(hi)])
        # the SW pin trace: SW net tracks (narrow ones, the pin trace) on any layer
        swt = [t for t in tracks_of(sw) if t['w'] < 1.0]
        swg = unary_union([LineString([t['s'], t['e']]) for t in swt]) if swt else None
        swall = unary_union([net_copper(full_net(sw), l) for l in LAYERS])
        pts = [hg.interpolate(k / 50, normalized=True) for k in range(51)]
        d_sw = [p.distance(swall) for p in pts]
        say("D-02", f"{hi}: distance from points along its track to any {sw} copper: median {np.median(d_sw):.2f} mm, max {max(d_sw):.2f} mm; "
                    f"{sw} pin-trace segments (w<1 mm): {len(swt)}, length {sum(LineString([t['s'], t['e']]).length for t in swt):.1f} mm on {sorted({t['layer'] for t in swt})}")
        log = unary_union([track_geom(t) for t in tracks_of(lo)])
        hig = unary_union([track_geom(t) for t in tracks_of(hi)])
        say("D-03", f"{hi} to {lo}: closest copper edge gap {hig.distance(log):.2f} mm; parallel length within 1 mm: {hig.buffer(1.0).intersection(log).area / max(0.01, np.mean([t['w'] for t in tracks_of(lo)])):.1f} mm (approx.)")
    for lo in ("CHG_LODRV1", "CHG_LODRV2"):
        g = unary_union([track_geom(t) for t in tracks_of(lo) if t['layer'] == 'F.Cu'])
        if g.area > 0:
            say("D-04", f"{lo}: In1 GND plane under its F.Cu track {100*g.intersection(in1).area/g.area:.0f} %")
    # U101 to FET gate distance (straight line)
    for pin, q in ((27, "Q101"), (25, "Q102"), (21, "Q103"), (19, "Q104")):
        a, _ = centroid("U101", [pin]); b, _ = centroid(q, [4])
        say("D-05", f"U101.{pin} to {q}.4 gate pin straight-line {math.dist(a, b):.1f} mm")

# ---------------------------------------------------------------- E: current sense
def sec_E():
    allsw = unary_union([net_copper(full_net(n), l) for n in ("CHG_SW1", "CHG_SW2") for l in LAYERS])
    for p, n in (("PV_POS", "R103"), ("CHG_VIN", "R104"), ("CHG_OUT", "R105"), ("CHG_BAT", "R106"), ("CHG_ACP", None), ("CHG_ACN", None), ("CHG_SRP", None), ("CHG_SRN", None)):
        tr = tracks_of(p) if n is None else None
        if n is None:
            L = {}
            for t in tr:
                L[t['layer']] = L.get(t['layer'], 0) + LineString([t['s'], t['e']]).length
            g = unary_union([track_geom(t) for t in tr])
            say("E-01", f"{p}: track per layer {', '.join(f'{k} {v:.1f} mm' for k, v in L.items())}; widths {sorted({t['w'] for t in tr})}; closest SW1/SW2 copper (any layer) {g.distance(allsw):.2f} mm")
    # pairing: ACP vs ACN, SRP vs SRN and the unfiltered pairs (by layer)
    def pairdist(a, b):
        ta = tracks_of(a); tb = tracks_of(b)
        res = []
        for l in LAYERS:
            la = [LineString([t['s'], t['e']]) for t in ta if t['layer'] == l]
            lb = unary_union([LineString([t['s'], t['e']]) for t in tb if t['layer'] == l]) if any(t['layer'] == l for t in tb) else None
            if not la:
                continue
            g = unary_union(la); Lg = g.length
            if lb is None:
                res.append(f"{l}: {Lg:.1f} mm, partner absent on this layer"); continue
            pts = [g.interpolate(k / 40, normalized=True) for k in range(41)]
            ds = [q.distance(lb) for q in pts]
            res.append(f"{l}: {Lg:.1f} mm, gap to partner median {np.median(ds):.2f} max {max(ds):.2f} mm")
        return "; ".join(res)
    say("E-02", "CHG_ACP vs CHG_ACN (filtered, R103/R104 to U101): " + pairdist("CHG_ACP", "CHG_ACN"))
    say("E-02", "CHG_ACN vs CHG_ACP: " + pairdist("CHG_ACN", "CHG_ACP"))
    say("E-03", "CHG_SRP vs CHG_SRN: " + pairdist("CHG_SRP", "CHG_SRN"))
    say("E-03", "CHG_SRN vs CHG_SRP: " + pairdist("CHG_SRN", "CHG_SRP"))
    # Kelvin error by DC solve: shunt terminal currents, the sense resistor pad as a zero-current probe
    for net, t_in, t_out, probe, shunt_mohm, I in (
            ("PV_POS", ("F201.2", [("F201", [2])]), ("R101.1", [("R101", [1])]), ("R103.1", [("R103", [1])]), 2.0, 7.4),
            ("CHG_VIN", ("R101.2", [("R101", [2])]), ("Q101.D", [("Q101", [5, 6, 7, 8])]), ("R104.1", [("R104", [1])]), 2.0, 7.4),
            ("CHG_OUT", ("Q104.D", [("Q104", [5, 6, 7, 8])]), ("R102.1", [("R102", [1])]), ("R105.1", [("R105", [1])]), 5.0, 8.5),
            ("CHG_BAT", ("R102.2", [("R102", [2])]), ("JP101.1", [("JP101", [1])]), ("R106.1", [("R106", [1])]), 5.0, 8.5)):
        r = solve(full_net(net), [(t_in[0], t_in[1], I), (probe[0], probe[1], 0.0), (t_out[0], t_out[1], -I)], h=0.05)
        vt = r["Vterm"]
        shunt_side = t_out[0] if t_out[0].startswith("R10") else t_in[0]
        err = vt[probe[0]] - vt[shunt_side]
        say("E-04", f"{net}: at {I} A the sense pad {probe[0]} sits {err*1e3:+.3f} mV from the shunt pad {shunt_side} "
                    f"({100*err/(I*shunt_mohm*1e-3):+.1f} % of the {shunt_mohm} mohm shunt drop {I*shunt_mohm:.1f} mV); terminal voltages mV: "
                    + ", ".join(f"{k} {v*1e3:.3f}" for k, v in vt.items()))
    # FB divider top: where R110.1 taps CHG_BAT
    say("E-05", "FB divider top R110.1 (CHG_BAT) copper contacts: see E-06")
    fn = full_net("CHG_BAT")
    pad = pad_geom("R110", 1)
    thin = [t for t in G["tracks"] if t["net"] == fn and t["w"] <= 0.45]
    say("E-06", f"R110 at ({FP['R110']['x']:.1f},{FP['R110']['y']:.1f}); R102 at ({FP['R102']['x']:.1f},{FP['R102']['y']:.1f}); JP101 at ({FP['JP101']['x']:.1f},{FP['JP101']['y']:.1f}); thin CHG_BAT tracks {len(thin)}")

# ---------------------------------------------------------------- F: exposed pads, ground pins
def vias_in_pad(ref, num, layer="F.Cu"):
    g = pad_geom(ref, num, layer)
    vs = [v for v in G["vias"] if g.contains(Point(v["x"], v["y"]))]
    return g, vs

def sec_F():
    for ref, num in (("U101", 37), ("U1001", 9), ("U1001", 3), ("U1201", 15), ("U105", 13), ("Q101", 8), ("Q102", 8), ("Q103", 8), ("Q104", 8), ("Q305", 5), ("Q306", 5), ("Q1001", 8)):
        if not any(p["num"] == str(num) for p in FP[ref]["pads"]):
            say("F-01", f"{ref}.{num}: no such pad"); continue
        g, vs = vias_in_pad(ref, num)
        thv = [p for p in FP[ref]["pads"] if p["num"] == str(num) and len(p["poly"]) > 1]
        netn = short([p["net"] for p in FP[ref]["pads"] if p["num"] == str(num)][0])
        say("F-01", f"{ref}.{num} ({netn}) pad area {g.area:.1f} mm2: {len(vs)} vias inside (drills {sorted({v['drill'] for v in vs})}), {len(thv)} plated holes in the footprint pad; layers reached: {sorted({l for v in vs for l in v['flashed']} | {l for p in thv for l in p['poly']})}")
    # GND vias near U101 and the distance of analog ground pads to the nearest GND via
    gv = [v for v in G["vias"] if v["net"] == "GND"]
    for ref, num in (("R117", 2), ("R118", 2), ("C120", 2), ("C121", 2), ("C130", 2), ("C131", 2), ("C135", 2), ("C1012", 2), ("R1003", 2), ("R1007", 2), ("R1001", 2)):
        g = pad_geom(ref, num)
        d = min(g.distance(Point(v["x"], v["y"])) for v in gv)
        say("F-02", f"{ref}.{num} GND pad: nearest GND via {d:.2f} mm")
    g37 = pad_geom("U101", 37)
    say("F-03", f"U101 EP at ({g37.centroid.x:.2f},{g37.centroid.y:.2f}); PGND pins 17/22: " + ", ".join(f"{n}: {pad_geom('U101', n).distance(g37):.2f} mm to EP" for n in (17, 22)))
    # TPS56837: AGND pin 3 and PGND pin 9 connection
    for n in (3, 9):
        g = pad_geom("U1001", n)
        tr = [t for t in G["tracks"] if t["net"] == "GND" and t["layer"] == "F.Cu" and track_geom(t).intersects(g)]
        say("F-04", f"U1001.{n}: {len(tr)} GND tracks touch it; vias in pad {len(vias_in_pad('U1001', n)[1])}; GND F.Cu pour touches: {net_copper('GND', 'F.Cu', with_tracks=False, with_pads=False, with_vias=False).intersects(g)}")

# ---------------------------------------------------------------- H: plane continuity under fast signals
def sec_H():
    planes = {l: net_copper("GND", l, with_tracks=False, with_pads=False, with_vias=False) for l in ("In1.Cu", "In4.Cu")}
    ref = {"F.Cu": "In1.Cu", "In2.Cu": "In1.Cu", "In3.Cu": "In4.Cu", "B.Cu": "In4.Cu"}
    for n in ("AM_DP", "AM_DM", "CHG_LODRV1", "CHG_LODRV2", "CHG_HIDRV1", "CHG_HIDRV2", "CHG_SDA", "CHG_SCL", "I2C_A_SDA", "I2C_A_SCL", "CHG_SRP", "CHG_SRN", "CHG_ACP", "CHG_ACN", "PI_FB"):
        tr = tracks_of(n)
        tot = 0; off = 0; offpts = []
        for t in tr:
            ls = LineString([t["s"], t["e"]]); L = ls.length
            if L == 0: continue
            k = max(2, int(L / 0.1))
            pl = planes[ref[t["layer"]]]
            for i in range(k + 1):
                p = ls.interpolate(i / k, normalized=True)
                tot += 1
                if not pl.contains(p):
                    off += 1; offpts.append((round(p.x, 1), round(p.y, 1), t["layer"]))
        say("H-01", f"{n}: {len(tr)} segments; samples over a reference-plane void {off}/{tot}" + (f"; e.g. {sorted(set(offpts))[:6]}" if off else ""))
    for n in ("CHG_SW1", "CHG_SW2", "PI_SW"):
        c = net_copper(full_net(n), "F.Cu")
        v = c.difference(planes["In1.Cu"])
        say("H-02", f"{n}: F.Cu node area {c.area:.1f} mm2, area with no In1 GND beneath {v.area:.2f} mm2")
    # largest voids in In1 inside the board
    outl = [poly(d) for z in G["zones"] if z["net"] == "GND" and "In1.Cu" in z["layers"] for d in z["outline"]]
    board = unary_union([p for p in outl if p is not None])
    for l in ("In1.Cu", "In4.Cu"):
        voids = board.difference(planes[l])
        vs = sorted(getattr(voids, "geoms", [voids]), key=lambda g: -g.area)
        say("H-03", f"{l}: GND covers {100*planes[l].area/board.area:.1f} % of the board; largest voids (mm2, centroid, longest side): " +
            ", ".join(f"{g.area:.1f} at ({g.centroid.x:.1f},{g.centroid.y:.1f}) {max(g.bounds[2]-g.bounds[0], g.bounds[3]-g.bounds[1]):.1f} mm" for g in vs[:6]))

# ---------------------------------------------------------------- J: 4- and 2-layer counterfactual
def sec_J():
    def segs(l):
        return [(t["net"], LineString([t["s"], t["e"]]).buffer(t["w"] / 2 + 0.1)) for t in G["tracks"] if t["layer"] == l and t["net"]]
    def crossings(A, B):
        from shapely.strtree import STRtree
        geoms = [g for n, g in B]; nets = [n for n, g in B]
        tree = STRtree(geoms)
        pairs = set()
        for na, ga in A:
            for j in tree.query(ga):
                if nets[j] != na and geoms[j].intersects(ga):
                    pairs.add((na, nets[j]))
        return pairs
    i2, i3, b = segs("In2.Cu"), segs("In3.Cu"), segs("B.Cu")
    p23 = crossings(i2, i3)
    say("J-01", f"In2 and In3 tracks of different nets that overlap in plan (would short if merged on one layer): {len(p23)} net pairs")
    bz = [(z["net"], poly(d)) for z in G["zones"] for d in z["fill"].get("B.Cu", []) if poly(d) is not None and z["net"] != "GND"]
    p3b = crossings(i3, b + bz)
    say("J-02", f"In3 tracks moved onto B.Cu would cross B.Cu tracks/pours of other nets: {len(p3b)} net pairs")
    fz = [(z["net"], poly(d)) for z in G["zones"] for d in z["fill"].get("F.Cu", []) if poly(d) is not None and z["net"] != "GND"]
    f = segs("F.Cu")
    p2f = crossings(i2, f + fz)
    say("J-03", f"In2 tracks moved onto F.Cu would cross F.Cu tracks/pours of other nets: {len(p2f)} net pairs")


# ---------------------------------------------------------------- K: pin-table data (part-to-pin gaps, routed length)
def sec_K():
    from shapely.geometry import Point
    def gap(a, b):
        ra, na = a.split("."); rb, nb = b.split(".")
        return pad_geom(ra, na).distance(pad_geom(rb, nb))
    def netlen(n):
        tr = tracks_of(n)
        return sum(LineString([t['s'], t['e']]).length for t in tr), sorted({t['layer'] for t in tr}), sum(1 for v in G['vias'] if v['net'] == full_net(n))
    rows = [("U101.24", "C120.1", "CHG_REGN"), ("U101.23", "C121.1", "CHG_DRV_SUP"), ("U101.32", "C113.1", "CHG_VACP"), ("U101.33", "C114.1", "CHG_VACP"),
            ("U101.30", "C115.1", "CHG_ACP"), ("U101.29", "C115.2", "CHG_ACN"), ("U101.30", "C116.1", "CHG_ACP"), ("U101.29", "C117.1", "CHG_ACN"),
            ("U101.14", "C129.1", "CHG_SRP"), ("U101.13", "C129.2", "CHG_SRN"), ("U101.14", "C130.1", "CHG_SRP"), ("U101.13", "C131.1", "CHG_SRN"),
            ("U101.26", "R129.1", "CHG_BTST1"), ("U101.20", "R130.1", "CHG_BTST2"), ("U101.10", "R117.1", "CHG_ILIM"), ("U101.36", "R118.1", "CHG_FSW"),
            ("U101.12", "R111.1", "CHG_FB"), ("U101.11", "R111.2", "CHG_FBG"), ("U101.12", "R110.2", "CHG_FB"), ("U101.34", "R107.2", "CHG_ACUV"), ("U101.35", "R108.2", "CHG_ACOV"),
            ("U101.9", "R181.1", "CHG_ICHG"), ("U101.8", "R171.2", "CHG_TS"), ("U101.7", "R142.2", "CHG_CE_PIN"), ("U101.28", "C118.2", "CHG_SW1"), ("U101.18", "C119.2", "CHG_SW2"),
            ("U1001.7", "R1006.1", "PI_BOOT"), ("U1001.5", "C1012.1", "PI_SS"), ("U1001.2", "R1003.1", "PI_FB"), ("U1001.2", "C1001.2", "PI_FB"), ("U1001.10", "R1001.1", "PI_MODE"),
            ("U1001.1", "C1018.1", "PI_5V_EN"), ("U1001.4", "R1008.1", "PI_5V_PG"), ("U1001.8", "C1010.1", "VBAT_SYS"), ("U1001.6", "C1011.2", "PI_SW")]
    for pin, part, net in rows:
        L, lay, nv = netlen(net)
        say("K-01", f"{pin} -> {part} ({net}): pad edge gap {gap(pin, part):.2f} mm; net routed {L:.1f} mm on {lay}, {nv} vias")
    # thermal relief spokes of the pack / dish minus pins on the inner planes
    for ref in ("J301", "J321", "J401", "J431", "J1201"):
        p = [q for q in FP[ref]["pads"] if q["net"] == "GND"][0]
        c = Point(p["x"], p["y"])
        for l in ("F.Cu", "In1.Cu", "In4.Cu", "B.Cu"):
            pl = net_copper("GND", l, with_tracks=True, with_pads=False, with_vias=False)
            r0 = max(pad_geom(ref, p["num"], l).bounds[2] - p["x"], 0.9) if pad_geom(ref, p["num"], l) is not None else 0.9
            ring = c.buffer(r0 + 0.35).difference(c.buffer(r0 + 0.15))
            w = pl.intersection(ring).area / 0.2
            say("K-02", f"{ref}.{p['num']} (GND) on {l}: copper crossing a ring 0.15..0.35 mm outside the pad = {w:.2f} mm of width (full ring {2*math.pi*(r0+0.25):.1f} mm)")

if __name__ == "__main__" and "K" in sys.argv[1:]:
    sec_K()

if __name__ == "__main__":
    print(__doc__)
    if not sys.argv[1:]:
        sec_A(); sec_B(); sec_C(); sec_D(); sec_E(); sec_F(); sec_H(); sec_J(); sec_K()
