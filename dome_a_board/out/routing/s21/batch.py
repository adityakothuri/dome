"""batch.py REF.json [--rip] [--only NET,NET] [--k 3]: escroute every open Default / Stage link, both ends."""
import json, re, subprocess, sys, os
S = os.path.dirname(os.path.abspath(__file__))
ref = sys.argv[1]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
only = set(arg("--only", "").split(",")) - {""}
skip = set(arg("--skip", "").split(",")) - {""}
PAD = re.compile(r"^(?:PTH )?[Pp]ad (\S+) \[(.+?)\] of (\S+)")
CLS = {}
pro = json.load(open(os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pro")))
import fnmatch
pats = pro["net_settings"]["netclass_patterns"]
def cls(net):
    s = net.split("/")[-1]
    for p in pats:
        if fnmatch.fnmatchcase(net, p["pattern"]) or fnmatch.fnmatchcase(s, p["pattern"]):
            return p["netclass"]
    return "Default"
tried = set()
while True:
    d = json.load(open(ref)); progress = False
    for u in d["unconnected_items"]:
        a, b = u["items"][0], u["items"][1]
        m = re.search(r"\[(.+?)\]", a["description"]); net = m.group(1) if m else ""
        c = cls(net)
        if c not in ("Default", "Stage") or net.split("/")[-1] in ("GND",): continue
        if only and net.split("/")[-1] not in only: continue
        if net.split("/")[-1] in skip: continue
        pa, pb = PAD.match(a["description"]), PAD.match(b["description"])
        ends = []
        if pa: ends.append(("%s.%s" % (pa.group(3), pa.group(1)), ("%s.%s" % (pb.group(3), pb.group(1))) if pb else "%.3f,%.3f" % (b["pos"]["x"], b["pos"]["y"])))
        if pb: ends.append(("%s.%s" % (pb.group(3), pb.group(1)), ("%s.%s" % (pa.group(3), pa.group(1))) if pa else "%.3f,%.3f" % (a["pos"]["x"], a["pos"]["y"])))
        for sp, gl in ends:
            key = (sp, gl, "--rip" in sys.argv)
            if key in tried: continue
            tried.add(key)
            via = "0.45,0.2" if c == "Default" else "0.6,0.3"
            w = "0.15" if c == "Default" else "0.2"
            cmd = ["python3", S + "/escroute.py", ref, sp, gl, "--k", arg("--k", "2"), "--via", via, "--w", w,
                   "--layers", "In3.Cu,In2.Cu,B.Cu,F.Cu"] + (["--rip"] if "--rip" in sys.argv else [])
            r = subprocess.run(cmd, capture_output=True, text=True)
            last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
            print(net.split("/")[-1], sp, "->", gl, ":", last, "| total", len(json.load(open(ref))["unconnected_items"]), flush=True)
            if r.returncode == 0:
                progress = True; break
        if progress: break
    if not progress: break
print("DONE", len(json.load(open(ref))["unconnected_items"]))
