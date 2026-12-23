#!/bin/sh
# quick placement-only run: variant, depth
cd /Users/sandhyakothuri/dome-a-pcb
.venv/bin/python scripts/floorplan_gen_u1.py $1 $2 --place 2>&1 | grep -v "^wrote" | cut -c1-200
.venv/bin/python scripts/floorplan_pack.py out/tmp/r7/layout_U1_min_$1.json 2>&1 | grep -E "^(modules|inside|overlap|stretch|screws|reach|rests|pedestal|lid blocks|bosses|access|under|ground|zones|leads|metal|posts|lid steps) " | grep -v " PASS " | cut -c1-${3:-700}
