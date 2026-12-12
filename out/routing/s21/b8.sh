#!/bin/bash
while read a b v; do echo "== $a $b"; python3 pair.py ref.json $a $b --via ${v:-0.45,0.2} 2>&1 | grep -E "KEPT|NONE|picks"; done <<'L'
U324.8 Q328.4 0.6,0.3
U437.8 Q438.4 0.6,0.3
TP309.1 R315.2
U323.3 TP329.1
R430.2 U407.6
L
