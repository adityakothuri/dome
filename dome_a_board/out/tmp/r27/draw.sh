#!/bin/sh
# usage: draw.sh layout.json out.png
cd ~/dome-a-pcb
.venv/bin/python -c "
import sys; sys.path.insert(0,'scripts')
import floorplan_final_svg as F
F.NAMES['bar']='Bank bar: shunt, monitor'
sys.argv=['x','$1','/tmp/_r27.svg']
F.main()
" >/dev/null && qlmanage -t -s 1600 -o /tmp /tmp/_r27.svg >/dev/null 2>&1 && cp /tmp/_r27.svg.png "$2"
