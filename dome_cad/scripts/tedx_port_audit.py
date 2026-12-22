"""TEDx port and connector audit (13 Nov 2026). Independent of tedx_build.py's zone checks: every connector body, its nut, its mating
plug and the path it is fitted along is swept through the real STEP solids. Written after the Starlink plug window was found missing
(the build excluded dc_plug_room, port_* and pp_B from its part-vs-shell checks). Writes reports/tedx/PORT_AUDIT.md.
Run: .venv/bin/python scripts/tedx_port_audit.py"""
import json
import math
from pathlib import Path

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
P, Dv, AC, BC = LAY["params"], LAY["derived"], LAY["A"], LAY["B"]
F0 = -6.46
z = lambda f: F0 - f
V = cq.Vector
rows = []


def box(b):
    x0, x1, y0, y1, f0, f1 = b
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, f1 - f0, centered=False).translate((x0, y0, z(f1))).val()


def cyl_y(x, f, r, y0, y1):
    return cq.Solid.makeCylinder(r, abs(y1 - y0), V(x, min(y0, y1), z(f)), V(0, 1, 0))


def vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float("nan")


def load(n):
    return cq.importers.importStep(str(ROOT / "step" / "tedx" / f"tedx_{n}.step")).val()


def add(group, name, ok, detail):
    rows.append((group, name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), group, "|", name, "|", detail)


def info(group, name, detail):
    rows.append((group, name, None, detail))
    print("INFO", group, "|", name, "|", detail)


S = {n: load(n) for n in ("A_base", "A_lid", "adapter", "well_cover", "wing_base", "wing_lid", "wing_L_base", "stand")}
base = S["A_base"]
inside = lambda s, x, y, f: s.isInside(V(x, y, z(f)), 1e-4)
a_bot = Dv["a_bot"]

# ---------------- 1. rear wall ports ----------------
NUT = {"pv_plug": (19.6, 5.0, "spare vent nut M12 x 1.5, 17 AF"), "vent_1": (19.6, 5.0, "vent nut, 17 AF"), "vent_2": (19.6, 5.0, "vent nut, 17 AF"),
       "pushbutton": (16.2, 3.0, "M12 x 0.75 nut, 14 AF"), "usbc": (19.6, 4.0, "panel nut, 17 AF (assumed)")}
PANEL = {"pv_plug": (1.0, 8.0), "vent_1": (2.0, 3.5), "vent_2": (2.0, 3.5), "pushbutton": (1.0, 6.0), "usbc": (1.0, 6.0)}
others_A = {k: box(v["box"]) for k, v in AC.items() if v["kind"] in ("part",) and not k.startswith("port_")}
for p in LAY["ports"]:
    n, x, f, d = p["name"], p["x"], p["f"], p["hole"]
    g = "rear port: " + n
    # hole diameter, measured radially at mid wall in 12 directions
    ys = np.arange(a_bot - 0.5, a_bot + 8, 0.05)
    sol = [y for y in ys if inside(base, x + d / 2 + 1.2, y, f)]
    y_out, y_in = (min(sol), max(sol)) if sol else (None, None)
    thick = [];
    for ang in range(0, 360, 45):
        cx, cf = x + (d / 2 + 1.2) * math.cos(math.radians(ang)), f + (d / 2 + 1.2) * math.sin(math.radians(ang))
        so = [y for y in ys if inside(base, cx, y, cf)]
        thick.append((round(min(so), 2), round(max(so) + 0.05, 2)) if so else None)
    faces_out = sorted({t[0] for t in thick if t}); faces_in = sorted({t[1] for t in thick if t})
    ymid = (thick[0][0] + thick[0][1]) / 2
    rad = []
    for ang in range(0, 360, 30):
        r = 3.0
        while r < 12 and not inside(base, x + r * math.cos(math.radians(ang)), ymid, f + r * math.sin(math.radians(ang))):
            r += 0.02
        rad.append(r)
    dmin, dmax = 2 * min(rad), 2 * max(rad)
    add(g, "hole", abs(dmin - d) < 0.15 and abs(dmax - d) < 0.15 and vol(cyl_y(x, f, d / 2 - 0.1, a_bot - 5, a_bot + 12), base) < 1e-3,
        f"wanted {d}, measured {dmin:.2f}-{dmax:.2f} round, open right through")
    pt = thick[0][1] - thick[0][0]
    lo, hi = PANEL[n]
    add(g, "panel thickness", len(faces_out) == 1 and len(faces_in) == 1 and lo <= pt <= hi,
        f"{pt:.2f} mm, flat both sides all round (outer face y {faces_out}, inner {faces_in}); part takes {lo}-{hi}")
    seat, inner = faces_out[0], faces_in[-1]
    v = vol(cyl_y(x, f, p["od"] / 2 + 0.3, seat - 8, seat - 0.01), base)
    add(g, "outside flange seat", v < 1e-3, f"flange {p['od']} dia + 0.3 on the seat face, {v:.2f} mm3 into the shell")
    nd, nt, nl = NUT[n]
    v = vol(cyl_y(x, f, nd / 2 + 0.2, inner + 0.01, inner + nt), base) + vol(cyl_y(x, f, nd / 2 + 0.2, inner + 0.01, inner + nt), S["A_lid"])
    add(g, "inside nut turns", v < 1e-3, f"{nl}: {nd} across corners x {nt}, {v:.2f} mm3 into the shell")
    body = cyl_y(x, f, max(d, p["od"] if n == "usbc" else d) / 2, inner + 0.01, inner + p["deep"])
    v = vol(body, base) + vol(body, S["A_lid"])
    hit = [k for k, s in others_A.items() if vol(body, s) > 1e-3]
    add(g, "body behind the panel", v < 1e-3 and not hit, f"{p['deep']} mm deep: shell {v:.2f} mm3, parts hit: {hit or 'none'}")
    # fingers / spanner from the open back (lid off) down to the nut. The lid-screw bosses at x +-(23.75..31.25), f 60+ overhang the outer
    # ports, so the drop column is shifted toward the centre until it clears them, and the nut level must be open sideways to it.
    sgn = 1 if x > 0 else -1
    xc = sgn * min(abs(x), 23.5 - nd / 2) if x else 0.0
    drop = box([xc - nd / 2, xc + nd / 2, inner + 0.05, inner + 6.0, f + nd / 2, Dv["SPLIT"]])
    level = box(sorted([xc - sgn * nd / 2, x + sgn * nd / 2]) + [inner + 0.05, inner + max(nt, 6.0), f - nd / 2, f + nd / 2]) if x else drop
    v = vol(drop, base) + vol(level, base)
    hit = [k for k, s_ in others_A.items() if vol(drop, s_) + vol(level, s_) > 1e-3]
    blk = [q["name"] for q in LAY["ports"] if q["name"] != n and abs(q["x"] - x) < 1 and q["f"] > f]
    add(g, "reach to the nut with the lid off", v < 1e-3 and not hit, f"drop column at x {xc:.1f} from the open back, then {abs(x - xc):.1f} mm sideways at nut level: shell {v:.2f} mm3, parts {hit or 'none'}"
        + (f"; fit this one BEFORE the {blk[0]} above it" if blk else ""))
    keep = cyl_y(x, f, p["keep"][1] / 2, seat - p["keep"][0], seat - 0.01)
    v = sum(vol(keep, S[k]) for k in ("A_base", "A_lid", "wing_base", "wing_L_base", "stand"))
    add(g, "outside plug / finger room", v < 1e-3, f"{p['keep'][1]} dia x {p['keep'][0]} out from the wall, {v:.2f} mm3 into A, wings or the folded stand")
pp = LAY["ports"]
dmin = min(math.hypot(a["x"] - b["x"], a["f"] - b["f"]) for i, a in enumerate(pp) for b in pp[i + 1:])
add("rear ports", "neighbours", dmin >= 19.0, f"closest centres {dmin:.1f} mm: 17 AF nuts (19.6 across corners) pass flat to flat; flanges 17.3 max")

# ---------------- 2. Starlink plug ----------------
for sx, lab in ((1, "round DC jack (x +10.5)"), (-1, "Ethernet side (x -10.5), if the plug were there")):
    pl = cq.Solid.makeCylinder(6.75, 34.5, V(sx * 10.5, 12.5, z(7.1)), V(0, -1, 0))
    v = sum(vol(pl, S[k]) for k in ("A_base", "adapter", "well_cover", "A_lid"))
    add("Starlink DC", "plug 13.5 dia x 34.5, " + lab, v < 1e-3, f"{v:.3f} mm3 into A base, adapter, cap or lid")
# slide-on: the plug stays in the dish while A travels 25 mm
worst = 0.0
for t in np.arange(0, 25.01, 2.5):
    pl = cq.Solid.makeCylinder(6.75, 34.5, V(10.5, 12.5 + t, z(7.1)), V(0, -1, 0))
    worst = max(worst, sum(vol(pl, S[k]) for k in ("A_base", "adapter", "well_cover")))
add("Starlink DC", "A slides 25 mm onto the dish with the plug already in", worst < 1e-3, f"worst {worst:.3f} mm3 over 11 positions")
sl = AC["dc_slot"]["box"]
cab = box([sl[0] + 1.75, sl[1] - 1.75, sl[2] + 2, sl[3] - 2, 6.0, 30.0])
v = vol(cab, S["well_cover"]) + vol(cab, base)
hit = [k for k, s in others_A.items() if vol(cab, s) > 1e-3]
add("Starlink DC", "cable up through the cap's slot", v < 1e-3 and not hit, f"4.5 mm cable column f 6-30: shell {v:.2f} mm3, parts {hit or 'none'}")
cap_in = box([-26.0, 25.0, -40.0, -6.5, 5.2, 14.9])
add("Starlink DC", "room under the cap", vol(cap_in, S["well_cover"]) < 1e-3, "51 x 33.5 x 9.7 clear above the floor (plus the 5 mm deep well): the cable's S-bend from x +10.5 to the slot at x -10 has R 8-12")
info("Starlink DC", "plug size", "Adi, 13 Nov: the bought cable's plug is the same as Starlink's own (34.45 long). 5.5 x 2.1 vs 2.5 pin: try it in the Mini before wiring")

# ---------------- 3. Powerpoles ----------------
pc, TY, ppf, SEAM = Dv["pp_c"], P["TY"], Dv["ppf"], P["SEAM"]
hsA = box([pc - 4.2, pc + 4.2, TY + 0.01, TY + 24.6, ppf, ppf + 15.8])
v = vol(hsA, base)
add("Powerpole, A ear", "housing pair 8.4 x 15.8 x 24.6 in the window", v < 1e-3, f"{v:.2f} mm3 into the A base")
# clearance round the housing in the window
cl = []
for dx, df in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    r = 0.0
    while r < 3 and not inside(base, pc + dx * (4.2 + r), TY + 1.5, ppf + 7.9 + df * (7.9 + r)):
        r += 0.02
    cl.append(round(r, 2))
add("Powerpole, A ear", "window fit", all(0.1 <= c <= 0.8 for c in cl), f"gap to the window: x {cl[0]} / {cl[1]}, height {cl[2]} / {cl[3]} mm (glued; 0.1-0.5 wanted)")
# wire path: from the housing's rear into A's cavity
ys = np.arange(TY + 25.0, P["Y_TOP"] - 0.5, 0.25)
free_y = [y for y in ys if not inside(base, pc, y, ppf + 7.9)]
xs = np.arange(pc, Dv["A_HALF"] - 8, -0.25)
best = None
for y in free_y:
    for f in np.arange(ppf + 1, ppf + 15, 1.0):
        if all(not inside(base, x, y, f) for x in xs):
            best = (round(float(y), 1), round(float(f), 1)); break
    if best: break
add("Powerpole, A ear", "wires from the ear into A", best is not None and len(free_y) * 0.25 >= 6.0,
    f"{len(free_y) * 0.25:.1f} mm free behind the housing; open passage into A's cavity " + (f"at y {best[0]}, f {best[1]}" if best else "NOT FOUND"))
for wn, sx in (("wing_base", 1), ("wing_L_base", -1)):
    b = BC["pp_B"]["box"]
    hsB = box(sorted([sx * (pc - 4.2), sx * (pc + 4.2)]) + [TY - SEAM - 24.6, TY - SEAM - 0.01, ppf, ppf + 15.8])
    v = vol(hsB, S[wn])
    add("Powerpole, " + wn, "housing pair in the notch window", v < 1e-3, f"{v:.2f} mm3 into the wing base")
    ys = np.arange(TY - SEAM - 24.7, TY - SEAM - 45, -0.25)
    n_free = 0
    for y in ys:
        if inside(S[wn], sx * pc, y, ppf + 7.9):
            break
        n_free += 1
    add("Powerpole, " + wn, "wire room behind the housing", n_free * 0.25 >= 6.0, f"{n_free * 0.25:.1f} mm straight behind a 24.6 housing before the next wall or part")
info("Powerpole", "mating depth", "housings are glued in place while mated (guide step 11), so engagement is set on the real parts, not by the print")
info("Powerpole", "contacts", "30 A contacts take 12-16 AWG. Both halves are on 14 AWG pigtails (guide), never on the packs' 18 AWG leads directly")

# ---------------- 4. wing slide and lock ----------------
for wn in ("wing_base", "wing_L_base"):
    worst = 0.0
    for t in np.arange(0, P["SLIDE"] + 0.01, 2.0):
        worst = max(worst, vol(S[wn].translate(V(0, -t, 0)), base) + vol(S[wn].translate(V(0, -t, 0)), S["A_lid"]))
    add("wing slide", wn, worst < 1e-2, f"worst {worst:.3f} mm3 against A over the {P['SLIDE']} mm slide")

# ---------------- 5. inside A: connectors that are plugged or screwed after the stack is in ----------------
shell = [base, S["A_lid"], S["well_cover"]]
for k in ("pi_plug_room", "acc_gpio_jumpers", "acc_witty_vin", "acc_wago", "acc_wago_rear", "acc_relay_terminals", "acc_bme_stemma", "relay_jumper_room", "usb_cable_run", "starlink_cable_bay"):
    s = box(AC[k]["box"])
    v = sum(vol(s, h) for h in shell)
    hit = [o for o, so in others_A.items() if vol(s, so) > 1e-3]
    add("inside A", k, v < 1e-3 and not hit, f"{AC[k]['part'][:70]}: shell {v:.2f} mm3, parts {hit or 'none'}")
for k in ("acc_fuse_B", "acc_pp_B_leads", "leads_B"):
    s = box(BC[k]["box"])
    v = vol(s, S["wing_base"]) + vol(s, S["wing_lid"])
    add("inside the wing", k, v < 1e-3, f"{BC[k]['part'][:70]}: shell {v:.2f} mm3")
# Pi stack ports face +y: USB-A plug goes in along -y from the plug room
pi = AC["pi_stack"]["box"]; pr = AC["pi_plug_room"]["box"]
add("inside A", "USB-A plug lines up with the Pi", pr[3] >= pi[3] - 0.01 >= pr[2] or abs(pr[2] - pi[3]) < 0.01, f"plug room y {pr[2]}..{pr[3]} starts at the Pi's port edge y {pi[3]}; x {pr[0]}..{pr[1]} covers the USB stack at x +19")

# ---------------- report ----------------
fails = [r for r in rows if r[2] is False]
out = ["# TEDx port and connector audit", "", f"{sum(1 for r in rows if r[2] is not None)} checks, {len(fails)} failures. Swept through the STEP solids in `step/tedx/`.", "",
       "| Group | Check | Result | Detail |", "| --- | --- | --- | --- |"]
out += [f"| {g} | {n} | {'info' if ok is None else 'PASS' if ok else '**FAIL**'} | {d} |" for g, n, ok, d in rows]
(ROOT / "reports" / "tedx" / "PORT_AUDIT.md").write_text("\n".join(out) + "\n")
print(f"\n{sum(1 for r in rows if r[2] is not None)} checks, {len(fails)} failures")
