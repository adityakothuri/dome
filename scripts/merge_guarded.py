"""Add a candidate board's NEW copper to the project board one net at a time, keeping a net only if KiCad DRC stays
clean (plain python driving kipython + kicad-cli). Use:
  python3 scripts/merge_guarded.py ABS_PROJECT_BOARD ABS_CANDIDATE_BOARD LOG.jsonl [--skip NET,NET]
CANDIDATE = e.g. a Freerouting session imported onto a copy (scripts/fr_import.py ... OUT in the scratch folder); it
is only read. Per net: copy the candidate's tracks / vias of that net that the project board lacks (layer, ends,
width, net), refill + DRC; keep if errors / parity do not rise, no net's unconnected count rises and the total falls;
else restore. The project board is the only file written."""
import collections, json, os, shutil, subprocess, sys, tempfile
board, cand, log_p = sys.argv[1:4]
tmp = tempfile.mkdtemp()
KI = r'''
import sys, pcbnew
board, cand, net, mode = sys.argv[1:5]
def key(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition(); return ("v", round(p.x / 1e3), round(p.y / 1e3), t.GetNetname())
    a, b = t.GetStart(), t.GetEnd()
    e = sorted([(round(a.x / 1e3), round(a.y / 1e3)), (round(b.x / 1e3), round(b.y / 1e3))])
    return ("t", t.GetLayer(), e[0], e[1], t.GetNetname())
B = pcbnew.LoadBoard(board); C = pcbnew.LoadBoard(cand)
have = {key(t) for t in B.GetTracks()}
new = [t for t in C.GetTracks() if key(t) not in have]
if mode == "list":
    print("NETS", "|".join(sorted({t.GetNetname() for t in new}))); sys.exit()
nets = B.GetNetsByName(); n = 0
for t in new:
    if t.GetNetname() != net: continue
    if t.Type() == pcbnew.PCB_VIA_T:
        v = pcbnew.PCB_VIA(B); v.SetPosition(t.GetPosition()); v.SetWidth(t.GetWidth(pcbnew.F_Cu)); v.SetDrill(t.GetDrill())
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(nets[net]); B.Add(v)
    else:
        s = pcbnew.PCB_TRACK(B); s.SetStart(t.GetStart()); s.SetEnd(t.GetEnd()); s.SetWidth(t.GetWidth()); s.SetLayer(t.GetLayer())
        s.SetNet(nets[net]); B.Add(s)
    n += 1
print("ADDED", n); B.Save(board)
'''
kp = os.path.join(tmp, "k.py"); open(kp, "w").write(KI)
def drc():
    out = os.path.join(tmp, "d.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "--refill-zones", "-o", out, board], capture_output=True)
    d = json.load(open(out)); c = collections.Counter()
    for u in d["unconnected_items"]:
        s = u["items"][0]["description"]; c[s.split("[")[-1].split("]")[0] if "[" in s else s] += 1
    return sum(1 for v in d["violations"] if v["severity"] == "error"), len(d.get("schematic_parity", [])), c
r = subprocess.run(["kipython", kp, board, cand, "", "list"], capture_output=True, text=True)
nets = [l for l in r.stdout.splitlines() if l.startswith("NETS")][0][5:].split("|")
skip = set(sys.argv[sys.argv.index("--skip") + 1].split(",")) if "--skip" in sys.argv else set()
nets = [n for n in nets if n and n.split("/")[-1] not in skip]
e0, p0, c0 = drc(); print("start", e0, p0, sum(c0.values()), "candidate nets", len(nets), flush=True)
log = open(log_p, "a")
for net in nets:
    bak = os.path.join(tmp, "b.kicad_pcb"); shutil.copy(board, bak)
    subprocess.run(["kipython", kp, board, cand, net, "add"], capture_output=True, text=True)
    e, p, c = drc()
    worse = {n: (c0[n], c[n]) for n in set(c) | set(c0) if c[n] > c0[n]}
    ok = e <= e0 and p <= p0 and not worse and sum(c.values()) < sum(c0.values())
    if ok: c0 = c
    else: shutil.copy(bak, board)
    rec = {"net": net, "kept": ok, "errors": e, "worse": worse, "unconnected": sum(c0.values())}
    print(json.dumps(rec), flush=True); log.write(json.dumps(rec) + "\n")
print("end", sum(c0.values()))
