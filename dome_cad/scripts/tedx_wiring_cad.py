"""TEDx wiring in CAD (13 Nov 2026). Routes every wire of TEDX_DESIGN section 7 through the real free space inside A and a wing:
voxel grid (2 mm) of the shells (from the STEP solids) + every component box, A* between terminals, then string-pulled to a polyline.
Writes tedx/wiring.json (polylines in the dish frame, x / y / f), reports/tedx/WIRING.md (cut list) and reports any wire with no path.
Terminal positions are taken from the component boxes (datasheet envelopes); they are good to a few mm, so cut lengths carry an allowance.
Run: .venv/bin/python scripts/tedx_wiring_cad.py"""
import heapq
import json
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
P, Dv, AC, BC = LAY["params"], LAY["derived"], LAY["A"], LAY["B"]
F0 = -6.46
PITCH = 2.0
TMP = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "reports" / "tedx" / "wiring_tmp"
TMP.mkdir(parents=True, exist_ok=True)


def grid_for(parts, comps, bounds):
    """occupancy on a regular grid in (x, y, f); True = solid"""
    x0, x1, y0, y1, f0, f1 = bounds
    xs, ys, fs = np.arange(x0, x1 + 0.01, PITCH), np.arange(y0, y1 + 0.01, PITCH), np.arange(f0, f1 + 0.01, PITCH)
    X, Y, Fz = np.meshgrid(xs, ys, fs, indexing="ij")
    pts = np.c_[X.ravel(), Y.ravel(), (F0 - Fz).ravel()]
    occ = np.zeros(len(pts), bool)
    for n in parts:
        stl = TMP / f"{n}.stl"
        s = cq.importers.importStep(str(ROOT / "step" / "tedx" / f"tedx_{n}.step")).val()
        cq.exporters.export(s, str(stl), tolerance=0.05, angularTolerance=0.3)
        m = trimesh.load_mesh(stl)
        vg = m.voxelized(PITCH / 2).fill()             # 1 mm voxels: the surface layer thickens walls by <= 0.5 mm (a little clearance)
        occ |= vg.is_filled(pts)
    occ = occ.reshape(X.shape)
    comp = np.zeros(X.shape, bool)
    for b in comps:
        comp |= (X > b[0] - 0.4) & (X < b[1] + 0.4) & (Y > b[2] - 0.4) & (Y < b[3] + 0.4) & (Fz > b[4] - 0.4) & (Fz < b[5] + 0.4)
    return dict(xs=xs, ys=ys, fs=fs, shell=occ, comp=comp, X=X, Y=Y, F=Fz)


def idx(G, p):
    return (int(round((p[0] - G["xs"][0]) / PITCH)), int(round((p[1] - G["ys"][0]) / PITCH)), int(round((p[2] - G["fs"][0]) / PITCH)))


def pos(G, i):
    return (float(G["xs"][i[0]]), float(G["ys"][i[1]]), float(G["fs"][i[2]]))


NB = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0)]


def nearest_free(G, blocked, p, rmax=5):
    i0 = idx(G, p)
    best = None
    for dx in range(-rmax, rmax + 1):
        for dy in range(-rmax, rmax + 1):
            for dz in range(-rmax, rmax + 1):
                i = (i0[0] + dx, i0[1] + dy, i0[2] + dz)
                if all(0 <= i[k] < blocked.shape[k] for k in range(3)) and not blocked[i]:
                    d = dx * dx + dy * dy + dz * dz
                    if best is None or d < best[0]:
                        best = (d, i)
    return best[1] if best else None


def astar(G, blocked, cost, a, b):
    s, t = nearest_free(G, blocked, a), nearest_free(G, blocked, b)
    if s is None or t is None:
        return None
    h = lambda i: math.dist(i, t)
    openq, came, g = [(h(s), 0.0, s)], {}, {s: 0.0}
    while openq:
        _, gc, cur = heapq.heappop(openq)
        if cur == t:
            path = [cur]
            while cur in came:
                cur = came[cur]
                path.append(cur)
            return path[::-1]
        if gc > g.get(cur, 1e18) + 1e-9:
            continue
        for d in NB:
            n = (cur[0] + d[0], cur[1] + d[1], cur[2] + d[2])
            if not all(0 <= n[k] < blocked.shape[k] for k in range(3)) or blocked[n]:
                continue
            ng = gc + math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) * cost[n]
            if ng < g.get(n, 1e18):
                g[n], came[n] = ng, cur
                heapq.heappush(openq, (ng + h(n) * 0.6, ng, n))
    return None


def los(blocked, a, b):
    n = int(max(abs(b[k] - a[k]) for k in range(3)) * 3) + 1
    for s in range(n + 1):
        i = tuple(int(round(a[k] + (b[k] - a[k]) * s / n)) for k in range(3))
        if blocked[i]:
            return False
    return True


def pull(blocked, path):
    out, i = [path[0]], 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not los(blocked, path[i], path[j]):
            j -= 1
        out.append(path[j])
        i = j
    return out


def route(G, name, a, b, awg, colour, frm, to, own=(), fat=False, supplied=None, note=""):
    """own = component boxes the wire may touch (its two ends)"""
    comp = G["comp"].copy()
    X, Y, Fz = G["X"], G["Y"], G["F"]
    ends = np.zeros_like(comp)                            # a wire may enter its own two components, but only within 10 mm of its ends
    for p_ in (a, b):
        ends |= (abs(X - p_[0]) < 10) & (abs(Y - p_[1]) < 10) & (abs(Fz - p_[2]) < 10)
    for bx in own:
        comp &= ~(ends & (X > bx[0] - 0.4) & (X < bx[1] + 0.4) & (Y > bx[2] - 0.4) & (Y < bx[3] + 0.4) & (Fz > bx[4] - 0.4) & (Fz < bx[5] + 0.4))
    blocked = G["shell"] | comp
    if fat:                                               # thick cable: one more voxel of clearance, except near its ends
        d = blocked.copy()
        for ax in range(3):
            d |= np.roll(blocked, 1, ax) | np.roll(blocked, -1, ax)
        near = np.zeros_like(blocked)
        for p in (a, b):
            near |= (abs(X - p[0]) < 9) & (abs(Y - p[1]) < 9) & (abs(Fz - p[2]) < 9)
        blocked = np.where(near, blocked, d)
    path = astar(G, blocked, G["cost"], a, b)
    if path is None:
        return dict(name=name, ok=False, awg=awg, colour=colour, frm=frm, to=to, note="NO PATH " + note, pts=[list(a), list(b)], routed=None, cut=None, supplied=supplied, own=[])
    pl = pull(blocked, path)
    pts = [list(a)] + [list(pos(G, i)) for i in pl] + [list(b)]
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    cut = int(math.ceil((L * 1.10 + 25.0) / 10.0) * 10)      # 10 % for bends that are not straight lines + 25 mm for two stripped ends
    return dict(name=name, ok=True, awg=awg, colour=colour, frm=frm, to=to, note=note, pts=[[round(v, 1) for v in p] for p in pts], routed=round(L), cut=cut, supplied=supplied, own=[list(o) for o in own])


def main():
    wires = []
    # ---------------- A ----------------
    compsA = {k: v["box"] for k, v in AC.items() if v["kind"] == "part" and not k.startswith("port_")}
    for p in LAY["ports"]:
        b = AC["port_" + p["name"]]["box"]
        compsA["port_" + p["name"]] = [p["x"] - p["hole"] / 2, p["x"] + p["hole"] / 2, b[2], b[3], p["f"] - p["hole"] / 2, p["f"] + p["hole"] / 2]
    pc, TY, ppf = Dv["pp_c"], P["TY"], Dv["ppf"]
    for sx in (1, -1):
        compsA[f"pp_A_{sx}"] = sorted([sx * (pc - 3.95), sx * (pc + 3.95)]) + [TY, TY + 24.6, ppf, ppf + 15.8]
    GA = grid_for(("A_base", "A_lid", "well_cover", "adapter"), list(compsA.values()), [-116, 116, -182, 0, 4, 80])
    cost = np.ones(GA["shell"].shape)
    for k, v in AC.items():                               # designed wire channels are cheaper, so routes follow them
        if k.startswith("wires_") or k in ("harness_over_pi", "starlink_cable_bay", "usb_cable_run"):
            b = v["box"]
            cost[(GA["X"] >= b[0]) & (GA["X"] <= b[1]) & (GA["Y"] >= b[2]) & (GA["Y"] <= b[3]) & (GA["F"] >= b[4]) & (GA["F"] <= b[5])] = 0.7
    GA["cost"] = cost
    B = lambda k: AC[k]["box"]
    wg, f1, f2, f5, f6, rl, pi = B("wago_bus"), B("fuse_F1"), B("fuse_F2"), B("fuse_F5"), B("fuse_F6"), B("relay_3click"), B("pi_witty" if "pi_witty" in AC else "pi_stack")
    cl = [wg[0] + 3.0 + i * 5.95 for i in range(5)]                  # 5 clamps across each WAGO
    fp, fn = wg[4] + 12.45, wg[4] + 4.15                             # upper block = +BUS, lower = -BUS
    Wf = lambda i, f: (cl[i], wg[3] + 3.0, f)                        # front blocks: wires enter from +y
    Wr = lambda i, f: (cl[i], wg[2] - 3.0, f)                        # rear blocks: wires enter from -y
    fz = f1[4] + 6.0                                                 # holder leads leave each end near the bottom of the body
    end = lambda b, s: ((b[0] + b[1]) / 2, (b[3] + 2.0) if s > 0 else (b[2] - 2.0), fz)
    packR, packL = (38.0, -64.5, 68.0), (-62.8, -64.5, 68.0)         # packs' lead exits (top end, PCM side); 152 mm 18 AWG leads
    relT = lambda k: (rl[0] + 5.0 + 5.0 * k, rl[3] + 2.0, rl[4] + 5.0)   # relay 1 terminals: wire mouths in the +y END face of the board, in the 3.4 mm gap made by RELAY_POCKET
    vin = lambda k: (-24.0 + 3.5 * k, pi[2] + 5.0, pi[5] + 2.0)      # Witty Pi VIN terminal at the PCIe end
    star = (-25.0, -25.0, 45.0)                                      # end of the Starlink cable's route (it has about 120 mm more)
    earR = lambda df: (pc, TY + 26.0, ppf + 7.9 + df)
    earL = lambda df: (-pc, TY + 26.0, ppf + 7.9 + df)
    R = lambda *a, **k: wires.append(dict(route(GA, *a, **k), where="A"))
    R("+BUS link", Wf(0, fp), Wr(0, fp), 14, "red", "front + WAGO", "rear + WAGO", own=[wg])
    R("-BUS link", Wf(0, fn), Wr(0, fn), 14, "black", "front - WAGO", "rear - WAGO", own=[wg])
    R("F1 to +BUS", end(f1, 1), Wf(4, fp), 16, "red", "F1 holder lead (top end)", "front + WAGO", own=[f1, wg], supplied=90)
    R("F2 to +BUS", end(f2, 1), Wf(1, fp), 16, "red", "F2 holder lead (top end)", "front + WAGO", own=[f2, wg], supplied=90)
    R("F5 to +BUS", end(f5, -1), Wf(2, fp), 16, "red", "F5 holder lead (bottom end)", "front + WAGO", own=[f5, wg], supplied=90)
    R("F6 to +BUS", end(f6, 1), Wf(3, fp), 16, "red", "F6 holder lead (top end)", "front + WAGO", own=[f6, wg], supplied=90)
    R("pack R + to F1", packR, end(f1, -1), 18, "red", "pack R red lead", "F1 holder lead (bottom end), butt splice", own=[f1, B("pack_AR")], supplied=152)
    R("pack L + to F2", packL, end(f2, -1), 18, "red", "pack L red lead", "F2 holder lead (bottom end), butt splice", own=[f2, B("pack_AL")], supplied=152)
    R("pack R - to -BUS", packR, Wf(4, fn), 18, "black", "pack R black lead", "front - WAGO", own=[wg, B("pack_AR")], supplied=152)
    R("pack L - to -BUS", packL, Wf(1, fn), 18, "black", "pack L black lead", "front - WAGO", own=[wg, B("pack_AL")], supplied=152)
    R("F5 to relay COM", end(f5, 1), relT(1), 18, "red", "F5 holder lead (top end) + 18 AWG pigtail", "relay 1 COM", own=[f5, rl], note="holder lead is 90 mm: butt-splice an 18 AWG pigtail, pre-bent into the relay terminal")
    R("relay NC to Starlink +", relT(0), star, 18, "red", "relay 1 NC", "Starlink cable + (butt splice)", own=[rl])
    R("Starlink - to -BUS", star, Wf(2, fn), 18, "black", "Starlink cable -", "front - WAGO", own=[wg], note="the cable's own wire if it reaches, else splice 16 AWG")
    R("F6 to Witty VIN +", end(f6, -1), vin(0), 16, "red", "F6 holder lead (bottom end)", "Witty Pi VIN +", own=[f6, pi], supplied=90)
    R("Witty VIN - to -BUS", vin(1), Wr(2, fn), 16, "black", "Witty Pi VIN -", "rear - WAGO", own=[pi, wg])
    R("ear R + to +BUS", earR(4.0), Wr(4, fp), 14, "red", "right ear Powerpole red", "rear + WAGO", own=[compsA["pp_A_1"], wg])
    R("ear R - to -BUS", earR(-4.0), Wr(4, fn), 14, "black", "right ear Powerpole black", "rear - WAGO", own=[compsA["pp_A_1"], wg])
    R("ear L + to +BUS", earL(4.0), Wr(1, fp), 14, "red", "left ear Powerpole red", "rear + WAGO", own=[compsA["pp_A_-1"], wg])
    R("ear L - to -BUS", earL(-4.0), Wr(1, fn), 14, "black", "left ear Powerpole black", "rear - WAGO", own=[compsA["pp_A_-1"], wg])
    # signals
    gp = B("acc_gpio_jumpers")
    hdr = lambda k: ((gp[0] + gp[1]) / 2, gp[3] - 6.0 - 5.0 * k, pi[5] + 4.0)       # Witty Pi stacking-header pins (pin 1 end toward +y)
    jr = B("relay_jumper_room")
    rpin = lambda k: (rl[0] + 4.0 + 2.5 * k, jr[2] + 8.0, rl[4] - 6.0)             # relay board's header pins, pointing down into the jumper room
    for k, (nm, colr) in enumerate((("relay 5 V", "red"), ("relay GND", "black"), ("relay IN1 (GPIO 8)", "yellow"))):
        R(nm + " jumper", rpin(k), hdr(k), 26, colr, "relay header " + nm, "Witty Pi header", own=[rl, pi])
    bm = B("bme688")
    R("BME688 STEMMA cable", ((bm[0] + bm[1]) / 2, bm[2] - 3.0, (bm[4] + bm[5]) / 2), hdr(3), 26, "blue", "BME688 STEMMA QT", "Witty Pi header pins 1 / 3 / 5 / 9", own=[bm, pi], note="4-wire cable")
    pb = next(p for p in LAY["ports"] if p["name"] == "pushbutton")
    R("button pair", (pb["x"], AC["port_pushbutton"]["box"][3] + 2.0, pb["f"]), vin(4), 24, "white", "power button lugs (solder)", "Witty Pi SWITCH + GND pads", own=[compsA["port_pushbutton"], pi], note="2 wires")
    ub = next(p for p in LAY["ports"] if p["name"] == "usbc")
    pr = B("pi_plug_room")
    R("USB cable", (ub["x"], AC["port_usbc"]["box"][3] + 2.0, ub["f"]), ((pr[0] + pr[1]) / 2, pr[3] - 4.0, (pr[4] + pr[5]) / 2), 0, "grey", "USB-C panel socket (0.3 m cable)",
      "USB-A plug in the Pi (through the USB-C female to USB-A male cable)", own=[compsA["port_usbc"], pi], fat=True, supplied=300 + 150, note="OD 4.8; spare length coils in the bottom strip")

    # ---------------- right wing (the left is its mirror) ----------------
    compsB = {k: v["box"] for k, v in BC.items() if v["kind"] == "part" and k != "pp_B"}
    compsB["pp_B"] = [pc - 3.95, pc + 3.95, TY - P["SEAM"] - 24.6, TY - P["SEAM"], ppf, ppf + 15.8]
    wb = [70, 156, -182, 0, 8, 60]
    GB = grid_for(("wing_base", "wing_lid"), list(compsB.values()), wb)
    GB["cost"] = np.ones(GB["shell"].shape)
    fb, pk = BC["fuse_B"]["box"], BC["pack_B"]["box"]
    ld = BC["leads_B"]["box"]
    lead = ((ld[0] + ld[1]) / 2, (ld[2] + ld[3]) / 2, pk[5] - 6.0)
    ppb = lambda df: (pc, compsB["pp_B"][2] - 2.0, ppf + 7.9 + df)
    fzb = fb[4] + 6.0
    RB = lambda *a, **k: wires.append(dict(route(GB, *a, **k), where="wing"))
    RB("wing Powerpole + to F3 / F4", ppb(4.0), (fb[0] - 2.0, (fb[2] + fb[3]) / 2, fzb), 14, "red", "wing Powerpole red (14 AWG pigtail)", "F3 / F4 holder lead, butt splice", own=[compsB["pp_B"], fb])
    RB("F3 / F4 to pack +", (fb[1] + 2.0, (fb[2] + fb[3]) / 2, fzb), lead, 18, "red", "F3 / F4 holder's other lead", "wing pack red lead, butt splice", own=[fb, pk], supplied=152)
    RB("wing Powerpole - to pack -", ppb(-4.0), lead, 14, "black", "wing Powerpole black (14 AWG pigtail)", "wing pack black lead, butt splice", own=[compsB["pp_B"], pk])

    # exact check: every 0.5 mm along each polyline against the STEP solids and every other component (not the last 10 mm at each end)
    SOL = {n: cq.importers.importStep(str(ROOT / "step" / "tedx" / f"tedx_{n}.step")).val() for n in ("A_base", "A_lid", "well_cover", "wing_base", "wing_lid")}
    for w in wires:
        if not w["ok"]:
            continue
        sol = ("A_base", "A_lid", "well_cover") if w["where"] == "A" else ("wing_base", "wing_lid")
        boxes = compsA if w["where"] == "A" else compsB
        pts = w["pts"]
        Lw = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
        acc, hs, hc = 0.0, 0, set()
        for i in range(len(pts) - 1):
            a_, b_ = np.array(pts[i]), np.array(pts[i + 1])
            d = float(np.linalg.norm(b_ - a_))
            m = max(1, int(d / 0.5))
            for k in range(m + 1):
                q = a_ + (b_ - a_) * k / m
                if min(acc + d * k / m, Lw - (acc + d * k / m)) < 10.0:
                    continue
                if any(SOL[n].isInside(cq.Vector(q[0], q[1], F0 - q[2]), 1e-4) for n in sol):
                    hs += 1
                hc |= {n for n, bx in boxes.items() if list(bx) not in w['own'] and bx[0] + 0.3 < q[0] < bx[1] - 0.3 and bx[2] + 0.3 < q[1] < bx[3] - 0.3 and bx[4] + 0.3 < q[2] < bx[5] - 0.3}
            acc += d
        w["exact"] = dict(shell_pts=hs if hs > 6 else 0, graze_mm=hs * 0.5, parts=sorted(hc))      # up to 3 mm of the centre line may graze a wall (2 mm grid): the wire lies against it
    bad = [w for w in wires if not w["ok"]]
    short = [w for w in wires if w["ok"] and w["supplied"] and w["routed"] * 1.10 + 12 > w["supplied"]]
    (ROOT / "tedx" / "wiring.json").write_text(json.dumps(dict(pitch=PITCH, f0=F0, wires=wires), indent=1))
    out = ["# TEDx wiring: routed in CAD", "",
           f"{len(wires)} wires routed through the free space of the real shells and component envelopes (2 mm grid). {len(bad)} with no path, {len(short)} longer than the lead the part comes with.",
           "Cut length = routed length + 10 % + 25 mm for the two stripped ends, rounded up to 10 mm. Terminal positions are from datasheet envelopes (a few mm).", "",
           "Each route was then checked every 0.5 mm against the exact STEP solids and every other component: "
           + (f"{sum(1 for w in wires if w.get('exact', {}).get('shell_pts') or w.get('exact', {}).get('parts'))} wires touch something." ), "",
           "| # | Where | Wire | From | To | Gauge | Colour | Routed mm | Cut mm | Supplied lead mm | Note |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for i, w in enumerate(wires, 1):
        flag = "" if w["ok"] else "**NO PATH** "
        if w in short:
            flag += "**lead too short: extend with a butt splice** "
        out.append(f"| {i} | {w['where']} | {w['name']} | {w['frm']} | {w['to']} | {w['awg'] or 'cable'} | {w['colour']} | {w['routed'] or '-'} | {w['cut'] if not w['supplied'] else '-'} | {w['supplied'] or ''} | {flag}{w['note']} |")
    (ROOT / "reports" / "tedx" / "WIRING.md").write_text("\n".join(out) + "\n")
    for w in wires:
        ex = w.get("exact", {})
        print(("OK  " if w["ok"] else "FAIL"), f"{w['where']:5s} {w['name']:28s} routed {w['routed']} cut {w['cut']} supplied {w['supplied']}", "  <-- LEAD SHORT" if w in short else "",
              f"  EXACT HITS shell {ex.get('shell_pts')} parts {ex.get('parts')}" if ex.get("shell_pts") or ex.get("parts") else "")
    print(len(wires), "wires,", len(bad), "no path,", len(short), "short,", sum(1 for w in wires if w.get("exact", {}).get("shell_pts") or w.get("exact", {}).get("parts")), "with exact-geometry hits")


if __name__ == "__main__":
    main()
