import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import cadquery as cq
V=cq.Vector; D=f'v2/out/step/{KIT}/'
L=lambda n: cq.importers.importStep(D+n+'.step').val()
A=L('A_base'); brd={k:L(k) for k in ['ref_board','ref_board_parts','ref_board_headers']}
cases={'usb (20.6 AF, step 2)':('ref_m8_usb_body',20.6,False),'vent (10 AF, step 2)':('ref_vent_vent_nut',10.0,False),'mc4pos (17 AF, step 8)':('ref_mc4pos_mc4_nut',17.0,True),'button (14 AF, step 8)':('ref_button_btn_body',14.0,True)}
for k,(n,af,b_in) in cases.items():
    s=L(n); b=s.BoundingBox(); sgn=1 if b.xmin>0 else -1; xf=sgn*113.2
    sec=s.intersect(cq.Solid.makeBox(0.4,80,80,V(xf-sgn*1.2-0.2,b.ymin-5,b.zmin-5))); sb=sec.BoundingBox(); cy=(sb.ymin+sb.ymax)/2; cz=(sb.zmin+sb.zmax)/2
    r=af/2/0.866+2.5   # thin-wall socket / nut driver
    ob={'A_base':A}; 
    if b_in: ob.update(brd)
    for ln in (8,15,40):
        c=cq.Solid.makeCylinder(r,ln,V(xf,cy,cz),V(-sgn,0,0))
        hit={kk:round(o.intersect(c).Volume(),1) for kk,o in ob.items()}
        hit={kk:v for kk,v in hit.items() if v>0.05}
        print(k,'socket r %.1f, %d mm into the box: %s'%(r,ln,hit or 'clear'))
