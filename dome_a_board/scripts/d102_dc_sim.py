"""d102_dc_sim.py DUMP_DIR OUT_DIR  -- DC current-flow simulation on the routed copper (numpy, scipy, pillow).
"Run current through the board": for each power path, the net's real copper (stored pours, tracks, pads, vias, every
layer) is rasterised on a 0.1 mm grid and solved as a resistor sheet network; vias and plated holes join the layers
through their barrels. The design current is pushed in at the source pads and taken out at the sink pads.
Result per path: resistance, voltage drop, power lost in the copper, the highest current density and where it is,
and a picture of where the power is dissipated. Copper only: FETs, shunts, fuses and connectors are not in it.
Assumptions: copper 1.72e-8 ohm m at 20 C (x 1.25 at 85 C); outer layers 70 um, inner 15.2 um (board stackup);
via / hole plating 20 um; a part's pads are tied together at the part (lead frame); parallel parts share equally.
Input dump: kipython scripts/d102_dump_board.py BOARD DUMP_DIR."""
import sys, os, json, math, collections
import numpy as np
from PIL import Image, ImageDraw
import scipy.sparse as sp, scipy.sparse.linalg as spla
D, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
fps = json.load(open(D + "/footprints.json")); t = json.load(open(D + "/tracks.json")); segs, vias = t["segments"], t["vias"]
zf = json.load(open(D + "/zone_fills.json")); FP = {f["ref"]: f for f in fps}
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
TH = {"F.Cu": 0.070, "In1.Cu": 0.0152, "In2.Cu": 0.0152, "In3.Cu": 0.0152, "In4.Cu": 0.0152, "B.Cu": 0.070}   # mm
Z = {"F.Cu": 0.0, "In1.Cu": 0.2804, "In2.Cu": 0.5956, "In3.Cu": 0.9692, "In4.Cu": 1.2844, "B.Cu": 1.51}      # mm, layer depth from the stackup
RHO = 1.72e-5   # ohm mm
PLATE = 0.020   # mm
def fullnet(short):
    c = [n for n in {p["net"] for f in fps for p in f["pads"]} if n == short or n.endswith("/" + short)]; assert len(c) == 1, (short, c); return c[0]
def via_layers(v):
    a, b = LAYERS.index(v["top"]), LAYERS.index(v["bottom"]); return LAYERS[min(a, b):max(a, b) + 1]
def arc_pts(s, n=16):
    (x1, y1), (x2, y2), (x3, y3) = s["start"], s["mid"], s["end"]
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-9: return [s["start"], s["end"]]
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / d
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy); a1 = math.atan2(y1 - uy, x1 - ux); a2 = math.atan2(y2 - uy, x2 - ux); a3 = math.atan2(y3 - uy, x3 - ux)
    nm = lambda a: a % (2 * math.pi); ccw = nm(a2 - a1) < nm(a3 - a1); sw = nm(a3 - a1) if ccw else -nm(a1 - a3)
    return [[ux + r * math.cos(a1 + sw * i / n), uy + r * math.sin(a1 + sw * i / n)] for i in range(n + 1)]
def padpoly(p):
    if p.get("poly") and len(p["poly"]) >= 3: return p["poly"]
    x0, y0, x1, y1 = p["bbox"]; return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def simulate(name, net, sources, sinks, amps, note=""):
    net = fullnet(net); h = 0.1
    # bounding box of the net's copper
    xs, ys = [], []
    for z in zf:
        if z["net"] == net:
            for q in z["polys"]:
                for x, y in q["outline"]: xs.append(x); ys.append(y)
    for s in segs:
        if s["net"] == net: xs += [s["start"][0], s["end"][0]]; ys += [s["start"][1], s["end"][1]]
    for f in fps:
        for p in f["pads"]:
            if p["net"] == net and p["cu_layers"]: xs += [p["bbox"][0], p["bbox"][2]]; ys += [p["bbox"][1], p["bbox"][3]]
    x0, y0, x1, y1 = min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1
    if (x1 - x0) * (y1 - y0) / h / h > 5e6: h = 0.15
    s_ = 1.0 / h; W, H = int((x1 - x0) * s_) + 1, int((y1 - y0) * s_) + 1
    PX = lambda pts: [((x - x0) * s_, (y - y0) * s_) for x, y in pts]
    mask = {}
    for L in LAYERS:
        im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im); any_ = False
        for z in zf:
            if z["net"] == net and z["layer"] == L:
                for q in z["polys"]:
                    if len(q["outline"]) < 3: continue
                    if q["holes"]:
                        tmp = Image.new("L", (W, H), 0); d2 = ImageDraw.Draw(tmp); d2.polygon(PX(q["outline"]), fill=255)
                        for hh in q["holes"]:
                            if len(hh) >= 3: d2.polygon(PX(hh), fill=0)
                        im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(tmp))); dr = ImageDraw.Draw(im)
                    else: dr.polygon(PX(q["outline"]), fill=255)
                    any_ = True
        for s in segs:
            if s["net"] == net and s["layer"] == L:
                pts = PX(arc_pts(s) if s["kind"] == "arc" else [s["start"], s["end"]]); w = max(1, int(round(s["width"] * s_))); r = s["width"] * s_ / 2
                dr.line(pts, fill=255, width=w)
                for (px, py) in (pts[0], pts[-1]): dr.ellipse([px - r, py - r, px + r, py + r], fill=255)
                any_ = True
        for v in vias:
            if v["net"] == net and L in via_layers(v):
                (px, py), = PX([v["pos"]]); r = v["dia"] * s_ / 2; dr.ellipse([px - r, py - r, px + r, py + r], fill=255); any_ = True
        for f in fps:
            for p in f["pads"]:
                if p["net"] == net and L in p["cu_layers"]: dr.polygon(PX(padpoly(p)), fill=255); any_ = True
        if any_: mask[L] = np.asarray(im) > 127
    idx = {}; n = 0
    for L, m in mask.items():
        a = -np.ones(m.shape, dtype=np.int64); k = int(m.sum()); a[m] = np.arange(n, n + k); idx[L] = a; n += k
    rows, cols, vals = [], [], []
    def edge(i, j, g):
        rows.extend([i, j, i, j]); cols.extend([j, i, i, j]); vals.extend([-g, -g, g, g])
    def edges(I, J, g):
        gg = np.full(I.shape, g); rows.extend([I, J, I, J]); cols.extend([J, I, I, J]); vals.extend([-gg, -gg, gg, gg])
    for L, a in idx.items():
        g = TH[L] / RHO           # sheet conductance, S (per square)
        m = (a[:, :-1] >= 0) & (a[:, 1:] >= 0); edges(a[:, :-1][m], a[:, 1:][m], g)
        m = (a[:-1, :] >= 0) & (a[1:, :] >= 0); edges(a[:-1, :][m], a[1:, :][m], g)
    extra = n; GBIG = 1e4
    def cells_in_circle(L, cx, cy, r):
        a = idx[L]; px, py = (cx - x0) * s_, (cy - y0) * s_; R = r * s_
        j0, j1 = max(0, int(px - R) - 1), min(a.shape[1], int(px + R) + 2); i0, i1 = max(0, int(py - R) - 1), min(a.shape[0], int(py + R) + 2)
        jj, ii = np.meshgrid(np.arange(j0, j1), np.arange(i0, i1)); sel = ((jj + 0.5 - px) ** 2 + (ii + 0.5 - py) ** 2 <= R * R) & (a[i0:i1, j0:j1] >= 0)
        return a[i0:i1, j0:j1][sel]
    def cells_in_poly(L, poly):
        a = idx[L]; im = Image.new("L", (a.shape[1], a.shape[0]), 0); ImageDraw.Draw(im).polygon(PX(poly), fill=255); return a[(np.asarray(im) > 127) & (a >= 0)]
    simple = []
    nvia = 0
    def barrel(pos, drill, layers):
        nonlocal extra, nvia
        ls = [L for L in layers if L in idx]; prev = None
        for L in ls:
            c = cells_in_circle(L, pos[0], pos[1], drill / 2 + 0.12)
            if len(c) == 0: continue
            node = extra; extra += 1
            for q in c: simple.append((node, int(q), GBIG))
            if prev is not None:
                Lp, np_ = prev; simple.append((np_, node, math.pi * drill * PLATE / (RHO * abs(Z[L] - Z[Lp]))))
            prev = (L, node)
        nvia += 1
    for v in vias:
        if v["net"] == net: barrel(v["pos"], v["drill"], via_layers(v))
    for f in fps:
        for p in f["pads"]:
            if p["net"] == net and p["type"] == "pth" and len(p["cu_layers"]) > 1: barrel(p["pos"], p["drill"][0], p["cu_layers"])
    def terminal(spec):
        nonlocal extra
        ref, nums = spec.split(".")[0], spec.split(".")[1].split(","); node = extra; extra += 1; k = 0
        for p in FP[ref]["pads"]:
            if p["num"] in nums and p["net"] == net:
                for L in p["cu_layers"]:
                    if L in idx:
                        for q in cells_in_poly(L, padpoly(p)): simple.append((node, int(q), GBIG)); k += 1
        assert k > 0, ("terminal has no copper", spec); return node
    src = [terminal(s) for s in sources]; snk = [terminal(s) for s in sinks]
    N = extra
    r2 = np.concatenate([np.atleast_1d(np.asarray(x, dtype=np.int64)) for x in rows] + [np.array([a for a, b_, g in simple] + [b_ for a, b_, g in simple] + [a for a, b_, g in simple] + [b_ for a, b_, g in simple], dtype=np.int64)])
    c2 = np.concatenate([np.atleast_1d(np.asarray(x, dtype=np.int64)) for x in cols] + [np.array([b_ for a, b_, g in simple] + [a for a, b_, g in simple] + [a for a, b_, g in simple] + [b_ for a, b_, g in simple], dtype=np.int64)])
    v2 = np.concatenate([np.atleast_1d(np.asarray(x, dtype=np.float64)) for x in vals] + [np.array([-g for a, b_, g in simple] * 2 + [g for a, b_, g in simple] * 2, dtype=np.float64)])
    A = sp.coo_matrix((v2, (r2, c2)), shape=(N, N)).tocsc() + sp.identity(N, format="csc") * 1e-7
    rhs = np.zeros(N)
    for k_ in src: rhs[k_] += amps / len(src)
    for k_ in snk: rhs[k_] -= amps / len(snk)
    V = spla.spsolve(A, rhs)
    Vs = float(np.mean(V[src])); Vk = float(np.mean(V[snk])); dV = Vs - Vk; R = dV / amps
    P = float(sum(V[k_] * amps / len(src) for k_ in src) - sum(V[k_] * amps / len(snk) for k_ in snk))
    # current density and power density per layer
    best = None; pmaps = {}; share = {}
    termcells = set()
    for a_, b_, g in simple:
        if g == GBIG: termcells.add(b_)
    for L, a in idx.items():
        g = TH[L] / RHO; Vm = np.full(a.shape, np.nan); Vm[a >= 0] = V[a[a >= 0]]
        kx = np.zeros(a.shape); ky = np.zeros(a.shape)
        dx = (Vm[:, :-1] - Vm[:, 1:]) * g / h; dx[np.isnan(dx)] = 0; kx[:, :-1] += dx / 2; kx[:, 1:] += dx / 2
        dy = (Vm[:-1, :] - Vm[1:, :]) * g / h; dy[np.isnan(dy)] = 0; ky[:-1, :] += dy / 2; ky[1:, :] += dy / 2
        K = np.hypot(kx, ky)                    # A per mm of width
        pm = K * K / g                          # W per mm2
        pmaps[L] = pm; share[L] = float(pm.sum() * h * h)
        J = K / TH[L]                           # A per mm2
        tc = np.zeros(a.shape, dtype=bool); tcm = np.isin(a, np.fromiter(termcells, dtype=np.int64)) if termcells else tc
        # keep away from terminals / via joints (field singularities): dilate by 3 cells
        from scipy.ndimage import binary_dilation
        J = np.where(binary_dilation(tcm, iterations=3), 0, J)
        i, j = np.unravel_index(np.argmax(J), J.shape)
        if best is None or J[i, j] > best[0]: best = (float(J[i, j]), L, x0 + (j + 0.5) * h, y0 + (i + 0.5) * h)
    Jmax, Lmax, xm, ym = best
    # power inside a 2 mm circle around the hot spot, on that layer
    a = idx[Lmax]; jj, ii = np.meshgrid(np.arange(a.shape[1]), np.arange(a.shape[0]))
    hot = ((x0 + (jj + 0.5) * h - xm) ** 2 + (y0 + (ii + 0.5) * h - ym) ** 2 <= 1.0) ; Phot = float(pmaps[Lmax][hot].sum() * h * h)
    # picture: copper grey, dissipation on a log colour scale, layer with the most loss
    Lp = max(share, key=share.get); pm = pmaps[Lp]; m = mask[Lp]
    lg = np.log10(np.maximum(pm, 1e-9)); hi = np.log10(max(pm.max(), 1e-8)); lo = hi - 3
    tcol = np.clip((lg - lo) / (hi - lo), 0, 1)
    rgb = np.zeros(m.shape + (3,), dtype=np.uint8); rgb[...] = 255
    base = np.array([205, 205, 205]); rgb[m] = base
    hotc = np.stack([255 * np.ones_like(tcol), 255 * (1 - tcol), 60 * (1 - tcol)], axis=-1).astype(np.uint8)
    sel = m & (tcol > 0.02); rgb[sel] = hotc[sel]
    ys_, xs_ = np.where(m); pad = 15
    img = Image.fromarray(rgb[max(0, ys_.min() - pad):ys_.max() + pad, max(0, xs_.min() - pad):xs_.max() + pad])
    sc = max(1, int(1400 / max(img.size))); img = img.resize((img.size[0] * sc, img.size[1] * sc), Image.NEAREST)
    fn = "%s_%s.png" % (name, Lp.replace(".", "")); img.save(os.path.join(OUT, fn))
    return {"name": name, "net": net.split("/")[-1], "from": sources, "to": sinks, "amps": amps, "note": note, "grid_mm": h, "nodes": int(N), "vias": nvia,
            "R_mohm": round(R * 1e3, 3), "drop_mV": round(dV * 1e3, 2), "loss_W": round(P, 4), "loss_W_85C": round(P * 1.25, 4),
            "Jmax_A_mm2": round(Jmax, 1), "Jmax_layer": Lmax, "Jmax_at": [round(xm, 2), round(ym, 2)], "loss_in_2mm_circle_mW": round(Phot * 1e3, 1),
            "loss_share_by_layer": {k: round(v / max(sum(share.values()), 1e-12), 3) for k, v in share.items() if v > 1e-9}, "picture": fn}
SC = [
 # name, net, sources, sinks, amps, note
 ("pv_01_header_to_fuse", "PV_CONN_P", ["J201.3"], ["F201.1"], 7.3, "PV header to the PV fuse"),
 ("pv_02_fuse_to_sense", "PV_POS", ["F201.2"], ["R101.1"], 7.3, "PV fuse to the input sense resistor"),
 ("chg_03_sense_to_Q101", "CHG_VIN", ["R101.2"], ["Q101.5,6,7,8"], 7.3, "input sense resistor to the buck high-side FET"),
 ("chg_04_Q101_to_L101", "CHG_SW1", ["Q101.1,2,3"], ["L101.1"], 7.3, "switch node 1: Q101 source to the inductor (the 0.5 mm band)"),
 ("chg_05_L101_to_Q104", "CHG_SW2", ["L101.2"], ["Q104.1,2,3"], 7.64, "switch node 2: inductor to the boost high-side FET"),
 ("chg_06_Q104_to_sense", "CHG_OUT", ["Q104.5,6,7,8"], ["R102.1"], 7.64, "charger output to the output sense resistor"),
 ("chg_07_sense_to_link", "CHG_BAT", ["R102.2"], ["JP101.1"], 7.64, "output sense resistor to the link JP101"),
 ("chg_08_link_to_Q108", "CHG_LINK", ["JP101.2"], ["Q108.1,2,3"], 7.64, "link to the over-voltage FET (reworked: B.Cu strap + 2 vias)"),
 ("chg_09_Q108_to_Q109", "CHG_OVP_MID", ["Q108.5,6,7,8"], ["Q109.5,6,7,8"], 7.64, "between the two over-voltage FETs"),
 ("chg_10_bus_to_A1_shunt", "CHG_BUS", ["Q109.1,2,3"], ["R317.1"], 7.64, "charge bus to the pack A1 charge shunt (whole charge current into one pack)"),
 ("chg_11_bus_to_dockL_shunt", "CHG_BUS", ["Q109.1,2,3"], ["R453.1"], 7.64, "charge bus to the dock L charge shunt (longest run)"),
 ("a1_12_shunt_to_Q307", "A1_CHG_IN", ["R317.2"], ["Q307.1,2,3"], 7.64, "pack A1 charge shunt to its charge FET"),
 ("a1_13_Q307_to_Q308", "A1_DC_MID", ["Q307.5"], ["Q308.5"], 7.64, "pack A1 charge path mid node"),
 ("a1_14_charge_Q308_to_fuse", "PK_A1", ["Q308.1,2,3"], ["F301.2"], 7.64, "pack A1 node, charging: Q308 to the fuse"),
 ("a1_15_discharge_fuse_to_diodes", "PK_A1", ["F301.2"], ["Q305.1,2,3", "Q306.1,2,3"], 10.0, "pack A1 node, discharging at the fuse rating: fuse to the two ideal-diode FETs"),
 ("a1_16_fuse_to_header", "BATA1_P", ["F301.1"], ["J301.3"], 10.0, "pack A1 fuse to its header"),
 ("a2_17_discharge_fuse_to_diodes", "PK_A2", ["F321.2"], ["Q325.1,2,3", "Q326.1,2,3"], 10.0, "pack A2 node, discharging at the fuse rating"),
 ("p1_18_discharge_fuse_to_diodes", "P1_PK", ["F401.2"], ["Q403.1,2,3", "Q404.1,2,3"], 10.0, "dock R node, discharging at the fuse rating"),
 ("p2_19_discharge_fuse_to_diodes", "P2_PK", ["F431.2"], ["Q433.1,2,3", "Q434.1,2,3"], 10.0, "dock L node, discharging at the fuse rating"),
 ("bank_20_A1_to_bus_shunt", "BAT_BANK", ["Q305.5", "Q306.5"], ["R501.1"], 9.0, "bank bus: pack A1 diodes to the bus shunt (one pack carries the whole 9 A load)"),
 ("bank_21_dockL_to_bus_shunt", "BAT_BANK", ["Q433.5", "Q434.5"], ["R501.1"], 9.0, "bank bus: dock L diodes to the bus shunt (longest run)"),
 ("sys_22_shunt_to_pi_buck", "VBAT_SYS", ["R501.2"], ["U1001.8"], 3.2, "system rail to the Pi buck input pin (reworked)"),
 ("sys_23_shunt_to_starlink_switch", "VBAT_SYS", ["R501.2"], ["U1201.15"], 6.0, "system rail to the Starlink switch"),
 ("pi_24_sw_to_inductor", "PI_SW", ["U1001.6"], ["L1001.1"], 5.0, "Pi buck switch pin to its inductor"),
 ("pi_25_inductor_to_link", "PI_5V_BUCK", ["L1001.2"], ["JP1002.1"], 5.0, "Pi buck output to the link JP1002"),
 ("pi_26_link_to_Q1001", "PI_5V_ANODE", ["JP1002.2"], ["Q1001.1,2,3"], 5.0, "link to the Pi OR-ing FET"),
 ("pi_27_Q1001_to_header", "+5V_PI", ["Q1001.5,6,7,8"], ["J1001.10", "J1001.20"], 5.0, "5 V to the two Pi header pins"),
 ("sl_28_switch_to_link", "SL_VIN", ["U1201.8,9,10,12,13,14"], ["JP1201.1"], 6.0, "Starlink switch output to the link JP1201"),
 ("sl_29_link_to_header", "SL_OUT", ["JP1201.2"], ["J1201.2"], 6.0, "link to the Starlink header"),
]
only = sys.argv[3:] 
res = []
for sc_ in SC:
    if only and not any(o in sc_[0] for o in only): continue
    try:
        r = simulate(*sc_); res.append(r)
        print("%-34s %-12s %5.2f A  R %7.3f mohm  drop %7.2f mV  loss %6.3f W  Jmax %6.1f A/mm2 on %s at (%.1f, %.1f)  hot 2 mm: %5.1f mW  nodes %d vias %d" % (r["name"], r["net"], r["amps"], r["R_mohm"], r["drop_mV"], r["loss_W"], r["Jmax_A_mm2"], r["Jmax_layer"], r["Jmax_at"][0], r["Jmax_at"][1], r["loss_in_2mm_circle_mW"], r["nodes"], r["vias"]), flush=True)
    except Exception as e:
        print(sc_[0], "FAILED", type(e).__name__, str(e)[:200], flush=True)
json.dump(res, open(os.path.join(OUT, "dc_sim.json" if not only else "dc_sim_partial.json"), "w"), indent=1)
