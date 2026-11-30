"""Shaded pictures of the preliminary trapezoid slab (VTK, off screen). Called by prelim_trap.py.
Shapes come in d space and are converted to the true dish frame for the pictures, so left and right are as in real life."""
import cadquery as cq
import vtk

COL = dict(base=(0.86, 0.86, 0.84), lid=(0.20, 0.21, 0.23), battery=(0.23, 0.44, 0.71), plugs=(0.15, 0.15, 0.15),
           pi=(0.18, 0.55, 0.34), board=(0.42, 0.25, 0.63), dish=(0.97, 0.97, 0.97))
SUB = dict(pi_sockets=(0.75, 0.75, 0.78), pi_header=(0.1, 0.1, 0.1), pi_standoffs=(0.8, 0.65, 0.2), pi_ssd=(0.1, 0.1, 0.1), pi_soc=(0.7, 0.7, 0.72),
           board_connectors=(0.95, 0.95, 0.9), board_caps=(0.75, 0.75, 0.78), board_inductors=(0.3, 0.3, 0.3), pi_plug_room=None)


def polydata(shape, tol):
    verts, tris = shape.tessellate(tol, 0.3)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3)
        for i in t:
            cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(35); n.SplittingOn(); n.Update()
    return n.GetOutput()


def actor(pd, color, opacity=1.0, edges=True):
    out = []
    m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
    a = vtk.vtkActor(); a.SetMapper(m)
    p = a.GetProperty(); p.SetColor(*color); p.SetOpacity(opacity); p.SetAmbient(0.35); p.SetDiffuse(0.7); p.SetSpecular(0.05)
    out.append(a)
    if edges:
        fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOn(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(35)
        fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff(); fe.ColoringOff(); fe.Update()
        em = vtk.vtkPolyDataMapper(); em.SetInputData(fe.GetOutput())
        ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.12, 0.12, 0.12); ea.GetProperty().SetLineWidth(1.2)
        out.append(ea)
    return out


def shot(actors, path, direction, up, focal=(0, -80, 10), zoom=1.0, size=(1500, 1100)):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetSize(*size); win.AddRenderer(r); win.SetMultiSamples(8)
    for a in actors:
        r.AddActor(a)
    c = r.GetActiveCamera(); c.ParallelProjectionOn()
    c.SetFocalPoint(*focal); c.SetPosition(*(f + 1000 * d for f, d in zip(focal, direction))); c.SetViewUp(*up)
    r.ResetCamera(); c.Zoom(zoom); r.ResetCameraClippingRange()
    light = vtk.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(-0.4, 0.6, 1); light.SetIntensity(0.55); r.AddLight(light)
    win.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.Update()
    w = vtk.vtkPNGWriter(); w.SetFileName(str(path)); w.SetInputConnection(f.GetOutputPort()); w.Write()
    print(path)


def render(shapes, dish, out, top, prefix="prelim_trap"):
    """shapes: name -> solid in d space. Pictures are in d space too (dish converted), d up = looking at the back of the dish."""
    acts = {}
    for k, s in shapes.items():
        col = SUB.get(k, COL.get(k.split("_")[0], (0.6, 0.6, 0.6)))
        if col is None:
            continue
        acts[k] = actor(polydata(s.mirror("XY").translate(cq.Vector(0, 0, -6.46)), 0.12), col)   # true dish frame, so left and right are as in real life
    if dish is not None:
        acts["dish"] = actor(polydata(dish, 0.6), COL["dish"], edges=False)
    flat = lambda names: [a for n in names for a in acts[n]]
    inside = [n for n in acts if not n.startswith("lid")]
    closed = [n for n in acts if n in ("base", "dish") or n.startswith(("lid", "bshell", "port", "lead", "dock_latch", "dock_rim", "bslider", "bleds"))]
    # 1 straight on from behind, lid off (x to the left as in real life: looking along -d, y up)
    shot(flat(inside), out / (prefix + "_1_back_open.png"), (0, 0, -1), (0, 1, 0), focal=(0, 0, -16), zoom=1.0)
    # 2 three-quarter from behind and below, lid off
    shot(flat(inside), out / (prefix + "_2_iso_open.png"), (0.45, -0.75, -0.7), (0, 0, -1), focal=(0, -60, -16), zoom=1.15)
    # 3 same, lid on
    shot(flat(closed), out / (prefix + "_3_iso_closed.png"), (0.45, -0.75, -0.7), (0, 0, -1), focal=(0, -60, -16), zoom=1.15)
    # 4 side view: thickness against the dish
    shot(flat(closed), out / (prefix + "_4_side.png"), (1, 0, 0), (0, 0, -1), focal=(0, 0, -16), zoom=1.0, size=(1500, 700))
    # 5 close on the inside without the dish
    shot(flat([n for n in inside if n != "dish"]), out / (prefix + "_5_inside.png"), (0.25, -0.55, -0.8), (0, 0, -1), focal=(0, -100, -26), zoom=1.0)


def extra_shots(shapes, dish, out, prefix):
    """Two more closed views for the port models: from the real right-hand side and from below."""
    acts = {}
    for k, s in shapes.items():
        col = SUB.get(k, COL.get(k.split("_")[0], (0.6, 0.6, 0.6)))
        if col is None or k.startswith(("pi_", "board", "battery")):
            continue
        acts[k] = actor(polydata(s.mirror("XY").translate(cq.Vector(0, 0, -6.46)), 0.12), col)
    if dish is not None:
        acts["dish"] = actor(polydata(dish, 0.6), COL["dish"], edges=False)
    flat = [a for v in acts.values() for a in v]
    shot(flat, out / (prefix + "_6_right_closed.png"), (-0.75, -0.55, -0.6), (0, 0, -1), focal=(0, -110, -26), zoom=1.5)
    shot(flat, out / (prefix + "_7_left_closed.png"), (0.75, -0.55, -0.6), (0, 0, -1), focal=(0, -110, -26), zoom=1.5)
    shot(flat, out / (prefix + "_8_back_closed.png"), (0, 0, -1), (0, 1, 0), focal=(0, -60, -16), zoom=1.3)
