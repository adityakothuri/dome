"""Builds the Dome v2 kit as a Fusion assembly from the STEP parts that v2/scripts/kit.py writes (v2/out/step/kit/).
Run through the Fusion MCP (fusion_mcp_execute, featureType script). Nothing is saved.

Structure: Starlink Mini (grounded) / Dome A (base, gasket, lid, latch plate, electronics, ports, dock halves; grounded) /
Wing L and Wing R (base, lid, pack, dock target), each on a slider joint along the dish's x axis: 0 = docked, pull to 40 mm.
"""
import adsk.core, adsk.fusion, json, traceback

KIT = "/Users/sandhyakothuri/dome/dome_cad/v2/out/step/kit/"
DISH = "/Users/sandhyakothuri/dome/dome_cad/references/Starlink_G4_Mini_Dish.stp"
NICE = {"A_base": "A base", "A_lid": "A lid (aluminium, logo)", "A_gasket": "Lid gasket 0.6", "latch_plate": "Latch plate (v1 lock)", "adapter": "Starlink adapter"}
LOOK = {"shell": ["Plastic - Matte (Black)", "ABS (Black)"], "wing": ["Plastic - Matte (Gray)", "Plastic - Matte (Grey)", "ABS (White)"],
        "lid": ["Aluminum - Anodized Rough (Black)", "Anodized - Black", "Aluminum - Anodized Glossy (Black)", "Paint - Enamel Glossy (Black)"],
        "gasket": ["Rubber - Soft", "Rubber - Black", "Plastic - Matte (Red)"], "plate": ["Plastic - Matte (Black)"],
        "pcbgreen": ["Plastic - Glossy (Green)", "Paint - Enamel Glossy (Green)"], "pcbblack": ["Plastic - Glossy (Black)", "Paint - Enamel Glossy (Black)"],
        "metal": ["Steel - Satin", "Stainless Steel - Satin", "Aluminum - Satin"], "black": ["Plastic - Matte (Black)", "ABS (Black)"],
        "gold": ["Gold - Polished", "Brass - Polished", "Brass - Satin"], "blue": ["Plastic - Glossy (Blue)", "Paint - Enamel Glossy (Blue)"],
        "alu": ["Aluminum - Satin", "Aluminum - Polished"], "white": ["Plastic - Matte (White)", "Plastic - Glossy (White)"],
        "grey": ["Plastic - Matte (Gray)", "Plastic - Matte (Grey)"], "glow": ["LED - SMD 5630 - 60 lm (white)", "Plastic - Translucent Glossy (Blue)", "Plastic - Glossy (Blue)"],
        "dish": ["Plastic - Glossy (White)", "Plastic - Matte (White)"], "red": ["Plastic - Glossy (Red)", "Plastic - Matte (Red)", "Paint - Enamel Glossy (Red)"]}


def run(_context: str):
    app = adsk.core.Application.get()
    log = []
    try:
        man = json.load(open(KIT + "manifest.json"))
        des = adsk.fusion.Design.cast(app.activeProduct)
        if not (des and app.activeDocument and app.activeDocument.name.startswith("Untitled") and des.rootComponent.occurrences.count == 0):
            app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            des = adsk.fusion.Design.cast(app.activeProduct)
        des.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = des.rootComponent
        im = app.importManager
        libs = [app.materialLibraries.item(i) for i in range(app.materialLibraries.count)]
        cache = {}

        def look(key):
            if key in cache:
                return cache[key]
            got = None
            for n in LOOK.get(key, []):
                got = des.appearances.itemByName(n)
                if not got:
                    for lib in libs:
                        try:
                            a = lib.appearances.itemByName(n)
                        except Exception:
                            a = None
                        if a:
                            got = des.appearances.addByCopy(a, n)
                            break
                if got:
                    break
            cache[key] = got
            if not got:
                log.append("no appearance for " + key)
            return got

        def imp(name, path, target, key):
            im.importToTarget(im.createSTEPImportOptions(path), target)
            occ = target.occurrences.item(target.occurrences.count - 1)
            occ.component.name = name
            a = look(key)
            if a:
                occ.appearance = a
            return occ

        def sub(name):
            o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            o.component.name = name
            return o
        dish = imp("Starlink Mini", DISH, root, "dish")
        dish.isGroundToParent = True
        A, WL, WR = sub("Dome A"), sub("Wing L (left seen from behind)"), sub("Wing R")
        el = A.component.occurrences.addNewComponent(adsk.core.Matrix3D.create()); el.component.name = "Electronics"
        pt = A.component.occurrences.addNewComponent(adsk.core.Matrix3D.create()); pt.component.name = "Ports and docks"
        n = 0
        KS = sub("Kickstand (swings on the two hinges)")
        barrel = None
        for k, m in man.items():
            nm = k[4:] if k.startswith("ref_") else k
            if m["kind"] in ("pose", "accessory"):
                continue
            if k == "stand" or nm.startswith("standpart"):
                imp(NICE.get(k, nm.replace("_", " ")), KIT + k + ".step", KS.component, m["material"])
                n += 1
                continue
            if k.startswith("wing_L") or nm.startswith(("L_mx_target", "L_mx_pads", "L_lfh")):
                tgt = WL.component
            elif k.startswith("wing_R") or nm.startswith(("R_mx_target", "R_mx_pads", "R_lfh")):
                tgt = WR.component
            elif nm.startswith(("pi_", "nvme", "standoffs", "board", "pedestal", "bar_", "A0_lfh", "A1_lfh")):
                tgt = el.component
            elif m["kind"] == "bought" and nm != "starlink_plugs":
                tgt = pt.component
            elif nm == "starlink_plugs":
                tgt = root
            else:
                tgt = A.component
            imp(NICE.get(k, nm.replace("_", " ")), KIT + k + ".step", tgt, m["material"])
            n += 1
        log.append("imported %d parts" % n)
        A.isGroundToParent = True
        for o in (A, WL, WR, KS):                       # without this only the first part of a sub-assembly follows its joint
            col = adsk.core.ObjectCollection.create()
            for i in range(o.component.occurrences.count):
                col.add(o.component.occurrences.item(i))
            o.component.rigidGroups.add(col, True).name = o.component.name.split(" (")[0] + " parts"
        for occ, sgn, nm in ((WL, 1, "Wing L slide (0 = docked)"), (WR, -1, "Wing R slide (0 = docked)")):
            try:
                geo = adsk.fusion.JointGeometry.createByPoint(root.originConstructionPoint)
                ji = root.asBuiltJoints.createInput(occ, A, geo)
                ji.setAsSliderJointMotion(adsk.fusion.JointDirections.XAxisJointDirection)
                j = root.asBuiltJoints.add(ji)
                j.name = nm
                lim = j.jointMotion.slideLimits
                lim.isMinimumValueEnabled = lim.isMaximumValueEnabled = True
                lim.minimumValue, lim.maximumValue = (0.0, 4.0) if sgn > 0 else (-4.0, 0.0)
                log.append("joint " + nm)
            except Exception:
                log.append("joint failed: " + traceback.format_exc()[-300:])
        try:                                         # revolute joint about the right hinge's barrel (a 5 mm radius cylinder on its fixed half)
            cylf = None
            for o in root.allOccurrences:
                if o.component.name.startswith("hinge fixed"):
                    for b in o.bRepBodies:
                        for f in b.faces:
                            if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType and abs(f.geometry.radius - 0.5) < 0.01:
                                cylf = f
                                break
                if cylf:
                    break
            if KS.component.occurrences.count and cylf:
                geo = adsk.fusion.JointGeometry.createByNonPlanarFace(cylf, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint)
                ji = root.asBuiltJoints.createInput(KS, A, geo)
                ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                j = root.asBuiltJoints.add(ji)
                j.name = "Kickstand hinge (0 = folded, about 100 = standing)"
                log.append("kickstand joint ok")
            else:
                log.append("kickstand joint skipped (%s, %s)" % (KS.component.occurrences.count, cylf is not None))
        except Exception:
            log.append("kickstand joint failed: " + traceback.format_exc()[-300:])
        app.activeViewport.fit()
        log.append("ok")
    except Exception:
        log.append(traceback.format_exc())
    print("\n".join(log))
    return "\n".join(log)
