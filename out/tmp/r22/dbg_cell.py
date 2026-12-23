import sys, os
sys.path.insert(0, "state/placement"); sys.path.insert(0, "state/placement/defs")
import modlib, b03_iso as bi
orig = bi.pour
cap = {}
def pour(m, refs, boxes, why, near=None):
    cap["m"] = m; cap["boxes"] = boxes
    return orig(m, refs, boxes, why, near)
bi.pour = pour
which = sys.argv[1]
try:
    if which == "A":
        bi.cell("b03_iso", "B03", "x", bi.A, "PK_A1", 20, ("a", "b"), bi.ZONE_H, 10.0, 4.7, 10)
    else:
        bi.cell("b04_iso", "B04", "x", bi.P, "P1_PK", 30, ("a", "b"), bi.ZONE_H + 2.0, 10.0, 6.1, 12)
    print("OK")
except ValueError as e:
    print(e)
m = cap["m"]
print("zone", [round(v, 2) for v in cap["boxes"][0]])
for r in m.parts:
    q = m.rect(r); print("%-6s %-8s %6.2f %6.2f %6.2f %6.2f" % (r, m.parts[r]["kind"], *q))
print("lanes", getattr(m, "lanes", None) or [k for k in m.__dict__ if "lane" in k.lower()])
