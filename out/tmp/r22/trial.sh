# usage: trial.sh NAME [gen args...]  (env passes through to build_modules)
cd /Users/sandhyakothuri/dome-a-pcb
N=$1; shift
.venv/bin/python state/placement/build_modules.py > out/tmp/r22/build_$N.txt 2>&1 || { echo "BUILD FAIL $N"; grep -E "Error|FAILED" out/tmp/r22/build_$N.txt; exit 1; }
.venv/bin/python scripts/cluster_check.py 2>&1 | tail -1
.venv/bin/python scripts/floorplan_gen_v10.py 96 --tmp --name $N "$@" > out/tmp/r22/gen_$N.txt 2>&1
.venv/bin/python scripts/floorplan_pack_v8.py out/tmp/r22/layout_$N.json > out/tmp/r22/chk_$N.txt 2>&1
grep UNROUTED out/tmp/r22/gen_$N.txt | grep -v "^UNROUTED \(L_\|R_\)" | cut -c1-120
sh out/tmp/r22/count.sh out/tmp/r22/chk_$N.txt
echo DONE $N
