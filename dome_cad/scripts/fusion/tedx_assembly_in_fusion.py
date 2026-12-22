import adsk.core, adsk.fusion, math, traceback

ST = "/Users/sandhyakothuri/dome/dome_cad/step/tedx/"
DISH = "/Users/sandhyakothuri/dome/dome_cad/references/Starlink_G4_Mini_Dish.stp"
FIXED = [("Starlink Mini", DISH), ("A base", ST + "tedx_A_base.step"), ("A lid", ST + "tedx_A_lid.step"), ("Adapter", ST + "tedx_adapter.step"),
         ("Well cover", ST + "tedx_well_cover.step"), ("Wing R base", ST + "tedx_wing_base.step"), ("Wing R lid", ST + "tedx_wing_lid.step"),
         ("Wing L base", ST + "tedx_wing_L_base.step"), ("Wing L lid", ST + "tedx_wing_L_lid.step"),
         ("Hinge R fixed leaf", ST + "tedx_hinge_R_fixed.step"), ("Hinge L fixed leaf", ST + "tedx_hinge_L_fixed.step")]
MOVING = [("Kickstand plate", ST + "tedx_stand.step"), ("Hinge R moving leaf", ST + "tedx_hinge_R_moving.step"), ("Hinge L moving leaf", ST + "tedx_hinge_L_moving.step")]


def first_body(occ):
    if occ.bRepBodies.count:
        return occ.bRepBodies.item(0)
    for i in range(occ.childOccurrences.count):
        b = first_body(occ.childOccurrences.item(i))
        if b:
            return b
    return None


def run(_context: str):
    app = adsk.core.Application.get()
    log = []
    try:
        doc = app.activeDocument if (app.activeDocument and app.activeDocument.name.startswith("Untitled") and adsk.fusion.Design.cast(app.activeProduct) and adsk.fusion.Design.cast(app.activeProduct).rootComponent.occurrences.count == 0) else app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        des = adsk.fusion.Design.cast(app.activeProduct)
        des.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = des.rootComponent
        im = app.importManager

        def imp(name, path, target):
            n0 = target.occurrences.count
            im.importToTarget(im.createSTEPImportOptions(path), target)
            occ = target.occurrences.item(target.occurrences.count - 1)
            occ.component.name = name
            log.append(f"{name}: +{target.occurrences.count - n0} occ")
            return occ
        occs = {}
        for name, path in FIXED:
            occs[name] = imp(name, path, root)
            occs[name].isGroundToParent = True
        kocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        kocc.component.name = "Kickstand (swings on the two hinges)"
        for name, path in MOVING:
            imp(name, path, kocc.component)
        # revolute joint about the right hinge's knuckle (a cylinder on the fixed-leaf part)
        body = first_body(occs["Hinge R fixed leaf"])
        cyl = None
        for f in body.faces:
            if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType and abs(f.geometry.radius - 0.5) < 0.01:
                cyl = f
                break
        geo = adsk.fusion.JointGeometry.createByNonPlanarFace(cyl, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint)
        ji = root.asBuiltJoints.createInput(kocc, occs["Hinge R fixed leaf"], geo)
        ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
        j = root.asBuiltJoints.add(ji)
        j.name = "Kickstand hinge (0 = folded, 90-135 = standing)"
        log.append("joint ok")
        app.activeViewport.fit()
    except Exception:
        log.append(traceback.format_exc())
    print("\n".join(log))
    return "\n".join(log)
