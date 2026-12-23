#!/bin/bash
while read s g v; do echo "== $s -> $g"; python3 escroute.py ref.json $s $g --k 4 --via ${v:-0.45,0.2} --w 0.15 2>&1 | grep -E "KEPT|NONE|picks"; done <<'L'
U303.3 R315.2
R315.2 TP309.1
U302.3 93.130,62.590
U303.5 Q306.4 0.6,0.3
C312.2 94.440,59.375 0.6,0.3
U304.11 C308.1 0.6,0.3
C308.1 U304.11 0.6,0.3
U304.8 Q308.4 0.6,0.3
Q308.4 U304.8 0.6,0.3
L
