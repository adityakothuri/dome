"""Jobs for the open links inside a box (plain python). Use: python3 scripts/d095g_box_jobs.py DRC.json OUT.json x0,y0,x1,y1 BOARD
Runs jobs_from_drc --d095a on the nets that have an unconnected item inside the box, adds In1 hops (d095c_jobs.py) and
soft zones to signal jobs, GND jobs as in-pad first then 0.6 / 0.3 dog-bones."""
import json, os, subprocess, sys, tempfile
d, out, box, board = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(",")], sys.argv[4]
H = os.path.dirname(os.path.abspath(__file__)); t = tempfile.mkdtemp()
D = json.load(open(d)); nets = set()
for u in D["unconnected_items"]:
    if any(box[0] <= i["pos"]["x"] <= box[2] and box[1] <= i["pos"]["y"] <= box[3] for i in u["items"]):
        nets.add(u["items"][0]["description"].split("[")[-1].split("]")[0])
j, jc = os.path.join(t, "j.json"), os.path.join(t, "jc.json")
subprocess.run(["python3", os.path.join(H, "jobs_from_drc.py"), d, j, "--d095a", "--nets", ",".join(sorted(nets))], capture_output=True)
jobs = json.load(open(j))
subprocess.run(["kipython", os.path.join(H, "d095c_jobs.py"), board, j, jc], capture_output=True)
cj = {x["name"]: x for x in json.load(open(jc))} if os.path.exists(jc) else {}
g = [x for x in jobs if x["net"].split("/")[-1] == "GND"]
res = [{"name": "GNDIP_" + x["start_pad"], "net": x["net"], "gnd_inpad": x["start_pad"]} for x in g] + \
      [dict(x, via=[0.6, 0.3], layers=["F.Cu", "B.Cu"], margin=6, soft_zones=True) for x in g] + \
      [dict(cj.get(x["name"], x), soft_zones=True) for x in jobs if not x["net"].split("/")[-1] == "GND"]
# real net classes: the 0.45 / 0.2 via is Default-class only (D-095a); Power / PV 0.85 / 0.3 (D-090a), Stage 0.6 / 0.3
cls = json.loads(subprocess.run(["kipython", "-c", "import pcbnew,json,sys; b=pcbnew.LoadBoard(sys.argv[1]); print(json.dumps({str(n): v.GetNetClassName() for n, v in b.GetNetsByName().items()}))", board], capture_output=True, text=True).stdout.strip().splitlines()[-1])
for x in res:
    c = cls.get(x["net"], "Default").split(",")
    if "via" in x and x.get("via") == [0.45, 0.2] and "Default" not in c:
        x["via"] = [0.85, 0.3] if ("Power" in c or "PV" in c) else [0.6, 0.3]; x["width"] = max(x.get("width", 0.2), 0.2)
    if x["net"].split("/")[-1] != "GND" and "via" in x and x["via"] == [0.6, 0.3] and ("Power" in c or "PV" in c):
        x["via"] = [0.85, 0.3]
json.dump(res, open(out, "w")); print("nets", len(nets), "jobs", len(res))
