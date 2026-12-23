#!/usr/bin/env python3
"""Board deflection and surface strain, floorplan V19 (round 38, 5 Dec 2026): outline V10 (owner-approved solid U) with its 8 posts, compared
with floorplan V18 round 37b (outline V9, 5 posts). Same plate model as state/calcs/board_flex_v17.py (the critic's overnight_5 M2 model; every
figure an ASSUMPTION carried from there: Kirchhoff plate on a 2.0 mm grid over the outline polygon, 1.6 mm FR-4, E 20 GPa, nu 0.15, copper
stiffening ignored, free edges; posts clamped over a 3.5 mm radius; rests one-sided from below over 2.0 mm, released if they would pull; lid gap
pads Bergquist TGP 3000ULM E 105 kPa as preloaded springs, nominal / worst (2 x modulus, 40 % squeeze) / 85 N fixed), plus the checker V10b
connector cases (20 N at each edge header's mating face and at each top-entry header, PUSH = toward the shell, PULL = away), with the surface
strain (h/2 x the largest principal curvature over the part body + 1 mm) reported for U101 (QFN) and for EVERY multilayer ceramic on the board.

  .venv/bin/python state/calcs/board_flex_v19.py export state/placement/layout_V19_D89.75.json V19
  .venv/bin/python state/calcs/board_flex_v19.py export state/placement/layout_V18_D89.75.json V18
  <KiCad python> state/calcs/board_flex_v19.py solve V19 [--rests]     -> state/calcs/board_flex_v19_V19.json / .txt
  <KiCad python> state/calcs/board_flex_v19.py solve V18               -> state/calcs/board_flex_v19_V18.json / .txt
  .venv/bin/python state/calcs/board_flex_v19.py compare               -> state/calcs/board_flex_v19.md
`--rests`: every case again with each rest removed in turn (a rest is REDUNDANT only if no case gets worse than the limits with it gone).
Limits used for the verdicts (none is on file as a SPEC figure): deflection 0.5 mm (checker V10b, MY figure); strain: no limit on file (owner
decision owed, critic H4); the round-37b worst figures are the reference: a V19 figure above its V18 value is flagged.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MLCC_KINDS = ("C0201", "C0402", "C0603", "C0805", "C1206", "C1210", "C1812", "C2220")
PUSH_N = 20.0
TOP_ENTRY = ("J101", "J102", "J402", "J432", "J1401", "J1402", "J1701")      # pack_checks10b.TOP_ENTRY
DEF_LIM = 0.5


def path(tag, ext):
    return os.path.join(HERE, "board_flex_v19_%s.%s" % (tag, ext))


def export(lay, tag):
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import floorplan_pack as fp
    L = json.load(open(lay))
    MODS = fp.load_modules()
    od = json.load(open(os.path.join(ROOT, L["outline_file"])))
    H = L["board"]["h"]
    ev = lambda v: float(eval(str(v).replace("D", "(%r)" % H))) if isinstance(v, str) else float(v)
    P = [fp.Placed(d, MODS[d["module"]]) for d in L["modules"]]
    pads = []
    for st in L.get("lid_steps", []):
        i, o = st["inner"], st["outer"]
        pads.append(dict(name=st["name"] + " (2.0 mm step)", rect=[i["xb0"], i["yb0"], i["xb1"], i["yb1"]], t=1.0, s=0.2))
        pads.append(dict(name=st["name"] + " (3.5 mm step)", rect=[o["xb0"], o["yb0"], o["xb1"], o["yb1"]], t=2.0, s=0.6, minus=[i["xb0"], i["yb0"], i["xb1"], i["yb1"]]))
    for pd in L.get("pedestals", []):
        if pd.get("ref") == "L101":
            pads.append(dict(name="L101 pedestal", rect=[pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]], t=1.5, s=0.5))
        elif pd.get("ref") == "L1001":
            pads.append(dict(name="L1001 pedestal", rect=[pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]], t=1.0, s=0.25))
    conns, parts = [], {}
    for p in P:
        if getattr(p, "edge_y", None) is not None and p.parts:
            conns.append(["%s (edge header)" % p.parts[0]["ref"], round(p.face[0], 2), round(p.face[1], 2), PUSH_N])
        for q in p.parts:
            if q["ref"] in TOP_ENTRY:
                conns.append(["%s (top entry)" % q["ref"], round(q["cx"], 2), round(q["cy"], 2), PUSH_N])
            if q["ref"] == "U101" or (q["ref"].startswith("C") and str(q.get("kind", "")).startswith(MLCC_KINDS)):
                parts[q["ref"]] = dict(body=[round(v, 3) for v in q["body"]], kind=q.get("kind"))
    out = dict(layout=os.path.relpath(lay, ROOT), outline=L["outline_file"], D=H, polygon=[[ev(x), ev(y)] for x, y in od["polygon"]],
               posts=[[s["xb"], s["yb"], s["id"]] for s in L["screws"]], rests=[[r["xb"], r["yb"], r["id"]] for r in L["rests"]],
               pads=pads, conns=sorted(conns), parts=parts)
    json.dump(out, open(path(tag, "in.json"), "w"), indent=1)
    print("wrote %s: %d posts, %d rests, %d pads, %d connector loads, %d strain parts (%d MLCC)" % (
        os.path.relpath(path(tag, "in.json"), ROOT), len(out["posts"]), len(out["rests"]), len(pads), len(conns), len(parts), len(parts) - ("U101" in parts)))


def inside(poly, x, y):
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def solve(tag, do_rests):
    import numpy as np
    I = json.load(open(path(tag, "in.json")))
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
    rest_all = {}
    for x, y, nm in I["rests"]:
        d = np.hypot(P[:, 0] - x, P[:, 1] - y)
        rest_all[nm] = np.where(d <= 2.0)[0].tolist() or [int(np.argmin(d))]

    def pad_nodes(pd):
        r = pd["rect"]
        m = (P[:, 0] >= r[0]) & (P[:, 0] <= r[2]) & (P[:, 1] >= r[1]) & (P[:, 1] <= r[3])
        if pd.get("minus"):
            q = pd["minus"]
            m &= ~((P[:, 0] >= q[0]) & (P[:, 0] <= q[2]) & (P[:, 1] >= q[1]) & (P[:, 1] <= q[3]))
        return np.where(m)[0]
    E_PAD = 0.105
    pads = [(pd, pad_nodes(pd)) for pd in I["pads"]]
    # curvature stencils (vectorised): interior nodes with the 4 + 4 neighbours
    def nb(a, b):
        return np.array([idx.get((i + a, j + b), -1) for (i, j) in idx.keys()])
    ks = np.array(list(idx.values()))
    E_, W_, Nn, S_ = nb(1, 0), nb(-1, 0), nb(0, 1), nb(0, -1)
    NE, SE, NW, SW = nb(1, 1), nb(1, -1), nb(-1, 1), nb(-1, -1)
    ok4 = (E_ >= 0) & (W_ >= 0) & (Nn >= 0) & (S_ >= 0)
    okd = (NE >= 0) & (SE >= 0) & (NW >= 0) & (SW >= 0)

    def strain_field(w):
        s = np.zeros(N)
        k = ks[ok4]
        wxx = (w[E_[ok4]] - 2 * w[k] + w[W_[ok4]]) / G ** 2
        wyy = (w[Nn[ok4]] - 2 * w[k] + w[S_[ok4]]) / G ** 2
        wxy = np.where(okd[ok4], (w[np.maximum(NE[ok4], 0)] - w[np.maximum(SE[ok4], 0)] - w[np.maximum(NW[ok4], 0)] + w[np.maximum(SW[ok4], 0)]) / (4 * G * G), 0.0)
        r = np.hypot((wxx - wyy) / 2, wxy)
        s[k] = np.maximum(np.abs((wxx + wyy) / 2 + r), np.abs((wxx + wyy) / 2 - r)) * T / 2 * 1e6
        return s
    part_nodes = {}
    for ref, pd in I["parts"].items():
        b = pd["body"]
        m = (P[:, 0] >= b[0] - 1.0) & (P[:, 0] <= b[2] + 1.0) & (P[:, 1] >= b[1] - 1.0) & (P[:, 1] <= b[3] + 1.0)
        part_nodes[ref] = np.where(m)[0]

    def solve_case(kk, s0, fl, rest_nodes):
        active = set(rest_nodes)
        kk = kk.copy()
        for _ in range(40):
            fix = set(fixed) | {n for nm in active for n in rest_nodes[nm]}
            free = np.array([n for n in range(N) if n not in fix])
            w = np.zeros(N)
            w[free] = np.linalg.solve(K[np.ix_(free, free)] + np.diag(kk[free]), fl[free] - kk[free] * s0[free])
            lost = (kk > 0) & (s0 + w < 0)
            if lost.any() and fl.sum() == 0:
                kk[lost] = 0.0
                continue
            Fall = K @ w + kk * (w + s0) - fl
            pull = {nm for nm in active if -sum(Fall[n] for n in rest_nodes[nm]) > 1e-6}
            if not pull:
                break
            active -= pull
        return w, active

    def summarise(case, w, active, load_nodes=None, extra=None):
        sf = strain_field(w)
        ps = {ref: float(sf[nn].max()) if len(nn) else 0.0 for ref, nn in part_nodes.items()}
        ml = {r: v for r, v in ps.items() if r != "U101"}
        worst_ml = max(ml, key=ml.get) if ml else None
        k = int(np.argmax(np.abs(w)))
        d = dict(case=case, max_mm=round(float(np.abs(w).max()), 3), at=[round(pts[k][0], 1), round(pts[k][1], 1)],
                 u101_ue=round(ps.get("U101", 0.0)), mlcc_worst=worst_ml, mlcc_worst_ue=round(ml[worst_ml]) if worst_ml else 0,
                 mlcc_top5=[[r, round(v)] for r, v in sorted(ml.items(), key=lambda t: -t[1])[:5]], rests_in_contact=sorted(active))
        if load_nodes is not None:
            d["at_load_mm"] = round(float(np.abs(w[load_nodes]).max()), 3)
        if extra:
            d.update(extra)
        return d

    def run_all(rest_nodes, label):
        res = []
        for case, mod, worst, fixed_total in (("lid nominal", 1.0, False, None), ("lid worst (2 x modulus, 40 % squeeze)", 2.0, True, None), ("lid 85 N fixed", 1.0, False, 85.0)):
            kk, s0, fl = np.zeros(N), np.zeros(N), np.zeros(N)
            nom = []
            for pd, nn in pads:
                kk[nn] += E_PAD * mod * A / pd["t"]
                s0[nn] = 0.4 * pd["t"] if worst else pd["s"]
                nom.append((nn, E_PAD * A / pd["t"] * pd["s"]))
            if fixed_total is not None:
                tot = sum(len(nn) * f for nn, f in nom)
                for nn, f in nom:
                    fl[nn] -= f * fixed_total / tot
                kk[:] = 0.0
            w, act = solve_case(kk, s0, fl, rest_nodes)
            contact = []
            if fixed_total is None:
                for pd, nn in pads:
                    dn = float(-w[nn].mean()) if len(nn) else 0.0
                    s = 0.4 * pd["t"] if worst else pd["s"]
                    contact.append([pd["name"], round(dn, 3), dn < s])
            res.append(summarise(case, w, act, extra=dict(kind="lid", contact=contact)))
        for ref, x, y, F in I["conns"]:
            d = np.hypot(P[:, 0] - x, P[:, 1] - y)
            nn = np.where(d <= 2.5)[0]
            if not len(nn):
                nn = np.array([int(np.argmin(d))])
            for sign, nm in ((-1.0, "push"), (1.0, "pull")):
                fl = np.zeros(N)
                fl[nn] = sign * F / len(nn)
                w, act = solve_case(np.zeros(N), np.zeros(N), fl, rest_nodes)
                res.append(summarise("%s %s %.0f N" % (ref, nm, F), w, act, load_nodes=nn, extra=dict(kind="conn", ref=ref, dir=nm)))
        print("%s: %d cases" % (label, len(res)), flush=True)
        return res
    out = dict(layout=I["layout"], outline=I["outline"], nodes=N, posts=I["posts"], rests=I["rests"], base=run_all(rest_all, "all rests"))
    if do_rests:
        out["without_rest"] = {}
        for nm in rest_all:
            rn = {k: v for k, v in rest_all.items() if k != nm}
            out["without_rest"][nm] = run_all(rn, "without %s" % nm)
    json.dump(out, open(path(tag, "json"), "w"), indent=1)
    lines = ["plate model, %s (%s): %d nodes; posts %s; rests %s" % (I["layout"], I["outline"], N, ", ".join("%s (%g, %g)" % (p[2], p[0], p[1]) for p in I["posts"]),
                                                                     ", ".join("%s (%g, %g)" % (r[2], r[0], r[1]) for r in I["rests"]))]
    for c in out["base"]:
        lines.append("%-44s max %.3f mm at (%.0f, %.0f)%s; U101 %d ue; worst MLCC %s %d ue; rests in contact %s" % (
            c["case"], c["max_mm"], c["at"][0], c["at"][1], ", at the load %.3f mm" % c["at_load_mm"] if "at_load_mm" in c else "", c["u101_ue"], c["mlcc_worst"], c["mlcc_worst_ue"], ",".join(c["rests_in_contact"]) or "none"))
    open(path(tag, "txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def compare():
    A = json.load(open(path("V18", "json")))
    B = json.load(open(path("V19", "json")))
    rows = []
    a = {c["case"]: c for c in A["base"]}
    b = {c["case"]: c for c in B["base"]}

    def key(c):
        return c["case"]
    lines = ["# Board flex, V19 (outline V10, 8 posts) against V18 round 37b (outline V9, 5 posts)", "",
             "Generated by `state/calcs/board_flex_v19.py compare` from `board_flex_v19_V18.json` and `board_flex_v19_V19.json`. Model and every assumption: the script's docstring (the critic's overnight_5 M2 plate model, unchanged). Deflection limit 0.5 mm is MY figure (checker V10b); no strain limit is on file (owner decision owed): the round-37b figure is the reference.", "",
             "V18: %s, posts %s, rests %s." % (A["layout"], ", ".join(p[2] for p in A["posts"]), ", ".join(r[2] for r in A["rests"])),
             "V19: %s, posts %s, rests %s." % (B["layout"], ", ".join("%s (%g, %g)" % (p[2], p[0], p[1]) for p in B["posts"]), ", ".join("%s (%g, %g)" % (r[2], r[0], r[1]) for r in B["rests"])), "",
             "| case | V18 max / at load (mm) | V19 max / at load (mm) | V18 U101 (ue) | V19 U101 (ue) | V18 worst MLCC (ue) | V19 worst MLCC (ue) | V19 verdict |", "|---|---|---|---|---|---|---|---|"]
    worst = dict(defl=(0, ""), u101=(0, ""), mlcc=(0, "", ""))
    for nm in sorted(set(a) | set(b), key=lambda n: (0 if n.startswith("lid") else 1, n)):
        ca, cb = a.get(nm), b.get(nm)

        def f(c):
            if not c:
                return "-"
            return "%.3f%s" % (c["max_mm"], " / %.3f" % c["at_load_mm"] if "at_load_mm" in c else "")
        verdict = "-"
        if cb:
            judged = cb["at_load_mm"] if "at_load_mm" in cb else (cb["max_mm"] if "nominal" not in nm else 0.0)
            v = []
            if judged > DEF_LIM:
                v.append("over 0.5 mm")
            if cb.get("contact") and not all(x[2] for x in cb["contact"]) and "85 N" not in nm:
                v.append("lid contact lost")
            if ca and cb["u101_ue"] > ca["u101_ue"] + 5:
                v.append("U101 up")
            if ca and cb["mlcc_worst_ue"] > ca["mlcc_worst_ue"] + 5:
                v.append("MLCC up")
            verdict = ", ".join(v) or "ok"
            worst["defl"] = max(worst["defl"], (judged, nm))
            worst["u101"] = max(worst["u101"], (cb["u101_ue"], nm))
            worst["mlcc"] = max(worst["mlcc"], (cb["mlcc_worst_ue"], cb["mlcc_worst"], nm))
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (nm, f(ca), f(cb), ca["u101_ue"] if ca else "-", cb["u101_ue"] if cb else "-",
                                                             "%d (%s)" % (ca["mlcc_worst_ue"], ca["mlcc_worst"]) if ca else "-", "%d (%s)" % (cb["mlcc_worst_ue"], cb["mlcc_worst"]) if cb else "-", verdict))
    wa = dict(defl=max((c.get("at_load_mm", c["max_mm"] if "nominal" not in c["case"] else 0), c["case"]) for c in A["base"]),
              u101=max((c["u101_ue"], c["case"]) for c in A["base"]), mlcc=max((c["mlcc_worst_ue"], c["mlcc_worst"], c["case"]) for c in A["base"]))
    lines += ["", "**Worst figures.** V19: judged deflection %.3f mm (%s); U101 %d ue (%s); MLCC %d ue (%s, %s). V18 round 37b: %.3f mm (%s); U101 %d ue (%s); MLCC %d ue (%s, %s)." % (
        worst["defl"][0], worst["defl"][1], worst["u101"][0], worst["u101"][1], worst["mlcc"][0], worst["mlcc"][1], worst["mlcc"][2],
        wa["defl"][0], wa["defl"][1], wa["u101"][0], wa["u101"][1], wa["mlcc"][0], wa["mlcc"][1], wa["mlcc"][2])]
    if B.get("without_rest"):
        lines += ["", "## Rests: each removed in turn (V19)", "", "A rest is REDUNDANT only if, without it, no case that was within 0.5 mm goes over it, no lid contact is lost and no strain rises by more than 5 % over the all-rests figure.", "",
                  "| rest | worst judged deflection without it (mm) | worst U101 (ue) | worst MLCC (ue) | in contact in any base case | verdict |", "|---|---|---|---|---|---|"]
        base = {c["case"]: c for c in B["base"]}
        for nm, cases in B["without_rest"].items():
            dj = max((c.get("at_load_mm", c["max_mm"] if "nominal" not in c["case"] else 0), c["case"]) for c in cases)
            u = max((c["u101_ue"], c["case"]) for c in cases)
            m = max((c["mlcc_worst_ue"], c["mlcc_worst"], c["case"]) for c in cases)
            lost = [c["case"] for c in cases if c.get("contact") and not all(x[2] for x in c["contact"]) and "85 N" not in c["case"]]
            rise = [c["case"] for c in cases if c["u101_ue"] > 1.05 * base[c["case"]]["u101_ue"] + 1 or c["mlcc_worst_ue"] > 1.05 * base[c["case"]]["mlcc_worst_ue"] + 1
                    or c.get("at_load_mm", 0) > base[c["case"]].get("at_load_mm", 0) * 1.05 + 0.005]
            used = any(nm in c["rests_in_contact"] for c in B["base"])
            newover = [c["case"] for c in cases if c.get("at_load_mm", c["max_mm"] if "nominal" not in c["case"] else 0) > DEF_LIM
                       and base[c["case"]].get("at_load_mm", base[c["case"]]["max_mm"] if "nominal" not in c["case"] else 0) <= DEF_LIM]
            red = not newover and not lost and not rise
            lines.append("| %s | %.3f (%s) | %d (%s) | %d (%s, %s) | %s | %s |" % (nm, dj[0], dj[1], u[0], u[1], m[0], m[1], m[2], "yes" if used else "no",
                                                                     "REDUNDANT by the model" if red else "keep (%s)" % ("; ".join((["newly over 0.5 mm: %s" % ", ".join(newover)] if newover else []) + (["contact lost"] if lost else []) + (["%d case(s) worse: %s" % (len(rise), ", ".join(rise[:3]))] if rise else [])))))
    open(os.path.join(HERE, "board_flex_v19.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "solve":
        solve(sys.argv[2], "--rests" in sys.argv)
    else:
        compare()
