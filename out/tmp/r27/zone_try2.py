import os, sys, itertools
sys.argv=['x']
sys.path.insert(0,'scripts')
os.environ['MODLIB_OUT']='out/tmp/r27/mods_try'
import build_modules_v7 as B
orders=[",".join(p) for p in itertools.permutations(["jp","tp","caps","ren"])]
for nm,mir,dock,pk,R in (("A1",True,False,"PK_A1",B.A),("A2",False,False,"PK_A1",B.A),("P",False,True,"P1_PK",B.P)):
    best=None
    for ex in [4.0,5.0,6.0,7.0,8.0,9.0,10.0,11.0,12.0,13.0,14.0,15.0,16.0]:
      for o in orders:
        for z in [12.5-0.25*k for k in range(0,12)]:
            try:
                m=B.cell("t","B","t",R,pk,z,ex,mirror=mir,dock=dock,order=o); m.free_check()
                bx=m.box(list(m.parts)); h=max(bx[3],0)-min(bx[1], -(z+6.5+7.02))
                if best is None or h<best[0]-1e-6: best=(h,z,o,ex)
            except Exception as e:
                break
    print(nm,best)
