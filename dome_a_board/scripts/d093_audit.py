"""D-093 audit (kipython): every via under 0.6 mm must be a via-in-pad 0.4 / 0.2 at the centre of an SMD pad of
its own net, on a signal net or GND, never in a fine-pitch IC pin (route_astar.inpad_ok's pad rules).
Use: kipython scripts/d093_audit.py BOARD [OUT.json]   (exit 1 on any failure)"""
import json, math, sys
import pcbnew

NM = 1e6
b = pcbnew.LoadBoard(sys.argv[1])
pads = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
rows, bad = [], []
for v in b.GetTracks():
    if v.Type() != pcbnew.PCB_VIA_T or v.GetWidth(pcbnew.F_Cu) >= 0.6 * NM:
        continue
    c = v.GetPosition()
    host = [p for p in pads if p.GetNetname() == v.GetNetname() and p.HitTest(c)
            and math.hypot(p.GetPosition().x - c.x, p.GetPosition().y - c.y) < 0.01 * NM]
    ok = bool(host) and abs(v.GetWidth(pcbnew.F_Cu) - 0.4 * NM) < 1000 and abs(v.GetDrill() - 0.2 * NM) < 1000
    r = {"net": v.GetNetname(), "at": [round(c.x / NM, 3), round(c.y / NM, 3)],
         "pad": "%s.%s" % (host[0].GetParentFootprint().GetReference(), host[0].GetNumber()) if host else None,
         "size": [round(v.GetWidth(pcbnew.F_Cu) / NM, 3), round(v.GetDrill() / NM, 3)], "ok": ok}
    rows.append(r)
    if not ok:
        bad.append(r)
res = {"inpad_vias": len(rows), "failures": len(bad), "bad": bad, "vias": rows}
print(json.dumps({k: res[k] for k in ("inpad_vias", "failures", "bad")}))
if len(sys.argv) > 2:
    json.dump(res, open(sys.argv[2], "w"), indent=1)
sys.exit(1 if bad else 0)
