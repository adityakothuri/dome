#!/bin/bash
while read a b v; do echo "== $a <-> $b"; python3 pair.py ref.json $a $b --via ${v:-0.45,0.2} 2>&1 | grep -E "KEPT|NONE|picks"; done <<'L'
U502.11 NT301.2
U502.7 NT402.2
Q1701.1 J1001.16
U1001.2 R1020.2
R1002.1 R1004.2
U323.3 R335.2
R335.2 TP329.1
R430.2 U407.6
U1002.5 Q1001.4
TP309.1 R315.2
L
