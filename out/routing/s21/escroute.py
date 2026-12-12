"""escroute.py REF_DRC.json START_PAD GOAL(pad REF.N | x,y) [--k 6] [--rip] [--w 0.15] [--via 0.45,0.2] [--stubw 0.2]
             [--layers In3.Cu,In2.Cu,B.Cu,F.Cu] [--margin 8] [--goal-radius 0.25]
For one open link: escape via at START_PAD (esc.py candidates), then route_astar from that via to GOAL on the given
layers (other nets' pours soft); each candidate gated by gate.py (errors 0, parity 0, no net rises, no neck
regression) and kept only if the unconnected total falls. With --rip, Default-class tracks / vias blocking the
via are removed first and their nets re-routed (route_guarded-style jobs from the new DRC) before the gate.
Plain python; exit 0 when a candidate was kept (ref json updated in place)."""
import json, os, subprocess, sys, shutil
S = os.path.dirname(os.path.abspath(__file__)); R = os.path.expanduser("~/dome-a-pcb")
B = R + "/kicad/dome-a-core/dome-a-core.kicad_pcb"
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ref, sp, goal = sys.argv[1], sys.argv[2], sys.argv[3]
K = int(arg("--k", "6")); W = float(arg("--w", "0.15")); VIA = list(map(float, arg("--via", "0.45,0.2").split(",")))
LAY = arg("--layers", "In3.Cu,In2.Cu,B.Cu,F.Cu").split(","); STUBW = arg("--stubw", "0.2")


def kp(*a):
    r = subprocess.run(["kipython"] + list(a), capture_output=True, text=True)
    return [l for l in r.stdout.splitlines() if l.startswith("{")], r


def total(p):
    return len(json.load(open(p))["unconnected_items"])


esc_args = [S + "/esc.py", B, sp, "--n", "60", "--w", STUBW] + (["--rip"] if "--rip" in sys.argv else [])
if "--escvia" in sys.argv: esc_args += ["--via", arg("--escvia", "")]
if "--r" in sys.argv: esc_args += ["--r", arg("--r", "")]
out, _ = kp(*esc_args)
d = json.loads(out[0]); net = d["net"]; layer = d["layer"]
# diverse candidates: skip spots within 0.3 mm of an earlier pick
picks = []
for c in d["best"]:
    if all(abs(c["at"][0] - q["at"][0]) + abs(c["at"][1] - q["at"][1]) > 0.3 for q in picks):
        picks.append(c)
    if len(picks) >= K: break
print("net", net, "candidates", len(d["best"]), "picks", [(q["at"], q["rips"]) for q in picks], flush=True)
base = total(ref)
fp, pn = sp.split(".")
for c in picks:
    shutil.copy(B, S + "/bak_er.kicad_pcb")
    vx, vy = c["at"]
    ops = [{"op": "del", "uuid": u} for u in c["rip_uuid"]]
    # pad centre from esc: re-read
    ops += [{"op": "via", "net": net, "at": [vx, vy], "d": c["via"][0], "drill": c["via"][1]}]
    if c["stub"] > 0.001:
        ops.insert(len(c["rip_uuid"]), {"op": "track", "net": net, "layer": layer, "w": float(STUBW), "pts": ["PAD:" + sp, [vx, vy]]})
    json.dump(ops, open(S + "/er_ops.json", "w"))
    subprocess.run(["kipython", S + "/ops.py", S + "/er_ops.json"], capture_output=True)
    done = False
    for L0 in arg("--starts", "In3.Cu,In2.Cu").split(","):
        job = {"name": "er", "net": net, "start": [vx, vy], "start_layer": L0, "width": W, "layers": LAY,
               "via": VIA, "soft_zones": True, "margin": float(arg("--margin", "8")), "max_nodes": 1500000}
        if "," in goal:
            job["goal"] = list(map(float, goal.split(","))); job["goal_radius"] = float(arg("--goal-radius", "0.25")); job["goal_layers"] = [arg("--goal-layer", "F.Cu")]
        else:
            job["goal_pad"] = goal
        json.dump([job], open(S + "/er_job.json", "w"))
        shutil.copy(B, S + "/bak_er2.kicad_pcb")
        o, r = kp(R + "/scripts/route_astar.py", B, S + "/er_job.json", "--grid", "0.05", "--safe", "0.04", "--write")
        res = json.loads(o[0]) if o else {"ok": False}
        if not res.get("ok"):
            shutil.copy(S + "/bak_er2.kicad_pcb", B); continue
        subprocess.run(["kipython", S + "/dedupe.py", B], capture_output=True)
        if c["rip_uuid"]:
            # re-route the ripped nets from a fresh DRC
            subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--schematic-parity", "--severity-all",
                            "--refill-zones", "-o", S + "/er_drc.json", B], capture_output=True)
            subprocess.run(["python3", R + "/scripts/jobs_from_drc.py", S + "/er_drc.json", S + "/er_rjobs.json", "--d095a",
                            "--nets", ",".join(c["rip_nets"])], capture_output=True)
            rj = json.load(open(S + "/er_rjobs.json"))
            for j in rj:
                j["soft_zones"] = True
            json.dump(rj, open(S + "/er_rjobs.json", "w"))
            kp(R + "/scripts/route_astar.py", B, S + "/er_rjobs.json", "--grid", "0.05", "--safe", "0.04", "--write")
            subprocess.run(["kipython", S + "/dedupe.py", B], capture_output=True)
        g = subprocess.run(["python3", S + "/gate.py", ref, "er"], capture_output=True, text=True)
        print("  cand", c["at"], "L0", L0, g.stdout.strip().splitlines()[0][:200], flush=True)
        if g.returncode == 0 and total(S + "/drc_er.json") < base:
            shutil.copy(S + "/drc_er.json", ref); done = True; break
        shutil.copy(S + "/bak_er2.kicad_pcb", B)
    if done:
        print("KEPT", c["at"]); sys.exit(0)
    shutil.copy(S + "/bak_er.kicad_pcb", B)
print("NONE"); sys.exit(1)
