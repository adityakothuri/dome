"""d102_dump_board.py -- read-only dump of the board geometry to JSON (run with kipython, one process). Input of scripts/d102_power_paths.py.
Usage: kipython dump_board.py BOARD.kicad_pcb OUTDIR
Writes: footprints.json, tracks.json, zones_meta.json, zone_fills.json, board_meta.json
All coordinates in mm, KiCad board coordinates (y down). Nothing is saved back.
"""
import sys, json, os
import pcbnew

board_path, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
b = pcbnew.LoadBoard(board_path)
MM = 1e-6
def mm(v): return round(v * MM, 4)
def pt(p): return [mm(p.x), mm(p.y)]
CU = [l for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu)]
def lname(l): return b.GetLayerName(l)
def lset_names(ls):
    out = []
    for l in ls.Seq():
        out.append(b.GetLayerName(l))
    return out

def poly_to_list(sps):
    """SHAPE_POLY_SET -> [ {outline:[[x,y]..], holes:[[[x,y]..]..]} ]"""
    res = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        outline = [pt(o.CPoint(k)) for k in range(o.PointCount())]
        holes = []
        for h in range(sps.HoleCount(i)):
            hh = sps.Hole(i, h)
            holes.append([pt(hh.CPoint(k)) for k in range(hh.PointCount())])
        res.append({"outline": outline, "holes": holes})
    return res

# ---------- footprints + pads
ATTR = {pcbnew.PAD_ATTRIB_PTH: "pth", pcbnew.PAD_ATTRIB_SMD: "smd", pcbnew.PAD_ATTRIB_NPTH: "npth"}
try:
    ATTR[pcbnew.PAD_ATTRIB_CONN] = "conn"
except Exception:
    pass
fps = []
for fp in b.GetFootprints():
    a = fp.GetAttributes()
    d = {
        "ref": fp.GetReference(), "value": fp.GetValue(),
        "fpid": fp.GetFPID().GetUniStringLibId(),
        "pos": pt(fp.GetPosition()), "rot": round(fp.GetOrientationDegrees(), 3),
        "side": "B" if fp.IsFlipped() else "F",
        "smd": bool(a & pcbnew.FP_SMD), "through_hole": bool(a & pcbnew.FP_THROUGH_HOLE),
        "exclude_from_pos": bool(a & pcbnew.FP_EXCLUDE_FROM_POS_FILES),
        "exclude_from_bom": bool(a & pcbnew.FP_EXCLUDE_FROM_BOM),
        "dnp": bool(a & pcbnew.FP_DNP) if hasattr(pcbnew, "FP_DNP") else None,
        "locked": fp.IsLocked(),
        "fields": {}, "pads": [],
    }
    try:
        for f in fp.GetFields():
            d["fields"][f.GetName()] = f.GetText()
    except Exception as e:
        d["fields_err"] = str(e)
    for side, lay in (("F", pcbnew.F_CrtYd), ("B", pcbnew.B_CrtYd)):
        try:
            c = fp.GetCourtyard(lay)
            if c.OutlineCount():
                bb = c.BBox()
                d["courtyard_" + side] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
        except Exception:
            pass
    try:
        bb = fp.GetBoundingBox(False)
        d["bbox_no_text"] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
    except Exception:
        pass
    for pad in fp.Pads():
        ls = pad.GetLayerSet()
        cu_layers = [lname(l) for l in CU if ls.Contains(l)]
        lay0 = None
        for l in CU:
            if ls.Contains(l):
                lay0 = l; break
        if lay0 is None:
            lay0 = pcbnew.F_Cu
        p = {
            "num": pad.GetNumber(), "net": pad.GetNetname(), "type": ATTR.get(pad.GetAttribute(), str(pad.GetAttribute())),
            "pos": pt(pad.GetPosition()), "layers": lset_names(ls), "cu_layers": cu_layers,
            "pinfunction": pad.GetPinFunction(), "pintype": pad.GetPinType(),
        }
        try:
            s = pad.GetSize(lay0); p["size"] = [mm(s.x), mm(s.y)]
        except Exception:
            s = pad.GetSize(); p["size"] = [mm(s.x), mm(s.y)]
        try:
            p["shape"] = pad.ShowPadShape(lay0)
        except Exception:
            try: p["shape"] = pad.ShowPadShape()
            except Exception: p["shape"] = "?"
        p["rot"] = round(pad.GetOrientationDegrees(), 3)
        ds = pad.GetDrillSize(); p["drill"] = [mm(ds.x), mm(ds.y)]
        try:
            bb = pad.GetBoundingBox(); p["bbox"] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
        except Exception:
            pass
        try:
            sps = pcbnew.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(sps, lay0, 0, 5000, pcbnew.ERROR_INSIDE)
            pl = poly_to_list(sps)
            if pl: p["poly"] = pl[0]["outline"]
        except Exception as e:
            p["poly_err"] = str(e)[:80]
        for nm, fn in (("paste_margin", "GetLocalSolderPasteMargin"), ("paste_ratio", "GetLocalSolderPasteMarginRatio"),
                       ("mask_margin", "GetLocalSolderMaskMargin"), ("local_clearance", "GetLocalClearance"),
                       ("thermal_gap", "GetLocalThermalGapOverride"), ("thermal_spoke_w", "GetLocalThermalSpokeWidthOverride")):
            try:
                v = getattr(pad, fn)()
                if v is None: continue
                if hasattr(v, "has_value"):
                    if not v.has_value(): continue
                    v = v.value()
                p[nm] = mm(v) if isinstance(v, int) else v
            except Exception:
                pass
        try:
            p["zone_connection"] = str(pad.GetLocalZoneConnection())
        except Exception:
            pass
        d["pads"].append(p)
    fps.append(d)
json.dump(fps, open(os.path.join(outdir, "footprints.json"), "w"))

# ---------- tracks, arcs, vias
segs, vias = [], []
for t in b.GetTracks():
    cls = t.GetClass()
    if cls == "PCB_VIA":
        v = {"pos": pt(t.GetPosition()), "net": t.GetNetname(), "drill": mm(t.GetDrillValue()),
             "top": lname(t.TopLayer()), "bottom": lname(t.BottomLayer()), "locked": t.IsLocked()}
        try: v["dia"] = mm(t.GetWidth(pcbnew.F_Cu))
        except Exception: v["dia"] = mm(t.GetWidth())
        try: v["type"] = str(t.GetViaType())
        except Exception: pass
        for nm, fn in (("tent_front", "GetFrontTentingMode"), ("tent_back", "GetBackTentingMode"),
                       ("plug_front", "GetFrontPluggingMode"), ("cap", "GetCappingMode"), ("fill", "GetFillingMode"),
                       ("cover_front", "GetFrontCoveringMode")):
            try: v[nm] = str(getattr(t, fn)())
            except Exception: pass
        try: v["is_tented_F"] = bool(t.IsTented(pcbnew.F_Mask)); v["is_tented_B"] = bool(t.IsTented(pcbnew.B_Mask))
        except Exception: pass
        vias.append(v)
    else:
        s = {"kind": "arc" if cls == "PCB_ARC" else "seg", "start": pt(t.GetStart()), "end": pt(t.GetEnd()),
             "width": mm(t.GetWidth()), "layer": lname(t.GetLayer()), "net": t.GetNetname(), "locked": t.IsLocked()}
        if cls == "PCB_ARC":
            s["mid"] = pt(t.GetMid())
        segs.append(s)
json.dump({"segments": segs, "vias": vias}, open(os.path.join(outdir, "tracks.json"), "w"))

# ---------- zones
zmeta, zfills = [], []
for zi, z in enumerate(b.Zones()):
    ls = z.GetLayerSet()
    m = {"idx": zi, "name": z.GetZoneName(), "net": z.GetNetname(), "layers": lset_names(ls),
         "rule_area": z.GetIsRuleArea(), "priority": z.GetAssignedPriority(), "filled": z.IsFilled(),
         "min_thickness": mm(z.GetMinThickness())}
    for nm, fn in (("thermal_gap", "GetThermalReliefGap"), ("thermal_spoke_w", "GetThermalReliefSpokeWidth")):
        try: m[nm] = mm(getattr(z, fn)())
        except Exception: pass
    try: m["pad_connection"] = str(z.GetPadConnection())
    except Exception: pass
    try:
        lc = z.GetLocalClearance()
        if hasattr(lc, "has_value"): lc = lc.value() if lc.has_value() else None
        m["local_clearance"] = mm(lc) if lc is not None else None
    except Exception: pass
    try: m["island_mode"] = str(z.GetIslandRemovalMode())
    except Exception: pass
    if z.GetIsRuleArea():
        for nm, fn in (("no_tracks", "GetDoNotAllowTracks"), ("no_vias", "GetDoNotAllowVias"), ("no_pads", "GetDoNotAllowPads"),
                       ("no_copper", "GetDoNotAllowZoneFills"), ("no_footprints", "GetDoNotAllowFootprints")):
            try: m[nm] = bool(getattr(z, fn)())
            except Exception: pass
    try:
        m["outline"] = poly_to_list(z.Outline())
    except Exception as e:
        m["outline_err"] = str(e)
    bb = z.GetBoundingBox(); m["bbox"] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
    zmeta.append(m)
    if not z.GetIsRuleArea():
        for l in CU:
            if not ls.Contains(l): continue
            try:
                sps = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l))
            except Exception:
                sps = z.GetFilledPolysList(l).Clone() if hasattr(z.GetFilledPolysList(l), "Clone") else z.GetFilledPolysList(l)
            try:
                sps.Unfracture()
            except Exception as e:
                m.setdefault("unfracture_err", str(e)[:80])
            pl = poly_to_list(sps)
            area = 0.0
            try: area = sps.Area() * 1e-12
            except Exception: pass
            zfills.append({"zone_idx": zi, "net": z.GetNetname(), "layer": lname(l), "area_mm2": round(area, 3), "polys": pl})
json.dump(zmeta, open(os.path.join(outdir, "zones_meta.json"), "w"))
json.dump(zfills, open(os.path.join(outdir, "zone_fills.json"), "w"))

# ---------- board meta: outline, drawings, text, stackup-ish, design settings
meta = {"drawings": [], "edge": []}
for dr in b.GetDrawings():
    cls = dr.GetClass()
    e = {"class": cls, "layer": lname(dr.GetLayer())}
    try:
        if cls == "PCB_SHAPE":
            e["shape"] = dr.ShowShape()
            e["start"] = pt(dr.GetStart()); e["end"] = pt(dr.GetEnd())
            try: e["width"] = mm(dr.GetWidth())
            except Exception: pass
            if e["shape"].lower().startswith("arc"):
                e["center"] = pt(dr.GetCenter()); e["mid"] = pt(dr.GetArcMid())
            if e["shape"].lower().startswith("circle"):
                e["center"] = pt(dr.GetCenter()); e["radius"] = mm(dr.GetRadius())
            if e["shape"].lower().startswith("poly"):
                e["poly"] = poly_to_list(dr.GetPolyShape())
        elif cls in ("PCB_TEXT", "PCB_TEXTBOX"):
            e["text"] = dr.GetText(); e["pos"] = pt(dr.GetPosition())
            try:
                e["height"] = mm(dr.GetTextHeight()); e["thickness"] = mm(dr.GetTextThickness()); e["mirrored"] = bool(dr.IsMirrored())
            except Exception: pass
    except Exception as ex:
        e["err"] = str(ex)[:80]
    (meta["edge"] if e["layer"] == "Edge.Cuts" else meta["drawings"]).append(e)
# footprint graphics on Edge.Cuts (slots etc.) and footprint silk texts
fp_edge = []
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        try:
            if lname(g.GetLayer()) == "Edge.Cuts":
                fp_edge.append({"ref": fp.GetReference(), "class": g.GetClass(), "start": pt(g.GetStart()), "end": pt(g.GetEnd())})
        except Exception:
            pass
meta["fp_edge_items"] = fp_edge
try:
    bb = b.GetBoardEdgesBoundingBox(); meta["edge_bbox"] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
except Exception: pass
ds = b.GetDesignSettings()
try:
    meta["board_thickness"] = mm(ds.GetBoardThickness())
    meta["copper_layers"] = b.GetCopperLayerCount()
    ao = ds.GetAuxOrigin(); meta["aux_origin"] = pt(ao)
    go = ds.GetGridOrigin(); meta["grid_origin"] = pt(go)
except Exception as ex:
    meta["ds_err"] = str(ex)
try:
    st = ds.GetStackupDescriptor()
    items = []
    for it in st.GetList():
        d = {"type": str(it.GetTypeName()), "layer": it.GetLayerName() if hasattr(it, "GetLayerName") else "",
             "thickness": mm(it.GetThickness()), "material": it.GetMaterial() if hasattr(it, "GetMaterial") else ""}
        try: d["epsr"] = it.GetEpsilonR()
        except Exception: pass
        items.append(d)
    meta["stackup"] = items
    meta["finish"] = st.m_FinishType
except Exception as ex:
    meta["stackup_err"] = str(ex)
meta["netclass"] = {str(k): v.GetNetClassName() for k, v in b.GetNetsByName().items() if str(k)}
json.dump(meta, open(os.path.join(outdir, "board_meta.json"), "w"))
print("footprints", len(fps), "pads", sum(len(f["pads"]) for f in fps), "segments", len(segs), "vias", len(vias),
      "zones", len(zmeta), "fills", len(zfills))
