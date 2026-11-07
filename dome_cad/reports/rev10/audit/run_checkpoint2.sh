#!/bin/sh
# Re-run every checkpoint-2 audit script (read-only on rev10 sources). From the repo root: sh reports/rev10/audit/run_checkpoint2.sh
set -e
P=.venv/bin/python; S=reports/rev10/audit/scripts
$P $S/rebuild_check.py > reports/rev10/audit/rebuild/rebuild.log 2>&1
for s in a1_compare a1_shell_points a2_validity a3_interference a3_plug_section a4_tools a5_print a6_holes a6_profile a7_seal a8_mass_tip c_electrical c_schematic; do
  echo "== $s"; $P $S/$s.py 2>&1 | grep -v Warning
done
