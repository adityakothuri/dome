"""Saves viewport pictures of the kit assembly that kit_assembly_in_fusion.py built (active document). Dish frame: the
back of the dish faces -z; pictures are taken from -z with +y up. Run through the Fusion MCP."""
import adsk.core, adsk.fusion, traceback

OUT = "/Users/sandhyakothuri/dome/dome_cad/v2/out/render/fusion___NAME___"


def run(_context: str):
    app = adsk.core.Application.get()
    log = []
    try:
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        vp = app.activeViewport
        try:
            vp.visualStyle = adsk.core.VisualStyles.ShadedVisualStyle
        except Exception:
            pass

        def find(name, comp=None):
            comp = comp or root
            for i in range(comp.occurrences.count):
                o = comp.occurrences.item(i)
                if o.component.name.startswith(name):
                    return o
                r = find(name, o.component)
                if r:
                    return r.createForAssemblyContext(o) if r.assemblyContext is None and o is not None else r
            return None

        def joints(val_cm):
            for i in range(root.asBuiltJoints.count):
                j = root.asBuiltJoints.item(i)
                if "slide" not in j.name:
                    continue
                try:
                    j.jointMotion.slideValue = val_cm if "L" in j.name.split("slide")[0] else -val_cm
                except Exception as e:
                    log.append("joint: %s" % e)

        def shot(name, eye, tgt):
            cam = vp.camera
            cam.isSmoothTransition = False
            cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
            cam.eye = adsk.core.Point3D.create(*eye)
            cam.target = adsk.core.Point3D.create(*tgt)
            cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
            cam.isFitView = True
            vp.camera = cam
            vp.refresh()
            adsk.doEvents()
            ok = vp.saveAsImageFile(OUT + name + ".png", 2400, 1600)
            log.append("%s %s" % (name, ok))
        lid = find("A lid")
        shot("_1_closed", (-45, -30, -80), (0, -8, -3))
        shot("_2_back", (0, -8, -120), (0, -8, -3))
        joints(4.0)
        shot("_3_wings_off", (-45, -30, -80), (0, -8, -3))
        joints(0.0)
        hidden = []
        for nm in ("A lid", "Lid gasket", "wing L lid", "wing R lid", "pedestal", "pi post", "Kickstand"):
            o = find(nm)
            if o:
                o.isLightBulbOn = False
                hidden.append(o)
        log.append("hidden %d" % len(hidden))
        shot("_4_open", (-30, -30, -80), (0, -8, -3))
        shot("_5_inside", (0, -8, -120), (0, -8, -3))
        for o in hidden:
            o.isLightBulbOn = True
        import math
        ks = None
        for i in range(root.asBuiltJoints.count):
            j = root.asBuiltJoints.item(i)
            if j.name.startswith("Kickstand"):
                ks = j
        if ks:
            for sign in (1, -1):                     # open away from the dish: pick the sense that moves the plate's far end to more negative z
                ks.jointMotion.rotationValue = sign * math.radians(100)
                adsk.doEvents()
                o = find("Kickstand")
                if o and o.boundingBox.minPoint.z * 10 < -150:
                    break
            log.append("stand open, min z %.0f mm" % (find("Kickstand").boundingBox.minPoint.z * 10))
            shot("_6_stand_open", (-75, -20, -75), (0, -5, -12))
            ks.jointMotion.rotationValue = 0.0
        shot("_1_closed_again", (-45, -30, -80), (0, -8, -3))
    except Exception:
        log.append(traceback.format_exc())
    print("\n".join(log))
    return "\n".join(log)
