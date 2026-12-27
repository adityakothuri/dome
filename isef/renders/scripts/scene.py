import bpy,numpy as np,json,math,os,sys
from mathutils import Matrix,Vector,Euler
M='/home/claude/work/mesh/'
MAN=json.load(open('/mnt/user-data/uploads/dome/dome_cad/v2/out/step/kitF/manifest.json'))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.caustics_reflective=False; c.caustics_refractive=False
    c.use_adaptive_sampling=True; c.adaptive_threshold=0.03
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='8'
    return s
_m={}
def mat(name,col,rough=.5,metal=0,layers=0,coat=0,emit=0,alpha=1):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Alpha'].default_value=alpha
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    if layers:  # FDM layer lines along dish z (print direction), 0.16 mm pitch, plus fine grain
        tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sp.inputs[0])
        mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=2*math.pi/layers; nt.links.new(sp.outputs[2],mu.inputs[0])
        si=nt.nodes.new('ShaderNodeMath'); si.operation='SINE'; nt.links.new(mu.outputs[0],si.inputs[0])
        bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.02; bu.inputs['Strength'].default_value=.35; nt.links.new(si.outputs[0],bu.inputs['Height'])
        no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
        b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Distance'].default_value=.05; b2.inputs['Strength'].default_value=.12; nt.links.new(no.outputs[0],b2.inputs['Height']); nt.links.new(bu.outputs[0],b2.inputs['Normal'])
        nt.links.new(b2.outputs[0],b.inputs['Normal'])
    return m
def mats(layers=.16):
    asa=(.80,.80,.785)
    return dict(shell=mat('asa',asa,.55,layers=layers),wing=mat('asa',asa,.55),lid=mat('asa',asa,.55),plate=mat('asa',asa,.55),
      metal=mat('metal',(.62,.62,.64),.28,1),black=mat('blk',(.014,.014,.016),.42),gold=mat('gold',(.85,.55,.18),.25,1),
      white=mat('nylon',(.72,.70,.64),.5),grey=mat('grey',(.10,.10,.11),.5),gasket=mat('gasket',(.03,.03,.032),.8),
      blue=mat('pvc',(.012,.045,.30),.22,coat=.6),red=mat('red',(.42,.012,.010),.35),pcbblack=mat('pcb',(.055,.012,.16),.32,coat=.5),
      pcbgreen=mat('pcbpi',(.010,.10,.035),.35,coat=.4),glow=mat('glow',(.35,.12,1),.4,emit=3),dish=mat('dish',(.86,.86,.86),.38))
def obj(name,material,d=M):
    z=np.load(d+name+'.npz'); v,f=z['v'],z['f']
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start',np.arange(0,f.size,3)); me.polygons.foreach_set('loop_total',np.full(len(f),3))
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.update(); me.validate()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(material); return o
SKIP=('ref_cab_mc4_cable','ref_release','ref_standpart','ref_button_btn_leads','ref_m8_usb_strain')
def names():
    return [f[:-4] for f in sorted(os.listdir(M))]
def load(pred,mt,off=None,root=None):
    out=[]
    for n in names():
        if n.startswith(('pose_','stand')) or n=='Starlink_G4_Mini_Dish' or n.startswith(SKIP) or n=='A_lid_fit': continue
        if n in('stand',) or not pred(n): continue
        k=MAN.get(n,{}).get('material','metal'); o=obj(n,mt.get(k,mt['metal']))
        if root: o.parent=root
        if off: o.location=off(n) or (0,0,0)
        out.append(o)
    return out
# dish frame -> world: back of dish faces -Y, dish top is +Z
D2W=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
def empty(mtx):
    e=bpy.data.objects.new('root',None); bpy.context.scene.collection.objects.link(e); e.matrix_world=mtx; return e
def area(loc,tgt,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=col
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def light(tgt=(0,0,60),k=1):
    # one setup for the whole set: raking soft key from upper left, crisp cool rim, very low fill
    area((-1000,-800,1000),tgt,420,k*1.3e7,(1,.97,.93)); area((1000,500,500),tgt,160,k*1.5e7,(.86,.90,1),1100); area((-300,900,1000),tgt,500,k*5e6,(.9,.93,1)); area((500,-1700,500),tgt,700,k*5.5e6)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.72,.74,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.06
def floor(z=0):
    bpy.ops.mesh.primitive_plane_add(size=8000,location=(0,0,z)); o=bpy.context.object; o.is_shadow_catcher=True; return o
def cam(loc,tgt,lens=85,ortho=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=20000; o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    return o
def fit(objs,co,margin=1.06):
    """move camera along its axis and shift so objs fill the frame"""
    s=bpy.context.scene; bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view as w2c
    pts=[]
    for o in objs:
        if o.type!='MESH':continue
        v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)[::max(1,len(v)//900)]
        mw=o.matrix_world; pts+= [mw@Vector(p) for p in v.tolist()]
    for _ in range(12):
        bpy.context.view_layer.update()
        q=np.array([w2c(s,co,p)[:3] for p in pts]); lo,hi=q[:,:2].min(0),q[:,:2].max(0)
        r=max(hi-lo)*margin; ctr=(lo+hi)/2-.5; asp=s.render.resolution_y/s.render.resolution_x
        mx=max(1,asp); 
        co.data.shift_x+=ctr[0]*(1/mx if asp<=1 else 1/asp); co.data.shift_y+=ctr[1]*(asp if asp<=1 else 1)
        if co.data.type=='ORTHO': co.data.ortho_scale*=r
        else:
            dist=q[:,2].mean(); fw=co.matrix_world.to_quaternion()@Vector((0,0,-1)); co.location-=fw*dist*(r-1)
    bpy.context.view_layer.update(); return pts
def render(path,w,h,spp):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=spp; s.render.filepath=path
    bpy.ops.render.render(write_still=True)
def project(pts):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    s=bpy.context.scene; return [tuple(w2c(s,s.camera,Vector(p))) for p in pts]

def stand_open_plain(material):
    """unbranded stand moved to the open pose: rigid fit from the closed to the open solid of the CAD"""
    A=np.load(M+'stand.npz')['v'].astype('f8'); B=np.load(M+'pose_stand_open.npz')['v'].astype('f8')
    # hinge axis runs along x; the open pose is a rotation about it: solve angle and offset on bounding extremes
    best=None
    for d in (90,-90,100,110,-100,120,135):
        r=math.radians(d); R=np.array([[1,0,0],[0,math.cos(r),-math.sin(r)],[0,math.sin(r),math.cos(r)]]); C=A@R.T; t=(B.min(0)-C.min(0)); e=abs((C+t).max(0)-B.max(0)).sum()
        if best is None or e<best[0]: best=(e,R,t,d)
    print('stand pose fit err mm',best[0],'deg',best[3])
    o=obj('stand_plain',material); m=np.eye(4); m[:3,:3]=best[1]; m[:3,3]=best[2]; return o,Matrix(m.tolist())

WMOVE=lambda n,S: n.startswith('wing_'+S) or (n.startswith('ref_'+S+'_') and not any(k in n for k in('amag','dock_pod','mx_spring','mx_pins','mx_magnets','insert_','shoulder','lock_insert','mx_potting')))
WALL=('dock_pod','ref_mc4','ref_button','ref_m8','ref_vent','ref_grommet')
def group(n):
    for S in'LR':
        if WMOVE(n,S): return 'wlid'+S if ('_lid' in n) else ('wpack'+S if any(k in n for k in('lfh_pack','lfh_label','lfh_leads','fuse','ntc')) else 'w'+S)
    if n in('adapter','latch_plate') or n.startswith('ref_adapter'): return 'adapter'
    if n=='A_gasket': return 'gasket'
    if n=='A_lid' or n.startswith(('ref_screw_lid','ref_hinge_fixed','ref_screw_hinge','ref_desiccant')): return 'lid'
    if n=='A_base' or n.startswith(WALL) or n[:6] in('ref_L_','ref_R_'): return 'base'
    if n.startswith('cover'): return 'cover'
    if n.startswith(('ref_A0','ref_A1','ref_battery')): return 'packs'
    return 'core'
