#!/usr/bin/env kipython
"""L1_layout_power, stage 1 (KiCad's python only; read-only on the board).
Exports copper geometry of kicad/dome-a-core/dome-a-core.kicad_pcb to audit/tools/_L1_cache/geom.json:
stack-up, outline, footprints + pads (copper polygons per layer), tracks/arcs/vias, zone FILLED polygons per layer.
Run from repo root:  timeout 300 kipython audit/tools/layout_L1_export.py
"""
import json, sys, pcbnew
PCB = "kicad/dome-a-core/dome-a-core.kicad_pcb"
OUT = "audit/tools/_L1_cache/geom.json"
b = pcbnew.LoadBoard(PCB)
mm = pcbnew.ToMM
CU = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.In3_Cu: "In3.Cu",
      pcbnew.In4_Cu: "In4.Cu", pcbnew.B_Cu: "B.Cu"}

def chain(c):
    return [(mm(c.CPoint(j).x), mm(c.CPoint(j).y)) for j in range(c.PointCount())]

def polyset(ps):
    res = []
    for i in range(ps.OutlineCount()):
        holes = [chain(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]
        res.append({"o": chain(ps.Outline(i)), "h": holes})
    return res

data = {"copper_layers": b.GetCopperLayerCount(), "fps": [], "tracks": [], "vias": [], "zones": [], "edge": []}
# stack-up as stored in the file
ds = b.GetDesignSettings()
data["board_thickness_mm"] = mm(ds.GetBoardThickness())
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        data["edge"].append({"shape": d.GetShapeStr(), "s": (mm(d.GetStart().x), mm(d.GetStart().y)),
                             "e": (mm(d.GetEnd().x), mm(d.GetEnd().y))})
bb = b.GetBoardEdgesBoundingBox()
data["bbox"] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
for fp in b.GetFootprints():
    f = {"ref": fp.GetReference(), "val": fp.GetValue(), "x": mm(fp.GetPosition().x), "y": mm(fp.GetPosition().y),
         "rot": fp.GetOrientationDegrees(), "side": "B" if fp.IsFlipped() else "F",
         "fpid": str(fp.GetFPID().GetLibItemName()), "pads": []}
    for p in fp.Pads():
        pd = {"num": p.GetNumber(), "net": p.GetNetname(), "x": mm(p.GetPosition().x), "y": mm(p.GetPosition().y),
              "attr": int(p.GetAttribute()), "drill": [mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)], "poly": {}}
        for lid, ln in CU.items():
            if p.IsOnLayer(lid) and (p.GetAttribute() != pcbnew.PAD_ATTRIB_PTH or p.FlashLayer(lid)):
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, lid, 0, 5000, pcbnew.ERROR_INSIDE)
                pd["poly"][ln] = polyset(ps)
        f["pads"].append(pd)
    data["fps"].append(f)
for t in b.GetTracks():
    cls = t.GetClass()
    if cls == "PCB_VIA":
        v = pcbnew.Cast_to_PCB_VIA(t) if hasattr(pcbnew, "Cast_to_PCB_VIA") else t
        top, bot = v.TopLayer(), v.BottomLayer()
        flashed = [CU[l] for l in CU if v.FlashLayer(l)]
        data["vias"].append({"net": t.GetNetname(), "x": mm(v.GetPosition().x), "y": mm(v.GetPosition().y),
                             "drill": mm(v.GetDrillValue()), "d": mm(v.GetWidth(pcbnew.F_Cu)),
                             "top": CU.get(top, str(top)), "bot": CU.get(bot, str(bot)), "flashed": flashed})
    else:
        tr = {"net": t.GetNetname(), "layer": CU.get(t.GetLayer(), str(t.GetLayer())), "w": mm(t.GetWidth()),
              "s": (mm(t.GetStart().x), mm(t.GetStart().y)), "e": (mm(t.GetEnd().x), mm(t.GetEnd().y))}
        if cls == "PCB_ARC":
            a = pcbnew.Cast_to_PCB_ARC(t) if hasattr(pcbnew, "Cast_to_PCB_ARC") else t
            tr["m"] = (mm(a.GetMid().x), mm(a.GetMid().y))
        data["tracks"].append(tr)
for z in b.Zones():
    zd = {"net": z.GetNetname(), "name": z.GetZoneName(), "prio": z.GetAssignedPriority(),
          "keepout": z.GetIsRuleArea(), "layers": [CU[l] for l in CU if z.IsOnLayer(l)], "fill": {}, "outline": polyset(z.Outline())}
    if not z.GetIsRuleArea():
        for l in CU:
            if z.IsOnLayer(l):
                zd["fill"][CU[l]] = polyset(z.GetFilledPolysList(l))
    data["zones"].append(zd)
json.dump(data, open(OUT, "w"))
print("fps", len(data["fps"]), "tracks", len(data["tracks"]), "vias", len(data["vias"]), "zones", len(data["zones"]),
      "thickness", data["board_thickness_mm"], "bbox", data["bbox"])
