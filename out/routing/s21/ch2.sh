#!/bin/bash
while read s g v; do echo "== $s -> $g"; python3 escroute.py ref.json $s $g --k 4 --via ${v:-0.45,0.2} --w 0.15 2>&1 | grep -E "KEPT|NONE|picks"; done <<'L'
U323.3 R335.2
R335.2 TP329.1
TP329.1 R335.2
U406.3 TP406.1
TP406.1 U406.3
U407.6 R430.2
R430.2 U407.6
U436.5 Q434.4 0.6,0.3
U435.3 49.340,61.540
R315.2 TP309.1
TP309.1 R315.2
U302.3 93.130,62.590
L
