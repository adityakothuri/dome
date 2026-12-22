import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import cadquery as cq
V=cq.Vector; D=f'v2/out/step/{KIT}/'
L=lambda n: cq.importers.importStep(D+n+'.step').val()
lid=L('A_lid'); A=L('A_base'); lb=lid.BoundingBox(); piv=V(0,lb.ymin,lb.zmax)
for a in (-5,-12):
    i=lid.rotate(piv,piv+V(1,0,0),a).intersect(A); 
    for so in i.Solids():
        b=so.BoundingBox(); print(a, 'hit x %.0f..%.0f y %.1f..%.1f z %.1f..%.1f vol %.1f'%(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax,so.Volume()))
