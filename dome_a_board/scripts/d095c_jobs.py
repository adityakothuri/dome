"""D-095c: In1 hop jobs (kipython). Use: kipython scripts/d095c_jobs.py BOARD JOBS_IN.json JOBS_OUT.json
Takes the D-095a signal jobs (0.45 / 0.2 via) and allows In1.Cu at a high layer cost, with keep-out boxes (1 mm
margin) over: rule area U101_FANOUT, every charger inductor / FET footprint (L1xx, Q101-Q104), and all copper of
the switch-node, gate-drive and bootstrap nets and PI_SW. In1 length per hop is audited after (d095c_audit.py)."""
import json, re, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); M = 1.0
bad = re.compile(r"(CHG_SW[12]|HIDRV|LODRV|_Q10\d_G|BTST|BST_[AB]|CHG_SNB|PI_SW)$")
boxes = []
def add(bb):
    boxes.append([pcbnew.ToMM(bb.GetLeft()) - M, pcbnew.ToMM(bb.GetTop()) - M, pcbnew.ToMM(bb.GetRight()) + M, pcbnew.ToMM(bb.GetBottom()) + M])
for z in b.Zones():
    if (z.GetIsRuleArea() and z.GetZoneName() == "U101_FANOUT") or (not z.GetIsRuleArea() and bad.search(z.GetNetname())):
        add(z.GetBoundingBox())
for f in b.GetFootprints():
    r = f.GetReference()
    if re.match(r"L1\d\d$", r) or r in ("Q101", "Q102", "Q103", "Q104"):
        add(f.GetBoundingBox(False))
for t in b.GetTracks():
    if bad.search(t.GetNetname()):
        add(t.GetBoundingBox())
jobs = [j for j in json.load(open(sys.argv[2])) if j.get("via") == [0.45, 0.2]]
for j in jobs:
    j["layers"] = ["F.Cu", "In2.Cu", "In3.Cu", "B.Cu", "In1.Cu"]; j["layer_cost"] = {"In1.Cu": 6.0}; j["in1_forbid"] = boxes
json.dump(jobs, open(sys.argv[3], "w"))
print("jobs", len(jobs), "keep-out boxes", len(boxes))
