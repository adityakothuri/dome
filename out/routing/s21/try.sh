#!/bin/bash
# try.sh OPS.json REF_DRC.json TAG [keep]  -- backup, apply ops, gate; revert on FAIL unless 4th arg "keep".
# A PASS with a lower unconnected total than REF is reported as BETTER (the caller then updates REF).
R=~/dome-a-pcb; S=$R/out/routing/s21; B=$R/kicad/dome-a-core/dome-a-core.kicad_pcb
cp $B $S/bak_try.kicad_pcb
kipython $S/ops.py $1 2>&1 | grep -v -e Warn -e assert -e '^$'
cmp -s $R/kicad/dome-a-core/dome-a-core.kicad_pro $R/out/routing/s20/pro_pre6.json || { echo "PRO CHANGED - restoring"; git -C $R checkout kicad/dome-a-core/dome-a-core.kicad_pro; }
python3 $S/gate.py $2 $3; rc=$?
if [ $rc -ne 0 ] && [ "$4" != "keep" ]; then cp $S/bak_try.kicad_pcb $B; echo REVERTED; fi
exit $rc
