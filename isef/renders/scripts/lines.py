"""Line drawings straight from the CAD: python lines.py <view> <width> <height> <out prefix>
Same scenes and cameras as views.py. Draws an edge where one part ends, where a face turns sharply, or where depth jumps.
Out: <prefix>_line.png (black lines, clear paper), <prefix>_solid.png (parts that print solid black), <prefix>_ink.png (parts that print in the second ink: packs)."""
import sys, os, json
W0 = '/home/claude/work/'
view, W, H, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
args = sys.argv[5:]; PRE, SZ = OUT, (W, H)
src = open(W0 + 'views.py').read(); cut = src.index('render(OUT,W,H,SPP)')
sys.argv = ['views.py', view, str(W), str(H), '1', OUT + '_x.png'] + args; sys.path.insert(0, W0)
exec(compile(src[:cut], 'views', 'exec'))
OUT = PRE; W, H = SZ
import numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
s = bpy.context.scene; c = s.cycles
c.use_denoising = False; c.use_adaptive_sampling = False; c.samples = 1; c.max_bounces = 0; c.filter_width = .01
s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.render.image_settings.color_depth = '16'; s.render.film_transparent = True
for l in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
if s.world: s.world.use_nodes = False; s.world.color = (0, 0, 0)
obs = [o for o in s.objects if o.type == 'MESH']
kind = {o.name: (o.data.materials[0].name if o.data.materials else '') for o in obs}
def shader(make):
    m = bpy.data.materials.new('pass'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); make(nt, e); return m
def normal(nt, e):
    g = nt.nodes.new('ShaderNodeNewGeometry'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (.5,) * 3; v.inputs[2].default_value = (.5,) * 3
    nt.links.new(g.outputs['True Normal'], v.inputs[0]); nt.links.new(v.outputs[0], e.inputs[0])
def ident(nt, e):
    g = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(g.outputs['Color'], e.inputs[0])
def depth(nt, e):
    g = nt.nodes.new('ShaderNodeCameraData'); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'DIVIDE'; m.inputs[1].default_value = 6000; nt.links.new(g.outputs['View Z Depth'], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0])
for i, o in enumerate(obs): o.color = ((i + 1) / 255, .5, 0, 1)
def shot(make, name):
    m = shader(make)
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(m)
    s.render.resolution_x, s.render.resolution_y = W, H; s.render.filepath = OUT + name; bpy.ops.render.render(write_still=True)
    import subprocess
    im = bpy.data.images.load(OUT + name); im.colorspace_settings.name = 'Non-Color'; a = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(a); os.remove(OUT + name); return a.reshape(H, W, 4)[::-1]
N, I, Z = shot(normal, '_n.png'), shot(ident, '_i.png'), shot(depth, '_z.png')
a = N[..., 3] > .5; n = N[..., :3] * 2 - 1; n[~a] = 0; ids = np.where(a, np.rint(I[..., 0] * 255), 0).astype('i2'); z = np.where(a, Z[..., 0] * 6000, 9999)
def diff(f):
    e = np.zeros((H, W), bool); e[:, 1:] |= f(slice(None), slice(1, None), slice(None), slice(None, -1)); e[1:] |= f(slice(1, None), slice(None), slice(None, -1), slice(None)); return e
part = diff(lambda a1, b1, a2, b2: ids[a1, b1] != ids[a2, b2]); bend = diff(lambda a1, b1, a2, b2: (n[a1, b1] * n[a2, b2]).sum(-1) < .86) & a
jump = diff(lambda a1, b1, a2, b2: np.abs(z[a1, b1] - z[a2, b2]) > 5) & ~part; edge = diff(lambda a1, b1, a2, b2: a[a1, b1] != a[a2, b2])
k = W / 4000
disc = lambda r: np.hypot(*np.mgrid[-int(r) - 1:int(r) + 2, -int(r) - 1:int(r) + 2]) <= r
fat = lambda m, r: nd.binary_dilation(m, disc(r * k)) if r * k >= .8 else m
line = fat(edge, 6) | fat(part | jump, 2.6) | fat(bend, 1.5)
names_ = {i + 1: o.name for i, o in enumerate(obs)}
pick = lambda f: np.isin(ids, [i for i, nm in names_.items() if f(nm, kind[nm])])
solid = pick(lambda nm, k_: k_ in ('blk', 'grey', 'gasket') and 'lfh' not in nm); ink = pick(lambda nm, k_: 'lfh_pack' in nm or 'battery' in nm); board = pick(lambda nm, k_: 'ref_board' in nm)
def save(m, name):
    im = np.zeros((H, W, 4), 'u1'); im[..., 3] = m * 255; Image.fromarray(im).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + name)
save(line, '_line.png'); save(solid, '_solid.png'); save(ink, '_ink.png'); save(a, '_paper.png'); save(board, '_board.png')
json.dump({k_: [round(float(q), 4) for q in v] for k_, v in info.items()}, open(OUT + '_at.json', 'w')); print('LINES', view, len(obs), line.mean().round(4))
