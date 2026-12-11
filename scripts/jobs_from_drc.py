"""Turn a kicad-cli DRC json's unconnected items into route_astar jobs (plain python).
Use: python3 scripts/jobs_from_drc.py DRC.json OUT.json [--nets a,b] [--skip-gnd]
Order: gate drive / bootstrap / REGN / DRV_SUP first (TI bq25756 layout list), then power feeds, then signals,
then GND pads (a dog-bone to an In1 plane via). Widths: signals 0.2, gate drive 0.3 (U101's 0.5 mm pitch), power
feeds 0.4, PV nets 0.3; layers F.Cu / In2.Cu / B.Cu (In1 is the GND plane); vias 0.85 / 0.3 (D-031)."""
import json, re, sys
d = json.load(open(sys.argv[1]))
PAD = re.compile(r"^(?:PTH )?[Pp]ad (\S+) \[(.+?)\] of (\S+)")
GATE = re.compile(r"(HIDRV|LODRV|_Q10\d_G|BTST|DRV_SUP|CHG_REGN|SNB)")
PV = {"CHG_ACN", "CHG_ACP", "CHG_VACP", "CHG_VIN_DAMP", "PV_POS", "PV_CONN_P", "PV_NEG", "PV_Q_D", "CHG_VIN",
      "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1", "CHG_SW1"}
POWER_HINT = re.compile(r"(CHG_BUS|BAT_BANK|VBAT_SYS|_PK$|PK_A|_DC_MID|CHG_IN$|CHG_OUT|CHG_BAT|CHG_LINK|OVP_MID|5V_PI|PI_5V|PI_3V3|AM_VBUS|SL_VIN|SL_OUT|PWRBTN)")
want = set(sys.argv[sys.argv.index("--nets") + 1].split(",")) if "--nets" in sys.argv else None
jobs = {0: [], 1: [], 2: [], 3: []}
seen = set()
for u in d["unconnected_items"]:
    a, b = u["items"][0], u["items"][1]
    m = re.search(r"\[(.+?)\]", a["description"]); net = m.group(1) if m else None
    if not net or (want and net not in want):
        continue
    short = net.split("/")[-1]
    pa, pb = PAD.match(a["description"]), PAD.match(b["description"])
    if short == "GND":
        if "--skip-gnd" in sys.argv:
            continue
        for p in (pa, pb):
            if p and (p.group(3), p.group(1)) not in seen:
                seen.add((p.group(3), p.group(1)))
                jobs[3].append({"name": "GND_%s.%s" % (p.group(3), p.group(1)), "net": net, "start_pad": "%s.%s" % (p.group(3), p.group(1)),
                                "fanout_via": True, "width": 0.3, "layers": ["F.Cu"], "via": [0.85, 0.3], "margin": 4, "max_nodes": 400000})
        continue
    if not pa and not pb:
        continue
    if not pa:
        a, b, pa, pb = b, a, pb, pa
    w = 0.3 if short in PV else 0.3 if GATE.search(short) else 0.4 if POWER_HINT.search(short) else 0.2
    tier = 0 if GATE.search(short) else 1 if POWER_HINT.search(short) else 2
    job = {"name": "%s_%s.%s" % (short, pa.group(3), pa.group(1)), "net": net, "start_pad": "%s.%s" % (pa.group(3), pa.group(1)),
           "width": w, "layers": ["F.Cu", "In2.Cu", "In3.Cu", "B.Cu"], "via": [0.85, 0.3], "margin": 8, "max_nodes": 1500000}
    # D-095a: low-current signal nets (Default class) at 0.15 mm with the 0.45 / 0.2 via; Stage / PV / power unchanged.
    if "--d095a" in sys.argv and tier == 2 and short not in PV and not re.search(r"ACUV|ACOV|PV_Q_G|CHG_OVP_|SNB|BST|BTST|GND", short):
        job["width"] = 0.15; job["via"] = [0.45, 0.2]
    if pb:
        job["goal_pad"] = "%s.%s" % (pb.group(3), pb.group(1))
    else:
        job["goal"] = [b["pos"]["x"], b["pos"]["y"]]; job["goal_radius"] = 0.25
    jobs[tier].append(job)
out = jobs[0] + jobs[1] + jobs[2] + jobs[3]
json.dump(out, open(sys.argv[2], "w"), indent=1)
print({k: len(v) for k, v in jobs.items()}, "total", len(out))
