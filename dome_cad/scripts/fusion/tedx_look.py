import adsk.core, adsk.fusion, traceback


def run(_context: str):
    app = adsk.core.Application.get()
    log = []
    try:
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        lib = None
        for i in range(app.materialLibraries.count):
            if "Appearance" in app.materialLibraries.item(i).name:
                lib = app.materialLibraries.item(i)
                break

        def app_of(*names):
            for n in names:
                mine = des.appearances.itemByName(n + " Dome")
                if mine:
                    return mine
                a = lib.appearances.itemByName(n) if lib else None
                if a:
                    return des.appearances.addByCopy(a, n + " Dome")
            return None
        black = app_of("Plastic - Matte (Black)", "ABS (Black)")
        grey = app_of("Plastic - Matte (Gray)", "Plastic - Matte (Grey)", "ABS (White)")
        white = app_of("Plastic - Glossy (White)", "Plastic - Matte (White)")
        steel = app_of("Steel - Satin", "Stainless Steel - Satin", "Aluminum - Satin")
        log.append("appearances %s" % [bool(x) for x in (black, grey, white, steel)])
        for i in range(root.occurrences.count):
            o = root.occurrences.item(i)
            n = o.component.name
            a = white if n.startswith("Starlink") else steel if n.startswith("Hinge") else grey if n.startswith("Wing") else black
            if n.startswith("Kickstand"):
                for k in range(o.childOccurrences.count):
                    c = o.childOccurrences.item(k)
                    ca = steel if c.component.name.startswith("Hinge") else black
                    if ca:
                        c.appearance = ca
            elif a:
                o.appearance = a
        vp = app.activeViewport
        cam = vp.camera
        cam.isSmoothTransition = False
        cam.eye = adsk.core.Point3D.create(__EYE__)
        cam.target = adsk.core.Point3D.create(__TGT__)
        cam.upVector = adsk.core.Vector3D.create(__UP__)
        cam.isFitView = True
        vp.camera = cam
        vp.refresh()
        log.append("ok")
    except Exception:
        log.append(traceback.format_exc())
    print(chr(10).join(log))
