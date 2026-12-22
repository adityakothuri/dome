"""Cycles pictures of the Dome v2 kit. Run: blender -b -P v2/scripts/kit_blender.py -- [shot names] [--samples N]
Reads v2/out/mesh/*.stl (kit_mesh.py) and v2/out/step/kit/manifest.json, writes v2/out/render/kit_<shot>.png.
Frame: true dish frame in metres; the back of the dish faces -z, so pictures are taken from -z with +y up
(left and right are as you see them standing behind the dish). These are renders of the CAD model, not photos of a build.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

V2 = Path(__file__).resolve().parents[1]
import os
NAME = os.environ.get("KIT", "kit")
MESH, OUT = V2 / "out" / ("mesh" if NAME == "kit" else f"mesh_{NAME}"), V2 / "out" / "render"
OUT.mkdir(exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 96
WANT = [a for a in argv if not a.startswith("--") and not a.replace(".", "").isdigit()]
man = json.loads((V2 / "out" / "step" / NAME / "manifest.json").read_text())

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = "GPU"
except Exception as e:                                   # noqa: BLE001
    print("GPU not set:", e)
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
SCALE = float(argv[argv.index("--scale") + 1]) if "--scale" in argv else 1.0
sc.render.resolution_x, sc.render.resolution_y = int(2400 * SCALE), int(1600 * SCALE)
try:
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "Medium High Contrast"
except Exception as e:                                   # noqa: BLE001
    print("view:", e)


def mat(name, color, rough=0.5, metal=0.0, emit=None, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 6.0
    return m


M = dict(shell=mat("graphite", (0.022, 0.024, 0.028), 0.48), wing=mat("titanium grey", (0.13, 0.135, 0.145), 0.40),
         lid=mat("black anodised", (0.012, 0.013, 0.015), 0.30, 0.0, coat=0.15), engrave=mat("engraved", (0.55, 0.56, 0.58), 0.45, 0.6),
         gasket=mat("silicone", (0.75, 0.16, 0.06), 0.6), plate=mat("plate", (0.05, 0.05, 0.055), 0.5),
         pcbgreen=mat("pcb green", (0.01, 0.16, 0.06), 0.3, coat=0.4), pcbblack=mat("pcb black", (0.008, 0.01, 0.012), 0.28, coat=0.5),
         metal=mat("steel", (0.42, 0.43, 0.45), 0.4, 1.0), screw=mat("black oxide", (0.05, 0.05, 0.055), 0.45, 1.0), black=mat("black plastic", (0.012, 0.012, 0.014), 0.42),
         gold=mat("gold", (0.9, 0.62, 0.18), 0.25, 1.0), blue=mat("shrink wrap", (0.012, 0.09, 0.42), 0.3, coat=0.3),
         alu=mat("aluminium", (0.78, 0.79, 0.8), 0.32, 1.0), white=mat("white", (0.62, 0.62, 0.58), 0.5),
         grey=mat("ferrite", (0.09, 0.09, 0.10), 0.55), glow=mat("light ring", (0.3, 0.7, 1.0), 0.3, emit=(0.25, 0.65, 1.0)),
         dish=mat("dish", (0.70, 0.70, 0.69), 0.4), red=mat("red lead", (0.55, 0.02, 0.02), 0.45), pad=mat("gap pad", (0.55, 0.30, 0.38), 0.7))

if os.environ.get("WING_BLACK"):                          # Adi, 6 Dec: B packs (wings) in the same black as A
    M["wing"] = mat("wing black", (0.020, 0.022, 0.026), 0.46)
WHITE = bool(os.environ.get("WHITE_ASA"))                # Adi, 19 Dec: printing in WHITE ASA: every printed part white, the A lid too (it is printed, not aluminium)
if WHITE:
    _wa = mat("white ASA", (0.80, 0.80, 0.78), 0.62)
    M["shell"] = M["wing"] = M["plate"] = _wa
    if NAME == "kitF" and not os.environ.get("LID_ALU"):
        M["lid"] = _wa
    M["engrave"] = mat("engraved white ASA", (0.50, 0.50, 0.49), 0.7)
if os.environ.get("LID_WHITE"):                          # the aluminium lid powder-coated white instead of black anodised
    M["lid"] = mat("white powder coat", (0.82, 0.82, 0.80), 0.45)
TAG = os.environ.get("TAG", "")
objs = {}
for f in sorted(MESH.glob("*.stl")) + ([V2 / "out" / "mesh" / "dish.stl"] if NAME != "kit" else []):
    bpy.ops.wm.stl_import(filepath=str(f), global_scale=0.001)
    o = bpy.context.selected_objects[0]
    o.name = f.stem
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6)
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        mod = o.modifiers.new("smooth", "NODES")
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
    except Exception:                                    # noqa: BLE001
        pass
    key = "dish" if f.stem == "dish" else "screw" if "screw" in f.stem else man[f.stem]["material"]
    if WHITE and f.stem in ("stand", "pose_stand_open"):                 # the kickstand is printed, not anodised
        key = "shell"
    o.data.materials.append(M[key])
    objs[f.stem] = o
# engraved logo and panel: faces facing out (dish frame -z), sorted by depth below the part's outermost face.
# Kickstand: hinge heads are its outermost faces (4 mm above the plate), panel floor 0.8 below the plate, logo floor 0.6 below that.
FIN = {"A_lid": [((0.0001, 0.0006), "engrave")], "stand": [((0.0046, 0.0050), "wing"), ((0.0052, 0.0056), "engrave")]}
for nm, bands in FIN.items():
    ob = objs.get(nm)
    if not ob:
        continue
    mats = []
    for _, key in bands:
        if M[key] not in mats:
            mats.append(M[key])
    for m_ in mats:
        ob.data.materials.append(m_)
    zmin = min(v.co.z for v in ob.data.vertices)
    n = 0
    for p in ob.data.polygons:
        if p.normal.z < -0.9:
            dz = p.center.z - zmin
            for (lo, hi), key in bands:
                if lo < dz < hi:
                    p.material_index = 1 + mats.index(M[key]); n += 1
    print("finish faces", nm, n)

# port labels engraved 0.5 deep in A's side walls (flat kit, 17 Dec): shown paint-filled so they read in the pictures
ob = objs.get("A_base")
if ob and NAME == "kitF":
    ob.data.materials.append(M["engrave"])
    xw = max(abs(v.co.x) for v in ob.data.vertices if -0.03 < v.co.y < 0.03) if False else 0.1158
    n = 0
    for p in ob.data.polygons:
        if abs(p.normal.x) > 0.9 and abs(abs(p.center.x) - (xw - 0.0005)) < 0.00008 and -0.045 < p.center.y < 0.03:
            p.material_index = len(ob.data.materials) - 1; n += 1
    print("label faces", n)

# backdrop and lights
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0.06))
bd = bpy.context.object
bd.data.materials.append(mat("backdrop", (0.16, 0.17, 0.19), 0.7))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.10


def light(loc, power, size, look=(0, -0.08, -0.03)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.data.energy, l.data.size = power, size
    l.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return l


light((0.7, 0.55, -0.75), 11, 1.0)
light((-0.9, 0.1, -0.5), 4, 1.4)
light((0.0, -0.8, -0.35), 2.5, 1.0)
bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
home = {k: o.location.copy() for k, o in objs.items()}


def group(k):
    n = k[4:] if k.startswith("ref_") else k
    if k.startswith("pose_"):
        return "pose"
    if k.startswith("cover_"):
        return "cover"
    if k == "stand" or n.startswith("standpart"):
        return "stand"
    if k in ("catch", "catch_clip") or n.startswith(("L_catch", "L_mx_dock_gasket")):
        return "wingL"
    if k in ("catch_R", "catch_clip_R") or n.startswith(("R_catch", "R_mx_dock_gasket")):
        return "wingR"
    if k.startswith("wing_L") or n.startswith(("L_mx_target", "L_mx_pads", "L_lfh")):
        return "wingL"
    if k.startswith("wing_R") or n.startswith(("R_mx_target", "R_mx_pads", "R_lfh")):
        return "wingR"
    if k == "A_lid" or n.startswith(("screw_lid", "pedestal", "pi_post", "heatblock", "heatpad")):   # heat blocks / pads are bonded under the lid
        return "lid"
    if n.startswith("screw_tab"):
        return "tabscrew"
    if k == "A_gasket":
        return "gasket"
    if k.endswith("_lid"):
        return "winglid"
    return "A"


def shot(name, eye, look, lens=60, hide=(), move=None, ortho=None, show=()):
    if WANT and name not in WANT:
        return
    for k, o in objs.items():
        g = group(k)
        o.hide_render = g in hide or k in hide or (k.endswith("_lid") and k.startswith("wing") and "winglid" in hide) or (g == "pose" and "pose" not in show) or (g == "cover" and "cover" not in show)
        off = Vector((0, 0, 0))
        for gg, v in (move or {}).items():
            if g == gg or k == gg or (gg == "winglid" and k.startswith("wing") and k.endswith("_lid")):
                off += Vector(v) * 0.001
        o.location = home[k] + off
    cam.location = Vector(eye)
    f = (Vector(look) - Vector(eye)).normalized()
    r = f.cross(Vector((0, 1, 0))).normalized()          # dish's top edge up; from behind the dish +x is on the left
    u = r.cross(f)
    from mathutils import Matrix
    cam.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens
    cam.data.clip_start, cam.data.clip_end = 0.01, 20
    sc.render.filepath = str(OUT / f"{NAME}{TAG}_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("wrote", sc.render.filepath)


C = (0, -0.085, -0.03)
shot("1_hero", (-0.62, -0.30, -0.98), C, 85)
shot("2_back", (0, -0.075, -1.5), (0, -0.075, -0.03), 105)
shot("3_open", (-0.44, -0.34, -0.88), (0, -0.075, -0.03), 75, hide=("lid", "winglid", "tabscrew", "gasket", "stand"))
shot("4_exploded", (-0.55, -0.50, -0.80), (0, -0.09, -0.07), 62, move=dict(wingL=(55, 0, 0), wingR=(-55, 0, 0), lid=(0, 0, -75), gasket=(0, 0, -40), tabscrew=(0, 0, -95), winglid=(0, 0, 0), stand=(0, 0, -120)))
shot("5_ports_left", (0.42, -0.02, -0.22), (0.10, -0.02, -0.04), 85)
shot("6_ports_right", (-0.42, -0.02, -0.22), (-0.10, -0.02, -0.04), 85)
shot("7_dock", (0.36, -0.30, -0.36), (0.12, -0.07, -0.03), 85, move=dict(wingL=(60, 0, 0)))
shot("8_side", (1.2, -0.05, -0.02), (0, -0.05, -0.02), 120, ortho=0.36)
shot("9_inside_top", (0, -0.075, -1.3), (0, -0.075, 0), 92, hide=("lid", "winglid", "tabscrew", "gasket", "stand"))
shot("12_A_alone", (-0.55, -0.50, -0.95), C, 85, hide=("wingL", "wingR"), show=("cover",))
shot("13_A_alone_stand", (-0.75, -0.20, -0.75), (0, -0.05, -0.12), 70, hide=("stand", "wingL", "wingR"), show=("pose",))
shot("14_A_alone_side", (-0.80, -0.05, -0.30), (0, -0.07, -0.03), 85, hide=("wingL", "wingR"), show=("cover",))
shot("15_A_alone_left", (0.80, 0.02, -0.30), (0.10, -0.03, -0.03), 85, hide=("wingL", "wingR"), show=("cover",))
shot("10_stand_open", (-0.75, -0.20, -0.75), (0, -0.05, -0.12), 70, hide=("stand",), show=("pose",))
shot("16_wing_mount", (0.46, -0.40, -0.36), (0.125, -0.12, -0.035), 55, move=dict(wingL=(70, -12, 0)))
shot("17_wing_mount_side", (0.60, -0.10, -0.03), (0.12, -0.12, -0.03), 75, move=dict(wingL=(70, -12, 0)))
shot("11_cables", (-0.10, -0.38, -0.62), (0, -0.07, -0.03), 85, hide=("lid", "winglid", "tabscrew", "gasket", "stand"))

if NAME == "kitF":     # flat kit (17 Dec 2026): what the stepped kit's shots do not show
    shot("18_wing_inside", (0.50, -0.36, -0.62), (0.165, -0.12, -0.05), 80, hide=("winglid",))
    shot("21_slide_on", (0.62, -0.42, -0.55), (0.10, -0.11, -0.04), 62, move=dict(wingL=(0, -40, 0)))
    shot("22_A_inside_close", (-0.16, -0.36, -0.50), (-0.02, -0.05, -0.04), 70, hide=("lid", "winglid", "tabscrew", "gasket", "stand"))
    # seen from the dish side (the dish hidden): the backdrop goes behind the kit and two lights come round to this side
    bd.location = (0, 0, -0.16)
    light((0.6, -0.5, 0.9), 11, 1.0); light((-0.8, 0.2, 0.6), 5, 1.4); light((0.0, -0.9, 0.3), 3, 1.0)
    shot("19_underside", (0.42, -0.52, 0.62), (0, -0.08, -0.05), 70, hide=("dish",))
    shot("20_adapter_exploded", (0.50, -0.55, 0.50), (0, -0.08, 0.0), 60, hide=("dish",), move=dict(adapter=(0, 0, 40), latch_plate=(0, 0, 70), ref_release_key=(0, -60, 70)))
