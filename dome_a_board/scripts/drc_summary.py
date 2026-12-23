"""Summarise a kicad-cli DRC json: counts per type (errors / warnings), unconnected count per net, and the
first items of every error type. Use: python3 scripts/drc_summary.py drc.json [--items N] [--net-filter X]"""
import json, sys, collections
d = json.load(open(sys.argv[1]))
N = int(sys.argv[sys.argv.index("--items") + 1]) if "--items" in sys.argv else 3
c = collections.Counter((v["severity"], v["type"]) for v in d.get("violations", []))
for k, n in sorted(c.items()):
    print(k, n)
un = d.get("unconnected_items", [])
print("unconnected", len(un))
nets = collections.Counter()
for u in un:
    for it in u["items"][:1]:
        desc = it["description"]
        nets[desc.split("[")[-1].split("]")[0] if "[" in desc else desc] += 1
print("unconnected by net (top 40):", nets.most_common(40))
print("parity", len(d.get("schematic_parity", [])))
for (sev, t), n in sorted(c.items()):
    if sev != "error":
        continue
    k = 0
    for v in d["violations"]:
        if v["type"] == t and k < N:
            print(" ", t, "|", " || ".join("%s @(%.2f,%.2f)" % (i["description"], i["pos"]["x"], i["pos"]["y"]) for i in v["items"]))
            k += 1
