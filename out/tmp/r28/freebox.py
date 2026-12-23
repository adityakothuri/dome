import sys, json
lay=sys.argv[1]; W=float(sys.argv[2]); H=float(sys.argv[3]); ymax=float(sys.argv[4])
sys.argv=['x','84']; sys.path.insert(0,'scripts')
import floorplan_gen_v16 as v, floorplan_gen as fg, floorplan_pack as fp
g=v.arrange(84); v.posts(g); g.furniture()
L=json.load(open(lay))
boxes=[]
for p in g.P.values(): boxes.append((p.id,p.box))
O=g.O
res=[]
y=-55.0
while y<ymax:
    x=-20.0
    while x<190:
        r=(x,y,x+W,y+H)
        if O.rect_inside(r,0.75) and all(fp.rect_gap(r,b)>=0.25 for i,b in boxes if i!='adc') and all(fp.pt_rect(s['xb'],s['yb'],r)>3.3 for s in g.L['screws']):
            res.append((round(x,2),round(y,2)))
        x+=0.5
    y+=0.5
import collections
print(len(res)); 
# cluster print
seen=set()
for x,y in res:
    k=(int(x//6),int(y//4))
    if k in seen: continue
    seen.add(k); print(x,y)
