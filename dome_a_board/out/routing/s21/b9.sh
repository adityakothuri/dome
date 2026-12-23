#!/bin/bash
while read n a b L0 v w lays gl; do echo "== $n $a -> $b"; if GL=${gl:-F.Cu} python3 rj.py ref.json $n $a $b $L0 $v $w $lays > rjo.txt 2>&1; then cp drc_rj.json ref.json; echo KEPT; else tail -2 rjo.txt | cut -c1-200; fi; done <<'L'
CHG_ACN U101.29 C115.2 F.Cu 0.85,0.3 0.2 F.Cu
CHG_ACN R104.2 D112.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
CHG_ACN D112.1 R104.2 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
CHG_ACP R103.2 D111.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
CHG_ACP D111.1 R103.2 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
CHG_VACP R182.2 D110.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
CHG_VACP D110.1 R182.2 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
CHG_VACP R107.1 R182.2 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
CHG_VACP R182.2 R107.1 F.Cu 0.85,0.3 0.2 F.Cu,In3.Cu,In2.Cu
PV_POS R182.1 R103.1 F.Cu 0.85,0.3 0.3 F.Cu,In3.Cu,In2.Cu
L
