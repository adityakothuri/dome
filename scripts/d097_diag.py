"""D-097 per-link blocker diagnosis (plain python; kipython dry runs, nothing written). Use:
  python3 scripts/d097_diag.py ABS_BOARD DRC.json JOBS.json GUARD.jsonl OUT.json
Per open link (job), the FIRST reason the best path fails:
  a = a path exists but the guard rejected it for splitting / necking a power pour (pour named, from GUARD.jsonl)
  b = a path exists but DRC errors rose (from GUARD.jsonl)
  e = no path with other copper as is, but a path when other nets' signal (Default-class) copper is ignored
  c = no legal via site within 3 mm of the start pad even with signal copper ripped (c_pour: a site exists only if
      other nets' pours yield; c_hard: none even then: pads / power tracks / holes)
  d = a via site exists, still no path with signal copper ignored."""
import json, os, subprocess, sys, tempfile, collections
board, drc_p, jobs_p, guard_p, out_p = sys.argv[1:6]
H = os.path.dirname(os.path.abspath(__file__)); t = tempfile.mkdtemp()
guard = {}
for l in open(guard_p):
    r = json.loads(l); guard[r["name"]] = r["verdict"]
def dry(job):
    jp = os.path.join(t, "j.json"); json.dump([job], open(jp, "w"))
    o = subprocess.run(["kipython", os.path.join(H, "route_astar.py"), board, jp, "--grid", "0.05", "--safe", "0.04"], capture_output=True, text=True).stdout
    r = [json.loads(x) for x in o.splitlines() if x.startswith("{")]
    return bool(r and r[0].get("ok"))
def site(pad, soft):
    a = ["kipython", os.path.join(H, "d097_viasite.py"), board, pad] + (["--soft"] if soft else [])
    o = subprocess.run(a, capture_output=True, text=True).stdout
    r = [json.loads(x) for x in o.splitlines() if x.startswith("{")]
    return bool(r and r[0].get("ok"))
res = []
for job in json.load(open(jobs_p)):
    if "start_pad" not in job: continue
    rec = {"name": job["name"], "net": job["net"], "pad": job["start_pad"], "goal": job.get("goal_pad")}
    v = guard.get(job["name"], "")
    if dry(job):
        if "worse" in v and "worse {}" not in v: rec["reason"] = "a"; rec["detail"] = v
        elif "neck" in v: rec["reason"] = "a"; rec["detail"] = v
        elif "errors" in v and not v.startswith("rejected errors 0"): rec["reason"] = "b"; rec["detail"] = v
        else: rec["reason"] = "routes_now"; rec["detail"] = v
    elif dry(dict(job, ignore_sig=True)):
        rec["reason"] = "e"
    elif not site(job["start_pad"], False):
        rec["reason"] = "c_pour" if site(job["start_pad"], True) else "c_hard"
    else:
        rec["reason"] = "d"
    res.append(rec); print(json.dumps(rec)[:200], flush=True)
json.dump(res, open(out_p, "w"), indent=1)
print(json.dumps(collections.Counter(r["reason"] for r in res)))
