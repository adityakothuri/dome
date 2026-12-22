"""Adds every electronic part of the TEDx build to the open Fusion assembly as named components (datasheet envelopes at their layout
positions). Run through fmcp after tedx_assembly_in_fusion.py:  .venv/bin/python scripts/fusion/tedx_electronics_in_fusion.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fmcp

ROOT = Path(__file__).resolve().parents[2]
L = json.loads((ROOT / "tedx" / "layout.json").read_text())
P, Dv, AC, BC = L["params"], L["derived"], L["A"], L["B"]
F0 = -6.46
NAMES = {"pi_stack": "Pi 5 + NVMe Base + Witty Pi 5 stack", "pack_AR": "Battery A right (LF-H 12.8 V 4.5 Ah)", "pack_AL": "Battery A left (LF-H 12.8 V 4.5 Ah)",
         "fuse_F1": "F1 fuse holder 10 A (pack A right)", "fuse_F2": "F2 fuse holder 10 A (pack A left)", "fuse_F5": "F5 fuse holder 5 A (Starlink)",
         "fuse_F6": "F6 fuse holder 5 A (Witty Pi)", "wago_bus": "WAGO 221-415 x 4 (+BUS / -BUS)", "relay_3click": "Relay 3 Click", "bme688": "BME688 sensor",
         "pack_B": "Battery wing (LF-H 12.8 V 4.5 Ah)", "pp_B": "Powerpole pair, wing half", "fuse_B": "F3 / F4 fuse holder 10 A (wing pack)"}
COL = {"pack": (40, 90, 200), "pi": (30, 140, 70), "fuse": (0, 150, 140), "wago": (240, 150, 30), "relay": (30, 110, 160), "bme": (150, 60, 170),
       "pp": (220, 30, 30), "port": (190, 190, 195), "cable": (25, 25, 25), "plug": (60, 60, 65)}
kind = lambda k: "pack" if k.startswith("pack") else "pi" if k.startswith("pi") else "fuse" if k.startswith("fuse") else "wago" if k.startswith("wago") \
    else "relay" if k.startswith("relay") else "bme" if k.startswith("bme") else "pp"
items = []          # (group, name, colour key, shape); shape = dict(boxes=[[x0,x1,y0,y1,f0,f1],...], cyls=[...], path=..., r=...)
B = lambda k: AC[k]["box"]
cx = lambda b: (b[0] + b[1]) / 2
G_A, G_P, G_S = "Electronics in A", "Ports on A's rear wall", "Starlink power"
# --- Pi stack, board by board (Raspberry Pi drawing, Pimoroni drawing, UUGear manual) ---
pi = B("pi_stack")
f0 = pi[4]                                   # underside of the NVMe Base = top of A's posts
y_lo = pi[2] + 4.0                           # the boards' PCIe-end edge (4 mm FFC loop beyond it); mounting holes 3.5 in
y_hi_pi = y_lo + 85.0
items += [(G_A, "Pimoroni NVMe Base (87.6 x 56)", "pcb2", dict(boxes=[[-28, 28, y_lo, y_lo + 87.6, f0, f0 + 1.6]])),
          (G_A, "NVMe SSD 2280", "ssd", dict(boxes=[[-11, 11, y_lo + 4.0, y_lo + 84.0, f0 + 1.6 + 1.0, f0 + 1.6 + 4.5]])),
          (G_A, "Raspberry Pi 5 (85 x 56)", "pi", dict(boxes=[[-28, 28, y_lo, y_hi_pi, f0 + 8.6, f0 + 10.2],
                                                              [1.1 - 6.6, 1.1 + 6.6, y_hi_pi - 14.5, y_hi_pi + 3.0, f0 + 10.2, f0 + 25.8],      # USB stacks 29.1 and 47 from the non-GPIO edge
                                                              [19.0 - 6.6, 19.0 + 6.6, y_hi_pi - 14.5, y_hi_pi + 3.0, f0 + 10.2, f0 + 25.8],
                                                              [-17.8 - 8.0, -17.8 + 8.0, y_hi_pi - 18.3, y_hi_pi + 3.0, f0 + 10.2, f0 + 23.7]])),  # RJ45 10.2 from that edge
          (G_A, "GPIO stacking header (2 x 20)", "hdr", dict(boxes=[[24.5 - 2.54, 24.5 + 2.54, y_lo + 7.1, y_lo + 57.9, f0 + 10.2, f0 + 21.2 + 1.6 + 6.0]])),
          (G_A, "Standoffs M2.5 (7 mm + 11 mm) x 4", "metal", dict(cyls=[[sx * 24.5, y, f0 + 1.6, sx * 24.5, y, f0 + 8.6, 2.5, "f"] for sx in (1, -1) for y in (y_lo + 3.5, y_lo + 61.5)]
                                                                 + [[sx * 24.5, y, f0 + 10.2, sx * 24.5, y, f0 + 21.2, 2.5, "f"] for sx in (1, -1) for y in (y_lo + 3.5, y_lo + 61.5)])),
          (G_A, "Witty Pi 5 HAT+ (65 x 56)", "pcb2", dict(boxes=[[-28, 28, y_lo, y_lo + 65.0, f0 + 21.2, f0 + 22.8],
                                                                 [-24.0, -16.5, y_lo, y_lo + 7.5, f0 + 22.8, f0 + 31.5]])),      # KF350 VIN terminal: at the PCIe-end edge; its x position is approximate
          (G_A, "Pi stack envelope used for the fit checks (62 x 92 x 37.5)", "ghost", dict(boxes=[pi]))]
# --- batteries ---
for k, nm in (("pack_AR", "Battery A right, LF-H 110 x 39 x 71"), ("pack_AL", "Battery A left, LF-H 110 x 39 x 71")):
    items.append((G_A, nm, "pack", dict(boxes=[B(k)])))
# --- fuse holders: Littelfuse FHAC0001ZXJ, body 50 x 12 x 17.2, cover 20 long x 21.2 tall over the fuse ---
def holder(b, along):
    if along == "y":
        c = cx(b)
        return [[c - 6.0, c + 6.0, b[2], b[3], b[4], b[4] + 17.2], [c - 7.0, c + 7.0, (b[2] + b[3]) / 2 - 10, (b[2] + b[3]) / 2 + 10, b[5] - 21.2, b[5]]]
    c = (b[2] + b[3]) / 2
    return [[b[0], b[1], c - 6.0, c + 6.0, b[4], b[4] + 17.2], [(b[0] + b[1]) / 2 - 10, (b[0] + b[1]) / 2 + 10, c - 7.0, c + 7.0, b[5] - 21.2, b[5]]]
for k, nm in (("fuse_F1", "F1 fuse holder, 10 A (pack A right)"), ("fuse_F2", "F2 fuse holder, 10 A (pack A left)"), ("fuse_F5", "F5 fuse holder, 5 A (Starlink)"), ("fuse_F6", "F6 fuse holder, 5 A (Witty Pi)")):
    items.append((G_A, nm, "fuse", dict(boxes=holder(B(k), "y"))))
# --- WAGO 221-415 x 4: 29.9 x 18.6 x 8.3 each ---
wg = B("wago_bus")
ym = (wg[2] + wg[3]) / 2
for nm, yb, fb_, col in (("WAGO +BUS front", (ym, wg[3]), wg[4] + 8.3, "wago"), ("WAGO -BUS front", (ym, wg[3]), wg[4], "wago2"), ("WAGO +BUS rear", (wg[2], ym), wg[4] + 8.3, "wago"), ("WAGO -BUS rear", (wg[2], ym), wg[4], "wago2")):
    items.append((G_A, nm + " (221-415)", col, dict(boxes=[[wg[0], wg[1], yb[0], yb[1], fb_, fb_ + 8.3]])))
# --- Relay 3 Click: 57.15 x 25.4 board, 2 x SRD relay 19.1 x 15.5 x 15.3, screw terminals at the +y end, header pins down at the -y end ---
rl = B("relay_3click")
rx = cx(rl)
y1 = rl[3]                                   # terminal end
items.append((G_A, "Relay 3 Click (terminals toward A's top wall)", "relay", dict(boxes=[
    [rl[0], rl[1], y1 - 57.15, y1, rl[4], rl[4] + 1.6],
    [rx - 7.75, rx + 7.75, y1 - 8.5 - 19.1, y1 - 8.5, rl[4] + 1.6, rl[4] + 16.9], [rx - 7.75, rx + 7.75, y1 - 28.6 - 19.1, y1 - 28.6, rl[4] + 1.6, rl[4] + 16.9],
    [rl[0] + 1.0, rx - 0.5, y1 - 8.0, y1, rl[4] + 1.6, rl[4] + 11.6], [rx + 0.5, rl[1] - 1.0, y1 - 8.0, y1, rl[4] + 1.6, rl[4] + 11.6],
    [rl[0] + 0.0, rl[0] + 2.54, y1 - 55.0, y1 - 34.7, rl[4] - 8.5, rl[4]], [rl[1] - 2.54, rl[1], y1 - 55.0, y1 - 34.7, rl[4] - 8.5, rl[4]]])))
items.append((G_A, "BME688 sensor #5046 (25.5 x 17.6 x 4.6)", "bme", dict(boxes=[B("bme688")])))
pc, TY, ppf = Dv["pp_c"], P["TY"], Dv["ppf"]
pp = lambda sx, y0, y1_: [sorted([sx * (pc - 4.2), sx * (pc + 4.2)]) + [y0, y1_, ppf, ppf + 7.9], sorted([sx * (pc - 4.2), sx * (pc + 4.2)]) + [y0, y1_, ppf + 7.9, ppf + 15.8]]
for sx, side in ((1, "right"), (-1, "left")):
    mx = lambda b: sorted([sx * b[0], sx * b[1]]) + list(b[2:])
    a_, b_ = pp(sx, TY, TY + 24.6)
    items += [(G_A, f"Powerpole black, A ear {side}", "ppk", dict(boxes=[a_])), (G_A, f"Powerpole red, A ear {side} (red on top)", "pp", dict(boxes=[b_]))]
    g = f"Electronics in wing {side}"
    a_, b_ = pp(sx, TY - P["SEAM"] - 24.6, TY - P["SEAM"])
    items += [(g, f"Powerpole black, wing {side}", "ppk", dict(boxes=[a_])), (g, f"Powerpole red, wing {side}", "pp", dict(boxes=[b_])),
              (g, f"Battery wing {side}, LF-H 110 x 71 x 39 flat", "pack", dict(boxes=[mx(BC["pack_B"]["box"])])),
              (g, f"{'F3' if sx > 0 else 'F4'} fuse holder, 10 A (wing {side})", "fuse", dict(boxes=[mx(q) for q in holder(BC["fuse_B"]["box"], "x")]))]
# --- rear ports: outside part, then the body behind the 2.55 mm panel ---
seat, inner = Dv["a_bot"] + 1.2, Dv["a_bot"] + 3.75
for p in L["ports"]:
    x, f, n = p["x"], p["f"], p["name"]
    if n.startswith("vent"):        # Amphenol VENT-PS1YBK-N8001: cap 17 dia x 5.8 outside, M12 x 1.5 thread 10 long, nut inside
        c = [[x, seat - 5.8, f, x, seat, f, 8.5], [x, seat, f, x, seat + 10.0, f, 6.0], [x, inner, f, x, inner + 5.0, f, 9.0]]
        nm = "M12 vent, " + ("upper" if f > 30 else "lower") + " (cap 17, 5.8 out)"
    elif n == "pushbutton":         # E-Switch PV0H240SS: bezel 14 x 1.5, 18.0 from under the bezel to the terminal tips
        c = [[x, seat - 1.5, f, x, seat, f, 7.0], [x, seat, f, x, seat + 18.0, f, 6.0], [x, inner, f, x, inner + 3.0, f, 8.1]]
        nm = "Power button PV0H240SS (18 behind the bezel)"
    elif n == "pv_plug":            # MOCAP SPM1215: flange 17.3, stem 9.9
        c = [[x, seat - 3.0, f, x, seat, f, 8.65], [x, seat, f, x, seat + 9.9, f, 6.0], [x, inner, f, x, inner + 5.0, f, 9.0]]
        nm = "MOCAP M12 blanking plug + spare vent nut"
    else:                           # generic IP67 USB-C socket: sizes NOT confirmed (measure the part)
        c = [[x, seat - 1.5, f, x, seat, f, 7.5], [x, seat, f, x, seat + 24.0, f, 6.0], [x, inner, f, x, inner + 4.0, f, 8.1]]
        nm = "USB-C panel socket (size not confirmed)"
    items.append((G_P, nm, "port", dict(cyls=c)))
items.append((G_S, "Starlink DC plug (13.3 dia assumed) in the Mini's round port", "plug", dict(cyls=[[10.5, 12.4, 7.1, 10.5, -12.0, 7.1, 6.65], [10.5, 22.0, 7.1, 10.5, 12.4, 7.1, 2.75]])))
items.append((G_S, "Starlink DC cable (4.5 dia)", "cable", dict(path=[[10.5, -12.0, 7.1], [10.0, -20.0, 7.0], [2.0, -29.0, 8.0], [-7.0, -30.0, 10.0], [-10.0, -28.0, 15.0], [-10.0, -25.0, 24.0], [-10.0, -25.0, 45.0], [-25.0, -25.0, 45.0]], r=2.25)))
# --- wiring, from tedx/wiring.json (scripts/tedx_wiring_cad.py) ---
WJ = ROOT / "tedx" / "wiring.json"
RAD = {14: 1.75, 16: 1.5, 18: 1.2, 24: 0.9, 26: 0.8, 0: 2.4}
WC = {"red": "w_red", "black": "w_black", "yellow": "w_yellow", "blue": "w_blue", "white": "w_white", "grey": "cable"}
if WJ.exists():
    for w in json.loads(WJ.read_text())["wires"]:
        if not w["ok"]:
            continue
        if w["where"] == "A":
            items.append(("Wiring in A", f"{w['name']} ({w['awg'] or 'cable'} AWG, {w['frm']} -> {w['to']})".replace("0 AWG", "cable").replace("(cable AWG", "(cable"), WC[w["colour"]], dict(path=w["pts"], r=RAD[w["awg"]])))
        else:
            for sx, side in ((1, "right"), (-1, "left")):
                items.append((f"Wiring in wing {side}", f"{w['name']} ({side})", WC[w["colour"]], dict(path=[[sx * q[0], q[1], q[2]] for q in w["pts"]], r=RAD[w["awg"]])))
COL.update({"pcb2": (20, 60, 120), "ssd": (30, 30, 30), "hdr": (20, 20, 20), "metal": (200, 170, 90), "ghost": (120, 200, 120), "wago2": (120, 120, 125), "ppk": (25, 25, 25),
            "w_red": (230, 30, 30), "w_black": (15, 15, 15), "w_yellow": (240, 210, 30), "w_blue": (40, 110, 230), "w_white": (235, 235, 235)})

SRC = r'''
import adsk.core, adsk.fusion, json, traceback
ITEMS = json.loads(r"""__ITEMS__""")
COL = json.loads(r"""__COL__""")
F0 = __F0__


def run(_context: str):
    app = adsk.core.Application.get()
    log = []
    try:
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        tb = adsk.fusion.TemporaryBRepManager.get()
        P3 = lambda x, y, f: adsk.core.Point3D.create(x / 10.0, y / 10.0, (F0 - f) / 10.0)
        for i in range(root.occurrences.count - 1, -1, -1):
            o = root.occurrences.item(i)
            if o.component.name.startswith(("Electronics", "Ports on", "Starlink power", "Wiring")):
                o.deleteMe()
        apps = {}
        def colour(key):
            if key in apps:
                return apps[key]
            name = "Dome " + key
            a = des.appearances.itemByName(name)
            if not a:
                lib = app.materialLibraries.itemByName("Fusion Appearance Library") or app.materialLibraries.itemByName("Fusion 360 Appearance Library")
                src = lib.appearances.itemByName("Paint - Enamel Glossy (Yellow)") if lib else None
                if src:
                    a = des.appearances.addByCopy(src, name)
                    r, g, b = COL[key]
                    for k in range(a.appearanceProperties.count):
                        pr = adsk.core.ColorProperty.cast(a.appearanceProperties.item(k))
                        if pr:
                            try:
                                pr.value = adsk.core.Color.create(r, g, b, 255)
                            except Exception:
                                pass
            apps[key] = a
            return a
        groups = {}
        for g, name, ck, shp in ITEMS:
            if g not in groups:
                go = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
                go.component.name = g
                groups[g] = go
            occ = groups[g].component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            comp = occ.component
            comp.name = name
            bodies = []
            for bx in shp.get("boxes", []):
                x0, x1, y0, y1, f0, f1 = bx
                c = P3((x0 + x1) / 2, (y0 + y1) / 2, (f0 + f1) / 2)
                ob = adsk.core.OrientedBoundingBox3D.create(c, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (f1 - f0) / 10.0)
                bodies.append(tb.createBox(ob))
            for cy in shp.get("cyls", []):
                bodies.append(tb.createCylinderOrCone(P3(cy[0], cy[1], cy[2]), cy[6] / 10.0, P3(cy[3], cy[4], cy[5]), cy[6] / 10.0))
            if "path" in shp:
                pts, r = shp["path"], shp["r"]
                for a, b in zip(pts[:-1], pts[1:]):
                    bodies.append(tb.createCylinderOrCone(P3(*a), r / 10.0, P3(*b), r / 10.0))
                for a in pts[1:-1]:
                    bodies.append(tb.createSphere(P3(*a), r / 10.0))
            bf = comp.features.baseFeatures.add()
            bf.startEdit()
            for j, tbody in enumerate(bodies):
                nb = comp.bRepBodies.add(tbody, bf)
                nb.name = name if j == 0 else name + " %d" % (j + 1)
            bf.finishEdit()
            if ck == "ghost":
                occ.isLightBulbOn = False
            ap = colour(ck)
            if ap:
                for j in range(comp.bRepBodies.count):
                    comp.bRepBodies.item(j).appearance = ap
        log.append("added %d parts in %d groups" % (len(ITEMS), len(groups)))
        hide = __HIDE__
        for i in range(root.occurrences.count):
            o = root.occurrences.item(i)
            n = o.component.name
            if n in hide or n.startswith("Kickstand") or "moving leaf" in n:
                o.isLightBulbOn = False
        vp = app.activeViewport
        cam = vp.camera
        cam.isSmoothTransition = False
        cam.eye = adsk.core.Point3D.create(8, -30, -55)
        cam.target = adsk.core.Point3D.create(0, -9, -4)
        cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
        cam.isFitView = True
        vp.camera = cam
        vp.refresh()
        log.append("view set")
    except Exception:
        log.append(traceback.format_exc())
    print(chr(10).join(log))
'''
if __name__ == "__main__":
    hide = ["A lid", "Wing R lid", "Wing L lid"] if "--lids" not in sys.argv else []
    src = SRC.replace("__ITEMS__", json.dumps(items)).replace("__COL__", json.dumps(COL)).replace("__F0__", str(F0)).replace("__HIDE__", json.dumps(hide))
    r = fmcp.call("fusion_mcp_execute", {"featureType": "script", "object": {"script": src}}, None, 600)
    print(json.dumps(r)[:1500])
    print(len(items), "items")
