"""Sheet 15 notes (copied from sheet 11 notes_ops.py) -> sch_apply text ops (table block `notes:`). Usage: notes_ops.py OUT.json

Round 3 (8 Dec 2026, critic r2 L5): every numbered note (and every `lines:` caption) is ONE multi-line text object, so
the PDF keeps each note whole for search and copy (round 2 wrote one object per printed line, about 80 objects).
KiCad writes these texts `justify left bottom`: a multi-line block is drawn with its LAST line's baseline on the
anchor, so the anchor is the first line's baseline + (n - 1) x PITCH. PITCH = KiCad stroke-font interline for 1.27 mm
text (measured on the round-3 render). Blocks: at = baseline of the first line.
"""
import json
import math
import sys
import textwrap

import yaml

PITCH = 2.032      # mm per line at 1.27 mm text (1.6 x size; checked on the render)
GAP = 0.635        # least extra space between two notes of one column
GRID = 1.27        # Copper snaps a text anchor to the 1.27 mm grid: the LAST baseline is rounded UP onto it, so a
                   # block never moves above the space it was given (the first round-3 apply showed uneven gaps)
t = yaml.safe_load(open('/Users/sandhyakothuri/dome-a-pcb/state/schematic/15_bank_monitor.yaml'))
ops = []


def emit(lines, x, y):
    """One text object; y = baseline of its first line. Returns the baseline of its last line."""
    last = math.ceil(round((y + (len(lines) - 1) * PITCH) / GRID, 6)) * GRID
    ops.append({"op": "text", "text": "\n".join(lines), "at": [x, round(last, 3)], "size": 1.27})
    return last


ends = {}
for b in t.get('notes', []):
    x, y = b['at']
    w = b.get('wrap', 150)
    if b.get('lines'):
        ends[x] = emit(b['lines'], x, y)
        continue
    if b.get('text') and not b.get('paras'):
        ends[x] = emit([b['text']], x, y)
        continue
    if b.get('title'):
        y = emit(textwrap.wrap(b['title'], w), x, y) + PITCH + GAP
    for p in b.get('paras', []):
        y = emit(textwrap.wrap(p, w, subsequent_indent="    "), x, y) + PITCH + GAP
    ends[x] = y - PITCH - GAP
json.dump(ops, open(sys.argv[1], 'w'))
print(len(ops), "text ops; last baseline per notes column:", {k: round(v, 2) for k, v in ends.items() if k in (25.4, 261.62)})
