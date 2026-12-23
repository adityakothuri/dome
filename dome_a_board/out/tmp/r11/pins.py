import sys, json
sys.path.insert(0,'scripts')
import floorplan_pack as fp, pack_checks5 as c5
L=json.load(open(sys.argv[1])); W,H=L['board']['w'],L['board']['h']
mods=fp.load_modules(); P={pl['id']:fp.Placed(pl,mods[pl['module']]) for pl in L['modules']}
X=c5.Ctx(L,P,W,H)
shared={n:m for n,m in X.netmods.items() if len(m)>=2}
grp={}
for n in sorted(shared):
    if not c5.lane_kind(n): continue
    ms=sorted(shared[n]); hub="mcu" if "mcu" in ms else ("shared" if "shared" in ms else ms[0])
    for m in ms:
        if m!=hub: grp.setdefault((m,hub),[]).append(n)
def side(p,d):
    b=p.box; x,y=d['x'],d['y']
    # in module frame directions on screen: left = high Xb
    fr=[("E(screen right)",x-b[0]),("W(screen left)",b[2]-x),("S",y-b[1]),("N",b[3]-y)]
    return min(fr,key=lambda t:t[1])[0][0]
for (m,hub),nets in grp.items():
    out=[]
    for n in nets:
        hp=[(q['ref'],d) for q,d in shared[n][hub]]
        out.append("%s:%s"%(n, ",".join("%s@%s(%.0f,%.0f)"%(r,side(P[hub],d),W-d['x'],d['y']) for r,d in hp[:2])))
    print("%-9s -> %-6s %s"%(m,hub," | ".join(out))[:420])
print("mcu box sx %.1f..%.1f yb %.1f..%.1f"%(W-P['mcu'].box[2],W-P['mcu'].box[0],P['mcu'].box[1],P['mcu'].box[3]))
free=[n for n in shared if not c5.lane_kind(n)]
print(len(free),"free nets")
