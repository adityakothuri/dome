import sys, os
sys.argv=['x','84']
sys.path.insert(0,'scripts')
import floorplan_gen_v16 as v
import floorplan_gen as fg
g=v.arrange(84); v.posts(g); g.furniture()
x0,y0,x1,y1=[float(a) for a in os.environ['WIN'].split(',')]
layer=os.environ.get('LAYER','bottom'); net=os.environ.get('NET','CHG_BUS')
R=g.raster(layer,net,{},(),False,(),8.5,False)
G=fg.G
for yy in [y1-i*0.5 for i in range(int((y1-y0)/0.5)+1)]:
    iy=int((yy-R.y0)/G)
    print('%6.1f '%yy+''.join('#' if R.c[iy][int((xx-R.x0)/G)] else '.' for xx in [x0+j*0.5 for j in range(int((x1-x0)/0.5)+1)]))
print('x from',x0,'step .5; G=',G)
