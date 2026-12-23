"""D-092 block membership + per-part facts (kipython, read-only). Use: kipython scripts/d092_blocks.py ABS_BOARD OUT.json
Blocks: U101 field (charger-block passives within 9 mm of U101), pack / dock iso blocks, TS comparators (ts2), Pi supply,
OVP, U502 (bar). Movable = R / C / D / NT with courtyard <= 12 mm2, not a shunt, no pad on a gate-drive / SW net."""
import json, re, sys, pcbnew
NM = 1e6
b = pcbnew.LoadBoard(sys.argv[1])
plan = {p["ref"]: p["block"] for p in json.load(open("/Users/sandhyakothuri/dome-a-pcb/state/placement_plan.json"))["parts"]}
SHUNT = {"R101", "R102", "R317", "R337", "R423", "R453", "R501"}
GATE = re.compile(r"(HIDRV|LODRV|BTST|_Q10\d_G|/SW1$|/SW2$|^SW1$|^SW2$)")
BLOCKS = {"u101": ["charger"], "packdock": ["isoA1", "isoA2", "isoP1", "isoP2"], "ts": ["ts2"], "pi": ["pi"], "ovp": ["ovp"], "u502": ["bar"]}
u101 = b.FindFootprintByReference("U101").GetPosition()
zones = [z for z in b.Zones() if not z.GetIsRuleArea() and z.IsOnLayer(pcbnew.F_Cu)]
tracks = list(b.GetTracks())
out = {}
for f in b.GetFootprints():
    ref = f.GetReference(); blk = plan.get(ref)
    name = None
    for k, v in BLOCKS.items():
        if blk in v:
            name = k
    if ref.startswith("NT"):
        name = None
    if name is None:
        continue
    p = f.GetPosition()
    if name == "u101" and ((p.x - u101.x) ** 2 + (p.y - u101.y) ** 2) ** 0.5 > 9 * NM:
        continue
    cy = f.GetCourtyard(pcbnew.F_CrtYd); bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox()
    area = bb.GetWidth() * bb.GetHeight() / NM / NM
    nets = sorted({pd.GetNetname() for pd in f.Pads()})
    wide, inpour = [], []
    for pd in f.Pads():
        for t in tracks:
            if t.GetNetCode() == pd.GetNetCode() and t.Type() != pcbnew.PCB_VIA_T and t.IsOnLayer(pcbnew.F_Cu):
                if pd.HitTest(t.GetStart()) or pd.HitTest(t.GetEnd()):
                    if t.GetWidth() >= 0.45 * NM and pd.GetNetname() != "GND":
                        wide.append(round(t.GetWidth() / NM, 2))
        for z in zones:
            if z.GetNetCode() == pd.GetNetCode() and z.GetFilledPolysList(pcbnew.F_Cu).Contains(pd.GetPosition()):
                inpour.append(pd.GetNetname().split("/")[-1])
    kind = ref.rstrip("0123456789")
    mov = kind in ("R", "C", "D") and area <= 12 and ref not in SHUNT and not any(GATE.search(n) for n in nets)
    out[ref] = {"block": name, "movable": mov, "area": round(area, 1), "nets": [n.split("/")[-1] for n in nets],
                "wide": wide, "inpour": sorted(set(inpour)), "x": round(p.x / NM, 2), "y": round(p.y / NM, 2), "locked": f.IsLocked()}
json.dump(out, open(sys.argv[2], "w"), indent=1)
import collections
c = collections.Counter((v["block"], v["movable"]) for v in out.values()); print(c)
for r, v in sorted(out.items()):
    if v["movable"] and (v["wide"] or [n for n in v["inpour"] if n != "GND"]):
        print(r, v["block"], v["nets"], v["wide"], v["inpour"])
