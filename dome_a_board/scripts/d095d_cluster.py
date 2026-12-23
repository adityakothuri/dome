"""D-095d cluster driver (plain python; kipython + kicad-cli). Use:
  python3 scripts/d095d_cluster.py ABS_PROJECT_BOARD LOG.jsonl [--max N] [--cells x,y;x,y]
Per 10 mm cell of unconnected items (densest first): reshape the power pours boxing it (d095d_reshape.py: corridors at
trace_widths.md width x 1.2; never GND, PV, CHG_SW1/2, CHG_VIN, CHG_OUT, CHG_BAT, or a net of the cell's own links),
refill + DRC: errors 0, parity 0, no net's unconnected count up, d095d_neck.py no new neck; then route the cell's links
(jobs_from_drc --d095a, In1 hops per d095c_jobs.py, soft zones) with route_guarded.py --neck. The cell is kept only
if the board total fell; otherwise the board is restored. The .kicad_pro is compared after every kipython save."""
import collections, json, os, re, shutil, subprocess, sys, tempfile
board, log_p = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp()
pro = board.replace(".kicad_pcb", ".kicad_pro"); PRO = open(pro).read()
MAXC = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 99
PROT = re.compile(r"^(GND|CHG_SW[12]|CHG_VIN|CHG_OUT|CHG_BAT|PI_SW)$")
def kp(*a):
    r = subprocess.run(["kipython"] + list(a), capture_output=True, text=True)
    if open(pro).read() != PRO: open(pro, "w").write(PRO); print("pro restored", flush=True)
    return r.stdout
def drc(out):
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "--refill-zones", "-o", out, board], capture_output=True)
    d = json.load(open(out)); c = collections.Counter()
    for u in d["unconnected_items"]:
        s = u["items"][0]["description"]; c[s.split("[")[-1].split("]")[0] if "[" in s else s] += 1
    return sum(1 for v in d["violations"] if v["severity"] == "error"), len(d.get("schematic_parity", [])), c, d
def necks():
    return {tuple(l.split()[1:4]): int(l.split()[6]) for l in kp(os.path.join(HERE, "d095d_neck.py"), board, "--all").splitlines() if l.startswith("ZONE")}
ZI = r'''
import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); out = []
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    L = [b.GetLayerName(l) for l in z.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)]
    if L[0] not in ("F.Cu", "In2.Cu", "B.Cu"): continue
    bb = z.GetBoundingBox()
    out.append([z.GetZoneName(), z.GetNetname(), z.GetNetClassName(), [pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())]])
print(json.dumps(out))
'''
zp = os.path.join(tmp, "zi.py"); open(zp, "w").write(ZI)
log = open(log_p, "a"); done = set(); n = 0
e0, p0, c0, d0 = drc(os.path.join(tmp, "d0.json")); k0 = necks()
print("start", e0, p0, sum(c0.values()), flush=True)
while n < MAXC:
    cells = collections.defaultdict(list)
    for u in d0["unconnected_items"]:
        a = u["items"][0]; cells[(int(a["pos"]["x"] // 10) * 10, int(a["pos"]["y"] // 10) * 10)].append(u)
    order = [k for k in sorted(cells, key=lambda k: (-sum("[GND]" in u["items"][0]["description"] for u in cells[k]), -len(cells[k]))) if k not in done]
    if not order: break
    cell = order[0]; done.add(cell); n += 1
    own = set(); xs, ys = [], []
    for u in cells[cell]:
        for it in u["items"]:
            own.add(it["description"].split("[")[-1].split("]")[0]); xs.append(it["pos"]["x"]); ys.append(it["pos"]["y"])
    box = [min(xs) - 3, min(ys) - 3, max(xs) + 3, max(ys) + 3]
    zones = [z for z in json.loads(kp(zp, board)) if not PROT.match(z[1].split("/")[-1]) and "PV" not in z[2].split(",") and z[1] not in own
             and not (z[3][2] < box[0] or z[3][0] > box[2] or z[3][3] < box[1] or z[3][1] > box[3])]
    bak = os.path.join(tmp, "bak.kicad_pcb"); shutil.copy(board, bak)
    rec = {"cell": cell, "links": len(cells[cell]), "zones": [z[0] for z in zones], "start": sum(c0.values())}
    rec["reshape"] = []; e, p, c, d = e0, p0, c0, d0; kk = k0
    for z in zones:
        zb = os.path.join(tmp, "zb.kicad_pcb"); shutil.copy(board, zb)
        out = [l for l in kp(os.path.join(HERE, "d095d_reshape2.py"), board, z[0], "--write").splitlines() if l.startswith("reshape2")]
        e1, p1, c1, d1 = drc(os.path.join(tmp, "d1.json"))
        worse = {k: (c[k], c1[k]) for k in c1 if c1[k] > c[k]}
        k1 = necks(); nk = {"/".join(q): (kk.get(q), v) for q, v in k1.items() if v > kk.get(q, v)}
        if e1 > e or p1 > p or worse or nk or not out:
            shutil.copy(zb, board)
        else:
            rec["reshape"] += out; e, p, c, d, kk = e1, p1, c1, d1, k1
    dj = os.path.join(tmp, "dc.json"); json.dump(d, open(dj, "w"))
    nets = ",".join(sorted(own))
    jp, jc, js = (os.path.join(tmp, x) for x in ("j.json", "jc.json", "js.json"))
    subprocess.run(["python3", os.path.join(HERE, "jobs_from_drc.py"), dj, jp, "--d095a", "--nets", nets], capture_output=True)
    jobs = json.load(open(jp)) if os.path.exists(jp) else []
    kp(os.path.join(HERE, "d095c_jobs.py"), board, jp, jc)
    cj = {x["name"]: x for x in json.load(open(jc))} if os.path.exists(jc) else {}
    jobs = [dict(cj.get(x["name"], x), soft_zones=True) for x in jobs]
    if any(x["net"].split("/")[-1] == "GND" for x in jobs):
        g = [x for x in jobs if x["net"].split("/")[-1] == "GND"]
        jobs = [{"name": "GNDIP_" + x["start_pad"], "net": x["net"], "gnd_inpad": x["start_pad"]} for x in g] + \
               [dict(x, via=[0.6, 0.3], layers=["F.Cu", "B.Cu"], margin=6) for x in g] + [x for x in jobs if not x["net"].split("/")[-1] == "GND"]
    json.dump(jobs, open(js, "w"))
    gl = os.path.join(tmp, "g.jsonl")
    subprocess.run(["python3", os.path.join(HERE, "route_guarded.py"), board, js, gl, "--neck"], capture_output=True)
    e2, p2, c2, d2 = drc(os.path.join(tmp, "d2.json"))
    rec.update({"jobs": len(jobs), "end": sum(c2.values()), "errors": e2})
    if e2 == 0 and p2 == 0 and sum(c2.values()) < sum(c0.values()):
        rec["verdict"] = "kept"; e0, p0, c0, d0 = e2, p2, c2, d2; k0 = necks()
    else:
        rec["verdict"] = "restored"; shutil.copy(bak, board)
    print(json.dumps(rec)[:400], flush=True); log.write(json.dumps(rec) + "\n"); log.flush()
print("end", sum(c0.values()), flush=True)
