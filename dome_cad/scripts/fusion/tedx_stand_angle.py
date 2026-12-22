import adsk.core, adsk.fusion, math, traceback


def bodies(occ):
    out = [occ.bRepBodies.item(i) for i in range(occ.bRepBodies.count)]
    for i in range(occ.childOccurrences.count):
        out += bodies(occ.childOccurrences.item(i))
    return out


def run(_context: str):
    app = adsk.core.Application.get()
    log = []
    try:
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        byname = {root.occurrences.item(i).component.name: root.occurrences.item(i) for i in range(root.occurrences.count)}
        kocc = [o for n, o in byname.items() if n.startswith("Kickstand")][0]
        fx = byname["Hinge R fixed leaf"]
        cyl = None
        for b in bodies(fx):
            for f in b.faces:
                g = f.geometry
                if g.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType and abs(g.radius - 0.5) < 0.02:
                    if cyl is None or f.area > cyl.area:
                        cyl = f
        log.append("cyl %s" % (cyl.area if cyl else None))
        if root.asBuiltJoints.count == 0:
            geo = adsk.fusion.JointGeometry.createByNonPlanarFace(cyl, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint)
            ji = root.asBuiltJoints.createInput(kocc, fx, geo)
            ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
            j = root.asBuiltJoints.add(ji)
            j.name = "Kickstand hinge"
        j = root.asBuiltJoints.item(0)
        m = adsk.fusion.RevoluteJointMotion.cast(j.jointMotion)
        ANG = math.radians(__ANGLE__)
        m.rotationValue = ANG
        bb = kocc.boundingBox
        log.append("angle +: stand min z %.2f cm" % bb.minPoint.z)
        if bb.minPoint.z > -12.0:            # opening moves the foot AWAY from the dish (toward -z); if not, turn the other way
            m.rotationValue = -ANG
            log.append("flipped: stand min z %.2f cm" % kocc.boundingBox.minPoint.z)
        app.activeViewport.fit()
        log.append("joint ok, rotation %.1f deg" % math.degrees(m.rotationValue))
    except Exception:
        log.append(traceback.format_exc())
    print(chr(10).join(log))
