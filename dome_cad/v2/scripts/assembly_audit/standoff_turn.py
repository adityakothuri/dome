import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import cadquery as cq
V=cq.Vector; D=f'v2/out/step/{KIT}/'
L=lambda n: cq.importers.importStep(D+n+'.step').val()
A=L('A_base')
for n in ('ref_standoff_S20','ref_standoff_S13'):
    s=L(n); b=s.BoundingBox(); c=V((b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,0)
    for a in (0,10,20,30):
        r=s.rotate(c,c+V(0,0,1),a); v=r.intersect(A).Volume()
        print(n,'turned %2d deg about its axis: %.2f mm3 in A_base'%(a,v))
