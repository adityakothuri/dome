#!/bin/sh
# Rebuild the power routing of the Dome A core board from the placed board (reproducible pipeline).
# Use: scripts/route_power_all.sh IN.kicad_pcb OUT.kicad_pcb   (KiCad closed; OUT is overwritten)
# 1 Kelvin sense pairs (route_astar, out/routing/kelvin_jobs.json)
# 2 power pours + floorplan corridors + via fields + In1 GND plane (power_zones)
# 3 islands of every power net joined (connect_islands), widths from trace_widths.md
# 4 GND dog-bones to the In1 plane for every open SMD GND pad (connect_power --gnd-only), two passes
# 5 switching-loop small nets: gate drive, bootstrap, REGN / DRV_SUP, Pi boot (connect_islands --small)
# kicad-cli refills the zones between the steps; its DRC is the judge.
set -e
R=/Users/sandhyakothuri/dome-a-pcb
IN=$1; OUT=$2
[ "$IN" = "$OUT" ] || cp "$IN" "$OUT"
L=$R/out/routing; D=$L/drc; mkdir -p $D
refill() { kicad-cli pcb drc --format json --severity-all --refill-zones --save-board -o $D/$1.json "$OUT" >/dev/null 2>&1 || true; }
kipython $R/scripts/route_astar.py "$OUT" $L/kelvin_jobs.json --write 2>&1 | grep -v assert > $L/kelvin_result.jsonl
kipython $R/scripts/power_zones.py "$OUT" --write --fill 2>&1 | grep -v assert > $L/power_zones_log.txt
refill s2_zones
rm -f $L/islands*.jsonl $L/gnd_pass*.jsonl
kipython $R/scripts/connect_islands.py "$OUT" $L/islands.jsonl --write 2>&1 | grep -v assert | tail -1
refill s3_islands
kipython $R/scripts/connect_power.py "$OUT" $D/s3_islands.json $L/gnd_pass1.jsonl --gnd-only --write 2>&1 | grep -v assert | tail -1
refill s4_gnd1
kipython $R/scripts/connect_power.py "$OUT" $D/s4_gnd1.json $L/gnd_pass2.jsonl --gnd-only --write 2>&1 | grep -v assert | tail -1
refill s4_gnd2
kipython $R/scripts/connect_islands.py "$OUT" $L/islands_small.jsonl --small --write 2>&1 | grep -v assert | tail -1
refill s5_small
# second joining pass (pours as walls first, then through them with the split check), then small nets again
kipython $R/scripts/connect_islands.py "$OUT" $L/islands_pass2.jsonl --write 2>&1 | grep -v assert | tail -1
refill s6_pass2
kipython $R/scripts/connect_islands.py "$OUT" $L/islands_small_pass2.jsonl --small --write 2>&1 | grep -v assert | tail -1
refill s6b_small2
# third pass (vias may cross the In1 plane in the walled tries), small nets and GND dog-bones again
kipython $R/scripts/connect_islands.py "$OUT" $L/islands_pass3.jsonl --write 2>&1 | grep -v assert | tail -1
refill s6c_pass3
kipython $R/scripts/connect_islands.py "$OUT" $L/islands_small_pass3.jsonl --small --write 2>&1 | grep -v assert | tail -1
refill s6d
kipython $R/scripts/connect_power.py "$OUT" $D/s6d.json $L/gnd_pass3.jsonl --gnd-only --write 2>&1 | grep -v assert | tail -1
kipython $R/scripts/dedupe_vias.py "$OUT" --write 2>&1 | grep merged
refill s7_final
echo done
