import sys, json
sys.path.insert(0,'scripts')
import floorplan_pack as fp, pack_checks5 as c5, pack_checks9 as c9
L=json.load(open(sys.argv[1])); mods=fp.load_modules(); fp.scope_alias(L.get('dropped'))
c9.apply_stack(L)
P={pl['id']:fp.Placed(pl,mods[pl['module']]) for pl in L['modules']}
X=c5.Ctx(L,P,L['board']['w'],L['board']['h'])
x0,y0,x1,y1=map(float,sys.argv[2:6])
PL=c9.plane(X)
for r,d,w in PL.cuts:
    if r[2]+d>x0 and r[0]-d<x1 and r[3]+d>y0 and r[1]-d<y1: print('cut',[round(v,1) for v in r],d,w)
for iy in range(PL.iy(y1),PL.iy(y0)-1,-1):
    print('%6.1f '%(PL.oy+iy*0.5)+''.join('#' if PL.g[iy][ix] else '.' for ix in range(PL.ix(x0),PL.ix(x1)+1)))
