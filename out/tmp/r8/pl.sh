#!/bin/sh
cd /Users/sandhyakothuri/dome-a-pcb
.venv/bin/python scripts/floorplan_gen_u2.py $1 --place $3 2>&1 | grep -v "^wrote" | cut -c1-160
.venv/bin/python scripts/floorplan_pack.py out/tmp/r8/layout_U2_min.json 2>&1 | grep -E "^(modules|inside|overlap|stretch|screws|reach|rests|pedestal|lid blocks|bosses|access|under|ground|zones|leads|metal|posts|lid steps) " | grep -v " PASS " | cut -c1-${2:-700}
