"""Route jobs one at a time and keep each only if KiCad DRC stays clean (plain python, calls kipython + kicad-cli).
Use: python3 scripts/route_guarded.py ABS_BOARD JOBS.json LOG.jsonl [--grid 0.05] [--safe 0.04] [--retry-soft]
Per job: back up the board, run scripts/route_astar.py on that job with --write, refill + DRC (kicad-cli, schematic parity),
and keep the job only if DRC errors stay 0, parity stays 0 and NO net's unconnected count rises (a pour split or a
broken link); otherwise restore the backup. With --retry-soft a failed / rejected job is tried once more with
soft_zones ['F.Cu','B.Cu'] (other nets' pours may refill round it; the same DRC test decides).
A job {"name":..., "group":[job, job, ...]} is routed as one unit (e.g. a gate link plus the pour bridge it needs).
Never writes outside the given board; the board must be the project board (absolute path)."""
import collections, json, os, shutil, subprocess, sys, tempfile
board, jobs_p, log_p = sys.argv[1], sys.argv[2], sys.argv[3]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
grid, safe = arg("--grid", "0.05"), arg("--safe", "0.04")
HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
def drc():
    out = os.path.join(tmp, "d.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity",
                    "--refill-zones", "-o", out, board], capture_output=True)
    d = json.load(open(out))
    err = sum(1 for v in d["violations"] if v["severity"] == "error")
    c = collections.Counter()
    for u in d["unconnected_items"]:
        s = u["items"][0]["description"]; c[s.split("[")[-1].split("]")[0] if "[" in s else s] += 1
    return err, len(d.get("schematic_parity", [])), c
def attempt(job):
    jp = os.path.join(tmp, "j.json"); json.dump(job["group"] if "group" in job else [job], open(jp, "w"))
    r = subprocess.run(["kipython", os.path.join(HERE, "route_astar.py"), board, jp, "--grid", grid, "--safe", safe, "--write"],
                       capture_output=True, text=True)
    line = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    if not line:
        return {"ok": False, "err": r.stderr[-300:]}
    return {"ok": all(x["ok"] for x in line), "length_mm": round(sum(x.get("length_mm", 0) for x in line), 2),
            "vias": sum(x.get("vias", 0) for x in line)}
# D-095d (11 Dec): --neck = also reject a job that adds a power-pour neck under its needed width (d095d_neck.py:
# per zone / layer, eroded island count must not rise above the count before the job).
def necks():
    r = subprocess.run(["kipython", os.path.join(HERE, "d095d_neck.py"), board, "--all", "--per-net"], capture_output=True, text=True)
    tag = "NET" if "--neck-net" in sys.argv else "ZONE"
    return {tuple(l.split()[1:4]): int(l.split()[6]) for l in r.stdout.splitlines() if l.startswith(tag)}
NECK = "--neck" in sys.argv or "--neck-net" in sys.argv
k0 = necks() if NECK else {}
e0, p0, c0 = drc()
print("start: errors", e0, "parity", p0, "unconnected", sum(c0.values()), flush=True)
log = open(log_p, "a")
for job in json.load(open(jobs_p)):
    tries = [job]
    if "--retry-soft" in sys.argv and not job.get("soft_zones"):
        tries.append(dict(job, soft_zones=["F.Cu", "B.Cu"]))
    for jb in tries:
        bak = os.path.join(tmp, "bak.kicad_pcb"); shutil.copy(board, bak)
        res = attempt(jb)
        verdict = "no_path"
        if res.get("ok"):
            e, p, c = drc()
            worse = {n: (c0[n], c[n]) for n in set(c) | set(c0) if c[n] > c0[n]}
            if worse and "--stitch" in sys.argv and e <= e0 and p <= p0:
                # D-097: a pour island the route cut off gets a same-net stitch via (d095e_stitch.py --net)
                for n in worse:
                    subprocess.run(["kipython", os.path.join(HERE, "d095e_stitch.py"), board, "--net", n, "--write"], capture_output=True)
                e, p, c = drc()
                worse = {n: (c0[n], c[n]) for n in set(c) | set(c0) if c[n] > c0[n]}
            if e > e0 or p > p0 or worse or sum(c.values()) >= sum(c0.values()):
                verdict = "rejected errors %d parity %d worse %s total %d" % (e, p, worse, sum(c.values()))
            else:
                k = necks() if NECK else {}
                nk = {"/".join(z): (k0.get(z), v) for z, v in k.items() if v > k0.get(z, v)}
                if nk:
                    verdict = "rejected neck %s" % nk
                else:
                    verdict = "kept"; c0 = c; k0 = k or k0
        if verdict != "kept":
            shutil.copy(bak, board)
        rec = {"name": jb.get("name"), "net": jb.get("net", "group"), "soft": bool(jb.get("soft_zones")), "verdict": verdict,
               **{k: res[k] for k in ("length_mm", "vias") if k in res}, "unconnected": sum(c0.values())}
        print(json.dumps(rec), flush=True); log.write(json.dumps(rec) + "\n"); log.flush()
        if verdict == "kept":
            break
print("end unconnected", sum(c0.values()))
