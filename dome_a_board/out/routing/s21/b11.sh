#!/bin/bash
while read n a b L0 v w lays; do echo "== $n $a -> $b"; if GL=F.Cu python3 rj.py ref.json $n $a $b $L0 $v $w $lays > rjo.txt 2>&1; then cp drc_rj.json ref.json; echo KEPT; else tail -1 rjo.txt | cut -c1-200; fi; done <<'L'
P1_PK U406.6 R422.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu,B.Cu
P1_PK C411.2 R421.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu,B.Cu
P1_PK TP404.1 R422.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu,B.Cu
BAT_BANK U323.4 C330.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
BAT_BANK U322.4 JP322.2 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
L
