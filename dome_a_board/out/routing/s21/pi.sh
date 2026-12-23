#!/bin/bash
while read s g; do echo "== $s -> $g"; python3 escroute.py ref.json $s $g --k 4 --via 0.45,0.2 --w 0.15 2>&1 | grep -E "KEPT|NONE|picks|cand"; done <<'L'
U1001.2 25.690,129.500
U1001.1 26.450,130.490
U1001.10 R1001.1
R1001.1 U1001.10
R1005.2 C1001.1
C1001.1 R1005.2
R1002.1 25.610,130.430
L
