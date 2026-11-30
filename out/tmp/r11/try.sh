#!/bin/zsh
# usage: try.sh W H [extra generator args]  -> generates to out/tmp/r11 and prints the result line
cd /Users/sandhyakothuri/dome-a-pcb
W=$1; H=$2; shift 2
.venv/bin/python scripts/floorplan_gen_g1.py $W $H --tmp "$@" 2>&1 | grep -v "^NOTE: pattern" | tail -4 | cut -c1-200
f=$(ls -t out/tmp/r11/layout_G1_*.json | head -1)
.venv/bin/python out/tmp/r11/full.py $f | grep -v "chain '" | cut -c1-260
