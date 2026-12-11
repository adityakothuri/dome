"""D-095c audit (kipython): every In1.Cu track (net, length), In1 hop length per net vs 10 mm, and the In1 GND fill's
island count after refill. Use: kipython scripts/d095c_audit.py BOARD OUT.json"""
import json, sys, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); L = pcbnew.In1_Cu
per = collections.defaultdict(float); segs = []
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetLayer() == L:
        ln = t.GetLength() / 1e6; per[t.GetNetname()] += ln
        segs.append([t.GetNetname(), round(pcbnew.ToMM(t.GetStart().x), 2), round(pcbnew.ToMM(t.GetStart().y), 2), round(ln, 2)])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
isl = {}
for z in b.Zones():
    if not z.GetIsRuleArea() and z.IsOnLayer(L):
        isl[z.GetZoneName() or z.GetNetname()] = z.GetFilledPolysList(L).OutlineCount()
r = {"in1_tracks": segs, "in1_len_per_net": {k: round(v, 2) for k, v in per.items()},
     "over_10mm": [k for k, v in per.items() if v > 10.0], "in1_fill_islands": isl}
json.dump(r, open(sys.argv[2], "w"), indent=1); print(json.dumps({k: r[k] for k in ("in1_len_per_net", "over_10mm", "in1_fill_islands")}))
