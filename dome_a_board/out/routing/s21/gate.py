"""gate.py REF_DRC.json [TAG]  -- run the HANDOFF gate on the project board.
kicad-cli DRC (refill, parity) + d095d_neck per zone and per net vs the s21 baselines.
Prints errors / parity / unconnected, per-net rises vs REF, neck regressions; exit 0 if PASS (errors 0, parity 0,
no net rises, no neck regression), 1 otherwise. Writes out/routing/s21/drc_TAG.json."""
import collections, json, os, re, subprocess, sys
ROOT = os.path.expanduser("~/dome-a-pcb")
B = ROOT + "/kicad/dome-a-core/dome-a-core.kicad_pcb"
S = ROOT + "/out/routing/s21"
ref = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else "cur"
out = "%s/drc_%s.json" % (S, tag)
subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--schematic-parity", "--severity-all", "--refill-zones",
                "-o", out, B], capture_output=True)


def load(p):
    d = json.load(open(p))
    err = [v for v in d["violations"] if v["severity"] == "error"]
    c = collections.Counter()
    for u in d["unconnected_items"]:
        s = u["items"][0]["description"]
        m = re.search(r"\[(.+?)\]", s); c[m.group(1) if m else s] += 1
    return d, err, c


d, err, c = load(out); _, _, c0 = load(ref)
par = len(d.get("schematic_parity", []))
rise = {n: (c0.get(n, 0), v) for n, v in c.items() if v > c0.get(n, 0)}
fell = {n: (v, c.get(n, 0)) for n, v in c0.items() if c.get(n, 0) < v}


def neck(args):
    r = subprocess.run(["kipython", ROOT + "/scripts/d095d_neck.py", B] + args, capture_output=True, text=True)
    return [l for l in r.stdout.splitlines() if l.startswith(("NECK", "NET"))]


def zkey(l):
    p = l.split(); return (p[1], p[2], p[3]), int(p[7])


def nkey(l):
    p = l.split(); return p[1], int(p[6])


zb = dict(zkey(l) for l in open(S + "/neck_base_zone.txt") if l.startswith("NECK"))
nb = dict(nkey(l) for l in open(S + "/neck_base_net.txt") if l.startswith("NET"))
zl = neck([]); nl = neck(["--per-net"])
zbad = [l for l in zl if l.startswith("NECK") and (zkey(l)[0] not in zb or zkey(l)[1] > zb[zkey(l)[0]])]
nbad = [l for l in nl if l.startswith("NET") and nkey(l)[1] > nb.get(nkey(l)[0], 0)]
pp = subprocess.run(["kipython", ROOT + "/scripts/d099_power_paths.py", B, "--erode", "0.4"], capture_output=True, text=True).stdout
psplit = [l for l in pp.splitlines() if l.startswith("SPLIT")]
ok = not err and par == 0 and not rise and not zbad and not nbad and not psplit
print("errors %d parity %d unconnected %d (ref %d) | rise %s | fell %s | neck_zone_bad %s | neck_net_bad %s | power_split %s | %s" % (
    len(err), par, len(d["unconnected_items"]), sum(c0.values()), rise, fell, zbad, nbad, psplit, "PASS" if ok else "FAIL"))
for e in err[:6]:
    print("  ERR", e["type"], e["description"][:60], [i["description"][:50] + " @%.2f,%.2f" % (i["pos"]["x"], i["pos"]["y"]) for i in e["items"]])
sys.exit(0 if ok else 1)
