import sys
sys.path.insert(0, "state/placement"); sys.path.insert(0, "state/placement/defs")
import b03_iso as bi
ec, zx = float(sys.argv[1]), float(sys.argv[2])
bi.ZONE_EXTRA = zx
try:
    m = bi.cell("b04_iso", "B04", "x", bi.P, "P1_PK", 30, ("a", "b"), bi.ZONE_H + 2.0, 10.0, 6.1, 12, ECLR=ec)
    print(ec, zx, "OK", m.box(list(m.parts)))
except ValueError as e:
    print(ec, zx, e)
