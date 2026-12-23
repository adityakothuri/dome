#!/bin/bash
while read n a b; do echo "== $n $a -> $b"; if python3 rj.py ref.json $n $a $b F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu > rjo.txt 2>&1; then cp drc_rj.json ref.json; echo KEPT; else tail -2 rjo.txt | cut -c1-160; fi; done <<'L'
PK_A1 U304.9 Q308.3
P1_PK U407.9 Q408.3
P2_PK U437.9 Q438.3
CHG_OVP_MID U105.12 C147.2
CHG_OVP_MID U105.3 C148.1
A1_CHG_IN U304.2 NT302.1
A1_CHG_IN C311.1 R317.2
A2_DC_MID U324.3 Q328.5
P2_DC_MID U437.3 Q438.5
CHG_BUS U105.9 C153.1
L
