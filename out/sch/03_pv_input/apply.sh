#!/bin/bash
# Rebuild sheet 03 from the table (round 2, 8 Dec 2026): notes_ops.py out/sch/03_pv_input/extra_ops.json first.
# Resets sheet 03 to its empty state of commit aa36c65, applies the generated + patched ops, post-processes, re-dates.
set -e
cd /Users/sandhyakothuri/dome-a-pcb
S=/Users/sandhyakothuri/dome-a-pcb/out/sch/03_pv_input
.venv/bin/python scripts/sch_gen.py 03_pv_input -o out/tmp/ops_03_pv_input.json
.venv/bin/python $S/patch_ops.py out/tmp/ops_03_pv_input.json
git show aa36c65:kicad/dome-a-core/03_pv_input.kicad_sch > kicad/dome-a-core/03_pv_input.kicad_sch
.venv/bin/python -c "
import json
d=json.load(open('out/tmp/ops_03_pv_input.json'))
extra=json.load(open('$S/extra_ops.json')) if __import__('os').path.exists('$S/extra_ops.json') else []
a={'project':'/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core','sheet':'03_pv_input.kicad_sch','ops':d['ops']+extra,'layout':'keep','preview':False}
json.dump(a,open('$S/args_apply.json','w'))"
timeout 400 python3 scripts/copper_call.py call sch_apply @$S/args_apply.json > $S/apply.json 2>&1
.venv/bin/python -c "
import json;d=json.load(open('$S/apply.json'));t=d['content'][0]['text'];print(t.split(chr(10))[0])
j=json.loads(t[t.index('{'):]) if '{' in t else {}
print(json.dumps({k:j.get(k) for k in ('connectivity','warnings','errors')})[:1500])
for i in (j.get('verify') or {}).get('erc',{}).get('issues',[]): print('ERC',i['type'],i['message'][:150],i.get('at'))"
.venv/bin/python scripts/sch_post.py kicad/dome-a-core 03_pv_input --rename-json out/tmp/ops_03_pv_input.json --table state/schematic/03_pv_input.yaml
# title block date of THIS sheet only (sch_sheets.py --titles-only would re-date every sheet; critic r1 L6)
sed -i '' 's/(date "2026-12-05")/(date "2026-12-08")/' kicad/dome-a-core/03_pv_input.kicad_sch
