"""Sheet 04 notes -> sch_apply text ops (table block `notes:`), as out/sch/03_pv_input/notes_ops.py. Usage: notes_ops.py OUT.json"""
import json, sys, textwrap, yaml
t = yaml.safe_load(open('/Users/sandhyakothuri/dome-a-pcb/state/schematic/04_charger_input.yaml'))
ops = []
for b in t.get('notes', []):
    w = b.get('wrap', 150)
    lines = []
    if b.get('title'):
        lines.append(b['title'])
    if b.get('text'):
        lines += textwrap.wrap(b['text'], w)
    for p in b.get('paras', []):
        if lines: lines.append("")
        lines += textwrap.wrap(p, w, subsequent_indent="    ")
    x, y = b['at']
    for i, ln in enumerate(lines):
        if ln:
            ops.append({"op": "text", "text": ln, "at": [x, round(y + i * 2.54, 3)], "size": 1.27})
json.dump(ops, open(sys.argv[1], 'w'))
last = {}
for o in ops: last[o['at'][0]] = max(last.get(o['at'][0], 0), o['at'][1])
print(len(ops), "text ops; last line y per column:", {k: v for k, v in last.items() if k in (25.4, 215.9)})
