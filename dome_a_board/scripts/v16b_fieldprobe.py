# Round 28b probe (3 Dec 2026): every 14-via BAT_BANK field shape within FIELD_NEAR of Q433 tab that pack_checks5.field_problems accepts. .venv/bin/python scripts/v16b_fieldprobe.py
import sys,os,io,contextlib
sys.path.insert(0,"scripts")
import floorplan_pack as fp, pack_checks9 as c9, pack_checks5 as c5
c9.install()
fp.OUT=os.path.join(fp.ROOT,"out","tmp","probe")
sys.argv=["x","state/placement/layout_V16b_D84.json"]
with contextlib.redirect_stdout(io.StringIO()):
    try: fp.main()
    except SystemExit: pass
X=c9._ST["X"]
X.fields=[f for f in X.fields if f["id"]!="F_BB_P2"]
cands=[]
for cols,rows in ((1,14),(2,7),(3,5),(7,2),(14,1)):
    w,h=cols*1.0,rows*1.0
    for ix in range(0,int((180-140)/0.25)):
        x0=140+ix*0.25
        for iy in range(0,int((80-55)/0.25)):
            y0=55+iy*0.25
            r=(x0,y0,x0+w,y0+h)
            d=fp.pt_rect(167.84,65.35,r)  # distance from tab centre
            tab=(165.06,63.09,170.62,67.62)
            # distance rect to tab
            dx=max(tab[0]-r[2],r[0]-tab[2],0); dy=max(tab[1]-r[3],r[1]-tab[3],0)
            if (dx*dx+dy*dy)**0.5>c5.FIELD_NEAR-0.05: continue
            f=dict(id="F_BB_P2",net="BAT_BANK",amps=12.7,xb0=x0,yb0=y0,xb1=x0+w,yb1=y0+h,vias=14)
            if not c5.field_problems(X,f): cands.append((cols,rows,x0,y0))
print(len(cands))
from collections import defaultdict
g=defaultdict(list)
for c in cands: g[(c[0],c[1])].append(c[2:])
for k,v in g.items(): print(k,len(v),v[:12])
