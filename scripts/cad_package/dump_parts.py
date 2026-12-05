"""Run checker V11 in-process on a layout and dump every placed part (pads in board frame) + outline to JSON for rendering."""
import json, os, sys, io, contextlib
ROOT = os.path.expanduser("~/dome-a-pcb")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
os.chdir(ROOT)
import floorplan_pack as fp
import pack_checks11 as c11
import pack_checks5 as c5
layout, out = sys.argv[1], sys.argv[2]
c11.install()
fp.OUT = os.path.join(os.path.dirname(out), "v11_scratch")
os.makedirs(fp.OUT, exist_ok=True)
sys.argv = ["floorplan_pack_v11.py", layout]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    try:
        fp.main()
    except SystemExit:
        pass
X = c5.LAST_CTX
L = json.load(open(layout))
parts = []
for p, q in X.parts:
    pads = [dict(n=str(d["n"]), net=d["net"], r=d["r"]) for d in q["pads"]]
    parts.append(dict(ref=q["ref"], kind=q.get("kind", ""), side=p.side, module=p.id, pads=pads, body=q.get("body"), r=q.get("r"), h=q.get("h")))
poly = X.O.get("poly") if isinstance(X.O, dict) else None
res = dict(parts=parts, outline=getattr(X.O, "poly", None) or (X.O.get("polygon") if isinstance(X.O, dict) else None),
           modules=[dict(id=p.id, box=[p.x0, p.y0, p.x1, p.y1], name=getattr(p, "mod", None) if isinstance(getattr(p, "mod", None), str) else None) for p in X.P.values()],
           screws=L["screws"], rests=L["rests"], fiducials=L.get("fiducials", []), corridors=L.get("corridors", []),
           lid_steps=L.get("lid_steps", []), pedestals=L.get("pedestals", []), D=L["enclosure"]["D"])
json.dump(res, open(out, "w"), default=str)
print("parts", len(parts), "outline", type(res["outline"]), "keys of O", (list(X.O.keys()) if isinstance(X.O, dict) else dir(X.O))[:30])
print("Placed attrs", [a for a in dir(next(iter(X.P.values()))) if not a.startswith("_")])
print("part keys", list(X.parts[0][1].keys()))
