"""Shaded CAD views of Dome P1 for the hand-off PDF (reports/p1_doc/img/*.png). Flat-shaded B-rep tessellations in
VTK, not photoreal renders. Labels are drawn with PIL at the projected 3D anchor points.

Run after build_p1_cq.py:  .venv/bin/python scripts/render_p1_views.py [view ...]
"""
import sys
from pathlib import Path

import cadquery as cq
import vtk
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A  # noqa: E402
import layout_p1 as L  # noqa: E402
from assemble_p1 import contents  # noqa: E402
from audit_p1 import B_zones  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP = ROOT / "step"
IMG = ROOT / "reports" / "p1_doc" / "img"
W, H = 2000, 1400
PRINTED = (0.36, 0.38, 0.42)
PACK = (0.30, 0.42, 0.55)
LID = (0.45, 0.57, 0.70)
DISH = (0.86, 0.87, 0.88)
METAL = (0.72, 0.74, 0.77)
STAND_P = (0.30, 0.32, 0.36)
STAND_C = (0.85, 0.45, 0.12)
BLUE, GREEN, ORANGE, RED, YELLOW, PURPLE = (0.22, 0.47, 0.85), (0.2, 0.66, 0.33), (0.93, 0.55, 0.13), (0.85, 0.2, 0.2), (0.95, 0.8, 0.2), (0.6, 0.4, 0.8)
_cache = {}


def part(name):
    if name not in _cache:
        path = STEP / f"dome_p1_{name}.step" if (STEP / f"dome_p1_{name}.step").exists() else STEP / f"{name}.step"
        _cache[name] = cq.importers.importStep(str(path)).val()
    return _cache[name]


def dish():
    if "dish" not in _cache:
        _cache["dish"] = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    return _cache["dish"]


def polydata(shape, tol=0.15):
    verts, tris = shape.tessellate(tol, 0.2)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3)
        for i in t:
            cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(pd)
    n.SetFeatureAngle(35)
    n.SplittingOn()
    n.Update()
    return n.GetOutput()


class View:
    def __init__(self, w=W, h=H):
        self.r = vtk.vtkRenderer()
        self.r.SetBackground(1, 1, 1)
        self.win = vtk.vtkRenderWindow()
        self.win.SetOffScreenRendering(1)
        self.win.SetMultiSamples(8)
        self.win.AddRenderer(self.r)
        self.win.SetSize(w, h)
        self.w, self.h = w, h
        self.labels = []
        self.r.SetUseDepthPeeling(1)
        self.r.SetMaximumNumberOfPeels(20)
        self.win.SetAlphaBitPlanes(1)

    def add(self, shape, color, opacity=1.0, edges=True, tol=0.15):
        pd = polydata(shape, tol)
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(pd)
        a = vtk.vtkActor()
        a.SetMapper(m)
        p = a.GetProperty()
        p.SetColor(*color)
        p.SetOpacity(opacity)
        p.SetAmbient(0.35)
        p.SetDiffuse(0.75)
        p.SetSpecular(0.15)
        p.SetSpecularPower(20)
        self.r.AddActor(a)
        if edges and opacity > 0.5:
            fe = vtk.vtkFeatureEdges()
            fe.SetInputData(pd)
            fe.BoundaryEdgesOn()
            fe.FeatureEdgesOn()
            fe.SetFeatureAngle(35)
            fe.ManifoldEdgesOff()
            fe.NonManifoldEdgesOff()
            em = vtk.vtkPolyDataMapper()
            em.SetInputConnection(fe.GetOutputPort())
            em.ScalarVisibilityOff()
            em.SetResolveCoincidentTopologyToPolygonOffset()
            ea = vtk.vtkActor()
            ea.SetMapper(em)
            ea.GetProperty().SetColor(*(c * 0.45 for c in color))
            ea.GetProperty().SetLineWidth(1.2)
            self.r.AddActor(ea)
        return shape

    def label(self, text, p, side=None):
        self.labels.append((text, p, None))     # side follows the anchor's screen position, so leaders never cross the part

    def camera(self, focal, direction, up=(0, 0, 1), zoom=1.0, parallel=True):
        c = self.r.GetActiveCamera()
        c.SetFocalPoint(*focal)
        c.SetPosition(*(f + 1000 * d for f, d in zip(focal, direction)))
        c.SetViewUp(*up)
        if parallel:
            c.ParallelProjectionOn()
        self.r.ResetCamera()
        c.SetFocalPoint(*focal)
        c.Zoom(zoom)
        self.r.ResetCameraClippingRange()

    def to_screen(self, p):
        coord = vtk.vtkCoordinate()
        coord.SetCoordinateSystemToWorld()
        coord.SetValue(*p)
        x, y = coord.GetComputedDoubleDisplayValue(self.r)
        return x, self.h - y

    def save(self, name, margin=None):
        light = vtk.vtkLight()
        light.SetLightTypeToCameraLight()
        light.SetPosition(0.4, 0.7, 1)
        light.SetIntensity(0.55)
        self.r.AddLight(light)
        self.win.Render()
        f = vtk.vtkWindowToImageFilter()
        f.SetInput(self.win)
        f.Update()
        IMG.mkdir(parents=True, exist_ok=True)
        tmp = IMG / f"_{name}.png"
        wr = vtk.vtkPNGWriter()
        wr.SetFileName(str(tmp))
        wr.SetInputConnection(f.GetOutputPort())
        wr.Write()
        img = Image.open(tmp).convert("RGB")
        tmp.unlink()
        if self.labels:
            img = self._draw_labels(img, margin)
        img = trim(img)
        img.save(IMG / f"{name}.png")
        print("wrote", IMG / f"{name}.png", img.size)

    def _draw_labels(self, img, margin):
        pad = margin or 520
        big = Image.new("RGB", (img.width + 2 * pad, img.height), "white")
        big.paste(img, (pad, 0))
        d = ImageDraw.Draw(big)
        font = font_of(40)
        pts = [(t, self.to_screen(p), s) for t, p, s in self.labels]
        cx = self.w / 2
        for side in ("L", "R"):
            group = sorted([(t, (x + pad, y)) for t, (x, y), s in pts if (s or ("L" if x < cx else "R")) == side], key=lambda a: a[1][1])
            if not group:
                continue
            gap = 64
            ys = [g[1][1] for g in group]
            for i in range(1, len(ys)):
                ys[i] = max(ys[i], ys[i - 1] + gap)
            over = ys[-1] - (big.height - 40)
            if over > 0:
                ys = [y - over for y in ys]
                for i in range(len(ys) - 2, -1, -1):
                    ys[i] = min(ys[i], ys[i + 1] - gap)
            for (t, (ax, ay)), ly in zip(group, ys):
                tw = d.textlength(t, font=font)
                if side == "L":
                    lx = 30
                    ex = lx + tw + 14
                else:
                    lx = big.width - 30 - tw
                    ex = lx - 14
                d.line([(ex, ly), (ax, ay)], fill=(90, 90, 90), width=3)
                d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=(200, 40, 40))
                d.text((lx, ly - 20), t, fill=(20, 20, 20), font=font)
        return big


def font_of(size):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def trim(img, pad=24):
    from PIL import ImageChops
    bg = Image.new("RGB", img.size, "white")
    box = ImageChops.difference(img, bg).getbbox()
    if not box:
        return img
    x0, y0, x1, y1 = box
    return img.crop((max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad)))


def centre(s):
    c = s.BoundingBox().center
    return (c.x, c.y, c.z)


def mv(s, dx=0, dy=0, dz=0):
    return s.translate(cq.Vector(dx, dy, dz))


def to_d(s):
    return A.oriented(A.to_dish(s))


SYSTEM = [("a_shell", PRINTED), ("a_cover", PRINTED), ("adapter", PRINTED), ("heat_plate", METAL), ("well_cover", PRINTED),
          ("b_side_r", PACK), ("b_side_r_lid", LID), ("b_side_l", PACK), ("b_side_l_lid", LID), ("stand_bar", STAND_P), ("stand_panel", STAND_P)]


def ground(s, tilt=None):
    z0 = -9.5 - L.D
    return s.rotate(cq.Vector(0, L.Y_TAIL, z0), cq.Vector(1, L.Y_TAIL, z0), L.PROP_TILT if tilt is None else tilt).translate(cq.Vector(0, -L.Y_TAIL, -z0))


def kick_angles():
    """Side view of the system on its back panel at each checked setting, with the ground line (ground Z 0), and folded."""
    import build_p1_cq as BP
    for t in list(L.STAND["phi"]) + [None]:
        pl, hs = BP.stand_state(t)
        moving = [A.oriented(A.to_dish(pl))] + [A.oriented(A.to_dish(h)) for h in hs]
        v = View(1600, 1100)
        if t is None:      # folded: lies on the folded panel, dish face up
            z_low = min(s.BoundingBox().zmin for s in moving)
            place = lambda s: s.translate(cq.Vector(0, 0, -z_low))  # noqa: E731
        else:
            place = lambda s: ground(s, t)  # noqa: E731
        v.add(place(dish()), DISH, tol=0.4)
        for n, c in SYSTEM:
            if n == "stand_panel":
                continue
            v.add(place(part(n)), c)
        v.add(place(moving[0]), STAND_P)
        for s in moving[1:]:
            v.add(place(s), (0.12, 0.12, 0.14))
        floor = cq.Solid.makeBox(520, 900, 2, cq.Vector(-260, -450, -2.0))
        v.add(floor, (0.9, 0.92, 0.94), edges=False)
        v.camera((0, 0, 120), (1, 0, 0), up=(0, 0, 1), zoom=1.0)
        v.save(f"kick_{t:.0f}" if t is not None else "kick_0")


def hero():
    """The system standing on its kickstand plate (ground Z 0), seen from behind and to the side."""
    v = View()
    v.add(ground(dish()), DISH, tol=0.4)
    for n, c in SYSTEM:
        v.add(ground(part(n)), c)
    g = ground(part("a_shell"))
    v.camera(centre(g), (1.2, -1.0, 0.3), zoom=1.0)
    v.save("hero")
    return v


def front():
    v = View()
    v.add(ground(dish()), DISH, tol=0.4)
    for n, c in SYSTEM:
        v.add(ground(part(n)), c)
    v.camera(centre(ground(dish())), (-0.5, 1.0, 0.45), zoom=1.0)
    v.save("front")


def exploded():
    """Every part pulled apart along the way it is fitted, dish frame (sky face +z, A on the back at -z)."""
    v = View(1500, 2000)
    off = {"adapter": (0, 0, -60), "a_shell": (0, 0, -150), "well_cover": (0, 0, -90),
           "heat_plate": (0, 0, -260), "a_cover": (0, 0, -310),
           "b_side_r": (150, -60, -170), "b_side_r_lid": (150, -60, -95), "b_side_l": (-150, -60, -170), "b_side_l_lid": (-150, -60, -95),
           "stand_bar": (0, 40, -360), "stand_panel": (0, -20, -420)}
    names = {"adapter": "Dish adapter (latches into the Mini)", "a_shell": "A shell (main box)", "well_cover": "Well cover (Starlink cable glands)",
             "heat_plate": "Aluminium heat plate (cut, not printed)", "a_cover": "A cover (underside lid)",
             "b_side_r": "Side pack R", "b_side_r_lid": "Pack lid R (4 x M3, removable)", "b_side_l": "Side pack L", "b_side_l_lid": "Pack lid L (4 x M3, removable)",
             "stand_bar": "Hinge bar (2 friction hinges)", "stand_panel": "Back panel (kickstand)"}
    v.add(dish(), DISH, tol=0.4)
    v.label("Starlink Mini (bought)", (60, 100, 5), "R")
    for n, c in SYSTEM:
        s = v.add(mv(part(n), *off[n]), c)
        bb = s.BoundingBox()
        side = "L" if n.endswith("_l") or n.endswith("_l_lid") else "R"
        if n in ("adapter", "a_shell", "a_cover", "heat_plate"):
            side = "L"
        if n == "well_cover":
            side = "R"
        p = (bb.center.x, bb.center.y, bb.zmin if n.startswith("stand") or n == "a_cover" else bb.center.z)
        v.label(names[n], p, side)
    v.camera((0, -60, -190), (0.45, -1.0, -0.35), up=(0, 0, -1), zoom=1.05)
    v.save("exploded", margin=560)


def inside():
    """A with its cover off, seen from the underside: battery, Pi stack, PCB, heat plate and fuses as solids."""
    v = View()
    v.add(part("a_shell"), PRINTED, opacity=0.18, edges=False)
    v.add(part("heat_plate"), METAL, opacity=0.5, edges=False)
    z = B_zones()
    items = [("A brick", BLUE, "A's battery, 140 x 56 x 65 (bought brick)"), ("Pi stack", GREEN, "Raspberry Pi 5 + NVMe + Witty Pi"),
             ("PCB + 14 mm parts", ORANGE, "Custom power PCB (94 x 66)"), ("B-bus fuse block (2 x 10 A)", YELLOW, "2 x 10 A fuse block (side packs)"),
             ("inline 15 A battery fuse", RED, "15 A inline fuse (A's battery)"), ("sensor breakout (BME688 + SHTC3)", PURPLE, "Temp / humidity sensor")]
    for key, c, text in items:
        s = v.add(to_d(z[key]), c, opacity=0.95)
        bb = s.BoundingBox()
        v.label(text, (bb.center.x, bb.center.y, bb.zmin))
    for n, s, c in contents():
        if n.startswith("powerpole"):
            v.add(s, RED)
    bb = part("heat_plate").BoundingBox()
    v.label("Aluminium heat plate (in the cover)", (bb.xmax - 10, bb.ymin + 5, bb.zmin), "R")
    v.label("Powerpole sockets to the packs", (L.HOUSE_X0 + 8, L.Y_TAIL + 8, -9.5 - L.D + 20), "R")
    v.camera((0, -100, -60), (0.35, -0.55, -1.0), up=(0, 1, 0), zoom=1.05)
    v.save("inside")


def sliding():
    """Right pack half slid on along its dovetail; left pack home."""
    half = -(L.PACK_FRONT - L.Y_TAIL) / 2
    v = View()
    v.add(dish(), DISH, tol=0.4)
    for n, c in SYSTEM:
        if n.startswith("stand"):
            continue
        s = part(n)
        if n.startswith("b_side_r"):
            s = mv(s, 0, -half)
        v.add(s, c)
    for n, s, c in contents():
        if n.startswith("powerpole"):
            v.add(mv(s, 0, -half) if n == "powerpole_b_R" else s, RED)
    v.label("Pack slides on from behind (+y)", (L.X_OUT, L.Y_TAIL - half, -9.5 - L.D / 2), "R")
    v.label("Dovetail rail in A's side wall", (L.A_X, L.Y_TAIL + 30, -9.5 - 12), "R")
    v.label("Left pack fully home", (-L.X_OUT, -120, -9.5 - L.D / 2), "L")
    v.camera((0, -150, -50), (0.8, -1.2, -0.8), up=(0, 0, -1), zoom=1.0)
    v.save("sliding")


def corner():
    """Close-up of the right rear corner: Powerpole pair, connector block and the flush pack screw."""
    v = View(1800, 1400)
    v.add(part("a_shell"), PRINTED, opacity=0.35, edges=False)
    v.add(mv(part("b_side_r"), 0, -40), PACK)
    for n, s, c in contents():
        if n == "powerpole_a_R":
            v.add(s, RED)
        if n == "powerpole_b_R":
            v.add(mv(s, 0, -40), RED)
    v.label("Powerpole half in the pack's block", (L.CONN["x"], L.Y_TAIL - 40 + 10, -9.5 - L.D + L.CONN["n"]), "R")
    v.label("Powerpole half potted in A's corner", (L.CONN["x"], L.Y_TAIL + 30, -9.5 - L.D + L.CONN["n"]), "L")
    v.label("Flush M4 pack screw", (L.THUMB["x"], L.Y_TAIL - 40, -9.5 - L.D + L.THUMB["n"]), "R")
    v.camera((L.A_X + 20, L.Y_TAIL, -9.5 - L.D + 20), (0.6, -1.0, -0.6), up=(0, 0, 1), zoom=1.0)
    v.save("corner")


PRINT_CARDS = ["dome_p1_a_shell", "dome_p1_a_cover", "dome_p1_adapter", "dome_A_v41_release_key", "dome_p1_well_cover",
               "dome_p1_b_side_r", "dome_p1_b_side_r_lid", "dome_p1_stand_panel", "dome_p1_stand_bar"]


def cards():
    """Each printed part on its own, in its print orientation (as it sits on the bed)."""
    for stem in PRINT_CARDS:
        r = vtk.vtkSTLReader()
        r.SetFileName(str(ROOT / "stl" / "print" / f"{stem}.stl"))
        r.Update()
        v = View(1200, 900)
        n = vtk.vtkPolyDataNormals()
        n.SetInputData(r.GetOutput())
        n.SetFeatureAngle(35)
        n.Update()
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(n.GetOutput())
        a = vtk.vtkActor()
        a.SetMapper(m)
        a.GetProperty().SetColor(*PRINTED)
        a.GetProperty().SetAmbient(0.3)
        a.GetProperty().SetDiffuse(0.75)
        a.GetProperty().SetSpecular(0.15)
        v.r.AddActor(a)
        b = r.GetOutput().GetBounds()
        bed = vtk.vtkCubeSource()
        bed.SetBounds(b[0] - 12, b[1] + 12, b[2] - 12, b[3] + 12, -1.2, -0.05)
        bm = vtk.vtkPolyDataMapper()
        bm.SetInputConnection(bed.GetOutputPort())
        ba = vtk.vtkActor()
        ba.SetMapper(bm)
        ba.GetProperty().SetColor(0.85, 0.88, 0.92)
        v.r.AddActor(ba)
        v.camera(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2), (0.8, -1.2, 0.9), zoom=0.95)
        v.save(f"card_{stem.replace('dome_p1_', '').replace('dome_A_v41_', '').replace('_x2', '')}")


def plate_card():
    v = View(1200, 900)
    v.add(part("heat_plate"), METAL)
    s = part("heat_plate")
    v.camera(centre(s), (0.5, -0.9, -1.0), up=(0, 0, -1), zoom=0.95)
    v.save("card_heat_plate")


VIEWS = dict(kick=kick_angles, hero=hero, front=front, exploded=exploded, inside=inside, sliding=sliding, corner=corner, cards=cards, plate=plate_card)

if __name__ == "__main__":
    for k in sys.argv[1:] or VIEWS:
        VIEWS[k]()
