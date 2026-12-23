"""D-104 (19 Dec 2026, audit SL-002 / P-03): U1201 (BTG7016A) exposed pad heat path.
The six EP thermal vias reached VBAT_SYS copper on F.Cu only. Adds VBAT_SYS islands on In2.Cu, In3.Cu and B.Cu
under and above U1201 (solid pad connection, so the EP vias tie in), and 8 stitching vias (0.85 / 0.3 mm) in the
F.Cu VBAT_SYS strip above the package. In1 / In4 stay GND planes. Then refills every zone and saves.
kipython scripts/d104_u1201_thermal.py [--write]"""
import sys, os, pcbnew
B = os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
b = pcbnew.LoadBoard(B)
I = pcbnew.FromMM
net = b.FindNet("VBAT_SYS")
ref = [z for z in b.Zones() if z.GetZoneName() == "PWR_VBAT_SYS_F.Cu_2"][0]
ISL = {  # layer: (x0, y0, x1, y1) mm. Bounds clear: CHG_BUS B.Cu zone (y <= 76.0), A1_CHG_EN In2 (y 76.56),
         # SL_VIN vias / B.Cu tracks (x >= 110.6), SL_IN In3 via (x <= 106.05). Fill clears the rest.
    pcbnew.In2_Cu: (105.4, 77.4, 110.3, 89.6),
    pcbnew.In3_Cu: (106.3, 77.4, 110.3, 92.0),
    pcbnew.B_Cu:   (104.0, 77.4, 110.3, 92.0),
}
for L, (x0, y0, x1, y1) in ISL.items():
    z = pcbnew.ZONE(b)
    z.SetLayer(L); z.SetNet(net)
    z.SetZoneName("PWR_VBAT_SYS_%s_U1201" % b.GetLayerName(L).replace(".Cu", ""))
    z.SetAssignedPriority(150)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetMinThickness(ref.GetMinThickness()); z.SetLocalClearance(ref.GetLocalClearance())
    z.SetIslandRemovalMode(ref.GetIslandRemovalMode())
    o = z.Outline(); o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(I(x), I(y))
    z.SetLocked(True)
    b.Add(z)
VIAS = [(x, y) for y in (79.6, 80.8, 82.0, 83.2) for x in (106.7, 108.1)]
for x, y in VIAS:
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(I(x), I(y)))
    v.SetWidth(I(0.85)); v.SetDrill(I(0.3)); v.SetNet(net); v.SetLocked(True); b.Add(v)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for z in b.Zones():
    if z.GetZoneName().endswith("_U1201"):
        L = z.GetLayer(); fp = z.GetFilledPolysList(L)
        print(z.GetZoneName(), "filled mm2 %.1f" % (fp.Area() / 1e12), "outlines", fp.OutlineCount())
if "--write" in sys.argv:
    pcbnew.SaveBoard(B, b); print("saved")
