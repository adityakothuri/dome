"""Per-power-net copper figures of the routed board (kipython): pour area per layer, tracks, vias, open islands,
and the drop of every routed link at the net's design current. Writes markdown rows to stdout.
Use: kipython scripts/power_report.py BOARD out/routing/islands.jsonl
Copper: 2 oz outer = 0.070 mm (D-031), rho 1.72e-8 ohm m at 20 C -> 0.246 mohm per square; via 0.3 mm drill,
plating 0.025 mm ASSUMED (JLC finished-hole plating NOT ON FILE) -> 1.6 mm board: R = rho L / (pi d t) = 1.2 mohm.
"""
import json
import math
import sys

import pcbnew

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from power_zones import WIDTH, full_name  # noqa: E402
from connect_islands import CURRENT, island_items  # noqa: E402

NM = 1e6
RSQ = 1.72e-8 / 70e-6 * 1e3          # mohm per square, 2 oz
RVIA = 1.72e-8 * 1.6e-3 / (math.pi * 0.3e-3 * 0.025e-3) * 1e3   # mohm per via


def main():
    b = pcbnew.LoadBoard(sys.argv[1])
    b.BuildConnectivity()
    links = [json.loads(l) for l in open(sys.argv[2])] if len(sys.argv) > 2 else []
    print("| Net | I (A) | width req. (mm, 2 oz) | pour F.Cu / B.Cu (mm2) | tracks: n, min w, length (mm) | vias | routed links: narrowest, worst drop at I | open islands |")
    print("|---|---|---|---|---|---|---|---|")
    tot_open = 0
    for short, (w, _p, _c) in WIDTH.items():
        net = full_name(b, short)
        if net is None:
            continue
        aF = aB = 0.0
        for z in b.Zones():
            if z.GetNetname() != net or z.GetIsRuleArea():
                continue
            for lid, key in ((pcbnew.F_Cu, "F"), (pcbnew.B_Cu, "B")):
                if z.IsOnLayer(lid):
                    f = z.GetFilledPolysList(lid)
                    a = f.Area() / NM / NM if f is not None else 0.0
                    if key == "F":
                        aF += a
                    else:
                        aB += a
        tr = [t for t in b.GetTracks() if t.GetNetname() == net and t.Type() == pcbnew.PCB_TRACE_T]
        vi = [t for t in b.GetTracks() if t.GetNetname() == net and t.Type() == pcbnew.PCB_VIA_T]
        kel = [t for t in tr if t.GetWidth() == int(0.25 * NM)]
        pw = [t for t in tr if t.GetWidth() != int(0.25 * NM)]
        L = sum(t.GetLength() for t in pw) / NM
        wmin = min((t.GetWidth() / NM for t in pw), default=0)
        I = CURRENT.get(short, 0)
        mine = [x for x in links if x["net"] == short and x.get("ok")]
        worst = ""
        if mine:
            k = min(mine, key=lambda x: x["width"])
            drops = []
            for x in mine:
                if not x.get("main"):
                    continue
                d = I * (RSQ * x["length_mm"] / max(x["width"], 0.1)) + I * RVIA / max(1, x.get("vias", 0) + x.get("extra_vias", 0)) * (1 if x.get("vias") else 0)
                drops.append(d)
            worst = "%.2f mm; %s" % (k["width"], ("%.0f mV" % max(drops)) if drops else "feeds only")
        isl = len(island_items(b, net))
        tot_open += max(0, isl - 1)
        print("| %s | %.1f | %.1f | %.0f / %.0f | %d, %.2f, %.0f (+%d Kelvin) | %d | %s | %d |" % (
            short, I, w, aF, aB, len(pw), wmin, L, len(kel), len(vi), worst or "-", max(0, isl - 1)))
    print()
    print("open islands on the power nets (sum): %d" % tot_open)
    print("board unconnected (KiCad connectivity, all nets): %d" % b.GetConnectivity().GetUnconnectedCount(False))


if __name__ == "__main__":
    main()
