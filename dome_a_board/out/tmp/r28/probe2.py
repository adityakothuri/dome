import sys, os, json
lay=sys.argv[1]; layer=sys.argv[2]; net=sys.argv[3]; step=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
sys.argv=['x','84']
sys.path.insert(0,'scripts')
import floorplan_gen_v16 as v
import floorplan_gen as fg
g=v.arrange(84); v.posts(g); g.furniture()
L=json.load(open(lay))
for k in ('corridors','via_fields','junctions'): g.L[k]=L[k]
skip=os.environ.get('SKIP','').split(',')
g.L['corridors']=[c for c in g.L['corridors'] if c['id'] not in skip]
R=g.raster(layer,net,{},(),False,(),0.02,os.environ.get("QUIET","1")=="1")
G=fg.G
x0,y0,x1,y1=R.x0,R.y0,R.x1,R.y1
ys=[y1-0.01-i*step for i in range(int((y1-y0)/step))]
xs=[x0+0.01+j*step for j in range(int((x1-x0)/step))]
print('     '+''.join(str(int(x//10)%10) if abs(x%10)<step*0.99 else ' ' for x in xs))
for yy in ys:
    iy=int((yy-R.y0)/G)
    print('%5.0f'%yy+''.join('#' if R.c[iy][int((xx-R.x0)/G)] else '.' for xx in xs))
