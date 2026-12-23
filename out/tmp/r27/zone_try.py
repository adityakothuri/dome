import os, sys, itertools
sys.argv=['x']
sys.path.insert(0,'scripts')
import importlib
os.environ['MODLIB_OUT']='out/tmp/r27/mods_try'
import build_modules_v7 as B
orders=[",".join(p) for p in itertools.permutations(["jp","tp","caps","ren"])]
for nm,mir,ex,dock,pk,R in (("A1",True,16.1,False,"PK_A1",B.A),("A2",False,13.0,False,"PK_A1",B.A),("P",False,11.0,True,"P1_PK",B.P)):
    best=None
    for o in orders:
        for z in [14.0-0.25*k for k in range(0,20)]:
            try:
                m=B.cell("t","B","t",R,pk,z,ex,mirror=mir,dock=dock,order=o); m.free_check()
                bx=m.box(list(m.parts)); h=max(bx[3],0)-min(bx[1], -(z+6.5+7.02))
                if best is None or h<best[0]-1e-6: best=(h,z,o)
            except Exception as e:
                pass
    print(nm,best)
