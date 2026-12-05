#!/usr/bin/env python3
"""Board deflection and surface strain under the lid gap pads, floorplan V17 (round 29, 4 Dec 2026). Re-run of the critic's model
(state/CRITIC/2026-12-04_overnight_5_placement.md M2) on the V17 outline, posts, rests and lid contacts.

Two steps (KiCad's Python is the only interpreter on this Mac with numpy; the venv has the layout readers):
  .venv/bin/python state/calcs/board_flex_v17.py export state/placement/layout_V17_D88.25.json      -> state/calcs/board_flex_v17_inputs.json
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 state/calcs/board_flex_v17.py solve
                                                                                                     -> state/calcs/board_flex_v17_result.txt

Model (the critic's, restated; every figure below is an ASSUMPTION carried from that report or ENCLOSURE_PAD_FORCES.md, none measured):
  - Kirchhoff plate, finite-difference energy on a 2.0 mm grid over the outline polygon at the layout's D; 1.6 mm FR-4, E = 20 GPa, nu = 0.15
    (copper stiffening ignored: conservative for deflection). Free edges.
  - Posts: clamped, every node within 3.5 mm of the post centre fixed (w = 0).
  - Rests: one-sided from below, every node within 2.0 mm of the rest centre held at w >= 0; a rest that would pull is released and the
    system re-solved (iterated to a fixed set).
  - Lid pads: Bergquist TGP 3000ULM, E = 105 kPa (ENCLOSURE_PAD_FORCES.md, TDS figure not opened by the board session), linear springs
    k = E * A / t per node area, preloaded by the squeeze s: force = k (s + w) >= 0 (w < 0 = board moves down, away from the lid).
      lid step over Q101 / Q102 and over Q103 / Q104: inner 2.0 mm step 1.0 mm pad squeezed 0.2 mm; the rest of the 297 mm2 block 2.0 mm pad
      squeezed 0.6 mm; L101 pedestal 1.5 mm pad squeezed 0.5 mm; L1001 pedestal 1.0 mm pad squeezed 0.25 mm.
    Nominal = those figures; worst = 2 x modulus and 40 % squeeze of each pad (the file's bound, about 85 N asked); upper bound = 85 N applied as
    a FIXED force in proportion to the nominal forces (no relief by the deflection).
  - Surface strain = (h / 2) x the largest principal curvature, at the centre of each listed part, max over the part's body.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INP = os.path.join(HERE, "board_flex_v17_inputs.json")
OUT = os.path.join(HERE, "board_flex_v17_result.txt")
PARTS = ["U101", "C108", "C109", "C112", "C113", "C126", "Q101", "Q102", "Q103", "Q104", "L101", "U105", "Q108", "Q109", "C147", "C148", "L1001", "U1001", "C1010"]


def export(path):
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import floorplan_pack as fp
    L = json.load(open(path))
    MODS = fp.load_modules()
    O = fp.Outline(os.path.join(ROOT, L["outline_file"]), L["board"]["h"]) if hasattr(fp, "Outline") else None
    poly = None
    od = json.load(open(os.path.join(ROOT, L["outline_file"])))
    H = L["board"]["h"]
    ev = lambda v: float(eval(str(v).replace("D", "(%r)" % H))) if isinstance(v, str) else float(v)
    poly = [[ev(x), ev(y)] for x, y in od["polygon"]]
    parts = {}
    for d in L["modules"]:
        p = fp.Placed(d, MODS[d["module"]])
        for q in p.parts:
            if q["ref"] in PARTS:
                parts[q["ref"]] = dict(body=q["body"], h=q["h"])
    pads = []
    for st in L.get("lid_steps", []):
        i, o = st["inner"], st["outer"]
        pads.append(dict(name=st["name"] + " inner", rect=[i["xb0"], i["yb0"], i["xb1"], i["yb1"]], t=1.0, s=0.2))
        pads.append(dict(name=st["name"] + " outer", rect=[o["xb0"], o["yb0"], o["xb1"], o["yb1"]], t=2.0, s=0.6, minus=[i["xb0"], i["yb0"], i["xb1"], i["yb1"]]))
    for pd in L.get("pedestals", []):
        if pd.get("ref") == "L101":
            pads.append(dict(name="L101 pedestal", rect=[pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]], t=1.5, s=0.5))
        elif pd.get("ref") == "L1001":
            pads.append(dict(name="L1001 pedestal", rect=[pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]], t=1.0, s=0.25))
    out = dict(layout=os.path.relpath(path, ROOT), D=H, polygon=poly, posts=[[s["xb"], s["yb"], s["id"]] for s in L["screws"]],
               rests=[[r["xb"], r["yb"], r["id"]] for r in L["rests"]], pads=pads, parts=parts)
    json.dump(out, open(INP, "w"), indent=1)
    print("wrote", os.path.relpath(INP, ROOT))


def inside(poly, x, y):
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def solve():
    import numpy as np
    I = json.load(open(INP))
    G = 2.0
    E, NU, T = 20000.0, 0.15, 1.6
    Dp = E * T ** 3 / (12 * (1 - NU ** 2))
    xs = [p[0] for p in I["polygon"]]
    ys = [p[1] for p in I["polygon"]]
    x0, y0 = math.floor(min(xs)), math.floor(min(ys))
    nx, ny = int((max(xs) - x0) / G) + 2, int((max(ys) - y0) / G) + 2
    idx = {}
    pts = []
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + (i + 0.5) * G, y0 + (j + 0.5) * G
            if inside(I["polygon"], x, y):
                idx[(i, j)] = len(pts)
                pts.append((x, y))
    N = len(pts)
    K = np.zeros((N, N))
    A = G * G
    for (i, j), k in idx.items():
        sx = [idx.get((i - 1, j)), k, idx.get((i + 1, j))]
        sy = [idx.get((i, j - 1)), k, idx.get((i, j + 1))]
        sd = [idx.get((i + 1, j + 1)), idx.get((i + 1, j - 1)), idx.get((i - 1, j + 1)), idx.get((i - 1, j - 1))]
        bx = by = bxy = None
        if None not in sx:
            bx = {sx[0]: 1 / G ** 2, sx[1]: -2 / G ** 2, sx[2]: 1 / G ** 2}
        if None not in sy:
            by = {sy[0]: 1 / G ** 2, sy[1]: -2 / G ** 2, sy[2]: 1 / G ** 2}
        if None not in sd:
            bxy = {sd[0]: 1 / (4 * G * G), sd[1]: -1 / (4 * G * G), sd[2]: -1 / (4 * G * G), sd[3]: 1 / (4 * G * G)}

        def add(b1, b2, c):
            for a, va in b1.items():
                for b, vb in b2.items():
                    K[a, b] += c * va * vb
        if bx:
            add(bx, bx, Dp * A)
        if by:
            add(by, by, Dp * A)
        if bx and by:
            add(bx, by, Dp * A * NU)
            add(by, bx, Dp * A * NU)
        if bxy:
            add(bxy, bxy, Dp * A * 2 * (1 - NU))
    K += np.eye(N) * 1e-6 * Dp
    P = np.array(pts)
    fixed = set()
    for x, y, nm in I["posts"]:
        d = np.hypot(P[:, 0] - x, P[:, 1] - y)
        fixed |= set(np.where(d <= 3.5)[0].tolist())
    rest_nodes = {}
    for x, y, nm in I["rests"]:
        d = np.hypot(P[:, 0] - x, P[:, 1] - y)
        rest_nodes[nm] = np.where(d <= 2.0)[0].tolist() or [int(np.argmin(d))]

    def pad_nodes(pd):
        r = pd["rect"]
        m = (P[:, 0] >= r[0]) & (P[:, 0] <= r[2]) & (P[:, 1] >= r[1]) & (P[:, 1] <= r[3])
        if pd.get("minus"):
            q = pd["minus"]
            m &= ~((P[:, 0] >= q[0]) & (P[:, 0] <= q[2]) & (P[:, 1] >= q[1]) & (P[:, 1] <= q[3]))
        return np.where(m)[0]
    E_PAD = 0.105      # N/mm2

    def run(case, use_rests, fixed_total=None):
        mod = {"nominal": 1.0, "worst": 2.0}.get(case, 1.0)
        kk = np.zeros(N)
        s0 = np.zeros(N)
        fl = np.zeros(N)
        nominal = []
        for pd in I["pads"]:
            nn = pad_nodes(pd)
            s = pd["s"] if case != "worst" else 0.4 * pd["t"]
            kn = E_PAD * mod * A / pd["t"]
            nominal.append((pd["name"], nn, E_PAD * A / pd["t"] * pd["s"]))
            kk[nn] += kn
            s0[nn] = s
        if fixed_total is not None:
            tot = sum(len(nn) * f for _, nn, f in nominal)
            for nm, nn, f in nominal:
                fl[nn] -= f * fixed_total / tot
            kk[:] = 0.0
        active = {nm for nm in rest_nodes} if use_rests else set()
        for _ in range(30):
            fix = set(fixed) | {n for nm in active for n in rest_nodes[nm]}
            free = np.array([n for n in range(N) if n not in fix])
            Kf = K[np.ix_(free, free)] + np.diag(kk[free])
            rhs = fl[free] - kk[free] * s0[free]
            w = np.zeros(N)
            w[free] = np.linalg.solve(Kf, rhs)
            # pads cannot pull: where s + w < 0 the pad has lost contact; drop its spring there and re-solve once more
            lost = (kk > 0) & (s0 + w < 0)
            if fixed_total is None and lost.any():
                kk[lost] = 0.0
                continue
            Fall = K @ w + kk * (w + s0) - fl
            reac = {nm: float(-sum(Fall[n] for n in rest_nodes[nm])) for nm in active}
            pull = {nm for nm, r in reac.items() if r > 1e-6}
            if not pull:
                break
            active -= pull
        Fall = K @ w + kk * (w + s0) - fl
        post_r = {}
        for x, y, nm in I["posts"]:
            d = np.hypot(P[:, 0] - x, P[:, 1] - y)
            post_r[nm] = float(sum(Fall[n] for n in np.where(d <= 3.5)[0]))
        rest_r = {nm: float(sum(Fall[n] for n in rest_nodes[nm])) for nm in active}
        padF = float(sum(kk * np.maximum(s0 + w, 0))) if fixed_total is None else -float(fl.sum())
        return w, post_r, rest_r, padF

    def strain(w, body):
        best = 0.0
        for (i, j), k in idx.items():
            x, y = pts[k]
            if not (body[0] - 1.0 <= x <= body[2] + 1.0 and body[1] - 1.0 <= y <= body[3] + 1.0):
                continue
            g = lambda a, b: idx.get((i + a, j + b))
            if None in (g(-1, 0), g(1, 0), g(0, -1), g(0, 1)):
                continue
            wxx = (w[g(1, 0)] - 2 * w[k] + w[g(-1, 0)]) / G ** 2
            wyy = (w[g(0, 1)] - 2 * w[k] + w[g(0, -1)]) / G ** 2
            wxy = 0.0
            if None not in (g(1, 1), g(1, -1), g(-1, 1), g(-1, -1)):
                wxy = (w[g(1, 1)] - w[g(1, -1)] - w[g(-1, 1)] + w[g(-1, -1)]) / (4 * G * G)
            k1 = (wxx + wyy) / 2 + math.hypot((wxx - wyy) / 2, wxy)
            k2 = (wxx + wyy) / 2 - math.hypot((wxx - wyy) / 2, wxy)
            best = max(best, abs(k1), abs(k2))
        return best * T / 2 * 1e6
    lines = ["board flex, floorplan V17 (%s, D %g): %d nodes on a %.1f mm grid; posts %s; rests %s" % (I["layout"], I["D"], N, G, ", ".join(p[2] for p in I["posts"]), ", ".join(r[2] for r in I["rests"])),
             "model and assumptions: state/calcs/board_flex_v17.py docstring (the critic's overnight_5 M2 model)", ""]
    cases = [("nominal", True, None), ("worst", True, None), ("85 N fixed", True, 85.0),
             ("nominal without the charger rest", "nocharger", None), ("worst without the charger rest", "nocharger", None)]
    if os.environ.get("FLEX_ONLY"):
        cases = cases[:1]
    for nm, ur, ft in cases:
        keep = dict(rest_nodes)
        if ur == "nocharger":
            for k_ in list(rest_nodes):
                if k_ == I["rests"][-1][2]:
                    del rest_nodes[k_]
        w, pr, rr, padF = run(nm.split(" ")[0] if not nm.startswith("85") else "nominal", True, ft)
        rest_nodes.clear()
        rest_nodes.update(keep)
        lines.append("case %-36s pad force delivered %5.1f N; max deflection %.3f mm at (%.0f, %.0f)" % (nm, padF, float(-w.min()), pts[int(np.argmin(w))][0], pts[int(np.argmin(w))][1]))
        lines.append("    post reactions: %s" % ", ".join("%s %.1f N" % (k, v) for k, v in pr.items()))
        lines.append("    rest reactions: %s" % (", ".join("%s %.1f N" % (k, v) for k, v in rr.items()) or "none in contact"))
        for ref in PARTS:
            if ref in I["parts"]:
                b = I["parts"][ref]["body"]
                cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                kk_ = min(range(N), key=lambda n: (pts[n][0] - cx) ** 2 + (pts[n][1] - cy) ** 2)
                lines.append("    %-6s at (%6.1f, %6.1f): deflection %.3f mm, surface strain up to %4.0f microstrain" % (ref, cx, cy, -w[kk_], strain(w, b)))
        lines.append("")
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__" and sys.argv[1] != "suff":
    if sys.argv[1] == "export":
        export(sys.argv[2])
    else:
        solve()


# ---------------------------------------------------------------- round 30: mechanical sufficiency for checker V10b (`screws`)
def suff(inp_path, out_path):
    """Owner-directed screw rule (4 Dec 2026, checker V10b): the cases the checker asks for, on the posts and rests of the layout.
    inp: polygon, posts, rests, pads (as export()), conns [[ref, x, y, F_N]] and the limits. out: per case the largest deflection and where."""
    import numpy as np
    I = json.load(open(inp_path))
    G = 2.0
    E, NU, T = 20000.0, 0.15, 1.6
    Dp = E * T ** 3 / (12 * (1 - NU ** 2))
    xs = [p[0] for p in I["polygon"]]
    ys = [p[1] for p in I["polygon"]]
    x0, y0 = math.floor(min(xs)), math.floor(min(ys))
    nx, ny = int((max(xs) - x0) / G) + 2, int((max(ys) - y0) / G) + 2
    idx, pts = {}, []
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + (i + 0.5) * G, y0 + (j + 0.5) * G
            if inside(I["polygon"], x, y):
                idx[(i, j)] = len(pts)
                pts.append((x, y))
    N = len(pts)
    K = np.zeros((N, N))
    A = G * G
    for (i, j), k in idx.items():
        sx = [idx.get((i - 1, j)), k, idx.get((i + 1, j))]
        sy = [idx.get((i, j - 1)), k, idx.get((i, j + 1))]
        sd = [idx.get((i + 1, j + 1)), idx.get((i + 1, j - 1)), idx.get((i - 1, j + 1)), idx.get((i - 1, j - 1))]
        bx = {sx[0]: 1 / G ** 2, sx[1]: -2 / G ** 2, sx[2]: 1 / G ** 2} if None not in sx else None
        by = {sy[0]: 1 / G ** 2, sy[1]: -2 / G ** 2, sy[2]: 1 / G ** 2} if None not in sy else None
        bxy = {sd[0]: 1 / (4 * G * G), sd[1]: -1 / (4 * G * G), sd[2]: -1 / (4 * G * G), sd[3]: 1 / (4 * G * G)} if None not in sd else None

        def add(b1, b2, c):
            for a, va in b1.items():
                for b, vb in b2.items():
                    K[a, b] += c * va * vb
        if bx:
            add(bx, bx, Dp * A)
        if by:
            add(by, by, Dp * A)
        if bx and by:
            add(bx, by, Dp * A * NU)
            add(by, bx, Dp * A * NU)
        if bxy:
            add(bxy, bxy, Dp * A * 2 * (1 - NU))
    K += np.eye(N) * 1e-6 * Dp
    P = np.array(pts)
    fixed = set()
    for x, y, nm in I["posts"]:
        fixed |= set(np.where(np.hypot(P[:, 0] - x, P[:, 1] - y) <= 3.5)[0].tolist())
    rest_nodes = {}
    for x, y, nm in I["rests"]:
        d = np.hypot(P[:, 0] - x, P[:, 1] - y)
        rest_nodes[nm] = np.where(d <= 2.0)[0].tolist() or [int(np.argmin(d))]

    def pad_nodes(pd):
        r = pd["rect"]
        m = (P[:, 0] >= r[0]) & (P[:, 0] <= r[2]) & (P[:, 1] >= r[1]) & (P[:, 1] <= r[3])
        if pd.get("minus"):
            q = pd["minus"]
            m &= ~((P[:, 0] >= q[0]) & (P[:, 0] <= q[2]) & (P[:, 1] >= q[1]) & (P[:, 1] <= q[3]))
        return np.where(m)[0]
    E_PAD = 0.105

    def solve_case(kk, s0, fl):
        active = set(rest_nodes)
        kk = kk.copy()
        for _ in range(40):
            fix = set(fixed) | {n for nm in active for n in rest_nodes[nm]}
            free = np.array([n for n in range(N) if n not in fix])
            w = np.zeros(N)
            w[free] = np.linalg.solve(K[np.ix_(free, free)] + np.diag(kk[free]), fl[free] - kk[free] * s0[free])
            lost = (kk > 0) & (s0 + w < 0)
            if lost.any():
                kk[lost] = 0.0
                continue
            Fall = K @ w + kk * (w + s0) - fl
            pull = {nm for nm in active if -sum(Fall[n] for n in rest_nodes[nm]) > 1e-6}
            if not pull:
                break
            active -= pull
        return w
    out = dict(nodes=N, cases=[])
    pads = [(pd, pad_nodes(pd)) for pd in I["pads"]]
    for case, mod, worst, fixed_total in (("lid nominal", 1.0, False, None), ("lid worst (2 x modulus, 40 % squeeze)", 2.0, True, None), ("lid 85 N fixed", 1.0, False, 85.0)):
        kk, s0, fl = np.zeros(N), np.zeros(N), np.zeros(N)
        nom = []
        for pd, nn in pads:
            s = 0.4 * pd["t"] if worst else pd["s"]
            kk[nn] += E_PAD * mod * A / pd["t"]
            s0[nn] = s
            nom.append((nn, E_PAD * A / pd["t"] * pd["s"]))
        if fixed_total is not None:
            tot = sum(len(nn) * f for nn, f in nom)
            for nn, f in nom:
                fl[nn] -= f * fixed_total / tot
            kk[:] = 0.0
        w = solve_case(kk, s0, fl)
        contact = []
        for pd, nn in pads:
            dn = float(-w[nn].mean()) if len(nn) else 0.0
            s = 0.4 * pd["t"] if worst else pd["s"]
            contact.append(dict(pad=pd["name"], mean_down=round(dn, 3), squeeze=s, keeps_contact=dn < s))
        k = int(np.argmax(np.abs(w)))
        out["cases"].append(dict(case=case, kind="lid", max_mm=round(float(np.abs(w).max()), 3), at=[round(pts[k][0], 1), round(pts[k][1], 1)], pads=contact))
    for ref, x, y, F in I["conns"]:
        d = np.hypot(P[:, 0] - x, P[:, 1] - y)
        nn = np.where(d <= 2.5)[0]
        if not len(nn):
            nn = np.array([int(np.argmin(d))])
        for sign, nm in ((-1.0, "push"), (1.0, "pull")):
            fl = np.zeros(N)
            fl[nn] = sign * F / len(nn)
            w = solve_case(np.zeros(N), np.zeros(N), fl)
            out["cases"].append(dict(case="%s %s %.0f N" % (ref, nm, F), kind="conn", ref=ref, max_mm=round(float(np.abs(w).max()), 3),
                                     at_load_mm=round(float(np.abs(w[nn]).max()), 3), at=[round(x, 1), round(y, 1)]))
    json.dump(out, open(out_path, "w"), indent=1)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "suff":
    suff(sys.argv[2], sys.argv[3])
