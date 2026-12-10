"""D-093: close open links with via-in-pad (plain python; calls kipython scripts/route_astar.py and kicad-cli).
Use: python3 scripts/d093_inpad.py ABS_BOARD LOG.jsonl [--passes 2] [--grid 0.05] [--safe 0.04] [--only-gnd]

For every open link in the board's kicad-cli DRC (zones refilled, --schematic-parity), GND first, then block by
block (schematic sheet of the net):
  1. the existing guarded route (route_astar job as scripts/jobs_from_drc.py writes it: 0.6 / 0.3 vias for signals
     and GND, 0.85 / 0.3 for power, In1 never routed);
  2. if that finds no path or is rejected: D-093 via-in-pad 0.4 / 0.2 at the centre of each eligible SMD end pad
     (route_astar.inpad_ok: SMD, smaller side >= 0.5 mm, signal net or GND, no IC pin at <= 0.5 mm pitch unless the
     exposed pad, clear of other nets on every layer). GND pad: the via alone reaches the In1 plane. Signal pad:
     A* from the in-pad via over In2 / B.Cu (F.Cu allowed) at 0.2 mm, then 0.15 mm.
Each attempt is kept only if DRC errors stay 0, parity stays 0, no net's unconnected count rises and the total
falls; otherwise the board is restored from the backup taken before the attempt. Writes only the given board."""
import collections, json, os, re, shutil, subprocess, sys, tempfile

board, log_p = sys.argv[1], sys.argv[2]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
grid, safe, passes = arg("--grid", "0.05"), arg("--safe", "0.04"), int(arg("--passes", "2"))
HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
PAD = re.compile(r"^(?:PTH )?[Pp]ad (\S+) \[(.+?)\] of (\S+)")
LAYER = re.compile(r" on (\S+\.Cu)")
GATE = re.compile(r"(HIDRV|LODRV|_Q10\d_G|BTST|DRV_SUP|CHG_REGN|SNB)")
PV = {"CHG_ACN", "CHG_ACP", "CHG_VACP", "CHG_VIN_DAMP", "PV_POS", "PV_CONN_P", "PV_NEG", "PV_Q_D", "CHG_VIN",
      "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1", "CHG_SW1"}
POWER_HINT = re.compile(r"(CHG_BUS|BAT_BANK|VBAT_SYS|_PK$|PK_A|_DC_MID|CHG_IN$|CHG_OUT|CHG_BAT|CHG_LINK|OVP_MID|5V_PI|PI_5V|PI_3V3|AM_VBUS|SL_VIN|SL_OUT|PWRBTN)")


def drc():
    out = os.path.join(tmp, "d.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity",
                    "--refill-zones", "-o", out, board], capture_output=True)
    d = json.load(open(out))
    err = sum(1 for v in d["violations"] if v["severity"] == "error")
    c = collections.Counter()
    for u in d["unconnected_items"]:
        s = u["items"][0]["description"]; c[s.split("[")[-1].split("]")[0] if "[" in s else s] += 1
    return err, len(d.get("schematic_parity", [])), c, d


def block(net):
    return net.strip("/").split("/")[0] if net.startswith("/") else "global"


def links(d):
    """[(order key, link name, net, [variant jobs])] for every open link."""
    out, seen = [], set()
    for u in d["unconnected_items"]:
        a, b = u["items"][0], u["items"][1]
        m = re.search(r"\[(.+?)\]", a["description"]); net = m.group(1) if m else None
        if not net:
            continue
        s = net.split("/")[-1]
        pa, pb = PAD.match(a["description"]), PAD.match(b["description"])
        if s == "GND":
            for p in (pa, pb):
                if p and (p.group(3), p.group(1)) not in seen:
                    seen.add((p.group(3), p.group(1)))
                    spec = "%s.%s" % (p.group(3), p.group(1))
                    out.append(((0, "GND", spec), "GND_" + spec, net, [
                        {"name": "GND_%s" % spec, "net": net, "start_pad": spec, "fanout_via": True, "width": 0.3,
                         "layers": ["F.Cu"], "via": [0.6, 0.3], "margin": 4, "max_nodes": 400000},
                        {"name": "GND_%s_inpad" % spec, "net": net, "gnd_inpad": spec}]))
            continue
        if not pa and not pb:
            continue
        if not pa:
            a, b, pa, pb = b, a, pb, pa
        power = s in PV or GATE.search(s) or POWER_HINT.search(s)
        w = 0.3 if (s in PV or GATE.search(s)) else 0.4 if POWER_HINT.search(s) else 0.2
        vsz = [0.85, 0.3] if power else [0.6, 0.3]
        spec = "%s.%s" % (pa.group(3), pa.group(1))
        base = {"net": net, "start_pad": spec, "width": w, "layers": ["F.Cu", "In2.Cu", "B.Cu"], "via": vsz,
                "margin": 8, "max_nodes": 600000}
        if pb:
            base["goal_pad"] = "%s.%s" % (pb.group(3), pb.group(1))
        else:
            base["goal"] = [b["pos"]["x"], b["pos"]["y"]]; base["goal_radius"] = 0.25
            lm = LAYER.search(b["description"])
            if lm and "Via" not in b["description"]:
                base["goal_layers"] = [lm.group(1)]
        key = (s, spec, base.get("goal_pad", str(base.get("goal"))))
        if key in seen:
            continue
        seen.add(key)
        nm = "%s_%s" % (s, spec)
        var = [dict(base, name=nm)]
        if not power:
            var += [dict(base, name=nm + "_inpad20", inpad=True, width=0.2, max_nodes=1500000),
                    dict(base, name=nm + "_inpad15", inpad=True, width=0.15, max_nodes=1500000)]
        out.append(((1, block(net), s), nm, net, var))
    out.sort(key=lambda t: t[0])
    return out


def attempt(job):
    jp = os.path.join(tmp, "j.json"); json.dump([job], open(jp, "w"))
    r = subprocess.run(["kipython", os.path.join(HERE, "route_astar.py"), board, jp, "--grid", grid, "--safe", safe,
                        "--write"], capture_output=True, text=True)
    line = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    if not line:
        return {"ok": False, "why": r.stderr.strip()[-200:]}
    return line[0]


e0, p0, c0, d0 = drc()
print("start: errors", e0, "parity", p0, "unconnected", sum(c0.values()), flush=True)
log = open(log_p, "a")
for ps in range(passes):
    start_total = sum(c0.values())
    for key, nm, net, variants in links(d0):
        if "--only-gnd" in sys.argv and key[0] != 0:
            continue
        if c0[net] == 0:
            continue
        for jb in variants:
            bak = os.path.join(tmp, "bak.kicad_pcb"); shutil.copy(board, bak)
            res = attempt(jb)
            verdict = "no_path" + (" (%s)" % res["why"] if res.get("why") else "")
            if res.get("ok"):
                e, p, c, d = drc()
                worse = {n: (c0[n], c[n]) for n in set(c) | set(c0) if c[n] > c0[n]}
                if e > e0 or p > p0 or worse or sum(c.values()) >= sum(c0.values()):
                    verdict = "rejected errors %d parity %d worse %s total %d" % (e, p, worse, sum(c.values()))
                else:
                    verdict = "kept"; c0 = c; d_keep = d
            if verdict != "kept":
                shutil.copy(bak, board)
            rec = {"pass": ps + 1, "block": key[1], "name": jb["name"], "net": net, "verdict": verdict,
                   **{k: res[k] for k in ("length_mm", "vias", "inpad", "layers") if k in res},
                   "unconnected": sum(c0.values())}
            print(json.dumps(rec), flush=True); log.write(json.dumps(rec) + "\n"); log.flush()
            if verdict == "kept":
                break
    e0, p0, c0, d0 = drc()
    print("pass", ps + 1, "end: errors", e0, "parity", p0, "unconnected", sum(c0.values()), flush=True)
    if sum(c0.values()) == 0 or sum(c0.values()) >= start_total:
        break
print("end unconnected", sum(c0.values()))
