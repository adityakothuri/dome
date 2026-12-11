"""D-094: rip every low-current signal track / via; keep PV, Power, GND, >=0.45 mm tracks, U101 gate drive + SW,
Kelvin taps (*_SNS_P/N and the R101 / R102 / R501 tap nets), D-093 in-pad vias (< 0.6 mm). Zones untouched.
Use: kipython scripts/d094_strip.py BOARD [--write]  (writes BOARD in place; log JSON on stdout)"""
import re, sys, json, pcbnew
bp = sys.argv[1]; b = pcbnew.LoadBoard(bp)
GATE = re.compile(r"(HIDRV|LODRV|_Q10\d_G|BTST|BST_[AB]|CHG_SW[12]|CHG_SNB|DRV_SUP|CHG_REGN)")
kel = set()
for ref in ("R101", "R102", "R501"):
    fp = b.FindFootprintByReference(ref)
    if fp:
        for p in fp.Pads():
            n = p.GetNetname()
            if n and "GND" not in n: kel.add(n)
kel_sns = {n for n in map(str, b.GetNetsByName().keys()) if re.search(r"_SNS_[PN]$", n)}
def keep_net(n, cls):
    c = cls.split(",")
    if "PV" in c or "Power" in c: return "power"
    if "GND" in n: return "gnd"
    if GATE.search(n): return "gate"
    if n in kel or n in kel_sns: return "kelvin"
    return None
wide = set()
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() >= 450000 and t.GetNetname():
        wide.add(t.GetNetname())
rip, kept, ripnets = [], {}, set()
for t in b.GetTracks():
    n = t.GetNetname(); why = keep_net(n, t.GetNetClassName())
    if not why and n in wide: why = "wide"
    if not why and t.Type() == pcbnew.PCB_VIA_T and t.GetWidth(pcbnew.F_Cu) < 600000: why = "inpad"
    if why: kept[why] = kept.get(why, 0) + 1
    else: rip.append(t); ripnets.add(n)
print(json.dumps({"kelvin_nets": sorted(kel | kel_sns), "wide_nets": sorted(wide), "kept": kept,
                  "ripped_items": len(rip), "ripped_nets": sorted(ripnets)}))
if "--write" in sys.argv:
    for t in rip: b.Remove(t)
    pcbnew.SaveBoard(bp, b)
