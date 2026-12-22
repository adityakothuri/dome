import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import cadquery as cq, math
V=cq.Vector; D=f'v2/out/step/{KIT}/'
L=lambda n: cq.importers.importStep(D+n+'.step').val()
def spanner(af,t):
    """open-end spanner in the local (u,v) plane, nut centre at 0, flats perpendicular to u, handle toward -v, jaw open toward +v. Extruded t along +w."""
    rc=af/2/0.866; arm=0.32*af+1.0
    pts=[(-af/2-arm,af*0.29+2.0),(-af/2,af*0.29+2.0),(-af/2,-af*0.29),(0,-rc-0.3),(af/2,-af*0.29),(af/2,af*0.29+2.0),(af/2+arm,af*0.29+2.0),(af/2+arm,-rc-0.3-0.3*af),(0.35*af,-rc-0.3-0.45*af),(0.35*af,-rc-140),(-0.35*af,-rc-140),(-0.35*af,-rc-0.3-0.45*af),(-af/2-arm,-rc-0.3-0.3*af)]
    return cq.Workplane('XY').polyline(pts).close().extrude(t).val()
def place(s,sgn,x_face,cy,cz,ang):
    # local x=u -> y, local y=v -> z, local z=w -> -sgn x (into the box from the wall's inner face)
    s=s.rotate(V(0,0,0),V(0,0,1),ang)
    # map: (u,v,w) -> (x_face - sgn*w, cy+u, cz+v)
    m=cq.Matrix([[0,0,-sgn,x_face],[1,0,0,cy],[0,1,0,cz]])
    return s.transformGeometry(m)
A=L('A_base')
board={k:L(k) for k in ['ref_board','ref_board_parts','ref_board_headers']}
nuts={'mc4pos':('ref_mc4pos_mc4_nut',17.0,5.0,True),'mc4neg':('ref_mc4neg_mc4_nut',17.0,5.0,True),'button':('ref_button_btn_body',14.0,2.5,True),'usb':('ref_m8_usb_body',20.6,3.0,False),'vent':('ref_vent_vent_nut',10.0,2.5,False)}
shapes={k:L(v[0]) for k,v in nuts.items()}
for k,(n,af,nt,brd) in nuts.items():
    b=shapes[k].BoundingBox(); sgn=1 if b.xmin>0 else -1
    # nut centre: the hex is next to the wall's inner face (|x| = 113.2)
    xf=sgn*113.2
    sec=shapes[k].intersect(cq.Solid.makeBox(0.4,80,80,V(xf-sgn*1.2-0.2,-140+100 if False else b.ymin-5,b.zmin-5)))
    sb=sec.BoundingBox(); cy=(sb.ymin+sb.ymax)/2; cz=(sb.zmin+sb.zmax)/2
    ob={'A_base':A}
    if brd: ob.update(board)
    ob.update({kk:vv for kk,vv in shapes.items() if kk!=k})
    print(k,'AF %.1f nut %.1f thick, centre y %.1f z %.1f, %s'%(af,nt,cy,cz,'board in' if brd else 'A only'))
    for off,t in ((0.0,min(nt,4.5)),(1.6,min(nt,3.4)) if nt>3 else (0.0,nt)):
        ok=[]
        for ang in range(-45,46,5):
            sp=place(spanner(af,t),sgn,xf-sgn*off,cy,cz,ang)
            hit=[kk for kk,o in ob.items() if sp.intersect(o).Volume()>0.02]
            if not hit: ok.append(ang)
            elif ang in (-30,0,30): print('   t %.1f off %.1f ang %d hits %s'%(t,off,ang,hit))
        print('   spanner %.1f thick, %.1f off the wall: clear handle angles %s'%(t,off,ok))

print('--- diagnose')
for k,off,t in (('mc4pos',1.6,3.4),('mc4pos',0,4.5),('usb',0,3.0),('vent',0,2.5),('button',0,2.5)):
    n,af,nt,brd=nuts[k]; b=shapes[k].BoundingBox(); sgn=1 if b.xmin>0 else -1; xf=sgn*113.2
    sec=shapes[k].intersect(cq.Solid.makeBox(0.4,80,80,V(xf-sgn*1.2-0.2,b.ymin-5,b.zmin-5))); sb=sec.BoundingBox(); cy=(sb.ymin+sb.ymax)/2; cz=(sb.zmin+sb.zmax)/2
    sp=place(spanner(af,t),sgn,xf-sgn*off,cy,cz,0)
    spb=sp.BoundingBox(); print(k,'spanner box x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(spb.xmin,spb.xmax,spb.ymin,spb.ymax,spb.zmin,spb.zmax))
    for so in sp.intersect(A).Solids():
        q=so.BoundingBox(); print('   A_base x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f  %.2f mm3'%(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax,so.Volume()))
