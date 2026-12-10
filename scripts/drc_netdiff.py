"""Per-net unconnected count difference between two kicad-cli DRC jsons (plain python). Use: python3 scripts/drc_netdiff.py A.json B.json
Prints nets whose count went UP (a pour split or a broken link) and the totals."""
import json, sys, collections
def cnt(p):
    c = collections.Counter()
    for u in json.load(open(p)).get("unconnected_items", []):
        d = u["items"][0]["description"]; c[d.split("[")[-1].split("]")[0] if "[" in d else d] += 1
    return c
a, b = cnt(sys.argv[1]), cnt(sys.argv[2])
up = {n: (a[n], b[n]) for n in set(a) | set(b) if b[n] > a[n]}
down = sum(1 for n in set(a) | set(b) if b[n] < a[n])
print("total", sum(a.values()), "->", sum(b.values()), "| nets better", down, "| nets WORSE", up)
