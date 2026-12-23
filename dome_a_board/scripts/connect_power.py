"""Close the open connections of the power nets and GND that the pours left (kipython only).

Reads a kicad-cli DRC json of the board (unconnected_items), and for every open pair on a power net:
- GND: a dog-bone from each open SMD GND pad to the nearest legal via spot (In1.Cu is the GND plane)
- other power nets: a track from the pad to the other item, at the net's width from trace_widths.md
  (power_zones.WIDTH); if no path fits, narrower steps (each recorded) down to 0.5 mm; F.Cu first, then F.Cu + B.Cu
Use: kipython scripts/connect_power.py BOARD DRC.json OUT.jsonl [--write] [--gnd-only] [--no-gnd]
"""
import json
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from route_astar import Router  # noqa: E402
from power_zones import WIDTH  # noqa: E402

PAD = re.compile(r"Pad (\S+) \[(.+?)\] of (\S+) on")
# switching-loop small nets (--small): gate drive 0.5 mm (TI bq25756 layout 6 / 7: "at least 20-mil"), bootstrap,
# REGN / DRV_SUP decoupling, Pi buck boot; routed on F.Cu or In2.Cu (In1 GND plane under both)
SMALL = {"CHG_HIDRV1": 0.5, "CHG_HIDRV2": 0.5, "CHG_LODRV1": 0.5, "CHG_LODRV2": 0.5, "CHG_Q101_G": 0.5,
         "CHG_Q102_G": 0.5, "CHG_Q103_G": 0.5, "CHG_Q104_G": 0.5, "CHG_BTST1": 0.5, "CHG_BTST1_C": 0.5,
         "CHG_BTST2": 0.5, "CHG_BTST2_C": 0.5, "CHG_DRV_SUP": 0.5, "CHG_REGN": 0.4, "CHG_SNB1": 0.5,
         "CHG_SNB2": 0.5, "PI_BOOT": 0.4, "PI_BOOT_C": 0.4}


def main():
    board, drc, out = sys.argv[1], sys.argv[2], sys.argv[3]
    r = Router(board)
    d = json.load(open(drc))
    small = "--small" in sys.argv
    table = SMALL if small else {k: v[0] for k, v in WIDTH.items()}
    want = set(table) | ({"GND"} if not small else set())
    gnd_done = set()
    res = []
    for u in d.get("unconnected_items", []):
        its = u["items"]
        descs = [i["description"] for i in its]
        m = [PAD.search(x) for x in descs]
        netname = None
        for x in descs:
            k = re.search(r"\[(.+?)\]", x)
            if k:
                netname = k.group(1)
                break
        if netname is None:
            continue
        short = netname.split("/")[-1]
        if short not in want:
            continue
        if short == "GND":
            if "--no-gnd" in sys.argv:
                continue
            for mm_, it in zip(m, its):
                if not mm_:
                    continue
                key = (mm_.group(3), mm_.group(1))
                if key in gnd_done:
                    continue
                gnd_done.add(key)
                fp = r.b.FindFootprintByReference(key[0])
                pads = [p for p in fp.Pads() if p.GetNumber() == key[1]]
                if not pads or pads[0].HasHole():
                    continue
                job = {"name": "G_%s.%s" % key, "net": netname, "start_pad": "%s.%s" % key,
                       "start": [it["pos"]["x"], it["pos"]["y"]], "fanout_via": True, "width": 0.4,
                       "layers": ["F.Cu"], "margin": 4, "max_nodes": 60000}
                n0 = len(r.added)
                o = r.route(job)
                if o is None:
                    job["width"] = 0.25
                    job["margin"] = 6
                    o = r.route(job)
                if o is None:
                    # through a neighbour's pour: the pour refills round the dog-bone; kept only if no pour splits
                    job["soft_zones"] = True
                    job["width"] = 0.3
                    n0 = len(r.added)
                    o = r.route(job)
                    if o is not None:
                        from connect_islands import keep_or_revert
                        x, y = job["start"]
                        broke = keep_or_revert(r, netname, n0, (x - 5, y - 5, x + 5, y + 5))
                        if broke:
                            o = None
                res.append({"name": job["name"], "net": "GND", "ok": o is not None, "width": job["width"], **(o or {})})
                print(json.dumps(res[-1]), flush=True)
            continue
        if "--gnd-only" in sys.argv:
            continue
        w0 = table[short]
        a, b2 = its[0], its[1]
        ma, mb = m[0], m[1]
        if not ma and mb:
            a, b2, ma, mb = b2, a, mb, ma
        job = {"name": "P_%s_%s" % (short, "-".join(x.split(" on ")[0][-24:] for x in descs)), "net": netname,
               "start": [a["pos"]["x"], a["pos"]["y"]], "margin": 8, "via_cost": 12, "max_nodes": 800000}
        if ma:
            job["start_pad"] = "%s.%s" % (ma.group(3), ma.group(1))
        if mb:
            job["goal_pad"] = "%s.%s" % (mb.group(3), mb.group(1))
        else:
            job["goal"] = [b2["pos"]["x"], b2["pos"]["y"]]
            job["goal_radius"] = 0.4
        o = None
        tries = (["F.Cu"], ["F.Cu", "In2.Cu"]) if small else (["F.Cu"], ["F.Cu", "B.Cu"])
        steps = sorted({w0, 0.3}, reverse=True) if small else sorted({w0, min(w0, 1.5), min(w0, 1.0), 0.5}, reverse=True)
        for layers in tries:
            for w in steps:
                job["width"], job["layers"] = w, layers
                o = r.route(job)
                if o is not None:
                    break
            if o is not None:
                break
        res.append({"name": job["name"], "net": short, "ok": o is not None, "width": job["width"],
                    "width_required": w0, **(o or {})})
        print(json.dumps(res[-1]), flush=True)
    with open(out, "w") as f:
        for x in res:
            f.write(json.dumps(x) + "\n")
    if "--write" in sys.argv:
        r.b.Save(board)
        print("saved", board)


if __name__ == "__main__":
    main()
