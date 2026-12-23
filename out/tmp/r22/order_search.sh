cd /Users/sandhyakothuri/dome-a-pcb
for o in jp,caps,ren,tp jp,caps,tp,ren jp,tp,caps,ren tp,jp,caps,ren caps,jp,ren,tp caps,tp,jp,ren tp,caps,ren,jp jp,ren,caps,tp caps,ren,tp,jp ren,caps,tp,jp; do
 for n in 2.0,-1.5 18.0,-1.5 2.0,-6.0 10.0,-1.5; do
  a=$(R22_ZX=1.0 R22_ORDER=$o R22_TPN=$n .venv/bin/python out/tmp/r22/dbg_cell.py A | head -1)
  p=$(R22_ZX=1.0 R22_ORDER=$o R22_TPN=$n .venv/bin/python out/tmp/r22/dbg_cell.py P | head -1)
  echo "$o $n A:$a P:$p"
 done
done
