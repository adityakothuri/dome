#!/bin/bash
while read a b v; do echo "== $a $b"; python3 pair.py ref.json $a $b --via ${v:-0.45,0.2} 2>&1 | grep -E "KEPT|NONE|picks"; done <<'L'
U501.4 U502.5
U501.4 U465.9
R1703.1 J1001.16
Q1701.1 J1001.16
U1001.2 R1003.1
U1001.2 C1001.2
L
