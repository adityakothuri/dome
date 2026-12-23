#!/bin/bash
# view.sh BOARD LAYERS x0 y0 x1 y1 OUT.png  -- crop render of a board region (mm, page coords = board coords)
B=$1; L=$2; X0=$3; Y0=$4; X1=$5; Y1=$6; OUT=$7
D=$(mktemp -d)
kicad-cli pcb export svg --mode-single --exclude-drawing-sheet --page-size-mode 1 --drill-shape-opt 2 -l "$L" -o $D/a.svg "$B" >/dev/null 2>&1
python3 - "$D/a.svg" $X0 $Y0 $X1 $Y1 <<'EOF'
import re,sys
p=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:])
s=open(p).read()
s=re.sub(r'width="[^"]*mm"','width="%dpx"'%int((x1-x0)*40),s,count=1)
s=re.sub(r'height="[^"]*mm"','height="%dpx"'%int((y1-y0)*40),s,count=1)
s=re.sub(r'viewBox="[^"]*"','viewBox="%g %g %g %g"'%(x0,y0,x1-x0,y1-y0),s,count=1)
s=s.replace('<svg ','<svg style="background:#000" ',1)
open(p,'w').write(s)
EOF
(cd $D && qlmanage -t -s $(python3 -c "print(int(max($X1-$X0,$Y1-$Y0)*40))") -o . a.svg >/dev/null 2>&1)
mv $D/a.svg.png "$OUT" && echo "$OUT"
rm -rf $D
