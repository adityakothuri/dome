"""Generate the placed (unrouted) board from build/board.json and build/nets.json.

Run with kipython (the only Python that imports pcbnew). Board frame: x 0..W right,
y 0..H down (KiCad), origin at the board corner; it is drawn at OFFSET on the page and
the aux/grid origin is set there, so position files are in the board frame.

Placement comes from design/placement/<sheet>.yaml (merged into board.json by build.py):
block origin + rotation, then part positions in block-local mm. Test points (TP*) go
on the bottom layer when board.test_points_on_bottom. Parts without a position are
staged off-board to the right and reported; the placement gate fails on them.
Never edit the output; change the YAML and rebuild.
"""
import json
import math
import os
import subprocess
import sys
import uuid
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sexp import find, find_all, loads  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
KICAD_OUT = Path(os.environ.get("DOME_KICAD", ROOT / "kicad"))
FP_DIR = Path(os.environ.get("KICAD_FOOTPRINT_DIR",
                             "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"))
NS = uuid.UUID("5d0f0a6e-8f2b-4c47-9a57-1c1d2a0b0dae")   # same namespace as gen_sch.py
OFFSET = (100.0, 100.0)
HOLE_FP = ("MountingHole", "MountingHole_3.2mm_M3_Pad_Via")


# Custom rules (generated). Through-hole leads and NPTH pegs only over the plate pockets
# and clear of the boss islands; the mounting holes (H*) sit on the bosses by design, and
# board.tht_rule_exempt lists footprints whose holes carry no lead (with the reason).
# Holes <= 0.6 mm are thermal vias in exposed pads (no lead, nothing protrudes).
DRU = """(version 1)
(rule "THT leads only over the plate pockets"
  (constraint disallow pad)
  (condition "(A.Pad_Type == 'Through-hole' || A.Pad_Type == 'NPTH, mechanical') && A.Hole_Size_X > 0.6mm && !A.memberOfFootprint('H*'){exempt} && {pockets}"))
{fine_pitch}(rule "No THT leads on the boss islands"
  (constraint disallow pad)
  (condition "(A.Pad_Type == 'Through-hole' || A.Pad_Type == 'NPTH, mechanical') && A.Hole_Size_X > 0.6mm && !A.memberOfFootprint('H*'){exempt} && (A.intersectsArea('BOSS_1') || A.intersectsArea('BOSS_2') || A.intersectsArea('BOSS_3') || A.intersectsArea('BOSS_4'))"))
"""


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(str(p) for p in parts)))


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(OFFSET[0] + x), mm(OFFSET[1] + y))


def load_fp(fpid):
    lib, _, name = fpid.partition(":")
    base = ROOT / "lib" / "dome.pretty" if lib == "dome" else FP_DIR / f"{lib}.pretty"
    fp = pcbnew.FootprintLoad(str(base), name)
    if fp is None:
        sys.exit(f"gen_pcb: footprint {fpid} not found in {base}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def local_to_board(block, x, y, rot):
    """Block-local mm -> board mm. Rotation is KiCad's: positive = counter-clockwise on screen."""
    ox, oy = block.get("origin", [0, 0])
    r = math.radians(block.get("rot", 0))
    bx = ox + x * math.cos(r) + y * math.sin(r)
    by = oy - x * math.sin(r) + y * math.cos(r)
    return bx, by, (rot + block.get("rot", 0)) % 360


def shape(board, kind, layer, pts=None, center=None, radius=None, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    if kind == "rect":
        (x0, y0), (x1, y1) = pts
        s.SetShape(pcbnew.SHAPE_T_RECT)
        s.SetStart(pt(x0, y0))
        s.SetEnd(pt(x1, y1))
    elif kind == "circle":
        s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(pt(*center))
        s.SetEnd(pt(center[0] + radius, center[1]))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)
    return s


def text(board, s, x, y, layer, size=0.8):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * 0.15))
    board.Add(t)


def rule_area(board, name, poly):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    z.SetLayerSet(pcbnew.LSET.AllCuMask())
    # a named area only (used by the custom DRC rules); no keepout flags
    for flag in ("SetDoNotAllowTracks", "SetDoNotAllowVias", "SetDoNotAllowPads",
                 "SetDoNotAllowZoneFills", "SetDoNotAllowFootprints"):
        getattr(z, flag)(False)
    o = z.Outline()
    o.NewOutline()
    for x, y in poly:
        o.Append(mm(OFFSET[0] + x), mm(OFFSET[1] + y))
    board.Add(z)


def rect_poly(x, y):
    return [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]


def circle_poly(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def bbox_gap(a, b):
    dx = max(a.GetLeft() - b.GetRight(), b.GetLeft() - a.GetRight(), 0)
    dy = max(a.GetTop() - b.GetBottom(), b.GetTop() - a.GetBottom(), 0)
    return pcbnew.ToMM((dx * dx + dy * dy) ** 0.5)


def outline(bd):
    """Board outline corners (board mm): the size_mm rectangle plus the rear-edge tabs (y < 0)."""
    W, H = bd["size_mm"]
    pts = [(0, 0)]
    for t in sorted(bd.get("tabs_mm", []), key=lambda t: t["x"][0]):
        (x0, x1), (y0, _) = t["x"], t["y"]
        pts += [(x0, 0), (x0, y0), (x1, y0), (x1, 0)]
    return pts + [(W, 0), (W, H), (0, H)]


def mechanical(board, bd):
    W, H = bd["size_mm"]
    pts = outline(bd)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a))
        s.SetEnd(pt(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)
    eco1, eco2 = pcbnew.Eco1_User, pcbnew.Eco2_User
    ins = bd.get("heat_insert_mm", {})
    if "land" in ins:
        shape(board, "rect", eco1, pts=list(zip(ins["land"]["x"], ins["land"]["y"])))
        text(board, "heat insert land (1.5 mm air to board)", ins["land"]["x"][0] + 1, ins["land"]["y"][1] - 1, eco1)
    gp = bd.get("gap_pad_mm")
    if gp:
        shape(board, "rect", eco1, pts=list(zip(gp["x"], gp["y"])))
        text(board, f"gap pad {gp['t']} mm", gp["x"][0] + 1, gp["y"][0] + 1.5, eco1)
    for name, p in bd.get("tht_pockets_mm", {}).items():
        shape(board, "rect", eco1, pts=list(zip(p["x"], p["y"])))
        text(board, f"THT pocket {name}", p["x"][0] + 1, p["y"][0] + 1.5, eco1)
        rule_area(board, f"POCKET_{name.upper()}", rect_poly(p["x"], p["y"]))
    r = bd.get("tht_boss_clearance_mm", 4)
    for i, (x, y) in enumerate(bd["mounting_holes_mm"]):
        shape(board, "circle", eco1, center=(x, y), radius=r)
        rule_area(board, f"BOSS_{i + 1}", circle_poly(x, y, r))
    for name, z in bd.get("zones", {}).items():
        if "x" in z and "y" in z:
            shape(board, "rect", eco2, pts=list(zip(z["x"], z["y"])))
            text(board, name, z["x"][0] + 1, z["y"][0] + 1.5, eco2)
    for key, h in bd.get("height_profile_mm", {}).items():
        y = float(key[1:])
        text(board, f"room {h} mm", W + 1, y, eco2, size=0.7)


def fab_rules(routing):
    """Rules from routing.yaml: outer-layer track limit (2 oz outer copper is coarser than the
    inner layers) and the high-voltage group spacing to every other net, except pad to pad
    (placement and library land patterns set those)."""
    m = routing.get("manufacturing")
    if not m:
        return ""
    out = (f'(rule "JLC 2 oz outer: track width"\n  (layer outer)\n'
           f'  (constraint track_width (min {m["min_track_outer_mm"]}mm)))\n')
    for ref, why in m.get("annular_exempt", {}).items():
        out += (f'(rule "No annular ring on {ref} pegs"\n  (constraint annular_width (min 0mm))\n'
                f'  (condition "A.Type == \'Pad\' && A.memberOfFootprint(\'{ref}\')"))\n')
    hv = {n: c["hv_copper_clearance_mm"] for n, c in routing.get("classes", {}).items()
          if "hv_copper_clearance_mm" in c}
    if hv:
        a_in = " || ".join(f"A.hasNetclass('{n}')" for n in hv)
        b_in = " || ".join(f"B.hasNetclass('{n}')" for n in hv)
        out += (f'(rule "High-voltage group ({", ".join(hv)}) spacing"\n'
                f'  (constraint clearance (min {max(hv.values())}mm))\n'
                f'  (condition "({a_in}) && !({b_in}) && !(A.Type == \'Pad\' && B.Type == \'Pad\')"))\n')
    # KiCad silently drops the whole rule file on one bad expression. This rule always fires
    # one warning on H1's pad; check_route fails if the warning is missing.
    out += ('(rule "DRU canary"\n  (severity warning)\n  (constraint assertion "A.Type == \'Track\'")\n'
            '  (condition "A.Type == \'Pad\' && A.memberOfFootprint(\'H1\')"))\n')
    return out


def kicad_nets(project):
    """Net name -> [(ref, pin)] from the KiCad netlist export (exact KiCad net names)."""
    net_file = BUILD / "netlist.net"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(net_file),
                    str(KICAD_OUT / f"{project}.kicad_sch")], check=True, capture_output=True)
    tree = loads(net_file.read_text())
    out = {}
    for n in find_all(find(tree, "nets"), "net"):
        name = str(find(n, "name")[1])
        out[name] = [(str(find(nd, "ref")[1]), str(find(nd, "pin")[1])) for nd in find_all(n, "node")]
    return out


FIELDS = {"mpn": "MPN", "lcsc": "LCSC", "mfr": "Manufacturer", "note": "Note", "desc": "Description",
          "datasheet": "Datasheet"}


def set_fields(fp, part):
    for key, name in FIELDS.items():
        if part.get(key):
            fp.SetField(name, str(part[key]))
            fp.GetField(name).SetVisible(False)       # data only, never on the silk
    attrs = fp.GetAttributes() & ~pcbnew.FP_EXCLUDE_FROM_BOM
    if part.get("mpn") == "-":
        attrs |= pcbnew.FP_EXCLUDE_FROM_BOM
    fp.SetAttributes(attrs)


def main():
    data = json.loads((BUILD / "board.json").read_text())
    nets = kicad_nets(data["project"])
    project = data["project"]
    bd = data["board"]
    placement = data.get("placement", {})

    board = pcbnew.BOARD()
    board.SetCopperLayerCount(bd.get("layers", 2))
    ds = board.GetDesignSettings()
    ds.SetAuxOrigin(pt(0, 0))
    ds.SetGridOrigin(pt(0, 0))
    mechanical(board, bd)

    netinfo = {}
    for name in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        netinfo[name] = n
    pad_net = {}
    for name, nodes in nets.items():
        for ref, pin in nodes:
            pad_net[(ref, pin)] = name

    bottom_tp = bd.get("test_points_on_bottom", False)
    placed, staged = 0, []
    stage_x = bd["size_mm"][0] + 10
    stage_i = 0
    for b in data["blocks"]:
        pl = placement.get(b["sheet"], {})
        pos = pl.get("parts", {})
        for part in b["parts"]:
            ref = part["ref"]
            if ref.startswith("#") or not part.get("fp"):
                continue
            fp = load_fp(part["fp"])
            fp.SetReference(ref)
            fp.SetValue(str(part.get("value", "")))
            fp.SetPath(pcbnew.KIID_PATH(f"/{uid('sheet', b['sheet'])}/{uid('sym', ref, 1)}"))
            fp.SetSheetname(b["sheet"])
            fp.SetSheetfile(b["sheet"] + ".kicad_sch")
            set_fields(fp, part)
            if part.get("dnp"):
                fp.SetDNP(True)
            board.Add(fp)
            for pad in fp.Pads():
                net = pad_net.get((ref, pad.GetNumber()))
                if net:
                    pad.SetNet(netinfo[net])
            if ref in pos:
                x, y, rot = local_to_board(pl, *pos[ref][:3])
                placed += 1
            else:
                x = stage_x + (stage_i % 10) * 6
                y = (stage_i // 10) * 6
                rot = 0
                stage_i += 1
                staged.append(ref)
            fp.SetPosition(pt(x, y))
            fp.SetOrientationDegrees(rot)
            if bottom_tp and ref.startswith("TP"):
                fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)

    gnd = netinfo.get("GND") or netinfo.get("/GND")
    for i, (x, y) in enumerate(bd["mounting_holes_mm"]):
        fp = load_fp(":".join(HOLE_FP))
        fp.SetReference(f"H{i + 1}")
        fp.SetValue("M3 boss")
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM
                         | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        board.Add(fp)
        fp.SetPosition(pt(x, y))
        if gnd:
            for pad in fp.Pads():
                pad.SetNet(gnd)

    KICAD_OUT.mkdir(parents=True, exist_ok=True)
    out = KICAD_OUT / f"{project}.kicad_pcb"
    board.Save(str(out))
    # footprints whose own pads sit closer than the 0.2 mm board clearance get a pad-to-pad
    # rule for those pads only (library land patterns, e.g. 0.5 mm pitch VSSOP: 0.15 mm)
    fine = []
    for fp in board.GetFootprints():
        pads = [pd.GetBoundingBox() for pd in fp.Pads() if pd.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
        gap = min((bbox_gap(a, b) for i, a in enumerate(pads) for b in pads[i + 1:]), default=1.0)
        if gap < 0.2:
            r = fp.GetReference()
            fine.append(f'(rule "Pad to pad inside {r} ({gap:.2f} mm land pattern)"\n'
                        f'  (constraint clearance (min {min(gap, 0.15) - 0.01:.2f}mm))\n'
                        f"  (condition \"A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('{r}') "
                        f"&& B.memberOfFootprint('{r}')\"))\n")
    pockets = " && ".join(f"!A.enclosedByArea('POCKET_{n.upper()}')" for n in bd.get("tht_pockets_mm", {}))
    exempt = "".join(f" && !A.memberOfFootprint('{r}')" for r in bd.get("tht_rule_exempt", {}))
    (KICAD_OUT / f"{project}.kicad_dru").write_text(DRU.replace("{exempt}", exempt).replace("{pockets}", pockets).replace("{fine_pitch}", "".join(fine))
                                                     .replace("(version 1)\n", "(version 1)\n" + fab_rules(data.get("routing", {})), 1))
    (BUILD / "placement_status.json").write_text(json.dumps({"placed": placed, "staged": staged}, indent=1))
    print(f"gen_pcb: {out.name}: {placed} parts placed, {len(staged)} staged off-board")


if __name__ == "__main__":
    main()
