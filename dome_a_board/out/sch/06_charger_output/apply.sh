#!/bin/bash
# Rebuild sheet 06 from its table (round 1, 8 Dec 2026; copied from sheet 05 apply.sh). Usage: apply.sh [dry]
# Resets sheet 06 to its empty state of commit e326663, generates the ops (sch_gen.py), patches them (patch_ops.py),
# appends the notes (notes_ops.py -> extra_ops.json, if present), applies them in ONE sch_apply (layout keep),
# post-processes (sch_post.py: U101 placeholder rename, field stacks) and dates the title block of THIS sheet only.
set -e
cd /Users/sandhyakothuri/dome-a-pcb
S=/Users/sandhyakothuri/dome-a-pcb/out/sch/06_charger_output
DRY=${1:-}
.venv/bin/python scripts/sch_gen.py 06_charger_output -o out/tmp/ops_06_charger_output.json
.venv/bin/python $S/patch_ops.py out/tmp/ops_06_charger_output.json
if [ -f $S/notes_ops.py ]; then .venv/bin/python $S/notes_ops.py $S/extra_ops.json; fi
if [ -z "$DRY" ]; then git show e326663:kicad/dome-a-core/06_charger_output.kicad_sch > kicad/dome-a-core/06_charger_output.kicad_sch; fi
.venv/bin/python -c "
import json, os
d=json.load(open('out/tmp/ops_06_charger_output.json'))
extra=json.load(open('$S/extra_ops.json')) if os.path.exists('$S/extra_ops.json') else []
a={'project':'/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core','sheet':'06_charger_output.kicad_sch','ops':d['ops']+extra,'layout':'keep','preview':False}
if '$DRY': a['dry_run']=True
json.dump(a,open('$S/args_apply.json','w'))"
timeout 500 python3 scripts/copper_call.py call sch_apply @$S/args_apply.json > $S/apply${DRY:+_dry}.json 2>&1
.venv/bin/python -c "
import json;d=json.load(open('$S/apply${DRY:+_dry}.json'));t=d['content'][0]['text'];print(t.split(chr(10))[0])
j=json.loads(t[t.index('{'):]) if '{' in t else {}
print(json.dumps({k:j.get(k) for k in ('connectivity','warnings','errors','error')})[:2500])
for i in (j.get('verify') or {}).get('erc',{}).get('issues',[]): print('ERC',i['type'],i.get('count'),str(i.get('message',i))[:200],i.get('at'))"
if [ -z "$DRY" ]; then
  .venv/bin/python scripts/sch_post.py kicad/dome-a-core 06_charger_output --rename-json out/tmp/ops_06_charger_output.json --table state/schematic/06_charger_output.yaml
  sed -i '' 's/(date "2026-12-05")/(date "2026-12-08")/' kicad/dome-a-core/06_charger_output.kicad_sch
  .venv/bin/python $S/post_labels.py kicad/dome-a-core/06_charger_output.kicad_sch
fi
# The sheets.yaml title (95 characters) runs out of the A3 title box (sheet 05 round 1): this sheet's title block only.
if [ -z "$DRY" ]; then
  sed -i '' 's/(title "Dome A core board: Charger output sense, FB, ILIM, FSW, CE, TS pin, I2C buffer (B1, U101 unit C)")/(title "Dome A core board: Charger output (B1, U101 unit C)")/' kicad/dome-a-core/06_charger_output.kicad_sch
  grep -c 'title "Dome A core board: Charger output (B1, U101 unit C)"' kicad/dome-a-core/06_charger_output.kicad_sch
fi
