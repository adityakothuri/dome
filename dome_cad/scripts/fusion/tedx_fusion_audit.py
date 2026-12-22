"""Runs INSIDE Fusion through the Fusion MCP (scripts/fusion/fmcp.py): audits the open TEDx assembly with Fusion's own tools.
  1. adds the electronics and batteries from tedx/layout.json as bodies in an 'Internals' component (once)
  2. body health: every body solid, volume, bounding box
  3. Fusion interference analysis of every body against every other, with the kickstand at 0 / 90 / 110 / 135 deg
  4. Fusion minimum-distance measurements of the designed gaps
Prints one JSON object."""
import adsk.core, adsk.fusion, json, math, traceback

LAYOUT = "/Users/sandhyakothuri/dome/dome_cad/tedx/layout.json"
A_PARTS = ["pi_stack", "pack_AR", "pack_AL", "fuse_F1", "fuse_F2", "fuse_F5", "fuse_F6", "wago_bus", "relay_3click", "bme688"]
B_PARTS = ["pack_B", "fuse_B", "pp_B"]
ANGLES = __ANGLES__


def all_bodies(occ, out):
    for i in range(occ.bRepBodies.count):
        out.append(occ.bRepBodies.item(i))
    for i in range(occ.childOccurrences.count):
        all_bodies(occ.childOccurrences.item(i), out)
    return out


def label(b):
    o = b.assemblyContext
    names = []
    while o:
        names.append(o.component.name)
        o = o.assemblyContext
    top = names[-1] if names else "root"
    sub = names[0] if len(names) > 1 else ""
    return (top.split(" (")[0] + ("/" + sub if sub and not sub.startswith("Open CASCADE") else "") + (":" + b.name if top == "Internals" else ""))


def run(_context: str):
    app = adsk.core.Application.get()
    R = {}
    try:
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        occ = {root.occurrences.item(i).component.name: root.occurrences.item(i) for i in range(root.occurrences.count)}
        L = json.load(open(LAYOUT))
        if "Internals" not in occ:
            io = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            io.component.name = "Internals"
            io.isGroundToParent = True
            comp = io.component
            tb = adsk.fusion.TemporaryBRepManager.get()
            bf = comp.features.baseFeatures.add()
            bf.startEdit()

            def add(name, bx, mirror=False):
                x0, x1 = (bx[0], bx[1]) if not mirror else (-bx[1], -bx[0])
                z1, z0 = -6.46 - bx[4], -6.46 - bx[5]
                c = adsk.core.Point3D.create((x0 + x1) / 20, (bx[2] + bx[3]) / 20, (z0 + z1) / 20)
                obb = adsk.core.OrientedBoundingBox3D.create(c, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                                                             (x1 - x0) / 10, (bx[3] - bx[2]) / 10, (z1 - z0) / 10)
                b = comp.bRepBodies.add(tb.createBox(obb), bf)
                b.name = name
            for k in A_PARTS:
                add(k, L["A"][k]["box"])
            for k in B_PARTS:
                add(k + "_R", L["B"][k]["box"])
                add(k + "_L", L["B"][k]["box"], True)
            bf.finishEdit()
            occ["Internals"] = io
        kocc = [o for n, o in occ.items() if n.startswith("Kickstand")][0]
        bodies = []
        for o in occ.values():
            all_bodies(o, bodies)
        R["bodies"] = []
        for b in bodies:
            bb = b.boundingBox
            R["bodies"].append(dict(name=label(b), solid=b.isSolid, faces=b.faces.count, volume_cm3=round(b.volume, 2),
                                    size_mm=[round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1), round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)]))
        j = root.asBuiltJoints.item(0)
        m = adsk.fusion.RevoluteJointMotion.cast(j.jointMotion)
        R["interference"] = {}
        for ang in ANGLES:
            m.rotationValue = math.radians(ang)
            coll = adsk.core.ObjectCollection.create()
            for b in bodies:
                coll.add(b)
            inp = des.createInterferenceInput(coll)
            inp.areCoincidentFacesIncluded = False
            res = des.analyzeInterference(inp)
            hits = []
            for i in range(res.count if res else 0):
                r = res.item(i)
                v = r.interferenceBody.volume * 1000 if r.interferenceBody else 0
                bb = r.interferenceBody.boundingBox
                hits.append(dict(a=label(r.entityOne), b=label(r.entityTwo), mm3=round(v, 2),
                                 at_mm=[round(bb.minPoint.x * 10, 1), round(bb.maxPoint.x * 10, 1), round(bb.minPoint.y * 10, 1), round(bb.maxPoint.y * 10, 1),
                                        round(-6.46 - bb.maxPoint.z * 10, 1), round(-6.46 - bb.minPoint.z * 10, 1)]))
            R["interference"][str(ang)] = hits
        # self-test: push the stand 15 deg INTO A; Fusion must report the collision, or its "no interference" means nothing
        m.rotationValue = math.radians(-15)
        coll = adsk.core.ObjectCollection.create()
        for b in bodies:
            coll.add(b)
        inp = des.createInterferenceInput(coll)
        inp.areCoincidentFacesIncluded = False
        res = des.analyzeInterference(inp)
        R["self_test_hits_at_minus_15"] = [dict(a=label(res.item(i).entityOne), b=label(res.item(i).entityTwo), mm3=round(res.item(i).interferenceBody.volume * 1000, 1))
                                           for i in range(res.count if res else 0)]
        m.rotationValue = 0.0
        mm = app.measureManager

        def first(o):
            return all_bodies(o, [])[0]
        stand = [b for b in all_bodies(kocc, []) if "plate" in label(b).lower()][0]
        pairs = [("stand plate to A lid (folded)", stand, first(occ["A lid"])), ("stand to wing R lid (folded)", stand, first(occ["Wing R lid"])),
                 ("wing R base to A base (seam)", first(occ["Wing R base"]), first(occ["A base"])), ("wing L base to A base (seam)", first(occ["Wing L base"]), first(occ["A base"])),
                 ("A base to the dish", first(occ["A base"]), first(occ["Starlink Mini"])), ("wing R base to the dish", first(occ["Wing R base"]), first(occ["Starlink Mini"])),
                 ("wing R lid to wing R base (gasket gap)", first(occ["Wing R lid"]), first(occ["Wing R base"]))]
        R["gaps_mm"] = {}
        for nm, a, b in pairs:
            try:
                R["gaps_mm"][nm] = round(mm.measureMinimumDistance(a, b).value * 10, 2)
            except Exception as e:
                R["gaps_mm"][nm] = "error " + str(e)[:60]
        m.rotationValue = math.radians(110)
        pp = root.getPhysicalProperties(adsk.fusion.CalculationAccuracy.LowCalculationAccuracy)
        R["center_of_volume_mm"] = [round(pp.centerOfMass.x * 10, 1), round(pp.centerOfMass.y * 10, 1), round(pp.centerOfMass.z * 10, 1)]
    except Exception:
        R["error"] = traceback.format_exc()
    print(json.dumps(R))
