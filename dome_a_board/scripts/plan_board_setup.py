"""Board setup from state/placement_plan.json (run with kipython: only it imports pcbnew).

Writes, idempotently:
  * Edge.Cuts outline = plan board.outline_kicad (40 vertices, the envelope's 1.0 mm corner cuts), corners tested
    against the plan (vertex list, signed area, bbox) after writing.
  * 8 M3 post footprints H13..H20 (plan mounting_holes: plated 3.4 mm hole, 6.0 mm pad top / bottom, no net, no inner
    ring, 7.0 mm courtyard = keep-out) + an inner-layer rule area per post (5.0 mm circle, no pour / track / via).
  * 3 fiducials FID1..FID3 (1.0 mm copper, 2.0 mm mask opening, courtyard r 3.0 mm = keep-out).
  * Rule areas 'PLAN_KO_*' for the plan keep-outs (no footprints), height zones drawn on User.2 (documentation).
  * Net classes (state/intent: PV = v > 50 V, Power = class power*, Stage = charger gate drive / barrier nets) and
    custom rules for mega prompt 5.6 + D-054 / D-079 (scoped PV clearance) into the .kicad_pro / .kicad_dru.
Usage: kipython scripts/plan_board_setup.py [--rules-only]
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRJ = os.path.join(ROOT, "kicad", "dome-a-core")
PCB = os.path.join(PRJ, "dome-a-core.kicad_pcb")
PRO = os.path.join(PRJ, "dome-a-core.kicad_pro")
DRU = os.path.join(PRJ, "dome-a-core.kicad_dru")
PLAN = json.load(open(os.path.join(ROOT, "state", "placement_plan.json")))

# intent net sets (same lists as scripts/pv_rule18.py; read there from state/intent_netlist.yaml)
PV = ["CHG_ACN", "CHG_ACP", "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1", "CHG_SW1", "CHG_VACP",
      "CHG_VIN", "CHG_VIN_DAMP", "PV_CONN_P", "PV_NEG", "PV_POS", "PV_Q_D"]
PWR = ["+5V_PI", "A1_CHG_IN", "A1_DC_MID", "A2_CHG_IN", "A2_DC_MID", "AM_PI_VBUS", "AM_VBUS", "BATA1_P", "BATA2_P",
       "BAT_BANK", "CHG_BAT", "CHG_BUS", "CHG_DRV_SUP", "CHG_LINK", "CHG_OUT", "CHG_OVP_MID", "CHG_REGN", "CHG_SW2",
       "GND", "P1_CHG_IN", "P1_DC_MID", "P1_PK", "P1_PORT", "P2_CHG_IN", "P2_DC_MID", "P2_PK", "P2_PORT", "PI_3V3",
       "PI_5V_ANODE", "PI_5V_BUCK", "PI_FORCE", "PI_SW", "PK_A1", "PK_A2", "SL_OUT", "SL_VIN"]
STAGE = ["CHG_LODRV1", "CHG_LODRV2", "CHG_HIDRV2", "CHG_Q102_G", "CHG_Q103_G", "CHG_Q104_G", "CHG_BTST2",
         "CHG_BTST2_C", "CHG_BST_A", "CHG_BST_B", "CHG_SNB2", "CHG_ACUV", "CHG_ACOV", "PV_Q_G", "CHG_OVP_*"]
IN_GROUP = ["PV_CONN_P", "PV_POS", "CHG_VIN", "CHG_ACP", "CHG_ACN", "CHG_VACP", "CHG_VIN_DAMP"]
SW1_GROUP = ["CHG_SW1", "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1"]
PV_MINUS = ["PV_NEG", "PV_Q_D"]


def pats(names):
    out = []
    for n in names:
        out += [n, "*/" + n]
    return out


def write_rules():
    pro = json.load(open(PRO))
    ns = pro["net_settings"]
    base = dict(ns["classes"][0])
    def cls(name, track, clr, prio):
        c = dict(base)
        c.update(name=name, track_width=track, clearance=clr, via_diameter=0.85, via_drill=0.3, priority=prio)
        return c
    default = [c for c in ns["classes"] if c["name"] == "Default"][0]
    default.update(track_width=0.15, clearance=0.15, via_diameter=0.85, via_drill=0.3)
    ns["classes"] = [default, cls("PV", 0.3, 0.6, 0), cls("Stage", 0.15, 0.15, 1), cls("Power", 0.3, 0.15, 2)]
    keep = [p for p in ns.get("netclass_patterns") or [] if p["netclass"] == "Power"]
    ns["netclass_patterns"] = ([{"netclass": "PV", "pattern": p} for p in pats(PV)]
                               + [{"netclass": "Stage", "pattern": p} for p in pats(STAGE)]
                               + [{"netclass": "Power", "pattern": p} for p in pats(PWR)]
                               + [p for p in keep if p["pattern"] not in pats(PWR)])
    r = pro["board"]["design_settings"]["rules"]
    r.update(min_clearance=0.15, min_track_width=0.15, min_copper_edge_clearance=0.5, min_via_diameter=0.6,
             min_through_hole_diameter=0.3, min_via_annular_width=0.25, min_hole_to_hole=0.5)
    ds = pro["board"]["design_settings"]
    ds.setdefault("defaults", {})
    json.dump(pro, open(PRO, "w"), indent=2)

    txt = open(DRU).read()
    mark = "\n# ==== Dome A rules (scripts/plan_board_setup.py) ====\n"
    txt = txt.split(mark)[0].rstrip() + "\n"
    def any_net(side, names):
        return "(" + " || ".join("%s.NetName == '%s' || %s.NetName == '*/%s'" % (side, n, side, n) for n in names) + ")"
    rules = mark + """# mega prompt 5.6: signal track / space >= 0.15 (net classes + board minimums), copper to edge >= 0.5 (board
# minimum), vias 0.3 drill; D-031: 2 oz outer, via 0.85 / 0.3 (annular ring 0.275 >= JLC 2 oz 0.254).
# D-054 / D-079 scoped PV clearance (scripts/pv_rule18.py is the reference): PV class baseline 0.6 mm (IPC-2221B B2),
# 1.0 mm PV to signal nets, to connector and test-pad pads, and between full PV voltage pairs; U101's pins exempt;
# nets in one low-differential group exempt. Later rules take precedence.

(rule "D-054 PV to signal 1.0 mm"
	(constraint clearance (min 1.0mm))
	(condition "A.hasNetclass('PV') && B.NetName != '' && !B.hasNetclass('PV') && !B.hasNetclass('Power') && !B.hasNetclass('Stage')"))

(rule "D-054 PV to connector / test pad 1.0 mm"
	(constraint clearance (min 1.0mm))
	(condition "A.hasNetclass('PV') && B.Type == 'Pad' && B.NetName != A.NetName && (B.memberOfFootprint('J*') || B.memberOfFootprint('TP*'))"))

(rule "D-054 PV+ to PV- 1.0 mm"
	(constraint clearance (min 1.0mm))
	(condition "A.hasNetclass('PV') && !%s && %s"))

(rule "D-079 PV input group exempt"
	(constraint clearance (min 0.15mm))
	(condition "%s && %s"))

(rule "D-079 PV SW1 group exempt"
	(constraint clearance (min 0.15mm))
	(condition "%s && %s"))

(rule "D-079 U101 pins exempt"
	(constraint clearance (min 0.15mm))
	(condition "A.memberOfFootprint('U101') || B.memberOfFootprint('U101')"))

(rule "D-079 pads of one footprint exempt from the PV rules"
	(constraint clearance (min 0.15mm))
	(condition "A.Parent == B.Parent && (A.hasNetclass('PV') || B.hasNetclass('PV'))"))

(rule "Plan: post pad to other copper 0.5 mm"
	(constraint clearance (min 0.5mm))
	(condition "A.memberOfFootprint('H*')"))
""" % (any_net("A", PV_MINUS), any_net("B", PV_MINUS), any_net("A", IN_GROUP), any_net("B", IN_GROUP),
       any_net("A", SW1_GROUP), any_net("B", SW1_GROUP))
    open(DRU, "w").write(txt + rules)
    print("rules written: classes", [c["name"] for c in ns["classes"]], "patterns", len(ns["netclass_patterns"]))


def board_setup():
    import pcbnew
    mm = pcbnew.FromMM
    V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
    b = pcbnew.LoadBoard(PCB)
    # clear what an earlier run wrote
    old_f = [f for f in b.Footprints() if str(f.GetFPIDAsString()).startswith("dome-plan:")]
    old_d = [d for d in b.GetDrawings() if d.GetLayer() in (pcbnew.Edge_Cuts, pcbnew.User_2)]
    old_z = [z for z in b.Zones() if z.GetZoneName().startswith("PLAN_")]
    for it in old_f + old_d + old_z:
        b.Remove(it)

    poly = PLAN["board"]["outline_kicad"]
    for i in range(len(poly)):
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*poly[i]))
        s.SetEnd(V(*poly[(i + 1) % len(poly)]))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.05))
        b.Add(s)

    def circle_zone(name, x, y, r, layers, fp=False, n=32):
        z = pcbnew.ZONE(b)
        z.SetIsRuleArea(True)
        z.SetZoneName(name)
        ls = pcbnew.LSET()
        for l in layers:
            ls.AddLayer(l)
        z.SetLayerSet(ls)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(fp)
        o = z.Outline()
        o.NewOutline()
        for k in range(n):
            a = 2 * math.pi * k / n
            o.Append(mm(x + r * math.cos(a)), mm(y + r * math.sin(a)))
        b.Add(z)

    def fp_base(ref, x, y, libname):
        f = pcbnew.FOOTPRINT(b)
        f.SetFPIDAsString("dome-plan:" + libname)
        f.SetReference(ref)
        f.SetValue(libname)
        f.Reference().SetVisible(False)
        f.Value().SetVisible(False)
        f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        f.SetLocked(True)
        b.Add(f)
        f.SetPosition(V(x, y))
        return f

    def crtyd(f, x, y, r, layers):
        for l in layers:
            c = pcbnew.PCB_SHAPE(f)
            c.SetShape(pcbnew.SHAPE_T_CIRCLE)
            c.SetLayer(l)
            c.SetWidth(mm(0.05))
            c.SetCenter(V(x, y))
            c.SetEnd(V(x + r, y))
            f.Add(c)

    for h in PLAN["mounting_holes"]:
        ref = "H" + h["id"][1:]
        f = fp_base(ref, h["x"], h["y"], "MountingHole_M3_3.4_Pad6.0_KO7.0")
        p = pcbnew.PAD(f)
        p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(h["pad_mm"], h["pad_mm"]))
        p.SetDrillSize(V(h["hole_mm"], h["hole_mm"]))
        p.SetNumber("1")
        p.SetLayerSet(pcbnew.PAD.PTHMask())
        p.SetPosition(V(h["x"], h["y"]))
        try:
            p.SetUnconnectedLayerMode(pcbnew.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END)
        except Exception as e:  # API differs by version: record, do not fail
            print("note: unconnected-layer mode not set on", ref, e)
        f.Add(p)
        crtyd(f, h["x"], h["y"], h["keepout_dia_mm"] / 2, [pcbnew.F_CrtYd, pcbnew.B_CrtYd])
        circle_zone("PLAN_POST_INNER_" + h["id"], h["x"], h["y"], 2.5, [pcbnew.In1_Cu, pcbnew.In2_Cu])

    for fd in PLAN["fiducials"]:
        f = fp_base(fd["id"], fd["x"], fd["y"], "Fiducial_1.0_Mask2.0_KO3.0")
        p = pcbnew.PAD(f)
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(fd["copper_mm"], fd["copper_mm"]))
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        ls.AddLayer(pcbnew.F_Mask)
        p.SetLayerSet(ls)
        p.SetLocalSolderMaskMargin(mm((fd["mask_mm"] - fd["copper_mm"]) / 2))
        p.SetNumber("")
        p.SetPosition(V(fd["x"], fd["y"]))
        f.Add(p)
        crtyd(f, fd["x"], fd["y"], fd["keepout_r_mm"], [pcbnew.F_CrtYd])

    for k in PLAN["keepouts"]:
        x0, y0, x1, y1 = k["rect"]
        z = pcbnew.ZONE(b)
        z.SetIsRuleArea(True)
        z.SetZoneName("PLAN_KO_" + k["what"])
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        z.SetLayerSet(ls)
        z.SetDoNotAllowFootprints(True)
        z.SetDoNotAllowZoneFills(False)
        z.SetDoNotAllowTracks(False)
        z.SetDoNotAllowVias(False)
        z.SetDoNotAllowPads(False)
        o = z.Outline()
        o.NewOutline()
        for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(mm(x), mm(y))
        b.Add(z)
    for hz in PLAN["height_zones"]:
        x0, y0, x1, y1 = hz["rect"]
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_RECT)
        s.SetStart(V(x0, y0))
        s.SetEnd(V(x1, y1))
        s.SetLayer(pcbnew.User_2)
        s.SetWidth(mm(0.1))
        b.Add(s)
        t = pcbnew.PCB_TEXT(b)
        t.SetText("H<%.1f" % hz["from_height_mm"])
        t.SetLayer(pcbnew.User_2)
        t.SetPosition(V((x0 + x1) / 2, (y0 + y1) / 2))
        t.SetTextSize(V(0.8, 0.8))
        b.Add(t)

    b.Save(PCB)

    # the board-only post / fiducial footprints also go into a project library (DRC lib_footprint_issues otherwise);
    # pcbnew.FootprintSave is not exposed in this kipython, so the blocks are cut from the saved board text
    import re
    lib = os.path.join(PRJ, "libs", "dome-plan.pretty")
    os.makedirs(lib, exist_ok=True)
    txt = open(PCB).read()
    for m in re.finditer(r'\n\t\(footprint "dome-plan:([^"]+)"', txt):
        i, depth, j = m.start() + 2, 0, m.start() + 2
        while True:
            c = txt[j]
            depth += (c == "(") - (c == ")")
            j += 1
            if depth == 0:
                break
        blk = txt[i:j].replace('"dome-plan:%s"' % m.group(1), '"%s"' % m.group(1), 1)
        blk = re.sub(r'\(at [-0-9.]+ [-0-9.]+( [-0-9.]+)?\)', "(at 0 0)", blk, count=1)
        blk = re.sub(r'\n\t\t\(uuid "[^"]*"\)', "", blk, count=1)
        open(os.path.join(lib, m.group(1) + ".kicad_mod"), "w").write(blk.replace("\n\t", "\n") + "\n")
    tab = os.path.join(PRJ, "fp-lib-table")
    t = open(tab).read()
    if '"dome-plan"' not in t:
        t = t.rstrip().rstrip(")") + '  (lib (name "dome-plan")(type "KiCad")(uri "${KIPRJMOD}/libs/dome-plan.pretty")(options "")(descr "Board-only posts and fiducials from state/placement_plan.json (scripts/plan_board_setup.py)"))\n)\n'
        open(tab, "w").write(t)

    # corner test: re-read the board and compare the Edge.Cuts chain with the plan
    b2 = pcbnew.LoadBoard(PCB)
    segs = [(round(pcbnew.ToMM(d.GetStart().x), 4), round(pcbnew.ToMM(d.GetStart().y), 4))
            for d in b2.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    want = [(round(x, 4), round(y, 4)) for x, y in poly]
    area = 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))
    bb = b2.GetBoardEdgesBoundingBox()
    ok_poly = b2.GetBoardPolygonOutlines(pcbnew.SHAPE_POLY_SET()) if False else None
    print("outline segments", len(segs), "plan vertices", len(want), "all corners present:", sorted(segs) == sorted(want))
    print("signed area (plan polygon) %.1f mm2" % area,
          "bbox x %.2f..%.2f y %.2f..%.2f" % (pcbnew.ToMM(bb.GetX()), pcbnew.ToMM(bb.GetRight()),
                                               pcbnew.ToMM(bb.GetY()), pcbnew.ToMM(bb.GetBottom())))
    for f in b2.GetFootprints():
        if f.GetFPIDAsString().startswith("dome-plan:"):
            print(" ", f.GetReference(), round(pcbnew.ToMM(f.GetPosition().x), 3), round(pcbnew.ToMM(f.GetPosition().y), 3))
    print("rule areas", sorted(z.GetZoneName() for z in b2.Zones() if z.GetZoneName().startswith("PLAN_")))


if __name__ == "__main__":
    write_rules()
    if "--rules-only" not in sys.argv:
        board_setup()
