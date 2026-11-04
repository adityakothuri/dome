"""Routing gate (kipython). Audits the copper of kicad/<project>.kicad_pcb against
design/routing.yaml (via build/board.json) and runs the full KiCad DRC with schematic parity.

Checks:
  classes    every net named in routing.yaml exists and resolves to that class
  in1        no tracks or arcs on In1.Cu (solid GND plane)
  bottom     no B.Cu tracks inside the courtyard box of the `bottom_keepout_under` parts
  sw_vias    no vias on switch-node nets (the via_arrays.no_vias parts' SW pads)
  kelvin     each sense tap is its own track: from every tap end pad a path of tracks/vias of
             that net reaches the shunt pad without touching a zone fill or any other pad of
             the net; the end pads touch no zone fill of their net
  gnd_vias   GND vias near each gnd_entries part >= the count asked for
  widths     tracks of each class >= its min_mm (also a DRC rule, reported per class here)
  drc        errors / unconnected / parity from kicad-cli (with --refill-zones)
  dru_loaded the "DRU canary" rule fired (KiCad drops the whole rule file on one bad rule)

Usage: kipython check_route.py [--pre]   (--pre: placement stage, no copper yet; skips
the copper checks that need routing and does not fail on unconnected items)
Writes build/route_report.json. Exit 1 if any check fails.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
KICAD_OUT = Path(os.environ.get("DOME_KICAD", ROOT / "kicad"))
OFFSET = (100.0, 100.0)


def short(name):
    return name.split("/")[-1]


def bmm(v):
    return (pcbnew.ToMM(v.x) - OFFSET[0], pcbnew.ToMM(v.y) - OFFSET[1])


def pad_of(board, spec):
    ref, num = spec.split(".")
    fp = board.FindFootprintByReference(ref)
    pads = [p for p in fp.Pads() if p.GetNumber() == num] if fp else []
    return pads[0] if pads else None


def zone_touches(board, item, net, exclude=None):
    """True if any filled zone of `net` touches `item` on one of its copper layers. `exclude` (a pad):
    the pour may cover that pad itself (the shunt pad it feeds), so its area plus 0.3 mm is cut from
    the fill before the test."""
    shape_layers = [l for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu) if item.IsOnLayer(l)]
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetname() != net:
            continue
        for layer in shape_layers:
            if not z.IsOnLayer(layer):
                continue
            fill = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(layer))
            if exclude is not None and exclude.IsOnLayer(layer):
                cut = pcbnew.SHAPE_POLY_SET()
                exclude.TransformShapeToPolygon(cut, layer, pcbnew.FromMM(0.3), pcbnew.FromMM(0.005),
                                                pcbnew.ERROR_INSIDE)
                fill.BooleanSubtract(cut)
            if fill.OutlineCount() and fill.Collide(item.GetEffectiveShape(layer), 0):
                return True
    return False


def kelvin_path(board, net, start_pad, goal_pad, siblings=()):
    """BFS over tracks and vias of `net`, starting at items touching start_pad, never entering
    zone-connected items or other pads of the net (the tap's own other end pads excepted); True when
    an item touches goal_pad."""
    items = [t for t in board.GetTracks() if t.GetNetname() == net]
    if not items:
        return False, "no tracks"

    def touches(a, b):
        for layer in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            if a.IsOnLayer(layer) and b.IsOnLayer(layer) and \
                    a.GetEffectiveShape(layer).Collide(b.GetEffectiveShape(layer), 0):
                return True
        return False

    allowed = {start_pad.m_Uuid.AsString(), goal_pad.m_Uuid.AsString()} | {p.m_Uuid.AsString() for p in siblings}
    other_pads = [p for p in board.GetPads() if p.GetNetname() == net and p.m_Uuid.AsString() not in allowed]
    frontier = [t for t in items if touches(t, start_pad)]
    seen = set(id(t) for t in frontier)
    while frontier:
        t = frontier.pop()
        if zone_touches(board, t, net, exclude=start_pad):
            return False, "sense track touches a pour of its net"
        hit = [p for p in other_pads if touches(t, p)]
        if hit:
            return False, f"sense track touches {hit[0].GetParentFootprint().GetReference()}.{hit[0].GetNumber()}"
        if touches(t, goal_pad):
            return True, ""
        for u in items:
            if id(u) not in seen and touches(t, u):
                seen.add(id(u))
                frontier.append(u)
    return False, "no track path from the shunt pad"


def main():
    pre = "--pre" in sys.argv
    data = json.loads((BUILD / "board.json").read_text())
    r = data["routing"]
    pcb = KICAD_OUT / f"{data['project']}.kicad_pcb"
    board = pcbnew.LoadBoard(str(pcb))
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    res = {}

    # classes
    by_short = {short(n.GetNetname()): n for n in board.GetNetInfo().NetsByNetcode().values() if n.GetNetname()}
    bad = []
    for cname, c in r["classes"].items():
        for n in c.get("nets", []):
            net = by_short.get(n)
            if not net:
                bad.append(f"{n}: not on the board")
            elif net.GetNetClassName() != cname:
                bad.append(f"{n}: class {net.GetNetClassName()}, expected {cname}")
    res["classes"] = bad

    tracks = list(board.GetTracks())
    routed = any(t.Type() != pcbnew.PCB_VIA_T for t in tracks)

    # In1 clean
    res["in1"] = [f"{short(t.GetNetname())} track on In1 at {bmm(t.GetStart())}" for t in tracks
                  if t.Type() != pcbnew.PCB_VIA_T and t.GetLayer() == pcbnew.In1_Cu]

    # B.Cu keep-out under hot parts
    bad = []
    for ref in r.get("bottom_keepout_under", []):
        fp = board.FindFootprintByReference(ref)
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        for t in tracks:
            if t.Type() != pcbnew.PCB_VIA_T and t.GetLayer() == pcbnew.B_Cu and \
                    t.GetEffectiveShape(pcbnew.B_Cu).Collide(pcbnew.SHAPE_RECT(bb), 0):
                bad.append(f"B.Cu {short(t.GetNetname())} track under {ref}")
    res["bottom"] = bad

    # no vias on switch-node copper
    sw_nets = set()
    for ref in r.get("via_arrays", {}).get("no_vias", []):
        fp = board.FindFootprintByReference(ref)
        for p in fp.Pads():
            if "SW" in short(p.GetNetname()):
                sw_nets.add(p.GetNetname())
    res["sw_vias"] = [f"via on {short(t.GetNetname())} at {bmm(t.GetPosition())}" for t in tracks
                      if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() in sw_nets]

    # Kelvin taps
    bad = []
    for k in r.get("kelvin", []):
        for start, ends in k["taps"].items():
            sp = pad_of(board, start)
            for end in ([ends] if isinstance(ends, str) else ends):
                ep = pad_of(board, end)
                if not sp or not ep:
                    bad.append(f"{start} -> {end}: pad not found")
                    continue
                net = sp.GetNetname()
                if ep.GetNetname() != net:
                    bad.append(f"{start} -> {end}: different nets ({short(net)} / {short(ep.GetNetname())})")
                    continue
                if zone_touches(board, ep, net):
                    bad.append(f"{end}: touches a {short(net)} pour (the tap must be its own track)")
                if pre and not routed:
                    continue
                sib = [pad_of(board, e) for e in ([ends] if isinstance(ends, str) else ends) + k.get("may_share", [])
                       if e != end]
                ok, why = kelvin_path(board, net, sp, ep, sib)
                if not ok:
                    bad.append(f"{start} -> {end}: {why}")
    res["kelvin"] = bad

    # GND via count at the current entry points
    bad = []
    vias = [t for t in tracks if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"]
    for e in r.get("gnd_entries", []):
        fp = board.FindFootprintByReference(e["ref"])
        pts = [p.GetPosition() for p in fp.Pads() if p.GetNumber() in e["pins"]]
        n = sum(1 for v in vias if any(math.dist(bmm(v.GetPosition()), bmm(q)) < 6.0 for q in pts))
        if routed and n < e["vias"]:
            bad.append(f"{e['ref']}: {n} GND vias within 6 mm of pins {e['pins']}, need {e['vias']}")
    res["gnd_vias"] = bad

    # widths per class
    mins = {c: v["min_mm"] for c, v in r["classes"].items()}
    bad = []
    for t in tracks:
        if t.Type() == pcbnew.PCB_VIA_T:
            continue
        c = t.GetNet().GetNetClassName()
        if pcbnew.ToMM(t.GetWidth()) < mins.get(c, mins["Default"]) - 1e-3:
            bad.append(f"{short(t.GetNetname())} ({c}) {pcbnew.ToMM(t.GetWidth()):.2f} mm at {bmm(t.GetStart())}")
    res["widths"] = bad

    # DRC
    report = BUILD / "drc_route.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity",
                    "--refill-zones", "-o", str(report), str(pcb)], capture_output=True)
    drc = json.loads(report.read_text())
    canary = [v for v in drc.get("violations", []) if "DRU canary" in v["description"]]
    drc["violations"] = [v for v in drc.get("violations", []) if v not in canary]
    res["dru_loaded"] = [] if canary else ["custom rules not applied (kicad_dru failed to parse?)"]
    errs = [f"[{v['type']}] {v['description']} | " + "; ".join(i["description"] for i in v["items"])
            for v in drc.get("violations", []) if v["severity"] == "error"]
    warns = [f"[{v['type']}] {v['description']}" for v in drc.get("violations", []) if v["severity"] != "error"]
    unconn = drc.get("unconnected_items", [])
    parity = drc.get("schematic_parity", [])
    res["drc_errors"] = errs
    res["drc_warnings"] = warns
    res["drc_parity"] = [v["description"] for v in parity]
    res["drc_unconnected"] = len(unconn)

    fail = {k: v for k, v in res.items() if k not in ("drc_unconnected", "drc_warnings") and v}
    if not pre and unconn:
        fail["drc_unconnected"] = len(unconn)
    stats = {"tracks": sum(1 for t in tracks if t.Type() != pcbnew.PCB_VIA_T),
             "vias": sum(1 for t in tracks if t.Type() == pcbnew.PCB_VIA_T),
             "zones": sum(1 for z in board.Zones() if not z.GetIsRuleArea())}
    (BUILD / "route_report.json").write_text(json.dumps({"stats": stats, "results": res}, indent=1))
    print(f"check_route{' (pre-routing)' if pre else ''}: {stats['tracks']} tracks, {stats['vias']} vias, "
          f"{stats['zones']} zones; DRC {len(errs)} errors, {len(warns)} warnings, {len(unconn)} unconnected, "
          f"{len(parity)} parity")
    for k, v in res.items():
        if isinstance(v, list) and v:
            print(f"  {'FAIL' if k in fail else 'info'} {k}: {len(v)}")
            for line in v[:15]:
                print("     ", line)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
