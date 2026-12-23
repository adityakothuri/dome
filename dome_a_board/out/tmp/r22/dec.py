import sys
sys.path.insert(0, "state/placement"); sys.path.insert(0, "state/placement/defs")
import b03_iso as b
from modlib import pad_at
for ex in [12.5, 13.0, 13.25, 13.6, 14.0, 14.5, 15.0]:
    try:
        m = b.cell("t", "B03", "t", b.A, "PK_A1", None, ("a",), b.ZONE_H, ex, 4.7, 10, ECLR=1.3)
        out = []
        for c, u in (("C306", "U302"), ("C307", "U303"), ("C308", "U304")):
            cr = m.rect(c); p = pad_at(m, u, 1)
            out.append("%s(%.1f,%.1f)" % (c, m.parts[c]["x"] - p[0], m.parts[c]["y"] - p[1]))
        print(ex, out)
    except ValueError as e:
        print(ex, e)
