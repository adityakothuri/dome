#!/bin/sh
# usage: chk.sh layout.json  -> placement-relevant lines
cd /Users/sandhyakothuri/dome-a-pcb
.venv/bin/python scripts/floorplan_pack.py "$1" 2>&1 | grep -E "^(RESULT|fill|(modules|depth|inside|overlap|stretch|screws|reach|rests|pedestal|lid blocks|bosses|access|under|ground|zones|leads|metal|posts|under parts|lid steps) +(PASS|FAIL))" | grep -E "FAIL|RESULT|fill" | cut -c1-${2:-1500}
