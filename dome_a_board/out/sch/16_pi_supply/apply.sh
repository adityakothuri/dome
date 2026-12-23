#!/bin/bash
# Rebuild sheet 16 from its table (round 1, 9 Dec 2026; copied from out/sch/15_bank_monitor/apply.sh). Usage: apply.sh [dry]
# Resets sheet 16 to its empty state (unchanged since aa36c65), generates the ops (sch_gen.py), patches them (patch_ops.py),
# appends the notes (notes_ops.py -> extra_ops.json), applies them in ONE sch_apply (layout keep),
# post-processes (sch_post.py: field stacks; post_labels.py: label shapes, inter-sheet reference position) and dates THIS sheet only.
# The table itself is written by out/sch/16_pi_supply/make_table.py (grid units -> mm).
set -e
cd /Users/sandhyakothuri/dome-a-pcb
S=/Users/sandhyakothuri/dome-a-pcb/out/sch/16_pi_supply
DRY=${1:-}
.venv/bin/python $S/make_table.py
.venv/bin/python scripts/sch_gen.py 16_pi_supply -o out/tmp/ops_16_pi_supply.json
.venv/bin/python $S/patch_ops.py out/tmp/ops_16_pi_supply.json
.venv/bin/python $S/notes_ops.py $S/extra_ops.json
if [ -z "$DRY" ]; then git show aa36c65:kicad/dome-a-core/16_pi_supply.kicad_sch > kicad/dome-a-core/16_pi_supply.kicad_sch; fi
.venv/bin/python -c "
import json
d=json.load(open('out/tmp/ops_16_pi_supply.json'))
extra=json.load(open('$S/extra_ops.json'))
a={'project':'/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core','sheet':'16_pi_supply.kicad_sch','ops':d['ops']+extra,'layout':'keep','preview':False}
if '$DRY': a['dry_run']=True
json.dump(a,open('$S/args_apply.json','w'))"
timeout 500 python3 scripts/copper_call.py call sch_apply @$S/args_apply.json > $S/apply${DRY:+_dry}.json 2>&1
.venv/bin/python -c "
import json;d=json.load(open('$S/apply${DRY:+_dry}.json'));t=d['content'][0]['text'];print(t.split(chr(10))[0])
j=json.loads(t[t.index('{'):]) if '{' in t else {}
print(json.dumps({k:j.get(k) for k in ('connectivity','warnings','errors','error')})[:2500])
for i in (j.get('verify') or {}).get('erc',{}).get('issues',[]): print('ERC',i['type'],i.get('count'),str(i.get('message',i))[:200],i.get('at'))"
if [ -z "$DRY" ]; then
  .venv/bin/python scripts/sch_post.py kicad/dome-a-core 16_pi_supply --rename-json out/tmp/ops_16_pi_supply.json --table state/schematic/16_pi_supply.yaml
  sed -i '' 's/(date "2026-12-05")/(date "2026-12-09")/' kicad/dome-a-core/16_pi_supply.kicad_sch
  # title of THIS sheet only, shortened so it fits the title block (as sheets 11 / 13 / 15); shared sheets.yaml title not edited
  sed -i '' 's|(title "Dome A core board: Pi 5 V buck, ideal diode, Pi harness J1001 (B10)")|(title "Dome A core board: Pi 5 V supply, harness J1001 (B10)")|' kicad/dome-a-core/16_pi_supply.kicad_sch
  # Reviewer field of THIS sheet states who fills it (as sheet 15 round 3, mega prompt 18.2)
  sed -i '' 's|(comment 2 "Reviewer: ")|(comment 2 "Reviewer: open, signed at HUMAN GATE 2 (state/DECISIONS.md)")|' kicad/dome-a-core/16_pi_supply.kicad_sch
  .venv/bin/python $S/post_labels.py kicad/dome-a-core/16_pi_supply.kicad_sch
fi
