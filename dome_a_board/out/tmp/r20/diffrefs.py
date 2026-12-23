import glob, json, yaml, os, re
I = {}
for f in sorted(glob.glob("state/intent/B*.yaml")):
    d = yaml.safe_load(open(f))
    for r, c in d["components"].items():
        c["_file"] = os.path.basename(f); I[r] = c
M = {}
for f in glob.glob("state/placement/modules/*.json"):
    m = json.load(open(f))
    offs = [i.get("ref_offset", 0) for i in (m.get("instances") or [{"ref_offset": 0}])]
    for p in m["parts"]:
        mm = re.match(r"([A-Z]+)(\d+)$", p["ref"])
        for o in offs:
            M[mm.group(1) + str(int(mm.group(2)) + o) if mm else p["ref"]] = m["module"]
print("intent parts", len(I), "module refs", len(M))
miss = [r for r in I if r not in M]
for r in sorted(miss, key=lambda r: (I[r]["_file"], r)):
    c = I[r]
    pins = c.get("pins") or {}
    print("MISSING %-7s %-18s %-40s %s | %s" % (r, c["_file"], str(c.get("part") or c.get("value"))[:40], ("DNP " if c.get("dnp") else ""), " ".join("%s=%s" % (k, v) for k, v in list(pins.items())[:8]))[:230])
extra = [r for r in M if r not in I]
print("IN MODULES, NOT IN NETLIST:", " ".join(sorted(extra)))
