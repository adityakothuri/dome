"""D-095d neck check (kipython): after refill, every power pour on F.Cu / In2.Cu / B.Cu is eroded by half the
outer-2-oz width its net needs (state/calcs/trace_widths.md section 1, plus 10 % margin). If the eroded fill splits
into more islands than the fill itself, a neck narrower than the needed width exists (reported with the zone).
Use: kipython scripts/d095d_neck.py BOARD"""
import sys, re, pcbnew
W = {"BAT_BANK": 3.2, "VBAT_SYS": 3.2, "GND": 3.2, "BATA1_P": 2.7, "BATA2_P": 2.7, "PK_A1": 3.2, "PK_A2": 3.2,
     "P1_PORT": 3.2, "P2_PORT": 3.2, "P1_PK": 3.2, "P2_PK": 3.2, "CHG_BUS": 1.9, "CHG_LINK": 1.9, "CHG_OVP_MID": 1.9,
     "A1_DC_MID": 1.9, "A2_DC_MID": 1.9, "P1_DC_MID": 1.9, "P2_DC_MID": 1.9, "A1_CHG_IN": 1.9, "A2_CHG_IN": 1.9,
     "P1_CHG_IN": 1.9, "P2_CHG_IN": 1.9, "CHG_OUT": 1.9, "CHG_BAT": 1.9, "CHG_SW1": 1.8, "CHG_SW2": 1.8,
     "PV_CONN_P": 1.6, "PV_POS": 1.6, "PV_NEG": 1.6, "CHG_VIN": 1.6, "SL_VIN": 1.4, "SL_OUT": 1.4, "PI_SW": 2.3,
     "PI_5V_BUCK": 2.3, "PI_5V_ANODE": 2.3, "+5V_PI": 2.3}
b = pcbnew.LoadBoard(sys.argv[1]); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
bad = 0
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    n = z.GetNetname().split("/")[-1]
    if n not in W or n == "GND": continue    # GND: In1 plane + via fields carry it; outer GND pours are local
    for L in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(L): continue
        f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L)); n0 = f.OutlineCount()
        if n0 == 0: continue
        e = pcbnew.SHAPE_POLY_SET(f); e.Unfracture(); e.Deflate(int(W[n] * 1.1 / 2 * 1e6), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 16)
        n1 = e.OutlineCount()
        if "--all" in sys.argv:
            print("ZONE", n, b.GetLayerName(L), z.GetZoneName(), "islands", n0, n1)
        if n1 > n0:
            bad += 1; bb = z.GetBoundingBox()
            print("NECK", n, b.GetLayerName(L), z.GetZoneName(), "islands", n0, "->", n1,
                  [round(pcbnew.ToMM(v), 1) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())])
print("zones with a neck under the needed width:", bad)
# D-097 (11 Dec, main): --per-net = the net's fills on all routing layers taken together (a via may cut one layer
# while the same net's pour on the other layer carries the current): union of F / In2 / In3 / B fills per net.
if "--per-net" in sys.argv:
    un = {}
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        n = z.GetNetname().split("/")[-1]
        if n not in W or n == "GND": continue
        for L in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu):
            if z.IsOnLayer(L):
                un.setdefault(n, pcbnew.SHAPE_POLY_SET()).BooleanAdd(pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L)))
    for n, f in un.items():
        f.Simplify(); n0 = f.OutlineCount()
        e = pcbnew.SHAPE_POLY_SET(f); e.Deflate(int(W[n] * 1.1 / 2 * 1e6), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 16)
        print("NET", n, "all", "union", "islands", n0, e.OutlineCount())
