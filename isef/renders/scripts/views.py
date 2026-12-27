import sys; sys.path.insert(0,'/home/claude/work'); from scene import *
view,W,H,SPP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s=reset(); mt=mats(.16 if W>2500 else 0); s.render.resolution_x=W; s.render.resolution_y=H
info={}
def dish(root,off=None):
    o=obj('Starlink_G4_Mini_Dish',mt['dish']); o.parent=root
    if off:o.location=off
    return o
def stand(root,off=None):
    P=[obj('stand_plain',mt['lid'])]+[obj(n,mt['black'] if 'hinge' in n else mt['metal']) for n in names() if n.startswith('ref_standpart')]
    for o in P:
        o.parent=root
        if off:o.location=off
    return P
def anchors(P,tab):
    bpy.context.view_layer.update(); out={}
    for o in P:
        if o.name in tab:
            v=np.array([o.matrix_world@Vector(c) for c in o.bound_box]); out[o.name]=project([v.mean(0)])[0][:2]
    return out
if view=='hero':
    root=empty(Matrix.Rotation(math.radians(12),4,'X')@D2W)
    P=[dish(root)]+stand(root)+load(lambda n:not n.startswith('cover'),mt,off=lambda n:(-30,-58,-4) if WMOVE(n,'R') else None,root=root)
    light(k=.8); co=cam((820,-1200,60),(0,0,0),85); fit(P,co,1.05)
    info=anchors(P,('Starlink_G4_Mini_Dish','wing_R_base','wing_L_base','dock_pod_R','stand_plain','ref_mc4pos_mc4_body','A_base'))
elif view=='exploded':
    Z=dict(adapter=(0,0,-75),base=(0,0,-175),packs=(0,-35,-330),core=(0,0,-330),gasket=(0,0,-415),lid=(0,0,-480),
      wL=(120,0,-175),wR=(-120,0,-175),wpackL=(120,0,-330),wpackR=(-120,0,-330),wlidL=(120,0,-480),wlidR=(-120,0,-480))
    root=empty(D2W); P=[dish(root)]+stand(root,(0,0,-590))+load(lambda n:not n.startswith('cover') and not (n.startswith('ref_cab') and any(k in n for k in('leads','eth','pv_','button','am_socket','ntc'))),mt,off=lambda n:Z.get(group(n)),root=root)
    light((0,-250,0),1.15); co=cam((1500,-1150,620),(0,-280,-20),85); fit(P,co,1.03)
    info=anchors(P,('Starlink_G4_Mini_Dish','adapter','A_base','ref_A0_lfh_pack','ref_A1_lfh_pack','ref_board','ref_pi_board','A_gasket','A_lid','stand_plain','wing_R_base','ref_R_lfh_pack','wing_R_lid','dock_pod_R','wing_L_base'))
elif view=='inside':
    root=empty(D2W); P=[dish(root)]+load(lambda n:not n.startswith('cover') and group(n) not in('lid','gasket','wlidL','wlidR') ,mt,root=root)
    light(k=1.1); co=cam((0,-2500,-40),(0,0,-40),85,ortho=460); fit(P,co,1.02)
    info=anchors(P,[n for n in names()]+['Starlink_G4_Mini_Dish'])
elif view.startswith('mod'):
    k=int(view[3]); root=empty(D2W)
    def ok(n):
        if n=='cover_L' : return k<2
        if n=='cover_R' : return k<1
        if WMOVE(n,'L') : return k>=2
        if WMOVE(n,'R') : return k>=1
        return True
    P=[dish(root)]+stand(root)+load(ok,mt,root=root); light(); co=cam((560,-1300,300),(0,0,-20),85); co.location=Vector(co.location)*1.55
    bpy.context.view_layer.update()
elif view=='dock':
    root=empty(D2W); P=[dish(root)]+stand(root)+load(lambda n:not n.startswith('cover'),mt,off=lambda n:(-92,-60,0) if WMOVE(n,'R') else None,root=root)
    light(k=.8); area((500,-700,-900),(122,-54,-130),400,3e6); T=Vector((165,-55,-118)); co=cam((560,-760,-480),T,100); co.location=T+(co.location-T)*.95; bpy.context.view_layer.update(); info=anchors(P,('dock_pod_R','wing_R_base'))
elif view=='hist':
    n=sys.argv[6]; root=empty(D2W); c=mat('clay',(.62,.60,.66),.6); o=obj(n,c,'/home/claude/work/hist/'); o.parent=root; P=[o]
    if 'v50' in n: root.matrix_world=Matrix.Translation((0,0,-150))@Matrix.Rotation(math.radians(-20),4,'X')@D2W@Matrix.Rotation(math.pi,4,'X')@Matrix.Translation((0,-150,0)) if len(sys.argv)>7 else root.matrix_world
    if 'v42' in n or 'rev14' in n: P.append(dish(root))
    light(); co=cam((620,-1250,330),(0,0,-20),85); co.location=Vector(co.location)*1.45
elif view=='section':
    import trimesh
    X=float(sys.argv[6]); root=empty(D2W); P=[]
    CC=dict(shell=(.50,.50,.49),wing=(.5,.5,.49),lid=(.5,.5,.49),plate=(.5,.5,.49))
    for n in ['Starlink_G4_Mini_Dish','stand_plain']+[n for n in names() if not n.startswith(('pose_','stand','cover','ref_standpart','ref_release','ref_cab_mc4','A_lid_fit','ref_screw_brd')) and n!='Starlink_G4_Mini_Dish']:
        z=np.load(M+n+'.npz'); k='dish' if n.startswith('Star') else('lid' if n=='stand_plain' else MAN.get(n,{}).get('material','metal'))
        if z['v'][:,0].max()<X: continue
        tm=trimesh.Trimesh(z['v'],z['f'],process=True); tm.merge_vertices(digits_vertex=3)
        # keep the +x half
        o=obj(n,mt.get(k,mt['metal'])); o.parent=root; P.append(o)
        if z['v'][:,0].min()<X:
            bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
            import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(X,0,0),plane_no=(1,0,0),clear_inner=True); bm.to_mesh(o.data); bm.free()
            sec=tm.section(plane_origin=(X,0,0),plane_normal=(1,0,0))
            if sec is None: continue
            try:
                pl,T=sec.to_2D(); 
            except Exception as e: print('sec',n,e); continue
            for poly in pl.polygons_full:
                try: v2,f2=trimesh.creation.triangulate_polygon(poly,engine='earcut')
                except Exception as e: print('tri',n,e); continue
                v3=trimesh.transform_points(np.c_[v2,np.zeros(len(v2))],T); v3[:,0]-=.02
                me=bpy.data.meshes.new('cap'); me.from_pydata(v3.tolist(),[],f2.tolist()); c=bpy.data.objects.new('cap_'+n,me); bpy.context.scene.collection.objects.link(c); c.parent=root
                col=dict(blue=(.03,.09,.45),pcbblack=(.18,.04,.5),pcbgreen=(.02,.2,.06),dish=(.66,.66,.68),metal=(.5,.5,.52),gasket=(.02,.02,.02),black=(.03,.03,.03)).get(k,CC.get(k,(.4,.4,.4)))
                me.materials.append(mat('cap'+k,col,.8)); P.append(c)
    light(k=1); area((1500,-200,300),(0,0,0),800,1.2e7)
    co=cam((2500,0,0),(0,0,-20),85,ortho=420); fit(P,co,1.03)
render(OUT,W,H,SPP)
json.dump({k:[round(float(a),4) for a in v] for k,v in info.items()},open(OUT.replace('.png','.json'),'w'))
