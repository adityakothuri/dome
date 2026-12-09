#!/bin/bash
# Rebuild sheet 10 from its table (round 1, 9 Dec 2026; copied from sheet 09 apply.sh). Usage: apply.sh [dry]
# Resets sheet 10 to its empty state (unchanged since aa36c65), generates the ops (sch_gen.py), patches them (patch_ops.py),
# appends the notes (notes_ops.py -> extra_ops.json), applies them in ONE sch_apply (layout keep),
# post-processes (sch_post.py: field stacks; post_labels.py: label shapes, inter-sheet reference position) and dates THIS sheet only.
set -e
cd /Users/sandhyakothuri/dome-a-pcb
S=/Users/sandhyakothuri/dome-a-pcb/out/sch/10_charge_ovp
DRY=${1:-}
.venv/bin/python scripts/sch_gen.py 10_charge_ovp -o out/tmp/ops_10_charge_ovp.json
.venv/bin/python $S/patch_ops.py out/tmp/ops_10_charge_ovp.json
.venv/bin/python $S/notes_ops.py $S/extra_ops.json
if [ -z "$DRY" ]; then git show aa36c65:kicad/dome-a-core/10_charge_ovp.kicad_sch > kicad/dome-a-core/10_charge_ovp.kicad_sch; fi
.venv/bin/python -c "
import json
d=json.load(open('out/tmp/ops_10_charge_ovp.json'))
extra=json.load(open('$S/extra_ops.json'))
a={'project':'/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core','sheet':'10_charge_ovp.kicad_sch','ops':d['ops']+extra,'layout':'keep','preview':False}
if '$DRY': a['dry_run']=True
json.dump(a,open('$S/args_apply.json','w'))"
timeout 500 python3 scripts/copper_call.py call sch_apply @$S/args_apply.json > $S/apply${DRY:+_dry}.json 2>&1
.venv/bin/python -c "
import json;d=json.load(open('$S/apply${DRY:+_dry}.json'));t=d['content'][0]['text'];print(t.split(chr(10))[0])
j=json.loads(t[t.index('{'):]) if '{' in t else {}
print(json.dumps({k:j.get(k) for k in ('connectivity','warnings','errors','error')})[:2500])
for i in (j.get('verify') or {}).get('erc',{}).get('issues',[]): print('ERC',i['type'],i.get('count'),str(i.get('message',i))[:200],i.get('at'))"
if [ -z "$DRY" ]; then
  .venv/bin/python scripts/sch_post.py kicad/dome-a-core 10_charge_ovp --rename-json out/tmp/ops_10_charge_ovp.json --table state/schematic/10_charge_ovp.yaml
  sed -i '' 's/(date "2026-12-05")/(date "2026-12-09")/' kicad/dome-a-core/10_charge_ovp.kicad_sch
  # title of THIS sheet only: the sheets.yaml title overran the title block on the round 1 render (as sheets 08 / 09);
  # the shared title in sheets.yaml / sheet_assignment.yaml is not edited here (RISKS sheet 10 round 1)
  sed -i '' 's/(title "Dome A core board: Charger output link and over-voltage barrier U105, CHG_BUS (B1)")/(title "Dome A core board: OV barrier U105 (B1)")/' kicad/dome-a-core/10_charge_ovp.kicad_sch
  .venv/bin/python $S/post_labels.py kicad/dome-a-core/10_charge_ovp.kicad_sch
fi
