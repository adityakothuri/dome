"""Routing hand-off tables from design/routing.yaml and build/place_geom.json (written by
check_place.py): docs/routing/net_classes.md and docs/routing/power_pads.md.

Generated: change design/routing.yaml or the placement and rebuild (make docs).
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "routing"


def short(net):
    return net.split("/")[-1]


def main():
    r = yaml.safe_load((ROOT / "design" / "routing.yaml").read_text())
    geom = {f["ref"]: f for f in json.loads((ROOT / "build" / "place_geom.json").read_text())}
    nets = json.loads((ROOT / "build" / "nets.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)

    lines = ["# Net classes (generated from design/routing.yaml)", "",
             "Every net not listed is `Default`. The classes are already loaded in `kicad/dome_a.kicad_pro`;",
             "KiCad's router uses the width and via below for each net automatically.", "",
             "| Class | Worst-case A | Track width (mm) | DRC min (mm) | Clearance (mm) | Via dia/drill (mm) | Vias per layer change | Nets |",
             "|---|---|---|---|---|---|---|---|"]
    for name, c in r["classes"].items():
        cl = f'{c["clearance_mm"]}' + (f' (tracks/pours {c["hv_copper_clearance_mm"]})' if "hv_copper_clearance_mm" in c else "")
        lines.append(f'| {name} | {c.get("amps", "")} | {c["width_mm"]} | {c["min_mm"]} | {cl} | '
                     f'{c["via"][0]}/{c["via"][1]} | {c.get("vias_per_layer_change", "")} | '
                     f'{", ".join(c.get("nets", [])) or "everything else"} |')
    m = r["manufacturing"]
    lines += ["", "## Manufacturing limits (JLCPCB, with margin)", ""] + [f"- {k}: {v}" for k, v in m.items()]
    (OUT / "net_classes.md").write_text("\n".join(lines) + "\n")

    power_nets = {n for c in r["classes"].values() if c.get("amps", 0) >= 3 for n in c.get("nets", [])} | {"GND"}
    refs = sorted({p.split(".")[0] for n in power_nets - {"GND"} for p in nets.get(n, [])}
                  | {k["shunt"] for k in r["kelvin"]})
    lines = ["# Power-part pads (generated)", "",
             "Board mm, origin at the board's rear-left corner, y down (KiCad frame; y0 = rear edge).",
             "Only pads on power nets (classes >= 3 A) and GND are listed. Use these to check pours reach every pad.",
             "Custom-shape pads (U301 pin 65, the exposed pad) show only their anchor size here; the real pad is the polygon in the footprint.", "",
             "| Part | Pad | Net | x | y | Pad w x h |", "|---|---|---|---|---|---|"]
    for ref in refs:
        f = geom.get(ref)
        if not f or ref.startswith(("TP", "#")):
            continue
        for p in f["pads"]:
            if p["n"] and short(p["net"]) in power_nets:
                lines.append(f'| {ref} | {p["n"]} | {short(p["net"])} | {p["at"][0]:.2f} | {p["at"][1]:.2f} | '
                             f'{p["w"]:.2f} x {p["h"]:.2f} |')
    (OUT / "power_pads.md").write_text("\n".join(lines) + "\n")
    print(f"gen_routing_doc: {len(r['classes'])} classes, {len(refs)} power parts")


if __name__ == "__main__":
    main()
