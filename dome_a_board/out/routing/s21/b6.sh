#!/bin/bash
while read n a b L0 v w lays gl; do echo "== $n $a -> $b"; if GL=${gl:-F.Cu} python3 rj.py ref.json $n $a $b $L0 $v $w $lays > rjo.txt 2>&1; then cp drc_rj.json ref.json; echo KEPT; else tail -2 rjo.txt | cut -c1-160; fi; done <<'L'
SL_DGND 106.06,95.33 R1206.1 F.Cu 0.85,0.3 0.3 F.Cu,In3.Cu,In2.Cu,B.Cu
SL_DGND R1206.1 106.06,95.33 F.Cu 0.85,0.3 0.3 F.Cu,In3.Cu,In2.Cu,B.Cu
SL_DGND 107.19,90.95 U1201.1 F.Cu 0.85,0.3 0.3 F.Cu,In3.Cu,In2.Cu,B.Cu
SL_DGND U1201.1 107.19,90.95 F.Cu 0.85,0.3 0.3 F.Cu,In3.Cu,In2.Cu,B.Cu
PI_5V_BUCK R1004.1 TP1001.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu,B.Cu
BAT_BANK U501.8 100.45,33.58 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu,B.Cu
L
