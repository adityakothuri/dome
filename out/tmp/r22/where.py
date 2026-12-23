import sys
sys.argv = ["x", "96", "--place", "--tmp"]
sys.path.insert(0, "scripts")
import floorplan_gen_v10 as v
g = v.finish(v.arrange(96.0), place_only=True)
for pid in sorted(g.P):
    p = g.P[pid]
    print("MOD %-14s box %s" % (pid, [round(t, 2) for t in p.box]))
for mid, net, ref in [("isoP1","CHG_BUS","Q405"),("isoA1","CHG_BUS","Q307"),("isoA2","CHG_BUS","Q327"),("isoP2","CHG_BUS","Q435"),("charger","CHG_BUS","JP101"),("rail","CHG_BUS","D107"),("rail","VBAT_SYS","JP104"),("bar","VBAT_SYS","R501"),("bar","BAT_BANK","R501"),("charger","CHG_BUS",None)]:
    ds = g.pads(mid, net, ref)
    print(mid, ref, net, [[round(t, 2) for t in d["r"]] for d in ds][:6])
for pid in ("bar", "switch", "isoA1", "isoP2", "inP2", "conn_dockL", "isoP1", "rail", "conn_starlink", "pi"):
    for z in g.P[pid].lanes:
        print("LANE", pid, z["name"], z["net"], z["layer"], [round(t, 2) for t in z["r"]])
