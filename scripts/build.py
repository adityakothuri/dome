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
    return top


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
    if "pcb" in args.steps:
        r = subprocess.run([KIPYTHON, str(ROOT / "scripts" / "gen_pcb.py")])
        if r.returncode:
            sys.exit(r.returncode)
        r = subprocess.run([KIPYTHON, str(ROOT / "scripts" / "check_place.py")])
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
