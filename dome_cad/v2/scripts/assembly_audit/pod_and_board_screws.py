import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import cadquery as cq
V=cq.Vector
D=f'v2/out/step/{KIT}/'
L=lambda n: cq.importers.importStep(D+n+'.step').val()
A=L('A_base')
s=L('ref_L_dock_pod_screws').Solids()
for so in s:
    b=so.BoundingBox(); cy=(b.ymin+b.ymax)/2; cz=(b.zmin+b.zmax)/2
    c=cq.Solid.makeCylinder(1.6,25,V(b.xmin,cy,cz),V(-1,0,0))
    i=A.intersect(c); 
    if i.Volume()>1e-3:
        ib=i.BoundingBox(); print('pod screw z %.1f: base in corridor x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(cz,ib.xmin,ib.xmax,ib.ymin,ib.ymax,ib.zmin,ib.zmax))
    # free room above (toward -z, lid side) at the head: how far can an L key's long arm swing
    for dz in (0,):
        pass
    print('head at x %.1f y %.1f z %.1f, head len %.1f'%(b.xmin,cy,cz,b.xmax-b.xmin))
# board screws: tool along -z from head top
obst={k:L(k) for k in ['A_base','ref_board_headers','ref_board_parts','ref_pi_board','ref_pi_parts','ref_pi_sockets']}
for i in range(10,18):
    so=L('ref_screw_brd_%d'%i); b=so.BoundingBox(); cx=(b.xmin+b.xmax)/2; cy=(b.ymin+b.ymax)/2
    tip=cq.Solid.makeCylinder(1.3,25,V(cx,cy,b.zmin),V(0,0,-1))
    drv=cq.Solid.makeCylinder(7,90,V(cx,cy,b.zmin-25),V(0,0,-1))
    sock=cq.Solid.makeCylinder(3.5,12,V(cx,cy,b.zmin),V(0,0,-1))   # 5.5 hex nut driver / fingers to start the screw
    r=[]
    for nm,c in (('key tip r1.3',tip),('starting the screw (r3.5 x 12)',sock),('driver handle r7',drv)):
        h=[k for k,o in obst.items() if o.intersect(c).Volume()>1e-2]
        r.append('%s: %s'%(nm,'clear' if not h else ','.join(h)))
    print('brd_%d (%.1f,%.1f)'%(i,cx,cy),' | '.join(r))
