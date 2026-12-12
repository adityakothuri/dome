#!/bin/bash
while read a b v; do echo "== $a $b"; python3 pair.py ref.json $a $b --via ${v:-0.85,0.3} 2>&1 | grep -E "KEPT|NONE|picks"; done <<'L'
R104.2 D112.1
R103.2 D111.1
R182.2 D110.1
R182.2 R107.1
R182.1 R103.1
L
