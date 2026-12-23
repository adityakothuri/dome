#!/usr/bin/env python3
"""Create the Dome A sub-sheets, put their sheet symbols on the root sheet, set A3 paper and the title block.

Copper cannot create hierarchical sheets (sch_apply(sheet=...) answers SHEET_NOT_FOUND on a sheet that is not in the
hierarchy; RISKS R-003). This script does that one job by plain text edit of the closed KiCad files, then KiCad /
Copper own the files again. Idempotent: an existing sub-sheet file or sheet symbol is left alone; title blocks and
paper are (re)written on every run.

Run (KiCad must NOT have the project open):
  .venv/bin/python scripts/sch_sheets.py PROJECT_DIR [--plan state/schematic/sheets.yaml] [--date 2026-12-05] [--titles-only]
Check afterwards:
  kicad-cli sch erc --format json --severity-all -o out/erc_sheets.json PROJECT_DIR/dome-a-core.kicad_sch

Plan file (state/schematic/sheets.yaml): `sheets: [{file: 03_pv_input, title: "PV input and protection", page: 3}, ...]`.
The root sheet is page 1 and is the block diagram (18.1): its sheet symbols are the blocks.
"""
import argparse
import os
import re
import sys
import uuid

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_TITLE = "Dome A core board"
COMPANY = "Geologic Dome"
DESIGNER = "Designer: Adi / Geologic Dome"
REVIEWER = "Reviewer: "
SOURCE = "Source of truth: state/intent (435 parts, 199 nets); HUMAN GATE 1 signed 5 Dec 2026"
VERSION = "20260306"   # KiCad 10.0 file format, as written by eeschema 10.0.7 on this machine

BOX_W, BOX_H = 63.5, 20.32     # sheet symbol size on the root (mm, 1.27 grid)
COL_X = [25.4, 101.6, 177.8, 254.0, 330.2]
ROW_Y0, ROW_DY = 50.8, 38.1


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def title_block(title, date, comment4):
    return ("\t(title_block\n"
            f'\t\t(title "{esc(title)}")\n'
            f'\t\t(date "{date}")\n'
            '\t\t(rev "A")\n'
            f'\t\t(company "{esc(COMPANY)}")\n'
            f'\t\t(comment 1 "{esc(DESIGNER)}")\n'
            f'\t\t(comment 2 "{esc(REVIEWER)}")\n'
            f'\t\t(comment 3 "{esc(SOURCE)}")\n'
            f'\t\t(comment 4 "{esc(comment4)}")\n'
            "\t)\n")


def set_paper_title(text, title, date, comment4):
    """Replace (paper ...) and (title_block ...) at the top level of a .kicad_sch text."""
    text = re.sub(r'^\t\(paper "[^"]*"\)\n', '\t(paper "A3")\n', text, count=1, flags=re.M)
    tb = title_block(title, date, comment4)
    m = re.search(r"^\t\(title_block\n.*?^\t\)\n", text, flags=re.M | re.S)
    if m:
        text = text[:m.start()] + tb + text[m.end():]
    else:
        m = re.search(r'^\t\(paper "A3"\)\n', text, flags=re.M)
        text = text[:m.end()] + tb + text[m.end():]
    return text


def empty_sheet(title, date, comment4):
    return ("(kicad_sch\n"
            f"\t(version {VERSION})\n"
            '\t(generator "eeschema")\n'
            '\t(generator_version "10.0")\n'
            f'\t(uuid "{uuid.uuid4()}")\n'
            '\t(paper "A3")\n'
            + title_block(title, date, comment4) +
            "\t(lib_symbols)\n"
            "\t(embedded_fonts no)\n"
            ")\n")


def sheet_block(name, fname, x, y, root_uuid, project, page):
    def prop(k, v, py, just):
        return (f'\t\t(property "{k}" "{esc(v)}"\n\t\t\t(at {x} {py} 0)\n\t\t\t(effects\n\t\t\t\t(font\n'
                f'\t\t\t\t\t(size 1.524 1.524)\n\t\t\t\t)\n\t\t\t\t(justify left {just})\n\t\t\t)\n\t\t)\n')
    return ("\t(sheet\n"
            f"\t\t(at {x} {y})\n"
            f"\t\t(size {BOX_W} {BOX_H})\n"
            "\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n"
            "\t\t(fields_autoplaced yes)\n"
            "\t\t(stroke\n\t\t\t(width 0.1524)\n\t\t\t(type solid)\n\t\t)\n"
            "\t\t(fill\n\t\t\t(color 0 0 0 0.0000)\n\t\t)\n"
            f'\t\t(uuid "{uuid.uuid4()}")\n'
            + prop("Sheetname", name, round(y - 0.7112, 4), "bottom")
            + prop("Sheetfile", fname, round(y + BOX_H + 0.5842, 4), "top") +
            "\t\t(instances\n"
            f'\t\t\t(project "{project}"\n'
            f'\t\t\t\t(path "/{root_uuid}"\n\t\t\t\t\t(page "{page}")\n\t\t\t\t)\n'
            "\t\t\t)\n\t\t)\n"
            "\t)\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--plan", default=os.path.join(ROOT, "state", "schematic", "sheets.yaml"))
    ap.add_argument("--date", default="2026-12-05")
    ap.add_argument("--titles-only", action="store_true")
    a = ap.parse_args()
    prj = os.path.abspath(a.project)
    pro = [f for f in os.listdir(prj) if f.endswith(".kicad_pro")]
    if len(pro) != 1:
        sys.exit(f"no single .kicad_pro in {prj}")
    project = pro[0][:-10]
    root_path = os.path.join(prj, project + ".kicad_sch")
    plan = yaml.safe_load(open(a.plan))["sheets"]
    root = open(root_path).read()
    root_uuid = re.search(r'^\t\(uuid "([^"]+)"\)', root, flags=re.M).group(1)
    root = set_paper_title(root, f"{PROJECT_TITLE}: block diagram (sheet 1 of {len(plan) + 1})", a.date,
                           "Sheet 1: one box per functional block = one sheet; open a box for its page")
    made, linked = [], []
    i = 0
    for s in plan:
        fname = s["file"] + ".kicad_sch"
        path = os.path.join(prj, fname)
        title = f"{PROJECT_TITLE}: {s['title']}"
        c4 = f"Sheet {s['page']}: {s['file']}"
        if os.path.exists(path):
            open(path, "w").write(set_paper_title(open(path).read(), title, a.date, c4))
        elif not a.titles_only:
            open(path, "w").write(empty_sheet(title, a.date, c4))
            made.append(fname)
        if a.titles_only or re.search(r'\(property "Sheetfile" "%s"' % re.escape(fname), root):
            i += 1
            continue
        x = COL_X[i % len(COL_X)]
        y = round(ROW_Y0 + (i // len(COL_X)) * ROW_DY, 2)
        blk = sheet_block(s["file"], fname, x, y, root_uuid, project, s["page"])
        m = re.search(r"^\t\(sheet_instances\n", root, flags=re.M)
        root = root[:m.start()] + blk + root[m.start():]
        linked.append(fname)
        i += 1
    open(root_path, "w").write(root)
    print(f"root {os.path.basename(root_path)}: A3 + title block; {len(made)} sheet file(s) created, "
          f"{len(linked)} sheet symbol(s) added: {', '.join(linked) or '-'}")


if __name__ == "__main__":
    main()
