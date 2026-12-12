#!/bin/bash
# fab_pack_cli.sh: JLC order pack with kicad-cli only (used when Copper fab_export is unavailable, session 9).
# Gerbers (Protel ext, 6 Cu + mask + paste + silk + Edge.Cuts), Excellon drill (PTH / NPTH separate, mm),
# position file (CSV mm) -> JLC CPL, schematic BOM with the LCSC field -> JLC BOM. Output: copper-out/fab/.
set -e
R=~/dome-a-pcb/kicad/dome-a-core; B=$R/dome-a-core.kicad_pcb; S=$R/dome-a-core.kicad_sch
O=$R/copper-out/fab; G=$O/gerbers
rm -rf $O; mkdir -p $G
kicad-cli pcb export gerbers -o $G/ --check-zones \
  -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts $B
kicad-cli pcb export drill -o $G/ --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format gerberx2 $B
kicad-cli pcb export pos -o $O/pos.csv --format csv --units mm --side both $B
kicad-cli sch export bom -o $O/bom_raw.csv --fields 'Reference,Value,Footprint,LCSC,${DNP}' --labels 'Ref,Value,Footprint,LCSC,DNP' \
  --group-by 'Value,Footprint,LCSC' --ref-range-delimiter '' $S
python3 - $O <<'EOF'
import csv, sys, os
O = sys.argv[1]
rows = list(csv.DictReader(open(O + "/bom_raw.csv")))
with open(O + "/BOM_JLC.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for r in rows:
        if r.get("DNP", "").strip() not in ("", "0"): continue
        w.writerow([r["Value"], r["Ref"], r["Footprint"].split(":")[-1], r["LCSC"]])
with open(O + "/CPL_JLC.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for r in csv.DictReader(open(O + "/pos.csv")):
        w.writerow([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm", "Top" if r["Side"].lower().startswith("top") else "Bottom", r["Rot"]])
print("BOM lines", len(rows))
EOF
(cd $G && zip -q ../dome-a-core_gerbers_jlc.zip *)
ls -la $O $G | head -40
