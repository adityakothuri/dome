#!/bin/bash
# Rebuild sheet 09 from its table (round 1, 9 Dec 2026; copied from sheet 08 apply.sh). Usage: apply.sh [dry]
# Resets sheet 09 to its empty state (unchanged since aa36c65; taken from 53f7727), generates the ops (sch_gen.py), patches them (patch_ops.py),
# appends the notes (notes_ops.py -> extra_ops.json, if present), applies them in ONE sch_apply (layout keep),
# post-processes (sch_post.py: renames the U102 unit placeholders, field stacks) and dates the title block of THIS sheet only.
set -e
cd /Users/sandhyakothuri/dome-a-pcb
S=/Users/sandhyakothuri/dome-a-pcb/out/sch/09_charger_ts_a2
DRY=${1:-}
.venv/bin/python scripts/sch_gen.py 09_charger_ts_a2 -o out/tmp/ops_09_charger_ts_a2.json
.venv/bin/python $S/patch_ops.py out/tmp/ops_09_charger_ts_a2.json
if [ -f $S/notes_ops.py ]; then .venv/bin/python $S/notes_ops.py $S/extra_ops.json; fi
if [ -z "$DRY" ]; then git show 53f7727:kicad/dome-a-core/09_charger_ts_a2.kicad_sch > kicad/dome-a-core/09_charger_ts_a2.kicad_sch; fi
.venv/bin/python -c "
import json, os
d=json.load(open('out/tmp/ops_09_charger_ts_a2.json'))
extra=json.load(open('$S/extra_ops.json')) if os.path.exists('$S/extra_ops.json') else []
a={'project':'/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core','sheet':'09_charger_ts_a2.kicad_sch','ops':d['ops']+extra,'layout':'keep','preview':False}
if '$DRY': a['dry_run']=True
json.dump(a,open('$S/args_apply.json','w'))"
timeout 500 python3 scripts/copper_call.py call sch_apply @$S/args_apply.json > $S/apply${DRY:+_dry}.json 2>&1
.venv/bin/python -c "
import json;d=json.load(open('$S/apply${DRY:+_dry}.json'));t=d['content'][0]['text'];print(t.split(chr(10))[0])
j=json.loads(t[t.index('{'):]) if '{' in t else {}
print(json.dumps({k:j.get(k) for k in ('connectivity','warnings','errors','error')})[:2500])
for i in (j.get('verify') or {}).get('erc',{}).get('issues',[]): print('ERC',i['type'],i.get('count'),str(i.get('message',i))[:200],i.get('at'))"
if [ -z "$DRY" ]; then
  .venv/bin/python scripts/sch_post.py kicad/dome-a-core 09_charger_ts_a2 --rename-json out/tmp/ops_09_charger_ts_a2.json --table state/schematic/09_charger_ts_a2.yaml
  sed -i '' 's/(date "2026-12-05")/(date "2026-12-09")/' kicad/dome-a-core/09_charger_ts_a2.kicad_sch
  # title of THIS sheet only: the sheets.yaml title 'Pack A2 NTC: A2 temperature window U102 (B1)' overran the title block on the
  # round 1 render; the shared title in sheets.yaml / sheet_assignment.yaml is logged in RISKS, not edited here (as sheet 08)
  sed -i '' 's/(title "Dome A core board: Pack A2 NTC: A2 temperature window U102 (B1)")/(title "Dome A core board: A2 NTC window U102 (B1)")/' kicad/dome-a-core/09_charger_ts_a2.kicad_sch
  .venv/bin/python $S/post_labels.py kicad/dome-a-core/09_charger_ts_a2.kicad_sch
fi
