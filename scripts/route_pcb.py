"""Add the scripted copper to the generated board (kipython). Runs after gen_pcb.py.

Source: design/routing/copper.yaml (pours, planes, heat vias, via groups) and design/routing.yaml
(classes, Kelvin taps, keep-out lists). Order:
  1. In1.Cu becomes a power-plane layer (Specctra type power: the autorouter does not route on it)
  2. power pours (zones) per net and layer
  3. heat vias: a grid inside each listed FET tab / exposed GND pad
  4. via groups: stitching between a pour and its In2 copy, GND entry points
  5. keep-outs: no B.Cu tracks under the hot parts; no pour on the Kelvin tap end pads
  6. Kelvin taps: a stub track from each shunt pad (copper.yaml kelvin_stubs); the filter pads at the
     far end go on a temporary net per tap, so the autorouter treats each tap as its own net and
     cannot join it to a pour
  7. In1 GND plane, then the signals: Freerouting's session file design/routing/signals.ses is
     imported if it was made from this exact board (sha256 of the Specctra DSN in signals.dsn.sha256);
     `--autoroute` exports the DSN, runs Freerouting (headless, analytics off) and saves a new session
  8. temporary nets restored; GND Kelvin tracks and vias get pour keep-outs on the GND layers
  9. B.Cu GND plane, then fill every zone
Never edit the output; change the YAML and rebuild.
Usage: kipython route_pcb.py [--autoroute] [--passes N]
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
KICAD_OUT = Path(os.environ.get("DOME_KICAD", ROOT / "kicad"))
OFFSET = (100.0, 100.0)
ROUTING = ROOT / "design" / "routing"
FREEROUTING = Path.home() / ".local" / "share" / "freerouting"
FR_ENV = {"FREEROUTING__USAGE_AND_DIAGNOSTIC_DATA__DISABLE_ANALYTICS": "true",
          "FREEROUTING__ROUTER__FANOUT__ENABLED": "false",
          "FREEROUTING__ROUTER__OPTIMIZER__ENABLED": "false"}
DSN_WIDTH_MM = 0.4          # power classes route their thin branches at this width (main paths are pours)
LAYERS = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x + OFFSET[0]), mm(y + OFFSET[1]))


def rect_pts(r):
    x0, y0, x1, y1 = r
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def net_by_short(board):
    out = {}
    for n in board.GetNetInfo().NetsByNetcode().values():
        name = n.GetNetname()
        if name:
            out[name.split("/")[-1]] = n
    return out


def poly_set(shapes):
    """Union of point lists (board mm) as one SHAPE_POLY_SET: one zone per net, layer and priority
    (KiCad flags overlapping zones of equal priority)."""
    out = pcbnew.SHAPE_POLY_SET()
    for pts in shapes:
        one = pcbnew.SHAPE_POLY_SET()
        one.NewOutline()
        for x, y in pts:
            one.Append(mm(x + OFFSET[0]), mm(y + OFFSET[1]))
        out.BooleanAdd(one)
    out.Simplify()
    return out


def add_zone(board, net, layer, shapes, priority, d, name=""):
    """One zone per connected piece of the union (a zone keeps a single outline)."""
    union = poly_set(shapes)
    made = []
    for i in range(union.OutlineCount()):
        z = pcbnew.ZONE(board)
        z.SetLayer(LAYERS[layer])
        z.SetNet(net)
        piece = pcbnew.SHAPE_POLY_SET()
        piece.AddOutline(union.Outline(i))
        for h in range(union.HoleCount(i)):
            piece.AddHole(union.Hole(i, h))
        z.Outline().Append(piece)
        z.SetAssignedPriority(priority)
        z.SetMinThickness(mm(d.get("min_width_mm", 0.25)))
        z.SetThermalReliefGap(mm(d.get("thermal_gap_mm", 0.4)))
        z.SetThermalReliefSpokeWidth(mm(d.get("spoke_width_mm", 0.8)))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        if name:
            z.SetZoneName(name)
        board.Add(z)
        made.append(z)
    return made


def add_keepout(board, name, layers, pts, tracks=False, vias=False, pour=False):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(LAYERS[l])
    z.SetLayerSet(ls)
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(mm(x + OFFSET[0]), mm(y + OFFSET[1]))
    z.SetDoNotAllowTracks(tracks)
    z.SetDoNotAllowVias(vias)
    z.SetDoNotAllowZoneFills(pour)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    board.Add(z)
    return z


def add_via(board, net, x, y, size, locked=True):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pt(x, y))
    v.SetWidth(mm(size[0]))
    v.SetDrill(mm(size[1]))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetNet(net)
    v.SetLocked(locked)
    board.Add(v)
    return v


def grid(g):
    x0, y0, x1, y1 = g["rect"]
    nx, ny = g.get("nx", 1), g.get("ny", 1)
    for i in range(nx):
        for j in range(ny):
            yield (x0 + (x1 - x0) * i / (nx - 1) if nx > 1 else (x0 + x1) / 2,
                   y0 + (y1 - y0) * j / (ny - 1) if ny > 1 else (y0 + y1) / 2)


def pad_vias(board, ref, num, size, pitch):
    """Vias on a grid inside a pad's own polygon (0.3 mm in from its edge)."""
    fp = board.FindFootprintByReference(ref)
    pad = [p for p in fp.Pads() if p.GetNumber() == num][0]
    shape = pad.GetEffectivePolygon(pcbnew.F_Cu)
    bb = pad.GetBoundingBox()
    x0, y0 = pcbnew.ToMM(bb.GetLeft()) - OFFSET[0], pcbnew.ToMM(bb.GetTop()) - OFFSET[1]
    x1, y1 = pcbnew.ToMM(bb.GetRight()) - OFFSET[0], pcbnew.ToMM(bb.GetBottom()) - OFFSET[1]
    inset = size[0] / 2 + 0.3
    nx = max(1, int((x1 - x0 - 2 * inset) / pitch) + 1)
    ny = max(1, int((y1 - y0 - 2 * inset) / pitch) + 1)
    cx0 = (x0 + x1) / 2 - (nx - 1) * pitch / 2
    cy0 = (y0 + y1) / 2 - (ny - 1) * pitch / 2
    n = 0
    for i in range(nx):
        for j in range(ny):
            x, y = cx0 + i * pitch, cy0 + j * pitch
            inside = all(shape.Contains(pt(x + dx, y + dy)) for dx, dy in
                         ((inset, 0), (-inset, 0), (0, inset), (0, -inset)))
            if inside:
                add_via(board, pad.GetNet(), x, y, size)
                n += 1
    return n


def main():
    data = json.loads((BUILD / "board.json").read_text())
    r, cu = data["routing"], data["copper"]
    pcb = KICAD_OUT / f"{data['project']}.kicad_pcb"
    board = pcbnew.LoadBoard(str(pcb))
    if any(not z.GetIsRuleArea() for z in board.Zones()) or len(board.GetTracks()):
        sys.exit("route_pcb: the board already has copper; regenerate it first (build.py pcb noroute)")
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    nets = net_by_short(board)
    d = cu.get("defaults", {})
    counts = {"zones": 0, "vias": 0, "keepouts": 0}

    groups = {}
    for z in cu.get("zones", []):
        shapes = [rect_pts(x) for x in z.get("rects", [])] + z.get("polys", [])
        if "rect" in z:
            shapes.append(rect_pts(z["rect"]))
        groups.setdefault((z["net"], z["layer"], z.get("priority", 10)), []).extend(shapes)
    for (net, layer, prio), shapes in groups.items():
        counts["zones"] += len(add_zone(board, nets[net], layer, shapes, prio, d))

    va = r.get("via_arrays", {})
    size, pitch = va.get("via", [0.6, 0.3]), va.get("pitch_mm", 1.0)
    for ref, spec in {**cu.get("tab_vias", {}), **cu.get("gnd_pad_vias", {})}.items():
        counts["vias"] += pad_vias(board, ref, spec["pad"], size, pitch)

    for g in cu.get("via_groups", []):
        net = nets[g["net"]]
        pts = list(grid(g["grid"])) if "grid" in g else [tuple(p) for p in g["points"]]
        for x, y in pts:
            add_via(board, net, x, y, g.get("size", size))
            counts["vias"] += 1

    # no B.Cu tracks under the hot parts (courtyard box)
    for ref in r.get("bottom_keepout_under", []):
        fp = board.FindFootprintByReference(ref)
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        add_keepout(board, f"NO_BOTTOM_TRACKS_{ref}", ["B.Cu"], rect_pts(box_mm(bb)), tracks=True)
        counts["keepouts"] += 1

    for g in cu.get("gnd_pours", []):
        counts["zones"] += len(add_zone(board, nets["GND"], "F.Cu", [rect_pts(x) for x in g["rects"]], 15, d))
    for k in cu.get("kelvin_keepouts", []):
        add_keepout(board, k["name"], ["F.Cu"], rect_pts(k["rect"]), pour=True)
        counts["keepouts"] += 1

    temp = kelvin_taps(board, r, cu, nets, counts)

    planes = {}
    for p in cu.get("planes", []):
        planes.setdefault((p["net"], p["layer"], p.get("priority", 0)), []).append(rect_pts(p["rect"]))
    for (net, layer, prio), shapes in planes.items():
        if layer == "In1.Cu":
            counts["zones"] += len(add_zone(board, nets[net], layer, shapes, prio, d))

    counts["fanout"] = gnd_fanout(board, r, cu, temp)
    scripted = {(v.GetPosition().x, v.GetPosition().y): (v.GetWidth(pcbnew.F_Cu), v.GetDrill(), v.GetNetCode())
                for v in board.GetTracks() if v.Type() == pcbnew.PCB_VIA_T}
    # GND test points on B.Cu join the B.Cu plane, which the router never sees: hide them from it
    tp_gnd = [p for fp in board.GetFootprints() if fp.IsFlipped() for p in fp.Pads() if p.GetNetname() == "GND"]
    for p in tp_gnd:
        p.SetNetCode(0)
    status = signals(board, "--autoroute" in sys.argv, counts)
    for p in tp_gnd:
        p.SetNet(nets["GND"])
    keep_scripted_vias(board, scripted, counts)

    restore(board, temp, counts)

    for (net, layer, prio), shapes in planes.items():
        if layer != "In1.Cu":
            counts["zones"] += len(add_zone(board, nets[net], layer, shapes, prio, d))

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(str(pcb))
    print(f"route_pcb: {counts['zones']} zones, {counts['vias']} vias ({counts['fanout']} GND fan-out), "
          f"{counts['keepouts']} keep-outs, {counts.get('stubs', 0)} Kelvin stubs; signals: {status}")
    if status.startswith("STALE") or status.startswith("MISSING"):
        sys.exit(1)


def box_mm(bb):
    return [pcbnew.ToMM(bb.GetLeft()) - OFFSET[0], pcbnew.ToMM(bb.GetTop()) - OFFSET[1],
            pcbnew.ToMM(bb.GetRight()) - OFFSET[0], pcbnew.ToMM(bb.GetBottom()) - OFFSET[1]]


def find_pad(board, spec):
    ref, num = spec.split(".")
    return [p for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == num][0]


def kelvin_taps(board, r, cu, nets, counts):
    """Stub + temporary net per tap. Returns {temp_name: (real NETINFO, [pads], is_gnd)}."""
    stubs = cu.get("kelvin_stubs", {})
    temp = {}
    ns = board.GetDesignSettings().m_NetSettings
    for k in r.get("kelvin", []):
        for start, ends in k["taps"].items():
            ends = [ends] if isinstance(ends, str) else ends
            sp = find_pad(board, start)
            real = sp.GetNet()
            name = "KELVIN_" + start.replace(".", "_")
            tnet = pcbnew.NETINFO_ITEM(board, name)
            board.Add(tnet)
            pads = [find_pad(board, e) for e in ends]
            for p in pads:
                p.SetNet(tnet)
            st = stubs.get(start)
            if st:
                x0, y0, x1, y1 = box_mm(sp.GetBoundingBox())
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                a, b = {"left": ((x0 + 0.2, cy), (x0 - st["len"], cy)),
                        "right": ((x1 - 0.2, cy), (x1 + st["len"], cy)),
                        "top": ((cx, y0 + 0.2), (cx, y0 - st["len"])),
                        "bottom": ((cx, y1 - 0.2), (cx, y1 + st["len"]))}[st["edge"]]
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pt(*a))
                t.SetEnd(pt(*b))
                t.SetWidth(mm(0.25))
                t.SetLayer(pcbnew.F_Cu)
                t.SetNet(tnet)
                t.SetLocked(True)
                board.Add(t)
                counts["stubs"] = counts.get("stubs", 0) + 1
                if st.get("via"):
                    add_via(board, tnet, b[0], b[1], [0.6, 0.3])
                    counts["vias"] += 1
            temp[name] = (real, pads, real.GetNetname() == "GND")
    ns.SetNetclassPatternAssignment("KELVIN_*", "SENSE")
    ns.RecomputeEffectiveNetclasses()
    return temp


def data_classes(board):
    return json.loads((BUILD / "board.json").read_text())["routing"]["classes"]


def keep_scripted_vias(board, scripted, counts):
    """The session import rebuilds every via from the router's padstacks: put the scripted vias'
    sizes back (and re-add any the router dropped)."""
    seen = set()
    for v in board.GetTracks():
        if v.Type() != pcbnew.PCB_VIA_T:
            continue
        key = (v.GetPosition().x, v.GetPosition().y)
        if key in scripted:
            w, drill, _ = scripted[key]
            v.SetWidth(w)
            v.SetDrill(drill)
            v.SetLocked(True)
            seen.add(key)
    for key, (w, drill, code) in scripted.items():
        if key not in seen:
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(*key))
            v.SetWidth(w)
            v.SetDrill(drill)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetNetCode(code)
            v.SetLocked(True)
            board.Add(v)
    counts["vias"] = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)


def gnd_fanout(board, r, cu, temp):
    """One GND via per F.Cu GND SMD pad that has none: tried at the pad's edges, outward first, and
    kept only if it clears every other-net pad, via, track and F.Cu pour outline by the design
    clearance (0.5 mm to the high-voltage group) and every hole by 0.5 mm. Returns the count."""
    size = (0.6, 0.3)
    clr, hv_clr = 0.22, 0.52
    hv_classes = {n for n, c in r["classes"].items() if "hv_copper_clearance_mm" in c}
    kelvin_end = {p.m_Uuid.AsString() for _, pads, _ in temp.values() for p in pads}
    gnd = board.FindNet("GND")
    pads = list(board.GetPads())          # every layer: a via also meets the B.Cu test points
    zones = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetLayer() == pcbnew.F_Cu]
    blockers = [z for z in board.Zones() if z.GetIsRuleArea() and (z.GetDoNotAllowVias() or z.GetDoNotAllowZoneFills())]
    vias = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    tracks = [t for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    holes = [p for p in board.GetPads() if p.HasHole()]

    def is_hv(item):
        return item.GetNetClassName() in hv_classes if hasattr(item, "GetNetClassName") else False

    def ok(x, y):
        c = pcbnew.SHAPE_CIRCLE(pt(x, y), mm(size[0] / 2))
        P = pt(x, y)
        for q in pads:
            if q.GetNetCode() == gnd.GetNetCode() and q.m_Uuid.AsString() not in kelvin_end:
                continue
            d = hv_clr if is_hv(q) else clr
            for L in (pcbnew.F_Cu, pcbnew.B_Cu):
                if q.IsOnLayer(L) and q.GetEffectiveShape(L).Collide(c, mm(d)):
                    return f"pad {q.GetParentFootprint().GetReference()}.{q.GetNumber()}"
        for q in holes:
            if (pcbnew.ToMM(q.GetPosition().x - P.x) ** 2 + pcbnew.ToMM(q.GetPosition().y - P.y) ** 2) ** 0.5 \
                    < pcbnew.ToMM(max(q.GetDrillSize().x, q.GetDrillSize().y)) / 2 + size[1] / 2 + 0.5:
                return "hole"
        for v in vias:
            dist = (pcbnew.ToMM(v.GetPosition().x - P.x) ** 2 + pcbnew.ToMM(v.GetPosition().y - P.y) ** 2) ** 0.5
            if dist < pcbnew.ToMM(v.GetDrill()) / 2 + size[1] / 2 + 0.5:
                return "via hole"
            if v.GetNetCode() != gnd.GetNetCode() and \
                    dist < pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)) / 2 + size[0] / 2 + (hv_clr if is_hv(v) else clr):
                return "via"
        for t in tracks:
            if t.GetNetCode() != gnd.GetNetCode() and t.GetEffectiveShape(t.GetLayer()).Collide(
                    c, mm(hv_clr if is_hv(t) else clr)):
                return "track"
        for z in zones:
            if z.GetNetCode() != gnd.GetNetCode() and z.Outline().Collide(c, mm(hv_clr if is_hv(z) else clr)):
                return "zone " + z.GetNetname().split("/")[-1]
        for z in blockers:
            if z.Outline().Collide(c, 0):
                return "keepout " + z.GetZoneName()
        edge = board.GetBoardEdgesBoundingBox()
        return "" if edge.Contains(pt(x - 0.8, y - 0.8)) and edge.Contains(pt(x + 0.8, y + 0.8)) else "edge"

    n = 0
    for p in pads:
        if p.GetNetCode() != gnd.GetNetCode() or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD \
                or not p.IsOnLayer(pcbnew.F_Cu):
            continue
        if p.m_Uuid.AsString() in kelvin_end or p.GetParentFootprint().IsFlipped():
            continue
        shape = p.GetEffectiveShape(pcbnew.F_Cu)
        if any(v.GetNetCode() == gnd.GetNetCode() and shape.Collide(
                pcbnew.SHAPE_CIRCLE(v.GetPosition(), v.GetWidth(pcbnew.F_Cu) // 2), 0) for v in vias):
            continue
        x0, y0, x1, y1 = box_mm(p.GetBoundingBox())
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        fc = p.GetParentFootprint().GetPosition()
        fx, fy = pcbnew.ToMM(fc.x) - OFFSET[0], pcbnew.ToMM(fc.y) - OFFSET[1]
        r_ = size[0] / 2 - 0.05                          # overlaps the pad edge by 0.05 mm
        cands = []
        for t in (0.5, 0.25, 0.75, 0.0, 1.0):
            cands += [(cx + (dx and dx * ((x1 - x0) / 2 + r_)) + (0 if dx else (t - 0.5) * (x1 - x0)),
                       cy + (dy and dy * ((y1 - y0) / 2 + r_)) + (0 if dy else (t - 0.5) * (y1 - y0)))
                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        cands.sort(key=lambda q: -((q[0] - fx) ** 2 + (q[1] - fy) ** 2))     # outward from the part first
        why = []
        for x, y in cands:
            why.append(ok(x, y))
            if not why[-1]:
                vias.append(add_via(board, gnd, x, y, size))
                n += 1
                break
        else:
            ref = f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}"
            if os.environ.get("DEBUG_FANOUT") in (ref, "all"):
                print("fan-out failed", ref, sorted(set(why)))
    return n


def dsn_hash(path):
    """sha256 of the DSN without its header line (which carries the file name and date)."""
    text = Path(path).read_text().splitlines()
    return hashlib.sha256("\n".join(l for l in text if "(pcb " not in l and "host_version" not in l)
                          .encode()).hexdigest()


def export_dsn(board, dsn):
    """Specctra DSN of the board as the router should see it. Power classes route their thin branches
    at DSN_WIDTH_MM (their main paths are pours); the high-voltage group's 0.5 mm spacing is a custom
    DRC rule the DSN cannot carry, so it becomes the class clearance; every clearance gets +0.02 mm so
    the router's rounding never lands under the DRC limit. KiCad exports every rule area as a full
    keep-out, so only track/via keep-outs are left in (not the plate-pocket markers or no-pour areas).
    The board is put back as it was afterwards."""
    ns = board.GetDesignSettings().m_NetSettings
    hv = {n for n, c in data_classes(board).items() if "hv_copper_clearance_mm" in c}
    saved = {}
    for name, nc in list(ns.GetNetclasses().items()) + [("Default", ns.GetDefaultNetclass())]:
        name = str(name)
        saved[name] = (nc.GetTrackWidth(), nc.GetClearance())
        if name.startswith("PWR_"):
            nc.SetTrackWidth(mm(DSN_WIDTH_MM))
        clr = 0.5 if name in hv else pcbnew.ToMM(nc.GetClearance())
        nc.SetClearance(mm(clr + 0.02))
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    hidden = [z for z in board.Zones() if z.GetIsRuleArea()
              and not (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias())]
    for z in hidden:
        board.Remove(z)
    ok = pcbnew.ExportSpecctraDSN(board, str(dsn))
    for z in hidden:
        board.Add(z)
    for name, (w, c) in saved.items():
        nc = ns.GetDefaultNetclass() if name == "Default" else ns.GetNetclasses()[name]
        nc.SetTrackWidth(w)
        nc.SetClearance(c)
    if not ok:
        raise RuntimeError("DSN export failed")


def freerouting(dsn, ses, passes, log):
    """One Freerouting run (headless, analytics off; its own job timeout is 12 h). Returns the last pass's
    unrouted count (None if it wrote no session)."""
    if ses.exists():
        ses.unlink()
    cmd = [str(FREEROUTING / "java"), "-Xmx8g", "-jar", str(FREEROUTING / "freerouting-2.4.1.jar"),
           "--gui.enabled=false", "-de", str(dsn), "-do", str(ses), "-mp", str(passes)]
    start = log.stat().st_size if log.exists() else 0
    with log.open("a") as f:
        subprocess.run(cmd, env={**os.environ, **FR_ENV}, stdout=f, stderr=subprocess.STDOUT)
    text = log.read_text()[start:]
    left = [int(x) for x in __import__("re").findall(r"\((\d+) unrouted", text)]
    return (left[-1] if left else -1) if ses.exists() else None


def signals(board, autoroute, counts):
    """Import the Freerouting session made for this exact board; with --autoroute make it first, in
    chunks of --passes passes (default 3), up to --chunks (default 10), re-importing after each chunk
    so a stopped run never loses the routing done so far."""
    BUILD.mkdir(parents=True, exist_ok=True)
    dsn = BUILD / "signals.dsn"
    export_dsn(board, dsn)
    h = dsn_hash(dsn)
    ses, hfile = ROUTING / "signals.ses", ROUTING / "signals.dsn.sha256"
    if autoroute:
        arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
        passes, chunks = arg("--passes", 3), arg("--chunks", 10)
        log = BUILD / "freerouting.log"
        log.write_text("")
        ROUTING.mkdir(parents=True, exist_ok=True)
        best = None
        for k in range(chunks):
            out = BUILD / f"signals_{k}.ses"
            left = freerouting(dsn, out, passes, log)
            print(f"  autoroute chunk {k + 1}/{chunks}: "
                  f"{'no session written' if left is None else f'{left} unrouted'}", flush=True)
            if left is None:
                if k == 0:
                    raise RuntimeError("Freerouting wrote no session; see build/freerouting.log")
                break
            ses.write_text(out.read_text())
            hfile.write_text(h + "\n")
            for t in list(board.GetTracks()):       # the session carries every wire and via, fixed ones too
                board.Remove(t)
            if not pcbnew.ImportSpecctraSES(board, str(out)):
                raise RuntimeError("SES import failed")
            if left == 0 or (best is not None and left >= best):
                break
            best = left
            export_dsn(board, dsn)
        for t in list(board.GetTracks()):           # start clean: the final session is imported below
            board.Remove(t)
        return signals_import(board, ses, counts)
    if not ses.exists():
        return "MISSING: run `make autoroute`"
    if hfile.read_text().strip() != h:
        return "STALE: the board changed since design/routing/signals.ses was made; run `make autoroute`"
    return signals_import(board, ses, counts)


def signals_import(board, ses, counts):
    if not pcbnew.ImportSpecctraSES(board, str(ses)):
        raise RuntimeError("SES import failed")
    n = sum(1 for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T)
    counts["vias"] = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    return f"imported {ses.relative_to(ROOT)} ({n} track segments)"


def restore(board, temp, counts):
    """Temporary Kelvin nets back to their real nets. GND taps: their tracks and vias must not join the
    GND planes or pours, so each gets a no-pour keep-out on every layer it would otherwise touch."""
    by_name = {}
    for t in board.GetTracks():
        by_name.setdefault(t.GetNetname(), []).append(t)
    for name, (real, pads, is_gnd) in temp.items():
        for p in pads:
            p.SetNet(real)
        for i, t in enumerate(by_name.get(name, [])):
            t.SetNet(real)
            if not is_gnd:
                continue
            if t.Type() == pcbnew.PCB_VIA_T:
                x, y = pcbnew.ToMM(t.GetPosition().x) - OFFSET[0], pcbnew.ToMM(t.GetPosition().y) - OFFSET[1]
                add_keepout(board, f"{name}_V{i}", ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"],
                            rect_pts([x - 0.65, y - 0.65, x + 0.65, y + 0.65]), pour=True)
            else:
                ax, ay = pcbnew.ToMM(t.GetStart().x) - OFFSET[0], pcbnew.ToMM(t.GetStart().y) - OFFSET[1]
                bx, by = pcbnew.ToMM(t.GetEnd().x) - OFFSET[0], pcbnew.ToMM(t.GetEnd().y) - OFFSET[1]
                add_keepout(board, f"{name}_T{i}", [board.GetLayerName(t.GetLayer())],
                            seg_poly(ax, ay, bx, by, pcbnew.ToMM(t.GetWidth()) / 2 + 0.35), pour=True)
            counts["keepouts"] += 1
        board.Remove(board.FindNet(name))


def seg_poly(ax, ay, bx, by, r):
    import math
    dx, dy = bx - ax, by - ay
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n * r, dy / n * r
    return [(ax - ux - uy, ay - uy + ux), (bx + ux - uy, by + uy + ux),
            (bx + ux + uy, by + uy - ux), (ax - ux + uy, ay - uy - ux)]


if __name__ == "__main__":
    main()
