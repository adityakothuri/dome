#!/bin/bash
while read s g v gl; do echo "== $s -> $g"; python3 escroute.py ref.json $s $g --k 4 --via ${v:-0.45,0.2} --w 0.15 --goal-layer ${gl:-F.Cu} 2>&1 | grep -E "KEPT|NONE|picks"; done <<'L'
U1001.2 25.690,129.500
R1002.1 25.610,130.490
TP309.1 91.730,62.950 0.45,0.2 In3.Cu
U105.3 132.850,49.750 0.85,0.3 In3.Cu
U502.11 NT301.2
NT301.2 U502.11
U502.7 NT402.2
NT402.2 U502.7
U501.4 93.090,23.330
Q1701.1 J1001.16
U323.3 R335.2
R335.2 U323.3
TP329.1 R335.2
U407.6 R430.2
R430.2 U407.6
U1002.5 Q1001.4
Q1001.4 U1002.5
L
