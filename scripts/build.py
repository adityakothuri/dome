"""Build entry point: board.yaml -> build/board.json -> KiCad schematic -> gates.

Usage: build.py [sch] [erc] [pcb] [--sheets a,b] [--out DIR]
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
KICAD_CLI = "kicad-cli"
KIPYTHON = os.environ.get("KIPYTHON", str(Path.home() / ".local" / "bin" / "kipython"))


def load_design(path):
    top = yaml.safe_load((ROOT / path).read_text())
    blocks = []
    for rel in top["blocks"]:
        if not (ROOT / rel).exists():
            print(f"WARNING: {rel} missing; building without it")
            continue
        b = yaml.safe_load((ROOT / rel).read_text())
        b["source"] = rel
        blocks.append(b)
    top["blocks"] = blocks
    # placement files (design/placement/<sheet>.yaml): {sheet, origin, rot, region, parts}
    top["placement"] = {}
    for rel in top.get("placement_files", []):
        if not (ROOT / rel).exists():
            print(f"WARNING: {rel} missing; its parts will be staged off-board")
            continue
        pl = yaml.safe_load((ROOT / rel).read_text()) or {}
        pl["source"] = rel
        top["placement"][pl["sheet"]] = pl
    # routing rules (design/routing.yaml): net classes, manufacturing limits, layout intent
    if top.get("routing_file") and (ROOT / top["routing_file"]).exists():
        top["routing"] = yaml.safe_load((ROOT / top["routing_file"]).read_text())
        copper = top["routing"].get("copper_file")
        if copper and (ROOT / copper).exists():
            top["copper"] = yaml.safe_load((ROOT / copper).read_text())
    return top


def write_net_settings(design, kicad_dir):
    """Net classes from routing.yaml into the .kicad_pro (gen_sch rewrites the file, so this
    runs after every sch or pcb step). Patterns match the bare name and any sheet path."""
    routing = design.get("routing")
    pro = kicad_dir / f"{design['project']}.kicad_pro"
    if not routing or not pro.exists():
        return
    data = json.loads(pro.read_text())
    classes, patterns = [], []
    for i, (name, c) in enumerate(routing["classes"].items()):
        d, drill = c["via"]
        classes.append({"name": name, "clearance": c["clearance_mm"], "track_width": c["width_mm"],
                        "via_diameter": d, "via_drill": drill, "microvia_diameter": 0.3,
                        "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
                        "diff_pair_via_gap": 0.25, "bus_width": 12, "wire_width": 6, "line_style": 0,
                        "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
                        "priority": 2147483647 if name == "Default" else i})
        for net in c.get("nets", []):
            patterns += [{"netclass": name, "pattern": net}, {"netclass": name, "pattern": f"*/{net}"}]
    m = routing.get("manufacturing", {})
    rules = data.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})
    rules.update({"min_track_width": m["min_track_inner_mm"], "min_clearance": m["min_clearance_inner_mm"],
                  "min_through_hole_diameter": m["min_via_drill_mm"],
                  "min_via_diameter": round(m["min_via_drill_mm"] + 2 * m["min_annular_mm"], 3),
                  "min_via_annular_width": m["min_annular_mm"], "min_hole_to_hole": m["hole_to_hole_mm"],
                  "min_copper_edge_clearance": m["edge_clearance_mm"], "min_hole_clearance": 0.25,
                  "min_silk_clearance": 0.0, "min_resolved_spokes": 2})
    data["net_settings"] = {"classes": classes, "meta": {"version": 4}, "net_colors": None,
                            "netclass_assignments": None, "netclass_patterns": patterns}
    pro.write_text(json.dumps(data, indent=2))


def write_json(design, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / "board.json").write_text(json.dumps(design, indent=1))


def erc(project, waivers, kicad_dir, out_dir):
    report = out_dir / "erc.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    if report.exists():
        report.unlink()
    cmd = [KICAD_CLI, "sch", "erc", "--format", "json", "--severity-all",
           "-o", str(report), str(kicad_dir / f"{project}.kicad_sch")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not report.exists():
        print(r.stdout, r.stderr)
        return False, ["ERC did not run"]
    data = json.loads(report.read_text())
    errors, warnings, waived = [], [], []
    for sheet in data.get("sheets", []):
        for v in sheet.get("violations", []):
            items = "; ".join(i.get("description", "") for i in v.get("items", []))
            line = f"[{v['type']}] {v['description']} | {sheet.get('path', '')} | {items}"
            if any(w["type"] == v["type"] and w.get("match", "") in line for w in waivers):
                waived.append(line)
            elif v["severity"] == "error":
                errors.append(line)
            else:
                warnings.append(line)
    return not errors and not warnings, dict(errors=errors, warnings=warnings, waived=waived)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("steps", nargs="*", default=["sch", "erc"])
    ap.add_argument("--sheets", default="")
    ap.add_argument("--out", default="", help="private output dir (for trial builds)")
    ap.add_argument("--design", default="design/board.yaml")
    args = ap.parse_args()
    design = load_design(args.design)
    # the main board builds into kicad/; other projects into a sibling kicad_<project>/
    kname = "kicad" if args.design == "design/board.yaml" else f"kicad_{design['project']}"
    if args.out:
        base = Path(args.out).resolve()
        build_dir, kicad_dir, out_dir = base / "build", base / kname, base / "out"
    else:
        build_dir, kicad_dir, out_dir = ROOT / "build", ROOT / kname, ROOT / "out"
    if kname != "kicad":
        build_dir, out_dir = build_dir / design["project"], out_dir / design["project"]
    os.environ["DOME_BUILD"] = str(build_dir)
    os.environ["DOME_KICAD"] = str(kicad_dir)
    if args.sheets:
        keep = set(args.sheets.split(","))
        design["blocks"] = [b for b in design["blocks"] if b["sheet"] in keep]
    write_json(design, build_dir)
    ok = True
    if "sch" in args.steps:
        r = subprocess.run([PY, str(ROOT / "scripts" / "gen_sch.py")])
        if r.returncode:
            sys.exit(r.returncode)
        write_net_settings(design, kicad_dir)
    if "pcb" in args.steps:
        write_net_settings(design, kicad_dir)
        r = subprocess.run([KIPYTHON, str(ROOT / "scripts" / "gen_pcb.py")])
        if r.returncode:
            sys.exit(r.returncode)
        r = subprocess.run([KIPYTHON, str(ROOT / "scripts" / "check_place.py")])
        ok &= r.returncode == 0
        if design.get("copper") and "noroute" not in args.steps:
            r = subprocess.run([KIPYTHON, str(ROOT / "scripts" / "route_pcb.py")])
            ok &= r.returncode == 0
    if "erc" in args.steps:
        passed, res = erc(design["project"], design.get("erc_waivers", []), kicad_dir, out_dir)
        for k in ("errors", "warnings", "waived"):
            print(f"ERC {k}: {len(res[k])}")
            for line in res[k][:200]:
                print("   ", line)
        (out_dir / "erc_summary.json").write_text(json.dumps(res, indent=1))
        ok &= passed
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
