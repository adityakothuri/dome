"""Assembly-access audit of kitV (15 Dec 2026, refine/ASSEMBLY_AUDIT.md). Run from dome_cad/: .venv/bin/python v2/scripts/assembly_audit/access.py hinge|inside|lid
Tool corridors for each fastener (key tip r 1.6 x 25, then a driver handle r 7 x 90) and the lid tilting in about its bottom edge.
Dish frame; A's back (lid side) is -z. Panel-nut room: panel_nut_spanner.py, panel_nut_socket.py. Note: the board screws are head-only solids, so
their axis comes out reversed here; pod_and_board_screws.py checks them along -z."""
import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import cadquery as cq, math, sys, json
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle
D=f'v2/out/step/{KIT}/'
V=cq.Vector
_c={}
def L(n):
    if n not in _c: _c[n]=cq.importers.importStep(D+n+'.step').val()
    return _c[n]
def vol(a,b):
    try: return a.intersect(b).Volume()
    except Exception as e: return -1
def head_axis(s):
    """largest circle of the screw: its centre and axis; tool direction = from the screw's centre of mass toward that circle."""
    best=None
    for e in s.Edges():
        ad=BRepAdaptor_Curve(e.wrapped)
        if ad.GetType()==GeomAbs_Circle:
            c=ad.Circle(); r=c.Radius()
            if best is None or r>best[0]+1e-6: best=(r,c)
    r,c=best; p=c.Location(); d=c.Axis().Direction()
    ctr=V(p.X(),p.Y(),p.Z()); ax=V(d.X(),d.Y(),d.Z())
    cm=s.Center()
    if (ctr-cm).dot(ax)<0: ax=-ax
    # far end of the head along ax
    bb_pts=[v.toTuple() for v in s.Vertices()]
    tmax=max((V(*q)-ctr).dot(ax) for q in bb_pts) if bb_pts else 0
    return ctr+ax*tmax, ax, r
def corridor(name, s, obst, tip_r=1.6, tip_len=25, hand_r=7, hand_len=90):
    top, ax, r = head_axis(s)
    out={'screw':name,'head_r':round(r,2)}
    # free length along the axis for the key tip
    free=None
    for t in [x*0.5 for x in range(1,int(tip_len*2)+1)]:
        seg=cq.Solid.makeCylinder(tip_r, 0.5, top+ax*(t-0.5), ax)
        hit=[k for k,o in obst.items() if vol(seg,o)>1e-3]
        if hit: free=(t-0.5,hit); break
    out['tip_free']= 'clear %g mm'%tip_len if free is None else 'blocked at %.1f mm by %s'%(free[0],','.join(free[1]))
    hs=cq.Solid.makeCylinder(hand_r, hand_len, top+ax*tip_len, ax)
    hit=[k for k,o in obst.items() if vol(hs,o)>1e-2]
    out['driver']='clear' if not hit else 'blocked by '+','.join(hit)
    out['axis']=tuple(round(a,2) for a in ax.toTuple())
    return out
res={}
mode=sys.argv[1]
if mode=='hinge':
    base={k:L(k) for k in ['A_base','A_lid','ref_hinge_fixed_L','ref_hinge_fixed_R','ref_hinge_spacer_L','ref_hinge_spacer_R']}
    open_={'stand_open':L('pose_stand_open'),'moving_L_open':L('pose_open_hinge_moving_L'),'moving_R_open':L('pose_open_hinge_moving_R')}
    fold={'stand':L('stand'),'moving_L':L('ref_standpart_hinge_moving_L'),'moving_R':L('ref_standpart_hinge_moving_R')}
    for i in range(4):
        n='ref_screw_hinge_%d'%i; s=L(n)
        res[n+' (stand open 115)']=corridor(n,s,open_)
        res[n+' (stand folded)']=corridor(n,s,fold)
        res[n+' (no stand)']=corridor(n,s,{})
    for i in range(4,10):
        n='ref_screw_lid_%d'%i; s=L(n)
        res[n+' (stand open 115)']=corridor(n,s,open_,tip_r=1.3)
    # moving-leaf screws: from which side are they driven, and is the lid/A/fixed leaf in the way when hinges are already on A
    for i in range(4):
        n='pose_open_screw_hingem_%d'%i; s=L(n)
        res[n+' (open, fixed leaf on A)']=corridor(n,s,{'A_base':L('A_base'),'A_lid':L('A_lid'),'fixed_L':L('ref_hinge_fixed_L'),'fixed_R':L('ref_hinge_fixed_R'),'stand_open':L('pose_stand_open')},tip_r=2.0)
        n2='ref_standpart_screw_hingem_%d'%i
        res[n2+' (folded)']=corridor(n2,L(n2),{'A_lid':L('A_lid'),'fixed_L':L('ref_hinge_fixed_L'),'fixed_R':L('ref_hinge_fixed_R')},tip_r=2.0)
elif mode=='inside':
    obst={k:L(k) for k in ['A_base','ref_board','ref_board_headers','ref_board_parts','ref_pi_board','ref_pi_parts','ref_pi_sockets','ref_nvme_base','ref_standoff_S20','ref_standoff_S13']}
    for i in range(10,18):
        n='ref_screw_brd_%d'%i; res[n+' (step 7)']=corridor(n,L(n),obst,tip_r=1.3)
    for side in 'LR':
        s=L('ref_%s_dock_pod_screws'%side)
        for j,so in enumerate(s.Solids()):
            res['%s pod screw %d (step 3, A only)'%(side,j)]=corridor('pod',so,{'A_base':L('A_base')},tip_r=1.3,tip_len=15,hand_len=60)
            res['%s pod screw %d (service: board in)'%(side,j)]=corridor('pod',so,obst,tip_r=1.3,tip_len=15,hand_len=60)
    for side in 'LR':
        n='ref_%s_lock_screw'%side
        res[n]=corridor(n,L(n),{'A_base':L('A_base'),'wing':L('wing_%s_base'%side),'stand':L('stand')},tip_r=1.3)
elif mode=='lid':
    kit={k:L(k) for k in ['A_lid','A_gasket','ref_heatblock_step_Q101_Q102','ref_heatblock_step_Q103_Q104','ref_heatblock_pedestal_L101','ref_heatblock_pedestal_L1001','ref_heatpad_step_Q101_Q102','ref_heatpad_step_Q103_Q104','ref_heatpad_pedestal_L101','ref_heatpad_pedestal_L1001','ref_desiccant_clips','ref_battery_pads','ref_pi_post']}
    obst={k:L(k) for k in ['A_base','ref_board_parts','ref_board_headers','ref_board','ref_A0_lfh_pack','ref_A1_lfh_pack','ref_cab_gh_plugs','ref_cab_pi_harness','ref_cab_leads_plus','ref_cab_leads_minus','ref_cab_plugs_lower_edge','ref_cab_plug_pi_harness','ref_pi_board','ref_pi_parts','ref_mc4pos_mc4_nut','ref_mc4neg_mc4_nut','ref_button_btn_body','ref_m8_usb_body','ref_vent_vent_nut','ref_L_mx_spring','ref_R_mx_spring']}
    lb=kit['A_lid'].BoundingBox()
    piv=V(0,lb.ymin,lb.zmax)   # lid's bottom edge, inner face
    base0={}
    for ang in [0,-1,-2,-3,-5,-8,-12,-18,-25]:
        hits=[]
        for kn,ks in kit.items():
            r=ks.rotate(piv,piv+V(1,0,0),ang)
            if ks is kit['A_lid'] and ang==-1: print('check dir: lid zmin', r.BoundingBox().zmin, 'was', lb.zmin)
            rb=r.BoundingBox()
            for on,o in obst.items():
                ob=o.BoundingBox()
                if rb.xmax<ob.xmin or ob.xmax<rb.xmin or rb.ymax<ob.ymin or ob.ymax<rb.ymin or rb.zmax<ob.zmin or ob.zmax<rb.zmin: continue
                v=vol(r,o)
                if ang==0: base0[(kn,on)]=v
                elif v-base0.get((kn,on),0)>0.05: hits.append((kn,on,round(v-base0.get((kn,on),0),2)))
        res['lid tilted %g deg about its bottom edge'%ang]=hits
        print(ang,hits,flush=True)
print(json.dumps(res,indent=1))
json.dump(res,open('v2/state/assembly_audit_%s.json'%mode,'w'),indent=1)
