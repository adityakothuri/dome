import sys, itertools
sys.path.insert(0, "state/placement"); sys.path.insert(0, "state/placement/defs")
import b03_iso as bi
ec = float(sys.argv[1]); which = sys.argv[2]
src = open("state/placement/defs/b03_iso.py").read()
ok = []
for order in itertools.permutations(["jp", "tp", "caps", "ren"]):
    for tpn in ((2.0, -1.5), (18.0, -1.5), (2.0, -6.0), (18.0, -8.0), (4.0, -3.0)):
        bi.ORDER = ",".join(order)
        s2 = src.replace("    tpn = (2.0, -1.5)\n", "    tpn = %r\n" % (tpn,))
        ns = {}
        exec(compile(s2.replace("ORDER = \"jp,tp,caps,ren\"", "ORDER = %r" % ",".join(order)), "b03_iso_x", "exec"), ns)
        try:
            if which == "P":
                ns["cell"]("b04_iso", "B04", "x", ns["P"], "P1_PK", 30, ("a", "b"), ns["ZONE_H"] + 2.0, 10.0, 6.1, 12, ECLR=ec)
            else:
                ns["cell"]("b03_iso", "B03", "x", ns["A"], "PK_A1", 20, ("a", "b"), ns["ZONE_H"], 10.0, 4.7, 10, ECLR=ec)
            ok.append((order, tpn))
        except ValueError:
            pass
print(which, ec, len(ok), ok[:6])
