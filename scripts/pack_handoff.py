"""Pack the routing hand-off for an outside layout house: release/Dome_A_routing_handoff_<date>/
and a .zip of it. release/ is gitignored; this script is the record of what goes in.

Contents: the KiCad project (placed, rules loaded) with the project library, the routing guide
as PDF (from docs/routing/ROUTING_GUIDE.md, plus the generated tables), the schematic PDF, the
netlist, the draft BOM, the placement map and the reference docs. Run after `make`.
Usage: .venv/bin/python scripts/pack_handoff.py [date]
"""
import datetime
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """
body { font: 10.5pt/1.45 -apple-system, Helvetica, Arial, sans-serif; color: #1a1a1a; max-width: 180mm; margin: 0 auto; }
h1 { font-size: 18pt; border-bottom: 2px solid #333; padding-bottom: 4px; }
h2 { font-size: 13.5pt; margin-top: 18pt; border-bottom: 1px solid #bbb; }
h3 { font-size: 11.5pt; margin-top: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0; font-size: 9pt; }
th, td { border: 1px solid #bbb; padding: 3px 5px; vertical-align: top; text-align: left; }
th { background: #eee; }
code { font-size: 9pt; background: #f3f3f3; padding: 0 2px; }
pre { background: #f6f6f6; padding: 6px; font-size: 8.5pt; }
tr, li { page-break-inside: avoid; }
@page { size: A4; margin: 14mm 12mm; }
"""

README = """Dome A board: routing hand-off ({date})
==========================================

Start with ROUTING_GUIDE.pdf. It says what is finished, what to route, and the rules.

kicad/                 KiCad 10 project. Open kicad/dome_a.kicad_pro.
                       Placed, NOT routed. Net classes and DRC rules are already loaded
                       (Board Setup > Net Classes, and dome_a.kicad_dru for custom rules).
lib/                   Project symbols, footprints and 3D models (the project's lib tables point here).
ROUTING_GUIDE.pdf      The routing instructions, plus the generated net-class and power-pad tables.
dome_a_schematic.pdf   Full schematic.
netlist.net            KiCad netlist (for cross-checking).
bom_draft.csv          Draft BOM with LCSC numbers.
placement.png          Placement map with part outlines and references.
reference/             Placement notes per block, heat plan, calculations, logic review.

Rules in one line: do not move parts (send us a list instead), keep In1 a solid GND plane,
follow the Kelvin rules in section 6, and finish with
   kicad-cli pcb drc --schematic-parity --severity-all --refill-zones kicad/dome_a.kicad_pcb
giving 0 errors and 0 unconnected items. Expected warning: "DRU canary" on H1 (it proves the
custom rules loaded). The board as sent also shows about 420 silkscreen warnings and 2 on J502's
peg holes: please clean those up (guide section 9). They are not faults.

Send back (guide section 11): the .kicad_pcb with copper, polarity labels and clean silk; Gerbers,
drill files and CPL for JLCPCB; a list of any part you had to move; an IPC-2152 width check.
Target turnaround: 4 working days or less.

This package is for the main board only. Our BOM is bom_draft.csv (regenerated from the schematic).
"""


def gfm_lists(md):
    """Python-Markdown needs a blank line before a list (GitHub does not) and 4-space nesting:
    double the indent of every indented line outside code fences."""
    out, prev, fence = [], "", False
    for line in md.splitlines():
        if line.startswith("```"):
            fence = not fence
        elif not fence:
            body = line.lstrip()
            line = " " * ((len(line) - len(body)) * 2) + body
            if re.match(r"^\s*([-*]|\d+\.) ", line) and prev.strip() and not prev.startswith("|") \
                    and not re.match(r"^\s*([-*]|\d+\.) ", prev) and not prev.startswith(" "):
                out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    out = ROOT / "release" / f"Dome_A_routing_handoff_{date}"
    if out.exists():
        shutil.rmtree(out)
    (out / "kicad").mkdir(parents=True)
    for f in (ROOT / "kicad").iterdir():
        if f.suffix in (".kicad_pro", ".kicad_pcb", ".kicad_sch", ".kicad_dru") or f.name in ("fp-lib-table", "sym-lib-table"):
            shutil.copy2(f, out / "kicad" / f.name)
    shutil.copytree(ROOT / "lib", out / "lib")

    md = "\n\n".join((ROOT / "docs" / "routing" / n).read_text()
                     for n in ("ROUTING_GUIDE.md", "net_classes.md", "power_pads.md"))
    html = markdown.markdown(gfm_lists(md), extensions=["tables", "fenced_code", "sane_lists"])
    page = out / "ROUTING_GUIDE.html"
    page.write_text(f"<!doctype html><meta charset='utf-8'><title>Dome A routing guide</title><style>{CSS}</style>{html}")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out / 'ROUTING_GUIDE.pdf'}", page.as_uri()],
                   check=True, capture_output=True)
    page.unlink()

    shutil.copy2(ROOT / "out" / "dome_a_schematic.pdf", out / "dome_a_schematic.pdf")
    shutil.copy2(ROOT / "build" / "netlist.net", out / "netlist.net")
    shutil.copy2(ROOT / "out" / "bom_draft_dome_a.csv", out / "bom_draft.csv")
    shutil.copy2(ROOT / "out" / "place_board.png", out / "placement.png")
    ref = out / "reference"
    shutil.copytree(ROOT / "docs" / "placement", ref / "placement")
    shutil.copytree(ROOT / "docs" / "calcs", ref / "calcs")
    for n in ("heat_plan.md", "power_tree.md", "review_logic_2026-11-02.md", "connector_table.md", "heights.md"):
        shutil.copy2(ROOT / "docs" / n, ref / n)
    shutil.copy2(ROOT / "design" / "routing.yaml", ref / "routing.yaml")
    (out / "README.txt").write_text(README.format(date=date))

    zipf = shutil.make_archive(str(out), "zip", out.parent, out.name)
    print(f"pack_handoff: {out.relative_to(ROOT)} and {Path(zipf).name} "
          f"({Path(zipf).stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
