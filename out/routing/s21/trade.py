"""trade.py REF PAD GOAL [--via d,dr] [--gl F.Cu] [--k 3]: escape via at PAD ripping Default-class blockers (esc --rip),
route PAD's link to GOAL, then re-route every link of the ripped nets (rj from each open link end, all layers);
keep only if the final gate vs REF passes with a lower total. Plain python."""
import json, subprocess, sys, os, shutil, re
S = os.path.dirname(os.path.abspath(__file__)); R = os.path.expanduser("~/dome-a-pcb"); B = R + "/kicad/dome-a-core/dome-a-core.kicad_pcb"
ref, pad, goal = sys.argv[1:4]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
VIA = arg("--via", "0.45,0.2"); GL = arg("--gl", "F.Cu"); K = int(arg("--k", "3"))
r = subprocess.run(["kipython", S + "/esc.py", B, pad, "--n", "30", "--rip", "--r", "2.5"], capture_output=True, text=True)
d = json.loads([l for l in r.stdout.splitlines() if l.startswith("{")][0]); net = d["net"]; short = net.split("/")[-1]
picks = []
for c in d["best"]:
    if all(abs(c["at"][0] - q["at"][0]) + abs(c["at"][1] - q["at"][1]) > 0.3 for q in picks): picks.append(c)
    if len(picks) >= K: break
base = len(json.load(open(ref))["unconnected_items"])
PADRE = re.compile(r"^(?:PTH )?[Pp]ad (\S+) \[(.+?)\] of (\S+) on (\S+)"); LAY = re.compile(r" on (\S+\.Cu)")


def end(it):
    m = PADRE.match(it["description"]); p = "%.3f,%.3f" % (it["pos"]["x"], it["pos"]["y"])
    if m: return "%s.%s" % (m.group(3), m.group(1)), ("F.Cu" if "F.Cu" in m.group(4) else "B.Cu" if "B.Cu" in m.group(4) else "In3.Cu")
    if it["description"].startswith("Via"): return p, "In3.Cu"
    l = LAY.search(it["description"]); return p, (l.group(1) if l else "F.Cu")


for c in picks:
    shutil.copy(B, S + "/bak_trade.kicad_pcb")
    ops = [{"op": "del", "uuid": u} for u in c["rip_uuid"]]
    if c["stub"] > 0.001: ops.append({"op": "track", "net": net, "layer": d["layer"], "w": 0.15, "pts": ["PAD:" + pad, c["at"]]})
    ops.append({"op": "via", "net": net, "at": c["at"], "d": c["via"][0], "drill": c["via"][1]})
    json.dump(ops, open(S + "/trade_ops.json", "w"))
    subprocess.run(["kipython", S + "/ops.py", S + "/trade_ops.json"], capture_output=True)
    subprocess.run(["python3", S + "/gate.py", ref, "tr0"], capture_output=True)
    cur = S + "/drc_tr0.json"
    ok = subprocess.run(["python3", S + "/rj.py", cur, short, "%g,%g" % tuple(c["at"]), goal, "In3.Cu", VIA, "0.15", "In3.Cu,In2.Cu,B.Cu,F.Cu"],
                        capture_output=True, text=True, env=dict(os.environ, GL=GL)).returncode == 0
    print(" cand", c["at"], "rips", c["rip_nets"], "target", "ok" if ok else "fail", flush=True)
    if ok:
        cur = S + "/drc_tr1.json"; shutil.copy(S + "/drc_rj.json", cur)
        for rn in c["rip_nets"]:
            for _ in range(4):
                dd = json.load(open(cur)); links = [u for u in dd["unconnected_items"] if ("[%s]" % rn in u["items"][0]["description"]) or ("/%s]" % rn in u["items"][0]["description"])]
                if not links: break
                a, b = links[0]["items"]; done = False
                for x, y in ((a, b), (b, a)):
                    (sp, sl), (gp, gl) = end(x), end(y)
                    rr = subprocess.run(["python3", S + "/rj.py", cur, rn, sp, gp, sl, "0.45,0.2", "0.15", "F.Cu,In3.Cu,In2.Cu,B.Cu"],
                                        capture_output=True, text=True, env=dict(os.environ, GL=gl))
                    if rr.returncode == 0: shutil.copy(S + "/drc_rj.json", cur); done = True; break
                if not done: break
        g = subprocess.run(["python3", S + "/gate.py", ref, "trf"], capture_output=True, text=True)
        tot = len(json.load(open(S + "/drc_trf.json"))["unconnected_items"])
        print("  final", g.stdout.strip().splitlines()[0][:160], flush=True)
        if g.returncode == 0 and tot < base:
            shutil.copy(S + "/drc_trf.json", ref); print("KEPT"); sys.exit(0)
    shutil.copy(S + "/bak_trade.kicad_pcb", B)
print("NONE"); sys.exit(1)
