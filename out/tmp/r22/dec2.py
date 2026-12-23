import sys
sys.path.insert(0, "state/placement"); sys.path.insert(0, "state/placement/defs")
import importlib, b03_iso as b
from modlib import pad_at
for ex in [13.0, 13.25, 13.5, 13.6, 13.75, 14.0, 14.25, 14.5, 15.0]:
    try:
        m = b.cell("t", "B03", "t", b.A, "PK_A1", None, ("a",), b.ZONE_H, ex, 4.7, 10, ECLR=1.3)
        out = []
        for c, u in (("C306", "U302"), ("C307", "U303"), ("C308", "U304")):
            p = pad_at(m, u, 1); q = pad_at(m, c, 1); q2 = pad_at(m, c, 2)
            out.append("%s %.1f" % (c, min(abs(q[0]-p[0])+abs(q[1]-p[1]), abs(q2[0]-p[0])+abs(q2[1]-p[1]))))
        print(ex, out, "top %.2f" % max(m.rect(r)[3] for r in m.parts))
    except ValueError as e:
        print(ex, e)
m = b.cell("t", "B03", "t", b.A, "PK_A1", None, ("a",), b.ZONE_H, 17.0, 4.7, 10, ECLR=1.3, mirror=True)
print("mirror top %.2f" % max(m.rect(r)[3] for r in m.parts))
