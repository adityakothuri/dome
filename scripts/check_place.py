"""Placement gate (kipython). Runs KiCad DRC with schematic parity on the generated board
and reports, per sheet, the violations that matter before routing:

- every part placed (none staged off-board), schematic parity clean;
- courtyard overlaps, pads too close (clearance, shorts, mask bridges between parts),
  THT/NPTH outside the plate pockets or on the boss islands (custom rules), parts off
  the board edge, malformed or missing courtyards;
- each part's courtyard inside its sheet's region (design/placement/<sheet>.yaml
  `region: [[x0, y0], [x1, y1]]`, board mm), reported as a warning.

Unrouted connections are expected at this stage and ignored. Writes build/placement_report.json.
Usage: kipython check_place.py [--sheet NAME]  (prints only that sheet's items)
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
KICAD_OUT = Path(os.environ.get("DOME_KICAD", ROOT / "kicad"))
OFFSET = (100.0, 100.0)            # same as gen_pcb.py
PLACEMENT_TYPES = {
    "courtyards_overlap", "items_not_allowed", "pth_inside_courtyard", "npth_inside_courtyard",
    "clearance", "shorting_items", "solder_mask_bridge", "copper_edge_clearance",
    "malformed_courtyard", "missing_courtyard", "hole_clearance", "hole_to_hole",
    "invalid_outline", "disallowed_items", "footprint",
}
REF = re.compile(r"(?:of|Footprint) ([A-Z]+[0-9]+)")


def to_board(v):
    return [round(pcbnew.ToMM(v.x) - OFFSET[0], 3), round(pcbnew.ToMM(v.y) - OFFSET[1], 3)]


def dump_geometry(board, sheet_of, staged):
    """build/place_geom.json for scripts/plot_place.py: courtyards, pads, nets per footprint."""
    fps = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        bottom = fp.IsFlipped()
        cy = fp.GetCourtyard(pcbnew.B_CrtYd if bottom else pcbnew.F_CrtYd)
        polys = []
        for i in range(cy.OutlineCount()):
            o = cy.Outline(i)
            polys.append([to_board(o.CPoint(j)) for j in range(o.PointCount())])
        pads = []
        for pad in fp.Pads():
            sz = pad.GetSize(pcbnew.F_Cu) if hasattr(pad, "GetSize") else pad.GetSize()
            pads.append({"n": pad.GetNumber(), "net": pad.GetNetname(), "at": to_board(pad.GetPosition()),
                         "w": pcbnew.ToMM(sz.x), "h": pcbnew.ToMM(sz.y),
                         "tht": pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)})
        fps.append({"ref": ref, "sheet": sheet_of.get(ref, "board"), "bottom": bottom,
                    "staged": ref in staged, "at": to_board(fp.GetPosition()),
                    "rot": fp.GetOrientationDegrees(), "courtyard": polys, "pads": pads})
    (BUILD / "place_geom.json").write_text(json.dumps(fps))


def main():
    only = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else None
    data = json.loads((BUILD / "board.json").read_text())
    status = json.loads((BUILD / "placement_status.json").read_text())
    sheet_of = {p["ref"]: b["sheet"] for b in data["blocks"] for p in b["parts"]}
    staged = set(status["staged"])
    pcb = KICAD_OUT / f"{data['project']}.kicad_pcb"
    report = BUILD / "drc.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity",
                    "-o", str(report), str(pcb)], capture_output=True)
    drc = json.loads(report.read_text())

    errors, warnings = [], []
    if not any("DRU canary" in v["description"] for v in drc.get("violations", [])):
        errors.append(("board", "rules", "custom rules not applied: kicad_dru failed to parse", []))
    for v in drc.get("schematic_parity", []):
        errors.append(("parity", v["type"], v["description"], [i["description"] for i in v["items"]]))
    for v in drc.get("violations", []):
        if v["type"] not in PLACEMENT_TYPES:
            continue
        items = [i["description"] for i in v["items"]]
        refs = {m for i in items for m in REF.findall(i)}
        if refs & staged:
            continue                      # staged parts overlap each other by construction
        sheets = sorted({sheet_of.get(r, "board") for r in refs}) or ["board"]
        entry = ("/".join(sheets), v["type"], v["description"], items)
        (errors if v["severity"] == "error" or v["type"] == "courtyards_overlap" else warnings).append(entry)

    board = pcbnew.LoadBoard(str(pcb))
    dump_geometry(board, sheet_of, staged)
    regions = {s: p["region"] for s, p in data.get("placement", {}).items() if "region" in p}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        sheet = sheet_of.get(ref)
        if sheet not in regions or ref in staged or ref.startswith("TP"):
            continue
        (x0, y0), (x1, y1) = regions[sheet]
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        if bb.GetWidth() == 0:
            bb = fp.GetBoundingBox(False)
        bx0 = pcbnew.ToMM(bb.GetLeft()) - OFFSET[0]
        by0 = pcbnew.ToMM(bb.GetTop()) - OFFSET[1]
        bx1 = pcbnew.ToMM(bb.GetRight()) - OFFSET[0]
        by1 = pcbnew.ToMM(bb.GetBottom()) - OFFSET[1]
        if bx0 < x0 - 0.01 or by0 < y0 - 0.01 or bx1 > x1 + 0.01 or by1 > y1 + 0.01:
            warnings.append((sheet, "outside_region", f"{ref} courtyard x {bx0:.1f}..{bx1:.1f}, "
                             f"y {by0:.1f}..{by1:.1f} is outside region {regions[sheet]}", [ref]))

    by_sheet = {}
    for s in sorted(set(sheet_of.values())):
        st = [r for r in staged if sheet_of.get(r) == s]
        by_sheet[s] = {"staged": len(st)}
    out = {"staged": sorted(staged), "errors": errors, "warnings": warnings, "per_sheet": by_sheet}
    (BUILD / "placement_report.json").write_text(json.dumps(out, indent=1))

    def show(lst, tag):
        for sheet, typ, desc, items in lst:
            if only and only not in sheet.split("/"):
                continue
            print(f"  {tag} [{sheet}] {typ}: {desc} | {'; '.join(items)}")

    print(f"check_place: {len(staged)} staged, {len(errors)} errors, {len(warnings)} warnings")
    for s, v in by_sheet.items():
        if v["staged"] and (not only or only == s):
            print(f"  staged [{s}]: {v['staged']} parts")
    show(errors, "ERROR")
    show(warnings, "warn ")
    sys.exit(1 if errors or staged else 0)


if __name__ == "__main__":
    main()
