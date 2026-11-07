"""Small FEA pipeline: STEP -> Gmsh (C3D10) -> CalculiX input -> ccx -> .frd -> von Mises, plots.
Runs in the FEA env (reports/rev11/audit/fea/.env). Units: mm, N, MPa."""
import os, re, subprocess
from pathlib import Path
import numpy as np
import gmsh

FEA = Path(__file__).resolve().parent
CCX = str(FEA / ".env" / "bin" / "ccx")

# ---------------- materials (sources/datasheet_facts.md) ----------------
ASA = dict(E=2379.0, nu=0.36, s_xy=43.8, s_z=32.0, s_inter=11.0, name="ASA (Polymaker PolyLite TDS V5.1; Prusament interlayer 11 MPa)")
HOT = dict(E=0.80, s=0.65)          # 60 C factors (ASSUMED from Stratasys ABS-M30 retention; ASA Tg lower)
AL6061 = dict(E=68900.0, nu=0.33, s_y=276.0, name="6061-T6 (ASM)")


def mesh_step(step, hmax, hmin=None, refine=(), out=None, order=2):
    """refine: list of (x, y, z, r_dist, h_local) points; size grows to hmax beyond r_dist."""
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("m")
    gmsh.model.occ.importShapes(str(step)); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", hmax)
    gmsh.option.setNumber("Mesh.MeshSizeMin", hmin or hmax / 6)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
    fields = []
    for i, (x, y, z, rd, hl) in enumerate(refine):
        f = gmsh.model.mesh.field.add("Ball")
        gmsh.model.mesh.field.setNumber(f, "XCenter", x); gmsh.model.mesh.field.setNumber(f, "YCenter", y)
        gmsh.model.mesh.field.setNumber(f, "ZCenter", z); gmsh.model.mesh.field.setNumber(f, "Radius", rd)
        gmsh.model.mesh.field.setNumber(f, "VIn", hl); gmsh.model.mesh.field.setNumber(f, "VOut", hmax)
        gmsh.model.mesh.field.setNumber(f, "Thickness", rd)
        fields.append(f)
    if fields:
        fm = gmsh.model.mesh.field.add("Min"); gmsh.model.mesh.field.setNumbers(fm, "FieldsList", fields)
        gmsh.model.mesh.field.setAsBackgroundMesh(fm)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(order)
    gmsh.model.mesh.optimize("HighOrder") if order == 2 else None
    tags, coords, _ = gmsh.model.mesh.getNodes()
    nodes = coords.reshape(-1, 3); nid = {int(t): i for i, t in enumerate(tags)}
    et, etags, enodes = gmsh.model.mesh.getElements(3)
    tet = None
    for t, en in zip(et, enodes):
        if t == 11:      # 10-node tet
            tet = np.array([nid[int(n)] for n in en]).reshape(-1, 10)
        elif t == 4 and order == 1:
            tet = np.array([nid[int(n)] for n in en]).reshape(-1, 4)
    st, stags, snodes = gmsh.model.mesh.getElements(2)
    tri = None
    for t, en in zip(st, snodes):
        if t == 9:
            tri = np.array([nid[int(n)] for n in en]).reshape(-1, 6)
        elif t == 2 and order == 1:
            tri = np.array([nid[int(n)] for n in en]).reshape(-1, 3)
    gmsh.finalize()
    return dict(nodes=nodes, tet=tet, tri=tri)


def surf_select(m, pred):
    """surface triangles whose centroid satisfies pred(c, n) (n = outward-ish normal from corner order)"""
    N, T = m["nodes"], m["tri"]
    a, b, c = N[T[:, 0]], N[T[:, 1]], N[T[:, 2]]
    cr = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(cr, axis=1); nrm = cr / (2 * ar[:, None] + 1e-30)
    cen = (a + b + c) / 3
    keep = np.array([pred(cen[i], nrm[i]) for i in range(len(T))])
    return np.where(keep)[0], ar, nrm


def nodal_force(m, tri_idx, total, direction=None, pressure_normal=False):
    """consistent tri6 loads (corner 0, mid-side area/3) for a total force spread by area; direction vector or normal."""
    N, T = m["nodes"], m["tri"]
    F = {}
    a, b, c = N[T[tri_idx, 0]], N[T[tri_idx, 1]], N[T[tri_idx, 2]]
    cr = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(cr, axis=1); nrm = cr / (2 * ar[:, None])
    A = ar.sum()
    for k, i in enumerate(tri_idx):
        vec = (nrm[k] if pressure_normal else np.asarray(direction, float) / np.linalg.norm(direction)) * total * ar[k] / A
        mids = T[i, 3:6] if T.shape[1] == 6 else T[i, :3]
        w = 1.0 / len(mids)
        for n in mids:
            F[n] = F.get(n, 0) + vec * w
    return F, A


def write_inp(path, m, mat, fixed=(), fixed_dofs=None, disp=(), forces=None, springs=()):
    """fixed: node indices fully fixed (or dofs in fixed_dofs: dict node->list of dofs); disp: (nodes, dof, value)."""
    N, E = m["nodes"], m["tet"]
    with open(path, "w") as f:
        f.write("*NODE\n")
        for i, p in enumerate(N):
            f.write(f"{i + 1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n")
        f.write("*ELEMENT,TYPE=C3D10,ELSET=EALL\n")
        for j, e in enumerate(E):
            # gmsh 10-node tet ordering -> ccx: gmsh nodes 0-3 corners, 4:(0,1) 5:(1,2) 6:(2,0) 7:(0,3) 8:(2,3) 9:(1,3)
            g = e; cc = [g[0], g[1], g[2], g[3], g[4], g[5], g[6], g[7], g[9], g[8]]
            f.write(f"{j + 1}," + ",".join(str(n + 1) for n in cc) + "\n")
        f.write(f"*MATERIAL,NAME=M\n*ELASTIC\n{mat['E']},{mat['nu']}\n*SOLID SECTION,ELSET=EALL,MATERIAL=M\n")
        f.write("*BOUNDARY\n")
        for n in fixed:
            f.write(f"{n + 1},1,3,0.\n")
        for n, dofs in (fixed_dofs or {}).items():
            for d in dofs:
                f.write(f"{n + 1},{d},{d},0.\n")
        f.write("*STEP\n*STATIC\n")
        if disp:
            f.write("*BOUNDARY\n")
            for nodes, dof, val in disp:
                for n in nodes:
                    f.write(f"{n + 1},{dof},{dof},{val}\n")
        if forces:
            f.write("*CLOAD\n")
            for n, v in forces.items():
                for d in range(3):
                    if abs(v[d]) > 1e-12:
                        f.write(f"{n + 1},{d + 1},{v[d]:.6e}\n")
        f.write("*NODE FILE\nU,RF\n*EL FILE\nS\n*END STEP\n")


def run(inp):
    inp = Path(inp)
    r = subprocess.run([CCX, "-i", inp.stem], cwd=inp.parent, capture_output=True, text=True,
                       env=dict(os.environ, OMP_NUM_THREADS="1"))
    if "Job finished" not in r.stdout:
        raise RuntimeError(r.stdout[-3000:] + r.stderr[-2000:])
    return read_frd(inp.with_suffix(".frd"))


def read_frd(path):
    """parse DISP, STRESS (nodal, extrapolated by ccx) and FORC blocks"""
    out, cur, rows = {}, None, []
    with open(path) as f:
        for line in f:
            if line.startswith(" -4"):
                cur = line.split()[1]; rows = []
            elif line.startswith(" -1") and cur:
                n = int(line[3:13]); vals = [float(line[13 + 12 * k:25 + 12 * k]) for k in range((len(line.rstrip()) - 13) // 12)]
                rows.append((n, vals))
            elif line.startswith(" -3") and cur:
                out[cur] = rows; cur = None
    res = {}
    for key, rows in out.items():
        n = max(r[0] for r in rows)
        arr = np.full((n, max(len(r[1]) for r in rows)), np.nan)
        for i, v in rows:
            arr[i - 1, :len(v)] = v
        res[key] = arr
    if "STRESS" in res:
        s = res["STRESS"]          # sxx syy szz sxy syz szx
        res["VM"] = np.sqrt(0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2 + (s[:, 2] - s[:, 0]) ** 2)
                            + 3 * (s[:, 3] ** 2 + s[:, 4] ** 2 + s[:, 5] ** 2))
    return res


def peak(res, m, exclude=None, frac=0.0):
    """peak von Mises, optionally excluding nodes (singular BC/load patches). Returns value, node index, location."""
    vm = res["VM"][:len(m["nodes"])].copy()
    if exclude is not None:
        vm[list(exclude)] = -1
    i = int(np.nanargmax(vm))
    return float(vm[i]), i, m["nodes"][i]


def plot(m, res, path, title, scale=None, mark=None, zarrow=(0, 0, 1), field="VM", clim=None, view=None):
    import pyvista as pv
    pv.OFF_SCREEN = True
    N, E = m["nodes"], m["tet"]
    cells = np.hstack([np.full((len(E), 1), 10), E]).ravel()
    grid = pv.UnstructuredGrid(cells, np.full(len(E), pv.CellType.QUADRATIC_TETRA), N.copy())
    grid.point_data[field] = res[field][:len(N)]
    U = res["DISP"][:len(N), :3]
    umax = float(np.nanmax(np.linalg.norm(U, axis=1)))
    pl = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(1600, 700))
    pl.subplot(0, 0)
    pl.add_mesh(grid, scalars=field, cmap="turbo", clim=clim, scalar_bar_args=dict(title=f"{field} MPa"))
    if mark is not None:
        pl.add_mesh(pv.Sphere(radius=max(grid.length * 0.012, 0.4), center=mark), color="magenta")
        pl.add_point_labels([mark], [f"peak {np.nanmax(res[field][:len(N)]):.2f}"], font_size=14)
    c = np.array(grid.center); L = grid.length * 0.15
    pl.add_arrows(c[None, :] - np.array(zarrow) * L * 0.0 + np.array([grid.length * 0.35, 0, 0]), np.array([zarrow]) * L, color="black")
    pl.add_text("black arrow = print Z (layer stacking)", position="lower_left", font_size=9)
    pl.add_text(title, font_size=10)
    if view: pl.view_vector(view)
    pl.subplot(0, 1)
    sc = scale or (0.05 * grid.length / max(umax, 1e-9))
    g2 = grid.copy(); g2.points = N + sc * U
    pl.add_mesh(grid, style="wireframe", color="grey", opacity=0.15)
    g2.point_data["|U| mm"] = np.linalg.norm(U, axis=1)
    pl.add_mesh(g2, scalars="|U| mm", cmap="viridis")
    pl.add_text(f"deformed x{sc:.0f} (max |U| {umax:.3f} mm)", font_size=10)
    if view: pl.view_vector(view)
    pl.link_views()
    pl.screenshot(str(path)); pl.close()
    return umax
