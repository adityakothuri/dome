"""Inside Fusion (via the MCP): pairwise body intersections with Fusion's own kernel (TemporaryBRepManager), at several
stand angles, with a self-test; and where each printed part comes closest to the dish."""
import adsk.core, adsk.fusion, json, math, traceback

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
    return top.split(" (")[0] + ("/" + sub if sub and not sub.startswith("Open CASCADE") else "") + (":" + b.name if top == "Internals" else "")


def overlap(b1, b2):
    a, b = b1.boundingBox, b2.boundingBox
    return a.intersects(b)


def run(_context: str):
    app = adsk.core.Application.get()
    R = {}
    try:
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        occ = {root.occurrences.item(i).component.name: root.occurrences.item(i) for i in range(root.occurrences.count)}
        kocc = [o for n, o in occ.items() if n.startswith("Kickstand")][0]
        tb = adsk.fusion.TemporaryBRepManager.get()
        fixed = []
        for n, o in occ.items():
            if o != kocc:
                all_bodies(o, fixed)
        moving = all_bodies(kocc, [])
        m = adsk.fusion.RevoluteJointMotion.cast(root.asBuiltJoints.item(0).jointMotion)

        def common(b1, b2):
            c1, c2 = tb.copy(b1), tb.copy(b2)
            try:
                tb.booleanOperation(c1, c2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            except Exception as e:
                return None, str(e)[:60]
            v = c1.volume * 1000.0
            if v <= 1e-4:
                return 0.0, None
            bb = c1.boundingBox
            return v, [round(bb.minPoint.x * 10, 1), round(bb.maxPoint.x * 10, 1), round(bb.minPoint.y * 10, 1), round(bb.maxPoint.y * 10, 1),
                       round(-6.46 - bb.maxPoint.z * 10, 1), round(-6.46 - bb.minPoint.z * 10, 1)]

        def sweep(A, B, same):
            hits, n, errs = [], 0, []
            for i, a in enumerate(A):
                for k, b in enumerate(B):
                    if same and k <= i:
                        continue
                    if not overlap(a, b):
                        continue
                    n += 1
                    v, at = common(a, b)
                    if v is None:
                        errs.append([label(a), label(b), at])
                    elif v > 0.01:
                        hits.append(dict(a=label(a), b=label(b), mm3=round(v, 2), x0x1_y0y1_f0f1=at))
            return dict(pairs_tested=n, hits=hits, errors=errs)
        m.rotationValue = 0.0
        R["fixed_vs_fixed"] = sweep(fixed, fixed, True)
        R["stand"] = {}
        for ang in ANGLES:
            m.rotationValue = math.radians(ang)
            mv = all_bodies(kocc, [])
            R["stand"][str(ang)] = sweep(mv, fixed, False)
        m.rotationValue = math.radians(-15)
        R["self_test_minus_15"] = sweep(all_bodies(kocc, []), fixed, False)["hits"][:4]
        m.rotationValue = 0.0
        mm = app.measureManager
        dish = all_bodies(occ["Starlink Mini"], [])[0]
        R["closest_to_dish"] = {}
        for n in ("A base", "Adapter", "Wing R base", "Wing L base"):
            r = mm.measureMinimumDistance(all_bodies(occ[n], [])[0], dish)
            p = r.positionOne
            R["closest_to_dish"][n] = dict(mm=round(r.value * 10, 3), at_x_y_f=[round(p.x * 10, 1), round(p.y * 10, 1), round(-6.46 - p.z * 10, 1)])
        # nudge test: each printed part shifted 0.3 mm sideways, up the dish and toward the dish's sky face must still not cut the dish
        R["nudge_0p3mm"] = {}
        for n in ("A base", "A lid", "Wing R base", "Wing L base"):
            src = all_bodies(occ[n], [])[0]
            for tag, v in (("+x", (0.03, 0, 0)), ("-x", (-0.03, 0, 0)), ("+y", (0, 0.03, 0)), ("-y", (0, -0.03, 0)), ("+z", (0, 0, 0.03))):
                c1, c2 = tb.copy(src), tb.copy(dish)
                mt = adsk.core.Matrix3D.create()
                mt.translation = adsk.core.Vector3D.create(*v)
                tb.transform(c1, mt)
                try:
                    tb.booleanOperation(c1, c2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    vol = round(c1.volume * 1000, 2)
                    bb = c1.boundingBox
                    R["nudge_0p3mm"][n + " " + tag] = vol if vol < 0.01 else [vol, [round(bb.minPoint.x * 10, 1), round(bb.maxPoint.x * 10, 1), round(bb.minPoint.y * 10, 1), round(bb.maxPoint.y * 10, 1),
                                                                                    round(-6.46 - bb.maxPoint.z * 10, 1), round(-6.46 - bb.minPoint.z * 10, 1)]]
                except Exception as e:
                    R["nudge_0p3mm"][n + " " + tag] = "kernel error " + str(e)[:40]
        m.rotationValue = math.radians(110)
    except Exception:
        R["error"] = traceback.format_exc()
    print(json.dumps(R))
