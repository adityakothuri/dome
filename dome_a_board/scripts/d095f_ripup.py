"""D-095f local rip-up and re-route (plain python; kipython + kicad-cli). Use:
  python3 scripts/d095f_ripup.py ABS_PROJECT_BOARD LOG.jsonl [--max N]
Per open link (jobs_from_drc --d095a, signal and GND, power feeds too): route it with route_astar ignoring other nets'
Default-class tracks / vias (ignore_sig) and with soft zones; rip the Default-class copper it collides with
(d095f_rip_victims.py); re-route the victims' broken links with route_guarded.py --neck (soft zones, In1 hops per
d095c_jobs.py). Keep only if kicad-cli DRC errors 0, parity 0, no new power-pour neck and the total fell."""
import collections, json, os, shutil, subprocess, sys, tempfile
board, log_p = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp()
pro = board.replace(".kicad_pcb", ".kicad_pro"); PRO = open(pro).read()
MAXJ = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 999
def kp(*a):
    r = subprocess.run(["kipython"] + list(a), capture_output=True, text=True)
    if open(pro).read() != PRO: open(pro, "w").write(PRO); print("pro restored", flush=True)
    return r.stdout
def drc(out):
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "--refill-zones", "-o", out, board], capture_output=True)
    d = json.load(open(out)); c = collections.Counter()
    for u in d["unconnected_items"]:
        s = u["items"][0]["description"]; c[s.split("[")[-1].split("]")[0] if "[" in s else s] += 1
    return sum(1 for v in d["violations"] if v["severity"] == "error"), len(d.get("schematic_parity", [])), c
def necks():
    return {tuple(l.split()[1:4]): int(l.split()[6]) for l in kp(os.path.join(HERE, "d095d_neck.py"), board, "--all").splitlines() if l.startswith("ZONE")}
d0p = os.path.join(tmp, "d0.json")
e0, p0, c0 = drc(d0p); k0 = necks(); print("start", e0, p0, sum(c0.values()), flush=True)
jp = os.path.join(tmp, "jobs.json")
subprocess.run(["python3", os.path.join(HERE, "jobs_from_drc.py"), d0p, jp, "--d095a"], capture_output=True)
jobs = json.load(open(jp))[:MAXJ]
log = open(log_p, "a")
for job in jobs:
    if job["net"].split("/")[-1] == "GND":
        job = dict(job, via=[0.6, 0.3], layers=["F.Cu", "B.Cu"], margin=6)
    job = dict(job, ignore_sig=True, soft_zones=True)
    bak = os.path.join(tmp, "bak.kicad_pcb"); shutil.copy(board, bak)
    j1 = os.path.join(tmp, "j1.json"); json.dump([job], open(j1, "w"))
    out = [json.loads(l) for l in kp(os.path.join(HERE, "route_astar.py"), board, j1, "--grid", "0.05", "--safe", "0.04", "--write").splitlines() if l.startswith("{")]
    rec = {"name": job["name"], "start": sum(c0.values())}
    if not out or not out[0].get("ok"):
        rec["verdict"] = "no_path"; shutil.copy(bak, board)
    else:
        vo = [l for l in kp(os.path.join(HERE, "d095f_rip_victims.py"), bak, board).splitlines() if l.startswith("{")]
        if not vo:
            rec["verdict"] = "victim_script_failed"; shutil.copy(bak, board)
            print(json.dumps(rec), flush=True); log.write(json.dumps(rec) + "\n"); log.flush(); continue
        v = json.loads(vo[-1])
        rec["victims"] = v["victims"]; rec["removed"] = v["removed"]
        d1 = os.path.join(tmp, "d1.json"); drc(d1)
        vj, vc, vs = (os.path.join(tmp, x) for x in ("vj.json", "vc.json", "vs.json"))
        if v["victims"]:
            subprocess.run(["python3", os.path.join(HERE, "jobs_from_drc.py"), d1, vj, "--d095a", "--nets", ",".join(v["victims"])], capture_output=True)
            vjobs = json.load(open(vj)) if os.path.exists(vj) else []
            kp(os.path.join(HERE, "d095c_jobs.py"), board, vj, vc)
            cj = {x["name"]: x for x in json.load(open(vc))} if os.path.exists(vc) else {}
            json.dump([dict(cj.get(x["name"], x), soft_zones=True) for x in vjobs], open(vs, "w"))
            subprocess.run(["python3", os.path.join(HERE, "route_guarded.py"), board, vs, os.path.join(tmp, "g.jsonl"), "--neck"], capture_output=True)
        e, p, c = drc(os.path.join(tmp, "d2.json"))
        k = necks(); nk = {"/".join(z): (k0.get(z), x) for z, x in k.items() if x > k0.get(z, x)}
        rec.update({"end": sum(c.values()), "errors": e, "necks": nk})
        if e == 0 and p == 0 and not nk and sum(c.values()) < sum(c0.values()):
            rec["verdict"] = "kept"; e0, p0, c0, k0 = e, p, c, k
        else:
            rec["verdict"] = "restored"; shutil.copy(bak, board)
    print(json.dumps(rec)[:300], flush=True); log.write(json.dumps(rec) + "\n"); log.flush()
print("end", sum(c0.values()), flush=True)
