import json, textwrap, yaml, sys
t = yaml.safe_load(open('/Users/sandhyakothuri/dome-a-pcb/state/schematic/03_pv_input.yaml'))
ops = []  # round 3: the PV_POS flag is placed on F201.2 by patch_ops.py (patch.flag), no move needed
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
print(len(ops), "ops;", sum(o.get('text','').count('\n')+1 for o in ops if o['op']=='text'), "lines")
