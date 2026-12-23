import sys, itertools
sys.path.insert(0, "state/placement"); sys.path.insert(0, "state/placement/defs")
src = open("state/placement/defs/b03_iso.py").read()
which, ec, ex, mir = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4] == "1"
ok = []
for order in itertools.permutations(["jp", "tp", "caps", "ren"]):
    for tpn in ((2.0, -1.5), (18.0, -1.5), (2.0, -6.0), (18.0, -8.0), (4.0, -3.0), (10.0, -1.5)):
        s2 = src.replace("    tpn = (X(2.0), -1.5)\n", "    tpn = (X(%r), %r)\n" % tpn)
        ns = {}
        exec(compile(s2, "b03_iso_x", "exec"), ns)
        try:
            if which == "P":
                ns["cell"]("b04_iso", "B04", "x", ns["P"], "P1_PK", None, ("a",), ns["ZONE_H"] + 2.0, ex, 6.1, 12, ECLR=ec, order=",".join(order), mirror=mir)
            else:
                ns["cell"]("b03_iso", "B03", "x", ns["A"], "PK_A1", None, ("a",), ns["ZONE_H"], ex, 4.7, 10, ECLR=ec, order=",".join(order), mirror=mir)
            ok.append((",".join(order), tpn))
        except ValueError:
            pass
print(which, ec, ex, mir, len(ok), ok[:4])
