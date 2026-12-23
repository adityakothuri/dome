import sys, os, json
lay=sys.argv[1]; net=sys.argv[2]; A=sys.argv[3]; B=sys.argv[4]
sys.argv=['x','84']; sys.path.insert(0,'scripts')
import floorplan_gen_v16 as v, floorplan_gen as fg
g=v.arrange(84); v.posts(g); g.furniture()
L=json.load(open(lay))
for k in ('corridors','via_fields','junctions'): g.L[k]=L[k]
skip=set(os.environ.get('SKIP','').split(','))
g.L['corridors']=[c for c in g.L['corridors'] if c['id'] not in skip]
G=fg.G
out={}
for layer in ('inner2','bottom'):
    R=g.raster(layer,net,{},(A,B),False,(),0.02,True)
    # erode: a 0.5 mm strip centre needs 2x2 free cells
    ok=[[R.c[y][x]==0 and R.c[y][x+1]==0 and R.c[y+1][x]==0 and R.c[y+1][x+1]==0 if y+1<R.ny and x+1<R.nx else False for x in range(R.nx)] for y in range(R.ny)]
    out[layer]=(R,ok)
def pads(m):
    return [d for q in g.P[m].parts for d in q['pads'] if d['net']==net]
from collections import deque
for layer,(R,ok) in out.items():
    seen=[[0]*R.nx for _ in range(R.ny)]
    for tag,m in ((1,A),(2,B)):
        dq=deque()
        for d in pads(m):
            ix=int((d['x']-R.x0)/G); iy=int((d['y']-R.y0)/G)
            for dy in range(-6,7):
                for dx in range(-6,7):
                    x,y=ix+dx,iy+dy
                    if 0<=x<R.nx and 0<=y<R.ny and ok[y][x] and not seen[y][x]: seen[y][x]=tag; dq.append((x,y))
        while dq:
            x,y=dq.popleft()
            for ddx,ddy in ((1,0),(-1,0),(0,1),(0,-1)):
                x2,y2=x+ddx,y+ddy
                if 0<=x2<R.nx and 0<=y2<R.ny and ok[y2][x2] and not seen[y2][x2]: seen[y2][x2]=tag; dq.append((x2,y2))
    n1=sum(r.count(1) for r in seen); n2=sum(r.count(2) for r in seen)
    print(layer,'reach from',A,n1,'cells; from',B,n2)
    step=8
    for y in range(R.ny-1,-1,-step):
        print('%5.0f '%(R.y0+y*G)+''.join({0:('#' if not ok[y][x] else '.'),1:'a',2:'b'}[seen[y][x]] for x in range(0,R.nx,step)))
