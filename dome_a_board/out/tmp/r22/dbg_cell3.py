import sys
sys.path.insert(0, "state/placement"); sys.path.insert(0, "state/placement/defs")
import b03_iso as bi
ec, zx = float(sys.argv[1]), float(sys.argv[2])
bi.ZONE_EXTRA = zx
cap = {}
orig = bi.pour
def pour(m, refs, boxes, why, near=None):
    cap["m"] = m; return orig(m, refs, boxes, why, near)
bi.pour = pour
try:
    bi.cell("b04_iso", "B04", "x", bi.P, "P1_PK", 30, ("a", "b"), bi.ZONE_H + 2.0, 10.0, 6.1, 12, ECLR=ec); print("OK")
except ValueError as e: print(e)
m = cap["m"]
for r in m.parts:
    q = m.rect(r)
    if q[1] > -16: print("%-6s %-8s %6.2f %6.2f %6.2f %6.2f" % (r, m.parts[r]["kind"], *q))
