"""How much bigger than nominal can each LF-H pack be before it touches a printed part?
Probes the real STEP solids (base + lid), not the layout: each pack face is pushed out until it hits plastic.
Run: .venv/bin/python scripts/tedx_battery_fit.py  -> reports/tedx/battery_fit.json"""
import json, sys
from pathlib import Path
import cadquery as cq
ROOT = Path(__file__).resolve().parent.parent
L = json.loads((ROOT / "tedx/layout.json").read_text())
ST = ROOT / "step/tedx"
z = lambda f: -6.46 - f
def box(b):
    return cq.Solid.makeBox(b[1]-b[0], b[3]-b[2], b[5]-b[4], cq.Vector(b[0], b[2], z(b[5])))
def vol(a, b):
    best = 0.0
    for kw in ({}, {"tol": 1e-4}):
        try: best = max(best, a.intersect(b, **kw).Volume())
        except Exception: pass
    return best
def load(n): return cq.importers.importStep(str(ST / n)).val()
def room(shells, b, others):
    """per face: mm the pack can grow before plastic (or a neighbouring part box)"""
    out = {}
    names = ["x-", "x+", "y-", "y+", "floor", "lid"]
    for i, nm in enumerate(names):
        sign = -1 if i % 2 == 0 else 1
        lo, hi = 0.0, 12.0
        def hit(d):
            s = list(b); s[i] = b[i] + sign * d
            sl = list(b)                                   # only the added slab
            if sign > 0: sl[i - 1], sl[i] = b[i], b[i] + d
            else: sl[i], sl[i + 1] = b[i] - d, b[i]
            bx = box(sl)
            if any(vol(sh, bx) > 0.02 for sh in shells): return "shell"
            for k, o in others.items():
                if all(sl[2*a] < o[2*a+1] - 1e-6 and o[2*a] < sl[2*a+1] - 1e-6 for a in range(3)): return k
            return None
        what = hit(hi)
        if not what: out[nm] = (hi, "free"); continue
        for _ in range(9):
            mid = (lo + hi) / 2
            w = hit(mid)
            if w: hi, what = mid, w
            else: lo = mid
        out[nm] = (round(lo, 2), what)
    return out
res = {}
A = [load("tedx_A_base.step"), load("tedx_A_lid.step")]
oth = {k: v["box"] for k, v in L["A"].items() if v.get("kind") == "part" and not k.startswith("pack_")}
for k in ("pack_AR", "pack_AL"):
    res[k] = room(A, L["A"][k]["box"], oth)
    print(k, res[k], flush=True)
W = [load("tedx_wing_base.step"), load("tedx_wing_lid.step")]
othb = {k: v["box"] for k, v in L["B"].items() if v.get("kind") == "part" and not k.startswith("pack_")}
res["pack_B"] = room(W, L["B"]["pack_B"]["box"], othb)
print("pack_B", res["pack_B"])
(ROOT / "reports/tedx/battery_fit.json").write_text(json.dumps(res, indent=1))
