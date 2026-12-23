#!/bin/bash
# fab_pack_cli.sh: JLC order pack with kicad-cli only (used when Copper fab_export is unavailable, session 9).
# Gerbers (Protel ext, 6 Cu + mask + paste + silk + Edge.Cuts), Excellon drill (PTH / NPTH separate, mm),
# position file (CSV mm) -> JLC CPL, schematic BOM with the LCSC field -> JLC BOM. Output: copper-out/fab/.
# D-102 (12 Dec 2026, audit B1): the BOM is grouped by DNP as well, so one DNP part no longer drops the fitted parts
# of the same value; jlc_bom_cpl.py checks BOM / CPL against the schematic netlist and exits non-zero on a gap.
set -e
R=~/dome-a-pcb/kicad/dome-a-core; B=$R/dome-a-core.kicad_pcb; S=$R/dome-a-core.kicad_sch
O=$R/copper-out/fab; G=$O/gerbers
rm -rf $O; mkdir -p $G
kicad-cli pcb export gerbers -o $G/ --check-zones \
  -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts $B
kicad-cli pcb export drill -o $G/ --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format gerberx2 $B
kicad-cli pcb export pos -o $O/pos.csv --format csv --units mm --side both $B
kicad-cli sch export bom -o $O/bom_raw.csv --fields 'Reference,Value,Footprint,LCSC,${DNP}' --labels 'Ref,Value,Footprint,LCSC,DNP' \
  --group-by 'Value,Footprint,LCSC,${DNP}' --ref-range-delimiter '' $S
kicad-cli sch export netlist --format kicadxml -o $O/netlist.xml $S
python3 ~/dome-a-pcb/scripts/jlc_bom_cpl.py $O
# zip: the 13 layer files + the two drill files only (no drill maps, no gbrjob: audit fab m-8)
(cd $G && zip -q ../dome-a-core_gerbers_jlc.zip *.gtl *.g1 *.g2 *.g3 *.g4 *.gbl *.gts *.gbs *.gtp *.gbp *.gto *.gbo *.gm1 *.drl)
ls -la $O $G | head -40
