"""DC conduction solver on the routed copper (L1_layout_power). Run with .venv/bin/python from the repo root.

Model (every assumption printed by layout_L1.py):
- copper of one net is rasterised per layer on a square grid of pitch h (zone fills + tracks + pads + via pads);
- in-plane conductance between 4-neighbour cells = sigma * t_layer (square cells), t from the board file's stack-up;
- a via joins consecutive layers on which it has copper with a plated barrel of 18 um wall (JLC average plating,
  state/datasheets/jlcpcb_capabilities.md line 20) over the dielectric distance between the two copper mid-planes;
- a THT pad joins all its layers through the soldered pin (treated as 1e4 S);
- each terminal (a set of pads of one part) is a node tied to its pad cells with 1e3 S per cell (soldered lead);
- currents are injected at the terminals (sum zero); the last terminal is the 0 V reference.
Outputs: terminal voltages, total loss, per-via currents, and the narrowest equipotential cut ("neck") per layer
(contour length with a (|nx|+|ny|) correction so a diagonal neck is not over-counted).
"""
import math
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from PIL import Image, ImageDraw
from shapely.geometry import Point
from l1_geom import G, FP, LAYERS, poly, track_geom, short

RHO20 = 1.72e-8          # ohm m, annealed copper at 20 C (IEC 60028 value)
TCR = 0.00393            # 1/K
T_COPPER = 65.0          # C: 45 C ambient + 20 K allowed rise (stated in the review)
RHO = RHO20 * (1 + TCR * (T_COPPER - 20))
SIGMA = 1 / RHO
PLATING_MM = 0.018

def stackup():
    """copper thickness (mm) and z of each copper mid-plane, from the .kicad_pcb stack-up block"""
    import re
    t = open("kicad/dome-a-core/dome-a-core.kicad_pcb").read()
    i = t.find("(stackup"); j = t.find("(copper_finish", i)
    blk = t[i:j]
    items = re.findall(r'\(layer "([^"]+)"\s*\(type "([^"]+)"\)\s*(?:\(thickness ([0-9.]+)\))?', blk)
    z = 0.0; cu = {}; seq = []
    for name, typ, th in items:
        th = float(th) if th else 0.0
        if typ == "copper":
            cu[name] = (th, z + th / 2)
        if name not in ("F.SilkS", "F.Paste", "F.Mask", "B.Mask", "B.Paste", "B.SilkS"):
            z += th
        seq.append((name, typ, th))
    return cu, seq, z

CU, SEQ, TOTAL_T = stackup()

def raster(geoms_by_layer, bbox, h):
    x0, y0, x1, y1 = bbox
    W = int(math.ceil((x1 - x0) / h)) + 1; H = int(math.ceil((y1 - y0) / h)) + 1
    masks = {}
    for l, geoms in geoms_by_layer.items():
        im = Image.new("1", (W, H), 0); dr = ImageDraw.Draw(im)
        for g in geoms:
            for p in getattr(g, "geoms", [g]):
                if p.geom_type != "Polygon" or p.is_empty:
                    continue
                dr.polygon([((x - x0) / h, (y - y0) / h) for x, y in p.exterior.coords], fill=1)
                for hole in p.interiors:
                    dr.polygon([((x - x0) / h, (y - y0) / h) for x, y in hole.coords], fill=0)
        masks[l] = np.array(im, dtype=bool)
    return masks, W, H

def net_geoms(net):
    by = {l: [] for l in LAYERS}
    for z in G["zones"]:
        if z["net"] == net:
            for l, ps in z["fill"].items():
                by[l] += [p for p in (poly(d) for d in ps) if p is not None]
    for t in G["tracks"]:
        if t["net"] == net:
            by[t["layer"]].append(track_geom(t))
    for f in G["fps"]:
        for p in f["pads"]:
            if p["net"] == net:
                for l, ds in p["poly"].items():
                    by[l] += [q for q in (poly(d) for d in ds) if q is not None]
    for v in G["vias"]:
        if v["net"] == net:
            for l in v["flashed"]:
                by[l].append(Point(v["x"], v["y"]).buffer(v["d"] / 2, 8))
    return by

def solve(net, terminals, h=0.1, margin=1.0, tol=1e-10, verbose=False):
    """terminals: list of (label, [(ref, [padnums])...], current_A); currents sum to zero."""
    by = net_geoms(net)
    allg = [g for l in by for g in by[l]]
    xs = [g.bounds for g in allg]
    bbox = (min(b[0] for b in xs) - margin, min(b[1] for b in xs) - margin, max(b[2] for b in xs) + margin, max(b[3] for b in xs) + margin)
    masks, W, H = raster(by, bbox, h)
    x0, y0 = bbox[0], bbox[1]
    lays = [l for l in LAYERS if masks[l].any()]
    idx = {}; n = 0
    for l in lays:
        m = masks[l]; a = -np.ones(m.shape, dtype=np.int64); k = int(m.sum()); a[m] = np.arange(n, n + k); idx[l] = a; n += k
    rows, cols, vals = [], [], []
    edges = []  # in-plane edges (i, j, g, layer, dir)
    for l in lays:
        a = idx[l]; g = SIGMA * CU[l][0] * 1e-3
        for d, (A, B) in (("x", (a[:, :-1], a[:, 1:])), ("y", (a[:-1, :], a[1:, :]))):
            ok = (A >= 0) & (B >= 0)
            i, j = A[ok], B[ok]
            edges.append((i, j, g, l, d))
            rows += [i, j]; cols += [j, i]; vals += [np.full(i.size, -g)] * 2
    def cell(l, x, y):
        c = int(round((x - x0) / h)); r = int(round((y - y0) / h))
        if l in idx and 0 <= r < H and 0 <= c < W and idx[l][r, c] >= 0:
            return idx[l][r, c]
        # nearest copper cell within 3 cells (via drawn as a polygon may round off)
        if l in idx:
            for rad in (1, 2, 3):
                sub = idx[l][max(0, r - rad):r + rad + 1, max(0, c - rad):c + rad + 1]
                if (sub >= 0).any():
                    return sub[sub >= 0][0]
        return -1
    zl = [l for l in LAYERS]
    vias = []
    for v in G["vias"]:
        if v["net"] != net:
            continue
        fl = [l for l in zl if l in v["flashed"]]
        segs = []
        for a_, b_ in zip(fl[:-1], fl[1:]):
            ia, ib = cell(a_, v["x"], v["y"]), cell(b_, v["x"], v["y"])
            if ia < 0 or ib < 0:
                continue
            L = abs(CU[b_][1] - CU[a_][1]) * 1e-3
            d = v["drill"] * 1e-3; p = PLATING_MM * 1e-3
            area = math.pi * p * (d + p)   # plated annulus of a hole drilled at d (plating inside the hole)
            g = SIGMA * area / L
            rows += [np.array([ia]), np.array([ib])]; cols += [np.array([ib]), np.array([ia])]; vals += [np.array([-g])] * 2
            segs.append((a_, b_, ia, ib, g))
        vias.append((v, segs))
    # THT pads: join layers
    for f in G["fps"]:
        for p in f["pads"]:
            if p["net"] == net and len(p["poly"]) > 1:
                ls = [l for l in zl if l in p["poly"]]
                for a_, b_ in zip(ls[:-1], ls[1:]):
                    ia, ib = cell(a_, p["x"], p["y"]), cell(b_, p["x"], p["y"])
                    if ia >= 0 and ib >= 0:
                        rows += [np.array([ia]), np.array([ib])]; cols += [np.array([ib]), np.array([ia])]; vals += [np.array([-1e4])] * 2
    # terminals
    term_nodes = []
    all_term_cells = []
    for ti, (label, pads, cur) in enumerate(terminals):
        tn = n + ti; term_nodes.append(tn)
        cells = set()
        for ref, nums in pads:
            for p in FP[ref]["pads"]:
                if p["num"] in [str(x) for x in nums]:
                    for l, ds in p["poly"].items():
                        if l not in idx:
                            continue
                        for d in ds:
                            q = poly(d)
                            if q is None: continue
                            bx = q.bounds
                            c0, c1 = int((bx[0] - x0) / h), int((bx[2] - x0) / h) + 1
                            r0, r1 = int((bx[1] - y0) / h), int((bx[3] - y0) / h) + 1
                            for r in range(max(r0, 0), min(r1 + 1, H)):
                                for c in range(max(c0, 0), min(c1 + 1, W)):
                                    if idx[l][r, c] >= 0 and q.contains(Point(x0 + c * h, y0 + r * h)):
                                        cells.add(idx[l][r, c])
        assert cells, ("terminal has no copper cells", label)
        cells = np.array(sorted(cells))
        all_term_cells.extend(cells.tolist())
        rows += [cells, np.full(cells.size, tn)]; cols += [np.full(cells.size, tn), cells]; vals += [np.full(cells.size, -1e3)] * 2
    N = n + len(terminals)
    r = np.concatenate(rows); c = np.concatenate(cols); v_ = np.concatenate(vals)
    A = sp.coo_matrix((v_, (r, c)), shape=(N, N)).tocsr()
    diag = -np.asarray(A.sum(axis=1)).ravel()
    A = A + sp.diags(diag)
    b = np.zeros(N)
    for tn, (label, pads, cur) in zip(term_nodes, terminals):
        b[tn] = cur
    ref = term_nodes[-1]
    keep = np.ones(N, dtype=bool); keep[ref] = False
    Ar = A[keep][:, keep]; br = b[keep]
    # isolated islands (no path to any terminal) make the matrix singular: tie them weakly to ground
    Ar = Ar + sp.diags(np.full(Ar.shape[0], 1e-9))
    if Ar.shape[0] < 400000:
        x = spla.spsolve(Ar.tocsc(), br)
    else:
        M = sp.diags(1 / Ar.diagonal())
        x, info = spla.cg(Ar, br, M=M, rtol=tol, maxiter=200000) if "rtol" in spla.cg.__code__.co_varnames else spla.cg(Ar, br, M=M, tol=tol, maxiter=200000)
    V = np.zeros(N); V[keep] = x
    res = {"net": net, "h": h, "nodes": N, "bbox": bbox, "layers": lays}
    res["Vterm"] = {label: V[tn] for tn, (label, pads, cur) in zip(term_nodes, terminals)}
    res["loss_W"] = sum(cur * V[tn] for tn, (label, pads, cur) in zip(term_nodes, terminals))
    # vias
    vi = []
    for v, segs in vias:
        if segs:
            Imax = max(abs(g * (V[ia] - V[ib])) for a_, b_, ia, ib, g in segs)
            vi.append((Imax, v["x"], v["y"], v["drill"]))
    vi.sort(reverse=True)
    res["vias"] = vi
    # ---- local thermal estimate (rise of the net's copper above the nearest GND plane, which is taken as isothermal)
    K_CU, K_FR4 = 390.0, 0.30     # W/(m K): copper; FR-4 through-plane (ASSUMED typical value, no laminate datasheet on file)
    q = np.zeros(n)
    for i, j, g, l, d in edges:
        if i.size:
            P_e = g * (V[i] - V[j]) ** 2
            np.add.at(q, i, P_e / 2); np.add.at(q, j, P_e / 2)
    for v, segs in vias:
        for a_, b_, ia, ib, g in segs:
            P_e = g * (V[ia] - V[ib]) ** 2; q[ia] += P_e / 2; q[ib] += P_e / 2
    trows, tcols, tvals = [], [], []
    for i, j, g, l, d in edges:
        gt = K_CU * CU[l][0] * 1e-3
        trows += [i, j]; tcols += [j, i]; tvals += [np.full(i.size, -gt)] * 2
    for v, segs in vias:
        for a_, b_, ia, ib, g in segs:
            gt = g / SIGMA * K_CU
            trows += [np.array([ia]), np.array([ib])]; tcols += [np.array([ib]), np.array([ia])]; tvals += [np.array([-gt])] * 2
    # dielectric distance from each layer to the GND planes (In1, In4) or the next copper, from the stack-up
    zc = {l: CU[l][1] for l in CU}
    sink = {}
    for l in lays:
        if l in ("In1.Cu", "In4.Cu"):
            sink[l] = None
            continue
        nbrs = [m for m in ("In1.Cu", "In4.Cu") if m != l]
        dz = min(abs(zc[m] - zc[l]) for m in nbrs) * 1e-3
        sides = 2 if l in ("In2.Cu", "In3.Cu") else 1
        sink[l] = sides * K_FR4 * (h * 1e-3) ** 2 / dz
    diag_s = np.zeros(n)
    for l in lays:
        a = idx[l]; sel = a[a >= 0]
        diag_s[sel] = sink[l] if sink[l] is not None else 1e3
    Tm = sp.coo_matrix((np.concatenate(tvals), (np.concatenate(trows), np.concatenate(tcols))), shape=(n, n)).tocsr()
    Tm = Tm + sp.diags(-np.asarray(Tm.sum(axis=1)).ravel() + diag_s)
    if n < 400000:
        T = spla.spsolve(Tm.tocsc(), q)
    else:
        T, _ = spla.cg(Tm, q, M=sp.diags(1 / Tm.diagonal()), maxiter=50000)
    kT = int(np.argmax(T))
    loc = None
    for l in lays:
        a = idx[l]; rr, cc = np.nonzero(a == kT)
        if rr.size:
            loc = (l, x0 + cc[0] * h, y0 + rr[0] * h)
    res["dT_local"] = (float(T[kT]), loc)
    # per-layer current density hot spot and equipotential neck sweep
    Vmin = min(res["Vterm"].values()); Vmax = max(res["Vterm"].values())
    levels = np.linspace(Vmin, Vmax, 402)[1:-1]
    width = {l: np.zeros(levels.size) for l in lays}
    curr = {l: np.zeros(levels.size) for l in lays}
    # gradient direction per node for the diagonal correction
    gx = {}; gy = {}
    for l in lays:
        a = idx[l]; Vg = np.where(a >= 0, V[np.maximum(a, 0)], np.nan)
        gy_, gx_ = np.gradient(Vg)
        gx[l], gy[l] = np.nan_to_num(gx_), np.nan_to_num(gy_)
    kmax = {}
    S2 = {l: np.zeros(levels.size) for l in lays}
    # cells within NEAR_MM of a terminal pad: a cut through them is the package lead itself, not a copper neck
    NEAR_MM = 0.5
    near = np.zeros(n, dtype=bool)
    tc = np.array(all_term_cells, dtype=np.int64)
    kc = max(1, int(round(NEAR_MM / h)))
    for l in lays:
        a = idx[l]; m = np.zeros(a.shape, dtype=bool)
        sel = (a >= 0) & np.isin(a, tc)
        m |= sel
        for _ in range(kc):
            m2 = m.copy(); m2[1:, :] |= m[:-1, :]; m2[:-1, :] |= m[1:, :]; m2[:, 1:] |= m[:, :-1]; m2[:, :-1] |= m[:, 1:]; m = m2
        near[a[m & (a >= 0)]] = True
    nearcnt = np.zeros(levels.size)
    for i, j, g, l, d in edges:
        if i.size == 0:
            continue
        vi_, vj_ = V[i], V[j]
        lo = np.minimum(vi_, vj_); hi = np.maximum(vi_, vj_)
        I_e = g * np.abs(vi_ - vj_)
        a = idx[l]
        rr, cc = np.nonzero(a >= 0)
        lookup = np.empty(n, dtype=np.int64); lookup[a[rr, cc]] = rr * W + cc
        pos = lookup[i]
        gxa = gx[l].ravel()[pos]; gya = gy[l].ravel()[pos]
        nrm = np.hypot(gxa, gya)
        K = SIGMA * CU[l][0] * 1e-3 * nrm / h          # A per mm of copper width at this cell
        nz = nrm.copy(); nz[nz == 0] = 1
        wfac = 1.0 / (np.abs(gxa / nz) + np.abs(gya / nz)); wfac[~np.isfinite(wfac)] = 1
        wfac = np.clip(wfac, 1 / math.sqrt(2), 1)
        o_lo = np.searchsorted(levels, lo, side="left"); o_hi = np.searchsorted(levels, hi, side="left")
        for arr, val in ((width[l], h * wfac), (curr[l], I_e), (S2[l], K * K * h * wfac), (nearcnt, (near[i] | near[j]).astype(float))):
            dd = np.zeros(levels.size + 1)
            np.add.at(dd, o_lo, val); np.add.at(dd, o_hi, -val)
            arr += np.cumsum(dd)[:-1]
        Kf = np.where(near[i] | near[j], 0, K)
        kk = int(np.argmax(Kf))
        kmax.setdefault(l, []).append((float(Kf[kk]), int(i[kk])))
    weff = {l: np.where(S2[l] > 0, curr[l] ** 2 / np.where(S2[l] > 0, S2[l], 1), 0) for l in lays}
    res["near"] = nearcnt > 0
    res["levels"] = levels; res["width"] = width; res["curr"] = curr; res["weff"] = weff
    hs = {}
    for l, lst in kmax.items():
        best = max(lst)
        node = best[1]; a = idx[l]; rr, cc = np.nonzero(a == node)
        hs[l] = (best[0], x0 + cc[0] * h, y0 + rr[0] * h)
    res["hotspot"] = hs
    return res

def ipc2221(I=None, A_mil2=None, dT=20.0, outer=True):
    k = 0.048 if outer else 0.024
    if I is None:
        return k * dT ** 0.44 * A_mil2 ** 0.725
    return (I / (k * dT ** 0.44)) ** (1 / 0.725)

def capacity(width_mm, layer, dT=20.0, model="2221int"):
    t = CU[layer][0]
    A = (width_mm / 0.0254) * (t / 0.0254)
    outer = layer in ("F.Cu", "B.Cu") and model == "2221"
    return ipc2221(A_mil2=A, dT=dT, outer=outer)

def necks(res, dT=20.0, model="2221int", frac=0.5):
    """For each level carrying at least frac of the largest cut current: per-layer width/current and the IPC margin.
    Returns the level with the lowest margin and the level with the lowest total width."""
    lv = res["levels"]; lays = res["layers"]
    Itot = sum(res["curr"][l] for l in lays)
    ok = Itot >= frac * Itot.max()
    best = None
    for k in np.nonzero(ok)[0]:
        rows = []
        m = 1e9
        for l in lays:
            w = res["weff"][l][k]; I = res["curr"][l][k]
            if I < 1e-3:
                continue
            cap = capacity(w, l, dT, model)
            rows.append((l, w, I, cap, res["width"][l][k]))
            m = min(m, cap / I)
        if best is None or m < best[0]:
            best = (m, k, rows, Itot[k])
    return best
